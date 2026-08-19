"""W8 — the within-D2 FRAME ABLATION featurizer.

**Sibling of :mod:`experiments.features_d2`, which is NOT modified**, so every
shipped D2 number stays reproducible.  This module adds exactly one degree of
freedom to the featurizer: *which frame the model's input and output are
expressed in*.  Everything else — the settle window, the derivative, the hold
policy, the ``tau`` scaling, the orientation channel — is imported from
``features_d2`` rather than re-implemented, so the F1 arm is the shipped
configuration by construction and not by re-derivation.

Why this exists
---------------
Contribution 1 of the write-up is *the commit-relative framing is what enables
cross-user transfer*.  As it stands that claim is **asserted from a different
corpus**: the one within-project number touching it — standoff cancellation
**141.5 -> 36.9 mm** — is a **D1<->D2** comparison, confounded with subjects,
commit rule, coverage, take count and take duration.  **The frame has never been
varied with everything else held fixed.**  This module is what makes that
possible: same corpus, same folds, same gate, same frozen hyperparameters, only
the frame changes.

The three frames
----------------
``commit``  the achieved commit pose, +X the horizontal robot->FIST bearing.
            **The shipped configuration.**  Cancels stance, standoff and bearing
            by construction.
``origin``  floor-projected torso, yaw-only, frozen at the commit instant — the
            retired ``interaction_origin`` construction (track-A invariant 8,
            ARCHITECTURE UPDATE).  Cancels stance only.
``base``    the robot base frame, no per-person normalisation at all — the null.

INPUT AND OUTPUT FRAME ARE INDEPENDENT CHOICES (D2-9 #4)
---------------------------------------------------------
They are varied **separately and explicitly**, never silently together.  The
runner sweeps the full 3x3 grid.  This matters because track C's re-analysis
(§25) localised the entire effect on the **output** side (input-only +14.9 mm,
*hurts*; output-only −24.1 mm) — a result that carries a "the CA reference was
pinned" caveat.  D2's commit is genuinely body-derived, so the grid is the
within-D2 replication that removes the caveat.

Constructing the floor plane
----------------------------
⚑ **The ``origin`` frame is built in MOCAP coordinates and converted once**
(D2-4).  A floor plane constructed in base coordinates passes through the robot:
base **+X** is up here, not +Z.  The registration is recovered per take from the
orientation pair ``R_bm = R_base_body · R_mocap_body⁻¹`` — exact, and gated
against ``meta['up_base']`` and a cross-body round-trip in :func:`check_frames`.

THE VELOCITY CHANNEL IS HELD PHYSICALLY FIXED, AND THAT IS A DECISION
----------------------------------------------------------------------
The closing speed is the rate at which the fist closes on **the achieved commit**
in *every* arm.  ``‖fist − commit‖`` is a scalar invariant of the rigid motion —
rotating or translating the coordinate system does not change it — so treating it
as a frame choice would confound the frame (contribution 1) with the input spec
(contribution 2), which is a separate claim with its own evidence.

The cost is stated rather than hidden: **``base`` is therefore "no positional
normalisation", not "no knowledge of the commit at all".**  The fully-unnormalised
bottom is measured separately via ``vel_frame="own"``, which keys the closing
speed on each frame's own origin, and the runner reports it as a declared
sensitivity on the diagonal.

WHY THE OUTPUT FRAME'S ORIGIN IS LOAD-BEARING (the mechanism to look for)
--------------------------------------------------------------------------
``KMP.predict_mean`` is ``k @ Kinv @ Y``.  As a query leaves support the Gaussian
kernel row ``k -> 0``, so **the prediction decays to the output frame's origin**.
That origin is not a cosmetic choice:

* output ``commit`` -> decays to *zero correction* = **stay at the offer**.  The
  safest available fallback, and identical to the ``hold`` baseline.
* output ``origin`` -> decays to the person's own floor point.
* output ``base``   -> decays to the **robot's own base origin**.

So the commit-relative output frame is not merely a re-parameterisation; it makes
the estimator's off-support failure mode physically sensible.  If the ranking
appears in distance-to-support before it appears in error, this is the mechanism,
and :mod:`experiments.d2_frame_ablation` measures it directly rather than
inferring it.
"""

from __future__ import annotations

import numpy as np
from scipy.spatial.transform import Rotation as R

from experiments.features_d2 import SETTLE_WINDOW, TAU, d2_frame
from frames.commitrel import closing_speed_d2

FRAMES = ("commit", "origin", "base")

# Samples at the head of the segment used to fix an "at commit" quantity.  Same
# window `dataset_d2` uses for `p_fist_at_commit`, so the frames are anchored on
# the same instant and cannot drift apart.
N_ANCHOR = 40


# --------------------------------------------------------------------------- #
# registration recovery                                                        #
# --------------------------------------------------------------------------- #
def registration(seg: dict, body: str = "Observed_Torso", n: int = 200):
    """``(R_bm, t_bm)`` — the mocap->base transform, recovered from ``seg``.

    The loader applies the registration internally but does not export it, and
    re-reading ``takes.json`` for it would be a second source of truth.  Instead
    it is recovered from a body that is streamed in **both** frames::

        R_bm = mean( R_base_body · R_mocap_body⁻¹ )
        t_bm = mean( p_base_body − R_bm · p_mocap_body )

    Exact to machine precision, and verified end to end rather than assumed:
    :func:`check_frames` reproduces ``meta['up_base']`` and round-trips a
    *different* body's position stream through it.  That is the D2-3 standing
    rule — *a loader gate needs one check that exercises the transform end to end
    against an independently-computed quantity* — applied to a transform this
    module reconstructs rather than reads.
    """
    k = slice(None, min(n, len(seg[f"q_{body}"])))
    R_bm = (R.from_quat(seg[f"q_{body}"][k])
            * R.from_quat(seg[f"q_mocap_{body}"][k]).inv()).mean()
    t_bm = np.mean(seg[f"p_{body}"][k] - R_bm.apply(seg[f"p_mocap_{body}"][k]),
                   axis=0)
    return R_bm, t_bm


# --------------------------------------------------------------------------- #
# the three frames — each returns (p0, R) with the basis as COLUMNS, matching   #
# `rebase_stream`'s  p' = Rᵀ (p − p0)  convention used everywhere in this repo. #
# --------------------------------------------------------------------------- #
def frame_origin(seg: dict, m: dict):
    """``(p0, R)`` for the retired ``interaction_origin`` construction.

    Floor-projected torso position, yaw-only rotation, **frozen at the commit
    instant** — the observed agent's own stance frame.  Built in mocap
    coordinates (+Z up, floor at z = 0) and converted once.

    Cancels **stance** — where the person stands and which way they face — and
    nothing else.  Where the fist sits relative to the body, and how far the
    person is from the robot, both survive into the coordinates.

    ⚑ Scope note, measured on this corpus: between-subject torso yaw spans only
    ~7° and within-subject sd is 2–3°, so the *yaw* half of this construction has
    almost nothing to cancel on D2.  What separates ``origin`` from ``base`` here
    is overwhelmingly the floor-position anchoring.  **W8 therefore does not
    close open item 23 (facing/yaw cancellation), which stays untested.**
    """
    R_bm, t_bm = registration(seg)
    k = slice(None, min(N_ANCHOR, len(seg["p_mocap_Observed_Torso"])))

    p_mocap = seg["p_mocap_Observed_Torso"][k].mean(axis=0)
    p0_mocap = np.array([p_mocap[0], p_mocap[1], 0.0])       # floor projection

    x_ax = R.from_quat(seg["q_mocap_Observed_Torso"][k]).mean().apply([1, 0, 0])
    yaw = np.arctan2(x_ax[1], x_ax[0])                       # yaw ONLY
    R_mocap = R.from_euler("z", yaw).as_matrix()

    return R_bm.apply(p0_mocap) + t_bm, R_bm.as_matrix() @ R_mocap


def frame_base(seg: dict, m: dict):
    """``(p0, R)`` for the robot base frame — the null. No normalisation."""
    return np.zeros(3), np.eye(3)


def build_frame(name: str, seg: dict, m: dict, window: str = SETTLE_WINDOW):
    """``(p0, R, info)`` for one of :data:`FRAMES`.

    ``commit`` delegates to :func:`features_d2.d2_frame` rather than
    re-implementing it, so the F1 arm **is** the shipped frame — not a copy that
    could drift from it.
    """
    if name == "commit":
        p0, Rf, info = d2_frame(m, window)
        return p0, Rf, dict(info, frame=name)
    if name == "origin":
        p0, Rf = frame_origin(seg, m)
    elif name == "base":
        p0, Rf = frame_base(seg, m)
    else:
        raise ValueError(f"frame must be one of {FRAMES}, got {name!r}")
    return p0, Rf, dict(frame=name)


def to_base(p_framed: np.ndarray, p0: np.ndarray, R_f: np.ndarray) -> np.ndarray:
    """``(3,T)`` in frame ``(p0, R_f)`` -> ``(3,T)`` in the robot base frame.

    Inverse of ``p' = R_fᵀ (p − p0)``.  **Every arm is un-framed through this
    before it is scored**, so RMSE, ``frac_err``, ``on-face %`` and the contact
    decomposition are computed on identical physical quantities regardless of the
    frame the model was fitted in.  Scoring an arm in its own frame would make
    ``frac_err`` incomparable — its denominator is the commit-and-hold null,
    which is only "predict zero" in the commit frame.
    """
    return (np.asarray(p_framed, float).T @ R_f.T + p0).T


# --------------------------------------------------------------------------- #
# the framed featurizer                                                        #
# --------------------------------------------------------------------------- #
def featurize_take_framed(seg: dict, m: dict, *, in_frame: str = "commit",
                          out_frame: str = "commit", vel_frame: str = "commit",
                          with_commit_dims: bool = False,
                          window: str = SETTLE_WINDOW, tau: float = TAU):
    """One take -> ``dict(X, Y, ...)`` with input and output in chosen frames.

    ``X`` rows ``0:3`` the fist position in ``in_frame``, row ``3`` the scaled
    closing speed; ``Y`` rows ``0:3`` the EE position in ``out_frame``, rows
    ``3:6`` the orientation correction.

    ``with_commit_dims`` (the **F2b** arm) appends the achieved commit pose,
    expressed in ``in_frame``, as three further input dimensions.  Within a take
    they are constant, so this hands the model *the commit as information*
    without giving it the commit as a *frame* — which is exactly what separates
    "the frame change is what matters" from "the commit pose is the right
    conditioning variable".  The second is the more precise and more defensible
    claim, so it is worth being able to tell them apart.

    ``vel_frame``:
      ``"commit"`` (default) — closing speed on ``‖fist − commit‖``, physically
      identical in every arm.  See the module docstring for why this is held
      fixed rather than varied.
      ``"own"`` — closing speed on the fist's distance to ``in_frame``'s own
      origin.  The declared sensitivity.  Note that under ``origin`` this is an
      *opening* rate: the fist moves away from the person's own floor point.

    The orientation rows are the body-frame delta from the achieved commit
    attitude and are **frame-independent by construction**, so they are carried
    unchanged.  That channel is a stereotyped profile (§61) and is not gated.
    """
    p0_i, R_i, info_i = build_frame(in_frame, seg, m, window)
    p0_o, R_o, info_o = build_frame(out_frame, seg, m, window)
    p0_c, _, _ = build_frame("commit", seg, m, window)

    p_obs = np.asarray(seg["p_obs"], float)
    p_ctrl = np.asarray(seg["p_ctrl"], float)

    x_in = (p_obs - p0_i) @ R_i                                    # (T,3)
    y_out = (p_ctrl - p0_o) @ R_o                                  # (T,3)

    # orientation correction — unchanged from `features_d2.featurize_take`
    from experiments.dataset_fistbump import rotvec_canonical
    R_ee = R.from_quat(seg["q_ctrl"])
    n_set = min(int(m["achieved_commit"][window]["n_samples"]), len(seg["q_ctrl"]))
    r_corr = rotvec_canonical(R_ee[:max(n_set, 1)].mean().inv() * R_ee)

    # Velocity channel.  ``commit`` differentiates ``fist − commit`` in BASE
    # coordinates: ‖fist − commit‖ is invariant under the rigid change of frame,
    # so the resulting scalar is identical however the positions are written.
    if vel_frame == "commit":
        sep_c = p_obs - p0_c
    elif vel_frame == "own":
        sep_c = x_in
    else:
        raise ValueError(f"vel_frame must be 'commit' or 'own', got {vel_frame!r}")
    v_close = closing_speed_d2(sep_c.T, seg["t_native"])            # (T,)

    rows = [x_in.T, tau * v_close[None, :]]
    if with_commit_dims:
        c_in = (p0_c - p0_i) @ R_i                                 # (3,)
        rows.append(np.repeat(c_in[:, None], x_in.shape[0], axis=1))

    return dict(
        X=np.vstack(rows),                                         # (4 or 7, T)
        Y=np.vstack([y_out.T, r_corr.T]),                          # (6, T)
        t_rel=np.asarray(seg["t_rel"], float),
        t_native=np.asarray(seg["t_native"], float),
        sep_norm=np.linalg.norm(p_obs - p0_c, axis=1),   # ALWAYS to the commit:
        closing_mps=v_close,                            # the windows must match
        p0=p0_o, R_base=R_o,                            # un-framing = the OUTPUT
        p0_in=p0_i, R_in=R_i, commit_base=p0_c,
        frame=dict(input=info_i, output=info_o, vel_frame=vel_frame,
                   with_commit_dims=bool(with_commit_dims)))


def check_frames(seg: dict, m: dict) -> dict:
    """End-to-end gate on the frame machinery.  **Fails loudly.**

    Four independent checks, each exercising a transform against a quantity
    computed some other way — counts and shapes are blind to geometry, which is
    the lesson that cost this project a 1.47 m registration error that passed
    every other check.

    1. the recovered registration reproduces ``meta['up_base']``;
    2. it round-trips a **different** body's position stream (Hand, not Torso);
    3. every frame is orthonormal and right-handed;
    4. ⚑ **the round trip is the real check** — un-framing the output of every
       (in, out) pair returns the EE's base-frame position to sub-micron.  This is
       what licenses comparing arms: if un-framing is exact, RMSE differences
       between arms are model differences, not coordinate differences.
    """
    R_bm, t_bm = registration(seg)
    out = {"up_base_err": float(np.linalg.norm(
        R_bm.apply([0, 0, 1]) - m["up_base"]))}
    out["cross_body_roundtrip_um"] = float(np.max(np.linalg.norm(
        R_bm.apply(seg["p_mocap_Observed_Hand"]) + t_bm
        - seg["p_Observed_Hand"], axis=1)) * 1e6)

    orth, rt = [], []
    for f in FRAMES:
        _, Rf, _ = build_frame(f, seg, m)
        orth.append(float(np.max(np.abs(Rf.T @ Rf - np.eye(3)))))
        orth.append(float(abs(np.linalg.det(Rf) - 1.0)))
    for fi in FRAMES:
        for fo in FRAMES:
            g = featurize_take_framed(seg, m, in_frame=fi, out_frame=fo)
            rt.append(float(np.max(np.linalg.norm(
                to_base(g["Y"][:3], g["p0"], g["R_base"])
                - np.asarray(seg["p_ctrl"], float).T, axis=0)) * 1e6))
    out["max_orthonormality_err"] = float(max(orth))
    out["max_unframe_roundtrip_um"] = float(max(rt))

    assert out["up_base_err"] < 1e-9, out
    assert out["cross_body_roundtrip_um"] < 1.0, out
    assert out["max_orthonormality_err"] < 1e-9, out
    assert out["max_unframe_roundtrip_um"] < 1.0, out
    return out
