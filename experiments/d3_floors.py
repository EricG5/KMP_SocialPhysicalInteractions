#!/usr/bin/env python3
"""D3 — THE single live source of measurement FLOORS.

⚑ **WHY THIS MODULE EXISTS (§128.6).**  §127.12 removed one hard-coded measured
constant (`d3_phase_volume`'s `reference_full_volume_delta_pts`) on the rule
*freeze a THRESHOLD, never a MEASUREMENT*.  The sweep that followed it was
incomplete: an AST pass over all 44 `d3_*.py` -- run **twice**, because the first
covered only module-level assignments and *a sweep must assert its own coverage*
(§123.7) -- found **11 more sites** carrying floors measured under the **retired
contact cut**, including one in the very script §127.12 repaired.  Every
"inside the floor" verdict in the re-cut artifacts was being judged against them.

⛔ **THE RULE, in the form that makes it operable.**  Freeze a **threshold** (a
decision: 8 N, 25 mm, k = 2).  Never freeze a **measurement** (an observation:
a spread, a reference delta, a demonstration's own value).  ⚑ **A cross-corpus
measurement from a FROZEN corpus is a threshold in practice** -- which is why the
D2 comparators in `d3_loso.D2_K2` and `d3_prop_face.D2_DEMO_*` are admissible and
stay where they are, while every D3 floor must be read from an artifact.

**RESOLUTION ORDER**, most specific first.  Each floor carries the file it came
from, so an artifact can always say which cut its floors belong to:

  1. ``order_floor_v2_recut.json``    the §128.8 reported set, re-cut
  2. ``order_floor_v2.json``          the same, shipped cut
  3. ``order_dependence_n8_recut.json``  §104's original set, re-cut
  4. ``order_dependence_n8.json``     the same, shipped cut

⛔ **A MISSING FLOOR RAISES.**  It never falls back to a literal and never returns
a default -- a silent default is the defect this module exists to remove.  If a
caller needs a floor nothing has measured, the answer is to measure it, not to
supply a number.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

N = Path("notes/d3")
SOURCES = ("order_floor_v2_recut.json", "order_floor_v2.json",
           "conj_floor_recut.json", "conj_floor.json",
           "order_dependence_n8_recut.json", "order_dependence_n8.json")

# ⚑ ALIASES ARE SPELLING ONLY -- the SAME quantity under a different name in a
# different harness.  ⛔ NEVER map one metric onto another's floor: an early
# draft of this module aliased `arr_face_pts` to `envelope_pct`, which would have
# silently substituted the envelope's floor for the retired conjunction's.  They
# are different metrics with different floors (8.33/16.67 vs 7.50/17.50) and the
# substitution would have been invisible in every output.
ALIAS = {"arr_face_pts": "arr_and_face_pct",
         "arr_face_pts_per_fold": "arr_and_face_pct",
         "arr_face_pooled_pts": "arr_and_face_pct",
         "arr_face_per_fold_pts": "arr_and_face_pct",
         "arrives_and_on_face_pct": "arr_and_face_pct",
         "jerk": "jerk60", "jerk_rms_60hz": "jerk60", "jerk_rms_240hz": "jerk240",
         "v_star_mps": "v_star"}


@lru_cache(maxsize=1)
def _tables() -> list[tuple[str, dict]]:
    out = []
    for s in SOURCES:
        p = N / s
        if p.exists():
            try:
                out.append((s, json.loads(p.read_text())["resolution_floor"]))
            except (KeyError, json.JSONDecodeError):
                continue
    return out


def floor(metric: str, which: str = "max_spread") -> float:
    """The live floor for ``metric``.  ``which`` is 'max_spread' (default, the
    conservative per-fold bar) or 'median_spread' (the pooled bar).

    ⚑ Default is the **max** deliberately: a claim that clears the median but not
    the max may be quoted **pooled and never per fold** (§128.9), and defaulting
    to the looser bar is how that distinction gets lost."""
    key = ALIAS.get(metric, metric)
    for src, tbl in _tables():
        for k in (key, metric):
            if k in tbl and which in tbl[k]:
                return float(tbl[k][which])
    raise KeyError(
        f"no measured floor for {metric!r} in {[s for s, _ in _tables()]} — "
        f"measure it; do NOT supply a literal (§128.6)")


def source(metric: str) -> str:
    """Which artifact supplied this floor.  Record it in every output."""
    key = ALIAS.get(metric, metric)
    for src, tbl in _tables():
        if key in tbl or metric in tbl:
            return src
    raise KeyError(f"no measured floor for {metric!r}")


def floors(*metrics: str, which: str = "max_spread") -> dict:
    """Several at once, with provenance attached — the shape call sites want."""
    d = {m: floor(m, which) for m in metrics}
    d["_source"] = {m: source(m) for m in metrics}
    d["_which"] = which
    return d


if __name__ == "__main__":
    for s, t in _tables():
        print(f"{s}:  {len(t)} metrics")
    print()
    for m in ("place_mm", "place_vert_mm", "along_mm", "jerk60", "jerk240",
              "apex_lead_ms", "backoff_mm", "survival", "v_star",
              "on_face_pct", "envelope_pct", "rmse_approach_mm"):
        try:
            print(f"  {m:<18} median {floor(m,'median_spread'):>9.3f}   "
                  f"max {floor(m):>9.3f}   [{source(m)}]")
        except KeyError as e:
            print(f"  {m:<18} MISSING — {e}")

# ---------------------------------------------------------------------------
# ⛑ CONTROL FLOORS -- the RIGHT instrument for an ORDER-INVARIANT builder.
# ---------------------------------------------------------------------------
# ⛔ §130.4.  `d3_order_floor_v2` ASSERTS `correspondence_gmr_reference` (the
# order-DEPENDENT default), but `d3_knn_k_sweep`, `d3_gap_scale_nested`,
# `d3_gap_feedback_robustness` and `d3_hold_sweep` all run
# `input_sorted_gmr_reference`, whose training-order floor is **0.0000 by
# construction** (measured: `d3_loto_floor`, spread 0.0 on all 11 metrics).
# ⛔ A training-order floor imported from a DIFFERENT estimator is not
# conservative-but-safe; it is a number from another experiment.
#
# ⚑ What the nuisance actually is under that builder: **which takes the model was
# trained on**.  That is a volume-matched CONTROL DRAW spread (§97 / §105.2), read
# peak-to-peak over multiple draws -- never a single draw.
#
#   LOSO volume  -> `knn_k_sweep_recut.json`  controls/spread   (already existed)
#   LOTO volume  -> `loto_control_recut.json` floor[*].spread   (§130.7)
#
# ⚠ SWITCHING FROM `floor()` TO `control()` MOVES THE BAR IN **BOTH**
# DIRECTIONS -- do NOT assume it is conservative:
#     arr^face  16.67 -> 17.50   bar UP    (harder)
#     place      3.599 -> 4.34   bar UP
#     on_face    5.00  -> 12.50  bar UP
#     rmse       8.29  -> 3.39   bar DOWN  (things become MORE resolvable)
#     jerk60    70.28  -> 47.80  bar DOWN
#     v_star     0.0967-> 0.0551 bar DOWN
# ⛔ So every verdict downstream of a switched floor must be RE-READ, not assumed
# to survive.  §129.2 was re-tested explicitly and stands; §129.3's two flips are
# on `arr^face`, whose bar goes UP and whose verdicts were already toward null.

_CONTROL_SOURCES = (
    ("notes/d3/knn_k_sweep_recut.json", ("controls", "spread"), "loso"),
    ("notes/d3/loto_control_recut.json", ("floor",), "loto"),
)

_CONTROL_ALIAS = {
    "arr_face_pts": "arrives_and_on_face_pct",
    "jerk60": "jerk_rms_60hz",
    "jerk240": "jerk_rms_240hz",
    "v_star": "v_star_mps",
    "rmse_approach_mm": "rmse_approach_mm",
    "place_mm": "place_mm",
    "on_face_pct": "on_face_pct",
}


def control(metric: str, volume: str = "loso") -> float:
    """Volume-matched control-draw spread -- the floor for an order-invariant fit.

    ``volume`` is ``"loso"`` (~250 training takes) or ``"loto"`` (~36).
    ⛔ Raises rather than defaulting: a missing control must be measured, not
    guessed (the §128.7 rule that produced `d3_floors` in the first place).
    """
    key = _CONTROL_ALIAS.get(metric, metric)
    for path, where, vol in _CONTROL_SOURCES:
        if vol != volume:
            continue
        p = Path(path)
        if not p.exists():
            continue
        doc = json.loads(p.read_text())
        for k in where:
            doc = doc.get(k, {})
        if key in doc:
            v = doc[key]
            return float(v["spread"] if isinstance(v, dict) else v)
    raise KeyError(
        f"no {volume}-volume control spread for {metric!r} (alias {key!r}). "
        f"Measure it -- do not substitute an order floor from a different "
        f"builder (§130.4).")


def control_source(metric: str, volume: str = "loso") -> str:
    key = _CONTROL_ALIAS.get(metric, metric)
    for path, where, vol in _CONTROL_SOURCES:
        if vol != volume or not Path(path).exists():
            continue
        doc = json.loads(Path(path).read_text())
        for k in where:
            doc = doc.get(k, {})
        if key in doc:
            return Path(path).name
    raise KeyError(metric)

