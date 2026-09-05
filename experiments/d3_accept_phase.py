#!/usr/bin/env python3
"""D3 — score the PHASE-INPUT arms against the MEASURED acceptance band.

``d3_phase_input`` scored contact against the prop face (50 x 86 mm).  That
rectangle is the *fixture*, not the task tolerance.  ``d3_accept_band`` measured
the real thing per participant from ``/contact_bounds`` — the project's standing
top blocker — and it is **much tighter**: the demonstration lands on-face 88.8 %
but inside the participant's own band only **56.9 %**.

⚠ ``CALIBRATION.md`` §6, kept verbatim: the band is a **scoring covariate only**
— never the commit rule, never a model input, never the scoring denominator.  So
``accept %`` is reported BESIDE ``on-face %``, never in place of it.

⛔ SCOPE, and it is narrow
--------------------------
Only **4 of 8** subjects have a complete four-axis band at the 25 mm admission
bar (P1, P2, P3, P7).  Every number here is over those four folds, which is a
**different population** from the 8-fold table — so an ``accept %`` and an
``on-face %`` from the two tables are NOT differences of the same denominator.
The on-face column is therefore recomputed on the SAME four folds, so the two
columns in this table are comparable to each other even though neither is
comparable to the 8-fold headline.

⚑ Why this is worth doing at all: the phase arms' one measured cost is
**overshoot** (28 % of takes command >10 mm past the demonstrated contact point
at gap x1).  The band scores IN-PLANE landing, so it does not price overshoot
directly — but it does say whether the placement that survives the face's slack
also survives the tolerance a person actually has.

Run::

    experiments/run_guarded.sh experiments.d3_accept_phase
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.d2_prop_face import FACE_CENTRE                     # noqa: E402

OUT = Path("notes/d3/accept_phase.json")
BAR = "25"          # the frozen admission bar — the face's own half-height


def in_band(xy, b) -> bool:
    """``xy`` = raw landing (vertical, lateral) in the prop FACE frame.

    ⚑ The band's bounds are FACE-CENTRE-RELATIVE, because ``d3_take_qc`` builds
    ``vert_mm``/``lat_mm`` as ``xy[k] - FACE_CENTRE``.  The stored ``face_xy`` is
    the RAW landing coordinate, so the centre must be subtracted here or the
    comparison is between two different origins — which it silently was on the
    first run of this script (the demonstration scored 3.8 % against its known
    56.9 %, and only the demonstration's own published value caught it).
    """
    v = xy[0] - FACE_CENTRE[0]
    lat = xy[1] - FACE_CENTRE[1]
    lo_l, hi_l = sorted((b["left"], b["right"]))
    return bool(b["down"] <= v <= b["up"] and lo_l <= lat <= hi_l)


def score(rows, bands, demo_rows=None):
    subs = [s for s, bs in bands.items() if bs[BAR]["complete"]]
    out = {}
    for name, rr in rows.items():
        sel = [r for r in rr if r["subject"] in subs]
        if not sel:
            continue
        acc = [in_band(r["face_xy"], bands[r["subject"]][BAR]) for r in sel]
        onf = [r["on_face"] for r in sel]
        arr = [not r.get("never_arrives", False) for r in sel]
        out[name] = dict(
            n=len(sel),
            on_face_pct=round(100.0 * float(np.mean(onf)), 1),
            accept_pct=round(100.0 * float(np.mean(acc)), 1),
            arrives_and_accept_pct=round(100.0 * float(np.mean(
                [a and c for a, c in zip(arr, acc)])), 1),
            arrives_and_on_face_pct=round(100.0 * float(np.mean(
                [a and c for a, c in zip(arr, onf)])), 1),
            per_subject={s: dict(
                on_face_pct=round(100.0 * float(np.mean(
                    [r["on_face"] for r in sel if r["subject"] == s])), 1),
                accept_pct=round(100.0 * float(np.mean(
                    [in_band(r["face_xy"], bands[s][BAR])
                     for r in sel if r["subject"] == s])), 1))
                for s in subs})
    return out, subs


def main() -> int:
    band_art = json.load(open("notes/d3/accept_band.json"))
    bands = band_art["bands"]

    art = dict(
        test="D3 — phase-input arms scored against the MEASURED acceptance band",
        status="EXPLORATORY; band is a SCORING COVARIATE beside on-face %, "
               "never in place of it (CALIBRATION.md §6)",
        frozen=dict(
            admission_bar_mm=float(BAR),
            population="the 4 subjects with a complete four-axis band; on-face "
                       "is RECOMPUTED on the same four folds so the two columns "
                       "share a denominator",
            not_comparable="these numbers are NOT comparable to the 8-fold "
                           "phase_input / gap_scale headlines — different folds",
            band_is_not_a_model_input=True,
            demo_reference=band_art.get("pooled")),
        arms={}, sweep={})

    pi = json.load(open("notes/d3/phase_input.json"))
    art["arms"], subs = score(pi["rows"], bands)
    art["subjects_scored"] = subs
    dr = [r for r in pi["demo_rows"] if r["subject"] in subs]
    art["demonstration"] = dict(
        n=len(dr),
        on_face_pct=round(100.0 * float(np.mean([r["on_face"] for r in dr])), 1),
        accept_pct=round(100.0 * float(np.mean(
            [in_band(r["face_xy"], bands[r["subject"]][BAR]) for r in dr])), 1))

    gs = Path("notes/d3/gap_scale.json")
    if gs.exists():
        g = json.load(open(gs))
        if "face_xy" in g["rows"][list(g["rows"])[0]][0]:
            art["sweep"], _ = score(g["rows"], bands)

    # ⚑ GATE: the demonstration's accept % must reproduce accept_band.json's
    # per-subject values.  It is the only fit-independent quantity in this
    # script and it is what caught the FACE_CENTRE origin error.
    want = {s: band_art["per_subject"][s]["accept_pct"] for s in subs}
    got = {}
    for s in subs:
        rs = [r for r in dr if r["subject"] == s]
        got[s] = round(100.0 * float(np.mean(
            [in_band(r["face_xy"], bands[s][BAR]) for r in rs])), 1)
    worst = max(abs(got[s] - want[s]) for s in subs)
    art["reproduction_gate"] = dict(
        what="demonstration accept % per subject vs accept_band.json",
        got=got, want=want, worst_abs_delta_pts=worst,
        passes=bool(worst <= 5.0),
        tolerance_note="not exact: accept_band scores the take_qc population, "
                       "this scores the phase_input BUMP population")
    print(f"gate: demo accept % vs accept_band.json — worst |d| = {worst:.1f} pts "
          f"{'PASS' if worst <= 5.0 else 'FAIL'}")
    for s in subs:
        print(f"   {s[3:5]}  got {got[s]:5.1f}  want {want[s]:5.1f}")
    print()

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(art, indent=1, default=float))

    print(f"acceptance band, {len(subs)} scorable folds: "
          f"{', '.join(s[3:5] for s in subs)}")
    print(f"(pooled demo reference from accept_band.json: "
          f"on-face {band_art['pooled']['on_face_pct']} %, "
          f"accept {band_art['pooled']['accept_pct']} %)\n")
    hdr = f"{'arm':30} {'on-face':>8} {'accept':>8} {'arr+face':>9} {'arr+acc':>9}"
    for tag, block in (("", art["arms"]), ("gap-scale sweep", art["sweep"])):
        if not block:
            continue
        if tag:
            print(f"\n--- {tag} ---")
        print(hdr)
        d = art["demonstration"]
        if not tag:
            print(f"{'demonstration':30} {d['on_face_pct']:7.1f}% "
                  f"{d['accept_pct']:7.1f}% {'—':>9} {'—':>9}")
        for a, r in block.items():
            print(f"{a:30} {r['on_face_pct']:7.1f}% {r['accept_pct']:7.1f}% "
                  f"{r['arrives_and_on_face_pct']:8.1f}% "
                  f"{r['arrives_and_accept_pct']:8.1f}%")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
