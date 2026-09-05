#!/usr/bin/env python3
"""D3 W-K — the k frontier: smoothness AND terminal velocity at matched accuracy.

PRE-REGISTERED (2026-08-31).  Predictions, floors and branch rules are written
below BEFORE the run.  ⛔ No bar moves after a frontier is seen (§117.6).

⛔ SCOPE: D3 ONLY.  Ethics covers D3; no D2 arm, no D2 column, not internally
either (§117's banner).  Where a D2 result is the reason a question is asked,
the *question* is cited, never the number.

⚑ THIS REOPENS NOTHING §117 CLOSED.  ``P0 [sep, closing]`` remains the shipped
input regardless of every outcome here.  This run decides what may be WRITTEN
about the frontier.

THE TWO QUESTIONS
=================
1. **Smoothness.**  §117.3 reports the KMP ~1.7x smoother than ``knn k=100``
   (329 vs 575) and that is currently the estimator's load-bearing
   justification.  ⚑ **`k` was never swept on D3.**  A large `k` smooths by
   regressing toward the global mean, so **comparing at equal `k` rewards the
   KMP by construction** — the comparison is only readable on the
   accuracy-matched frontier.

2. ⚑ **Terminal velocity, and this one was added late.**  ``knn k=100`` reaches
   ``v* = 0.062`` against the KMP's ``0.020`` **on the identical input**, with no
   feedback channel.  §93.2 already has ``E[v* | sep, closing] = +0.153`` — the
   demonstrated value — so **the input spec was never the bottleneck and §97's
   flattening is estimator-dependent.**  Sweeping `k` measures that dependence
   directly: ``v*`` should fall monotonically with `k` as the local average
   widens toward the global mean.  ⚑ **That is a dose-response on §97's named
   mechanism and it is a result in its own right, whichever way (1) lands.**

⚑ TWO NEW FLOORS, MEASURED HERE BECAUSE THEY DO NOT EXIST ANYWHERE
===================================================================
There is **no measured control spread on jerk or on ``v*`` anywhere in the
record**, so neither channel is currently readable at all.  ``N_CONTROL`` = 8
volume-matched draws are run on the ``P0`` arm — the §105.2 / §97 design,
same seed, same construction — and the peak-to-peak spread across draws is the
floor.  ⛔ **No difference on either channel is read until these exist**, and
they are quoted everywhere afterwards.

THE MATCHED-ACCURACY SET — ⚑ BOTH READINGS, DECLARED BEFORE THE RUN
=====================================================================
The order says *"within 3.59 pts of P0's ``arr^face`` and 3.45 mm of its
``place_mm``"*.  That admits two honest readings and they can disagree, so
**both are pre-registered and both are reported**:

``two_sided``   |Δ| <= floor on both metrics — literally "matched".
``one_sided``   not materially WORSE than P0: ``arr^face >= P0 - 3.59`` and
                ``place_mm <= P0 + 3.45``.  A `k` that DOMINATES P0 on accuracy
                is admitted here and excluded by ``two_sided``.

⛔ Choosing between them after seeing which fires would be exactly §117.6's
failure.  Both are computed, both are reported, and the verdict names which
reading it came from.

BRANCHES (existence tests — no nested selection, no per-fold choice)
=====================================================================
``B1``  no matched `k` beats P0 on jerk by more than the measured jerk control
        spread, at either rate  ->  smoothness **survives, with the grid
        attached** — never "smoother than a k-NN" unqualified.
``B2``  at least one matched `k` does, at either rate  ->  ⛔ the smoothness
        claim is **WITHDRAWN on D3**; the smoothest matched `k` and its full row
        are reported.
``B3``  dominance at one rate only  ->  a **rate-dependence** finding; the claim
        may only be written with its rate.

⛔ Withdrawal needs only EXISTENCE.  §117.5's identification bar applies to
*shipping* a `k`, which is out of scope, so if B2 fires ⛔ **the winning `k` is
NOT then quoted as "the comparator."**

RATE
====
Jerk is reported at **240 Hz (the node's own rate) and 60 Hz** (§115.1: a
derivative-order metric carries its sampling rate or it carries nothing; the
decimation *phase* alone moves the ratio 2-3x).  ⚑ The 60 Hz grid is the shipped
``SUB = 4`` grid, so every accuracy metric and the reproduction gate live on it
unchanged; the 240 Hz pass computes jerk ONLY.

REPRODUCTION GATE
=================
The ``k = 100`` row must reproduce ``notes/d3/phase_eval.json``'s
``knn k=100`` (invariant builder) **per take, per metric, to 0.000e+00**.
⛔ If it does not, stop.

⛔ COMMANDED, NOT EXECUTED (§78, §115.2).  Terminal velocity, jerk and every
placement number here are properties of the command stream.

Run::

    experiments/run_guarded.sh experiments.d3_knn_k_sweep
"""
from __future__ import annotations

import json
import sys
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
from experiments.d2_contact_velocity import STALL_EPS                # noqa: E402
from experiments.d2_deadband import apply_variant                    # noqa: E402
from experiments.d2_deployment_readiness import jerk_rms             # noqa: E402
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close          # noqa: E402
from experiments.d2_prop_face import (FACE_CENTRE, eval_instant,     # noqa: E402
                                      face_margin, landing,
                                      marker_in_prop)
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_contact_offset import run as offset_run          # noqa: E402
from experiments.d3_loso import GATE_C, KNN_K                        # noqa: E402
from experiments.d3_phase_input import terminal                      # noqa: E402
from experiments.d3_ref_construction import (                        # noqa: E402
    input_sorted_gmr_reference,
)
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import (featurize_take, onsets,         # noqa: E402
                                     subsample_hold)
from kmp_core.reactive import fit_reactive_kmp                       # noqa: E402
from experiments.d3_floors import (floor as _floor,  # noqa: F401
                                   source as _fsrc,
                                   control as _control,
                                   control_source as _csrc)  # noqa: E402

OUT = Path("notes/d3/knn_k_sweep.json")
RESUMMARISE = "--resummarise" in sys.argv

# ---- frozen before the run -------------------------------------------------
K_GRID = (10, 25, 50, 100, 200, 400, 800, 1600, 3200, 6400, 12800)  # + N_train
N_CONTROL = 8
KNN_CHUNK = 256         # frames per kNN gather block; see knn_all
SEED = 20260825                 # §105.2 / loso_n8 control-draw seed
# ⚑ READ LIVE (§128.6) — were 3.59 / 3.45, measured on the retired cut.
FLOOR_ARRFACE_PTS = _control("arr_face_pts")   # §130.4: order-invariant builder
FLOOR_PLACE_MM = _control("place_mm")          # §130.4
P0 = "P0 [sep,closing]"
GLOBAL = "knn k=N_train (global mean)"   # the positive control
DEMO = "demonstration"                   # unfitted reference, both rates
GMEAN_K = -1                             # sentinel key inside knn_all
UNGATED = " [ungated]"                   # suffix: the phase_eval convention


def band_of(bands, subject):
    b = bands.get(subject, {}).get("25")
    return b if b and b["complete"] else None


def in_band(xy, b):
    if b is None:
        return None
    v, lat = xy[0] - FACE_CENTRE[0], xy[1] - FACE_CENTRE[1]
    lo, hi = sorted((b["left"], b["right"]))
    return bool(b["down"] <= v <= b["up"] and lo <= lat <= hi)


def _demo_gate(mine, ref):
    """⚑ SECOND, INDEPENDENT reproduction check.  The demonstration is not
    fitted, so this run's demo rows must equal ``phase_eval``'s **per take**.
    ⛔ Compared per take, never pooled — a pooled median over a different
    subject subset differs for reasons that have nothing to do with the code."""
    R = {(r["subject"], r["segment_idx"]): r for r in ref}
    Mn = {(r["subject"], r["segment_idx"]): r for r in mine}
    fields = (("on_face", "on_face"), ("accept", "accept"),
              ("v_star", "v_star"), ("v_peak", "v_peak"),
              ("backoff_mm", "backoff_mm"), ("jerk", "jerk60"))
    worst, where, n = 0.0, None, 0
    for k in sorted(set(R) & set(Mn)):
        for rf, mf in fields:
            a_, b_ = R[k].get(rf), Mn[k].get(mf)
            if a_ is None or b_ is None:
                continue
            d = abs(float(a_) - float(b_))
            n += 1
            if np.isfinite(d) and d > worst:
                worst, where = d, f"{k[0]}:{k[1]}:{rf}"
    return dict(what="unfitted demonstration rows vs phase_eval.json, PER TAKE",
                n_takes=len(set(R) & set(Mn)), n_values=n,
                worst_abs_delta=worst, worst_at=where,
                tolerance=1e-9, passes=bool(worst < 1e-9))


def agg(r):
    """Pooled summary of one arm's per-take rows.  Same reductions as
    ``d3_phase_eval.agg`` so the columns are directly comparable."""
    vs = np.array([x["v_star"] for x in r], float)
    al = np.array([x["along_mm"] for x in r], float)
    acc = [x["accept"] for x in r if x["accept"] is not None]
    return dict(
        n=len(r),
        rmse_approach_mm=round(float(np.nanmedian(
            [x["rmse_approach_mm"] for x in r])), 2),
        frac_err=round(float(np.nanmedian([x["frac_err"] for x in r])), 3),
        on_face_pct=round(100.0 * float(np.mean([x["on_face"] for x in r])), 1),
        accept_pct=(round(100.0 * float(np.mean(acc)), 1) if acc else None),
        n_accept_scored=len(acc),
        never_arrives_rate=round(float(np.mean(
            [x["never_arrives"] for x in r])), 4),
        arrives_and_on_face_pct=round(100.0 * float(np.mean(
            [(not x["never_arrives"]) and x["on_face"] for x in r])), 1),
        place_mm=round(float(np.nanmedian([x["place_mm"] for x in r])), 2),
        along_mm=round(float(np.nanmedian(al)), 2),
        overshoot_over_10mm_pct=round(100.0 * float(np.mean(al > 10.0)), 1),
        v_star_mps=round(float(np.nanmedian(vs)), 4),
        v_peak_mps=round(float(np.nanmedian([x["v_peak"] for x in r])), 4),
        stalled_pct=round(100 * float(np.mean(np.abs(vs) < STALL_EPS)), 1),
        retreating_pct=round(100 * float(np.mean(vs < -STALL_EPS)), 1),
        backoff_median_mm=round(float(np.nanmedian(
            [x["backoff_mm"] for x in r])), 2),
        jerk_rms_60hz=round(float(np.nanmedian([x["jerk60"] for x in r])), 1),
        jerk_rms_240hz=round(float(np.nanmedian([x["jerk240"] for x in r])), 1))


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
    bands = json.load(open("notes/d3/accept_band.json"))["bands"]
    r_bar = np.mean([r_bars[s] for s in subs], axis=0)
    S = sets(meta)
    TR = set(S["train"])
    SC = {i for i in S["score"] if meta[i]["cell"] != "A"}   # BUMP takes only
    base_kw = dict(KMP_KW)
    KMP_KW.clear()
    KMP_KW.update({**base_kw, "ref_builder": input_sorted_gmr_reference})

    # ---------------------------------------------------------------- grids --
    def grids(i):
        """Everything about take ``i`` that does not depend on the arm."""
        f, m, sc = feats[i], meta[i], segs_sc[i]
        t_w = f["t_rel"][::SUB]
        true_w = demos_ex[i][0:3, ::SUB]
        close_w = f["closing_mps"][::SUB][:true_w.shape[1]]
        j0 = onsets(f)["ca_launch_idx"] // SUB
        # 240 Hz (the node's own rate) — jerk ONLY
        true_f = demos_ex[i][0:3]
        t_f = f["t_rel"][:true_f.shape[1]]
        close_f = f["closing_mps"][:true_f.shape[1]]
        j0f = min(onsets(f)["ca_launch_idx"], max(len(t_f) - 1, 0))
        idx = sc_index(len(sc["t"]))
        t_a = np.asarray(sc["t"], float)[idx]
        q_demo = np.asarray(sc["q_ctrl"], float)[idx]
        Rc = R.from_quat(q_demo[-1])
        return dict(
            f=f, m=m, sc=sc, t_w=t_w, true_w=true_w, close_w=close_w,
            sl=slice(j0, None), ok60=(len(t_w) - j0) >= 8,
            t_f=t_f, close_f=close_f, slf=slice(j0f, None),
            ok240=(len(t_f) - j0f) >= 8,
            idx=idx, t_a=t_a, p_fist=np.asarray(sc["p_obs"], float)[idx],
            p_demo=np.asarray(sc["p_ctrl"], float)[idx], q_demo=q_demo,
            close_a=np.append(f["closing_mps"], f["closing_mps"][-1])[idx],
            Rc=Rc, nrm=Rc.as_matrix()[:, 2], t_star=float(t_a[-1]))

    def score(g, d_w, d_f, d_a, s, bnd):
        """One arm on one take.  ``d_w`` 60 Hz, ``d_f`` 240 Hz (jerk only),
        ``d_a`` the contact-inclusive grid."""
        f, m = g["f"], g["m"]
        sw = M.score(d_w, g["true_w"], g["t_w"])
        P = to_base(d_a, f["p0"], f["R_base"])
        Pn = np.asarray(P, float)
        if Pn.shape[0] == 3 and Pn.shape[1] != 3:
            Pn = Pn.T
        dd = g["Rc"].inv().apply(Pn[-1] - g["p_demo"][-1]) * 1e3
        xy, gp = landing(marker_in_prop(g["p_fist"], P, g["q_demo"]), refs[s])
        ke, _ = eval_instant(gp)
        arr = A.score_arrival(P, g["t_a"], g["sc"], m, r_bar)
        rec = dict(
            subject=s, segment_idx=int(m["segment_idx"]), cell=m["cell"],
            rmse_approach_mm=sw["rmse_approach_mm"],
            frac_err=sw["frac_err_approach"],
            endpoint_mm=float(np.linalg.norm(dd)),
            place_mm=float(np.hypot(dd[0], dd[1])),
            along_mm=float(dd[2]),
            on_face=bool(face_margin(xy[ke][None])[0] >= 0),
            accept=in_band(xy[ke], bnd),
            never_arrives=bool(arr["never_arrives"]),
            jerk60=jerk_rms(d_w[:, g["sl"]], g["t_w"][g["sl"]])
            if g["ok60"] else np.nan,
            jerk240=jerk_rms(d_f[:, g["slf"]], g["t_f"][g["slf"]])
            if g["ok240"] else np.nan)
        rec.update(terminal(P, g["t_a"], g["nrm"], g["t_star"]))
        return rec

    def kmp_pred(kmp, Sm, close):
        mu = np.array([np.asarray(kmp.predict_mean(Sm[:, j]), float)[:3]
                       for j in range(Sm.shape[1])]).T
        return apply_variant(mu, close, "gate", GATE_C)

    def knn_all(tree, Y, Sm, close, ks, kmax, gmean):
        """kNN corrections for EVERY k in one pass of the tree.

        ⚑ The per-k mean is taken with ``.mean(axis=1)`` on a fresh gather, NOT
        from a cumulative sum — a cumsum reassociates the additions and would
        break the 0.000e+00 reproduction gate against ``phase_eval.json``.
        """
        # ⚑ CHUNKED over frames. The corpus contains 60 s+ takes, and a
        # (15895, 12800, 3) gather is 4.6 GiB. The per-row mean is independent
        # of the chunking, so this is EXACT — it changes memory, not values.
        n = Sm.shape[1]
        acc = {k: np.empty((n, Y.shape[1])) for k in ks}
        for a in range(0, n, KNN_CHUNK):
            b = min(a + KNN_CHUNK, n)
            _, ii = tree.query(Sm.T[a:b], k=kmax)
            ii = np.atleast_2d(ii)
            for k in ks:
                acc[k][a:b] = Y[ii[:, :k]].mean(axis=1)
        # ⚑ BOTH variants. §91 requires the gate on every arm, but the shipped
        # `phase_eval` k-NN is UNGATED (d3_phase_eval.py:261 dispatches the
        # baselines straight from `cmp_w`/`cmp_a`), so the reproduction gate can
        # only run against the ungated one. Gated is the frontier; ungated is
        # the gate and the gating-effect column.
        out = {(GMEAN_K, True): apply_variant(
            gmean[None, :].repeat(n, 0).T[:3], close, "gate", GATE_C)}
        out[(GMEAN_K, False)] = gmean[None, :].repeat(n, 0).T[:3]
        for k in ks:
            out[(k, True)] = apply_variant(acc[k].T[:3], close, "gate", GATE_C)
            out[(k, False)] = acc[k].T[:3]
        return out

    # ------------------------------------------------------- the LOSO sweep --
    out = dict(
        test="D3 W-K — the k frontier: smoothness AND terminal velocity at "
             "matched accuracy",
        status="EXPLORATORY, PRE-REGISTERED. Decides what may be WRITTEN about "
               "the frontier. ⛔ Adopts nothing; P0 remains the shipped input.",
        frozen=dict(
            scope="D3 ONLY — ethics covers D3; no D2 arm or column (§117)",
            k_grid=list(K_GRID) + ["N_train"],
            k_is_frames="⚑ k counts STORED FRAMES, not takes — the fold pool is "
                        "~5.9e4 frames from ~260 takes. Every k is reported as "
                        "an absolute count AND as a fraction of that pool.",
            positive_control="k = N_train is the global mean: trivially smooth, "
                             "accuracy destroyed. If it is not, the harness is "
                             "wrong.",
            jerk_rates="240 Hz (the node's own) and 60 Hz, BOTH reported — "
                       "§115.1, a derivative-order metric carries its sampling "
                       "rate or it carries nothing",
            accuracy_grid="the shipped SUB=4 (60 Hz) windowed grid, unchanged, "
                          "so the reproduction gate is exact",
            floors=dict(arr_face_pts=FLOOR_ARRFACE_PTS,
                        place_mm=FLOOR_PLACE_MM,
                        jerk="MEASURED HERE — no control spread on jerk exists "
                             "anywhere in the record",
                        v_star="MEASURED HERE — likewise"),
            matched_set="BOTH readings pre-registered: two_sided (|Δ| <= floor) "
                        "and one_sided (not materially WORSE). Choosing between "
                        "them after seeing which fires would be §117.6.",
            branches="B1 survives / B2 WITHDRAWN / B3 rate-dependent — existence "
                     "tests, no nested selection, no per-fold choice",
            no_comparator_promotion="⛔ if B2 fires the winning k is NOT then "
                                    "quoted as 'the comparator' (§117.5)",
            builder="input_sorted_gmr_reference (§104, order floor 0.000)",
            score_population="BUMP takes only (cell A never reaches the prop)",
            accept_band="4 of 8 subjects have a complete band; accept % is over "
                        "THAT SUBSET, reported beside on-face %, never instead",
            gate="k=100 must reproduce phase_eval.json's `knn k=100` "
                 "(invariant) per take per metric to 0.000e+00",
            commanded_not_executed="§78, §115.2 — jerk, v* and placement are "
                                   "properties of the COMMAND stream"),
        arms={}, controls={}, verdict={})

    n_train_frames = []
    rows = {}
    # ⚑ --resummarise recomputes every derived section from the per-take rows
    # already in the artifact, without refitting. It exists so the artifact is
    # REGENERABLE after a change to the reading rules — this project's standing
    # requirement is "regenerate, never hand-edit".
    if RESUMMARISE:
        prev = json.loads(OUT.read_text())
        rows = {a: r for a, r in prev["arms"].items()}
        out["controls"] = prev["controls"]
        out["n_train_frames"] = prev["n_train_frames"]
        out["k_as_fraction_of_pool"] = prev["k_as_fraction_of_pool"]
        subs = []                       # skip the LOSO loop and the controls
        print(f"[resummarise] {len(rows)} arms loaded from {OUT}", flush=True)
    for s in subs:
        te = [i for i in np.where(subj == s)[0] if i in SC]
        tr = [i for i in np.where(subj != s)[0] if i in TR]
        tr_demos = [demos_tr[i] for i in tr]
        kmp, _ = fit_reactive_kmp(tr_demos, in_sep_close, _tgt,
                                  with_var=True, **KMP_KW)
        X = np.hstack([in_sep_close(d) for d in tr_demos]).T
        Y = np.hstack([_tgt(d) for d in tr_demos]).T
        tree = cKDTree(X)
        gmean = Y.mean(axis=0)
        n_train_frames.append(int(Y.shape[0]))
        # ⚑ the global mean is ONE arm across folds, using each fold's own pool.
        # Keying it by the fold's N would split it into eight one-fold arms that
        # are not comparable with anything.
        ks = [k for k in K_GRID if k < Y.shape[0]]
        kmax = min(max(K_GRID), Y.shape[0])
        bnd = band_of(bands, s)
        print(f"  {s[3:5]}: {len(tr)} takes, {Y.shape[0]} frames, "
              f"{len(ks)} k values, {len(te)} test takes", flush=True)

        for i in te:
            g = grids(i)
            s_w = in_sep_close(demos_ex[i])[:, ::SUB]
            s_f = in_sep_close(demos_ex[i])
            s_a = in_sep_close(demos_sc[i])[:, g["idx"]]

            rows.setdefault(P0, []).append(score(
                g, kmp_pred(kmp, s_w, g["close_w"]),
                kmp_pred(kmp, s_f, g["close_f"]),
                kmp_pred(kmp, s_a, g["close_a"]), s, bnd))

            kw_ = knn_all(tree, Y, s_w, g["close_w"], ks, kmax, gmean)
            kf_ = knn_all(tree, Y, s_f, g["close_f"], ks, kmax, gmean)
            ka_ = knn_all(tree, Y, s_a, g["close_a"], ks, kmax, gmean)
            for k in ks:
                for gt in (True, False):
                    nm = f"knn k={k}" + ("" if gt else UNGATED)
                    rows.setdefault(nm, []).append(
                        score(g, kw_[(k, gt)], kf_[(k, gt)], ka_[(k, gt)],
                              s, bnd))
            rows.setdefault(GLOBAL, []).append(score(
                g, kw_[(GMEAN_K, True)], kf_[(GMEAN_K, True)],
                ka_[(GMEAN_K, True)], s, bnd))
            rows.setdefault(DEMO, []).append(score(
                g, g["true_w"], demos_ex[i][0:3],
                demos_sc[i][0:3][:, g["idx"]], s, bnd))

    # ⚑ CHECKPOINT THE SCORING FIRST. Everything below is cheap derived
    # summary; everything above is ~20 minutes of fits and queries. An earlier
    # revision crashed in the line below AFTER all eight folds and lost the lot.
    out["arms"] = {a: rows[a] for a in rows}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, default=float))
    print(f"  [checkpoint] {len(rows)} arms written", flush=True)

    def _kof(name):
        """The integer k of a k-NN arm name, ungated suffix tolerated."""
        return int(name.split("=")[1].replace(UNGATED, "").strip())

    if not RESUMMARISE:
        out["n_train_frames"] = dict(median=int(np.median(n_train_frames)),
                                     min=int(min(n_train_frames)),
                                     max=int(max(n_train_frames)))
        nf = out["n_train_frames"]["median"]
        out["k_as_fraction_of_pool"] = {
            a: round(_kof(a) / nf, 4)
            for a in sorted((x for x in rows
                             if x.startswith("knn k=") and x != GLOBAL
                             and not x.endswith(UNGATED)), key=_kof)}

    # ------------------------------------------- the two floors that did not --
    # ⚑ §97 / §105.2 design, same seed and construction as `d3_loso_n8`: draw a
    # volume-matched pseudo-test set from the whole score pool, train on the
    # rest, and read the PEAK-TO-PEAK spread across draws as the noise floor.
    # ⛔ A single draw is a null with an unknown variance.
    print(f"\n=== {N_CONTROL} volume-matched control draws on {P0} "
          f"(jerk + v* floors) ===", flush=True)
    rng = np.random.default_rng(SEED)
    ctrl_cached = RESUMMARISE
    pool = np.array(sorted(SC))
    n_te = int(np.median([len([i for i in np.where(subj == s)[0] if i in SC])
                          for s in subs]))
    ctrl = []
    for dcount in ([] if ctrl_cached else range(N_CONTROL)):
        te = rng.choice(pool, size=n_te, replace=False)
        tr = [i for i in TR if i not in set(te.tolist())]
        tr_demos = [demos_tr[i] for i in tr]
        kmp, _ = fit_reactive_kmp(tr_demos, in_sep_close, _tgt,
                                  with_var=True, **KMP_KW)
        cr = []
        for i in te:
            g = grids(i)
            cr.append(score(
                g, kmp_pred(kmp, in_sep_close(demos_ex[i])[:, ::SUB], g["close_w"]),
                kmp_pred(kmp, in_sep_close(demos_ex[i]), g["close_f"]),
                kmp_pred(kmp, in_sep_close(demos_sc[i])[:, g["idx"]], g["close_a"]),
                subj[i], band_of(bands, subj[i])))
        a_ = agg(cr)
        ctrl.append(a_)
        print(f"  draw {dcount}: jerk60 {a_['jerk_rms_60hz']:7.1f}  "
              f"jerk240 {a_['jerk_rms_240hz']:8.1f}  v* {a_['v_star_mps']:+.4f}  "
              f"arr^face {a_['arrives_and_on_face_pct']:5.1f}  "
              f"place {a_['place_mm']:5.2f}", flush=True)

    if ctrl_cached:
        print("  [cached from the artifact]", flush=True)
    ckeys = ("jerk_rms_60hz", "jerk_rms_240hz", "v_star_mps",
             "arrives_and_on_face_pct", "place_mm", "rmse_approach_mm",
             "on_face_pct")
    pull = lambda k: np.array([c[k] for c in ctrl], float)      # noqa: E731
    out["controls"] = out["controls"] if ctrl_cached else dict(
        n_draws=N_CONTROL, seed=SEED, n_test_per_draw=n_te,
        design="§97 / §105.2 — volume-matched draws from the score pool; the "
               "effect is read against their SPREAD, never their mean",
        mean={k: round(float(pull(k).mean()), 4) for k in ckeys},
        spread={k: round(float(np.ptp(pull(k))), 4) for k in ckeys},
        note="⚑ the jerk and v* spreads are NEW FLOORS — no control spread on "
             "either channel existed anywhere in the record. Quote them "
             "alongside every jerk or v* difference from here on.")
    JERK60_FLOOR = out["controls"]["spread"]["jerk_rms_60hz"]
    JERK240_FLOOR = out["controls"]["spread"]["jerk_rms_240hz"]
    VSTAR_FLOOR = out["controls"]["spread"]["v_star_mps"]
    print(f"\n  ⚑ NEW FLOORS  jerk@60Hz {JERK60_FLOOR:.1f}   "
          f"jerk@240Hz {JERK240_FLOOR:.1f}   v* {VSTAR_FLOOR:.4f}", flush=True)

    # -------------------------------------------------------------- summary --
    out["summary"] = {a: agg(rows[a]) for a in rows}
    p0 = out["summary"][P0]

    # ------------------------------------------------- the matched-accuracy --
    def matched(a, reading):
        r = out["summary"][a]
        d_af = r["arrives_and_on_face_pct"] - p0["arrives_and_on_face_pct"]
        d_pl = r["place_mm"] - p0["place_mm"]
        if reading == "two_sided":
            return abs(d_af) <= FLOOR_ARRFACE_PTS and abs(d_pl) <= FLOOR_PLACE_MM
        return d_af >= -FLOOR_ARRFACE_PTS and d_pl <= FLOOR_PLACE_MM

    # candidate arms for the frontier: the numeric k grid only. GLOBAL is the
    # positive control and DEMO is an unfitted reference — neither is a candidate.
    knn_arms = sorted((a for a in out["summary"]
                       if a.startswith("knn k=") and a != GLOBAL
                       and not a.endswith(UNGATED)), key=_kof)
    out["matched_sets"] = {}
    for reading in ("two_sided", "one_sided"):
        ms = [a for a in knn_arms if matched(a, reading)]
        beats = {rate: [a for a in ms
                        if p0[f"jerk_rms_{rate}"] - out["summary"][a][f"jerk_rms_{rate}"]
                        > (JERK60_FLOOR if rate == "60hz" else JERK240_FLOOR)]
                 for rate in ("60hz", "240hz")}
        b60, b240 = bool(beats["60hz"]), bool(beats["240hz"])
        branch = ("B2" if (b60 and b240) else
                  "B3" if (b60 or b240) else "B1")
        # ⛔ B1 on an EMPTY matched set is VACUOUS — "no matched k beats P0" is
        # trivially true when no k is matched at all. That is a statement about
        # the corpus's accuracy spread, NOT evidence that smoothness survives,
        # and it must never be written as the latter.
        vacuous = (branch == "B1" and not ms)
        smoothest = None
        if b60 or b240:
            cand = sorted(set(beats["60hz"]) | set(beats["240hz"]),
                          key=lambda a: out["summary"][a]["jerk_rms_240hz"])
            smoothest = dict(arm=cand[0], row=out["summary"][cand[0]])
        out["matched_sets"][reading] = dict(
            matched=ms,
            beats_p0_on_jerk_beyond_floor=beats,
            branch=branch,
            vacuous=vacuous,
            vacuity_warning=("⛔ VACUOUS — the matched set is EMPTY, so B1 is "
                             "trivially true. This is a statement about the "
                             "corpus's accuracy spread, NOT evidence that "
                             "smoothness survives. Do not write it as such."
                             if vacuous else None),
            verdict={
                "B1": "smoothness SURVIVES — writable only WITH THE GRID "
                      "ATTACHED, never as 'smoother than a k-NN' unqualified",
                "B2": "⛔ smoothness claim WITHDRAWN on D3 — a matched-accuracy "
                      "k is smoother at BOTH rates. The estimator's case "
                      "reduces to §110's narrow support self-report.",
                "B3": "⚑ RATE-DEPENDENT — dominance at one rate only; the claim "
                      "may be written ONLY with its rate attached",
            }[branch],
            smoothest_matched=smoothest,
            no_promotion="⛔ this k is NOT thereby 'the comparator' — §117.5's "
                         "identification bar applies to shipping one, and that "
                         "is out of scope here" if smoothest else None)

    # ------------------------------- §91: what the gate does to the k-NN -----
    # ⚑ A FINDING, not bookkeeping. §117.3's "KMP 329 vs knn 575" compares a
    # GATED KMP against an UNGATED k-NN, which is §91's trap in the very section
    # that established the rule. This column prices it.
    ge = {}
    for a in knn_arms:
        u = a + UNGATED
        if u not in out["summary"]:
            continue
        G, U = out["summary"][a], out["summary"][u]
        ge[a] = {k: dict(gated=G[k], ungated=U[k],
                         delta=round(float(G[k]) - float(U[k]), 4))
                 for k in ("jerk_rms_60hz", "jerk_rms_240hz",
                           "arrives_and_on_face_pct", "place_mm",
                           "rmse_approach_mm", "v_star_mps")
                 if G[k] is not None and U[k] is not None}
    out["gating_effect"] = dict(
        what="the §57 gate applied to the k-NN, which the shipped phase_eval "
             "table does NOT do (d3_phase_eval.py:261)",
        why="§91 — a suppression rule applied to one arm must be applied to "
            "EVERY arm before any column is read. §117.3's smoothness "
            "comparison puts a GATED KMP against an UNGATED k-NN.",
        per_k=ge,
        jerk60_worst_shift=round(max(
            (abs(v["jerk_rms_60hz"]["delta"]) for v in ge.values()),
            default=0.0), 2),
        reading="if the shifts are small the §117.3 comparison survives the "
                "mismatch; if they are large it does not, and the mismatch is "
                "itself the finding")

    # ----------------------------------- v* dose-response on §97's mechanism --
    vs = [(_kof(a), out["summary"][a]["v_star_mps"]) for a in knn_arms]
    vs.sort()
    kk = np.array([x[0] for x in vs], float)
    vv = np.array([x[1] for x in vs], float)
    dif = np.diff(vv)
    out["v_star_dose_response"] = dict(
        question="does v* fall monotonically with k as the local average widens "
                 "toward the global mean? — a dose-response on §97's named "
                 "mechanism, and a result whichever way the smoothness branch "
                 "lands",
        by_k={str(k): float(v) for k, v in vs},
        kmp_p0_v_star=p0["v_star_mps"],
        demonstration_v_star=None,        # filled below
        monotone_decreasing=bool(np.all(dif <= 0)),
        n_increases=int((dif > 0).sum()),
        spearman_k_vs_vstar=float(np.corrcoef(
            np.argsort(np.argsort(kk)), np.argsort(np.argsort(vv)))[0, 1]),
        total_drop=float(vv[0] - vv[-1]),
        floor_v_star=VSTAR_FLOOR,
        exceeds_floor=bool(abs(vv[0] - vv[-1]) > VSTAR_FLOOR))

    # -------------------- demonstration reference (unfitted, from phase_eval) --
    pe = json.load(open("notes/d3/phase_eval.json"))
    out["v_star_dose_response"]["demonstration_v_star"] = \
        pe["summary"]["_demonstration"]["v_star_mps"]
    # ⚑ the demonstration is re-derived HERE at both rates (phase_eval measured
    # it at 60 Hz only), so a 240 Hz ratio is quotable. Its unfitted rows are
    # also a SECOND, independent reproduction check: they must match
    # phase_eval's demonstration exactly, because nothing was fitted.
    dm = out["summary"][DEMO]
    ref_d = pe["summary"]["_demonstration"]
    out["demonstration_reference"] = dict(
        rederived_here=dm,
        phase_eval_60hz_only=ref_d,
        cross_check=_demo_gate(rows[DEMO], pe["demonstration"]),
        jerk_ratio_vs_demonstration={
            a: dict(at_60hz=round(out["summary"][a]["jerk_rms_60hz"]
                                  / max(dm["jerk_rms_60hz"], 1e-9), 2),
                    at_240hz=round(out["summary"][a]["jerk_rms_240hz"]
                                   / max(dm["jerk_rms_240hz"], 1e-9), 2))
            for a in [P0] + knn_arms},
        rate_caveat="§115.1 — jerk RMS is a THIRD derivative; its ratio is NOT "
                    "stable across sampling grids. Quote the rate with the "
                    "number or the number means nothing.")

    # ------------------------------------------------- reproduction gate -----
    # ⛔ per take, per metric, against phase_eval.json's `knn k=100` (invariant).
    ref = {(r["subject"], r["segment_idx"]): r
           for r in pe["arms"]["invariant"][f"knn k={KNN_K}"]}
    mine = {(r["subject"], r["segment_idx"]): r
            for r in rows[f"knn k={KNN_K}{UNGATED}"]}
    checked = ("rmse_approach_mm", "frac_err", "endpoint_mm", "place_mm",
               "along_mm", "on_face", "never_arrives", "v_star", "v_peak",
               "backoff_mm")
    worst, worst_where, n_cmp = 0.0, None, 0
    missing = sorted(set(ref) ^ set(mine))
    for key in sorted(set(ref) & set(mine)):
        for c in checked:
            a_, b_ = ref[key].get(c), mine[key].get(c)
            if a_ is None or b_ is None:
                continue
            d = abs(float(a_) - float(b_))
            n_cmp += 1
            if np.isfinite(d) and d > worst:
                worst, worst_where = d, f"{key[0]}:{key[1]}:{c}"
    out["reproduction_gate"] = dict(
        what=f"knn k={KNN_K}{UNGATED} per take per metric vs "
             "phase_eval.json (invariant)",
        why_ungated="⚑ d3_phase_eval.py:261 dispatches the BASELINES "
                    "straight from cmp_w/cmp_a, so its `knn k=100` is "
                    "UNGATED — despite the work order labelling that row "
                    "`[p0,gated]`. The gate therefore runs on the ungated "
                    "arm; the FRONTIER is read on the gated arms, which is "
                    "what §91 requires.",
        n_takes_compared=len(set(ref) & set(mine)),
        n_values_compared=n_cmp,
        takes_only_in_one=[f"{a}:{b}" for a, b in missing],
        worst_abs_delta=worst, worst_at=worst_where,
        passes=bool(worst == 0.0 and not missing))
    OUT.write_text(json.dumps(out, indent=1, default=float))

    # ------------------------------------------------------------- report ----
    dg = out["demonstration_reference"]["cross_check"]
    print(f"\ndemonstration gate (unfitted, per take): worst |Δ| = "
          f"{dg['worst_abs_delta']:.3e} over {dg['n_values']} values  "
          f"{'PASS' if dg['passes'] else 'FAIL at ' + str(dg['worst_at'])}")
    g = out["reproduction_gate"]
    print(f"reproduction gate (knn k={KNN_K} vs phase_eval, per take per "
          f"metric): worst |Δ| = {g['worst_abs_delta']:.3e} over "
          f"{g['n_values_compared']} values  "
          f"{'PASS' if g['passes'] else 'FAIL at ' + str(g['worst_at'])}")

    print(f"\n{'arm':30} {'k/pool':>7} {'arr^f':>7} {'place':>7} {'RMSE':>7} "
          f"{'onface':>7} {'never':>6} {'jerk60':>8} {'jerk240':>9} "
          f"{'v*':>8} {'along':>7}")
    order = [DEMO, P0] + knn_arms + [GLOBAL]
    for a in order:
        r = out["summary"][a]
        fr = out["k_as_fraction_of_pool"].get(a)
        print(f"{a:30} {(f'{fr:.3f}' if fr is not None else '—'):>7} "
              f"{r['arrives_and_on_face_pct']:6.1f}% {r['place_mm']:7.2f} "
              f"{r['rmse_approach_mm']:7.2f} {r['on_face_pct']:6.1f}% "
              f"{r['never_arrives_rate']:6.3f} {r['jerk_rms_60hz']:8.1f} "
              f"{r['jerk_rms_240hz']:9.1f} {r['v_star_mps']:8.4f} "
              f"{r['along_mm']:7.2f}")

    print(f"\n⚑ NEW FLOORS (8 volume-matched draws, §97): "
          f"jerk@60Hz {JERK60_FLOOR:.1f}   jerk@240Hz {JERK240_FLOOR:.1f}   "
          f"v* {VSTAR_FLOOR:.4f}")
    print(f"   (accuracy floors, §105.2: arr^face {FLOOR_ARRFACE_PTS} pts, "
          f"place {FLOOR_PLACE_MM} mm)")

    for reading, mm in out["matched_sets"].items():
        print(f"\n--- matched set [{reading}] ---")
        print(f"  matched k: {mm['matched'] or '(none)'}")
        for rate in ("60hz", "240hz"):
            b = mm["beats_p0_on_jerk_beyond_floor"][rate]
            print(f"  beats P0 on jerk @{rate} beyond the floor: {b or '(none)'}")
        print(f"  BRANCH {mm['branch']} — {mm['verdict']}")
        if mm.get("vacuity_warning"):
            print(f"  {mm['vacuity_warning']}")
        if mm["smoothest_matched"]:
            print(f"  smoothest matched: {mm['smoothest_matched']['arm']}")

    ge_ = out["gating_effect"]
    print(f"\n--- §91: the gate applied to the k-NN (phase_eval does NOT) ---")
    print(f"  worst jerk@60Hz shift from gating the k-NN: "
          f"{ge_['jerk60_worst_shift']:.2f}  (floor {JERK60_FLOOR:.1f})")
    for a in knn_arms:
        if a in ge_["per_k"]:
            d = ge_["per_k"][a]
            print(f"  {a:14} jerk60 {d['jerk_rms_60hz']['gated']:8.1f} vs "
                  f"{d['jerk_rms_60hz']['ungated']:8.1f} ungated   arr^face "
                  f"{d['arrives_and_on_face_pct']['delta']:+5.1f} pts")

    v = out["v_star_dose_response"]
    print(f"\n--- v* dose-response (§97's mechanism) ---")
    print(f"  KMP P0 {v['kmp_p0_v_star']:+.4f}   demonstration "
          f"{v['demonstration_v_star']:+.4f}")
    print("  " + "  ".join(f"k{k}:{val:+.3f}" for k, val in v["by_k"].items()))
    print(f"  monotone decreasing in k: {v['monotone_decreasing']} "
          f"({v['n_increases']} increases)   total drop {v['total_drop']:+.4f}"
          f"   floor {v['floor_v_star']:.4f}  "
          f"{'EXCEEDS floor' if v['exceeds_floor'] else 'inside floor'}")

    KMP_KW.clear(); KMP_KW.update(base_kw)
    print(f"\nwrote {OUT}")
    print("⛔ COMMANDED, not executed (§78, §115.2).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
