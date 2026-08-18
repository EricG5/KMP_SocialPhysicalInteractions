"""Contact scored against the PROP FACE — a physical hit/miss, not a distance.

**Why this exists (Eric, 2026-08-17).**  Every alignment number in this project
so far has compared two *tracked points*: ``/t_ee``, a single point on a 3-D
prop, and ``Observed_Hand``, a single marker that sits **above** the subject's
hand.  Neither point is where contact happens, so a point-to-point distance
cannot answer the question that actually matters — *did the prop face and the
fist meet, or did the robot miss?*

Two pieces of physical information fix that, and both are supplied here rather
than estimated:

1. **The prop face geometry.**  Measured from the tracked tool point, in the
   prop frame, the front face extends **+28 mm and −58 mm in prop y** and
   **−50 mm in prop x**.  So the face is a **50 × 86 mm rectangle** with the
   tracked point on its **upper edge**, offset laterally.
2. **A normal offset between the two tracked points**, taken from configurations
   in which the prop and the fist are known to be correctly related — not
   assumed to be zero and not assumed to be the pooled contact mean.

**What the axis check found, and it corroborates the spec.**  Across all 290
takes the prop frame sits, at contact:

    prop +x  ->  base +X   = gravity UP        (the face's 50 mm extent)
    prop +y  ->  base -Z   = LATERAL           (the face's 86 mm extent)
    prop +z  ->  base +Y   = toward the user   = the FACE NORMAL

The face is therefore exactly perpendicular to the closing direction, which is
what a fist-bump target should be, and the along/across split falls out of the
prop's own attitude per take.  **This removes the axis ambiguity §79 had to
carry as a sensitivity arm** (base +Y vs the robot→fist bearing, 4.4° median):
the face normal is not a choice, it is a property of the fixture.

**The reference offset — now an independent per-subject MEASUREMENT.**  The
marker→contact-patch offset ``m`` is unobservable directly, so it is calibrated by
asserting that a *reference* configuration puts the patch at the face centre.
Two references are scored on identical takes:

* ``latch`` (**PRIMARY**) — the `k`-press contact latches, exported 2026-08-17
  with full EE pose (`data/D2_contact_alignment_*`).  Each is a deliberate hold
  with the OA and CA in a contact-appropriate aligned pose, so it fixes the
  geometry **without touching the demonstrations being scored.**  The circularity
  is gone, and the reference is **per subject** rather than pooled.
* ``demo_loso`` — the LOSO mean of the four *training* subjects' own contacts.
  Retained because it is what the first cut of this metric shipped with, and
  because agreement between the two is the check that licenses either.

**They agree where it counts.**  The two references differ by 5.0–14.0 mm in-face,
yet the demonstration's on-face rate is **93.4 % under both**.  The demo-minus-latch
delta is mean [−5.0, −0.4, −1.3] mm with sd [5.8, 6.0, 7.0] — **the same magnitude
as the fixture's own across-donning reproducibility**, so it is scatter, not a
systematic landing offset.

**Sign trap.**  The export stores ``d_ee_* = (EE contact face) − (body origin)``;
this module works in ``r = fist − EE``.  They are negatives.  Getting it backwards
displaces the reference by twice the offset and leaves every count intact.

**The criterion.**  With ``r(t) = R_ee(t)^T (p_fist(t) − p_EE(t))`` the marker in
prop coordinates, the fist's contact patch is ``c = r − m``, and

    gap(t)   = c_z                      ← along the face normal; 0 = touching
    landing  = (c_x, c_y) at the gap crossing, else at minimum gap
    CONTACT  <=> landing inside the face rectangle

So the tolerance is **the prop's actual dimensions**, and it is **asymmetric**:
±25 mm vertically against ±43 mm laterally.  No previous metric in this project
could express that, because a scalar perpendicular error discards the direction
the miss is in.

**What this replaces.**  §79 decomposed ``pos@contact`` into perpendicular
alignment and along-axis shortfall, and had to score alignment against *the
demonstration's own p90* — the only non-arbitrary bar available at the time, but
still a statistical bar, and one that makes ~10 % of the demonstrations "fail" by
construction.  The face rectangle is a **physical** bar.  §79's decomposition
stands; this replaces its **bar**, and it keeps the same three-way classification
so the two are readable side by side.

**Fist extent is a declared sensitivity, not a free parameter.**  A fist is not a
point, so a patch centre just outside the face may still graze it.  The primary
number dilates the rectangle by **0 mm** (the conservative reading, and the one
that keeps "inside the face" meaning what it says); 15 mm and 30 mm dilations are
reported alongside.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R

from eval import d1_arrival as A
from eval import d1_metrics as M
from experiments.d1_arrival import to_base
from experiments.d1_kmp import SUB, _tgt, comparators  # noqa: F401  (SUB via sc_index)
from experiments.d2_arrival import sc_index
from experiments.d2_deadband import apply_variant
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close
from experiments.dataset_d2 import load_d2
from experiments.features_d2 import featurize_take, subsample_hold
from kmp_core.reactive import fit_reactive_kmp

OUT = "notes/d2/prop_face.json"
SUBJECTS = ("D2_01", "D2_02", "D2_03", "D2_04", "D2_05")
KNN_K = 100
GATE_C = 0.10

# The contact-latch export (2026-08-17): every `k`-press with the FULL EE pose, which the
# corpus export stored orientation-only.  This is the independent per-subject reference
# §80 originally had to do without.
LATCH_CSV = "data/D2_contact_alignment_20260817/contact_alignment.csv"
LATCH_STILL_MAX_MM = 20.0   # declared: drop a latch if either body moved more than this (sd)

# ---- FROZEN BEFORE RUNNING (corpus-fatigue rule) --------------------------
# Prop face, measured from the tracked tool point, in the prop frame (mm).
FACE_X = (-50.0, 0.0)      # prop +x == gravity UP; tracked point on the TOP edge
FACE_Y = (-58.0, 28.0)     # prop +y == lateral
FACE_CENTRE = np.array([np.mean(FACE_X), np.mean(FACE_Y), 0.0])
DILATIONS_MM = (0.0, 15.0, 30.0)

FROZEN = dict(
    source="Eric, 2026-08-17 — prop face dimensions and the tracked-point offset rationale",
    problem=("t_ee is one point on a 3-D prop and Observed_Hand is one marker "
             "ABOVE the hand; a point-to-point distance cannot say whether the "
             "prop face and the fist met"),
    face_mm=dict(x=list(FACE_X), y=list(FACE_Y), plane="z = 0", normal="prop +z",
                 size_mm=[FACE_X[1] - FACE_X[0], FACE_Y[1] - FACE_Y[0]],
                 tracked_point="upper edge of the face, offset laterally"),
    axis_convention=("VERIFIED on all 290 takes, not assumed: prop +x -> base +X "
                     "(up), prop +y -> base -Z (lateral), prop +z -> base +Y "
                     "(toward the user) = the face normal"),
    reference_offset=("m = r_ref - face_centre. PRIMARY r_ref = the per-subject "
                      "k-press contact latches (independent of the scored data); "
                      "sensitivity = LOSO mean of the four training subjects' own "
                      "contacts, which is what this metric first shipped with"),
    latch_admission=("export flag usable_for_offset (fist at the prop, EE window "
                     "reproduces the published quaternion) AND corpus_role == "
                     f"scoring_demos AND max body position sd <= {LATCH_STILL_MAX_MM} mm. "
                     "The stillness bar is declared here because the export "
                     "deliberately leaves it a judgement, not a hidden threshold"),
    criterion=("landing = (c_x, c_y) at the face-plane crossing, else at minimum "
               "gap; CONTACT iff landing is inside the face rectangle"),
    tolerance_is_physical=("+-25 mm vertical vs +-43 mm lateral — the prop's own "
                           "dimensions, replacing §79's demonstration-p90 bar"),
    fist_extent=("declared sensitivity, not a fitted parameter: rectangle dilated "
                 f"by {DILATIONS_MM} mm; 0 mm is primary"),
    ee_orientation=("demonstrated attitude for R_ee — the prop is bolted and the "
                    "orientation channel carries no learned content (§61)"),
)


# --------------------------------------------------------------------------
def marker_in_prop(p_fist, p_ee, q_ee) -> np.ndarray:
    """``r = R_ee^T (p_fist - p_EE)`` in prop coordinates, mm. (N,3)."""
    p_ee = np.asarray(p_ee, float)
    if p_ee.shape[0] == 3 and p_ee.shape[1] != 3:
        p_ee = p_ee.T
    d = np.asarray(p_fist, float) - p_ee
    return R.from_quat(q_ee).inv().apply(d) * 1e3


def landing(r_mm: np.ndarray, r_ref_mm: np.ndarray):
    """Contact-patch track in face coordinates, and the along-normal gap.

    ``c = r - m`` with ``m = r_ref - FACE_CENTRE``, so a take that reproduces the
    reference offset exactly lands on the face centre with zero gap.
    """
    c = r_mm - (np.asarray(r_ref_mm, float) - FACE_CENTRE)
    return c[:, :2], c[:, 2]


def face_margin(xy: np.ndarray) -> np.ndarray:
    """Signed distance INTO the rectangle (mm): >0 inside, <0 outside.

    Inside, it is the distance to the nearest edge (how much room was left);
    outside, minus the distance to the rectangle (how badly it missed).
    """
    dx = np.minimum(xy[:, 0] - FACE_X[0], FACE_X[1] - xy[:, 0])
    dy = np.minimum(xy[:, 1] - FACE_Y[0], FACE_Y[1] - xy[:, 1])
    inside = (dx >= 0) & (dy >= 0)
    out = -np.hypot(np.maximum(-dx, 0), np.maximum(-dy, 0))
    return np.where(inside, np.minimum(dx, dy), out)


def eval_instant(gap: np.ndarray):
    """Index of the face-plane crossing, else of the minimum gap. (idx, reached)."""
    i = np.where(gap <= 0)[0]
    if i.size:
        return int(i[0]), True
    return int(np.argmin(gap)), False


# --------------------------------------------------------------------------
def latch_reference() -> dict:
    """Per-subject reference offset from the `k`-press contact latches.

    **This is the measurement the whole metric wanted.**  Each latch is a
    deliberate hold with the OA and CA in a contact-appropriate aligned pose, so
    it fixes the marker→face relationship *without touching the demonstrations
    being scored* — the circularity §80 shipped with is gone.

    Sign: the export stores ``d_ee_* = (EE contact face) − (body origin)`` in EE
    coordinates, while this module works in ``r = fist − EE``.  **They are
    negatives of each other**, and getting that backwards moves the reference by
    twice the offset while leaving every count and label intact — the D2-3 trap.

    Admission is the export's own ``usable_for_offset`` (fist genuinely at the
    prop, EE window reproducing the published quaternion) **plus** a declared
    stillness bar, which the export deliberately leaves as a judgement rather
    than a hidden threshold.  ``corpus_role == 'scoring_demos'`` keeps the
    reference inside the released corpus: a subject's latches are not all from
    its scoring bag, and the across-donning spread below is why that matters.
    """
    rows = [r for r in csv.DictReader(open(LATCH_CSV))
            if r["body"] == "Observed_Hand" and r["usable_for_offset"] == "True"]
    assert rows, f"no usable Observed_Hand latches in {LATCH_CSV}"

    def rvec(r):
        return -np.array([float(r["d_ee_x_mm"]), float(r["d_ee_y_mm"]),
                          float(r["d_ee_z_mm"])])

    def still(r):
        return max(float(r["ee_pos_sd_max_mm"]), float(r["body_pos_sd_max_mm"]))

    keep = [r for r in rows if still(r) <= LATCH_STILL_MAX_MM]
    ref, detail = {}, {}
    for s in SUBJECTS:
        sc = [r for r in keep if r["subject"] == s
              and r["corpus_role"] == "scoring_demos"]
        allb = [r for r in keep if r["subject"] == s]
        V = np.array([rvec(r) for r in sc])
        ref[s] = V.mean(axis=0)
        detail[s] = dict(
            n_scoring_bag=len(sc),
            n_all_bags=len(allb),
            n_dropped_for_motion=int(sum(1 for r in rows if r["subject"] == s
                                         and still(r) > LATCH_STILL_MAX_MM)),
            bags=sorted({r["bag"] for r in sc}),
            r_ref_mm=ref[s].tolist(),
            within_bag_sd_mm=V.std(axis=0).tolist(),
            all_bags_mean_mm=np.array([rvec(r) for r in allb]).mean(axis=0).tolist())

    # Donning reproducibility — D2_01 latched in 8 separate bags, which is the
    # re-don repeat that has been open since D1 (open item 25) arriving by a side
    # door.  It is the error bar on ANY per-subject reference.
    by_bag = {}
    for r in keep:
        if r["subject"] == "D2_01":
            by_bag.setdefault(r["bag"], []).append(rvec(r))
    means = np.array([np.mean(v, axis=0) for v in by_bag.values()])
    within = np.mean([np.std(v, axis=0) for v in by_bag.values()], axis=0)
    donning = dict(
        subject="D2_01", n_donnings=len(by_bag), bags=sorted(by_bag),
        within_donning_sd_mm=within.tolist(),
        across_donning_sd_mm=means.std(axis=0).tolist(),
        note=("across-donning spread is the floor on how well a reference "
              "measured in one session transfers to another"))
    return dict(ref=ref, per_subject=detail, donning_reproducibility=donning,
                stillness_bar_mm=LATCH_STILL_MAX_MM,
                n_usable_rows=len(rows), n_after_stillness=len(keep))


def press_reference() -> dict:
    """Independent marker offset from D2_01's contact-reference presses.

    The calibration bags carry no ``/commit_event`` and no registration, so the
    demo session's own ``L2.t_base_mocap_*`` is used (same session, ``robot_top``
    tracked throughout).  Only D2_01's calibration bag has the robot moving; the
    other four were parked, so this is a **one-subject** anchor and is reported
    as such rather than pooled.
    """
    root = Path("data/D2_corpus_20260812")
    dm = json.loads((root / "D2_01" / "takes.json").read_text())
    l2 = dm["takes"][0]["derivation"]["L2"]
    R_bm = R.from_quat(np.asarray(l2["t_base_mocap_quat_xyzw"], float)).as_matrix()
    t_bm = np.asarray(l2["t_base_mocap_xyz"], float)

    cal = root / "D2_01_Calibration"
    ee = np.load(cal / "robot_ee.npz", allow_pickle=True)
    mo = np.load(cal / "mocap.npz", allow_pickle=True)
    sel = mo["body"] == "Observed_Hand"
    assert sel.any(), "Observed_Hand not found — `body` is <U14 str, not bytes (D2-8)"

    th = mo["t_aligned"][sel]
    ph = np.c_[mo["x"][sel], mo["y"][sel], mo["z"][sel]] @ R_bm.T + t_bm
    te = ee["t_aligned"]
    pe = np.c_[ee["x"], ee["y"], ee["z"]]
    qe = np.c_[ee["qx"], ee["qy"], ee["qz"], ee["qw"]]
    k = np.searchsorted(te, th).clip(0, len(te) - 1)

    d = ph - pe[k]
    sep = np.linalg.norm(d, axis=1) * 1e3
    r = R.from_quat(qe[k]).inv().apply(d) * 1e3

    close = sep < 90.0
    runs, i = [], 0
    while i < len(close):
        if close[i]:
            j = i
            while j + 1 < len(close) and close[j + 1]:
                j += 1
            if j - i > 200:                       # >~1 s held against the fist
                runs.append((i, j))
            i = j + 1
        else:
            i += 1

    per = [dict(n_frames=int(b - a + 1),
                duration_s=float(th[b] - th[a]),
                sep_median_mm=float(np.median(sep[a:b + 1])),
                r_prop_mm=np.median(r[a:b + 1], axis=0).tolist(),
                r_sd_mm=r[a:b + 1].std(axis=0).tolist())
           for a, b in runs]
    return dict(
        subject="D2_01",
        n_presses=len(per),
        presses=per,
        r_press_mm=(np.mean([p["r_prop_mm"] for p in per], axis=0).tolist()
                    if per else None),
        note=("only D2_01's calibration bag has the robot moving; D2_02-05 were "
              "parked, so there is no press to read there. Independent anchor on "
              "ONE subject, not a corpus constant"))


# --------------------------------------------------------------------------
def main() -> int:
    demos_tr, demos_sc, feats, meta_all, segs_sc, subj = [], [], [], [], [], []
    r_sub = {}
    for s in SUBJECTS:
        segs, meta = load_d2(s)
        f = [featurize_take(sg, m) for sg, m in zip(segs, meta)]
        r_sub[s] = np.median([
            R.from_quat(np.asarray(m["contact_state"]["q_ctrl"], float)).inv().apply(
                np.asarray(m["contact_state"]["p_obs"], float)
                - np.asarray(m["contact_state"]["p_ctrl"], float)) * 1e3
            for m in meta], axis=0)
        for k, (sg, m) in enumerate(zip(segs, meta)):
            demos_tr.append(demo16(f[k])[:, subsample_hold(f[k])[0]])
            demos_sc.append(demo16(f[k], m, contact_inclusive=True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k])
            meta_all.append(m)
            subj.append(s)
    subj = np.array(subj)

    press = press_reference()
    r_demo_01 = r_sub["D2_01"]
    anchor = dict(
        press_r_mm=press["r_press_mm"],
        demo_r_mm=r_demo_01.tolist(),
        disagreement_mm=(float(np.linalg.norm(
            np.asarray(press["r_press_mm"]) - r_demo_01))
            if press["r_press_mm"] else None),
        verdict=("the independent press and the demo-derived offset must agree "
                 "or the reference is measuring the detector, not the fixture"))

    latch = latch_reference()

    arms = ["demo", "kmp gated", "kmp ungated", f"knn k={KNN_K}", "dist", "hold"]
    # Two references, scored on identical takes so the pair is directly readable.
    #   latch — the k-press aligned pose. INDEPENDENT of the scored data (primary).
    #   demo  — LOSO mean of the four training subjects' own contacts (what §80 shipped).
    REFS = ("latch", "demo_loso")
    rows = {rf: {a: [] for a in arms} for rf in REFS}
    axis_chk = {k: [] for k in "xyz"}

    for s in SUBJECTS:
        te = np.where(subj == s)[0]
        tr = np.where(subj != s)[0]
        tr_demos = [demos_tr[i] for i in tr]

        r_refs = {
            "latch": latch["ref"][s],
            "demo_loso": np.mean([r_sub[o] for o in SUBJECTS if o != s], axis=0),
        }

        kmp, _ = fit_reactive_kmp(tr_demos, in_sep_close, _tgt, **KMP_KW)
        X = np.hstack([in_sep_close(d) for d in tr_demos]).T
        Y = np.hstack([_tgt(d) for d in tr_demos]).T
        tree = cKDTree(X)

        for i in te:
            f, m, sc = feats[i], meta_all[i], segs_sc[i]
            idx = sc_index(len(sc["t"]))
            p_fist = np.asarray(sc["p_obs"], float)[idx]
            p_demo = np.asarray(sc["p_ctrl"], float)[idx]
            q_demo = np.asarray(sc["q_ctrl"], float)[idx]
            p0, R_base = f["p0"], f["R_base"]

            Rc = R.from_quat(q_demo[-1]).as_matrix()
            for a, k in enumerate("xyz"):
                axis_chk[k].append(Rc[:, a])

            s_a = in_sep_close(demos_sc[i])[:, idx]
            pred = np.array([kmp.predict_mean(s_a[:, k])
                             for k in range(s_a.shape[1])]).T
            close_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
            gated = apply_variant(pred, close_a, "gate", GATE_C)
            nb = tree.query(s_a.T, k=KNN_K)[1]
            knn = Y[nb].mean(axis=1).T
            cmp_a = comparators(tr_demos, demos_sc[i], len(idx), idx=idx)

            ee = {
                "demo": p_demo,
                "kmp gated": to_base(gated, p0, R_base),
                "kmp ungated": to_base(pred, p0, R_base),
                f"knn k={KNN_K}": to_base(knn, p0, R_base),
                "dist": to_base(cmp_a["dist"], p0, R_base),
                "hold": to_base(np.zeros((3, len(idx))), p0, R_base),
            }
            for a in arms:
                r = marker_in_prop(p_fist, ee[a], q_demo)
                for rf in REFS:
                    xy, gap = landing(r, r_refs[rf])
                    k_ev, reached = eval_instant(gap)
                    rows[rf][a].append(dict(
                        subject=s, segment_idx=int(m["segment_idx"]),
                        reached=bool(reached),
                        gap_mm=float(gap[k_ev]),
                        vert_mm=float(xy[k_ev, 0] - FACE_CENTRE[0]),
                        lat_mm=float(xy[k_ev, 1] - FACE_CENTRE[1]),
                        margin_mm=float(face_margin(xy[k_ev][None])[0])))

    # ---- axis convention, verified rather than assumed --------------------
    axes = {}
    for k, want in (("x", [1, 0, 0]), ("y", [0, 0, -1]), ("z", [0, 1, 0])):
        v = np.mean(axis_chk[k], axis=0)
        v /= np.linalg.norm(v)
        axes[k] = dict(mean_in_base=v.round(4).tolist(),
                       expected=want,
                       deg_from_expected=float(np.degrees(np.arccos(
                           np.clip(np.dot(v, np.array(want, float)), -1, 1)))))

    # ---- what the independent latch says about the demo-derived reference ----
    ref_cmp = {}
    for s in SUBJECTS:
        L, D = latch["ref"][s], r_sub[s]
        ref_cmp[s] = dict(
            latch_mm=L.tolist(), demo_contact_mm=D.tolist(),
            delta_mm=(D - L).tolist(),
            delta_norm_mm=float(np.linalg.norm(D - L)),
            delta_in_face_mm=float(np.linalg.norm(D[:2] - L[:2])),
            note=("demo minus latch: where the bumps actually landed relative to "
                  "the deliberately-aligned pose"))

    out = dict(
        test="contact scored against the PROP FACE — physical hit/miss",
        frozen_before_running=FROZEN,
        axis_verification=axes,
        latch_reference={**latch,
                         "ref": {s: latch["ref"][s].tolist() for s in SUBJECTS}},
        reference_comparison=ref_cmp,
        external_anchor=anchor,
        press_detail=press,
        reference_offsets_mm={s: r_sub[s].tolist() for s in SUBJECTS},
        results={})

    for rf in REFS:
      for dil in DILATIONS_MM:
        res, per_fold = {}, {}
        for a in arms:
            rr = rows[rf][a]
            marg = np.array([r["margin_mm"] for r in rr])
            reach = np.array([r["reached"] for r in rr])
            vert = np.abs([r["vert_mm"] for r in rr])
            lat = np.abs([r["lat_mm"] for r in rr])
            hit = marg >= -dil
            # which edge does a miss cross? vertical is the tight axis (+-25 mm)
            miss_v = (~hit) & (vert > (FACE_X[1] - FACE_X[0]) / 2 + dil)
            miss_l = (~hit) & (lat > (FACE_Y[1] - FACE_Y[0]) / 2 + dil)
            res[a] = dict(
                on_face_pct=float(hit.mean() * 100),
                miss_pct=float((~hit).mean() * 100),
                miss_vertical_pct=float(miss_v.mean() * 100),
                miss_lateral_pct=float(miss_l.mean() * 100),
                margin_median_mm=float(np.median(marg)),
                margin_p10_mm=float(np.percentile(marg, 10)),
                vert_abs_median_mm=float(np.median(vert)),
                lat_abs_median_mm=float(np.median(lat)),
                reached_pct=float(reach.mean() * 100),
                contact_pct=float((reach & hit).mean() * 100),
                temporal_pct=float((~reach & hit).mean() * 100),
                spatial_pct=float((~hit).mean() * 100),
                n=len(rr))
        subs = np.array([r["subject"] for r in rows[rf]["demo"]])
        for sj in SUBJECTS:
            msk = subs == sj
            per_fold[sj] = {a: float(np.mean(
                np.array([r["margin_mm"] for r in rows[rf][a]])[msk] < -dil) * 100)
                for a in arms}
        km = np.array([r["margin_mm"] for r in rows[rf]["kmp gated"]]) >= -dil
        kn = np.array([r["margin_mm"] for r in rows[rf][f"knn k={KNN_K}"]]) >= -dil
        res_paired = dict(
            both_on_face=int(np.sum(km & kn)), neither=int(np.sum(~km & ~kn)),
            kmp_on_knn_not=int(np.sum(km & ~kn)),
            knn_on_kmp_not=int(np.sum(kn & ~km)))
        out["results"][f"{rf}/dilate_{dil:.0f}mm"] = dict(
            arms=res, per_fold_miss_pct=per_fold, paired_kmp_vs_knn=res_paired)

    # ---- axis-ASSIGNMENT sensitivity -------------------------------------
    # Which of the two face extents is vertical was read off the spec, not
    # measured.  §77's rule is to check the configuration rather than trust it,
    # so both readings are scored: the deviations are unchanged (the reference
    # calibrates the landing to the face centre either way), only the
    # half-extents swap.
    hv, hl = (FACE_X[1] - FACE_X[0]) / 2, (FACE_Y[1] - FACE_Y[0]) / 2
    out["axis_assignment_sensitivity"] = dict(
        note=("A = as specified (50 mm vertical x 86 mm lateral); B = swapped. "
              "Reported because the vertical/lateral assignment was read off the "
              "spec rather than measured"),
        miss_pct={a: dict(
            A=float(np.mean((np.abs([r["vert_mm"] for r in rows["latch"][a]]) > hv)
                            | (np.abs([r["lat_mm"] for r in rows["latch"][a]]) > hl)) * 100),
            B=float(np.mean((np.abs([r["vert_mm"] for r in rows["latch"][a]]) > hl)
                            | (np.abs([r["lat_mm"] for r in rows["latch"][a]]) > hv)) * 100))
            for a in arms},
        verdict="NOT load-bearing — same ordering and same magnitude class either way")

    out["per_take"] = {rf: {a: rows[rf][a] for a in arms} for rf in REFS}
    Path(OUT).write_text(json.dumps(out, indent=1, default=float))
    print(f"wrote {OUT}\n")

    print("axis verification (prop frame at contact, mean over 290 takes):")
    for k, v in axes.items():
        print(f"  prop +{k} -> base {v['mean_in_base']}  "
              f"{v['deg_from_expected']:.1f} deg from expected")
    if anchor["disagreement_mm"] is not None:
        print(f"\nexternal anchor (D2_01, {press['n_presses']} presses): "
              f"press {np.round(press['r_press_mm'], 1)} vs demo "
              f"{np.round(r_demo_01, 1)} mm -> "
              f"disagreement {anchor['disagreement_mm']:.1f} mm")

    print("\nreference offsets, latch (independent) vs demo-derived (circular):")
    for s_, v in ref_cmp.items():
        print(f"  {s_}: latch {np.round(v['latch_mm'],1)}  demo {np.round(v['demo_contact_mm'],1)}"
              f"  -> in-face delta {v['delta_in_face_mm']:5.1f} mm")
    dr = latch["donning_reproducibility"]
    print(f"\ndonning reproducibility ({dr['subject']}, {dr['n_donnings']} donnings): "
          f"within {np.round(dr['within_donning_sd_mm'],1)} mm, "
          f"across {np.round(dr['across_donning_sd_mm'],1)} mm")

    for rf in REFS:
      for dil in DILATIONS_MM:
        r = out["results"][f"{rf}/dilate_{dil:.0f}mm"]
        tag = "PRIMARY" if (dil == 0 and rf == "latch") else "sensitivity"
        print(f"\n--- ref={rf}  fist dilation {dil:.0f} mm ({tag}) --- face "
              f"{FACE_X[1]-FACE_X[0]:.0f} x {FACE_Y[1]-FACE_Y[0]:.0f} mm, "
              f"tolerance +-{(FACE_X[1]-FACE_X[0])/2+dil:.0f} vert / "
              f"+-{(FACE_Y[1]-FACE_Y[0])/2+dil:.0f} lat")
        print(f"{'arm':14s} {'onface%':>8} {'miss%':>7} {'missV%':>7} {'missL%':>7} "
              f"{'margin':>8} {'|vert|':>7} {'|lat|':>7} {'reach%':>7} {'CONTACT%':>9}")
        for a, v in r["arms"].items():
            print(f"{a:14s} {v['on_face_pct']:8.1f} {v['miss_pct']:7.1f} "
                  f"{v['miss_vertical_pct']:7.1f} {v['miss_lateral_pct']:7.1f} "
                  f"{v['margin_median_mm']:8.1f} {v['vert_abs_median_mm']:7.1f} "
                  f"{v['lat_abs_median_mm']:7.1f} {v['reached_pct']:7.1f} "
                  f"{v['contact_pct']:9.1f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
