"""W2 — does standoff cancel under a DERIVED commit?  (The P-cell test.)

**This is the derived commit's central falsifiable prediction, it has never been
tested, and it comes BEFORE any model fit.**

The claim under test
--------------------
D1 used a **fixed preset** commit pose.  There, a **231 mm** stance shift changed
the required correction by **141.5 mm** — against within-level scatter of
24.7–37.0 mm, making standoff the single largest driver of correction variation
in that corpus, larger than the whole commit-displacement grid (41 mm).  The
dependence was linear (a fit through near and far predicted nominal at 139.1 mm
against an actual 141.6 mm).

D2 derives the commit pose per take from the live observed torso.  If the
commit-relative frame does what it is claimed to do, **stance cancels by
construction** and that 141.5 mm collapses toward the noise floor.  A 141 mm
measured argument is what bought the derived commit; this is the check that it
was bought correctly.

Why this is testable here and was not on D1
-------------------------------------------
D1's stance probe was block F: **7 takes, contiguous**, so standoff was confounded
with time-in-session.  D2's P cell is **6 takes per subject, 30 corpus-wide,
stratified within every subject and interleaved** in randomized order with a
recorded seed.  The cell is otherwise clean: ``d`` fixed at 160 mm, δ = 0, speed
held at ``natural``, so standoff is the only factor moving.

**Power caveat, stated up front rather than discovered:** 30 takes is thin.
Expect a direction and an interval, not a tight coefficient — and say which one
was obtained.

Confound guards (§23 — both are mandatory, neither is optional)
---------------------------------------------------------------
* **De-tautologized target.**  The target is the **correction relative to
  commit**, not the absolute contact pose.  Absolute contact placement *must*
  track standoff — the person is standing somewhere else, so their fist arrives
  somewhere else — and regressing it would measure geometry, not model burden.
  That trivial version is computed too, as arm A, precisely so the contrast is
  visible and the real result cannot be mistaken for it.
* **Within-subject blocking.**  Standoff levels appear within every subject, so
  the pooled fit is run on subject-centred values.  Per-subject slopes are
  reported alongside, because a pooled slope over 5 people is a mean of 5 noisy
  numbers and should be readable as such.

Frozen before running (thresholds-before-results)
-------------------------------------------------
Reported as a **magnitude with an interval**, never a bare pass/fail — the D1
gate-reading rule.  ``CANCELS`` requires both:

1. the 231 mm-equivalent correction change is **below the within-level scatter**
   (i.e. standoff is no longer a leading driver), and
2. its 95 % CI **excludes D1's 141.5 mm**.

``FAILS_TO_CANCEL`` if the CI includes 141.5 mm.  Anything else is
``UNDERPOWERED`` — which at n = 30 is a real and acceptable outcome, and is
reported as such rather than rounded to a verdict.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from experiments.dataset_d2 import SUBJECTS, load_d2
from experiments.features_d2 import featurize_take

# ---- frozen constants (D1 comparator, CURRENT FOCUS / §33) ---- #
D1_STANCE_SHIFT_MM = 231.0
D1_CORRECTION_CHANGE_MM = 141.5
D1_WITHIN_LEVEL_SCATTER_MM = (24.7, 37.0)
N_BOOT = 10000
BOOT_SEED = 20260813


def _cluster_bootstrap(x, y, subj, n_boot=N_BOOT, seed=BOOT_SEED):
    """Slope CI, resampling **takes within subject** (subjects are the blocking
    unit, and there are only 5 of them, so the clusters are kept fixed and the
    takes inside them are resampled)."""
    rng = np.random.default_rng(seed)
    subs = np.unique(subj)
    out = []
    for _ in range(n_boot):
        idx = np.concatenate([
            rng.choice(np.where(subj == s)[0], size=(subj == s).sum(),
                       replace=True) for s in subs])
        xb, yb = x[idx], y[idx]
        # re-centre within subject on the resample
        for s in subs:
            k = subj[idx] == s
            if k.sum() > 1:
                xb[k] = xb[k] - xb[k].mean()
                yb[k] = yb[k] - yb[k].mean()
        denom = float(xb @ xb)
        if denom > 1e-12:
            out.append(float(xb @ yb) / denom)
    return np.percentile(out, [2.5, 97.5]) if out else (np.nan, np.nan)


def _slope(x, y):
    x = x - x.mean()
    y = y - y.mean()
    d = float(x @ x)
    return float(x @ y) / d if d > 1e-12 else np.nan


def run(subjects=SUBJECTS) -> dict:
    rows = []
    for s in subjects:
        segs, meta = load_d2(s)
        for sg, m in zip(segs, meta):
            if m["cell"] != "P":
                continue
            f = featurize_take(sg, m)
            rows.append(dict(
                subject=s, segment_idx=m["segment_idx"],
                order=m["realized_order_idx"],
                standoff_mm=m["standoff_m"] * 1e3,
                level=m["standoff_level"],
                # de-tautologized target: correction from commit, commit frame
                corr=f["Y"][:3, -1] * 1e3,
                # arm A (trivial contrast): absolute contact position, base frame
                contact_abs=(sg["p_ctrl"][-1]) * 1e3,
                commit_abs=f["p0"] * 1e3))

    subj = np.array([r["subject"] for r in rows])
    x = np.array([r["standoff_mm"] for r in rows])
    corr = np.array([r["corr"] for r in rows])              # (n,3)
    cabs = np.array([r["contact_abs"] for r in rows])        # (n,3)

    # subject-centred (within-subject blocking)
    xc = x.copy()
    corr_c, cabs_c = corr.copy(), cabs.copy()
    for s in np.unique(subj):
        k = subj == s
        xc[k] -= xc[k].mean()
        corr_c[k] -= corr_c[k].mean(axis=0)
        cabs_c[k] -= cabs_c[k].mean(axis=0)

    def _vec_result(y_c, y_raw, name):
        slopes = np.array([_slope(xc, y_c[:, j]) for j in range(3)])
        mag = float(np.linalg.norm(slopes))
        # CI on the D1-equivalent quantity, via the projection onto the fitted
        # direction (a scalar, so the bootstrap is well posed)
        u = slopes / max(np.linalg.norm(slopes), 1e-12)
        proj = y_c @ u
        lo, hi = _cluster_bootstrap(xc.copy(), proj.copy(), subj)
        per_subj = {}
        for s in np.unique(subj):
            k = subj == s
            xs = x[k] - x[k].mean()
            ys = y_raw[k] - y_raw[k].mean(axis=0)
            sl = np.array([_slope(xs, ys[:, j]) for j in range(3)])
            per_subj[s] = dict(
                slope_mm_per_mm=float(np.linalg.norm(sl)),
                equiv_231mm=float(np.linalg.norm(sl) * D1_STANCE_SHIFT_MM),
                standoff_span_mm=float(x[k].max() - x[k].min()))
        return dict(
            target=name,
            slope_mm_per_mm=mag,
            equiv_change_over_231mm=mag * D1_STANCE_SHIFT_MM,
            ci95_equiv_231mm=[float(lo * D1_STANCE_SHIFT_MM),
                              float(hi * D1_STANCE_SHIFT_MM)],
            # Per-axis, in the commit frame: +X is the horizontal robot→fist
            # bearing (the axis standoff physically moves along), +Y lateral,
            # +Z vertical.  Diagnostic, not a second hypothesis test — it says
            # WHICH part of the commit rule leaks, which is what a fix would
            # have to target.
            slope_per_axis_mm_per_mm=dict(
                x_bearing=float(slopes[0]), y_lateral=float(slopes[1]),
                z_vertical=float(slopes[2])),
            equiv_231mm_per_axis=dict(
                x_bearing=float(slopes[0] * D1_STANCE_SHIFT_MM),
                y_lateral=float(slopes[1] * D1_STANCE_SHIFT_MM),
                z_vertical=float(slopes[2] * D1_STANCE_SHIFT_MM)),
            per_subject=per_subj)

    res_corr = _vec_result(corr_c, corr, "correction_from_commit (commit frame)")
    res_abs = _vec_result(cabs_c, cabs, "absolute_contact_position (base frame)")

    # within-level scatter — the noise floor the effect must be judged against
    scatter = []
    for s in np.unique(subj):
        for lv in ("near", "nominal", "far"):
            k = (subj == s) & np.array([r["level"] == lv for r in rows])
            if k.sum() > 1:
                scatter.append(float(np.mean(np.linalg.norm(
                    corr[k] - corr[k].mean(axis=0), axis=1))))
    scatter_mm = float(np.median(scatter))

    lo, hi = res_corr["ci95_equiv_231mm"]
    equiv = res_corr["equiv_change_over_231mm"]
    if lo <= D1_CORRECTION_CHANGE_MM <= hi:
        verdict = "FAILS_TO_CANCEL"
    elif equiv < scatter_mm and hi < D1_CORRECTION_CHANGE_MM:
        verdict = "CANCELS"
    else:
        verdict = "UNDERPOWERED"

    return dict(
        test="W2 standoff cancellation under a derived commit (P cell)",
        frozen_before_running=dict(
            d1_stance_shift_mm=D1_STANCE_SHIFT_MM,
            d1_correction_change_mm=D1_CORRECTION_CHANGE_MM,
            d1_within_level_scatter_mm=list(D1_WITHIN_LEVEL_SCATTER_MM),
            criterion=("CANCELS iff equiv_231mm < within-level scatter AND the "
                       "95% CI excludes 141.5 mm; FAILS_TO_CANCEL iff the CI "
                       "includes it; UNDERPOWERED otherwise"),
            guards=["de-tautologized target (correction, not contact pose)",
                    "within-subject blocking (subject-centred)"],
            power_caveat="30 takes corpus-wide; expect a direction and an "
                         "interval, not a tight coefficient"),
        n_takes=len(rows), n_subjects=int(len(np.unique(subj))),
        standoff_span_mm=float(x.max() - x.min()),
        within_level_scatter_mm=scatter_mm,
        correction=res_corr,
        absolute_contact_control=res_abs,
        verdict=verdict,
        # POST-HOC DESCRIPTION, recorded as such.  The frozen criterion above is
        # reported unchanged and is NOT retro-fitted — but its third bucket was
        # mislabelled at freeze time.  It anticipated three outcomes (clean
        # cancel / no cancel / cannot tell) and the realized outcome is a fourth:
        # a **resolved, substantially reduced, non-zero residual**.  The CI is
        # tight and excludes both 0 and D1's 141.5 mm, so "UNDERPOWERED" is the
        # mechanical output of the rule, not a description of the data.
        realized_outcome=dict(
            reading="substantial but INCOMPLETE cancellation",
            reduction_vs_d1=f"{D1_CORRECTION_CHANGE_MM / max(equiv, 1e-9):.1f}x",
            ci_excludes_d1=not (lo <= D1_CORRECTION_CHANGE_MM <= hi),
            ci_excludes_zero=bool(lo > 0),
            note=("The frozen criterion required the residual to fall below the "
                  "within-level scatter, and the scatter itself improved from "
                  "D1's 24.7-37.0 mm to 13.4 mm — so the bar moved down as the "
                  "effect moved down. Judged against D1's scatter the residual "
                  "would be marginal; judged against D2's own, it is resolved.")),
        scope=["D2_05 is on a different commit rule (constant height); it is "
               "included here because the test is within-subject and "
               "subject-centred, which removes any commit-placement offset",
               "azimuth is confounded with delta corpus-wide, but the P cell "
               "holds delta at 0, so this test is free of that confound",
               "cell P holds d at 160 mm and speed at natural, so standoff is "
               "the only factor moving"])


def main() -> int:
    out = run()
    Path("notes/d2").mkdir(parents=True, exist_ok=True)
    Path("notes/d2/standoff_cancellation.json").write_text(
        json.dumps(out, indent=1, default=float))

    c, a = out["correction"], out["absolute_contact_control"]
    print(f"W2 — standoff cancellation, P cell "
          f"({out['n_takes']} takes / {out['n_subjects']} subjects, "
          f"standoff span {out['standoff_span_mm']:.0f} mm)\n")
    print(f"  {'target':46s} {'mm/mm':>7s} {'per 231mm':>10s} {'95% CI':>20s}")
    for r in (a, c):
        lo, hi = r["ci95_equiv_231mm"]
        print(f"  {r['target']:46s} {r['slope_mm_per_mm']:7.3f} "
              f"{r['equiv_change_over_231mm']:10.1f} "
              f"{f'[{lo:+.1f}, {hi:+.1f}]':>20s}")
    print(f"\n  D1 comparator (preset commit)  : "
          f"{D1_CORRECTION_CHANGE_MM:.1f} mm per {D1_STANCE_SHIFT_MM:.0f} mm")
    print(f"  within-level scatter (noise floor): "
          f"{out['within_level_scatter_mm']:.1f} mm "
          f"(D1: {D1_WITHIN_LEVEL_SCATTER_MM[0]}–"
          f"{D1_WITHIN_LEVEL_SCATTER_MM[1]} mm)")
    print(f"\n  per-subject correction slope (equiv over 231 mm):")
    for s, v in c["per_subject"].items():
        print(f"     {s}: {v['equiv_231mm']:7.1f} mm "
              f"(own standoff span {v['standoff_span_mm']:.0f} mm)")
    print(f"\n  correction slope by commit-frame axis (mm per 231 mm):")
    for k, v in c["equiv_231mm_per_axis"].items():
        print(f"     {k:12s} {v:+7.1f}")
    print(f"\n  VERDICT (frozen rule): {out['verdict']}")
    r = out["realized_outcome"]
    print(f"  realized outcome     : {r['reading']} "
          f"({r['reduction_vs_d1']} reduction vs D1; "
          f"CI excludes D1 {r['ci_excludes_d1']}, excludes 0 {r['ci_excludes_zero']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
