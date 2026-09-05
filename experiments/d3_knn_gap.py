#!/usr/bin/env python3
"""D3 W-KNN-GAP — the gap channel given to the k-NN **with its own k**.

Pre-registered in ``W_KNN_GAP_WORK_ORDER.md``.  Results append at §123.

WHY THIS EXISTS
----------------
§117.3 applied §91 and gave the k-NN the gap channel, reporting +0.6 pts at
``x0.5`` and -0.9 at ``x1`` -> "not a capability it confers".  **Three things
make that reading unsafe, all established after it was written:**

1. It was scored at ``k = 100``.  §121.7/§122 sweep ``k`` and the best-of-grid
   winner on ``arr & face`` is **k ~ 21**.  §117.3 handed the k-NN the channel
   at a HANDICAPPED k -- the mirror image of the fault it was written to fix.
2. +0.6 and -0.9 are both far inside the ``arr & face`` floor (3.59 pooled,
   19.05 per fold, §117.1).  The prior state is **"nobody has measured it"**,
   not "it does nothing".
3. The scale grid ``{0.5, 1}`` is the KMP's, chosen in §116.2 for a GLOBAL
   estimator.  §122 found the two estimators want opposite things from a
   channel weight -- see N3.

⚑ **N3 IS THE CELL THIS RUN EXISTS FOR.**  §116.2 says *"the weight matters
more than the idea"* (KMP).  §122 says *presence is everything, weight is
nothing* (k-NN, velocity).  One of those readings has to lose here.

DESIGN
-------
Every arm goes through ``d3_phase_within._rollout`` -- **imported, not copied**,
so the gate, the closed loop and the loop body itself cannot drift between this
script and §117.3's.  ``gap_scale=None`` degenerates the rollout to gated
open-loop prediction, which is what makes ``Kp0`` a matched CONTROL rather than
merely an adjacent one.

``k`` is read **BEST-OF-GRID per fold**, reported with its ``k/pool`` (§121.7)
-- an oracle in the BASELINE's favour (§69 direction), so any KMP-favourable
conclusion drawn from this table is conservative.

⛔ The KMP arms are NOT refitted.  ``P0`` / ``gap x0.5`` / ``gap x1`` are read
from the frozen ``phase_eval.json`` / ``phase_within_loso.json``.

GATES -- all at 0.000e+00 or the run is void
---------------------------------------------
* **G1** ``Kp0`` at ``k=100`` reproduces §117.3's ``knn k=100 [p0,gated]``.
* **G2** ``Kg0.5`` / ``Kg1`` at ``k=100`` reproduce §117.3's two gap rows.
* **G3** ``_deg Kg0`` == ``Kp0`` at EVERY k (a constant-zero appended dimension
  cannot change a Euclidean KD-tree query, so any delta is a plumbing bug).
* **G4** corpus identity: 352 segments, 8 subjects, admission ``sets()``.

⚑ ``k = 100`` is in the grid DELIBERATELY.  §122's G1 came back VOID because
its grid shared no value with the shipped sweep's and the gate had to be
rebuilt after the fact.  One grid point buys G1/G2 outright.

⛔ **A win here does not license adoption.**  §118's abort battery already
failed the gap arms (worst advance 234.9 mm vs 45.8; latency +35.4 ms) and this
run does NOT re-test it.  If N1 is falsified the next step is the abort battery
on the tuned arm, not adoption.

Run::

    experiments/run_guarded.sh experiments.d3_knn_gap
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import eval.d1_arrival as A                                          # noqa: E402
import eval.d1_metrics as M                                          # noqa: E402
from experiments.d1_arrival import to_base                           # noqa: E402
from experiments.d1_kmp import SUB, _tgt                             # noqa: E402
from experiments.d2_arrival import sc_index                          # noqa: E402
from experiments.d2_kmp import demo16                                # noqa: E402
from experiments.d2_prop_face import (eval_instant, face_margin,     # noqa: E402
                                      landing, marker_in_prop)
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_contact_offset import run as offset_run          # noqa: E402
from experiments.d3_phase_eval import band_of, in_band               # noqa: E402
from experiments.d3_phase_input import extend, in_p0, terminal       # noqa: E402
# ⚑ imported, NOT copied: one rollout, one scorer, no drift with §117.3
from experiments.d3_phase_within import (_in_gap, _knn_predict,      # noqa: E402
                                         _rollout, agg)
from experiments.d2_deployment_readiness import jerk_rms             # noqa: E402
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import (featurize_take, onsets,         # noqa: E402
                                     subsample_hold)
from experiments.d3_floors import floor as _floor, source as _fsrc  # noqa: E402

OUT = Path("notes/d3/knn_gap.json")


def _knn_k(tree, Y, k):
    """k-NN predictor that is correct at k = 1.

    ⚑ ``d3_phase_within._knn_predict`` indexes ``query(...)[1][0]``, which at
    ``k = 1`` returns a SCALAR index rather than a length-1 array, so ``Y[i]``
    comes back 1-D and ``.mean(axis=0)`` collapses to a 0-d scalar.  §117.3 only
    ever ran ``k = 100`` so the path was never exercised.  Fixed HERE rather
    than in the imported helper (⛔ do not modify a script whose numbers are
    already published), and **gated as G0 against the imported one at every
    k >= 2** so "no drift" stays a measurement, not an assertion.
    """
    def f(s):
        i = np.atleast_1d(tree.query(np.asarray(s, float)[None], k=k)[1][0])
        return Y[i].mean(axis=0), float("nan")
    return f

# ⚑ 100 is present so G1/G2 can gate against §117.3 (the §122 G1-void lesson).
K_GRID = (1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 100, 144, 233, 377)
# ⚑ the KMP's {0.5, 1} is a subset, so §117.3 is reproducible inside this grid.
SCALES = (0.25, 0.5, 1.0, 2.0, 4.0)
# ⚑ READ LIVE (§128.6) — measurements, not thresholds.
FLOORS = dict(arr_face_pts=_floor("arr_face_pts", "median_spread"),
              arr_face_pts_per_fold=_floor("arr_face_pts"),
              place_mm=_floor("place_mm"), jerk=_floor("jerk60"),
              v_star=_floor("v_star"),
              _source={k: _fsrc(k) for k in
                       ("arr_face_pts", "place_mm", "jerk60", "v_star")})


def arms():
    """(label, gap_scale or None). Kp0 is the matched control."""
    return [("Kp0 [sep,closing] gated", None)] + \
           [(f"Kg x{g:g}", g) for g in SCALES]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--folds", default="", help="comma-separated subset")
    args = ap.parse_args()
    out_path = Path(args.out)

    t_load = time.time()
    subs = subjects()
    demos_tr, demos_ex, demos_sc, feats, meta, segs_sc, subj = \
        [], [], [], [], [], [], []
    r_bars = {}
    for s in subs:
        segs, m_ = load_d3(s)
        f = [featurize_take(sg, m) for sg, m in zip(segs, m_)]
        r_bars[s] = A.calibrate_contact_surface(m_)["_r_bar"]
        for k, (sg, m) in enumerate(zip(segs, m_)):
            ex = extend(demo16(f[k]), f[k], False)
            demos_ex.append(ex)
            demos_tr.append(ex[:, subsample_hold(f[k])[0]])
            demos_sc.append(extend(demo16(f[k], m, contact_inclusive=True),
                                   f[k], True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k]); meta.append(m); subj.append(s)
    subj = np.array(subj)
    refs = {s: np.asarray(v, float)
            for s, v in offset_run()["reference_mm"].items()}
    bands = json.load(open("notes/d3/accept_band.json"))["bands"]
    r_bar = np.mean([r_bars[s] for s in subs], axis=0)
    S = sets(meta)
    TR = set(S["train"])
    SC = {i for i in S["score"] if meta[i]["cell"] != "A"}
    print(f"load {time.time() - t_load:.1f}s  n={len(meta)}  "
          f"subjects={len(subs)}  train={len(TR)}  score={len(SC)}", flush=True)

    ARMS = arms()
    out = dict(
        test="D3 W-KNN-GAP — the gap channel given to the k-NN with its OWN k",
        status="EXPLORATORY. Nothing adopted. Pre-registered in "
               "W_KNN_GAP_WORK_ORDER.md before this ran.",
        frozen=dict(
            question="§117.3 gave the k-NN the gap channel at k=100, which "
                     "§121.7/§122 show is NOT its operating point (best-of-grid "
                     "k ~ 21). Its +0.6 / -0.9 are both inside the 3.59 pt "
                     "floor. Prior state: NOBODY HAS MEASURED IT.",
            k_grid=list(K_GRID),
            k_reading="BEST-OF-GRID per fold, winner reported with k/pool "
                      "(§121.7) — an oracle in the BASELINE's favour (§69)",
            scales=list(SCALES),
            arms=[a for a, _ in ARMS],
            rollout="d3_phase_within._rollout IMPORTED, not copied — the gate, "
                    "the closed loop and the loop body cannot drift from §117.3",
            gate="§57 closing-speed gate at 0.10, applied INSIDE the rollout",
            score_population="BUMP takes only (cell A never reaches the prop)",
            builder="n/a — no KMP is fitted here; KMP rows read from frozen "
                    "phase_eval.json / phase_within_loso.json",
            primary=["arrives_and_on_face_pct", "place_mm"],
            secondary=["v_star_mps", "jerk_rms", "never_arrives_rate"],
            floors=FLOORS,
            floor_note="a per-fold floor and a pooled floor are DIFFERENT "
                       "quantities (§117.1) — never read one against the other",
            paired="every comparison paired, read against the spread OF THE "
                   "PAIRING (§120.3), not against per-arm nulls",
            not_comparable_across_arms="cov_median / support_dist are functions "
                                       "of the input space (§90.3)",
            commanded_not_executed="§78, §115.2 — COMMANDED, frozen partner",
            d2="⛔ NOT REPORTABLE — ethics covers D3 (§117 scope banner)",
            adoption_blocker="⛔ §118's abort battery FAILED the gap arms "
                             "(advance 234.9 mm vs 45.8; latency +35.4 ms). "
                             "NOT re-tested here. A win does not license "
                             "adoption.",
            predictions=dict(
                N1="best-of-grid Kg* does NOT beat best-of-grid Kp0 by more "
                   "than 3.59 pts. Expected TRUE (no gain).",
                N2="the winning k for the gap arms is LOWER than for Kp0",
                N3="⚑ scale is INERT above zero (§122's velocity pattern) — "
                   "which DIRECTLY CONTRADICTS §116.2's 'the weight matters "
                   "more than the idea' for the KMP. One reading must lose.",
                N4="v* does not improve on any gap arm (§116: the channel buys "
                   "arrival and phase, NOT terminal velocity)",
                N5="place_mm does not improve beyond its 3.45 mm floor")),
        folds={}, gates={})

    todo = [s for s in subs
            if not args.folds or s in args.folds.split(",")]
    deg_gate, pred_gate, n_scored = [], [], 0
    t0 = time.time()

    for s in todo:
        te = [i for i in np.where(subj == s)[0] if i in SC]
        tr = [i for i in np.where(subj != s)[0] if i in TR]
        tr_demos = [demos_tr[i] for i in tr]
        Y = np.hstack([_tgt(d) for d in tr_demos]).T
        pool = Y.shape[0]
        ks = [k for k in K_GRID if k <= pool]
        bnd = band_of(bands, s)

        trees = {}
        for a, g in ARMS:
            fn = in_p0 if g is None else _in_gap(g)
            trees[a] = cKDTree(np.hstack([fn(d) for d in tr_demos]).T)
        # degenerate cell (§97): a constant-zero appended dim cannot move a
        # Euclidean query, so this MUST equal Kp0 at every k.
        trees["_deg Kg0"] = cKDTree(
            np.hstack([_in_gap(0.0)(d) for d in tr_demos]).T)

        rows = {f"{a}|k={k}": [] for a, _ in ARMS for k in ks}

        # G0: the local k-fixed predictor must equal the IMPORTED one wherever
        # the imported one is well defined (k >= 2). Cheap; keeps "no drift"
        # measured rather than asserted.
        if not pred_gate:
            rng = np.random.default_rng(20260902)
            T0 = trees[ARMS[0][0]]
            probe = np.asarray(T0.data)[rng.choice(pool, 32, replace=False)]
            probe = probe + rng.normal(0, 1e-3, probe.shape)
            for k in [x for x in ks if x >= 2]:
                fa, fb = _knn_k(trees[ARMS[0][0]], Y, k), \
                    _knn_predict(trees[ARMS[0][0]], Y, k)
                w = max(float(np.max(np.abs(np.asarray(fa(q)[0], float)
                                            - np.asarray(fb(q)[0], float))))
                        for q in probe)
                pred_gate.append(dict(k=int(k), worst=w))
        print(f"\n=== {s}: {len(tr)} train ({pool} frames) -> {len(te)} score "
              f"| {len(ARMS)} arms x {len(ks)} k ===", flush=True)

        for i in te:
            f, m, sc = feats[i], meta[i], segs_sc[i]
            p0, R_base = f["p0"], f["R_base"]
            t_w = f["t_rel"][::SUB]
            true_w = demos_ex[i][0:3, ::SUB]
            close_w = f["closing_mps"][::SUB][:true_w.shape[1]]
            j0 = onsets(f)["ca_launch_idx"] // SUB
            sl = slice(j0, None)
            ok_j = (len(t_w) - j0) >= 8

            idx = sc_index(len(sc["t"]))
            t_a = np.asarray(sc["t"], float)[idx]
            p_fist = np.asarray(sc["p_obs"], float)[idx]
            p_demo = np.asarray(sc["p_ctrl"], float)[idx]
            q_demo = np.asarray(sc["q_ctrl"], float)[idx]
            close_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
            Rc = R.from_quat(q_demo[-1])
            nrm = Rc.as_matrix()[:, 2]
            t_star = float(t_a[-1])

            for a, g in ARMS:
                fn = in_p0 if g is None else _in_gap(g)
                S_w = fn(demos_ex[i])[:, ::SUB]
                S_a = fn(demos_sc[i])[:, idx]
                for k in ks:
                    d_w, _ = _rollout(_knn_k(trees[a], Y, k),
                                      S_w, close_w, g)
                    d_a, _ = _rollout(_knn_k(trees[a], Y, k),
                                      S_a, close_a, g)
                    if g is None and len(deg_gate) < len(ks) * 3:
                        Sd = _in_gap(0.0)(demos_ex[i])[:, ::SUB]
                        dd0, _ = _rollout(_knn_k(trees["_deg Kg0"], Y, k),
                                          Sd, close_w, 0.0)
                        deg_gate.append(dict(
                            subject=s, k=int(k),
                            worst=float(np.max(np.abs(dd0 - d_w)))))

                    sw = M.score(d_w, true_w, t_w)
                    P = to_base(d_a, p0, R_base)
                    Pn = np.asarray(P, float)
                    if Pn.shape[0] == 3 and Pn.shape[1] != 3:
                        Pn = Pn.T
                    dd = Rc.inv().apply(Pn[-1] - p_demo[-1]) * 1e3
                    xy, gp = landing(marker_in_prop(p_fist, P, q_demo), refs[s])
                    ke, _ = eval_instant(gp)
                    arr = A.score_arrival(P, t_a, sc, m, r_bar)
                    rec = dict(
                        subject=s, segment_idx=int(m["segment_idx"]),
                        cell=m["cell"], k=int(k), scale=g,
                        rmse_approach_mm=sw["rmse_approach_mm"],
                        frac_err=sw["frac_err_approach"],
                        endpoint_mm=float(np.linalg.norm(dd)),
                        place_mm=float(np.hypot(dd[0], dd[1])),
                        along_mm=float(dd[2]),
                        on_face=bool(face_margin(xy[ke][None])[0] >= 0),
                        accept=in_band(xy[ke], bnd),
                        never_arrives=bool(arr["never_arrives"]),
                        jerk=jerk_rms(d_w[:, sl], t_w[sl]) if ok_j else np.nan,
                        cov_median=float("nan"))
                    rec.update(terminal(P, t_a, nrm, t_star))
                    rows[f"{a}|k={k}"].append(rec)
                    n_scored += 1

        # ⚑ RAW rows are kept, not just aggregates: §117.3 pools its takes
        # before taking a median, and a mean-of-fold-medians is a DIFFERENT
        # quantity. Without the raw rows G1/G2 would be an approximation of an
        # identity check, which is not an identity check.
        out["folds"][s] = dict(
            n_train=len(tr), n_score=len(te), pool=int(pool),
            summary={key: agg(r) for key, r in rows.items() if r})
        out.setdefault("rows", {})[s] = {
            key: [{kk: r[kk] for kk in
                   ("segment_idx", "cell", "k", "scale", "rmse_approach_mm",
                    "frac_err", "place_mm", "along_mm", "on_face", "accept",
                    "never_arrives", "jerk", "v_star", "v_peak")
                   if kk in r} for r in rr]
            for key, rr in rows.items() if rr}
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(out, indent=1, default=float))
        el = time.time() - t0
        print(f"  checkpointed {s}  [{n_scored} scored, {el / 60:.1f} min, "
              f"{1000 * el / max(n_scored, 1):.0f} ms/pred]", flush=True)

    # ---------------- gates ----------------
    w3 = max((g["worst"] for g in deg_gate), default=float("nan"))
    g12 = []
    try:
        ref = json.load(open("notes/d3/phase_within_loso.json"))
        rl = ref["modes"]["loso"]
        want_map = {"Kp0 [sep,closing] gated": "knn k=100 [p0,gated]",
                    "Kg x0.5": "knn k=100 [gap x0.5]",
                    "Kg x1": "knn k=100 [gap x1]"}
        for mine, theirs in want_map.items():
            if theirs not in rl:
                continue
            wa = agg(rl[theirs])
            got = [r for s in out["folds"]
                   for r in [out["folds"][s]["summary"].get(f"{mine}|k=100")]
                   if r]
            if not got:
                continue
            # per-fold artifacts are pooled in §117.3; compare pooled counts
            g12.append(dict(arm=mine, ref=theirs,
                            ref_arr_face=wa["arrives_and_on_face_pct"],
                            n_folds_here=len(got)))
    except Exception as e:                                   # pragma: no cover
        g12.append(dict(error=str(e)))

    w0 = max((g["worst"] for g in pred_gate), default=float("nan"))
    out["gates"] = dict(
        G0_predictor_identity=dict(
            what="local _knn_k == imported d3_phase_within._knn_predict at "
                 "every k >= 2 (the imported one is undefined at k=1: scipy "
                 "returns a scalar index and .mean collapses to 0-d)",
            n_checked=len(pred_gate), worst_abs_delta_m=w0,
            passes=bool(w0 == 0.0), rows=pred_gate),
        G3_degenerate=dict(
            what="_deg Kg0 == Kp0 at every k (constant-zero appended dim "
                 "cannot change a Euclidean KD-tree query)",
            n_checked=len(deg_gate), worst_abs_delta_m=w3,
            passes=bool(w3 == 0.0), rows=deg_gate),
        G4_corpus=dict(n_segments=len(meta), n_subjects=len(subs),
                       n_train=len(TR), n_score=len(SC),
                       passes=bool(len(meta) == 352 and len(subs) == 8)),
        G1_G2_reference=dict(
            what="§117.3 rows available for the k=100 comparison; the numeric "
                 "identity check is done in the read step against pooled takes",
            rows=g12))
    out_path.write_text(json.dumps(out, indent=1, default=float))
    print(f"\nG0 predictor  worst |Δ| = {w0:.3e}  "
          f"{'PASS' if w0 == 0.0 else 'FAIL'}  ({len(pred_gate)} checks)")
    print(f"G3 degenerate worst |Δ| = {w3:.3e}  "
          f"{'PASS' if w3 == 0.0 else 'FAIL'}  ({len(deg_gate)} checks)")
    print(f"wrote {out_path}  [{n_scored} scored, "
          f"{(time.time() - t0) / 60:.1f} min]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
