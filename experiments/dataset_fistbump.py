"""Export path for the fist-bump captures (track C):
FB_2026_07_07 + FB2_2026_07_07 (pilot, subject "pilot"), FB_2026_07_08
(subject "fb0708", first NEXT_CAPTURE_SESSION-protocol bag),
FB_2026_07_07_Recapture (= session FB4, subject "pilot" re-recorded to the
protocol) and FB_2026_07_09 (= session FB5, subject "fb0709"; five donning
segments after repeated obs-plate falls — see `fistbump_qc_session.SESSIONS`).

Bags → gap-split takes → QC filter (reject drops, warns kept) → training cut
(approach onset → contact, contact-EXCLUSIVE, plateau-entry contact per the
frozen pilot QC definitions) → ``interaction_origin`` reframe → ``(12, T)``
demos in the shared handrel layout::

    [ ctrl_pos(0:3) | ctrl_rotvec(3:6) | obs_pos(6:9) | obs_rotvec(9:12) ]

so ``frames.handrel`` variant adapters and ``eval.loo`` run unchanged
(controlled fist takes the "baton" slot, observed fist the "obs" slot).

Frames: ``interaction_origin`` is built FRESH here (not imported from the
intprim pipeline) from ``Hat_Observed`` at the training-segment onset —
floor-projected position, yaw-only about global +Z with the ``legacy_euler``
convention (``as_euler('zyx')[0]``), frozen for the segment. The construction
is validated by ``experiments.validate_frames_fistbump`` (round-trip +
rigid-world-motion invariance) — do not train on this loader before that
validation passes.

Quaternions from the bags are ROS scalar-last ``(x,y,z,w)`` — scipy's native
order, converted directly with per-take hemisphere continuity. No eBIP helper
(scalar-first) touches this path.

``Hat_Controlled`` is deliberately never read here (QC-only frame, capture
invariant 2).
"""

from __future__ import annotations

import numpy as np
from scipy.spatial.transform import Rotation as R

from experiments.fistbump_qc import (
    read_bag, split_takes, analyze_take, BAGS, T_CTRL, T_OBS, T_HATO,
)
from experiments.fistbump_qc_fb0708 import (
    BAG as BAG_FB3, SESSION as SESSION_FB3, STATIC_TAKE as STATIC_TAKE_FB3,
    BOUNDARY_AFTER_TAKE as BOUNDARY_FB3, fb3_rescore,
)
from experiments.fistbump_qc_session import (
    SESSIONS as PROTO_SESSIONS, rescore_session, subsession_of,
)

# Take numbering is per GROUP (matches the QC manifests/plots): the two pilot
# bags share one counter (S1 t00-03, S2 t04-18); FB3/FB4/FB5 restart at 0.
SESSION_GROUPS = [dict(BAGS), {SESSION_FB3: BAG_FB3}] + [
    {lbl: cfg["bag"]} for lbl, cfg in PROTO_SESSIONS.items()]
# subject = the observed agent (LOSO unit, track-C invariant 9); the
# controlled agent is the same person in every session.
SUBJECT = {"S1": "pilot", "S2": "pilot", SESSION_FB3: "fb0708",
           **{lbl: cfg["subject"] for lbl, cfg in PROTO_SESSIONS.items()}}
STATIC_TAKES = {(SESSION_FB3, STATIC_TAKE_FB3)} | {
    (lbl, cfg["static_take"]) for lbl, cfg in PROTO_SESSIONS.items()}


def _subsession(session: str, take: int) -> str:
    """sigma_within pooling / donning-calibration unit: pilot bags are whole
    sessions; FB3 splits at the marker-fix pause (d_min +15 mm, rel orient
    +11°); FB4/FB5 use the registry's donning segments (FB5: five segments
    from the obs-plate falls)."""
    if session == SESSION_FB3:
        return f"{session}-pre" if take <= BOUNDARY_FB3 else f"{session}-post"
    if session in PROTO_SESSIONS:
        return subsession_of(session, take)
    return session


def iter_takes(sessions=None):
    """Yield per-take dicts across all capture sessions, QC applied.

    Each item: ``{session, subject, subsession, take, qc, tk}`` where ``tk``
    holds the raw world-frame streams (``t, p_ctrl, q_ctrl, p_obs, q_obs,
    p_hat, q_hat``) and ``qc`` is the (session-adapted) TakeQC. Static-check
    takes are skipped (they have no approach/contact and are analyzed by
    ``experiments.static_check_fistbump``). Rejects ARE yielded — callers
    filter on ``qc.status`` — so QC accounting stays in one place.
    """
    for group in SESSION_GROUPS:
        if sessions is not None and not any(s in sessions for s in group):
            continue
        idx = 0
        for session, path in group.items():
            data = read_bag(path)
            gate_t, gate_msgs = data["/start_gate/status"]
            green = np.array([m.get("green", False) for m in gate_msgs])
            for sl in split_takes(data[T_CTRL]["t"]):
                take_no = idx
                idx += 1
                if (session, take_no) in STATIC_TAKES:
                    continue
                if sessions is not None and session not in sessions:
                    continue
                tk = dict(
                    t=data[T_CTRL]["t"][sl],
                    p_ctrl=data[T_CTRL]["p"][sl], q_ctrl=data[T_CTRL]["q"][sl],
                    p_obs=data[T_OBS]["p"][sl], q_obs=data[T_OBS]["q"][sl],
                    p_hat=data[T_HATO]["p"][sl], q_hat=data[T_HATO]["q"][sl],
                )
                qc = analyze_take(session, take_no, tk, gate_t, gate_msgs)
                if session == SESSION_FB3:
                    fb3_rescore(qc, tk, gate_t, green)
                elif session in PROTO_SESSIONS:
                    rescore_session(qc, tk, gate_t, green,
                                    PROTO_SESSIONS[session]["manual_rejects"])
                tempo = (PROTO_SESSIONS.get(session, {})
                         .get("tempo_cells", {}).get(take_no)
                         if session in PROTO_SESSIONS else None)
                yield dict(session=session, subject=SUBJECT[session],
                           subsession=_subsession(session, take_no),
                           take=take_no, tempo=tempo, qc=qc, tk=tk)


# ---------------------------------------------------------------- origin frame
def interaction_origin(hat_obs_pos0: np.ndarray, hat_obs_quat0: np.ndarray,
                       *, floor_z: float = 0.0):
    """Origin anchor ``(p0, R_base)`` from the observed head at segment onset.

    ``hat_obs_quat0`` is scalar-last ``(x,y,z,w)``. Mirrors the pipeline
    construction (`rebase_to_observed_head_floor_yaw_quat`): floor-projected
    head position; yaw-only rotation about global +Z, ``legacy_euler`` mode
    (``as_euler('zyx')[0]``); both frozen at onset.
    """
    p0 = np.array(hat_obs_pos0, dtype=float)
    p0[2] = float(floor_z)
    yaw0 = float(R.from_quat(hat_obs_quat0).as_euler("zyx")[0])
    R_base = R.from_euler("z", yaw0).as_matrix()
    return p0, R_base


def rebase_stream(pos: np.ndarray, quat_xyzw: np.ndarray,
                  p0: np.ndarray, R_base: np.ndarray):
    """Express a ``(T,3)`` position + ``(T,4)`` scalar-last quat stream in the
    origin frame: ``p' = R_baseᵀ (p − p0)``, ``R' = R_baseᵀ R``."""
    pos_r = (np.asarray(pos, dtype=float) - p0) @ R_base   # (T,3) — (p−p0)@R = Rᵀp
    mats = R.from_quat(quat_xyzw).as_matrix()              # (T,3,3)
    mats_r = np.einsum("ji,tjk->tik", R_base, mats)        # R_baseᵀ · R_t
    return pos_r, R.from_matrix(mats_r)


def _alt_branch(r: np.ndarray) -> np.ndarray:
    """The 2π-complement rotvec branch: same rotation, |r'| = 2π − |r|, flipped."""
    n = np.linalg.norm(r, axis=-1, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        f = np.where(n > 1e-9, 1.0 - 2.0 * np.pi / n, 1.0)
    return r * f


def rotvec_canonical(rot: R) -> np.ndarray:
    """Rotation[T] → continuous, cross-demo-consistent rotvec ``(T, 3)``.

    The fist-bump geometry puts both fists near 180° rotations in the origin
    frame, so the principal rotvec branch (|r| ≤ π) is unstable: a track
    wobbling about π jumps between ±π branches (2π discontinuities), and
    different takes land on opposite branches — a pooled GMM/GMR then averages
    a bimodal cloud and the KMP's orientation output is garbage (measured
    2026-07-08: 65–104° errors vs ~5° for quaternion-mean baselines; same
    failure class as the CLAUDE.md ~25° reframe-parity bug).

    Fix, two deterministic steps: (1) per-frame branch unwrap — choose between
    the principal and 2π-complement branch, whichever continues the track;
    (2) one whole-track branch flip so the dominant component of frame 0 is
    non-negative, putting every take of a coherent cluster on the same branch.
    Resulting magnitudes may exceed π — ``from_rotvec`` and all scoring (which
    goes through Rotation) are branch-free, so only the learned representation
    changes.

    Step (2) applies only when the track actually lives in the near-π
    ambiguity zone: ``max|r| > 3π/4`` (branch ambiguity across demos only
    exists near π) AND ``min|r| > π/2`` (a flip maps near-identity frames
    onto the 2π shell, where the rotvec axis is noise — degenerate). Both
    guards are required: calibrated-contact-frame rel streams span
    ~0→1.8 rad and straddle any single frame-0 threshold (measured
    2026-07-08: pilot rel̃ starts 1.30–1.77 rad → mixed flips + shell-mapped
    contact frames → ~120–140° GMR garbage vs ~9° with the flip disabled),
    while every raw absolute/rel stream in this data satisfies both guards,
    so raw behavior is preserved bit-identically (verified: 0 of 111 raw
    streams change decision).
    """
    r = rot.as_rotvec()
    for t in range(1, len(r)):
        a = _alt_branch(r[t])
        if np.linalg.norm(a - r[t - 1]) < np.linalg.norm(r[t] - r[t - 1]):
            r[t] = a
    mags = np.linalg.norm(r, axis=1)
    k = int(np.argmax(np.abs(r[0])))
    if (mags.max() > 3 * np.pi / 4 and mags.min() > np.pi / 2
            and r[0][k] < 0.0):
        r = _alt_branch(r)   # smooth map frame-wise → track stays continuous
    return r


# ---------------------------------------------------------------- loader
def load_fistbump(*, sessions=None, verbose: bool = False,
                  include_reject: bool = False):
    """Load capture sessions → ``(demos, meta)``.

    ``demos``: list of ``(12, T)`` training segments (origin frame, layout
    above). ``meta``: per-demo dicts ``{session, subject, subsession, take,
    status, T, contact_t, onset_t, q_rel_contact}``; rejects are dropped
    unless ``include_reject``. Default = every session (both subjects);
    pass e.g. ``sessions=("S1", "S2")`` for the pilot subject only.
    """
    demos, meta = [], []
    for item in iter_takes(sessions):
        session, take_no, qc, tk = (item["session"], item["take"],
                                    item["qc"], item["tk"])
        if qc.status == "reject" and not include_reject:
            if verbose:
                print(f"  drop {session} t{take_no:02d}: "
                      + "; ".join(qc.reject_reasons))
            continue

        t_rel = tk["t"] - tk["t"][0]
        i_on = int(np.searchsorted(t_rel, qc.onset_t))
        i_c = int(np.searchsorted(t_rel, qc.contact_t))
        seg = slice(i_on, i_c)                        # contact-EXCLUSIVE

        p0, R_base = interaction_origin(              # origin frozen at onset
            tk["p_hat"][i_on], tk["q_hat"][i_on])

        cp, cr = rebase_stream(tk["p_ctrl"][seg], tk["q_ctrl"][seg], p0, R_base)
        op, orot = rebase_stream(tk["p_obs"][seg], tk["q_obs"][seg], p0, R_base)

        demo = np.vstack([cp.T, rotvec_canonical(cr).T,
                          op.T, rotvec_canonical(orot).T])   # (12, T)
        demos.append(demo)
        meta.append(dict(session=session, subject=item["subject"],
                         subsession=item["subsession"], take=take_no,
                         tempo=item["tempo"], status=qc.status, T=demo.shape[1],
                         onset_t=qc.onset_t, contact_t=qc.contact_t,
                         q_rel_contact=qc.q_rel_contact,
                         # raw observed-head z at onset (pre-floor-projection) —
                         # stature proxy for the cross-user scaling study; the
                         # ONLY anthropometric scalar in the corpus (no arm/torso
                         # markers). Legitimate offline covariate, never a runtime
                         # input. See notes/CROSS_USER_SCALING_PLAN.md Test 2.
                         head_height_m=float(tk["p_hat"][i_on][2]),
                         # QC-derived coupling/timing scalars (already computed by
                         # the frozen detectors) exposed as read-only covariates for
                         # the reactive-content audit — same offline-only status as
                         # head_height_m, never runtime inputs. launch_dist_m = the
                         # inter-fist distance at controlled-fist launch (coupling
                         # spot-check); peak_closure_mps = peak observed→controlled
                         # closing speed over the approach; approach_dur_s = onset→
                         # contact meet duration. See experiments/reactive_content.py.
                         launch_dist_m=float(qc.launch_dist_m),
                         peak_closure_mps=float(qc.peak_closure_mps),
                         approach_dur_s=float(qc.approach_dur_s),
                         # world-frame controlled contact pose (at the contact
                         # frame i_c) — the origin-frame demo endpoint is at i_c-1
                         # (contact-EXCLUSIVE); the ~1-frame (~4 ms) offset is
                         # immaterial to the dispersion comparison. Used only to
                         # show controlled behaviour is stereotyped in the WORLD
                         # (fixed reference) so origin-frame variance is frame-
                         # induced, not reactive. See experiments/reactive_content.py.
                         p_ctrl_contact_world=(None if qc.p_ctrl_contact is None
                                               else qc.p_ctrl_contact.copy()),
                         q_ctrl_contact_world=(None if qc.q_ctrl_contact is None
                                               else qc.q_ctrl_contact.copy()),
                         t_seg=t_rel[seg] - t_rel[i_on]))
        if verbose:
            print(f"  keep {session} t{take_no:02d} [{qc.status}] "
                  f"T={demo.shape[1]} ({qc.contact_t - qc.onset_t:.2f}s)")
    if verbose:
        Ts = [m["T"] for m in meta]
        print(f"fist-bump: {len(demos)} segments "
              f"(T median {int(np.median(Ts))}, range {min(Ts)}–{max(Ts)})")
    return demos, meta


def split_by_session(demos, meta):
    """``{session: [demos]}`` for the cross-session (S2→S1) read."""
    out: dict[str, list] = {}
    for d, m in zip(demos, meta):
        out.setdefault(m["session"], []).append(d)
    return out


def split_by_subject(demos, meta):
    """``{subject: [demos]}`` — the LOSO fold unit (track-C invariant 9:
    all of one observed agent's takes on the same side of every split)."""
    out: dict[str, list] = {}
    for d, m in zip(demos, meta):
        out.setdefault(m["subject"], []).append(d)
    return out


def fb_variant_b_target(demo12: np.ndarray) -> np.ndarray:
    """Variant-B learning target with a near-π-safe rel rotvec.

    ``frames.handrel.variant_b_target`` emits per-step PRINCIPAL rotvecs —
    fine for the baton's small hand-relative rotations, but the fist-bump rel
    orientation (square-to-user) is a ~150–165° rotation, so the principal
    branch jumps within and across takes exactly like the absolute streams
    (see :func:`rotvec_canonical`). Same transform, canonical branch.
    """
    from frames.handrel import baton_to_handrel
    demo12 = np.asarray(demo12, dtype=float)
    rel = baton_to_handrel(demo12[0:6], demo12[6:12])
    rel[3:6] = rotvec_canonical(R.from_rotvec(rel[3:6].T)).T
    return rel
