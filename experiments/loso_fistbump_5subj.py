"""Fist-bump LOSO, 5 observed subjects — the full-corpus cross-subject run.

SCOPE (pre-registered 2026-07-10, before any held-out number was computed):
subjects ``pilot`` (S1+S2+FB4, 26 usable takes), ``fb0708`` (FB3, 19),
``fb0709`` (FB5, 23), ``fb0710`` (FB6, 13), ``fb0710b`` (FB7, 17); same
controlled agent throughout. Design, predictors, gates and readouts are the
3-subject run's (``loso_fistbump_3subj`` — machinery imported from there,
not copied) with three additions:

- thresholds from the 5-subject freeze
  (``frozen_thresholds_loso_5subj.json``; pooling unit = subsession × tempo
  cell where tempo labels exist, the FB6 finding);
- FB6/FB7 join the static-C deployment read (plate secured, single donning
  each → their take-0 static check covers the whole session);
- per-tempo-cell diagnostic readout on the tempo-labeled test folds
  (fb0710, fb0710b): hybrid position/orientation@contact per cell —
  reported, not gated (the frozen gate stays fold-level).

Pre-registered gates (unchanged): (a) position — raw KMP-A beats kNN per
fold; (b) orientation — hybrid@contact within the fold's frozen 2σ_within;
(c) hybrid−A(cal) orientation delta ≤ 0; (d) covariance honesty
corr(dist, pred var) > 0 on cross-subject queries.

Run: python3 -m experiments.loso_fistbump_5subj
Outputs: console + notes/fistbump_loso/results_5subj.json + shape_5subj.png.
"""

from __future__ import annotations

import json
import os

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from eval.loo import run_cross_session
from eval.score import score_prediction_fullrot
from experiments.variant_ab_fistbump import knn_fn, naive_mean_fn
from experiments.dataset_fistbump import load_fistbump, split_by_subject
from experiments.loso_fistbump_calibrated import calibrate_set, calibrate_demo
from experiments.loso_fistbump import shape_points
from experiments.loso_fistbump_3subj import (
    make_cached_kmp_fn, make_posB_fn, make_hybrid_fn,
    roll_split_at_contact, _report, R_NC,
)
from scipy.spatial.transform import Rotation as R

OUT_DIR = "/home/eric/Devel/kmp/notes/fistbump_loso"
QC_ROOT = "/home/eric/Devel/kmp/notes/fistbump_qc"
THRESH_JSON = f"{QC_ROOT}/frozen_thresholds_loso_5subj.json"
C_BLUE, C_AQUA, C_RED, C_GRID = "#2a78d6", "#1baf7a", "#e34948", "#e8e8e4"

STATIC_JSONS = {          # subject → their static contact-pose check
    "fb0708": f"{QC_ROOT}/FB_2026_07_08/static_check.json",
    "pilot": f"{QC_ROOT}/FB_2026_07_07_Recapture/static_check.json",
    "fb0709": f"{QC_ROOT}/FB_2026_07_09/static_check.json",
    "fb0710": f"{QC_ROOT}/FB_2026_07_10/static_check.json",
    "fb0710b": f"{QC_ROOT}/FB2_2026_07_10/static_check.json",
}
# donning units whose static check actually covers them (same donning):
STATIC_COVERED = {"FB3-pre": "fb0708", "FB4": "pilot",
                  "FB5-d1": "fb0709", "FB5-d2": "fb0709",
                  "FB6": "fb0710", "FB7": "fb0710b"}


def main() -> int:
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(THRESH_JSON) as f:
        frozen = json.load(f)

    demos, meta = load_fistbump()
    by_subj_raw = split_by_subject(demos, meta)
    cal_demos, Cs = calibrate_set(demos, meta)
    by_subj_cal = split_by_subject(cal_demos, meta)
    by_subj_meta = {}
    for m in meta:
        by_subj_meta.setdefault(m["subject"], []).append(m)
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

    gate_rows = []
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

        # per-tempo-cell diagnostic (tempo-labeled test folds only)
        tempos = [m["tempo"] for m in by_subj_meta[test_subj]]
        if any(tempos):
            hyb = make_hybrid_fn()
            per = [score_prediction_fullrot(hyb(train_cal, t, i), t)
                   for i, t in enumerate(by_subj_cal[test_subj])]
            cells = {}
            for c in sorted(set(tempos)):
                sel = [p for p, tp in zip(per, tempos) if tp == c]
                cells[c] = dict(
                    n=len(sel),
                    pos_contact_mm=round(float(np.mean(
                        [p["pos_endpoint_err_mm"] for p in sel])), 1),
                    orient_deg=round(float(np.mean(
                        [p["orient_deg_grasp"] for p in sel])), 2))
                print(f"    hybrid per tempo [{c:7s}] n={cells[c]['n']}  "
                      f"pos@c {cells[c]['pos_contact_mm']:6.1f} mm  "
                      f"orient@c {cells[c]['orient_deg']:5.1f}°")
            fold["hybrid_per_tempo"] = cells

        a, knn = fold["raw KMP A"], fold["kNN (k=10)"]
        hyb_f = fold["cal hybrid (nc)"]
        g_pos = a["pos_rmse_mm"] < knn["pos_rmse_mm"]
        g_orient = hyb_f["orient_deg_grasp_mean"] <= thresh
        g_delta = (hyb_f["orient_deg_grasp_mean"]
                   - fold["cal KMP A"]["orient_deg_grasp_mean"])
        gate_rows.append((test_subj, g_pos, g_orient, g_delta))
        print(f"  gates: A-beats-kNN(pos): "
              f"{'PASS' if g_pos else 'FAIL'} "
              f"({a['pos_rmse_mm']:.1f} vs {knn['pos_rmse_mm']:.1f})   "
              f"hybrid within 2σ: {'PASS' if g_orient else 'FAIL'} "
              f"({hyb_f['orient_deg_grasp_mean']:.1f}° vs {thresh:.1f}°)   "
              f"hybrid−A(cal) orient: {g_delta:+.2f}°")
        results[f"fold_test={test_subj}"] = fold

    # ---- shape test (calibrated A, pooled-others training) -----------------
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
    fig.suptitle("fist-bump 5-subject LOSO — error vs distance-to-support",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(f"{OUT_DIR}/shape_5subj.png", dpi=110)
    plt.close(fig)

    # ---- combined vs per-person (raw A, per-subject LOTO) ------------------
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

    print("\n=== gate summary ===")
    for s, gp, go, gd in gate_rows:
        print(f"  test={s:8s} pos {'PASS' if gp else 'FAIL'}  "
              f"orient-2σ {'PASS' if go else 'FAIL'}  "
              f"hybrid−A {gd:+.2f}°")

    with open(f"{OUT_DIR}/results_5subj.json", "w") as f:
        json.dump(results, f, indent=1)
    print(f"\n  outputs -> {OUT_DIR}/results_5subj.json, shape_5subj.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
