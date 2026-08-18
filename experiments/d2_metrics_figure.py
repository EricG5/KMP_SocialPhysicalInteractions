"""Render the consolidated D2 headline table to PNG + PDF, for sharing.

Reads `notes/d2/metrics_table.csv` — the same long-format export the markdown
view is built from — so the figure cannot drift from the artifacts.  Regenerate;
never hand-edit the output.

Deliberately NOT highlighting a "winner" per row
------------------------------------------------
The obvious styling choice is to bold the best cell in each row.  It is the wrong
one here and §78 says why: on the accuracy block the KMP and the k-NN differ by
decimal places on 290 takes (McNemar p = 0.122), so bolding a winner would
manufacture a visual claim the statistics do not support.  Emphasis is applied to
**metric families** instead, and the caption states where separation is real.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

CSV = Path("notes/d2/metrics_table.csv")
OUT_PNG = Path("notes/d2/D2_metrics_headline.png")
OUT_PDF = Path("notes/d2/D2_metrics_headline.pdf")

P = "LOSO 240 Hz (primary)"
D = "endpoint decomposition (M1/M2)"
F = "prop face, ref = latch"
ARMS = ["demonstration", "kmp", "knn k=100", "dist", "hold"]
HDR = ["demonstration", "KMP (gated)", "k-NN k=100", "dist", "hold"]

ROWS = [
    ("H", "ACCURACY  —  trajectory fidelity, EE vs EE", None, None, None),
    ("R", "approach RMSE", P, "rmse_approach_mm", "{:.1f}"),
    ("R", "frac_err", P, "frac_err_approach", "{:.3f}"),
    ("R", "shape r", P, "shape_r", "{:.3f}"),
    ("R", "pos@contact  ⚠ demoted", D, "endpoint_mm", "{:.1f}"),
    ("H", "PLACEMENT  —  M1, in-plane, reference-free", None, None, None),
    ("R", "place_mm  (magnitude)", D, "place_mm", "{:.1f}"),
    ("R", "vertical, signed median", D, "place_vert_mm", "{:+.1f}"),
    ("R", "vertical, abs median", D, "place_abs_vert_mm", "{:.1f}"),
    ("R", "lateral, signed median", D, "place_lat_mm", "{:+.1f}"),
    ("R", "lateral, abs median", D, "place_abs_lat_mm", "{:.1f}"),
    ("R", "planar on-face", D, "place_on_face_pct", "{:.1f}"),
    ("H", "LAG  —  M2, closing axis", None, None, None),
    ("R", "along  ( − = behind )", D, "along_mm", "{:+.1f}"),
    ("R", "along as time  ⚠ upper bound", D, "along_ms", "{:+.0f}"),
    ("R", "share of pos@contact", D, "along_frac_of_endpoint", "{:.2f}"),
    ("R", "irrecoverable short", D, "short_pct", "{:.1f}"),
    ("H", "CONTACT  —  physical hit / miss on the 50 x 86 mm face", None, None, None),
    ("R", "ON-FACE", F, "on_face_pct", "{:.1f}"),
    ("R", "miss vertical", F, "miss_vertical_pct", "{:.1f}"),
    ("R", "miss lateral", F, "miss_lateral_pct", "{:.1f}"),
    ("H", "BEHAVIOUR  —  invisible to every metric above", None, None, None),
    ("R", "hold creep", P, "hold_drift_mm", "{:.2f}"),
    ("R", "launch error", P, "launch_err_ms", "{:+.0f}"),
    ("R", "launch late", P, "launch_late_pct", "{:.1f}"),
    ("R", "RMS jerk / demonstration", P, "jerk_ratio", "{:.2f}"),
    ("H", "UNCERTAINTY", None, None, None),
    ("R", "eq.26 amplification, worst fold", P,
     "uncertainty_amplification_min", "{:.2f}"),
]

UNITS = {"rmse_approach_mm": "mm", "frac_err_approach": "", "shape_r": "",
         "endpoint_mm": "mm", "place_mm": "mm", "place_vert_mm": "mm",
         "place_abs_vert_mm": "mm", "place_lat_mm": "mm",
         "place_abs_lat_mm": "mm", "place_on_face_pct": "%",
         "along_mm": "mm", "along_ms": "ms", "along_frac_of_endpoint": "",
         "short_pct": "%", "on_face_pct": "%", "miss_vertical_pct": "%",
         "miss_lateral_pct": "%", "hold_drift_mm": "mm",
         "launch_err_ms": "ms", "launch_late_pct": "%", "jerk_ratio": "x",
         "uncertainty_amplification_min": "x"}

INK = "#1a1a1a"
MUTED = "#6b6b6b"
BAND = "#f2f3f5"
HEAD_BG = "#dfe3e8"
RULE = "#b8bec5"


def main() -> int:
    data = {}
    for r in csv.DictReader(CSV.open()):
        data[(r["condition"], r["arm"], r["metric_key"])] = float(r["value"])

    n = len(ROWS)
    row_in = 0.30                       # inches per row
    title_in, cap_in = 1.40, 1.85       # reserved bands, in inches
    fig_h = n * row_in + title_in + cap_in
    fig = plt.figure(figsize=(11.5, fig_h))

    # Explicit axes rectangle so the table sits directly under the subtitle
    # instead of floating in whatever margin `subplots` happens to leave.
    ax = fig.add_axes([0.010, cap_in / fig_h, 0.982,
                       (n * row_in) / fig_h])
    ax.set_axis_off()
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)

    x_lab, x_unit = 0.010, 0.335
    xs = [0.420 + i * 0.135 for i in range(len(ARMS))]
    top, rh = 1.0, 1.0 / n

    ty = 1.0 - 0.30 / fig_h
    fig.text(0.010, ty, "D2 — consolidated metric headline",
             fontsize=16, fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.010, ty - 0.26 / fig_h,
             "LOSO, 5 subjects, 290 takes  ·  240 Hz  ·  latch contact "
             "reference  ·  gated KMP is the deployment configuration",
             fontsize=8.5, color=MUTED, ha="left", va="top")

    for j, h in enumerate(HDR):
        ax.text(xs[j], top + 0.30 / (n * row_in), h, fontsize=8.5,
                fontweight="bold", color=INK, ha="center", va="bottom")
    ax.plot([0.003, 0.997], [top + 0.10 / (n * row_in)] * 2, color=INK, lw=1.1)

    for i, (kind, label, cond, key, fmt) in enumerate(ROWS):
        y = top - (i + 0.5) * rh
        if kind == "H":
            ax.add_patch(Rectangle((0.003, y - rh / 2), 0.994, rh,
                                   facecolor=HEAD_BG, edgecolor="none"))
            ax.text(x_lab, y, label, fontsize=8.8, fontweight="bold",
                    color=INK, va="center")
            continue
        if i % 2 == 0:
            ax.add_patch(Rectangle((0.003, y - rh / 2), 0.994, rh,
                                   facecolor=BAND, edgecolor="none"))
        ax.text(x_lab, y, label, fontsize=8.8, color=INK, va="center")
        ax.text(x_unit, y, UNITS.get(key, ""), fontsize=7.5, color=MUTED,
                va="center", ha="right")
        for j, a in enumerate(ARMS):
            v = data.get((cond, a, key))
            ax.text(xs[j], y, "–" if v is None else fmt.format(v),
                    fontsize=9.2, color=INK if v is not None else RULE,
                    ha="center", va="center", family="DejaVu Sans Mono")

    ax.plot([0.003, 0.997], [0.0] * 2, color=INK, lw=1.1)

    cap = (
        "WHERE THE SEPARATION IS REAL.  The accuracy and placement blocks do NOT separate the "
        "KMP from the k-NN — differences are decimal places on 290 takes\n"
        "(McNemar p = 0.122).  Behaviour and uncertainty do:  creep 0.00 vs 1.92 mm, jerk 4.3x "
        "vs 14.7x the demonstration, and eq.26 amplification 1.18 vs 0.69\n"
        "— below 1 means the estimator grows MORE confident as it grows worse.  `dist` is "
        "separated decisively, and only by the physical test: it misses the\n"
        "prop on 27.2 % of bumps, on every fold, against the KMP's 8.3 %.\n\n"
        "CAVEATS CARRIED.  pos@contact is DEMOTED — it charges temporal lag as spatial error; "
        "M1/M2 are its decomposition.  `along as time` is an UPPER BOUND on\n"
        "lag, not the lag: the predictions do not lie on the demonstration's own earlier path.  "
        "No absolute pass/fail exists — positional task tolerance is still\n"
        "unmeasured, so these are margins over baselines, not millimetre bars.  Every vertical "
        "signed median is negative: all three arms land LOW, which points at\n"
        "commit height rather than at any estimator.  shape r is blank for the gated KMP "
        "because deadband.json does not record it, not because it differs (ungated 0.968)."
    )
    fig.text(0.010, 0.20 / fig_h, cap, fontsize=7.2, color=MUTED,
             ha="left", va="bottom", linespacing=1.55)

    fig.savefig(OUT_PNG, dpi=200, bbox_inches="tight", facecolor="white")
    fig.savefig(OUT_PDF, bbox_inches="tight", facecolor="white")
    print(f"-> {OUT_PNG}\n-> {OUT_PDF}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
