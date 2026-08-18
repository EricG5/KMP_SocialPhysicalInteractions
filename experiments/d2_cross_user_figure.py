"""Render the cross-user result to PNG + PDF: the person curve and the mechanism.

Reads ``notes/d2/ntrain_curve.json`` and ``notes/d2/body_covariates.json`` only —
both of which passed their own reproduction gates — so the figure cannot drift
from the artifacts.  Regenerate; never hand-edit.

Three panels, in the order the argument runs:

* **A — the person curve.** ``natural`` (what recruiting k bodies buys) against
  ``volume_matched`` (what DIVERSITY buys with take count held fixed).  Drawn
  together because either alone is unreadable: a rise in ``natural`` that is
  absent from ``volume_matched`` is training volume, not bodies.
* **B — the mechanism.** Error and contact against distance-to-support, by
  quintile.  This is the architecture's actual generalization claim — smooth
  degradation with distance, not an identity cliff.
* **C — the cliff test.** Per-subject residual after the support-distance trend
  is removed, against the within-subject scatter.  Bars inside the band mean
  new-user-ness has dissolved into a task parameter.

No error bars are drawn where n = 5 would make them decorative; panel A uses the
spread ACROSS DRAWS, which is the quantity the saturation read is defined on.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

CURVE = Path("notes/d2/ntrain_curve.json")
COV = Path("notes/d2/body_covariates.json")
OUT_PNG = Path("notes/d2/D2_cross_user.png")
OUT_PDF = Path("notes/d2/D2_cross_user.pdf")

INK = "#1a1a1a"
MUTED = "#6b7280"
C_NAT = "#1f4e79"
C_VM = "#c2410c"
C_DEMO = "#059669"


def panel_a(ax, C):
    """Per-held-out-subject lines, then the two pooled curves on top.

    Error bars are deliberately NOT drawn from the pooled sd: at every k most of
    that spread is *which body is being tested* (D2_05 sits ~25 points below the
    rest at all k), not *which bodies train*, so an error bar would show fold
    identity while appearing to show sampling noise.  The thin lines show the
    same information without the misreading.
    """
    ks = [1, 2, 3, 4]
    subs = list(C["curves"]["natural"]["1"]["per_held_out"])
    for s in subs:
        y = [C["curves"]["natural"][str(k)]["per_held_out"][s] for k in ks]
        ax.plot(ks, y, color=MUTED, lw=1.0, alpha=.55, marker=".", ms=4,
                zorder=2)
        ax.text(4.05, y[-1], f" {s[-2:]}", color=MUTED, fontsize=7,
                va="center")
    for curve, colour, label, ls in (
            ("natural", C_NAT, "natural — all takes from $k$ bodies", "-"),
            ("volume_matched", C_VM, "volume-matched — 58 takes, $k$ bodies",
             "--")):
        y = [C["curves"][curve][str(k)]["kmp_gated.on_face_pct"] for k in ks]
        ax.plot(ks, y, color=colour, ls=ls, marker="o", ms=6.5, lw=2.4,
                label=label, zorder=4)
    demo = C["demo_reference"]["pooled"]
    ax.axhline(demo, color=C_DEMO, lw=1.5, ls=":", zorder=3)
    ax.text(1.02, demo + 1.2, f"demonstration {demo:.1f}%", color=C_DEMO,
            fontsize=8, fontweight="bold")
    ax.set_xticks(ks)
    ax.set_xlabel("training bodies $k$", fontsize=9.5)
    ax.set_ylabel("on-face %  (KMP gated, latch ref)", fontsize=9.5)
    ax.set_title("A   person curve — flat after two bodies",
                 fontsize=10.5, fontweight="bold", loc="left", color=INK)
    ax.legend(fontsize=8, frameon=False, loc="center right")
    ax.set_xlim(0.8, 4.45)
    ax.set_ylim(58, 103)


def panel_b(ax, B):
    q = B["A2_support_to_error"]["quintiles"]
    x = np.arange(1, len(q) + 1)
    ax.bar(x, [c["on_face_pct"] for c in q], color=C_NAT, alpha=.85, width=.62)
    ax.set_ylabel("on-face %", fontsize=9.5, color=C_NAT)
    ax.set_ylim(60, 104)
    ax2 = ax.twinx()
    ax2.plot(x, [c["rmse_median"] for c in q], color=C_VM, marker="s", ms=5,
             lw=2, zorder=4)
    ax2.set_ylabel("approach RMSE (mm)", fontsize=9.5, color=C_VM)
    ax.set_xticks(x)
    ax.set_xticklabels([f"Q{i}\n{c['dsup_median']:.4f}" for i, c in
                        zip(x, q)], fontsize=8)
    ax.set_xlabel("distance-to-support quintile (median)", fontsize=9.5)
    ax.set_title("B   degradation with distance to support",
                 fontsize=10.5, fontweight="bold", loc="left", color=INK)


def panel_c(ax, B):
    A3 = B["A3_identity_cliff"]
    per = A3["per_subject_residual_mm"]
    sd = A3["within_subject_residual_sd_mm"]
    subs = list(per)
    y = np.arange(len(subs))
    ax.axvspan(-sd, sd, color=MUTED, alpha=.16, zorder=1)
    ax.barh(y, [per[s] for s in subs], color=C_NAT, alpha=.85, height=.55,
            zorder=3)
    ax.axvline(0, color=INK, lw=.9, zorder=2)
    ax.set_yticks(y)
    ax.set_yticklabels(subs, fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlabel("residual approach RMSE after the support trend (mm)",
                  fontsize=9.5)
    ax.set_title(f"C   no identity cliff  ({A3['residual_span_mm']:.1f} mm span "
                 f"< {sd:.1f} mm scatter)",
                 fontsize=10.5, fontweight="bold", loc="left", color=INK)
    ax.set_xlim(-1.7 * sd, 1.7 * sd)
    ax.text(0.02, 0.04, "shaded = within-subject scatter",
            transform=ax.transAxes, ha="left", fontsize=7.8, color=MUTED,
            style="italic")


def main() -> int:
    if not CURVE.exists() or not COV.exists():
        print(f"missing artifact: {CURVE if not CURVE.exists() else COV}")
        return 1
    C, B = json.loads(CURVE.read_text()), json.loads(COV.read_text())

    fig = plt.figure(figsize=(14.0, 4.7))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.15, 1.0, 0.95], wspace=.40,
                          left=.055, right=.955, top=.78, bottom=.24)
    panel_a(fig.add_subplot(gs[0]), C)
    panel_b(fig.add_subplot(gs[1]), B)
    panel_c(fig.add_subplot(gs[2]), B)
    for ax in fig.axes:
        ax.tick_params(labelsize=8.5, colors=INK)
        for sp in ("top", "right"):
            if ax.get_ylabel() != "approach RMSE (mm)":
                ax.spines[sp].set_visible(False)

    fig.suptitle("D2 cross-subject generalization — five bodies, "
                 "leave-one-subject-out", fontsize=12.5, fontweight="bold",
                 color=INK, x=.055, ha="left", y=.955)
    fig.text(.055, .085,
             "EXPLORATORY (beyond W1–W7); thresholds frozen before the run.  "
             "$k$ is capped at 4 because LOSO holds one of five bodies out — "
             "the curve is silent past four bodies.",
             fontsize=8.0, color=MUTED, style="italic")
    fig.text(.055, .035,
             "A: thin grey lines are individual held-out subjects.  No error "
             "bars — at every $k$ the pooled spread is dominated by WHICH body "
             "is tested, not which bodies train, so a bar would show fold "
             "identity while looking like sampling noise.",
             fontsize=8.0, color=MUTED, style="italic")

    fig.savefig(OUT_PNG, dpi=200)
    fig.savefig(OUT_PDF)
    print(f"wrote {OUT_PNG}\nwrote {OUT_PDF}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
