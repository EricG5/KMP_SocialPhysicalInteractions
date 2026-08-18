"""Tier 1.3 — separate the bearing AXIS from the block-C EFFECT.

Plan: ``notes/TIER1_D1_PLAN.md`` §1.3.  Sibling; **no fitting happens here** —
the held-out errors are read from the committed Tier-0 outputs
(``D1_1_block_holdout.json`` for the off-support read, ``D1_1_kmp.json`` for the
in-support LOO read), so this cannot silently produce a different model than the
one the record describes.

Why this is not optional
-------------------------
Tier 0.4 priced holding out block C at **+17.4 mm approach / +29.4 mm at contact
/ covariance x8123** over a volume-matched control, and that number is what the
D2 backbone — a ±45° bearing grid against D1's ±12° tube — is being sized on.

But it is a **block** effect.  Block C varies **start location**, which moves
approach bearing, path length and possibly standoff **together**, at n = 9,
contiguous, and confounded with time-in-session.  "Bearing is the expensive axis"
and "starting somewhere else is expensive" are different claims, and only the
first justifies a bearing grid.

FROZEN DEFINITIONS (written before any number is read)
-------------------------------------------------------
* **Approach window** = ``d1_metrics.approach_onset`` to the end of the
  (contact-exclusive) segment — the same window every other D1 number uses.
* **Travel direction** ``d`` = ``p_obs[end] - p_obs[onset]`` in the base frame.
  Straight-line, not instantaneous: an instantaneous direction is dominated by
  the fist's own jitter and by the sender stall.
* **Basis:** ``up`` = ``meta['up_base']`` (gravity-up in base, ≈ base +X here,
  **not** +Z); ``e1`` = the corpus-mean horizontal travel direction; ``e2`` =
  ``up x e1``.  **Azimuth** = ``atan2(d·e2, d·e1)`` (0 = the corpus-mean
  approach); **elevation** = ``asin(d·up / |d|)``.
* **Path length** = arc length of ``p_obs`` over the window; **straightness** =
  straight-line distance / path length.  Both are reported because they are the
  quantities bearing is confounded WITH inside block C.
* Two regressions, deliberately, because they answer different questions:
  **(a)** within block C, off-support error (trained without C) vs bearing —
  probes the tail, n = 9; **(b)** pooled over all 60 takes, in-support LOO error
  vs |bearing deviation| — far more power, far less range, probes the
  near-support slope.

PRE-REGISTERED OUTCOMES — this item is UNDERPOWERED BY CONSTRUCTION and the
deliverable is a direction with an error bar, not a coefficient:

* *Monotone in bearing, consistent sign in (a) and (b)* -> the ±45° grid is
  measured-justified and D2 can be sized on the slope.
* *Step-shaped, or (a) and (b) disagree in sign* -> the +29.4 mm is a
  **start-location** effect; bearing is not established as the expensive axis,
  and D2 must vary **start location** as well as called bearing.
* *No resolvable structure* -> report exactly that.  **"We checked and it is
  underpowered" is a different statement from "we assumed"**, and being able to
  make it is why this item exists.

Run: python3 -m experiments.d1_bearing
Outputs: console + notes/d1/D1_1_bearing.json (+ .png)
"""

from __future__ import annotations

import json

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from eval import d1_folds as F
from eval import d1_metrics as M
from experiments.dataset_d1 import load_d1

OUT = "notes/d1/D1_1_bearing.json"
PNG = "notes/d1/D1_1_bearing.png"
KMP_JSON = "notes/d1/D1_1_kmp.json"
HOLDOUT_JSON = "notes/d1/D1_1_block_holdout.json"
COND = "[sep,vel] stall-repaired"
METRICS = ("rmse_approach_mm", "endpoint_mm", "frac_err_approach")
C_BLUE, C_AQUA, C_RED, C_GREY = "#2a78d6", "#1baf7a", "#e34948", "#9aa0a6"


def approach_geometry(segs, meta):
    """Per-take travel direction, azimuth, elevation, path length, straightness."""
    up = np.asarray(meta[0]["up_base"], float)
    up = up / np.linalg.norm(up)

    d, arc, chord, onset = [], [], [], []
    for s, m in zip(segs, meta):
        j = M.approach_onset((s["p_ctrl"] - m["commit_pos"]).T)
        p = s["p_obs"][j:]
        v = p[-1] - p[0]
        d.append(v)
        arc.append(float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum()))
        chord.append(float(np.linalg.norm(v)))
        onset.append(j)
    d = np.array(d)

    # basis from the corpus-mean HORIZONTAL travel direction
    dh = d - np.outer(d @ up, up)
    e1 = dh.mean(axis=0)
    e1 = e1 / np.linalg.norm(e1)
    e2 = np.cross(up, e1)
    e2 = e2 / np.linalg.norm(e2)

    az = np.degrees(np.arctan2(dh @ e2, dh @ e1))
    el = np.degrees(np.arcsin(np.clip((d @ up) / np.maximum(
        np.linalg.norm(d, axis=1), 1e-9), -1, 1)))
    return dict(azimuth_deg=az, elevation_deg=el,
                path_len_mm=np.array(arc) * 1e3,
                chord_mm=np.array(chord) * 1e3,
                straightness=np.array(chord) / np.maximum(np.array(arc), 1e-9),
                onset_idx=np.array(onset), e1=e1, e2=e2, up=up)


def _fit(x, y):
    """OLS slope + Pearson r, with the n that produced them."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = x[ok], y[ok]
    if len(x) < 3 or x.std() < 1e-9:
        return dict(n=int(len(x)), slope=float("nan"), r=float("nan"))
    sl = float(np.polyfit(x, y, 1)[0])
    r = float(np.corrcoef(x, y)[0, 1])
    return dict(n=int(len(x)), slope=sl, r=r, r2=r ** 2)


def main() -> int:
    segs, meta = load_d1(verbose=True, apply_exclusions=True)
    blocks = [m["block"] for m in meta]
    geo = approach_geometry(segs, meta)
    az, el = geo["azimuth_deg"], geo["elevation_deg"]

    kmp = json.load(open(KMP_JSON))["conditions"][COND]["per_take"]
    in_err = {k: np.array([r[f"kmp::{k}"] for r in kmp]) for k in METRICS}

    hold = json.load(open(HOLDOUT_JSON))["probes"]["C"]["per_take"]
    _, te_C = F.holdout(blocks, "C")
    off_err = {k: np.array([r[k] for r in hold]) for k in METRICS}

    out = {"frozen_definitions": {
        "approach_window": "d1_metrics.approach_onset -> end of the "
                           "contact-exclusive segment",
        "travel_direction": "p_obs[end] - p_obs[onset], straight-line (an "
                            "instantaneous direction is dominated by fist "
                            "jitter and the sender stall)",
        "basis": "up = meta['up_base'] (base +X here, NOT +Z); e1 = corpus-mean "
                 "horizontal travel direction; e2 = up x e1",
        "azimuth": "atan2(d.e2, d.e1), 0 = corpus-mean approach",
        "elevation": "asin(d.up / |d|)",
        "errors": f"off-support from {HOLDOUT_JSON} (trained WITHOUT block C); "
                  f"in-support LOO from {KMP_JSON} condition '{COND}'. "
                  "No fitting happens in this script."},
        "scope": ("n=1 subject. Block C is n=9, contiguous, and confounded with "
                  "time-in-session. UNDERPOWERED BY CONSTRUCTION: the "
                  "deliverable is a direction, not a coefficient."),
        "pre_registered_outcomes": {
            "monotone_consistent": "±45 deg grid is measured-justified; size D2 "
                                   "on the slope",
            "step_or_sign_disagreement": "the +29.4 mm is a START-LOCATION "
                                         "effect; D2 must vary start location "
                                         "as well as called bearing",
            "no_structure": "report exactly that"}}

    # ---------------------------------------------------------------- corpus #
    print("\nCORPUS BEARING GEOMETRY (the 'thin tube', quantified)")
    print(f"  {'block':6s} {'n':>3s} {'azim med':>9s} {'azim sd':>8s} "
          f"{'elev med':>9s} {'elev sd':>8s} {'path mm':>8s} {'straight':>9s}")
    per_block = {}
    for b in sorted(set(blocks)):
        k = np.array([x == b for x in blocks])
        per_block[b] = dict(
            n=int(k.sum()), azim_med=float(np.median(az[k])),
            azim_sd=float(az[k].std()), elev_med=float(np.median(el[k])),
            elev_sd=float(el[k].std()),
            path_mm=float(np.median(geo["path_len_mm"][k])),
            straightness=float(np.median(geo["straightness"][k])))
        v = per_block[b]
        print(f"  {b:6s} {v['n']:3d} {v['azim_med']:9.1f} {v['azim_sd']:8.1f} "
              f"{v['elev_med']:9.1f} {v['elev_sd']:8.1f} {v['path_mm']:8.0f} "
              f"{v['straightness']:9.3f}")
    out["per_block_geometry"] = per_block
    out["corpus_azimuth_sd_deg"] = float(az.std())
    out["corpus_elevation_sd_deg"] = float(el.std())

    # ------------------------------------------------- (a) within block C --- #
    azC, elC = az[te_C], el[te_C]
    print(f"\n(a) WITHIN BLOCK C, off-support error vs bearing (n={len(te_C)})")
    print(f"    azimuth range {azC.min():.1f} to {azC.max():.1f} deg "
          f"(sd {azC.std():.1f}); elevation sd {elC.std():.1f} deg")
    a_fits = {}
    for k in METRICS:
        a_fits[k] = {"vs_azimuth": _fit(azC, off_err[k]),
                     "vs_abs_azimuth": _fit(np.abs(azC), off_err[k]),
                     "vs_elevation": _fit(elC, off_err[k]),
                     "vs_path_len": _fit(geo["path_len_mm"][te_C], off_err[k])}
        f_ = a_fits[k]["vs_abs_azimuth"]
        print(f"    {k:20s} vs |azimuth|: slope {f_['slope']:+8.3f} /deg  "
              f"r {f_['r']:+.3f}  (n={f_['n']})")
    out["a_within_block_C"] = a_fits

    # bimodality: is block C two start locations or a continuum?
    srt = np.sort(azC)
    gaps = np.diff(srt)
    out["a_azimuth_sorted_deg"] = srt.tolist()
    out["a_largest_gap_deg"] = float(gaps.max()) if gaps.size else float("nan")
    out["a_gap_ratio"] = (float(gaps.max() / max(np.median(gaps), 1e-9))
                          if gaps.size else float("nan"))
    print(f"    sorted azimuths: {[round(float(x), 1) for x in srt]}")
    print(f"    largest gap {out['a_largest_gap_deg']:.1f} deg = "
          f"{out['a_gap_ratio']:.1f}x the median gap  "
          f"-> {'STEP-shaped (clustered)' if out['a_gap_ratio'] > 3 else 'continuum'}")

    # confounds inside C
    out["a_confounds"] = {
        "path_len_vs_azimuth": _fit(azC, geo["path_len_mm"][te_C]),
        "abs_azimuth_vs_path_len": _fit(np.abs(azC), geo["path_len_mm"][te_C]),
        "index_in_block_vs_azimuth": _fit(np.arange(len(te_C)), azC),
        "index_in_block_vs_error": _fit(np.arange(len(te_C)),
                                        off_err["rmse_approach_mm"]),
        "standoff_levels": sorted({str(meta[i]["standoff_level"]) for i in te_C})}
    cf = out["a_confounds"]
    print(f"    CONFOUNDS in C: |azim| vs path length r "
          f"{cf['abs_azimuth_vs_path_len']['r']:+.3f}; "
          f"take-index vs error r {cf['index_in_block_vs_error']['r']:+.3f}; "
          f"standoff levels {cf['standoff_levels']}")

    # ------------------------------------------------------ (b) pooled ----- #
    print(f"\n(b) POOLED over all {len(blocks)} takes, in-support LOO error vs "
          f"|azimuth deviation|  (more power, less range)")
    b_fits = {}
    for k in METRICS:
        b_fits[k] = {"vs_abs_azimuth": _fit(np.abs(az), in_err[k]),
                     "vs_abs_elevation": _fit(np.abs(el), in_err[k]),
                     "vs_path_len": _fit(geo["path_len_mm"], in_err[k])}
        f_ = b_fits[k]["vs_abs_azimuth"]
        print(f"    {k:20s} vs |azimuth|: slope {f_['slope']:+8.3f} /deg  "
              f"r {f_['r']:+.3f}  (n={f_['n']})")
    out["b_pooled"] = b_fits

    # ---------------------------------------------------------- verdict ---- #
    sa = a_fits["rmse_approach_mm"]["vs_abs_azimuth"]
    sb = b_fits["rmse_approach_mm"]["vs_abs_azimuth"]
    agree = bool(np.isfinite(sa["slope"]) and np.isfinite(sb["slope"])
                 and np.sign(sa["slope"]) == np.sign(sb["slope"]))
    stepwise = bool(out["a_gap_ratio"] > 3)
    verdict = ("step_or_sign_disagreement" if (stepwise or not agree)
               else "monotone_consistent")
    out["verdict"] = {
        "key": verdict,
        "slopes_agree_in_sign": agree,
        "block_C_step_shaped": stepwise,
        "a_slope_mm_per_deg": sa["slope"], "a_r": sa["r"],
        "b_slope_mm_per_deg": sb["slope"], "b_r": sb["r"],
        "reading": out["pre_registered_outcomes"][verdict]}
    print(f"\nVERDICT: {verdict}")
    print(f"  (a) within-C slope {sa['slope']:+.3f} mm/deg (r {sa['r']:+.3f}, "
          f"n={sa['n']});  (b) pooled slope {sb['slope']:+.3f} mm/deg "
          f"(r {sb['r']:+.3f}, n={sb['n']})")
    print(f"  -> {out['verdict']['reading']}")
    print("  n=9 in (a): read as a direction with an error bar, NOT a coefficient.")

    # ------------------------------------------------------------- plot ---- #
    fig, ax = plt.subplots(1, 3, figsize=(14, 4.2))
    for b in sorted(set(blocks)):
        k = np.array([x == b for x in blocks])
        ax[0].scatter(az[k], el[k], s=26, alpha=.8,
                      c=(C_RED if b == "C" else C_GREY), label=b)
    ax[0].set_xlabel("azimuth (deg)"); ax[0].set_ylabel("elevation (deg)")
    ax[0].set_title(f"approach direction — the tube\n(azim sd {az.std():.1f}°, "
                    f"elev sd {el.std():.1f}°)")
    ax[0].legend(fontsize=7, ncol=3)

    ax[1].scatter(np.abs(azC), off_err["rmse_approach_mm"], s=34, c=C_RED)
    ax[1].set_xlabel("|azimuth| (deg)")
    ax[1].set_ylabel("off-support approach RMSE (mm)")
    ax[1].set_title(f"(a) within block C, n={len(te_C)}\n"
                    f"slope {sa['slope']:+.2f} mm/deg, r {sa['r']:+.2f}")

    ax[2].scatter(np.abs(az), in_err["rmse_approach_mm"], s=20, c=C_BLUE, alpha=.7)
    ax[2].set_xlabel("|azimuth| (deg)")
    ax[2].set_ylabel("in-support LOO approach RMSE (mm)")
    ax[2].set_title(f"(b) pooled, n={len(blocks)}\n"
                    f"slope {sb['slope']:+.2f} mm/deg, r {sb['r']:+.2f}")
    for a_ in ax:
        a_.grid(alpha=.25)
    fig.suptitle("Tier 1.3 — is the block-C penalty a BEARING effect or a "
                 "START-LOCATION effect?", fontsize=11)
    fig.tight_layout()
    fig.savefig(PNG, dpi=130)

    with open(OUT, "w") as f:
        json.dump(out, f, indent=2, default=float)
    print(f"\nwrote {OUT} and {PNG}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
