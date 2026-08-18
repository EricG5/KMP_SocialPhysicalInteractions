"""The six panels of the single-pair figure, each a function of ``(ax, take)``.

Factored this way so the grouped figures (Stage 2) and the playback (Stage 4)
reuse them rather than reimplementing — one definition of "what the gap curve
looks like", not three that can drift.

Every panel draws **only from the prediction artifact**.  Where a scalar was
scored by ``eval.d1_metrics`` / ``eval.d1_arrival`` it is annotated from the
record, so a figure and its own caption cannot disagree.
"""

from __future__ import annotations

import numpy as np

from viz import data as D
from viz.style import ARMS, GRID, INK, INK_2, INK_MUTED, SHORT, STYLE

LAUNCH_TOL_MM = 10.0          # the threshold every metric in this project uses
CREEP_YLIM_MM = 15.0


def _mm(a):
    return np.asarray(a) * 1e3


# --------------------------------------------------------------------------- #
# A — the honesty panel: fist and EE at a COMMON SCALE                         #
# --------------------------------------------------------------------------- #
def panel_path(ax, t: D.Take, arms=ARMS, inset: bool = True):
    """Approach × vertical in the commit frame, fist and EE at one scale.

    **Equal aspect and a shared scale are the point, not a default.**  The fist
    travels 594–657 mm while the EE travels 95–117 mm; drawing them on separate
    autoscaled axes would make the correction look like the dominant motion,
    which is precisely the impression the zero-correction hazard warns against.
    The EE genuinely is a small squiggle near the origin — the inset magnifies
    it and says by how much.
    """
    sep = _mm(t.sep())
    ax.plot(sep[:, 0], sep[:, 2], **STYLE["fist"])
    ax.plot(sep[0, 0], sep[0, 2], "o", ms=4, color=STYLE["fist"]["color"],
            mfc="none")
    for a in arms:
        c = _mm(t.corr(a))
        ax.plot(c[:, 0], c[:, 2], **STYLE[a])
    ax.plot(0, 0, "+", ms=9, color=INK_MUTED, mew=1.2)
    ax.set_aspect("equal", adjustable="datalim")
    ax.set_xlabel("approach axis +X  (mm from commit)")
    ax.set_ylabel("vertical +Z  (mm from commit)")
    ax.set_title("A · commit-frame path, fist and EE at ONE scale")

    if inset:
        c = np.vstack([_mm(t.corr(a)) for a in arms])
        pad = 6.0
        x0, x1 = c[:, 0].min() - pad, c[:, 0].max() + pad
        y0, y1 = c[:, 2].min() - pad, c[:, 2].max() + pad
        axi = ax.inset_axes([0.56, 0.06, 0.42, 0.42])
        for a in arms:
            cc = _mm(t.corr(a))
            axi.plot(cc[:, 0], cc[:, 2], **STYLE[a])
        axi.plot(0, 0, "+", ms=7, color=INK_MUTED, mew=1.0)
        axi.set_xlim(x0, x1)
        axi.set_ylim(y0, y1)
        axi.set_aspect("equal", adjustable="box")
        axi.tick_params(labelsize=5.5)
        span = max(sep[:, 0].max() - sep[:, 0].min(), 1e-6)
        axi.set_title(f"EE only, ×{span / max(x1 - x0, 1e-6):.0f}", fontsize=6,
                      color=INK_2, pad=2)
        ax.indicate_inset_zoom(axi, edgecolor=INK_MUTED, lw=0.6, alpha=0.7)


# --------------------------------------------------------------------------- #
# B — the contact plane: §79's decomposition, drawn                            #
# --------------------------------------------------------------------------- #
def panel_contact_plane(ax, t: D.Take, arms=ARMS, which: str = "Y",
                        bar: float | None = None):
    """Perpendicular miss in the contact plane, at each arm's scored instant.

    This is §79 made visible: *aligned but short* lands inside the ring,
    *misaligned* lands outside it.  The ring is the **demonstration's own p90**
    perpendicular error — successful bumps by definition, so their spread is the
    only non-arbitrary bar available.

    The inner band is the contact-surface dispersion for this subject, and it is
    the metric's noise floor: an alignment difference inside it is not a
    difference.
    """
    bar = D.alignment_bar(which) if bar is None else bar
    disp = D.contact_dispersion(t.subject)

    th = np.linspace(0, 2 * np.pi, 256)
    ax.fill(disp * np.cos(th), disp * np.sin(th), color=GRID, alpha=0.55,
            lw=0, zorder=0)
    ax.plot(bar * np.cos(th), bar * np.sin(th), color=INK_MUTED, lw=0.9,
            ls="--", zorder=1)

    # Labels are placed radially outward from each point, so overlapping arms
    # (they often agree to a millimetre) stay individually readable.
    for a in arms:
        _, lat, vert = t.err_components(a, which)
        k = t.eval_idx(a, which)
        reached = t.rec["alignment"][a][which]["reached"]
        x, y = lat[k], vert[k]
        ax.plot(x, y, marker="o" if reached else "s", ms=7,
                color=STYLE[a]["color"], mfc=STYLE[a]["color"] if reached
                else "none", mew=1.4, zorder=STYLE[a]["zorder"], ls="none")
        r = max(np.hypot(x, y), 1e-6)
        ax.annotate(f"{r:.0f}", (x, y), textcoords="offset points",
                    xytext=(9 * x / r, 9 * y / r), fontsize=6,
                    color=STYLE[a]["color"], ha="center", va="center")

    lim = max(bar * 1.45, max(
        abs(v) for a in arms for arr in t.err_components(a, which)[1:]
        for v in (arr[t.eval_idx(a, which)],)) * 1.25)
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_aspect("equal", adjustable="box")
    ax.axhline(0, color=INK_MUTED, lw=0.6, zorder=0)
    ax.axvline(0, color=INK_MUTED, lw=0.6, zorder=0)
    ax.set_xlabel(f"lateral miss (mm)   ·   ring = demo p90 {bar:.0f} mm "
                  f"(aligned inside)\nshaded = contact-surface dispersion "
                  f"{disp:.0f} mm (noise floor)   ·   ● reached  ■ short")
    ax.set_ylabel("vertical miss (mm)")
    ax.set_title(f"B · contact plane, axis "
                 f"{'base +Y' if which == 'Y' else 'robot→fist'}")


# --------------------------------------------------------------------------- #
# C — the gap curve: arrival, made visible                                     #
# --------------------------------------------------------------------------- #
def panel_gap(ax, t: D.Take, arms=ARMS):
    """``g(t)`` with the contact surface at zero.

    The whole arrival metric is legible here at once: **never-arrives is a curve
    that never reaches the line**, and Δt is the horizontal distance between the
    demonstration's crossing and the model's.  RMSE cannot see either.
    """
    ta = t.t("a")
    j = t.search_idx

    # Curves FIRST, then the shading — `axhspan` participates in autoscaling, so
    # shading the whole negative half-plane before plotting drags the y-limit to
    # the span's own bound and flattens every curve into a line at zero.
    for a in arms:
        ax.plot(ta, t.gap(a), **STYLE[a])
    lo, hi = ax.get_ylim()
    ax.axhspan(lo, 0, color=GRID, alpha=0.45, lw=0, zorder=0)
    ax.axhline(0, color=INK_MUTED, lw=0.9, zorder=1)
    if j > 0:
        ax.axvspan(ta[0], ta[j], color=GRID, alpha=0.45, lw=0, zorder=0)
    ax.set_ylim(lo, hi)
    ax.annotate("contact surface  g = 0", (ta[0], 0),
                textcoords="offset points", xytext=(4, 4), fontsize=5.8,
                color=INK_MUTED, ha="left", va="bottom")

    r = t.rec["arrival"]["demo"]
    g = t.gap("demo")[j:]
    if r["t_star_defined"] and (g <= 0).any():
        k = int(np.argmax(g <= 0))
        ax.axvline(ta[j + k], color=INK, lw=0.8, ls=":", zorder=1)
        ax.annotate("t*", (ta[j + k], hi), textcoords="offset points",
                    xytext=(3, -9), fontsize=6.5, color=INK)

    never = [a for a in arms if t.rec["arrival"][a]["never_arrives"]]
    dt = t.rec["arrival"]["kmp_gated"]["dt_ms"]
    lines = []
    if not r["t_star_defined"]:
        # Not a model failure: the DEMONSTRATION never closes the gap either, so
        # Δt is undefined for every arm and the take is censored corpus-wide.
        lines.append("t* undefined — the demonstration itself never reaches")
        lines.append("the surface; Δt is censored for every arm on this take")
    elif np.isfinite(dt):
        lines.append(f"KMP·gated Δt {dt:+.0f} ms  (±25 ms ceiling)")
    if never:
        lines.append("never reaches g=0:  "
                     + ", ".join(SHORT[a] for a in never))
    ax.annotate("\n".join(lines), xy=(0.03, 0.30), xycoords="axes fraction",
                ha="left", va="top", fontsize=5.8, color=INK_2)
    ax.set_xlabel("time since commit (s)\nleft band = before approach onset, "
                  "not searched")
    ax.set_ylabel("gap  g(t)  (mm)")
    ax.set_title("C · signed gap to the contact surface")


# --------------------------------------------------------------------------- #
# D — displacement vs time: hold, then launch                                  #
# --------------------------------------------------------------------------- #
def panel_displacement(ax, t: D.Take, arms=ARMS):
    """|EE displacement from commit| vs time.

    The model's job on this corpus is **hold, then launch at the right moment**
    — the robot is *supposed* to sit still for most of the segment, so a high
    hold fraction is protocol, not dilution.  Early is a lunge; late is an empty
    meeting; RMSE sees neither.
    """
    tw = t.t()
    ax.axvspan(tw[0], t.ca_launch_s, color=GRID, alpha=0.5, lw=0)
    ax.axhline(LAUNCH_TOL_MM, color=INK_MUTED, lw=0.6, ls=":")

    for a in arms:
        n = np.linalg.norm(_mm(t.corr(a)), axis=1)
        ax.plot(tw, n, **STYLE[a])
        i = t.launch_idx(a)
        if i is not None:
            ax.plot(tw[i], n[i], "|", ms=9, mew=1.6, color=STYLE[a]["color"])

    ax.axvline(t.oa_onset_s, color=INK_2, lw=0.7, ls="-.")
    ax.annotate("OA onset", (t.oa_onset_s, ax.get_ylim()[1]),
                textcoords="offset points", xytext=(3, -9), fontsize=6,
                color=INK_2)
    ax.set_xlabel("time since commit (s)\nshaded = CA hold, which is PROTOCOL\n"
                  "dotted = the 10 mm launch threshold")
    ax.set_ylabel("|EE displacement| (mm)")
    ax.set_title("D · hold, then launch  (ticks = 10 mm crossing)")


# --------------------------------------------------------------------------- #
# E — the creep axis                                                           #
# --------------------------------------------------------------------------- #
def panel_creep(ax, t: D.Take, arms=("demo", "kmp_gated", "kmp_ungated",
                                     "knn", "dist")):
    """The hold window on a 0–15 mm axis — where the creep defect lives.

    The fitted map drifts **1–11 mm through the hold** where the demonstration
    holds within 1.2–2.7 mm.  It is invisible to every RMSE number (the hold's
    true displacement is ~0 and the absolute errors are small) and it reads as
    twitchy on a real arm.  It is only visible on an axis scaled to it, which is
    why this panel exists separately from D.
    """
    tw = t.t()
    m = tw <= t.ca_launch_s
    if m.sum() < 3:
        ax.set_title("E · hold window too short to read")
        ax.set_xticks([])
        ax.set_yticks([])
        return
    for a in arms:
        n = np.linalg.norm(_mm(t.corr(a)), axis=1)
        ax.plot(tw[m], n[m], **STYLE[a])
    ax.axvline(t.oa_onset_s, color=INK_2, lw=0.7, ls="-.")
    ax.set_ylim(0, CREEP_YLIM_MM)
    ax.set_xlim(tw[m][0], tw[m][-1])
    ax.set_xlabel("time since commit (s)   ·   dash-dot = OA onset\n"
                  "window = commit → the DEMONSTRATION's launch\n"
                  "the demo holds within 1.2–2.7 mm (§54); a curve leaving the "
                  "top launched inside the hold")
    ax.set_ylabel("|EE displacement| (mm)")
    ax.set_title("E · hold-phase creep  (0–15 mm axis)")


# --------------------------------------------------------------------------- #
# F — command smoothness                                                       #
# --------------------------------------------------------------------------- #
def jerk_rms(traj_mm: np.ndarray, t: np.ndarray) -> float:
    """RMS jerk of an (N,3) trajectory in mm, on the capture clock.

    Same construction as ``experiments.d2_deployment_readiness.jerk_rms`` (third
    derivative, RMS over the window); restated in mm/s³ for a figure axis.
    """
    if len(t) < 8:
        return float("nan")
    v = np.gradient(traj_mm, t, axis=0)
    a = np.gradient(v, t, axis=0)
    j = np.gradient(a, t, axis=0)
    return float(np.sqrt(np.mean(np.sum(j ** 2, axis=1))))


def panel_smoothness(ax, t: D.Take, arms=("demo", "kmp_gated", "knn", "dist")):
    """Commanded EE speed over the approach window, RMS jerk in the labels.

    **The one panel that draws something no accuracy metric sees.**  A k-NN
    matches the KMP on every accuracy column while being ~15× rougher; the seam
    is justified by fluidity, not accuracy, and the human has to close the last
    few centimetres against whatever this curve does.
    """
    tw = t.t()
    m = t.approach_mask()
    if m.sum() < 8:
        ax.set_title("F · approach window too short to read")
        return
    for a in arms:
        c = _mm(t.corr(a))
        spd = np.linalg.norm(np.gradient(c, tw, axis=0), axis=1)
        jr = jerk_rms(c[m], tw[m])
        st = dict(STYLE[a])
        ax.plot(tw[m], spd[m], **st)
        ax.plot([], [], color=st["color"], ls=st["ls"], lw=st["lw"],
                label=f"{SHORT[a]}  jerk {jr:,.0f}")
    ax.legend(loc="upper left", fontsize=6)
    ax.set_xlabel("time since commit (s)")
    ax.set_ylabel("commanded EE speed (mm/s)")
    ax.set_title("F · command smoothness  (RMS jerk, mm/s³)")


PANELS = dict(path=panel_path, contact=panel_contact_plane, gap=panel_gap,
              displacement=panel_displacement, creep=panel_creep,
              smoothness=panel_smoothness)


# --------------------------------------------------------------------------- #
# Stage 2 — grouped panels (one level per panel, many takes per panel)         #
# --------------------------------------------------------------------------- #
AXIS_NAME = {0: "approach +X", 1: "lateral +Y", 2: "vertical +Z"}
PLANES = dict(xy=(0, 1), xz=(0, 2), yz=(1, 2))


def _group_title(label: str, takes) -> str:
    """``n`` is mandatory; the subject count only when it can vary.

    Level completeness across subjects is the thing worth surfacing (D2_02 is
    missing two vertical/oblique levels).  When the panel IS a subject the count
    is 1 by construction and printing it just adds noise.
    """
    subs = len({t.subject for t in takes})
    tail = "" if subs == 1 and len(takes) > 5 else f"  ·  {subs}/5 subj"
    return f"{label}    n={len(takes)}{tail}"


def group_path_limits(groups, arms, plane: str = "xy", pad: float = 8.0):
    """One set of (xlim, ylim) for EVERY panel of a grouped figure.

    **Not a convenience.**  Per-panel autoscaling makes each level fill its own
    axes, which scales away exactly the between-level difference the ladder
    exists to measure — a δ ladder drawn that way looks flat no matter what the
    model does.
    """
    i, j = PLANES[plane]
    pts = np.vstack([_mm(t.corr(a))[:, [i, j]]
                     for ts in groups.values() for t in ts for a in arms])
    return ((pts[:, 0].min() - pad, pts[:, 0].max() + pad),
            (pts[:, 1].min() - pad, pts[:, 1].max() + pad))


GROUP_ALPHA = {"demo": 0.72}


def panel_group_paths(ax, takes, arms=("demo", "kmp_gated"), plane: str = "xy",
                      lims=None, label: str = "", alpha: float = 0.55):
    """Every take of one level, EE correction paths in the commit frame.

    Individual takes are drawn thin and translucent with a filled endpoint, so
    the panel shows **the spread as well as the tendency** — a mean drawn alone
    would hide whether a level is tight or scattered, and on this corpus the
    spread is the interesting part.
    """
    i, j = PLANES[plane]
    for a in arms:
        st = dict(STYLE[a])
        st["lw"] = max(st["lw"] * 0.55, 0.7)
        al = GROUP_ALPHA.get(a, alpha)
        for t in takes:
            c = _mm(t.corr(a))[:, [i, j]]
            ax.plot(c[:, 0], c[:, 1], alpha=al, **st)
            ax.plot(c[-1, 0], c[-1, 1], "o", ms=2.8, alpha=min(al + 0.25, 1),
                    color=st["color"], mew=0)
    ax.plot(0, 0, "+", ms=8, color=INK_MUTED, mew=1.1, zorder=7)
    if lims:
        ax.set_xlim(*lims[0])
        ax.set_ylim(*lims[1])
    ax.set_aspect("equal", adjustable="box")
    ax.set_title(_group_title(label, takes), fontsize=8)
    ax.set_xlabel(f"{AXIS_NAME[i]} (mm)")
    ax.set_ylabel(f"{AXIS_NAME[j]} (mm)")


def panel_group_contact(ax, takes, arms=("demo", "kmp_gated", "dist"),
                        which: str = "Y", lim: float | None = None,
                        bar: float | None = None, label: str = ""):
    """Every take of one level, scattered in the §79 contact plane.

    Reading: points inside the ring are **aligned** — the human closes the
    residual; points outside are **misaligned**, and no amount of better timing
    recovers them.
    """
    bar = D.alignment_bar(which) if bar is None else bar
    th = np.linspace(0, 2 * np.pi, 256)
    ax.plot(bar * np.cos(th), bar * np.sin(th), color=INK_MUTED, lw=0.9,
            ls="--", zorder=1)
    ax.axhline(0, color=INK_MUTED, lw=0.5, zorder=0)
    ax.axvline(0, color=INK_MUTED, lw=0.5, zorder=0)

    txt = []
    for a in arms:
        xs, ys = [], []
        for t in takes:
            _, lat, vert = t.err_components(a, which)
            k = t.eval_idx(a, which)
            xs.append(lat[k])
            ys.append(vert[k])
        ax.plot(xs, ys, "o", ms=3.4, color=STYLE[a]["color"], alpha=0.75,
                mew=0, ls="none", zorder=STYLE[a]["zorder"])
        out = np.mean(np.hypot(xs, ys) > bar) * 100
        txt.append(f"{SHORT[a]} {out:.0f}%")
    if lim:
        ax.set_xlim(-lim, lim)
        ax.set_ylim(-lim, lim)
    ax.set_aspect("equal", adjustable="box")
    ax.set_title(_group_title(label, takes), fontsize=8)
    ax.set_xlabel("lateral miss (mm)")
    ax.set_ylabel("vertical miss (mm)")
    ax.annotate("outside the ring:  " + "   ".join(txt),
                xy=(0.5, 0.015), xycoords="axes fraction", ha="center",
                va="bottom", fontsize=5.8, color=INK_2)
