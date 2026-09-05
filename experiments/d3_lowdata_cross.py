#!/usr/bin/env python3
"""W-LOWDATA ARM C2 — CROSS-PERSON extreme scarcity: 7 / 14 / 21 takes TOTAL.

⚑ THIS IS THE ARM THAT CAN LICENSE A CLAIM.  Arm C1 measures estimator
efficiency cleanly but is within-person, and D2-9 #7 makes zero per-user
enrollment a HARD INVARIANT -- so C1 can never be quoted as transfer.  C2 asks
the same scarcity question with transfer intact: **``m`` takes per body from
seven training bodies, scored LOSO on a held-out stranger.**  At m = 1 that is
SEVEN demonstrations in total for the entire model.

⚑ THE `bounds` RULE IS COORDINATED ACROSS BODIES HERE, AND THE REASON IS
MEASURED.  Applied per body, farthest-point makes every body return *its own*
most extreme take -- and because the design ladders are shaped alike across
subjects, that is largely the SAME corner seven times: at m = 1 a per-body rule
touches 2 design cells where the coordinated rule touches 4, and at m = 3 it is
4 against 7.  ⛔ Mean pairwise design SPREAD does not see this (1.212 vs 1.222) --
it is identical while the coverage is halved.  **Report distinct-cell count
beside spread; a spread statistic alone would have hidden the whole effect.**

⛔ Same floors, same paired null, same reading rules as §120.  The gap is read
on the PAIRING, never per arm (§120.3), and the k-NN is BEST-OF-GRID -- an
oracle in the baseline's favour (§9.3).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments import d3_lowdata_cell as LD                       # noqa: E402
from experiments import d3_lowdata_select as SEL                    # noqa: E402

OUT = Path("notes/d3/lowdata_cross.json")
MS = (1, 2, 3)                  # takes PER BODY x 7 bodies = 7 / 14 / 21 total
RULES = ("bounds", "stratified", "random", "clustered")
N_DRAW = 4
K_GRID = (1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144)
SEED = LD.SEED
KMP = LD.P0
COORD = {"bounds", "clustered"}  # chosen JOINTLY across bodies; see docstring


def best_knn(rows, metric, lower_is_better):
    ks = [a for a in rows if a.startswith("knn k=") and a != LD.GLOBAL]
    f = min if lower_is_better else max
    b = f(ks, key=lambda a: rows[a][metric])
    return b, rows[b][metric]


def main() -> int:
    t0 = time.time()
    C = LD.load_corpus()
    subj = C["subj"]
    print(f"corpus loaded in {time.time() - t0:.1f} s", flush=True)

    bump_tr = {b: sorted(i for i in np.where(subj == b)[0]
                         if i in C["TR"] and C["meta"][i]["cell"] != "A")
               for b in C["subs"]}

    out = dict(
        test="W-LOWDATA Arm C2 — cross-person extreme scarcity, 7/14/21 takes "
             "TOTAL, scored LOSO",
        status="EXPLORATORY, PRE-REGISTERED (W_LOWDATA_WORK_ORDER.md §9.5). "
               "⛔ Adopts nothing; P0 remains the shipped input.",
        scope=("⚑ Transfer INTACT — every cell is LOSO on a held-out body, so "
               "unlike Arm C1 this arm does not touch the zero-enrollment "
               "invariant (D2-9 #7) and IS the version that could license a "
               "written claim about scarce data."),
        frozen=dict(
            ms_per_body=list(MS),
            totals={str(m): m * (len(C["subs"]) - 1) for m in MS},
            rules=list(RULES), coordinated=sorted(COORD), n_draws=N_DRAW,
            k_grid=list(K_GRID),
            k_reading="BEST-OF-GRID per fit — an oracle in the baseline's "
                      "favour (§69's direction, §9.3)",
            seed=SEED, primary=["arrives_and_on_face_pct", "place_mm"],
            floors=dict(arr_face_pts=LD.FLOOR_ARRFACE_PTS,
                        place_mm=LD.FLOOR_PLACE_MM),
            paired_null="the gap's own within-fold spread, on the PAIRING "
                        "(§120.3)",
            coverage_note="⛔ report distinct design-CELL count beside mean "
                          "pairwise spread — spread alone is blind to seven "
                          "bodies all contributing the same corner",
            builder="input_sorted_gmr_reference (§104)",
            commanded_not_executed="§78, §115.2"),
        cells={})

    if OUT.exists():
        out["cells"] = json.loads(OUT.read_text()).get("cells", {})
        print(f"resuming — have {sorted(out['cells'])}", flush=True)

    for m in MS:
        for rule in RULES:
            key = f"m{m}_{rule}"
            if key in out["cells"]:
                print(f"{key:20s} (done, skipping)", flush=True)
                continue
            t = time.time()
            fits, infos, sels = [], [], []
            ndraw = 1 if rule == "bounds" else N_DRAW
            for s in C["subs"]:
                pools = {b: bump_tr[b] for b in C["subs"] if b != s}
                for d in range(ndraw):
                    rng = np.random.default_rng(
                        [SEED, m, RULES.index(rule), C["subs"].index(s), d])
                    if rule in COORD:
                        tr = SEL.select_coordinated(C["meta"], pools, m, rng,
                                                    rule=rule)
                    else:
                        tr = []
                        for b in sorted(pools):
                            tr += SEL.select(rule, C["meta"], pools[b], m, rng)
                        tr = sorted(tr)
                    rows, info = LD.run_fold(C, s, tr, fracs=(),
                                             abs_ks=K_GRID)
                    fits.append([s, {a: LD.agg(r) for a, r in rows.items()}])
                    infos.append({k: v for k, v in info.items()
                                  if k not in ("train_order", "test_keys")})
                    sels.append(dict(
                        fold=s, draw=d, n_takes=len(tr),
                        spread=round(SEL.spread_of(C["meta"], tr), 4),
                        n_cells=len({C["meta"][i]["cell"] for i in tr}),
                        cells=sorted({C["meta"][i]["cell"] for i in tr}),
                        cue=SEL.cue_balance(C["meta"], tr)))
            g = []
            for s_, a_ in fits:
                _, v = best_knn(a_, "arrives_and_on_face_pct", False)
                g.append(a_[KMP]["arrives_and_on_face_pct"] - v)
            wf = [np.ptp([g[j] for j, (s_, _) in enumerate(fits) if s_ == s])
                  for s in C["subs"] if sum(x == s for x, _ in fits) > 1]
            out["cells"][key] = dict(
                m_per_body=m, n_takes_total=m * (len(C["subs"]) - 1),
                rule=rule, n_fits=len(fits), n_draws=ndraw,
                raw=dict(fits=fits, infos=infos, selections=sels),
                design_spread=round(float(np.mean(
                    [x["spread"] for x in sels])), 4),
                n_cells_mean=round(float(np.mean(
                    [x["n_cells"] for x in sels])), 2),
                n_train_frames_median=int(np.median(
                    [i["n_train_frames"] for i in infos])),
                gap_arrface=round(float(np.mean(g)), 2),
                gap_paired_within_fold_spread=(round(float(np.mean(wf)), 2)
                                               if wf else None),
                folds_kmp_ahead=f"{sum(x > 0 for x in g)}/{len(g)}",
                elapsed_s=round(time.time() - t, 1))
            OUT.parent.mkdir(parents=True, exist_ok=True)
            OUT.write_text(json.dumps(out, indent=1, default=float))
            c = out["cells"][key]
            print(f"{key:20s} {c['n_takes_total']:2d} takes "
                  f"{c['n_train_frames_median']:6d} frames  "
                  f"spread {c['design_spread']:.3f} cells {c['n_cells_mean']:.1f}"
                  f"  | KMP−kNN {c['gap_arrface']:+6.1f} "
                  f"(paired wf {c['gap_paired_within_fold_spread']}, "
                  f"KMP ahead {c['folds_kmp_ahead']}) "
                  f"[{c['elapsed_s']:.0f} s]", flush=True)

    out["status_run"] = "COMPLETE"
    OUT.write_text(json.dumps(out, indent=1, default=float))
    print(f"\nwrote {OUT}\n⛔ COMMANDED, not executed (§78, §115.2).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
