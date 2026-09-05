#!/usr/bin/env python3
"""D3 W-LOTO — the VOLUME-MATCHED CONTROL floor at LOTO training volume.

⛑ WHY THIS AND NOT THE ORDER FLOOR (§130.4).  ``d3_loto_floor.py`` returned
spread **0.0000 on every metric**, and that was CORRECT: ``d3_phase_within`` uses
``input_sorted_gmr_reference``, the ORDER-INVARIANT builder, so permuting the
training order cannot move anything.  ⛔ **A zero ORDER floor does not mean a zero
RESOLUTION floor** -- it means training order is not the nuisance variable here.
The nuisance that remains is **which takes** the model was trained on.

DESIGN -- §97 / §105.2, the established volume-matched construction.  Within each
subject, partition that subject's takes into **K = 10 RANDOM folds**, so each fit
trains on ~36 takes: **LOTO's exact training volume, a different composition**.
Repeat over ``N_DRAW`` seeds and read the **PEAK-TO-PEAK spread** across draws.
⛔ **A single draw is a null with an unknown variance** -- on D2 one draw returned
the OPPOSITE verdict (§97).

⚑ WHAT IT IS A FLOOR ON: how far a metric moves when the training set is a
different sample **of the same size**.  An arm that moves a metric by less than
this has not moved it.

⛔ NOT NEEDED FOR LOSO VOLUME.  ``d3_knn_k_sweep`` already computes exactly this
control at LOSO volume **under the same order-invariant builder**
(``controls/spread``: arr^face 17.5, place 4.34, jerk60 47.8, v* 0.0551).  §130.4's
finding is that those four scripts should READ that spread instead of importing
``d3_order_floor_v2``'s floors, which were measured on a DIFFERENT builder.  That
is a reading fix, not a new measurement.

    experiments/run_guarded.sh python3 experiments/d3_recut_rerun.py d3_loto_control
⛔ NEVER directly -- it would measure the floor on the SHIPPED cut (§130.2).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import experiments.d3_loto as L                                     # noqa: E402
import experiments.d3_phase_within as W                             # noqa: E402
from experiments.d3_ref_construction import (                       # noqa: E402
    input_sorted_gmr_reference,
)
from experiments.dataset_d3 import load_d3                          # noqa: E402

OUT = Path("notes/d3/loto_control.json")

N_DRAW = 8                      # §97: multiple draws, read against their SPREAD
K_RANDOM = 10                   # 40 takes / 10 folds -> ~36 train = LOTO volume
SEED = 20260905

METRICS = ("rmse_approach_mm", "place_mm", "along_mm", "on_face_pct",
           "arrives_and_on_face_pct", "accept_pct", "never_arrives_rate",
           "v_star_mps", "apex_lead_ms", "backoff_mm", "jerk_rms_60hz")

ARM = "P0 [sep,closing]"


def random_folds(seed: int):
    def f(idxs, cells, k=None):
        # ⚑ RNG-seeded on purpose (unlike the deterministic LOTO folds): the
        # draw-to-draw variation IS the measurement.
        rng = np.random.default_rng(seed)
        return rng.permutation(len(idxs)) % K_RANDOM
    return f


def _install(seed: int):
    W.load_d3 = load_d3
    W.cell_folds = random_folds(seed)
    W.K_FOLDS = K_RANDOM
    W.terminal = L.terminal_with_apex
    W.agg = L.agg_with_pair
    W.KMP_ARMS = [a for a in W.KMP_ARMS if a[0] == ARM]
    W.KNN_ARMS = []
    W.BASELINES = ()
    W.ALL_ARMS = [ARM]


def main() -> int:
    # ⛑ ASSERT THE BUILDER, the way d3_order_floor_v2 asserts its own.  §130.4
    # exists because a floor was measured on one builder and applied to another;
    # this makes that specific mistake impossible here rather than unlikely.
    assert W.input_sorted_gmr_reference is input_sorted_gmr_reference, (
        "d3_phase_within must use the ORDER-INVARIANT builder -- this floor is "
        "meaningless if the builder changed (§130.4)")

    runs, n_train_seen = [], []
    for i in range(N_DRAW):
        _install(SEED + i)
        tmp = Path(f"/tmp/loto_control_{i}.json")
        sys.argv = ["loto_control", "--modes", "within", "--out", str(tmp)]
        print(f"\n=== control draw {i} (seed={SEED + i}) ===", flush=True)
        W.main()
        doc = json.loads(tmp.read_text())
        runs.append(doc["summary"]["within"][ARM])

    doc = {
        "test": "D3 W-LOTO — volume-matched CONTROL floor at LOTO training volume",
        "status": "MEASUREMENT — a floor, not a result",
        "frozen": dict(
            n_draws=N_DRAW, k_random_folds=K_RANDOM, seed=SEED, arm=ARM,
            builder="input_sorted_gmr_reference (ASSERTED in code)",
            varies="WHICH takes are in the training set, at fixed volume (~36)",
            read="the PEAK-TO-PEAK spread across draws, never a single draw (§97)",
            why_not_the_order_floor=(
                "the order floor is 0.0000 by construction under the "
                "order-invariant builder (§130.4) — order is not the nuisance "
                "variable; training-set composition is"),
            loso_volume_control=(
                "already exists and is correct: d3_knn_k_sweep controls/spread, "
                "same builder, LOSO volume — §130.4 is a READING fix there"),
        ),
        "floor": {}, "runs": runs,
    }
    for m in METRICS:
        v = np.array([r.get(m) for r in runs if r.get(m) is not None], float)
        if v.size < 2:
            continue
        doc["floor"][m] = dict(
            mean=round(float(v.mean()), 4),
            spread=round(float(v.max() - v.min()), 4),
            sd=round(float(v.std(ddof=1)), 4))

    OUT.write_text(json.dumps(doc, indent=1))
    print(f"\nLOTO VOLUME-MATCHED CONTROL FLOOR  ({N_DRAW} draws, arm {ARM})")
    print(f"{'metric':<28}{'mean':>10}{'spread':>10}{'sd':>10}")
    for m, d in doc["floor"].items():
        print(f"{m:<28}{d['mean']:>10}{d['spread']:>10}{d['sd']:>10}")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
