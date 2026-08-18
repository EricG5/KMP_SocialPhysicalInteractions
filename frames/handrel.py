"""Stage 2 frames — input reuse + live hand-relative output transform.

The ``interaction_origin`` INPUT frame is already applied by ``build_trajectories``
(head-anchored, yaw-only, frozen at onset — Invariant 8), so there is nothing to
build for the input frame; this module only slices it out as the reactive query.

The OUTPUT side is the real work, and the two variants differ only here:

* **Variant A (baseline):** output = baton pose **absolute** in the origin frame =
  dims 0:6 of the demo. No transform.
* **Variant B (candidate):** output = baton pose in the **live receiver-hand frame
  H(t), re-anchored every timestep** (Invariant 4 — NOT frozen at onset). The KMP
  learns ``rel(t) = H(t)⁻¹ ∘ baton(t)``; at prediction the command is rebuilt as
  ``baton(t) = H(t) ∘ rel_pred(t)`` using the *live* hand pose from the test demo.

A pose here is a 6D ``[pos(3) | rotvec(3)]`` column, and a trajectory is ``(6, T)``.
Demos / predictions are ``(12, T)`` = ``[baton6 | obs6]`` (obs = Receiver_Hand).
All ops are vectorised over T via ``scipy`` Rotation.
"""

from __future__ import annotations

import numpy as np
from scipy.spatial.transform import Rotation as R

# --- 12D layout slices --------------------------------------------------------
BATON = slice(0, 6)
BATON_POS, BATON_ROT = slice(0, 3), slice(3, 6)
OBS = slice(6, 12)
OBS_POS, OBS_ROT = slice(6, 9), slice(9, 12)


# --- pose helpers (operate on (6, T) = [pos | rotvec]) ------------------------
def _split(pose6: np.ndarray):
    pose6 = np.asarray(pose6, dtype=float)
    return pose6[0:3], R.from_rotvec(pose6[3:6].T)  # (3,T), Rotation[T]


def _join(pos: np.ndarray, rot: R) -> np.ndarray:
    return np.vstack([pos, rot.as_rotvec().T])  # (6, T)


def baton_to_handrel(baton6: np.ndarray, obs6: np.ndarray) -> np.ndarray:
    """``rel(t) = H(t)⁻¹ ∘ baton(t)`` — express the baton in the live hand frame.

    H(t) is the observed Receiver_Hand pose at step t (re-anchored every step).
    """
    p_b, R_b = _split(baton6)
    p_h, R_h = _split(obs6)
    R_h_inv = R_h.inv()
    p_rel = R_h_inv.apply((p_b - p_h).T).T           # (3, T)
    R_rel = R_h_inv * R_b
    return _join(p_rel, R_rel)


def handrel_to_baton(rel6: np.ndarray, obs6: np.ndarray) -> np.ndarray:
    """``baton(t) = H(t) ∘ rel(t)`` — rebuild the absolute baton from the live hand.

    Inverse of :func:`baton_to_handrel`. ``obs6`` is the live hand pose at command
    time (from the test demo), so a frozen-at-onset hand would give a different
    (wrong) result — that is the whole point of Invariant 4.
    """
    p_rel, R_rel = _split(rel6)
    p_h, R_h = _split(obs6)
    p_b = R_h.apply(p_rel.T).T + p_h                 # (3, T)
    R_b = R_h * R_rel
    return _join(p_b, R_b)


# --- variant input/output adapters -------------------------------------------
def variant_a_input(demo12: np.ndarray) -> np.ndarray:
    """Reactive query for Variant A: observed hand **position** only (3, T)."""
    return np.asarray(demo12, dtype=float)[OBS_POS]


def relational_input(demo12: np.ndarray) -> np.ndarray:
    """Reactive query for the RELATIONAL / inter-fist encoding (arm B of the
    cross-user scaling study, notes/CROSS_USER_SCALING_PLAN.md): the observed
    fist **relative to the controlled fist**, i.e. the separation vector
    ``p_obs − p_ctrl`` in the origin frame, ``(3, T)``.

    Person-invariance rationale: the offset-decomposition (Test 1) found the
    dominant cross-user footprint on the OBSERVED-fist channel is a whole-
    trajectory TRANSLATION (fb0710: 75 mm) — where a body places its fist in the
    head-anchored origin. That absolute offset **cancels in the difference**, and
    contact → ~0 separation for every body, pinning the endpoint person-
    invariantly (exactly where the stature outliers miss).

    FEEDBACK LAW (adopt deliberately, not a defect — CLAUDE.md CURRENT FOCUS):
    the controlled term is the robot's own pose, so the input depends on the
    current EE — appropriate for reactive control. Deployment-realizable
    (observed from the tracker, controlled from robot FK). Offline it uses the
    demo's true controlled trajectory, mirroring how Variant B already uses the
    live test observed pose to reconstruct its output.
    """
    d = np.asarray(demo12, dtype=float)
    return d[OBS_POS] - d[BATON_POS]          # (3, T) separation, origin frame


def variant_b_input(demo12: np.ndarray) -> np.ndarray:
    """Reactive query for Variant B: hand **pose** (pos + orientation), (6, T).

    Adds wrist orientation to the input so grasp reacts to it (DEVELOPMENT_PLAN
    Stage 2) rather than only being carried by the output transform.
    """
    return np.asarray(demo12, dtype=float)[OBS]


def variant_a_target(demo12: np.ndarray) -> np.ndarray:
    """Variant A learning target: absolute baton pose (6, T). No transform."""
    return np.asarray(demo12, dtype=float)[BATON]


def variant_b_target(demo12: np.ndarray) -> np.ndarray:
    """Variant B learning target: baton in the live hand frame (6, T)."""
    demo12 = np.asarray(demo12, dtype=float)
    return baton_to_handrel(demo12[BATON], demo12[OBS])


# --- reconstruct a (12, T) prediction for scoring ----------------------------
def assemble_variant_a(baton6_pred: np.ndarray, test_demo12: np.ndarray) -> np.ndarray:
    """Variant A: predicted absolute baton + the test demo's true observed channel."""
    out = np.array(test_demo12, dtype=float, copy=True)
    out[BATON] = baton6_pred
    return out


def assemble_variant_b(rel6_pred: np.ndarray, test_demo12: np.ndarray) -> np.ndarray:
    """Variant B: rebuild absolute baton from predicted rel + the live test hand,
    then attach the test demo's true observed channel (for scoring)."""
    test_demo12 = np.asarray(test_demo12, dtype=float)
    baton6 = handrel_to_baton(rel6_pred, test_demo12[OBS])
    out = np.array(test_demo12, copy=True)
    out[BATON] = baton6
    return out
