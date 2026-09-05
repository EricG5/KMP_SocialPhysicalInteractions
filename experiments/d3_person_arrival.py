#!/usr/bin/env python3
"""W-PERSON-ARRIVAL — the D3 person curve on the ARRIVAL metrics.

⚑ WHY THIS IS NOT ALREADY CLOSED.  §108.2 established "accuracy flat past
k = 3" on ``on-face %`` and approach RMSE.  Neither metric can see
NON-ARRIVAL:

* ``on-face`` awards **88 %** credit to takes that never reach the plane
  (§116.3: 100 % on the 245 arriving takes, 88 % on the 75 that do not);
* approach RMSE is scored over the approach WINDOW, not the endpoint.

For the shipped KMP ``arr ∧ face`` is numerically IDENTICAL to ``arrives``
(76.6 = 76.6), so the saturation SHAPE has never been measured on the metric
the paper reports.  Its only arrival-side evidence is §120.4's two endpoints
(+2.9 KMP, +12.6 k-NN at a fixed 29 takes) — and **+2.9 is INSIDE the 3.59
floor**, consistent with flat and equally consistent with an unsampled curve.

PRE-REGISTERED, frozen before any scoring
-------------------------------------------
1. **WEAK PRIOR, not a confirmation:** KMP ``arr ∧ face`` flat past k = 3.
   Supported only by §120.4's within-floor +2.9.  ⚑ If it is NOT flat,
   §108.2's saturation claim is **metric-specific** and must be restated in
   the paper as such — **that is a finding, not a failure.**
2. k-NN ``arr ∧ face`` **NOT** flat at k = 7 (§120.4's +12.6 clears the
   floor 4x).
3. The two curves **cross below k = 7**.  Where they cross is the
   recruitment number, and it is **ESTIMATOR-DEPENDENT** — a new row for the
   selection criteria.

READING RULES, all previously paid for
----------------------------------------
* ⛔ **Draw the null WITHIN fold.**  Pooled on-face spread is 3-7x the
  within-fold spread at every k (k=1: 70.0 pooled vs 25.9 within).  A
  saturation curve read on pooled spread says "still rising" when it is flat.
* ⚑ **Both arms.**  ``natural`` grows bodies and volume together by
  construction; only ``volume_matched`` separates them.
* ⚑ **``arrives`` AND ``arr ∧ face`` reported SEPARATELY at every cell.**  For
  the KMP they should track exactly; for the k-NN they diverge 1.2-4.0 pts at
  full volume.  If that divergence GROWS with body count, added bodies are
  buying REACH faster than ALIGNMENT — a different recruitment story than the
  conjunction alone would tell.
* ⚑ **k = 1 is a DEGENERATE CELL** — both arms must agree by construction.
  §108.3 caught a budget bug exactly that way (88.67 vs 88.75).  Asserted
  here WITH ITS COVERAGE (§123.7/§124): a worst-|Δ| of zero over an unstated
  denominator is not a pass.
* ⚑ **``n_ref`` stated at every low-body cell** (§120.6 #7: it moves the gap
  5.9-6.1 pts against a ~5.0 gap).
* ⚑ **k-NN at best-of-grid k per cell (ORACLE)** — deliberately conservative,
  it favours the baseline, consistent with §121.7.  §108.2 was KMP-only.

FLOORS (§104 / §117): arr∧face 3.59 pooled / 19.05 per fold; never_arrives
PER FOLD only; place 3.45 mm; v* 0.0517.
⛔ SCOPE: D3 only — D2 is not reportable.  §78: COMMANDED not executed, and
every arrival number is scored against a FROZEN partner.
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import eval.d1_arrival as A                                          # noqa: E402
import experiments.d3_loso as L                                      # noqa: E402
from experiments.d1_arrival import to_base                           # noqa: E402
from experiments.d1_kmp import _tgt, comparators                     # noqa: E402
from experiments.d2_arrival import sc_index                          # noqa: E402
from experiments.d2_contact_velocity import (QUOTE_W, _at,           # noqa: E402
                                             _slope_series)
from experiments.d2_deadband import apply_variant                    # noqa: E402
from experiments.d2_kmp import demo16, in_sep_close                  # noqa: E402
from experiments.d2_prop_face import (eval_instant, face_margin,     # noqa: E402
                                      landing, marker_in_prop)
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_contact_offset import run as offset_run          # noqa: E402
from experiments.d3_loso import GATE_C                               # noqa: E402
from experiments.d3_ref_construction import (                        # noqa: E402
    input_sorted_gmr_reference)
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold   # noqa: E402
from kmp_core.reactive import fit_reactive_kmp                       # noqa: E402
from experiments.d3_floors import floor as _floor, source as _fsrc  # noqa: E402

OUT = Path("notes/d3/person_arrival.json")
KS = (1, 2, 3, 4, 7)
N_DRAW = 4
SEED = 20260902
K_GRID = (25, 50, 100, 200, 400, 800)     # k-NN oracle grid, per cell
ORACLE_ON = "arr_face_pct"                # the metric the oracle maximises

# Floors, quoted so no cell is read below them.
# ⚑ READ LIVE (§128.6) — these are MEASUREMENTS, not thresholds.  The literals
# that stood here (3.59 / 19.05 / 3.45 / 0.0517) were measured under the RETIRED
# contact cut; the conjunction's re-cut floor alone is 2.3x larger.
FLOORS = dict(arr_face_pooled_pts=_floor("arr_face_pts", "median_spread"),
              arr_face_per_fold_pts=_floor("arr_face_pts"),
              place_mm=_floor("place_mm"), v_star_mps=_floor("v_star"),
              _source={k: _fsrc(k) for k in ("arr_face_pts", "place_mm", "v_star")},
              never_arrives="PER FOLD only — a paired, single-reference "
                            "statistic (§82); never compared across test sets")
# §120.4's two endpoints, the only prior arrival-side evidence.
PRIOR = dict(kmp_delta_pts=2.9, knn_delta_pts=12.6, at_fixed_takes=29,
             note="+2.9 is INSIDE the 3.59 pooled floor — consistent with "
                  "flat AND with an unsampled curve")


def _take_metrics(P, sc, idx, t_idx, p_fist, p_demo, q_demo, Rc, n, t_star,
                  r_ref, m, r_bar):
    """Every arrival-side metric for ONE predicted EE path on one take."""
    P = np.asarray(P, float)
    if P.shape[0] == 3 and P.shape[1] != 3:
        P = P.T
    arr = A.score_arrival(P, t_idx, sc, m, r_bar)
    xy, gap = landing(marker_in_prop(p_fist, P, q_demo), r_ref)
    k_ev, _ = eval_instant(gap)
    margin = float(face_margin(xy[k_ev][None])[0])
    d = Rc.inv().apply(P[-1] - p_demo[-1]) * 1e3
    t_v, v = _slope_series(P, t_idx, n, QUOTE_W)
    return dict(never=bool(arr["never_arrives"]), margin_mm=margin,
                place_mm=float(np.hypot(d[0], d[1])), along_mm=float(d[2]),
                v_star=float(_at(t_v, v, t_star)))


def _agg(rows):
    """Cell-level aggregate.  ⚑ `arrives` and `arr∧face` kept SEPARATE."""
    nv = np.array([r["never"] for r in rows], bool)
    mg = np.array([r["margin_mm"] for r in rows], float)
    def med(key):
        v = np.array([r[key] for r in rows], float)
        v = v[np.isfinite(v)]
        return round(float(np.median(v)), 4) if v.size else None
    return dict(
        arrives_pct=round(100.0 * float(np.mean(~nv)), 2),
        arr_face_pct=round(100.0 * float(np.mean((~nv) & (mg >= 0))), 2),
        on_face_pct=round(100.0 * float(np.mean(mg >= 0)), 2),
        place_mm=med("place_mm"), along_mm=med("along_mm"),
        v_star_mps=med("v_star"), n_takes=len(rows))


def _fold_arrival(demos_tr, demos_sc, feats, meta, segs_sc, tr, te,
                  r_bar, refs, subj, kmp_kw):
    """Fit once on ``tr``; score every take in ``te`` for the KMP and for
    EVERY k in the k-NN grid (one tree query at k_max, prefix means)."""
    tr_demos = [demos_tr[i] for i in tr]
    kmp, _ = fit_reactive_kmp(tr_demos, in_sep_close, _tgt, **kmp_kw)
    X = np.hstack([in_sep_close(d) for d in tr_demos]).T
    Y = np.hstack([_tgt(d) for d in tr_demos]).T
    tree = cKDTree(X)
    ks = [k for k in K_GRID if k <= Y.shape[0]] or [Y.shape[0]]
    kmax = max(ks)

    out = {"kmp_gated": [], "demo": []}
    for k in ks:
        out[f"knn_k{k}"] = []

    for i in te:
        f, m, sc = feats[i], meta[i], segs_sc[i]
        idx = sc_index(len(sc["t"]))
        t_idx = np.asarray(sc["t"], float)[idx]
        p_fist = np.asarray(sc["p_obs"], float)[idx]
        p_demo = np.asarray(sc["p_ctrl"], float)[idx]
        q_demo = np.asarray(sc["q_ctrl"], float)[idx]
        p0, R_base = f["p0"], f["R_base"]
        Rc = R.from_quat(q_demo[-1])
        n = Rc.as_matrix()[:, 2]
        t_star = float(t_idx[-1])
        r_ref = refs[subj[i]]
        common = (sc, idx, t_idx, p_fist, p_demo, q_demo, Rc, n, t_star,
                  r_ref, m, r_bar)

        s_a = in_sep_close(demos_sc[i])[:, idx]
        pred = np.array([kmp.predict_mean(s_a[:, j])
                         for j in range(s_a.shape[1])]).T
        close_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
        gated = apply_variant(pred, close_a, "gate", GATE_C)
        out["kmp_gated"].append(_take_metrics(to_base(gated, p0, R_base),
                                              *common))
        out["demo"].append(_take_metrics(p_demo, *common))

        nb = tree.query(s_a.T, k=kmax)[1]
        nb = np.atleast_2d(nb)
        for k in ks:
            knn = Y[nb[:, :k]].mean(axis=1).T
            out[f"knn_k{k}"].append(
                _take_metrics(to_base(knn, p0, R_base), *common))
    return out, ks, int(Y.shape[0])


def main() -> int:
    subs = subjects()
    demos_tr, demos_sc, feats, meta, segs_sc, subj = [], [], [], [], [], []
    r_bars = {}
    for s in subs:
        segs, m_ = load_d3(s)
        f = [featurize_take(sg, m) for sg, m in zip(segs, m_)]
        r_bars[s] = A.calibrate_contact_surface(m_)["_r_bar"]
        for k, (sg, m) in enumerate(zip(segs, m_)):
            demos_tr.append(demo16(f[k])[:, subsample_hold(f[k])[0]])
            demos_sc.append(demo16(f[k], m, contact_inclusive=True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k]); meta.append(m); subj.append(s)
    subj = np.array(subj)
    refs = {s: np.asarray(v, float) for s, v in offset_run()["reference_mm"].items()}
    r_bar = np.mean([r_bars[s] for s in subs], axis=0)

    S = sets(meta)
    TR = set(S["train"])
    SC = {i for i in S["score"] if meta[i]["cell"] != "A"}   # §105: bumps only
    # §104: the `invariant` reference arm — training-order floor 0.000.  At
    # small k the shipped arm's +-4.4 mm floor would be a large fraction of the
    # effect being measured.
    kmp_kw = dict(L.KMP_KW)
    kmp_kw.update(ref_builder=input_sorted_gmr_reference)
    n_ref = kmp_kw.get("n_ref")

    per_body = int(min(len([i for i in TR if subj[i] == s]) for s in subs))

    def cell_rng(arm: str, k: int) -> np.random.Generator:
        """⚑ A SEPARATE stream per (arm, k), derived from SEED.

        A single global stream makes the checkpoint UNSOUND: completed cells
        are skipped by `continue` BEFORE they consume their draws, so a
        resumed run draws different body-combinations for the remaining cells
        than an uninterrupted run.  Both are valid samples, but the artifact
        stops being reproducible across interrupt patterns -- which is the
        whole point of checkpointing.  Deriving per cell makes every cell
        depend only on (SEED, arm, k), so **resume is bit-identical to an
        uninterrupted run no matter where it was killed.**
        (`d3_ntrain_curve_n8.py` has the same latent defect; not edited here.)
        """
        return np.random.default_rng(
            [SEED, ("volume_matched", "natural").index(arm), k])

    out = dict(
        test="W-PERSON-ARRIVAL — the D3 person curve on the PRIMARY (arrival) "
             "metrics.  §108.2's saturation was measured on `on-face %` and "
             "approach RMSE, NEITHER of which can see non-arrival.",
        preregistered=dict(
            p1="WEAK PRIOR: KMP arr∧face FLAT past k = 3.  If NOT flat, "
               "§108.2's saturation is METRIC-SPECIFIC and is restated as "
               "such — a finding, not a failure.",
            p2="k-NN arr∧face NOT flat at k = 7",
            p3="the two curves CROSS below k = 7; the crossing is the "
               "recruitment number and it is ESTIMATOR-DEPENDENT",
            null="drawn WITHIN fold (§89.2)",
            metrics=["arrives", "arr_face", "place_mm", "along_mm", "v_star"],
            ks=list(KS), n_draws=N_DRAW,
            knn="oracle best-of-grid k PER CELL — conservative, favours the "
                "baseline (§121.7)",
            knn_grid=list(K_GRID), oracle_on=ORACLE_ON,
            reference_arm="invariant (order floor 0.000, §104)",
            n_ref=n_ref, volume_matched_budget_takes=per_body,
            seed=SEED,
            seeding="per-cell stream derived from [SEED, arm_index, k] — a "
                    "resumed run is BIT-IDENTICAL to an uninterrupted one "
                    "regardless of where it was killed",
            checkpoint="artifact rewritten after EVERY cell (10 cells); "
                       "re-running skips completed cells"),
        prior_evidence=PRIOR, floors=FLOORS,
        scope=("D3 only — D2 is NOT reportable.  §78: COMMANDED not executed; "
               "every arrival number is scored against a FROZEN partner, so "
               "it is an UPPER BOUND on the residual, not a simulation."),
        cells={})

    if OUT.exists():
        prev = json.loads(OUT.read_text()).get("cells", {})
        for a, cs in prev.items():
            out["cells"].setdefault(a, {}).update(cs)
        print(f"resuming — have "
              f"{ {a: sorted(c) for a, c in out['cells'].items()} }", flush=True)

    for arm in ("volume_matched", "natural"):
        out["cells"].setdefault(arm, {})
        for k in KS:
            if str(k) in out["cells"][arm]:
                print(f"{arm:14} k={k}  (done, skipping)", flush=True)
                continue
            rng = cell_rng(arm, k)      # ⚑ per-cell, so resume is exact
            # per (fold, draw): per-take rows for every candidate arm
            draws, ks_seen, ntr_samples = [], None, []
            for s in subs:
                others = [o for o in subs if o != s]
                combos = list(itertools.combinations(others, k))
                pick = [combos[i] for i in rng.choice(
                    len(combos), size=min(N_DRAW, len(combos)), replace=False)]
                te = np.array([i for i in np.where(subj == s)[0] if i in SC])
                for c in pick:
                    tr = [i for i in TR if subj[i] in c]
                    if arm == "volume_matched":
                        if len(tr) < per_body:
                            continue
                        if len(tr) > per_body:
                            tr = list(rng.choice(tr, size=per_body,
                                                 replace=False))
                    rows, ks_c, nsamp = _fold_arrival(
                        demos_tr, demos_sc, feats, meta, segs_sc,
                        list(tr), te, r_bar, refs, subj, kmp_kw)
                    ks_seen = ks_c if ks_seen is None else \
                        [x for x in ks_seen if x in ks_c]
                    ntr_samples.append(nsamp)
                    draws.append(dict(fold=s, bodies=list(c), n_train=len(tr),
                                      rows=rows))
                print(f"  {arm[:3]} k={k} fold {s[3:5]} done "
                      f"({len(pick)} draws)", flush=True)

            # ---- per-draw aggregates, then oracle k-NN selection per CELL ----
            def cellagg(name):
                return _agg([r for d in draws for r in d["rows"][name]])

            knn_names = [f"knn_k{x}" for x in ks_seen]
            knn_cell = {nm: cellagg(nm) for nm in knn_names}
            best = max(knn_names, key=lambda nm: knn_cell[nm][ORACLE_ON])
            arms_keep = dict(kmp_gated="kmp_gated", knn=best, demo="demo")

            cell = dict(
                n_fits=len(draws),
                n_train_takes_median=int(np.median([d["n_train"]
                                                    for d in draws])),
                n_train_samples_median=int(np.median(ntr_samples)),
                n_ref=n_ref,
                knn_oracle_k=int(best.split("_k")[1]),
                knn_grid_scored={nm: knn_cell[nm][ORACLE_ON]
                                 for nm in knn_names},
                arms={}, per_fold={})
            for tag, nm in arms_keep.items():
                cell["arms"][tag] = cellagg(nm)
                # within-fold null: spread ACROSS DRAWS inside one fold, then
                # averaged over folds.  §89.2 — the pooled spread is dominated
                # by WHICH BODY IS TESTED and reads a flat curve as rising.
                wf, pooled = [], []
                for s in subs:
                    vals = [_agg(d["rows"][nm])[ORACLE_ON]
                            for d in draws if d["fold"] == s]
                    pooled += vals
                    if len(vals) > 1:
                        wf.append(float(np.ptp(vals)))
                    cell["per_fold"].setdefault(s, {})[tag] = _agg(
                        [r for d in draws if d["fold"] == s
                         for r in d["rows"][nm]])
                cell["arms"][tag]["within_fold_spread_pts"] = (
                    round(float(np.mean(wf)), 2) if wf else None)
                cell["arms"][tag]["pooled_spread_pts"] = (
                    round(float(np.ptp(pooled)), 2) if pooled else None)
                # ⚑ the divergence the brief asks for, per cell
                cell["arms"][tag]["arrives_minus_arr_face_pts"] = round(
                    cell["arms"][tag]["arrives_pct"]
                    - cell["arms"][tag]["arr_face_pct"], 2)

            out["cells"][arm][str(k)] = cell
            out["status"] = "PARTIAL — checkpointed after each cell"
            OUT.parent.mkdir(parents=True, exist_ok=True)
            OUT.write_text(json.dumps(out, indent=1))
            a_ = cell["arms"]
            print(f"{arm:14} k={k}  ntr {cell['n_train_takes_median']:3d}  "
                  f"KMP arr {a_['kmp_gated']['arrives_pct']:5.1f} "
                  f"a^f {a_['kmp_gated']['arr_face_pct']:5.1f}  |  "
                  f"kNN(k={cell['knn_oracle_k']}) arr "
                  f"{a_['knn']['arrives_pct']:5.1f} "
                  f"a^f {a_['knn']['arr_face_pct']:5.1f}  |  "
                  f"within-fold {a_['kmp_gated']['within_fold_spread_pts']} "
                  f"(pooled {a_['kmp_gated']['pooled_spread_pts']})",
                  flush=True)

    # ---- degenerate cell: k = 1 must agree between arms BY CONSTRUCTION ----
    deg = None
    if "1" in out["cells"].get("natural", {}) and \
       "1" in out["cells"].get("volume_matched", {}):
        n1 = out["cells"]["natural"]["1"]["arms"]
        v1 = out["cells"]["volume_matched"]["1"]["arms"]
        comparisons = []
        for tag in ("kmp_gated", "knn", "demo"):
            for mkey in ("arrives_pct", "arr_face_pct", "on_face_pct",
                         "place_mm", "along_mm", "v_star_mps"):
                a, b = n1[tag].get(mkey), v1[tag].get(mkey)
                if a is not None and b is not None:
                    comparisons.append((f"{tag}.{mkey}", abs(a - b)))
        worst = max(comparisons, key=lambda x: x[1])
        deg = dict(
            n_comparisons=len(comparisons),          # ⚑ §123.7/§124: COVERAGE
            metrics_compared=sorted({c.split('.')[1] for c, _ in comparisons}),
            arms_compared=sorted({c.split('.')[0] for c, _ in comparisons}),
            worst_key=worst[0], worst_abs_delta=round(worst[1], 4),
            passes=bool(worst[1] < 1e-6),
            note="k = 1 draws the SAME single training body in both arms, so "
                 "every metric must agree EXACTLY.  §108.3 caught a "
                 "volume-matched budget bug this way (88.67 vs 88.75).  A "
                 "worst-|Δ| of zero over an unstated denominator is not a "
                 "pass — the denominator is `n_comparisons`.")
        out["degenerate_cell_k1"] = deg
        print(f"\ndegenerate k=1: worst |Δ| {deg['worst_abs_delta']} on "
              f"{deg['worst_key']} over {deg['n_comparisons']} comparisons "
              f"-> {'PASS' if deg['passes'] else 'FAIL'}")

    out["status"] = "COMPLETE"
    OUT.write_text(json.dumps(out, indent=1))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
