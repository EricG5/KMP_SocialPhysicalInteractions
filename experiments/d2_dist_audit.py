"""Is `dist` a fair reference? — an audit of the 1-D lookup baseline.

Every D2 headline is stated as a **margin over `dist`**, so if `dist` is
under-fit the margin is inflated and the result is weaker than claimed.  This
script asks whether the baseline is **near-optimal within its own model class**
rather than merely "a table someone wrote".

Five checks, in the order that matters
---------------------------------------
1. **The irreducible bound.** For ANY predictor that sees only ``|separation|``,
   the best achievable error is the conditional spread of the target given
   separation — predict the conditional mean, and the residual is the
   within-slice standard deviation.  **This is the decisive check**: if `dist`
   sits at that bound it is near-optimal for its class, and the KMP's margin is
   a genuine statement about what a scalar-keyed map cannot do.  If `dist` sits
   well above it, the baseline is under-fit and the margin is partly an artifact
   of a badly built table.
2. **Resolution sensitivity.** The table uses 40 bins. If error moves materially
   with bin count, resolution — not model class — is what is being measured.
3. **Bin occupancy and extrapolation.** An empty or thin bin is dropped and
   interpolated across; a query outside the table's range is **clamped** by
   ``np.interp``. Both are silent.
4. **Estimator choice.** Bin *mean* vs bin *median*.
5. **Dimensionality vs learning.** `dist` sees the **scalar** ``|sep|``; the KMP
   sees the **3-D vector** plus closing speed.  So the `dist` → `kmp [sep]` gap
   bundles *scalar→vector* with *table→kernel*, and attributing all of it to
   "learning" is wrong.  A **3-D nearest-neighbour lookup on the separation
   vector** splits them: still no learning and no timing, but the same spatial
   information the KMP's position channel gets.

Frozen before running, and this is a **baseline-validity diagnostic**, not a new
claim on the corpus: no threshold decides anything about the KMP here.  The
output either supports quoting the existing margin or it does not.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from experiments.d1_kmp import SUB, _sep, _tgt
from experiments.d2_kmp import demo16
from experiments.dataset_d2 import load_d2
from experiments.features_d2 import featurize_take, subsample_hold

OUT = "notes/d2/dist_audit.json"
SUBJECTS = ("D2_01", "D2_02", "D2_03", "D2_04", "D2_05")

FROZEN = dict(
    purpose="baseline-validity diagnostic; decides nothing about the KMP",
    decisive_check=("does `dist` reach the irreducible conditional-spread bound "
                    "for a separation-only predictor?"),
    near_optimal_if=("dist approach RMSE is within ~15 % of the conditional-"
                     "spread bound computed on the same folds"),
    n_bins_published=40,
    sweep=[10, 20, 40, 80, 160, 320],
    knn_k=[1, 5, 20, 100, 500],
)


def build_table(tr, n_bins, estimator="mean"):
    """The published lookup, with bin count and estimator exposed."""
    xs = np.concatenate([np.linalg.norm(_sep(d), axis=0) for d in tr])
    ys = np.hstack([_tgt(d) for d in tr])
    order = np.argsort(xs)
    bins = np.linspace(xs.min(), xs.max(), n_bins)
    idx = np.clip(np.digitize(xs[order], bins) - 1, 0, len(bins) - 2)
    agg = np.mean if estimator == "mean" else np.median
    table = np.array([[agg(ys[k, order][idx == b]) if (idx == b).any() else np.nan
                       for b in range(len(bins) - 1)] for k in range(3)])
    ctr = 0.5 * (bins[:-1] + bins[1:])
    good = ~np.isnan(table[0])
    occ = np.array([int((idx == b).sum()) for b in range(len(bins) - 1)])
    return ctr, table, good, occ, (float(xs.min()), float(xs.max()))


def predict(ctr, table, good, sep_te):
    return np.array([np.interp(sep_te, ctr[good], table[k][good])
                     for k in range(3)])


def conditional_bound(tr, te_sep, te_tgt, n_slices=60):
    """Irreducible error for ANY predictor seeing only |separation|.

    Slices the TRAINING data by separation, takes the conditional mean as the
    best possible scalar-keyed prediction, and evaluates it on the held-out
    take.  Using many slices and the training conditional mean is deliberately
    generous to the bound: it is the *floor* a separation-only model could reach
    with unlimited resolution, so `dist` cannot legitimately beat it by much.
    """
    xs = np.concatenate([np.linalg.norm(_sep(d), axis=0) for d in tr])
    ys = np.hstack([_tgt(d) for d in tr])
    qs = np.quantile(xs, np.linspace(0, 1, n_slices + 1))
    qs[-1] += 1e-9
    ctr, mu = [], []
    for a, b in zip(qs[:-1], qs[1:]):
        m = (xs >= a) & (xs < b)
        if m.sum() < 5:
            continue
        ctr.append(0.5 * (a + b))
        mu.append(ys[:, m].mean(axis=1))
    ctr = np.asarray(ctr)
    mu = np.asarray(mu).T                                   # (3, n_slices)
    pred = np.array([np.interp(te_sep, ctr, mu[k]) for k in range(3)])
    return pred


def approach_mask(d):
    """Approach window on the published grid: EE displacement > 10 mm."""
    disp = np.linalg.norm(_tgt(d), axis=0)
    i = np.where(disp > 0.010)[0]
    k = int(i[0]) if i.size else len(disp) - 1
    m = np.zeros(len(disp), dtype=bool)
    m[k:] = True
    return m


def rmse_mm(pred, true, mask):
    return float(np.sqrt(np.mean(np.sum((pred[:, mask] - true[:, mask]) ** 2,
                                        axis=0))) * 1e3)


def main() -> int:
    demos_tr, demos_ex, subj = [], [], []
    for s in SUBJECTS:
        segs, meta = load_d2(s)
        for sg, m in zip(segs, meta):
            f = featurize_take(sg, m)
            demos_ex.append(demo16(f))
            demos_tr.append(demo16(f)[:, subsample_hold(f)[0]])
            subj.append(s)
    subj = np.array(subj)

    sweep = {n: [] for n in FROZEN["sweep"]}
    med_rows, bound_rows = [], []
    nn3_rows = {k: [] for k in FROZEN["knn_k"]}
    occ_stats, clamp_frac, rng_stats = [], [], []

    for s in SUBJECTS:
        te = np.where(subj == s)[0]
        tr = [demos_tr[i] for i in np.where(subj != s)[0]]

        # 3-D nearest-neighbour lookup: same info as the KMP's position channel,
        # still no learning and no timing.
        tr_x = np.hstack([_sep(d) for d in tr]).T
        tr_y = np.hstack([_tgt(d) for d in tr]).T
        tree = cKDTree(tr_x)

        for i in te:
            d = demos_ex[i]
            true = _tgt(d)[:, ::SUB]
            sep_te = np.linalg.norm(_sep(d)[:, ::SUB], axis=0)
            mask = approach_mask(d[:, ::SUB])

            for n in FROZEN["sweep"]:
                ctr, table, good, occ, rg = build_table(tr, n)
                sweep[n].append(rmse_mm(predict(ctr, table, good, sep_te),
                                        true, mask))
                if n == FROZEN["n_bins_published"]:
                    occ_stats.append(occ[occ > 0])
                    lo, hi = ctr[good][0], ctr[good][-1]
                    clamp_frac.append(float(np.mean((sep_te < lo) | (sep_te > hi))))
                    rng_stats.append(rg)

            ctr, table, good, _, _ = build_table(tr, 40, estimator="median")
            med_rows.append(rmse_mm(predict(ctr, table, good, sep_te), true, mask))

            bound_rows.append(rmse_mm(
                conditional_bound(tr, sep_te, true), true, mask))

            q = _sep(d)[:, ::SUB].T
            for kk in FROZEN["knn_k"]:
                nb = tree.query(q, k=kk)[1]
                nn3 = (tr_y[nb] if kk == 1 else tr_y[nb].mean(axis=1)).T
                nn3_rows[kk].append(rmse_mm(nn3, true, mask))

    occ_all = np.concatenate(occ_stats)
    published = float(np.median(sweep[FROZEN["n_bins_published"]]))
    bound = float(np.median(bound_rows))

    out = dict(
        test="Baseline-validity audit of the `dist` 1-D lookup",
        frozen_before_running=FROZEN,
        n_takes=len(demos_ex), folds=list(SUBJECTS),
        published_dist_approach_rmse_mm=published,
        conditional_spread_bound_mm=bound,
        gap_to_bound_mm=published - bound,
        gap_to_bound_pct=100.0 * (published - bound) / bound,
        near_optimal=bool(published <= 1.15 * bound),
        resolution_sweep_mm={str(n): float(np.median(v)) for n, v in sweep.items()},
        estimator_median_mm=float(np.median(med_rows)),
        nn3d_lookup_mm={str(k): float(np.median(v)) for k, v in nn3_rows.items()},
        nn3d_best_mm=float(min(np.median(v) for v in nn3_rows.values())),
        bin_occupancy=dict(
            median=float(np.median(occ_all)), p10=float(np.percentile(occ_all, 10)),
            min=int(occ_all.min()),
            n_empty_bins_median=float(np.median([39 - len(o) for o in occ_stats]))),
        clamped_query_frac=float(np.median(clamp_frac)),
        train_sep_range_m=[float(np.median([r[0] for r in rng_stats])),
                           float(np.median([r[1] for r in rng_stats]))],
    )
    Path(OUT).write_text(json.dumps(out, indent=1))
    print(f"wrote {OUT}\n")
    print(f"published `dist` (40 bins, mean) : {published:6.1f} mm")
    print(f"irreducible 1-D bound            : {bound:6.1f} mm")
    print(f"  gap                            : {published-bound:+6.1f} mm "
          f"({out['gap_to_bound_pct']:+.1f} %)   near-optimal={out['near_optimal']}")
    print(f"\nbin-count sweep (approach RMSE, mm):")
    for n, v in out["resolution_sweep_mm"].items():
        print(f"  {n:>4} bins : {v:6.1f}")
    print(f"\nbin median instead of mean       : {out['estimator_median_mm']:6.1f} mm")
    print("3-D k-NN lookup (vector, no learning):")
    for k, v in out["nn3d_lookup_mm"].items():
        print(f"  k={k:>4} : {v:6.1f} mm")
    print(f"\nbin occupancy median {out['bin_occupancy']['median']:.0f}, "
          f"p10 {out['bin_occupancy']['p10']:.0f}, min {out['bin_occupancy']['min']}")
    print(f"queries clamped outside table range: {out['clamped_query_frac']*100:.2f} %")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
