"""Static contact-pose check analysis — FB_2026_07_08 take 0 (open item 4).

Implements the analysis half of the NEXT_CAPTURE_SESSION.md §1 procedure on
the first static check ever recorded (the pilot has none — retro item open):

1. **Hold pose** (fists together, ~0-15 s): the static contact rel-pose
   (controlled fist expressed in the observed-fist frame), compared against
   the dynamic contact-pose cluster from the same session's takes. A large
   offset would mean the held static pose is NOT the same contact the
   dynamic bumps produce, and the static check couldn't calibrate them.
2. **Roll sweeps** (one body at a time): estimate each person's swept rotation
   axis IN THEIR OWN PLATE FRAME from body-frame incremental rotations
   (sign-free second-moment eigenvector — robust to direction reversals
   within the sweep). The swept axis is the measured contact axis in plate
   coordinates; comparing it across future participants is the collapse test
   that decides whether the plates alone give frame consistency
   (this bag contributes the first reference points).
3. **Task-tolerance datum**: the roll range about the estimated axis relative
   to the hold pose — participants were instructed to roll to the limits they
   would still consider a successful bump, so this range feeds the
   orientation-metric threshold choice directly.
4. **Internal consistency**: both people roll about the same physical
   forearm/contact axis, so the two axes mapped to the world frame must be
   near-(anti)parallel. Failure would implicate the axis estimation, not the
   plates.

Quaternions stay ROS scalar-last (x,y,z,w) throughout (scipy native order).

Run: python3 -m experiments.static_check_fistbump
Outputs: notes/fistbump_qc/FB_2026_07_08/static_check.png + .json + console.
"""

from __future__ import annotations

import json
import os

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.spatial.transform import Rotation as R

from experiments.fistbump_qc import (
    read_bag, split_takes, boxcar, quat_rel, quat_mean, quat_angle_deg,
    T_CTRL, T_OBS, C_BLUE, C_AQUA, C_RED, C_GRID, C_MUTED,
)
from experiments.fistbump_qc_fb0708 import BAG, OUT_DIR, STATIC_TAKE

# ---- fixed parameters (set before inspecting output)
HOLD_GUARD_S = 0.5        # margin before the first sweep excluded from hold
SWEEP_WS_MIN = 40.0       # deg/s smoothed body angular speed = sweeping
SWEEP_DOMINANCE = 1.5     # sweeper must exceed the other body by this factor
STRIDE_S = 0.05           # incremental-rotation stride (SNR >> noise floor)
SMOOTH_S = 0.5            # angular-speed smoothing window


def ang_speed_deg_s(q: np.ndarray, t: np.ndarray, fs: float) -> np.ndarray:
    dots = np.abs(np.sum(q[1:] * q[:-1], axis=1)).clip(0, 1)
    w = np.degrees(2 * np.arccos(dots)) / np.diff(t)
    return boxcar(w, int(SMOOTH_S * fs))


def swept_axis_body(quats: np.ndarray, sel: np.ndarray, k: int):
    """Axis of rotation in the BODY (plate) frame over selected frames.

    Body-frame incremental rotvecs delta_t = rotvec(R_t^T R_{t+k}) stack into
    the second-moment matrix M = sum(delta delta^T); the dominant eigenvector
    is the swept axis (sign-free). Returns (axis, concentration, n) where
    concentration = lambda_max / trace (1.0 = perfect single-axis roll).
    """
    idx = np.where(sel[:-k])[0]
    rots = R.from_quat(quats)
    d = (rots[idx].inv() * rots[idx + k]).as_rotvec()
    mags = np.linalg.norm(d, axis=1)
    keep = mags > np.radians(0.5)          # drop noise-floor increments
    d = d[keep]
    M = d.T @ d
    w, v = np.linalg.eigh(M)
    axis = v[:, -1]
    # orient along the net signed roll so the range below has a stable sign
    if np.sum(d @ axis) < 0:
        axis = -axis
    return axis, float(w[-1] / w.sum()), int(keep.sum())


def roll_about_axis_deg(quats: np.ndarray, q_hold: np.ndarray,
                        axis_body: np.ndarray) -> np.ndarray:
    """Signed rotation about the body-frame axis, relative to the hold pose."""
    rel = R.from_quat(q_hold).inv() * R.from_quat(quats)
    return np.degrees(rel.as_rotvec() @ axis_body)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    data = read_bag(BAG)
    t_all = data[T_CTRL]["t"]
    sl = split_takes(t_all)[STATIC_TAKE]
    t = t_all[sl] - t_all[sl][0]
    fs = 1.0 / float(np.median(np.diff(t)))
    k = max(1, int(STRIDE_S * fs))
    q_c, q_o = data[T_CTRL]["q"][sl], data[T_OBS]["q"][sl]
    p_c, p_o = data[T_CTRL]["p"][sl], data[T_OBS]["p"][sl]

    ws_c = ang_speed_deg_s(q_c, t, fs)
    ws_o = ang_speed_deg_s(q_o, t, fs)

    # ---- segment: hold = start -> first sustained sweep by either body
    sweeping_any = (ws_c > SWEEP_WS_MIN) | (ws_o > SWEEP_WS_MIN)
    i_first = int(np.argmax(sweeping_any)) if sweeping_any.any() else len(t) - 1
    t_hold_end = max(0.0, t[i_first] - HOLD_GUARD_S)
    hold = t < t_hold_end

    # per-body sweep masks (dominant + above threshold), full-length aligned
    sw_c = np.append(ws_c > SWEEP_WS_MIN, False) & \
        np.append(ws_c > SWEEP_DOMINANCE * ws_o, False)
    sw_o = np.append(ws_o > SWEEP_WS_MIN, False) & \
        np.append(ws_o > SWEEP_DOMINANCE * ws_c, False)

    print(f"=== static check segmentation ===")
    print(f"  hold: 0 – {t_hold_end:.1f}s ({int(hold.sum())} samples)")
    for name, m in (("ctrl sweep", sw_c), ("obs sweep", sw_o)):
        tt = t[m]
        print(f"  {name}: {m.sum()} samples in [{tt.min():.1f}, {tt.max():.1f}]s"
              if m.any() else f"  {name}: NONE detected")

    # ---- 1. hold rel-pose vs the dynamic contact cluster (pre subsession)
    qrel_hold = np.array([quat_rel(qo, qc) for qo, qc
                          in zip(q_o[hold], q_c[hold])])
    q_hold_rel = quat_mean(qrel_hold)
    dev_hold = [quat_angle_deg(q, q_hold_rel) for q in qrel_hold]
    # rel position (ctrl in obs plate frame) — the translation half of the
    # per-donning contact calibration C_d used by the calibrated-B analysis
    p_hold_rel = R.from_quat(q_o[hold]).inv().apply(
        (p_c[hold] - p_o[hold])).mean(axis=0)

    from experiments.fistbump_qc import analyze_take
    from experiments.fistbump_qc_fb0708 import fb3_rescore
    gate_t, gate_msgs = data["/start_gate/status"]
    green = np.array([m.get("green", False) for m in gate_msgs])
    q_dyn = {"pre": [], "post": []}
    for i, s in enumerate(split_takes(t_all)):
        if i == STATIC_TAKE:
            continue
        tk = dict(t=t_all[s],
                  p_ctrl=data[T_CTRL]["p"][s], q_ctrl=data[T_CTRL]["q"][s],
                  p_obs=data[T_OBS]["p"][s], q_obs=data[T_OBS]["q"][s])
        qc = analyze_take("FB3", i, tk, gate_t, gate_msgs)
        fb3_rescore(qc, tk, gate_t, green)
        if qc.status != "reject" and qc.q_rel_contact is not None:
            q_dyn["pre" if i <= 13 else "post"].append(qc.q_rel_contact)

    print("\n=== 1. hold pose vs dynamic contact cluster ===")
    print(f"  hold rel-pose spread: mean {np.mean(dev_hold):.2f}°  "
          f"max {np.max(dev_hold):.2f}°  (n={len(qrel_hold)})")
    offsets = {}
    for lbl, qs in q_dyn.items():
        qm = quat_mean(np.array(qs))
        offsets[lbl] = quat_angle_deg(q_hold_rel, qm)
        print(f"  hold-mean -> dynamic contact mean [{lbl}, n={len(qs)}]: "
              f"{offsets[lbl]:.2f}°")

    # ---- 2. swept axes in plate frames
    print("\n=== 2. swept contact axis (own plate frame) ===")
    axes_body, conc, world_axes = {}, {}, {}
    for name, q, m in (("ctrl", q_c, sw_c), ("obs", q_o, sw_o)):
        a, c, n = swept_axis_body(q, m, k)
        axes_body[name], conc[name] = a, c
        # world-frame direction at sweep midpoint (for the consistency check)
        mid = int(np.where(m)[0][len(np.where(m)[0]) // 2])
        world_axes[name] = R.from_quat(q[mid]).apply(a)
        print(f"  {name}: axis [{a[0]:+.3f} {a[1]:+.3f} {a[2]:+.3f}]  "
              f"concentration {c:.3f}  (n={n} increments)")

    # ---- 3. roll range about the axis (task-tolerance datum)
    print("\n=== 3. roll range about swept axis vs hold pose ===")
    q_hold_c = quat_mean(q_c[hold])
    q_hold_o = quat_mean(q_o[hold])
    rng_deg = {}
    for name, q, m, qh in (("ctrl", q_c, sw_c, q_hold_c),
                           ("obs", q_o, sw_o, q_hold_o)):
        roll = roll_about_axis_deg(q[m], qh, axes_body[name])
        rng_deg[name] = (float(roll.min()), float(roll.max()))
        print(f"  {name}: [{roll.min():+.1f}°, {roll.max():+.1f}°]  "
              f"(span {roll.max() - roll.min():.1f}°)")

    # ---- 4. internal consistency: same physical axis in the world
    cosang = float(np.clip(np.dot(world_axes["ctrl"], world_axes["obs"]), -1, 1))
    ang_between = float(np.degrees(np.arccos(abs(cosang))))
    print(f"\n=== 4. world-frame axis consistency ===")
    print(f"  ctrl-vs-obs world axis: {ang_between:.1f}° apart "
          f"({'anti' if cosang < 0 else ''}parallel)")

    # contact-axis geometry hint: axis vs the ctrl->obs line during the hold
    line = (p_o[hold].mean(0) - p_c[hold].mean(0))
    line /= np.linalg.norm(line)
    for name in ("ctrl", "obs"):
        d = float(np.degrees(np.arccos(abs(np.clip(
            np.dot(world_axes[name], line), -1, 1)))))
        print(f"  {name} world axis vs inter-fist line: {d:.1f}°")

    # ---- plot
    fig, axs = plt.subplots(2, 1, figsize=(9, 5.8), sharex=True)
    axs[0].plot(t[1:], ws_c, color=C_RED, lw=1.1, label="controlled")
    axs[0].plot(t[1:], ws_o, color=C_AQUA, lw=1.1, label="observed")
    axs[0].axhline(SWEEP_WS_MIN, color=C_MUTED, lw=0.8, ls=":")
    axs[0].axvspan(0, t_hold_end, color=C_GRID, alpha=0.6, label="hold")
    axs[0].set_ylabel("body angular speed (deg/s)")
    axs[0].legend(frameon=False, fontsize=9)
    for name, q, m, qh, c in (("ctrl", q_c, sw_c, q_hold_c, C_RED),
                              ("obs", q_o, sw_o, q_hold_o, C_AQUA)):
        roll = roll_about_axis_deg(q, qh, axes_body[name])
        axs[1].plot(t, np.where(m | hold, roll, np.nan), color=c, lw=1.2,
                    label=name)
    axs[1].axhline(0, color=C_MUTED, lw=0.8)
    axs[1].set_ylabel("roll about swept axis vs hold (deg)")
    axs[1].set_xlabel("take time (s)")
    axs[1].legend(frameon=False, fontsize=9)
    for a in axs:
        a.grid(color=C_GRID, lw=0.7)
        a.set_axisbelow(True)
    fig.suptitle("FB_2026_07_08 static contact-pose check — sweep axes & roll "
                 "range", fontsize=10)
    fig.tight_layout()
    fig.savefig(f"{OUT_DIR}/static_check.png", dpi=110)
    plt.close(fig)

    out = dict(
        bag=BAG, take=STATIC_TAKE,
        hold_end_s=round(t_hold_end, 2),
        hold_rel_pose_quat_xyzw=[round(float(x), 6) for x in q_hold_rel],
        hold_rel_pos_m=[round(float(x), 5) for x in p_hold_rel],
        hold_spread_mean_deg=round(float(np.mean(dev_hold)), 3),
        hold_vs_dynamic_contact_deg={l: round(v, 2) for l, v in offsets.items()},
        axis_body={n: [round(float(x), 4) for x in a]
                   for n, a in axes_body.items()},
        axis_concentration={n: round(c, 4) for n, c in conc.items()},
        roll_range_deg={n: [round(v[0], 1), round(v[1], 1)]
                        for n, v in rng_deg.items()},
        world_axis_angle_deg=round(ang_between, 2),
    )
    with open(f"{OUT_DIR}/static_check.json", "w") as f:
        json.dump(out, f, indent=1)
    print(f"\n  outputs -> {OUT_DIR}/static_check.png, static_check.json")


if __name__ == "__main__":
    main()
