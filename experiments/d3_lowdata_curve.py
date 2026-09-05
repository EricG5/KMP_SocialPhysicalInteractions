#!/usr/bin/env python3
"""W-LOWDATA ARM A — the person curve WITH the k-NN comparator.  Q1.

⚑ THE OPEN CELL.  §108.2 scored the KMP person curve to k = 7 bodies; the
comparator is **absent at every k**, and §108.3's volume-matched arm likewise.
Every KMP-vs-k-NN comparison in the record (§91, §110, §118.1, §119.3) was run
at FULL corpus volume -- ~5.9e4 stored frames from ~250 takes -- which is the
regime most favourable to a local averager and least favourable to a global map,
and is **not the regime pHRI LfD deploys in**.

⚑ BOTH SUCCESS CRITERIA ARE STRUCTURAL HERE, not add-ons.
* **Cross-person transfer** -- every cell is LOSO: a whole body is held out and
  the training bodies are drawn from the other seven.  There is no
  within-subject cell anywhere in this arm.
* **Data efficiency** -- the ``volume_matched`` arm holds takes FIXED at 29 while
  bodies vary, so its contrast with ``natural`` is exactly "more people" vs
  "more data" (§89's 19-31x figure came from this contrast, on D2, without a
  comparator).

⛔ STOP RULE, FROZEN (work order §7).  Stage 1/2 runs the ENDPOINTS ONLY,
``k in {1, 7}``.  Two cells decide whether P1 has a signal at all.  **If the
endpoints do not separate beyond the pooled floor, stop and write the null** --
filling in k = 2, 3, 4 cannot rescue it.  The script is checkpointed and
resumable, so the interior fills in later at no cost already paid.

⛔ ``k`` IS A FRACTION OF THE POOL.  Stage 0 measured the confound this guards
against: at m = 4/body the ABSOLUTE ``k = 100`` arm collapses ``arr and face``
82.5 -> 32.5 while the fraction-matched arm holds 82.5 -> 80.0.  A low-volume
comparison at fixed k = 100 would read "KMP 52.5 vs k-NN 32.5" -- entirely a
bandwidth artifact.  The absolute arm is carried so that stays visible.

⚑ DRAW CONSTRUCTION INHERITED VERBATIM from ``d3_ntrain_curve_n8.py`` -- same
SEED, same ``itertools.combinations`` over the other bodies, same
``rng.choice`` without replacement, same arm order -- so the BODY SETS in each
cell are the same ones §108.2 used.  ⛔ That script is NOT modified (§89.6).
"""
from __future__ import annotations

import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments import d3_lowdata_cell as LD                       # noqa: E402
from experiments.d3_floors import floor as _floor, source as _fsrc  # noqa: E402

OUT = Path("notes/d3/lowdata_curve.json")
RESUMMARISE = "--resummarise" in sys.argv
KS = tuple(int(a) for a in sys.argv[1:] if a.isdigit()) or (1, 7)
N_DRAW = 4
SEED = LD.SEED

# §4 floors, applied BEFORE reading anything (D3_STATE_OF_PLAY §3, §118.0)
# ⚑ READ LIVE (§128.6).  `cov_median` has no entry in the §128.8 harness and is
# resolved from §104's table; if neither has it, _floor RAISES rather than
# silently defaulting — which is the whole point.
FLOORS = dict(arrives_and_on_face_pct=_floor("arr_face_pts", "median_spread"),
              arrives_and_on_face_pct_per_fold=_floor("arr_face_pts"),
              place_mm=_floor("place_mm"),
              rmse_approach_mm=_floor("rmse_approach_mm"),
              on_face_pct=_floor("on_face_pct"),
              cov_median=_floor("cov_median"),
              jerk_rms_60hz=_floor("jerk60"), v_star_mps=_floor("v_star"),
              _source={k: _fsrc(k) for k in
                       ("arr_face_pts", "place_mm", "rmse_approach_mm",
                        "on_face_pct", "cov_median", "jerk60", "v_star")})
PRIMARY = ("arrives_and_on_face_pct", "place_mm")


def cell_stats(fits):
    """``fits`` = list of (fold, per-arm agg dict).  Returns per arm: the mean
    over fits, the per-fold mean, and the WITHIN-FOLD spread across draws.

    ⚑ The null is drawn WITHIN FOLD (§89.2, §108.2).  On both corpora the
    POOLED spread is 3-7x the within-fold spread and is dominated by *which
    body is tested* -- a curve read on pooled spread says "still rising" when
    it is flat.

    ⚑ EMPTY-SLICE GUARD, and it is not defensive coding -- it fired on the
    first run.  ``accept_pct`` is None on the FOUR subjects without a complete
    /contact_bounds band, so a per-fold list can be entirely None and
    ``np.ptp`` raises on it (``np.mean`` would have returned nan with a warning
    and been READ).  §108.3's bug in a new costume: a statistic computed over a
    slice that does not exist.  ⛔ A fold with fewer than two real values gets
    NO within-fold spread rather than a fabricated one, and the count of
    contributing folds is reported beside it.
    ⚑ Keys are the UNION across fits, not the first fit's -- an arm whose first
    fit happened to have None for a field would otherwise drop it silently.
    """
    folds = sorted({f for f, _ in fits})
    arms = sorted({a for _, d in fits for a in d})
    out = {}
    for a in arms:
        per_fold = {f: [d[a] for g, d in fits if g == f and a in d]
                    for f in folds}
        keys = sorted({k for _, d in fits if a in d for k, v in d[a].items()
                       if isinstance(v, (int, float)) and not isinstance(v, bool)})
        rec = {}
        for k in keys:
            allv = [d[a][k] for _, d in fits
                    if a in d and d[a].get(k) is not None]
            if not allv:
                continue
            rec[k] = round(float(np.mean(allv)), 4)
            wf = [np.ptp(vals) for f in folds
                  if len(vals := [v[k] for v in per_fold[f]
                                  if v.get(k) is not None]) > 1]
            if wf:
                rec[k + "__within_fold_spread"] = round(float(np.mean(wf)), 4)
                rec[k + "__within_fold_n"] = len(wf)
            rec[k + "__pooled_spread"] = round(float(np.ptp(allv)), 4)
        rec["per_fold"] = {
            f: {k: round(float(np.mean([v[k] for v in per_fold[f]
                                        if v[k] is not None])), 3)
                for k in PRIMARY if per_fold[f]}
            for f in folds}
        out[a] = rec
    return out


def main() -> int:
    t0 = time.time()
    C = LD.load_corpus()
    subs, subj, TR = C["subs"], C["subj"], C["TR"]
    print(f"corpus loaded in {time.time() - t0:.1f} s", flush=True)

    # ⚑ VOLUME-MATCHED BUDGET = the MINIMUM takes any one body contributes, not
    # the median.  With the median (37) the k = 1 cell SILENTLY DROPPED four of
    # eight folds -- the bodies with fewer takes could not fill the budget and
    # left np.mean averaging an empty slice (§108.3).  Inherited verbatim.
    per_body = int(min(len([i for i in TR if subj[i] == s]) for s in subs))

    out = dict(
        test="W-LOWDATA Arm A — the person curve WITH the k-NN comparator",
        status="EXPLORATORY, PRE-REGISTERED (W_LOWDATA_WORK_ORDER.md). "
               "⛔ Adopts nothing; P0 [sep,closing] remains the shipped input "
               "under every outcome.",
        frozen=dict(
            scope="D3 ONLY — ethics covers D3; no D2 arm, no D2 column (§117)",
            success_criteria="CROSS-PERSON TRANSFER (every cell is LOSO — a "
                             "whole body is held out) and DATA EFFICIENCY (the "
                             "volume_matched arm holds takes fixed at "
                             f"{per_body} while bodies vary)",
            ks=list(KS), n_draws=N_DRAW, seed=SEED,
            volume_matched_budget_takes=per_body,
            fracs=list(LD.FRACS), abs_ks=list(LD.ABS_KS),
            k_is_a_fraction="⛔ k counts STORED FRAMES and is swept as a "
                            "FRACTION of each cell's own pool. Stage 0 measured "
                            "the confound: at m=4/body absolute k=100 collapses "
                            "arr∧face 82.5→32.5 while the fraction-matched arm "
                            "holds 82.5→80.0.",
            primary=list(PRIMARY),
            floors=FLOORS,
            null="drawn WITHIN fold (§89.2) — the pooled spread is dominated "
                 "by which body is TESTED",
            builder="input_sorted_gmr_reference (§104, order floor 0.000)",
            score_population="BUMP takes only; cell A never reaches the prop",
            a1="training set is A-ELIGIBLE as shipped (hold-confirming aborts "
                "stay in) — work order A1",
            stop_rule="⛔ if the k=1 and k=7 endpoints do not separate beyond "
                      "the pooled floor, STOP and write the null; filling in "
                      "k=2,3,4 cannot rescue it",
            commanded_not_executed="§78, §115.2"),
        cells={})

    # ⚑ RESUME + CHECKPOINT (G5).  Written after EVERY cell, cells already
    # present are skipped.  A multi-hour job that cannot be stopped safely is a
    # job that gets run twice (§108.2).
    if OUT.exists():
        prev = json.loads(OUT.read_text()).get("cells", {})
        for a, cs in prev.items():
            out["cells"].setdefault(a, {}).update(cs)
        print(f"resuming — have "
              f"{ {a: sorted(c) for a, c in out['cells'].items()} }", flush=True)

    # ⚑ --resummarise rebuilds every derived section from the raw per-fit
    # aggregates already in the artifact, WITHOUT refitting.  The standing
    # requirement is "regenerate, never hand-edit", and it is what makes a
    # crash in the reduction cost seconds instead of the whole cell.
    if RESUMMARISE:
        for arm, cs in out["cells"].items():
            for kk, cell in cs.items():
                if "raw" not in cell:
                    continue
                fits = [(f, d) for f, d in cell["raw"]["fits"]]
                cell.update(arms=cell_stats(fits), status="RESUMMARISED")
        OUT.write_text(json.dumps(out, indent=1, default=float))
        print(f"[resummarise] wrote {OUT}")
        return 0

    rng = np.random.default_rng(SEED)
    for arm in ("volume_matched", "natural"):
        out["cells"].setdefault(arm, {})
        for k in KS:
            combos = list(itertools.combinations(range(len(subs) - 1), k))
            n_pick = min(N_DRAW, len(combos))
            if out["cells"][arm].get(str(k), {}).get("arms"):
                # keep the RNG stream aligned with a non-resumed run
                for _ in subs:
                    rng.choice(len(combos), size=n_pick, replace=False)
                print(f"{arm:14} k={k}  (already done, skipping)", flush=True)
                continue
            t = time.time()
            fits, infos = [], []
            for s in subs:
                others = [o for o in subs if o != s]
                cb = list(itertools.combinations(others, k))
                pick = [cb[i] for i in rng.choice(len(cb), size=min(N_DRAW,
                                                                   len(cb)),
                                                  replace=False)]
                for c in pick:
                    tr = [i for i in TR if subj[i] in c]
                    if arm == "volume_matched":
                        if len(tr) < per_body:
                            raise RuntimeError(
                                f"budget {per_body} unfillable for {c} "
                                f"({len(tr)} takes) — a cell that cannot fill "
                                f"its budget is a FAILED cell, not a smaller "
                                f"one (§108.3)")
                        if len(tr) > per_body:
                            tr = sorted(int(x) for x in rng.choice(
                                tr, size=per_body, replace=False))
                    rows, info = LD.run_fold(C, s, tr)
                    fits.append((s, {a: LD.agg(r) for a, r in rows.items()}))
                    infos.append(info)
            # ⚑ CHECKPOINT THE FITS FIRST.  Everything below is cheap derived
            # summary; everything above is ~20 min of fits.  The first run of
            # this script crashed in `cell_stats` AFTER all 32 fits of the
            # first cell and lost the lot -- the exact failure
            # `d3_knn_k_sweep.py` already carries a comment about.  Raw
            # per-fit aggregates are now written before any reduction, and
            # `--resummarise` rebuilds the derived sections from them without
            # refitting.
            raw = dict(fits=[[f, d] for f, d in fits],
                       infos=[{k: v for k, v in i.items()
                               if k != "train_order"} for i in infos])
            out["cells"][arm][str(k)] = dict(raw=raw, status="FITS ONLY")
            OUT.parent.mkdir(parents=True, exist_ok=True)
            OUT.write_text(json.dumps(out, indent=1, default=float))
            print(f"  [checkpoint] {len(fits)} raw fits written", flush=True)

            stats = cell_stats(fits)
            cell = dict(
                raw=raw,
                n_fits=len(fits),
                n_train_takes_median=int(np.median(
                    [i["n_train_takes"] for i in infos])),
                n_train_frames_median=int(np.median(
                    [i["n_train_frames"] for i in infos])),
                k_realized_median={nm: int(np.median([i["k_realized"][nm]
                                                      for i in infos]))
                                   for nm in infos[0]["k_realized"]},
                k_collisions=[c for i in infos for c in i["k_collisions"]],
                cov_median=round(float(np.mean(
                    [i["cov_median"] for i in infos])), 5),
                support_dist_median=round(float(np.mean(
                    [i["support_dist_median"] for i in infos])), 6),
                arms=stats,
                elapsed_s=round(time.time() - t, 1))
            out["cells"][arm][str(k)] = cell
            out["status_run"] = "PARTIAL — checkpointed after each cell"
            OUT.parent.mkdir(parents=True, exist_ok=True)
            OUT.write_text(json.dumps(out, indent=1, default=float))
            p0 = stats[LD.P0]
            print(f"\n{arm:14} k={k}  {cell['n_fits']} fits  "
                  f"{cell['n_train_takes_median']} takes / "
                  f"{cell['n_train_frames_median']} frames  "
                  f"[{cell['elapsed_s']:.0f} s]", flush=True)
            print(f"  {'arm':28s} {'arr∧face':>9s} {'place':>7s} "
                  f"{'rmse':>6s} {'never':>6s} {'jerk60':>8s}", flush=True)
            for a in [LD.P0] + [LD.frac_name(f) for f in LD.FRACS] + \
                     [LD.abs_name(x) for x in LD.ABS_KS] + [LD.GLOBAL, LD.DEMO]:
                if a not in stats:
                    continue
                r = stats[a]
                print(f"  {a:28s} {r['arrives_and_on_face_pct']:9.1f} "
                      f"{r['place_mm']:7.2f} {r['rmse_approach_mm']:6.2f} "
                      f"{r['never_arrives_rate']:6.3f} "
                      f"{r['jerk_rms_60hz']:8.1f}", flush=True)

    out["status_run"] = "COMPLETE for ks=" + ",".join(str(k) for k in KS)
    OUT.write_text(json.dumps(out, indent=1, default=float))
    print(f"\nwrote {OUT}\n⛔ COMMANDED, not executed (§78, §115.2).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
