"""D3 Phase 4.2b — how big is the training-ORDER effect, and what does it bound?

The degenerate cell in ``d3_loso.py`` came back **failed**: refitting the same
fold on the *same demonstrations in a different order* moved approach RMSE by
+1.99 mm, on-face by +2.20 points and the median covariance by +0.096.  One draw
is a number without a variance, so this module runs the shuffle several times and
reads the effect **against its own spread** — §97's rule, applied to the finding
§97 itself generated.

Why this matters more here than it did on D2
---------------------------------------------
§97 found order-dependence in ``correspondence_gmr_reference`` — its reference
inputs come from ``np.linspace`` over the **concatenated sample index**, so
re-ordering the demonstrations moves where the reference points land — and
recorded it as *"harmless while the loader order is deterministic; a hazard for
anything that re-orders demos"*.  On D3 it is no longer only a hazard for
re-ordering code: **the effect is the same size as the fold-to-fold differences
being compared**, so it sets a floor on what any D3 comparison can resolve.

⚑ **What this is NOT.**  It is not a bug in the fit and it is not a reason to
distrust the D2 numbers — those were produced under a fixed, deterministic loader
order and are internally consistent.  It is a **resolution limit**: any D3
difference smaller than the spread reported here is order noise, not signal.

⛔ **Do not "fix" it by sorting the demos.**  A canonical order would make the
number reproducible without making it *correct* — the sensitivity would still be
there, hidden.  The honest handling is to measure it and quote it as the floor.

Run history
-----------
* n = 3 (P1-P3, 88 training takes) -> ``notes/d3/order_dependence.json``, §100.2.
  Spread 4.67 mm / 6.8 points -- the SAME SIZE as the fold-to-fold differences
  being compared, which is why it became a Phase-1 item rather than a footnote.
* n = 8 (full corpus, ~250 training takes) -> ``notes/d3/order_dependence_n8.json``.

⚑ THE TAKE SETS COME FROM ``d3_admission.sets``, NOT from the whole corpus.  A
floor measured on a different take set than the comparison it bounds is §77's
error in its purest form -- a null drawn from the wrong place.  Phase 2 uses the
same helper, so the floor and the numbers it bounds are the same experiment.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

import eval.d1_arrival as A
from experiments.d2_kmp import demo16
from experiments.d3_contact_offset import run as offset_run
from experiments.d3_loso import _fold
from experiments.dataset_d3 import load_d3, subjects
from experiments.d3_admission import sets
from experiments.features_d2 import featurize_take, subsample_hold

# --- §127.12: these two MEASURE the retired default's order floor ----------
# d3_loso's ENTRY POINT now promotes the order-invariant builder, but _fold --
# which these scripts call -- stays neutral and uses KMP_KW as the caller left
# it.  So these keep the retired default automatically, which is correct: they
# exist to quantify ITS floor, and promoting them would drive that floor to
# zero BY CONSTRUCTION and destroy the instrument that detected the problem.
# Asserted rather than assumed, so a future change to _fold fails loudly here.
import experiments.d3_loso as _L
from experiments.d2_kmp import correspondence_gmr_reference as _corr_ref
assert _L.KMP_KW["ref_builder"] is _corr_ref, (
    "d3_loso._fold no longer uses the default builder -- this script's order "
    "floor would be measured on the wrong builder (see §127.12)")
# --------------------------------------------------------------------------


OUT = Path("notes/d3/order_dependence_n8.json")
N_SHUFFLE = 5
SEED = 20260823
FOLDS = None            # None = every fold; the effect may be fold-dependent


def run() -> dict:
    refs = {s: np.asarray(v, float)
            for s, v in offset_run()["reference_mm"].items()}
    subs = subjects()

    demos_tr, demos_ex, demos_sc, feats, meta_all, segs_sc, subj = \
        [], [], [], [], [], [], []
    r_bars = {}
    for s in subs:
        segs, meta = load_d3(s)
        f = [featurize_take(sg, m) for sg, m in zip(segs, meta)]
        r_bars[s] = A.calibrate_contact_surface(meta)["_r_bar"]
        for k, (sg, m) in enumerate(zip(segs, meta)):
            demos_ex.append(demo16(f[k]))
            demos_tr.append(demo16(f[k])[:, subsample_hold(f[k])[0]])
            demos_sc.append(demo16(f[k], m, contact_inclusive=True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k])
            meta_all.append(m)
            subj.append(s)
    subj = np.array(subj)
    r_bar = np.mean([r_bars[s] for s in subs], axis=0)
    args = (demos_tr, demos_ex, demos_sc, feats, meta_all, segs_sc)
    S = sets(meta_all)
    TR, TE = set(S["train"]), set(S["score"])

    out = dict(
        test="D3 training-ORDER dependence — the degenerate cell, with a variance",
        status="FULL CORPUS — 8 of 8 subjects",
        frozen=dict(
            manipulation="the SAME training demonstrations in a different ORDER; "
                         "nothing else changes",
            must_be="zero",
            mechanism="correspondence_gmr_reference draws its reference inputs "
                      "from np.linspace over the CONCATENATED sample index "
                      "(§97), so re-ordering moves where they land",
            n_shuffles=N_SHUFFLE,
            take_sets="experiments/d3_admission.sets — the SAME sets Phase 2 "
                      "uses, so the floor bounds the numbers it is quoted "
                      "beside",
            read="against the SPREAD across shuffles, never a single draw (§97)",
            do_not_fix_by_sorting="a canonical order would hide the sensitivity, "
                                  "not remove it"),
        folds={})

    for s in (FOLDS or subs):
        te = np.array([i for i in np.where(subj == s)[0] if i in TE])
        tr = np.array([i for i in np.where(subj != s)[0] if i in TR])
        base = _fold(*args, tr, te, r_bar, refs, subj)
        runs = [_fold(*args, tr, te, r_bar, refs, subj, shuffle_seed=SEED + i)
                for i in range(N_SHUFFLE)]

        def pull(f, key):
            if key == "on_face_pct":
                return f["on_face_pct"]["kmp_gated"]
            if key == "cov_median":
                return f["cov_median"]
            if key == "never_arrives_rate":
                return f["arrival"]["kmp_gated"]["never_arrives_rate"] * 100
            return f["windowed"]["kmp_gated"][key]

        stats = {}
        for key in ("rmse_approach_mm", "frac_err_approach", "on_face_pct",
                    "never_arrives_rate", "cov_median"):
            v = np.array([pull(f, key) for f in runs] + [pull(base, key)],
                         float)
            stats[key] = dict(
                loader_order=round(float(pull(base, key)), 4),
                mean=round(float(v.mean()), 4),
                spread=round(float(v.max() - v.min()), 4),
                sd=round(float(v.std(ddof=1)), 4),
                values=[round(float(x), 4) for x in v])
        out["folds"][s] = stats
        print(f"{s[3:5]} (tr {len(tr)} te {len(te)})  " + "  ".join(
            f"{k}: spread {stats[k]['spread']:.3f}"
            for k in ("rmse_approach_mm", "on_face_pct", "cov_median",
                      "never_arrives_rate")),
            flush=True)

    # The resolution floor any D3 comparison inherits.
    out["resolution_floor"] = {
        k: dict(max_spread=round(float(max(out["folds"][s][k]["spread"]
                                           for s in out["folds"])), 3),
                median_spread=round(float(np.median(
                    [out["folds"][s][k]["spread"] for s in out["folds"]])), 3))
        for k in ("rmse_approach_mm", "on_face_pct", "cov_median",
                  "never_arrives_rate")}
    out["reading"] = ("any D3 difference smaller than the spread above is "
                      "training-order noise, not signal — including fold-to-fold "
                      "differences and any arm-vs-arm margin")
    return out


def main() -> int:
    res = run()
    print("\nresolution floor (max spread across folds):")
    for k, v in res["resolution_floor"].items():
        print(f"  {k:20s} {v['max_spread']}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1, default=str))
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
