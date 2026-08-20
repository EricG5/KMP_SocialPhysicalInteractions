"""W13b — does the PROGRESS-INPUT arm keep the §70 covariance gate?

W13 (§96) leaves exactly one live candidate. Bandwidth **lowers** terminal
velocity; local-linear buys it at **16 points** of on-face % (47 takes lost, 0
gained); the joint output is a null by construction. **Only B4 — the causal
progress input — moves terminal velocity at near-zero placement cost.**

**It therefore has to face the gate that killed the α family** (§95). This is not
a new arm; it is completing the evaluation of an existing one. B4 keeps the
*position* output, so §95's structural objection does not apply to it — but that
is an argument, and the gate is a measurement.

⚑ **One cost that must be priced with it, and it is not small.** B4 changes the
**input**, and distance-to-support is a pure function of the input frame (§90.3).
So §89's whole cross-user chain — support-distance quintiles, the identity-cliff
test, the person curve — is computed on the frozen input and **would have to be
re-run** before B4 could be adopted. That is a bigger bill than the covariance
gate, and it is why a pass here is a licence to investigate, not to switch.

Replicates ``d2_knn_covariance.py`` exactly — same folds, ``N_CONTROL``, ``SEED``.
Reproduction gate: the position channel must reproduce ``knn_covariance.json``.

Run::

    OMP_NUM_THREADS=1 python3 -m experiments.d2_progress_covariance
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from eval import d1_metrics as M
from experiments.d1_kmp import SUB, _tgt
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close
from experiments.d2_terminal_fix import _progress
from experiments.dataset_d2 import load_d2
from experiments.features_d2 import featurize_take, subsample_hold
from kmp_core.reactive import fit_reactive_kmp

OUT = "notes/d2/progress_covariance.json"
SUBJECTS = ("D2_01", "D2_02", "D2_03", "D2_04", "D2_05")
N_CONTROL, SEED = 3, 20260813

in_prog = lambda d: np.vstack([d[6:9], d[15:16], d[19:20]])   # noqa: E731

FROZEN = dict(
    label="EXPLORATORY — W13b, pre-registered.",
    question="does the progress-input arm keep the §70 covariance gate?",
    why=("W13 leaves B4 as the only arm that moves terminal velocity at "
         "near-zero placement cost. §95 killed the α family on this gate, so B4 "
         "must face it."),
    hidden_cost=("B4 changes the INPUT, and distance-to-support is a pure "
                 "function of the input frame (§90.3) — so §89's entire "
                 "cross-user chain would have to be re-run before adoption. A "
                 "pass here is a licence to investigate, not to switch."),
    gate="amplification = uncertainty rise / error rise vs volume-matched "
         "controls; > 1 on EVERY fold. A rise alone is not the result.",
    uncomfortable_outcome=("if B4 drops below 1 on any fold, branch B closes "
                           "entirely and terminal velocity is structural"),
)


def score_split(demos_tr, demos_ex, feats, tr_idx, te_idx) -> dict:
    tr_demos = [demos_tr[i] for i in tr_idx]
    k0, _ = fit_reactive_kmp(tr_demos, in_sep_close, _tgt, with_var=True, **KMP_KW)
    k4, _ = fit_reactive_kmp(tr_demos, in_prog, _tgt, with_var=True, **KMP_KW)
    e0, e4, u0, u4 = [], [], [], []
    for i in te_idx:
        true = demos_ex[i][0:3, ::SUB]
        t_w = feats[i]["t_rel"][::SUB]
        for kmp, fn, ee, uu in ((k0, in_sep_close, e0, u0),
                                (k4, in_prog, e4, u4)):
            S = fn(demos_ex[i])[:, ::SUB]
            pv = [kmp.predict_mean_var(S[:, j]) for j in range(S.shape[1])]
            ee.append(M.score(np.array([p[0] for p in pv]).T, true,
                              t_w)["rmse_approach_mm"])
            uu.append(float(np.median([np.trace(p[1]) for p in pv])))
    return dict(appr_kmp_mm=float(np.median(e0)),
                appr_prog_mm=float(np.median(e4)),
                kmp_eq26=float(np.median(u0)),
                prog_eq26=float(np.median(u4)),
                n_test=len(te_idx), n_train=len(tr_idx))


def main() -> int:
    demos_tr, demos_ex, feats, subj = [], [], [], []
    for s in SUBJECTS:
        segs, meta = load_d2(s, verbose=False)
        for sg, m in zip(segs, meta):
            f = featurize_take(sg, m)
            d16 = demo16(f)
            p = _tgt(d16)
            v = np.vstack([np.gradient(p[r], f["t_rel"]) for r in range(3)])
            d19 = np.vstack([d16, v, _progress(f)[None, :]])
            demos_ex.append(d19)
            demos_tr.append(d19[:, subsample_hold(f)[0]])
            feats.append(f); subj.append(s)
    subj = np.array(subj)
    n = len(demos_ex)

    folds = {s: score_split(demos_tr, demos_ex, feats,
                            np.where(subj != s)[0], np.where(subj == s)[0])
             for s in SUBJECTS}
    rng = np.random.default_rng(SEED)
    n_te = int(np.median([folds[s]["n_test"] for s in SUBJECTS]))
    ctrl = []
    for _ in range(N_CONTROL):
        te = rng.choice(n, size=n_te, replace=False)
        ctrl.append(score_split(demos_tr, demos_ex, feats,
                                np.setdiff1d(np.arange(n), te), te))
    cm = {k: float(np.mean([c[k] for c in ctrl]))
          for k in ("appr_kmp_mm", "appr_prog_mm", "kmp_eq26", "prog_eq26")}

    amp = {}
    print(f"\n{'fold':<8s} {'errR pos':>9s} {'AMP pos':>8s} "
          f"{'errR prog':>10s} {'AMP prog':>9s}")
    for s in SUBJECTS:
        f = folds[s]
        e0 = f["appr_kmp_mm"] / cm["appr_kmp_mm"]
        e4 = f["appr_prog_mm"] / cm["appr_prog_mm"]
        amp[s] = dict(kmp=(f["kmp_eq26"] / max(cm["kmp_eq26"], 1e-30)) / max(e0, 1e-9),
                      prog=(f["prog_eq26"] / max(cm["prog_eq26"], 1e-30)) / max(e4, 1e-9),
                      err_ratio_kmp=e0, err_ratio_prog=e4)
        print(f"{s:<8s} {e0:9.2f} {amp[s]['kmp']:8.2f} {e4:10.2f} "
              f"{amp[s]['prog']:9.2f}")
    lo_p = min(amp[s]["kmp"] for s in SUBJECTS)
    lo_g = min(amp[s]["prog"] for s in SUBJECTS)
    verdict = ("PROGRESS INPUT KEEPS THE GATE" if lo_g > 1.0
               else "PROGRESS INPUT FAILS THE GATE")
    print(f"\nminimum amplification — position {lo_p:.2f}, progress {lo_g:.2f}")
    print(f"⚑ {verdict}")

    ref = json.loads(Path("notes/d2/knn_covariance.json").read_text())
    checks = [dict(check=f"{s} {k}", want=ref["folds"][s][k], got=folds[s][k],
                   ok=abs(folds[s][k] - ref["folds"][s][k]) < 1e-6)
              for s in SUBJECTS for k in ("appr_kmp_mm", "kmp_eq26")]
    passed = all(c["ok"] for c in checks)
    print(f"REPRODUCTION GATE: {sum(c['ok'] for c in checks)}/{len(checks)} "
          f"({'PASS' if passed else 'FAIL'})")

    Path(OUT).write_text(json.dumps(dict(
        test="W13b — progress input vs the §70 covariance gate",
        frozen_before_running=FROZEN, folds=folds,
        controls=dict(runs=ctrl, mean=cm), amplification=amp,
        min_amplification=dict(position=lo_p, progress=lo_g), verdict=verdict,
        reproduction_gate=dict(checks=checks, passed=bool(passed))), indent=1))
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
