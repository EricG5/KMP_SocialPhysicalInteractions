#!/usr/bin/env python3
"""W-LOWDATA — the READER.  Turns the Arm C artifacts into the pre-registered
verdicts, with every floor and null applied BEFORE anything is read.

⛔ This script decides nothing that was not frozen in
``W_LOWDATA_WORK_ORDER.md`` §9.6 before the run.  Predictions C1-C4 are
evaluated exactly as written; the spread-vs-gap correlation is computed ONCE on
the COMPLETE grid, because reading it cell by cell is how a 2-of-3 pattern gets
adopted before its 4th cell kills it (it did: holds at m=3 and m=8, fails at
m=5 and m=12).

⚑ Every gap is PAIRED — KMP minus k-NN computed within each fit, same training
set, same test takes — and its null is the spread OF THE GAP, not of either arm
(§120.3, where reading the per-arm spread nearly produced a wrong verdict).
⚑ The k-NN is BEST-OF-GRID per fit: an ORACLE k in the baseline's favour
(§69's direction), so every gap below is a LOWER bound on the k-NN's advantage.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments import d3_lowdata_cell as LD                       # noqa: E402

THIN = Path("notes/d3/lowdata_thin.json")
CROSS = Path("notes/d3/lowdata_cross.json")
OUT = Path("notes/d3/lowdata_read.json")
KMP = LD.P0
RULES = ("bounds", "stratified", "random", "clustered")
FLOOR_AF, FLOOR_PL = LD.FLOOR_ARRFACE_PTS, LD.FLOOR_PLACE_MM


def knn_arms(a):
    return [x for x in a if x.startswith("knn k=") and "N_train" not in x]


def best(a, metric, lower):
    ks = knn_arms(a)
    f = min if lower else max
    b = f(ks, key=lambda x: a[x][metric])
    return b, a[b][metric]


def cell_read(cell):
    """One cell -> the paired read.  ``fits`` is [[fold, {arm: agg}], ...]."""
    fits = cell["raw"]["fits"]
    folds = sorted({f for f, _ in fits})
    rec = dict(m=cell.get("m", cell.get("m_per_body")), rule=cell["rule"],
               n_fits=len(fits),
               n_train_frames=cell["n_train_frames_median"],
               design_spread=cell["design_spread"])
    for metric, lower, floor in (("arrives_and_on_face_pct", False, FLOOR_AF),
                                 ("place_mm", True, FLOOR_PL)):
        gaps, kmps, knns, wink = [], [], [], []
        for _, a in fits:
            b, v = best(a, metric, lower)
            g = a[KMP][metric] - v
            # for place_mm lower is better, so flip the sign so that
            # POSITIVE ALWAYS MEANS "the KMP is ahead" on every metric.
            gaps.append(-g if lower else g)
            kmps.append(a[KMP][metric]); knns.append(v); wink.append(b)
        wf = [np.ptp([gaps[j] for j, (f, _) in enumerate(fits) if f == fo])
              for fo in folds if sum(f == fo for f, _ in fits) > 1]
        key = "af" if metric.startswith("arr") else "pl"
        rec[key] = dict(
            kmp=round(float(np.mean(kmps)), 2),
            knn=round(float(np.mean(knns)), 2),
            gap=round(float(np.mean(gaps)), 2),
            paired_within_fold_spread=(round(float(np.mean(wf)), 2)
                                       if wf else None),
            folds_kmp_ahead=f"{sum(g > 0 for g in gaps)}/{len(gaps)}",
            frac_kmp_ahead=round(sum(g > 0 for g in gaps) / len(gaps), 3),
            beyond_floor=bool(abs(np.mean(gaps)) > floor),
            floor=floor,
            winning_k=sorted({w for w in wink}))
    rec["demo_af"] = round(float(np.mean(
        [a["demonstration"]["arrives_and_on_face_pct"] for _, a in fits])), 2)
    return rec


def main() -> int:
    out = dict(
        test="W-LOWDATA — pre-registered verdicts for Arm C",
        reading_rules=dict(
            paired="every gap is KMP − k-NN WITHIN a fit; its null is the "
                   "spread OF THE GAP, never of either arm (§120.3)",
            oracle="the k-NN is BEST-OF-GRID per fit — an oracle k in the "
                   "baseline's favour (§69), so every gap is a LOWER bound on "
                   "the k-NN's advantage",
            sign="POSITIVE always means the KMP is ahead, on every metric",
            floors=dict(arr_face_pts=FLOOR_AF, place_mm=FLOOR_PL),
            levels="⛔ Arm C1 LEVELS are not comparable to §120's — its test "
                   "set is drawn from train-admissible takes only and is "
                   "easier (demo 95.6 vs 86.9). GAPS are comparable."),
        cells={}, verdicts={})

    src = json.loads(THIN.read_text()) if THIN.exists() else {"cells": {}}
    grid = {k: v for k, v in src["cells"].items() if "raw" in v}
    for k, v in sorted(grid.items(), key=lambda x: (x[1]["m"], x[1]["rule"])):
        out["cells"][k] = cell_read(v)

    ms = sorted({c["m"] for c in out["cells"].values()})

    # ---------------------------------------------------------------- C1 ----
    fired = [k for k, c in out["cells"].items()
             if c["m"] <= 12 and c["af"]["gap"] > 0
             and c["af"]["gap"] > (c["af"]["paired_within_fold_spread"] or 0)]
    out["verdicts"]["C1"] = dict(
        prediction="the paired KMP−kNN gap on arr∧face turns POSITIVE at some "
                   "m <= 12, beyond its paired within-fold spread",
        cells_firing=fired,
        gaps_by_m={str(m): {c["rule"]: c["af"]["gap"]
                            for c in out["cells"].values() if c["m"] == m}
                   for m in ms},
        max_gap=max((c["af"]["gap"] for c in out["cells"].values()),
                    default=None),
        max_frac_kmp_ahead=max((c["af"]["frac_kmp_ahead"]
                                for c in out["cells"].values()), default=None),
        FIRES=bool(fired))

    # ---------------------------------------------------------------- C2 ----
    # ⚑ Read on ABSOLUTE performance, per estimator — the rule question is
    # "which demos to record", and it is answered the same way for whoever
    # consumes them.
    c2 = {}
    for m in ms:
        row = {c["rule"]: c for c in out["cells"].values() if c["m"] == m}
        if len(row) < len(RULES):
            continue
        c2[str(m)] = dict(
            kmp={r: row[r]["af"]["kmp"] for r in RULES},
            knn={r: row[r]["af"]["knn"] for r in RULES},
            bounds_minus_random_kmp=round(
                row["bounds"]["af"]["kmp"] - row["random"]["af"]["kmp"], 2),
            bounds_minus_random_knn=round(
                row["bounds"]["af"]["knn"] - row["random"]["af"]["knn"], 2),
            bounds_best_kmp=bool(row["bounds"]["af"]["kmp"] ==
                                 max(row[r]["af"]["kmp"] for r in RULES)),
            bounds_best_knn=bool(row["bounds"]["af"]["knn"] ==
                                 max(row[r]["af"]["knn"] for r in RULES)))
    nb = sum(v["bounds_best_kmp"] for v in c2.values())
    nk = sum(v["bounds_best_knn"] for v in c2.values())
    out["verdicts"]["C2"] = dict(
        prediction="bounds >= stratified > random > clustered at every m, "
                   "widening as m falls",
        per_m=c2,
        bounds_is_best_kmp=f"{nb}/{len(c2)}", bounds_is_best_knn=f"{nk}/{len(c2)}",
        mean_bounds_minus_random=dict(
            kmp=round(float(np.mean([v["bounds_minus_random_kmp"]
                                     for v in c2.values()])), 2),
            knn=round(float(np.mean([v["bounds_minus_random_knn"]
                                     for v in c2.values()])), 2)),
        beyond_floor=bool(len(c2) and abs(np.mean(
            [v["bounds_minus_random_kmp"] for v in c2.values()])) > FLOOR_AF))

    # ---------------------------------------------------------------- C3 ----
    out["verdicts"]["C3"] = dict(
        prediction="any KMP advantage is LARGER on place_mm than arr∧face",
        mean_gap_af=round(float(np.mean(
            [c["af"]["gap"] for c in out["cells"].values()])), 2),
        mean_gap_place=round(float(np.mean(
            [c["pl"]["gap"] for c in out["cells"].values()])), 2),
        place_gaps_beyond_floor=[k for k, c in out["cells"].items()
                                 if c["pl"]["beyond_floor"]])

    # ---------------------------------------------------------------- C4 ----
    nref = {k: v for k, v in src["cells"].items() if k.startswith("nref_")}
    if nref:
        out["verdicts"]["C4"] = dict(
            prediction="the n_ref spread at m in {3,5} is SMALLER than the "
                       "KMP−kNN gap; otherwise the headline is an n_ref finding",
            per_m={k: v for k, v in nref.items()},
            worst_spread=max(v["spread"] for v in nref.values()),
            gap_at_those_m=round(float(np.mean(
                [c["af"]["gap"] for c in out["cells"].values()
                 if c["m"] in (3, 5)])), 2))
        w = out["verdicts"]["C4"]["worst_spread"]
        g = abs(out["verdicts"]["C4"]["gap_at_those_m"])
        out["verdicts"]["C4"]["headline_is_an_nref_finding"] = bool(w >= g)

    # ------------------------------- the retracted hypothesis, tested ONCE --
    # ⚑ "the k-NN's advantage scales with training-set COVERAGE". Held at m=3,
    # failed at m=5, held at m=8, failed at m=12 -- adopted and retracted once
    # already. Computed here on the COMPLETE grid, with a per-m partial as well
    # as the pooled one, because pooling across m confounds coverage with volume.
    sp = [c["design_spread"] for c in out["cells"].values()]
    gp = [c["af"]["gap"] for c in out["cells"].values()]
    if len(sp) > 2:
        r_pool = float(np.corrcoef(sp, gp)[0, 1])
        per_m_r = {}
        for m in ms:
            s_ = [c["design_spread"] for c in out["cells"].values() if c["m"] == m]
            g_ = [c["af"]["gap"] for c in out["cells"].values() if c["m"] == m]
            if len(s_) > 2:
                per_m_r[str(m)] = round(float(np.corrcoef(s_, g_)[0, 1]), 3)
        out["verdicts"]["coverage_hypothesis"] = dict(
            claim="the k-NN's advantage scales with training-set design spread",
            status="ADOPTED AND RETRACTED MID-RUN — held at m=3 and m=8, failed "
                   "at m=5 and m=12. Tested here ONCE, on the complete grid.",
            pooled_r=round(r_pool, 3),
            per_m_r=per_m_r,
            note="⛔ the POOLED r confounds coverage with VOLUME (spread falls "
                 "as m rises, mechanically — a larger sample of the same pool "
                 "has a lower mean pairwise distance). The per-m rows are the "
                 "admissible read; each has only 4 points.")

    # ------------------------------------- is the optimal k/pool invariant? --
    # ⛔ A SET-UNION of winning k is uninformative -- with 32 fits per cell
    # nearly every k on the grid wins somewhere.  Report the MEDIAN winning k
    # and, the quantity the §1 mechanism is actually about, the median k/POOL.
    kk = {}
    for m in ms:
        ws, fr = [], []
        for k, v in grid.items():
            if v["m"] != m:
                continue
            for _, a in v["raw"]["fits"]:
                b, _v = best(a, "arrives_and_on_face_pct", False)
                kv = int(b.split("=")[1].split()[0])
                ws.append(kv); fr.append(kv / v["n_train_frames_median"])
        kk[str(m)] = dict(median_k=int(np.median(ws)),
                          median_k_over_pool=round(float(np.median(fr)), 5),
                          iqr_k=[int(np.percentile(ws, 25)),
                                 int(np.percentile(ws, 75))],
                          n=len(ws))
    out["verdicts"]["optimal_k"] = dict(
        question="does the best-of-grid k, as a FRACTION of the pool, stay "
                 "constant across training volume? (Arm A saw it MOVE: 0.0009 "
                 "at 7 bodies vs 0.0017 at 1 body)",
        by_m=kk)

    OUT.write_text(json.dumps(out, indent=1, default=float))

    # --------------------------------------------------------------- print --
    print(f"{'cell':20s} {'frames':>7s} {'sprd':>5s} {'KMP':>6s} {'kNN*':>6s} "
          f"{'gap':>6s} {'pairSD':>7s} {'ahead':>7s} {'plGap':>6s}")
    for k, c in sorted(out["cells"].items(), key=lambda x: (x[1]["m"], x[1]["rule"])):
        print(f"{k:20s} {c['n_train_frames']:7d} {c['design_spread']:5.2f} "
              f"{c['af']['kmp']:6.1f} {c['af']['knn']:6.1f} {c['af']['gap']:+6.1f} "
              f"{str(c['af']['paired_within_fold_spread']):>7s} "
              f"{c['af']['folds_kmp_ahead']:>7s} {c['pl']['gap']:+6.2f}")
    print()
    for name, v in out["verdicts"].items():
        print(f"--- {name} ---")
        print(json.dumps(v, indent=1, default=float)[:900])
        print()
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
