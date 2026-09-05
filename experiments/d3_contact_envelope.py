#!/usr/bin/env python3
"""D3 — THE PER-PERSON CONTACT ENVELOPE, measured from the demonstrations.

⚑ RAISED BY ERIC 2026-09-05, and it is the right objection: *a metric that does not
capture the ground truth is being accepted because it flatters the models, and a
reviewer will say so.*  Every region-membership rate now in the record
(`on-face`, `accept`, `arrives`, `arr and face`) is a threshold on a quantity whose
per-take spread is ~+-20 mm, and all of them score the fitted models ABOVE the
demonstrations the models were fitted to.

THE PROPOSAL BEING TESTED.  Now that the contact cut is force-verified
(`d3_contact_cut`: F/T impulse > 8 N, combined with the fist's deepest point) and
post-arrival retreats are gated out (`no_post_arrival_retreat`), the contact
instants are trustworthy enough to measure, per person, **where contact actually
happens and how far it varies** -- and to calibrate the acceptance region from THAT
rather than from the fixture rectangle or from a static press.

⚑ **FROZEN BEFORE RUNNING.**

Coordinates      face coordinates via `landing(marker_in_prop(...), r_ref)`,
                 FACE_CENTRE-relative.  `vert = xy[:,0]-FACE_CENTRE[0]`,
                 `lat = xy[:,1]-FACE_CENTRE[1]`.  ⚑ By construction of `landing`,
                 the STATIC LATCH reference sits at **(0, 0)** -- so the
                 demonstration centroid IS the static-to-dynamic offset, with no
                 further arithmetic.
Instant          the DEMONSTRATION's own contact frame (the F/T-verified cut, the
                 last frame of the scoring segment).  ⛔ NOT the `eval_instant`
                 two-branch rule -- that rule is what is under suspicion.
Population       admitted, scored, non-abort takes (cell != 'A').

QUESTIONS, and what each would show:

Q1  Per-person dynamic centroid and spread.  ⚑ This is the object the whole metric
    family has been missing: an empirical distribution of aligned human contact.
Q2  Static vs dynamic.  A centroid far from (0,0) means the deliberate calibration
    press does NOT predict where that person actually bumps -- which would explain
    why a latch-referenced threshold is a coin flip.
Q3  ⚑ IS THE STATED BAND CONSERVATIVE?  Eric's hypothesis: people fine-tuned their
    up/down/left/right bounds statically and understated what they accept in the
    dynamic interaction.  Test = compare the band's extents against the
    demonstration contact percentiles ON THE SAME AXES.  Band NARROWER than real
    bumps => conservative, and `accept %` 56.9 is the band's fault, not the
    interaction's.
Q4  Coverage curve of `centroid +- k*sd` over held-out demonstration takes
    (LEAVE-ONE-TAKE-OUT within subject, so the take being scored never contributes
    to its own envelope).  ⛔ Reported as a CURVE, never as a pass rate -- picking
    the k that yields a target coverage is exactly the bar-tuning this work exists
    to stop.

⛔ WHAT THIS CANNOT DO.  It cannot say a divergence is ACCEPTABLE TO THE PERSON --
only that it occurred in a real bump that the F/T channel confirms happened.
Acceptability is the live trial's question (§78).  ⛔ And an envelope fitted to the
demonstrations makes the demonstrations pass BY CONSTRUCTION unless it is
cross-validated, which is why Q4 is leave-one-take-out and why no model number
here is a headline.
"""
import sys, json
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path('/home/eric/Devel/kmp')))
import eval.d1_arrival as A
from experiments.d2_prop_face import (FACE_CENTRE, landing, marker_in_prop,
                                      face_margin)
from experiments.d3_admission import sets
from experiments.d3_contact_offset import run as offset_run
from experiments.dataset_d3 import load_d3, subjects

OUT = "notes/d3/contact_envelope.json"
KS = [1.0, 1.5, 2.0, 2.5, 3.0]


def main():
    subs = subjects(); meta = []; segs = []
    for s in subs:
        sg_, m_ = load_d3(s)
        for sg, m in zip(sg_, m_):
            segs.append(A.scoring_seg(sg, m)); meta.append(m)
    refs = {s: np.asarray(v, float) for s, v in offset_run()["reference_mm"].items()}
    S = sets(meta); SC = [i for i in S["score"] if meta[i]["cell"] != "A"]

    pts = {s: [] for s in subs}
    for i in SC:
        sc, m = segs[i], meta[i]
        r = marker_in_prop(np.asarray(sc["p_obs"], float),
                           np.asarray(sc["p_ctrl"], float),
                           np.asarray(sc["q_ctrl"], float))
        xy, gap = landing(r, refs[m["subject"]])
        pts[m["subject"]].append([float(xy[-1, 0] - FACE_CENTRE[0]),
                                  float(xy[-1, 1] - FACE_CENTRE[1]),
                                  float(gap[-1])])

    # ⚑ The bounds come from CALIBRATION presses, which the contact cut does not
    # touch, so reading the shipped artifact is correct here and not a cross-cut
    # contamination (§127.17).  Stated rather than assumed.
    bands = json.loads(Path("notes/d3/accept_band.json").read_text()).get("bands", {})

    per, cov = {}, {k: [] for k in KS}
    for s in subs:
        P = np.asarray(pts[s], float)
        if P.size == 0:
            continue
        v, l = P[:, 0], P[:, 1]
        b = (bands.get(s, {}) or {}).get("25", {})
        # Q4 -- leave-one-take-out envelope, per subject
        for k in KS:
            ok = []
            for j in range(len(P)):
                m_ = np.ones(len(P), bool); m_[j] = False
                c, sd = P[m_, :2].mean(0), P[m_, :2].std(0, ddof=1)
                ok.append(bool(np.all(np.abs(P[j, :2] - c) <= k * sd)))
            cov[k].extend(ok)
        per[s] = dict(
            n=len(P),
            centroid_vert_mm=round(float(v.mean()), 2),
            centroid_lat_mm=round(float(l.mean()), 2),
            centroid_radius_mm=round(float(np.hypot(v.mean(), l.mean())), 2),
            sd_vert_mm=round(float(v.std(ddof=1)), 2),
            sd_lat_mm=round(float(l.std(ddof=1)), 2),
            demo_vert_p5_p95=[round(float(np.percentile(v, 5)), 1),
                              round(float(np.percentile(v, 95)), 1)],
            demo_lat_p5_p95=[round(float(np.percentile(l, 5)), 1),
                             round(float(np.percentile(l, 95)), 1)],
            band_25=({k2: b.get(k2) for k2 in ("up", "down", "left", "right")}
                     if b else None),
            band_complete=bool(b.get("complete")) if b else False)
        if b and b.get("complete"):
            # Q3 -- band extent vs realized bump extent, same axes, same sign
            per[s]["band_vs_demo"] = dict(
                up_band=b["up"], up_demo_p95=per[s]["demo_vert_p5_p95"][1],
                down_band=b["down"], down_demo_p5=per[s]["demo_vert_p5_p95"][0],
                left_band=b["left"], left_demo_p95=per[s]["demo_lat_p5_p95"][1],
                right_band=b["right"], right_demo_p5=per[s]["demo_lat_p5_p95"][0],
                band_narrower_than_bumps=bool(
                    (per[s]["demo_vert_p5_p95"][1] > b["up"]) or
                    (per[s]["demo_vert_p5_p95"][0] < b["down"]) or
                    (per[s]["demo_lat_p5_p95"][1] > b["left"]) or
                    (per[s]["demo_lat_p5_p95"][0] < b["right"])))

    # ------------------------------------------------------------------
    # Q5 -- apply the SAME envelope to every arm, like-for-like.
    # ⚑ Uses the cached LOSO landing positions so no refit is needed; every arm
    # (demonstration included) is therefore taken at the SAME eval instant, which
    # is what makes the columns comparable.
    # ⚑ TWO DECLARATIONS THAT MUST TRAVEL WITH THIS TABLE:
    #  1. The envelope is a SCORING COVARIATE derived from the test subject's own
    #     demonstrations.  It is never a model input and never enters training --
    #     the same rule `CALIBRATION.md` §6 places on the acceptance band.
    #  2. The demonstration is scored LEAVE-ONE-TAKE-OUT (its own take excluded
    #     from the envelope that judges it); the models are scored against the
    #     full envelope.  ⚑ That HANDICAPS the demonstration, so a demonstration
    #     lead is a lower bound on the true gap, never an artifact of the rule.
    model_tbl = None
    try:
        L = json.loads(Path("notes/d3/loso_n8_recut.json").read_text())
        F = L["arms"]["shipped"]["folds"]
        arms_m = ["demo", "kmp_gated", "knn_k100", "dist", "hold"]
        XY = {a: {} for a in arms_m}
        for fold, v in F.items():
            for a in arms_m:
                if a in v.get("face_xy", {}):
                    XY[a][fold] = np.asarray(v["face_xy"][a], float) - FACE_CENTRE[:2]
        model_tbl = {}
        for k in KS:
            col = {}
            for a in arms_m:
                ok = []
                for fold, Xa in XY[a].items():
                    D = XY["demo"][fold]
                    for j in range(len(Xa)):
                        if a == "demo":
                            mm = np.ones(len(D), bool); mm[j] = False
                            c, sd = D[mm].mean(0), D[mm].std(0, ddof=1)
                        else:
                            c, sd = D.mean(0), D.std(0, ddof=1)
                        ok.append(bool(np.all(np.abs(Xa[j] - c) <= k * sd)))
                col[a] = round(100.0 * float(np.mean(ok)), 2)
            model_tbl[str(k)] = col
    except Exception as e:                                   # pragma: no cover
        print(f"[warn] model table skipped: {e}")

    # ------------------------------------------------------------------
    # Q6 -- DOES THE SAME CONSTRUCTION FIX ARRIVAL?  (Eric, 2026-09-05)
    # Arrival lives on the along-NORMAL axis, not in-plane, so the envelope above
    # does not answer it.  But the same calibration is available: at the
    # F/T-verified contact the demonstration's own gap has a DISTRIBUTION, and if
    # its centre is not zero then `g <= 0` is the wrong bar by construction.
    # ⛔ The gap here is `landing()`'s third component -- the along-normal
    # separation in the PROP frame -- not `d1_arrival.gap`'s projection onto the
    # closing axis.  They are different quantities; stated, not conflated.
    gaps = {s: np.asarray(pts[s], float)[:, 2] for s in subs if pts[s]}
    GALL = np.concatenate([gaps[s] for s in gaps])
    arrival_axis = dict(
        note=("the demonstration's OWN along-normal gap at force-verified contact. "
              "A non-zero centre means `g <= 0` is mis-placed by construction."),
        pooled_median_mm=round(float(np.median(GALL)), 2),
        pooled_sd_mm=round(float(GALL.std(ddof=1)), 2),
        pooled_p5_p95_mm=[round(float(np.percentile(GALL, 5)), 2),
                          round(float(np.percentile(GALL, 95)), 2)],
        frac_at_or_below_zero_pct=round(100.0 * float(np.mean(GALL <= 0)), 2),
        per_subject={s: dict(median_mm=round(float(np.median(g)), 2),
                             sd_mm=round(float(g.std(ddof=1)), 2),
                             frac_le_zero_pct=round(100.0 * float(np.mean(g <= 0)), 2))
                     for s, g in gaps.items()})

    ALL = np.vstack([np.asarray(pts[s], float) for s in subs if pts[s]])
    doc = dict(
        test="per-person CONTACT ENVELOPE from force-verified demonstrations "
             "(Eric, 2026-09-05)",
        frozen_before_running=dict(
            coordinates="face coords, FACE_CENTRE-relative; latch reference at (0,0)",
            instant="the demonstration's own F/T-verified contact frame",
            population="admitted, scored, non-abort (cell != A)",
            ks=KS,
            refusals=["no k chosen from a coverage target",
                      "acceptability is NOT measured -- only occurrence"]),
        pooled=dict(
            n=int(len(ALL)),
            centroid_vert_mm=round(float(ALL[:, 0].mean()), 2),
            centroid_lat_mm=round(float(ALL[:, 1].mean()), 2),
            sd_vert_mm=round(float(ALL[:, 0].std(ddof=1)), 2),
            sd_lat_mm=round(float(ALL[:, 1].std(ddof=1)), 2),
            within_subject_sd_vert_mm=round(float(np.mean(
                [per[s]["sd_vert_mm"] for s in per])), 2),
            within_subject_sd_lat_mm=round(float(np.mean(
                [per[s]["sd_lat_mm"] for s in per])), 2),
            between_subject_sd_of_centroid_vert_mm=round(float(np.std(
                [per[s]["centroid_vert_mm"] for s in per], ddof=1)), 2),
            between_subject_sd_of_centroid_lat_mm=round(float(np.std(
                [per[s]["centroid_lat_mm"] for s in per], ddof=1)), 2)),
        loto_coverage_pct={str(k): round(100.0 * float(np.mean(cov[k])), 2)
                           for k in KS},
        per_subject=per,
        envelope_by_arm_pct=model_tbl,
        arrival_axis=arrival_axis,
        envelope_declarations=[
            "the envelope is a SCORING COVARIATE from the test subject's own "
            "demonstrations; never a model input, never in training",
            "the demonstration is scored LEAVE-ONE-TAKE-OUT and the models against "
            "the full envelope, so a demonstration lead is a LOWER BOUND",
            "report the CURVE over k; no k is chosen from a coverage target"],
        status="MEASUREMENT -- no metric adopted, no threshold chosen")
    Path(OUT).write_text(json.dumps(doc, indent=1))
    print(json.dumps({k: doc[k] for k in
                      ("pooled", "loto_coverage_pct", "arrival_axis")},
                     indent=1))
    for s, d in per.items():
        print(f"{s:<18} c=({d['centroid_vert_mm']:>6.1f},{d['centroid_lat_mm']:>6.1f}) "
              f"sd=({d['sd_vert_mm']:>5.1f},{d['sd_lat_mm']:>5.1f}) "
              f"band={'Y' if d['band_complete'] else '-'} "
              f"narrower={d.get('band_vs_demo',{}).get('band_narrower_than_bumps')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
