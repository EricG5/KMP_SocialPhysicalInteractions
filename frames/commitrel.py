"""Commit-relative (CA-initial / "offer") frame — track-C re-analysis sibling.

Frozen spec: ``notes/COMMIT_RELATIVE_PLAN.md`` §2.1. **Sibling of
``frames.handrel``; nothing here modifies ``experiments.dataset_fistbump`` or
``eval.score``, so every prior track-C number stays reproducible.**

The idea (Eric, 2026-07-30): the controlled agent's outstretched *offer* already
tells the observed agent roughly where contact will happen, so re-express the
problem relative to that offer and what is left to model is the spatial-temporal
detail of the meet. This is the ``CLAUDE.md`` ARCHITECTURE UPDATE's
commit-relative frame realised on existing data with back-off ``d = 0`` — the
pinned CA start pose is the corpus's crude stand-in for a commit pose.

Frame (robust quantities ONLY)::

    origin = a                                    (settled CA offer position)
    +Z     = [0, 0, 1]                            (gravity)
    +X     = unit( horiz( p_obs[i_on] - a ) )     (CA -> OA horizontal bearing)
    +Y     = Z x X

**The CA fist's own quaternion is deliberately not used.** It carries donning and
the static-C roll bias (kmp_development §20 limitation 3), and §23 measured
relative-orientation variance as 82 % between-person; a frame built on it would
inject that noise into every input sample. The fist's facing stays in the
*output*, where it is scored honestly.

Because the origin sits at the offer, the K-frame arrays need no special
adapters: ``handrel.variant_a_input`` on a K-frame demo already *is* the
separation-from-the-offer vector, and ``handrel.variant_a_target`` already *is*
the correction relative to the offer. Only the velocity-augmented input (§2.2
arm K+v) needs anything new, and it is here.

ANCHOR — revised at freeze time after the Phase-0 pre-check (COMMIT_RELATIVE_PLAN
§1). The frozen QC "launch" index is **not** a pre-contact launch on this corpus:
it fires on the CA raise / postural drift (79 of 98 takes before the approach
onset, and at index 0 on 3 takes that start mid-raise), landing 471 mm from the
CA pose at approach onset. There is no raise-then-launch structure to key on. The
CA instead *holds* the offer (1.82 s median, CA speed 0.01 m/s over the 0.3 s
before onset — genuinely settled) and then moves to the meet during the approach
itself. So the anchor is a short hold window ending at the approach onset.
"""

from __future__ import annotations

import numpy as np

from experiments.dataset_fistbump import rebase_stream, rotvec_canonical

# Frozen anchor constants (COMMIT_RELATIVE_PLAN §1).
HOLD_TOL_M = 0.02      # CA counts as "holding" within this of its onset pose
HOLD_WIN_S = 0.20      # max hold window length ending at the approach onset

# World frame, as a (p0, R_base) pair — the arm-W control.
WORLD_FRAME = (np.zeros(3), np.eye(3))


def commit_anchor(p_ctrl: np.ndarray, t: np.ndarray, i_on: int, *,
                  hold_tol_m: float = HOLD_TOL_M,
                  hold_win_s: float = HOLD_WIN_S):
    """Settled CA offer position from the hold window ending at ``i_on``.

    ``p_ctrl`` / ``t`` are the **whole take** (the hold precedes the training
    segment, which starts at ``i_on``). Returns ``(a, info)`` where ``a`` is the
    (3,) median CA position over the window and ``info`` records the realized
    window length, the CA speed over it, and whether the single-frame fallback
    was used — all reported in the output JSONs per the freeze doc.
    """
    p_ctrl = np.asarray(p_ctrl, dtype=float)
    t = np.asarray(t, dtype=float)
    i_on = int(i_on)

    # walk back while the CA stays within hold_tol_m of its onset pose
    d_back = np.linalg.norm(p_ctrl[:i_on + 1] - p_ctrl[i_on], axis=1)
    j = i_on
    while j > 0 and d_back[j - 1] < hold_tol_m:
        j -= 1
    j = max(j, int(np.searchsorted(t, t[i_on] - hold_win_s)))

    win = slice(j, i_on + 1)
    n = i_on + 1 - j
    if n < 2:                                   # frozen fallback
        return p_ctrl[i_on].copy(), dict(n_samples=1, win_s=0.0,
                                         ca_speed_med=float("nan"),
                                         fallback=True)

    seg = p_ctrl[win]
    dt = np.diff(t[win])
    v = np.linalg.norm(np.diff(seg, axis=0), axis=1) / np.maximum(dt, 1e-9)
    return np.median(seg, axis=0), dict(
        n_samples=int(n), win_s=float(t[i_on] - t[j]),
        ca_speed_med=float(np.median(v)), fallback=False)


def commit_frame(anchor: np.ndarray, p_obs_at_anchor: np.ndarray):
    """``(p0, R_base)`` for the commit-relative frame — the freeze-doc §2.1 spec.

    ``R_base`` holds the frame's basis vectors as COLUMNS, matching
    ``dataset_fistbump.rebase_stream``'s ``p' = R_baseᵀ (p − p0)`` convention.
    Degenerate bearing (the two fists vertically stacked) falls back to world +X;
    it does not occur in this corpus (separation at anchor is ~0.84 m) but the
    guard keeps the frame total.
    """
    a = np.asarray(anchor, dtype=float)
    b = np.asarray(p_obs_at_anchor, dtype=float) - a
    b[2] = 0.0                                   # horizontal bearing only
    n = np.linalg.norm(b)
    x = b / n if n > 1e-6 else np.array([1.0, 0.0, 0.0])
    z = np.array([0.0, 0.0, 1.0])
    y = np.cross(z, x)
    return a.copy(), np.column_stack([x, y, z])


def assemble12(seg: dict, p0: np.ndarray, R_base: np.ndarray) -> np.ndarray:
    """World-frame take segment → ``(12, T)`` demo in the frame ``(p0, R_base)``.

    Layout is the shared handrel one —
    ``[ctrl_pos | ctrl_rotvec | obs_pos | obs_rotvec]`` — so ``frames.handrel``
    adapters, ``eval.loo`` and the scorers all run unchanged.

    ``seg`` carries the world streams ``p_ctrl, q_ctrl, p_obs, q_obs`` (scalar-last
    quats) over the training cut. Reuses ``rebase_stream`` and the mandatory
    near-π ``rotvec_canonical`` branch fix rather than re-implementing either,
    so arm A through this path reproduces ``load_fistbump`` exactly (the Phase-1
    parity gate).
    """
    cp, cr = rebase_stream(seg["p_ctrl"], seg["q_ctrl"], p0, R_base)
    op, orot = rebase_stream(seg["p_obs"], seg["q_obs"], p0, R_base)
    return np.vstack([cp.T, rotvec_canonical(cr).T,
                      op.T, rotvec_canonical(orot).T])


def unframe_positions(pos_framed: np.ndarray, p0: np.ndarray,
                      R_base: np.ndarray) -> np.ndarray:
    """``(3, T)`` positions in frame ``(p0, R_base)`` → world. Inverse of the
    position half of :func:`assemble12`; used by the validation gate to prove
    metric invariance across scoring frames."""
    return (np.asarray(pos_framed, dtype=float).T @ R_base.T + p0).T


# --------------------------------------------------------------- arm K+v input
def closing_speed(demo12_k: np.ndarray, t_seg: np.ndarray) -> np.ndarray:
    """``(1, T)`` closing speed toward the offer, for a **K-frame** demo.

    The frozen model I/O spec (``CLAUDE.md`` ARCHITECTURE UPDATE, "Model I/O
    under the new seam") is *separation vector + closing speed*. In the K frame
    the observed-fist position already **is** the separation from the offer, so
    closing speed is ``−d/dt ‖p_obs_K‖`` (positive = approaching).

    Deliberately measured against the **frozen** offer, not the live CA pose:
    that keeps arms K / K+v leakage-free and non-feedback. The feedback variant
    (separation from the *live* controlled fist) is a different question, already
    partly answered by §22's relational arm B, and it is not what is scored here.

    Reuses ``input_ablation_posvel.stall_aware_velocity`` — the 07-08→07-10 bags
    carry 30–323 ms sender stalls whose post-gap catch-up samples make naive
    finite differences spike, and that repair is already validated.
    """
    from experiments.input_ablation_posvel import stall_aware_velocity
    d = np.asarray(demo12_k, dtype=float)
    sep = d[6:9]                                       # (3, T) separation vector
    v = stall_aware_velocity(sep, np.asarray(t_seg, dtype=float))   # (3, T)
    n = np.linalg.norm(sep, axis=0)
    u = sep / np.maximum(n, 1e-9)                      # unit separation
    return -np.sum(u * v, axis=0)[None, :]             # (1, T), + = closing


def commitrel_posvel_input(demo12_k: np.ndarray, t_seg: np.ndarray, *,
                           tau: float = 0.1) -> np.ndarray:
    """Arm K+v reactive query: ``(4, T)`` = separation vector + closing speed.

    ``tau`` scales m/s into "metres of 100 ms lookahead", matching the existing
    ``input_ablation_posvel`` convention so the kernel width adapts the same way.
    """
    d = np.asarray(demo12_k, dtype=float)
    return np.vstack([d[6:9], tau * closing_speed(d, t_seg)])


# --------------------------------------------------------------------------- #
# D2 (track D2) — ADDITIVE.  Nothing above is modified, so every track-C and D1 #
# number stays reproducible.                                                    #
# --------------------------------------------------------------------------- #
# Two things make D2 need its own frame constructor rather than reusing
# `commit_frame` above:
#
# 1. **Up is not +Z here.**  D2 is expressed in the robot base frame
#    ``lbr_link_0``, where the vertical is base **+X** (measured: mocap +Z maps
#    to [0.9991, -0.0028, -0.0422] in base).  `commit_frame` hardcodes
#    ``z = [0,0,1]``, which in base coordinates is a *horizontal* axis — it would
#    silently build a "yaw" about a horizontal axis, which is the exact trap the
#    COMMIT POSE note flags.  The up vector is therefore explicit here.
#
# 2. **The origin is the achieved commit, not a hold-window anchor.**  D2 records
#    the commit the DMP was sent to and the arm demonstrably holds there
#    (1.1 mm dispersion), so the anchor-walk heuristic `commit_anchor` exists to
#    reconstruct is unnecessary — and would be less accurate than the FK.

def commit_frame_d2(origin: np.ndarray, p_fist: np.ndarray, up: np.ndarray):
    """``(p0, R_base)`` for the D2 model frame (``CLAUDE.md`` D2-4).

    ::

        origin   = commit pose from ACHIEVED FK, at the prop CONTACT FACE
        vertical = `up` (base +X on this corpus; mocap +Z is up)
        +X       = horizontal robot->FIST bearing
        +Y       = up x X

    ``p_fist`` is the observed fist **at commit**, so the frame is constructible
    at deployment the instant the arm arrives — nothing here reads the future.

    **The fist's own orientation is deliberately not used.**  The hand fixture
    carries donning and roll noise, and a frame built on it propagates that into
    every input sample; the fist's facing belongs in the *output*, where it is
    scored honestly.

    ``R_base`` holds the basis as COLUMNS, matching ``rebase_stream``'s
    ``p' = R_baseᵀ (p − p0)`` convention.

    NOTE this is the **model** frame.  It is *not* interchangeable with the
    derivation frame (robot→TORSO bearing, ``L2.u_horiz_mocap``), which is the
    frame ``delta_vec`` lives in and the coverage-metric frame.  Measured
    separation between the two on this corpus: **+9.2° (sd 0.4°)** on D2_01.
    A consumer that assumes one frame throughout mis-attributes the entire
    lateral ladder, which is the corpus's only coverage instrument.
    """
    a = np.asarray(origin, dtype=float)
    z = np.asarray(up, dtype=float)
    z = z / np.linalg.norm(z)
    b = np.asarray(p_fist, dtype=float) - a
    b = b - np.dot(b, z) * z                      # horizontal component only
    n = np.linalg.norm(b)
    if n <= 1e-6:                                 # fist directly above the commit
        b = np.array([1.0, 0.0, 0.0]) - z[0] * z
        n = np.linalg.norm(b)
    x = b / n
    y = np.cross(z, x)
    return a.copy(), np.column_stack([x, y, z])


def bearing_delta_deg(p_fist: np.ndarray, u_torso: np.ndarray,
                      up: np.ndarray, origin=None) -> float:
    """Signed angle (deg) from the robot→TORSO bearing to the robot→FIST bearing.

    Both projected into the horizontal plane defined by ``up``; positive is a
    right-handed rotation about ``up``.  This is the ~7–9° relationship D2-4
    requires be **asserted rather than assumed** — it is what reconciles a δ
    label (derivation frame) against a commit-frame displacement.

    ``origin`` defaults to the robot base origin, which is where the registration
    puts the robot (verified to 2 µm).
    """
    z = np.asarray(up, float)
    z = z / np.linalg.norm(z)
    o = np.zeros(3) if origin is None else np.asarray(origin, float)

    def _h(v):
        v = np.asarray(v, float)
        v = v - np.dot(v, z) * z
        return v / np.linalg.norm(v)

    uf, ut = _h(np.asarray(p_fist, float) - o), _h(u_torso)
    return float(np.degrees(np.arctan2(np.dot(np.cross(ut, uf), z),
                                       np.clip(np.dot(uf, ut), -1.0, 1.0))))


def closing_speed_d2(sep: np.ndarray, t_native: np.ndarray) -> np.ndarray:
    """``(T,)`` closing speed toward the commit, positive = approaching.

    **The stall repair is deliberately NOT applied** (D2-9 #9).  It is a
    D1-legacy fix for a sender defect that is fixed at source: D2's mocap ``dt``
    is 4.167 ms median with a single frame above 20 ms across the entire
    290-segment corpus, against D1's every-take stall.  Applying a repair to a
    clean stream is an unpriced smoother on the channel that carries the timing
    claim — so the raw derivative is taken, and this docstring is the record of
    having checked first.

    Differentiated on ``t_native``, the reconstructed **capture** clock.  Never
    on arrival time: mocap arrival is bursty and yields 70 m/s for a 2.6 m/s hand.
    """
    sep = np.asarray(sep, dtype=float)           # (3, T) or (T, 3)
    if sep.shape[0] != 3:
        sep = sep.T
    t = np.asarray(t_native, dtype=float)
    v = np.gradient(sep, t, axis=1)              # (3, T), true m/s
    n = np.linalg.norm(sep, axis=0)
    u = sep / np.maximum(n, 1e-9)
    return -np.sum(u * v, axis=0)                # + = closing
