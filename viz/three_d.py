"""Two trajectories in space — the CA's end-effector and the OA's fist, drawn in
one 3-D commit frame, static and played back.

Why this exists alongside the six-panel figure
-----------------------------------------------
The Stage-1 figure answers *"how does this take score"* — six panels, each keyed
to a metric.  It does not answer *"where did the two hands actually go"*, and
that question is hard to reconstruct from projections: a path that looks clean in
approach x vertical can be swinging laterally, and the panel that would show it
is a different panel.  **One 3-D scene you can rotate collapses all of that into
a single view**, and rotating it is the cheap way to find the plane the motion
actually lives in rather than guessing it in advance.

It is a diagnostic and nothing more.  It produces no rows in any table, scores
nothing, and fits nothing — same rule as the rest of ``viz``.

The frame, and why both parties can share an origin
----------------------------------------------------
Everything is **commit-relative** (D2-4): origin at the commit pose's contact
face from achieved FK, ``+X`` the horizontal robot→fist bearing, ``+Z`` from
``up_base``.  The fist is drawn as ``sep`` (fist relative to commit) and the EE
as ``corr`` (EE correction relative to commit), so the two streams already share
that origin and the picture is literally the closing geometry.  The origin is the
CA's *offer*: the EE starts there and the fist comes to meet it.

Scale is the trap, and it is handled by showing both
-----------------------------------------------------
The fist travels **594–657 mm**; the EE travels **95–117 mm**.  A single
autoscaled 3-D box makes the EE a smudge near the origin, and a box scaled to the
EE hides the approach entirely.  :func:`figure_3d` therefore draws **both**: the
scene at true isotropic scale, and an EE-only box at the same camera angle with
its magnification printed.  Neither is the "real" one — the pair is.

Isotropic, always
------------------
``set_box_aspect`` is fed the data spans, so one millimetre is the same length on
every axis.  A 3-D plot that stretches a thin axis to fill its box turns a 4 mm
lateral wobble into something that reads like the dominant motion; on this corpus
the EE's lateral extent genuinely is small next to its approach extent, and the
figure has to say so.  Thin axes are **padded, never stretched**.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from viz import data as D
from viz.style import GRID, INK, INK_2, INK_MUTED, SHORT, STYLE, footer

SCENE_ARMS = ("demo", "kmp_gated")
TRAIL_S = 0.25
LEAD_IN_S = 0.75          # context before the OA starts moving, when trimming
ELEV, AZIM = 22.0, -58.0  # a start angle that separates all three axes

# The fist is drawn LIGHTER and THICKER than anywhere else in ``viz``.  In the
# 2-D panels it never shares an axes with the demonstrated EE, so ``INK_2`` next
# to ``INK`` is fine; here they occupy one scene and at 3-D line widths the two
# are indistinguishable.  The fist is context — a wide pale ribbon — and the
# black is reserved for ground truth on the channel being modelled.
FIST_3D = dict(color="#8f8d88", lw=3.0, ls="-", alpha=0.95)
TICKS = 4                 # per axis; mplot3d crowds tick labels badly


def _pyplot(interactive: bool):
    """Import pyplot with the right backend.

    ``viz.figures`` calls ``matplotlib.use("Agg")`` at **import** time, which is
    correct for batch rendering and fatal for a window you need to drag.  It is
    imported lazily elsewhere in this module (``_classify``), so importing it
    *after* the backend is forced silently resets the backend to Agg and the
    window never appears — the figure builds fine and nothing raises, which is
    why this is pinned down here rather than left to import order.
    """
    from viz import figures as _figures        # noqa: F401  — absorb its lock
    import matplotlib
    if interactive:
        try:
            matplotlib.use("TkAgg", force=True)
        except Exception:
            matplotlib.use("QtAgg", force=True)
    else:
        matplotlib.use("Agg", force=True)
    import matplotlib.pyplot as plt
    return plt


def _iso(pts: np.ndarray, pad: float = 0.06, min_frac: float = 0.30):
    """``(limits, box_aspect)`` for an isotropic box that is still readable.

    A thin axis is **padded outward**, never stretched: the box aspect is set to
    the (padded) spans so millimetres stay comparable across axes.  ``min_frac``
    only stops a nearly-planar path from collapsing the box to a sheet.
    """
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    span = np.maximum(hi - lo, 1e-6)
    span = np.maximum(span, span.max() * min_frac) * (1 + 2 * pad)
    mid = (lo + hi) / 2
    return np.stack([mid - span / 2, mid + span / 2], axis=1), tuple(span)


def _apply_box(ax, lim, aspect):
    ax.set_xlim(*lim[0])
    ax.set_ylim(*lim[1])
    ax.set_zlim(*lim[2])
    ax.set_box_aspect(aspect)


def _dress(ax, elev=ELEV, azim=AZIM):
    from matplotlib.ticker import MaxNLocator
    ax.view_init(elev=elev, azim=azim)
    ax.set_xlabel("approach +X (mm)", labelpad=6)
    ax.set_ylabel("lateral +Y (mm)", labelpad=6)
    ax.set_zlabel("vertical +Z (mm)", labelpad=4)
    for a in (ax.xaxis, ax.yaxis, ax.zaxis):
        a.set_pane_color((1.0, 1.0, 1.0, 0.0))
        a._axinfo["grid"].update(color=GRID, linewidth=0.5)
        # mplot3d projects tick labels into screen space with no collision
        # handling at all, so a padded thin axis piles its labels on top of one
        # another.  Capping the count is the only fix that does not distort the
        # scale.
        a.set_major_locator(MaxNLocator(TICKS, prune=None))
    ax.tick_params(labelsize=6.5, pad=1.0)


def _shadow(ax, p, lim, color, lw=0.7, alpha=0.30):
    """Drop the path onto the floor and two back walls.

    Depth is the thing a static 3-D projection is worst at, and shadows are the
    cheapest fix: they turn "is that curve nearer or further" into a flat 2-D
    read on three planes at once.  They are also honest — a shadow is exactly the
    2-D projection the Stage-1 panels would have drawn.
    """
    kw = dict(color=color, lw=lw, alpha=alpha, zorder=1)
    z0, y1, x0 = lim[2][0], lim[1][1], lim[0][0]
    ax.plot(p[:, 0], p[:, 1], np.full(len(p), z0), **kw)
    ax.plot(p[:, 0], np.full(len(p), y1), p[:, 2], **kw)
    ax.plot(np.full(len(p), x0), p[:, 1], p[:, 2], **kw)


# --------------------------------------------------------------------------- #
# Static                                                                       #
# --------------------------------------------------------------------------- #
def scene(ax, t: D.Take, arms=SCENE_ARMS, which: str = "Y",
          shadows: bool = True, lim=None, aspect=None, elev=ELEV, azim=AZIM):
    """The full closing geometry: fist path, EE paths, and the residual at contact.

    The **residual line** — fist to EE at each arm's own scored instant — is the
    quantity the whole §79 revision is about, and in 3-D it is a segment you can
    look down.  Rotating until it foreshortens to a point *is* the check that the
    miss is along the approach axis (temporal) rather than across it (spatial).
    """
    sep = np.asarray(t.sep()) * 1e3
    ee = {a: np.asarray(t.corr(a)) * 1e3 for a in arms}

    if lim is None:
        lim, aspect = _iso(np.vstack([sep] + list(ee.values())))
    _apply_box(ax, lim, aspect)

    if shadows:
        _shadow(ax, sep, lim, FIST_3D["color"])
        for a in arms:
            _shadow(ax, ee[a], lim, STYLE[a]["color"])

    ax.plot(sep[:, 0], sep[:, 1], sep[:, 2], **FIST_3D)
    # Direction of travel is genuinely ambiguous in a static 3-D projection, and
    # getting it backwards inverts the whole reading — so the fist's start is
    # marked and named rather than inferred from the axis directions.
    ax.plot([sep[0, 0]], [sep[0, 1]], [sep[0, 2]], "o", ms=6, mfc="none",
            mew=1.4, color=FIST_3D["color"])
    ax.text(sep[0, 0], sep[0, 1], sep[0, 2], "  OA start", fontsize=6.2,
            color=INK_2)
    for a in arms:
        p = ee[a]
        ax.plot(p[:, 0], p[:, 1], p[:, 2], **_l(STYLE[a]))

    # commit origin — the CA's offer, and the frame's zero
    ax.plot([0], [0], [0], "+", ms=11, mew=1.4, color=INK_MUTED)
    ax.text(0, 0, 0, "  commit (CA offer)", fontsize=6.2, color=INK_MUTED)

    # the residual each arm leaves for the human to close
    sa = np.asarray(t.sep("a")) * 1e3
    for a in arms:
        k = t.eval_idx(a, which)
        q = np.asarray(t.corr(a, "a")) * 1e3
        rec = t.rec["alignment"][a][which]
        ax.plot([sa[k, 0], q[k, 0]], [sa[k, 1], q[k, 1]], [sa[k, 2], q[k, 2]],
                color=STYLE[a]["color"], lw=1.1, ls=":", alpha=0.9)
        ax.plot([q[k, 0]], [q[k, 1]], [q[k, 2]],
                marker="o" if rec["reached"] else "s", ms=6,
                mfc=STYLE[a]["color"] if rec["reached"] else "none", mew=1.3,
                color=STYLE[a]["color"])
    _dress(ax, elev, azim)
    return lim, aspect


def _l(st: dict) -> dict:
    """``STYLE`` entry minus ``zorder`` — mplot3d sorts by depth, not z-order."""
    return {k: v for k, v in st.items() if k != "zorder"}


def detail(ax, t: D.Take, arms=SCENE_ARMS, which: str = "Y",
           scene_span: float | None = None, elev=ELEV, azim=AZIM):
    """The EE box alone, same camera, magnification printed.

    Without this the CA's motion is a smudge; without the scene beside it, this
    box silently rescales a 100 mm correction into something that looks like the
    whole interaction.  They are only honest as a pair.
    """
    ee = {a: np.asarray(t.corr(a)) * 1e3 for a in arms}
    lim, aspect = _iso(np.vstack(list(ee.values())), pad=0.10)
    _apply_box(ax, lim, aspect)
    for a in arms:
        p = ee[a]
        ax.plot(p[:, 0], p[:, 1], p[:, 2], **_l(STYLE[a]))
        ax.plot([p[0, 0]], [p[0, 1]], [p[0, 2]], "o", ms=4, mfc="none",
                mew=1.1, color=STYLE[a]["color"])
        _shadow(ax, p, lim, STYLE[a]["color"], alpha=0.22)
    ax.plot([0], [0], [0], "+", ms=9, mew=1.3, color=INK_MUTED)
    _dress(ax, elev, azim)
    mag = "" if scene_span is None else \
        f"   ·   ×{scene_span / max(np.ptp(lim[0]), 1e-6):.0f}"
    ax.set_title(f"CA correction only, same camera{mag}", fontsize=8)
    return lim


def _legend3d(target, arms, **kw):
    """Legend whose fist swatch matches :data:`FIST_3D`, not ``STYLE``.

    ``style.arm_legend`` reads ``STYLE`` directly, so reusing it here would draw
    a thin dark-grey fist key beside a wide pale fist curve — a legend that
    disagrees with its own figure.
    """
    from matplotlib.lines import Line2D
    from viz.style import LABEL
    h = [Line2D([], [], label="observed fist (OA) — context",
                **{k: v for k, v in FIST_3D.items() if k != "alpha"})]
    h += [Line2D([], [], label=f"{LABEL[a]}  (CA)",
                 **{p: v for p, v in STYLE[a].items() if p != "zorder"})
          for a in arms]
    return target.legend(handles=h, **kw)


def _link_cameras(fig, axes):
    """Keep every 3-D axes on the same camera while the user drags one.

    The figure's own title says *"same camera"* and the magnification factor is
    only meaningful if that stays true.  Letting the two boxes desync would make
    the caption wrong the first time anyone rotated — so the link is part of the
    claim, not a convenience.
    """
    state = {"busy": False}

    def sync(ev):
        src = ev.inaxes if ev is not None else None
        if src is None or src not in axes or state["busy"]:
            return
        state["busy"] = True
        for ax in axes:
            if ax is not src:
                ax.view_init(elev=src.elev, azim=src.azim)
        state["busy"] = False
        fig.canvas.draw_idle()

    fig.canvas.mpl_connect("motion_notify_event", sync)
    fig.canvas.mpl_connect("button_release_event", sync)


def figure_3d(t: D.Take, arms=SCENE_ARMS, which: str = "Y",
              elev=ELEV, azim=AZIM, shadows: bool = True,
              interactive: bool = False):
    """Scene + EE detail, one camera, one honest scale statement.

    ``interactive=True`` opens a draggable window; the default is a headless
    figure for saving.  **A saved 3-D PNG is a fixed projection** — it cannot
    answer the question this view exists for, so the window is the primary
    output and the file is the fallback.
    """
    plt = _pyplot(interactive)

    fig = plt.figure(figsize=(14.2, 7.6))
    gs = fig.add_gridspec(1, 2, width_ratios=(1.28, 1.0), wspace=0.0,
                          left=0.005, right=0.995, top=0.885, bottom=0.175)
    ax1 = fig.add_subplot(gs[0], projection="3d")
    ax2 = fig.add_subplot(gs[1], projection="3d")

    lim, _ = scene(ax1, t, arms, which, shadows, elev=elev, azim=azim)
    sep = np.asarray(t.sep()) * 1e3
    ee = np.vstack([np.asarray(t.corr(a)) * 1e3 for a in arms])
    ax1.set_title(f"fist {np.ptp(sep[:, 0]):.0f} mm of approach   vs   "
                  f"EE {np.linalg.norm(ee[-1] - ee[0]):.0f} mm of correction"
                  f"   —   ONE scale", fontsize=8)
    detail(ax2, t, arms, which, scene_span=float(np.ptp(lim[0])),
           elev=elev, azim=azim)

    cls = _classify(t, arms[-1], which)
    fig.suptitle(f"{t.name}   ·   3-D closing geometry, commit frame   ·   "
                 f"{SHORT[arms[-1]]}: {cls}", fontsize=10, color=INK,
                 x=0.045, ha="left", y=0.975)
    fig.text(0.045, 0.925,
             f"cell {t.rec['cell']}   ·   d {t.rec['d_realized_mm']:.0f} mm"
             f"   ·   δ {[round(v) for v in t.rec['delta_vec_mm']]} mm   ·   "
             f"speed {t.rec['speed_cue']}   ·   LOSO fold: {t.subject} held "
             f"out   ·   dotted = residual at each arm's scored instant "
             f"(● reached, ■ short)   ·   faint = shadows on floor and walls",
             fontsize=7, color=INK_2, ha="left")
    _legend3d(fig, arms, loc="lower center", ncol=3,
              bbox_to_anchor=(0.5, 0.095))
    footer(fig, extra=("axes are ISOTROPIC — one mm is the same length on all "
                       "three; thin axes are padded, never stretched"))
    if interactive:
        _link_cameras(fig, (ax1, ax2))
        fig.text(0.045, 0.055,
                 "DRAG either box to rotate — both cameras stay linked   ·   "
                 "scroll to zoom   ·   close the window to continue",
                 fontsize=7, color=INK_MUTED, ha="left")
    return fig


def show_scene(t: D.Take, arms=SCENE_ARMS, which: str = "Y", elev=ELEV,
               azim=AZIM, shadows: bool = True):
    """Open the static scene as a draggable window."""
    fig = figure_3d(t, arms, which, elev, azim, shadows, interactive=True)
    _pyplot(True).show()
    return fig


def _classify(t: D.Take, arm: str, which: str) -> str:
    from viz.figures import classify
    return classify(t, arm, which)


# --------------------------------------------------------------------------- #
# Playback                                                                     #
# --------------------------------------------------------------------------- #
class Playback3D:
    """One rotatable 3-D scene, advanced at the interaction's own speed.

    **Real time is the default and it is the point.**  The acceptance bar for
    this seam has always been live — *"good enough that the human's own loop
    closes the residual"* (§78) — and that is a judgement about a motion at its
    real speed, not about a curve.  A playback at an arbitrary frame rate cannot
    support it, so the interval is derived from the capture clock and any
    departure from 1× is stated on the figure.

    The hold is **trimmed by default**, not hidden: segments run 1.0–22.0 s
    (median 1.8 s) and most of that is the CA holding still by protocol, so
    real-time playback of a full take is mostly a static picture.  ``full=True``
    plays everything; the trim point and what it cost are printed either way.
    """

    def __init__(self, take: D.Take, plt, arms=SCENE_ARMS, which: str = "Y",
                 stride: int = 2, speed: float = 1.0, full: bool = False,
                 interactive: bool = False, rock: float = 0.0,
                 elev=ELEV, azim=AZIM):
        self.t, self.arms, self.which = take, list(arms), which
        self.plt, self.interactive, self.speed = plt, interactive, speed
        self.rock, self.azim0 = rock, azim

        ta = take.t("a")
        self.ta = ta
        self.dt = float(np.median(np.diff(ta))) if len(ta) > 1 else 1 / 60
        j0 = 0
        if not full:
            j0 = int(np.searchsorted(ta, take.oa_onset_s - LEAD_IN_S))
            j0 = int(np.clip(j0, 0, max(len(ta) - 8, 0)))
        self.j0 = j0
        self.idx = np.arange(j0, len(ta), stride)
        if self.idx[-1] != len(ta) - 1:
            self.idx = np.append(self.idx, len(ta) - 1)
        self.k, self.playing = 0, True
        self.visible = {a: True for a in self.arms}
        self.stride = stride

        # geometry precomputed once — playback recomputes nothing and fits nothing
        self.sep = np.asarray(take.sep("a")) * 1e3
        self.corr = {a: np.asarray(take.corr(a, "a")) * 1e3 for a in self.arms}
        self.gap = {a: take.gap(a) for a in self.arms}

        self.fig = plt.figure(figsize=(11.6, 8.2))
        self.ax = self.fig.add_subplot(111, projection="3d")
        self._backdrop(elev, azim)
        self._artists()
        self._chrome()

    # ------------------------------------------------------------------ setup
    def _backdrop(self, elev, azim):
        """The whole take, dimmed — so a frame is never mistaken for the path."""
        pts = np.vstack([self.sep] + list(self.corr.values()))
        self.lim, aspect = _iso(pts)
        _apply_box(self.ax, self.lim, aspect)
        self.ax.plot(self.sep[:, 0], self.sep[:, 1], self.sep[:, 2],
                     **{**FIST_3D, "alpha": 0.22}, zorder=1)
        for a in self.arms:
            p = self.corr[a]
            self.ax.plot(p[:, 0], p[:, 1], p[:, 2], **_l(STYLE[a]), alpha=0.20,
                         zorder=1)
            _shadow(self.ax, p, self.lim, STYLE[a]["color"], alpha=0.14)
        _shadow(self.ax, self.sep, self.lim, FIST_3D["color"], alpha=0.14)
        self.ax.plot([0], [0], [0], "+", ms=11, mew=1.4, color=INK_MUTED)
        self.ax.text(0, 0, 0, "  commit (CA offer)", fontsize=6.2,
                     color=INK_MUTED)
        _dress(self.ax, elev, azim)

    def _artists(self):
        A = {}
        A["fist_trail"], = self.ax.plot([], [], [], lw=3.4, alpha=0.95,
                                        color=FIST_3D["color"])
        A["fist_head"], = self.ax.plot([], [], [], "o", ms=9, mew=0,
                                       color=FIST_3D["color"])
        for a in self.arms:
            c = STYLE[a]["color"]
            A[f"{a}_trail"], = self.ax.plot([], [], [], lw=2.4, alpha=0.9,
                                            color=c)
            A[f"{a}_head"], = self.ax.plot([], [], [], "o", ms=7, mew=0,
                                           color=c)
            # the live residual: what the human still has to close, right now
            A[f"{a}_link"], = self.ax.plot([], [], [], lw=1.0, ls=":",
                                           alpha=0.85, color=c)
        self.art = A

    def _chrome(self):
        t = self.t
        self.title = self.fig.suptitle("", fontsize=9.5, color=INK, x=0.035,
                                       ha="left", y=0.975)
        trimmed = ("" if self.j0 == 0 else
                   f"   ·   trimmed {self.ta[self.j0] - self.ta[0]:.1f} s of "
                   f"CA hold before OA onset (use --full to keep it)")
        rate = ("real time (1x)" if abs(self.speed - 1.0) < 1e-9
                else f"{self.speed:g}x REAL TIME — not the interaction's speed")
        self.fig.text(0.035, 0.935,
                      f"cell {t.rec['cell']}   ·   d "
                      f"{t.rec['d_realized_mm']:.0f} mm   ·   δ "
                      f"{[round(v) for v in t.rec['delta_vec_mm']]} mm   ·   "
                      f"speed cue {t.rec['speed_cue']}   ·   LOSO fold: "
                      f"{t.subject} held out", fontsize=7, color=INK_2,
                      ha="left")
        self.fig.text(0.035, 0.913,
                      f"playback {rate}   ·   trail {TRAIL_S * 1e3:.0f} ms   "
                      f"·   dotted = the residual the human must close"
                      f"{trimmed}", fontsize=7, color=INK_2, ha="left")
        _legend3d(self.fig, self.arms, loc="upper right", ncol=1,
                  bbox_to_anchor=(0.985, 0.90))
        footer(self.fig, extra=(
            "runs on the contact-INCLUSIVE arrival grid and stops at contact  "
            "·  nothing post-contact exists in the artifact  ·  axes isotropic"))
        if self.interactive:
            self.fig.text(0.035, 0.045,
                          "DRAG to rotate   ·   scroll/right-drag to zoom   ·   "
                          "space play/pause   ·   ← → step   ·   r restart   "
                          "·   1-4 toggle arms", fontsize=7, color=INK_MUTED,
                          ha="left")
        self.fig.subplots_adjust(left=-0.05, right=0.90, top=0.945,
                                 bottom=0.105)

    # ----------------------------------------------------------------- update
    def update(self, frame: int):
        i = int(self.idx[frame % len(self.idx)])
        self.k = frame % len(self.idx)
        lo = int(np.searchsorted(self.ta, self.ta[i] - TRAIL_S))

        s = self.sep
        self.art["fist_trail"].set_data(s[lo:i + 1, 0], s[lo:i + 1, 1])
        self.art["fist_trail"].set_3d_properties(s[lo:i + 1, 2])
        self.art["fist_head"].set_data([s[i, 0]], [s[i, 1]])
        self.art["fist_head"].set_3d_properties([s[i, 2]])

        for a in self.arms:
            on, p = self.visible[a], self.corr[a]
            xs, ys, zs = ((p[lo:i + 1, 0], p[lo:i + 1, 1], p[lo:i + 1, 2])
                          if on else ([], [], []))
            self.art[f"{a}_trail"].set_data(xs, ys)
            self.art[f"{a}_trail"].set_3d_properties(zs)
            self.art[f"{a}_head"].set_data([p[i, 0]] if on else [],
                                           [p[i, 1]] if on else [])
            self.art[f"{a}_head"].set_3d_properties([p[i, 2]] if on else [])
            lk = self.art[f"{a}_link"]
            lk.set_data(([s[i, 0], p[i, 0]], [s[i, 1], p[i, 1]]) if on
                        else ([], []))
            lk.set_3d_properties([s[i, 2], p[i, 2]] if on else [])

        if self.rock:
            # A ROCK, not a spin.  A monotone orbit large enough to give useful
            # parallax also passes through angles where an axis points at the
            # camera and the whole scene collapses to a sliver — measured at
            # 75 deg, which is well inside the arc a spin would need.  A
            # sinusoidal rock never leaves the readable region, and it does not
            # depend on take duration (1-22 s here).
            frac = self.k / max(len(self.idx) - 1, 1)
            self.ax.view_init(elev=self.ax.elev,
                              azim=self.azim0
                                   + self.rock * np.sin(2 * np.pi * frac))

        phase = "hold" if self.ta[i] < self.t.ca_launch_s else "approach"
        self.title.set_text(
            f"{self.t.name}   ·   t = {self.ta[i]:5.2f} s ({phase})   ·   "
            f"|sep| {np.linalg.norm(self.sep[i]):5.0f} mm   ·   "
            + "   ".join(f"{SHORT[a]} gap {self.gap[a][i]:.0f} mm"
                         for a in self.arms if self.visible[a]))
        return list(self.art.values())

    # ------------------------------------------------------------ interactive
    @property
    def interval_ms(self) -> float:
        """Wall-clock ms per frame that makes playback the interaction's speed."""
        return 1000.0 * self.dt * self.stride / max(self.speed, 1e-6)

    def show(self):
        from matplotlib.animation import FuncAnimation

        def on_key(ev):
            if ev.key == " ":
                self.playing = not self.playing
            elif ev.key in ("right", "left"):
                self.playing = False
                self.update(self.k + (1 if ev.key == "right" else -1))
                self.fig.canvas.draw_idle()
            elif ev.key == "r":
                self.k, self.playing = 0, True
            elif ev.key in tuple("123456")[:len(self.arms)]:
                a = self.arms[int(ev.key) - 1]
                self.visible[a] = not self.visible[a]
                self.update(self.k)
                self.fig.canvas.draw_idle()

        self.fig.canvas.mpl_connect("key_press_event", on_key)

        def step(_):
            if self.playing:
                self.update(self.k + 1)
            return list(self.art.values())

        # blit=False so the user's own rotation is not fighting a cached
        # background — dragging is the point of this figure.
        self.anim = FuncAnimation(self.fig, step, interval=self.interval_ms,
                                  blit=False, cache_frame_data=False)
        self.plt.show()


def show(take: D.Take, arms=SCENE_ARMS, which: str = "Y", stride: int = 2,
         speed: float = 1.0, full: bool = False, elev=ELEV, azim=AZIM):
    """Open a rotatable window playing at the interaction's own speed."""
    plt = _pyplot(interactive=True)
    Playback3D(take, plt, arms, which, stride, speed, full, interactive=True,
               elev=elev, azim=azim).show()


def save(take: D.Take, path, arms=SCENE_ARMS, which: str = "Y",
         stride: int = 2, speed: float = 1.0, full: bool = False,
         rock: float = 18.0, elev=ELEV, azim=AZIM) -> Path:
    """Export playback to ``.gif`` / ``.html``.

    **An export cannot be dragged**, so the camera rocks +/-``rock`` degrees
    across the clip: a saved file at one fixed angle re-introduces exactly the
    depth ambiguity the 3-D view exists to remove.  Pass ``rock=0`` for a fixed
    camera.  Frame rate is set so the file plays at ``speed`` x real time.
    """
    from matplotlib.animation import FuncAnimation, HTMLWriter, PillowWriter

    plt = _pyplot(interactive=False)
    pb = Playback3D(take, plt, arms, which, stride, speed, full,
                    interactive=False, rock=rock, elev=elev,
                    azim=azim)
    anim = FuncAnimation(pb.fig, pb.update, frames=len(pb.idx), blit=False)
    path = Path(path)
    fps = max(1.0, 1000.0 / pb.interval_ms)
    writer = (PillowWriter(fps=fps) if path.suffix == ".gif"
              else HTMLWriter(fps=fps, embed_frames=True))
    anim.save(str(path), writer=writer)
    plt.close(pb.fig)
    return path
