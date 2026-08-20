"""W13 — can the POSITION output deliver terminal velocity? Branch B, untested until now.

**Why this exists (Eric, 2026-08-19).** §94 tested **one** of two branches and §95's
failure was written as if it closed the question. It did not.

**The mechanism, stated properly.** The KMP commands position:
``predict_mean(s) = k(s)ᵀ (K + λΣ)⁻¹ Y`` — kernel ridge over ``n_ref = 120``
reference points, isotropic Gaussian, **one global bandwidth**. So the commanded
velocity is never fitted; it is a byproduct::

    v(t) = ∇p̂(s) · ṡ(t)

— the **gradient of the learned position field along the query path**. That gives
exactly two families of fix:

* **(A) stop commanding position** — §94/§95. Works, costs 18 pts of on-face %,
  fails the covariance gate.
* **(B) steepen the field near contact** — keeps the position output, and keeps
  every property §95 protects. **This module.**

⚑ **The number that makes it sharp.** On the same data (§93.2, §92):

===========================================  ==========
``E[v | s]``  (conditional mean of the        **+0.153 m/s**
demonstrated terminal velocity given the
model's own input)
``∇E[p | s]·ṡ`` (what the field commands)     **+0.009 m/s**
===========================================  ==========

**The derivative of the regression is not the regression of the derivative**, and
here they differ by ~17×. §93.3 shows it independently on one estimator: position
output then differentiate gives +0.103, velocity output gives +0.171.

**And it is not KMP-specific.** ``knn k=100`` stalls on 44.8 % of takes with
5.47 mm of back-off; ``dist`` on 65.2 % with 3.26 mm. **Every conditional-mean
estimator in the comparison shows the same pathology** — it is what averaging over
takes that arrive at slightly different moments does to the terminal gradient.

The arms — the output FORM is unchanged, so §94.4's warning does not bite
--------------------------------------------------------------------------
Every arm below still commands a position correction, so ``on-face %``,
``place_mm`` and approach RMSE keep meaning what they meant. That is the whole
point of branch B and it is why these arms are comparable to the shipped tables
in a way §94's were not.

* **B0** — shipped (`kh_scale=1`). **The reproduction gate runs on it.**
* **B1 bandwidth** — ``kh_scale`` ∈ {2, 4, 8, 16}. ``kh = scale / median(pairwise
  sq-dist)`` and the kernel is ``exp(-h d²)``, so **larger scale ⇒ narrower kernel
  ⇒ less smoothing ⇒ steeper gradient**. The single cheapest test of "is the field
  simply over-smoothed?", and it has never been swept for the terminal region
  (§90 swept a *fixed* bandwidth, which is a different question).
* **B2 local-linear** — kernel-weighted **local-linear** fit on the same reference
  set, evaluated at the query. Textbook boundary-bias correction for a
  local-constant smoother. ⚑ §93.3's local-linear was on the **velocity** target;
  **a local-linear POSITION field has never been fitted.**
* **B3 joint [p; v]** — a **single** KMP with a 6-row output. Two readings: the
  position rows alone, and the within-model integration. The point is a **single
  coherent eq.26 covariance over both channels**, which is exactly what §95's
  two-model blend lacked — so if the covariance objection dissolves, it dissolves
  cleanly.
* **B4 progress input** — adds a causal monotone progress channel
  (``1 − min-separation-so-far / initial``) to the input. ⚑ §93.2 established the
  input carries terminal *velocity*; it says **nothing** about the **phase** fault
  (the arm peaking early), which is a trajectory-level property. This is the only
  arm that changes the input, and it is here because that gap was dismissed too
  fast.

The ceiling, and the stopping rule — both frozen before the run
----------------------------------------------------------------
§93.2 bounds what is achievable: only **39 %** of terminal-velocity variance is
explainable from the input, irreducible sd **0.075 m/s**. So the best attainable is
about **0.15 ± 0.075 m/s** — the demonstrated value. **The ceiling is not low.**

⚑ **STOPPING RULE, frozen:** if no branch-B arm moves ``v*`` beyond the noise
floor **while holding on-face % within ~2 points of the shipped 91.0**, the answer
is that this is a **structural property of commanding a smoothed conditional
mean**, not a tuning failure — and that is a clean publishable result, not a
negative one. **Do not then go looking for a sixth arm.**

Run::

    OMP_NUM_THREADS=1 python3 -m experiments.d2_terminal_fix
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as R

from eval import d1_arrival as A
from eval import d1_metrics as M
from experiments.d1_arrival import to_base
from experiments.d1_kmp import SUB, _tgt
from experiments.d2_arrival import sc_index
from experiments.d2_deadband import apply_variant
from experiments.d2_deployment_readiness import jerk_rms
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close
from experiments.d2_prop_face import (GATE_C, face_margin, landing,
                                      latch_reference, marker_in_prop)
from experiments.d2_w9_gated_knn import behaviour
from experiments.dataset_d2 import SUBJECTS, load_d2
from experiments.features_d2 import featurize_take, onsets, subsample_hold
from kmp_core.kernel import gaussian_block
from kmp_core.reactive import fit_reactive_kmp, kh_from_inputs

OUT = Path("notes/d2/terminal_fix.json")
KH_SCALES = [2.0, 4.0, 8.0, 16.0]
VSTAR_W = 0.100

FROZEN = dict(
    label="EXPLORATORY — W13, past the declared budget, pre-registered.",
    branch="B — steepen the learned POSITION field. The output FORM is unchanged, "
           "so on-face %, place_mm and approach RMSE keep their meaning (§94.4).",
    mechanism="v(t) = grad p_hat(s) . s_dot(t). Commanded velocity is the gradient "
              "of the position field along the query path — never fitted.",
    the_gap="E[v|s] = +0.153 m/s (§93.2) vs grad E[p|s].s_dot = +0.009 (§92). "
            "The derivative of the regression is not the regression of the "
            "derivative.",
    not_kmp_specific="knn stalls 44.8 %, dist 65.2 % — every conditional-mean "
                     "estimator shows it.",
    ceiling="39 % of terminal-velocity variance is explainable; irreducible sd "
            "0.075 m/s. Best attainable ~0.15 +/- 0.075, the demonstrated value.",
    stopping_rule="if no arm moves v* beyond the noise floor while holding "
                  "on-face within ~2 pts of 91.0, the finding is STRUCTURAL — a "
                  "property of commanding a smoothed conditional mean. Do NOT "
                  "then look for a sixth arm.",
    predictions=[
        "P1 bandwidth moves v* monotonically upward as the kernel narrows, and "
        "costs on-face % and RMSE — the same trade the alpha family showed, "
        "reached by a different route. If it does NOT move v*, over-smoothing is "
        "not the cause and B2/B3 are the only live arms.",
        "P2 local-linear beats local-constant on v* at equal on-face %, because "
        "boundary bias is the one part of the gap that is a KNOWN artefact.",
        "P3 the joint [p;v] position rows are NEARLY IDENTICAL to B0 — the "
        "Gaussian block kernel is block-diagonal, so the extra rows couple only "
        "through the ridge term. Stated so that a null result there is read as "
        "confirmation of the mechanism, not as a failed arm.",
        "P4 ⚑ the progress channel is the one that could fix PHASE rather than "
        "magnitude. If it raises v* AND reduces back-off, the fault was never "
        "the output at all and §93/§94's framing needs amending.",
        "P5 the whole branch fails the stopping rule — i.e. terminal velocity is "
        "structural. Stated as a real possibility, with the reading already "
        "agreed, so a null is not re-interpreted after the fact."],
)


def _tgt6(d):
    """[correction (3); d/dt correction (3)] — the joint output."""
    return np.vstack([d[0:3], d[16:19]])


def _progress(f: dict) -> np.ndarray:
    """Causal monotone progress: 1 - min-separation-so-far / initial. No enrollment."""
    sep = np.linalg.norm(f["X"][:3], axis=0)
    run = np.minimum.accumulate(sep)
    s0 = max(float(run[0]), 1e-6)
    return 1.0 - run / s0


def local_linear(ref_in, ref_mu, kh, s):
    """Kernel-weighted local-LINEAR fit on the reference set, evaluated at ``s``.

    The KMP mean is a local-CONSTANT object (kernel ridge on reference means); at
    the edge of the input manifold every reference point lies on one side, so the
    estimate — and, worse, its gradient — is flattened.  This is the textbook fix.
    """
    d = ref_in.T - s                                  # (N, I)
    w = np.exp(-kh * np.sum(d * d, axis=1))
    if w.sum() < 1e-12:
        return ref_mu[:, int(np.argmin(np.sum(d * d, axis=1)))]
    X = np.hstack([d, np.ones((d.shape[0], 1))])
    W = w[:, None]
    XtW = (X * W).T
    try:
        beta = np.linalg.solve(XtW @ X + 1e-9 * np.eye(X.shape[1]),
                               XtW @ ref_mu.T)
    except np.linalg.LinAlgError:
        return ref_mu @ w / w.sum()
    return beta[-1]                                   # intercept = value at s


def main() -> int:
    feats, meta_all, segs_sc, subj, demos_ex, demos_sc, tr_ex = [], [], [], [], [], [], []
    for s in SUBJECTS:
        segs, meta = load_d2(s, verbose=False)
        for sg, m in zip(segs, meta):
            f = featurize_take(sg, m)
            idx = subsample_hold(f)[0]
            t = f["t_rel"]
            d16 = demo16(f)
            p = _tgt(d16)
            v = np.vstack([np.gradient(p[r], t) for r in range(3)])
            pr = _progress(f)[None, :]
            d19 = np.vstack([d16, v, pr])              # rows 16:19 = v, 19 = progress
            d16sc = demo16(f, m, contact_inclusive=True)
            prsc = np.append(pr[0], pr[0][-1])[None, :]
            vsc = np.hstack([v, v[:, -1:]])
            feats.append(f); meta_all.append(m); subj.append(s)
            demos_ex.append(d19)
            demos_sc.append(np.vstack([d16sc, vsc, prsc]))
            segs_sc.append(A.scoring_seg(sg, m))
            tr_ex.append(d19[:, idx])
    subj = np.array(subj)
    latch = latch_reference()

    in_prog = lambda d: np.vstack([d[6:9], d[15:16], d[19:20]])   # noqa: E731

    ARMS = (["B0 shipped"] + [f"B1 kh x{k:g}" for k in KH_SCALES]
            + ["B2 local-linear", "B3 joint [p;v]", "B4 progress input"])
    rows = {a: [] for a in ARMS}
    demo_jerk = []

    for s in SUBJECTS:
        te = np.where(subj == s)[0]
        tr = np.where(subj != s)[0]
        base = [tr_ex[i] for i in tr]
        r_ref = latch["ref"][s]

        models = {}
        kmp0, info0 = fit_reactive_kmp(base, in_sep_close, _tgt, **KMP_KW)
        models["B0 shipped"] = kmp0
        for k in KH_SCALES:
            models[f"B1 kh x{k:g}"], _ = fit_reactive_kmp(
                base, in_sep_close, _tgt, kh_scale=k, **KMP_KW)
        kmp6, _ = fit_reactive_kmp(base, in_sep_close, _tgt6, **KMP_KW)
        models["B3 joint [p;v]"] = kmp6
        kmpP, _ = fit_reactive_kmp(base, in_prog, _tgt, **KMP_KW)
        models["B4 progress input"] = kmpP
        # B2 shares B0's reference set and bandwidth exactly — only the local
        # estimator differs, so the comparison isolates local-constant vs linear
        ref_in = info0["ref_inputs"]
        ref_mu = np.array([p["mu"] for p in kmp0.ref]).T
        kh0 = info0["kh"]

        def predict(arm, S):
            if arm == "B2 local-linear":
                return np.array([local_linear(ref_in, ref_mu, kh0, S[:, j])
                                 for j in range(S.shape[1])]).T
            mdl = models[arm]
            out = np.array([mdl.predict_mean(S[:, j])
                            for j in range(S.shape[1])]).T
            return out[:3] if arm == "B3 joint [p;v]" else out

        for i in te:
            f, m, sc = feats[i], meta_all[i], segs_sc[i]
            p0, R_base = f["p0"], f["R_base"]
            t_w = f["t_rel"][::SUB]
            close_w = f["closing_mps"][::SUB]
            true_w = demos_ex[i][0:3, ::SUB]
            j0 = onsets(f)["ca_launch_idx"] // SUB
            sl = slice(j0, None)
            ok_j = (len(t_w) - j0) >= 8
            demo_jerk.append(jerk_rms(true_w[:, sl], t_w[sl]) if ok_j else np.nan)

            idx = sc_index(len(sc["t"]))
            t_a = np.asarray(sc["t"], float)[idx]
            close_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
            p_fist = np.asarray(sc["p_obs"], float)[idx]
            q_demo = np.asarray(sc["q_ctrl"], float)[idx]
            p_demo = np.asarray(sc["p_ctrl"], float)[idx]
            Rc = R.from_quat(q_demo[-1]); n = Rc.as_matrix()[:, 2]

            for a in ARMS:
                fn = in_prog if a == "B4 progress input" else in_sep_close
                S_w = fn(demos_ex[i])[:, ::SUB]
                S_a = fn(demos_sc[i])[:, idx]
                d_w = apply_variant(predict(a, S_w), close_w, "gate", GATE_C)
                d_a = apply_variant(predict(a, S_a), close_a, "gate", GATE_C)

                sw = M.score(d_w, true_w, t_w)
                cr, dl, _ = behaviour(d_w, t_w, true_w, None)
                jk = jerk_rms(d_w[:, sl], t_w[sl]) if ok_j else float("nan")

                P = to_base(d_a, p0, R_base)
                if P.shape[0] == 3 and P.shape[1] != 3:
                    P = P.T
                tt = np.asarray(t_a, float)
                keep = np.concatenate([[True], np.diff(tt) > 0])
                z = (P @ n)[keep]; tk = tt[keep]
                msk = tk >= tk[-1] - VSTAR_W
                if msk.sum() < 3:
                    msk = np.zeros_like(tk, bool); msk[-3:] = True
                X = np.vstack([tk[msk] - tk[-1], np.ones(int(msk.sum()))]).T
                v_star = float(np.linalg.lstsq(X, z[msk], rcond=None)[0][0])

                dd = Rc.inv().apply(P[-1] - p_demo[-1]) * 1e3
                r_demo = marker_in_prop(p_fist, p_demo, q_demo)
                xy_star = landing(r_demo, r_ref)[0][-1]
                margin = float(face_margin(
                    (xy_star - np.array([dd[0], dd[1]]))[None])[0])

                rows[a].append(dict(
                    subject=s, segment_idx=int(m["segment_idx"]),
                    rmse_approach_mm=sw["rmse_approach_mm"],
                    frac_err=sw["frac_err_approach"],
                    endpoint_mm=float(np.linalg.norm(dd)),
                    place_mm=float(np.hypot(dd[0], dd[1])),
                    on_face=bool(margin >= 0.0), v_star=v_star,
                    final80_mm=float((z[-1] - np.interp(tk[-1] - 0.08, tk, z)) * 1e3),
                    backoff_mm=float((z.max() - z[-1]) * 1e3),
                    creep_mm=cr, jerk_rms=jk))
        print(f"  fold {s} done")

    def med(v):
        v = np.asarray(v, float)
        return float(np.nanmedian(v)) if np.isfinite(v).any() else float("nan")

    dj = float(np.nanmedian(demo_jerk))
    agg = {}
    for a in ARMS:
        rr = rows[a]
        agg[a] = dict(
            n=len(rr), v_star=med([r["v_star"] for r in rr]),
            final80_mm=med([r["final80_mm"] for r in rr]),
            backoff_mm=med([r["backoff_mm"] for r in rr]),
            stalled_pct=100.0 * float(np.mean([r["v_star"] <= 0.010 for r in rr])),
            rmse_approach_mm=med([r["rmse_approach_mm"] for r in rr]),
            frac_err=med([r["frac_err"] for r in rr]),
            place_mm=med([r["place_mm"] for r in rr]),
            on_face_pct=100.0 * float(np.mean([r["on_face"] for r in rr])),
            endpoint_mm=med([r["endpoint_mm"] for r in rr]),
            creep_mm=med([r["creep_mm"] for r in rr]),
            jerk_ratio=med([r["jerk_rms"] for r in rr]) / dj)

    print(f"\n{'arm':<18s} {'v*':>7s} {'f80mm':>7s} {'back':>6s} {'stall%':>7s} "
          f"{'RMSE':>6s} {'place':>6s} {'onface':>7s} {'pos@c':>7s} {'jerkx':>6s}")
    for a in ARMS:
        v = agg[a]
        print(f"{a:<18s} {v['v_star']:+7.3f} {v['final80_mm']:7.2f} "
              f"{v['backoff_mm']:6.2f} {v['stalled_pct']:7.1f} "
              f"{v['rmse_approach_mm']:6.2f} {v['place_mm']:6.2f} "
              f"{v['on_face_pct']:7.1f} {v['endpoint_mm']:7.2f} "
              f"{v['jerk_ratio']:6.2f}")
    print(f"{'demonstration':<18s} {'+0.160':>7s} {'12.51':>7s} {'0.00':>6s} "
          f"{'13.4':>7s} {'--':>6s} {'--':>6s} {'93.4':>7s} {'--':>7s} {'1.00':>6s}")

    # ---- reproduction gate ------------------------------------------------ #
    worst, n = 0.0, 0
    for s_ in SUBJECTS:
        by = {r["segment_idx"]: r for r in rows["B0 shipped"] if r["subject"] == s_}
        for mm in json.loads(
                Path(f"notes/d2/predictions/{s_}_takes.json").read_text()):
            worst = max(worst, abs(by[int(mm["segment_idx"])]["rmse_approach_mm"]
                                   - mm["windowed"]["kmp_gated"]["rmse_approach_mm"]))
            n += 1
    ed = json.loads(Path("notes/d2/endpoint_decomp.json").read_text())
    e87 = ed["aggregate"]["kmp gated"]
    checks = [dict(check="B0 vs cached kmp_gated per take",
                   worst_abs_delta_mm=worst, n=n, ok=bool(worst < 1e-6))]
    for key, rk in (("place_mm", "place_mm"), ("endpoint_mm", "endpoint_mm"),
                    ("on_face_pct", "place_on_face_pct")):
        got, want = agg["B0 shipped"][key], e87[rk]
        checks.append(dict(check=f"B0 {key} vs §87", want=want, got=got,
                           ok=bool(abs(got - want) < 1e-6)))
    passed = all(c["ok"] for c in checks)
    print(f"\nREPRODUCTION GATE — {sum(c['ok'] for c in checks)}/{len(checks)} "
          f"({'PASS' if passed else 'FAIL — nothing above is admissible'})")
    for c in checks:
        if not c["ok"]:
            print(f"  {c['check']}: {c}")

    OUT.write_text(json.dumps(dict(
        test="W13 — branch B: can the position output deliver terminal velocity?",
        frozen_before_running=FROZEN, aggregate=agg,
        reproduction_gate=dict(checks=checks, passed=bool(passed)),
        per_take=rows), indent=1))
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
