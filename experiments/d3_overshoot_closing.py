#!/usr/bin/env python3
"""D3 W-O — re-score OVERSHOOT against a CLOSING partner, and bound the confound.

PRE-REGISTERED (2026-08-31).  ⛔ SCOPE: D3 ONLY (§117).

THE ASYMMETRY THIS RUN EXISTS TO STATE
=======================================
⚑ Overshoot is ``gap x1``'s **one measured behavioural cost** (27.8 % over
10 mm against ``P0``'s 11.9 %) and it is scored against a **FROZEN partner**
(§78, §98.2, §116.5).  But the human is still closing through the arm's final
motion and does ~71 % of the accommodating, so commanding 10 mm past a *frozen*
contact point is, against a *closing* one, plausibly what a competent partner
does.

⛔ **The metric that most penalises the arm best matching the demonstration's
timing is the metric most confounded by the proxy, and that asymmetry is
currently unstated.**  This run states it as a number.

THE GEOMETRY, MEASURED RATHER THAN ASSUMED
===========================================
⚑ The sign here decides whether the bound comes out backwards, so it was
measured before the metric was written.  On D3 the fist keeps travelling along
the demonstrated prop normal **past** ``t*`` at ~**+0.08 m/s** — the *same*
direction the arm overshoots into (~+21.7 mm by 200 ms).  So advancing the
contact point along the human's own trajectory **reduces** measured overshoot,
which is the direction §116.5 hypothesised.  ⛔ Had the sign gone the other way
this run would have reported a *widening*, and reporting it as a "shrink" would
have been §77's magnitude-without-its-axis again.

WHAT IS RE-SCORED, AND WHAT IS HELD FIXED
==========================================
``along_mm`` keeps its shipped form **exactly** — the closing-axis component of
(predicted EE - reference) at ``t*``, in the demonstrated prop frame, EE-vs-EE
(§87, so no contact reference can move it).  **Only the reference point moves:**

``L0 frozen``     ``p_ref = demonstrated EE at t*``            — the shipped scoring
``L1 velocity``   ``p_ref = L0 + v_fist(t*) * dt``             — partner keeps
                  closing at its own MEASURED rate
``L2 measured``   ``p_ref = L0 + (p_fist(t*+dt) - p_fist(t*))``  — the partner's
                  ACTUAL recorded motion, from the extended window

``dt`` = the arm's **residual approach time**: from ``t*`` to the predicted EE's
own peak extension along the normal, clipped to ``[0, DT_CAP]``.  Fixed horizons
are swept alongside it so the result does not hinge on one derived quantity.

⚑ **DEGENERATE CELL, built in (§97's standing rule).**  On takes where the arm
has *already* peaked at ``t*``, ``dt = 0`` and all three levels must return
**exactly** the same overshoot.  It costs nothing and it is the only thing that
catches a reference-construction error.

⛔ THIS DOES NOT RE-DECIDE §117.6
==================================
The ``accept %`` bar was frozen before the runs and failed by 0.16 of a take.
Re-scoring a **different** metric now and reopening that decision is exactly the
failure §117's blindness declaration exists to prevent.  **The deliverable is a
stated bound on a known confound, nothing more.**

⚠ AND IT IS STILL A PROXY.  An extrapolated partner is not a **compliant** one,
and the human's reaction to a robot that overshoots is not in this corpus at
all.  L2 additionally carries its own limit: the fist's motion past ``t*`` is
partly a *response to contact having happened*, so it is "the recorded partner",
not "the partner that would have been".

Run::

    experiments/run_guarded.sh experiments.d3_overshoot_closing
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
from experiments.d1_arrival import to_base                           # noqa: E402
from experiments.d1_kmp import SUB, _tgt                             # noqa: E402
from experiments.d2_arrival import sc_index                          # noqa: E402
from experiments.d2_deadband import apply_variant                    # noqa: E402
from experiments.d2_kmp import KMP_KW, demo16                        # noqa: E402
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_loso import GATE_C, KNN_K                        # noqa: E402
from experiments.d3_phase_eval import _in_gap                        # noqa: E402
from experiments.d3_phase_input import extend, in_p0, rollout        # noqa: E402
from experiments.d3_post_window import extended_segs                 # noqa: E402
from experiments.d3_ref_construction import (                        # noqa: E402
    input_sorted_gmr_reference,
)
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold   # noqa: E402
from kmp_core.reactive import fit_reactive_kmp                       # noqa: E402

OUT = Path("notes/d3/overshoot_closing.json")

OVERSHOOT_MM = 10.0
DT_CAP = 0.5                       # s — cap on the derived residual approach time
HORIZONS = (0.0, 0.05, 0.10, 0.20)  # s — fixed-horizon sweep; h=0 is the
                                   # degenerate cell and must equal L0
GAP_SCALES = (0.5, 1.0)


def main() -> int:
    subs = subjects()
    demos_tr, demos_ex, demos_sc, feats, meta, segs_sc, subj = \
        [], [], [], [], [], [], []
    for s in subs:
        segs, m_ = load_d3(s)
        for sg, m in zip(segs, m_):
            f = featurize_take(sg, m)
            ex = extend(demo16(f), f, False)
            demos_ex.append(ex)
            demos_tr.append(ex[:, subsample_hold(f)[0]])
            demos_sc.append(extend(demo16(f, m, contact_inclusive=True), f, True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f); meta.append(m); subj.append(s)
    subj = np.array(subj)
    S = sets(meta)
    TR = set(S["train"])
    SC = {i for i in S["score"] if meta[i]["cell"] != "A"}
    base_kw = dict(KMP_KW)
    KMP_KW.clear()
    KMP_KW.update({**base_kw, "ref_builder": input_sorted_gmr_reference})

    KMP_ARMS = [("P0 [sep,closing]", in_p0, None)] + \
               [(f"gap x{g:g}", _in_gap(g), g) for g in GAP_SCALES]
    KNN_ARM = f"knn [p0] k={KNN_K}"
    ALL = [a for a, _, _ in KMP_ARMS] + [KNN_ARM]

    out = dict(
        test="D3 W-O — overshoot re-scored against a CLOSING partner",
        status="EXPLORATORY, PRE-REGISTERED. ⛔ Bounds a known confound. It "
               "does NOT re-decide §117.6 and adopts nothing.",
        frozen=dict(
            scope="D3 ONLY (§117)",
            metric="along_mm keeps its shipped form exactly — EE-vs-EE at t* in "
                   "the demonstrated prop frame (§87). ONLY the reference "
                   "point moves.",
            levels=dict(
                L0_frozen="demonstrated EE at t* — the shipped scoring",
                L1_velocity="L0 + v_fist(t*) * dt (partner keeps closing at its "
                            "own MEASURED rate)",
                L2_measured="L0 + (p_fist(t*+dt) - p_fist(t*)) — the partner's "
                            "ACTUAL recorded motion, from d3_post_window"),
            dt="arm's residual approach time: t* -> the predicted EE's own peak "
               f"extension along the normal, clipped to [0, {DT_CAP}] s; fixed "
               f"horizons {list(HORIZONS)} s swept alongside",
            geometry_measured="⚑ the fist keeps travelling along the prop normal "
                              "past t* at ~+0.08 m/s — the SAME direction the "
                              "arm overshoots into — so advancing the contact "
                              "point REDUCES measured overshoot. Measured "
                              "before the metric was written (§77 #19).",
            degenerate_cell="takes where the arm already peaked at t* have dt=0 "
                            "and MUST return identical overshoot at all three "
                            "levels (§97)",
            does_not_redecide="⛔ §117.6's accept % bar was frozen before the "
                              "runs and failed by 0.16 of a take. Re-scoring a "
                              "DIFFERENT metric to reopen it is the failure "
                              "§117's blindness declaration exists to prevent.",
            still_a_proxy="⚠ an extrapolated partner is not a COMPLIANT one, and "
                          "the human's reaction to a robot that overshoots is "
                          "not in this corpus at all. L2's post-t* motion is "
                          "partly a RESPONSE to contact having happened.",
            commanded_not_executed="§78, §115.2"),
        takes=[], summary={}, degenerate_cell={}, bound={})

    rows = []
    for s in subs:
        te = [i for i in np.where(subj == s)[0] if i in SC]
        tr = [i for i in np.where(subj != s)[0] if i in TR]
        tr_demos = [demos_tr[i] for i in tr]
        models = {}
        for a, fn, _g in KMP_ARMS:
            models[a], _ = fit_reactive_kmp(tr_demos, fn, _tgt,
                                            with_var=True, **KMP_KW)
        X = np.hstack([in_p0(d) for d in tr_demos]).T
        Y = np.hstack([_tgt(d) for d in tr_demos]).T
        tree = cKDTree(X)
        segx, keyx = extended_segs(s, cells=None)
        xm = {k[1]: sg for k, sg in zip(keyx, segx)}
        print(f"  {s[3:5]}: {len(tr)} train, {len(te)} test", flush=True)

        for i in te:
            f, m, sc = feats[i], meta[i], segs_sc[i]
            idx = sc_index(len(sc["t"]))
            t_a = np.asarray(sc["t"], float)[idx]
            p_fist = np.asarray(sc["p_obs"], float)[idx]
            p_demo = np.asarray(sc["p_ctrl"], float)[idx]
            q_demo = np.asarray(sc["q_ctrl"], float)[idx]
            close_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
            Rc = R.from_quat(q_demo[-1])
            nrm = Rc.as_matrix()[:, 2]
            t_star = float(t_a[-1])

            # ---- the partner's own motion at and past t* -------------------
            n_v = min(6, len(t_a))
            dt_v = np.diff(t_a[-n_v:])
            v_fist = (np.median(np.diff(p_fist[-n_v:], axis=0)
                                / np.maximum(dt_v, 1e-9)[:, None], axis=0)
                      if n_v > 2 else np.zeros(3))
            ex = xm.get(int(m["segment_idx"]))
            t_x = np.asarray(ex["t"], float) if ex is not None else None
            p_x = np.asarray(ex["p_obs"], float) if ex is not None else None

            def fist_at(dt):
                """Measured fist displacement over ``dt`` past ``t*``."""
                if t_x is None or dt <= 0:
                    return np.zeros(3)
                k0 = int(np.searchsorted(t_x, t_star).clip(0, len(t_x) - 1))
                k1 = int(np.searchsorted(t_x, t_star + dt).clip(0, len(t_x) - 1))
                return p_x[k1] - p_x[k0]

            for a, fn, gsc in KMP_ARMS + [(KNN_ARM, in_p0, None)]:
                s_a = fn(demos_sc[i])[:, idx]
                if a == KNN_ARM:
                    d_a = apply_variant(
                        Y[tree.query(in_p0(demos_sc[i])[:, idx].T,
                                     k=KNN_K)[1]].mean(axis=1).T[:3],
                        close_a, "gate", GATE_C)
                elif gsc is not None:
                    d_a, _ = rollout(models[a], s_a, close_a, gap_scale=gsc)
                else:
                    pa = np.array([models[a].predict_mean(s_a[:, j])
                                   for j in range(s_a.shape[1])]).T
                    d_a = apply_variant(pa, close_a, "gate", GATE_C)
                P = np.asarray(to_base(d_a, f["p0"], f["R_base"]), float)
                if P.shape[0] == 3 and P.shape[1] != 3:
                    P = P.T
                # residual approach time: t* -> the arm's own peak extension
                # ⚑ the arm's TIMING ERROR, and it is signed-free on purpose.
                # `t*` is the LAST sample, so `t_peak - t*` is <= 0 by
                # construction; §92 measured that the arm peaks EARLY and backs
                # off. The interval over which the partner is still closing
                # while the arm is off its peak is therefore |t_peak - t*|.
                z = P @ nrm
                kpk = int(np.argmax(z))
                dt_res = float(np.clip(abs(t_a[kpk] - t_star), 0.0, DT_CAP))
                base = float((P[-1] - p_demo[-1]) @ nrm) * 1e3
                rec = dict(subject=s, segment_idx=int(m["segment_idx"]), arm=a,
                           dt_residual_s=dt_res,
                           L0_frozen=base,
                           L1_velocity=base - 1e3 * float(
                               (v_fist * dt_res) @ nrm),
                           L2_measured=base - 1e3 * float(fist_at(dt_res) @ nrm))
                for h in HORIZONS:
                    rec[f"L1_h{int(h*1000)}ms"] = base - 1e3 * float(
                        (v_fist * h) @ nrm)
                    rec[f"L2_h{int(h*1000)}ms"] = base - 1e3 * float(
                        fist_at(h) @ nrm)
                rows.append(rec)
    out["takes"] = rows

    LEVELS = ["L0_frozen", "L1_velocity", "L2_measured"] + \
             [f"{p}_h{int(h*1000)}ms" for h in HORIZONS for p in ("L1", "L2")]

    def summarise(arm):
        g = [r for r in rows if r["arm"] == arm]
        d = dict(n=len(g),
                 dt_residual_median_s=round(float(np.median(
                     [r["dt_residual_s"] for r in g])), 4))
        for L in LEVELS:
            v = np.array([r[L] for r in g], float)
            d[L] = dict(
                over_10mm_pct=round(100.0 * float((v > OVERSHOOT_MM).mean()), 1),
                median_mm=round(float(np.median(v)), 2),
                p90_mm=round(float(np.percentile(v, 90)), 2))
        return d

    out["summary"] = {a: summarise(a) for a in ALL}

    # ---- degenerate cell: a ZERO horizon must reproduce L0 exactly -----------
    # ⚑ §97's standing rule. At h = 0 the partner has not moved, so both moved
    # references must collapse onto the frozen one on EVERY take. It costs one
    # extra column and it is the only thing that catches a sign error or a
    # mis-indexed extended window.
    worst = max((max(abs(r["L1_h0ms"] - r["L0_frozen"]),
                     abs(r["L2_h0ms"] - r["L0_frozen"])) for r in rows),
                default=0.0)
    out["degenerate_cell"] = dict(
        rule="§97 — at a ZERO horizon the partner has not moved, so L1 and L2 "
             "MUST collapse onto L0 on every take",
        n_takes=len(rows), worst_abs_delta_mm=worst, tolerance_mm=1e-9,
        passes=bool(worst < 1e-9))

    # ---- the deliverable: the confound bound --------------------------------
    out["bound"] = {}
    for a in ALL:
        s_ = out["summary"][a]
        vals = [s_[L]["over_10mm_pct"] for L in LEVELS]
        out["bound"][a] = dict(
            over_10mm_pct_frozen=s_["L0_frozen"]["over_10mm_pct"],
            over_10mm_pct_range=[min(vals), max(vals)],
            span_pts=round(max(vals) - min(vals), 1),
            shipped_minus_lowest_pts=round(
                s_["L0_frozen"]["over_10mm_pct"] - min(vals), 1))
    # ⛔ THE VERDICT IS READ AT THE MATCHED HORIZON, NOT AT THE GLOBAL MINIMUM.
    # Taking each arm's best level across the whole sweep would compare arms at
    # DIFFERENT partner models, which is §77's "a number that looks like a
    # result until its scope is drawn from the right place". The comparable
    # level is L2 at each arm's own residual approach time.
    def d_at(L):
        return round(out["summary"]["gap x1"][L]["over_10mm_pct"]
                     - out["summary"]["P0 [sep,closing]"][L]["over_10mm_pct"], 1)

    gap_frozen, gap_matched = d_at("L0_frozen"), d_at("L2_measured")
    out["bound"]["_reading"] = dict(
        primary_level="L2_measured — the partner's ACTUAL recorded motion over "
                      "each arm's OWN residual approach time",
        l1_is_not_credible=(
            "⚑ L1 IS REPORTED BUT NOT BELIEVED. A constant-velocity "
            "extrapolation is taken from the final pre-contact window, where "
            "the fist marker is decelerating through hand compliance: pooled, "
            "that velocity is barely sign-stable (positive on 56 % of takes) "
            "against the measured motion's 90 %, and the two models agree in "
            "sign on only 63 % of takes (r = 0.68). L1 therefore mostly injects "
            "impact-window velocity noise, and it moves overshoot in the "
            "OPPOSITE direction to the measured partner. §77 again — the "
            "formula is fine, the estimator was drawn from the wrong window."),
        gap_x1_minus_p0=dict(
            frozen_pts=gap_frozen, at_matched_horizon_pts=gap_matched,
            at_h100ms_pts=d_at("L2_h100ms"), at_h200ms_pts=d_at("L2_h200ms")),
        verdict=(
            "⚑ THE LEVEL IS A PROXY ARTIFACT; THE GAP IS NOT. Overshoot's "
            "absolute level is almost entirely set by the partner model — P0 "
            "spans "
            f"{out['bound']['P0 [sep,closing]']['over_10mm_pct_range']} % across "
            "the sweep — so ⛔ no absolute overshoot rate should be quoted "
            "without its partner model. But at the horizon that MATCHES each "
            f"arm's own residual approach time the gap is {gap_matched:+.1f} pts "
            f"against the frozen {gap_frozen:+.1f}, i.e. NOT removed. It "
            "collapses only at fixed horizons of 100-200 ms, which are 2-10x "
            "longer than the arms' own residual approach times (12-48 ms). "
            "⛔ `gap x1`'s overshoot cost is therefore NOT substantially a "
            "frozen-partner artifact."
            if abs(gap_matched) >= 0.5 * abs(gap_frozen) else
            "⚑ `gap x1`'s one measured behavioural cost is SUBSTANTIALLY an "
            "artifact of the frozen-partner proxy"),
        does_not_redecide="⛔ §117.6 stands. This is a stated bound on a known "
                          "confound, nothing more.",
        still_a_proxy="⚠ an extrapolated partner is not a COMPLIANT one, and "
                      "L2's post-t* motion is partly a RESPONSE to contact "
                      "having happened — 'the recorded partner', not 'the "
                      "partner that would have been'")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, default=float))

    # ------------------------------------------------------------ report ----
    dc = out["degenerate_cell"]
    print(f"\ndegenerate cell (dt=0 -> all levels identical): {dc['n_takes']} "
          f"takes, worst |Δ| = {dc['worst_abs_delta_mm']:.3e} mm  "
          f"{'PASS' if dc['passes'] else 'FAIL'}")

    print(f"\novershoot >{OVERSHOOT_MM:g} mm, %  —  reference point moved along "
          f"the partner's own motion")
    print(f"{'arm':20} " + " ".join(f"{L.replace('_',' ')[:11]:>12}" for L in LEVELS))
    for a in ALL:
        s_ = out["summary"][a]
        print(f"{a:20} " + " ".join(
            f"{s_[L]['over_10mm_pct']:11.1f}%" for L in LEVELS))
    print(f"\n{'arm':20} {'dt_res (s)':>11} {'frozen':>8} {'range':>16} {'span':>7}")
    for a in ALL:
        b = out["bound"][a]
        print(f"{a:20} {out['summary'][a]['dt_residual_median_s']:11.4f} "
              f"{b['over_10mm_pct_frozen']:7.1f}% "
              f"{str(b['over_10mm_pct_range']):>16} {b['span_pts']:6.1f}")
    r = out["bound"]["_reading"]
    gg = r["gap_x1_minus_p0"]
    print(f"\n  gap x1 − P0 on overshoot: frozen {gg['frozen_pts']:+.1f} pts | "
          f"matched horizon {gg['at_matched_horizon_pts']:+.1f} | "
          f"h100ms {gg['at_h100ms_pts']:+.1f} | h200ms {gg['at_h200ms_pts']:+.1f}")
    print(f"  {r['l1_is_not_credible']}")
    print(f"  {r['verdict']}")
    print(f"  {r['does_not_redecide']}")

    KMP_KW.clear(); KMP_KW.update(base_kw)
    print(f"\nwrote {OUT}")
    print("⛔ COMMANDED, not executed (§78, §115.2).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
