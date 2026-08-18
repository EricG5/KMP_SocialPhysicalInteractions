"""Static contact-pose check analysis for NEXT_CAPTURE_SESSION-protocol bags,
generalized from ``static_check_fistbump`` (the FB3-only original) to the
session registry, plus the cross-donning comparison the 2026-07-09 captures
unlock:

- ``FB4`` (pilot recapture) supplies the pilot's static check — the
  NEXT_CAPTURE_SESSION retro item. It calibrates TODAY'S donning; comparing
  it to the original S1/S2 contact-derived C is the donning-REPEATABILITY
  datum, not a calibration of the old sessions.
- ``FB5`` supplies the new participant (fb0709).
- With FB3's static_check.json this gives the first 3-participant
  axis-COLLAPSE test (observed plates across people) and a 3-donning
  repeatability read on the controlled person's plate.

Per session it emits ``static_check.json`` in the session QC dir with the
same schema as FB3's (so ``loso_fistbump_calibrated`` can consume it), plus
``hold_rel_pos_m`` / hold quat = the static-derived C_donning.

Run: python3 -m experiments.static_check_session FB4 FB5
     python3 -m experiments.static_check_session --compare   (cross-session)
"""

from __future__ import annotations

import json
import os
import sys

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.spatial.transform import Rotation as R

from experiments.fistbump_qc import (
    read_bag, split_takes, analyze_take, quat_rel, quat_mean, quat_angle_deg,
    T_CTRL, T_OBS, C_BLUE, C_AQUA, C_RED, C_GRID, C_MUTED,
)
from experiments.static_check_fistbump import (
    ang_speed_deg_s, swept_axis_body, roll_about_axis_deg,
    HOLD_GUARD_S, SWEEP_WS_MIN, SWEEP_DOMINANCE, STRIDE_S,
)
from experiments.fistbump_qc_session import SESSIONS, QC_ROOT, rescore_session

FB3_JSON = f"{QC_ROOT}/FB_2026_07_08/static_check.json"


def dynamic_contact_rels(bag: str, static_take: int, manual_rejects: dict):
    """Per usable dynamic take: (q_rel, p_rel) of ctrl in the obs plate frame
    at the last pre-contact frame (the contact-derived C samples)."""
    data = read_bag(bag)
    t_all = data[T_CTRL]["t"]
    gate_t, gate_msgs = data["/start_gate/status"]
    green = np.array([m.get("green", False) for m in gate_msgs])
    out = []
    for i, sl in enumerate(split_takes(t_all)):
        if i == static_take:
            continue
        tk = dict(t=t_all[sl],
                  p_ctrl=data[T_CTRL]["p"][sl], q_ctrl=data[T_CTRL]["q"][sl],
                  p_obs=data[T_OBS]["p"][sl], q_obs=data[T_OBS]["q"][sl])
        qc = analyze_take("tmp", i, tk, gate_t, gate_msgs)
        rescore_session(qc, tk, gate_t, green, manual_rejects)
        if qc.status == "reject" or not np.isfinite(qc.contact_t):
            continue
        t = tk["t"] - tk["t"][0]
        j = int(np.searchsorted(t, qc.contact_t)) - 1
        q_rel = quat_rel(tk["q_obs"][j], tk["q_ctrl"][j])
        p_rel = R.from_quat(tk["q_obs"][j]).inv().apply(
            tk["p_ctrl"][j] - tk["p_obs"][j])
        out.append((i, q_rel, p_rel))
    return out


def analyze_static(label: str):
    cfg = SESSIONS[label]
    out_dir = f"{QC_ROOT}/{os.path.basename(cfg['bag'])}"
    data = read_bag(cfg["bag"])
    t_all = data[T_CTRL]["t"]
    sl = split_takes(t_all)[cfg["static_take"]]
    t = t_all[sl] - t_all[sl][0]
    fs = 1.0 / float(np.median(np.diff(t)))
    k = max(1, int(STRIDE_S * fs))
    q_c, q_o = data[T_CTRL]["q"][sl], data[T_OBS]["q"][sl]
    p_c, p_o = data[T_CTRL]["p"][sl], data[T_OBS]["p"][sl]

    ws_c = ang_speed_deg_s(q_c, t, fs)
    ws_o = ang_speed_deg_s(q_o, t, fs)

    sweeping_any = (ws_c > SWEEP_WS_MIN) | (ws_o > SWEEP_WS_MIN)
    i_first = int(np.argmax(sweeping_any)) if sweeping_any.any() else len(t) - 1
    t_hold_end = max(0.0, t[i_first] - HOLD_GUARD_S)
    hold = t < t_hold_end

    sw_c = np.append(ws_c > SWEEP_WS_MIN, False) & \
        np.append(ws_c > SWEEP_DOMINANCE * ws_o, False)
    sw_o = np.append(ws_o > SWEEP_WS_MIN, False) & \
        np.append(ws_o > SWEEP_DOMINANCE * ws_c, False)

    print(f"\n######## {label} static check ({cfg['bag']})")
    print(f"  hold: 0 – {t_hold_end:.1f}s ({int(hold.sum())} samples)")
    for name, m in (("ctrl sweep", sw_c), ("obs sweep", sw_o)):
        tt = t[m]
        print(f"  {name}: {m.sum()} samples in [{tt.min():.1f}, {tt.max():.1f}]s"
              if m.any() else f"  {name}: NONE detected")

    # 1. hold rel pose (static-derived C_donning) + spread
    qrel_hold = np.array([quat_rel(qo, qc) for qo, qc
                          in zip(q_o[hold], q_c[hold])])
    q_hold_rel = quat_mean(qrel_hold)
    dev_hold = [quat_angle_deg(q, q_hold_rel) for q in qrel_hold]
    p_hold_rel = R.from_quat(q_o[hold]).inv().apply(
        (p_c[hold] - p_o[hold])).mean(axis=0)
    print(f"  hold rel-pose spread: mean {np.mean(dev_hold):.2f}°  "
          f"max {np.max(dev_hold):.2f}°")

    # vs the session's own dynamic contact cluster (static-vs-dynamic read)
    rels = dynamic_contact_rels(cfg["bag"], cfg["static_take"],
                                cfg["manual_rejects"])
    q_dyn = quat_mean(np.array([r[1] for r in rels]))
    p_dyn = np.mean([r[2] for r in rels], axis=0)
    off_rot = quat_angle_deg(q_hold_rel, q_dyn)
    off_pos = np.linalg.norm(p_hold_rel - p_dyn) * 1e3
    print(f"  hold-C vs dynamic contact-C (n={len(rels)}): "
          f"{off_rot:.2f}°  {off_pos:.1f} mm")

    # 2. swept axes in plate frames
    axes_body, conc, world_axes = {}, {}, {}
    for name, q, m in (("ctrl", q_c, sw_c), ("obs", q_o, sw_o)):
        a, c, n = swept_axis_body(q, m, k)
        axes_body[name], conc[name] = a, c
        mid = int(np.where(m)[0][len(np.where(m)[0]) // 2])
        world_axes[name] = R.from_quat(q[mid]).apply(a)
        print(f"  {name} swept axis [{a[0]:+.3f} {a[1]:+.3f} {a[2]:+.3f}]  "
              f"concentration {c:.3f}  (n={n})")

    # 3. roll range (task-tolerance datum)
    q_hold_c = quat_mean(q_c[hold])
    q_hold_o = quat_mean(q_o[hold])
    rng_deg = {}
    for name, q, m, qh in (("ctrl", q_c, sw_c, q_hold_c),
                           ("obs", q_o, sw_o, q_hold_o)):
        roll = roll_about_axis_deg(q[m], qh, axes_body[name])
        rng_deg[name] = (float(roll.min()), float(roll.max()))
        print(f"  {name} roll range [{roll.min():+.1f}°, {roll.max():+.1f}°]  "
              f"(span {roll.max() - roll.min():.1f}°)")

    # 4. world-frame axis consistency (same physical axis)
    cosang = float(np.clip(np.dot(world_axes["ctrl"], world_axes["obs"]), -1, 1))
    ang_between = float(np.degrees(np.arccos(abs(cosang))))
    print(f"  ctrl-vs-obs world axis: {ang_between:.1f}° apart "
          f"({'anti' if cosang < 0 else ''}parallel)")

    # plot (same layout as FB3's)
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
    fig.suptitle(f"{label} static contact-pose check — sweep axes & roll range",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(f"{out_dir}/static_check.png", dpi=110)
    plt.close(fig)

    out = dict(
        bag=cfg["bag"], take=cfg["static_take"],
        hold_end_s=round(t_hold_end, 2),
        hold_rel_pose_quat_xyzw=[round(float(x), 6) for x in q_hold_rel],
        hold_rel_pos_m=[round(float(x), 5) for x in p_hold_rel],
        hold_spread_mean_deg=round(float(np.mean(dev_hold)), 3),
        hold_vs_dynamic_contact_deg={"own": round(off_rot, 2)},
        hold_vs_dynamic_contact_mm={"own": round(float(off_pos), 1)},
        axis_body={n: [round(float(x), 4) for x in a]
                   for n, a in axes_body.items()},
        axis_concentration={n: round(c, 4) for n, c in conc.items()},
        roll_range_deg={n: [round(v[0], 1), round(v[1], 1)]
                        for n, v in rng_deg.items()},
        world_axis_angle_deg=round(ang_between, 2),
    )
    with open(f"{out_dir}/static_check.json", "w") as f:
        json.dump(out, f, indent=1)
    print(f"  outputs -> {out_dir}/static_check.png, static_check.json")
    return out


def compare():
    """Cross-session reads: obs-plate axis collapse across participants,
    ctrl-plate axis repeatability across donnings, and static-C rotation
    offsets between donnings."""
    srcs = {"FB3": FB3_JSON,
            **{lbl: f"{QC_ROOT}/{os.path.basename(cfg['bag'])}"
                    f"/static_check.json"
               for lbl, cfg in SESSIONS.items()}}
    js = {k: json.load(open(p)) for k, p in srcs.items() if os.path.exists(p)}
    subj = {"FB3": "fb0708",
            **{lbl: cfg["subject"] for lbl, cfg in SESSIONS.items()}}

    def axang(a, b):
        c = abs(float(np.clip(np.dot(a, b), -1, 1)))
        return float(np.degrees(np.arccos(c)))

    print("\n=== ctrl-plate swept axis across donnings (same person) ===")
    keys = list(js)
    for i in range(len(keys)):
        for j2 in range(i + 1, len(keys)):
            a = np.array(js[keys[i]]["axis_body"]["ctrl"])
            b = np.array(js[keys[j2]]["axis_body"]["ctrl"])
            print(f"  {keys[i]} vs {keys[j2]}: {axang(a, b):5.1f}°")

    print("\n=== obs-plate swept axis across PARTICIPANTS (collapse test) ===")
    for i in range(len(keys)):
        for j2 in range(i + 1, len(keys)):
            a = np.array(js[keys[i]]["axis_body"]["obs"])
            b = np.array(js[keys[j2]]["axis_body"]["obs"])
            print(f"  {subj[keys[i]]:7s} vs {subj[keys[j2]]:7s}: "
                  f"{axang(a, b):5.1f}°")

    print("\n=== static-C donning offsets (hold rel pose) ===")
    for i in range(len(keys)):
        for j2 in range(i + 1, len(keys)):
            qa = np.array(js[keys[i]]["hold_rel_pose_quat_xyzw"])
            qb = np.array(js[keys[j2]]["hold_rel_pose_quat_xyzw"])
            pa = np.array(js[keys[i]]["hold_rel_pos_m"])
            pb = np.array(js[keys[j2]]["hold_rel_pos_m"])
            print(f"  {keys[i]}({subj[keys[i]]}) vs {keys[j2]}({subj[keys[j2]]}): "
                  f"{quat_angle_deg(qa, qb):5.1f}°  "
                  f"{np.linalg.norm(pa - pb) * 1e3:5.1f} mm")

    print("\n=== roll-range task-tolerance data (obs participant) ===")
    for k2, j3 in js.items():
        r = j3["roll_range_deg"]["obs"]
        print(f"  {subj[k2]:7s}: [{r[0]:+.1f}°, {r[1]:+.1f}°] span {r[1]-r[0]:.1f}°")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for lbl in (args or ["FB4", "FB5"]):
        analyze_static(lbl)
    if "--compare" in sys.argv or not args:
        compare()
