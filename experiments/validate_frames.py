"""Stage 2 self-test — verifies the live hand-relative output transform.

Three properties matter and are checked on synthetic (12, T) data:
  1. Round-trip exactness: baton → hand-rel → baton recovers the original pose.
  2. Grasp-invariance: if the baton is rigidly held in the hand (baton = H ∘ const),
     the learned relative pose is constant — the premise Variant B encodes.
  3. Live re-anchoring MATTERS (Invariant 4): with a moving hand, reconstructing a
     constant relative pose from the LIVE hand gives a moving baton, whereas a
     frozen-at-onset hand gives a materially different (wrong) trajectory.

Run: ``python3 -m experiments.validate_frames``.
"""

from __future__ import annotations

import numpy as np
from scipy.spatial.transform import Rotation as R

from frames.handrel import (
    baton_to_handrel, handrel_to_baton, variant_b_target,
    assemble_variant_a, assemble_variant_b, BATON, OBS,
)


def _check(name, ok):
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    return ok


def _random_obs(T, rng):
    """A smoothly moving + rotating hand pose (6, T)."""
    t = np.linspace(0, 1, T)
    pos = np.vstack([0.3 * np.sin(2 * t), 0.2 * t, 1.0 + 0.1 * t])
    rotvec = np.vstack([0.5 * t, 0.3 * np.sin(t), 0.4 * t])
    return np.vstack([pos, rotvec])


def main() -> int:
    rng = np.random.default_rng(1)
    T = 60
    ok = True

    obs6 = _random_obs(T, rng)
    baton6 = np.vstack([rng.standard_normal((3, T)) * 0.1,
                        rng.standard_normal((3, T)) * 0.3])

    # --- 1. round-trip exactness ---------------------------------------------
    rel = baton_to_handrel(baton6, obs6)
    back = handrel_to_baton(rel, obs6)
    # compare via rotation geodesic for the orientation part (rotvec is not unique)
    pos_ok = np.allclose(back[0:3], baton6[0:3], atol=1e-10)
    rot_err = (R.from_rotvec(back[3:6].T) * R.from_rotvec(baton6[3:6].T).inv()).magnitude()
    ok &= _check(f"round-trip baton→rel→baton (pos max {np.abs(back[0:3]-baton6[0:3]).max():.1e}, "
                 f"rot max {np.degrees(rot_err.max()):.1e}°)",
                 pos_ok and rot_err.max() < 1e-8)

    # --- 2. grasp-invariance: rigid hold → constant relative pose -------------
    const_rel = np.array([0.0, 0.0, 0.15, 0.0, 0.0, 0.0])  # baton 15cm along hand-z
    rigid_baton = handrel_to_baton(np.tile(const_rel[:, None], (1, T)), obs6)
    rel_recovered = variant_b_target(np.vstack([rigid_baton, obs6]))
    rel_pos_std = rel_recovered[0:3].std(axis=1).max()
    rel_rot_std = np.degrees(R.from_rotvec(rel_recovered[3:6].T).magnitude().std())
    ok &= _check(f"rigid hold → constant rel (pos std {rel_pos_std:.1e} m, rot std {rel_rot_std:.1e}°)",
                 rel_pos_std < 1e-9 and rel_rot_std < 1e-6)

    # --- 3. live re-anchoring differs from frozen-at-onset (Invariant 4) ------
    live_baton = handrel_to_baton(np.tile(const_rel[:, None], (1, T)), obs6)
    frozen_hand = np.tile(obs6[:, [0]], (1, T))  # freeze H at onset
    frozen_baton = handrel_to_baton(np.tile(const_rel[:, None], (1, T)), frozen_hand)
    spread_mm = np.linalg.norm(live_baton[0:3] - frozen_baton[0:3], axis=0).max() * 1000
    ok &= _check(f"live vs frozen-onset baton differ by {spread_mm:.0f} mm (must be >> 0)",
                 spread_mm > 50.0)

    # --- 4. assemble helpers produce valid (12, T) for scoring ----------------
    demo = np.vstack([baton6, obs6])
    a12 = assemble_variant_a(baton6, demo)
    b12 = assemble_variant_b(rel, demo)
    ok &= _check("assemble_variant_a round-trips baton + keeps obs",
                 np.allclose(a12[BATON], baton6) and np.allclose(a12[OBS], obs6))
    ok &= _check("assemble_variant_b reconstructs baton (pos) + keeps obs",
                 np.allclose(b12[0:3], baton6[0:3], atol=1e-9) and np.allclose(b12[OBS], obs6))

    print("\nRESULT:", "PASS — frame machinery validated" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
