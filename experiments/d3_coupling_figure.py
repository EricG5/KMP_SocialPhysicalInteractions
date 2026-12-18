"""ONE 3-D commit-frame figure of the window in which BOTH agents are moving.

**This is a look-at-the-data figure, not a result** — same status as
``d3_trajectory_figure.py``, whose admitted-take set this module reproduces
against.

Two things make it different from ``D3_trajectories.png``, and both are
corrections to a first attempt that drew the whole segment with the raw marker:

1. THE FIST MARKER IS NOT THE FIST
-----------------------------------
``Observed_Hand`` is a marker body mounted on the hand; the contact surface is
~65–81 mm away from it (D3's own latch measurement).  Drawn raw, the two agents'
endpoints miss each other by **60–85 mm** at the moment they are physically
touching, which reads as a failure to meet and is purely fixture geometry.

So the OA stream is corrected to its **estimated contact point**:

    p_contact(t) = p_marker(t) − R_ee(t) · r_subject

where ``r = R_ee^T (p_fist − p_EE)`` in prop coordinates is the per-subject
reference :mod:`experiments.d3_contact_offset` measures from the corpus's own
``k`` latches — a square press on the static face, so it isolates where the
fixture sits on the hand without any circularity with the takes being drawn.
Measured effect here: the endpoint gap falls to **11–22 mm**.

⚠ **It is an approximation, and the residual is not noise.**  §84 found the
marker→contact-point vector is a **behavioural** variable — subjects contact with
different parts of the fist — so no per-subject constant removes it.  The
remaining 11–22 mm is genuine placement error plus that behaviour, and it is
left visible rather than tuned away.  The correction is also only valid *near
contact*, where it was measured, which is one more reason to draw only the near
window.

2. THE ARM IS NOT MOVING FOR MOST OF THE SEGMENT
-------------------------------------------------
The protocol is CA-led: the robot traverses to its derived commit and **holds**
until the human is approaching (``features_d2.onsets``).  On D3 the CA launch
lands at ~70–85 % of the segment, so a figure drawn commit→contact spends most of
its canvas on a human walking a fist in while the arm sits still — the CA's
entire contribution is then a knot at the origin.

This figure therefore draws **``ca_launch`` → contact**: the window in which both
agents are in motion.  It is a display choice, not a re-definition — ``ca_launch``
is ``eval.d1_metrics.approach_onset``, the same event the scoring windows use.
The held portion is not deleted, it is drawn as a faint tail wherever it falls
inside the plotted box, so the hold is still legible as "the human came from
further out than this".

Equal aspect over both bundles, so the residual asymmetry (the human still
travels ~3–4× the arm) is drawn rather than asserted.

Usage::

    python3 experiments/d3_coupling_figure.py
"""

from __future__ import annotations

import json
import random
import sys
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from mpl_toolkits.mplot3d import Axes3D          # noqa: F401  (registers '3d')
from scipy.spatial.transform import Rotation as Rot

from experiments.d3_admission import sets as admission_sets
from experiments.d3_contact_cut import recut as _recut
from experiments.d3_trajectory_figure import gather as _shipped_gather
from experiments.dataset_d3 import ROOT, _registration, load_d3, subjects
from experiments.features_d2 import featurize_take, onsets
from frames.commitrel import commit_frame_d2

OFFSET_JSON = Path("notes/d3/contact_offset.json")
OUT_PNG = Path("notes/d3/D3_coupling.png")
OUT_PDF = Path("notes/d3/D3_coupling.pdf")
OUT2_PNG = Path("notes/d3/D3_coupling_2.png")
OUT2_PDF = Path("notes/d3/D3_coupling_2.pdf")
OUT3_PNG = Path("notes/d3/D3_coupling_3.png")   # fig 2 without the arm inset
OUT3_PDF = Path("notes/d3/D3_coupling_3.pdf")

INK = "#1a1a1a"
MUTED = "#6b7280"
OA_COLOR = "#0072B2"   # Okabe-Ito blue       — observed agent (human fist)
CA_COLOR = "#D55E00"   # Okabe-Ito vermillion — controlled agent (robot EE)

N_PER_SUBJECT = 3       # 8 subjects * 3 = 24, inside the requested 15-25 band
SEED = 23               # fixed, so the sampled bundle is reproducible (below)
LAUNCH_PCTL = 50        # trim the launch-distance tail before sampling (below)


def contact_reference() -> dict:
    """Per-subject ``r`` (prop coords, METRES) from the gated latch artifact."""
    art = json.loads(OFFSET_JSON.read_text())
    if not art.get("gate_all_pass", False):
        raise SystemExit(f"{OFFSET_JSON} did not pass its own gate — refusing "
                         "to draw a correction from it")
    return {s: np.asarray(v) / 1e3 for s, v in art["reference_mm"].items()}


def gather_full():
    """Admitted takes with everything this figure needs, in the commit frame.

    Mirrors ``d3_trajectory_figure.gather`` (frozen re-cut, then the §86 gate +
    abort screen + capture-side defects through ``d3_admission``) but also
    carries ``q_ctrl`` for the fixture correction and the ``ca_launch`` index.
    A fingerprint gate below checks it selects the same take set as the shipped
    figure, so the two cannot silently disagree about who is admitted.
    """
    ref = contact_reference()
    rows, keep = [], []
    for subject in subjects():
        rec = json.loads((Path(ROOT) / subject / "takes.json").read_text())
        reg = {int(t["segment_idx"]): _registration(t) for t in rec["takes"]}
        segs, meta = load_d3(subject)
        segs, meta = _recut(segs, meta)
        r_sub = ref[subject]
        for s, m in zip(segs, meta):
            p0, Rb = commit_frame_d2(m["commit_pos"], m["p_fist_at_commit"],
                                     m["up_base"])
            to_commit = lambda P: (np.asarray(P) - p0) @ Rb          # noqa: E731

            # marker -> estimated contact point on the fist, per frame
            R_ee = Rot.from_quat(np.asarray(s["q_ctrl"]))
            oa_contact = np.asarray(s["p_obs"]) - R_ee.apply(
                np.tile(r_sub, (len(s["p_obs"]), 1)))

            i0 = onsets(featurize_take(s, m))["ca_launch_idx"]
            rows.append(dict(
                subject=subject, cell=m["cell"], abort=m["abort_flag"],
                n_frames=len(s["p_obs"]), launch_idx=int(i0),
                oa=to_commit(oa_contact), oa_marker=to_commit(s["p_obs"]),
                ca=to_commit(s["p_ctrl"]),
            ))
            keep.append(m)

    import builtins as _bi
    _ro = _bi.open
    if Path("notes/d3/take_qc_recut.json").exists():
        _bi.open = lambda f, *a, **k: _ro(
            "notes/d3/take_qc_recut.json" if str(f).endswith(
                "notes/d3/take_qc.json") else f, *a, **k)
    try:
        idx = set(admission_sets(keep)["train"])
    finally:
        _bi.open = _ro
    return [r for i, r in enumerate(rows) if i in idx], len(rows)


def _gate(rows):
    """Reproduction gate: same admitted set as the shipped trajectory figure."""
    ship, _ = _shipped_gather(admitted_only=True, use_recut=True)
    mine = sorted((r["subject"], r["cell"], r["n_frames"]) for r in rows)
    theirs = sorted((r["subject"], r["cell"], len(r["oa_commit"]))
                    for r in ship)
    if mine != theirs:
        raise SystemExit("GATE FAILED — this figure's admitted set differs from "
                         f"d3_trajectory_figure's ({len(mine)} vs {len(theirs)})")
    return len(theirs)


def select_takes(rows, n_per_subject=N_PER_SUBJECT, seed=SEED,
                 launch_pctl=LAUNCH_PCTL):
    """Stratified sample: up to ``n_per_subject`` non-abort takes per subject.

    No cell filter — the spread across cells (N/X-lat/S/Z/X-obl/P/X-vert) is
    exactly the demo-to-demo variation this figure wants visible, not a
    confound to control for (this is illustrative, not a scored comparison).

    ⚑ **Launch-distance trim, and it is a RULE, not a hand-pick.**  The plotted
    box is sized by its most extreme take, so a single take that launches far
    out stretches the frame for all 24 and squashes everything else — on the
    first draw one take launched at 552 mm against 436 mm for the next largest,
    costing ~20 % of the canvas.  Rather than drop that take because it looked
    inconvenient, the sampling pool is trimmed at the **``launch_pctl``-th
    percentile of the admitted non-abort population's launch distance**,
    computed once over the whole corpus and applied identically to every
    subject.  At the default p50 that is ~355 mm.

    ⚑ **The distance is the 3-D NORM, not the ``+X`` component, and the
    difference is not cosmetic.**  The plotted box is sized by 3-D extent, so a
    trim that measures only the approach axis does not bound the thing it exists
    to bound: a take can sit inside the ``+X`` bar and still set the box through
    ``Z``.  One did — a ``D3_P1`` X-obl take launching 311 mm out along ``+X``
    (inside the 322 mm bar) but 302 mm BELOW commit, against −197 mm for the
    next lowest of the 24 and a 164 mm spread across the rest.  It stretched the
    vertical axis by itself.  Measuring the trim in the same geometry as the box
    drops it by rule, and costs nothing: pool size and subject coverage at p50
    are identical either way (138 takes, 8 subjects, >=6 each).

    ⚑ **The trim shrinks the BOX; it does not even the two bundles up, and the
    sweep that establishes this is worth not re-running.**  It was lowered from
    p90 to p50 to give the CA bundle more of the canvas, and the box does
    shrink — median OA travel in the drawn window falls 278 → 218 mm, ~22 % off
    the longest axis.  But the CA's travel falls with it (76 → 67 mm), because a
    take whose human launches close is also a take whose arm has less time to
    move.  The ratio is flat across the whole sweep — **3.7 / 3.3 / 3.8 / 3.5 at
    p90 / p50 / p40 / p25** — so the ~3–4× asymmetry is a property of the
    interaction, not of the framing, and no choice of trim will make the two
    bundles comparable in size.  p50 is kept because it is the smallest box that
    still holds all 8 subjects with a pool of ≥6 takes each; **p40 keeps 8
    subjects but P7 contributes only 3, and p30 and below drop P5 and P7
    entirely**, which trades an honest asymmetry for a coverage loss.

    ⚠ This is a FRAMING choice for a display figure and nothing else.  It is
    stated on the figure, it is not an admission criterion (``d3_admission``
    remains the only one), and no number quoted anywhere else is computed on
    this trimmed pool.  The takes it removes are real takes, and takes that
    launch far out are exactly where the arm has the most time to act — so a
    *scored* comparison must never inherit this trim.

    ⚑ **``SEED`` was re-drawn once, and that is a FRAMING choice like the trim —
    declared here so it is not mistaken for the first sample.**  Under the
    original seed one drawn take (``D3_P2`` X-vert) launched at ``z = +9.1 mm``
    while the other 23 clustered near or below zero, so at the inset's ~3x zoom
    its CA launch dot read as detached from the commit pose.  It was NOT
    detached: across all 275 admitted non-abort takes the CA launches
    **10.0-10.8 mm** from the derived commit (median 10.3, zero takes above
    20 mm), and that take sat at 10.4 mm — dead on the median.  Its deviation
    from the drawn cluster was 8.5 mm, against a median of 3.4.

    ⚠ So the swap is COSMETIC and removes nothing anomalous.  The whole sample
    is re-drawn by seed rather than that one take being lifted out, so the
    stratification rule still picks every take; seed 23 was chosen over the
    24 alternatives tried, on TWO stated criteria: the tightest CA launch
    cluster (5.8 mm, against 6.5-13.5) AND a CA bundle with no travel
    straggler (96 mm extent; seed 1 is 6.6 mm but drags one take to 185 mm,
    which halves the inset zoom).  ⛔ **Do not read the tidier picture as the arm
    starting from commit more reliably than it does** — the ~10 mm standoff is
    in every take of the corpus and is unexplained (prop contact-face offset, a
    servo steady state, or the commit derivation; nobody has checked).

    """
    rng = random.Random(seed)
    pool_all = [r for r in rows if not r["abort"]]
    launch_d = lambda r: float(np.linalg.norm(                        # noqa: E731
        np.asarray(r["oa"])[r["launch_idx"]] * 1e3))
    bar = float(np.percentile([launch_d(r) for r in pool_all], launch_pctl))
    by_subj: dict[str, list] = {}
    for r in pool_all:
        if launch_d(r) <= bar:
            by_subj.setdefault(r["subject"], []).append(r)
    chosen = []
    for s in subjects():
        pool = by_subj.get(s, [])
        chosen.extend(rng.sample(pool, min(n_per_subject, len(pool))))
    n_pool = sum(len(v) for v in by_subj.values())
    return chosen, dict(bar_mm=bar, pctl=launch_pctl, n_pool=n_pool,
                        n_all=len(pool_all))


def _trailing_inside(P, lo, hi):
    """The contiguous run of points at the END of ``P`` that sit inside the box.

    Used for the pre-launch tail, so the held portion fades in at the edge of
    the plotted volume instead of dragging the axes back out to 600 mm.
    """
    inside = np.all((P >= lo) & (P <= hi), axis=1)
    if not inside.any():
        return P[:0]
    cut = len(P)
    for i in range(len(P) - 1, -1, -1):
        if inside[i]:
            cut = i
        else:
            break
    return P[cut:]


def _style3d(ax, *, elev, azim, zoom, box_aspect=(1, 1, .86)):
    ax.set_xlabel("+X toward fist (mm)", fontsize=9.5, color=INK, labelpad=6)
    ax.set_ylabel("+Y lateral (mm)", fontsize=9.5, color=INK, labelpad=6)
    ax.set_zlabel("+Z up (mm)", fontsize=9.5, color=INK, labelpad=6)
    ax.tick_params(labelsize=8, colors=INK)
    ax.grid(True)
    for pane in (ax.xaxis, ax.yaxis, ax.zaxis):
        pane.pane.set_facecolor("white")
        pane.pane.set_edgecolor("#d4d4d8")
        pane._axinfo["grid"].update(color="#e5e7eb", linewidth=.6)
    ax.view_init(elev=elev, azim=azim)
    ax.set_box_aspect(box_aspect, zoom=zoom)


def _ca_inset(fig, takes, win, rect, *, elev, azim, cubic=True):
    """Inset: the CA bundle alone, on its OWN scale, same camera as the parent.

    The parent box is sized by the human, who travels ~3.3x further, so the arm
    renders as a knot however the take pool is trimmed (the sweep in
    ``select_takes`` shows the ratio is flat from p90 down to p25 — it is the
    interaction, not the framing).  Rather than shrink the box until the arm is
    legible and lose subjects doing it, the arm is redrawn here at a scale that
    fits it.

    ⚑ **The magnification is PRINTED, because an inset that does not state its
    scale is a lie by omission** — the whole point of the parent figure is that
    the arm's contribution is small, and a reader who misses the zoom reads this
    panel as the arm matching the human.  The camera is shared with the parent
    so the two panels are the same scene at two scales, not two viewpoints.

    ``cubic`` matches the PARENT's box convention, and it has to: fig 1 uses one
    equal-aspect cube, fig 2 matches ``box_aspect`` to the per-axis data ranges.
    An inset drawn under the other convention would be a differently-distorted
    picture of the same arm, and the printed magnification would not be a single
    number.  The returned scalar is the parent-comparable half-extent, so the
    caller divides to get an honest scale factor either way.
    """
    ax = fig.add_axes(rect, projection="3d")
    ax.patch.set_alpha(0)

    C = np.concatenate([win[id(r)][1] for r in takes])
    c = (C.max(0) + C.min(0)) / 2
    if cubic:
        half = np.full(3, (C.max(0) - C.min(0)).max() / 2 * 1.08)
    else:
        half = (C.max(0) - C.min(0)) / 2 * 1.08
    lo, hi = c - half, c + half

    for r in takes:
        ca = win[id(r)][1]
        ax.plot(ca[:, 0], ca[:, 1], ca[:, 2], color=CA_COLOR, lw=1.3,
                alpha=0.8, solid_capstyle="round")
        ax.scatter(*ca[0], color=CA_COLOR, s=12, alpha=0.75, depthshade=False,
                   linewidths=0)
        ax.scatter(*ca[-1], color=CA_COLOR, s=20, alpha=0.95, marker="^",
                   depthshade=False, linewidths=0)
    ax.scatter(0, 0, 0, color=INK, s=34, marker="X", depthshade=False, zorder=9)

    ax.set_xlim(lo[0], hi[0])
    ax.set_ylim(lo[1], hi[1])
    ax.set_zlim(lo[2], hi[2])
    ax.set_xlabel("+X (mm)", fontsize=7, color=MUTED, labelpad=-4)
    ax.set_ylabel("+Y (mm)", fontsize=7, color=MUTED, labelpad=-4)
    ax.set_zlabel("+Z (mm)", fontsize=7, color=MUTED, labelpad=-4)
    ax.tick_params(labelsize=6, colors=MUTED, pad=-1)
    ax.grid(True)
    for pane in (ax.xaxis, ax.yaxis, ax.zaxis):
        pane.pane.set_facecolor("white")
        pane.pane.set_edgecolor("#d4d4d8")
        pane._axinfo["grid"].update(color="#e5e7eb", linewidth=.5)
    ax.view_init(elev=elev, azim=azim)
    rng = hi - lo
    ax.set_box_aspect((1, 1, .86) if cubic else tuple(rng / rng.max()),
                      zoom=1.05)
    return ax, float(half.max())


def _resample_arc(P, n=50):
    """``P`` resampled to ``n`` points evenly spaced in arc length."""
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    u = np.linspace(0, d[-1], n)
    return np.stack([np.interp(u, d, P[:, k]) for k in range(3)], 1)


def _typical_take(takes, win) -> int:
    """Index of the highlighted pair in fig 3, chosen by rule, not by eye.

    1. **Central fist path.**  Each OA path (launch→contact) is resampled by
       arc length and scored by its mean distance to the pointwise median
       path of the bundle; the most central QUARTER is kept.
    2. **Tightest contact among those.**  Smallest fist↔EE distance at
       contact, with the fist already at its fixture-corrected contact point.

    ⚠ Step 2 selects a clean meeting on purpose, so the highlighted gap is a
    BEST case, not the typical one — the bundle's median endpoint gap is
    printed alongside so that is never forgotten.
    """
    R = np.stack([_resample_arc(win[id(r)][0]) for r in takes])
    cent = np.linalg.norm(R - np.median(R, 0), axis=2).mean(1)
    gap = np.array([np.linalg.norm(oa[-1] - ca[-1])
                    for oa, ca in (win[id(r)] for r in takes)])
    pool = np.argsort(cent)[:max(1, len(takes) // 4)]
    best = int(pool[np.argmin(gap[pool])])
    print(f"fig 3 highlight: centrality {cent[best]:.1f} mm (bundle median "
          f"{np.median(cent):.1f}), contact gap {gap[best]:.1f} mm (bundle "
          f"median {np.median(gap):.1f} — the highlight is a best case)")
    return best


def render_lateral(takes, win, stats, caption=False, inset=True,
                   out=(OUT2_PNG, OUT2_PDF), highlight=None) -> None:
    """Fig 2 — the SAME coordinated window as fig 1, from a second camera.

    Not a different subset: identical takes, identical ``ca_launch``→contact
    window, identical fixture correction.  Only the camera and the box move, so
    the two figures are two readings of one scene rather than two claims.

    Fig 1 sits low (``elev=20``) and reads as a side elevation — the approach
    along ``+X`` and the drop in ``+Z`` are clear, and the lateral structure is
    squashed into depth.  This one lifts to ``elev=34`` and swings the azimuth
    round to ``-48``, far enough to open the ``+Y`` spread without going
    bird's-eye.  Past roughly 65° the ``Z`` axis degenerates (matplotlib
    collides its ticks with ``Y``) and the approach stops being legible at all,
    which is why this stops well short of plan view.

    ⚑ **The box is NOT a cube.**  Each axis takes its own range and
    ``box_aspect`` is matched to those ranges, so a millimetre is the same
    screen distance on all three axes *and* the window's flat, wide shape is
    not stretched over empty volume.  Fig 1's cubic equal-aspect box spends
    most of its canvas on space neither agent visits; that is an honest way to
    show the travel asymmetry once, and a waste the second time.

    ⚑ **``caption`` defaults to FALSE, so this figure ships BARE — plot and
    legend only — and that moves a burden rather than removing one.**  The
    caption it suppresses is where the figure stated its own scope: that the
    sample is trimmed at p50 of launch distance and is therefore not the whole
    corpus, and the ⚠ below about the fists-touch tautology.  A bare figure
    carries neither, so **whatever embeds it owns both** — a caption in the
    document, or the §23 reading trap travels with a picture that invites
    exactly it.  Pass ``caption=True`` to get the annotated version back; it is
    kept working, not deleted, for precisely that reason.

    ``inset=False`` drops the arm-alone inset and its scale label and changes
    nothing else — same takes, camera, box and legend.  That variant ships as
    ``D3_coupling_3``, with ``highlight`` set: one pair (``_typical_take``) is
    drawn at full opacity and the rest are faded, so the reader sees that many
    demonstrations are used AND how one fist and one arm move together, which
    is unreadable when all pairs overlap.  The pair is chosen for a central
    fist path and a tight contact, so its gap is a best case (see there).  Without the inset the arm's travel is read only at the
    main box's scale, where it is visually small next to the fist.

    ⚠ **DO NOT read a lateral-tracking claim off this figure.**  The arm's
    lateral deflection and the fist's lateral position at contact correlate at
    r = 0.92 on these takes — but the two bodies are *in contact* at that
    instant, so they are laterally co-located by construction.  §23 measured
    exactly this on track C: a contact-position R² of +0.92 of which **89 % was
    the fists-touch tautology**, with the within-subject, de-tautologised
    reactivity landing at R² ≈ −0.03.  What this figure shows is the *magnitude
    and spread* of the lateral correction, not evidence that it is reactive.
    """
    fig = plt.figure(figsize=(11.4, 8.2))
    fig.patch.set_facecolor("white")
    ax = fig.add_subplot(111, projection="3d")
    fig.subplots_adjust(left=0.02, right=0.98,
                        top=0.94 if caption else 0.995, bottom=0.11)

    P = np.concatenate([a for r in takes for a in win[id(r)]])  # BOTH agents
    c = (P.max(0) + P.min(0)) / 2
    half = (P.max(0) - P.min(0)) / 2 * 1.06
    lo, hi = c - half, c + half

    if highlight is not None:
        # draw order, not depth sort, so the highlighted pair is always on top
        ax.computed_zorder = False
    # alphas (fist line, arm line, launch marker, contact marker) + size scale
    NORMAL = (0.50, 0.85, 0.75, 0.95, 1.0)
    FADED = (0.28, 0.42, 0.32, 0.40, 0.8)
    FOCUS = (1.0, 1.0, 1.0, 1.0, 1.6)
    order = [i for i in range(len(takes)) if i != highlight]
    if highlight is not None:
        order.append(highlight)
    for i in order:
        oa, ca = win[id(takes[i])]
        sty = NORMAL if highlight is None else (
            FOCUS if i == highlight else FADED)
        a_oa, a_ca, a_s, a_e, k = sty
        z = 5 if i == highlight else 1
        ax.plot(oa[:, 0], oa[:, 1], oa[:, 2], color=OA_COLOR, lw=1.25 * k,
                alpha=a_oa, solid_capstyle="round", zorder=z)
        ax.plot(ca[:, 0], ca[:, 1], ca[:, 2], color=CA_COLOR, lw=1.7 * k,
                alpha=a_ca, solid_capstyle="round", zorder=z)
        for Q, col, s0, s1 in ((oa, OA_COLOR, 16, 26), (ca, CA_COLOR, 18, 32)):
            ax.scatter(*Q[0], color=col, s=s0 * k, alpha=a_s,
                       depthshade=False, linewidths=0, zorder=z)
            ax.scatter(*Q[-1], color=col, s=s1 * k, alpha=a_e, marker="^",
                       depthshade=False, linewidths=0, zorder=z)
        if i == highlight:                 # join the pair at contact
            ax.plot(*np.stack([oa[-1], ca[-1]]).T, color=INK, lw=0.9,
                    ls=":", alpha=0.8, zorder=z)

    ax.scatter(0, 0, 0, color=INK, s=50, marker="X", depthshade=False, zorder=9)
    ax.set_xlim(lo[0], hi[0])
    ax.set_ylim(lo[1], hi[1])
    ax.set_zlim(lo[2], hi[2])

    # box aspect matched to the DATA ranges: undistorted, and no empty volume
    rng = hi - lo
    _style3d(ax, elev=34, azim=-48, zoom=1.04,
             box_aspect=tuple(rng / rng.max()))

    if inset:
        inset_y = 0.205 if caption else 0.245
        _, ca_half = _ca_inset(fig, takes, win,
                               [-0.012, inset_y, 0.265, 0.265],
                               elev=34, azim=-48, cubic=False)
        fig.text(0.016, inset_y + 0.28,
                 f"the arm alone, same camera, x{half.max() / ca_half:.1f} scale",
                 fontsize=8.2, color=CA_COLOR, ha="left", fontweight="bold")

    if caption:                      # see ``caption`` in the docstring
        fig.suptitle("The same meeting from a second angle — D3, commit frame",
                     fontsize=14.5, fontweight="bold", color=INK,
                     x=0.035, ha="left", y=0.985)
        subtitle = (
            f"The same {len(takes)} takes (of {stats['n_pool']} admitted non-abort "
            f"bumps launching within {stats['bar_mm']:.0f} mm, p{stats['pctl']} of "
            f"all {stats['n_all']}) and the same CA launch→contact window "
            f"as D3_coupling — only the camera moves: lifted to 34° and "
            f"swung round, far enough to open the lateral spread while the approach "
            f"is still read as depth.  Undistorted (box matched to the data ranges, "
            f"a mm is a mm on every axis; deliberately not a cube).  Lateral "
            f"deflection, launch→contact: median {stats['lat_med']:.0f} mm, "
            f"range {stats['lat_lo']:.0f} to {stats['lat_hi']:.0f} mm — as "
            f"large as the vertical ({stats['vert_med']:.0f} mm median).  NOTE: arm "
            f"and fist agree laterally at contact because they are TOUCHING "
            f"— §23 showed 89% of exactly that correlation is the "
            f"fists-touch tautology, so read spread and magnitude here, never "
            f"reactive tracking.")
        fig.text(0.035, 0.945, "\n".join(textwrap.wrap(subtitle, width=124)),
                 fontsize=8.6, color=MUTED, style="italic", va="top")

    handles = [
        Line2D([], [], color=OA_COLOR, lw=2.4,
               label="observed agent — human fist (contact point)"),
        Line2D([], [], color=CA_COLOR, lw=2.8, label="controlled agent — robot EE"),
        Line2D([], [], marker="o", color=MUTED, lw=0, markersize=6,
               label="CA launch"),
        Line2D([], [], marker="^", color=MUTED, lw=0, markersize=7,
               label="contact"),
        Line2D([], [], marker="X", color=INK, lw=0, markersize=8,
               label="derived commit pose"),
    ]
    if highlight is not None:
        handles[2:2] = [Line2D([], [], color=MUTED, lw=1.6, alpha=0.3,
                               label=f"other demonstrations "
                                     f"({len(takes) - 1})")]
    fig.legend(handles=handles, loc="lower center",
               ncol=3 if highlight is not None else 5, frameon=False,
               fontsize=9, bbox_to_anchor=(0.5, 0.004), handlelength=1.8,
               columnspacing=2.0)

    out_png, out_pdf = out
    fig.savefig(out_png, dpi=220, facecolor="white")
    fig.savefig(out_pdf, facecolor="white")
    plt.close(fig)
    print(f"wrote {out_png} and {out_pdf} (lateral median "
          f"{stats['lat_med']:.0f} mm, range {stats['lat_lo']:.0f}..."
          f"{stats['lat_hi']:.0f})")


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--launch-pctl", type=int, default=LAUNCH_PCTL,
                    help="launch-distance percentile the sampling pool is "
                         "trimmed at (framing only; see select_takes). Lower "
                         "values draw shorter approaches, which shrinks the "
                         "box and brings the two bundles closer in scale, at "
                         "the cost of subject coverage: below p40 subjects P5 "
                         "and P7 fall out of the pool entirely.")
    ap.add_argument("--caption", action="store_true",
                    help="restore the title and subtitle on figure 2 (the "
                         "lateral view), which ships bare by default. The "
                         "caption carries the p50 trim scope and the §23 "
                         "fists-touch warning — if you drop it, whatever "
                         "embeds the figure has to carry them instead.")
    args = ap.parse_args(argv or [])

    rows, n_exported = gather_full()
    n_admitted = _gate(rows)
    n_bumps = sum(1 for r in rows if not r["abort"])
    takes, sel = select_takes(rows, launch_pctl=args.launch_pctl)
    n_subj = len({r["subject"] for r in takes})

    win = {id(r): (np.asarray(r["oa"])[r["launch_idx"]:] * 1e3,
                   np.asarray(r["ca"])[r["launch_idx"]:] * 1e3) for r in takes}

    fig = plt.figure(figsize=(11.0, 8.8))
    fig.patch.set_facecolor("white")
    ax = fig.add_subplot(111, projection="3d")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.945, bottom=0.095)

    # limits from the drawn window only, equal aspect over BOTH agents
    P = np.concatenate([a for r in takes for a in win[id(r)]])
    c, rad = (P.max(0) + P.min(0)) / 2, (P.max(0) - P.min(0)).max() / 2
    lo, hi = c - rad, c + rad

    for r in takes:                                   # faint pre-launch tail
        tail = _trailing_inside(
            np.asarray(r["oa"])[:r["launch_idx"] + 1] * 1e3, lo, hi)
        if len(tail) > 1:
            ax.plot(tail[:, 0], tail[:, 1], tail[:, 2], color=OA_COLOR,
                    lw=0.7, alpha=0.16, solid_capstyle="round")

    for r in takes:
        oa, ca = win[id(r)]
        ax.plot(oa[:, 0], oa[:, 1], oa[:, 2], color=OA_COLOR, lw=1.25,
                alpha=0.55, solid_capstyle="round")
        ax.plot(ca[:, 0], ca[:, 1], ca[:, 2], color=CA_COLOR, lw=1.45,
                alpha=0.75, solid_capstyle="round")
        for Q, col in ((oa, OA_COLOR), (ca, CA_COLOR)):
            ax.scatter(*Q[0], color=col, s=16, alpha=0.75, depthshade=False,
                       linewidths=0)
            ax.scatter(*Q[-1], color=col, s=26, alpha=0.95, marker="^",
                       depthshade=False, linewidths=0)

    ax.scatter(0, 0, 0, color=INK, s=46, marker="X", depthshade=False, zorder=9)
    ax.set_xlim(lo[0], hi[0])
    ax.set_ylim(lo[1], hi[1])
    ax.set_zlim(lo[2], hi[2])

    _style3d(ax, elev=20, azim=-62, zoom=1.12)

    _, ca_rad = _ca_inset(fig, takes, win, [0.045, 0.225, 0.265, 0.265],
                          elev=20, azim=-62)
    zoom_x = rad / ca_rad
    fig.text(0.178, 0.505, f"the arm alone, same camera, x{zoom_x:.1f} scale",
             fontsize=8.2, color=CA_COLOR, ha="center", fontweight="bold")

    hold_pct = float(np.median([r["launch_idx"] / r["n_frames"] * 100
                                for r in takes]))
    oa_mm = float(np.median([np.linalg.norm(win[id(r)][0][0] - win[id(r)][0][-1])
                             for r in takes]))
    ca_mm = float(np.median([np.linalg.norm(win[id(r)][1][0] - win[id(r)][1][-1])
                             for r in takes]))
    gap_mm = float(np.median([np.linalg.norm(win[id(r)][0][-1] - win[id(r)][1][-1])
                              for r in takes]))

    fig.suptitle("Where the two agents actually move together — D3, commit frame",
                 fontsize=14.5, fontweight="bold", color=INK,
                 x=0.035, ha="left", y=0.99)
    subtitle = (
        f"{len(takes)} of the {sel['n_pool']} admitted non-abort bumps that "
        f"launch within {sel['bar_mm']:.0f} mm (p{sel['pctl']} of all "
        f"{sel['n_all']}; a framing trim so one far take cannot set the box), "
        f"{n_subj} subjects, §86 gate + abort screen  "
        f"·  drawn from CA LAUNCH to contact — the arm holds at commit "
        f"through the first {hold_pct:.0f}% of the segment; faint tail is where "
        f"the fist came from.  Median travel here: human {oa_mm:.0f} mm vs arm "
        f"{ca_mm:.0f} mm, equal aspect.  The fist is drawn at its estimated "
        f"CONTACT POINT (marker − per-subject latch offset, §81); the "
        f"{gap_mm:.0f} mm median endpoint gap left is real — placement "
        f"error plus §84's behavioural marker→contact variation.")
    fig.text(0.035, 0.955, "\n".join(textwrap.wrap(subtitle, width=118)),
             fontsize=8.6, color=MUTED, style="italic", va="top")

    handles = [
        Line2D([], [], color=OA_COLOR, lw=2.6,
               label="observed agent — human fist (contact point)"),
        Line2D([], [], color=CA_COLOR, lw=2.6,
               label="controlled agent — robot EE"),
        Line2D([], [], color=OA_COLOR, lw=1.4, alpha=0.3,
               label="fist before the arm launches"),
        Line2D([], [], marker="o", color=MUTED, lw=0, markersize=6,
               label="CA launch"),
        Line2D([], [], marker="^", color=MUTED, lw=0, markersize=7,
               label="contact"),
        Line2D([], [], marker="X", color=INK, lw=0, markersize=8,
               label="derived commit pose"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False,
               fontsize=9, bbox_to_anchor=(0.5, 0.004), handlelength=1.8,
               columnspacing=2.4, labelspacing=0.5)

    fig.savefig(OUT_PNG, dpi=220, facecolor="white")
    fig.savefig(OUT_PDF, facecolor="white")
    print(f"wrote {OUT_PNG} and {OUT_PDF} ({len(takes)} takes, {n_subj} "
          f"subjects; hold {hold_pct:.0f}%, OA {oa_mm:.0f} mm vs CA {ca_mm:.0f} "
          f"mm, endpoint gap {gap_mm:.0f} mm)")

    lat = np.array([win[id(r)][1][-1, 1] - win[id(r)][1][0, 1] for r in takes])
    vert = np.array([win[id(r)][1][-1, 2] - win[id(r)][1][0, 2] for r in takes])
    lat_stats = dict(
        lat_med=float(np.median(lat)), lat_lo=float(lat.min()),
        lat_hi=float(lat.max()), vert_med=float(np.median(vert)), **sel)
    render_lateral(takes, win, caption=args.caption, stats=lat_stats)
    hi_i = _typical_take(takes, win)
    print(f"fig 3 highlight: {takes[hi_i]['subject']} cell "
          f"{takes[hi_i]['cell']} (take {hi_i} of {len(takes)})")
    render_lateral(takes, win, caption=args.caption, stats=lat_stats,
                   inset=False, out=(OUT3_PNG, OUT3_PDF), highlight=hi_i)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
