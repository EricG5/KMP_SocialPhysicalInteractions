"""Stage 3 — Variant A (baseline) on BH1.

Bare reactive KMP: input = receiver-hand POSITION in ``interaction_origin``,
output = baton pose **absolute** (Invariant 3A). This first run leverages BH1
only — held-out-demo LOO — to establish that the reactive framing reproduces
eBIP-class position accuracy (≈ 21.9 mm) before BH2 (the unseen user) is touched.

Position is verdict-grade; orientation is reported as a DIAGNOSTIC only
(Invariant 1 — orientation is unidentifiable on BH1/BH2).

Run: ``python3 -m experiments.variant_a_baseline`` (optionally ``--quick N`` to
run only the first N folds while iterating).
"""

from __future__ import annotations

import sys
import time

import numpy as np

from kmp_core.reactive import fit_reactive_kmp, predict_demo
from frames.handrel import variant_a_input, variant_a_target, assemble_variant_a
from eval.loo import run_loo
from experiments.dataset import load_session

# model hyperparameters (data-derived kh; lambda from the demo)
N_STATES = 8
N_REF = 100
KH_SCALE = 1.0
LAMDA = 1.0

EBIP_BH1_LOO_MM = 21.9  # comparability anchor (NOT a threshold)


def make_predict_fn():
    def predict_fn(train, test, idx):
        kmp, info = fit_reactive_kmp(
            train, variant_a_input, variant_a_target,
            n_states=N_STATES, n_ref=N_REF, kh_scale=KH_SCALE, lamda=LAMDA,
        )
        out6 = predict_demo(kmp, test, variant_a_input)   # (6, T) absolute baton
        return assemble_variant_a(out6, test)
    return predict_fn


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    quick = None
    if "--quick" in argv:
        quick = int(argv[argv.index("--quick") + 1])

    print("Loading BH1 ...")
    demos = load_session("BH1_2026_06_12")
    if quick:
        demos = demos[:quick]
    print(f"BH1: {len(demos)} demos  (T median {int(np.median([d.shape[1] for d in demos]))})")

    predict_fn = make_predict_fn()

    t0 = time.time()
    agg = run_loo(demos, predict_fn, verbose=True)
    dt = time.time() - t0

    print("\n=== Variant A — BH1 held-out LOO ===")
    print(f"  position (verdict-grade):")
    print(f"    pos_rmse_mm (RMS over demos)  = {agg['pos_rmse_mm']:.1f} mm   "
          f"[eBIP BH1 LOO ≈ {EBIP_BH1_LOO_MM} mm]")
    print(f"    pos_rmse_mm (mean over demos) = {agg['pos_rmse_mm_mean']:.1f} mm")
    print(f"    endpoint pos err (mean)       = {agg['pos_endpoint_err_mm_mean']:.1f} mm")
    print(f"  orientation (DIAGNOSTIC ONLY — Invariant 1):")
    print(f"    body-z axis err @grasp (mean) = {agg['orient_deg_grasp_mean']:.1f}° "
          f"(± {agg['orient_deg_grasp_std']:.1f}°)")
    print(f"    body-z axis err (traj mean)   = {agg['orient_deg_mean']:.1f}°")
    print(f"  ({len(demos)} folds in {dt:.1f}s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
