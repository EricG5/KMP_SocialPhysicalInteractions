"""Composed figures.  Stage 1: the single paired take.

Run through :mod:`experiments.d2_viz`, which is the entry point that applies the
style and writes into ``notes/d2/figures/``.
"""

from __future__ import annotations

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from viz import data as D  # noqa: E402
from viz import groups as G  # noqa: E402
from viz import means as M  # noqa: E402
from viz import panels as P  # noqa: E402
from viz.style import (ARMS, BAD, INK, INK_2, INK_MUTED, arm_legend,  # noqa: E402
                       footer)


def _headline(t: D.Take, which: str = "Y") -> str:
    """The scored one-liner for this take, read from the record.

    §79's classification, not a re-derivation: *contact* = reached and aligned,
    *temporal* = aligned but short (the human is still closing — recoverable),
    *spatial* = misaligned (contact is not imminent regardless of timing).
    """
    bar = D.alignment_bar(which)
    a = t.rec["alignment"]["kmp_gated"][which]
    kind = ("contact" if a["reached"] and a["perp_mm"] <= bar
            else "temporal — aligned but short" if a["perp_mm"] <= bar
            else "spatial — misaligned")
    w = t.rec["windowed"]["kmp_gated"]
    return (f"KMP(gated): {kind}   ·   perp {a['perp_mm']:.1f} mm "
            f"(bar {bar:.1f})   ·   shortfall {a['shortfall_mm']:.1f} mm   ·   "
            f"approach RMSE {w['rmse_approach_mm']:.1f} mm   ·   "
            f"frac_err {w['frac_err_approach']:.2f}")


def single_pair(t: D.Take, arms=ARMS, which: str = "Y"):
    """The workhorse figure: one take, six panels.  Returns the ``Figure``."""
    fig = plt.figure(figsize=(14.5, 9.4))
    gs = fig.add_gridspec(2, 3, hspace=0.52, wspace=0.28,
                          left=0.052, right=0.988, top=0.895, bottom=0.195)

    P.panel_path(fig.add_subplot(gs[0, 0]), t, arms)
    P.panel_contact_plane(fig.add_subplot(gs[0, 1]), t, arms, which)
    P.panel_gap(fig.add_subplot(gs[0, 2]), t, arms)
    ax_d = fig.add_subplot(gs[1, 0])
    P.panel_displacement(ax_d, t, arms)
    P.panel_creep(fig.add_subplot(gs[1, 1]), t)
    P.panel_smoothness(fig.add_subplot(gs[1, 2]), t)

    # Figure-level so it cannot collide with a panel's own axis labels, and
    # above the footer rather than on top of it.
    arm_legend(fig, arms, fist=True, loc="lower center",
               bbox_to_anchor=(0.5, 0.088), ncol=7)

    r = t.rec
    d = r["delta_vec_mm"]
    fig.suptitle(f"{t.name}   ·   {_headline(t, which)}",
                 fontsize=9.5, color=INK, y=0.975, x=0.055, ha="left")
    fig.text(0.055, 0.928,
             f"d {r['d_realized_mm']:.0f} mm   ·   "
             f"δ [{d[0]:.0f}, {d[1]:.0f}, {d[2]:.0f}] mm ({r['delta_dir']})"
             f"   ·   speed {r['speed_cue']}   ·   start "
             f"{r['start_elevation']}/{r['start_radius']}   ·   standoff "
             f"{r['standoff_level']} ({r['standoff_m']:.2f} m)   ·   "
             f"hesitation {r['hesitation']}   ·   "
             f"fist travel {r['fist_travel_mm']:.0f} mm vs EE "
             f"{r['ee_travel_mm']:.0f} mm   ·   hold {r['frac_hold_ca']:.0%}"
             f"   ·   LOSO fold: {t.subject} held out",
             fontsize=7, color=INK_2, ha="left")
    footer(fig, extra=("δ is in MILLIMETRES while every other position field is "
                       "in metres  ·  key is segment_idx, not take_idx  ·  "
                       "nothing post-contact is drawn"
                       + ("  ·  D2_05 is on a DIFFERENT commit rule"
                          if t.subject == "D2_05" else "")))
    return fig


def grouped(kind: str, arms=("demo", "kmp_gated"), view: str = "paths",
            plane: str | None = None, which: str = "Y"):
    """Small multiples over one grouping of the design matrix.

    ``view='paths'`` draws every take's EE correction path per level;
    ``view='contact'`` scatters every take in the §79 contact plane.  Both share
    axis limits across panels — see :func:`viz.panels.group_path_limits` for why
    that is a correctness requirement rather than a nicety.
    """
    groups, note = G.GROUPINGS[kind]()
    if not groups:
        raise ValueError(f"grouping {kind!r} selected no takes")
    plane = plane or ("xy" if kind == "delta" else "xz")
    show = arms if view == "paths" else ("demo", "kmp_gated", "dist")

    # Limits are resolved BEFORE the figure is sized.  Every panel is equal-aspect
    # (a millimetre across must equal a millimetre up, or the shape of the
    # correction is a drawing choice), and the panels share limits — so the
    # figure's own proportions have to follow the data's, otherwise equal aspect
    # shrinks each axes box inside a mismatched cell and the page fills with
    # whitespace instead of plot.
    if view == "paths":
        lims = P.group_path_limits(groups, arms, plane)
        aspect = ((lims[1][1] - lims[1][0]) /
                  max(lims[0][1] - lims[0][0], 1e-9))
        sub = (f"EE correction paths, commit frame, "
               f"{P.AXIS_NAME[P.PLANES[plane][0]]} × "
               f"{P.AXIS_NAME[P.PLANES[plane][1]]}   ·   "
               f"axis limits SHARED across panels, equal aspect")
    elif view == "contact":
        bar = D.alignment_bar(which)
        lim = bar * 2.6
        aspect = 1.0
        sub = (f"§79 contact plane, axis "
               f"{'base +Y' if which == 'Y' else 'robot→fist'}   ·   "
               f"ring = demo p90 {bar:.0f} mm   ·   limits SHARED across panels")
    else:
        raise ValueError(f"view must be 'paths' or 'contact', got {view!r}")

    # Prefer a single row for small groupings: a 5-level grouping at ncol=4
    # leaves one panel alone on a second row with three empty cells, which reads
    # as a missing level rather than a layout choice.
    n = len(groups)
    ncol = n if n <= 5 else 4
    nrow = int(np.ceil(n / ncol))
    pw = 3.3
    ph = float(np.clip(pw * aspect, 2.0, 4.2))
    head_in, foot_in, hgap_in = 1.05, 1.75, 0.95
    fig_w = pw * ncol + 1.1
    fig_h = ph * nrow + hgap_in * (nrow - 1) + head_in + foot_in
    fig = plt.figure(figsize=(fig_w, fig_h))
    gs = fig.add_gridspec(nrow, ncol, hspace=hgap_in / ph, wspace=0.36,
                          left=0.055, right=0.985,
                          top=1 - head_in / fig_h, bottom=foot_in / fig_h)

    for k, (lbl, ts) in enumerate(groups.items()):
        ax = fig.add_subplot(gs[k // ncol, k % ncol])
        if view == "paths":
            P.panel_group_paths(ax, ts, arms, plane, lims, lbl)
        else:
            P.panel_group_contact(ax, ts, show, which, lim, bar, lbl)

    arm_legend(fig, show, loc="lower center",
               bbox_to_anchor=(0.5, (foot_in - 0.42) / fig_h), ncol=6)
    fig.suptitle(G.TITLE[kind], fontsize=10.5, color=INK,
                 y=1 - 0.30 / fig_h, x=0.055, ha="left")
    fig.text(0.055, 1 - 0.58 / fig_h, sub, fontsize=7.2, color=INK_2,
             ha="left")
    footer(fig, extra=_wrap(note, 150))
    return fig


def _wrap(s: str, width: int) -> str:
    import textwrap
    return "\n".join(textwrap.wrap(s, width))


# --------------------------------------------------------------------------- #
# Stage 3 — mean trajectories                                                  #
# --------------------------------------------------------------------------- #
MIN_SUPPORT = 0.5      # drop grid points backed by fewer than half the takes


def _band(ax, conv: str, takes, arms, comp, grid=None):
    """Median + IQR band per arm under one alignment convention.

    **Grid points backed by fewer than half the takes are dropped, not drawn.**
    Under launch alignment a take that ends early simply stops contributing, so
    the far end of the grid is a median over a *shrinking and changing* subset —
    the same survivorship trap ``never_arrives`` carries in the arrival metric,
    and it renders as a dramatic-looking collapse that is entirely an artifact of
    takes running out.  Separation indexing has constant support by construction
    (:func:`viz.means.sep_grid`), so this only ever bites the time-aligned arm.
    """
    from viz.style import STYLE
    spec = M.CONVENTIONS[conv]
    kept = None
    for a in arms:
        g, med, lo, hi, n = spec["fn"](takes, a, comp) if grid is None \
            else spec["fn"](takes, a, comp, grid=grid)
        n = np.broadcast_to(np.asarray(n, float), g.shape)
        keep = n >= MIN_SUPPORT * len(takes)
        kept = keep if kept is None else (kept & keep)
        st = dict(STYLE[a])
        ax.fill_between(g[keep], lo[keep], hi[keep], color=st["color"],
                        alpha=0.16, lw=0)
        ax.plot(g[keep], med[keep], **st)
    if spec["invert"]:
        ax.invert_xaxis()
    ax.set_xlabel(spec["xlabel"])
    return int(kept.sum()) if kept is not None else 0


def conventions(takes=None, label: str = "Z cell (δ = 0 reference)",
                arms=("demo", "kmp_gated", "dist"), comp="norm"):
    """**The Stage-3 gate figure**: the same takes, the same quantity, three
    alignment conventions side by side.

    Drawn once, deliberately, so the choice of convention is *shown* to change
    the answer rather than asserted to.  The rejected convention is on the page
    for the same reason a null control is: to make the disagreement visible.
    """
    takes = takes or [t for t in D.load_all() if t.rec["cell"] == "Z"]
    dur = M.duration_spread(takes)
    cov = M.sep_grid(takes)[1]

    fig = plt.figure(figsize=(14.2, 5.4))
    gs = fig.add_gridspec(1, 3, wspace=0.26, left=0.055, right=0.985,
                          top=0.80, bottom=0.36)
    for k, conv in enumerate(("sep", "launch", "duration")):
        ax = fig.add_subplot(gs[0, k])
        n = _band(ax, conv, takes, arms, comp)
        spec = M.CONVENTIONS[conv]
        ax.set_title(spec["title"], fontsize=9,
                     color=BAD if conv == "duration" else INK)
        ax.set_ylabel("|EE correction| (mm)" if k == 0 else "")
        ax.set_xlabel(ax.get_xlabel() + "\n" + _wrap(spec["note"], 74),
                      fontsize=6.4)
        if conv == "launch":
            ax.axvline(0, color=INK_MUTED, lw=0.7, ls="-.")
            ax.annotate("grid points backed by <50% of takes are DROPPED —\n"
                        "a median over a shrinking subset is not a median",
                        xy=(0.03, 0.97), xycoords="axes fraction",
                        va="top", fontsize=5.9, color=INK_MUTED)

    arm_legend(fig, arms, loc="lower center", bbox_to_anchor=(0.5, 0.155),
               ncol=4)
    fig.suptitle("alignment convention decides the answer — "
                 f"{label}, n={len(takes)}",
                 fontsize=10.5, color=INK, y=0.965, x=0.055, ha="left")
    fig.text(0.055, 0.905,
             f"median + IQR band across takes (never ±sd)   ·   take durations "
             f"{dur['min_s']:.1f}–{dur['max_s']:.1f} s "
             f"(×{dur['ratio']:.0f} spread, median {dur['median_s']:.1f} s)"
             f"   ·   common separation coverage "
             f"{cov['lo_mm']:.0f}–{cov['hi_mm']:.0f} mm",
             fontsize=7.2, color=INK_2, ha="left")
    footer(fig, extra=_wrap(
        "Means are computed WITHIN a stratum, never pooled across the corpus — "
        "pooling levels of a ladder averages away the effect the ladder "
        "measures. The duration-normalised panel is a NEGATIVE CONTROL: never "
        "quote a number from it.", 150))
    return fig


def mean_grouped(kind: str, arms=("demo", "kmp_gated", "dist"), conv: str = "sep",
                 comp="norm"):
    """Per-level median + IQR under one convention — the grouped mean view.

    One **shared separation grid** across every level, so the levels are
    comparable: a per-level grid would silently re-scale each panel's abscissa
    and make ladders look alike.
    """
    groups, note = G.GROUPINGS[kind]()
    spec = M.CONVENTIONS[conv]

    grid = None
    if conv == "sep":
        lo = max(max(float(np.linalg.norm(t.sep(), axis=1).min() * 1e3)
                     for t in ts) for ts in groups.values())
        hi = min(min(float(np.linalg.norm(t.sep(), axis=1).max() * 1e3)
                     for t in ts) for ts in groups.values())
        grid = np.linspace(hi, lo, 60)

    n = len(groups)
    ncol = n if n <= 5 else 4
    nrow = int(np.ceil(n / ncol))
    pw, ph = 3.3, 2.9
    # foot_in has to clear the bottom row's tick labels AND its x-label before
    # the legend starts, or the legend sits on top of them.
    head_in, foot_in, hgap_in = 1.05, 2.25, 1.0
    fig_h = ph * nrow + hgap_in * (nrow - 1) + head_in + foot_in
    fig = plt.figure(figsize=(pw * ncol + 1.1, fig_h))
    gs = fig.add_gridspec(nrow, ncol, hspace=hgap_in / ph, wspace=0.32,
                          left=0.055, right=0.985,
                          top=1 - head_in / fig_h, bottom=foot_in / fig_h)

    ylim = [0.0, 0.0]
    axes = []
    for k, (lbl, ts) in enumerate(groups.items()):
        ax = fig.add_subplot(gs[k // ncol, k % ncol])
        _band(ax, conv, ts, arms, comp, grid)
        ax.set_title(f"{lbl}    n={len(ts)}", fontsize=8)
        ax.set_ylabel("|EE correction| (mm)" if k % ncol == 0 else "")
        ylim[1] = max(ylim[1], ax.get_ylim()[1])
        axes.append(ax)
    for ax in axes:                      # shared y, for the same reason as x
        ax.set_ylim(*ylim)

    arm_legend(fig, arms, loc="lower center",
               bbox_to_anchor=(0.5, 1.05 / fig_h), ncol=4)
    fig.suptitle(f"{G.TITLE[kind]} — median + IQR", fontsize=10.5, color=INK,
                 y=1 - 0.30 / fig_h, x=0.055, ha="left")
    fig.text(0.055, 1 - 0.58 / fig_h,
             f"{spec['title']}   ·   band = IQR across takes (never ±sd)   ·   "
             f"grid and y-limits SHARED across panels",
             fontsize=7.2, color=INK_2, ha="left")
    footer(fig, extra=_wrap(note, 150))
    return fig


def classify(t: D.Take, arm: str = "kmp_gated", which: str = "Y") -> str:
    """§79's three-way label for one take, from the scored record."""
    bar = D.alignment_bar(which)
    a = t.rec["alignment"][arm][which]
    if a["perp_mm"] > bar:
        return "spatial"
    return "contact" if a["reached"] else "temporal"


def pick_examples(arm: str = "kmp_gated", which: str = "Y") -> dict:
    """One representative take per §79 class, chosen by a DECLARED rule.

    The rule is *median perpendicular error within the class* — not "the one
    that looks clearest", which would be selecting on the outcome being
    illustrated.  Ties break on ``segment_idx`` so the choice is reproducible.
    """
    takes = D.load_all()
    out = {}
    for kind in ("contact", "temporal", "spatial"):
        grp = [t for t in takes if classify(t, arm, which) == kind]
        if not grp:
            continue
        perp = np.array([t.rec["alignment"][arm][which]["perp_mm"] for t in grp])
        k = int(np.argsort(np.abs(perp - np.median(perp)),
                           kind="stable")[0])
        out[kind] = grp[k]
    return out
