#!/usr/bin/env python3
"""D3 W-LOTO — the TRAINING-ORDER floor for the leave-one-trajectory-out arm.

⛑ MANDATORY BEFORE ANY LOTO NUMBER IS READ (W_LOTO_WORK_ORDER §3 gate 1).
⛔ The LOSO floors do NOT transfer.  `correspondence_gmr_reference` draws its
reference inputs from ``np.linspace`` over the CONCATENATED sample index (§97),
so permuting the training ORDER alone moves the fit -- and the size of that
movement depends on how many demonstrations are concatenated.  LOSO folds train
on ~250 takes; LOTO folds train on ~36.  **A floor measured at 250 says nothing
about a fit at 36.**

METHOD.  Run the whole LOTO evaluation ``N_SHUFFLE`` times.  Nothing changes
between runs except the ORDER of the training demonstrations handed to
``fit_reactive_kmp`` -- same takes, same folds, same hyper-parameters, same
scorer.  ⚑ Any spread that appears is therefore pure order dependence, and it is
the resolution floor: **an arm that moves a metric by less than this has not
moved it.**

⚑ Read against the SPREAD across shuffles, never a single draw (§97 -- one draw
returned the OPPOSITE verdict on D2).

SCOPE.  ⛔ Fitted arms only.  A k-NN averages its neighbours and is
order-invariant by construction, so it has no order floor and is excluded rather
than run to produce a zero.  ``hold``/``dist`` are likewise unfitted.

    experiments/run_guarded.sh python3 experiments/d3_recut_rerun.py d3_loto_floor
⛔ NEVER run it directly -- it would measure the floor on the SHIPPED cut.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import experiments.d3_loto as L                                     # noqa: E402
import experiments.d3_phase_within as W                             # noqa: E402
from experiments.dataset_d3 import load_d3                          # noqa: E402

OUT = Path("notes/d3/loto_floor.json")

N_SHUFFLE = 6
SEED = 20260905

# the frozen reported set (§128.8) plus the fields the floor is read on
METRICS = ("rmse_approach_mm", "place_mm", "along_mm", "on_face_pct",
           "arrives_and_on_face_pct", "accept_pct", "never_arrives_rate",
           "v_star_mps", "apex_lead_ms", "backoff_mm", "jerk_rms_60hz")

ARM = "P0 [sep,closing]"


def _install(seed: int | None):
    """Patch LOTO folds + the frozen set, then permute TRAINING ORDER only."""
    W.load_d3 = load_d3
    W.cell_folds = L.loto_folds
    W.K_FOLDS = L.MAX_TAKES_PER_SUBJECT
    W.terminal = L.terminal_with_apex
    W.agg = L.agg_with_pair
    # fitted arm only -- see SCOPE
    W.KMP_ARMS = [a for a in W.KMP_ARMS if a[0] == ARM]
    W.KNN_ARMS = []
    W.BASELINES = ()
    W.ALL_ARMS = [ARM]

    orig_fit = getattr(W, "_orig_fit_reactive_kmp", None) or W.fit_reactive_kmp
    W._orig_fit_reactive_kmp = orig_fit

    def fit_shuffled(tr_demos, *a, **k):
        # ⚑ THE ONLY THING THAT VARIES BETWEEN RUNS.  seed None = the loader's
        # own order, which is the reference draw (runs[0]).
        if seed is not None:
            d = list(tr_demos)
            np.random.default_rng(seed).shuffle(d)
            tr_demos = d
        return orig_fit(tr_demos, *a, **k)

    W.fit_reactive_kmp = fit_shuffled


def main() -> int:
    runs = []
    for i in range(N_SHUFFLE):
        seed = None if i == 0 else SEED + i
        _install(seed)
        tmp = Path(f"/tmp/loto_floor_run{i}.json")
        sys.argv = ["loto_floor", "--modes", "within", "--out", str(tmp)]
        print(f"\n=== shuffle {i}  (seed={seed}) ===", flush=True)
        W.main()
        runs.append(json.loads(tmp.read_text())["summary"]["within"][ARM])

    doc = {
        "test": "D3 W-LOTO — training-order floor for leave-one-trajectory-out",
        "status": "MEASUREMENT — a floor, not a result",
        "frozen": dict(
            n_shuffles=N_SHUFFLE, seed=SEED, arm=ARM,
            varies="the ORDER of training demonstrations ONLY",
            read="against the SPREAD across shuffles, never a single draw (§97)",
            scope=("training order ONLY — not the contact reference, not the "
                   "frozen cut, not the admission pool"),
            why_not_loso_floors=("LOSO folds train on ~250 takes, LOTO on ~36; "
                                 "the reference grid is built over the "
                                 "CONCATENATED index, so the floor scales with "
                                 "training size (§97, §128.9)"),
            excluded=("k-NN / hold / dist are unfitted or order-invariant and "
                      "have no order floor by construction"),
        ),
        "floor": {}, "runs": runs,
    }
    for m in METRICS:
        v = np.array([r.get(m) for r in runs
                      if r.get(m) is not None], float)
        if v.size < 2:
            continue
        doc["floor"][m] = dict(
            loader_order=round(float(runs[0].get(m) or np.nan), 4),
            spread=round(float(v.max() - v.min()), 4),
            sd=round(float(v.std(ddof=1)), 4))

    OUT.write_text(json.dumps(doc, indent=1))
    print(f"\nLOTO TRAINING-ORDER FLOOR  ({N_SHUFFLE} runs, arm {ARM})")
    print(f"{'metric':<28}{'loader':>10}{'spread':>10}{'sd':>10}")
    for m, d in doc["floor"].items():
        print(f"{m:<28}{d['loader_order']:>10}{d['spread']:>10}{d['sd']:>10}")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
