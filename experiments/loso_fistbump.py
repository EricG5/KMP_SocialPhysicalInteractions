"""Fist-bump LOSO — first cross-subject evaluation (2 observed agents).

SCOPE (pre-registered 2026-07-08, before any held-out number was computed):
two observed subjects — ``pilot`` (S1+S2, 18 usable takes) and ``fb0708``
(FB3, 19 usable takes) — same controlled agent throughout. Folds are
leave-one-SUBJECT-out (track-C invariant 9): all of one observed agent's
takes on one side, both pilot sessions together. With n=2 subjects this can
FALSIFY (identity cliff, KMP losing to kNN, per-person >> combined) but a
clean result is weak confirmation — more subjects are needed regardless.

Reads and their pre-registered criteria:

1. **LOSO Variant A/B + baselines.** Position is the verdict channel:
   KMP-A must beat the pooled-correspondence kNN on the same fold; naive-mean
   is the ceiling. Orientation (full geodesic, invariant 6) is DIAGNOSTIC
   ONLY for this pair — the pilot subject has no static contact-pose check,
   so a cross-person orientation gap cannot be separated from plate-donning
   (the BH1/BH2 confound). Diagnostic scale = the frozen per-fold thresholds
   (notes/fistbump_qc/frozen_thresholds_loso.json: 2sigma = 14.97 deg for
   test=fb0708, 8.71 deg for test=pilot). B-A contact delta stays the unit
   of analysis; B should not be worse.
2. **Input ablation [pos] vs [pos, vel]** on identical folds, Variant-A
   target. Velocity = per-step gradient x FS (243.4 Hz), boxcar-smoothed
   45 ms; both ablation arms use per-dimension standardization with stats
   from the TRAINING fold only (mixed-unit input, model plan #2).
3. **Position-predictability shape test** (the actual position bet):
   held-out error parameterized by input distance-to-support, WITHIN-subject
   (LOTO, pooled over both subjects) vs CROSS-subject (LOSO) on shared bins.
   Claim: cross error is a smooth function of distance with NO vertical
   offset at matched distance (identity dissolves into hand location).
   Covariance honesty: corr(dist, predicted var) > 0 on LOSO queries.
4. **Combined-vs-per-person readout** (model plan #4): per-subject LOTO with
   training = own-others vs own-others + ALL other-subject demos. If
   combining costs little, the eBIP-style mean-collapse is gone; if it
   blurs, localize before concluding.

Machinery is reused from ``experiments.variant_ab_fistbump`` (same
hyperparameters — HR-tuned, not re-tuned here) and ``eval.loo``. Gated on
``experiments.validate_frames_fistbump`` PASS (2026-07-08, incl. FB3).

Run: python3 -m experiments.loso_fistbump
Outputs: console + notes/fistbump_loso/ (results.json, shape.png).
"""

from __future__ import annotations

import json
import os

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from kmp_core.reactive import fit_reactive_kmp, correspondence_gmr_reference
from eval.loo import run_loo, run_cross_session
from eval.score import score_prediction_fullrot
from frames.handrel import variant_a_input, variant_a_target, assemble_variant_a
from experiments.variant_ab_fistbump import (
    make_kmp_fn, knn_fn, naive_mean_fn, N_STATES, N_REF, KH_SCALE, LAMDA,
)
from experiments.dataset_fistbump import load_fistbump, split_by_subject
from experiments.fistbump_qc import boxcar

OUT_DIR = "/home/eric/Devel/kmp/notes/fistbump_loso"
THRESH_JSON = ("/home/eric/Devel/kmp/notes/fistbump_qc/"
               "frozen_thresholds_loso.json")
FS_HZ = 243.4           # native capture rate (QC: median dt 4.11 ms)
VEL_SMOOTH_S = 0.045    # matches the QC closure-rate smoothing
SHAPE_STRIDE = 4
C_BLUE, C_AQUA, C_RED, C_GRID = "#2a78d6", "#1baf7a", "#e34948", "#e8e8e4"


# ---------------------------------------------------------------- inputs
def posvel_raw(demo12: np.ndarray) -> np.ndarray:
    """Observed-fist [pos(3) | vel(3)] input, (6, T)."""
    p = variant_a_input(demo12)                               # (3, T)
    v = np.gradient(p, axis=1) * FS_HZ                        # m/s
    n = int(VEL_SMOOTH_S * FS_HZ)
    v = np.vstack([boxcar(v[k], n) for k in range(3)])
    return np.vstack([p, v])


def make_standardized_kmp_fn(raw_input_fn):
    """Variant-A-target KMP with per-dim input standardization; stats from
    the training demos of each call only (no test leakage)."""
    def predict_fn(train, test, idx):
        X = np.hstack([raw_input_fn(d) for d in train])
        mu, sd = X.mean(axis=1, keepdims=True), X.std(axis=1, keepdims=True)
        inp = lambda d: (raw_input_fn(d) - mu) / sd            # noqa: E731
        kmp, _ = fit_reactive_kmp(
            train, inp, variant_a_target, n_states=N_STATES, n_ref=N_REF,
            kh_scale=KH_SCALE, lamda=LAMDA,
            ref_builder=correspondence_gmr_reference)
        from kmp_core.reactive import predict_demo
        return assemble_variant_a(predict_demo(kmp, test, inp), test)
    return predict_fn


# ---------------------------------------------------------------- shape points
def shape_points(train, tests):
    """(dist_mm, err_mm, var) for strided queries of ``tests`` against a
    Variant-A KMP fitted on ``train`` (predictive covariance enabled)."""
    kmp, info = fit_reactive_kmp(
        train, variant_a_input, variant_a_target, n_states=N_STATES,
        n_ref=N_REF, kh_scale=KH_SCALE, lamda=LAMDA, with_var=True,
        ref_builder=correspondence_gmr_reference)
    ref_in = info["ref_inputs"]
    dist, err, var = [], [], []
    for demo in tests:
        q = variant_a_input(demo)
        true6 = variant_a_target(demo)
        for t in range(0, q.shape[1], SHAPE_STRIDE):
            mu, sigma = kmp.predict_mean_var(q[:, t])
            dist.append(np.sqrt(np.min(np.sum(
                (ref_in - q[:, t:t + 1]) ** 2, axis=0))) * 1e3)
            err.append(np.linalg.norm(mu[0:3] - true6[0:3, t]) * 1e3)
            var.append(float(np.trace(sigma[0:3, 0:3])))
    return np.array(dist), np.array(err), np.array(var)


def _report(title, agg, thresh=None):
    line = (f"  {title:34s} pos_rmse {agg['pos_rmse_mm']:6.1f} mm  "
            f"pos@contact {agg['pos_endpoint_err_mm_mean']:6.1f} mm  "
            f"orient@contact {agg['orient_deg_grasp_mean']:5.1f}°"
            f" (±{agg['orient_deg_grasp_std']:.1f})")
    if thresh is not None:
        line += (f"  [2σ_within={thresh:.1f}° "
                 f"{'within' if agg['orient_deg_grasp_mean'] <= thresh else 'ABOVE'}]")
    print(line)


def main() -> int:
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(THRESH_JSON) as f:
        frozen = json.load(f)

    demos, meta = load_fistbump()
    by_subj = split_by_subject(demos, meta)
    subjects = sorted(by_subj)
    print(f"subjects: { {s: len(d) for s, d in by_subj.items()} }")
    results = {"frozen_thresholds": {k: v["threshold_2sigma_deg"]
                                     for k, v in frozen["folds"].items()}}

    predictors = [("KMP Variant A", make_kmp_fn("A")),
                  ("KMP Variant B", make_kmp_fn("B")),
                  ("kNN (k=10)", knn_fn),
                  ("naive mean", naive_mean_fn)]

    # ---- 1. LOSO folds --------------------------------------------------------
    print("\n#### 1. LOSO (train one subject → test the other)")
    for test_subj in subjects:
        train_subj = [s for s in subjects if s != test_subj][0]
        thresh = frozen["folds"][f"test={test_subj}"]["threshold_2sigma_deg"]
        print(f"\n  -- fold test={test_subj} (train={train_subj}, "
              f"n_train={len(by_subj[train_subj])}, "
              f"n_test={len(by_subj[test_subj])}) --")
        fold_res = {}
        for name, fn in predictors:
            agg = run_cross_session(by_subj[train_subj], by_subj[test_subj],
                                    fn, score_fn=score_prediction_fullrot,
                                    verbose=False)
            _report(name, agg, thresh if name.startswith("KMP") else None)
            fold_res[name] = {k: agg[k] for k in
                              ("pos_rmse_mm", "pos_endpoint_err_mm_mean",
                               "orient_deg_grasp_mean", "orient_deg_grasp_std",
                               "orient_deg_mean")}
        a, b = fold_res["KMP Variant A"], fold_res["KMP Variant B"]
        knn = fold_res["kNN (k=10)"]
        print(f"  gates: KMP-A vs kNN position: "
              f"{'PASS' if a['pos_rmse_mm'] < knn['pos_rmse_mm'] else 'FAIL'} "
              f"({a['pos_rmse_mm']:.1f} vs {knn['pos_rmse_mm']:.1f} mm)   "
              f"B−A orient@contact: "
              f"{b['orient_deg_grasp_mean'] - a['orient_deg_grasp_mean']:+.2f}°")
        results[f"loso_test={test_subj}"] = fold_res

    # ---- 2. input ablation [pos] vs [pos,vel] ---------------------------------
    print("\n#### 2. input ablation (Variant-A target, standardized inputs, "
          "identical folds)")
    abl = {"[pos]": make_standardized_kmp_fn(variant_a_input),
           "[pos,vel]": make_standardized_kmp_fn(posvel_raw)}
    results["ablation"] = {}
    for test_subj in subjects:
        train_subj = [s for s in subjects if s != test_subj][0]
        row = {}
        for label, fn in abl.items():
            agg = run_cross_session(by_subj[train_subj], by_subj[test_subj],
                                    fn, score_fn=score_prediction_fullrot,
                                    verbose=False)
            row[label] = (agg["pos_rmse_mm"], agg["pos_endpoint_err_mm_mean"])
        print(f"  test={test_subj:7s}  [pos] {row['[pos]'][0]:6.1f} mm "
              f"(contact {row['[pos]'][1]:5.1f})   "
              f"[pos,vel] {row['[pos,vel]'][0]:6.1f} mm "
              f"(contact {row['[pos,vel]'][1]:5.1f})")
        results["ablation"][f"test={test_subj}"] = row

    # ---- 3. shape test: within- vs cross-subject ------------------------------
    print("\n#### 3. position-predictability shape test")
    d_w, e_w, _ = [], [], []
    for s in subjects:
        ds = by_subj[s]
        for i in range(len(ds)):
            di, ei, _vi = shape_points([d for j, d in enumerate(ds) if j != i],
                                       [ds[i]])
            d_w.append(di); e_w.append(ei)
    d_w, e_w = np.concatenate(d_w), np.concatenate(e_w)
    d_c, e_c, v_c = [], [], []
    for test_subj in subjects:
        train_subj = [s for s in subjects if s != test_subj][0]
        di, ei, vi = shape_points(by_subj[train_subj], by_subj[test_subj])
        d_c.append(di); e_c.append(ei); v_c.append(vi)
    d_c, e_c, v_c = map(np.concatenate, (d_c, e_c, v_c))

    r_ec = float(np.corrcoef(d_c, e_c)[0, 1])
    r_vc = float(np.corrcoef(d_c, v_c)[0, 1])
    print(f"  cross-subject: corr(dist, err) = {r_ec:+.2f}   "
          f"corr(dist, pred_var) = {r_vc:+.2f} "
          f"({'covariance honest' if r_vc > 0 else 'NOT growing — inspect'})")

    edges = np.quantile(np.concatenate([d_w, d_c]), np.linspace(0, 1, 8))
    print(f"  {'dist bin (mm)':>18s}   within-subj err   cross-subj err   gap")
    gaps, rows = [], []
    for lo, hi in zip(edges[:-1], edges[1:]):
        mw = (d_w >= lo) & (d_w <= hi)
        mc = (d_c >= lo) & (d_c <= hi)
        ew = e_w[mw].mean() if mw.sum() >= 20 else np.nan
        ec = e_c[mc].mean() if mc.sum() >= 20 else np.nan
        gap = ec - ew if np.isfinite(ew) and np.isfinite(ec) else np.nan
        if np.isfinite(gap):
            gaps.append(gap)
        rows.append((lo, hi, ew, mw.sum(), ec, mc.sum(), gap))
        print(f"  [{lo:7.1f},{hi:7.1f}]   {ew:8.1f} (n={mw.sum():4d})   "
              f"{ec:8.1f} (n={mc.sum():4d})   {gap:+7.1f}")
    print(f"  identity-penalty read: median gap on shared bins "
          f"{np.median(gaps):+.1f} mm vs within-subject spread "
          f"{e_w.std():.1f} mm")
    results["shape"] = dict(corr_dist_err=r_ec, corr_dist_var=r_vc,
                            median_gap_mm=float(np.median(gaps)),
                            bins=[[round(float(x), 2) if np.isfinite(x)
                                   else None for x in r] for r in rows])

    fig, ax = plt.subplots(figsize=(8, 4.6))
    mids = 0.5 * (edges[:-1] + edges[1:])
    ax.scatter(d_c, e_c, s=6, color=C_AQUA, alpha=0.25, lw=0,
               label="cross-subject queries")
    ax.plot(mids, [r[2] for r in rows], "o-", color=C_BLUE,
            label="within-subject (binned)")
    ax.plot(mids, [r[4] for r in rows], "o-", color=C_RED,
            label="cross-subject (binned)")
    ax.set_xlabel("input distance to training support (mm)")
    ax.set_ylabel("position error (mm)")
    ax.grid(color=C_GRID, lw=0.7); ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=9)
    fig.suptitle("fist-bump LOSO — error vs distance-to-support "
                 "(smooth curve vs identity cliff)", fontsize=10)
    fig.tight_layout()
    fig.savefig(f"{OUT_DIR}/shape.png", dpi=110)
    plt.close(fig)

    # ---- 4. combined-vs-per-person LOTO ---------------------------------------
    print("\n#### 4. combined vs per-person (LOTO on each subject)")
    results["combined_vs_per_person"] = {}
    fnA = make_kmp_fn("A")
    for s in subjects:
        own = by_subj[s]
        other = by_subj[[x for x in subjects if x != s][0]]
        per = run_loo(own, fnA, score_fn=score_prediction_fullrot,
                      verbose=False)

        def fn_comb(train, test, idx):
            return fnA(train + other, test, idx)
        comb = run_loo(own, fn_comb, score_fn=score_prediction_fullrot,
                       verbose=False)
        cost_pos = comb["pos_rmse_mm"] - per["pos_rmse_mm"]
        cost_or = (comb["orient_deg_grasp_mean"]
                   - per["orient_deg_grasp_mean"])
        print(f"  {s:7s}: per-person {per['pos_rmse_mm']:6.1f} mm / "
              f"{per['orient_deg_grasp_mean']:4.1f}°   combined "
              f"{comb['pos_rmse_mm']:6.1f} mm / "
              f"{comb['orient_deg_grasp_mean']:4.1f}°   "
              f"cost {cost_pos:+.1f} mm / {cost_or:+.2f}°")
        results["combined_vs_per_person"][s] = dict(
            per_pos=per["pos_rmse_mm"], comb_pos=comb["pos_rmse_mm"],
            per_or=per["orient_deg_grasp_mean"],
            comb_or=comb["orient_deg_grasp_mean"])

    with open(f"{OUT_DIR}/results.json", "w") as f:
        json.dump(results, f, indent=1, default=float)
    print(f"\n  outputs -> {OUT_DIR}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
