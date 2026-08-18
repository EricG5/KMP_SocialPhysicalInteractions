"""Palette, arm styles and the annotations that are mandatory on every figure.

The palette is COMPUTED, not chosen by eye
-------------------------------------------
Four categorical hues, validated under the **all-pairs** rule (overlaid
trajectories can end up adjacent to any other, so the adjacent-pair relaxation
that covers stacked bars does not apply here).  Light surface ``#fcfcfb``:

===================== ======= ==================================================
check                 result  detail
===================== ======= ==================================================
lightness band        pass    all 4 inside OKLCH L 0.43–0.77
chroma floor          pass    all 4 ≥ 0.10
CVD separation        pass    worst all-pairs ΔE **9.2** (deutan, aqua↔orange)
normal-vision floor   pass    worst all-pairs ΔE **16.3** (violet↔blue)
contrast vs surface   relief  aqua ``#1baf7a`` at 2.74:1 → **visible labels
                              required**, which is why every arm is in the
                              legend and never identified by colour alone
===================== ======= ==================================================

**``kmp_ungated`` is the same blue as ``kmp_gated``, dashed.**  It is the same
estimator in a different configuration, not a fifth entity — encoding it as line
style keeps the palette at four hues (a fifth would fail the all-pairs floor) and
says the right thing about what it is.

``demo`` and ``fist`` are **ink, not categorical hues**: one is the target and the
other is the input stream, and neither is a competitor to be told apart from the
others by colour.

Colour follows the entity, never its rank — dropping an arm from a figure never
repaints the survivors.
"""

from __future__ import annotations

import matplotlib as mpl

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK_2 = "#52514e"
INK_MUTED = "#8a8984"
GRID = "#e3e2dd"

# Categorical slots, fixed order, never cycled.
BLUE, ORANGE, AQUA, VIOLET = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7"

# Status colours are RESERVED and never reused as a series.
BAD = "#e34948"

ARMS = ("demo", "kmp_gated", "kmp_ungated", "knn", "dist", "hold")

LABEL = {
    "demo": "demonstration",
    "kmp_gated": "KMP (gated — deployment)",
    "kmp_ungated": "KMP (ungated)",
    "knn": "k-NN k=100",
    "dist": "dist (1-D lookup)",
    "hold": "hold (stay at commit)",
    "fist": "observed fist",
}

# For inline annotations, where the full label does not fit.  The two KMP arms
# must stay DISTINGUISHABLE here — truncating both to "KMP" makes a list like
# "never arrives: KMP, KMP" unreadable, and they are different configurations.
SHORT = {
    "demo": "demo",
    "kmp_gated": "KMP·gated",
    "kmp_ungated": "KMP·ungated",
    "knn": "k-NN",
    "dist": "dist",
    "hold": "hold",
    "fist": "fist",
}

STYLE = {
    "demo":        dict(color=INK,    lw=2.2, ls="-",  zorder=6),
    "kmp_gated":   dict(color=BLUE,   lw=1.8, ls="-",  zorder=5),
    "kmp_ungated": dict(color=BLUE,   lw=1.3, ls="--", zorder=4),
    "knn":         dict(color=ORANGE, lw=1.5, ls="-",  zorder=3),
    "dist":        dict(color=AQUA,   lw=1.5, ls="-",  zorder=3),
    "hold":        dict(color=VIOLET, lw=1.5, ls=":",  zorder=2),
    "fist":        dict(color=INK_2,  lw=1.6, ls="-",  zorder=3),
}

# Scope conditions that travel with every number this project produces.  They are
# printed on the figures rather than remembered, because every one of them has
# already been dropped somewhere and produced a wrong reading.
CEILING_MS = 25.0
NOTE_CEILING = ("cross-stream timing ceiling ±25 ms (D2-5): the mocap↔robot "
                "offset is +26.6 ms, measured on D2_05 only and not corrected "
                "for anywhere")
NOTE_GRID = ("displayed grid is every scored frame; the model was FITTED on the "
             "hold-subsampled grid — different objects")
NOTE_FRAME = ("commit-relative frame from achieved FK: +X = horizontal "
              "robot→fist bearing, +Z = up_base (base +X is up here, mocap +Z "
              "is up); the derivation frame is ~9.4° away and is NOT this one")
NOTE_DIAG = ("DIAGNOSTIC — produces no rows in any table; anything suggested "
             "here is hypothesis-generating until pre-registered and scored")


def apply() -> None:
    """Recessive axes, thin marks, no chartjunk.  Call once per entry point."""
    mpl.rcParams.update({
        "figure.facecolor": SURFACE,
        "axes.facecolor": SURFACE,
        "savefig.facecolor": SURFACE,
        "axes.edgecolor": INK_MUTED,
        "axes.linewidth": 0.8,
        "axes.labelcolor": INK_2,
        "axes.titlecolor": INK,
        "axes.titlesize": 9,
        "axes.titleweight": "bold",
        "axes.labelsize": 8,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": GRID,
        "grid.linewidth": 0.6,
        "xtick.color": INK_2, "ytick.color": INK_2,
        "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
        "legend.frameon": False,
        "legend.fontsize": 7.5,
        "legend.labelcolor": INK_2,
        "font.size": 8,
        "figure.dpi": 130,
        "savefig.bbox": "standard",
    })


def footer(fig, extra: str = "") -> None:
    """The mandatory scope block.  Not decoration — see the module docstring.

    Wrapped onto separate lines rather than run together: these are four
    independent scope conditions and each has, at some point in this project,
    been dropped and produced a wrong reading.
    """
    lines = [NOTE_FRAME, NOTE_GRID, NOTE_CEILING]
    if extra:
        lines.append(extra)
    lines.append(NOTE_DIAG)
    fig.text(0.052, 0.002, "\n".join(lines), fontsize=5.6, color=INK_MUTED,
             va="bottom", ha="left", linespacing=1.5)


def arm_legend(target, arms=ARMS, fist: bool = False, **kw):
    """Legend with every arm named; ``target`` may be an ``Axes`` or a ``Figure``.

    Always present, never optional: aqua sits at 2.74:1 against the surface, and
    the relief rule for a sub-3:1 mark is *visible labels or a table view*.
    Identity is therefore never carried by colour alone.
    """
    from matplotlib.lines import Line2D
    keys = (["fist"] if fist else []) + list(arms)
    handles = [Line2D([], [], label=LABEL[k],
                      **{p: v for p, v in STYLE[k].items() if p != "zorder"})
               for k in keys]
    return target.legend(handles=handles, **kw)
