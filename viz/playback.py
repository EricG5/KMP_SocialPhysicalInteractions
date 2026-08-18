"""Stage 4 — a single paired take, played back.

Reuses the Stage-1 panels as a **static backdrop** and overlays animated artists
on top: where the take goes is drawn once, where we are *now* moves.  That is
both the fast way to animate in matplotlib and the honest one — the full path
stays visible, so a frame is never mistaken for the whole trajectory.

What playback shows that a static figure cannot
------------------------------------------------
**When** the arm launches relative to the fist's approach, and whether the motion
looks like something a person could close the last few centimetres against.  That
is the track-A acceptance bar — *"good enough that the human's own loop closes the
residual"* — and §78 says it outranks decimal places when the offline numbers are
comparable.  It is also the cheapest available pre-check on the §71 jerk question
before anything runs on hardware.

Export formats, and why there is no MP4
----------------------------------------
``ffmpeg`` is **not installed** in this workspace; the available matplotlib
writers are ``pillow`` (GIF) and ``html``.  Both are supported here and neither
needs anything extra.  Installing ffmpeg is the only thing between this and MP4.

Everything runs off the gated Stage-0 artifact.  **Nothing is fitted** — the same
rule as the rest of ``viz``.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from viz import data as D
from viz import panels as P
from viz.style import ARMS, GRID, INK, INK_2, INK_MUTED, SHORT, STYLE, footer

TRAIL_S = 0.20            # ghost trail length, so velocity is visible without a
                          # second panel
DEFAULT_STRIDE = 2        # the arrival grid is 60 Hz -> 30 fps == real time
PLAY_ARMS = ("demo", "kmp_gated", "knn", "dist")


def _pyplot(interactive: bool):
    """Import pyplot with the right backend.

    ``viz.figures`` locks Agg at import time, which is correct for batch
    rendering and fatal for an interactive window, so the backend is forced here
    rather than assumed.  ``force=True`` is needed because the CLI may already
    have imported ``figures``.
    """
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


class Playback:
    """Four panels, a time cursor, and a moving head per arm.

    Frames run on the **arrival grid** (contact-inclusive), so playback ends at
    the moment the two parties meet rather than one sample short of it.
    """

    def __init__(self, take: D.Take, plt, arms=PLAY_ARMS, which: str = "Y",
                 stride: int = DEFAULT_STRIDE, interactive: bool = False):
        self.t, self.arms, self.which = take, list(arms), which
        self.plt = plt
        self.interactive = interactive
        self.idx = np.arange(0, len(take.t("a")), stride)
        if self.idx[-1] != len(take.t("a")) - 1:
            self.idx = np.append(self.idx, len(take.t("a")) - 1)
        self.k = 0
        self.playing = True
        self.visible = {a: True for a in self.arms}

        self.fig = plt.figure(figsize=(13.6, 8.6))
        gs = self.fig.add_gridspec(
            2, 2, hspace=0.42, wspace=0.24, left=0.06, right=0.985,
            top=0.885, bottom=0.20 if interactive else 0.155)
        self.ax_path = self.fig.add_subplot(gs[0, 0])
        self.ax_cp = self.fig.add_subplot(gs[0, 1])
        self.ax_gap = self.fig.add_subplot(gs[1, 0])
        self.ax_disp = self.fig.add_subplot(gs[1, 1])

        self._backdrop()
        self._artists()
        self._chrome()

    # ------------------------------------------------------------------ setup
    def _backdrop(self):
        """The Stage-1 panels, dimmed — the full take, drawn once."""
        t = self.t
        P.panel_path(self.ax_path, t, self.arms, inset=False)
        P.panel_gap(self.ax_gap, t, self.arms)
        P.panel_displacement(self.ax_disp, t, self.arms)
        for ax in (self.ax_path, self.ax_gap, self.ax_disp):
            for ln in ax.get_lines():
                ln.set_alpha(0.22)

        # The contact plane is an at-an-instant scatter in Stage 1; under
        # playback the LIVE error traces a path through it, which is the
        # panel that most repays animating — the convergence is the interaction.
        bar = D.alignment_bar(self.which)
        disp = D.contact_dispersion(t.subject)
        th = np.linspace(0, 2 * np.pi, 256)
        self.ax_cp.fill(disp * np.cos(th), disp * np.sin(th), color=GRID,
                        alpha=0.55, lw=0, zorder=0)
        self.ax_cp.plot(bar * np.cos(th), bar * np.sin(th), color=INK_MUTED,
                        lw=0.9, ls="--", zorder=1)
        self.ax_cp.axhline(0, color=INK_MUTED, lw=0.5, zorder=0)
        self.ax_cp.axvline(0, color=INK_MUTED, lw=0.5, zorder=0)
        lim = bar * 2.4
        self.ax_cp.set_xlim(-lim, lim)
        self.ax_cp.set_ylim(-lim, lim)
        self.ax_cp.set_aspect("equal", adjustable="box")
        self.ax_cp.set_xlabel(f"lateral miss (mm)   ·   ring = demo p90 "
                              f"{bar:.0f} mm   ·   shaded = dispersion "
                              f"{disp:.0f} mm")
        self.ax_cp.set_ylabel("vertical miss (mm)")
        self.ax_cp.set_title("B · live miss in the contact plane "
                             "(converging = meeting)")
        self.ax_path.set_title("A · commit-frame path (fist and EE, ONE scale)")

    def _artists(self):
        """Everything that moves.  Created once, updated per frame."""
        t, A = self.t, {}
        # fist head + trail on the path panel
        A["fist_trail"], = self.ax_path.plot([], [], lw=2.4, alpha=0.55,
                                             color=STYLE["fist"]["color"])
        A["fist_head"], = self.ax_path.plot([], [], "o", ms=7, mew=0,
                                            color=STYLE["fist"]["color"])
        for a in self.arms:
            c = STYLE[a]["color"]
            A[f"{a}_trail"], = self.ax_path.plot([], [], lw=2.2, alpha=0.8,
                                                 color=c)
            A[f"{a}_head"], = self.ax_path.plot([], [], "o", ms=6, mew=0,
                                                color=c)
            A[f"{a}_cp"], = self.ax_cp.plot([], [], lw=1.6, alpha=0.85, color=c)
            A[f"{a}_cph"], = self.ax_cp.plot([], [], "o", ms=7, mew=0, color=c)
            A[f"{a}_gap"], = self.ax_gap.plot([], [], lw=1.8, color=c)
            A[f"{a}_disp"], = self.ax_disp.plot([], [], lw=1.8, color=c)
        A["cursor_gap"] = self.ax_gap.axvline(t.t("a")[0], color=INK, lw=0.9)
        A["cursor_disp"] = self.ax_disp.axvline(t.t("a")[0], color=INK, lw=0.9)
        self.art = A

        # precompute the per-arm streams once; playback must not recompute
        # geometry per frame (and must never fit anything)
        self.sep = np.asarray(t.sep("a")) * 1e3
        self.corr = {a: np.asarray(t.corr(a, "a")) * 1e3 for a in self.arms}
        self.gap = {a: t.gap(a) for a in self.arms}
        self.dispn = {a: np.linalg.norm(self.corr[a], axis=1)
                      for a in self.arms}
        self.cp = {}
        for a in self.arms:
            _, lat, vert = t.err_components(a, self.which)
            self.cp[a] = (lat, vert)
        self.ta = t.t("a")

    def _chrome(self):
        t = self.t
        self.title = self.fig.suptitle("", fontsize=9.5, color=INK, y=0.972,
                                       x=0.06, ha="left")
        self.fig.text(0.06, 0.925,
                      f"cell {t.rec['cell']}   ·   d "
                      f"{t.rec['d_realized_mm']:.0f} mm   ·   δ "
                      f"{[round(v) for v in t.rec['delta_vec_mm']]} mm   ·   "
                      f"speed {t.rec['speed_cue']}   ·   LOSO fold: "
                      f"{t.subject} held out   ·   trail = last "
                      f"{TRAIL_S * 1e3:.0f} ms",
                      fontsize=7, color=INK_2, ha="left")
        footer(self.fig, extra=(
            "playback runs on the contact-INCLUSIVE arrival grid and stops at "
            "contact  ·  nothing post-contact exists in the artifact  ·  "
            "backdrop = the whole take, dimmed"))
        if self.interactive:
            self.fig.text(0.06, 0.045,
                          "space play/pause   ·   ← → step   ·   r restart   "
                          "·   1-4 toggle arms   ·   drag the slider to scrub",
                          fontsize=7, color=INK_MUTED, ha="left")

    # ----------------------------------------------------------------- update
    def update(self, frame: int):
        i = int(self.idx[frame % len(self.idx)])
        self.k = frame % len(self.idx)
        t0 = self.ta[i] - TRAIL_S
        lo = int(np.searchsorted(self.ta, t0))

        self.art["fist_trail"].set_data(self.sep[lo:i + 1, 0],
                                        self.sep[lo:i + 1, 2])
        self.art["fist_head"].set_data([self.sep[i, 0]], [self.sep[i, 2]])
        for a in self.arms:
            on = self.visible[a]
            c, g, dn = self.corr[a], self.gap[a], self.dispn[a]
            lat, vert = self.cp[a]
            self.art[f"{a}_trail"].set_data(c[lo:i + 1, 0] if on else [],
                                            c[lo:i + 1, 2] if on else [])
            self.art[f"{a}_head"].set_data([c[i, 0]] if on else [],
                                           [c[i, 2]] if on else [])
            self.art[f"{a}_cp"].set_data(lat[lo:i + 1] if on else [],
                                         vert[lo:i + 1] if on else [])
            self.art[f"{a}_cph"].set_data([lat[i]] if on else [],
                                          [vert[i]] if on else [])
            self.art[f"{a}_gap"].set_data(self.ta[:i + 1] if on else [],
                                          g[:i + 1] if on else [])
            self.art[f"{a}_disp"].set_data(self.ta[:i + 1] if on else [],
                                           dn[:i + 1] if on else [])
        self.art["cursor_gap"].set_xdata([self.ta[i], self.ta[i]])
        self.art["cursor_disp"].set_xdata([self.ta[i], self.ta[i]])

        phase = ("hold" if self.ta[i] < self.t.ca_launch_s else "approach")
        self.title.set_text(
            f"{self.t.name}   ·   t = {self.ta[i]:5.2f} s ({phase})   ·   "
            f"|sep| {np.linalg.norm(self.sep[i]):5.0f} mm   ·   "
            + "   ".join(f"{SHORT[a]} gap {self.gap[a][i]:.0f}"
                         for a in self.arms if self.visible[a]))
        return list(self.art.values())

    # ------------------------------------------------------------ interactive
    def show(self):
        from matplotlib.widgets import Slider
        from matplotlib.animation import FuncAnimation

        ax_sl = self.fig.add_axes([0.30, 0.095, 0.42, 0.02])
        self.slider = Slider(ax_sl, "frame", 0, len(self.idx) - 1, valinit=0,
                             valstep=1, color=INK_2)
        self.slider.label.set_size(7)
        self.slider.valtext.set_size(7)

        def on_slide(v):
            self.playing = False
            self.update(int(v))
            self.fig.canvas.draw_idle()

        self.slider.on_changed(on_slide)

        def on_key(ev):
            if ev.key == " ":
                self.playing = not self.playing
            elif ev.key in ("right", "left"):
                self.playing = False
                self.slider.set_val((self.k + (1 if ev.key == "right" else -1))
                                    % len(self.idx))
            elif ev.key == "r":
                self.slider.set_val(0)
                self.playing = True
            elif ev.key in tuple("123456")[:len(self.arms)]:
                a = self.arms[int(ev.key) - 1]
                self.visible[a] = not self.visible[a]
                self.update(self.k)
                self.fig.canvas.draw_idle()

        self.fig.canvas.mpl_connect("key_press_event", on_key)

        def step(_):
            if self.playing:
                self.slider.eventson = False
                self.slider.set_val((self.k + 1) % len(self.idx))
                self.slider.eventson = True
                self.update(self.k)
            return list(self.art.values())

        self.anim = FuncAnimation(self.fig, step, interval=1000 / 30,
                                  blit=False, cache_frame_data=False)
        self.plt.show()


def save(take: D.Take, path, arms=PLAY_ARMS, which: str = "Y",
         stride: int = DEFAULT_STRIDE, fps: int = 30) -> Path:
    """Export a playback to ``.gif`` (pillow) or ``.html`` (HTMLWriter).

    No MP4 path: ``ffmpeg`` is not installed here.  At ``stride=2`` on the 60 Hz
    arrival grid, 30 fps is **real time**.
    """
    from matplotlib.animation import FuncAnimation, HTMLWriter, PillowWriter

    plt = _pyplot(interactive=False)
    pb = Playback(take, plt, arms, which, stride, interactive=False)
    anim = FuncAnimation(pb.fig, pb.update, frames=len(pb.idx), blit=False)
    path = Path(path)
    writer = (PillowWriter(fps=fps) if path.suffix == ".gif"
              else HTMLWriter(fps=fps, embed_frames=True))
    anim.save(str(path), writer=writer)
    plt.close(pb.fig)
    return path


def show(take: D.Take, arms=PLAY_ARMS, which: str = "Y",
         stride: int = DEFAULT_STRIDE):
    """Open an interactive window."""
    plt = _pyplot(interactive=True)
    Playback(take, plt, arms, which, stride, interactive=True).show()
