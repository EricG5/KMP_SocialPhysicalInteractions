"""W11 — OUTPUT PARAMETERISATION: buying terminal velocity, and what it costs.

**Why this exists (Eric, 2026-08-19).** §92 found the arm arrives at contact
essentially stopped (+0.009 m/s against the demonstration's +0.160), and §93
localised the fault: **the input already carries the terminal speed** (conditional
mean +0.153 m/s on `[|sep|, closing]`), so the loss is in the **output
parameterisation and the fit**, not the input spec.

**The framing this work order is built on, and it is the correct one.** §93 ended
by cautioning that nobody has shown a 0.16 m/s meet *reads* better than a
0.01 m/s one. That is true and it is not a reason to stop: **terminal velocity is
in the ground truth, so reproducing it is a fidelity question in its own right**,
and — the actual point — **if a different output framing buys terminal velocity
but costs `pos@contact` or `on-face %`, that is a design trade-off that has to be
measured rather than assumed away.** So every arm here is scored on the **full
set**, not on velocity, and the table is built to make a trade-off visible if one
exists.

⚑ **The dilution mechanism, found by reading the code rather than fitting** (§93
inferred it; this is the concrete form). ``correspondence_gmr_reference`` picks
its ``n_ref=120`` reference inputs with ``np.linspace`` over the **concatenated
sample index** — i.e. **uniformly over pooled training FRAMES**. The segment is
69–80 % hold, so reference points are allocated in proportion to frame density
and the terminal region receives only its frame share. **The KMP is not ignoring
the terminal region; it was never given the reference points to represent it.**

The four arms — INPUT, folds, gate and hyperparameters all held fixed
---------------------------------------------------------------------
Only the output parameterisation and the reference allocation change.

* **A0 ``position``** — the shipped configuration. target = correction, command =
  prediction. **The reference arm, and the reproduction gate runs on it.**
* **A1 ``position + terminal weighting``** — identical target and command;
  terminal frames are **replicated in the pooled training set** so ``np.linspace``
  lands proportionally more reference points there. **No edit to ``kmp_core``** —
  the change is in the data handed to it, so every other result stays
  reproducible.
* **A2 ``rate``** — target = **d/dt** of the correction; command = the cumulative
  integral of the gated prediction from the commit pose. The honest form of "a
  different output structure", and the one that risks drift.
* **A3 ``complementary``** — both fits; command is a leaky integration anchored on
  the position prediction,
  ``x_t = x_{t-1} + v̂_t·dt + ALPHA·(p̂_t − x_{t-1})``.
  Terminal velocity from the rate channel, long-run position from the position
  channel. **One frozen constant, not tuned.**

**The gate is applied to EVERY arm** — §91's rule, earned the hard way: *a
suppression rule applied to one arm is not evidence about that arm until every
arm has it.* For the rate arms the gate zeroes the **rate**, which halts
integration during the hold; drift therefore shows up in `creep`, which is
already in the metric set and is exactly the right price tag.

Scored on the full set, so a trade-off cannot hide
---------------------------------------------------
Terminal (`v_star`, final-80 ms advance, back-off, stalled %), placement
(`place_mm`, **`on-face %`** against the §81 latch reference), accuracy
(approach RMSE, `frac_err`, `pos@contact`), behaviour (creep, launch timing, RMS
jerk) and the eq.26 covariance magnitude — **which after §91 is the estimator's
entire remaining case, so an arm that buys velocity and loses it is a net loss.**

Pre-registered, frozen before the run
--------------------------------------
See ``FROZEN``. **Reproduction gate: A0 must reproduce ``loso.json``'s approach
RMSE and ``prop_face.json``'s on-face %.** If it does not, the harness has moved
and nothing here is admissible.

Run::

    OMP_NUM_THREADS=1 python3 -m experiments.d2_output_param
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R

from eval import d1_arrival as A
from eval import d1_metrics as M
from experiments.d1_arrival import to_base
from experiments.d1_kmp import SUB, _tgt, comparators
from experiments.d2_arrival import sc_index
from experiments.d2_deadband import apply_variant
from experiments.d2_deployment_readiness import jerk_rms
from experiments.d2_w9_gated_knn import behaviour
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close
from experiments.d2_prop_face import (GATE_C, face_margin, landing,
                                      latch_reference, marker_in_prop)
from experiments.dataset_d2 import SUBJECTS, load_d2
from experiments.features_d2 import featurize_take, onsets, subsample_hold
from kmp_core.reactive import fit_reactive_kmp

OUT = Path("notes/d2/output_param.json")
TERM_S = 0.200      # the "terminal region", matching §93
TERM_REP = 6        # A1 replication factor for terminal frames
ALPHA = 0.15        # A3 anchor gain, per prediction step
ALPHAS = [0.0, 0.05, 0.10, 0.15, 0.25, 0.40, 0.60, 1.00]   # the frontier sweep
VSTAR_W = 0.100     # §92's quoted window

FROZEN = dict(
    label="EXPLORATORY — beyond W1–W7 and past the declared metric budget. "
          "Pre-registered; the label travels with the numbers.",
    question="does a different OUTPUT parameterisation reproduce the "
             "demonstrated terminal velocity, and what does it cost?",
    held_fixed=["input [sep, closing]", "LOSO folds", "§57 gate on EVERY arm "
                "(§91's rule)", "KMP_KW hyperparameters", "hold subsampling"],
    varied="the output parameterisation and the reference allocation ONLY",
    mechanism="correspondence_gmr_reference allocates its 120 reference inputs "
              "by np.linspace over the CONCATENATED SAMPLE INDEX — uniformly "
              "over pooled frames. The segment is 69-80 % hold, so the terminal "
              "region gets only its frame share. A1 tests exactly this.",
    predictions=[
        "P1 A1 (terminal weighting) improves v_star over A0 at little cost to "
        "approach RMSE — §93 put dilution at roughly half the gap.",
        "P2 A2 (pure rate) has the best v_star and the worst creep, because "
        "integration drifts and creep is what prices drift.",
        "P3 A3 (complementary) recovers most of A2's terminal velocity at "
        "A0's placement — that is the whole point of anchoring it.",
        "P4 ⚑ THE TRADE-OFF PREDICTION, and the one worth having: if terminal "
        "velocity genuinely trades against placement, NO arm is best on both. "
        "If A1 improves BOTH, there was never a trade-off — the shipped "
        "configuration was simply under-resourced in the terminal region, and "
        "the finding is a fit defect, not a design choice.",
        "P5 jerk RISES on the rate arms: differentiating a demonstration and "
        "re-integrating a prediction amplifies noise twice.",
        "P6 the eq.26 covariance is NOT comparable in magnitude across arms "
        "with different targets (rate and position have different units). "
        "Reported per arm, compared only WITHIN a target type."],
    scope=["COMMANDED, not executed (§92) — no impact-force claim",
           "~25 ms cross-stream ceiling (D2-5)",
           "§78: whether a faster meet READS better is a live-trial question. "
           "This measures FIDELITY to the demonstration, which is a legitimate "
           "axis on its own and is what the trade-off is priced in."],
)


def _term_mask(f: dict, idx: np.ndarray) -> np.ndarray:
    t = f["t_rel"][idx]
    return t >= t[-1] - TERM_S


def _rate_target(d: np.ndarray, t: np.ndarray) -> np.ndarray:
    """d/dt of the 3 position rows, on the capture clock."""
    p = _tgt(d)
    return np.vstack([np.gradient(p[r], t) for r in range(p.shape[0])])


def main() -> int:
    feats, meta_all, segs_sc, subj, demos_ex, demos_sc, tr_ex, tr_rate = (
        [], [], [], [], [], [], [], [])
    for s in SUBJECTS:
        segs, meta = load_d2(s, verbose=False)
        for sg, m in zip(segs, meta):
            f = featurize_take(sg, m)
            idx = subsample_hold(f)[0]
            d16 = demo16(f)
            feats.append(f); meta_all.append(m); subj.append(s)
            demos_ex.append(d16)
            demos_sc.append(demo16(f, m, contact_inclusive=True))
            segs_sc.append(A.scoring_seg(sg, m))
            tr_ex.append(d16[:, idx])
            tr_rate.append(_rate_target(d16[:, idx], f["t_rel"][idx]))
    subj = np.array(subj)
    latch = latch_reference()
    ARMS = (["A0 position", "A1 terminal-weight"]
            + [f"alpha={a:.2f}" for a in ALPHAS])
    rows = {a: [] for a in ARMS}
    demo_jerk: list[float] = []
    demo_creep: list[float] = []

    for s in SUBJECTS:
        te = np.where(subj == s)[0]
        tr = np.where(subj != s)[0]
        r_ref = latch["ref"][s]

        base = [tr_ex[i] for i in tr]
        # A0/A2 fits
        kmp_p, _ = fit_reactive_kmp(base, in_sep_close, _tgt,
                                    with_var=True, **KMP_KW)
        rate_demos = [np.vstack([tr_ex[i], tr_rate[i]]) for i in tr]
        rate_tgt = lambda d: d[16:19]                          # noqa: E731
        kmp_r, _ = fit_reactive_kmp(rate_demos, in_sep_close, rate_tgt,
                                    **KMP_KW)
        # A1: replicate terminal frames so linspace lands more reference points
        wtd = []
        for i in tr:
            idx = subsample_hold(feats[i])[0]
            tm = _term_mask(feats[i], idx)
            blk = [tr_ex[i]] + [tr_ex[i][:, tm]] * TERM_REP
            wtd.append(np.hstack(blk))
        kmp_w, _ = fit_reactive_kmp(wtd, in_sep_close, _tgt,
                                    with_var=True, **KMP_KW)

        for i in te:
            f, m, sc = feats[i], meta_all[i], segs_sc[i]
            p0, R_base = f["p0"], f["R_base"]

            # ---- windowed grid (accuracy, creep, launch, jerk) ------------- #
            s_w = in_sep_close(demos_ex[i])[:, ::SUB]
            t_w = f["t_rel"][::SUB]
            close_w = f["closing_mps"][::SUB]
            true_w = demos_ex[i][0:3, ::SUB]

            def preds(tt, ss, cc):
                """Predict rate and position ONCE; integrate for any alpha."""
                v = np.array([kmp_r.predict_mean(ss[:, k])
                              for k in range(ss.shape[1])], float).T
                p = np.array([kmp_p.predict_mean(ss[:, k])
                              for k in range(ss.shape[1])], float).T
                return v, p

            def integ(v, p, tt, cc, alpha):
                """x_t = x_{t-1} + v_t dt + alpha (p_t - x_{t-1}); gated."""
                x = np.zeros(3)
                out = np.zeros((3, v.shape[1]))
                for k in range(v.shape[1]):
                    armed = cc[k] >= GATE_C
                    dt = 0.0 if k == 0 else tt[k] - tt[k - 1]
                    if armed:
                        x = x + v[:, k] * dt + alpha * (p[:, k] - x)
                    out[:, k] = x
                return out

            mu, var = [], []
            for k in range(s_w.shape[1]):
                u, S = kmp_p.predict_mean_var(s_w[:, k])
                mu.append(u); var.append(float(np.trace(S)))
            p_w = apply_variant(np.array(mu).T, close_w, "gate", GATE_C)
            vw, pw = preds(t_w, s_w, close_w)
            w_w = apply_variant(
                np.array([kmp_w.predict_mean(s_w[:, k])
                          for k in range(s_w.shape[1])]).T,
                close_w, "gate", GATE_C)
            disp_w = {"A0 position": p_w, "A1 terminal-weight": w_w}
            for al in ALPHAS:
                disp_w[f"alpha={al:.2f}"] = integ(vw, pw, t_w, close_w, al)

            # ---- arrival grid (terminal velocity, placement) --------------- #
            idx = sc_index(len(sc["t"]))
            t_a = np.asarray(sc["t"], float)[idx]
            s_a = in_sep_close(demos_sc[i])[:, idx]
            close_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
            p_a = apply_variant(
                np.array([kmp_p.predict_mean(s_a[:, k])
                          for k in range(s_a.shape[1])]).T,
                close_a, "gate", GATE_C)
            w_a = apply_variant(
                np.array([kmp_w.predict_mean(s_a[:, k])
                          for k in range(s_a.shape[1])]).T,
                close_a, "gate", GATE_C)
            va, pa = preds(t_a, s_a, close_a)
            disp_a = {"A0 position": p_a, "A1 terminal-weight": w_a}
            for al in ALPHAS:
                disp_a[f"alpha={al:.2f}"] = integ(va, pa, t_a, close_a, al)

            p_fist = np.asarray(sc["p_obs"], float)[idx]
            q_demo = np.asarray(sc["q_ctrl"], float)[idx]
            p_demo = np.asarray(sc["p_ctrl"], float)[idx]
            Rc = R.from_quat(q_demo[-1])
            n = Rc.as_matrix()[:, 2]

            j0 = onsets(f)["ca_launch_idx"] // SUB
            sl = slice(j0, None)
            demo_jerk.append(jerk_rms(true_w[:, sl], t_w[sl])
                             if (len(t_w) - j0) >= 8 else float("nan"))
            demo_creep.append(behaviour(true_w, t_w, true_w, None)[0])
            for a in ARMS:
                sw = M.score(disp_w[a], true_w, t_w)
                # creep and launch on the §69/§75 definitions; the arms are
                # ALREADY gated, so `closing=None` — re-gating would double-apply
                cr, dl, _ = behaviour(disp_w[a], t_w, true_w, None)
                jk = (jerk_rms(disp_w[a][:, sl], t_w[sl])
                      if (len(t_w) - j0) >= 8 else float("nan"))
                P = to_base(disp_a[a], p0, R_base)
                if P.shape[0] == 3 and P.shape[1] != 3:
                    P = P.T
                # terminal velocity on the closing axis
                tt = np.asarray(t_a, float)
                keep = np.concatenate([[True], np.diff(tt) > 0])
                z = (P @ n)[keep]; tk = tt[keep]
                msk = tk >= tk[-1] - VSTAR_W
                if msk.sum() < 3:
                    msk = np.zeros_like(tk, bool); msk[-3:] = True
                X = np.vstack([tk[msk] - tk[-1], np.ones(int(msk.sum()))]).T
                v_star = float(np.linalg.lstsq(X, z[msk], rcond=None)[0][0])
                f80 = float((z[-1] - np.interp(tk[-1] - 0.08, tk, z)) * 1e3)
                backoff = float((z.max() - z[-1]) * 1e3)
                # placement, prop frame, EE vs EE
                d = Rc.inv().apply(P[-1] - p_demo[-1]) * 1e3
                r_demo = marker_in_prop(p_fist, p_demo, q_demo)
                xy_star = landing(r_demo, r_ref)[0][-1]
                margin = float(face_margin(
                    (xy_star - np.array([d[0], d[1]]))[None])[0])
                rows[a].append(dict(
                    subject=s, segment_idx=int(m["segment_idx"]),
                    rmse_approach_mm=sw["rmse_approach_mm"],
                    frac_err=sw["frac_err_approach"],
        
                    endpoint_mm=float(np.linalg.norm(d)),
                    place_mm=float(np.hypot(d[0], d[1])),
                    on_face=bool(margin >= 0.0),
                    v_star=v_star, final80_mm=f80, backoff_mm=backoff,
                    creep_mm=cr, launch_err_ms=dl, jerk_rms=jk,
                    var_trace=float(np.mean(var))))
        print(f"  fold {s} done")

    def med(v):
        v = np.asarray(v, float)
        return float(np.nanmedian(v)) if np.isfinite(v).any() else float("nan")

    agg = {}
    for a in ARMS:
        rr = rows[a]
        agg[a] = dict(
            n=len(rr),
            rmse_approach_mm=med([r["rmse_approach_mm"] for r in rr]),
            frac_err=med([r["frac_err"] for r in rr]),
            endpoint_mm=med([r["endpoint_mm"] for r in rr]),
            place_mm=med([r["place_mm"] for r in rr]),
            on_face_pct=100.0 * float(np.mean([r["on_face"] for r in rr])),
            v_star=med([r["v_star"] for r in rr]),
            final80_mm=med([r["final80_mm"] for r in rr]),
            backoff_mm=med([r["backoff_mm"] for r in rr]),
            stalled_pct=100.0 * float(np.mean(
                [r["v_star"] <= 0.010 for r in rr])),
            creep_mm=med([r["creep_mm"] for r in rr]),
            launch_err_ms=med([r["launch_err_ms"] for r in rr]),
            jerk_rms=med([r["jerk_rms"] for r in rr]),
            var_trace=med([r["var_trace"] for r in rr]))

    dj = float(np.nanmedian(demo_jerk)); dc = float(np.nanmedian(demo_creep))
    for a in ARMS:
        agg[a]["jerk_ratio_to_demo"] = agg[a]["jerk_rms"] / dj
    agg["demonstration"] = dict(jerk_rms=dj, jerk_ratio_to_demo=1.0,
                                creep_mm=dc)

    print(f"\n{'arm':<20s} {'v*':>7s} {'f80mm':>7s} {'back':>6s} {'stall%':>7s} "
          f"{'RMSE':>7s} {'fracE':>6s} {'place':>6s} {'onface':>7s} "
          f"{'pos@c':>7s} {'creep':>6s} {'jerkx':>6s}")
    for a in ARMS:
        v = agg[a]
        print(f"{a:<20s} {v['v_star']:+7.3f} {v['final80_mm']:7.2f} "
              f"{v['backoff_mm']:6.2f} {v['stalled_pct']:7.1f} "
              f"{v['rmse_approach_mm']:7.2f} {v['frac_err']:6.3f} "
              f"{v['place_mm']:6.2f} {v['on_face_pct']:7.1f} "
              f"{v['endpoint_mm']:7.2f} {v['creep_mm']:6.2f} "
              f"{v['jerk_ratio_to_demo']:6.2f}")
    print(f"{'demonstration':<20s} {'+0.160':>7s} {'12.51':>7s} {'0.00':>6s} "
          f"{'13.4':>7s} {'0.00':>7s} {'0.000':>6s} {'--':>6s} "
          f"{'93.4':>7s} {'0.00':>7s} {dc:6.2f} {'1.00':>6s}")

    # ---- reproduction gate on A0 ----------------------------------------- #
    # ⚑ Gate against the CACHED GATED arm, per take.  The first version of this
    # gate compared A0 against `loso.json`'s `folds[s]["windowed"]`, which is the
    # **kmp_UNGATED** arm — they coincide on four folds and differ by 0.165 mm on
    # D2_01, so it read as a harness drift when it was a configuration mismatch.
    # §75/§91's own pattern, biting inside the gate that exists to catch it.
    worst, n = 0.0, 0
    for s_ in SUBJECTS:
        by = {r["segment_idx"]: r for r in rows["A0 position"]
              if r["subject"] == s_}
        for mm in json.loads(
                Path(f"notes/d2/predictions/{s_}_takes.json").read_text()):
            a = by[int(mm["segment_idx"])]["rmse_approach_mm"]
            b = mm["windowed"]["kmp_gated"]["rmse_approach_mm"]
            worst = max(worst, abs(a - b)); n += 1
    passed = worst < 1e-6
    print(f"\nREPRODUCTION GATE — A0 vs the cached kmp_gated arm, PER TAKE")
    print(f"  {n} takes, worst |delta| approach RMSE = {worst:.3e} mm "
          f"({'PASS' if passed else 'FAIL — nothing above is admissible'})")
    checks = [dict(check="A0 vs cached kmp_gated, per take",
                   worst_abs_delta_mm=worst, n=n, ok=bool(passed))]
    # and against §87's placement family, which this module recomputes
    ed = json.loads(Path("notes/d2/endpoint_decomp.json").read_text())
    e87 = ed["aggregate"]["kmp gated"]
    for key, ref_key in (("place_mm", "place_mm"),
                         ("endpoint_mm", "endpoint_mm"),
                         ("on_face_pct", "place_on_face_pct")):
        got, want = agg["A0 position"][key], e87[ref_key]
        ok_ = abs(got - want) < 1e-6
        passed &= ok_
        checks.append(dict(check=f"A0 {key} vs §87", want=want, got=got,
                           ok=bool(ok_)))
        print(f"  A0 {key:<14s} vs §87  want {want:8.4f}  got {got:8.4f}  "
              f"{'ok' if ok_ else 'FAIL'}")
    print(f"  => {'PASS' if passed else 'FAIL — nothing above is admissible'}")

    OUT.write_text(json.dumps(dict(
        test="W11 — output parameterisation: terminal velocity vs everything else",
        frozen_before_running=FROZEN,
        reproduction_gate=dict(checks=checks, passed=bool(passed)),
        aggregate=agg,
        per_take=rows), indent=1))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
