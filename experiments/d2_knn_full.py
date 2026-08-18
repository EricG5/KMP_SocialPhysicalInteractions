"""Does the KMP's machinery earn its place over a generic non-parametric regressor?

§68 found that on **approach RMSE** a 3-D k-NN lookup on the separation vector
reaches 21.7 mm against the KMP's 21.1 mm — i.e. essentially the entire margin
over `dist` is the *scalar → vector* change, not learning.  That was measured on
one metric only.  This scores the k-NN arm through **the full metric set**, so
the comparison stops being partial:

* the **windowed** metrics (approach RMSE, `frac_err`, `shape_r`, endpoint),
* the **arrival** metric against the observed fist (never-arrives, signed Δt,
  perpendicular miss, minimum gap) — where `dist` fails hardest (84.5 %) and a
  stateless spatial average has no obvious mechanism to do better,
* **uncertainty honesty** — the §51 claim that has no k-NN counterpart by
  construction, tested here rather than asserted,
* and the two columns that are **mandatory beside `never_arrives`** in this
  workspace and that a stateless neighbour average is most likely to fail:
  **launch timing** and **hold-phase drift**.

Why those last two are not optional
------------------------------------
The standing rule (§54) is *never read ``never_arrives`` without launch timing
beside it* — **a model that starts early always arrives**, so a noisier arm can
buy a better arrival rate by lunging.  And §57 established that **hold-phase
creep is invisible to every RMSE number** while reading as twitchy on a real arm.
A k-NN has **no hold state at all**: during the hold its output is whatever its
neighbours happen to average to, and low ``k`` makes that spatially noisy.  A
comparison that omitted these two would systematically flatter the baseline on
exactly the axes where the KMP's smoothness and the §57 input gate do their
work.

Fairness, deliberately tilted TOWARD the baseline
--------------------------------------------------
* **k is swept and the best value is reported per metric**, i.e. the k-NN gets an
  *oracle* choice of k on the very data it is evaluated on, while the KMP runs on
  hyperparameters **frozen from the D1 fit and never tuned on D2**.  This is
  selection-on-test in the baseline's favour and it is chosen on purpose: if the
  KMP still wins under it, the conclusion is robust; if it does not, no one can
  say the baseline was handicapped.
* **Both input specs are given to the k-NN**, not just the 3-D one: `[sep]` and
  `[sep, τ·closing]`, matching the KMP's two arms exactly.  τ already puts the
  closing channel in metres (that is what τ is for), so the two axes are
  commensurable and no extra scaling is introduced.
* Same folds, same hold-subsampling policy, same pooled `r_bar`, same grids.

The uncertainty test, and why it is the sharp one
--------------------------------------------------
The KMP's eq. 26 covariance is the basis of the "**degrades and says so**" claim
(§51) — arguably the most deployment-relevant property the model has, because a
robot that knows it is extrapolating can refuse or slow down.  A k-NN has no
covariance, but it has two natural proxies, and refusing to test them would be
letting the KMP win by definition:

* **distance to the k-th neighbour** — how far the query sits from support,
* **variance of the k neighbours' targets** — local disagreement.

Scored the same way for both: **Spearman correlation between the predicted
uncertainty and the realised per-take error**, within fold.  A model whose
uncertainty tracks its error is honest; one whose does not is confident
everywhere.  Spearman rather than Pearson because eq. 26 covariance spans orders
of magnitude and only the *ordering* is claimed.

Frozen before running (corpus-fatigue rule — this is beyond W1–W7).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.stats import spearmanr

from eval import d1_arrival as A
from eval import d1_metrics as M
from experiments.d1_arrival import to_base
from experiments.d1_kmp import SUB, _tgt, comparators
from experiments.d2_arrival import sc_index
from experiments.d2_kmp import KMP_KW, demo16, in_sep, in_sep_close
from experiments.dataset_d2 import load_d2
from experiments.features_d2 import featurize_take, onsets, subsample_hold
from kmp_core.reactive import fit_reactive_kmp

OUT = "notes/d2/knn_full.json"
SUBJECTS = ("D2_01", "D2_02", "D2_03", "D2_04", "D2_05")

FROZEN = dict(
    question=("does the KMP's machinery (GMR reference + kernel mean + eq.26 "
              "covariance) earn its place over a generic non-parametric "
              "regressor with the same inputs?"),
    knn_k=[20, 100, 500, 2000],
    knn_selection=("ORACLE — best k reported per metric, selected on the same "
                   "data it is evaluated on. Deliberately favours the baseline; "
                   "the KMP is not tuned on D2 at all."),
    inputs=["[sep]", "[sep, closing]"],
    uncertainty_proxies=dict(
        kmp="eq.26 predicted covariance (trace)",
        knn_a="distance to the k-th neighbour",
        knn_b="variance of the k neighbours' targets (trace)"),
    uncertainty_metric=("Spearman rho between predicted uncertainty and "
                        "realised per-take error, within fold. Ordering is the "
                        "only thing eq.26 claims. NOTE this is a HARDER test "
                        "than section 51 made: section 51 claimed coarse "
                        "off-support behaviour (covariance x8123 on a held-out "
                        "block), not per-take error ranking. A low rho here "
                        "does not refute section 51; it says the covariance is "
                        "not usable as a per-take confidence signal."),
    launch_threshold_mm=10.0,
    hold_drift=("median |predicted correction| over frames before the "
                "demonstrated CA launch; the demonstration holds within "
                "1.2-2.7 mm (section 54)"),
    verdict_rules=dict(
        machinery_earns_place_if=("the KMP wins the ARRIVAL metric or the "
                                  "uncertainty-honesty test by a margin wider "
                                  "than the control draw noise, even when k is "
                                  "oracle-selected"),
        machinery_is_incidental_if=("k-NN matches the KMP on approach RMSE, "
                                    "arrival AND uncertainty honesty — in which "
                                    "case the contribution is the FRAMING "
                                    "(commit-relative seam, derived commit, "
                                    "zero enrollment), not the estimator"),
    ),
    never_arrives_validity=("PAIRED only. All arms are scored on the SAME takes "
                           "in the SAME folds, which is the valid use."),
)


LAUNCH_TOL_M = 0.010


def launch_time(disp, t):
    n = np.linalg.norm(disp, axis=0)
    i = np.where(n > LAUNCH_TOL_M)[0]
    return float(t[i[0]]) if i.size else np.nan


def knn_predict(tree, tr_y, q, k):
    """Mean of the k nearest training targets, plus the two uncertainty proxies."""
    d, nb = tree.query(q, k=k)
    pred = tr_y[nb].mean(axis=1).T                      # (3, T)
    dist_k = d[:, -1]                                   # distance to k-th
    var_k = tr_y[nb].var(axis=1).sum(axis=1)            # trace of local target var
    return pred, dist_k, var_k


def run() -> dict:
    demos_tr, demos_ex, demos_sc, feats, meta_all, segs_sc, subj = \
        [], [], [], [], [], [], []
    r_bars = {}
    for s in SUBJECTS:
        segs, meta = load_d2(s)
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
    r_bar = np.mean([r_bars[s] for s in SUBJECTS], axis=0)

    arms = {"kmp [sep]": in_sep, "kmp [sep,closing]": in_sep_close}
    knn_arms = {"knn [sep]": in_sep, "knn [sep,closing]": in_sep_close}

    names = (list(arms)
             + [f"{a} k={k}" for a in knn_arms for k in FROZEN["knn_k"]]
             + ["dist", "hold"])
    rows_m = {n: [] for n in names}
    rows_a = {n: [] for n in names}
    unc = {n: {"u": [], "e": []} for n in names}
    hold_drift = {n: [] for n in names}
    dlaunch = {n: [] for n in names}

    for s in SUBJECTS:
        te = np.where(subj == s)[0]
        tr = np.where(subj != s)[0]
        tr_demos = [demos_tr[i] for i in tr]

        fits = {n: fit_reactive_kmp(tr_demos, fn, _tgt, with_var=True, **KMP_KW)[0]
                for n, fn in arms.items()}
        trees = {}
        for n, fn in knn_arms.items():
            X = np.hstack([fn(d) for d in tr_demos]).T
            Y = np.hstack([_tgt(d) for d in tr_demos]).T
            trees[n] = (cKDTree(X), Y)

        for i in te:
            true = demos_ex[i][0:3, ::SUB]
            t_w = feats[i]["t_rel"][::SUB]
            sc = segs_sc[i]
            idx = sc_index(len(sc["t"]))
            t_pred = np.asarray(sc["t"], float)[idx]
            p0, R_base = feats[i]["p0"], feats[i]["R_base"]

            j_hold = onsets(feats[i])["ca_launch_idx"] // SUB
            lt = launch_time(true, t_w)

            def record(lab, pw):
                if j_hold >= 2:
                    hold_drift[lab].append(float(np.median(
                        np.linalg.norm(pw[:, :j_hold], axis=0)) * 1e3))
                lp = launch_time(pw, t_w)
                if np.isfinite(lt) and np.isfinite(lp):
                    dlaunch[lab].append((lp - lt) * 1e3)

            cmp_w = comparators(tr_demos, demos_ex[i], true.shape[1])
            cmp_w["hold"] = np.zeros_like(true)
            cmp_a = comparators(tr_demos, demos_sc[i], len(idx), idx=idx)
            cmp_a["hold"] = np.zeros((3, len(idx)))
            for b in ("dist", "hold"):
                rows_m[b].append(M.score(cmp_w[b], true, t_w))
                record(b, cmp_w[b])
                rows_a[b].append(A.score_arrival(to_base(cmp_a[b], p0, R_base),
                                                 t_pred, sc, meta_all[i], r_bar))

            for n, fn in arms.items():
                kmp = fits[n]
                s_w = fn(demos_ex[i])[:, ::SUB]
                pv = [kmp.predict_mean_var(s_w[:, j]) for j in range(s_w.shape[1])]
                pred = np.array([p[0] for p in pv]).T
                cov = float(np.median([np.trace(p[1]) for p in pv]))
                m_row = M.score(pred, true, t_w)
                rows_m[n].append(m_row)
                record(n, pred)
                unc[n]["u"].append(cov)
                unc[n]["e"].append(m_row["rmse_approach_mm"])

                s_a = fn(demos_sc[i])[:, idx]
                pa = np.array([kmp.predict_mean(s_a[:, j])
                               for j in range(s_a.shape[1])]).T
                rows_a[n].append(A.score_arrival(to_base(pa, p0, R_base),
                                                 t_pred, sc, meta_all[i], r_bar))

            for n, fn in knn_arms.items():
                tree, Y = trees[n]
                for k in FROZEN["knn_k"]:
                    lab = f"{n} k={k}"
                    pred, dk, vk = knn_predict(tree, Y,
                                               fn(demos_ex[i])[:, ::SUB].T, k)
                    m_row = M.score(pred, true, t_w)
                    rows_m[lab].append(m_row)
                    record(lab, pred)
                    unc[lab]["u"].append(float(np.median(vk)))
                    unc[lab]["e"].append(m_row["rmse_approach_mm"])

                    pa, _, _ = knn_predict(tree, Y, fn(demos_sc[i])[:, idx].T, k)
                    rows_a[lab].append(A.score_arrival(
                        to_base(pa, p0, R_base), t_pred, sc, meta_all[i], r_bar))

    agg = {}
    for n in names:
        w = M.aggregate(rows_m[n])
        a = A.aggregate_arrival(rows_a[n])
        rho = spearmanr(unc[n]["u"], unc[n]["e"]) if unc[n]["u"] else None
        agg[n] = dict(
            approach_rmse_mm=w["rmse_approach_mm"],
            frac_err=w["frac_err_approach"],
            shape_r=w["shape_r"],
            pos_at_contact_mm=w["endpoint_mm"],
            never_arrives_pct=a["never_arrives_rate"] * 100,
            dt_median_ms=a["dt_median_ms"],
            perp_median_mm=a["perp_median_mm"],
            min_gap_mm=a["min_g_pred_median_mm"],
            hold_drift_mm=(float(np.median(hold_drift[n]))
                           if hold_drift[n] else None),
            launch_err_ms=(float(np.median(dlaunch[n])) if dlaunch[n] else None),
            launch_abs_ms=(float(np.median(np.abs(dlaunch[n])))
                           if dlaunch[n] else None),
            launch_late_pct=(float(np.mean(np.array(dlaunch[n]) > 0) * 100)
                             if dlaunch[n] else None),
            uncertainty_rho=(float(rho.statistic) if rho is not None
                             and np.isfinite(rho.statistic) else None),
            uncertainty_p=(float(rho.pvalue) if rho is not None
                           and np.isfinite(rho.pvalue) else None))

    # oracle-best k-NN per metric, in the baseline's favour
    best = {}
    for base in knn_arms:
        cands = [f"{base} k={k}" for k in FROZEN["knn_k"]]
        best[base] = dict(
            approach_rmse_mm=min(agg[c]["approach_rmse_mm"] for c in cands),
            pos_at_contact_mm=min(agg[c]["pos_at_contact_mm"] for c in cands),
            never_arrives_pct=min(agg[c]["never_arrives_pct"] for c in cands),
            frac_err=min(agg[c]["frac_err"] for c in cands),
            uncertainty_rho=max((agg[c]["uncertainty_rho"] or -1)
                                for c in cands))

    return dict(
        test=("Does the KMP machinery earn its place over a k-NN regressor? "
              "Full metric set, LOSO"),
        frozen_before_running=FROZEN,
        n_takes=len(demos_ex), folds=list(SUBJECTS),
        arms=agg, knn_oracle_best=best)


def main() -> int:
    out = run()
    Path(OUT).write_text(json.dumps(out, indent=1, default=float))
    print(f"wrote {OUT}\n")
    hdr = (f"{'arm':24s} {'appr':>6} {'pos@c':>6} {'never%':>7} "
           f"{'creep':>6} {'lnch_ms':>8} {'late%':>6} {'rho':>6}")
    print(hdr)
    print("-" * len(hdr))
    for n, v in out["arms"].items():
        rho = v["uncertainty_rho"]
        cr, le, lp = v['hold_drift_mm'], v['launch_err_ms'], v['launch_late_pct']
        print(f"{n:24s} {v['approach_rmse_mm']:6.1f} "
              f"{v['pos_at_contact_mm']:6.1f} {v['never_arrives_pct']:7.1f} "
              f"{('%6.1f' % cr) if cr is not None else '     -'} "
              f"{('%+8.0f' % le) if le is not None else '       -'} "
              f"{('%6.1f' % lp) if lp is not None else '     -'} "
              f"{('%6.2f' % rho) if rho is not None else '     -'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
