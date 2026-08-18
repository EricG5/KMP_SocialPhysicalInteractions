"""Stage 1 LOO driver — mirrors the eBIP LOO harness so cross-method numbers are
apples-to-apples (DEVELOPMENT_PLAN Stage 1).

Model-agnostic by design: the caller supplies a ``predict_fn`` that trains on the
N−1 training demos and returns the predicted ``(12, T)`` baton trajectory for the
held-out demo, queried **reactively** (input = the held-out demo's observed hand
pose per timestep). That keeps this harness independent of the KMP/frame details
(those live in the Stage 3 variant scripts) and unit-testable without the heavy
data import.

``predict_fn(train_demos, test_demo, test_index) -> pred (12, T)`` where the
returned ``T`` must equal ``test_demo.shape[1]`` (one prediction per observed step).
"""

from __future__ import annotations

from typing import Callable

import numpy as np

from .score import score_prediction

PredictFn = Callable[[list, np.ndarray, int], np.ndarray]
ScoreFn = Callable[..., dict]


def _aggregate(per_demo: list[dict]) -> dict:
    """Pool per-held-out-demo scores into session-level summaries."""
    pos = np.array([d["pos_rmse_mm"] for d in per_demo])
    omean = np.array([d["orient_deg_mean"] for d in per_demo])
    ograsp = np.array([d["orient_deg_grasp"] for d in per_demo])
    pend = np.array([d["pos_endpoint_err_mm"] for d in per_demo])
    return {
        "n": len(per_demo),
        # position (verdict-grade)
        "pos_rmse_mm": float(np.sqrt(np.mean(pos ** 2))),   # RMS across held-out demos
        "pos_rmse_mm_mean": float(pos.mean()),
        "pos_endpoint_err_mm_mean": float(pend.mean()),
        # orientation (diagnostic only — Invariant 1)
        "orient_deg_mean": float(omean.mean()),
        "orient_deg_grasp_mean": float(ograsp.mean()),
        "orient_deg_grasp_std": float(ograsp.std()),
        "per_demo": per_demo,
    }


def run_loo(demos: list[np.ndarray], predict_fn: PredictFn, *,
            score_fn: ScoreFn = score_prediction,
            quotient_flip: bool = False, verbose: bool = True) -> dict:
    """Leave-one-demo-out over a single session (e.g. held-out BH1).

    For each demo i: train on all others, predict i reactively, score.

    ``score_fn`` scores ``(pred, true)`` and defaults to the 12-D baton
    :func:`score_prediction`; the HR dataset passes ``score_prediction_6d`` (both
    return the same key set, so aggregation is unchanged).
    """
    per_demo = []
    for i in range(len(demos)):
        train = [d for j, d in enumerate(demos) if j != i]
        pred = predict_fn(train, demos[i], i)
        s = score_fn(pred, demos[i], quotient_flip=quotient_flip)
        s["held_out_index"] = i
        per_demo.append(s)
        if verbose:
            print(f"  LOO demo {i:2d}: pos_rmse={s['pos_rmse_mm']:6.1f} mm  "
                  f"orient(grasp)={s['orient_deg_grasp']:5.1f}°")
    return _aggregate(per_demo)


def run_cross_session(train_demos: list[np.ndarray], test_demos: list[np.ndarray],
                      predict_fn: PredictFn, *, score_fn: ScoreFn = score_prediction,
                      quotient_flip: bool = False, verbose: bool = True) -> dict:
    """Train on a full session (BH1), test every demo of an unseen session (BH2).

    For BH this is the cross-user generalization read. For the HR dataset (same
    receiver across batches) it is a **data-robustness** check, not transfer.
    The same trained model predicts each test demo reactively; no retraining.
    """
    per_demo = []
    for i, test in enumerate(test_demos):
        pred = predict_fn(train_demos, test, i)
        s = score_fn(pred, test, quotient_flip=quotient_flip)
        s["held_out_index"] = i
        per_demo.append(s)
        if verbose:
            print(f"  BH2 demo {i:2d}: pos_rmse={s['pos_rmse_mm']:6.1f} mm  "
                  f"orient(grasp)={s['orient_deg_grasp']:5.1f}°")
    return _aggregate(per_demo)
