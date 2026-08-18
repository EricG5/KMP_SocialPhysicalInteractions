"""Tune the reactive-KMP kernel width on BH1 held-out LOO (Variant A).

BH1 is the training session, so picking ``kh`` on its held-out LOO is legitimate
model selection (the verdict is on BH2). The per-fold GMR reference is cached so
only the kernel changes across the sweep — one GMM fit per fold, many cheap kh.

Run: ``python3 -m experiments.tune_variant_a``.
"""

from __future__ import annotations

import time

import numpy as np

from kmp_core.reactive import phase_gmr_reference, kh_from_inputs
from kmp_core.kernel import gaussian_block
from kmp_core.kmp import KMP
from frames.handrel import variant_a_input, variant_a_target, assemble_variant_a
from eval.score import score_prediction
from experiments.dataset import load_session

N_STATES = 8
N_REF = 100
LAMDA = 1.0
KH_SCALES = [0.03, 0.0625, 0.125, 0.25, 0.5, 1.0]


def main() -> int:
    demos = load_session("BH1_2026_06_12")
    n = len(demos)
    print(f"BH1: {n} demos — caching per-fold GMR reference, sweeping kh_scale ...")

    # Cache the reference (GMM/GMR) for each LOO fold once.
    folds = []
    t0 = time.time()
    for i in range(n):
        train = [d for j, d in enumerate(demos) if j != i]
        ref, info = phase_gmr_reference(train, variant_a_input, variant_a_target,
                                        n_states=N_STATES, n_ref=N_REF)
        folds.append((ref, info, demos[i]))
    print(f"  cached {n} references in {time.time()-t0:.1f}s")

    print(f"\n  {'kh_scale':>8} {'kh':>10} {'pos_rmse_mm':>12} {'endpoint_mm':>12} "
          f"{'orient_grasp':>13}")
    results = {}
    for scale in KH_SCALES:
        pos, endp, og = [], [], []
        for ref, info, test in folds:
            kh = kh_from_inputs(info["ref_inputs"], scale=scale)
            O = info["O"]
            block = lambda a, b, kh=kh, O=O: gaussian_block(a, b, kh, O)
            kmp = KMP(block, out_dim=O, lamda=LAMDA).fit(ref)
            s_in = variant_a_input(test)
            out6 = kmp.predict_traj([s_in[:, t] for t in range(s_in.shape[1])])
            s = score_prediction(assemble_variant_a(out6, test), test)
            pos.append(s["pos_rmse_mm"]); endp.append(s["pos_endpoint_err_mm"])
            og.append(s["orient_deg_grasp"])
        kh_repr = kh_from_inputs(folds[0][1]["ref_inputs"], scale=scale)
        rmse = float(np.sqrt(np.mean(np.array(pos) ** 2)))
        results[scale] = rmse
        print(f"  {scale:>8} {kh_repr:>10.1f} {rmse:>12.1f} "
              f"{np.mean(endp):>12.1f} {np.mean(og):>12.1f}°")

    # Mean-trajectory baseline (ignores the observation): GMR mean baton,
    # phase-resampled to each test length. The floor reactivity must beat.
    base_pos = []
    phase_ref = np.linspace(0.0, 1.0, N_REF)
    for ref, info, test in folds:
        out_mean = np.stack([p["mu"] for p in ref], axis=1)        # (O, n_ref)
        T = test.shape[1]
        phase_t = np.linspace(0.0, 1.0, T)
        pred6 = np.stack([np.interp(phase_t, phase_ref, out_mean[k]) for k in range(out_mean.shape[0])])
        s = score_prediction(assemble_variant_a(pred6, test), test)
        base_pos.append(s["pos_rmse_mm"])
    base_rmse = float(np.sqrt(np.mean(np.array(base_pos) ** 2)))

    best = min(results, key=results.get)
    print(f"\n  mean-trajectory baseline (ignores hand) = {base_rmse:.1f} mm")
    print(f"  best kh_scale = {best}  (pos_rmse {results[best]:.1f} mm)  "
          f"→ reactivity gain vs baseline: {base_rmse - results[best]:+.1f} mm")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
