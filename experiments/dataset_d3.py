"""D3 cross-subject corpus reader (track D3) — **export** → commit→contact takes.

Sibling of :mod:`experiments.dataset_d2`; **that file is not modified**, so every
D2 number in ``kmp_development.md`` §45–§98 stays reproducible.  The contract is
deliberately identical — ``load_d3`` returns the same ``(segs, meta)`` shape as
``load_d2`` — so :mod:`experiments.features_d2`, :mod:`eval.d1_arrival`,
:mod:`eval.d1_metrics` and :mod:`kmp_core` all run on D3 **unmodified**.  That is
what makes a D2↔D3 comparison a comparison rather than a re-implementation.

What this corpus is
-------------------
**Controlled-agent-led, three of eight planned subjects, 44 takes each, 132 total,
0 refusals.**  Same seam as D2: the robot derives a commit pose from the live
observed body, traverses to it and *holds*; the human then approaches from rest.

⚑ **This is an interim export and nothing scored on it is a result.**  It exists so
the protocol can be corrected before P4–P8 record.  See
``notes/d3/D3_INITIAL_INVESTIGATION_PLAN.md``.

What differs from D2, and all of it is load-bearing
---------------------------------------------------
* **The commit height is a CORPUS CONSTANT** — ``h_commit_m`` = 1.1277 m on all 132
  takes, identical for every subject.  D2's ``α · head_height`` rule (and D2_05's
  re-record) are gone; ``own_alpha`` / ``alpha_frozen`` survive in the records as
  **counterfactual columns only** and nothing multiplies by them.
  ⛔ ``session.h_bump_measured`` reads that commanded constant while carrying a
  measurement's name.  Read ``derivation.L3.h_commit_m``, which was always right.
* **``Observed_LA`` was retired and is not mounted.**  ``dataset_d2.load_d2``
  raises on this corpus for exactly that reason — the elbow step still ran and
  yields nothing.
* **``hand_start_cue`` is crossed over all 38 non-Z takes** (``at_side`` /
  ``hip_front`` / ``forty_five``) — the first instrument in the project on *where
  the human starts*.  ⚠ Realized as ~2 separated levels, not 3.
* **Cell A (aborts) is new** and has no D2 counterpart; cell H (hesitation) was
  retired after §63 and cell L was cut before recording.  ``start_location_id`` and
  ``floor_mark`` are pinned constants, **not factors**.
* **The contact latches ship inside the corpus** (``contact_ref_windows.npz``,
  3 per calibration pass, full EE and body poses), so §81's per-subject reference
  needs no side export.  ⚑ All takes ran under **pass 2**.

Field authority — unchanged from D2-3, and every one has produced a wrong number
--------------------------------------------------------------------------------
=====================  =========================  ============================
use                    NOT this                   this
=====================  =========================  ============================
per-take primary key   ``take_idx``               ``(subject, segment_idx)``
time ordering          ``take_idx``               ``realized_order_idx``
back-off               ``d`` / ``d_commanded``    ``d_realized``  (cap: 3 takes)
displacement           ``delta_vec`` / ``dir``    ``delta_vec_realized``
commit height          ``h_bump_measured``        ``L3.h_commit_m``
take validity          label present              ``derivation_status == 'ok'``
commit pose            ``/commit_event``          achieved FK over the settle
registration           re-solve it                ``L2.t_base_mocap_*``, per take
donning key            ``donning_id``             ``calibration_pass`` (session!)
=====================  =========================  ============================

``delta_vec`` / ``delta_vec_realized`` are in **MILLIMETRES** while every other
position field is metres — asserted in :func:`verify`, not assumed.

Segment, hold, clocks
---------------------
``take := [commit_event, contact)`` — contact-EXCLUSIVE, **and it INCLUDES the
hold**.  Trimming to approach-onset→contact is the most damaging available mistake:
at deployment the model is queried the instant the arm arrives at commit, with the
human stationary and far away, and without the hold that query is off-support.

⚑ **But the hold is roughly half the segment here** (49–64 % of frames fall before
fist onset, per subject) while the fist travels ~10 mm through it against ~600 mm
through the approach.  Subsampling is a **fit-time** decision, is deliberately not
available in this loader, and must be declared with every number it touches.

Clocks are D2's: ``t_native`` is the capture clock (**differentiate on this**),
``t_aligned`` is the join clock, ``t_bag`` is arrival and is never differentiated.
**No cross-stream timing claim tighter than ~25 ms is supported** — the sync taps
measure +25.9 / +26.2 / +29.1 ms per session, and P3 additionally shows ~−40 ms/hour
of within-session drift.  The stall repair is **not** applied (D2-9 #9); ``dt`` is
checked and the finding recorded instead.
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as R

ROOT = Path("data/D3_corpus_20260825")
INDEX = "corpus_index.json"
DESIGN_MATRIX = "design_matrix.csv"

# `Observed_LA` was retired for D3 and is not mounted (CALIBRATION.md §2).
BODIES = ["Hat_Observed", "Observed_Hand", "Observed_Torso", "Observed_UA",
          "robot_top"]
STREAM_BODIES = ["Observed_Hand", "Hat_Observed", "Observed_Torso"]


def _index(root: Path | str = ROOT) -> dict:
    return json.loads((Path(root) / INDEX).read_text())


def subjects(root: Path | str = ROOT) -> list[str]:
    """Subject list **from the corpus index**, never a literal.

    P4–P8 are coming; a hard-coded list would need an edit per session, and the
    edit that is forgotten is the one that silently scores three subjects while
    reporting eight.
    """
    return list(_index(root)["subjects_exported"])


SUBJECTS = subjects()

# --------------------------------------------------------------------------- #
# The gate — the numbers the loader must reproduce.                            #
#                                                                             #
# `dz_mm` and `head_height` are the EXPORT's own declared values (README        #
# "Corpus health", corpus_index.json).  `fist_mm` / `ee_mm` were measured here  #
# on 2026-08-22 and are frozen as the gate from that point: they are a physics  #
# round-trip, so a later disagreement means the loader changed, not the corpus. #
# **If any of these disagree, the loader is wrong, not the corpus.**            #
# --------------------------------------------------------------------------- #
# ⚑ COMPLETE CORPUS, 8 subjects (2026-08-25).  P1-P3 are BYTE-IDENTICAL to the
# superseded 2026-08-22 export (takes.json / mocap.npz / robot_ee.npz /
# contact_ref_windows.npz all sha-match), so every P1-P3 result still reproduces.
#
# ⚑ These are NON-ABORT medians.  Cell A is an abort: the fist stops short and
# withdraws, so its `contact` annotation is a closest approach and not a contact
# (README §0).  Pooling it moves `dz` by up to 1.2 mm and the travel medians by
# far more, and the export publishes its own health table on non-A takes — so the
# gate is scoped the same way or it is comparing two different quantities.
# Reachability-cap engagements per session, from the export's "Corpus health"
# table.  ⚠ NOT a literal that generalises: it was "3 on P3, 0 elsewhere" for
# three subjects and P6 broke it.  Anything added here must come from the
# export's own declaration.
CAP_EXPECTED = {"D3_P1_Session": 0, "D3_P2_Session": 0, "D3_P3_Session": 3,
                "D3_P4_Session": 0, "D3_P5_Session": 0, "D3_P6_Session": 2,
                "D3_P7_Session": 0, "D3_P8_Session": 0}

EXPECTED = {
    "D3_P1_Session": dict(dz_mm=-46.5, fist_mm=585, ee_mm=105, head_height=1.675),
    "D3_P2_Session": dict(dz_mm=-52.3, fist_mm=650, ee_mm=94, head_height=1.522),
    "D3_P3_Session": dict(dz_mm=-48.5, fist_mm=623, ee_mm=71, head_height=1.514),
    "D3_P4_Session": dict(dz_mm=-44.5, fist_mm=591, ee_mm=100, head_height=1.595),
    "D3_P5_Session": dict(dz_mm=-34.8, fist_mm=580, ee_mm=110, head_height=1.777),
    "D3_P6_Session": dict(dz_mm=-32.7, fist_mm=604, ee_mm=54, head_height=1.698),
    "D3_P7_Session": dict(dz_mm=-57.8, fist_mm=644, ee_mm=121, head_height=1.656),
    "D3_P8_Session": dict(dz_mm=-49.4, fist_mm=587, ee_mm=104, head_height=1.891),
}
DZ_TOL_MM = 1.0
TRAVEL_TOL_MM = 25.0
HEAD_TOL_M = 0.01

# The commit rule as recorded — a corpus constant, identical for every subject.
H_COMMIT_M = 1.1277
COMMIT_RULE = "D3/constant-2026-08-20"

# Hold detection — a diagnostic reported per take, never a cut.
HOLD_SPEED_MPS = 0.05
DT_STALL_S = 0.020

# Sustained-onset detector for the hold *phase* fraction: 12 consecutive frames
# (50 ms at 240 Hz) above 0.15 m/s.  A bare `v > 0.05` threshold fires on
# derivative noise in the first frame and reports a ~0.03 hold fraction on a
# segment that is visibly half hold — the null drawn from the wrong place (§77).
ONSET_MPS = 0.15
ONSET_FRAMES = 12


# --------------------------------------------------------------------------- #
# helpers                                                                      #
# --------------------------------------------------------------------------- #
def _npz(path: Path) -> dict:
    d = np.load(path, allow_pickle=True)
    return {k: d[k] for k in d.files}


def _registration(take: dict) -> tuple[R, np.ndarray]:
    """Per-take mocap→base transform, **from the record, as the node used it**.

    ``T_base_mocap`` is the *forward* transform: ``p_base = R·p_mocap + t``.
    Applied inverted it leaves the fist and the EE ~1.5 m apart at contact while
    every count, label and travel statistic still passes — which is why
    :func:`verify` reproduces the export's own ``contact.sep_mm`` end to end
    rather than trusting the field name.
    """
    l2 = take["derivation"]["L2"]
    return (R.from_quat(np.asarray(l2["t_base_mocap_quat_xyzw"], float)),
            np.asarray(l2["t_base_mocap_xyz"], float))


def _delta_mm(label: dict) -> tuple[np.ndarray, str]:
    """Realized commit displacement in **millimetres**, feature-detected.

    D3 is uniformly ``post_shrink`` so ``delta_vec_realized`` is present on every
    take, but the detection is kept: ``schema:`` did not announce the drift on D2
    and there is no reason to believe it would on D4.
    """
    if label.get("delta_vec_realized") is not None:
        return (np.asarray(label["delta_vec_realized"], float),
                label.get("_delta_realized_source", "in_bag"))
    return np.asarray(label["delta_vec"], float), "fallback_no_shrink_feature"


def _defects(root: Path | str = ROOT) -> dict:
    """``(subject, segment_idx) → defect label`` from ``design_matrix.csv``.

    The defect column is the export's own uniform criterion applied to all 352
    takes (``DEFECTS.md``) — not an operator's recollection, which correlates
    with attention rather than with data quality.  Joined here so a defect can
    never be lost between the export and a results table; **handling is a
    per-analysis decision and this loader drops nothing**.

    ⚑ ``final_z_long_hold`` is joined the same way (new in the 2026-08-25
    export).  ``segment_idx`` 43 is the end-of-session take: in six of the eight
    sessions the arm sits at commit for **22-66 s** against a ~1.7 s median while
    the session is wrapped up, so it is the only take that breaches the
    monotonicity budget and it dominates any mean it enters.  ⛔ **Exclude it
    from hold-fraction pooling and from monotonicity scoring in those six
    sessions** (``DEFECTS.md`` §9). Its contact is fine, so it stays a usable
    contact sample — which is why this is a flag and not a drop.
    """
    out = {}
    with open(Path(root) / DESIGN_MATRIX) as fh:
        for row in csv.DictReader(fh):
            key = (row["subject"], int(row["segment_idx"]))
            d = row["defect"].strip()
            longz = row.get("final_z_long_hold", "").strip().lower() in ("true", "1")
            if d or longz:
                out[key] = dict(defect=d or None, final_z_long_hold=longz)
    return out


def find_hold(speed: np.ndarray) -> float:
    """Fraction of the segment the fist is below ``HOLD_SPEED_MPS``."""
    return float(np.mean(speed < HOLD_SPEED_MPS)) if speed.size else np.nan


def hold_phase_frac(speed: np.ndarray) -> float:
    """Fraction of the segment **before fist onset** — the hold *phase*.

    Distinct from :func:`find_hold`, which is the hold *region* (a speed
    threshold anywhere in the segment).  The two disagree by ~10 points and are
    quoted for different things; state which is meant.
    """
    if speed.size < ONSET_FRAMES:
        return np.nan
    run = np.convolve((speed > ONSET_MPS).astype(int),
                      np.ones(ONSET_FRAMES, int), "valid")
    hit = np.flatnonzero(run == ONSET_FRAMES)
    return float((hit[0] if hit.size else speed.size) / speed.size)


# --------------------------------------------------------------------------- #
# loader                                                                       #
# --------------------------------------------------------------------------- #
def load_d3(subject: str, root: Path | str = ROOT, verbose: bool = False,
            require_ok: bool = True):
    """Load one subject's export → ``(segs, meta)``, D2-compatible.

    ``segs[i]`` carries the commit→contact (contact-exclusive) streams on the
    240 Hz mocap clock; ``meta[i]`` carries the design-matrix row, the achieved
    commit, the inherited contact annotation and the per-take QC.
    """
    root = Path(root)
    sdir = root / subject
    rec = json.loads((sdir / "takes.json").read_text())
    mo, ee = _npz(sdir / "mocap.npz"), _npz(sdir / "robot_ee.npz")
    defects = _defects(root)

    # `body` is a unicode string (<U14), NOT bytes.  A bytes comparison matches
    # nothing and returns an empty selection rather than raising — it reads
    # downstream as "the fist never moves".
    bodies_seen = set(np.unique(mo["body"]).tolist())
    missing = set(BODIES) - bodies_seen
    if missing:
        raise ValueError(f"{subject}: mocap missing bodies {sorted(missing)} "
                         f"(present: {sorted(bodies_seen)})")

    m_body, m_seg = mo["body"], mo["segment_idx"]
    m_ta, m_tn = mo["t_aligned"], mo["t_native"]
    m_P = np.stack([mo["x"], mo["y"], mo["z"]], 1)
    m_Q = np.stack([mo["qx"], mo["qy"], mo["qz"], mo["qw"]], 1)   # xyzw
    e_seg, e_ta = ee["segment_idx"], ee["t_aligned"]
    e_P = np.stack([ee["x"], ee["y"], ee["z"]], 1)
    e_Q = np.stack([ee["qx"], ee["qy"], ee["qz"], ee["qw"]], 1)   # xyzw

    segs, meta = [], []
    reg_xyz = np.array([t["derivation"]["L2"]["t_base_mocap_xyz"]
                        for t in rec["takes"]])
    reg_med = np.median(reg_xyz, axis=0)

    for take in rec["takes"]:
        label, deriv = take["label"], take["derivation"]
        if require_ok and label.get("derivation_status") != "ok":
            continue

        si = int(take["segment_idx"])
        t_commit, t_contact = float(take["t_commit"]), float(take["contact"]["t"])
        R_bm, t_bm = _registration(take)

        # ---- mocap window: commit → contact, contact-EXCLUSIVE ----
        base = (m_seg == si) & (m_ta >= t_commit) & (m_ta < t_contact)
        hand = base & (m_body == "Observed_Hand")
        if not hand.any():
            raise ValueError(f"{subject} seg {si}: empty fist selection — check "
                             f"the `body` filter (it is str, not bytes)")

        idx_hand = np.where(hand)[0]
        idx_hand = idx_hand[np.argsort(m_ta[idx_hand])]
        t_ta, t_tn = m_ta[idx_hand], m_tn[idx_hand]

        p_obs = R_bm.apply(m_P[idx_hand]) + t_bm
        q_obs = (R_bm * R.from_quat(m_Q[idx_hand])).as_quat()

        streams, labelled = {}, {}
        for body in STREAM_BODIES:
            si_b = np.where(base & (m_body == body))[0]
            si_b = si_b[np.argsort(m_ta[si_b])] if si_b.size else si_b
            if si_b.size:
                # Align by nearest `t_aligned` rather than assuming equal counts:
                # one dropped frame on one body would otherwise shift every later
                # sample of it.
                j = np.searchsorted(m_ta[si_b], t_ta).clip(0, si_b.size - 1)
                sel_i = si_b[j]
                streams[f"p_mocap_{body}"] = m_P[sel_i]
                streams[f"q_mocap_{body}"] = m_Q[sel_i]
                streams[f"p_{body}"] = R_bm.apply(m_P[sel_i]) + t_bm
                streams[f"q_{body}"] = (R_bm * R.from_quat(m_Q[sel_i])).as_quat()
            labelled[body] = float(si_b.size / max(t_ta.size, 1))

        # ---- 1 kHz FK → mocap clock, nearest sample, NEVER smoothed ----
        esel = np.where((e_seg == si) & (e_ta >= t_commit) & (e_ta < t_contact))[0]
        if esel.size < 10:
            raise ValueError(f"{subject} seg {si}: {esel.size} EE samples in the "
                             f"commit→contact window")
        e_t = e_ta[esel]
        j = np.searchsorted(e_t, t_ta).clip(1, e_t.size - 1)
        j = np.where(np.abs(e_t[j] - t_ta) < np.abs(e_t[j - 1] - t_ta), j, j - 1)
        p_ctrl, q_ctrl = e_P[esel][j], e_Q[esel][j]

        dt = np.diff(t_tn)
        v_fist = (np.linalg.norm(np.diff(p_obs, axis=0), axis=1)
                  / np.maximum(dt, 1e-9)) if dt.size else np.array([])
        fist_mm = float(np.linalg.norm(p_obs[-1] - p_obs[0]) * 1e3)
        ee_mm = float(np.linalg.norm(p_ctrl[-1] - p_ctrl[0]) * 1e3)

        # Achieved commit from FK.  Both contested settle windows are carried with
        # neither privileged: `at_switch` measures arrival, `w0_500ms` measures
        # hold drift.  Changing which one gates is a scoring change.
        ach = {}
        for name, span in (("at_switch", 0.040), ("w0_500ms", 0.500)):
            w = esel[e_ta[esel] < t_commit + span]
            if w.size:
                ach[name] = dict(xyz_base=e_P[w].mean(axis=0),
                                 quat_base=R.from_quat(e_Q[w]).mean().as_quat(),
                                 n_samples=int(w.size))
            exp = take["achieved_commit"].get(name, {})
            if name in ach and "xyz_base" in exp:
                ach[name]["export_agree_mm"] = float(np.linalg.norm(
                    ach[name]["xyz_base"] - np.asarray(exp["xyz_base"], float)) * 1e3)

        delta_mm, delta_src = _delta_mm(label)

        # The single frame AT contact, which the training cut removes.  The
        # arrival metric needs exactly it; surfacing it here adds a key and
        # leaves the cut and every consumer untouched.
        c_m = np.where(base & (m_body == "Observed_Hand") & (m_ta >= t_contact))[0]
        c_e = np.where((e_seg == si) & (e_ta >= t_contact))[0]
        if c_m.size and c_e.size:
            im, ie = c_m[np.argmin(m_ta[c_m])], c_e[np.argmin(e_ta[c_e])]
            contact_state = dict(t=float(m_ta[im]),
                                 p_obs=R_bm.apply(m_P[im]) + t_bm,
                                 q_obs=(R_bm * R.from_quat(m_Q[im])).as_quat(),
                                 p_ctrl=e_P[ie].copy(), q_ctrl=e_Q[ie].copy())
        else:                       # window ends at the bag's last sample
            contact_state = dict(t=float(t_ta[-1]), p_obs=p_obs[-1].copy(),
                                 q_obs=q_obs[-1].copy(), p_ctrl=p_ctrl[-1].copy(),
                                 q_ctrl=q_ctrl[-1].copy())

        segs.append(dict(
            # `t` is the join clock, aliased under the name `eval.d1_arrival`
            # expects, so that module runs on D3 unmodified.
            t=t_ta, t_native=t_tn, t_aligned=t_ta, t_rel=t_ta - t_commit,
            p_obs=p_obs, q_obs=q_obs, p_ctrl=p_ctrl, q_ctrl=q_ctrl,
            p_mocap_obs=m_P[idx_hand], q_mocap_obs=m_Q[idx_hand],
            **streams))

        meta.append(dict(
            # identity — `(subject, segment_idx)` is the primary key, always
            subject=subject, segment_idx=si, take_idx=int(take["take_idx"]),
            realized_order_idx=int(take["realized_order_idx"]),
            donning_id=label.get("donning_id"), seed=label.get("seed"),
            droppable_rank=label.get("droppable_rank"),
            # design matrix — realized fields only
            cell=label["cell"], d_realized_mm=float(label["d_realized"]),
            d_commanded_mm=float(label["d"]),
            delta_vec_mm=delta_mm, delta_source=delta_src,
            delta_dir=label.get("delta_dir"),
            delta_mag_mm=float(label.get("delta_mag_mm", 0.0)),
            speed_cue=label["speed_cue"],
            # NEW in D3 — the start-posture instrument (~2 separated levels)
            hand_start_cue=label.get("hand_start_cue"),
            # NEW in D3 — cell A.  An abort is not a bump: pre-register these OUT
            # of training and score them as a held-out safety probe, conditioned
            # on the cue point, which splits the cell in two (CELLS.md §2.5).
            abort_flag=bool(label.get("abort_flag", False)),
            abort_cue_point=label.get("abort_cue_point", "none"),
            # Pinned constants in D3, NOT factors — carried so a consumer can
            # assert they did not become factors in a later session.
            start_location_id=label.get("start_location_id"),
            floor_mark=label.get("floor_mark"),
            start_elevation=label["start_elevation"],
            start_radius=label["start_radius"],
            standoff_level=label["standoff_level"],
            cap_engaged=bool(label.get("cap_engaged", False)),
            cap_residual_mm=float(label.get("cap_residual_mm", 0.0)),
            defect=(defects.get((subject, si)) or {}).get("defect"),
            final_z_long_hold=(defects.get((subject, si)) or {}).get(
                "final_z_long_hold", False),
            # geometry / frames
            commanded_commit_xyz=np.asarray(take["commanded_commit"]["xyz"], float),
            commanded_commit_quat=np.asarray(
                take["commanded_commit"]["quat_xyzw"], float),
            achieved_commit=ach,
            # Alias under the name `eval.d1_arrival` expects.  It is the ACHIEVED
            # commit (`at_switch`), matching what `features_d2.d2_frame` uses as
            # the frame origin — the two must not drift apart, or the arrival and
            # RMSE metrics would be measured from different origins.
            commit_pos=(ach["at_switch"]["xyz_base"].copy() if "at_switch" in ach
                        else np.asarray(take["commanded_commit"]["xyz"], float)),
            u_horiz_mocap=np.asarray(deriv["L2"]["u_horiz_mocap"], float),
            # Gravity-up in the BASE frame.  Mocap +Z is up; under this
            # registration it lands near base +X, so anything that says
            # "horizontal" needs this vector explicitly rather than assuming +Z.
            up_base=R_bm.apply(np.array([0.0, 0.0, 1.0])),
            u_horiz_base=R_bm.apply(np.asarray(deriv["L2"]["u_horiz_mocap"], float)),
            p_fist_at_commit=p_obs[:min(40, len(p_obs))].mean(axis=0),
            # Realized standoff: horizontal robot→torso distance at commit —
            # where the person actually STOOD.  `standoff_level` is the commanded
            # label only, and one P-cell take did not realize it (DEFECTS.md §2).
            standoff_m=float(np.linalg.norm(
                (lambda v, z: v - np.dot(v, z) * z)(
                    R_bm.apply(np.asarray(deriv["L1"]["p_floor_mocap"], float)) + t_bm,
                    R_bm.apply(np.array([0.0, 0.0, 1.0]))))),
            head_height=float(deriv["L3"]["head_height"]),
            # ⛔ L3.h_commit_m, never session.h_bump_measured.  Constant here.
            h_commit=float(deriv["L3"]["h_commit_m"]),
            own_alpha=float(deriv["L3"]["own_alpha"]),     # counterfactual only
            reach_offset_mm=float(deriv["L4"]["reach_offset_mm"]),
            lateral_offset_mm=float(deriv["L4"]["lateral_offset_mm"]),
            l6_source=deriv["L6"]["source"],
            reg_dev_mm=float(np.linalg.norm(
                np.asarray(deriv["L2"]["t_base_mocap_xyz"]) - reg_med) * 1e3),
            # inherited contact annotation (verified, never re-derived)
            contact=dict(t=t_contact, sep_mm=float(take["contact"]["sep_mm"]),
                         dz_mm=float(take["contact"]["dz_mm"]),
                         method=take["contact"]["method"]),
            # per-take QC
            n_frames=int(t_ta.size), duration_s=float(t_ta[-1] - t_ta[0]),
            fist_travel_mm=fist_mm, ee_travel_mm=ee_mm,
            hold_frac=find_hold(v_fist),
            hold_phase_frac=hold_phase_frac(v_fist),
            peak_fist_mps=float(np.max(v_fist)) if v_fist.size else np.nan,
            dt_med_ms=float(np.median(dt) * 1e3) if dt.size else np.nan,
            dt_max_ms=float(np.max(dt) * 1e3) if dt.size else np.nan,
            n_stall=int(np.sum(dt > DT_STALL_S)),
            labelled_frac=labelled,
            min_labelled_frac=float(min(labelled.values())) if labelled else np.nan,
            contact_state=contact_state,
        ))

    if verbose:
        print(f"{subject}: {len(segs)} segments loaded")
    return segs, meta


# --------------------------------------------------------------------------- #
# verification — the Phase-1 gate                                              #
# --------------------------------------------------------------------------- #
def verify(subject: str, meta: list, root: Path | str = ROOT,
           segs: list | None = None) -> dict:
    """Score the loaded takes against the corpus's own declared counts and the
    known physics.  **Fails loudly.**  A mismatch means the loader is wrong.

    Counts are read from ``takes.json`` / ``corpus_index.json`` rather than
    hard-coded: D2's gate carried a literal ``range(1, 59)`` take range, and that
    literal is exactly what must not survive into a corpus with 44 takes per
    subject and five more sessions coming.
    """
    root = Path(root)
    raw = (root / subject / "takes.json").read_bytes()
    rec = json.loads(raw)
    idx = _index(root)["sessions"][subject]
    exp = EXPECTED[subject]

    segs_idx = [m["segment_idx"] for m in meta]
    takes_idx = [m["take_idx"] for m in meta]
    repeated = sorted({t for t in takes_idx if takes_idx.count(t) > 1})

    # ⚑ Geometry gates are scoped to BUMP takes.  A cell-A take is an abort, its
    # `contact` is a closest approach rather than a contact, and its travel is a
    # fraction of a bump's — see EXPECTED.  Counts and keys below stay over ALL
    # takes, because those are properties of the export, not of the interaction.
    bump = [m for m in meta if m["cell"] != "A"]
    dz = float(np.median([m["contact"]["dz_mm"] for m in bump]))
    fist = float(np.median([m["fist_travel_mm"] for m in bump]))
    ee = float(np.median([m["ee_travel_mm"] for m in bump]))
    head = float(np.median([m["head_height"] for m in meta]))
    dx = max(abs(m["delta_vec_mm"][0]) for m in meta)
    # δ units: a 140 mm displacement must have ‖vec‖ ≈ 140, not 0.140.
    dmag = [(np.linalg.norm(m["delta_vec_mm"]), m["delta_mag_mm"])
            for m in meta if m["delta_mag_mm"] > 0]
    dunit = max(abs(a - b) for a, b in dmag) if dmag else 0.0
    caps = sorted(m["segment_idx"] for m in meta
                  if abs(m["d_realized_mm"] - m["d_commanded_mm"]) > 1e-9)

    checks = {
        "takes_json_sha256": (hashlib.sha256(raw).hexdigest()[:16],
                              idx["takes_json_sha256"][:16],
                              hashlib.sha256(raw).hexdigest()
                              == idx["takes_json_sha256"]),
        "n_segments": (len(meta), rec["n_segments"], len(meta) == rec["n_segments"]),
        "n_conditions": (len(set(takes_idx)), rec["n_conditions"],
                         len(set(takes_idx)) == rec["n_conditions"]),
        "n_takes_vs_index": (len(meta), idx["n_takes"], len(meta) == idx["n_takes"]),
        "n_refusals": (rec["n_refusals"], idx["n_refusals"],
                       rec["n_refusals"] == idx["n_refusals"] == 0),
        "repeated_take_idx": (repeated, rec["repeated_take_idx"],
                              repeated == sorted(rec["repeated_take_idx"])),
        "missing_take_idx": ([], rec["missing_take_idx"],
                             sorted(rec["missing_take_idx"]) == []),
        "segment_idx_unique": (len(set(segs_idx)), len(segs_idx),
                               len(set(segs_idx)) == len(segs_idx)),
        "contact_dz_mm": (round(dz, 1), exp["dz_mm"],
                          abs(dz - exp["dz_mm"]) <= DZ_TOL_MM),
        "fist_travel_mm": (round(fist), exp["fist_mm"],
                           abs(fist - exp["fist_mm"]) <= TRAVEL_TOL_MM),
        "ee_travel_mm": (round(ee), exp["ee_mm"],
                         abs(ee - exp["ee_mm"]) <= TRAVEL_TOL_MM),
        "head_height_m": (round(head, 3), exp["head_height"],
                          abs(head - exp["head_height"]) <= HEAD_TOL_M),
        # The output must stay small relative to the input, or the segmentation
        # is wrong.  ⚠ It is SMALLER on D3 than on D2 (0.12–0.17 vs 0.16–0.19),
        # so the zero-correction hazard is worse here, not better.
        "ee_much_less_than_fist": (round(ee / fist, 3), "< 0.3", ee / fist < 0.3),
        # `d` and δ stay independent regressors: δ_x = 0 on every take, so the
        # along-bearing collinearity is absent and needs no workaround.
        "delta_x_zero": (round(float(dx), 3), 0.0, dx < 1e-6),
        "delta_units_mm": (round(float(dunit), 3), "|‖vec‖ − mag| < 0.5 mm",
                           dunit < 0.5),
        # The commit height is a CORPUS CONSTANT in D3 — asserted, because a
        # per-subject height would mean a D1/D2 bag had been loaded by mistake.
        "h_commit_constant": (sorted({round(m["h_commit"], 4) for m in meta}),
                              [H_COMMIT_M],
                              {round(m["h_commit"], 4) for m in meta} == {H_COMMIT_M}),
        # Commit orientation from a real latched contact reference, every take.
        "l6_contact_ref_reyawed": (sorted({m["l6_source"] for m in meta}),
                                   ["contact_ref_reyawed"],
                                   {m["l6_source"] for m in meta}
                                   == {"contact_ref_reyawed"}),
        # The reachability cap: 3 takes corpus-wide, all P3 (CELLS.md §2.2).
        # ⚑ Read from the export's own health block, not a literal.  The
        # 3-subject expectation ("3 on P3, 0 elsewhere") went stale the moment
        # P6 arrived with 2 — which is exactly the class of hard-coded constant
        # this gate exists to catch, caught on its own author.
        "cap_takes": (len(caps), idx.get("cap_engaged_n_takes", CAP_EXPECTED[subject]),
                      len(caps) == CAP_EXPECTED[subject]),
    }

    # Registration direction, numerically rather than from the field name:
    # `L2.p_robot_mocap` must land on the base origin.
    d_org = []
    for take in rec["takes"]:
        R_bm, t_bm = _registration(take)
        d_org.append(np.linalg.norm(
            R_bm.apply(np.asarray(take["derivation"]["L2"]["p_robot_mocap"],
                                  float)) + t_bm))
    checks["registration_forward_um"] = (round(float(np.max(d_org)) * 1e6, 1),
                                         "< 10 um", max(d_org) * 1e6 < 10.0)

    # The check that earns its keep: the separation this loader computes at the
    # last pre-contact frame must reproduce the export's independently-annotated
    # `contact.sep_mm`.  It is the only check here that exercises the mocap→base
    # transform END TO END, and counts, labels and travel statistics are all
    # blind to an inverted transform.
    if segs is not None:
        d = [abs(np.linalg.norm(sg["p_obs"][-1] - sg["p_ctrl"][-1]) * 1e3
                 - m["contact"]["sep_mm"]) for sg, m in zip(segs, meta)]
        checks["contact_sep_reproduced_mm"] = (
            round(float(np.median(d)), 2), "< 5 mm", float(np.median(d)) < 5.0)
        worst = int(np.argmax(d))
        checks["contact_sep_worst_take"] = (
            f"seg {meta[worst]['segment_idx']} @ {max(d):.2f} mm", "reported",
            True)

    checks["all_pass"] = all(v[2] for v in checks.values())
    return checks


def write_manifest(subject: str, meta: list, out_dir: Path | str = "notes/d3",
                   root: Path | str = ROOT, segs: list | None = None) -> Path:
    """Per-take manifest with every field tagged **in-bag / derived /
    inherited / operator-reported**, so a later consumer never guesses."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    root = Path(root)
    rec = json.loads((root / subject / "takes.json").read_text())
    idx = _index(root)["sessions"][subject]

    provenance = {
        "in_bag": ["segment_idx", "take_idx", "realized_order_idx", "cell",
                   "d_realized_mm", "d_commanded_mm", "delta_vec_mm",
                   "delta_mag_mm", "speed_cue", "hand_start_cue", "abort_flag",
                   "abort_cue_point", "start_location_id", "floor_mark",
                   "start_elevation", "start_radius", "standoff_level",
                   "cap_engaged", "cap_residual_mm", "commanded_commit_xyz",
                   "commanded_commit_quat", "u_horiz_mocap", "head_height",
                   "h_commit", "own_alpha", "reach_offset_mm",
                   "lateral_offset_mm", "l6_source", "seed", "donning_id",
                   "droppable_rank"],
        "derived_here": ["achieved_commit", "commit_pos", "up_base",
                         "u_horiz_base", "p_fist_at_commit", "standoff_m",
                         "fist_travel_mm", "ee_travel_mm", "hold_frac",
                         "hold_phase_frac", "peak_fist_mps", "dt_med_ms",
                         "dt_max_ms", "n_stall", "labelled_frac",
                         "min_labelled_frac", "reg_dev_mm", "n_frames",
                         "duration_s", "contact_state"],
        "inherited_from_export": ["contact.t", "contact.sep_mm", "contact.dz_mm",
                                  "contact.method", "defect"],
        "operator_reported": ["subject", "donning_id", "speed_cue",
                              "hand_start_cue", "standoff_level",
                              "abort_cue_point", "start_elevation",
                              "start_radius"],
    }

    def _j(o):
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, (np.floating, np.integer, np.bool_)):
            return o.item()
        if isinstance(o, dict):
            return {k: _j(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [_j(v) for v in o]
        return o

    doc = dict(
        subject=subject,
        corpus="D3 (interim — 3 of 8 planned subjects)",
        source_export=str(root),
        source_bag=rec["source_bag"],
        source_schema_vintage=rec["source_schema_vintage"],
        clock_alignment=rec["clock_alignment"],
        registration_source=rec["registration_source"],
        n_refusals=rec["n_refusals"],
        # Scope conditions that travel with every number computed from this
        # subject, so they cannot be lost between here and a results table.
        scope=dict(
            status="INTERIM — 3 of 8 subjects; nothing scored here is a result",
            commit_rule=f"{COMMIT_RULE}: corpus constant {H_COMMIT_M} m, "
                        f"identical for every subject",
            commit_height_is_corpus_constant=True,
            own_alpha_is_counterfactual=True,
            covariate_pass=rec.get("covariate_pass"),
            donning_note="`donning_id` is the SESSION counter; all takes ran "
                         "under calibration pass 2",
            fixture_offset_mm_donning2=idx["fixture_offset_mm_donning2"],
            fixture_offset_note=("`Observed_Hand` reports the FIXTURE, which sits "
                                 "65–86 mm from the contact face depending on the "
                                 "subject.  That 21 mm between-subject spread is a "
                                 "per-subject constant IN THE MODEL'S INPUT "
                                 "CHANNEL with no deployment counterpart."),
            cross_stream_timing_ceiling_ms=25.0,
            clock_drift_ms_per_hour=-40.0,
            hold_included="training segment is commit→contact and INCLUDES the "
                          "hold; subsampling is a fit-time decision and must be "
                          "declared with every number it touches",
            confounds=[
                "azimuth is confounded with delta (the cued grid was measured "
                "not to work)",
                "cell N holds speed at natural deliberately",
                "hand_start_cue realizes as ~2 separated levels, not 3 — "
                "`forty_five` collapses onto a neighbour and which one varies "
                "by subject",
                "standoff cancels EXACTLY in the commit frame by construction; "
                "cell P is a derivation check, not a factor",
                "at n=3 the body covariates are rank-collinear and nothing is "
                "attributable",
            ],
            elbow_step_dead="`Observed_LA` was retired and not mounted; the "
                            "elbow step ran and yields nothing",
        ),
        provenance=provenance,
        verification=_j(verify(subject, meta, root, segs)),
        takes=[_j(m) for m in meta],
    )
    path = out_dir / f"{subject}_manifest.json"
    path.write_text(json.dumps(doc, indent=1))
    return path


def load_corpus(root: Path | str = ROOT, subs=None, verbose: bool = False):
    """All exported subjects → ``(segs, meta)`` concatenated.
    ``meta[i]['subject']`` is the **LOSO fold key**."""
    segs, meta = [], []
    for s in (subs or subjects(root)):
        a, b = load_d3(s, root, verbose=verbose)
        segs += a
        meta += b
    return segs, meta


def main() -> int:
    subs = subjects()
    print(f"{'subject':16s} {'segs':>5s} {'cond':>5s} {'fist':>7s} {'EE':>7s} "
          f"{'EE/fi':>6s} {'dz':>7s} {'holdR':>6s} {'holdP':>6s} {'dt_med':>7s} "
          f"{'dtmax':>7s} {'stall':>6s} {'reg_p90':>8s} {'gate':>6s}")
    all_meta, ok = [], True
    gates = {}
    for s in subs:
        segs, meta = load_d3(s)
        v = verify(s, meta, segs=segs)
        gates[s] = v
        ok &= v["all_pass"]
        all_meta += meta
        f = lambda k: np.median([m[k] for m in meta])
        print(f"{s:16s} {len(meta):5d} {len(set(m['take_idx'] for m in meta)):5d} "
              f"{f('fist_travel_mm'):7.1f} {f('ee_travel_mm'):7.1f} "
              f"{f('ee_travel_mm') / f('fist_travel_mm'):6.3f} "
              f"{np.median([m['contact']['dz_mm'] for m in meta]):7.1f} "
              f"{f('hold_frac'):6.2f} {f('hold_phase_frac'):6.2f} "
              f"{f('dt_med_ms'):7.3f} {max(m['dt_max_ms'] for m in meta):7.1f} "
              f"{sum(m['n_stall'] for m in meta):6d} "
              f"{np.percentile([m['reg_dev_mm'] for m in meta], 90):8.2f} "
              f"{'PASS' if v['all_pass'] else 'FAIL':>6s}")
        if not v["all_pass"]:
            for k, val in v.items():
                if k != "all_pass" and not val[2]:
                    print(f"  FAIL {k}: got {val[0]!r}, expected {val[1]!r}")
        write_manifest(s, meta, segs=segs)

    print(f"\ncorpus: {len(all_meta)} segments over {len(subs)} subjects, "
          f"gate {'PASS' if ok else 'FAIL'}")

    Path("notes/d3").mkdir(parents=True, exist_ok=True)
    Path("notes/d3/loader_gate.json").write_text(json.dumps(dict(
        test="D3 Phase-1 loader gate — a mismatch means the loader is wrong, "
             "not the corpus",
        corpus=str(ROOT), subjects=subs, n_segments=len(all_meta),
        expected=EXPECTED,
        tolerances=dict(dz_mm=DZ_TOL_MM, travel_mm=TRAVEL_TOL_MM,
                        head_height_m=HEAD_TOL_M),
        all_pass=ok,
        gates={s: {k: list(v[:3]) if isinstance(v, tuple) else v
                   for k, v in g.items()} for s, g in gates.items()},
    ), indent=1, default=str))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
