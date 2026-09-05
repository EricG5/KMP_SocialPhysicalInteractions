#!/usr/bin/env python3
"""D3 — does an INTERACTION-PHASE input improve the KMP?  LOSO, 8 bodies.

EXPLORATORY, past the declared budget, pre-registered here before running.

The question (Eric, 2026-08-26)
-------------------------------
    *"Can an added input relating to the current proximity of the CA and OA (or
    another representation of interaction phase) improve the performance of the
    KMP?"*

Not "does it fix the terminal velocity" — that is one symptom.  The baseline is
**D3's own shipped LOSO** (``notes/d3/loso_n8.json``, 8 folds, 7 training bodies
each), and the arms are scored on the **whole metric set it reports**: approach
RMSE, ``frac_err``, ``never_arrives``, on-face %, plus the placement/lag
decomposition and the terminal-velocity pair.  An input that buys phase and
costs placement is a trade to be priced, not a win or a loss.

The mechanism being tested
--------------------------
The shipped input is ``[sep_to_commit, closing_speed]`` and the output is a
correction relative to the **frozen commit**.  Both sides are anchored on the
same fixed point, so the map is a **static field**: one fist position ⇒ one
commanded EE pose, with no state saying how far through the interaction the arm
already is.  §92/§96/§99.7 measured the consequence — the arm reaches maximum
extension *before* ``t*`` and backs off — and §96 called it structural **for a
position output**.  ⚑ §96 tested that on the OUTPUT side and on ONE input arm
(B4 progress, on D2).  **This is the input side, on D3, with three different
phase representations.**

Four phase representations, three of them causal
------------------------------------------------
``P0 [sep, closing]``
    The shipped input.  **The reproduction gate runs on it** — it must reproduce
    ``loso_n8.json``'s ``invariant`` fold numbers exactly, or nothing below is
    readable.

``P1 progress`` — ``1 − min(sep so far) / sep(0)``
    Causal, monotone, dimensionless, zero enrollment.  D2's §96 B4 arm, which
    was the *only* branch-B arm to move ``v*`` at near-zero placement cost, and
    which has never been run on D3.

``P2 gap (closed loop)`` — ``|p_fist(t) − p_ee(t)|``
    Eric's proposal.  ⚑ **This is a feedback law**: ``gap = |sep − corr|`` and
    ``corr`` is the output.  At test time the gap is recomputed each step from
    the arm's **own previous commanded EE**, with the §57 gate applied *inside*
    the loop because the gated command is what actually executes and therefore
    what feeds back.

``P3 gap (teacher-forced)`` — the same model, scored with the DEMONSTRATED EE
    ⛔ **LEAKAGE DIAGNOSTIC, NEVER A RESULT.**  It is the *upper bound* P2 is
    chasing: the difference P3 − P2 is exactly the part of the gap's information
    that the arm cannot recover causally from its own state.

``P4 elapsed`` — time since OA onset
    A phase representation with **no spatial content at all**.  It is the
    control that separates *"phase helps"* from *"a second distance channel
    helps"*: if P4 matches P1, what the map wanted was a clock, not geometry.

Channel scaling — declared, set from the definition, not tuned
---------------------------------------------------------------
``fit_reactive_kmp`` uses ONE kernel width over the whole input vector
(``kh_from_inputs`` on the median pairwise square distance), so a channel's
numeric range decides its weight.  Separation spans ~0.6 m.  Each phase channel
is therefore scaled so its **definition range** spans ~0.5 m-equivalent —
``progress ∈ [0,1] × 0.5``, ``elapsed`` (s) ``× 0.25`` — which is the same thing
``TAU = 0.1`` does for closing speed.  ``gap`` is already a distance in metres
and is left alone.  ⚑ **These are set once from the channel definition and are
NOT swept**; a sweep would be tuning the new arms against a frozen baseline.

⛔ What this run CANNOT do, stated before it is read
-----------------------------------------------------
* ``cov_median`` and ``support_dist`` are **functions of the input space**, so
  they are **NOT comparable between arms of different dimensionality** (§90.3).
  They are recorded per arm for within-arm reference and must not be ranked.
  Whether a phase arm keeps the §70 covariance gate — the KMP's one unique
  claim (§89.5) — is a **separate run** on the §70 amplification design, and it
  is the gate any adoption decision must pass.
* ``never_arrives`` is a **paired, single-reference** statistic — valid comparing
  arms on the same takes, invalid fold-to-fold.
* Terminal velocity is **COMMANDED, not executed** (hardware check 2).
* ⚑ D3's per-subject demonstrated ``v*`` spans **−0.063 → +0.274 m/s**, so the
  pooled median hides folds with no terminal velocity to reproduce.  ``v*`` is
  therefore reported **per fold as well as pooled**, and read against **that
  fold's own demonstration**, never against the corpus median.

Run::

    OMP_NUM_THREADS=1 python3 -m experiments.d3_phase_input
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as R

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import eval.d1_arrival as A                                          # noqa: E402
import eval.d1_metrics as M                                          # noqa: E402
from experiments.d1_arrival import to_base                           # noqa: E402
from experiments.d1_kmp import SUB, _tgt                             # noqa: E402
from experiments.d2_arrival import sc_index                          # noqa: E402
from experiments.d2_contact_velocity import (                        # noqa: E402
    EDGE_TRIM, QUOTE_W, STALL_EPS, _at, _slope_series,
)
from experiments.d2_deadband import apply_variant                    # noqa: E402
from experiments.d2_deployment_readiness import jerk_rms              # noqa: E402
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close          # noqa: E402
from experiments.d2_prop_face import (eval_instant, face_margin,     # noqa: E402
                                      landing, marker_in_prop)
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_contact_offset import run as offset_run          # noqa: E402
from experiments.d3_loso import GATE_C                               # noqa: E402
from experiments.d3_ref_construction import (                        # noqa: E402
    input_sorted_gmr_reference,
)
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import (featurize_take, onsets,         # noqa: E402
                                     subsample_hold)
from kmp_core.reactive import fit_reactive_kmp                       # noqa: E402

OUT = Path("notes/d3/phase_input.json")

PROGRESS_SCALE = 0.5        # progress in [0,1] -> [0, 0.5] m-equivalent
ELAPSED_SCALE = 0.25        # seconds -> ~[0, 0.75] m-equivalent on a 3 s take
DIVERGE_MM = 300.0          # a commanded correction this large is a runaway

# Rows appended to demo16 by `extend`.
R_GAP, R_PROG, R_ELAP = 16, 17, 18

ARMS = ("P0 [sep,closing]", "P1 progress", "P2 gap (closed loop)",
        "P3 gap (teacher-forced)", "P4 elapsed")
QUOTABLE = ("P0 [sep,closing]", "P1 progress", "P2 gap (closed loop)",
            "P4 elapsed")


def in_p0(d):
    return np.vstack([d[6:9], d[15:16]])


def in_prog(d):
    return np.vstack([d[6:9], d[15:16], d[R_PROG:R_PROG + 1]])


def in_gap(d):
    return np.vstack([d[6:9], d[15:16], d[R_GAP:R_GAP + 1]])


def in_elap(d):
    return np.vstack([d[6:9], d[15:16], d[R_ELAP:R_ELAP + 1]])


INPUT_FN = {"P0 [sep,closing]": in_p0, "P1 progress": in_prog,
            "P2 gap (closed loop)": in_gap, "P3 gap (teacher-forced)": in_gap,
            "P4 elapsed": in_elap}
# P2 and P3 are the SAME fitted model, differing only in how it is queried.
MODEL_OF = {a: ("P2 gap (closed loop)" if a == "P3 gap (teacher-forced)" else a)
            for a in ARMS}


def extend(d16: np.ndarray, f: dict, contact_inclusive: bool) -> np.ndarray:
    """Append the three phase channels as rows 16 / 17 / 18.

    ``gap`` is TEACHER-FORCED here — from the demonstrated EE.  That is correct
    for TRAINING (behaviour cloning) and correct for the P3 diagnostic; the P2
    arm never uses this row at test time, it rolls its own out.
    """
    sep, corr = d16[6:9], d16[0:3]
    gap = np.linalg.norm(sep - corr, axis=0)

    run = np.minimum.accumulate(np.linalg.norm(sep, axis=0))
    prog = PROGRESS_SCALE * (1.0 - run / max(float(run[0]), 1e-6))

    t = f["t_rel"]
    oa = onsets(f)["oa_onset_idx"]
    el = np.maximum(t - t[oa], 0.0)
    if contact_inclusive:                       # pad the appended contact frame
        el = np.append(el, el[-1])
    el = ELAPSED_SCALE * el[:d16.shape[1]]
    return np.vstack([d16, gap[None], prog[None], el[None]])


def rollout(kmp, S_phase: np.ndarray, closing: np.ndarray, gap_scale: float = 1.0):
    """Closed-loop prediction for the gap arm.  Returns ``(pred, var)``.

    ``S_phase`` = ``[sep(3); tau*closing(1); <ignored>]`` — the gap row is
    REPLACED each step by one computed from the arm's own previous command.
    First step uses ``corr = 0``, which is exact: the segment starts at commit.
    """
    n = S_phase.shape[1]
    armed = np.cumsum(closing > GATE_C) > 0
    out = np.zeros((3, n))
    var = np.zeros(n)
    corr = np.zeros(3)
    for k in range(n):
        s = S_phase[:, k].copy()
        s[4] = gap_scale * float(np.linalg.norm(S_phase[:3, k] - corr))
        mu, sg = kmp.predict_mean_var(s)
        var[k] = float(np.trace(sg))
        corr = np.asarray(mu, float)[:3] if armed[k] else np.zeros(3)
        out[:, k] = corr
    return out, var


def open_loop(kmp, S: np.ndarray, closing: np.ndarray):
    """Standard query + the §57 gate applied post-hoc (identical in effect)."""
    mu, var = [], []
    for k in range(S.shape[1]):
        m_, s_ = kmp.predict_mean_var(S[:, k])
        mu.append(np.asarray(m_, float)[:3])
        var.append(float(np.trace(s_)))
    return (apply_variant(np.array(mu).T, closing, "gate", GATE_C),
            np.array(var))


def terminal(P, t_idx, nrm, t_star) -> dict:
    P = np.asarray(P, float)
    if P.shape[0] == 3 and P.shape[1] != 3:
        P = P.T
    t, v = _slope_series(P, t_idx, nrm, QUOTE_W)
    core = v[EDGE_TRIM:-EDGE_TRIM] if v.size > 2 * EDGE_TRIM else v
    z = P @ nrm
    return dict(v_star=_at(t, v, t_star),
                v_peak=float(np.nanmax(core)) if np.isfinite(core).any() else np.nan,
                backoff_mm=float((z.max() - z[-1]) * 1e3))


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
    r_bar = np.mean([r_bars[s] for s in subs], axis=0)
    S = sets(meta)
    TR = set(S["train"])
    SC = {i for i in S["score"] if meta[i]["cell"] != "A"}   # bump takes only

    base_kw = dict(KMP_KW)
    KMP_KW.clear()
    KMP_KW.update({**base_kw, "ref_builder": input_sorted_gmr_reference})

    rows = {a: [] for a in ARMS}
    demo_rows = []
    per_fold = {}

    for s in subs:
        te = [i for i in np.where(subj == s)[0] if i in SC]
        tr = [i for i in np.where(subj != s)[0] if i in TR]
        tr_demos = [demos_tr[i] for i in tr]

        models = {}
        for a in ("P0 [sep,closing]", "P1 progress", "P2 gap (closed loop)",
                  "P4 elapsed"):
            models[a], _ = fit_reactive_kmp(tr_demos, INPUT_FN[a], _tgt,
                                            with_var=True, **KMP_KW)
        print(f"  {s[3:5]}: fitted {len(models)} arms on {len(tr)} takes",
              flush=True)

        fold_cov = {a: [] for a in ARMS}
        for i in te:
            f, m, sc = feats[i], meta[i], segs_sc[i]
            p0, R_base = f["p0"], f["R_base"]

            # ---- windowed grid ----
            t_w = f["t_rel"][::SUB]
            true_w = demos_ex[i][0:3, ::SUB]
            close_w = f["closing_mps"][::SUB][:true_w.shape[1]]
            j0 = onsets(f)["ca_launch_idx"] // SUB
            sl = slice(j0, None)
            ok_j = (len(t_w) - j0) >= 8

            # ---- contact-inclusive grid ----
            idx = sc_index(len(sc["t"]))
            t_a = np.asarray(sc["t"], float)[idx]
            p_fist = np.asarray(sc["p_obs"], float)[idx]
            p_demo = np.asarray(sc["p_ctrl"], float)[idx]
            q_demo = np.asarray(sc["q_ctrl"], float)[idx]
            close_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
            Rc = R.from_quat(q_demo[-1])
            nrm = Rc.as_matrix()[:, 2]
            t_star = float(t_a[-1])

            r_demo = marker_in_prop(p_fist, p_demo, q_demo)
            xy_d, gap_d = landing(r_demo, refs[s])
            kd, _ = eval_instant(gap_d)
            demo_rows.append(dict(
                subject=s, segment_idx=int(m["segment_idx"]), cell=m["cell"],
                on_face=bool(face_margin(xy_d[kd][None])[0] >= 0),
                face_xy=[float(xy_d[kd][0]), float(xy_d[kd][1])],
                jerk=(jerk_rms(true_w[:, sl], t_w[sl]) if ok_j else float("nan")),
                **terminal(p_demo, t_a, nrm, t_star)))

            for a in ARMS:
                fn = INPUT_FN[a]
                S_w, S_a = fn(demos_ex[i])[:, ::SUB], fn(demos_sc[i])[:, idx]
                mdl = models[MODEL_OF[a]]
                if a == "P2 gap (closed loop)":
                    d_w, v_w = rollout(mdl, S_w, close_w)
                    d_a, _ = rollout(mdl, S_a, close_a)
                else:
                    d_w, v_w = open_loop(mdl, S_w, close_w)
                    d_a, _ = open_loop(mdl, S_a, close_a)

                sw = M.score(d_w, true_w, t_w)
                P = to_base(d_a, p0, R_base)
                Pn = np.asarray(P, float)
                if Pn.shape[0] == 3 and Pn.shape[1] != 3:
                    Pn = Pn.T
                dd = Rc.inv().apply(Pn[-1] - p_demo[-1]) * 1e3
                r_pr = marker_in_prop(p_fist, P, q_demo)
                xy, gp = landing(r_pr, refs[s])
                ke, _ = eval_instant(gp)
                arr = A.score_arrival(P, t_a, sc, m, r_bar)

                fold_cov[a].append(float(np.median(v_w)))
                rec = dict(
                    subject=s, segment_idx=int(m["segment_idx"]), cell=m["cell"],
                    rmse_approach_mm=sw["rmse_approach_mm"],
                    frac_err=sw["frac_err_approach"],
                    endpoint_mm=float(np.linalg.norm(dd)),
                    place_mm=float(np.hypot(dd[0], dd[1])),
                    along_mm=float(dd[2]),
                    on_face=bool(face_margin(xy[ke][None])[0] >= 0),
                    face_margin_mm=float(face_margin(xy[ke][None])[0]),
                    face_xy=[float(xy[ke][0]), float(xy[ke][1])],
                    never_arrives=bool(arr["never_arrives"]),
                    dt_ms=arr.get("dt_ms", float("nan")),
                    jerk=(jerk_rms(d_w[:, sl], t_w[sl]) if ok_j else float("nan")),
                    max_corr_mm=float(np.linalg.norm(d_a, axis=0).max() * 1e3))
                rec.update(terminal(P, t_a, nrm, t_star))
                rows[a].append(rec)

        per_fold[s] = dict(
            n_test=len(te), n_train=len(tr),
            demo_v_star=round(float(np.nanmedian(
                [r["v_star"] for r in demo_rows if r["subject"] == s])), 4),
            cov_median={a: round(float(np.median(fold_cov[a])), 4) for a in ARMS},
            arms={a: dict(
                rmse_approach_mm=round(float(np.nanmedian(
                    [r["rmse_approach_mm"] for r in rows[a]
                     if r["subject"] == s])), 3),
                on_face_pct=round(100.0 * float(np.mean(
                    [r["on_face"] for r in rows[a] if r["subject"] == s])), 1),
                v_star=round(float(np.nanmedian(
                    [r["v_star"] for r in rows[a] if r["subject"] == s])), 4))
                for a in ARMS})

    KMP_KW.clear(); KMP_KW.update(base_kw)

    def agg(r):
        vs = np.array([x["v_star"] for x in r], float)
        return dict(
            n=len(r),
            rmse_approach_mm=round(float(np.nanmedian(
                [x["rmse_approach_mm"] for x in r])), 3),
            frac_err=round(float(np.nanmedian([x["frac_err"] for x in r])), 3),
            on_face_pct=round(100.0 * float(np.mean(
                [x["on_face"] for x in r])), 1),
            never_arrives_rate=round(float(np.mean(
                [x["never_arrives"] for x in r])), 4),
            place_mm=round(float(np.nanmedian([x["place_mm"] for x in r])), 2),
            along_mm=round(float(np.nanmedian([x["along_mm"] for x in r])), 2),
            endpoint_mm=round(float(np.nanmedian(
                [x["endpoint_mm"] for x in r])), 2),
            v_star_mps=round(float(np.nanmedian(vs)), 4),
            v_peak_mps=round(float(np.nanmedian([x["v_peak"] for x in r])), 4),
            stalled_pct=round(100 * float(np.mean(np.abs(vs) < STALL_EPS)), 1),
            retreating_pct=round(100 * float(np.mean(vs < -STALL_EPS)), 1),
            backoff_median_mm=round(float(np.nanmedian(
                [x["backoff_mm"] for x in r])), 2),
            jerk_rms=round(float(np.nanmedian([x["jerk"] for x in r])), 2),
            arrives_and_on_face_pct=round(100.0 * float(np.mean(
                [(not x["never_arrives"]) and x["on_face"] for x in r])), 1),
            max_corr_mm=round(float(np.nanmax([x["max_corr_mm"] for x in r])), 1),
            diverged_takes=int(sum(x["max_corr_mm"] > DIVERGE_MM for x in r)))

    summary = {a: agg(rows[a]) for a in ARMS}
    dvs = np.array([r["v_star"] for r in demo_rows], float)
    summary["demonstration"] = dict(
        n=len(demo_rows),
        on_face_pct=round(100.0 * float(np.mean(
            [r["on_face"] for r in demo_rows])), 1),
        v_star_mps=round(float(np.nanmedian(dvs)), 4),
        v_peak_mps=round(float(np.nanmedian(
            [r["v_peak"] for r in demo_rows])), 4),
        jerk_rms=round(float(np.nanmedian(
            [r["jerk"] for r in demo_rows])), 2),
        retreating_pct=round(100 * float(np.mean(dvs < -STALL_EPS)), 1))

    # ---- reproduction gate: P0 must reproduce loso_n8's `invariant` arm ----
    ref = json.load(open("notes/d3/loso_n8.json"))["arms"]["invariant"]["folds"]
    gate = []
    for s, fd in per_fold.items():
        rr = ref.get(s, {})
        want = (rr.get("windowed", {}).get("kmp_gated", {})
                .get("rmse_approach_mm"))
        if want is not None:
            gate.append(dict(subject=s, got=fd["arms"]["P0 [sep,closing]"]
                             ["rmse_approach_mm"], want=round(float(want), 3)))
    worst = max((abs(g["got"] - g["want"]) for g in gate), default=float("nan"))

    out = dict(
        test="D3 — can an interaction-PHASE input improve the KMP?  LOSO, 8 bodies",
        status="EXPLORATORY, past the declared budget, pre-registered",
        question="Can an added input relating to the current CA<->OA proximity "
                 "(or another representation of interaction phase) improve the "
                 "performance of the KMP?  Baseline = D3's own shipped LOSO.",
        frozen=dict(
            baseline="notes/d3/loso_n8.json, `invariant` arm (order floor 0.000)",
            reference_builder="input_sorted_gmr_reference",
            hyperparameters="unchanged from D1/D2 — nothing re-tuned",
            gate=f"§57 closing-speed gate at {GATE_C}; for P2 applied INSIDE "
                 "the rollout, because the gated command is what feeds back",
            channel_scaling=dict(progress=PROGRESS_SCALE, elapsed=ELAPSED_SCALE,
                                 gap="metres, unscaled",
                                 rationale="one kernel width serves the whole "
                                           "input vector, so each phase channel "
                                           "is scaled to span ~0.5 m-equivalent "
                                           "like separation. Set from the "
                                           "channel definition, NOT swept."),
            leakage_rule="P3 is a LEAKAGE DIAGNOSTIC (gap is a function of the "
                         "output). P3 - P2 is the part the arm cannot recover "
                         "causally. Only P0/P1/P2/P4 are quotable.",
            quotable_arms=list(QUOTABLE),
            score_population="BUMP takes only (cell A never reaches the prop)",
            take_sets="experiments.d3_admission.sets",
            not_comparable_across_arms=[
                "cov_median and support distance are functions of the input "
                "space (§90.3) — recorded per arm, never ranked between arms",
                "never_arrives is paired and single-reference — valid within a "
                "fold, invalid fold-to-fold"],
            commanded="terminal velocity is COMMANDED, not executed",
            v_star_reading="D3's per-subject demonstrated v* spans -0.063 to "
                           "+0.274 m/s; read each fold against ITS OWN "
                           "demonstration, never the corpus median",
            cross_stream_ceiling_ms=25.0),
        reproduction_gate=dict(
            what="P0 approach RMSE per fold vs loso_n8 invariant kmp_gated",
            worst_abs_delta_mm=worst, passes=bool(worst < 1e-6),
            per_fold=gate),
        summary=summary, per_fold=per_fold, rows=rows, demo_rows=demo_rows)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, default=float))

    print(f"\nreproduction gate (P0 vs loso_n8 invariant): worst |d| = "
          f"{worst:.3e} mm  {'PASS' if worst < 1e-6 else 'FAIL'}\n")
    print(f"{'arm':26} {'RMSE':>7} {'frac':>6} {'onface':>7} {'never':>7} "
          f"{'along':>7} {'v*':>8} {'v_peak':>8} {'jerk':>8} {'arr+face':>9}")
    for a in ("demonstration",) + ARMS:
        r = summary[a]
        print(f"{a:26} {r.get('rmse_approach_mm', float('nan')):7.2f} "
              f"{r.get('frac_err', float('nan')):6.3f} "
              f"{r.get('on_face_pct', float('nan')):6.1f}% "
              f"{r.get('never_arrives_rate', float('nan')):7.3f} "
              f"{r.get('along_mm', float('nan')):7.2f} "
              f"{r['v_star_mps']:8.4f} {r['v_peak_mps']:8.4f} "
              f"{r.get('jerk_rms', float('nan')):8.2f} "
              f"{r.get('arrives_and_on_face_pct', float('nan')):8.1f}%")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
