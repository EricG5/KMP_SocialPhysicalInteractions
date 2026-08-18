"""Commit-relative frames validation — gates everything downstream (Phase 1).

Sibling of ``experiments.validate_frames_fistbump``. Frozen spec:
``notes/COMMIT_RELATIVE_PLAN.md``. Nothing in the commit-relative study runs
until this passes.

Five checks:

  1. **Frame semantics.** With the offer at ``a`` and the observed fist on a
     bearing ``b``, the observed fist lands on the frame's +X axis at its
     horizontal separation, at height ``z_obs − z_a``, for any bearing. Stance,
     standoff and yaw cancel by construction — this is the property the frame
     exists for, and unlike the head origin it is defined by interaction
     geometry, not anthropometry.
  2. **Rigid-world-motion invariance.** A global yaw + horizontal translation of
     ALL world streams leaves the K-frame demo unchanged — EXACTLY, with no
     tilt-coupling caveat, because the frame is built from gravity and a
     horizontal bearing rather than from ``legacy_euler`` head yaw. (Contrast
     ``validate_frames_fistbump`` check 2, which is only bounded for tilted
     heads.) Also invariant under a global *vertical* shift of the fists, which
     the floor-projected head origin is not.
  3. **Round-trip exactness** of the reframe.
  4. **PARITY** — arm A regenerated through the sibling loader's single code
     path reproduces ``dataset_fistbump.load_fistbump`` to float precision, on
     all 98 real demos. This is what licenses treating A/W/K as one experiment.
  5. **Metric invariance** — position RMSE and geodesic orientation error are
     identical whether a prediction is scored in world, origin or commit frame.
     This is what licenses comparing arms scored in different frames against the
     frozen §19/§22 thresholds.

Run: ``python3 -m experiments.validate_frames_commitrel``
"""

from __future__ import annotations

import numpy as np
from scipy.spatial.transform import Rotation as R

from eval.score import score_prediction_fullrot, score_correction
from frames.commitrel import (WORLD_FRAME, commit_anchor, commit_frame,
                              assemble12, unframe_positions)
from experiments.dataset_fistbump import load_fistbump
from experiments.dataset_fistbump_commitrel import load_commitrel, demos_in_frame


def _check(name, ok):
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    return ok


def _rand_seg(rng, T):
    return dict(
        p_ctrl=rng.standard_normal((T, 3)) * 0.3 + np.array([0.2, 0.0, 1.2]),
        q_ctrl=R.random(T, random_state=rng).as_quat(),
        p_obs=rng.standard_normal((T, 3)) * 0.3 + np.array([0.9, 0.1, 1.2]),
        q_obs=R.random(T, random_state=rng).as_quat(),
    )


def _apply_world(pos, quat, yaw, txy, dz=0.0):
    G = R.from_euler("z", yaw)
    return (G.apply(pos) + np.array([txy[0], txy[1], dz]),
            (G * R.from_quat(quat)).as_quat())


def main() -> int:
    rng = np.random.default_rng(11)
    T = 40
    ok = True

    # --- 1. frame semantics ---------------------------------------------------
    errs = []
    for bearing in np.linspace(-np.pi, np.pi, 13):
        a = np.array([0.4, -0.3, 1.15])
        sep_h, dz = 0.85, 0.12
        p_obs = a + np.array([sep_h * np.cos(bearing), sep_h * np.sin(bearing), dz])
        p0, R_base = commit_frame(a, p_obs)
        from experiments.dataset_fistbump import rebase_stream
        p_r, _ = rebase_stream(p_obs[None, :], R.identity().as_quat()[None, :],
                               p0, R_base)
        errs.append(np.abs(p_r[0] - [sep_h, 0.0, dz]).max())
    ok &= _check(f"bearing/gravity frame semantics (max dev {max(errs):.1e} m)",
                 max(errs) < 1e-12)

    # --- 2. rigid-world-motion invariance (EXACT, incl. vertical shift) -------
    seg = _rand_seg(rng, T)
    t = np.arange(T + 20) / 240.0
    pc_full = np.vstack([np.repeat(seg["p_ctrl"][:1], 20, axis=0), seg["p_ctrl"]])
    a0, _ = commit_anchor(pc_full, t, 20)
    ref = assemble12(seg, *commit_frame(a0, seg["p_obs"][0]))
    devs_p, devs_r = [], []
    for _ in range(6):
        yaw, txy, dz = rng.uniform(-np.pi, np.pi), rng.uniform(-2, 2, 2), rng.uniform(-0.5, 0.5)
        s2 = dict(zip(("p_ctrl", "q_ctrl"),
                      _apply_world(seg["p_ctrl"], seg["q_ctrl"], yaw, txy, dz)))
        s2.update(zip(("p_obs", "q_obs"),
                      _apply_world(seg["p_obs"], seg["q_obs"], yaw, txy, dz)))
        pc2 = np.vstack([np.repeat(s2["p_ctrl"][:1], 20, axis=0), s2["p_ctrl"]])
        a2, _ = commit_anchor(pc2, t, 20)
        got = assemble12(s2, *commit_frame(a2, s2["p_obs"][0]))
        devs_p.append(np.abs(got[[0, 1, 2, 6, 7, 8]] - ref[[0, 1, 2, 6, 7, 8]]).max())
        devs_r.append(np.abs(got[[3, 4, 5, 9, 10, 11]] - ref[[3, 4, 5, 9, 10, 11]]).max())
    ok &= _check(f"world yaw+shift+lift invariance, EXACT "
                 f"(pos {max(devs_p):.1e} m, rotvec {max(devs_r):.1e} rad)",
                 max(devs_p) < 1e-9 and max(devs_r) < 1e-9)

    # --- 3. round-trip exactness ----------------------------------------------
    p0, R_base = commit_frame(a0, seg["p_obs"][0])
    rt = np.abs(unframe_positions(ref[6:9], p0, R_base) - seg["p_obs"].T).max()
    ok &= _check(f"round-trip reframe (pos {rt:.1e} m)", rt < 1e-12)

    # --- 4. PARITY: arm A through the sibling path == load_fistbump -----------
    demos_ref, meta_ref = load_fistbump()
    segs, meta = load_commitrel()
    ok &= _check(f"loader parity: same demo count ({len(demos_ref)} vs {len(segs)})",
                 len(demos_ref) == len(segs))
    ok &= _check("loader parity: same (session, take) order",
                 all((a["session"], a["take"]) == (b["session"], b["take"])
                     for a, b in zip(meta_ref, meta)))
    demos_a = demos_in_frame(segs, meta, "A")
    dmax = max(np.abs(x - y).max() for x, y in zip(demos_a, demos_ref))
    ok &= _check(f"arm-A parity vs load_fistbump on {len(demos_a)} real demos "
                 f"(max abs dev {dmax:.2e})", dmax < 1e-12)

    # --- 5. metric invariance across scoring frames ---------------------------
    demos_w = demos_in_frame(segs, meta, "W")
    demos_k = demos_in_frame(segs, meta, "K")
    rng2 = np.random.default_rng(3)
    dev_pos, dev_rot = [], []
    for i in rng2.choice(len(segs), size=12, replace=False):
        # one synthetic "prediction": perturb the controlled channel in WORLD,
        # then carry the SAME physical error through all three frames.
        pert_p = rng2.standard_normal(3) * 0.01
        pert_r = R.from_rotvec(rng2.standard_normal(3) * 0.03)
        s = dict(segs[i])
        s["p_ctrl"] = s["p_ctrl"] + pert_p
        s["q_ctrl"] = (pert_r * R.from_quat(s["q_ctrl"])).as_quat()
        scores = []
        for arm, truth in (("A", demos_a[i]), ("W", demos_w[i]), ("K", demos_k[i])):
            pred = assemble12(s, *meta[i]["frames"][arm])
            scores.append(score_prediction_fullrot(pred, truth))
        dev_pos.append(max(abs(x["pos_rmse_mm"] - scores[0]["pos_rmse_mm"]) for x in scores))
        dev_rot.append(max(abs(x["orient_deg_mean"] - scores[0]["orient_deg_mean"]) for x in scores))
    ok &= _check(f"metric invariance across scoring frames "
                 f"(pos {max(dev_pos):.2e} mm, orient {max(dev_rot):.2e}°)",
                 max(dev_pos) < 1e-6 and max(dev_rot) < 1e-6)

    # score_correction must agree with fullrot on the shared keys
    sc = score_correction(demos_k[0], demos_k[0])
    ok &= _check("score_correction: identity prediction is exact "
                 f"(pos {sc['pos_rmse_mm']:.1e} mm, corr_frac {sc['corr_frac_err']:.1e})",
                 sc["pos_rmse_mm"] < 1e-9 and abs(sc["corr_frac_err"]) < 1e-9)

    # --- anchor diagnostics (reported, not gated) -----------------------------
    nfb = sum(m["anchor_info"]["fallback"] for m in meta)
    wins = np.array([m["anchor_info"]["win_s"] for m in meta])
    spd = np.array([m["anchor_info"]["ca_speed_med"] for m in meta])
    print(f"\n  [info] anchor window: med {np.median(wins):.3f}s "
          f"(min {wins.min():.3f}, max {wins.max():.3f}); fallback {nfb}/{len(meta)}")
    print(f"  [info] CA speed over anchor window: med {np.nanmedian(spd):.4f} m/s, "
          f"p95 {np.nanpercentile(spd, 95):.4f} m/s")

    print("\nRESULT:", "PASS — commit-relative frames validated"
          if ok else "FAIL — do NOT run the study on this loader")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
