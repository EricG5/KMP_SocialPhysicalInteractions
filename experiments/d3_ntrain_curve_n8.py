#!/usr/bin/env python3
"""D3 PHASE 3 — the person curve to k = 7. §89's prediction becomes testable.

⚑ WHY THIS IS THE HIGHEST-VALUE ITEM IN THE D3 PLAN.  §89.2 found `on-face %`
saturating at **two** bodies and bodies buying ~19-31x more than takes -- but the
curve was **capped at k = 4 by LOSO and explicitly SILENT past four**, and §89.5
issued a falsifiable prediction for subjects 6-10:

    "coverage and covariance move, accuracy does not."

D3 has eight bodies, so a fold has seven to train on and the prediction is
directly testable for the first time.

PRE-REGISTERED, frozen before running
---------------------------------------
* accuracy (approach RMSE, `on-face %`) FLAT past k = 2;
* distance-to-support and eq.26 covariance STILL MOVING at k = 7.
⛔ If accuracy moves, D2's plateau was a five-body artefact and §89.2 is amended.
**Both outcomes are results.**

READING RULES INHERITED, and they are not optional
----------------------------------------------------
1. ⚑ **Draw the saturation null WITHIN fold** (§89.2).  The POOLED spread is
   dominated by *which body is tested*, not by k -- on D2 it was 10.9 pts pooled
   against 0.95 within fold, and reading the wrong one inverted the conclusion.
2. ⚑ **Report accuracy, coverage and covariance SEPARATELY.**  The prediction is
   about their *divergence*; a single headline cannot test it.
3. ⛔ **Never quote a saturation figure without the worst fold attached** (§89.5)
   -- D2's plateau was four easy bodies near 97 % plus one at 67 %.
4. ⚑ **TWO ARMS.**  `natural` = every take from k bodies (bodies AND volume grow
   together).  `volume_matched` = a fixed take count from k bodies.  Their
   difference is what separates "more people" from "more data" -- §89's
   19-31x figure came from exactly this contrast.
5. ⚑ The draws-per-cell is **4**, not 2: §104.3 was a fresh reminder that a
   RANGE over few draws is a high-variance estimator of a high-variance thing.

⛔ Run on the `invariant` reference arm only (§104): its training-order floor is
**0.000**, and at small k the shipped arm's ±4.4 mm floor would be a large
fraction of the effect being measured.  This is a D3-INTERNAL curve, so the
D2-comparable arm is not needed -- but that also means ⛔ **the k = 4 point here
is NOT head-to-head with D2's k = 4** (different reference construction, different
corpus).  Both are reported; neither is quoted as a corpus difference (§89.5).
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import eval.d1_arrival as A                                          # noqa: E402
import experiments.d3_loso as L                                      # noqa: E402
from experiments.d2_kmp import demo16                                # noqa: E402
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_contact_offset import run as offset_run          # noqa: E402
from experiments.d3_ref_construction import input_sorted_gmr_reference  # noqa: E402
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold   # noqa: E402

OUT = Path("notes/d3/ntrain_curve_n8.json")
KS = (1, 2, 3, 4, 7)
N_DRAW = 4
SEED = 20260825
D2_CURVE = {"1": dict(on_face_pct=88.4, rmse_approach_mm=23.83),
            "2": dict(on_face_pct=91.7, rmse_approach_mm=22.01),
            "3": dict(on_face_pct=91.5, rmse_approach_mm=21.40),
            "4": dict(on_face_pct=91.7, rmse_approach_mm=21.43)}


def main() -> int:
    subs = subjects()
    demos_tr, demos_ex, demos_sc, feats, meta, segs_sc, subj = \
        [], [], [], [], [], [], []
    r_bars = {}
    for s in subs:
        segs, m_ = load_d3(s)
        f = [featurize_take(sg, m) for sg, m in zip(segs, m_)]
        r_bars[s] = A.calibrate_contact_surface(m_)["_r_bar"]
        for k, (sg, m) in enumerate(zip(segs, m_)):
            demos_ex.append(demo16(f[k]))
            demos_tr.append(demo16(f[k])[:, subsample_hold(f[k])[0]])
            demos_sc.append(demo16(f[k], m, contact_inclusive=True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k]); meta.append(m); subj.append(s)
    subj = np.array(subj)
    refs = {s: np.asarray(v, float) for s, v in offset_run()["reference_mm"].items()}
    r_bar = np.mean([r_bars[s] for s in subs], axis=0)
    args = (demos_tr, demos_ex, demos_sc, feats, meta, segs_sc)
    S = sets(meta)
    TR = set(S["train"])
    SC = {i for i in S["score"] if meta[i]["cell"] != "A"}   # §105: bump takes only
    base_kw = dict(L.KMP_KW)
    L.KMP_KW.update(ref_builder=input_sorted_gmr_reference)

    rng = np.random.default_rng(SEED)
    # ⚑ VOLUME-MATCHED BUDGET = the MINIMUM takes any one body contributes, not
    # the median.  With the median (37) the k = 1 cell SILENTLY DROPPED four of
    # eight folds — the bodies with fewer than 37 training takes could not fill
    # the budget, `continue`d, and left `np.mean` averaging an empty slice.  The
    # arm exists to hold volume fixed while bodies vary; a budget that half the
    # bodies cannot meet holds neither fixed and biases the cell toward the four
    # highest-count subjects.  ⛔ Caught by a RuntimeWarning, not by a number
    # looking wrong: k = 1 read 83.5 % on-face against the natural arm's 88.8 on
    # what should be the SAME fits.  **When two arms must agree by construction
    # at an endpoint, check that they do — it is a free degenerate cell.**
    per_body = int(min(len([i for i in TR if subj[i] == s]) for s in subs))
    out = dict(
        test="D3 person curve to k = 7 — §89.5's prediction, tested",
        preregistered=dict(
            accuracy="FLAT past k = 2",
            coverage_and_covariance="STILL MOVING at k = 7",
            falsifier="if accuracy moves, D2's plateau was a five-body artefact",
            null="drawn WITHIN fold (§89.2) — the pooled spread is dominated by "
                 "which body is TESTED",
            n_draws=N_DRAW, ks=list(KS),
            reference_arm="invariant (order floor 0.000, §104) — so the k=4 "
                          "point is NOT head-to-head with D2's k=4",
            volume_matched_budget_takes=per_body),
        d2_curve=D2_CURVE, cells={})

    # ⚑ RESUME + CHECKPOINT.  This job is ~2 h of fits and has been killed once
    # mid-run, losing everything: the artifact was written only at the end.  It
    # now writes after EVERY cell and skips cells already present, so any wall
    # clock budget produces usable output and a restart costs nothing already
    # paid for.  `volume_matched` runs FIRST because the natural arm is done.
    if OUT.exists():
        prev = json.loads(OUT.read_text()).get("cells", {})
        for a, cs in prev.items():
            out["cells"].setdefault(a, {}).update(cs)
        print(f"resuming — already have "
              f"{ {a: sorted(c) for a, c in out['cells'].items()} }", flush=True)

    for arm in ("volume_matched", "natural"):
        out["cells"].setdefault(arm, {})
        for k in KS:
            if str(k) in out["cells"][arm]:
                print(f"{arm:14} k={k}  (already done, skipping)", flush=True)
                continue
            rows = []
            for s in subs:
                others = [o for o in subs if o != s]
                combos = list(itertools.combinations(others, k))
                pick = ([combos[i] for i in rng.choice(len(combos),
                                                       size=min(N_DRAW, len(combos)),
                                                       replace=False)])
                te = np.array([i for i in np.where(subj == s)[0] if i in SC])
                for c in pick:
                    tr = [i for i in TR if subj[i] in c]
                    if arm == "volume_matched":
                        if len(tr) < per_body:      # cannot happen at the min
                            continue
                        if len(tr) > per_body:
                            tr = list(rng.choice(tr, size=per_body, replace=False))
                    f = L._fold(*args, np.array(tr), te, r_bar, refs, subj)
                    w = f["windowed"]["kmp_gated"]
                    rows.append(dict(fold=s, bodies=list(c), n_train=len(tr),
                                     rmse=w["rmse_approach_mm"],
                                     frac=w["frac_err_approach"],
                                     on_face=f["on_face_pct"]["kmp_gated"],
                                     cov=f["cov_median"],
                                     dsup=f["support_dist_median"]))
            # within-fold spread — the null §89.2 says to use
            wf = [np.ptp([r["rmse"] for r in rows if r["fold"] == s])
                  for s in subs if sum(r["fold"] == s for r in rows) > 1]
            wf_of = [np.ptp([r["on_face"] for r in rows if r["fold"] == s])
                     for s in subs if sum(r["fold"] == s for r in rows) > 1]
            cell = dict(
                n_fits=len(rows), n_train_median=int(np.median([r["n_train"] for r in rows])),
                rmse=round(float(np.mean([r["rmse"] for r in rows])), 3),
                frac=round(float(np.mean([r["frac"] for r in rows])), 4),
                on_face=round(float(np.mean([r["on_face"] for r in rows])), 2),
                cov=round(float(np.mean([r["cov"] for r in rows])), 5),
                dsup=round(float(np.mean([r["dsup"] for r in rows])), 6),
                within_fold_spread_rmse=round(float(np.mean(wf)), 3) if wf else None,
                within_fold_spread_on_face=round(float(np.mean(wf_of)), 3) if wf_of else None,
                pooled_spread_on_face=round(float(np.ptp([r["on_face"] for r in rows])), 2),
                per_fold={s: dict(
                    rmse=round(float(np.mean([r["rmse"] for r in rows if r["fold"] == s])), 2),
                    on_face=round(float(np.mean([r["on_face"] for r in rows if r["fold"] == s])), 1))
                    for s in subs})
            out["cells"][arm][str(k)] = cell
            out["status"] = ("PARTIAL — checkpointed after each cell; "
                             "re-run to fill the rest")
            OUT.parent.mkdir(parents=True, exist_ok=True)
            OUT.write_text(json.dumps(out, indent=1))
            print(f"{arm:14} k={k}  n_tr {cell['n_train_median']:3d}  "
                  f"rmse {cell['rmse']:6.2f}  on-face {cell['on_face']:5.2f}  "
                  f"cov {cell['cov']:.5f}  dsup {cell['dsup']:.5f}  "
                  f"| within-fold spread rmse {cell['within_fold_spread_rmse']} "
                  f"on-face {cell['within_fold_spread_on_face']} "
                  f"(pooled {cell['pooled_spread_on_face']})", flush=True)
    L.KMP_KW.clear(); L.KMP_KW.update(base_kw)
    out["status"] = "COMPLETE"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
