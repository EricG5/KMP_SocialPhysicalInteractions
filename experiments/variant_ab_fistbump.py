"""Initial fist-bump KMP — Variants A & B on the single-person pilot capture.

SCOPE (pre-registered, 2026-07-08 — read before quoting any number):
single observed participant, single tempo, standardized controlled side. This
is a MACHINERY / capture-design shakedown: does the track-C pipeline (export →
origin reframe → reactive KMP → live-H(t) reconstruction) produce a trainable,
smooth, covariance-honest map end-to-end? It is NOT evidence of reactive
generalization (output side is near-constant by design — run_log 2026-07-07)
and NOT a LOSO/transfer read. Gates, fixed before looking at output:

  * position: KMP must beat the kNN local regressor on the same folds
    (data-derived reference, HR-analysis pattern); naive-mean is the ceiling.
  * orientation (full geodesic, task-defined — track-C invariant 6): contact
    error should sit at the σ_within scale (S2 ≈ 7.3° mean dev, from QC) —
    values far above it indicate a machinery bug, not a modelling verdict.
  * B−A delta (orientation at contact) is the unit of analysis; B should not
    be worse (the live obs-fist frame is the native task encoding here).
  * covariance: predicted variance must grow with distance-to-support.

Variants (frames.handrel adapters, controlled fist in the "baton" slot):
  A (baseline):  input = obs-fist POSITION (3D, origin frame);
                 output = controlled fist pose ABSOLUTE (origin frame).
  B (native):    input = obs-fist POSE (6D, + orientation — Vicon-clean, so
                 admissible per track-B's sensor-quality rule);
                 output = controlled fist pose in live H(t), re-anchored
                 every step, reconstructed via the live test obs pose.

Reads: (1) LOTO over the 18 usable takes; (2) cross-session train-S2→test-S1
(the interruption gave a real stance/plate step — the one honest, if weak,
generalization probe this data offers); (3) §7.2-style shape test; (4) output
smoothness. Reference builder = ``correspondence_gmr_reference`` (reactive
correspondence form; phase never enters). Hyperparameters start at the
HR-tuned values — ``--grid`` runs a coarse sensitivity sweep (reported, not
used to re-pick the headline).

Run: ``python3 -m experiments.variant_ab_fistbump`` (``--grid`` for the
sensitivity sweep).
Gated on ``experiments.validate_frames_fistbump`` PASS (2026-07-08: passed).
"""

from __future__ import annotations

import sys
import time

import numpy as np
from scipy.spatial.transform import Rotation as R

from kmp_core.reactive import (fit_reactive_kmp, predict_demo,
                               correspondence_gmr_reference)
from eval.loo import run_loo, run_cross_session
from eval.score import score_prediction_fullrot
from frames.handrel import (variant_a_input, variant_b_input, variant_a_target,
                            assemble_variant_a, assemble_variant_b)
from experiments.dataset_fistbump import (load_fistbump, split_by_session,
                                          fb_variant_b_target)

# HR-tuned starting hyperparameters (nested-CV modal pick, 2026-07-02) — the
# pre-registered initial setting for this machinery test, NOT re-tuned on the
# pilot before the headline read.
N_STATES = 4
N_REF = 100
KH_SCALE = 0.25
LAMDA = 10.0

SIGMA_WITHIN_S2_DEG = 7.3   # QC 2026-07-07, orientation sanity scale
KNN_K = 10


# ---------------------------------------------------------------- predictors
def make_kmp_fn(variant: str):
    inp = variant_a_input if variant == "A" else variant_b_input
    tgt = variant_a_target if variant == "A" else fb_variant_b_target
    asm = assemble_variant_a if variant == "A" else assemble_variant_b

    def predict_fn(train, test, idx):
        kmp, _ = fit_reactive_kmp(
            train, inp, tgt, n_states=N_STATES, n_ref=N_REF,
            kh_scale=KH_SCALE, lamda=LAMDA,
            ref_builder=correspondence_gmr_reference)
        return asm(predict_demo(kmp, test, inp), test)
    return predict_fn


def _pool(train, inp, tgt):
    X = np.hstack([inp(d) for d in train])   # (I, N)
    Y = np.hstack([tgt(d) for d in train])   # (6, N)
    return X, Y


def _mean_pose6(Y: np.ndarray) -> np.ndarray:
    """Mean of a (6, N) pose set: euclidean on pos, chordal quat mean on rot."""
    q = R.from_rotvec(Y[3:6].T).as_quat()
    for t in range(1, len(q)):
        if np.dot(q[t], q[0]) < 0:
            q[t] = -q[t]
    m = q.mean(axis=0)
    rot = R.from_quat(m / np.linalg.norm(m)).as_rotvec()
    return np.concatenate([Y[0:3].mean(axis=1), rot])


def naive_mean_fn(train, test, idx):
    """Grand-mean controlled pose, ignoring the observed fist (the ceiling)."""
    _, Y = _pool(train, variant_a_input, variant_a_target)
    mu = _mean_pose6(Y)
    return assemble_variant_a(np.tile(mu[:, None], (1, test.shape[1])), test)


def knn_fn(train, test, idx):
    """kNN local regressor on pooled correspondences (position input)."""
    X, Y = _pool(train, variant_a_input, variant_a_target)
    q = variant_a_input(test)                                  # (3, T)
    pred = np.empty((6, q.shape[1]))
    for t in range(q.shape[1]):
        d2 = np.sum((X - q[:, t:t + 1]) ** 2, axis=0)
        nb = np.argpartition(d2, KNN_K)[:KNN_K]
        pred[:, t] = _mean_pose6(Y[:, nb])
    return assemble_variant_a(pred, test)


# ---------------------------------------------------------------- reporting
def _report(title, agg):
    print(f"=== {title} ===")
    print(f"  pos_rmse {agg['pos_rmse_mm']:6.1f} mm (RMS) / "
          f"{agg['pos_rmse_mm_mean']:6.1f} mm (mean)   "
          f"pos@contact {agg['pos_endpoint_err_mm_mean']:6.1f} mm")
    print(f"  orient (full geodesic): traj {agg['orient_deg_mean']:5.1f}°   "
          f"@contact {agg['orient_deg_grasp_mean']:5.1f}° "
          f"(± {agg['orient_deg_grasp_std']:.1f}°)   "
          f"[σ_within scale ≈ {SIGMA_WITHIN_S2_DEG}°]")


def smoothness(preds, demos):
    """RMS second difference of the ctrl position track (mm/step²), pred vs true."""
    rms = lambda a: float(np.sqrt(np.mean(np.diff(a, 2, axis=1) ** 2)) * 1e3)  # noqa: E731
    return (np.mean([rms(p[0:3]) for p in preds]),
            np.mean([rms(d[0:3]) for d in demos]))


def shape_test(demos):
    """Variant A per-step: pos error + predicted var vs distance-to-support."""
    dist, err, var = [], [], []
    for i in range(len(demos)):
        train = [d for j, d in enumerate(demos) if j != i]
        kmp, info = fit_reactive_kmp(
            train, variant_a_input, variant_a_target, n_states=N_STATES,
            n_ref=N_REF, kh_scale=KH_SCALE, lamda=LAMDA, with_var=True,
            ref_builder=correspondence_gmr_reference)
        ref_in = info["ref_inputs"]
        q = variant_a_input(demos[i])
        true6 = variant_a_target(demos[i])
        for t in range(0, q.shape[1], 4):          # stride: shape, not census
            mu, sigma = kmp.predict_mean_var(q[:, t])
            dist.append(np.sqrt(np.min(np.sum((ref_in - q[:, t:t + 1]) ** 2,
                                              axis=0))) * 1e3)
            err.append(np.linalg.norm(mu[0:3] - true6[0:3, t]) * 1e3)
            var.append(float(np.trace(sigma[0:3, 0:3])))
    return np.array(dist), np.array(err), np.array(var)


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    demos, meta = load_fistbump(verbose=True)
    score = score_prediction_fullrot

    predictors = [("KMP Variant A", make_kmp_fn("A")),
                  ("KMP Variant B", make_kmp_fn("B")),
                  ("kNN (k=10)   ", knn_fn),
                  ("naive mean   ", naive_mean_fn)]

    # ---- 1. LOTO over usable takes -------------------------------------------
    print(f"\n#### LOTO over {len(demos)} usable takes "
          f"(single person — machinery read, NOT generalization)")
    aggs = {}
    for name, fn in predictors:
        t0 = time.time()
        aggs[name] = run_loo(demos, fn, score_fn=score, verbose=False)
        _report(f"{name.strip()} — LOTO", aggs[name])
        print(f"  ({time.time() - t0:.1f}s)")
    a, b = aggs["KMP Variant A"], aggs["KMP Variant B"]
    knn = aggs["kNN (k=10)   "]
    print("\n  gates:")
    print(f"    KMP-A beats kNN on position: "
          f"{'PASS' if a['pos_rmse_mm'] < knn['pos_rmse_mm'] else 'FAIL'} "
          f"({a['pos_rmse_mm']:.1f} vs {knn['pos_rmse_mm']:.1f} mm)")
    dBA = b["orient_deg_grasp_mean"] - a["orient_deg_grasp_mean"]
    print(f"    B−A orientation@contact delta: {dBA:+.2f}° "
          f"({'B not worse — PASS' if dBA <= 0.5 else 'B worse — inspect'})")

    # ---- 2. cross-session S2 → S1 (stance/plate step probe) ------------------
    print("\n#### cross-session: train S2 (post-break) → test S1 (pre-break)")
    by = split_by_session(demos, meta)
    for name, fn in predictors:
        agg = run_cross_session(by["S2"], by["S1"], fn, score_fn=score,
                                verbose=False)
        _report(f"{name.strip()} — S2→S1", agg)

    # ---- 3. smoothness --------------------------------------------------------
    fnA = make_kmp_fn("A")
    preds = [fnA([d for j, d in enumerate(demos) if j != i], demos[i], i)
             for i in range(len(demos))]
    sm_p, sm_t = smoothness(preds, demos)
    print(f"\n#### smoothness (RMS 2nd-diff, ctrl position): "
          f"pred {sm_p:.3f} vs true {sm_t:.3f} mm/step² "
          f"({'smoother than demo — OK' if sm_p <= sm_t else 'rougher — inspect'})")

    # ---- 4. shape test --------------------------------------------------------
    dist, err, var = shape_test(demos)
    r_e = float(np.corrcoef(dist, err)[0, 1])
    r_v = float(np.corrcoef(dist, var)[0, 1])
    print(f"\n#### shape test (Variant A, {len(dist)} strided queries)")
    print(f"  corr(dist→support, pos_err)  = {r_e:+.2f}")
    print(f"  corr(dist→support, pred_var) = {r_v:+.2f}   "
          f"({'covariance honest' if r_v > 0 else 'covariance NOT growing — inspect'})")
    edges = np.quantile(dist, np.linspace(0, 1, 6))
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (dist >= lo) & (dist <= hi)
        print(f"    dist [{lo:5.1f},{hi:5.1f}] mm : err {err[m].mean():5.1f} mm  "
              f"(n={m.sum()})")

    # ---- optional coarse sensitivity sweep ------------------------------------
    if "--grid" in argv:
        print("\n#### coarse hyperparameter sensitivity "
              "(LOTO pos_rmse / pos@contact / orient@contact)")
        global N_STATES, KH_SCALE, LAMDA
        base = (N_STATES, KH_SCALE, LAMDA)
        for variant in ("A", "B"):
            for ns, khs, lam in [(2, 0.25, 10), (4, 0.25, 10), (8, 0.25, 10),
                                 (4, 1.0, 10), (4, 4.0, 10),
                                 (4, 0.25, 1), (4, 4.0, 1)]:
                N_STATES, KH_SCALE, LAMDA = ns, khs, lam
                agg = run_loo(demos, make_kmp_fn(variant), score_fn=score,
                              verbose=False)
                print(f"  {variant}: n_states={ns} kh_scale={khs:<5} lamda={lam:<4} → "
                      f"{agg['pos_rmse_mm']:6.1f} mm / "
                      f"{agg['pos_endpoint_err_mm_mean']:6.1f} mm / "
                      f"{agg['orient_deg_grasp_mean']:5.1f}°")
        N_STATES, KH_SCALE, LAMDA = base
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
