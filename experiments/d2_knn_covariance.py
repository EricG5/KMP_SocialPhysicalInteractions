"""The last KMP-specific property: does the k-NN reproduce §51's covariance gate?

§69 showed a k-NN regressor matching or beating the KMP on every scored column
except a 0.7 mm approach-RMSE edge, and found the eq. 26 covariance no better
than a k-NN's local variance at **per-take** error ranking.  But §51's actual
claim was different and coarser, and was left untested:

> off-support, the predicted covariance rises **sharply** while error rises only
> modestly, measured against **volume-matched controls** — the model "degrades
> and says so".

That is the one property still argued as KMP-specific, and it is the
deployment-relevant one: a robot that can tell it is extrapolating can slow down
or refuse.  This scores the k-NN's two uncertainty proxies through **the same
gate, the same folds and the same controls** as §51.

Replicated exactly from `d2_loso.py`
-------------------------------------
Five LOSO folds plus ``N_CONTROL`` **volume-matched** random holdouts at the same
train/test sizes and the same seed.  The control is what licenses the claim: a
held-out *subject* differs from a random holdout in identity **and** in training
volume, and §37 established on D1 that reading the raw off-support rise without
volume-matching attributes a training-volume artefact to identity.

Gate quantities, per fold, all ratios against the control mean:

* ``identity_cost_mm`` — approach RMSE above the volume-matched control,
* ``uncertainty_ratio`` — fold uncertainty ÷ control uncertainty.  **This is the
  number §51 reported as ×8123 on D1.**
* ``support_dist_ratio`` — how much further off-support the fold actually sits,
  which is what the rise has to be *proportionate to*.

Three uncertainty channels, scored identically
-----------------------------------------------
* ``kmp_eq26``  — trace of the eq. 26 predicted covariance,
* ``knn_distk`` — distance to the k-th neighbour (a literal distance-to-support),
* ``knn_var``   — trace of the local target variance over the k neighbours.

**Prediction, stated before running:** ``knn_distk`` should reproduce the
qualitative behaviour, because it *is* a distance-to-support measure and §51's
own support-distance column already orders the folds correctly.  If it does, the
last estimator-specific claim closes and the contribution is entirely the
framing.  **A rise alone is not the result** — the gate is whether uncertainty
rises *faster than error*, which is what makes it informative rather than merely
correlated with difficulty.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from eval import d1_metrics as M
from experiments.d1_kmp import SUB, _tgt
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close
from experiments.dataset_d2 import load_d2
from experiments.features_d2 import featurize_take, subsample_hold
from kmp_core.reactive import fit_reactive_kmp

OUT = "notes/d2/knn_covariance.json"
SUBJECTS = ("D2_01", "D2_02", "D2_03", "D2_04", "D2_05")
N_CONTROL = 3
SEED = 20260813
KNN_K = 100          # the single k that matched the KMP across columns in §69

FROZEN = dict(
    question=("does the k-NN reproduce section 51's covariance gate — "
              "uncertainty rising faster than error, off-support, against "
              "volume-matched controls?"),
    replicates="d2_loso.py — same folds, same N_CONTROL, same SEED",
    knn_k=KNN_K,
    knn_k_choice=("the single k that matched the KMP across columns in section "
                  "69; NOT re-selected here"),
    channels=["kmp_eq26", "knn_distk", "knn_var"],
    gate=("uncertainty_ratio must exceed identity-cost growth — a rise alone is "
          "not the result; the claim is that uncertainty rises FASTER than error"),
    prediction=("knn_distk reproduces it, because it IS a distance-to-support "
                "measure. Stated before running."),
    n_control=N_CONTROL, seed=SEED,
)


def score_split(demos_tr, demos_ex, feats, tr_idx, te_idx) -> dict:
    """Approach RMSE + all three uncertainty channels on one train/test split."""
    tr_demos = [demos_tr[i] for i in tr_idx]
    kmp, _ = fit_reactive_kmp(tr_demos, in_sep_close, _tgt, with_var=True,
                              **KMP_KW)
    X = np.hstack([in_sep_close(d) for d in tr_demos]).T
    Y = np.hstack([_tgt(d) for d in tr_demos]).T
    tree = cKDTree(X)
    sup = cKDTree(np.hstack([in_sep_close(d) for d in tr_demos]))

    err_kmp, err_knn = [], []
    u_eq26, u_distk, u_var, dsup = [], [], [], []

    for i in te_idx:
        s_w = in_sep_close(demos_ex[i])[:, ::SUB]
        true = demos_ex[i][0:3, ::SUB]
        t_w = feats[i]["t_rel"][::SUB]

        pv = [kmp.predict_mean_var(s_w[:, j]) for j in range(s_w.shape[1])]
        pred = np.array([p[0] for p in pv]).T
        err_kmp.append(M.score(pred, true, t_w)["rmse_approach_mm"])
        u_eq26.append(float(np.median([np.trace(p[1]) for p in pv])))

        d, nb = tree.query(s_w.T, k=KNN_K)
        pk = Y[nb].mean(axis=1).T
        err_knn.append(M.score(pk, true, t_w)["rmse_approach_mm"])
        u_distk.append(float(np.median(d[:, -1])))
        u_var.append(float(np.median(Y[nb].var(axis=1).sum(axis=1))))
        dsup.append(float(np.median(tree.query(s_w.T, k=1)[0])))

    return dict(
        appr_kmp_mm=float(np.median(err_kmp)),
        appr_knn_mm=float(np.median(err_knn)),
        kmp_eq26=float(np.median(u_eq26)),
        knn_distk=float(np.median(u_distk)),
        knn_var=float(np.median(u_var)),
        support_dist=float(np.median(dsup)),
        n_test=len(te_idx), n_train=len(tr_idx))


def main() -> int:
    demos_tr, demos_ex, feats, subj = [], [], [], []
    for s in SUBJECTS:
        segs, meta = load_d2(s)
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

    rng = np.random.default_rng(SEED)
    n_te = int(np.median([folds[s]["n_test"] for s in SUBJECTS]))
    ctrl = []
    for _ in range(N_CONTROL):
        te = rng.choice(n, size=n_te, replace=False)
        tr = np.setdiff1d(np.arange(n), te)
        ctrl.append(score_split(demos_tr, demos_ex, feats, tr, te))
    cm = {k: float(np.mean([c[k] for c in ctrl]))
          for k in ("appr_kmp_mm", "appr_knn_mm", "kmp_eq26", "knn_distk",
                    "knn_var", "support_dist")}

    gate = {}
    for s in SUBJECTS:
        f = folds[s]
        gate[s] = dict(
            identity_cost_kmp_mm=f["appr_kmp_mm"] - cm["appr_kmp_mm"],
            identity_cost_knn_mm=f["appr_knn_mm"] - cm["appr_knn_mm"],
            err_ratio_kmp=f["appr_kmp_mm"] / cm["appr_kmp_mm"],
            err_ratio_knn=f["appr_knn_mm"] / cm["appr_knn_mm"],
            ratio_kmp_eq26=f["kmp_eq26"] / max(cm["kmp_eq26"], 1e-30),
            ratio_knn_distk=f["knn_distk"] / max(cm["knn_distk"], 1e-12),
            ratio_knn_var=f["knn_var"] / max(cm["knn_var"], 1e-30),
            support_dist_ratio=f["support_dist"] / max(cm["support_dist"], 1e-12))

    def amp(ch, err):
        """Amplification: how much faster uncertainty rises than error.

        The gate is NOT 'uncertainty went up' — difficulty alone does that. It is
        whether the uncertainty channel rises FASTER than the error it is meant
        to warn about, which is what makes it informative.
        """
        return {s: gate[s][ch] / max(gate[s][err], 1e-9) for s in SUBJECTS}

    out = dict(
        test="Does the k-NN reproduce section 51's covariance gate?",
        frozen_before_running=FROZEN,
        folds=folds, controls=dict(runs=ctrl, mean=cm), gate=gate,
        amplification=dict(
            kmp_eq26=amp("ratio_kmp_eq26", "err_ratio_kmp"),
            knn_distk=amp("ratio_knn_distk", "err_ratio_knn"),
            knn_var=amp("ratio_knn_var", "err_ratio_knn")),
        ordering=dict(
            note=("Spearman between per-fold uncertainty ratio and per-fold "
                  "error ratio — does the channel RANK the folds correctly?"),
        ),
    )
    for ch, err in (("ratio_kmp_eq26", "err_ratio_kmp"),
                    ("ratio_knn_distk", "err_ratio_knn"),
                    ("ratio_knn_var", "err_ratio_knn")):
        u = [gate[s][ch] for s in SUBJECTS]
        e = [gate[s][err] for s in SUBJECTS]
        r = np.corrcoef(np.argsort(np.argsort(u)), np.argsort(np.argsort(e)))[0, 1]
        out["ordering"][ch] = float(r)

    Path(OUT).write_text(json.dumps(out, indent=1, default=float))
    print(f"wrote {OUT}\n")
    print(f"{'fold':8s} {'errx_kmp':>9} {'eq26x':>10} {'errx_knn':>9} "
          f"{'distkx':>8} {'varx':>9} {'supdx':>7}")
    for s in SUBJECTS:
        g = gate[s]
        print(f"{s:8s} {g['err_ratio_kmp']:9.2f} {g['ratio_kmp_eq26']:10.1f} "
              f"{g['err_ratio_knn']:9.2f} {g['ratio_knn_distk']:8.2f} "
              f"{g['ratio_knn_var']:9.2f} {g['support_dist_ratio']:7.2f}")
    print("\namplification (uncertainty rise / error rise; >1 = warns faster "
          "than it fails):")
    for ch, v in out["amplification"].items():
        print(f"  {ch:10s} median {np.median(list(v.values())):8.2f}  "
              f"range {min(v.values()):.2f}-{max(v.values()):.2f}")
    print("\nfold-ordering (Spearman uncertainty-ratio vs error-ratio, n=5):")
    for k, v in out["ordering"].items():
        if k != "note":
            print(f"  {k:18s} {v:+.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
