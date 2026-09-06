"""Render every D3 take's OA (fist) and CA (EE) trajectory to one PNG + PDF.

**This is a look-at-the-data figure, not a result.**  It answers two questions the
tables cannot: *how uniform are the human approaches*, and *what did the
robot-side coverage structure actually buy*.

Reads ``experiments.dataset_d3.load_corpus`` directly, applies the **FROZEN
combined force+spatial contact cut** (:mod:`experiments.d3_contact_cut`), then
filters through :func:`experiments.d3_admission.sets` against the re-cut QC pool
(``take_qc_recut.json``) — **the single source of truth for who trains and who is
scored** — so what is drawn is exactly the take set the models see.  ``--all``
draws the unfiltered 352 instead, for looking at what the gate removed.

⛔ **The re-cut is not cosmetic here (§127.3).**  Until 2026-09-06 this figure
rendered the RETIRED cut while its interactive companion rendered the frozen one,
so the two disagreed on the thing they exist to show.  The shipped cut is
``argmin ||p_EE - p_hand||``, which lands at the END of the contact dwell — the
marker sits ~64 mm behind the contact face — so most takes carried post-contact
frames (D3_P1: 38 of 44, median 19 frames, up to 80) and the worst endpoint sat
**78 mm** behind its own deepest point.  Those frames are the outward-then-curl
CA endpoints; they are what §127.13's ``no_post_arrival_retreat`` gate exists for.
``--shipped-cut`` restores the old behaviour for comparison ONLY.

Four panels, two frames, deliberately paired:

* **A / B — the ROOM frame** (mocap world, floor ``z = 0``, the human upright).
  What physically happened.  A carries the OA fist, B the CA end-effector on its
  own axis limits — the two travel **~600 mm against ~120 mm**, so drawn on one
  scale the CA is a dot.  That asymmetry is the corpus's central evaluation
  hazard (CLAUDE.md, THE ZERO-CORRECTION HAZARD), and it is visible here.
* **C / D — the COMMIT frame** (``frames.commitrel.commit_frame_d2``: origin at
  the achieved commit, ``+X`` the horizontal robot→fist bearing at commit, ``+Z``
  up).  What the *model* sees.  C is the input space, D the output space.  Spread
  in C is coverage; tightness in C is a tube.

Colour is subject identity, in fixed order, from the Okabe–Ito CVD-safe set —
eight subjects, eight hues, never cycled.

Usage::

    python3 experiments/d3_trajectory_figure.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d import Axes3D          # noqa: F401  (registers '3d')

from experiments.d3_admission import sets as admission_sets
from experiments.d3_contact_cut import recut as _recut
from experiments.dataset_d3 import ROOT, _registration, load_d3, subjects
from frames.commitrel import commit_frame_d2

OUT_PNG = Path("notes/d3/D3_trajectories.png")
OUT_PDF = Path("notes/d3/D3_trajectories.pdf")

INK = "#1a1a1a"
MUTED = "#6b7280"
# Okabe-Ito, fixed order.  Colourblind-safe by construction; the pale yellow of
# the canonical set is replaced by a dark gold that survives on a white surface.
SUBJ_COLOURS = ["#0072B2", "#D55E00", "#009E73", "#CC79A7",
                "#56B4E9", "#8A6D00", "#7C4DBE", "#333333"]


def gather(admitted_only: bool = True, use_recut: bool = True):
    """``rows`` — one dict per take, both frames, plus per-subject bookkeeping.

    With ``admitted_only`` (the default) only the ADMITTED set is returned — the
    §86 gate, the abort screen and the capture-side defect list, applied through
    ``d3_admission``.  Takes the gate rejected are *real takes*, not corruption;
    they are excluded because they are not what the models are fitted on, not
    because they did not happen.
    """
    rows, keep = [], []
    for subject in subjects():
        rec = json.loads((Path(ROOT) / subject / "takes.json").read_text())
        reg = {int(t["segment_idx"]): _registration(t) for t in rec["takes"]}
        segs, meta = load_d3(subject)
        if use_recut:
            segs, meta = _recut(segs, meta)
        for s, m in zip(segs, meta):
            R_bm, t_bm = reg[m["segment_idx"]]
            to_room = lambda P: R_bm.inv().apply(np.asarray(P) - t_bm)   # noqa: E731

            p0, Rb = commit_frame_d2(m["commit_pos"], m["p_fist_at_commit"],
                                     m["up_base"])
            to_commit = lambda P: (np.asarray(P) - p0) @ Rb              # noqa: E731

            rows.append(dict(
                subject=subject, cell=m["cell"], abort=m["abort_flag"],
                oa_room=to_room(s["p_obs"]), ca_room=to_room(s["p_ctrl"]),
                oa_commit=to_commit(s["p_obs"]), ca_commit=to_commit(s["p_ctrl"]),
            ))
            keep.append(m)
    if not admitted_only:
        return rows, len(rows)
    import builtins as _bi
    _ro = _bi.open
    if use_recut and Path("notes/d3/take_qc_recut.json").exists():
        _bi.open = lambda f, *a, **k: _ro(
            "notes/d3/take_qc_recut.json" if str(f).endswith(
                "notes/d3/take_qc.json") else f, *a, **k)
    try:
        idx = set(admission_sets(keep)["train"])
    finally:
        _bi.open = _ro
    return [r for i, r in enumerate(rows) if i in idx], len(rows)


def _draw(ax, rows, key, colours, *, lw, alpha, scale=1.0):
    """Bumps solid, aborts dotted.  An abort is not a bump — cell A takes are a
    held-out safety probe, and drawing them identically would read as scatter in
    the approach when it is a different behaviour."""
    for r in rows:
        P = np.asarray(r[key]) * scale
        c = colours[r["subject"]]
        ax.plot(P[:, 0], P[:, 1], P[:, 2], color=c, alpha=alpha,
                lw=lw * (.8 if r["abort"] else 1.0),
                ls=(0, (1, 2)) if r["abort"] else "-", solid_capstyle="round")
        ax.scatter(*P[0], color=c, s=5, alpha=min(1.0, alpha + .25),
                   depthshade=False, linewidths=0)
        ax.scatter(*P[-1], color=c, s=9, alpha=min(1.0, alpha + .35),
                   marker="^", depthshade=False, linewidths=0)


def _style(ax, title, sub, labels, *, equal_pts=None):
    ax.text2D(-.02, 1.055, title, transform=ax.transAxes, fontsize=11,
              fontweight="bold", color=INK, va="bottom", ha="left")
    ax.text2D(-.02, 1.020, sub, transform=ax.transAxes, fontsize=8.2,
              color=MUTED, style="italic", va="bottom", ha="left")
    ax.set_xlabel(labels[0], fontsize=8.5, color=INK, labelpad=-2)
    ax.set_ylabel(labels[1], fontsize=8.5, color=INK, labelpad=-2)
    ax.set_zlabel(labels[2], fontsize=8.5, color=INK, labelpad=-2)
    ax.tick_params(labelsize=7.5, colors=INK, pad=-1)
    ax.grid(True)
    for pane in (ax.xaxis, ax.yaxis, ax.zaxis):
        pane.pane.set_facecolor("white")
        pane.pane.set_edgecolor("#d4d4d8")
        pane._axinfo["grid"].update(color="#e5e7eb", linewidth=.6)
    ax.view_init(elev=18, azim=-58)
    ax.set_box_aspect((1, 1, .82), zoom=1.18)
    if equal_pts is not None:            # equal aspect, so shape is not distorted
        P = np.concatenate(equal_pts)
        c, r = (P.max(0) + P.min(0)) / 2, (P.max(0) - P.min(0)).max() / 2
        ax.set_xlim(c[0] - r, c[0] + r)
        ax.set_ylim(c[1] - r, c[1] + r)
        ax.set_zlim(c[2] - r, c[2] + r)


def main(argv=None) -> int:
    args = argv or sys.argv[1:]
    admitted = "--all" not in args
    rows, n_total = gather(admitted_only=admitted,
                           use_recut="--shipped-cut" not in args)
    subs = subjects()
    colours = {s: SUBJ_COLOURS[i % len(SUBJ_COLOURS)] for i, s in enumerate(subs)}
    n = len(rows)

    bumps = [r for r in rows if not r["abort"]]
    n_abort = n - len(bumps)
    trav = lambda k: np.median([np.linalg.norm(np.asarray(r[k])[-1]        # noqa: E731
                                               - np.asarray(r[k])[0])
                                for r in bumps]) * 1e3
    oa_mm, ca_mm = trav("oa_room"), trav("ca_room")

    fig = plt.figure(figsize=(14.0, 12.2))
    fig.patch.set_facecolor("white")

    # --- A: room frame, OA fist -------------------------------------------
    ax = fig.add_subplot(2, 2, 1, projection="3d")
    _draw(ax, rows, "oa_room", colours, lw=.55, alpha=.30)
    _style(ax, "A  Observed agent (fist) — room frame",
           f"{n} takes · • start (arm at commit)   ▲ contact",
           ["room X (m)", "room Y (m)", "height (m)"],
           equal_pts=[r["oa_room"] for r in bumps])

    # --- B: room frame, CA end-effector -----------------------------------
    ax = fig.add_subplot(2, 2, 2, projection="3d")
    _draw(ax, rows, "ca_room", colours, lw=.7, alpha=.40)
    _style(ax, "B  Controlled agent (EE) — room frame, OWN SCALE",
           f"same takes, MUCH tighter axes — median travel {ca_mm:.0f} mm "
           f"against the fist's {oa_mm:.0f} mm",
           ["room X (m)", "room Y (m)", "height (m)"],
           equal_pts=[r["ca_room"] for r in bumps])

    # --- C: commit frame, OA fist -----------------------------------------
    ax = fig.add_subplot(2, 2, 3, projection="3d")
    _draw(ax, rows, "oa_commit", colours, lw=.55, alpha=.30, scale=1e3)
    ax.scatter(0, 0, 0, color=INK, s=26, marker="X", depthshade=False, zorder=6)
    _style(ax, "C  Fist in the COMMIT frame — the model's INPUT space",
           "origin = achieved commit (✕) · +X = robot→fist bearing at commit · +Z = up",
           ["+X toward fist (mm)", "+Y lateral (mm)", "+Z up (mm)"],
           equal_pts=[np.asarray(r["oa_commit"]) * 1e3 for r in bumps])

    # --- D: commit frame, CA correction -----------------------------------
    ax = fig.add_subplot(2, 2, 4, projection="3d")
    _draw(ax, rows, "ca_commit", colours, lw=.7, alpha=.40, scale=1e3)
    ax.scatter(0, 0, 0, color=INK, s=26, marker="X", depthshade=False, zorder=6)
    _style(ax, "D  EE in the COMMIT frame — the model's OUTPUT space",
           "the correction the KMP has to produce, relative to where the arm already is",
           ["+X toward fist (mm)", "+Y lateral (mm)", "+Z up (mm)"],
           equal_pts=[np.asarray(r["ca_commit"]) * 1e3 for r in bumps])

    handles = [plt.Line2D([], [], color=colours[s], lw=2.4,
                          label=s.replace("D3_", "").replace("_Session", ""))
               for s in subs]
    handles += [plt.Line2D([], [], color=MUTED, lw=2.0, ls="-", label="bump"),
                plt.Line2D([], [], color=MUTED, lw=2.0, ls=(0, (1, 2)),
                           label=f"abort, hold-confirming (cell A, n={n_abort})"
                           if admitted else f"abort (cell A, n={n_abort})")]
    fig.legend(handles=handles, loc="lower center", ncol=10, frameon=False,
               fontsize=9, bbox_to_anchor=(.5, .012),
               handlelength=1.6, columnspacing=1.8)

    fig.suptitle("D3 corpus — admitted takes, both agents, both frames"
                 if admitted else
                 "D3 corpus — EVERY take (unfiltered), both agents, both frames",
                 fontsize=14, fontweight="bold", color=INK, x=.035, ha="left",
                 y=.988)
    fig.text(.035, .966,
             (f"{n} ADMITTED takes of {n_total} — d3_admission: §86 gate + abort"
              f" screen + capture defects" if admitted else
              f"{n} takes, NO admission filter")
             + "\ncommit→contact segment (contact-exclusive, hold included)"
               " · no model — this is the data, not a result."
               "  Axis limits are set by the non-abort takes.",
             fontsize=8.8, color=MUTED, style="italic", ha="left",
             va="top", linespacing=1.5)
    fig.subplots_adjust(left=.005, right=.995, top=.877, bottom=.05,
                        wspace=.02, hspace=.16)

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PNG, dpi=190, facecolor="white")
    fig.savefig(OUT_PDF, facecolor="white")
    print(f"wrote {OUT_PNG}  ({n} takes)")
    print(f"wrote {OUT_PDF}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
