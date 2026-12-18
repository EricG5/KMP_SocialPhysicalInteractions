"""D3 Phase 4.2 — leave-one-SUBJECT-out across three bodies.

⚑ **Read this against §89's PERSON CURVE at k = 2, not against D2's five-fold
LOSO.**  A D3 fold trains on **two bodies**; D2's shipped LOSO trains on four.
Comparing a 2-body fit to a 4-body fit and calling the difference a corpus effect
is §89.5's mis-citation with the corpora swapped.  The honest comparator is the
k = 2 point of ``notes/d2/ntrain_curve.json``:

============================  ==========  ============
D2 person curve, k = 2        kmp_gated   dist
============================  ==========  ============
on-face % (latch, 0 mm)       **91.72**   71.44
approach RMSE (mm)            **22.01**   28.67
frac_err                      0.340       0.470
============================  ==========  ============

Everything frozen from D2 and nothing re-tuned
-----------------------------------------------
Input ``[sep, closing speed]``; hold subsampled at fit time; hyperparameters
unchanged; the §57 closing-speed **gate** applied to the KMP arm, because that is
the configuration D2's curve was scored in and *"score the configuration you
intend to deploy"* (§75).  The k-NN at k = 100 is carried **deliberately**: §89.5
records that the accuracy half of the cross-user result is matched by a k-NN, and
dropping the column would let this table read as a KMP-specific generalization
claim it does not support.

Three things this run does that a naive LOSO would not
--------------------------------------------------------
1. **Volume-matched controls with MULTIPLE draws, read against their SPREAD**
   (§97 — a single draw returned the *opposite* verdict there).  Eight draws,
   because n = 3 folds gives less averaging than D2's five.
2. **A degenerate cell** (§97): the same training set, **shuffled**, refitted.
   The two fits *must* agree exactly.  This is not a formality — §97 found
   real order-dependence in ``correspondence_gmr_reference``, whose reference
   inputs come from ``np.linspace`` over the concatenated sample index, and it
   is latent in every KMP fit in this project.
3. **On-face % scored in the same pass**, under the pass-2 latch reference, so
   the primary contact headline and the RMSE family come from one fold structure
   rather than two.

⛔ **Metric usability, inherited and still binding.**  ``never_arrives`` is a
**paired, single-reference** statistic: valid comparing arms on the *same* takes,
invalid across different test sets, where control-draw noise swamped it on D2.
It is reported per fold and must not be read fold-to-fold.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R

import eval.d1_arrival as A
import eval.d1_metrics as M
from experiments.d1_arrival import to_base
from experiments.d1_kmp import SUB, _tgt, comparators
from experiments.d2_arrival import sc_index
from experiments.d2_deadband import apply_variant
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close
from experiments.d2_prop_face import (FACE_CENTRE, eval_instant, face_margin,
                                      landing, marker_in_prop)
from experiments.d3_contact_offset import run as offset_run
from experiments.dataset_d3 import load_d3, subjects
from experiments.features_d2 import featurize_take, subsample_hold
from kmp_core.reactive import fit_reactive_kmp

OUT = Path("notes/d3/loso.json")

KNN_K = 100
GATE_C = 0.10           # §57 closing-speed gate, the deployment configuration
N_CONTROL = 8           # §97: multiple draws, read against their SPREAD
SEED = 20260823

# The comparator: D2's person curve at k = 2 training bodies.
D2_K2 = dict(kmp_gated=dict(on_face_pct=91.72, rmse_approach_mm=22.01,
                            frac_err=0.340),
             knn=dict(on_face_pct=91.32, rmse_approach_mm=21.97),
             dist=dict(on_face_pct=71.44, rmse_approach_mm=28.67),
             demo_pooled_on_face_pct=93.45,
             source="notes/d2/ntrain_curve.json, curves.natural['2']")


# --- reference builder (§127.12, promoted 2026-09-04) -------------------
# The project default ``correspondence_gmr_reference`` draws its reference
# inputs from ``np.linspace`` over the CONCATENATED sample index, so the fit
# depends on the order demos are passed in.  Under the frozen combined contact
# cut that latent dependence became a CORRECTNESS failure: the degenerate cell
# — where two arms must agree EXACTLY — came out at 0.5569 mm / 5.0 pts on-face
# / −0.1718 cov on the default, and −0.0 / 0.0 / −0.0 on the invariant builder.
#
# Resolved LAZILY: ``d3_ref_construction`` imports THIS module, so a top-level
# import here would be circular.  Exposed as a module variable rather than a
# mutation of the shared ``KMP_KW`` dict, because 17 modules import d3_loso and
# mutating KMP_KW at import time would silently flip all of them — including
# d3_order_dependence and d3_conj_floor, whose whole purpose is to MEASURE the
# retired default's floor.  Those two pin it back explicitly.
REF_BUILDER = None          # None => resolve to input_sorted_gmr_reference
#
# ⚑ _fold() DELIBERATELY does NOT apply this.  It is a library function and
# 17 modules call it, several of which select a builder themselves by
# mutating KMP_KW (d3_loso_n8 scores BOTH arms that way).  Applying it inside
# _fold overrides those callers and silently collapses a two-arm comparison
# to one arm.  ENTRY POINTS promote; the shared fit path stays neutral.


def _ref_builder():
    global REF_BUILDER
    if REF_BUILDER is None:
        from experiments.d3_ref_construction import input_sorted_gmr_reference
        REF_BUILDER = input_sorted_gmr_reference
    return REF_BUILDER
# ------------------------------------------------------------------------


def _fold(demos_tr, demos_ex, demos_sc, feats, meta, segs_sc, tr, te, r_bar,
          refs, subj, shuffle_seed=None, fitted_model=None):
    """Fit on ``tr``, score every take in ``te`` through all three metric
    families.  ``shuffle_seed`` permutes the training demo ORDER only — the
    degenerate cell, where the result must not move."""
    tr = list(tr)
    if shuffle_seed is not None:
        np.random.default_rng(shuffle_seed).shuffle(tr)
    tr_demos = [demos_tr[i] for i in tr]

    if fitted_model is None:
        kmp, _ = fit_reactive_kmp(tr_demos, in_sep_close, _tgt, with_var=True,
                                  **KMP_KW)
    else:
        kmp = fitted_model
    X = np.hstack([in_sep_close(d) for d in tr_demos]).T
    Y = np.hstack([_tgt(d) for d in tr_demos]).T
    tree = cKDTree(X)

    arms = ("kmp_gated", f"knn_k{KNN_K}", "dist", "hold")
    rows_m = {a: [] for a in arms}
    rows_a = {a: [] for a in arms}
    face = {a: [] for a in ("demo",) + arms}
    face_xy = {a: [] for a in ("demo",) + arms}
    cov, dsup = [], []

    for i in te:
        f, m, sc = feats[i], meta[i], segs_sc[i]
        p0, R_base = f["p0"], f["R_base"]

        # ---- windowed, contact-exclusive ::SUB grid ----
        s_w = in_sep_close(demos_ex[i])[:, ::SUB]
        pred, var = [], []
        for k in range(s_w.shape[1]):
            mu, sg = kmp.predict_mean_var(s_w[:, k])
            pred.append(mu)
            var.append(float(np.trace(sg)))
        pred = np.array(pred).T
        close_w = f["closing_mps"][::SUB][:pred.shape[1]]
        gated_w = apply_variant(pred, close_w, "gate", GATE_C)
        true = demos_ex[i][0:3, ::SUB]
        t_w = f["t_rel"][::SUB]
        cmp_w = comparators(tr_demos, demos_ex[i], true.shape[1])
        cmp_w["hold"] = np.zeros_like(true)
        knn_w = Y[tree.query(s_w.T, k=KNN_K)[1]].mean(axis=1).T

        for a, p in (("kmp_gated", gated_w), (f"knn_k{KNN_K}", knn_w),
                     ("dist", cmp_w["dist"]), ("hold", cmp_w["hold"])):
            rows_m[a].append(M.score(p, true, t_w))
        cov.append(float(np.median(var)))
        dsup.append(float(np.median(tree.query(s_w.T, k=1)[0])))

        # ---- arrival + on-face, contact-inclusive grid ----
        idx = sc_index(len(sc["t"]))
        t_pred = np.asarray(sc["t"], float)[idx]
        s_a = in_sep_close(demos_sc[i])[:, idx]
        pa = np.array([kmp.predict_mean(s_a[:, k])
                       for k in range(s_a.shape[1])]).T
        close_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
        gated_a = apply_variant(pa, close_a, "gate", GATE_C)
        knn_a = Y[tree.query(s_a.T, k=KNN_K)[1]].mean(axis=1).T
        cmp_a = comparators(tr_demos, demos_sc[i], len(idx), idx=idx)
        cmp_a["hold"] = np.zeros((3, len(idx)))

        p_fist = np.asarray(sc["p_obs"], float)[idx]
        q_demo = np.asarray(sc["q_ctrl"], float)[idx]
        ee = {"kmp_gated": to_base(gated_a, p0, R_base),
              f"knn_k{KNN_K}": to_base(knn_a, p0, R_base),
              "dist": to_base(cmp_a["dist"], p0, R_base),
              "hold": to_base(cmp_a["hold"], p0, R_base),
              "demo": np.asarray(sc["p_ctrl"], float)[idx]}
        for a in arms:
            rows_a[a].append(A.score_arrival(ee[a], t_pred, sc, m, r_bar))
        for a in ("demo",) + arms:
            r = marker_in_prop(p_fist, ee[a], q_demo)
            xy, gap = landing(r, refs[subj[i]])
            k_ev, _ = eval_instant(gap)
            face[a].append(float(face_margin(xy[k_ev][None])[0]))
            # ADDITIVE (Phase 5.2): keep the landing COORDINATES, not just the
            # scalar margin — a miss-direction decomposition needs vertical and
            # lateral separately (§81: every D2 miss was vertical).
            face_xy[a].append([float(xy[k_ev][0]), float(xy[k_ev][1])])

    return dict(
        windowed={a: M.aggregate(rows_m[a]) for a in arms},
        arrival={a: A.aggregate_arrival(rows_a[a]) for a in arms},
        # ADDITIVE (2026-08-28, §117.1): per-take never-arrives flags, so the
        # CONJUNCTION `arr ∧ face` can be formed downstream.  §104 measured an
        # order floor for RMSE / on-face / covariance and NOT for that
        # conjunction, which §117 then quoted per fold.  Aggregating this away
        # is what made the floor unmeasurable.  Nothing else changes.
        never_flags={a: [bool(r["never_arrives"]) for r in rows_a[a]]
                     for a in arms},
        on_face_pct={a: round(100.0 * float(np.mean(np.array(face[a]) >= 0)), 1)
                     for a in ("demo",) + arms},
        face_xy=face_xy,
        face_margin_mm={a: [float(v) for v in face[a]] for a in face},
        take_keys=[(meta[i]["subject"], meta[i]["segment_idx"]) for i in te],
        cov_median=float(np.median(cov)),
        support_dist_median=float(np.median(dsup)),
        n_test=len(te), n_train=len(tr))


def run() -> dict:
    refs = {s: np.asarray(v, float)
            for s, v in offset_run()["reference_mm"].items()}
    subs = subjects()

    demos_tr, demos_ex, demos_sc, feats, meta_all, segs_sc, subj = \
        [], [], [], [], [], [], []
    r_bars = {}
    for s in subs:
        segs, meta = load_d3(s)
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

    # One POOLED contact-surface offset: a held-out subject's own calibration is
    # not available at deployment, and using it would be a per-user correction
    # wearing an analysis costume (C8).
    r_bar = np.mean([r_bars[s] for s in subs], axis=0)

    args = (demos_tr, demos_ex, demos_sc, feats, meta_all, segs_sc)
    out = dict(
        test="D3 Phase 4.2 — leave-one-SUBJECT-out across three bodies",
        status="INTERIM — 3 of 8 subjects. A fold trains on TWO bodies, so the "
               "comparator is D2's person curve at k=2, NOT its five-fold LOSO",
        frozen=dict(
            input="[sep, closing speed]", hold_policy="subsampled at fit time",
            hyperparameters="unchanged from the D1/D2 fit",
            kmp_configuration=f"§57 closing-speed gate at {GATE_C} — the "
                              f"configuration D2's curve was scored in",
            knn_carried_deliberately="§89.5 — the accuracy half of the "
                                     "cross-user result is matched by a k-NN",
            on_face_reference="pass-2 latch (experiments.d3_contact_offset)",
            controls=f"{N_CONTROL} volume-matched draws, read against their "
                     f"SPREAD (§97)",
            degenerate_cell="same training set, shuffled order, refitted — must "
                            "agree exactly (§97 found order-dependence in "
                            "correspondence_gmr_reference)",
            r_bar="pooled across subjects",
            cross_stream_ceiling_ms=25.0),
        d2_comparator_k2=D2_K2,
        folds={}, controls={})

    for s in subs:
        te = np.where(subj == s)[0]
        tr = np.where(subj != s)[0]
        out["folds"][s] = _fold(*args, tr, te, r_bar, refs, subj)

    # ---- degenerate cell: shuffle the training order, refit, must not move ----
    s0 = subs[0]
    te0, tr0 = np.where(subj == s0)[0], np.where(subj != s0)[0]
    shuf = _fold(*args, tr0, te0, r_bar, refs, subj, shuffle_seed=SEED)
    base = out["folds"][s0]
    out["degenerate_cell"] = dict(
        fold=s0,
        rmse_approach_delta_mm=float(
            shuf["windowed"]["kmp_gated"]["rmse_approach_mm"]
            - base["windowed"]["kmp_gated"]["rmse_approach_mm"]),
        on_face_delta_pts=float(shuf["on_face_pct"]["kmp_gated"]
                                - base["on_face_pct"]["kmp_gated"]),
        cov_delta=float(shuf["cov_median"] - base["cov_median"]),
        must_be_zero=True,
        note="the same demos in a different ORDER; any movement is a nuisance "
             "variable nobody controlled, and it costs one fit to catch")

    # ---- volume-matched controls ----
    rng = np.random.default_rng(SEED)
    n_te = int(np.median([out["folds"][s]["n_test"] for s in subs]))
    ctrl = []
    for _ in range(N_CONTROL):
        te = rng.choice(n, size=n_te, replace=False)
        tr = np.setdiff1d(np.arange(n), te)
        ctrl.append(_fold(*args, tr, te, r_bar, refs, subj))

    def pull(key, arm="kmp_gated"):
        if key == "on_face_pct":
            return np.array([c["on_face_pct"][arm] for c in ctrl], float)
        if key in ("cov_median", "support_dist_median"):
            return np.array([c[key] for c in ctrl], float)
        return np.array([c["windowed"][arm][key] for c in ctrl], float)

    out["controls"] = dict(
        n_draws=N_CONTROL,
        mean={k: float(pull(k).mean()) for k in
              ("rmse_approach_mm", "frac_err_approach", "on_face_pct",
               "cov_median", "support_dist_median")},
        spread={k: float(pull(k).max() - pull(k).min()) for k in
                ("rmse_approach_mm", "frac_err_approach", "on_face_pct",
                 "cov_median", "support_dist_median")},
        note="the spread across identically-constructed draws IS the noise "
             "floor for every fold-level comparison; a fold difference smaller "
             "than it carries no claim")

    cm = out["controls"]["mean"]
    out["gate"] = {}
    for s in subs:
        f = out["folds"][s]
        out["gate"][s] = dict(
            identity_cost_mm=float(f["windowed"]["kmp_gated"]["rmse_approach_mm"]
                                   - cm["rmse_approach_mm"]),
            on_face_cost_pts=float(f["on_face_pct"]["kmp_gated"]
                                   - cm["on_face_pct"]),
            cov_ratio=float(f["cov_median"] / max(cm["cov_median"], 1e-30)),
            support_dist_ratio=float(f["support_dist_median"]
                                     / max(cm["support_dist_median"], 1e-12)))

    out["metric_usability"] = dict(
        never_arrives="NOT usable fold-to-fold — a paired, single-reference "
                      "statistic; control draws swamp it",
        on_face_pct="primary contact headline; robust to the reference on D2 "
                    "but NOT on D3 (notes/d3/prop_face.json) — carry that",
        covariance="usable: model-internal, so it does not inherit test-set "
                   "draw noise")
    return out


def main() -> int:
    # §127.12 — promote the order-INVARIANT reference builder at the ENTRY POINT.
    # The default correspondence_gmr_reference is order-dependent; under the
    # frozen combined cut its degenerate cell (where two arms MUST agree) came
    # out at 5.0 pts of on-face.  Done here, not in _fold, so callers that pick
    # a builder themselves are unaffected.
    KMP_KW.clear(); KMP_KW.update({**dict(KMP_KW), "ref_builder": _ref_builder()})
    res = run()
    print("fold          arm            apprRMSE  frac_err  on-face%  never%   "
          "cov")
    for s, f in res["folds"].items():
        print(f"{s[3:5]:14s} {'demo':14s} {'':8s}  {'':8s}  "
              f"{f['on_face_pct']['demo']:8.1f}")
        for a in ("kmp_gated", f"knn_k{KNN_K}", "dist", "hold"):
            w, ar = f["windowed"][a], f["arrival"][a]
            print(f"{'':14s} {a:14s} {w['rmse_approach_mm']:8.1f}  "
                  f"{w.get('frac_err_approach', float('nan')):8.3f}  "
                  f"{f['on_face_pct'][a]:8.1f}  "
                  f"{ar['never_arrives_rate'] * 100:6.1f}  "
                  f"{f['cov_median']:.3g}")
    d = res["degenerate_cell"]
    print(f"\ndegenerate cell ({d['fold'][3:5]}, shuffled training order): "
          f"ΔRMSE {d['rmse_approach_delta_mm']:+.4f} mm, "
          f"Δon-face {d['on_face_delta_pts']:+.2f} pts, "
          f"Δcov {d['cov_delta']:+.3g}")
    c = res["controls"]
    print(f"\nvolume-matched controls ({c['n_draws']} draws)  mean / spread:")
    for k in ("rmse_approach_mm", "on_face_pct", "cov_median"):
        print(f"  {k:20s} {c['mean'][k]:10.3f}  ±spread {c['spread'][k]:.3f}")
    print("\nvs D2's person curve at k=2 training bodies:")
    k2 = res["d2_comparator_k2"]
    pooled_on = np.mean([f["on_face_pct"]["kmp_gated"]
                         for f in res["folds"].values()])
    pooled_rmse = np.mean([f["windowed"]["kmp_gated"]["rmse_approach_mm"]
                           for f in res["folds"].values()])
    print(f"  kmp_gated on-face  D3 {pooled_on:.1f} %   D2 k=2 "
          f"{k2['kmp_gated']['on_face_pct']} %")
    print(f"  kmp_gated RMSE     D3 {pooled_rmse:.1f} mm  D2 k=2 "
          f"{k2['kmp_gated']['rmse_approach_mm']} mm")
    print(f"  demonstration      D3 "
          f"{np.mean([f['on_face_pct']['demo'] for f in res['folds'].values()]):.1f} %"
          f"   D2 {k2['demo_pooled_on_face_pct']} %")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1, default=str))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
