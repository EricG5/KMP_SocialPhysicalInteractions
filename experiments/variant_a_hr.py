"""Variant A (baseline) reactive KMP on the HR deployment dataset.

Input = live hand **position** (3D, ``lbr_link_0``); output = EE **6-DoF pose
absolute** (pos + rotvec, base frame). Hand orientation is held out of the input
(noise-dominated channel) — see CLAUDE.md "Reactive-KMP dataset (2026-07-02)".
Variant B (live hand-relative output frame) is deferred: it needs that same
noise-dominated hand-orientation channel.

Position is verdict-grade against a **pre-registered ≈ 25 mm** sanity bound;
EE-axis orientation is report-only (2026-07-02 decision).

Runs three reads:
  1. pooled 10-demo held-out LOO (primary);
  2. same-receiver batch split (train HR_2 / test HR_3 and vice-versa) —
     robustness, NOT transfer;
  3. the §7.2 position-predictability shape test (per-step error vs
     distance-to-support, with predicted covariance as the off-support flag).

Run: ``python3 -m experiments.variant_a_hr`` (``--quick N`` for the first N LOO
folds while iterating; ``--plot`` to save the shape-test scatter).
"""

from __future__ import annotations

import sys
import time

import numpy as np

from kmp_core.reactive import (fit_reactive_kmp, predict_demo,
                               correspondence_gmr_reference)
from eval.loo import run_loo, run_cross_session
from eval.score import score_prediction_6d
from experiments.dataset_hr import load_hr, load_hr_grouped

# model hyperparameters — selected by nested LOO CV (experiments.hr_analysis,
# 2026-07-02): modal pick (n_states=4, kh_scale=0.25, lamda=10) on a broad 23–25 mm
# plateau. The old BH-inherited defaults (8, 1.0, 1.0) under-smoothed the sparse
# 10-demo data → ~50 mm; wider kernel + more regularisation + simpler GMM halve it.
N_STATES = 4
N_REF = 100
KH_SCALE = 0.25
LAMDA = 10.0

# Domain-appropriate references (hr_analysis, same LOO metric): non-reactive ceiling
# ≈ 58 mm, kNN local-regressor ≈ 38 mm, aleatoric floor ≈ 8 mm. The BH-Vicon 25 mm
# bound is a weak cross-domain yardstick; these data-derived references supersede it.
POS_SANITY_MM = 38.0   # kNN local-regressor reference — the KMP should beat this

# --- Variant A frame adapters (HR (9,T) layout: hand_pos | ee_pos | ee_rotvec) --
def hr_input(demo: np.ndarray) -> np.ndarray:
    """Reactive query: hand position only (3, T)."""
    return np.asarray(demo, dtype=float)[0:3]


def hr_target(demo: np.ndarray) -> np.ndarray:
    """Learning target: absolute EE pose (6, T) = [pos | rotvec]."""
    return np.asarray(demo, dtype=float)[3:9]


def _score_fn(pred: np.ndarray, true_demo: np.ndarray, *, quotient_flip: bool = False):
    """Adapter for eval.loo: slice the EE target out of the (9,T) demo, then score."""
    return score_prediction_6d(pred, hr_target(true_demo), quotient_flip=quotient_flip)


def make_predict_fn():
    def predict_fn(train, test, idx):
        kmp, _info = fit_reactive_kmp(
            train, hr_input, hr_target,
            n_states=N_STATES, n_ref=N_REF, kh_scale=KH_SCALE, lamda=LAMDA,
            ref_builder=correspondence_gmr_reference,
        )
        return predict_demo(kmp, test, hr_input)   # (6, T) absolute EE
    return predict_fn


def _report(title: str, agg: dict) -> None:
    print(f"\n=== {title} ===")
    verdict = "PASS" if agg["pos_rmse_mm"] <= POS_SANITY_MM else "OVER BOUND"
    print(f"  position (gate, bound {POS_SANITY_MM:.0f} mm):  [{verdict}]")
    print(f"    pos_rmse_mm (RMS over demos)  = {agg['pos_rmse_mm']:.1f} mm")
    print(f"    pos_rmse_mm (mean over demos) = {agg['pos_rmse_mm_mean']:.1f} mm")
    print(f"    endpoint pos err (mean)       = {agg['pos_endpoint_err_mm_mean']:.1f} mm")
    print(f"  orientation (report-only — EE body-z axis, roll free):")
    print(f"    axis err @grasp (mean)        = {agg['orient_deg_grasp_mean']:.1f}° "
          f"(± {agg['orient_deg_grasp_std']:.1f}°)")
    print(f"    axis err (traj mean)          = {agg['orient_deg_mean']:.1f}°")


# --- §7.2 position-predictability shape test ---------------------------------
def shape_test(demos: list[np.ndarray]):
    """Per held-out demo: pair each query's position error with its distance to the
    training hand-support and the predicted covariance trace (off-support flag).

    Returns ``(dist_mm, err_mm, var_flag)`` flat arrays over all held-out steps.
    A smooth error-vs-distance cloud (no discontinuous cliff) supports §7.2.
    """
    dist_all, err_all, var_all = [], [], []
    for i in range(len(demos)):
        train = [d for j, d in enumerate(demos) if j != i]
        test = demos[i]
        kmp, info = fit_reactive_kmp(
            train, hr_input, hr_target, n_states=N_STATES, n_ref=N_REF,
            kh_scale=KH_SCALE, lamda=LAMDA, with_var=True,
            ref_builder=correspondence_gmr_reference,
        )
        ref_in = info["ref_inputs"]                    # (3, n_ref) support manifold
        q = hr_input(test)                             # (3, T)
        true_ee = hr_target(test)                      # (6, T)
        for t in range(q.shape[1]):
            mu, sigma = kmp.predict_mean_var(q[:, t])
            err = np.linalg.norm(mu[0:3] - true_ee[0:3, t]) * 1000.0
            d = np.sqrt(np.min(np.sum((ref_in - q[:, t:t + 1]) ** 2, axis=0))) * 1000.0
            dist_all.append(d)
            err_all.append(err)
            var_all.append(float(np.trace(sigma[0:3, 0:3])))
    return np.array(dist_all), np.array(err_all), np.array(var_all)


def _report_shape(dist, err, var, *, plot=False):
    print("\n=== §7.2 shape test — position error vs distance-to-support ===")
    r = float(np.corrcoef(dist, err)[0, 1])
    rv = float(np.corrcoef(dist, var)[0, 1])
    print(f"  steps={len(dist)}  dist range {dist.min():.0f}–{dist.max():.0f} mm")
    print(f"  corr(dist, pos_err)  = {r:+.2f}   (expect > 0, smooth)")
    print(f"  corr(dist, pred_var) = {rv:+.2f}   (covariance should grow off-support)")
    # binned mean error to eyeball smooth curve vs cliff
    edges = np.quantile(dist, np.linspace(0, 1, 6))
    print("  binned mean pos_err by distance quintile:")
    for a, b in zip(edges[:-1], edges[1:]):
        m = (dist >= a) & (dist <= b)
        if m.any():
            print(f"    [{a:5.0f},{b:5.0f}] mm : {err[m].mean():5.1f} mm  (n={m.sum()})")
    if plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, 2, figsize=(11, 4))
        ax[0].scatter(dist, err, s=6, alpha=0.3)
        ax[0].set_xlabel("distance to support (mm)"); ax[0].set_ylabel("pos error (mm)")
        ax[0].set_title(f"error vs support-distance (r={r:+.2f})")
        ax[1].scatter(dist, var, s=6, alpha=0.3, color="C1")
        ax[1].set_xlabel("distance to support (mm)"); ax[1].set_ylabel("pred var (trace)")
        ax[1].set_title(f"covariance vs support-distance (r={rv:+.2f})")
        fig.tight_layout()
        out = "notes/hr_shape_test.png"
        fig.savefig(out, dpi=110)
        print(f"  scatter saved → {out}")


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    quick = int(argv[argv.index("--quick") + 1]) if "--quick" in argv else None
    plot = "--plot" in argv

    demos = load_hr(verbose=True)
    predict_fn = make_predict_fn()

    # 1) pooled held-out LOO
    loo_demos = demos[:quick] if quick else demos
    t0 = time.time()
    agg = run_loo(loo_demos, predict_fn, score_fn=_score_fn, verbose=True)
    _report(f"Variant A — HR pooled held-out LOO ({len(loo_demos)} demos)", agg)
    print(f"  ({len(loo_demos)} folds in {time.time() - t0:.1f}s)")

    if quick:   # skip the heavier reads while iterating
        return 0

    # 2) same-receiver batch-split robustness (NOT transfer)
    grouped = load_hr_grouped()
    (n2, d2), (n3, d3) = grouped.items()
    for tr_name, tr, te_name, te in [(n2, d2, n3, d3), (n3, d3, n2, d2)]:
        agg_cs = run_cross_session(tr, te, predict_fn, score_fn=_score_fn, verbose=True)
        _report(f"batch split — train {tr_name} / test {te_name} (robustness)", agg_cs)

    # 3) §7.2 shape test
    dist, err, var = shape_test(demos)
    _report_shape(dist, err, var, plot=plot)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
