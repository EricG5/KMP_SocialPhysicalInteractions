"""Test 3 of the cross-user scaling study — representation ablation, 5-subject
LOSO (notes/CROSS_USER_SCALING_PLAN.md §4-§5).

Three INPUT representations, identical folds and identical OUTPUT target
(absolute controlled-fist pose in origin) and scorer, so only the input encoding
changes:

  A  baseline   observed-fist POSITION in interaction_origin (variant_a_input) —
                the settled invariant-5 control; do NOT drop it.
  B  relational observed fist RELATIVE to the controlled fist (separation vector
                p_obs−p_ctrl, frames.handrel.relational_input) — removes the
                whole-trajectory OFFSET by construction, pins contact≈0 separation
                person-invariantly. Feedback law (uses the controlled channel).
  C  head-norm  observed-fist position scaled by h_ref/h_person ABOUT A FIXED
                CONTACT REFERENCE — scales only the APPROACH SHAPE, leaves the
                contact locus fixed. This anchoring is deliberate: standoff is
                clamped (floor tape), so the contact point is NOT body-scaled
                (pinned near the tape midpoint) — a naive scale about the origin
                would de-normalize the correctly-placed endpoint (the §7.2 trap).
                Head height is the ONLY body scalar in the corpus (no arm/torso
                markers); zero-enrollment, runtime-admissible.

STANDOFF CONFOUND (Eric, 2026-07-21 — carried into the analysis): with
interpersonal distance clamped, a longer-armed person is LESS outstretched at a
fixed-midpoint contact than a shorter-armed one, so arm length expresses itself
as approach POSTURE/SHAPE to a pinned endpoint, not as a freely varying reach.
Any scale factor found here is therefore STANDOFF-SPECIFIC, not a portable
anthropometric law. Scope: this ablation informs the next capture; it does not
license a cross-user generalization claim (corpus is near-uniform, 2 real
geometry outliers). Read fb0710 / fb0710b SEPARATELY (Test 1: different
mechanisms — fb0710 offset, fb0710b reach-shape orthogonal to stature).

Pre-registered readout (CROSS_USER_SCALING_PLAN §1, frozen before results):
  - primary metric = pos@contact per fold, OUTLIERS reported individually;
  - a rep "wins" a fold if pos@contact drops >= 15 mm vs baseline A with no
    in-family fold regressing > 5 mm AND orientation within the frozen 2σ_within;
  - position sanity: baseline A must still beat kNN per fold (else rep rejected);
  - shape read per rep: distance-to-support curve + covariance honesty (corr>0).

Run: python3 -m experiments.loso_scaling_ablation
Outputs: console + notes/fistbump_loso/scaling_ablation.json + .png
"""

from __future__ import annotations

import json
import os

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from kmp_core.reactive import (fit_reactive_kmp, predict_demo,
                               correspondence_gmr_reference)
from eval.loo import run_cross_session
from eval.score import score_prediction_fullrot
from frames.handrel import (variant_a_input, variant_a_target,
                            relational_input, assemble_variant_a, OBS_POS)
from experiments.variant_ab_fistbump import (knn_fn, N_STATES, N_REF, KH_SCALE,
                                             LAMDA)
from experiments.loso_fistbump_3subj import make_cached_kmp_fn, _cache
from experiments.dataset_fistbump import load_fistbump, split_by_subject

OUT_DIR = "/home/eric/Devel/kmp/notes/fistbump_loso"
QC_ROOT = "/home/eric/Devel/kmp/notes/fistbump_qc"
THRESH_JSON = f"{QC_ROOT}/frozen_thresholds_loso_5subj.json"
OUT_JSON = f"{OUT_DIR}/scaling_ablation.json"
OUT_PNG = f"{OUT_DIR}/scaling_ablation.png"
OUTLIERS = ("fb0710", "fb0710b")
WIN_DROP_MM = 15.0        # pos@contact drop that counts as helping an outlier
REGRESS_MM = 5.0          # max tolerated in-family pos@contact regression
C_BLUE, C_AQUA, C_RED, C_GRID, C_ORANGE = \
    "#2a78d6", "#1baf7a", "#e34948", "#e8e8e4", "#e08a1e"


# ---------------------------------------------------------------- arm B / C fns
def make_relational_fn():
    """Arm B predictor: relational input, absolute controlled-fist target."""
    fitted = _cache(lambda train: fit_reactive_kmp(
        train, relational_input, variant_a_target, n_states=N_STATES,
        n_ref=N_REF, kh_scale=KH_SCALE, lamda=LAMDA,
        ref_builder=correspondence_gmr_reference)[0])

    def predict_fn(train, test, idx):
        return assemble_variant_a(
            predict_demo(fitted(train), test, relational_input), test)
    return predict_fn


def make_headnorm_input(train, height_by_id):
    """Build the head-height-normalised input for a fixed training pool:
    ``p_norm(t) = c_ref + (p_obs(t) − c_ref) · (h_ref / h_person)`` with
    ``c_ref`` = mean training contact (fixed) and ``h_ref`` = mean training
    stature. Scales the approach shape about the pinned contact; endpoint stays
    put (standoff confound)."""
    h_ref = float(np.mean([height_by_id[id(d)] for d in train]))
    c_ref = np.mean([np.asarray(d, dtype=float)[OBS_POS][:, -1] for d in train],
                    axis=0)                                   # (3,)

    def inp(demo12):
        d = np.asarray(demo12, dtype=float)
        s = h_ref / height_by_id[id(demo12)]
        p = d[OBS_POS]                                        # (3, T)
        return c_ref[:, None] + (p - c_ref[:, None]) * s
    return inp, h_ref, c_ref


def make_headnorm_fn(height_by_id):
    """Arm C predictor, per-fold h_ref / c_ref built from the training pool."""
    memo = {}

    def fitted(train):
        k = id(train)
        if k not in memo or memo[k][0] is not train:
            inp, h_ref, c_ref = make_headnorm_input(train, height_by_id)
            kmp, _ = fit_reactive_kmp(
                train, inp, variant_a_target, n_states=N_STATES, n_ref=N_REF,
                kh_scale=KH_SCALE, lamda=LAMDA,
                ref_builder=correspondence_gmr_reference)
            memo[k] = (train, kmp, inp, h_ref)
        return memo[k][1:]

    def predict_fn(train, test, idx):
        kmp, inp, _ = fitted(train)
        return assemble_variant_a(predict_demo(kmp, test, inp), test)
    return predict_fn


# ---------------------------------------------------------------- shape read
def shape_general(train, tests, input_fn):
    """(dist_mm, err_mm, var) per strided query — err in ABSOLUTE ctrl-pos space
    (same target for every arm), dist in the arm's own input space (so magnitudes
    are within-arm only; the curve SHAPE + covariance honesty are what transfer)."""
    kmp, info = fit_reactive_kmp(
        train, input_fn, variant_a_target, n_states=N_STATES, n_ref=N_REF,
        kh_scale=KH_SCALE, lamda=LAMDA, with_var=True,
        ref_builder=correspondence_gmr_reference)
    ref_in = info["ref_inputs"]
    dist, err, var = [], [], []
    for demo in tests:
        q = input_fn(demo)
        true6 = variant_a_target(demo)
        for t in range(0, q.shape[1], 4):
            mu, sigma = kmp.predict_mean_var(q[:, t])
            dist.append(np.sqrt(np.min(np.sum(
                (ref_in - q[:, t:t + 1]) ** 2, axis=0))) * 1e3)
            err.append(np.linalg.norm(mu[0:3] - true6[0:3, t]) * 1e3)
            var.append(float(np.trace(sigma[0:3, 0:3])))
    return np.array(dist), np.array(err), np.array(var)


# ---------------------------------------------------------------- main
def main() -> int:
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(THRESH_JSON) as f:
        frozen = json.load(f)

    demos, meta = load_fistbump()
    by_subj = split_by_subject(demos, meta)
    height_by_id = {id(d): m["head_height_m"] for d, m in zip(demos, meta)}
    subjects = sorted(by_subj)
    print(f"subjects: { {s: len(by_subj[s]) for s in subjects} }  "
          f"outliers={OUTLIERS}\n")

    arms = [("A baseline (pos)", make_cached_kmp_fn("A")),
            ("B relational", make_relational_fn()),
            ("C head-norm", make_headnorm_fn(height_by_id))]

    res = {"win_drop_mm": WIN_DROP_MM, "regress_mm": REGRESS_MM,
           "outliers": list(OUTLIERS),
           "frozen_2sigma_deg": {k: v["threshold_2sigma_deg"]
                                 for k, v in frozen["folds"].items()},
           "folds": {}}

    print("#### LOSO folds — pos@contact primary, orientation gated at frozen 2σ")
    for test in subjects:
        train_subjs = [s for s in subjects if s != test]
        train = [d for s in train_subjs for d in by_subj[s]]
        thresh = frozen["folds"][f"test={test}"]["threshold_2sigma_deg"]
        mark = "  <== OUTLIER" if test in OUTLIERS else ""
        print(f"\n  fold test={test} (n_test={len(by_subj[test])}, "
              f"2σ={thresh:.1f}°){mark}")
        fold = {"2sigma_deg": thresh}
        # kNN position sanity
        knn = run_cross_session(train, by_subj[test], knn_fn,
                                score_fn=score_prediction_fullrot, verbose=False)
        fold["kNN_pos_rmse_mm"] = round(knn["pos_rmse_mm"], 1)
        for name, fn in arms:
            agg = run_cross_session(train, by_subj[test], fn,
                                    score_fn=score_prediction_fullrot,
                                    verbose=False)
            fold[name] = dict(
                pos_rmse_mm=round(agg["pos_rmse_mm"], 1),
                pos_contact_mm=round(agg["pos_endpoint_err_mm_mean"], 1),
                orient_deg=round(agg["orient_deg_grasp_mean"], 2),
                orient_within_2sig=bool(agg["orient_deg_grasp_mean"] <= thresh))
            f = fold[name]
            print(f"    {name:18s} pos_rmse {f['pos_rmse_mm']:6.1f}  "
                  f"pos@contact {f['pos_contact_mm']:6.1f} mm  "
                  f"orient@c {f['orient_deg']:5.1f}° "
                  f"[{'within' if f['orient_within_2sig'] else 'ABOVE'} 2σ]")
        base_c = fold["A baseline (pos)"]["pos_contact_mm"]
        for name, _ in arms[1:]:
            fold[name]["delta_vs_A_mm"] = round(fold[name]["pos_contact_mm"]
                                                - base_c, 1)
        print(f"    kNN pos_rmse {fold['kNN_pos_rmse_mm']:.1f} mm  "
              f"(A beats kNN: "
              f"{'PASS' if fold['A baseline (pos)']['pos_rmse_mm'] < fold['kNN_pos_rmse_mm'] else 'FAIL'})"
              f"   ΔB {fold['B relational']['delta_vs_A_mm']:+.1f}  "
              f"ΔC {fold['C head-norm']['delta_vs_A_mm']:+.1f} mm")
        res["folds"][test] = fold

    # ---- win/regress verdict per rep (pre-registered rule) -------------------
    print("\n#### verdict (pre-registered §1 rule)")
    verdict = {}
    for name, _ in arms[1:]:
        outlier_helps = {o: res["folds"][o][name]["delta_vs_A_mm"] for o in OUTLIERS}
        infam_regress = {s: res["folds"][s][name]["delta_vs_A_mm"]
                         for s in subjects if s not in OUTLIERS}
        worst_regress = max(infam_regress.values())
        orient_ok = all(res["folds"][s][name]["orient_within_2sig"]
                        for s in subjects)
        helps_any_outlier = any(d <= -WIN_DROP_MM for d in outlier_helps.values())
        no_bad_regress = worst_regress <= REGRESS_MM
        verdict[name] = dict(
            outlier_delta_mm=outlier_helps,
            worst_infamily_regress_mm=round(worst_regress, 1),
            orient_all_within_2sig=orient_ok,
            helps_outlier=helps_any_outlier,
            passes=bool(helps_any_outlier and no_bad_regress and orient_ok))
        print(f"  {name}: outlier Δ {outlier_helps}  "
              f"worst in-family regress {worst_regress:+.1f} mm  "
              f"orient all within 2σ: {orient_ok}  "
              f"=> {'HELPS' if verdict[name]['passes'] else 'no win by rule'}")
    res["verdict"] = verdict

    # residual on fb0710b (the stature-orthogonal fold) after each arm = the
    # arm-length gap that current data cannot close
    print("\n#### arm-length gap — fb0710b pos@contact after each rep "
          "(Test 1: reach-shape residual ORTHOGONAL to head-height)")
    for name, _ in arms:
        print(f"    {name:18s} {res['folds']['fb0710b'][name]['pos_contact_mm']:6.1f} mm")
    res["fb0710b_arm_length_gap_mm"] = {
        name: res["folds"]["fb0710b"][name]["pos_contact_mm"] for name, _ in arms}

    # ---- shape read per rep --------------------------------------------------
    print("\n#### shape read per rep (LOSO-pooled cross-subject queries)")
    res["shape"] = {}
    shp = {}
    for name, _ in arms:
        input_fn = {"A baseline (pos)": variant_a_input,
                    "B relational": relational_input}.get(name)
        d_all, e_all, v_all = [], [], []
        for test in subjects:
            train = [d for s in subjects if s != test for d in by_subj[s]]
            if name == "C head-norm":
                inp, _, _ = make_headnorm_input(train, height_by_id)
            else:
                inp = input_fn
            di, ei, vi = shape_general(train, by_subj[test], inp)
            d_all.append(di); e_all.append(ei); v_all.append(vi)
        d_all, e_all, v_all = map(np.concatenate, (d_all, e_all, v_all))
        r_v = float(np.corrcoef(d_all, v_all)[0, 1])
        r_e = float(np.corrcoef(d_all, e_all)[0, 1])
        shp[name] = (d_all, e_all)
        res["shape"][name] = dict(corr_dist_var=round(r_v, 2),
                                  corr_dist_err=round(r_e, 2))
        print(f"    {name:18s} corr(dist,err)={r_e:+.2f}  "
              f"corr(dist,pred_var)={r_v:+.2f} "
              f"[{'covariance honest' if r_v > 0 else 'NOT honest'}]")

    with open(OUT_JSON, "w") as f:
        json.dump(res, f, indent=1)

    # ---- plot: pos@contact per fold × rep ------------------------------------
    fig, (axL, axR) = plt.subplots(1, 2, figsize=(12, 4.6))
    xs = np.arange(len(subjects))
    w = 0.26
    colors = {"A baseline (pos)": C_BLUE, "B relational": C_AQUA,
              "C head-norm": C_ORANGE}
    for i, (name, _) in enumerate(arms):
        ys = [res["folds"][s][name]["pos_contact_mm"] for s in subjects]
        axL.bar(xs + (i - 1) * w, ys, w, color=colors[name], label=name)
    for j, s in enumerate(subjects):
        if s in OUTLIERS:
            axL.annotate("outlier", (xs[j], 4), fontsize=7, ha="center",
                         color=C_RED)
    axL.set_xticks(xs); axL.set_xticklabels(subjects, rotation=25, fontsize=8)
    axL.set_ylabel("pos @ contact (mm)")
    axL.set_title("cross-user pos@contact by input representation")
    axL.axhline(WIN_DROP_MM, color=C_GRID, lw=0)  # keep grid style
    axL.legend(frameon=False, fontsize=8)
    axL.grid(color=C_GRID, lw=0.7); axL.set_axisbelow(True)

    for name, _ in arms:
        d, e = shp[name]
        order = np.argsort(d)
        # binned mean curve
        edges = np.quantile(d, np.linspace(0, 1, 8))
        mids, means = [], []
        for lo, hi in zip(edges[:-1], edges[1:]):
            m = (d >= lo) & (d <= hi)
            if m.sum() >= 15:
                mids.append(0.5 * (lo + hi)); means.append(e[m].mean())
        axR.plot(mids, means, "o-", color=colors[name], label=name)
    axR.set_xlabel("input distance to training support (arm's own space, mm)")
    axR.set_ylabel("pos error (mm)")
    axR.set_title("degradation shape (smooth vs cliff)")
    axR.legend(frameon=False, fontsize=8)
    axR.grid(color=C_GRID, lw=0.7); axR.set_axisbelow(True)
    fig.suptitle("fist-bump cross-user scaling ablation (Test 3, 5-subject LOSO)",
                 fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT_PNG, dpi=110)
    plt.close(fig)
    print(f"\n  outputs -> {OUT_JSON}, {OUT_PNG}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
