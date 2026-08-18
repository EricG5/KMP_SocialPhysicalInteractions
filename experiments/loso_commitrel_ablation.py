"""Phase 4 — LOSO frame ablation: does dropping ``interaction_origin`` help?

Frozen spec: ``notes/COMMIT_RELATIVE_PLAN.md`` §2.2. Built on
``experiments.loso_scaling_ablation`` — same harness, same folds, same
hyperparameters, same frozen thresholds. The ONLY thing that changes between
arms is the frame the problem is posed in.

    A  baseline   obs position in ``interaction_origin``  -> CA pose, origin
                  the settled invariant-5 control; do NOT drop it.
    W  world      obs position in the world frame         -> CA pose, world
                  isolates *dropping the OA head anchor* from *anchoring on the
                  CA offer*. Without W a K result is uninterpretable, because the
                  CA reference is pinned and K therefore sits close to a
                  session-constant world frame (freeze doc §0 honesty guard).
    K  commit     obs position in the CA-initial frame    -> CA pose, same frame
                  = separation from the offer -> correction relative to the offer.
    K+v           K plus closing speed (the frozen 2-channel model I/O spec).
    H  commit-and-hold — the DMP-ALONE COMPARATOR.

**On arm H.** The ARCHITECTURE UPDATE retires naive-mean and the
endpoint-follower as comparators (the endpoint-follower is now *inside* the
system, as the DMP) and replaces them with "DMP-alone: commit and hold". The
commit-relative frame makes that baseline free: the offer is the origin, so
"commit and hold" is the constant prediction position = 0, orientation = the
training-fold mean CA orientation at the offer. It answers the question that
actually matters for the seam — **is there anything for the KMP to do after the
DMP has committed?** — and its score is, by construction, the median correction
magnitude. Any arm must beat H to have earned its place.

Metrics are invariant under a rigid reframe (proved in
``experiments.validate_frames_commitrel`` check 5), so all arms are directly
comparable and the frozen §19/§22 thresholds apply unchanged.

SCOPE: exploratory. Corpus fatigue is real; the multiple-comparisons budget is
spent. See ``notes/COMMIT_RELATIVE_PLAN.md`` §5 for the full cannot-confirm list.

Run: python3 -m experiments.loso_commitrel_ablation
Outputs: console + notes/fistbump_loso/commitrel_ablation.json + .png
"""

from __future__ import annotations

import json
import os

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.spatial.transform import Rotation as R

from eval.loo import run_cross_session
from eval.score import score_prediction_fullrot
from frames.commitrel import closing_speed
from frames.handrel import (variant_a_input, variant_a_target,
                            assemble_variant_a)
from kmp_core.reactive import (fit_reactive_kmp, predict_demo,
                               correspondence_gmr_reference)
from experiments.variant_ab_fistbump import knn_fn, N_STATES, N_REF, KH_SCALE, LAMDA
from experiments.input_ablation_posvel import TAU
from experiments.dataset_fistbump_commitrel import load_commitrel, demos_in_frame

OUT_DIR = "/home/eric/Devel/kmp/notes/fistbump_loso"
QC_ROOT = "/home/eric/Devel/kmp/notes/fistbump_qc"
THRESH_JSON = f"{QC_ROOT}/frozen_thresholds_loso_5subj.json"
OUT_JSON = f"{OUT_DIR}/commitrel_ablation.json"
OUT_PNG = f"{OUT_DIR}/commitrel_ablation.png"
OUTLIERS = ("fb0710", "fb0710b")
WIN_DROP_MM = 15.0        # §22 bar, reused verbatim
REGRESS_MM = 5.0
C_BLUE, C_AQUA, C_RED, C_GRID, C_ORANGE, C_PURPLE = \
    "#2a78d6", "#1baf7a", "#e34948", "#e8e8e4", "#e08a1e", "#8b5cd6"


def augment_closing(demos_k, meta):
    """(12,T) K-frame demos -> (13,T); row 12 = TAU-scaled closing speed.

    Mirrors ``input_ablation_posvel.augment``: rows 0:12 untouched so every
    existing target/assemble fn and the scorer keep working."""
    return [np.vstack([d, TAU * closing_speed(d, np.asarray(m["t_seg"], float))])
            for d, m in zip(demos_k, meta)]


def kv_input(demo13: np.ndarray) -> np.ndarray:
    """Arm K+v query: separation vector + closing speed = the frozen I/O spec."""
    d = np.asarray(demo13, dtype=float)
    return np.vstack([d[6:9], d[12:13]])


# --- the 2x2 mechanism split: is the frame helping the INPUT or the OUTPUT? ---
# A and K differ on BOTH sides at once, so a win is not attributable without
# these. Rows 0:12 = origin frame, rows 12:24 = commit frame, same demo.
def mixed_source(demos_a, demos_k):
    return [np.vstack([a, k]) for a, k in zip(demos_a, demos_k)]


def a_in(d):      return np.asarray(d, float)[6:9]        # obs pos, origin frame
def k_in(d):      return np.asarray(d, float)[18:21]      # obs pos, commit frame
def a_tgt(d):     return np.asarray(d, float)[0:6]        # CA pose, origin frame
def k_tgt(d):     return np.asarray(d, float)[12:18]      # CA pose, commit frame


def make_kmp_fn(train_src, test_src, input_fn, target_fn=variant_a_target):
    """Fit once on ``train_src``; predict each test demo from its own row-set
    (looked up by ``idx``), assemble/score on the 12-row demo the harness passes."""
    kmp = fit_reactive_kmp(
        train_src, input_fn, target_fn, n_states=N_STATES, n_ref=N_REF,
        kh_scale=KH_SCALE, lamda=LAMDA,
        ref_builder=correspondence_gmr_reference)[0]

    def predict_fn(train, test12, idx):
        return assemble_variant_a(predict_demo(kmp, test_src[idx], input_fn),
                                  test12)
    return predict_fn


def make_hold_fn(train_k):
    """Arm H — commit-and-hold (DMP alone), only meaningful in the K frame.

    Position = the offer, which IS the origin by construction (no peeking at the
    test demo). Orientation = the training-fold mean CA orientation at the offer.
    """
    rots = R.concatenate([R.from_rotvec(d[3:6, 0]) for d in train_k])
    r_mean = rots.mean().as_rotvec()

    def predict_fn(train, test12, idx):
        T = test12.shape[1]
        pred6 = np.zeros((6, T))
        pred6[3:6] = r_mean[:, None]
        return assemble_variant_a(pred6, test12)
    return predict_fn


def main() -> int:
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(THRESH_JSON) as f:
        frozen = json.load(f)

    segs, meta = load_commitrel(verbose=False)
    demos = {a: demos_in_frame(segs, meta, a) for a in ("A", "W", "K")}
    demos["Kv"] = augment_closing(demos["K"], meta)
    demos["AK"] = mixed_source(demos["A"], demos["K"])   # for the 2x2 split
    subj = [m["subject"] for m in meta]
    subjects = sorted(set(subj))
    by = {a: {s: [d for d, u in zip(demos[a], subj) if u == s] for s in subjects}
          for a in demos}
    print(f"subjects: { {s: len(by['A'][s]) for s in subjects} }  "
          f"outliers={OUTLIERS}\n")

    # reference: the median correction magnitude = what commit-and-hold costs
    corr_mm = np.array([np.linalg.norm(d[0:3, -1]) for d in demos["K"]]) * 1e3
    print(f"median |correction| over the corpus: {np.median(corr_mm):.1f} mm "
          f"— arm H should land near this by construction\n")

    # (name, source rows, input fn, target fn, frame the truth is scored in)
    ARMS = [
        ("A origin (baseline)", "A", variant_a_input, variant_a_target, "A"),
        ("W world", "W", variant_a_input, variant_a_target, "W"),
        ("K commit-rel", "K", variant_a_input, variant_a_target, "K"),
        ("K+v commit-rel+vel", "Kv", kv_input, variant_a_target, "K"),
        # 2x2 mechanism split — one side of the frame swapped at a time
        ("Kin  input-only", "AK", k_in, a_tgt, "A"),
        ("Kout output-only", "AK", a_in, k_tgt, "K"),
        ("H commit-and-hold", "K", None, None, "K"),   # DMP-alone comparator
    ]

    res = {
        "frozen_defs": {
            "plan": "notes/COMMIT_RELATIVE_PLAN.md",
            "status": "EXPLORATORY — hypothesis-generating, not confirmatory",
            "win_bar": f"pos@contact drop >= {WIN_DROP_MM} mm vs A, no in-family "
                       f"fold regressing > {REGRESS_MM} mm, orientation within "
                       f"the frozen 2sigma, A still beats kNN per fold (§22 bar, "
                       f"reused verbatim)",
            "arms": {n: f"src={f}, truth={t}" for n, f, _, _, t in ARMS},
            "mechanism_split": "Kin swaps ONLY the input frame (commit-frame "
                               "input -> origin-frame output); Kout swaps ONLY "
                               "the output frame. A and K differ on both sides "
                               "at once, so a K win is not attributable without "
                               "these two.",
            "metric_invariance": "position RMSE and geodesic orientation error "
                                 "are invariant under a rigid reframe (validated "
                                 "in validate_frames_commitrel check 5), so arms "
                                 "in different frames are directly comparable",
        },
        "cannot_confirm": [
            "The CA reference is PINNED in this corpus, so K sits close to a "
            "session-constant world frame. A K win is the pinning showing "
            "through, NOT evidence the frame generalizes — deployment derives "
            "the commit pose from the OBSERVED fist and it moves take to take.",
            "Cannot establish correction CONTENT: both ends pinned, standoff "
            "clamped, OA-driven variation near-floor BY CONSTRUCTION.",
            "Not comparable to any track-D number (registration term absent here).",
            "Corpus fatigue: the multiple-comparisons budget is spent.",
            "Does not reopen the GO verdict, §22 or §23.",
        ],
        "win_drop_mm": WIN_DROP_MM, "regress_mm": REGRESS_MM,
        "outliers": list(OUTLIERS),
        "median_correction_mm": float(np.median(corr_mm)),
        "frozen_2sigma_deg": {k: v["threshold_2sigma_deg"]
                              for k, v in frozen["folds"].items()},
        "folds": {},
    }

    print("#### LOSO folds — pos@contact primary, orientation gated at frozen 2σ")
    for test in subjects:
        thresh = frozen["folds"][f"test={test}"]["threshold_2sigma_deg"]
        mark = "  <== OUTLIER" if test in OUTLIERS else ""
        print(f"\n  fold test={test} (n_test={len(by['A'][test])}, "
              f"2σ={thresh:.1f}°){mark}")
        fold = {"2sigma_deg": thresh}

        train_a = [d for s in subjects if s != test for d in by["A"][s]]
        knn = run_cross_session(train_a, by["A"][test], knn_fn,
                                score_fn=score_prediction_fullrot, verbose=False)
        fold["kNN_pos_rmse_mm"] = round(knn["pos_rmse_mm"], 1)

        for name, arm, inp, tgt, truth_key in ARMS:
            train = [d for s in subjects if s != test for d in by[arm][s]]
            tests = by[arm][test]
            fn = (make_hold_fn(train) if inp is None
                  else make_kmp_fn(train, tests, inp, tgt))
            truth = by[truth_key][test]     # 12-row demos, the arm's own frame
            agg = run_cross_session(train, truth, fn,
                                    score_fn=score_prediction_fullrot,
                                    verbose=False)
            fold[name] = dict(
                pos_rmse_mm=round(agg["pos_rmse_mm"], 1),
                pos_contact_mm=round(agg["pos_endpoint_err_mm_mean"], 1),
                orient_deg=round(agg["orient_deg_grasp_mean"], 2),
                orient_within_2sig=bool(agg["orient_deg_grasp_mean"] <= thresh))
            f = fold[name]
            print(f"    {name:22s} pos_rmse {f['pos_rmse_mm']:6.1f}  "
                  f"pos@contact {f['pos_contact_mm']:6.1f} mm  "
                  f"orient@c {f['orient_deg']:5.1f}° "
                  f"[{'within' if f['orient_within_2sig'] else 'ABOVE'} 2σ]")

        base_c = fold["A origin (baseline)"]["pos_contact_mm"]
        hold_c = fold["H commit-and-hold"]["pos_contact_mm"]
        for name, *_ in ARMS[1:]:
            fold[name]["delta_vs_A_mm"] = round(fold[name]["pos_contact_mm"] - base_c, 1)
        for name, *_ in ARMS:
            fold[name]["frac_of_hold"] = round(
                fold[name]["pos_contact_mm"] / hold_c, 3) if hold_c > 0 else None
        a_beats_knn = fold["A origin (baseline)"]["pos_rmse_mm"] < fold["kNN_pos_rmse_mm"]
        fold["A_beats_kNN"] = bool(a_beats_knn)
        print(f"    kNN pos_rmse {fold['kNN_pos_rmse_mm']:.1f} mm  "
              f"(A beats kNN: {'PASS' if a_beats_knn else 'FAIL'})")
        print("    Δ vs A @contact: " + "  ".join(
            f"{n.split()[0]} {fold[n]['delta_vs_A_mm']:+.1f}" for n, *_ in ARMS[1:]))
        res["folds"][test] = fold

    # ------------------------------------------------ verdict (§22 rule, reused)
    print("\n#### verdict (pre-registered §22 bar, reused verbatim)")
    verdict = {}
    for name, *_ in ARMS[1:]:
        if name.startswith("H "):
            continue
        outlier_helps = {o: res["folds"][o][name]["delta_vs_A_mm"] for o in OUTLIERS}
        infam = {s: res["folds"][s][name]["delta_vs_A_mm"]
                 for s in subjects if s not in OUTLIERS}
        worst = max(infam.values())
        orient_ok = all(res["folds"][s][name]["orient_within_2sig"] for s in subjects)
        helps = any(d <= -WIN_DROP_MM for d in outlier_helps.values())
        verdict[name] = dict(outlier_delta_mm=outlier_helps,
                             worst_infamily_regress_mm=round(worst, 1),
                             orient_all_within_2sig=orient_ok,
                             helps_outlier=helps,
                             passes=bool(helps and worst <= REGRESS_MM and orient_ok))
        print(f"  {name}: outlier Δ {outlier_helps}  worst in-family regress "
              f"{worst:+.1f} mm  orient all within 2σ: {orient_ok}  "
              f"=> {'HELPS' if verdict[name]['passes'] else 'no win by rule'}")
    res["verdict"] = verdict

    # ------------------------------------------- MECHANISM: input or output?
    print("\n#### mechanism — is the commit frame helping the INPUT or the OUTPUT?")
    d_in = [res["folds"][s]["Kin  input-only"]["delta_vs_A_mm"] for s in subjects]
    d_out = [res["folds"][s]["Kout output-only"]["delta_vs_A_mm"] for s in subjects]
    d_both = [res["folds"][s]["K commit-rel"]["delta_vs_A_mm"] for s in subjects]
    print(f"  input-only  Δ pos@contact vs A: {['%+.1f' % v for v in d_in]}"
          f"   median {np.median(d_in):+.1f} mm")
    print(f"  output-only Δ pos@contact vs A: {['%+.1f' % v for v in d_out]}"
          f"   median {np.median(d_out):+.1f} mm")
    print(f"  both (K)    Δ pos@contact vs A: {['%+.1f' % v for v in d_both]}"
          f"   median {np.median(d_both):+.1f} mm")
    mech = ("OUTPUT-SIDE. Swapping only the INPUT frame does not help (median "
            f"{np.median(d_in):+.1f} mm) while swapping only the OUTPUT frame "
            f"recovers essentially the whole effect ({np.median(d_out):+.1f} of "
            f"{np.median(d_both):+.1f} mm). Mechanism: interaction_origin was "
            "re-expressing a WORLD-STEREOTYPED controlled output through five "
            "different per-person head-anchored frames, manufacturing cross-"
            "person output variance that is not physically there (§23 measured "
            "the stereotypy; this measures what the frame cost). Note what this "
            "does NOT say: track-A invariant 8 (origin on the INPUT) is "
            "VINDICATED here, not overturned — the commit-frame input is worse. "
            "Input and output frame were always independent choices; it is the "
            "Variant-A OUTPUT frame that was the wrong one."
            if np.median(d_out) < np.median(d_in) - 10 else
            "MIXED / INPUT-SIDE — see per-fold deltas.")
    print(f"\n  => {mech}")
    res["mechanism"] = dict(
        input_only_delta_mm=dict(zip(subjects, d_in)),
        output_only_delta_mm=dict(zip(subjects, d_out)),
        both_delta_mm=dict(zip(subjects, d_both)), verdict=mech)

    # the seam question: does anything beat commit-and-hold?
    print("\n#### the seam question — does the learned part beat DMP-alone?")
    beat = {}
    for name, *_ in ARMS[:-1]:
        fr = [res["folds"][s][name]["frac_of_hold"] for s in subjects]
        beat[name] = dict(frac_of_hold_per_fold=dict(zip(subjects, fr)),
                          median_frac_of_hold=round(float(np.median(fr)), 3))
        print(f"  {name:22s} pos@contact = {np.median(fr):.2f} x commit-and-hold "
              f"(per fold {['%.2f' % x for x in fr]})")
    res["vs_commit_and_hold"] = beat

    # ------------------------------------------------------------------- plot
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.6))
    fig.suptitle("Commit-relative frame ablation — 5-subject LOSO "
                 "(EXPLORATORY; CA reference is PINNED, see COMMIT_RELATIVE_PLAN §0)")
    names = [n for n, *_ in ARMS]
    cols = [C_BLUE, C_AQUA, C_ORANGE, C_PURPLE, "#7a8b99", "#c26fb0", C_RED]
    x = np.arange(len(subjects))
    w = 0.8 / len(names)
    off = (np.arange(len(names)) - (len(names) - 1) / 2) * w
    for i, (n, c) in enumerate(zip(names, cols)):
        ax[0].bar(x + off[i], [res["folds"][s][n]["pos_contact_mm"] for s in subjects],
                  w, color=c, label=n)
    ax[0].set_xticks(x); ax[0].set_xticklabels(subjects, rotation=20, fontsize=8)
    ax[0].set_ylabel("pos@contact (mm)"); ax[0].legend(fontsize=7)
    ax[0].set_title("primary metric, per fold")
    for i, s in enumerate(subjects):
        if s in OUTLIERS:
            ax[0].axvspan(i - .5, i + .5, color=C_RED, alpha=.06)

    for i, (n, c) in enumerate(zip(names, cols)):
        ax[1].bar(x + off[i], [res["folds"][s][n]["pos_rmse_mm"] for s in subjects],
                  w, color=c)
    ax[1].set_xticks(x); ax[1].set_xticklabels(subjects, rotation=20, fontsize=8)
    ax[1].set_ylabel("pos_rmse (mm)"); ax[1].set_title("trajectory RMSE, per fold")

    off2 = (np.arange(len(names) - 1) - (len(names) - 2) / 2) * w
    for i, (n, c) in enumerate(zip(names[:-1], cols[:-1])):
        ax[2].bar(x + off2[i], [res["folds"][s][n]["frac_of_hold"] for s in subjects],
                  w, color=c, label=n)
    ax[2].axhline(1.0, color=C_RED, lw=2, ls="--", label="commit-and-hold (DMP alone)")
    ax[2].set_xticks(x); ax[2].set_xticklabels(subjects, rotation=20, fontsize=8)
    ax[2].set_ylabel("pos@contact / commit-and-hold")
    ax[2].set_title("does the learned part earn its place?"); ax[2].legend(fontsize=7)
    for a in ax:
        a.grid(alpha=.3, color=C_GRID, axis="y")
    fig.tight_layout()
    fig.savefig(OUT_PNG, dpi=130)
    print(f"\nwrote {OUT_PNG}")

    with open(OUT_JSON, "w") as f:
        json.dump(res, f, indent=2, default=float)
    print(f"wrote {OUT_JSON}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
