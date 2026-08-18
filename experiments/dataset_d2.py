"""D2 cross-subject corpus reader (track D2) — **export** → commit→contact takes.

Sibling of :mod:`experiments.dataset_d1` and :mod:`experiments.dataset_fistbump`;
**neither is modified**, so every prior track-C/D number stays reproducible.

This reader consumes the **exported long-format corpus**, never a bag
(``CLAUDE.md`` WORKSPACE BOUNDARY).  The D2 bags stay in the capture workspace:
the two F/T topics alone are 7.8 M messages per session and the training segment
is a few seconds of a ~15 s cycle.  If a field is missing here, the fix is a
re-export request, not a bag reader in this workspace.

What this corpus is
-------------------
**Controlled-agent-led, five subjects, 290 take segments / 288 distinct
conditions.**  The robot derives a commit pose from the live observed body,
traverses to it under the DMP and *holds*; the human then approaches from rest.
The KMP owns commit→contact only.

The output is small and that is the corpus's central evaluation hazard: the fist
travels 594–657 mm while the EE travels ~95–117 mm, so **"stay at commit" (zero
correction) is a strong baseline by construction**.  This reader therefore
carries the hold rather than trimming it (see `Segment` below) and reports
``hold_frac`` per take so the dilution is visible to whatever scores it.

Segment
-------
``take := [commit_event, contact)`` — contact-EXCLUSIVE, **and it INCLUDES the
hold** (D2-9 #2).  Trimming to approach-onset→contact is the most dangerous
available mistake on this corpus: at deployment the model is queried the instant
the arm arrives at commit, with the human stationary ~650 mm away, and without
the hold in training that query is off-support and the output is unconstrained
(the *lunge*).

Hold subsampling is a **fit-time** decision that must be declared with every
number it touches; it is deliberately not available here.  The export's window
runs commit→commit, so post-contact retreat is present in the file and is cut
here — it is operator-driven backdrive and is DMP-owned at deployment (D2-9 #11).

Field authority (D2-3) — every one of these has already produced a wrong number
------------------------------------------------------------------------------
=====================  =========================  ============================
use                    NOT this                   this
=====================  =========================  ============================
per-take primary key   ``take_idx``               ``segment_idx``
back-off               ``d``                      ``d_realized``
displacement           ``delta_vec``              ``delta_vec_realized``
δ direction            ``delta_dir``              the **vector**
take validity          label present              ``derivation_status == 'ok'``
commit pose            ``/commit_event``          achieved FK over the settle
registration           re-solve it                ``L2.t_base_mocap_*``, per take
=====================  =========================  ============================

``take_idx`` **is not a unique key**: ``D2_02`` records take 58 three times
(segments 55/56/57), all genuine Z-cell bumps.  A manifest join on ``take_idx``
fans out 3:1 there.  The repeats are legitimate data — averaging or dropping them
is a modelling choice to declare, not a cleaning step, so this reader keeps all
three and flags them.

Schema drift, and ``schema:`` does not announce it
--------------------------------------------------
``delta_vec_realized`` / ``delta_shrink_frac`` exist only in D2_03 and D2_04,
while every bag still reports ``schema: commit_derivation/1``.  Keys are
**feature-detected**; the fallback is exact rather than assumed — the δ-shrink
feature postdates D2_01/D2_02, so where the key is absent no shrink happened and
realized ≡ requested.

Units, and this one is not in the export README
-----------------------------------------------
``delta_vec`` / ``delta_vec_realized`` are in **MILLIMETRES**, while every other
position field in the corpus is in metres.  Measured, not assumed: a take with
``delta_mag_mm 140.0`` carries ``delta_vec [0, -98.9949, 98.9949]``.  A loader
that treats them uniformly puts the entire displacement ladder — the corpus's
only coverage instrument — 1000× off.  Exposed here as ``delta_vec_mm``, named so
the unit cannot be lost again.

Frames
------
Everything model-side is in the **robot base frame** ``lbr_link_0``, because
``/t_ee`` is already native there — so the 1 kHz FK is never resampled *through*
a transform and only the mocap side is moved.  The registration is taken **from
the record, as the node used it** (per-take ``L2.t_base_mocap_*``); it is never
re-solved.

Mocap-frame streams are kept alongside under ``p_mocap_*``, because a
floor/origin construction is only meaningful where +Z is up — which is the mocap
frame.  Built in base coordinates, a "floor plane" passes through the robot.

Clocks (D2-5)
-------------
* ``t_native`` is the reconstructed **capture** clock — smooth; **differentiate
  on this**.
* ``t_aligned`` is the shared bag-receive timebase — **join across streams on
  this**.  ``t_commit`` is on this timebase, so ``t_rel = t_aligned - t_commit``
  is time-since-commit directly.
* Never differentiate on ``t_bag``: mocap arrival is bursty, and sub-millisecond
  intervals yield 70 m/s for a 2.6 m/s hand.
* **No cross-stream timing claim tighter than ~25 ms is supported.**  The
  mocap↔robot offset is +26.6 ms (mocap late), measured on D2_05 only.

The stall repair is **not** applied (D2-9 #9).  It is a D1-legacy fix for a
sender defect that is fixed at source, and on a clean stream it is an unpriced
smoother on the channel that carries the timing claim.  ``dt`` is checked here
instead and the finding is recorded per take: measured median 4.167 ms with
~0.001 % of frames above 20 ms, against D1's every-take stall.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as R

ROOT = Path("data/D2_corpus_20260812")
SUBJECTS = ["D2_01", "D2_02", "D2_03", "D2_04", "D2_05"]
BODIES = ["Hat_Observed", "Observed_Hand", "Observed_Torso",
          "Observed_UA", "Observed_LA", "robot_top"]

# Bodies carried through into `segs`.  The arm clusters are calibration
# instrumentation (offline covariates, D2-9 #7) and are not streamed per take.
STREAM_BODIES = ["Observed_Hand", "Hat_Observed", "Observed_Torso"]

# --------------------------------------------------------------------------- #
# W1 round-trip gate — the numbers the loader must reproduce.                  #
#                                                                             #
# From CLAUDE.md D2-1/W1, independently confirmed against the export on        #
# 2026-08-13.  These are corpus facts: **if any of these disagree, the loader  #
# is wrong, not the corpus.**                                                  #
# --------------------------------------------------------------------------- #
EXPECTED = {
    #          contact dz (mm)  fist travel (mm)   EE travel (mm)
    "D2_01": dict(dz_mm=-48.4, fist_mm=657, ee_mm=110, head_height=1.5946),
    "D2_02": dict(dz_mm=-53.4, fist_mm=625, ee_mm=100, head_height=1.6901),
    "D2_03": dict(dz_mm=-54.0, fist_mm=609, ee_mm=117, head_height=1.5874),
    "D2_04": dict(dz_mm=-51.9, fist_mm=594, ee_mm=103, head_height=1.5228),
    "D2_05": dict(dz_mm=-48.0, fist_mm=636, ee_mm=95, head_height=1.7789),
}
DZ_TOL_MM = 1.0          # the offset is a fixture constant; 1 mm is generous
TRAVEL_TOL_MM = 25.0     # endpoint displacement, subject-level median

# Preferred bump height from calibration step 2, as own-α (D2-6).  Offline
# covariate ONLY — never a model input (D2-9 #7).  `commit_height_residual` is
# mandatory on any accommodation / reactivity / split analysis, and D2_05 is on a
# different commit rule and must be excluded or conditioned on wherever commit
# placement is treated as a corpus constant.
OWN_ALPHA = {"D2_01": 0.7320, "D2_02": 0.6829, "D2_03": 0.7211,
             "D2_04": 0.7107, "D2_05": 0.6128}
ALPHA_FROZEN = 0.7128
D2_05_ALPHA_EQUIV = 0.6339      # constant commit height 1.1277 m

# Hold detection — a diagnostic reported per take, never a cut.
HOLD_SPEED_MPS = 0.05
# Stall check (D2-9 #9): D2 is clean, so record what was found rather than
# repairing.  240 Hz nominal → 4.167 ms.
DT_STALL_S = 0.020


# --------------------------------------------------------------------------- #
# helpers                                                                      #
# --------------------------------------------------------------------------- #
def _npz(path: Path) -> dict:
    d = np.load(path, allow_pickle=True)
    return {k: d[k] for k in d.files}


def _registration(take: dict) -> tuple[R, np.ndarray]:
    """Per-take mocap→base transform, **from the record, as the node used it**.

    Field authority (D2-3): ``L2.t_base_mocap_*``, published per take.  Never
    re-solved here — a re-solve would silently disagree with the pose the commit
    was actually derived at.

    **Direction, determined numerically rather than from the field name.**
    ``T_base_mocap`` is the *forward* mocap→base transform: ``p_base = R·p_mocap
    + t``.  Verified two ways on D2_01 — it carries ``L2.p_robot_mocap`` to the
    base origin within **2 µm**, and ``L7.p_capped_mocap`` (the derived commit,
    in mocap) to ``out.t_goal_base_xyz`` (the commanded goal, in base) within
    **0.1 µm**.  Applying it inverted instead leaves the fist and the EE 1.47 m
    apart at contact and never converging — the same class of error as the D1
    frame traps, and silent apart from that.
    """
    l2 = take["derivation"]["L2"]
    R_bm = R.from_quat(np.asarray(l2["t_base_mocap_quat_xyzw"], float))
    t_bm = np.asarray(l2["t_base_mocap_xyz"], float)
    return R_bm, t_bm


def _delta_mm(label: dict) -> tuple[np.ndarray, str]:
    """Realized commit displacement in **millimetres**, feature-detected.

    ``schema:`` is identical across bags that differ, so the key is detected
    rather than trusted.  Where ``delta_vec_realized`` is absent the fallback is
    *exact*: the δ-shrink feature postdates D2_01/D2_02, so no shrink happened
    and realized ≡ requested.
    """
    if "delta_vec_realized" in label and label["delta_vec_realized"] is not None:
        return np.asarray(label["delta_vec_realized"], float), \
            label.get("_delta_realized_source", "in_bag")
    return np.asarray(label["delta_vec"], float), "fallback_no_shrink_feature"


def find_hold(speed: np.ndarray) -> float:
    """Fraction of the segment the fist is stationary.

    Reported, never cut on.  It varies 0.33–0.63 across subjects, so an
    unweighted pooled RMSE is silently subject-weighted by how long each person
    stood still — which is exactly the zero-correction hazard arriving through
    the back door.
    """
    return float(np.mean(speed < HOLD_SPEED_MPS)) if speed.size else np.nan


# --------------------------------------------------------------------------- #
# loader                                                                       #
# --------------------------------------------------------------------------- #
def load_d2(subject: str, root: Path | str = ROOT, verbose: bool = False,
            require_ok: bool = True):
    """Load one subject's export → ``(segs, meta)``.

    ``segs[i]`` carries the commit→contact (contact-exclusive) streams, sampled
    on the 240 Hz mocap clock:

    ``t_native`` (capture clock — differentiate on this), ``t_aligned`` (join
    clock), ``t_rel`` (time since commit), ``p_obs``/``q_obs`` (observed fist,
    base frame), ``p_ctrl``/``q_ctrl`` (EE from FK, base frame, native), plus
    ``p_mocap_*``/``q_mocap_*`` per streamed body for origin constructions.

    ``meta[i]`` carries the design-matrix row, the achieved commit, the inherited
    contact annotation, and the per-take QC the gates are scored on.
    """
    root = Path(root)
    sdir = root / subject
    rec = json.loads((sdir / "takes.json").read_text())
    mo, ee = _npz(sdir / "mocap.npz"), _npz(sdir / "robot_ee.npz")

    # `body` is a unicode string (<U14), NOT bytes.  The export README said bytes
    # until 2026-08-12 and the failure is silent: a bytes comparison matches
    # nothing and returns an empty selection rather than raising, so it reads
    # downstream as "the fist never moves".  Assert non-empty after the filter.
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

        # Take validity: `derivation_status == 'ok'`, not "a label is present"
        # (D2-3).  Everything in the export is already a paired commit event —
        # refusals emit none — so pairing is inherited, not re-derived.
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

        t_ta, t_tn = m_ta[hand], m_tn[hand]
        order = np.argsort(t_ta)
        t_ta, t_tn = t_ta[order], t_tn[order]
        idx_hand = np.where(hand)[0][order]

        p_obs = R_bm.apply(m_P[idx_hand]) + t_bm
        q_obs = (R_bm * R.from_quat(m_Q[idx_hand])).as_quat()

        streams, labelled = {}, {}
        for body in STREAM_BODIES:
            sel = base & (m_body == body)
            si_b = np.where(sel)[0]
            si_b = si_b[np.argsort(m_ta[si_b])] if si_b.size else si_b
            # Bodies are sampled on the same frames; align by nearest t_aligned
            # rather than assuming equal counts (a dropped frame on one body
            # would otherwise shift every later sample of it).
            if si_b.size:
                j = np.searchsorted(m_ta[si_b], t_ta).clip(0, si_b.size - 1)
                sel_i = si_b[j]
                streams[f"p_mocap_{body}"] = m_P[sel_i]
                streams[f"q_mocap_{body}"] = m_Q[sel_i]
                streams[f"p_{body}"] = R_bm.apply(m_P[sel_i]) + t_bm
                streams[f"q_{body}"] = (R_bm * R.from_quat(m_Q[sel_i])).as_quat()
            labelled[body] = float(si_b.size / max(t_ta.size, 1))

        # ---- 1 kHz FK → mocap clock, nearest sample, NEVER smoothed ----
        # FK is analytic and sub-mm (track-B invariant); the mocap side is the
        # noisy one.  Nearest-neighbour at 1 kHz is a <=0.5 ms error, well inside
        # the ~25 ms cross-stream ceiling that bounds any timing claim anyway.
        esel = np.where((e_seg == si) & (e_ta >= t_commit) & (e_ta < t_contact))[0]
        if esel.size < 10:
            raise ValueError(f"{subject} seg {si}: {esel.size} EE samples in the "
                             f"commit→contact window")
        e_t = e_ta[esel]
        j = np.searchsorted(e_t, t_ta).clip(1, e_t.size - 1)
        j = np.where(np.abs(e_t[j] - t_ta) < np.abs(e_t[j - 1] - t_ta), j, j - 1)
        p_ctrl, q_ctrl = e_P[esel][j], e_Q[esel][j]

        # ---- diagnostics the gates are scored on ----
        dt = np.diff(t_tn)
        v_fist = (np.linalg.norm(np.diff(p_obs, axis=0), axis=1)
                  / np.maximum(dt, 1e-9)) if dt.size else np.array([])
        fist_mm = float(np.linalg.norm(p_obs[-1] - p_obs[0]) * 1e3)
        ee_mm = float(np.linalg.norm(p_ctrl[-1] - p_ctrl[0]) * 1e3)

        # Achieved commit from FK, both contested settle windows carried with
        # neither privileged (the gated window measures hold drift rather than
        # arrival, and changing which one gates is a scoring change that must be
        # applied to D1 identically).  Orientation is taken here too: the export
        # records only `xyz_base` for the achieved commit, and the commanded quat
        # is a different quantity.
        ach = {}
        for name, span in (("at_switch", 0.040), ("w0_500ms", 0.500)):
            w = esel[e_ta[esel] < t_commit + span]
            if w.size:
                ach[name] = dict(
                    xyz_base=e_P[w].mean(axis=0),
                    quat_base=R.from_quat(e_Q[w]).mean().as_quat(),
                    n_samples=int(w.size))
            exp = take["achieved_commit"].get(name, {})
            if name in ach and "xyz_base" in exp:
                ach[name]["export_agree_mm"] = float(
                    np.linalg.norm(ach[name]["xyz_base"]
                                   - np.asarray(exp["xyz_base"], float)) * 1e3)

        delta_mm, delta_src = _delta_mm(label)

        # Contact frame — the single frame AT contact, which the training cut
        # (contact-exclusive) removes.  The arrival metric needs exactly it, to
        # calibrate the contact-surface offset and to put t* inside the scored
        # window.  Surfacing it here keeps the cut and every existing consumer
        # untouched: this only adds a key.
        c_m = np.where(base & (m_body == "Observed_Hand") & (m_ta >= t_contact))[0]
        c_e = np.where((e_seg == si) & (e_ta >= t_contact))[0]
        if c_m.size and c_e.size:
            im = c_m[np.argmin(m_ta[c_m])]
            ie = c_e[np.argmin(e_ta[c_e])]
            contact_state = dict(
                t=float(m_ta[im]),
                p_obs=R_bm.apply(m_P[im]) + t_bm,
                q_obs=(R_bm * R.from_quat(m_Q[im])).as_quat(),
                p_ctrl=e_P[ie].copy(), q_ctrl=e_Q[ie].copy())
        else:                       # window ends at the bag's last sample
            contact_state = dict(t=float(t_ta[-1]), p_obs=p_obs[-1].copy(),
                                 q_obs=q_obs[-1].copy(),
                                 p_ctrl=p_ctrl[-1].copy(),
                                 q_ctrl=q_ctrl[-1].copy())

        segs.append(dict(
            # `t` is the join clock, aliased under the name `eval.d1_arrival`
            # expects, so that module runs on D2 unmodified.
            t=t_ta,
            t_native=t_tn, t_aligned=t_ta, t_rel=t_ta - t_commit,
            p_obs=p_obs, q_obs=q_obs, p_ctrl=p_ctrl, q_ctrl=q_ctrl,
            p_mocap_obs=m_P[idx_hand], q_mocap_obs=m_Q[idx_hand],
            **streams))

        meta.append(dict(
            # identity — `segment_idx` is the primary key, always
            subject=subject, segment_idx=si, take_idx=int(take["take_idx"]),
            realized_order_idx=int(take["realized_order_idx"]),
            donning_id=label.get("donning_id"), seed=label.get("seed"),
            droppable_rank=label.get("droppable_rank"),
            # design matrix — realized fields only
            cell=label["cell"], d_realized_mm=float(label["d_realized"]),
            delta_vec_mm=delta_mm, delta_source=delta_src,
            delta_dir=label.get("delta_dir"),
            delta_dir_reliable=bool(label.get("_delta_dir_reliable", False)),
            speed_cue=label["speed_cue"],
            start_elevation=label["start_elevation"],
            start_radius=label["start_radius"],
            hesitation=bool(label["hesitation"]["flag"]),
            hesitation_cue=label["hesitation"]["cue_point"],
            standoff_level=label["standoff_level"],
            cap_engaged=bool(label.get("cap_engaged", False)),
            cap_residual_mm=float(label.get("cap_residual_mm", 0.0)),
            # geometry / frames
            commanded_commit_xyz=np.asarray(
                take["commanded_commit"]["xyz"], float),
            commanded_commit_quat=np.asarray(
                take["commanded_commit"]["quat_xyzw"], float),
            achieved_commit=ach,
            # Alias under the name `eval.d1_arrival` expects, so that module runs
            # on D2 unmodified.  It is the ACHIEVED commit (`at_switch`), matching
            # what `features_d2.d2_frame` uses as the frame origin — the two must
            # not drift apart or the arrival metric and the RMSE metric would be
            # measured from different origins.
            commit_pos=(ach["at_switch"]["xyz_base"].copy()
                        if "at_switch" in ach
                        else np.asarray(take["commanded_commit"]["xyz"], float)),
            u_horiz_mocap=np.asarray(deriv["L2"]["u_horiz_mocap"], float),
            # Gravity-up expressed in the BASE frame.  Mocap +Z is up; under this
            # registration it lands on base +X.  Anything that says "horizontal"
            # — the model frame's bearing, a floor projection, the arrival
            # metric's closing axis — needs this vector explicitly rather than
            # assuming +Z, which would be a horizontal axis here.
            up_base=R_bm.apply(np.array([0.0, 0.0, 1.0])),
            u_horiz_base=R_bm.apply(
                np.asarray(deriv["L2"]["u_horiz_mocap"], float)),
            # Observed fist at commit, over the same settle window as the
            # achieved commit — the model frame's +X bearing is built from it,
            # and it is available at deployment the instant the arm arrives.
            p_fist_at_commit=p_obs[:min(40, len(p_obs))].mean(axis=0),
            # Realized standoff: horizontal robot->torso distance at commit.
            # This is where the person actually STOOD, and it is the regressor
            # the P-cell cancellation test needs — `standoff_level` is only the
            # commanded label.
            standoff_m=float(np.linalg.norm(
                (lambda v, z: v - np.dot(v, z) * z)(
                    R_bm.apply(np.asarray(deriv["L1"]["p_floor_mocap"], float))
                    + t_bm,
                    R_bm.apply(np.array([0.0, 0.0, 1.0]))))),
            head_height=float(deriv["L3"]["head_height"]),
            h_commit=float(deriv["L3"]["h_commit"]),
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
# verification — the W1 gate                                                   #
# --------------------------------------------------------------------------- #
def verify(subject: str, meta: list, root: Path | str = ROOT,
           segs: list | None = None) -> dict:
    """Score the loaded takes against the corpus's own declared counts and the
    known physics.  **Fails loudly** (D2-9 #1, #3).

    A mismatch here means the loader is wrong, not the corpus.
    """
    rec = json.loads((Path(root) / subject / "takes.json").read_text())
    exp = EXPECTED[subject]
    segs_idx = [m["segment_idx"] for m in meta]
    takes_idx = [m["take_idx"] for m in meta]
    repeated = sorted({t for t in takes_idx if takes_idx.count(t) > 1})

    dz = np.median([m["contact"]["dz_mm"] for m in meta])
    fist = np.median([m["fist_travel_mm"] for m in meta])
    ee = np.median([m["ee_travel_mm"] for m in meta])
    dx = max(abs(m["delta_vec_mm"][0]) for m in meta)

    checks = {
        "n_segments": (len(meta), rec["n_segments"], len(meta) == rec["n_segments"]),
        "n_conditions": (len(set(takes_idx)), rec["n_conditions"],
                         len(set(takes_idx)) == rec["n_conditions"]),
        "repeated_take_idx": (repeated, rec["repeated_take_idx"],
                              repeated == sorted(rec["repeated_take_idx"])),
        "missing_take_idx": (sorted(set(range(1, 59)) - set(takes_idx)),
                             sorted(rec["missing_take_idx"]),
                             sorted(set(range(1, 59)) - set(takes_idx))
                             == sorted(rec["missing_take_idx"])),
        "segment_idx_unique": (len(set(segs_idx)), len(segs_idx),
                               len(set(segs_idx)) == len(segs_idx)),
        "contact_dz_mm": (round(float(dz), 1), exp["dz_mm"],
                          abs(dz - exp["dz_mm"]) <= DZ_TOL_MM),
        "fist_travel_mm": (round(float(fist)), exp["fist_mm"],
                           abs(fist - exp["fist_mm"]) <= TRAVEL_TOL_MM),
        "ee_travel_mm": (round(float(ee)), exp["ee_mm"],
                         abs(ee - exp["ee_mm"]) <= TRAVEL_TOL_MM),
        # `d` and δ are independent regressors on this corpus — verified, not
        # assumed.  δ_x = 0 on all five subjects, so the pre-2026-08-10
        # along-bearing collinearity is absent and needs no workaround.
        "delta_x_zero": (round(float(dx), 3), 0.0, dx < 1e-6),
        # The output must stay small relative to the input, or the segmentation
        # is wrong (export README's own sanity check).
        "ee_much_less_than_fist": (round(float(ee / fist), 3), "< 0.3",
                                   ee / fist < 0.3),
    }

    # Registration cross-check, and it is the one that earns its keep: the
    # separation this loader computes at the last pre-contact frame must
    # reproduce the export's independently-annotated `contact.sep_mm`.  It is
    # the only check here that exercises the mocap→base transform end to end,
    # and it is what caught the transform being applied inverted — a failure
    # that leaves fist and EE 1.47 m apart and is otherwise silent, because
    # every count, label and travel statistic still passes.
    if segs is not None:
        d = [abs(np.linalg.norm(sg["p_obs"][-1] - sg["p_ctrl"][-1]) * 1e3
                 - m["contact"]["sep_mm"]) for sg, m in zip(segs, meta)]
        checks["contact_sep_reproduced_mm"] = (
            round(float(np.median(d)), 2), "< 5 mm", float(np.median(d)) < 5.0)

    checks["all_pass"] = all(v[2] for v in checks.values())
    return checks


def write_manifest(subject: str, meta: list, out_dir: Path | str = "notes/d2",
                   root: Path | str = ROOT, segs: list | None = None) -> Path:
    """Per-take manifest with every field tagged **in-bag / derived /
    operator-reported**, so a later consumer never has to guess provenance."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    rec = json.loads((Path(root) / subject / "takes.json").read_text())

    provenance = {
        "in_bag": ["segment_idx", "take_idx", "realized_order_idx", "cell",
                   "d_realized_mm", "delta_vec_mm", "speed_cue",
                   "start_elevation", "start_radius", "hesitation",
                   "hesitation_cue", "standoff_level", "cap_engaged",
                   "cap_residual_mm", "commanded_commit_xyz",
                   "commanded_commit_quat", "u_horiz_mocap", "head_height",
                   "h_commit", "seed", "donning_id", "droppable_rank"],
        "derived_here": ["achieved_commit", "fist_travel_mm", "ee_travel_mm",
                         "hold_frac", "peak_fist_mps", "dt_med_ms", "dt_max_ms",
                         "n_stall", "labelled_frac", "min_labelled_frac",
                         "reg_dev_mm", "n_frames", "duration_s"],
        "inherited_from_export": ["contact.t", "contact.sep_mm", "contact.dz_mm",
                                  "contact.method"],
        "operator_reported": ["subject", "donning_id", "speed_cue",
                              "standoff_level", "start_elevation",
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
        source_export=str(root),
        source_bag=rec["source_bag"],
        source_schema_vintage=rec["source_schema_vintage"],
        clock_alignment=rec["clock_alignment"],
        registration_source=rec["registration_source"],
        n_refusals=rec["n_refusals"],
        # Scope conditions that travel with every number computed from this
        # subject, so they cannot be lost between here and a results table.
        scope=dict(
            commit_rule=("constant height 1.1277 m (alpha_equiv 0.6339)"
                         if subject == "D2_05"
                         else f"alpha frozen {ALPHA_FROZEN} x head_height"),
            own_alpha=OWN_ALPHA[subject],
            # SIGN CONVENTION, stated because it is the covariate that decides
            # whether an accommodation result is a result or an artifact:
            # POSITIVE = the commit sat ABOVE this person's own preferred bump
            # height, so they had to reach up and their accommodation share is
            # inflated by construction.
            commit_height_residual_convention=(
                "positive = commit ABOVE the subject's preferred bump height "
                "(rule height - own alpha x head height)"),
            # Against the rule this subject was ACTUALLY recorded on — the
            # covariate to condition on.
            commit_height_residual_mm=round(
                ((D2_05_ALPHA_EQUIV if subject == "D2_05" else ALPHA_FROZEN)
                 - OWN_ALPHA[subject]) * EXPECTED[subject]["head_height"] * 1e3, 1),
            # Against the frozen alpha, for comparability with the CLAUDE.md
            # D2-6 table.  NOTE: that table prints D2_05 as +177.9 while its
            # other four rows carry the opposite sign convention; the magnitude
            # is right and the commit sat ABOVE preference, which is positive
            # here.  Flagged rather than silently reconciled.
            commit_height_residual_vs_frozen_mm=round(
                (ALPHA_FROZEN - OWN_ALPHA[subject])
                * EXPECTED[subject]["head_height"] * 1e3, 1),
            different_commit_rule=(subject == "D2_05"),
            cross_stream_timing_ceiling_ms=25.0,
            hold_included="training segment is commit->contact and INCLUDES the "
                          "hold; subsampling is a fit-time decision",
            confounds=["azimuth is confounded with delta",
                       "cell N holds speed at natural deliberately",
                       "start location is still a tube (delta moves the offer, "
                       "not where the hand begins); the S cell gives a 2-level "
                       "start-posture probe, not continuous coverage"],
        ),
        provenance=provenance,
        verification=_j(verify(subject, meta, root, segs)),
        takes=[_j(m) for m in meta],
    )
    path = out_dir / f"{subject}_manifest.json"
    path.write_text(json.dumps(doc, indent=1))
    return path


def load_corpus(root: Path | str = ROOT, subjects=None, verbose: bool = False):
    """All five subjects → ``(segs, meta)`` concatenated.  ``meta[i]['subject']``
    is the **LOSO fold key** (D2-7)."""
    segs, meta = [], []
    for s in (subjects or SUBJECTS):
        a, b = load_d2(s, root, verbose=verbose)
        segs += a
        meta += b
    return segs, meta


def main() -> int:
    print(f"{'subj':7s} {'segs':>5s} {'cond':>5s} {'fist':>7s} {'EE':>7s} "
          f"{'dz':>7s} {'hold':>6s} {'dt_med':>7s} {'stall':>6s} {'reg_p90':>8s} "
          f"{'gate':>6s}")
    all_meta, ok = [], True
    for s in SUBJECTS:
        segs, meta = load_d2(s)
        v = verify(s, meta, segs=segs)
        ok &= v["all_pass"]
        all_meta += meta
        f = lambda k: np.median([m[k] for m in meta])
        print(f"{s:7s} {len(meta):5d} {len(set(m['take_idx'] for m in meta)):5d} "
              f"{f('fist_travel_mm'):7.1f} {f('ee_travel_mm'):7.1f} "
              f"{np.median([m['contact']['dz_mm'] for m in meta]):7.1f} "
              f"{f('hold_frac'):6.2f} {f('dt_med_ms'):7.3f} "
              f"{sum(m['n_stall'] for m in meta):6d} "
              f"{np.percentile([m['reg_dev_mm'] for m in meta], 90):8.2f} "
              f"{'PASS' if v['all_pass'] else 'FAIL':>6s}")
        if not v["all_pass"]:
            for k, val in v.items():
                if k != "all_pass" and not val[2]:
                    print(f"        FAIL {k}: got {val[0]!r}, expected {val[1]!r}")
        write_manifest(s, meta, segs=segs)

    print(f"\ncorpus: {len(all_meta)} segments, "
          f"{sum(len(set(m['take_idx'] for m in all_meta if m['subject'] == s)) for s in SUBJECTS)} "
          f"conditions, gate {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
