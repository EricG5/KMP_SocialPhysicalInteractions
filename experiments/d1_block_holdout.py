"""Tier 0.4 — block-holdout generalization probes on D1.

Plan: ``notes/TIER0_D1_PLAN.md`` §0.4.  Sibling of ``experiments.d1_kmp``.

Why block holdouts rather than the distance-to-support test
------------------------------------------------------------
The distance-to-support shape test (smooth curve vs identity cliff) is the
project's standard generalization probe and is a **D2 gate**.  On D1 it is
**vacuous**: the corpus is a thin tube — azimuth sd 6.6-12.3 deg, elevation sd
5.9-6.7 deg, approach direction a median 2.6 deg from the pooled mean — so every
query is a near-neighbour of every other and there is no off-support region to
probe.  ``eval.d1_folds.support_distance`` is run anyway, precisely to *report*
how degenerate it is rather than to assert degeneracy.

The block structure is the only off-support structure D1 contains:

``C``  start-location variation — the ONLY bearing diversity in the corpus
       (17.0 deg median deviation vs 1.6-2.9 deg elsewhere).  Holding it out asks
       whether the map extrapolates in **approach direction**, which is the axis
       D2's crossed grid is being designed around.
``F``  standoff — tests extrapolation against the **linear** dependence measured
       in §31.2 (a fit through near and far predicts nominal to 2.5 mm).  This is
       the sharpest available proxy for "does the map degrade predictably".
``B``  the commit-displacement grid — extrapolation in the correction envelope.

Reading rule, frozen: **report magnitude and shape, not pass/fail.**  The gate
being rehearsed for D2 is *covariance honesty and smooth degradation with
distance*, so the predicted eq.26 covariance is reported alongside the error and
checked for whether it RISES on the held-out block.  A model that degrades and
says so is passing; a model that degrades silently is not.

Confounds that travel with every number here
---------------------------------------------
* Blocks ran **contiguously A->F**, so block is confounded with time-in-session
  (§30.1, open item 7).  Within-block blocking removed only 7-28 % of variance in
  the launch-trigger analysis, so the confound is real but not dominant.  It is
  stated, not corrected.
* Holding out a block also **shrinks the training set** (C and F are 9 and 7 of
  60 takes).  A volume-matched control — random holdouts of the SAME SIZE drawn
  from the whole corpus — is run for each probe, so "block C is hard" can be
  separated from "6 fewer training takes is hard".  Without it the probe measures
  training volume and calls it generalization.
* n = 1 subject.  These probe input-space extrapolation WITHIN one body, not
  cross-user transfer.

Multi-subject readiness: every fold goes through ``eval.d1_folds``, so replacing
``block`` with ``subject`` as the grouping key turns this script into the D2
leave-one-subject-out evaluation with no other change.

Run: python3 -m experiments.d1_block_holdout
Outputs: console + notes/d1/D1_1_block_holdout.json
"""

from __future__ import annotations

import json

import numpy as np

from eval import d1_folds as F
from eval import d1_metrics as M
from experiments.d1_kmp import SUB, _tgt, augment_repaired, in_posvel_repaired
from experiments.dataset_d1 import demos12, load_d1
from kmp_core.reactive import correspondence_gmr_reference, fit_reactive_kmp

OUT = "notes/d1/D1_1_block_holdout.json"
PROBES = ("C", "F", "B")
N_CONTROL = 5          # random volume-matched holdouts per probe
SEED = 0


def fit_and_score(demos, times, tr, te, with_var=True):
    """Fit on ``tr``, score every take in ``te``.  Returns rows + covariance."""
    kmp, info = fit_reactive_kmp(
        [demos[i] for i in tr], in_posvel_repaired, _tgt,
        n_states=8, n_ref=120, lamda=1.0, lamda2=1.0, with_var=with_var,
        ref_builder=correspondence_gmr_reference)
    rows, cov, dsup = [], [], []
    tr_in = [in_posvel_repaired(demos[i]) for i in tr]
    for i in te:
        s_in = in_posvel_repaired(demos[i])[:, ::SUB]
        pred, var = [], []
        for k in range(s_in.shape[1]):
            if with_var:
                mu, sg = kmp.predict_mean_var(s_in[:, k])
                pred.append(mu)
                var.append(float(np.trace(sg)))
            else:
                pred.append(kmp.predict_mean(s_in[:, k]))
        pred = np.array(pred).T
        rows.append(M.score(pred, _tgt(demos[i])[:, ::SUB], times[i][::SUB]))
        if var:
            cov.append(float(np.median(var)))
        dsup.append(float(np.median(F.support_distance(tr_in, s_in))))
    return rows, cov, dsup


def main() -> int:
    segs, meta = load_d1(verbose=True, apply_exclusions=True)
    demos = augment_repaired(demos12(segs, meta), [s["t"] for s in segs])
    times = [s["t"] for s in segs]
    blocks = [m["block"] for m in meta]
    rng = np.random.default_rng(SEED)

    out = {
        "scope": ("n=1 subject. Probes input-space extrapolation WITHIN one "
                  "body, not cross-user transfer. Blocks ran contiguously A->F "
                  "so block is confounded with time-in-session."),
        "frozen": {
            "rule": ("report magnitude and shape, not pass/fail; the D2 gate "
                     "being rehearsed is covariance honesty + smooth degradation"),
            "probes": list(PROBES), "n_volume_matched_controls": N_CONTROL,
            "input": "[sep, stall-repaired closing speed], commit-relative",
            "primary": "sync_ms", "secondary": ["rmse_approach_mm",
                                                "frac_err_approach", "endpoint_mm"],
        },
        "probes": {},
    }

    print(f"\n{'probe':22s} {'n_te':>4s} {'sync ms':>8s} {'appr mm':>8s} "
          f"{'frac_err':>9s} {'pos@c':>7s} {'cov':>9s} {'d_sup':>7s}")
    print("-" * 82)

    # pooled leave-one-take-out reference (in-support, full training volume)
    ref_rows, ref_cov, ref_d = [], [], []
    for tr, te in F.leave_one_out(len(demos)):
        r, c, d = fit_and_score(demos, times, tr, te)
        ref_rows += r
        ref_cov += c
        ref_d += d
    ra = M.aggregate(ref_rows)
    out["reference_loto"] = {"agg": ra, "median_cov": float(np.median(ref_cov)),
                             "median_support_dist": float(np.median(ref_d))}
    print(f"{'LOTO reference':22s} {len(ref_rows):4d} {ra['sync_ms']:8.0f} "
          f"{ra['rmse_approach_mm']:8.1f} {ra['frac_err_approach']:9.3f} "
          f"{ra['endpoint_mm']:7.1f} {np.median(ref_cov):9.2e} "
          f"{np.median(ref_d):7.3f}")

    for blk in PROBES:
        tr, te = F.holdout(blocks, blk)
        rows, cov, dsup = fit_and_score(demos, times, tr, te)
        a = M.aggregate(rows)
        print(f"{'hold out ' + blk:22s} {len(te):4d} {a['sync_ms']:8.0f} "
              f"{a['rmse_approach_mm']:8.1f} {a['frac_err_approach']:9.3f} "
              f"{a['endpoint_mm']:7.1f} {np.median(cov):9.2e} "
              f"{np.median(dsup):7.3f}")

        # volume-matched control: same holdout SIZE, drawn at random
        ctrl = []
        for _ in range(N_CONTROL):
            sel = list(rng.choice(len(demos), size=len(te), replace=False))
            ctr = [i for i in range(len(demos)) if i not in sel]
            r, c, d = fit_and_score(demos, times, ctr, sel)
            ctrl.append({**M.aggregate(r), "cov": float(np.median(c)),
                         "support_dist": float(np.median(d))})
        cm = {k: float(np.median([c[k] for c in ctrl])) for k in ctrl[0]}
        print(f"{'  vol-matched ctrl':22s} {len(te):4d} {cm['sync_ms']:8.0f} "
              f"{cm['rmse_approach_mm']:8.1f} {cm['frac_err_approach']:9.3f} "
              f"{cm['endpoint_mm']:7.1f} {cm['cov']:9.2e} "
              f"{cm['support_dist']:7.3f}")

        out["probes"][blk] = {
            "n_test": len(te), "n_train": len(tr), "agg": a,
            "median_cov": float(np.median(cov)),
            "median_support_dist": float(np.median(dsup)),
            "volume_matched_control": cm,
            "excess_over_control": {
                "sync_ms": a["sync_ms"] - cm["sync_ms"],
                "rmse_approach_mm": a["rmse_approach_mm"] - cm["rmse_approach_mm"],
                "endpoint_mm": a["endpoint_mm"] - cm["endpoint_mm"],
                "cov_ratio": float(np.median(cov)) / max(cm["cov"], 1e-30)},
            "per_take": rows}

    print("\nEXCESS OVER VOLUME-MATCHED CONTROL "
          "(block effect with training-set size removed)")
    print(f"  {'probe':8s} {'d sync ms':>10s} {'d appr mm':>10s} "
          f"{'d pos@c mm':>11s} {'cov ratio':>10s}")
    for blk in PROBES:
        e = out["probes"][blk]["excess_over_control"]
        print(f"  {blk:8s} {e['sync_ms']:+10.0f} {e['rmse_approach_mm']:+10.1f} "
              f"{e['endpoint_mm']:+11.1f} {e['cov_ratio']:10.2f}")
    print("  cov ratio > 1 means the model FLAGS the off-support fold — that is "
          "the property being rehearsed for D2, not low error.")

    with open(OUT, "w") as f:
        json.dump(out, f, indent=2, default=float)
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
