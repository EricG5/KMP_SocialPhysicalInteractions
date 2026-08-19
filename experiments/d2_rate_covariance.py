"""W12 — does the RATE output keep the calibrated uncertainty? §70's gate, applied.

**The blocking question raised by W11 (§94).** The α family buys terminal
velocity and a 4× smoothness improvement at a real placement cost. Whether that
trade is even *available* depends on one thing W11 deliberately did not score:
after §91 withdrew the behavioural wins, **calibrated uncertainty is the
estimator's entire remaining unique claim** (§70 — eq.26 never drops below
amplification 1 on any fold, while both k-NN proxies do). **A rate output that
buys velocity and loses that is a net loss, and §94's P6 left it unmeasured.**

⚑ **P6 said the covariance is "not comparable across arms with different
targets". That is true of the MAGNITUDES and false of the GATE.** §70's
amplification is a **ratio of ratios** — fold ÷ volume-matched control, for both
uncertainty and error — so the (m/s)² vs m² unit difference **cancels exactly**.
The gate was runnable all along; P6 over-stated the obstacle. Recorded as a
correction to my own pre-registration rather than quietly dropped.

Replicates ``d2_knn_covariance.py`` exactly — same folds, same ``N_CONTROL``,
same ``SEED``, same ``score_split`` shape — and adds two channels:

* ``rate_eq26`` — trace of the eq.26 covariance of the **rate** KMP,
* ``appr_rate_mm`` — approach RMSE of the **integrated** command at ``ALPHA``,
  so the error term in the amplification is the error of the arm actually being
  judged, not of a different arm's position prediction.

**Pre-registered before running.** The uncomfortable outcome is named: *if the
rate channel's amplification drops below 1 on any fold, the α family is not
adoptable on this evidence and §94's frontier is a curve nobody should walk.*
The comfortable outcome is equally named: *if it holds above 1 everywhere, the
last objection to the rate output is removed and the trade-off becomes a live
design choice for the trial.*

**Reproduction gate:** the ``kmp_eq26`` / ``appr_kmp_mm`` columns must reproduce
``knn_covariance.json`` exactly — same code path, same seed. If they do not, the
fold or control draw has moved and nothing here is admissible.

Run::

    OMP_NUM_THREADS=1 python3 -m experiments.d2_rate_covariance
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from eval import d1_metrics as M
from experiments.d1_kmp import SUB, _tgt
from experiments.d2_deadband import apply_variant
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close
from experiments.d2_prop_face import GATE_C
from experiments.dataset_d2 import load_d2
from experiments.features_d2 import featurize_take, subsample_hold
from kmp_core.reactive import fit_reactive_kmp

OUT = "notes/d2/rate_covariance.json"
SUBJECTS = ("D2_01", "D2_02", "D2_03", "D2_04", "D2_05")
N_CONTROL = 3
SEED = 20260813          # identical to d2_knn_covariance / d2_loso
ALPHA = 0.10             # §94's named hypothesis point, NOT re-selected here

FROZEN = dict(
    label="EXPLORATORY — beyond the declared budget, pre-registered.",
    question="does the RATE output keep the eq.26 covariance gate (§70)?",
    why_it_blocks=("after §91 the estimator's only unique claim is calibrated "
                   "uncertainty; a rate output that loses it is a net loss "
                   "however good its terminal velocity"),
    p6_correction=("§94's P6 said covariance is not comparable across targets. "
                   "True of MAGNITUDES, false of the GATE: amplification is a "
                   "ratio of ratios, so units cancel. Correcting my own "
                   "pre-registration rather than dropping it."),
    replicates="d2_knn_covariance.py — same folds, N_CONTROL, SEED",
    alpha=ALPHA,
    gating=("BOTH channels scored GATED in the result (§91). The ungated "
            "position error is carried ONLY to reproduce knn_covariance.json, "
            "which scores that arm ungated — the same gated-vs-ungated "
            "mismatch that broke §94's first gate."),
    gate=("amplification = uncertainty rise / error rise, vs volume-matched "
          "controls. >1 means the arm warns faster than it degrades. A RISE "
          "ALONE IS NOT THE RESULT."),
    uncomfortable_outcome=("if the rate channel drops below 1 on any fold, the "
                           "alpha family is NOT adoptable on this evidence and "
                           "§94's frontier is a curve nobody should walk"),
)


def score_split(demos_tr, demos_ex, feats, tr_idx, te_idx) -> dict:
    tr_demos = [demos_tr[i] for i in tr_idx]
    kmp_p, _ = fit_reactive_kmp(tr_demos, in_sep_close, _tgt, with_var=True,
                                **KMP_KW)
    rate_demos, tr_rate = [], []
    for i in tr_idx:
        d = demos_tr[i]
        t = feats[i]["t_rel"][subsample_hold(feats[i])[0]]
        p = _tgt(d)
        v = np.vstack([np.gradient(p[r], t) for r in range(p.shape[0])])
        rate_demos.append(np.vstack([d, v]))
    kmp_r, _ = fit_reactive_kmp(rate_demos, in_sep_close,
                                lambda d: d[16:19], with_var=True, **KMP_KW)

    err_kmp, err_rate, u_eq26, u_rate, err_kmp_ung = [], [], [], [], []
    for i in te_idx:
        s_w = in_sep_close(demos_ex[i])[:, ::SUB]
        true = demos_ex[i][0:3, ::SUB]
        t_w = feats[i]["t_rel"][::SUB]
        cl = feats[i]["closing_mps"][::SUB]

        pv = [kmp_p.predict_mean_var(s_w[:, j]) for j in range(s_w.shape[1])]
        pred = np.array([p[0] for p in pv]).T
        err_kmp.append(M.score(apply_variant(pred, cl, "gate", GATE_C),
                               true, t_w)["rmse_approach_mm"])
        # UNGATED, solely to reproduce knn_covariance.json, which scores the
        # position arm ungated. The RESULT uses the gated arm for both channels
        # — §91: a suppression rule applied to one arm must be applied to all.
        err_kmp_ung.append(M.score(pred, true, t_w)["rmse_approach_mm"])
        u_eq26.append(float(np.median([np.trace(p[1]) for p in pv])))

        rv = [kmp_r.predict_mean_var(s_w[:, j]) for j in range(s_w.shape[1])]
        v = np.array([r[0] for r in rv]).T
        u_rate.append(float(np.median([np.trace(r[1]) for r in rv])))
        x = np.zeros(3)
        out = np.zeros((3, v.shape[1]))
        for k in range(v.shape[1]):
            if cl[k] >= GATE_C:
                dt = 0.0 if k == 0 else t_w[k] - t_w[k - 1]
                x = x + v[:, k] * dt + ALPHA * (pred[:, k] - x)
            out[:, k] = x
        err_rate.append(M.score(out, true, t_w)["rmse_approach_mm"])

    return dict(appr_kmp_mm=float(np.median(err_kmp)),
                appr_kmp_ungated_mm=float(np.median(err_kmp_ung)),
                appr_rate_mm=float(np.median(err_rate)),
                kmp_eq26=float(np.median(u_eq26)),
                rate_eq26=float(np.median(u_rate)),
                n_test=len(te_idx), n_train=len(tr_idx))


def main() -> int:
    demos_tr, demos_ex, feats, subj = [], [], [], []
    for s in SUBJECTS:
        segs, meta = load_d2(s, verbose=False)
        for sg, m in zip(segs, meta):
            f = featurize_take(sg, m)
            demos_ex.append(demo16(f))
            demos_tr.append(demo16(f)[:, subsample_hold(f)[0]])
            feats.append(f)
            subj.append(s)
    subj = np.array(subj)
    n = len(demos_ex)

    folds = {s: score_split(demos_tr, demos_ex, feats,
                            np.where(subj != s)[0], np.where(subj == s)[0])
             for s in SUBJECTS}
    print("  folds done")

    rng = np.random.default_rng(SEED)
    n_te = int(np.median([folds[s]["n_test"] for s in SUBJECTS]))
    ctrl = []
    for _ in range(N_CONTROL):
        te = rng.choice(n, size=n_te, replace=False)
        tr = np.setdiff1d(np.arange(n), te)
        ctrl.append(score_split(demos_tr, demos_ex, feats, tr, te))
    cm = {k: float(np.mean([c[k] for c in ctrl]))
          for k in ("appr_kmp_mm", "appr_rate_mm", "kmp_eq26", "rate_eq26")}

    gate, amp = {}, {}
    for s in SUBJECTS:
        f = folds[s]
        g = dict(err_ratio_kmp=f["appr_kmp_mm"] / cm["appr_kmp_mm"],
                 err_ratio_rate=f["appr_rate_mm"] / cm["appr_rate_mm"],
                 ratio_kmp_eq26=f["kmp_eq26"] / max(cm["kmp_eq26"], 1e-30),
                 ratio_rate_eq26=f["rate_eq26"] / max(cm["rate_eq26"], 1e-30))
        gate[s] = g
        amp[s] = dict(
            kmp_eq26=g["ratio_kmp_eq26"] / max(g["err_ratio_kmp"], 1e-9),
            rate_eq26=g["ratio_rate_eq26"] / max(g["err_ratio_rate"], 1e-9))

    print(f"\n{'fold':<8s} {'errR pos':>9s} {'covR pos':>9s} {'AMP pos':>8s} "
          f"{'errR rate':>10s} {'covR rate':>10s} {'AMP rate':>9s}")
    for s in SUBJECTS:
        g, a = gate[s], amp[s]
        print(f"{s:<8s} {g['err_ratio_kmp']:9.2f} {g['ratio_kmp_eq26']:9.2f} "
              f"{a['kmp_eq26']:8.2f} {g['err_ratio_rate']:10.2f} "
              f"{g['ratio_rate_eq26']:10.2f} {a['rate_eq26']:9.2f}")
    lo_p = min(amp[s]["kmp_eq26"] for s in SUBJECTS)
    lo_r = min(amp[s]["rate_eq26"] for s in SUBJECTS)
    print(f"\nminimum amplification — position {lo_p:.2f}, rate {lo_r:.2f}"
          f"   (gate: > 1 on EVERY fold)")
    verdict = ("RATE KEEPS THE GATE" if lo_r > 1.0
               else "RATE FAILS THE GATE — not adoptable on this evidence")
    print(f"⚑ {verdict}")

    # ---- reproduction gate ------------------------------------------------ #
    ref = json.loads(Path("notes/d2/knn_covariance.json").read_text())
    checks = []
    for s in SUBJECTS:
        for key, rk in (("appr_kmp_ungated_mm", "appr_kmp_mm"),
                        ("kmp_eq26", "kmp_eq26")):
            got, want = folds[s][key], ref["folds"][s][rk]
            checks.append(dict(check=f"{s} {key}", want=want, got=got,
                               ok=abs(got - want) < 1e-6))
    passed = all(c["ok"] for c in checks)
    print(f"\nREPRODUCTION GATE vs knn_covariance.json: "
          f"{sum(c['ok'] for c in checks)}/{len(checks)} "
          f"({'PASS' if passed else 'FAIL — nothing above is admissible'})")
    if not passed:
        for c in checks:
            if not c["ok"]:
                print(f"  {c['check']}: want {c['want']:.6f} got {c['got']:.6f}")

    Path(OUT).write_text(json.dumps(dict(
        test="W12 — does the rate output keep the eq.26 covariance gate?",
        frozen_before_running=FROZEN, folds=folds,
        controls=dict(runs=ctrl, mean=cm), gate=gate, amplification=amp,
        min_amplification=dict(position=lo_p, rate=lo_r), verdict=verdict,
        reproduction_gate=dict(checks=checks, passed=bool(passed))), indent=1))
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
