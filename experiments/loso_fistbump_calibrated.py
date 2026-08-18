"""Calibrated-contact-frame LOSO — attribution experiment for the plate
confound (follow-up to ``experiments.loso_fistbump``, 2026-07-08).

QUESTION: how much of the raw LOSO cross-subject error — the 21.8 deg rel
contact-orientation offset that broke Variant B, and the flat ~+22 mm
position identity offset — is per-donning PLATE FRAME artifact rather than
behavior?

METHOD: per donning unit d (subsession: S1, S2, FB3-pre, FB3-post) estimate
one rigid calibration ``C_d`` = mean contact rel pose (ctrl fist in obs plate
frame at the last pre-contact frame, averaged over d's usable takes), and
re-express every demo's observed-hand frame as ``H~(t) = H(t) o C_d``. In the
calibrated frame the contact pose is ~identity for every donning, so
per-donning plate placement divides out of Variant B's target AND input, and
the plate-position artifact divides out of Variant A's input. Whatever
cross-subject error SURVIVES calibration is behavior (coupling style, meet
geometry), not measurement frame.

PRE-REGISTERED STATUS (fixed before running): this is an ATTRIBUTION read,
not a deployment claim — the test subject's contact-derived ``C_d`` uses
held-out takes (one mean pose per donning), i.e. it upper-bounds what a
per-donning calibration could recover. The deployment-legitimate calibration
is the static contact-pose check; only FB3-pre has one, so:

  * read 3 compares static-check-derived C vs contact-derived C on FB3-pre —
    if they agree, the 30 s static check is proven sufficient as the
    calibration source (the next-capture protocol claim);
  * the FB3-pre-static fold read reruns test=fb0708 with the static C on pre
    takes (post keeps contact-C: its donning has no static check — exactly
    why the re-don rule was added).

Reads: (1) calibrated LOSO A + B vs the raw results
(notes/fistbump_loso/results.json); (2) calibrated shape-test gap vs raw
+22.5 mm; (3) static-C vs contact-C agreement + static-calibrated fold.
sigma_within thresholds are calibration-invariant (C shifts each donning's
mean, not its spread) and stay as frozen.

Run: python3 -m experiments.loso_fistbump_calibrated
Outputs: console + notes/fistbump_loso/results_calibrated.json.
"""

from __future__ import annotations

import json
import os

import numpy as np
from scipy.spatial.transform import Rotation as R

from eval.loo import run_cross_session
from eval.score import score_prediction_fullrot
from frames.handrel import baton_to_handrel
from experiments.fistbump_qc import quat_mean, quat_angle_deg
from experiments.variant_ab_fistbump import make_kmp_fn
from experiments.dataset_fistbump import load_fistbump, rotvec_canonical
from experiments.loso_fistbump import shape_points

OUT_DIR = "/home/eric/Devel/kmp/notes/fistbump_loso"
RAW_JSON = f"{OUT_DIR}/results.json"
STATIC_JSON = ("/home/eric/Devel/kmp/notes/fistbump_qc/FB_2026_07_08/"
               "static_check.json")
THRESH_JSON = ("/home/eric/Devel/kmp/notes/fistbump_qc/"
               "frozen_thresholds_loso.json")


# ---------------------------------------------------------------- calibration
def contact_rel_pose(demo12: np.ndarray) -> np.ndarray:
    """(6,) [pos | rotvec] of ctrl in the obs plate frame at the last
    (contact-adjacent) frame of the training-cut demo."""
    return baton_to_handrel(demo12[0:6], demo12[6:12])[:, -1]


def fit_C(demos: list[np.ndarray]):
    """Mean contact rel pose over a donning unit's demos → (p_C, R_C)."""
    rels = np.array([contact_rel_pose(d) for d in demos])       # (n, 6)
    q = R.from_rotvec(rels[:, 3:6]).as_quat()
    R_C = R.from_quat(quat_mean(q))
    return rels[:, 0:3].mean(axis=0), R_C


def calibrate_demo(demo12: np.ndarray, p_C: np.ndarray, R_C: R) -> np.ndarray:
    """Replace the observed-hand channel with the calibrated frame
    ``H~(t) = H(t) o C``; the ctrl channel (dims 0:6, the scored output) is
    untouched, and ``assemble_variant_b`` on the calibrated demo rebuilds the
    identical absolute ctrl pose (H~ o rel~ = H o C o C^-1 o rel = ctrl)."""
    demo12 = np.asarray(demo12, dtype=float)
    p_h, R_h = demo12[6:9], R.from_rotvec(demo12[9:12].T)
    p_new = (p_h.T + R_h.apply(p_C)).T                          # (3, T)
    R_new = R_h * R_C
    out = demo12.copy()
    out[6:9] = p_new
    out[9:12] = rotvec_canonical(R_new).T
    return out


def calibrate_set(demos, meta):
    """Per-subsession C fitted on each donning's own demos; returns
    (calibrated demos, {subsession: (p_C, R_C)})."""
    by_ss: dict[str, list] = {}
    for d, m in zip(demos, meta):
        by_ss.setdefault(m["subsession"], []).append(d)
    Cs = {ss: fit_C(ds) for ss, ds in by_ss.items()}
    cal = [calibrate_demo(d, *Cs[m["subsession"]])
           for d, m in zip(demos, meta)]
    return cal, Cs


def _report(tag, agg, raw=None, thresh=None):
    line = (f"  {tag:22s} pos_rmse {agg['pos_rmse_mm']:6.1f} mm  "
            f"pos@contact {agg['pos_endpoint_err_mm_mean']:6.1f} mm  "
            f"orient@contact {agg['orient_deg_grasp_mean']:5.1f}°"
            f" (±{agg['orient_deg_grasp_std']:.1f})")
    if raw:
        line += (f"   [raw: {raw['pos_rmse_mm']:.1f} mm / "
                 f"{raw['orient_deg_grasp_mean']:.1f}°]")
    if thresh is not None:
        line += (f"  [2σ={thresh:.1f}° "
                 f"{'within' if agg['orient_deg_grasp_mean'] <= thresh else 'ABOVE'}]")
    print(line)


def main() -> int:
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(RAW_JSON) as f:
        raw = json.load(f)
    with open(THRESH_JSON) as f:
        frozen = json.load(f)

    demos, meta = load_fistbump()
    cal_demos, Cs = calibrate_set(demos, meta)
    by_subj_cal: dict[str, list] = {}
    for d, m in zip(cal_demos, meta):
        by_subj_cal.setdefault(m["subject"], []).append(d)
    subjects = sorted(by_subj_cal)

    print("=== per-donning contact calibrations C_d (contact-derived) ===")
    for ss, (p_C, R_C) in sorted(Cs.items()):
        print(f"  {ss:9s} |p_C| {np.linalg.norm(p_C)*1e3:5.1f} mm  "
              f"rot {np.degrees(R_C.magnitude()):6.1f}°")
    # pairwise donning differences (the artifact being removed)
    keys = sorted(Cs)
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            dp = np.linalg.norm(Cs[a][0] - Cs[b][0]) * 1e3
            dr = np.degrees((Cs[a][1] * Cs[b][1].inv()).magnitude())
            print(f"    {a} vs {b}: Δpos {dp:5.1f} mm  Δrot {dr:5.1f}°")

    results = {"C_donning": {ss: dict(p_mm=[round(float(x) * 1e3, 1)
                                            for x in p],
                                      rot_deg=round(float(np.degrees(
                                          r.magnitude())), 2))
                             for ss, (p, r) in Cs.items()}}

    # ---- 1. calibrated LOSO ----------------------------------------------------
    print("\n#### 1. calibrated LOSO (contact-derived C, attribution read)")
    fnA, fnB = make_kmp_fn("A"), make_kmp_fn("B")
    for test_subj in subjects:
        train_subj = [s for s in subjects if s != test_subj][0]
        thresh = frozen["folds"][f"test={test_subj}"]["threshold_2sigma_deg"]
        print(f"\n  -- fold test={test_subj} (train={train_subj}) --")
        fold = {}
        for name, fn in (("KMP Variant A", fnA), ("KMP Variant B", fnB)):
            agg = run_cross_session(by_subj_cal[train_subj],
                                    by_subj_cal[test_subj], fn,
                                    score_fn=score_prediction_fullrot,
                                    verbose=False)
            _report(name, agg,
                    raw=raw[f"loso_test={test_subj}"][name], thresh=thresh)
            fold[name] = {k: agg[k] for k in
                          ("pos_rmse_mm", "pos_endpoint_err_mm_mean",
                           "orient_deg_grasp_mean", "orient_deg_grasp_std")}
        dBA = (fold["KMP Variant B"]["orient_deg_grasp_mean"]
               - fold["KMP Variant A"]["orient_deg_grasp_mean"])
        print(f"  B−A orient@contact: {dBA:+.2f}°")
        results[f"loso_cal_test={test_subj}"] = fold

    # ---- 2. calibrated shape test ----------------------------------------------
    print("\n#### 2. calibrated shape test (within vs cross, raw gap was "
          f"{raw['shape']['median_gap_mm']:+.1f} mm)")
    d_w, e_w = [], []
    for s in subjects:
        ds = by_subj_cal[s]
        for i in range(len(ds)):
            di, ei, _ = shape_points([d for j, d in enumerate(ds) if j != i],
                                     [ds[i]])
            d_w.append(di); e_w.append(ei)
    d_w, e_w = np.concatenate(d_w), np.concatenate(e_w)
    d_c, e_c = [], []
    for test_subj in subjects:
        train_subj = [s for s in subjects if s != test_subj][0]
        di, ei, _ = shape_points(by_subj_cal[train_subj],
                                 by_subj_cal[test_subj])
        d_c.append(di); e_c.append(ei)
    d_c, e_c = np.concatenate(d_c), np.concatenate(e_c)
    edges = np.quantile(np.concatenate([d_w, d_c]), np.linspace(0, 1, 8))
    gaps = []
    print(f"  {'dist bin (mm)':>18s}   within err   cross err   gap")
    for lo, hi in zip(edges[:-1], edges[1:]):
        mw = (d_w >= lo) & (d_w <= hi)
        mc = (d_c >= lo) & (d_c <= hi)
        if mw.sum() >= 20 and mc.sum() >= 20:
            gap = e_c[mc].mean() - e_w[mw].mean()
            gaps.append(gap)
            print(f"  [{lo:7.1f},{hi:7.1f}]   {e_w[mw].mean():7.1f}      "
                  f"{e_c[mc].mean():7.1f}   {gap:+7.1f}")
    print(f"  calibrated median gap {np.median(gaps):+.1f} mm "
          f"(raw {raw['shape']['median_gap_mm']:+.1f} mm)")
    results["shape_cal"] = dict(median_gap_mm=float(np.median(gaps)))

    # ---- 3. static-check C vs contact-derived C (FB3-pre) -----------------------
    print("\n#### 3. static-check calibration vs contact-derived (FB3-pre)")
    with open(STATIC_JSON) as f:
        sc = json.load(f)
    p_Cs = np.array(sc["hold_rel_pos_m"])
    R_Cs = R.from_quat(sc["hold_rel_pose_quat_xyzw"])
    p_Cc, R_Cc = Cs["FB3-pre"]
    print(f"  static C vs contact C: Δpos "
          f"{np.linalg.norm(p_Cs - p_Cc)*1e3:.1f} mm  Δrot "
          f"{np.degrees((R_Cs * R_Cc.inv()).magnitude()):.2f}°")

    # rerun fold test=fb0708 with the static C on FB3-pre takes
    cal_static = [calibrate_demo(d, p_Cs, R_Cs)
                  if m["subsession"] == "FB3-pre"
                  else calibrate_demo(d, *Cs[m["subsession"]])
                  for d, m in zip(demos, meta)]
    test_static = [d for d, m in zip(cal_static, meta)
                   if m["subject"] == "fb0708"]
    train_pilot = [d for d, m in zip(cal_static, meta)
                   if m["subject"] == "pilot"]
    for name, fn in (("KMP Variant A", fnA), ("KMP Variant B", fnB)):
        agg = run_cross_session(train_pilot, test_static, fn,
                                score_fn=score_prediction_fullrot,
                                verbose=False)
        _report(f"{name} (static-C)", agg,
                raw=results["loso_cal_test=fb0708"][name])
        results.setdefault("static_C_fold", {})[name] = \
            {k: agg[k] for k in ("pos_rmse_mm", "pos_endpoint_err_mm_mean",
                                 "orient_deg_grasp_mean")}

    with open(f"{OUT_DIR}/results_calibrated.json", "w") as f:
        json.dump(results, f, indent=1, default=float)
    print(f"\n  outputs -> {OUT_DIR}/results_calibrated.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
