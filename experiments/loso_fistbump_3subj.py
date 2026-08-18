"""Fist-bump LOSO, 3 observed subjects — first pooled-training cross-subject run.

SCOPE (pre-registered 2026-07-09, before any held-out number was computed):
subjects ``pilot`` (S1+S2+FB4, 26 usable takes), ``fb0708`` (FB3, 19),
``fb0709`` (FB5, 23); same controlled agent throughout. Folds are
leave-one-SUBJECT-out (invariant 9), training = the POOLED other two
subjects (the first run where LOSO training is itself multi-person).
Gated on ``validate_frames_fistbump`` PASS (re-run 2026-07-09 incl. FB4/FB5)
and the re-frozen 3-subject thresholds
(``notes/fistbump_qc/frozen_thresholds_loso.json``, 2σ: test=fb0708 12.48°,
test=fb0709 11.69°, test=pilot 9.99°). Tempo cells remain unexercised, so
the [pos]-vs-[pos,vel] ablation is NOT rerun (no designed support).

Design settled from the 2-subject run (memory 2026-07-08/09):
**position-only input everywhere** (obs-orientation input adds the noisiest
channel; HR lesson) and **Variant B confined to the near-contact region**
(B's rel target is tight at contact but lever-arm-amplified at onset).

Predictors per fold:

1. raw A (pos input → absolute output), raw B (pose input → rel output;
   continuity with the 2-subject read), kNN(k=10), naive mean.
2. calibrated A / calibrated B — per-donning contact-derived C
   (attribution/upper-bound read, method of ``loso_fistbump_calibrated``).
3. **near-contact hybrid (the settled candidate):** calibrated frames,
   position-only input for BOTH arms (B-arm = pos input → ``fb_variant_b``
   rel target). Predictions blended in the assembled absolute pose:
   ``w(t) = clip(1 − d_c(t)/R_NC, 0, 1)`` with ``d_c(t)`` = distance of the
   obs input position to the TRAINING-set mean obs contact position and
   **R_NC = 0.25 m** (pre-registered: ~⅓ of the 0.8 m launch distance,
   inside the monotonic final approach, the DMP→KMP handoff scale).
   Position lerp, orientation geodesic blend (slerp) by the same w.
4. **static-C deployment read:** re-run calibrated B + hybrid with the
   deployment-legitimate static-check C swapped in where one exists for the
   donning unit — FB3-pre, FB4, FB5-d1, FB5-d2 (the FB5 plate falls strand
   d3–d5; those and S1/S2/FB3-post keep contact-C, logged). The Δ vs read 2
   prices "static check instead of held-out contact frames".
5. shape test (calibrated A): within- vs cross-subject error vs
   distance-to-support on shared bins + covariance honesty.
6. combined-vs-per-person (raw A, per-subject LOTO): train own-others vs
   own-others + all other subjects — does pooling strangers cost?

Roll decomposition (from the 2026-07-09 static finding — static-vs-dynamic
C offsets are 78–89 % roll about the measured contact axis): contact
orientation errors for A/B/hybrid are additionally split into the component
about the test subject's measured contact axis (their static-check swept
axis, deployment-legitimate) vs the non-roll remainder. The frozen 2σ gate
stays on the FULL angle (invariant 6); the split is reported because the
measured task tolerance (roll spans 49.5–88.8°) prices roll differently —
a decision input for the eventual deployment metric, not a new gate.

Pre-registered gates: (a) position — raw KMP-A beats kNN per fold;
(b) orientation — hybrid@contact within the fold's frozen 2σ_within;
(c) hybrid−A orientation delta ≤ 0 (the rel frame must not hurt);
(d) covariance honesty corr(dist, pred var) > 0 on cross-subject queries.

Run: python3 -m experiments.loso_fistbump_3subj
Outputs: console + notes/fistbump_loso/results_3subj.json + shape_3subj.png.
"""

from __future__ import annotations

import json
import os

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.spatial.transform import Rotation as R

from kmp_core.reactive import (fit_reactive_kmp, predict_demo,
                               correspondence_gmr_reference)
from eval.loo import run_cross_session
from eval.score import score_prediction_fullrot
from frames.handrel import (variant_a_input, variant_a_target,
                            assemble_variant_a, assemble_variant_b,
                            baton_to_handrel)
from experiments.variant_ab_fistbump import (
    make_kmp_fn, knn_fn, naive_mean_fn, N_STATES, N_REF, KH_SCALE, LAMDA,
)
from experiments.dataset_fistbump import (load_fistbump, split_by_subject,
                                          fb_variant_b_target)
from experiments.loso_fistbump_calibrated import calibrate_set, calibrate_demo
from experiments.loso_fistbump import shape_points
from experiments.fistbump_qc import quat_mean

OUT_DIR = "/home/eric/Devel/kmp/notes/fistbump_loso"
QC_ROOT = "/home/eric/Devel/kmp/notes/fistbump_qc"
THRESH_JSON = f"{QC_ROOT}/frozen_thresholds_loso.json"
R_NC = 0.25              # m — near-contact blend radius (pre-registered)
C_BLUE, C_AQUA, C_RED, C_GRID = "#2a78d6", "#1baf7a", "#e34948", "#e8e8e4"

STATIC_JSONS = {          # subject → their static contact-pose check
    "fb0708": f"{QC_ROOT}/FB_2026_07_08/static_check.json",
    "pilot": f"{QC_ROOT}/FB_2026_07_07_Recapture/static_check.json",
    "fb0709": f"{QC_ROOT}/FB_2026_07_09/static_check.json",
}
# donning units whose static check actually covers them (same donning):
STATIC_COVERED = {"FB3-pre": "fb0708", "FB4": "pilot",
                  "FB5-d1": "fb0709", "FB5-d2": "fb0709"}


def _cache(fit):
    """Fit once per training list; run_cross_session calls per demo. The
    memo pins the train list itself so its id() can never be recycled."""
    memo = {}
    def fitted(train):
        k = id(train)
        if k not in memo or memo[k][0] is not train:
            memo[k] = (train, fit(train))
        return memo[k][1]
    return fitted


def make_cached_kmp_fn(variant: str):
    """`variant_ab_fistbump.make_kmp_fn` with the fit cached per train list
    (identical hyperparameters/targets — only the refit-per-test-demo cost
    is removed)."""
    from frames.handrel import variant_b_input
    inp = variant_a_input if variant == "A" else variant_b_input
    tgt = variant_a_target if variant == "A" else fb_variant_b_target
    asm = assemble_variant_a if variant == "A" else assemble_variant_b
    fitted = _cache(lambda train: fit_reactive_kmp(
        train, inp, tgt, n_states=N_STATES, n_ref=N_REF,
        kh_scale=KH_SCALE, lamda=LAMDA,
        ref_builder=correspondence_gmr_reference)[0])
    def predict_fn(train, test, idx):
        return asm(predict_demo(fitted(train), test, inp), test)
    return predict_fn


def make_posB_fn():
    """Variant-B rel target from a position-only input (settled design)."""
    fitted = _cache(lambda train: fit_reactive_kmp(
        train, variant_a_input, fb_variant_b_target, n_states=N_STATES,
        n_ref=N_REF, kh_scale=KH_SCALE, lamda=LAMDA,
        ref_builder=correspondence_gmr_reference)[0])
    def predict_fn(train, test, idx):
        return assemble_variant_b(predict_demo(fitted(train), test,
                                               variant_a_input), test)
    return predict_fn


def make_hybrid_fn():
    """Near-contact blend of pos-input A and pos-input B (see docstring)."""
    def fit(train):
        kA, _ = fit_reactive_kmp(
            train, variant_a_input, variant_a_target, n_states=N_STATES,
            n_ref=N_REF, kh_scale=KH_SCALE, lamda=LAMDA,
            ref_builder=correspondence_gmr_reference)
        kB, _ = fit_reactive_kmp(
            train, variant_a_input, fb_variant_b_target, n_states=N_STATES,
            n_ref=N_REF, kh_scale=KH_SCALE, lamda=LAMDA,
            ref_builder=correspondence_gmr_reference)
        p_contact = np.mean([variant_a_input(d)[:, -1] for d in train], axis=0)
        return kA, kB, p_contact
    fitted = _cache(fit)

    def predict_fn(train, test, idx):
        kA, kB, p_contact = fitted(train)
        a12 = assemble_variant_a(predict_demo(kA, test, variant_a_input), test)
        b12 = assemble_variant_b(predict_demo(kB, test, variant_a_input), test)
        d_c = np.linalg.norm(variant_a_input(test)
                             - p_contact[:, None], axis=0)     # (T,)
        w = np.clip(1.0 - d_c / R_NC, 0.0, 1.0)
        out = np.array(test, dtype=float, copy=True)
        out[0:3] = (1 - w) * a12[0:3] + w * b12[0:3]
        Ra = R.from_rotvec(a12[3:6].T)
        Rb = R.from_rotvec(b12[3:6].T)
        rv = (Ra.inv() * Rb).as_rotvec() * w[:, None]
        out[3:6] = (Ra * R.from_rotvec(rv)).as_rotvec().T
        return out
    return predict_fn


# ------------------------------------------------------------- roll split
def roll_split_at_contact(pred12, test12, axis_obs):
    """Contact orientation error (deg) → (full, roll-about-axis, non-roll).
    Error rotation taken in the obs plate frame (where the axis lives)."""
    rel_p = baton_to_handrel(pred12[0:6], test12[6:12])[3:6, -1]
    rel_t = baton_to_handrel(test12[0:6], test12[6:12])[3:6, -1]
    rv = (R.from_rotvec(rel_t).inv() * R.from_rotvec(rel_p)).as_rotvec()
    full = np.degrees(np.linalg.norm(rv))
    roll = np.degrees(abs(float(np.dot(rv, axis_obs))))
    nonroll = np.degrees(np.linalg.norm(rv - np.dot(rv, axis_obs) * axis_obs))
    return full, roll, nonroll


def _report(name, agg, thresh=None):
    line = (f"  {name:26s} pos_rmse {agg['pos_rmse_mm']:6.1f} mm  "
            f"pos@contact {agg['pos_endpoint_err_mm_mean']:6.1f} mm  "
            f"orient@contact {agg['orient_deg_grasp_mean']:5.1f}°"
            f" (±{agg['orient_deg_grasp_std']:.1f})")
    if thresh is not None:
        line += (f"  [2σ={thresh:.1f}° "
                 f"{'within' if agg['orient_deg_grasp_mean'] <= thresh else 'ABOVE'}]")
    print(line)
    return {k: agg[k] for k in ("pos_rmse_mm", "pos_endpoint_err_mm_mean",
                                "orient_deg_grasp_mean",
                                "orient_deg_grasp_std")}


def main() -> int:
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(THRESH_JSON) as f:
        frozen = json.load(f)

    demos, meta = load_fistbump()
    by_subj_raw = split_by_subject(demos, meta)
    cal_demos, Cs = calibrate_set(demos, meta)
    by_subj_cal = split_by_subject(cal_demos, meta)
    subjects = sorted(by_subj_raw)
    print(f"subjects: { {s: len(d) for s, d in by_subj_raw.items()} }")
    axes_obs = {s: np.array(json.load(open(p))["axis_body"]["obs"])
                for s, p in STATIC_JSONS.items()}

    # static-C set: swap the deployment calibration where covered
    static_C = {}
    for unit, subj in STATIC_COVERED.items():
        sc = json.load(open(STATIC_JSONS[subj]))
        static_C[unit] = (np.array(sc["hold_rel_pos_m"]),
                          R.from_quat(sc["hold_rel_pose_quat_xyzw"]))
    stat_demos = [calibrate_demo(d, *static_C[m["subsession"]])
                  if m["subsession"] in static_C
                  else calibrate_demo(d, *Cs[m["subsession"]])
                  for d, m in zip(demos, meta)]
    by_subj_stat = split_by_subject(stat_demos, meta)

    results = {"frozen_thresholds": {k: v["threshold_2sigma_deg"]
                                     for k, v in frozen["folds"].items()},
               "R_NC_m": R_NC,
               "static_covered_units": sorted(static_C)}

    raw_preds = [("raw KMP A", make_cached_kmp_fn("A")),
                 ("raw KMP B", make_cached_kmp_fn("B")),
                 ("kNN (k=10)", knn_fn),
                 ("naive mean", naive_mean_fn)]
    cal_preds = [("cal KMP A", make_cached_kmp_fn("A")),
                 ("cal KMP B", make_cached_kmp_fn("B")),
                 ("cal posB", make_posB_fn()),
                 ("cal hybrid (nc)", make_hybrid_fn())]
    stat_preds = [("static-C KMP B", make_cached_kmp_fn("B")),
                  ("static-C hybrid", make_hybrid_fn())]

    for test_subj in subjects:
        train_subjs = [s for s in subjects if s != test_subj]
        thresh = frozen["folds"][f"test={test_subj}"]["threshold_2sigma_deg"]
        fold = {}
        print(f"\n#### fold test={test_subj} (train={'+'.join(train_subjs)}, "
              f"n_train={sum(len(by_subj_raw[s]) for s in train_subjs)}, "
              f"n_test={len(by_subj_raw[test_subj])})  2σ={thresh:.1f}°")
        for tag, preds, groups in (
                ("raw", raw_preds, by_subj_raw),
                ("cal", cal_preds, by_subj_cal),
                ("static", stat_preds, by_subj_stat)):
            train = [d for s in train_subjs for d in groups[s]]
            for name, fn in preds:
                agg = run_cross_session(train, groups[test_subj], fn,
                                        score_fn=score_prediction_fullrot,
                                        verbose=False)
                fold[name] = _report(name, agg,
                                     thresh if "KMP" in name or "hybrid" in name
                                     or "posB" in name else None)

        # roll split at contact (calibrated A vs hybrid), test subject's axis
        ax = axes_obs[test_subj]
        train_cal = [d for s in train_subjs for d in by_subj_cal[s]]
        for name, fn in (("cal KMP A", make_cached_kmp_fn("A")),
                         ("cal hybrid (nc)", make_hybrid_fn())):
            sp = np.array([roll_split_at_contact(
                fn(train_cal, t, i), t, ax)
                for i, t in enumerate(by_subj_cal[test_subj])])
            fold[name]["roll_split"] = dict(
                full=round(float(sp[:, 0].mean()), 2),
                roll=round(float(sp[:, 1].mean()), 2),
                nonroll=round(float(sp[:, 2].mean()), 2))
            print(f"    {name:24s} contact err split: full "
                  f"{sp[:, 0].mean():5.1f}°  roll {sp[:, 1].mean():5.1f}°  "
                  f"non-roll {sp[:, 2].mean():5.1f}°")

        a, knn = fold["raw KMP A"], fold["kNN (k=10)"]
        hyb = fold["cal hybrid (nc)"]
        print(f"  gates: A-beats-kNN(pos): "
              f"{'PASS' if a['pos_rmse_mm'] < knn['pos_rmse_mm'] else 'FAIL'} "
              f"({a['pos_rmse_mm']:.1f} vs {knn['pos_rmse_mm']:.1f})   "
              f"hybrid within 2σ: "
              f"{'PASS' if hyb['orient_deg_grasp_mean'] <= thresh else 'FAIL'} "
              f"({hyb['orient_deg_grasp_mean']:.1f}° vs {thresh:.1f}°)   "
              f"hybrid−A(cal) orient: "
              f"{hyb['orient_deg_grasp_mean'] - fold['cal KMP A']['orient_deg_grasp_mean']:+.2f}°")
        results[f"fold_test={test_subj}"] = fold

    # ---- shape test (calibrated A, pooled-others training) --------------------
    print("\n#### shape test (calibrated, pooled-others training)")
    d_w, e_w = [], []
    for s in subjects:
        ds = by_subj_cal[s]
        for i in range(len(ds)):
            di, ei, _ = shape_points([d for j, d in enumerate(ds) if j != i],
                                     [ds[i]])
            d_w.append(di); e_w.append(ei)
    d_w, e_w = np.concatenate(d_w), np.concatenate(e_w)
    d_c, e_c, v_c = [], [], []
    for test_subj in subjects:
        train = [d for s in subjects if s != test_subj
                 for d in by_subj_cal[s]]
        di, ei, vi = shape_points(train, by_subj_cal[test_subj])
        d_c.append(di); e_c.append(ei); v_c.append(vi)
    d_c, e_c, v_c = map(np.concatenate, (d_c, e_c, v_c))
    r_vc = float(np.corrcoef(d_c, v_c)[0, 1])
    edges = np.quantile(np.concatenate([d_w, d_c]), np.linspace(0, 1, 8))
    gaps, rows = [], []
    print(f"  {'dist bin (mm)':>18s}   within err   cross err   gap")
    for lo, hi in zip(edges[:-1], edges[1:]):
        mw = (d_w >= lo) & (d_w <= hi)
        mc = (d_c >= lo) & (d_c <= hi)
        ew = e_w[mw].mean() if mw.sum() >= 20 else np.nan
        ec = e_c[mc].mean() if mc.sum() >= 20 else np.nan
        gap = ec - ew if np.isfinite(ew) and np.isfinite(ec) else np.nan
        if np.isfinite(gap):
            gaps.append(gap)
        rows.append((lo, hi, ew, ec, gap))
        print(f"  [{lo:7.1f},{hi:7.1f}]   {ew:7.1f}      {ec:7.1f}   {gap:+7.1f}")
    print(f"  median identity gap {np.median(gaps):+.1f} mm  "
          f"corr(dist, pred var) = {r_vc:+.2f} "
          f"({'PASS' if r_vc > 0 else 'FAIL'})")
    results["shape"] = dict(median_gap_mm=float(np.median(gaps)),
                            corr_dist_var=r_vc)

    fig, ax_ = plt.subplots(figsize=(8, 4.6))
    mids = 0.5 * (edges[:-1] + edges[1:])
    ax_.scatter(d_c, e_c, s=6, color=C_AQUA, alpha=0.2, lw=0,
                label="cross-subject queries")
    ax_.plot(mids, [r[2] for r in rows], "o-", color=C_BLUE,
             label="within-subject (binned)")
    ax_.plot(mids, [r[3] for r in rows], "o-", color=C_RED,
             label="cross-subject (binned)")
    ax_.set_xlabel("input distance to training support (mm)")
    ax_.set_ylabel("position error (mm)")
    ax_.grid(color=C_GRID, lw=0.7); ax_.set_axisbelow(True)
    ax_.legend(frameon=False, fontsize=9)
    fig.suptitle("fist-bump 3-subject LOSO — error vs distance-to-support",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(f"{OUT_DIR}/shape_3subj.png", dpi=110)
    plt.close(fig)

    # ---- combined vs per-person (raw A, per-subject LOTO) ---------------------
    print("\n#### combined-vs-per-person (raw A, per-subject LOTO)")
    fnA = make_cached_kmp_fn("A")
    results["combined_vs_per_person"] = {}
    for s in subjects:
        own = by_subj_raw[s]
        others = [d for o in subjects if o != s for d in by_subj_raw[o]]
        r_own, r_comb = [], []
        for i in range(len(own)):
            tr_own = [d for j, d in enumerate(own) if j != i]
            agg1 = run_cross_session(tr_own, [own[i]], fnA,
                                     score_fn=score_prediction_fullrot,
                                     verbose=False)
            agg2 = run_cross_session(tr_own + others, [own[i]], fnA,
                                     score_fn=score_prediction_fullrot,
                                     verbose=False)
            r_own.append(agg1["pos_rmse_mm"])
            r_comb.append(agg2["pos_rmse_mm"])
        print(f"  {s:7s}: own-only {np.mean(r_own):6.1f} mm  "
              f"own+others {np.mean(r_comb):6.1f} mm  "
              f"Δ {np.mean(r_comb) - np.mean(r_own):+.1f} mm")
        results["combined_vs_per_person"][s] = dict(
            own=round(float(np.mean(r_own)), 2),
            combined=round(float(np.mean(r_comb)), 2))

    with open(f"{OUT_DIR}/results_3subj.json", "w") as f:
        json.dump(results, f, indent=1)
    print(f"\n  outputs -> {OUT_DIR}/results_3subj.json, shape_3subj.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
