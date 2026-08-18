"""Ball-model contact check — can the fist be modelled as a ball about the marker?

**The question (Eric, 2026-08-18).**  §80/§81 score contact by shifting the fist
marker by a per-subject reference offset ``m`` and asking whether the shifted
point lands inside the 50 x 86 mm prop face.  That test is **direction-dependent**:
it assumes the contact patch sits in a fixed direction from the marker, which §84
showed is a *behavioural* variable, not a fixture constant.  It also carries a
**global** fist-extent dilation (0/15/30 mm) while fists plainly differ in size.

§84 floated the alternative: model the fist as a **ball of radius R about the
marker** and ask whether that ball touches the face rectangle.  No offset
direction appears, so the metric would be immune to which part of the fist landed
— and R could be measured **per subject** from the `k`-press latches.

**This script tests that proposal and it FAILS, for a geometric reason that is
visible before any model is scored.**  Four diagnostics, in the order that
localises the failure:

1. **Where the marker actually is.**  At contact the marker sits ~54 mm *above*
   the face's top edge, in the prop frame.  A sphere centred there touches the
   face **plane** at the point directly below its centre — 54 mm above the
   rectangle.  **A marker-centred ball can never land on the face.**  It registers
   a "hit" only by grazing the rectangle's top *edge* in 3-D, which is an
   arrival test, not a placement test.
2. **The arrival conflation this produces**, measured: the demonstration's takes
   that *did* reach the face plane pass the ball test LESS often than the takes
   that did not.  A placement metric cannot behave that way; §79/§87's whole
   point was to stop charging temporal lag as spatial error.
3. **The radius convention does not rescue it.**  Scored under both the naive
   ``R = ||r_ref||`` and the geometrically correct tangency radius
   ``R = dist(r_ref -> rectangle)``.
4. **The fix collapses to what already ships.**  Centring the ball on the *fist*
   rather than the marker requires the offset ``m`` — the direction-dependence the
   proposal existed to remove — and once ``m`` is applied a sphere's tangency point
   is directly below its centre, so the test becomes the point model dilated by the
   ball's in-plane footprint.  **That is exactly the 0/15/30 mm dilation sensitivity
   already in prop_face.json.**  Verified numerically here rather than argued.

**The per-subject radius question is therefore VOID, not answered.**  It is
reported anyway, because a void result and a null result are different things
(§58) and the numbers show what the proposal would have concluded.

**Frozen before running** (corpus-fatigue rule): the criterion, both radius
conventions, the three radius-source arms and the reproduction gate.  Nothing is
tuned to the outcome.

**Reproduction gate.**  This runs off ``notes/d2/predictions/`` rather than
refitting, so it FIRST reproduces ``prop_face.json``'s point-model on-face % from
the cache.  If that does not agree to <0.1 pt, every number below is void.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from experiments.d2_contact_offset import latch_reference
from experiments.d2_prop_face import (FACE_CENTRE, FACE_X, FACE_Y, eval_instant,
                                      face_margin, landing, marker_in_prop)

PRED = Path("notes/d2/predictions")
OUT = "notes/d2/ball_model.json"
SUBJECTS = ("D2_01", "D2_02", "D2_03", "D2_04", "D2_05")
ARMS = {"demo": "demo", "kmp gated": "kmp_gated", "kmp ungated": "kmp_ungated",
        "knn k=100": "knn", "dist": "dist", "hold": "hold"}

FROZEN = dict(
    question="does the fist's EXTENT have to be measured per subject, or is it a corpus constant?",
    proposal="§84 — model the fist as a ball of radius R about the MARKER; contact iff the ball touches the face rectangle",
    criterion="CONTACT iff min_t dist(r(t), face rectangle) <= R, with r the marker in prop coordinates",
    distance="3-D point-to-rectangle: dx,dy clamped out-of-range distances in the face plane, dz = |r_z|",
    radius_convention=dict(
        norm="R = ||r_ref||, the naive reading of 'fist radius'",
        tangency="R = dist(r_ref -> rectangle), the radius at which the reference press is exactly tangent"),
    radius_source=dict(
        per_subject="R_s from that subject's own k-press latches",
        loso_pooled="mean over the OTHER FOUR subjects (honest: a stranger's fist size is unknown)",
        pooled="mean over all five (upper bound on the cost of pooling)"),
    decision="per_subject vs loso_pooled — but read the geometry and arrival-conflation diagnostics FIRST",
    reproduction_gate="point-model on-face % recomputed from the cache must match prop_face.json (latch/dilate_0mm) to <0.1 pt",
    not_fitted="R comes from the latch measurement only; nothing is tuned to on-face %",
)


def dist_to_face(r_mm: np.ndarray) -> np.ndarray:
    """3-D distance from each position to the face RECTANGLE (mm)."""
    z = np.zeros(len(r_mm))
    dx = np.maximum.reduce([FACE_X[0] - r_mm[:, 0], z, r_mm[:, 0] - FACE_X[1]])
    dy = np.maximum.reduce([FACE_Y[0] - r_mm[:, 1], z, r_mm[:, 1] - FACE_Y[1]])
    return np.sqrt(dx ** 2 + dy ** 2 + r_mm[:, 2] ** 2)


def _per_take_r() -> list[dict]:
    """Marker track in prop coords per take per arm, from the frozen cache."""
    out = []
    for s in SUBJECTS:
        z = np.load(PRED / f"{s}.npz")
        seg = z["a_segment_idx"]
        for sg in np.unique(seg):
            k = seg == sg
            q, fist = z["a_q_demo"][k], z["a_fist"][k]
            rec = dict(subject=s, segment_idx=int(sg))
            for arm, tag in ARMS.items():
                rec[arm] = marker_in_prop(fist, z[f"a_ee_{tag}"][k], q)
            out.append(rec)
    return out


def main() -> int:
    latch = latch_reference()
    r_ref = {s: np.asarray(latch["ref"][s], float) * 1e3 for s in SUBJECTS}  # m -> mm
    takes = _per_take_r()
    assert len(takes) == 290, f"expected 290 takes, got {len(takes)}"

    # ---- reproduction gate: point model, recomputed from the cache -------
    point = {a: {} for a in ARMS}
    for a in ARMS:
        point[a] = [dict(subject=t["subject"], **_point_eval(t[a], r_ref[t["subject"]]))
                    for t in takes]
    ref = json.load(open("notes/d2/prop_face.json"))["results"]["latch/dilate_0mm"]["arms"]
    gate, worst = {}, 0.0
    for a in ARMS:
        got = float(np.mean([r["on_face"] for r in point[a]]) * 100)
        want = ref[a]["on_face_pct"]
        gate[a] = dict(cache=round(got, 3), prop_face=round(want, 3),
                       delta_pt=round(got - want, 4))
        worst = max(worst, abs(got - want))
    passed = worst < 0.1
    print(f"REPRODUCTION GATE {'PASSED' if passed else 'FAILED'} (worst |d| = {worst:.4f} pt)")
    for a in ARMS:
        print(f"   {a:<13} cache {gate[a]['cache']:6.2f}   prop_face {gate[a]['prop_face']:6.2f}")
    if not passed:
        Path(OUT).write_text(json.dumps(dict(
            test="ball model", frozen_before_running=FROZEN,
            reproduction_gate=dict(passed=False, per_arm=gate)), indent=1))
        print("\n  cache is not the artifact prop_face scored — ball numbers VOID")
        return 1

    # ---- DIAGNOSTIC 1: where is the marker, relative to the face? --------
    mk = np.array([t["demo"][_point_eval(t["demo"], r_ref[t["subject"]])["idx"]]
                   for t in takes])
    above = float(np.median(mk[:, 0]) - FACE_X[1])
    geom = dict(
        marker_in_prop_at_contact_median_mm=[round(float(v), 1) for v in np.median(mk, axis=0)],
        face_x_mm=list(FACE_X), face_y_mm=list(FACE_Y),
        marker_above_top_edge_mm=round(above, 1),
        consequence=("a sphere centred on the marker is tangent to the face PLANE at the "
                     f"point directly below its centre, i.e. {above:.0f} mm above the "
                     "rectangle — a marker-centred ball can never LAND on the face; it "
                     "can only graze the top EDGE in 3-D, which is an arrival test"))
    print(f"\nDIAGNOSTIC 1 — marker sits {above:.1f} mm ABOVE the face's top edge at contact")
    print(f"   {geom['consequence']}")

    # ---- radii, both conventions x three sources -------------------------
    conv = dict(norm={s: float(np.linalg.norm(r_ref[s])) for s in SUBJECTS},
                tangency={s: float(dist_to_face(r_ref[s][None])[0]) for s in SUBJECTS})
    radii = {}
    for cn, base in conv.items():
        radii[cn] = dict(
            per_subject={s: base[s] for s in SUBJECTS},
            loso_pooled={s: float(np.mean([base[o] for o in SUBJECTS if o != s]))
                         for s in SUBJECTS},
            pooled={s: float(np.mean(list(base.values()))) for s in SUBJECTS})

    results, rowstore = {}, {}
    for cn in conv:
        for src, Rs in radii[cn].items():
            rows = {a: np.array([Rs[t["subject"]] - dist_to_face(t[a]).min()
                                 for t in takes]) for a in ARMS}
            rowstore[f"{cn}/{src}"] = rows
            subs = np.array([t["subject"] for t in takes])
            km, kn = rows["kmp gated"] >= 0, rows["knn k=100"] >= 0
            results[f"{cn}/{src}"] = dict(
                radius_mm={s: round(Rs[s], 2) for s in SUBJECTS},
                arms={a: dict(on_face_pct=float((rows[a] >= 0).mean() * 100),
                              margin_median_mm=float(np.median(rows[a])),
                              margin_p10_mm=float(np.percentile(rows[a], 10)),
                              n=len(rows[a])) for a in ARMS},
                per_fold_on_face_pct={sj: {a: float((rows[a][subs == sj] >= 0).mean() * 100)
                                           for a in ARMS} for sj in SUBJECTS},
                paired_kmp_vs_knn=dict(both=int((km & kn).sum()),
                                       neither=int((~km & ~kn).sum()),
                                       kmp_only=int((km & ~kn).sum()),
                                       knn_only=int((kn & ~km).sum())))

    # ---- DIAGNOSTIC 2: does the ball test conflate arrival? --------------
    conflate = {}
    for a in ARMS:
        reach = np.array([r["reached"] for r in point[a]])
        hit = rowstore["tangency/per_subject"][a] >= 0
        conflate[a] = dict(
            reached_pct=float(reach.mean() * 100),
            ball_hit_given_reached=(float(hit[reach].mean() * 100) if reach.any() else None),
            ball_hit_given_not_reached=(float(hit[~reach].mean() * 100)
                                        if (~reach).any() else None))
    d = conflate["demo"]
    print(f"\nDIAGNOSTIC 2 — arrival conflation (demonstration, tangency/per_subject)")
    print(f"   ball-hit | reached      {d['ball_hit_given_reached']:.1f} %")
    print(f"   ball-hit | NOT reached  {d['ball_hit_given_not_reached']:.1f} %")
    print("   a PLACEMENT metric cannot pass non-arriving takes more often than arriving ones")

    # ---- DIAGNOSTIC 4: the fixed version collapses to what ships ---------
    # Centre the ball on the FIST (c = r - m) instead of the marker.  A sphere is
    # tangent to the plane directly below its centre, so the landing point is
    # (c_x, c_y) — identical to the point model.  Verify rather than assert.
    agree = {}
    for a in ARMS:
        pm = np.array([r["on_face"] for r in point[a]])
        fb = []
        for t in takes:
            c = t[a] - (r_ref[t["subject"]] - FACE_CENTRE)
            i = int(np.argmin(np.abs(c[:, 2])))
            fb.append(face_margin(c[i, :2][None])[0] >= 0)
        fb = np.array(fb)
        agree[a] = dict(point_model_pct=float(pm.mean() * 100),
                        fist_centred_ball_pct=float(fb.mean() * 100),
                        n_discordant=int((pm != fb).sum()))
    print("\nDIAGNOSTIC 4 — fist-centred ball vs the shipped point model")
    for a in ARMS:
        g = agree[a]
        print(f"   {a:<15} {g['point_model_pct']:6.1f} vs {g['fist_centred_ball_pct']:6.1f}"
              f"   discordant {g['n_discordant']:3d}/290")
    print("   the fix needs the offset m — the direction-dependence the proposal removed —"
          "\n   and then reduces to the point model + a dilation, which already ships")

    # ---- the nominal decision (VOID, reported anyway) --------------------
    disc = {}
    for cn in conv:
        for a in ARMS:
            p = rowstore[f"{cn}/per_subject"][a] >= 0
            l = rowstore[f"{cn}/loso_pooled"][a] >= 0
            disc[f"{cn}/{a}"] = dict(
                per_subject_pct=float(p.mean() * 100), loso_pooled_pct=float(l.mean() * 100),
                delta_pt=float((p.mean() - l.mean()) * 100),
                n_discordant=int((p != l).sum()))

    rr = np.array(list(conv["tangency"].values()))
    out = dict(
        test="ball-model contact — can the fist be modelled as a ball about the MARKER?",
        verdict=("NO — the proposal is not implementable as a placement metric on this "
                 "fixture geometry.  The marker sits ~54 mm above the face's top edge, so "
                 "a marker-centred ball is tangent to the plane outside the rectangle and "
                 "registers hits only by grazing the top edge in 3-D — an ARRIVAL test.  "
                 "Centring the ball on the fist restores the offset direction the proposal "
                 "existed to remove and collapses to the point model + dilation already "
                 "shipped.  The per-subject-radius question is VOID, not answered."),
        frozen_before_running=FROZEN,
        reproduction_gate=dict(passed=True, worst_abs_delta_pt=round(worst, 4), per_arm=gate),
        diagnostic_1_geometry=geom,
        diagnostic_2_arrival_conflation=conflate,
        diagnostic_3_radius_conventions=dict(
            norm_mm={s: round(conv["norm"][s], 2) for s in SUBJECTS},
            tangency_mm={s: round(conv["tangency"][s], 2) for s in SUBJECTS},
            tangency_mean_mm=round(float(rr.mean()), 2),
            tangency_sd_mm=round(float(rr.std(ddof=1)), 2),
            within_subject_press_sd_mm={
                s: [round(v, 2) for v in latch["per_subject"][s]["within_bag_sd_mm"]]
                for s in SUBJECTS},
            n_presses={s: latch["per_subject"][s]["n_scoring_bag"] for s in SUBJECTS}),
        diagnostic_4_collapse=agree,
        results=results,
        per_subject_vs_loso_pooled=disc,
        point_model_for_comparison={a: round(ref[a]["on_face_pct"], 2) for a in ARMS})
    Path(OUT).write_text(json.dumps(out, indent=1))

    print(f"\non-face %        point(0mm)   ball tangency: per_subj / loso_pool / pooled")
    for a in ARMS:
        r = [results[f"tangency/{s}"]["arms"][a]["on_face_pct"]
             for s in ("per_subject", "loso_pooled", "pooled")]
        print(f"  {a:<15} {ref[a]['on_face_pct']:8.1f}   "
              f"{r[0]:9.1f} / {r[1]:9.1f} / {r[2]:7.1f}")
    print("\nper-subject vs LOSO-pooled radius (tangency) — VOID given diagnostics 1/2/4")
    for a in ARMS:
        g = disc[f"tangency/{a}"]
        print(f"  {a:<15} {g['per_subject_pct']:6.1f} vs {g['loso_pooled_pct']:6.1f}"
              f"   delta {g['delta_pt']:+.2f} pt   discordant {g['n_discordant']:3d}")
    print(f"\nwrote {OUT}")
    return 0


def _point_eval(r_mm: np.ndarray, r_ref_mm: np.ndarray) -> dict:
    """The shipped §80/§81 point-model verdict for one take/arm."""
    xy, gap = landing(r_mm, r_ref_mm)
    i, reached = eval_instant(gap)
    return dict(idx=i, reached=bool(reached),
                margin_mm=float(face_margin(xy[i][None])[0]),
                on_face=bool(face_margin(xy[i][None])[0] >= 0))


if __name__ == "__main__":
    raise SystemExit(main())
