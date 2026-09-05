#!/usr/bin/env python3
"""D3 — FULL evaluation of the phase-input FRONTIER against the shipped input.

Purpose, stated so the scope is not mistaken (Eric, 2026-08-27)
----------------------------------------------------------------
§116 characterised a closed-loop CA↔OA gap channel and adopted nothing.  This
run gives that candidate the **same evaluation the shipped input has**, so the
two can be compared on design tradeoffs rather than on one favourable column.

⚑ **IT IS RUN AS A FRONTIER, NOT A POINT, AND THAT IS THE METHODOLOGICAL POINT.**
§116.5 warned that `x0.5` was chosen ON RESULTS from a five-point sweep on these
same eight folds, so re-deriving everything at `x0.5` alone would spend the
corpus twice on one choice.  Reporting **three operating points with their costs
priced** is not a winner picked post hoc — it is a measured trade surface, and it
is what the design discussion actually needs:

* **P0** `[sep, closing]` — shipped.  **Carries the reproduction gate.**
* **gap x0.5** — the arm whose arrival gain is free on every measured bar.
* **gap x1** — the arm that fixes the lag OUTRIGHT (`along` → 0, v* 0.105) and
  pays for it in overshoot and tolerance.

⛔ **Neither gap arm is adopted by this run.**  It prices them.

OVERSHOOT IS PROMOTED TO A FIRST-CLASS METRIC
----------------------------------------------
§116 derived it from `along_mm` in passing.  It is the gap arms' one real
behavioural cost — commanding **past** the demonstrated contact point — and on a
compliant arm meeting a person it is the term that matters most, so it is
reported directly: median signed overshoot, the >10 mm rate, and p90.
⚑ **COMMANDED, not executed** (hardware check 2), scored against a **frozen
partner** (§78, §98.2).  Offline work cannot say what a compliant arm does with a
command that goes through the contact point.

WHAT IS HELD FIXED
-------------------
Folds, admission pools (`d3_admission.sets`), score population (BUMP takes only),
the §57 gate, hold subsampling, hyperparameters, and **both reference builders**
— `shipped` for anything quoted against D2, `invariant` (order floor 0.000, §104)
for D3-internal reads.  The non-learned comparators (`hold`/`dist`/`knn k=100`)
and the demonstration are carried so the new arms sit in the existing table
rather than in a private one.

⚑ **THE GATE:** the P0 arm must reproduce `notes/d3/loso_n8.json` per fold, per
builder.  Without it none of the columns below are readable.

⛔ **NOT comparable across arms:** raw `cov_median` and `support_dist` are
functions of the input space (§90.3).  They are recorded per arm and never ranked
between arms; the comparable uncertainty quantity is **amplification**
(`d3_phase_covariance`), because it cancels the input space against each arm's
own controls.

Run::

    experiments/run_guarded.sh experiments.d3_phase_eval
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
from experiments.d1_kmp import SUB, _tgt, comparators                # noqa: E402
from experiments.d2_arrival import sc_index                          # noqa: E402
from experiments.d2_contact_velocity import (                        # noqa: E402
    EDGE_TRIM, QUOTE_W, STALL_EPS,
)
from experiments.d2_deadband import apply_variant                    # noqa: E402
from experiments.d2_deployment_readiness import jerk_rms             # noqa: E402
from experiments.d2_kmp import KMP_KW, demo16                        # noqa: E402
from experiments.d2_prop_face import (FACE_CENTRE, eval_instant,     # noqa: E402
                                      face_margin, landing,
                                      marker_in_prop)
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_contact_offset import run as offset_run          # noqa: E402
from experiments.d3_loso import GATE_C, KNN_K                        # noqa: E402
from experiments.d3_phase_input import (R_GAP, extend, in_p0,        # noqa: E402
                                        rollout, terminal)
from experiments.d3_ref_construction import (                        # noqa: E402
    input_sorted_gmr_reference,
)
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import (featurize_take, onsets,         # noqa: E402
                                     subsample_hold)
from kmp_core.reactive import (correspondence_gmr_reference,         # noqa: E402
                               fit_reactive_kmp)

OUT = Path("notes/d3/phase_eval.json")
BUILDERS = dict(invariant=input_sorted_gmr_reference,
                shipped=correspondence_gmr_reference)
GAP_SCALES = (0.5, 1.0)
OVERSHOOT_MM = 10.0


def _in_gap(g):
    def f(d, _g=g):
        return np.vstack([d[6:9], d[15:16], _g * d[R_GAP:R_GAP + 1]])
    return f


KMP_ARMS = [("P0 [sep,closing]", in_p0, None)] + \
           [(f"gap x{g:g}", _in_gap(g), g) for g in GAP_SCALES]
BASELINES = ("hold", "dist", f"knn k={KNN_K}")
ALL_ARMS = [a for a, _, _ in KMP_ARMS] + list(BASELINES)


def band_of(bands, subject):
    b = bands.get(subject, {}).get("25")
    return b if b and b["complete"] else None


def in_band(xy, b):
    if b is None:
        return None
    v, lat = xy[0] - FACE_CENTRE[0], xy[1] - FACE_CENTRE[1]
    lo, hi = sorted((b["left"], b["right"]))
    return bool(b["down"] <= v <= b["up"] and lo <= lat <= hi)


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
            ex = extend(demo16(f[k]), f[k], False)
            demos_ex.append(ex)
            demos_tr.append(ex[:, subsample_hold(f[k])[0]])
            demos_sc.append(extend(demo16(f[k], m, contact_inclusive=True),
                                   f[k], True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k]); meta.append(m); subj.append(s)
    subj = np.array(subj)

    refs = {s: np.asarray(v, float) for s, v in offset_run()["reference_mm"].items()}
    bands = json.load(open("notes/d3/accept_band.json"))["bands"]
    r_bar = np.mean([r_bars[s] for s in subs], axis=0)
    S = sets(meta)
    TR = set(S["train"])
    SC = {i for i in S["score"] if meta[i]["cell"] != "A"}
    base_kw = dict(KMP_KW)

    out = dict(
        test="D3 — full evaluation of the phase-input FRONTIER vs the shipped input",
        status="EXPLORATORY. A trade surface, NOT an adoption. Nothing adopted.",
        frozen=dict(
            frontier="P0 / gap x0.5 / gap x1 — three operating points with costs "
                     "priced, deliberately NOT a single post-hoc optimum (§116.5)",
            gate="P0 must reproduce notes/d3/loso_n8.json per fold, per builder",
            builders={k: v.__name__ for k, v in BUILDERS.items()},
            builder_primary="invariant for D3-internal reads (order floor 0.000, "
                            "§104); shipped for anything quoted against D2",
            gap_is_feedback="gap = |sep - corr| is a function of the OUTPUT, so "
                            "the gap arms are ROLLED OUT closed-loop with the §57 "
                            "gate applied inside the loop",
            overshoot="promoted to a first-class metric — the gap arms' one real "
                      "behavioural cost. COMMANDED, not executed.",
            score_population="BUMP takes only (cell A never reaches the prop)",
            accept_band="4 of 8 subjects have a complete band (P1/P2/P3/P7); "
                        "accept % is over THAT SUBSET and is reported beside "
                        "on-face %, never in place of it (CALIBRATION.md §6)",
            not_comparable_across_arms="cov_median and support_dist are functions "
                                       "of the input space (§90.3) — never ranked "
                                       "between arms; use amplification instead",
            cross_stream_ceiling_ms=25.0),
        arms={}, demonstration={})

    demo_rows = []
    for name, builder in BUILDERS.items():
        KMP_KW.clear(); KMP_KW.update({**base_kw, "ref_builder": builder})
        print(f"\n=== reference builder: {name} ===", flush=True)
        rows = {a: [] for a in ALL_ARMS}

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
            bnd = band_of(bands, s)
            print(f"  {s[3:5]}: {len(models)} arms on {len(tr)} takes", flush=True)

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

                cmp_w = comparators(tr_demos, demos_ex[i], true_w.shape[1])
                cmp_w["hold"] = np.zeros_like(true_w)
                cmp_a = comparators(tr_demos, demos_sc[i], len(idx), idx=idx)
                cmp_a["hold"] = np.zeros((3, len(idx)))
                s0w = in_p0(demos_ex[i])[:, ::SUB]
                s0a = in_p0(demos_sc[i])[:, idx]
                cmp_w[f"knn k={KNN_K}"] = Y[tree.query(s0w.T, k=KNN_K)[1]].mean(axis=1).T
                cmp_a[f"knn k={KNN_K}"] = Y[tree.query(s0a.T, k=KNN_K)[1]].mean(axis=1).T

                if name == "invariant":
                    r_d = marker_in_prop(p_fist, p_demo, q_demo)
                    xy_d, gp_d = landing(r_d, refs[s])
                    kd, _ = eval_instant(gp_d)
                    demo_rows.append(dict(
                        subject=s, segment_idx=int(m["segment_idx"]),
                        on_face=bool(face_margin(xy_d[kd][None])[0] >= 0),
                        accept=in_band(xy_d[kd], bnd),
                        jerk=jerk_rms(true_w[:, sl], t_w[sl]) if ok_j else np.nan,
                        **terminal(p_demo, t_a, nrm, t_star)))

                for a in ALL_ARMS:
                    gfac = dict((n, g) for n, _, g in KMP_ARMS).get(a)
                    if a in dict((n, 1) for n, _, _ in KMP_ARMS):
                        fn = dict((n, fx) for n, fx, _ in KMP_ARMS)[a]
                        S_w, S_a = fn(demos_ex[i])[:, ::SUB], fn(demos_sc[i])[:, idx]
                        if gfac is not None:
                            d_w, var_w = rollout(models[a], S_w, close_w,
                                                 gap_scale=gfac)
                            d_a, _ = rollout(models[a], S_a, close_a,
                                             gap_scale=gfac)
                        else:
                            pv = [models[a].predict_mean_var(S_w[:, j])
                                  for j in range(S_w.shape[1])]
                            d_w = apply_variant(np.array([p[0] for p in pv]).T,
                                                close_w, "gate", GATE_C)
                            var_w = np.array([float(np.trace(p[1])) for p in pv])
                            pa = np.array([models[a].predict_mean(S_a[:, j])
                                           for j in range(S_a.shape[1])]).T
                            d_a = apply_variant(pa, close_a, "gate", GATE_C)
                        cov = float(np.median(var_w))
                    else:
                        d_w, d_a, cov = cmp_w[a], cmp_a[a], float("nan")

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
                        cell=m["cell"],
                        rmse_approach_mm=sw["rmse_approach_mm"],
                        frac_err=sw["frac_err_approach"],
                        endpoint_mm=float(np.linalg.norm(dd)),
                        place_mm=float(np.hypot(dd[0], dd[1])),
                        along_mm=float(dd[2]),
                        on_face=bool(face_margin(xy[ke][None])[0] >= 0),
                        accept=in_band(xy[ke], bnd),
                        never_arrives=bool(arr["never_arrives"]),
                        jerk=jerk_rms(d_w[:, sl], t_w[sl]) if ok_j else np.nan,
                        cov_median=cov)
                    rec.update(terminal(P, t_a, nrm, t_star))
                    rows[a].append(rec)

        out["arms"][name] = {a: rows[a] for a in ALL_ARMS}
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(out, indent=1, default=float))

    KMP_KW.clear(); KMP_KW.update(base_kw)
    out["demonstration"] = demo_rows

    def agg(r):
        vs = np.array([x["v_star"] for x in r], float)
        al = np.array([x["along_mm"] for x in r], float)
        acc = [x["accept"] for x in r if x["accept"] is not None]
        return dict(
            n=len(r),
            rmse_approach_mm=round(float(np.nanmedian(
                [x["rmse_approach_mm"] for x in r])), 2),
            frac_err=round(float(np.nanmedian([x["frac_err"] for x in r])), 3),
            on_face_pct=round(100.0 * float(np.mean(
                [x["on_face"] for x in r])), 1),
            accept_pct=(round(100.0 * float(np.mean(acc)), 1) if acc else None),
            n_accept_scored=len(acc),
            never_arrives_rate=round(float(np.mean(
                [x["never_arrives"] for x in r])), 4),
            arrives_and_on_face_pct=round(100.0 * float(np.mean(
                [(not x["never_arrives"]) and x["on_face"] for x in r])), 1),
            place_mm=round(float(np.nanmedian([x["place_mm"] for x in r])), 2),
            along_mm=round(float(np.nanmedian(al)), 2),
            overshoot_over_10mm_pct=round(100.0 * float(
                np.mean(al > OVERSHOOT_MM)), 1),
            overshoot_p90_mm=round(float(np.percentile(al, 90)), 1),
            short_over_10mm_pct=round(100.0 * float(
                np.mean(al < -OVERSHOOT_MM)), 1),
            v_star_mps=round(float(np.nanmedian(vs)), 4),
            v_peak_mps=round(float(np.nanmedian([x["v_peak"] for x in r])), 4),
            stalled_pct=round(100 * float(np.mean(np.abs(vs) < STALL_EPS)), 1),
            retreating_pct=round(100 * float(np.mean(vs < -STALL_EPS)), 1),
            backoff_median_mm=round(float(np.nanmedian(
                [x["backoff_mm"] for x in r])), 2),
            jerk_rms=round(float(np.nanmedian([x["jerk"] for x in r])), 1),
            cov_median=(round(float(np.nanmedian([x["cov_median"] for x in r])), 4)
                        if np.isfinite([x["cov_median"] for x in r]).any() else None))

    out["summary"] = {b: {a: agg(out["arms"][b][a]) for a in ALL_ARMS}
                      for b in out["arms"]}
    dacc = [x["accept"] for x in demo_rows if x["accept"] is not None]
    out["summary"]["_demonstration"] = dict(
        n=len(demo_rows),
        on_face_pct=round(100.0 * float(np.mean(
            [x["on_face"] for x in demo_rows])), 1),
        accept_pct=round(100.0 * float(np.mean(dacc)), 1),
        v_star_mps=round(float(np.nanmedian(
            [x["v_star"] for x in demo_rows])), 4),
        v_peak_mps=round(float(np.nanmedian(
            [x["v_peak"] for x in demo_rows])), 4),
        jerk_rms=round(float(np.nanmedian([x["jerk"] for x in demo_rows])), 1))

    # ---- reproduction gate: P0 vs loso_n8, per builder, per fold ----
    ref = json.load(open("notes/d3/loso_n8.json"))["arms"]
    gate = []
    for b in out["arms"]:
        folds = ref.get(b, {}).get("folds", {})
        for s in subs:
            want = (folds.get(s, {}).get("windowed", {}).get("kmp_gated", {})
                    .get("rmse_approach_mm"))
            if want is None:
                continue
            got = float(np.median([x["rmse_approach_mm"]
                                   for x in out["arms"][b]["P0 [sep,closing]"]
                                   if x["subject"] == s]))
            gate.append(dict(builder=b, subject=s, got=round(got, 6),
                             want=round(float(want), 6)))
    worst = max((abs(g["got"] - g["want"]) for g in gate), default=float("nan"))
    out["reproduction_gate"] = dict(
        what="P0 approach RMSE per fold per builder vs loso_n8 kmp_gated",
        worst_abs_delta_mm=worst, passes=bool(worst < 1e-6), per_fold=gate)

    OUT.write_text(json.dumps(out, indent=1, default=float))

    print(f"\nreproduction gate (P0 vs loso_n8): worst |Δ| = {worst:.3e} mm  "
          f"{'PASS' if worst < 1e-6 else 'FAIL'}")
    d = out["summary"]["_demonstration"]
    for b in out["summary"]:
        if b.startswith("_"):
            continue
        print(f"\n--- reference builder: {b} ---")
        print(f"{'arm':16} {'RMSE':>7} {'onface':>7} {'accept':>7} {'arr+f':>7} "
              f"{'never':>6} {'place':>6} {'along':>7} {'over10':>7} {'v*':>8} "
              f"{'jerk':>7}")
        print(f"{'demonstration':16} {'—':>7} {d['on_face_pct']:6.1f}% "
              f"{d['accept_pct']:6.1f}% {'—':>7} {'—':>6} {'—':>6} {'—':>7} "
              f"{'—':>7} {d['v_star_mps']:8.4f} {d['jerk_rms']:7.1f}")
        for a in ALL_ARMS:
            r = out["summary"][b][a]
            ap = f"{r['accept_pct']:6.1f}%" if r["accept_pct"] is not None else f"{'—':>7}"
            print(f"{a:16} {r['rmse_approach_mm']:7.2f} {r['on_face_pct']:6.1f}% "
                  f"{ap} {r['arrives_and_on_face_pct']:6.1f}% "
                  f"{r['never_arrives_rate']:6.3f} {r['place_mm']:6.2f} "
                  f"{r['along_mm']:7.2f} {r['overshoot_over_10mm_pct']:6.1f}% "
                  f"{r['v_star_mps']:8.4f} {r['jerk_rms']:7.1f}")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
