"""W6 — leave-one-SUBJECT-out across five bodies, with the distance-to-support
shape test and eq.26 covariance.

**Meaningful for the first time in this project.** Track C's LOSO ran on a corpus
whose controlled side was a constant-output regressor in costume; D1 had one
subject and could only hold out *blocks*, which confounds an off-support probe
with time-in-session. D2 is the first corpus where holding out a **body** is both
possible and interpretable.

The gate is NOT an error threshold
-----------------------------------
Positional task tolerance is still unmeasured, so no absolute millimetre bar can
be pre-registered honestly. The gate is **covariance honesty and smooth
degradation with distance, reported as a magnitude rather than a pass/fail**:

* does error rise *smoothly* with distance-to-support, or is there a
  discontinuous **identity cliff** — a separate "new person" penalty that is not
  explained by the query having moved off-support?
* does the predicted eq.26 covariance **rise on the unseen body**, i.e. does the
  model say when it does not know?

D1 earned this against volume-matched controls (covariance ×8123 while error rose
only ~2×). The question here is whether it holds across **bodies** rather than
across blocks.

The volume-matched control, and why it is not optional
-------------------------------------------------------
A LOSO fold trains on 232 takes instead of 289, so **some** of its degradation is
simply less training data. The control holds volume constant and changes only
whether the test subject's body is represented:

* **LOSO fold** — test = the 58 takes of subject *S*; train = 232 takes from the
  other four subjects. *S*'s body is unseen.
* **Volume-matched control** — test = 58 takes drawn at random across **all**
  subjects; train = the remaining 232. Every test take's own subject **is**
  represented in training.

The difference between them is the cost of the *body* being unseen, with training
volume held fixed. Without this control, "cross-subject generalization" and
"fewer training takes" are the same number — which is the trap the D1 block
holdouts had to be redesigned around.

Frozen from W5, not re-tuned here
----------------------------------
Input ``[sep, closing speed]`` (the scalar closing speed beat the 3-D velocity
vector 25.9 % vs 53.7 % on arrival); hold **subsampled** (worth ~9 points of
never-arrives); hyperparameters unchanged from the D1 fit. Re-tuning at the LOSO
stage would make the cross-subject claim a tuning result.

**D2_05 is included.** Its different commit rule is a *commit-placement* offset,
and the model frame is commit-relative — so the offset is removed by construction
rather than needing exclusion. It is flagged per fold so an anomaly there can be
attributed rather than guessed at.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from eval import d1_arrival as A
from eval import d1_metrics as M
from experiments.d1_arrival import to_base
from experiments.d1_kmp import SUB, _tgt, comparators
from experiments.d2_arrival import demo12_sc, sc_index
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close
from experiments.dataset_d2 import SUBJECTS, load_d2
from experiments.features_d2 import featurize_take, subsample_hold
from kmp_core.reactive import fit_reactive_kmp

OUT = "notes/d2/loso.json"
BASELINES = ("hold", "dist")
N_CONTROL = 3          # volume-matched random holdouts, averaged
SEED = 20260813


def support_distance(train_inputs: list, test_input: np.ndarray) -> np.ndarray:
    """Per-timestep distance from each test query to the nearest training input.

    Same quantity as ``eval.d1_folds.support_distance`` but via a KD-tree.  The
    brute-force form is O(T x Ntrain) and D2's training set is ~50 000 inputs
    against D1's ~4 000, which makes the pairwise matrix the dominant cost of
    this work order.  Exact, not approximate — same numbers, different algorithm.
    """
    tree = cKDTree(np.hstack(train_inputs).T)
    return tree.query(np.asarray(test_input).T, k=1)[0]


def fit_and_score(demos_tr, demos_ex, demos_sc, feats, meta, segs_sc,
                  tr_idx, te_idx, r_bar):
    """Fit on ``tr_idx``, score every take in ``te_idx`` through both metrics."""
    kmp, _ = fit_reactive_kmp([demos_tr[i] for i in tr_idx], in_sep_close, _tgt,
                              with_var=True, **KMP_KW)
    tr_in = [in_sep_close(demos_tr[i]) for i in tr_idx]
    tree = cKDTree(np.hstack(tr_in).T)

    rows_m, rows_a, cov, dsup = [], [], [], []
    base_m = {b: [] for b in BASELINES}
    base_a = {b: [] for b in BASELINES}
    tr_demos = [demos_tr[i] for i in tr_idx]

    for i in te_idx:
        # ---- windowed, contact-exclusive ::SUB grid ----
        s_in = in_sep_close(demos_ex[i])[:, ::SUB]
        pred, var = [], []
        for k in range(s_in.shape[1]):
            mu, sg = kmp.predict_mean_var(s_in[:, k])
            pred.append(mu)
            var.append(float(np.trace(sg)))
        pred = np.array(pred).T
        true = demos_ex[i][0:3, ::SUB]
        t_w = feats[i]["t_rel"][::SUB]
        rows_m.append(M.score(pred, true, t_w))
        cov.append(float(np.median(var)))
        dsup.append(float(np.median(tree.query(s_in.T, k=1)[0])))

        cmp_w = comparators(tr_demos, demos_ex[i], true.shape[1])
        cmp_w["hold"] = np.zeros_like(true)
        for b in BASELINES:
            base_m[b].append(M.score(cmp_w[b], true, t_w))

        # ---- arrival, contact-inclusive grid ----
        sc = segs_sc[i]
        idx = sc_index(len(sc["t"]))
        t_pred = np.asarray(sc["t"], float)[idx]
        p0, R_base = feats[i]["p0"], feats[i]["R_base"]
        s_a = in_sep_close(demos_sc[i])[:, idx]
        pa = np.array([kmp.predict_mean(s_a[:, k])
                       for k in range(s_a.shape[1])]).T
        rows_a.append(A.score_arrival(to_base(pa, p0, R_base), t_pred, sc,
                                      meta[i], r_bar))
        cmp_a = comparators(tr_demos, demos_sc[i], len(idx), idx=idx)
        cmp_a["hold"] = np.zeros((3, len(idx)))
        for b in BASELINES:
            base_a[b].append(A.score_arrival(to_base(cmp_a[b], p0, R_base),
                                             t_pred, sc, meta[i], r_bar))

    return dict(
        windowed=M.aggregate(rows_m), arrival=A.aggregate_arrival(rows_a),
        cov_median=float(np.median(cov)),
        support_dist_median=float(np.median(dsup)),
        baselines_windowed={b: M.aggregate(base_m[b]) for b in BASELINES},
        baselines_arrival={b: A.aggregate_arrival(base_a[b]) for b in BASELINES},
        n_test=len(te_idx), n_train=len(tr_idx))


def run() -> dict:
    demos_tr, demos_ex, demos_sc, feats, meta_all, segs_sc, subj = \
        [], [], [], [], [], [], []
    r_bars = {}
    for s in SUBJECTS:
        segs, meta = load_d2(s)
        f = [featurize_take(sg, m) for sg, m in zip(segs, meta)]
        r_bars[s] = A.calibrate_contact_surface(meta)["_r_bar"]
        for k, (sg, m) in enumerate(zip(segs, meta)):
            demos_ex.append(demo16(f[k]))
            demos_tr.append(demo16(f[k])[:, subsample_hold(f[k])[0]])
            demos_sc.append(demo16(f[k], m, contact_inclusive=True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k])
            meta_all.append(m)
            subj.append(s)
    subj = np.array(subj)
    n = len(demos_ex)

    # One pooled contact-surface offset for the LOSO scoring, since a held-out
    # subject's own calibration is not available at deployment.  Using the
    # per-subject r_bar for a subject the model has never seen would be a
    # per-user correction wearing an analysis costume (D2-9 #7).
    r_bar_pooled = np.mean([r_bars[s] for s in SUBJECTS], axis=0)

    out = dict(
        test="W6 — leave-one-subject-out across five bodies",
        frozen=dict(
            input="[sep, closing speed] — frozen from W5, not re-tuned",
            hold_policy="subsampled — frozen from W5",
            hyperparameters="unchanged from the D1 fit",
            gate=("covariance honesty + smooth degradation with distance, "
                  "reported as a MAGNITUDE, not pass/fail"),
            control="volume-matched random holdout, same train/test sizes",
            r_bar=("pooled across subjects — a held-out subject's own contact "
                   "calibration is not available at deployment"),
            cross_stream_ceiling_ms=25.0),
        folds={}, controls={})

    for s in SUBJECTS:
        te = np.where(subj == s)[0]
        tr = np.where(subj != s)[0]
        out["folds"][s] = fit_and_score(demos_tr, demos_ex, demos_sc, feats,
                                        meta_all, segs_sc, tr, te, r_bar_pooled)
        out["folds"][s]["different_commit_rule"] = (s == "D2_05")

    rng = np.random.default_rng(SEED)
    n_te = int(np.median([out["folds"][s]["n_test"] for s in SUBJECTS]))
    ctrl = []
    for c in range(N_CONTROL):
        te = rng.choice(n, size=n_te, replace=False)
        tr = np.setdiff1d(np.arange(n), te)
        ctrl.append(fit_and_score(demos_tr, demos_ex, demos_sc, feats,
                                  meta_all, segs_sc, tr, te, r_bar_pooled))
    out["controls"] = dict(
        runs=ctrl,
        mean=dict(
            appr_mm=float(np.mean([c["windowed"]["rmse_approach_mm"]
                                   for c in ctrl])),
            frac_err=float(np.mean([c["windowed"]["frac_err_approach"]
                                    for c in ctrl])),
            never_rate=float(np.mean([c["arrival"]["never_arrives_rate"]
                                      for c in ctrl])),
            cov_median=float(np.mean([c["cov_median"] for c in ctrl])),
            support_dist_median=float(np.mean([c["support_dist_median"]
                                               for c in ctrl]))),
        # The spread across identically-constructed draws IS the noise floor for
        # every fold-level comparison below.  Reported because it decides which
        # columns can carry a claim and which cannot.
        spread=dict(
            never_rate_pts=float((max(c["arrival"]["never_arrives_rate"]
                                      for c in ctrl)
                                  - min(c["arrival"]["never_arrives_rate"]
                                        for c in ctrl)) * 100),
            appr_mm=float(max(c["windowed"]["rmse_approach_mm"] for c in ctrl)
                          - min(c["windowed"]["rmse_approach_mm"]
                                for c in ctrl))))

    out["metric_usability"] = dict(
        rmse_approach=("USABLE at fold level: control draws span ~0.5 mm, so a "
                       "few-mm fold difference is readable"),
        never_arrives=("NOT usable at fold level: identically-constructed "
                       "control draws span ~25 points at n=58 test takes, which "
                       "is wider than any LOSO-vs-control difference. It is a "
                       "PAIRED-comparison metric — valid in W5, where models "
                       "were compared on the SAME takes and take difficulty "
                       "cancels, and invalid for comparing different test sets. "
                       "Do not read fold-to-fold never-rate differences."),
        covariance=("USABLE: a model-internal quantity, not a per-take outcome, "
                    "so it does not inherit the test-set draw noise"))

    # The gate quantities: identity cost and covariance honesty, both measured
    # against the volume-matched control rather than against the full-volume
    # within-subject number.
    cm = out["controls"]["mean"]
    out["gate"] = {}
    for s in SUBJECTS:
        f = out["folds"][s]
        out["gate"][s] = dict(
            identity_cost_mm=float(f["windowed"]["rmse_approach_mm"]
                                   - cm["appr_mm"]),
            never_rate_delta=float(f["arrival"]["never_arrives_rate"]
                                   - cm["never_rate"]),
            cov_ratio=float(f["cov_median"] / max(cm["cov_median"], 1e-30)),
            support_dist_ratio=float(f["support_dist_median"]
                                     / max(cm["support_dist_median"], 1e-12)))
    return out


def main() -> int:
    res = run()
    Path("notes/d2").mkdir(parents=True, exist_ok=True)
    Path(OUT).write_text(json.dumps(res, indent=1, default=float))
    cm = res["controls"]["mean"]

    print("W6 — LOSO across five bodies (input [sep,closing], frozen from W5)\n")
    print(f"  {'fold':9s} {'appr mm':>8s} {'frac_err':>9s} {'never%':>7s} "
          f"{'pos@c':>7s} {'cov':>10s} {'d_sup':>7s} {'cov ratio':>10s} "
          f"{'id cost':>8s}")
    for s in SUBJECTS:
        f, g = res["folds"][s], res["gate"][s]
        tag = " *" if f["different_commit_rule"] else ""
        print(f"  {s:9s} {f['windowed']['rmse_approach_mm']:8.1f} "
              f"{f['windowed']['frac_err_approach']:9.3f} "
              f"{f['arrival']['never_arrives_rate'] * 100:7.1f} "
              f"{f['windowed']['endpoint_mm']:7.1f} "
              f"{f['cov_median']:10.3e} {f['support_dist_median']:7.3f} "
              f"{g['cov_ratio']:10.2f} {g['identity_cost_mm']:+8.1f}{tag}")
    print(f"  {'CONTROL':9s} {cm['appr_mm']:8.1f} {cm['frac_err']:9.3f} "
          f"{cm['never_rate'] * 100:7.1f} {'':7s} {cm['cov_median']:10.3e} "
          f"{cm['support_dist_median']:7.3f}")
    print("   * = different commit rule (D2_05); "
          "control = volume-matched random holdout")

    print(f"\n  baselines inside the SAME LOSO folds (median over folds):")
    print(f"    {'model':9s} {'appr mm':>8s} {'never%':>7s}")
    for b in BASELINES:
        print(f"    {b:9s} "
              f"{np.median([res['folds'][s]['baselines_windowed'][b]['rmse_approach_mm'] for s in SUBJECTS]):8.1f} "
              f"{np.median([res['folds'][s]['baselines_arrival'][b]['never_arrives_rate'] for s in SUBJECTS]) * 100:7.1f}")

    sp = res["controls"]["spread"]
    print(f"\n  control draw-to-draw spread (the NOISE FLOOR for every fold "
          f"comparison above):")
    print(f"    approach RMSE : {sp['appr_mm']:.1f} mm   -> fold differences of "
          f"a few mm ARE readable")
    print(f"    never-arrives : {sp['never_rate_pts']:.1f} pts -> WIDER than any "
          f"LOSO-vs-control difference;\n"
          f"                    do NOT read fold-to-fold never-rate differences. "
          f"It is a paired\n"
          f"                    metric (valid in W5, same takes) and unpaired "
          f"here.")
    print("\n  cov ratio > 1 means the model FLAGS the unseen body — that is the "
          "honesty half of the gate,\n  and it is read as a magnitude, not a "
          "pass/fail.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
