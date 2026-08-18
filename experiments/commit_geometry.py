"""Phase 2 — correction-space geometry in the commit-relative frame (outcome 2).

Frozen spec: ``notes/COMMIT_RELATIVE_PLAN.md`` §3. **Descriptive only — no
fitting, no model.** This is the deliverable that cannot fail: it turns three
track-D protocol constants from intuition into measurements.

  (a) the commit back-off distance ``d`` and its stratification range,
  (b) the adjustment-cell grid (direction x magnitude) that the
      present-then-adjust protocol must span,
  (c) a quantitative noise floor for "materially above the noise floor" in the
      track-D pilot gate.

Everything is computed in the K frame, where the origin IS the controlled
agent's offer — so the controlled channel at the segment end is literally the
correction vector, no extra bookkeeping.

SCOPE (carried from the freeze doc §5, and repeated in the JSON): on this corpus
the "correction" is the CA's approach to a **pre-declared** meeting point, not a
post-commit adjustment to a moving target. Its ENVELOPE is the right thing to
size ``d`` and the cell grid from; its OA-driven **variation** is near-floor by
construction (both ends pinned, standoff clamped, §23 within-subject R² ~ -0.03)
and must not be read as "the KMP has no job".

Run: python3 -m experiments.commit_geometry
Outputs: console + notes/fistbump_loso/commit_geometry.json + .png
"""

from __future__ import annotations

import json

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.spatial.transform import Rotation as R

from frames.commitrel import HOLD_TOL_M, HOLD_WIN_S, closing_speed
from experiments.dataset_fistbump_commitrel import load_commitrel, demos_in_frame

OUT_DIR = "/home/eric/Devel/kmp/notes/fistbump_loso"
OUT_JSON = f"{OUT_DIR}/commit_geometry.json"
OUT_PNG = f"{OUT_DIR}/commit_geometry.png"
OUTLIERS = ("fb0710", "fb0710b")
C_BLUE, C_AQUA, C_RED, C_GRID, C_ORANGE = \
    "#2a78d6", "#1baf7a", "#e34948", "#e8e8e4", "#e08a1e"

# Frozen BEFORE results (freeze doc §3): the pilot-gate floor is twice the
# within-subsession anchor-localization spread — i.e. a correction only counts as
# real if it is large against our ability to locate the offer it is measured from.
PILOT_GATE_FLOOR_MULT = 2.0


def _spread_mm(P: np.ndarray) -> dict:
    """Dispersion of (n,3) points about their median, in mm."""
    d = np.linalg.norm(P - np.median(P, axis=0), axis=1) * 1e3
    return dict(n=int(len(P)), med=float(np.median(d)),
                p90=float(np.percentile(d, 90)), max=float(d.max()))


def _q(v, *scale) -> dict:
    s = scale[0] if scale else 1.0
    v = np.asarray(v, dtype=float) * s
    v = v[np.isfinite(v)]
    return dict(n=int(len(v)), p10=float(np.percentile(v, 10)),
                med=float(np.median(v)), mean=float(v.mean()),
                sd=float(v.std(ddof=1)) if len(v) > 1 else 0.0,
                p90=float(np.percentile(v, 90)), max=float(v.max()))


def main() -> int:
    segs, meta = load_commitrel(verbose=False)
    demos_k = demos_in_frame(segs, meta, "K")
    subj = np.array([m["subject"] for m in meta])
    subses = np.array([m["subsession"] for m in meta])
    subjects = sorted(set(subj))
    print(f"commit-relative geometry: {len(demos_k)} demos, "
          f"{len(subjects)} subjects\n")

    # ---------------------------------------------------------------- anchors
    anchors = np.array([m["anchor"] for m in meta])
    anchor_disp = {
        "pooled": _spread_mm(anchors),
        "per_session": {s: _spread_mm(anchors[[m["session"] == s for m in meta]])
                        for s in sorted({m["session"] for m in meta})},
        "per_subsession": {s: _spread_mm(anchors[subses == s])
                           for s in sorted(set(subses))
                           if (subses == s).sum() >= 3},
    }
    # the localization floor: typical WITHIN-subsession anchor spread
    loc_floor = float(np.median([v["med"] for v in
                                 anchor_disp["per_subsession"].values()]))

    print("anchor (CA offer) dispersion about the median, mm:")
    print(f"  pooled over all 98 demos : med {anchor_disp['pooled']['med']:6.1f}"
          f"  p90 {anchor_disp['pooled']['p90']:6.1f}")
    for s, v in anchor_disp["per_session"].items():
        print(f"  session {s:5s} n={v['n']:3d}      : med {v['med']:6.1f}"
              f"  p90 {v['p90']:6.1f}")
    print(f"  --> within-subsession localization floor: {loc_floor:.1f} mm\n")

    # ------------------------------------------------------- correction vector
    # K frame: origin = the offer, +X = CA->OA bearing at anchor time.
    corr = np.array([d[0:3, -1] for d in demos_k])          # (n,3) m
    mag_mm = np.linalg.norm(corr, axis=1) * 1e3
    # direction: +X is "toward the observed agent" by construction
    frac_toward = corr[:, 0] / np.maximum(np.linalg.norm(corr, axis=1), 1e-9)
    azim = np.degrees(np.arctan2(corr[:, 1], corr[:, 0]))    # 0 = straight at OA
    elev = np.degrees(np.arcsin(np.clip(
        corr[:, 2] / np.maximum(np.linalg.norm(corr, axis=1), 1e-9), -1, 1)))

    # orientation correction: CA rotation from segment start to contact
    rot_corr_deg = np.array([
        float(np.degrees((R.from_rotvec(d[3:6, -1]) *
                          R.from_rotvec(d[3:6, 0]).inv()).magnitude()))
        for d in demos_k])

    print("CORRECTION (contact - offer) in the commit frame:")
    print(f"  magnitude  mm : {json.dumps(_q(mag_mm), default=float)}")
    print(f"  azimuth   deg : {json.dumps(_q(azim), default=float)}")
    print(f"  elevation deg : {json.dumps(_q(elev), default=float)}")
    print(f"  rotation  deg : {json.dumps(_q(rot_corr_deg), default=float)}")
    print(f"  fraction of the correction along the CA->OA bearing: "
          f"med {np.median(frac_toward):.3f}\n")

    per_subject = {}
    print("per subject:")
    for s in subjects:
        k = subj == s
        per_subject[s] = dict(
            n=int(k.sum()), mag_mm=_q(mag_mm[k]), azim_deg=_q(azim[k]),
            elev_deg=_q(elev[k]), rot_deg=_q(rot_corr_deg[k]),
            corr_spread_mm=_spread_mm(corr[k]),
            is_outlier=s in OUTLIERS)
        tag = "  <-- geometry outlier" if s in OUTLIERS else ""
        print(f"  {s:8s} n={k.sum():3d}  |corr| med {np.median(mag_mm[k]):6.1f} mm"
              f"  (p10 {np.percentile(mag_mm[k],10):6.1f}, p90 {np.percentile(mag_mm[k],90):6.1f})"
              f"  azim {np.median(azim[k]):+6.1f}deg  elev {np.median(elev[k]):+6.1f}deg{tag}")

    # within- vs between-subject dispersion of the correction (the §23 read)
    within = float(np.median([per_subject[s]["corr_spread_mm"]["med"] for s in subjects]))
    between = _spread_mm(np.array([np.median(corr[subj == s], axis=0) for s in subjects]))
    print(f"\n  within-subject correction spread (median over subjects): {within:.1f} mm")
    print(f"  between-subject spread of the per-subject median:        {between['med']:.1f} mm")

    # -------------------------------------------------- separation at the offer
    sep0 = np.array([np.linalg.norm(d[6:9, 0]) for d in demos_k])
    cs = np.array([float(np.median(closing_speed(d, m["t_seg"])))
                   for d, m in zip(demos_k, meta)])
    cs_peak = np.array([float(np.max(closing_speed(d, m["t_seg"])))
                        for d, m in zip(demos_k, meta)])
    print(f"\nseparation at the offer (approach onset): {json.dumps(_q(sep0, 1e3), default=float)} mm")
    print(f"closing speed  median/demo m/s          : {json.dumps(_q(cs), default=float)}")
    print(f"closing speed  peak/demo   m/s          : {json.dumps(_q(cs_peak), default=float)}")

    # ------------------------------------------------- track-D protocol constants
    d_med = float(np.median(mag_mm))
    d_lo, d_hi = float(np.percentile(mag_mm, 10)), float(np.percentile(mag_mm, 90))
    d_grid = [round(x / 10.0) * 10.0 for x in np.linspace(d_lo, d_hi, 3)]
    gate_floor = PILOT_GATE_FLOOR_MULT * loc_floor
    az_span = float(np.percentile(azim, 90) - np.percentile(azim, 10))
    el_span = float(np.percentile(elev, 90) - np.percentile(elev, 10))

    print("\n" + "=" * 72)
    print("TRACK-D PROTOCOL CONSTANTS (measured, not intuited)")
    print("=" * 72)
    print(f"  back-off distance d      : {d_med:.0f} mm  "
          f"(stratify over {d_grid} mm; p10-p90 {d_lo:.0f}-{d_hi:.0f})")
    print(f"  adjustment-cell grid     : magnitude {d_lo:.0f}-{d_hi:.0f} mm; "
          f"azimuth span {az_span:.0f}deg, elevation span {el_span:.0f}deg")
    print(f"  pilot-gate noise floor   : {gate_floor:.0f} mm "
          f"({PILOT_GATE_FLOOR_MULT:g} x the {loc_floor:.1f} mm anchor-localization spread)")
    print("=" * 72)

    # ------------------------------------------------------------------- plots
    fig, ax = plt.subplots(2, 3, figsize=(15, 8))
    fig.suptitle("Commit-relative correction geometry — 98 demos, 5 subjects "
                 "(EXPLORATORY; both ends pinned, see COMMIT_RELATIVE_PLAN §5)")
    ax[0, 0].hist(mag_mm, bins=20, color=C_BLUE, alpha=.85)
    ax[0, 0].axvline(d_med, color=C_RED, lw=2, label=f"d = {d_med:.0f} mm")
    ax[0, 0].axvline(gate_floor, color=C_ORANGE, lw=2, ls="--",
                     label=f"gate floor {gate_floor:.0f} mm")
    ax[0, 0].set_xlabel("|correction| (mm)"); ax[0, 0].legend(fontsize=8)
    ax[0, 0].set_title("correction magnitude")

    for i, s in enumerate(subjects):
        k = subj == s
        c = C_RED if s in OUTLIERS else C_BLUE
        ax[0, 1].scatter(np.full(k.sum(), i) + np.random.uniform(-.15, .15, k.sum()),
                         mag_mm[k], s=14, color=c, alpha=.7)
    ax[0, 1].set_xticks(range(len(subjects)))
    ax[0, 1].set_xticklabels(subjects, rotation=20, fontsize=8)
    ax[0, 1].axhline(d_med, color=C_ORANGE, ls="--")
    ax[0, 1].set_ylabel("|correction| (mm)")
    ax[0, 1].set_title("per subject (red = geometry outlier)")

    ax[0, 2].scatter(corr[:, 0] * 1e3, corr[:, 1] * 1e3, s=16, c=C_BLUE, alpha=.7)
    ax[0, 2].axhline(0, color=C_GRID); ax[0, 2].axvline(0, color=C_GRID)
    ax[0, 2].set_xlabel("toward OA, +X (mm)"); ax[0, 2].set_ylabel("lateral, +Y (mm)")
    ax[0, 2].set_title("correction, top view"); ax[0, 2].axis("equal")

    ax[1, 0].scatter(corr[:, 0] * 1e3, corr[:, 2] * 1e3, s=16, c=C_AQUA, alpha=.7)
    ax[1, 0].axhline(0, color=C_GRID); ax[1, 0].axvline(0, color=C_GRID)
    ax[1, 0].set_xlabel("toward OA, +X (mm)"); ax[1, 0].set_ylabel("vertical, +Z (mm)")
    ax[1, 0].set_title("correction, side view"); ax[1, 0].axis("equal")

    ax[1, 1].hist(sep0 * 1e3, bins=20, color=C_AQUA, alpha=.85)
    ax[1, 1].set_xlabel("separation at the offer (mm)")
    ax[1, 1].set_title("input range the KMP must span")

    for i, s in enumerate(subjects):
        k = subj == s
        ax[1, 2].scatter(mag_mm[k], rot_corr_deg[k], s=16, alpha=.75,
                         color=C_RED if s in OUTLIERS else C_BLUE, label=s)
    ax[1, 2].set_xlabel("|correction| (mm)"); ax[1, 2].set_ylabel("rotation (deg)")
    ax[1, 2].set_title("position vs orientation correction")
    ax[1, 2].legend(fontsize=7)
    for a in ax.ravel():
        a.grid(alpha=.3, color=C_GRID)
    fig.tight_layout()
    fig.savefig(OUT_PNG, dpi=130)
    print(f"\nwrote {OUT_PNG}")

    # -------------------------------------------------------------------- JSON
    out = {
        "frozen_defs": {
            "plan": "notes/COMMIT_RELATIVE_PLAN.md",
            "status": "EXPLORATORY — hypothesis-generating, not confirmatory",
            "frame": "origin = CA offer; +Z gravity; +X horizontal CA->OA bearing "
                     "at approach onset; +Y = Z x X; frozen per demo",
            "anchor": f"median CA position over the hold window ending at the "
                      f"approach onset (hold tol {HOLD_TOL_M} m, max window "
                      f"{HOLD_WIN_S} s); fallback = CA pose at onset",
            "correction": "controlled channel at the segment end in the K frame "
                          "= (contact pose - offer)",
            "pilot_gate_floor": f"{PILOT_GATE_FLOOR_MULT} x within-subsession "
                                "anchor-localization spread",
            "cut": "approach onset -> contact, contact-EXCLUSIVE (unchanged)",
        },
        "cannot_confirm": [
            "Cannot establish correction/placement CONTENT: both ends pinned, "
            "standoff clamped, so OA-driven variation is near-floor BY "
            "CONSTRUCTION. A null is predicted by the protocol.",
            "The commit pose here is world-pinned, not fist-derived — an "
            "approximation of the deployment geometry. NOT comparable to any "
            "track-D number (which also carries a Vicon->robot-base "
            "registration term).",
            "Corpus fatigue: the multiple-comparisons budget is spent.",
            "Does not reopen the GO verdict, §22 or §23.",
        ],
        "n_demos": len(demos_k), "subjects": subjects, "outliers": list(OUTLIERS),
        "anchor_dispersion_mm": anchor_disp,
        "anchor_localization_floor_mm": loc_floor,
        "anchor_fallback_n": int(sum(m["anchor_info"]["fallback"] for m in meta)),
        "correction": {
            "magnitude_mm": _q(mag_mm), "azimuth_deg": _q(azim),
            "elevation_deg": _q(elev), "rotation_deg": _q(rot_corr_deg),
            "frac_along_bearing_med": float(np.median(frac_toward)),
            "within_subject_spread_mm": within,
            "between_subject_spread_mm": between,
        },
        "per_subject": per_subject,
        "separation_at_offer_mm": _q(sep0, 1e3),
        "closing_speed_med_mps": _q(cs), "closing_speed_peak_mps": _q(cs_peak),
        "track_d_constants": {
            "back_off_d_mm": d_med, "back_off_d_grid_mm": d_grid,
            "back_off_d_p10_p90_mm": [d_lo, d_hi],
            "cell_grid_azimuth_span_deg": az_span,
            "cell_grid_elevation_span_deg": el_span,
            "pilot_gate_floor_mm": gate_floor,
        },
    }
    with open(OUT_JSON, "w") as f:
        json.dump(out, f, indent=2, default=float)
    print(f"wrote {OUT_JSON}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
