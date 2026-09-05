#!/usr/bin/env python3
"""D3 §119.2 — CONTROL-CYCLE COST of the k-NN at each k, against the KMP.

PRE-REGISTERED (2026-08-31), before running.  ⛔ SCOPE: D3 ONLY (§117).

THE QUESTION (Eric, 2026-08-31)
================================
§118.1's frontier prices `k` in **accuracy, phase and smoothness** and says
nothing about whether a given `k` is **runnable**.  The node commands at
**240 Hz — a 4.167 ms budget per cycle**, shared with everything else in the
loop.  ⚑ **A `k` that cannot be evaluated inside the cycle is not on the
frontier at all**, however it scores, and the frontier as published invites
exactly that mistake.

⚑ **THE TWO FAMILIES SCALE DIFFERENTLY, AND THAT IS THE POINT.**

* the **KMP** carries a fixed reference set (``n_ref``, frozen at 120 by §58),
  so its per-query cost and its artifact size are **independent of the training
  corpus**;
* the **k-NN** must hold the **entire training set resident** (~5.9e4 frames)
  and its query cost **grows with k**.

So the comparison is not only "how fast" but "what has to be shipped".

WHAT IS MEASURED
================
Per-query wall-clock latency, on the real fold structures (the fitted KMP and
the fold's own KD-tree over ~5.9e4 training frames), one query at a time —
⚑ **single-query, never batched**: a control loop gets one fist sample per
cycle, and a batched throughput number would flatter every arm by amortising
the tree descent.  Median and **p99** are both reported, because a control
deadline is missed by the tail, not by the median.

⛔ WHAT THIS IS AND IS NOT
===========================
⚑ **It is an ESTIMATE ON THIS WORKSTATION, not a measurement on the robot's
controller.**  The absolute numbers carry the machine; the **ratios and the
scaling in `k`** are the transferable part.  ⛔ Do not quote a millisecond
figure as a property of the method.  Additionally: BLAS is pinned to one thread
(the node's own configuration), the implementation is `scipy.cKDTree` and a
different one would move the constant, and nothing here measures the rest of
the control loop, which shares the same budget.

⛔ It is also **not** a claim that the KMP is preferable.  §118 already found
the estimator's accuracy and smoothness cases do not separate; cost is a
**third axis**, reported so the trade is visible, not to settle it.

Run::

    experiments/run_guarded.sh experiments.d3_control_cost
"""
from __future__ import annotations

import json
import platform
import sys
import time
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.d1_kmp import _tgt                                  # noqa: E402
from experiments.d2_kmp import KMP_KW, demo16                        # noqa: E402
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_knn_k_sweep import K_GRID                        # noqa: E402
from experiments.d3_phase_input import in_p0                         # noqa: E402
from experiments.d3_ref_construction import (                        # noqa: E402
    input_sorted_gmr_reference,
)
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold   # noqa: E402
from kmp_core.reactive import fit_reactive_kmp                       # noqa: E402

OUT = Path("notes/d3/control_cost.json")
CYCLE_HZ = 240.0
BUDGET_MS = 1000.0 / CYCLE_HZ          # 4.167 ms
N_QUERY = 2000                         # queries timed per arm per fold
N_FOLDS = 3                            # folds timed; cost is not fold-specific


def timed(fn, xs):
    """Per-query latencies in ms, one query at a time (never batched)."""
    out = np.empty(len(xs))
    for i, x in enumerate(xs):
        t0 = time.perf_counter()
        fn(x)
        out[i] = (time.perf_counter() - t0) * 1e3
    return out


def main() -> int:
    subs = subjects()
    demos_tr, meta, subj = [], [], []
    for s in subs:
        segs, m_ = load_d3(s)
        for sg, m in zip(segs, m_):
            f = featurize_take(sg, m)
            demos_tr.append(demo16(f)[:, subsample_hold(f)[0]])
            meta.append(m); subj.append(s)
    subj = np.array(subj)
    TR = set(sets(meta)["train"])
    base_kw = dict(KMP_KW)
    KMP_KW.clear()
    KMP_KW.update({**base_kw, "ref_builder": input_sorted_gmr_reference})

    rng = np.random.default_rng(20260831)
    per_fold = {}
    for s in subs[:N_FOLDS]:
        tr = [i for i in np.where(subj != s)[0] if i in TR]
        tr_demos = [demos_tr[i] for i in tr]
        kmp, _ = fit_reactive_kmp(tr_demos, in_p0, _tgt, with_var=True, **KMP_KW)
        X = np.hstack([in_p0(d) for d in tr_demos]).T
        Y = np.hstack([_tgt(d) for d in tr_demos]).T
        tree = cKDTree(X)
        q = X[rng.choice(len(X), size=N_QUERY, replace=False)]

        rows = {}
        rows["kmp (mean)"] = timed(lambda x: kmp.predict_mean(x), q)
        rows["kmp (mean+var)"] = timed(lambda x: kmp.predict_mean_var(x), q)
        for k in [k for k in K_GRID if k < len(X)]:
            rows[f"knn k={k}"] = timed(
                lambda x, _k=k: Y[tree.query(x[None], k=_k)[1][0]].mean(axis=0), q)
        per_fold[s] = {a: dict(median_ms=float(np.median(v)),
                               p99_ms=float(np.percentile(v, 99)),
                               max_ms=float(v.max())) for a, v in rows.items()}
        per_fold[s]["_n_train_frames"] = int(len(X))
        print(f"  {s[3:5]}: {len(X)} frames, {len(rows)} arms timed", flush=True)

    arms = [a for a in per_fold[subs[0]] if not a.startswith("_")]
    summary = {}
    for a in arms:
        med = float(np.mean([per_fold[s][a]["median_ms"] for s in per_fold]))
        p99 = float(np.mean([per_fold[s][a]["p99_ms"] for s in per_fold]))
        summary[a] = dict(
            median_ms=round(med, 4), p99_ms=round(p99, 4),
            pct_of_cycle_median=round(100 * med / BUDGET_MS, 2),
            pct_of_cycle_p99=round(100 * p99 / BUDGET_MS, 2),
            fits_at_240hz_p99=bool(p99 < BUDGET_MS))

    nfr = int(np.mean([per_fold[s]["_n_train_frames"] for s in per_fold]))
    out = dict(
        test="D3 §119.2 — control-cycle cost of the k-NN at each k vs the KMP",
        status="EXPLORATORY, PRE-REGISTERED. A THIRD AXIS on §118.1's frontier; "
               "adopts nothing.",
        frozen=dict(
            scope="D3 ONLY (§117)",
            cycle_hz=CYCLE_HZ, budget_ms=BUDGET_MS,
            single_query="⚑ one query at a time, NEVER batched — a control loop "
                         "gets one fist sample per cycle and a batched "
                         "throughput number would flatter every arm",
            tail="median AND p99 both reported — a control deadline is missed "
                 "by the tail, not by the median",
            n_query=N_QUERY, n_folds=N_FOLDS,
            scaling="⚑ the KMP's cost is set by n_ref (frozen at 120, §58) and "
                    "is INDEPENDENT of the training corpus; the k-NN must hold "
                    "the whole training set resident and its cost grows with k",
            estimate_not_measurement="⛔ this is an ESTIMATE ON THIS "
                                     "WORKSTATION, not a measurement on the "
                                     "robot's controller. The RATIOS and the "
                                     "SCALING IN k transfer; the milliseconds "
                                     "do not. BLAS pinned to 1 thread; "
                                     "scipy.cKDTree; nothing here measures the "
                                     "rest of the loop, which shares the budget.",
            not_a_preference="⛔ not a claim that the KMP is preferable — §118 "
                             "found its accuracy and smoothness cases do not "
                             "separate. Cost is a THIRD axis, reported so the "
                             "trade is visible."),
        machine=dict(platform=platform.platform(),
                     processor=platform.processor() or "unknown",
                     python=platform.python_version()),
        n_train_frames=nfr,
        resident_set=dict(
            knn_training_floats=nfr * 7,
            knn_training_MB=round(nfr * 7 * 8 / 1e6, 2),
            kmp_n_ref=120,
            note="the k-NN must ship and hold the full training set; the KMP "
                 "ships a fixed 120-point reference set (§58)"),
        summary=summary, per_fold=per_fold)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, default=float))

    print(f"\ncontrol budget at {CYCLE_HZ:.0f} Hz: {BUDGET_MS:.3f} ms/cycle")
    print(f"k-NN resident training set: {out['resident_set']['knn_training_MB']} MB "
          f"({nfr} frames); KMP reference set: 120 points\n")
    print(f"{'arm':18} {'median ms':>10} {'p99 ms':>9} {'% cycle (p99)':>14} "
          f"{'fits @240Hz':>12}")
    for a in arms:
        r = summary[a]
        print(f"{a:18} {r['median_ms']:10.4f} {r['p99_ms']:9.4f} "
              f"{r['pct_of_cycle_p99']:13.2f}% {str(r['fits_at_240hz_p99']):>12}")
    print("\n⛔ ESTIMATE on this workstation — ratios and scaling transfer, "
          "milliseconds do not.")
    KMP_KW.clear(); KMP_KW.update(base_kw)
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
