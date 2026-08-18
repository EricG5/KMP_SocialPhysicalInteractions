"""Track-C frames validation — gates training on ``dataset_fistbump``.

The fist-bump orientation verdict inherits the reframe code path that carries
the known ~25° rotation-parity bug class (CLAUDE.md "Do regardless"), so the
fresh ``interaction_origin`` implementation in ``experiments.dataset_fistbump``
must pass these BEFORE any Variant B orientation number is read:

  1. Yaw-cancellation semantics: a fist placed 1 m along the head's yawed
     forward axis lands at (1, 0, z) in the origin frame, for any head yaw.
  2. Rigid-world-motion invariance: a global yaw + horizontal translation of
     ALL world streams leaves the reframed demo unchanged (the stance-shift
     class the origin exists to cancel). NOTE (measured 2026-07-08): the
     ``legacy_euler`` yaw is only exactly additive under global yaw for an
     UNTILTED head; with head tilt the extracted yaw couples to pitch/roll
     (~2° dev at 15° tilt, ~8° at 30°). This is a property of the production
     convention (parity-confirmed), kept for invariant compliance. On the
     pilot bags it is negligible: onset head tilt ≤ 5°, legacy-vs-projected
     yaw difference ≤ 0.01° on every take. Re-measure if a future capture has
     heads far from upright; ``projected_forward`` is the robust alternative.
     Re-measured 2026-07-08 on FB_2026_07_08 (onset head tilt 13–15°, the new
     subject's habit): legacy-vs-projected yaw ≤ 0.29°, cross-take spread
     0.28° ≈ 4 mm at the fist lever arm — still negligible vs σ_within
     (3–5°), so ``legacy_euler`` remains valid for this capture too.
  3. Round-trip exactness: rebase → inverse rebase recovers the world stream.
  4. PARITY vs the production reframe: same synthetic streams through
     ``process.rebase_to_observed_head_floor_yaw_quat`` (scalar-FIRST quats)
     and through our scalar-last path must agree to numerical precision.
  5. Data-level check on the real bags: the S1→S2 observed-fist onset-position
     offset (stance shift) shrinks in the origin frame vs the world frame.

The live-H(t) output machinery is validated separately by
``experiments.validate_frames`` (unchanged, reused as-is).

Run: ``python3 -m experiments.validate_frames_fistbump``.
"""

from __future__ import annotations

import importlib.util

import numpy as np
from scipy.spatial.transform import Rotation as R

from experiments.dataset_fistbump import (
    interaction_origin, rebase_stream, load_fistbump, split_by_session,
)

PROCESS_PY = "/home/eric/Devel/intprim_py3/dev/util/process.py"


def _check(name, ok):
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    return ok


def _rand_stream(rng, T):
    pos = rng.standard_normal((T, 3)) * 0.4 + np.array([0.5, 0.2, 1.1])
    quat = R.random(T, random_state=rng).as_quat()      # scalar-last
    return pos, quat


def _apply_world(pos, quat, yaw, txy):
    """Rigid world motion: global yaw about +Z then horizontal translation."""
    G = R.from_euler("z", yaw)
    pos2 = G.apply(pos) + np.array([txy[0], txy[1], 0.0])
    quat2 = (G * R.from_quat(quat)).as_quat()
    return pos2, quat2


def main() -> int:
    rng = np.random.default_rng(7)
    T = 50
    ok = True

    # --- 1. yaw-cancellation semantics ----------------------------------------
    errs = []
    for yaw in np.linspace(-np.pi, np.pi, 13):
        head_p = np.array([0.3, -0.2, 1.6])
        head_q = R.from_euler("z", yaw).as_quat()
        fist_world = head_p + R.from_euler("z", yaw).apply([1.0, 0.0, -0.4])
        p0, R_base = interaction_origin(head_p, head_q)
        p_r, _ = rebase_stream(fist_world[None, :], head_q[None, :], p0, R_base)
        errs.append(np.abs(p_r[0] - [1.0, 0.0, 1.2]).max())
    ok &= _check(f"yaw cancellation (max dev {max(errs):.1e} m)", max(errs) < 1e-12)

    # --- 2. rigid-world-motion invariance -------------------------------------
    # 2a: EXACT for untilted heads (arbitrary yaw), any body poses.
    # 2b: BOUNDED for realistic head tilt (≤ 6°, the pilot regime) — the
    #     legacy_euler tilt-coupling makes exact invariance unattainable; see
    #     module docstring.
    cp, cq = _rand_stream(rng, T)
    # tilt≤6° bounds: ~0.25° yaw coupling × ~1.5 m synthetic lever arm ≈ 5 mm.
    # (Real pilot data measures ≤ 0.01° / sub-0.2 mm — the docstring numbers.)
    for label, tilt_deg, tol_p, tol_r in [("untilted", 0.0, 1e-9, 1e-9),
                                          ("tilt≤6°", 6.0, 6e-3, np.radians(0.25))]:
        hq_head = (R.from_euler("z", rng.uniform(-np.pi, np.pi, T))
                   * R.from_euler("yx", rng.uniform(-np.radians(tilt_deg),
                                                    np.radians(tilt_deg), (T, 2)))
                   ).as_quat()
        hp_head = rng.standard_normal((T, 3)) * 0.3 + np.array([0.0, 0.0, 1.6])
        p0, R_base = interaction_origin(hp_head[0], hq_head[0])
        ref_p, ref_r = rebase_stream(cp, cq, p0, R_base)
        devs_p, devs_r = [], []
        for _ in range(5):
            yaw = rng.uniform(-np.pi, np.pi)
            txy = rng.uniform(-2, 2, size=2)
            hp2, hq2 = _apply_world(hp_head, hq_head, yaw, txy)
            cp2, cq2 = _apply_world(cp, cq, yaw, txy)
            p02, R_base2 = interaction_origin(hp2[0], hq2[0])
            p_r2, r_r2 = rebase_stream(cp2, cq2, p02, R_base2)
            devs_p.append(np.abs(p_r2 - ref_p).max())
            devs_r.append((r_r2 * ref_r.inv()).magnitude().max())
        ok &= _check(f"world yaw+shift invariance, {label} head "
                     f"(pos {max(devs_p):.1e} m, rot {np.degrees(max(devs_r)):.2e}°)",
                     max(devs_p) < tol_p and max(devs_r) < tol_r)
    hp, hq = hp_head, hq_head   # reused by tests 3 and 4

    # --- 3. round-trip exactness ----------------------------------------------
    back_p = ref_p @ R_base.T + p0
    back_r = R.from_matrix(np.einsum("ij,tjk->tik", R_base, ref_r.as_matrix()))
    rt_p = np.abs(back_p - cp).max()
    rt_r = (back_r * R.from_quat(cq).inv()).magnitude().max()
    ok &= _check(f"round-trip rebase (pos {rt_p:.1e} m, rot {np.degrees(rt_r):.1e}°)",
                 rt_p < 1e-12 and rt_r < 1e-9)

    # --- 4. parity vs production reframe (scalar-first path) -------------------
    spec = importlib.util.spec_from_file_location("ip_process", PROCESS_PY)
    ip = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ip)
    op, oq = _rand_stream(rng, T)                       # observed fist
    to_wxyz = lambda q: np.roll(q, 1, axis=1)           # noqa: E731  xyzw→wxyz
    cpos_r, cq_wxyz_r, opos_r, _oq_r = ip.rebase_to_observed_head_floor_yaw_quat(
        cp, to_wxyz(cq), op, to_wxyz(oq),
        controlled_head_positions=np.zeros((T, 3)),     # unused by the outputs we read
        observed_head_positions=hp,
        observed_head_quats=to_wxyz(hq),
    )
    p0m, R_bm = interaction_origin(hp[0], hq[0])
    mine_p, mine_r = rebase_stream(cp, cq, p0m, R_bm)
    par_p = max(np.abs(mine_p - cpos_r).max(), np.abs((op - p0m) @ R_bm - opos_r).max())
    prod_r = R.from_quat(np.roll(cq_wxyz_r, -1, axis=1))   # wxyz→xyzw
    par_r = (mine_r * prod_r.inv()).magnitude().max()
    ok &= _check(f"parity vs production reframe (pos {par_p:.1e} m, "
                 f"rot {np.degrees(par_r):.1e}°)", par_p < 1e-9 and par_r < 1e-9)

    # --- 5. real-data stance-shift cancellation --------------------------------
    # GATE only on same-subject pairs WITH a genuine stance shift to cancel:
    # "origin cancels stance" is a claim about the same body re-placed, and
    # shrinkage is only guaranteed when the world offset is dominated by
    # stance. Same-subject pairs whose world offset is already below the
    # head-anchoring posture-noise floor (measured same-subject origin
    # residuals: 17-29 mm across S1/S2/FB4) have nothing to cancel — the
    # origin re-exposes day-to-day head-to-hand posture variation there,
    # which is genuine input variation, not a frame error. STANCE_MIN_MM
    # separates the two regimes (measured stance shifts: 48-55 mm).
    # Cross-subject pairs are reported as INFO, not gated: the floor tape
    # clamps world onset positions together across subjects (capture
    # invariant 7), while the head-anchored origin re-exposes genuine
    # body-geometry differences — that offset is a dataset property feeding
    # the LOSO expectations, not a frame-correctness signal.
    STANCE_MIN_MM = 40.0
    from experiments.dataset_fistbump import iter_takes, SUBJECT
    demos, meta = load_fistbump()
    by = split_by_session(demos, meta)
    onset_origin = {s: np.array([d[6:9, 0] for d in ds]) for s, ds in by.items()}
    world = {}
    for item in iter_takes():
        if item["qc"].status == "reject":
            continue
        tk, qc = item["tk"], item["qc"]
        i_on = int(np.searchsorted(tk["t"] - tk["t"][0], qc.onset_t))
        world.setdefault(item["session"], []).append(tk["p_obs"][i_on])
    sessions = sorted(onset_origin)
    for i, s1 in enumerate(sessions):
        for s2 in sessions[i + 1:]:
            d_o = (onset_origin[s1].mean(0) - onset_origin[s2].mean(0)) * 1e3
            off_o = np.linalg.norm(d_o)
            off_w = np.linalg.norm(np.array(world[s1]).mean(0)
                                   - np.array(world[s2]).mean(0)) * 1e3
            if SUBJECT[s1] == SUBJECT[s2] and off_w >= STANCE_MIN_MM:
                ok &= _check(f"origin shrinks {s1}→{s2} obs-onset offset "
                             f"(world {off_w:.1f} mm → origin {off_o:.1f} mm)",
                             off_o <= off_w)
            elif SUBJECT[s1] == SUBJECT[s2]:
                print(f"  [info] same-subject {s1}→{s2}: world {off_w:.1f} mm"
                      f" (< stance scale {STANCE_MIN_MM:.0f} mm — nothing to"
                      f" cancel) → origin {off_o:.1f} mm")
            else:
                print(f"  [info] cross-subject {s1}→{s2}: world {off_w:.1f} mm"
                      f" → origin {off_o:.1f} mm  (origin xyz "
                      f"[{d_o[0]:+.0f} {d_o[1]:+.0f} {d_o[2]:+.0f}] mm)")

    print("\nRESULT:", "PASS — track-C origin frame validated"
          if ok else "FAIL — do NOT train on this loader")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
