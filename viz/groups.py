"""Stage 2 — grouped / subregion figures over the design matrix.

Small multiples, one panel per level, arms overlaid inside a panel.  The
groupings are the corpus's own coverage instruments, not arbitrary slices.

Three rules, all earned, all enforced in code rather than remembered
---------------------------------------------------------------------
1. **Axis limits are SHARED across panels.**  Per-panel autoscaling is the
   fastest way to make a ladder look flat: every level fills its own axes and
   the very effect the ladder exists to measure is scaled away.  Every figure
   here computes one set of limits over all levels and applies it everywhere.
2. **``n`` is printed in every panel.**  D2_02 never recorded ``up 100`` or
   ``left_up 99``, so the vertical/oblique ladder is **not level-complete within
   that subject** and any per-subject statistic on it is unbalanced on that fold.
   A panel that does not say how many takes it holds invites reading a level of
   three as if it were a level of ten.
3. **δ is confounded with bearing BY DESIGN** (D2-7 #1).  Lateral δ is both the
   accommodation perturbation and the coverage instrument that replaced the
   retired azimuth stands, so "the map degrades at wide bearing" and "the map
   degrades under large displacement" are **not separable on this corpus**.  Every
   δ-grouped figure carries that sentence.  The strongest supporting number is
   the δ = 0 control: ten takes at sd 1.7°, i.e. essentially *all* realized
   bearing spread is robot-generated.
"""

from __future__ import annotations

from collections import OrderedDict

import numpy as np

from viz import data as D

# The lateral ladder as recorded: six signed levels, ten takes each, plus the
# Z-cell δ = 0 reference.  δ_x is 0.0 mm on every take of the corpus, so `d` and
# δ are independent regressors here — the along-bearing collinearity that
# affects pre-2026-08-10 bags is absent.
DELTA_LAT_LEVELS = (-140.0, -90.0, -40.0, 0.0, 40.0, 90.0, 140.0)

NOTE_DELTA = ("δ is CONFOUNDED WITH BEARING by design (D2-7 #1): lateral δ is "
              "both the perturbation and the coverage instrument that replaced "
              "the retired azimuth grid. 'degrades at wide bearing' and "
              "'degrades under large displacement' are NOT separable here.")
NOTE_LEVELS = ("D2_02 never recorded `up 100` / `left_up 99`, so the "
               "vertical/oblique ladder is not level-complete within that "
               "subject; the LATERAL ladder is unaffected.")
NOTE_CELLN = ("cell N holds speed at `natural` on purpose — balancing speed "
              "across its 10 takes would confound it with `d`. N is the clean "
              "`d`-response; S and H carry the speed span. Do not pool them.")
NOTE_P = ("the P cell is 6 takes per subject / 30 corpus-wide — thin, but "
          "stratified within every subject and interleaved. Expect a direction "
          "and an interval, not a tight coefficient.")


def _order(d: dict) -> "OrderedDict":
    return OrderedDict(sorted(d.items(), key=lambda kv: kv[0]))


# --------------------------------------------------------------------------- #
# groupings — each returns OrderedDict[label -> list[Take]] plus a note        #
# --------------------------------------------------------------------------- #
def by_delta_lateral(takes=None) -> tuple:
    """The lateral δ ladder — **the corpus's only coverage instrument**.

    Two decisions that are easy to get wrong and both change what the figure
    says:

    * **Levels are ordered NUMERICALLY, not by label.**  Sorting the strings puts
      ``δy +0`` first and scatters the signs, which destroys the one property a
      ladder figure exists to show — monotone response across a signed axis.
    * **The δ = 0 level is the Z CELL, not "every take with δ = 0".**  192 of the
      290 takes carry δ = 0 (all of S, N, H, P and Z), so the unrestricted
      version puts a 192-take grab-bag of *different conditions* beside 10-take
      levels and calls it the reference.  Z is the **designed** reference —
      δ = 0, distributed at session order 0/17/37/57 so it doubles as the
      within-session drift check — and it is the only honest comparison level.
    """
    takes = takes or D.load_all()
    g = {lvl: [] for lvl in DELTA_LAT_LEVELS}
    for t in takes:
        dx, dy, dz = t.rec["delta_vec_mm"]
        if abs(dx) > 1e-9 or abs(dz) > 1e-9:
            continue                      # lateral ladder only, not oblique
        dy = float(dy)
        if dy == 0.0 and t.rec["cell"] != "Z":
            continue                      # the reference is the Z cell, not "any δ=0"
        if dy in g:
            g[dy].append(t)
    return (OrderedDict((f"δy {k:+.0f} mm" + (" (Z ref)" if k == 0 else ""),
                         g[k]) for k in DELTA_LAT_LEVELS if g[k]),
            NOTE_DELTA + "  " + NOTE_LEVELS)


def by_d(takes=None) -> tuple:
    """The back-off ladder, from cell N — the map's primary input axis.

    Restricted to cell N deliberately: it is the only cell that holds speed at
    ``natural``, so it is the **clean ``d``-response**.  Pooling S and H in would
    confound `d` with the speed span.
    """
    takes = takes or D.load_all()
    g = {}
    for t in takes:
        if t.rec["cell"] != "N":
            continue
        g.setdefault(round(t.rec["d_realized_mm"]), []).append(t)
    return (_order({f"d {k:.0f} mm": v for k, v in g.items()}), NOTE_CELLN)


def by_standoff(takes=None) -> tuple:
    """The stance probe (cell P) — the derived commit's central prediction.

    D1 measured **141.5 mm of correction change per 231 mm of stance shift**
    under a preset commit.  Under a derived commit that should largely cancel;
    §46 measured it falling to 36.9 mm, with lateral cancellation essentially
    perfect (0.2 mm) and the residual confined to the reach axis.
    """
    takes = takes or D.load_all()
    order = {"near": 0, "nominal": 1, "far": 2}
    g = {}
    for t in takes:
        if t.rec["cell"] != "P":
            continue
        g.setdefault(t.rec["standoff_level"], []).append(t)
    return (OrderedDict(sorted(
        ((f"standoff {k}", v) for k, v in g.items()),
        key=lambda kv: order.get(kv[0].split()[-1], 9))), NOTE_P)


def by_speed(takes=None) -> tuple:
    """The velocity channel — cells S and H, which carry the speed span."""
    takes = takes or D.load_all()
    order = {"slow": 0, "natural": 1, "fast": 2}
    g = {}
    for t in takes:
        if t.rec["cell"] not in ("S", "H"):
            continue
        g.setdefault(t.rec["speed_cue"], []).append(t)
    return (OrderedDict(sorted(
        ((f"speed {k}", v) for k, v in g.items()),
        key=lambda kv: order.get(kv[0].split()[-1], 9))),
        "cells S and H only — cell N holds speed at `natural` by design")


def by_subject(takes=None) -> tuple:
    """The LOSO view — each panel is a body the model had never seen."""
    takes = takes or D.load_all()
    g = {}
    for t in takes:
        g.setdefault(t.subject, []).append(t)
    return (_order(g),
            "each panel is a HELD-OUT body (leave-one-subject-out). D2_05 is on "
            "a DIFFERENT commit rule (α_equiv 0.6339, not 0.7128) and must be "
            "excluded or conditioned on wherever commit placement is treated as "
            "a corpus constant.")


def by_hesitation(takes=None) -> tuple:
    """The H cell — hold/go, which **failed its frozen bar** (§63).

    Drawn because it failed, not despite it: the demonstration's own
    differentiation ratio is 0.592 against a ≤0.5 bar, and the *genuine*
    sustained hesitations (≥250 ms) show none at all.  Only 11 of 30 takes carry
    an instrument, because under CA-led capture a pause before launch is
    absorbed by the hold already in progress.
    """
    takes = takes or D.load_all()
    g = {}
    for t in takes:
        if t.rec["cell"] != "H":
            continue
        g.setdefault(t.rec["hesitation_cue"] or "none", []).append(t)
    return (_order({f"hesitation {k}": v for k, v in g.items()}),
            "FAILED its frozen ≤0.5 bar (§63): demo ratio 0.592 against a "
            "calibrated null of 1.060, and the genuine sustained hesitations "
            "show no differentiation at all.")


GROUPINGS = dict(delta=by_delta_lateral, d=by_d, standoff=by_standoff,
                 speed=by_speed, subject=by_subject, hesitation=by_hesitation)

TITLE = dict(
    delta="lateral δ ladder — the corpus's coverage instrument",
    d="back-off `d` ladder (cell N — speed held natural)",
    standoff="stance probe (cell P) — does standoff cancel?",
    speed="speed cue (cells S + H)",
    subject="leave-one-subject-out — each panel is an unseen body",
    hesitation="hesitation cue point (cell H)")


def level_report(groups: "OrderedDict") -> str:
    """Per-level completeness across subjects, as a one-line string.

    Not decoration: a level present in four subjects and absent in the fifth is
    unbalanced on that fold, and the figure should say so rather than let a
    reader assume balance.
    """
    bits = []
    for lbl, ts in groups.items():
        subs = sorted({t.subject for t in ts})
        bits.append(f"{lbl}: n={len(ts)} over {len(subs)}/5 subjects")
    return "   ·   ".join(bits)
