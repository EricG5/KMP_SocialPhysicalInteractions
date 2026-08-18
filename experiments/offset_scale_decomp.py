"""Test 1 (offset vs scale) + Test 2 (head-height correlation) of the
cross-user scaling study — notes/CROSS_USER_SCALING_PLAN.md.

The binding failure of the 5-subject LOSO (kmp_development.md §20 #1) is the two
stature outliers (fb0710 tall, fb0710b short) whose pos@contact reaches
84–154 mm. The hypothesis: the head-anchored ``interaction_origin`` cancels the
user's STANCE but not WHERE THE FIST SITS relative to the body, which varies with
arm length / build. This script diagnoses the GEOMETRIC TYPE of that footprint —
offset, scale, or both — and whether the one body scalar we have (head height)
captures it. It is the cheap decision procedure that picks the verdict branch
BEFORE the representation ablation (Test 3).

Object of the decomposition = the OBSERVED fist position trajectory in the origin
frame (``demo[6:9]``, onset→contact). The controlled side is the same person in
every session, so all cross-user body-geometry variance lives in the observed
channel — the KMP INPUT, i.e. exactly the channel that decides on-support.

Nothing here fits a KMP or touches the data pipeline; it operates on the loaded
``(12,T)`` origin-frame demos and the ``head_height_m`` meta covariate.

Pre-registered decision rules (frozen before running — CROSS_USER_SCALING_PLAN §2/§3):
  Test 1: OFFSET-dominated  if scale cuts the aligned residual by < 25 %
                            (R_t <= 1.25 * R_ts_iso) AND all per-axis extent
                            ratios within +/-15 % of 1.0  -> relational fix (arm B).
          SCALE-dominated   if scale cuts residual by >= 25 % AND >= 1 axis
                            extent ratio deviates > 15 %          -> head-height
                            normalization (arm C), pending Test 2.
          BOTH              -> carry both arms into Test 3.
  Test 2: head-height VIABLE if corr(offset/scale residual, height | distance) is
                            strong and same-signed on BOTH outliers -> Verdict 2.
                            An orthogonal residual remains -> Verdict 3 (arm-length
                            marker justified).  n=5 subjects -> DIRECTIONAL ONLY.

Run: python3 -m experiments.offset_scale_decomp
Outputs: console + notes/fistbump_loso/offset_scale.json + offset_scale.png
"""

from __future__ import annotations

import json
import os

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from experiments.dataset_fistbump import load_fistbump

OUT_DIR = "/home/eric/Devel/kmp/notes/fistbump_loso"
OUT_JSON = f"{OUT_DIR}/offset_scale.json"
OUT_PNG = f"{OUT_DIR}/offset_scale.png"
P = 50                      # phase samples per resampled trajectory
OUTLIERS = ("fb0710", "fb0710b")
AXES = ("x", "y", "z")
# frozen thresholds (CROSS_USER_SCALING_PLAN §2)
SCALE_HELP_FRAC = 0.25      # scale "helps" if it cuts residual by >= this
EXTENT_DEV = 0.15           # extent ratio "deviates" if |ratio-1| > this
C_BLUE, C_AQUA, C_RED, C_GRID = "#2a78d6", "#1baf7a", "#e34948", "#e8e8e4"


# --------------------------------------------------------------- trajectory ops
def obs_fist_traj(demo12: np.ndarray) -> np.ndarray:
    """Observed-fist position channel of a ``(12,T)`` demo -> ``(3,T)`` (metres,
    origin frame). Layout: [ctrl pos|ctrl rv|OBS POS(6:9)|obs rv]."""
    return np.asarray(demo12, dtype=float)[6:9]


def resample(traj3: np.ndarray, t: np.ndarray, p: int = P) -> np.ndarray:
    """``(3,T)`` trajectory sampled at times ``t`` -> ``(p,3)`` on normalised
    phase [0,1] (onset=0, contact=1). Uses actual segment time so tempo does not
    distort phase alignment."""
    t = np.asarray(t, dtype=float)
    if t[-1] - t[0] <= 0:
        t = np.arange(len(t), dtype=float)
    ph = (t - t[0]) / (t[-1] - t[0])
    grid = np.linspace(0.0, 1.0, p)
    return np.stack([np.interp(grid, ph, traj3[a]) for a in range(3)], axis=1)


def subject_means(demos, meta):
    """{subject: (p,3) mean observed-fist phase trajectory} + per-subject head
    height (mean over demos) + the stacked resampled queries per subject."""
    per: dict[str, list] = {}
    heights: dict[str, list] = {}
    for d, m in zip(demos, meta):
        per.setdefault(m["subject"], []).append(
            resample(obs_fist_traj(d), m["t_seg"]))
        heights.setdefault(m["subject"], []).append(m["head_height_m"])
    means = {s: np.mean(np.stack(v), axis=0) for s, v in per.items()}
    stacks = {s: np.stack(v) for s, v in per.items()}      # (n_demo, p, 3)
    h = {s: float(np.mean(v)) for s, v in heights.items()}
    return means, stacks, h


# --------------------------------------------------------------- alignment
def align(mu_test: np.ndarray, mu_train: np.ndarray) -> dict:
    """Align ``mu_test`` (p,3) to ``mu_train`` (p,3). Returns residuals (mm) for
    translation-only / +isotropic-scale / +per-axis-scale, the fitted scales, and
    per-axis extent ratios extent(test)/extent(train)."""
    ct, cr = mu_test.mean(0), mu_train.mean(0)
    X, Y = mu_test - ct, mu_train - cr                     # centred (translation absorbed)

    def rms_mm(a):
        return float(np.sqrt(np.mean(a ** 2)) * 1e3)

    r_t = rms_mm(X - Y)                                    # translation only
    s_iso = float(np.sum(X * Y) / np.sum(X * X))           # isotropic LS scale
    r_iso = rms_mm(s_iso * X - Y)
    s_ax = (np.sum(X * Y, axis=0) / np.sum(X * X, axis=0))  # per-axis LS scale (3,)
    r_ax = rms_mm(s_ax * X - Y)

    ext_t = mu_test.max(0) - mu_test.min(0)
    ext_r = mu_train.max(0) - mu_train.min(0)
    ratio = ext_t / ext_r
    return dict(
        offset_vec_mm=[round(float(x) * 1e3, 1) for x in (cr - ct)],
        offset_mm=round(float(np.linalg.norm(cr - ct) * 1e3), 1),
        R_t_mm=round(r_t, 1), R_ts_iso_mm=round(r_iso, 1), R_ts_aniso_mm=round(r_ax, 1),
        scale_iso=round(s_iso, 3),
        scale_axis={a: round(float(v), 3) for a, v in zip(AXES, s_ax)},
        extent_ratio={a: round(float(v), 3) for a, v in zip(AXES, ratio)},
        scale_cut_frac=round(float((r_t - r_iso) / r_t) if r_t > 0 else 0.0, 3),
    )


def classify(al: dict) -> str:
    scale_helps = al["scale_cut_frac"] >= SCALE_HELP_FRAC
    extent_dev = any(abs(v - 1.0) > EXTENT_DEV for v in al["extent_ratio"].values())
    if scale_helps and extent_dev:
        return "SCALE"
    if not scale_helps and not extent_dev:
        return "OFFSET"
    return "BOTH"


# --------------------------------------------------------------- Test 2 support
def dist_to_support(test_stack: np.ndarray, train_stacks: list) -> float:
    """Mean over the held-out subject's query points of the min euclidean
    distance to any training-subject query point (mm) — a KMP-free proxy for the
    shape-test distance-to-support (same input space, observed-fist position)."""
    train = np.concatenate([s.reshape(-1, 3) for s in train_stacks], axis=0)  # (N,3)
    q = test_stack.reshape(-1, 3)                                             # (M,3)
    d = np.sqrt(((q[:, None, :] - train[None, :, :]) ** 2).sum(-1)).min(1)
    return float(d.mean() * 1e3)


def partial_corr(x, y, z):
    """corr(x, y | z) via residualising both on z (n is tiny -> directional)."""
    x, y, z = map(np.asarray, (x, y, z))
    def resid(v):
        A = np.vstack([z, np.ones_like(z)]).T
        beta, *_ = np.linalg.lstsq(A, v, rcond=None)
        return v - A @ beta
    rx, ry = resid(x), resid(y)
    if rx.std() < 1e-12 or ry.std() < 1e-12:
        return float("nan")
    return float(np.corrcoef(rx, ry)[0, 1])


# --------------------------------------------------------------- main
def main() -> int:
    os.makedirs(OUT_DIR, exist_ok=True)
    demos, meta = load_fistbump()
    means, stacks, heights = subject_means(demos, meta)
    subjects = sorted(means)
    print(f"subjects: {[f'{s}(n={len(stacks[s])},h={heights[s]:.3f}m)' for s in subjects]}\n")

    res = {"P": P, "outliers": list(OUTLIERS),
           "thresholds": dict(scale_help_frac=SCALE_HELP_FRAC, extent_dev=EXTENT_DEV),
           "test1_loso": {}, "test2": {}}

    # ---- Test 1: LOSO offset/scale decomposition -----------------------------
    print("#### Test 1 — offset vs scale decomposition (LOSO, observed-fist "
          "onset->contact in origin)")
    print(f"  {'held-out':9s} {'offset':>7s} {'R_t':>6s} {'R_iso':>6s} "
          f"{'R_aniso':>7s} {'cut%':>5s}  {'extent ratio x/y/z':>20s}  "
          f"{'s_iso':>5s}  class")
    votes = {}
    for s in subjects:
        mu_test = means[s]
        mu_train = np.mean(np.stack([means[o] for o in subjects if o != s]), axis=0)
        al = align(mu_test, mu_train)
        cls = classify(al)
        votes[s] = cls
        res["test1_loso"][s] = dict(al, classification=cls,
                                    start_mm=[round(float(x) * 1e3, 1) for x in mu_test[0]],
                                    contact_mm=[round(float(x) * 1e3, 1) for x in mu_test[-1]])
        er = al["extent_ratio"]
        mark = "  <-- OUTLIER" if s in OUTLIERS else ""
        print(f"  {s:9s} {al['offset_mm']:6.1f}m {al['R_t_mm']:6.1f} "
              f"{al['R_ts_iso_mm']:6.1f} {al['R_ts_aniso_mm']:7.1f} "
              f"{al['scale_cut_frac']*100:4.0f}%  "
              f"{er['x']:.2f}/{er['y']:.2f}/{er['z']:.2f}"
              f"{'':7s}{al['scale_iso']:5.2f}  {cls}{mark}")

    outlier_cls = {s: votes[s] for s in OUTLIERS}
    print(f"\n  outlier classification: {outlier_cls}")

    # ---- Test 2: head-height correlation -------------------------------------
    print("\n#### Test 2 — head-height correlation (offset/scale residual vs "
          "stature, partial on distance-to-support)")
    # global reference (all subjects) so each subject gets ONE offset/scale
    mu_global = np.mean(np.stack([means[s] for s in subjects]), axis=0)
    rows = {}
    for s in subjects:
        al = align(means[s], mu_global)
        dsup = dist_to_support(stacks[s], [stacks[o] for o in subjects if o != s])
        rows[s] = dict(height_m=round(heights[s], 3), offset_mm=al["offset_mm"],
                       scale_iso=al["scale_iso"],
                       reach_extent_ratio_max=round(
                           float(max(abs(v - 1.0) for v in al["extent_ratio"].values())), 3),
                       dist_to_support_mm=round(dsup, 1))
    print(f"  {'subject':9s} {'height':>7s} {'offset':>7s} {'s_iso':>6s} "
          f"{'|ext-1|max':>10s} {'dsup':>7s}")
    for s in subjects:
        r = rows[s]
        mark = "  <-- OUTLIER" if s in OUTLIERS else ""
        print(f"  {s:9s} {r['height_m']:6.3f}m {r['offset_mm']:6.1f}m "
              f"{r['scale_iso']:6.2f} {r['reach_extent_ratio_max']:10.2f} "
              f"{r['dist_to_support_mm']:6.1f}m{mark}")

    h = np.array([rows[s]["height_m"] for s in subjects])
    off = np.array([rows[s]["offset_mm"] for s in subjects])
    sc = np.array([rows[s]["scale_iso"] for s in subjects])
    ds = np.array([rows[s]["dist_to_support_mm"] for s in subjects])
    corr = dict(
        raw_height_offset=round(float(np.corrcoef(h, off)[0, 1]), 3),
        raw_height_scale=round(float(np.corrcoef(h, sc)[0, 1]), 3),
        raw_height_dsup=round(float(np.corrcoef(h, ds)[0, 1]), 3),
        partial_height_offset_given_dsup=round(partial_corr(h, off, ds), 3),
        partial_height_scale_given_dsup=round(partial_corr(h, sc, ds), 3),
    )
    print(f"\n  corr(height, offset)      = {corr['raw_height_offset']:+.2f}   "
          f"corr(height, scale) = {corr['raw_height_scale']:+.2f}")
    print(f"  partial(height, offset | dsup) = "
          f"{corr['partial_height_offset_given_dsup']:+.2f}   "
          f"partial(height, scale | dsup) = "
          f"{corr['partial_height_scale_given_dsup']:+.2f}")
    print("  [n=5 subjects -> DIRECTIONAL ONLY; not a significance test]")
    res["test2"] = dict(per_subject=rows, correlations=corr)

    # ---- per-outlier mechanistic read (ADDED reporting; the frozen classify()
    #      above is untouched — this only interprets its pre-registered outputs:
    #      offset_mm, R_t, per-axis R_aniso and extent ratios) -----------------
    print("\n#### mechanistic read (offset-dominance + anisotropic reach + "
          "stature-orthogonality)")
    hvals = np.array([heights[s] for s in subjects])
    hmean, hstd = float(hvals.mean()), float(hvals.std())
    mech = {}
    for s in subjects:
        a = res["test1_loso"][s]
        off_dom = a["offset_mm"] / (a["offset_mm"] + a["R_t_mm"])   # ->1 offset
        aniso_gain = ((a["R_t_mm"] - a["R_ts_aniso_mm"]) / a["R_t_mm"]
                      if a["R_t_mm"] > 0 else 0.0)                  # per-axis scale benefit
        ext_dev = max(abs(v - 1.0) for v in a["extent_ratio"].values())
        h_z = (heights[s] - hmean) / hstd if hstd > 0 else 0.0
        mech[s] = dict(offset_dominance=round(float(off_dom), 2),
                       aniso_scale_gain=round(float(aniso_gain), 2),
                       reach_extent_dev=round(float(ext_dev), 2),
                       height_z=round(float(h_z), 2))
        tag = ("OFFSET" if off_dom >= 0.75 else
               "SHAPE/SCALE" if off_dom <= 0.6 else "MIX")
        mark = "  <-- OUTLIER" if s in OUTLIERS else ""
        print(f"  {s:9s} offset-dom {off_dom:.2f} ({tag:11s})  "
              f"aniso-scale gain {aniso_gain:+.0%}  reach-dev {ext_dev:.2f}  "
              f"height-z {h_z:+.2f}{mark}")
    res["mechanistic"] = mech
    print("  KEY: 'reach-dev' large with 'height-z' near 0 = reach/arm-length "
          "anomaly ORTHOGONAL to stature (head-height cannot reach it).")

    # ---- verdict signpost -----------------------------------------------------
    if all(v == "OFFSET" for v in outlier_cls.values()):
        branch = ("OFFSET-dominated on both outliers -> relational/inter-fist "
                  "encoding (arm B) is the indicated fix; strong result reachable "
                  "on current data.")
    elif all(v == "SCALE" for v in outlier_cls.values()):
        branch = ("SCALE-dominated on both outliers -> head-height normalization "
                  "(arm C) indicated; Test 2 decides whether the one scalar we have "
                  "reaches it (Verdict 2) or an orthogonal residual remains "
                  "(Verdict 3, arm-length marker justified).")
    else:
        branch = ("MIXED across outliers -> carry BOTH arms (relational + "
                  "head-height) into the Test 3 ablation.")
    print(f"\n  ==> BRANCH: {branch}")
    res["branch"] = branch

    with open(OUT_JSON, "w") as f:
        json.dump(res, f, indent=1)

    # ---- plot: extent ratios + residual bars + height scatter ----------------
    fig, ax = plt.subplots(1, 3, figsize=(13, 4.2))
    xs = np.arange(len(subjects))
    for i, a in enumerate(AXES):
        ax[0].plot(xs, [res["test1_loso"][s]["extent_ratio"][a] for s in subjects],
                   "o-", label=a)
    ax[0].axhline(1.0, color="k", lw=0.8)
    ax[0].axhspan(1 - EXTENT_DEV, 1 + EXTENT_DEV, color=C_GRID, alpha=0.7,
                  label=f"+/-{int(EXTENT_DEV*100)}%")
    ax[0].set_xticks(xs); ax[0].set_xticklabels(subjects, rotation=30, fontsize=8)
    ax[0].set_ylabel("extent ratio  test/train"); ax[0].set_title("per-axis reach extent")
    ax[0].legend(frameon=False, fontsize=8); ax[0].grid(color=C_GRID, lw=0.7)
    ax[0].set_axisbelow(True)

    w = 0.4
    ax[1].bar(xs - w / 2, [res["test1_loso"][s]["R_t_mm"] for s in subjects], w,
              color=C_BLUE, label="translation only")
    ax[1].bar(xs + w / 2, [res["test1_loso"][s]["R_ts_iso_mm"] for s in subjects], w,
              color=C_AQUA, label="+ isotropic scale")
    ax[1].set_xticks(xs); ax[1].set_xticklabels(subjects, rotation=30, fontsize=8)
    ax[1].set_ylabel("aligned residual (mm)"); ax[1].set_title("offset vs scale residual")
    ax[1].legend(frameon=False, fontsize=8); ax[1].grid(color=C_GRID, lw=0.7)
    ax[1].set_axisbelow(True)

    ax[2].scatter(h, off, s=40, color=C_BLUE)
    for s in subjects:
        ax[2].annotate(s, (rows[s]["height_m"], rows[s]["offset_mm"]),
                       fontsize=7, xytext=(3, 3), textcoords="offset points",
                       color=(C_RED if s in OUTLIERS else "k"))
    ax[2].set_xlabel("head height (m)"); ax[2].set_ylabel("offset vs global mean (mm)")
    ax[2].set_title(f"stature vs offset (n=5)\nr={corr['raw_height_offset']:+.2f}")
    ax[2].grid(color=C_GRID, lw=0.7); ax[2].set_axisbelow(True)

    fig.suptitle("fist-bump cross-user offset/scale decomposition (Tests 1-2)",
                 fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT_PNG, dpi=110)
    plt.close(fig)
    print(f"\n  outputs -> {OUT_JSON}, {OUT_PNG}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
