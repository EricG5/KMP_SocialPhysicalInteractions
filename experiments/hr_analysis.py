"""HR dataset analysis: (a) domain-appropriate reference bounds, (b) honest
nested-LOO-CV hyperparameter tuning of the reactive KMP.

The BH Vicon 25 mm bound is a weak yardstick for this markerless-hand deployment
data (different sensor, different pipeline). So we first establish references
*from this data itself*:

* **Naive ceiling** — predict the grand-mean EE pose, ignoring the hand. Any
  reactive map must beat this.
* **kNN local regressor** — a competent, assumption-light hand→EE baseline
  (neighbour-mean over pooled training correspondences). A fair yardstick for the
  KMP: we should be at least this good.
* **Aleatoric floor** — the local spread of EE among near hand-neighbours: the
  irreducible ambiguity no deterministic map can beat. The gap between the floor
  and the achieved error is *coverage* (sparse support / few demos), not noise.

All predictor errors go through the same ``run_loo`` + ``score_prediction_6d``
harness as the KMP, so numbers are directly comparable.

Then (b) tunes ``n_states``/``kh_scale``/``lamda`` by **nested LOO CV**: an outer
leave-one-demo-out for unbiased evaluation, an inner LOO (over the outer training
demos) to pick hyperparameters. The GMM reference depends only on ``n_states``, so
it is built once per ``n_states`` per fold and the ``kh``/``lamda`` grid is swept
with cheap KMP re-solves.

Run: ``python3 -m experiments.hr_analysis`` (``--fast`` uses a coarse grid /
strided inner queries).
"""

from __future__ import annotations

import itertools
import sys
import time

import numpy as np

from kmp_core.reactive import correspondence_gmr_reference, kh_from_inputs
from kmp_core.kernel import gaussian_block
from kmp_core.kmp import KMP
from eval.loo import run_loo
from eval.score import score_prediction_6d
from experiments.dataset_hr import load_hr
from experiments.variant_a_hr import hr_input, hr_target, _score_fn

O = 6  # EE output dim


# ---------------------------------------------------------------- baselines (a)
def _pool(train):
    H = np.hstack([hr_input(d) for d in train])   # (3, N)
    E = np.hstack([hr_target(d) for d in train])  # (6, N)
    return H, E


def make_naive_predict_fn():
    """Predict the grand-mean training EE pose (hand-agnostic ceiling)."""
    def f(train, test, idx):
        _, E = _pool(train)
        return np.repeat(E.mean(axis=1)[:, None], test.shape[1], axis=1)
    return f


def make_knn_predict_fn(k):
    """Predict the neighbour-mean EE over pooled correspondences (kNN in hand space)."""
    def f(train, test, idx):
        H, E = _pool(train)
        q = hr_input(test)
        out = np.zeros((O, test.shape[1]))
        for t in range(test.shape[1]):
            d2 = np.sum((H - q[:, t:t + 1]) ** 2, axis=0)
            nn = np.argpartition(d2, k)[:k]
            out[:, t] = E[:, nn].mean(axis=1)
        return out
    return f


def aleatoric_floor_mm(demos, k=5):
    """LOO estimate of the irreducible EE-position spread among near hand-neighbours.

    For each held-out step, the RMS per-axis std of the k nearest training EE
    positions — the ambiguity a perfect map still carries. Returned in mm.
    """
    stds = []
    for i in range(len(demos)):
        train = [d for j, d in enumerate(demos) if j != i]
        H, E = _pool(train)
        q = hr_input(demos[i])
        for t in range(q.shape[1]):
            d2 = np.sum((H - q[:, t:t + 1]) ** 2, axis=0)
            nn = np.argpartition(d2, k)[:k]
            stds.append(E[:3, nn].std(axis=1).mean())
    return float(np.sqrt(np.mean(np.square(stds))) * 1000.0)


# ------------------------------------------------------------- KMP tuning (b)
def _kmp_predict(ref, kh, lamda, Q):
    """Vectorised reactive KMP mean for query columns ``Q`` (3, T) → ``(O, T)``.

    For the scalar Gaussian block ``k(a,b)·I``, the KMP mean reduces to
    ``K_test @ (Kinv·Y)`` (validated to 1e-11 vs ``KMP.predict_traj``), avoiding
    the per-step Python kernel loop — ~100× faster, which makes nested CV cheap.
    """
    kmp = KMP(lambda a, b: gaussian_block(a, b, kh, O), out_dim=O, lamda=lamda).fit(ref)
    M = (kmp._Kinv @ kmp._Y).reshape(len(ref), O)     # (N, O) weights
    S = np.array([r["s"] for r in ref])               # (N, 3) reference inputs
    d2 = ((Q.T[:, None, :] - S[None, :, :]) ** 2).sum(axis=-1)  # (T, N)
    return (np.exp(-kh * d2) @ M).T                    # (O, T)


def _grid_inner_scores(train, grid_ns, grid_kh, grid_lam, n_ref, stride=1):
    """Mean per-demo position RMSE (mm) over LOO of ``train`` for every grid combo.

    Reference is built once per ``n_states`` per inner fold; ``kh``/``lamda`` are
    swept with cheap re-solves. ``stride`` subsamples query steps (inner selection
    only) for speed.
    """
    acc = {c: [] for c in itertools.product(grid_ns, grid_kh, grid_lam)}
    for i in range(len(train)):
        tr = [d for j, d in enumerate(train) if j != i]
        te = train[i]
        true = hr_target(te)[:3, ::stride]
        Q = hr_input(te)[:, ::stride]
        for ns in grid_ns:
            ref, info = correspondence_gmr_reference(tr, hr_input, hr_target,
                                                     n_states=ns, n_ref=n_ref)
            for khs in grid_kh:
                kh = kh_from_inputs(info["ref_inputs"], scale=khs)
                for lam in grid_lam:
                    pred = _kmp_predict(ref, kh, lam, Q)
                    rmse = np.sqrt(np.mean((pred[:3] - true) ** 2)) * 1000.0
                    acc[(ns, khs, lam)].append(rmse)
    return {c: float(np.mean(v)) for c, v in acc.items()}


def nested_cv(demos, grid_ns, grid_kh, grid_lam, *, n_ref=100, stride=1, verbose=True):
    """Nested LOO CV. Outer LOO = unbiased eval; inner LOO picks hyperparameters.

    Returns ``(agg, picks)`` where ``agg`` is the outer-fold aggregate (same keys
    as ``run_loo``) and ``picks`` is the per-outer-fold selected ``(ns, kh, lam)``.
    """
    per_demo, picks = [], []
    for i in range(len(demos)):
        train = [d for j, d in enumerate(demos) if j != i]
        scores = _grid_inner_scores(train, grid_ns, grid_kh, grid_lam, n_ref, stride)
        best = min(scores, key=scores.get)
        picks.append(best)
        ns, khs, lam = best
        ref, info = correspondence_gmr_reference(train, hr_input, hr_target,
                                                 n_states=ns, n_ref=n_ref)
        kh = kh_from_inputs(info["ref_inputs"], scale=khs)
        pred = _kmp_predict(ref, kh, lam, hr_input(demos[i]))
        s = score_prediction_6d(pred, hr_target(demos[i]))
        s["held_out_index"] = i
        per_demo.append(s)
        if verbose:
            print(f"  outer demo {i:2d}: pick(ns={ns},kh×{khs},λ={lam})  "
                  f"pos_rmse={s['pos_rmse_mm']:6.1f} mm  "
                  f"orient(grasp)={s['orient_deg_grasp']:5.1f}°")
    from eval.loo import _aggregate
    return _aggregate(per_demo), picks


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    fast = "--fast" in argv
    demos = load_hr(verbose=True)

    # ---- (a) domain-appropriate references ----
    print("\n=== (a) domain references (same LOO harness / metric as the KMP) ===")
    naive = run_loo(demos, make_naive_predict_fn(), score_fn=_score_fn, verbose=False)
    print(f"  naive (grand-mean EE, hand-agnostic ceiling): "
          f"pos_rmse = {naive['pos_rmse_mm']:.1f} mm")
    for k in (3, 5, 8):
        knn = run_loo(demos, make_knn_predict_fn(k), score_fn=_score_fn, verbose=False)
        print(f"  kNN local regressor (k={k}):                    "
              f"pos_rmse = {knn['pos_rmse_mm']:.1f} mm")
    print(f"  aleatoric floor (local EE spread, k=5):         "
          f"{aleatoric_floor_mm(demos):.1f} mm")
    print(f"  [prior BH-Vicon bound, weak cross-domain yardstick: 25 mm]")

    # ---- (b) nested-LOO-CV tuned KMP ----
    if fast:
        grid_ns, grid_kh, grid_lam, stride = [6, 8, 10], [0.5, 1.0, 2.0], [0.1, 1.0, 10.0], 2
    else:
        grid_ns = [4, 6, 8, 10, 12]
        grid_kh = [0.25, 0.5, 1.0, 2.0, 4.0]
        grid_lam = [0.1, 1.0, 10.0]
        stride = 1
    ncombo = len(grid_ns) * len(grid_kh) * len(grid_lam)
    print(f"\n=== (b) nested LOO CV — {ncombo} combos "
          f"(ns{grid_ns} × kh{grid_kh} × λ{grid_lam}), stride={stride} ===")
    t0 = time.time()
    agg, picks = nested_cv(demos, grid_ns, grid_kh, grid_lam, stride=stride)
    dt = time.time() - t0
    print(f"\n  tuned KMP (unbiased outer-LOO):")
    print(f"    pos_rmse_mm (RMS over demos)  = {agg['pos_rmse_mm']:.1f} mm")
    print(f"    pos_rmse_mm (mean over demos) = {agg['pos_rmse_mm_mean']:.1f} mm")
    print(f"    endpoint pos err (mean)       = {agg['pos_endpoint_err_mm_mean']:.1f} mm")
    print(f"    orient axis @grasp (mean)     = {agg['orient_deg_grasp_mean']:.1f}°")
    # modal pick
    from collections import Counter
    print(f"    selected params per fold      = {picks}")
    print(f"    modal pick                    = {Counter(picks).most_common(1)[0][0]}")
    print(f"  ({len(demos)} outer folds, {ncombo} combos each, {dt:.0f}s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
