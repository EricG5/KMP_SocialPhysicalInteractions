#!/usr/bin/env python3
"""D3 — the training-ORDER floor for the CONJUNCTION `arr ∧ face`.

Why this exists (2026-08-28)
-----------------------------
§104 measured the order floor for `rmse_approach_mm`, `on_face_pct` and
`cov_median`.  §111.1 then measured it for `never_arrives` and found it **wildly
heterogeneous** — 20.51 pts on P4, 17.95 on P1, 0.00 on three folds — which is
why that metric may only be quoted per fold, against its own floor.

⚑ **§117 then made `arr ∧ face` its PRIMARY metric and read per-fold deltas from
it, and that conjunction has NO measured floor.**  It contains `never_arrives`
as one of its two terms, so it plausibly inherits the same heterogeneity.  This
run measures it, so the §117 tables can be read — or explicitly cannot.

**The manipulation is the degenerate cell:** the SAME training demonstrations in
a different ORDER, nothing else.  The result must be zero and is not, because
``correspondence_gmr_reference`` draws its reference inputs from ``np.linspace``
over the CONCATENATED sample index (§97/§104).

⚑ **THE GATE:** the metrics §104 already measured must reproduce
`notes/d3/order_dependence_n8.json` **exactly**, per fold.  This module changes
nothing about the fit — it reads a conjunction that ``_fold`` previously
aggregated away — so anything but 0.000e+00 means the additive change to
``d3_loso._fold`` disturbed something.

⛔ Sibling of ``d3_order_dependence.py``; that module and its artifact are NOT
modified.

Run::

    experiments/run_guarded.sh experiments.d3_conj_floor
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import eval.d1_arrival as A                                          # noqa: E402
from experiments.d2_kmp import demo16                                # noqa: E402
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_contact_offset import run as offset_run          # noqa: E402
from experiments.d3_loso import _fold                                # noqa: E402
from experiments.d3_order_dependence import N_SHUFFLE, SEED          # noqa: E402
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold   # noqa: E402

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


OUT = Path("notes/d3/conj_floor.json")
REF = Path("notes/d3/order_dependence_n8.json")
ARM = "kmp_gated"


def main() -> int:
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
            feats.append(f[k]); meta_all.append(m); subj.append(s)
    subj = np.array(subj)
    r_bar = np.mean([r_bars[s] for s in subs], axis=0)
    args = (demos_tr, demos_ex, demos_sc, feats, meta_all, segs_sc)
    S = sets(meta_all)
    TR, TE = set(S["train"]), set(S["score"])

    def conj(f):
        nf = np.asarray(f["never_flags"][ARM], bool)
        fm = np.asarray(f["face_margin_mm"][ARM], float)
        n = min(len(nf), len(fm))
        return 100.0 * float(np.mean((~nf[:n]) & (fm[:n] >= 0)))

    out = dict(
        test="D3 — training-ORDER floor for the CONJUNCTION `arr ∧ face`",
        status="the floor §117's PRIMARY metric was quoted without",
        frozen=dict(
            manipulation="same training demos, different ORDER; nothing else",
            must_be="zero",
            n_shuffles=N_SHUFFLE, seed=SEED,
            arm=ARM,
            why="§104 measured floors for RMSE / on-face / covariance; §111.1 "
                "for never_arrives (20.51 pts on P4). The CONJUNCTION contains "
                "never_arrives and had no floor at all",
            gate="the §104 metrics must reproduce order_dependence_n8.json "
                 "EXACTLY — this module changes no fit, it reads a quantity "
                 "_fold previously aggregated away"),
        folds={})

    gate = []
    ref = json.load(open(REF))["folds"]
    for s in subs:
        te = np.array([i for i in np.where(subj == s)[0] if i in TE])
        tr = np.array([i for i in np.where(subj != s)[0] if i in TR])
        base = _fold(*args, tr, te, r_bar, refs, subj)
        runs = [_fold(*args, tr, te, r_bar, refs, subj, shuffle_seed=SEED + i)
                for i in range(N_SHUFFLE)]
        v = np.array([conj(f) for f in runs] + [conj(base)], float)
        out["folds"][s] = dict(
            loader_order=round(float(conj(base)), 4),
            mean=round(float(v.mean()), 4),
            spread=round(float(v.max() - v.min()), 4),
            sd=round(float(v.std(ddof=1)), 4),
            values=[round(float(x), 4) for x in v])
        for key, got in (("rmse_approach_mm",
                          base["windowed"][ARM]["rmse_approach_mm"]),
                         ("on_face_pct", base["on_face_pct"][ARM]),
                         ("cov_median", base["cov_median"])):
            want = ref[s][key]["loader_order"]
            gate.append(dict(subject=s, key=key, got=round(float(got), 4),
                             want=float(want)))
        print(f"  {s[3:5]}: arr∧face spread {out['folds'][s]['spread']:6.2f} pts "
              f"(loader order {out['folds'][s]['loader_order']:.1f})", flush=True)
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(out, indent=1, default=float))

    worst = max(abs(g["got"] - g["want"]) for g in gate)
    sp = np.array([out["folds"][s]["spread"] for s in subs], float)
    out["reproduction_gate"] = dict(
        what="§104 metrics vs order_dependence_n8.json, per fold",
        worst_abs_delta=worst, passes=bool(worst < 1e-3), rows=gate)
    out["resolution_floor"] = dict(
        arr_and_face_pct=dict(
            max_spread=round(float(sp.max()), 2),
            median_spread=round(float(np.median(sp)), 2),
            per_fold={s: out["folds"][s]["spread"] for s in subs}),
        reading="⚑ Quote a per-fold `arr ∧ face` delta ONLY where it exceeds "
                "THAT fold's spread. A pooled floor hides heterogeneity — "
                "§89's within-fold-vs-pooled lesson, and §111.1's on the "
                "component metric.")
    OUT.write_text(json.dumps(out, indent=1, default=float))
    print(f"\nreproduction gate: worst |Δ| = {worst:.3e}  "
          f"{'PASS' if worst < 1e-3 else 'FAIL'}")
    print(f"arr∧face order floor: max {sp.max():.2f} pts, "
          f"median {np.median(sp):.2f} pts")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
