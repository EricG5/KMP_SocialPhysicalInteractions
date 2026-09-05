#!/usr/bin/env python3
"""D3's PER-PARTICIPANT ACCEPTANCE BAND — the measurement D2 never had.

⚑ WHAT THIS IS.  In D3's calibration each participant posed their own fist at
the furthest position, one axis at a time, that they would still call a good
bump: up / down / left / right (`/contact_bounds`, `CALIBRATION.md` §6).  That
is a **per-subject measured positional task tolerance**, taken in-session --
the quantity this project has carried as its TOP BLOCKER since D1 ("no D2
threshold can be pre-registered in absolute units until it is measured").

⛔ IT WAS NOT IN ANY METRIC UNTIL NOW.  `on-face %` scores against the prop's
own 50 x 86 mm rectangle -- a property of the FIXTURE, not of the person.  The
rectangle answers *"did the fist reach the plate?"*; the band answers *"would
this person have called it a bump?"*, and ⚑ **the prop is not the task**.

⚠ THE CAPTURE SIDE'S OWN RULE, AND IT IS KEPT: `CALIBRATION.md` §6 says the band
is a **scoring covariate only -- never the commit rule, never a model input,
never the scoring denominator**.  So `accept %` is reported BESIDE `on-face %`,
never in place of it.  The reason is quality, not principle, and the quality is
measured here rather than assumed.

QUALITY, WHICH IS SERIOUS AND MUST TRAVEL WITH EVERY NUMBER
------------------------------------------------------------
* **Pass 2 only** — the authoritative donning; pooling passes mixes two donnings.
  (Pass 1 covers only up/down, so it cannot give a rectangle anyway.)
* **Hold spread.** The node warns above 15 mm; several pass-2 latches blow
  through it and four are catastrophic (548.8 / 510.9 / 305.6 / 150.0 mm).
  ⚑ The admission bar is **25 mm — the face's own half-height**, i.e. the scale
  of the thing being measured: a latch that wobbles further than the tolerance
  it is estimating carries no information.  Physically anchored, not drawn from
  the realized distribution; 15 mm and 100 mm are reported as sensitivity.
* ⛔ **P1-P3's pass 2 was recorded with a SLACK arm** (EE range 3-27 mm vs
  0.5-7.8 mm in pass 1), so for those three subjects the authoritative pass is
  the mechanically corrupted one.  Holding the arm at the bump pose entered the
  protocol from P4.  **Their bands are reported and flagged, never pooled in
  silently.**
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from experiments.d2_prop_face import (FACE_CENTRE, FACE_X, FACE_Y,   # noqa: E402
                                      landing, marker_in_prop)
from experiments.d3_contact_offset import run as offset_run          # noqa: E402
from experiments.dataset_d3 import ROOT, subjects                    # noqa: E402

OUT = Path("notes/d3/accept_band.json")
SPREAD_BAR_MM = 25.0                       # the face's own half-height
SENSITIVITY_BARS = (15.0, 25.0, 100.0)
SLACK_ARM_PASS2 = ("D3_P1_Session", "D3_P2_Session", "D3_P3_Session")
HALF_V = 0.5 * (FACE_X[1] - FACE_X[0])     # 25.0 mm
HALF_L = 0.5 * (FACE_Y[1] - FACE_Y[0])     # 43.0 mm


def bound_latches(subject: str, refs: dict) -> list[dict]:
    rec = json.loads((Path(ROOT) / subject / "takes.json").read_text())
    out = []
    for e in rec.get("contact_bounds", []):
        if e.get("event") != "bound_latch":
            continue
        r = marker_in_prop(np.asarray(e["hand_xyz_base"], float)[None],
                           np.asarray(e["ee_xyz_base"], float)[None],
                           np.asarray(e["ee_quat_xyzw_base"], float)[None])
        xy, gap = landing(r, refs[subject])
        out.append(dict(idx=int(e["idx"]), pass_=int(e["pass"]), axis=e["axis"],
                        hold_spread_mm=round(float(e["hold_spread_mm"]), 1),
                        vert_mm=round(float(xy[0, 0] - FACE_CENTRE[0]), 1),
                        lat_mm=round(float(xy[0, 1] - FACE_CENTRE[1]), 1),
                        gap_mm=round(float(gap[0]), 1)))
    return out


def band_of(latches, bar: float) -> dict:
    """Rectangle from the four pass-2 axis extremes that clear ``bar``."""
    g = [l for l in latches if l["pass_"] == 2 and l["hold_spread_mm"] <= bar]
    pick = {}
    for ax, field, sign in (("up", "vert_mm", +1), ("down", "vert_mm", -1),
                            ("left", "lat_mm", 0), ("right", "lat_mm", 0)):
        c = [l for l in g if l["axis"] == ax]
        pick[ax] = round(float(np.mean([l[field] for l in c])), 1) if c else None
    return dict(**pick, n_used=len(g),
                complete=all(v is not None for v in pick.values()))


def main() -> int:
    refs = {s: np.asarray(v, float) for s, v in offset_run()["reference_mm"].items()}
    qc = json.load(open("notes/d3/take_qc.json"))["per_take"]
    subs = subjects()

    per, bands = {}, {}
    for s in subs:
        L = bound_latches(s, refs)
        per[s] = L
        bands[s] = {f"{b:g}": band_of(L, b) for b in SENSITIVITY_BARS}

    art = dict(
        what="per-participant acceptance band from /contact_bounds — a MEASURED "
             "positional task tolerance, the project's standing top blocker",
        status="SCORING COVARIATE, reported beside on-face % and never in place "
               "of it (CALIBRATION.md §6)",
        admission=dict(pass_="2 only (authoritative donning)",
                       spread_bar_mm=SPREAD_BAR_MM,
                       bar_basis="the face's own half-height — a latch that "
                                 "wobbles further than the tolerance it "
                                 "estimates carries no information",
                       sensitivity_bars=list(SENSITIVITY_BARS),
                       slack_arm_pass2=list(SLACK_ARM_PASS2)),
        face_half_mm=dict(vertical=HALF_V, lateral=HALF_L),
        latches=per, bands=bands, per_subject={}, pooled={})

    print(f"prop face half-extents: vertical ±{HALF_V:g} mm, lateral ±{HALF_L:g} mm")
    print(f"\nPASS-2 BOUND LATCHES, in face coordinates "
          f"(admission: hold spread ≤ {SPREAD_BAR_MM:g} mm)\n")
    print(f"{'sub':4} {'axis':6} {'spread':>8} {'vert':>7} {'lat':>7}  admitted")
    for s in subs:
        for l in per[s]:
            if l["pass_"] != 2:
                continue
            ok = l["hold_spread_mm"] <= SPREAD_BAR_MM
            flag = "" if ok else "  ⛔ dropped"
            print(f"{s[3:5]:4} {l['axis']:6} {l['hold_spread_mm']:8.1f} "
                  f"{l['vert_mm']:7.1f} {l['lat_mm']:7.1f}  {'yes' if ok else 'no'}{flag}")

    print(f"\n{'sub':4} {'up':>7} {'down':>7} {'left':>7} {'right':>7}  "
          f"{'vs face':>26}  slack-arm")
    for s in subs:
        b = bands[s][f"{SPREAD_BAR_MM:g}"]
        f = lambda k: "   —  " if b[k] is None else f"{b[k]:6.1f}"   # noqa: E731
        span = ("?" if b["up"] is None or b["down"] is None
                else f"{b['up'] - b['down']:.0f}")
        vs = f"v {span} vs {2 * HALF_V:.0f} mm"
        print(f"{s[3:5]:4} {f('up')} {f('down')} {f('left')} {f('right')}  "
              f"{vs:>26}  {'⛔ YES' if s in SLACK_ARM_PASS2 else ''}")

    # ---- accept % vs on-face %, per subject ----
    print(f"\n{'sub':4} {'n':>3} {'on-face %':>10} {'accept %':>9} {'Δ':>7}  band")
    pooled_on, pooled_ac = [], []
    for s in subs:
        b = bands[s][f"{SPREAD_BAR_MM:g}"]
        rows = [r for r in qc if r["subject"] == s and r["cell"] != "A"]
        onf = 100.0 * float(np.mean([r["gates"]["demo_on_face"] for r in rows]))
        if not b["complete"]:
            print(f"{s[3:5]:4} {len(rows):3d} {onf:10.1f} {'—':>9} {'—':>7}  "
                  f"INCOMPLETE ({b['n_used']}/4 axes)")
            art["per_subject"][s] = dict(n=len(rows), on_face_pct=round(onf, 1),
                                         accept_pct=None, band=b)
            continue
        lo_l, hi_l = sorted((b["left"], b["right"]))
        inside = [(b["down"] <= r["vert_mm"] <= b["up"])
                  and (lo_l <= r["lat_mm"] <= hi_l) for r in rows]
        acc = 100.0 * float(np.mean(inside))
        pooled_on.append(onf); pooled_ac.append(acc)
        print(f"{s[3:5]:4} {len(rows):3d} {onf:10.1f} {acc:9.1f} {acc-onf:+7.1f}  "
              f"v[{b['down']:.0f},{b['up']:.0f}] l[{lo_l:.0f},{hi_l:.0f}]")
        art["per_subject"][s] = dict(n=len(rows), on_face_pct=round(onf, 1),
                                     accept_pct=round(acc, 1), band=b)

    if pooled_ac:
        art["pooled"] = dict(n_subjects_scorable=len(pooled_ac),
                             on_face_pct=round(float(np.mean(pooled_on)), 1),
                             accept_pct=round(float(np.mean(pooled_ac)), 1))
        print(f"\npooled over {len(pooled_ac)} scorable subjects: "
              f"on-face {np.mean(pooled_on):.1f} %  accept {np.mean(pooled_ac):.1f} %")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(art, indent=1))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
