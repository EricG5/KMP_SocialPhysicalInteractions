#!/usr/bin/env python3
"""W-LOWDATA ARM C1 — the EXPENSIVE-INTERACTION regime: WITHIN-PERSON scarcity.

⛔ SCOPE LABEL, AND IT IS NOT NEGOTIABLE (work order §9.2).  This is an
ESTIMATOR-EFFICIENCY measurement, NOT a deployment configuration.  D2-9 #7 /
track-A #7 make **zero per-user enrollment** a hard invariant, so a
within-person train/test result **can never be quoted as the transfer claim**.
It answers *"does the estimator choice matter when demonstrations are scarce"*,
never *"can we train per person"*.  §120's LOSO results remain the transfer
evidence, and Arm C2 (cross-person extreme scarcity) is the version that could
license a written claim.

⚑ WHY BELOW ARM A.  §120's smallest cell is 29 takes / 6 645 frames -- a LARGE
per-person set for an interaction this stereotyped, and it exists only because
D3 was deliberately over-collected.  The paired gap is monotone in volume and
had already closed to zero by 35 takes (-12.5 at 253 takes -> -0.4 at 35), so
whatever happens next happens BELOW the range Arm A could reach.  Arm C1 runs
m = 3 .. 18 takes (~700 .. ~4 200 frames), 3-10x lower.

⚑ THE k GRID IS ABSOLUTE HERE, AND BEST-OF-GRID (work order §9.3).  §2.1's five
FRACTIONS were chosen on the full-corpus curve; at ~700 frames three of them
floor at k = 1 and the interesting range is k = 1..50, so that grid would
handicap the k-NN at exactly the volumes being tested -- manufacturing the KMP
win this order exists to prevent.  Best-of-grid is an ORACLE k in the baseline's
favour (§69's direction) and removes the §1 bandwidth confound outright rather
than controlling for it.  The winning k/pool is recorded, which also answers for
free whether the optimal bandwidth fraction is volume-invariant.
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

OUT = Path("notes/d3/lowdata_thin.json")
RESUMMARISE = "--resummarise" in sys.argv
MS = (3, 5, 8, 12, 18)          # 18 = the largest every subject's pool can fill
RULES = ("bounds", "stratified", "random", "clustered")
N_DRAW = 4                      # `bounds` is deterministic -> 1 draw
K_GRID = (1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144)
N_REF_SWEEP = (40, 80, 120)     # §9.4 — at m in {3,5} only
N_REF_MS = (3, 5)
SEED = LD.SEED
KMP = LD.P0


def subject_split(C, s, subj):
    """Fixed test set (stratified 1/3, frozen seed) + training pool.
    ⚑ Computed from the SEED alone, so it is identical on every re-run and
    across every rule / m / draw / n_ref (gate G8)."""
    t = sorted(i for i in np.where(subj == s)[0]
               if i in C["TR"] and C["meta"][i]["cell"] != "A")
    n_test = max(1, round(len(t) / 3))
    test = SEL.select("stratified", C["meta"], t, n_test,
                      np.random.default_rng(SEED))
    pool = [i for i in t if i not in test]
    return test, pool


def best_knn(cellrows, metric, lower_is_better):
    """Best-of-grid k-NN for one fit.  ⚑ An ORACLE in the baseline's favour."""
    ks = [a for a in cellrows if a.startswith("knn k=") and a != LD.GLOBAL]
    if not ks:
        return None, None
    f = min if lower_is_better else max
    b = f(ks, key=lambda a: cellrows[a][metric])
    return b, cellrows[b][metric]


def main() -> int:
    t0 = time.time()
    C = LD.load_corpus()
    subj = C["subj"]
    print(f"corpus loaded in {time.time() - t0:.1f} s", flush=True)

    splits = {s: subject_split(C, s, subj) for s in C["subs"]}
    for s, (te, pl) in splits.items():
        print(f"  {s[3:5]}: test {len(te):2d}  pool {len(pl):2d}", flush=True)

    out = dict(
        test="W-LOWDATA Arm C1 — within-person scarcity, 3–18 demonstrations",
        status="EXPLORATORY, PRE-REGISTERED (W_LOWDATA_WORK_ORDER.md §9). "
               "⛔ Adopts nothing.",
        scope_label=(
            "⛔ ESTIMATOR-EFFICIENCY MEASUREMENT, NOT A DEPLOYMENT "
            "CONFIGURATION. Within-person train/test. D2-9 #7 makes zero "
            "per-user enrollment a HARD INVARIANT, so this result must NEVER "
            "be quoted as the cross-person transfer claim — §120 (LOSO) is the "
            "transfer evidence. Same body, same session, same donning, same "
            "commit rule: absolute scores here are NOT comparable to §120's "
            "and their being higher is not an improvement (prediction C5)."),
        test_set_caveat=(
            "⚑ SECOND, INDEPENDENT reason Arm C levels are NOT comparable to "
            "§120's, and it is a property of the SPLIT, not of within-person "
            "scoring. To split within a person the test set must be drawn from "
            "TRAIN-ADMISSIBLE takes, so it excludes takes that failed the "
            "training QC gate — while Arm A scored ALL bump takes in `SC`. "
            "Arm C's test set is therefore EASIER: the unfitted demonstration "
            "scores 95.6 here against 86.9 in §120, and the demonstration "
            "cannot depend on training, so that 8.7-pt difference is PURE test-"
            "set composition. ⛔ GAPS within Arm C are comparable; LEVELS "
            "across arms are not. Never quote an Arm C level beside a §120 "
            "level."),
        frozen=dict(
            ms=list(MS), rules=list(RULES), n_draws=N_DRAW,
            k_grid=list(K_GRID), k_reading="BEST-OF-GRID per fit, an oracle in "
                                           "the baseline's favour (§9.3)",
            n_ref_sweep=list(N_REF_SWEEP), n_ref_at_ms=list(N_REF_MS),
            seed=SEED,
            test_set="fixed per subject, stratified 1/3, frozen seed, "
                     "IDENTICAL across every rule/m/draw/n_ref (gate G8)",
            splits={s: dict(n_test=len(te), n_pool=len(pl))
                    for s, (te, pl) in splits.items()},
            primary=list(("arrives_and_on_face_pct", "place_mm")),
            floors=dict(arr_face_pts=LD.FLOOR_ARRFACE_PTS,
                        place_mm=LD.FLOOR_PLACE_MM),
            paired_null="⚑ the gap's own WITHIN-FOLD spread, computed on the "
                        "PAIRING — §120.3 caught exactly this error",
            builder="input_sorted_gmr_reference (§104)",
            commanded_not_executed="§78, §115.2"),
        cells={}, gates={})

    if OUT.exists() and not RESUMMARISE:
        prev = json.loads(OUT.read_text())
        out["cells"] = prev.get("cells", {})
        out["gates"] = prev.get("gates", {})
        print(f"resuming — have {sorted(out['cells'])}", flush=True)

    def run_one(s, tr, te, n_ref=None):
        rows, info = LD.run_fold(C, s, tr, fracs=(), abs_ks=K_GRID,
                                 te=te, n_ref=n_ref)
        return {a: LD.agg(r) for a, r in rows.items()}, info

    # ------------------------------------------------------------ the grid --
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
                te, pool = splits[s]
                if m > len(pool):
                    raise RuntimeError(
                        f"m={m} unfillable for {s} (pool {len(pool)}) — a cell "
                        f"that cannot fill its budget is a FAILED cell, not a "
                        f"smaller one (§108.3)")
                for d in range(ndraw):
                    rng = np.random.default_rng([SEED, m, RULES.index(rule),
                                                 C["subs"].index(s), d])
                    tr = SEL.select(rule, C["meta"], pool, m, rng)
                    agg_, info = run_one(s, tr, te)
                    fits.append([s, agg_]); infos.append(
                        {k: v for k, v in info.items() if k != "train_order"})
                    sels.append(dict(subject=s, draw=d,
                                     spread=round(SEL.spread_of(C["meta"], tr), 4),
                                     cue=SEL.cue_balance(C["meta"], tr),
                                     cells=sorted(C["meta"][i]["cell"]
                                                  for i in tr)))
            out["cells"][key] = dict(
                m=m, rule=rule, n_fits=len(fits), n_draws=ndraw,
                raw=dict(fits=fits, infos=infos, selections=sels),
                design_spread=round(float(np.mean([x["spread"] for x in sels])), 4),
                n_train_frames_median=int(np.median(
                    [i["n_train_frames"] for i in infos])),
                elapsed_s=round(time.time() - t, 1))
            OUT.parent.mkdir(parents=True, exist_ok=True)
            OUT.write_text(json.dumps(out, indent=1, default=float))

            # --- the paired read, printed as it lands ---
            g = []
            for s_, a_ in fits:
                b, v = best_knn(a_, "arrives_and_on_face_pct", False)
                g.append(a_[KMP]["arrives_and_on_face_pct"] - v)
            wf = [np.ptp([g[j] for j, (s_, _) in enumerate(fits) if s_ == s])
                  for s in C["subs"]
                  if sum(s_ == s for s_, _ in fits) > 1]
            print(f"{key:20s} {len(fits):3d} fits  "
                  f"{out['cells'][key]['n_train_frames_median']:6d} frames  "
                  f"spread {out['cells'][key]['design_spread']:.3f}  "
                  f"| KMP−kNN {np.mean(g):+6.1f} "
                  f"(paired wf spread {np.mean(wf) if wf else float('nan'):.1f}, "
                  f"KMP ahead {sum(x > 0 for x in g)}/{len(g)}) "
                  f"[{out['cells'][key]['elapsed_s']:.0f} s]", flush=True)

    # ------------------------------------------------- G9 degenerate cell ---
    # ⚑ At m = len(pool) every rule selects the SAME set, so all four must agree
    # to 0.000e+00.  One fit, and it is the only thing that catches a nuisance
    # variable nobody thought to control (§97).
    if "G9" not in out["gates"]:
        s = C["subs"][0]
        te, pool = splits[s]
        sets_ = {r: tuple(SEL.select(r, C["meta"], pool, len(pool),
                                     np.random.default_rng(SEED)))
                 for r in RULES}
        same = len(set(sets_.values())) == 1
        a_, _ = run_one(s, list(sets_["bounds"]), te)
        b_, _ = run_one(s, list(sets_["clustered"]), te)
        worst = max(abs(a_[k][f] - b_[k][f]) for k in a_ for f in a_[k]
                    if isinstance(a_[k][f], (int, float)) and a_[k][f] is not None
                    and b_[k].get(f) is not None)
        out["gates"]["G9"] = dict(
            what="at m = all_pool every rule selects the same set, so all arms "
                 "must agree to 0.000e+00",
            rules_select_same_set=same, worst_abs_delta=float(worst),
            passes=bool(same and worst == 0.0))
        print(f"G9 degenerate cell: same_set={same} worst={worst:.3e} "
              f"{'PASS' if same and worst == 0.0 else 'FAIL'}", flush=True)

    # ------------------------------------------------------ G8 fixed test ---
    keys = {}
    for key, cell in out["cells"].items():
        for i in cell["raw"]["infos"]:
            keys.setdefault(i["fold"], set()).add(tuple(i["test_keys"]))
    bad = {s: len(v) for s, v in keys.items() if len(v) != 1}
    out["gates"]["G8"] = dict(
        what="test-take key list byte-identical across every rule/m/draw",
        distinct_test_sets_per_subject={s: len(v) for s, v in keys.items()},
        violations=bad, passes=not bad)
    print(f"G8 fixed test set: {'PASS' if not bad else 'FAIL ' + str(bad)}",
          flush=True)

    # --------------------------------------------------- n_ref audit (§9.4) --
    for m in N_REF_MS:
        key = f"nref_m{m}"
        if key in out["cells"]:
            continue
        t = time.time()
        rec = {}
        for nr in N_REF_SWEEP:
            g = []
            for s in C["subs"]:
                te, pool = splits[s]
                rng = np.random.default_rng([SEED, m, 0, C["subs"].index(s), 0])
                tr = SEL.select("bounds", C["meta"], pool, m, rng)
                a_, _ = run_one(s, tr, te, n_ref=nr)
                b, v = best_knn(a_, "arrives_and_on_face_pct", False)
                g.append(a_[KMP]["arrives_and_on_face_pct"] - v)
            rec[str(nr)] = round(float(np.mean(g)), 3)
        sp = round(float(np.ptp(list(rec.values()))), 3)
        out["cells"][key] = dict(m=m, gap_by_n_ref=rec, spread=sp,
                                 elapsed_s=round(time.time() - t, 1))
        OUT.write_text(json.dumps(out, indent=1, default=float))
        print(f"{key:20s} gap by n_ref {rec}  spread {sp}", flush=True)

    out["status_run"] = "COMPLETE"
    OUT.write_text(json.dumps(out, indent=1, default=float))
    print(f"\nwrote {OUT}\n⛔ COMMANDED, not executed (§78, §115.2).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
