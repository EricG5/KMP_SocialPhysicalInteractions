#!/usr/bin/env python3
"""Read W-KNN-GAP (§123) — gates, best-of-grid table, and the five predictions.

⛔ Read-only over ``notes/d3/knn_gap.json`` and the frozen §117.3 artifact.
Nothing is fitted here, so this can be re-run without spending the corpus.

TWO READINGS OF `k`, BOTH REPORTED
-----------------------------------
§122.1's table selects **one k per arm** on the pooled result.  §121.7's rule is
**best-of-grid per FOLD**.  They are different oracles and they can disagree, so
both are printed.  ⚑ The per-fold one is the MORE generous oracle and it favours
the BASELINE (§69 direction), so a KMP-favourable conclusion read off it is
conservative; the pooled one is what makes this table comparable to §122.1.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.d3_phase_within import agg                          # noqa: E402

SRC = Path("notes/d3/knn_gap.json")
REF = Path("notes/d3/phase_within_loso.json")
OUT = Path("notes/d3/knn_gap_read.json")
FLOOR_AF, FLOOR_PL = 3.59, 3.45
FLOOR_AF_FOLD, FLOOR_V = 19.05, 0.0517


def pooled(rows_by_fold, key):
    r = [x for s in rows_by_fold for x in rows_by_fold[s].get(key, [])]
    return agg(r) if r else None


def main() -> int:
    d = json.load(open(SRC))
    rows = d["rows"]
    folds = sorted(rows)
    arms = d["frozen"]["arms"]
    ks = d["frozen"]["k_grid"]

    # ---------------- G1 / G2: exact identity with §117.3 at k=100 -------
    ref = json.load(open(REF))["modes"]["loso"]
    want = {"Kp0 [sep,closing] gated": "knn k=100 [p0,gated]",
            "Kg x0.5": "knn k=100 [gap x0.5]",
            "Kg x1": "knn k=100 [gap x1]"}
    g12, worst = [], 0.0
    for mine, theirs in want.items():
        if theirs not in ref:
            g12.append(dict(arm=mine, error=f"{theirs} absent")); continue
        # ⚑ KEY ON (subject, segment_idx). `segment_idx` is unique WITHIN a
        # subject, NOT across the corpus: 320 D3 takes carry only 44 distinct
        # values. Keying on it alone silently collapsed the join 7:1 and the
        # gate passed at 0.000e+00 on 44 takes — a vacuous pass. Same class as
        # D2-3's `take_idx` fan-out, in a new place.
        mine_rows = {(s, int(x["segment_idx"])): x
                     for s in folds for x in rows[s].get(f"{mine}|k=100", [])}
        their_rows = {(x["subject"], int(x["segment_idx"])): x
                      for x in ref[theirs]}
        common = sorted(set(mine_rows) & set(their_rows))
        deltas = []
        for f in ("rmse_approach_mm", "place_mm", "along_mm", "frac_err"):
            for sg in common:
                a, b = mine_rows[sg].get(f), their_rows[sg].get(f)
                if a is not None and b is not None and np.isfinite(a) \
                        and np.isfinite(b):
                    deltas.append(abs(float(a) - float(b)))
        disc = sum(1 for sg in common
                   if bool(mine_rows[sg]["on_face"]) != bool(their_rows[sg]["on_face"])
                   or bool(mine_rows[sg]["never_arrives"])
                   != bool(their_rows[sg]["never_arrives"]))
        w = max(deltas) if deltas else float("nan")
        # coverage is part of the gate: a pass on a collapsed join is vacuous
        cov_ok = (len(common) == len(their_rows) == len(mine_rows))
        worst = max(worst, w if np.isfinite(w) else 0.0)
        g12.append(dict(arm=mine, ref=theirs, n_takes=len(common),
                        n_mine=len(mine_rows), n_ref=len(their_rows),
                        n_values=len(deltas), worst_abs_delta=w,
                        discordant_flags=disc, coverage_complete=bool(cov_ok),
                        passes=bool(w == 0.0 and disc == 0 and cov_ok)))

    # ---------------- best-of-grid, both readings ------------------------
    table = {}
    for a in arms:
        per_k = {k: pooled(rows, f"{a}|k={k}") for k in ks}
        per_k = {k: v for k, v in per_k.items() if v}
        if not per_k:
            continue
        kp = max(per_k, key=lambda k: per_k[k]["arrives_and_on_face_pct"])
        # per-fold oracle
        fold_best, fold_k = [], []
        for s in folds:
            cand = {k: agg(rows[s].get(f"{a}|k={k}", [])) for k in ks}
            cand = {k: v for k, v in cand.items() if v}
            if not cand:
                continue
            kb = max(cand, key=lambda k: cand[k]["arrives_and_on_face_pct"])
            fold_best.append(cand[kb]["arrives_and_on_face_pct"])
            fold_k.append(kb)
        table[a] = dict(
            k_pooled=int(kp), pooled=per_k[kp],
            per_k={int(k): per_k[k]["arrives_and_on_face_pct"] for k in per_k},
            k_per_fold=fold_k,
            per_fold_oracle_arr_face=round(float(np.mean(fold_best)), 1),
            per_fold_arr_face=[round(x, 1) for x in fold_best])

    # ---------------- paired reading (§120.3) ----------------------------
    base = "Kp0 [sep,closing] gated"
    pairing = {}
    for a in arms:
        if a == base or a not in table:
            continue
        kb, ka = table[base]["k_pooled"], table[a]["k_pooled"]
        per_fold = []
        for s in folds:
            rb = agg(rows[s].get(f"{base}|k={kb}", []))
            ra = agg(rows[s].get(f"{a}|k={ka}", []))
            if rb and ra:
                per_fold.append(round(ra["arrives_and_on_face_pct"]
                                      - rb["arrives_and_on_face_pct"], 1))
        pairing[a] = dict(
            gap_pts=round(table[a]["pooled"]["arrives_and_on_face_pct"]
                          - table[base]["pooled"]["arrives_and_on_face_pct"], 2),
            per_fold_gap=per_fold,
            spread_of_pairing=round(float(np.ptp(per_fold)), 1) if per_fold else None,
            n_folds_positive=int(sum(1 for x in per_fold if x > 0)),
            n_folds=len(per_fold))

    # ---------------- predictions ----------------------------------------
    gaps = [pairing[a]["gap_pts"] for a in pairing]
    best_gap = max(gaps) if gaps else float("nan")
    best_arm = max(pairing, key=lambda a: pairing[a]["gap_pts"]) if pairing else None
    scale_arms = [a for a in table if a != base]
    af_spread = (round(float(np.ptp([table[a]["pooled"]["arrives_and_on_face_pct"]
                                     for a in scale_arms])), 2)
                 if scale_arms else None)
    preds = dict(
        N1=dict(claim="best-of-grid Kg* does NOT beat Kp0 by > 3.59 pts",
                best_gap_pts=best_gap, best_arm=best_arm, floor=FLOOR_AF,
                held=bool(best_gap <= FLOOR_AF)),
        N2=dict(claim="winning k is LOWER for the gap arms than for Kp0",
                k_base=table[base]["k_pooled"] if base in table else None,
                k_gap={a: table[a]["k_pooled"] for a in scale_arms},
                held=bool(all(table[a]["k_pooled"] < table[base]["k_pooled"]
                              for a in scale_arms)) if base in table else None),
        N3=dict(claim="scale is INERT above zero (§122 pattern) — contradicts "
                      "§116.2's 'the weight matters more than the idea' (KMP)",
                arr_face_spread_across_scales_pts=af_spread, floor=FLOOR_AF,
                held=bool(af_spread is not None and af_spread <= FLOOR_AF)),
        N4=dict(claim="v* does not improve on any gap arm",
                v_base=table[base]["pooled"]["v_star_mps"] if base in table else None,
                v_gap={a: table[a]["pooled"]["v_star_mps"] for a in scale_arms},
                floor=FLOOR_V),
        N5=dict(claim="place_mm does not improve beyond its 3.45 mm floor",
                place_base=table[base]["pooled"]["place_mm"] if base in table else None,
                place_gap={a: table[a]["pooled"]["place_mm"] for a in scale_arms},
                floor=FLOOR_PL))
    for n in ("N4", "N5"):
        b = preds[n]["v_base" if n == "N4" else "place_base"]
        g = preds[n]["v_gap" if n == "N4" else "place_gap"]
        fl = preds[n]["floor"]
        preds[n]["held"] = bool(all(
            (v - b) <= fl if n == "N4" else (b - v) <= fl for v in g.values()))

    out = dict(test="§123 W-KNN-GAP read", source=str(SRC),
               gates=dict(G1_G2_identity_with_117_3=dict(
                   what="every k=100 arm reproduces §117.3 take-for-take",
                   worst_abs_delta=worst,
                   passes=bool(all(g.get("passes") for g in g12)), rows=g12),
                   inherited=d["gates"]),
               table=table, pairing=pairing, predictions=preds,
               scope=d["frozen"])
    OUT.write_text(json.dumps(out, indent=1, default=float))

    # ---------------- print ----------------------------------------------
    print("\n============ GATES ============")
    ok = all(g.get("passes") for g in g12)
    print(f"G1/G2 identity with §117.3   worst |Δ| = {worst:.3e}  "
          f"{'PASS' if ok else 'FAIL'}")
    for g in g12:
        if "n_takes" in g:
            print(f"   {g['arm']:28} {g['n_takes']:3}/{g['n_ref']} takes "
                  f"({'complete' if g['coverage_complete'] else '⚑ PARTIAL'}), "
                  f"{g['n_values']:5} values, {g['discordant_flags']} flag diffs")
    for k, g in d["gates"].items():
        if "passes" in g:
            w = g.get("worst_abs_delta_m", g.get("worst_abs_delta_mm"))
            ws = f"worst |Δ| = {w:.3e}" if w is not None else \
                f"n={g.get('n_segments')} subj={g.get('n_subjects')}"
            print(f"{k:28} {ws:24} "
                  f"{'PASS' if g['passes'] else 'FAIL'}")

    print("\n============ BEST-OF-GRID (pooled k, LOSO n=8) ============")
    print(f"{'arm':28} {'k*':>4} {'arr&face':>9} {'Δ':>7} {'place':>7} "
          f"{'v*':>8} {'jerk':>8} {'never':>7} {'perfold':>8}")
    for a in arms:
        if a not in table:
            continue
        p = table[a]["pooled"]
        dlt = (p["arrives_and_on_face_pct"]
               - table[base]["pooled"]["arrives_and_on_face_pct"])
        print(f"{a:28} {table[a]['k_pooled']:4} "
              f"{p['arrives_and_on_face_pct']:9.1f} "
              f"{'—' if a == base else f'{dlt:+7.1f}'} "
              f"{p['place_mm']:7.2f} {p['v_star_mps']:8.4f} "
              f"{p['jerk_rms']:8.1f} {p['never_arrives_rate']:7.3f} "
              f"{table[a]['per_fold_oracle_arr_face']:8.1f}")

    print("\n============ PAIRED vs Kp0 (§120.3) ============")
    for a, v in pairing.items():
        print(f"{a:28} gap {v['gap_pts']:+6.2f} pts | "
              f"spread of pairing {v['spread_of_pairing']:5.1f} | "
              f"{v['n_folds_positive']}/{v['n_folds']} folds positive")

    print("\n============ PREDICTIONS ============")
    for n, p in preds.items():
        print(f"{n}  {'HELD' if p['held'] else '⚑ FALSIFIED':12} "
              f"{p['claim'][:74]}")
    print(f"\nwrote {OUT}")
    print("⛔ COMMANDED, not executed (§78, §115.2). "
          "⛔ §118's abort failure is NOT re-tested here.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
