#!/usr/bin/env python3
"""Phase 1 finding — WHERE on the prop face the demonstration actually lands.

⚑ D3 presents the commit at a CONSTANT height (the D2 -> D3 fix for α's
falsified functional form, D2-6).  So "where the bump lands on the face" is now
a corpus-level property with one number behind it, not a per-subject ratio --
and it is measurable on the DEMONSTRATION alone, before any model is fitted.

⛔ THIS IS A CAPTURE-SIDE DIAGNOSTIC AND A COUNTERFACTUAL, NOT A RE-SCORING.
The face geometry and the 0 mm margin bar stay exactly as frozen (§80/§86).
Re-centring the face on the realized landing distribution would be tuning the
bar on the data it scores -- the precise thing the frozen physical anchor
forbids.  The counterfactual below says what a DIFFERENT capture or a DIFFERENT
prop would buy; it does not change a single scored number here.

It is also the offline half of §98's route 3 (*"a taller contact face"*), which
§98 deliberately did not run on D2 and told the next corpus to pre-register.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

OUT = Path("notes/d3/face_centring.json")
HALF_V, HALF_L = 25.0, 43.0          # the 50 x 86 mm face, §80
SHIFTS = (0.0, -5.0, -10.0, -15.0, -20.0)
HEIGHTS = (25.0, 30.0, 35.0, 40.0, 43.0)


def main() -> int:
    qc = json.load(open("notes/d3/take_qc.json"))["per_take"]
    B = [r for r in qc if r["cell"] != "A"]          # aborts never reach the face
    V = np.array([r["vert_mm"] for r in B])
    L = np.array([r["lat_mm"] for r in B])

    def rate(dv=0.0, hv=HALF_V):
        return round(float(np.mean((np.abs(V - dv) <= hv)
                                   & (np.abs(L) <= HALF_L)) * 100), 1)

    per_sub = {}
    for s in sorted({r["subject"] for r in B}):
        v = np.array([r["vert_mm"] for r in B if r["subject"] == s])
        f = [r for r in B if r["subject"] == s and not r["gates"]["demo_on_face"]]
        fv = np.array([r["vert_mm"] for r in f])
        per_sub[s] = dict(
            n=len(v), vert_median=round(float(np.median(v)), 1),
            vert_sd=round(float(v.std()), 1), n_fail=len(f),
            fail_vert_range=[round(float(fv.min()), 1), round(float(fv.max()), 1)]
            if len(fv) else None,
            fail_direction=("all_low" if len(fv) and (fv < 0).all() else
                            "all_high" if len(fv) and (fv > 0).all() else
                            "mixed" if len(fv) else None))

    art = dict(
        scope="the DEMONSTRATION's landing point, bump takes only (n=%d)" % len(B),
        status="capture-side diagnostic + counterfactual — NOTHING is re-scored",
        face_mm=dict(half_vertical=HALF_V, half_lateral=HALF_L),
        vertical=dict(median=round(float(np.median(V)), 1),
                      mean=round(float(V.mean()), 1), sd=round(float(V.std()), 1),
                      n_below_edge=int((V < -HALF_V).sum()),
                      n_above_edge=int((V > HALF_V).sum())),
        lateral=dict(median=round(float(np.median(L)), 1),
                     sd=round(float(L.std()), 1),
                     n_outside_edge=int((np.abs(L) > HALF_L).sum())),
        counterfactual_commit_shift={f"{d:g}": rate(dv=d) for d in SHIFTS},
        counterfactual_face_half_height={f"{h:g}": rate(hv=h) for h in HEIGHTS},
        per_subject=per_sub,
        reading=("every subject lands LOW and 31 of 32 face misses are the "
                 "BOTTOM edge — a corpus-level systematic offset under a "
                 "constant commit height, not per-subject scatter. Lateral is "
                 "nowhere near binding, replicating §81 on a second corpus."))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(art, indent=1))

    print(f"bump takes n={len(B)}   vertical median {art['vertical']['median']} mm "
          f"(sd {art['vertical']['sd']}) on a ±{HALF_V:g} mm half-height")
    print(f"                        lateral  median {art['lateral']['median']} mm "
          f"(sd {art['lateral']['sd']}) on a ±{HALF_L:g} mm half-width")
    print(f"misses: {art['vertical']['n_below_edge']} low, "
          f"{art['vertical']['n_above_edge']} high, "
          f"{art['lateral']['n_outside_edge']} lateral\n")
    print(f"{'sub':4} {'n':>3} {'vert med':>9} {'sd':>5} {'fails':>6}  direction")
    for s, v in per_sub.items():
        print(f"{s[3:5]:4} {v['n']:3d} {v['vert_median']:9.1f} {v['vert_sd']:5.1f} "
              f"{v['n_fail']:6d}  {v['fail_direction'] or '—'}")
    print(f"\ncounterfactual A — lower the commit (capture-side):")
    for k, v in art["counterfactual_commit_shift"].items():
        print(f"   shift {k:>6} mm -> demo on-face {v:5.1f} %")
    print(f"counterfactual B — a taller face, §98 route 3 (hardware):")
    for k, v in art["counterfactual_face_half_height"].items():
        print(f"   half-height {k:>4} mm -> demo on-face {v:5.1f} %")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
