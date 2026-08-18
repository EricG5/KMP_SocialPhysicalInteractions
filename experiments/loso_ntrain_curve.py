"""LOSO error vs NUMBER OF TRAINING PEOPLE (n=3 first point, 2026-07-09).

For each held-out subject: train raw KMP-A on (a) each single other subject,
(b) the pooled pair, (c) the pooled pair SUBSAMPLED to the smaller single-
subject demo count (3 seeds, averaged) — (c) vs (a) isolates person
DIVERSITY from demo VOLUME. Position channel only (raw A; the verdict
channel). Extends naturally to n=5 subjects.

Run: python3 -m experiments.loso_ntrain_curve
"""
from __future__ import annotations

import json
import numpy as np

from eval.loo import run_cross_session
from eval.score import score_prediction_fullrot
from experiments.dataset_fistbump import load_fistbump, split_by_subject
from experiments.loso_fistbump_3subj import make_cached_kmp_fn

OUT = "/home/eric/Devel/kmp/notes/fistbump_loso/ntrain_curve.json"
SEEDS = (0, 1, 2)


def main():
    demos, meta = load_fistbump()
    by = split_by_subject(demos, meta)
    subjects = sorted(by)
    fnA = make_cached_kmp_fn("A")
    res = {}
    for test in subjects:
        others = [s for s in subjects if s != test]
        row = {}
        for tr in others:
            agg = run_cross_session(by[tr], by[test], fnA,
                                    score_fn=score_prediction_fullrot,
                                    verbose=False)
            row[f"1p:{tr}"] = (agg["pos_rmse_mm"],
                               agg["pos_endpoint_err_mm_mean"])
        pair = [d for s in others for d in by[s]]
        agg = run_cross_session(pair, by[test], fnA,
                                score_fn=score_prediction_fullrot,
                                verbose=False)
        row["2p:full"] = (agg["pos_rmse_mm"], agg["pos_endpoint_err_mm_mean"])
        n_small = min(len(by[s]) for s in others)
        subs = []
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            idx = rng.choice(len(pair), size=n_small, replace=False)
            sub = [pair[i] for i in idx]
            agg = run_cross_session(sub, by[test], fnA,
                                    score_fn=score_prediction_fullrot,
                                    verbose=False)
            subs.append((agg["pos_rmse_mm"], agg["pos_endpoint_err_mm_mean"]))
        row[f"2p:matched(n={n_small})"] = tuple(
            float(np.mean([s[k] for s in subs])) for k in (0, 1))
        res[f"test={test}"] = {k: [round(v[0], 1), round(v[1], 1)]
                               for k, v in row.items()}
        print(f"test={test}:")
        for k, v in row.items():
            print(f"  train {k:>18s}: pos_rmse {v[0]:6.1f} mm  "
                  f"pos@contact {v[1]:6.1f} mm")
    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)
    print(f"-> {OUT}")


if __name__ == "__main__":
    main()
