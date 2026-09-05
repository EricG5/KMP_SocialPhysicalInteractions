#!/usr/bin/env python3
"""D3 W-FT.2 — does the terminal-velocity family move when the cut moves?

PRE-REGISTERED 2026-09-04, after :mod:`experiments.d3_ft_contact` passed its
reproduction gate.  ⛔ SCOPE: D3, DEMONSTRATION arm only, no refit.

THE QUESTION, NARROWLY
======================
``notes/d3/contact_velocity_d3.json`` reports the **demonstration** backing off
>2 mm on **29.7 %** of takes and *retreating* at ``t*`` on **27.8 %**.  W-FT
measured that the shipped cut lands at the END of a contact dwell that is
**>200 ms on 34 %** of admitted bumps, concentrated on P2/P4/P5.  Those two
fractions are suspiciously close.

⚑ If the demonstration's "back-off" is the post-contact dwell, then it is an
artifact of WHERE THE SEGMENT IS CUT, not a property of the demonstration — and
every arm is scored against a reference instant that sits after the bump.

WHY THE DEMONSTRATION IS THE RIGHT ARM TO TEST FIRST (§86)
==========================================================
It is **not fitted**, so it cannot absorb the change through a refit.  Movement
in the demonstration's row is therefore *pure instrument movement*, exactly as
§86 used the demonstration to price a filtered test set.  The model arms need
refits and are deliberately NOT touched here.

FROZEN BEFORE RUNNING
=====================
* Everything about the metric is imported from the shipped scripts and NOT
  re-implemented: ``sc_index``, ``_slope_series``, ``_at``, ``QUOTE_W``,
  ``STALL_EPS``, and the scoring population (``d3_admission`` ``score``, bumps
  only — which is the shipped ``n = 320``).
* **The axis is held FIXED** at the shipped ``t*`` (``prop +z`` from
  ``q_ctrl[-1]``) in the primary arm, so the comparison isolates the INSTANT.
  A secondary arm re-derives the axis at ``t_FT`` and is reported alongside; if
  the two disagree the axis is doing work and that must be visible.
* ⚑ REPRODUCTION GATE: the shipped-cut arm must reproduce
  ``contact_velocity_d3.json``'s demo row — ``v_star`` 0.145, ``v_peak`` 0.2416,
  ``backoff_over_2mm`` 29.7 %, ``retreating`` 27.8 %, ``stalled`` 3.4 %,
  ``net_travel`` 85.23 mm — to the published precision.  A FAIL means this is a
  different measurement and its delta means nothing.
* The **take-44 family** (session-final cell Z, dwell up to 32 s) is reported
  SEPARATELY, never pooled — a 32 s dwell is a different fault from a 350 ms one.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as R

sys.path.insert(0, str(Path(__file__).resolve().parent))

from experiments.d2_arrival import sc_index                       # noqa: E402
from experiments.d2_contact_velocity import (                     # noqa: E402
    QUOTE_W, STALL_EPS, _at, _slope_series)
from experiments.d3_admission import sets                         # noqa: E402
from experiments.dataset_d3 import load_d3, subjects              # noqa: E402

OUT = Path("notes/d3/ft_cut_sensitivity.json")
FT = Path("notes/d3/ft_contact.json")
SHIPPED = dict(v_star_mps=0.145, v_peak_mps=0.2416, backoff_over_2mm_pct=29.7,
               retreating_pct=27.8, stalled_pct=3.4, net_travel_mm=85.23, n=320)


def _stats(recs, tag):
    vs = np.array([r[f"v_star_{tag}"] for r in recs], float)
    bo = np.array([r[f"backoff_{tag}"] for r in recs], float)
    nt = np.array([r[f"net_{tag}"] for r in recs], float)
    vp = np.array([r[f"v_peak_{tag}"] for r in recs], float)
    return dict(n=len(recs),
                v_star_mps=round(float(np.nanmedian(vs)), 4),
                v_peak_mps=round(float(np.nanmedian(vp)), 4),
                backoff_median_mm=round(float(np.nanmedian(bo)), 2),
                backoff_over_2mm_pct=round(float(100 * np.nanmean(bo > 2)), 1),
                retreating_pct=round(float(100 * np.nanmean(vs < -STALL_EPS)), 1),
                stalled_pct=round(float(100 * np.nanmean(np.abs(vs) <= STALL_EPS)), 1),
                net_travel_mm=round(float(np.nanmedian(nt)), 2))


def main() -> int:
    ft = {(r["subject"], r["segment_idx"]): r
          for r in json.loads(FT.read_text())["per_take"] if r.get("detected")}

    segs_all, meta_all = [], []
    for s in subjects():
        a, b = load_d3(s)
        segs_all += a
        meta_all += b
    score = set(sets(meta_all)["score"])

    recs, no_ft = [], 0
    for i, (sc, m) in enumerate(zip(segs_all, meta_all)):
        if i not in score or m["abort_flag"]:
            continue
        idx = sc_index(len(sc["t"]))
        t = np.asarray(sc["t"], float)[idx]
        P = np.asarray(sc["p_ctrl"], float)[idx]
        q = np.asarray(sc["q_ctrl"], float)[idx]
        n_ship = R.from_quat(q[-1]).as_matrix()[:, 2]

        rec = dict(subject=m["subject"], segment_idx=m["segment_idx"],
                   take_idx=m["take_idx"], cell=m["cell"])

        def score_at(P, t, n, k, tag):
            z = P[:k + 1] @ n
            tt, vv = _slope_series(P[:k + 1], t[:k + 1], n, QUOTE_W)
            rec[f"v_star_{tag}"] = _at(tt, vv, float(t[k]))
            rec[f"v_peak_{tag}"] = float(np.nanmax(vv[2:-2])) if vv.size > 5 else np.nan
            rec[f"backoff_{tag}"] = float((z.max() - z[-1]) * 1e3)
            rec[f"net_{tag}"] = float((z[-1] - z[0]) * 1e3)

        score_at(P, t, n_ship, len(t) - 1, "ship")

        f = ft.get((m["subject"], m["segment_idx"]))
        if f is None:
            no_ft += 1
            continue
        k = int(np.searchsorted(t, f["t_rate"]))
        k = min(max(k, 3), len(t) - 1)
        rec["dwell_ms"] = float((t[-1] - t[k]) * 1e3)
        score_at(P, t, n_ship, k, "ft")                       # axis FROZEN
        score_at(P, t, R.from_quat(q[k]).as_matrix()[:, 2], k, "ftaxis")
        recs.append(rec)

    fam = [r for r in recs if r["take_idx"] == 44]
    main_ = [r for r in recs if r["take_idx"] != 44]

    ship = _stats(recs, "ship")
    gate = {k: (ship[k], v, abs(ship[k] - v) <= (0.15 if "pct" in k else
                                                 0.01 if "mps" in k else 0.5))
            for k, v in SHIPPED.items() if k in ship}
    gate["n"] = (ship["n"], SHIPPED["n"], ship["n"] == SHIPPED["n"])
    gate_pass = all(v[2] for v in gate.values())

    res = dict(
        frozen=dict(axis="prop +z at the SHIPPED t*, held fixed in the primary arm",
                    quote_window_s=QUOTE_W, stall_eps_mps=STALL_EPS,
                    population="d3_admission score set, bumps only",
                    shipped_reference=SHIPPED),
        reproduction_gate=dict(pass_=gate_pass,
                               detail={k: dict(measured=v[0], published=v[1],
                                               ok=bool(v[2])) for k, v in gate.items()}),
        takes_without_ft_onset=no_ft,
        all_takes=dict(shipped_cut=ship, ft_cut=_stats(recs, "ft"),
                       ft_cut_axis_moved=_stats(recs, "ftaxis")),
        excluding_take44_family=dict(shipped_cut=_stats(main_, "ship"),
                                     ft_cut=_stats(main_, "ft")),
        take44_family=dict(shipped_cut=_stats(fam, "ship"),
                           ft_cut=_stats(fam, "ft"), n=len(fam)),
        per_subject={},
    )
    for sb in sorted({r["subject"] for r in main_}):
        g = [r for r in main_ if r["subject"] == sb]
        res["per_subject"][sb] = dict(
            n=len(g), dwell_median_ms=round(float(np.median([r["dwell_ms"] for r in g])), 0),
            shipped=_stats(g, "ship"), ft=_stats(g, "ft"))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1))

    print("REPRODUCTION GATE vs notes/d3/contact_velocity_d3.json demo row:")
    for k, (mv, pv, ok) in gate.items():
        print(f"  {k:22} measured {mv!s:>9}   published {pv!s:>9}   "
              f"{'PASS' if ok else 'FAIL'}")
    print(f"  ==> {'ALL PASS' if gate_pass else 'GATE FAILED — delta is not comparable'}\n")

    print("DEMONSTRATION arm, scored at the two cuts (excluding the take-44 family):")
    a = res["excluding_take44_family"]
    print(f"  {'':22} {'shipped cut':>12} {'F/T onset':>12}   delta")
    for k in ("v_star_mps", "v_peak_mps", "backoff_median_mm",
              "backoff_over_2mm_pct", "retreating_pct", "stalled_pct",
              "net_travel_mm"):
        s_, f_ = a["shipped_cut"][k], a["ft_cut"][k]
        print(f"  {k:22} {s_:12} {f_:12}   {f_ - s_:+.3f}")
    print(f"\n  axis re-derived at t_FT instead of frozen: v_star "
          f"{res['all_takes']['ft_cut']['v_star_mps']} -> "
          f"{res['all_takes']['ft_cut_axis_moved']['v_star_mps']} m/s")
    print(f"\n  take-44 family (n={res['take44_family']['n']}): v_star "
          f"{res['take44_family']['shipped_cut']['v_star_mps']} -> "
          f"{res['take44_family']['ft_cut']['v_star_mps']} m/s")

    print(f"\n  {'subject':9} {'n':>3} {'dwell':>8} {'v* ship':>9} {'v* F/T':>9} "
          f"{'retreat ship':>13} {'retreat F/T':>12}")
    for k, v in res["per_subject"].items():
        print(f"  {k[3:5]:9} {v['n']:3d} {v['dwell_median_ms']:7.0f}ms "
              f"{v['shipped']['v_star_mps']:9.4f} {v['ft']['v_star_mps']:9.4f} "
              f"{v['shipped']['retreating_pct']:12.1f}% {v['ft']['retreating_pct']:11.1f}%")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
