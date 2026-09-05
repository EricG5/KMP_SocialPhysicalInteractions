#!/usr/bin/env python3
"""D3 Phase 5.2 — the miss-direction decomposition §98.3 pre-registered.

§98 parked three routes for recovering the terminal-velocity trade, and named
the third — **a taller contact face** — as *"the only one answerable offline"*.
It then deliberately did NOT run it on D2:

> it would be a fifth exploratory pass on the same 290 takes.
> **Pre-register it against the new corpus.**

**This is that corpus and this is that pre-registered test.**  It is therefore
confirmatory here, not exploratory — the one place in this evaluation where that
distinction is earned rather than claimed.

What it answers
----------------
§81 found **every** D2 miss was vertical (lateral 0.0–0.3 %) against a face that
is ±43 mm laterally but only ±25 mm vertically, and concluded a taller prop buys
more than a better estimator.  §103's `face_centring` then showed D3's
*demonstration* lands **11.2 mm low** with 31 of 32 misses on the bottom edge.
Neither measured what a taller face would buy **the model arms**.

Three counterfactuals, on D3's own margins:

1. **face half-height** swept 25 → 45 mm (the shipped face is 25 mm up / 25 mm
   down about the centre), per arm;
2. **commit vertical shift** swept −20 → +10 mm, per arm — the same lever, moved
   at the other end;
3. **miss direction** — of the takes that miss, what fraction miss vertically,
   and in which sign.

⚑ **REPRODUCTION GATE (§88's pattern).** `on-face %` recomputed from the recorded
landing coordinates must reproduce `loso_n8.json`'s invariant arm to 0.0 pts on
every fold.  If it does not, the geometry here is not the geometry that produced
the headline and nothing below is readable.

⛔ **SCOPE, stated before the numbers (§98.2).** A counterfactual face is scored
under offline assumptions: the partner trajectory is FROZEN and the fist's own
landing point is held fixed.  Live, a person whose bump misses low will often
adjust — so this is an **upper bound on what geometry buys**, and the honest
form names the experiment that would settle it: a capture with a taller face.
⛔ It is NOT a recommendation to change the prop mid-corpus; that would
invalidate every measured contact offset (D2-9 #12).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import eval.d1_arrival as A                                          # noqa: E402
import experiments.d3_loso as L                                      # noqa: E402
from experiments.d2_kmp import demo16                                # noqa: E402
from experiments.d2_prop_face import FACE_X, FACE_Y                  # noqa: E402
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_contact_offset import run as offset_run          # noqa: E402
from experiments.d3_ref_construction import (                        # noqa: E402
    input_sorted_gmr_reference,
)
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold   # noqa: E402

OUT = Path("notes/d3/miss_direction.json")
ARMS = ("demo", "kmp_gated", "knn_k100", "dist", "hold")
HALF_HEIGHTS = [25.0, 30.0, 35.0, 40.0, 45.0]
COMMIT_SHIFTS = [-20.0, -15.0, -10.0, -5.0, 0.0, 5.0, 10.0]

V_LO, V_HI = FACE_X          # prop +x is gravity UP
L_LO, L_HI = FACE_Y
V_C, L_C = 0.5 * (V_LO + V_HI), 0.5 * (L_LO + L_HI)
V_HALF = 0.5 * (V_HI - V_LO)
L_HALF = 0.5 * (L_HI - L_LO)


def on_face(xy: np.ndarray, v_half=V_HALF, v_shift=0.0) -> np.ndarray:
    """Inside the rectangle, with an optional taller face / shifted commit."""
    v = xy[:, 0] - V_C + v_shift
    l = xy[:, 1] - L_C
    return (np.abs(v) <= v_half) & (np.abs(l) <= L_HALF)


def main() -> int:
    subs = subjects()
    demos_tr, demos_ex, demos_sc, feats, meta, segs_sc, subj = \
        [], [], [], [], [], [], []
    r_bars = {}
    for s in subs:
        segs, m_ = load_d3(s)
        f = [featurize_take(sg, m) for sg, m in zip(segs, m_)]
        r_bars[s] = A.calibrate_contact_surface(m_)["_r_bar"]
        for k, (sg, m) in enumerate(zip(segs, m_)):
            demos_ex.append(demo16(f[k]))
            demos_tr.append(demo16(f[k])[:, subsample_hold(f[k])[0]])
            demos_sc.append(demo16(f[k], m, contact_inclusive=True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k]); meta.append(m); subj.append(s)
    subj = np.array(subj)
    refs = {s: np.asarray(v, float) for s, v in offset_run()["reference_mm"].items()}
    r_bar = np.mean([r_bars[s] for s in subs], axis=0)
    S = sets(meta)
    TR = set(S["train"])
    SC = {i for i in S["score"] if meta[i]["cell"] != "A"}
    base_kw = dict(L.KMP_KW)
    L.KMP_KW.update(ref_builder=input_sorted_gmr_reference)
    args = (demos_tr, demos_ex, demos_sc, feats, meta, segs_sc)

    xy = {a: [] for a in ARMS}
    gate_rows = {}
    for s in subs:
        te = np.array([i for i in np.where(subj == s)[0] if i in SC])
        tr = np.array([i for i in np.where(subj != s)[0] if i in TR])
        fo = L._fold(*args, tr, te, r_bar, refs, subj)
        for a in ARMS:
            xy[a].append(np.array(fo["face_xy"][a], float))
        gate_rows[s] = {a: fo["on_face_pct"][a] for a in ARMS}
        print(f"  {s[3:5]} n={len(te)} kmp {fo['on_face_pct']['kmp_gated']:.1f}",
              flush=True)
    XY = {a: np.vstack(xy[a]) for a in ARMS}

    # ---------------- reproduction gate ----------------
    ref = json.load(open("notes/d3/loso_n8.json"))["arms"]["invariant"]["folds"]
    gate = {}
    for s in subs:
        gate[s] = {a: round(gate_rows[s][a] - ref[s]["on_face_pct"][a], 6)
                   for a in ARMS if a in ref[s]["on_face_pct"]}
    worst = max(abs(v) for r in gate.values() for v in r.values())
    print(f"\nreproduction gate: worst |Δ on-face| = {worst:.6f} pts "
          f"({'PASS' if worst < 1e-6 else 'FAIL'})")

    out = dict(
        test="D3 Phase 5.2 — miss-direction decomposition (§98.3, pre-registered)",
        status="FULL CORPUS — 8 folds, confirmatory (pre-registered on D2 in §98.3)",
        frozen=dict(
            face_mm=dict(vertical=[V_LO, V_HI], lateral=[L_LO, L_HI],
                         half_vertical=V_HALF, half_lateral=L_HALF),
            half_heights=HALF_HEIGHTS, commit_shifts=COMMIT_SHIFTS,
            reference_builder="input_sorted_gmr_reference (§104)",
            score_population="BUMP takes only",
            scope="offline: partner FROZEN and the fist's landing point held "
                  "fixed — an UPPER BOUND on what geometry buys (§98.2). NOT a "
                  "recommendation to change the prop (D2-9 #12)."),
        reproduction_gate=dict(worst_abs_delta_pts=worst,
                               passes=bool(worst < 1e-6), per_fold=gate),
        n_takes=int(XY["demo"].shape[0]),
        arms={})

    for a in ARMS:
        v = XY[a][:, 0] - V_C
        l = XY[a][:, 1] - L_C
        base = on_face(XY[a])
        miss = ~base
        v_out = np.abs(v) > V_HALF
        l_out = np.abs(l) > L_HALF
        out["arms"][a] = dict(
            on_face_pct=round(100.0 * base.mean(), 2),
            vertical_median_mm=round(float(np.median(v)), 2),
            vertical_sd_mm=round(float(np.std(v)), 2),
            lateral_median_mm=round(float(np.median(l)), 2),
            n_miss=int(miss.sum()),
            miss_vertical_only=int((miss & v_out & ~l_out).sum()),
            miss_lateral_only=int((miss & l_out & ~v_out).sum()),
            miss_both=int((miss & v_out & l_out).sum()),
            miss_low=int((miss & (v < -V_HALF)).sum()),
            miss_high=int((miss & (v > V_HALF)).sum()),
            taller_face={f"{h:g}mm": round(100.0 * on_face(XY[a], v_half=h).mean(), 2)
                         for h in HALF_HEIGHTS},
            commit_shift={f"{d:+g}mm": round(100.0 * on_face(XY[a], v_shift=d).mean(), 2)
                          for d in COMMIT_SHIFTS})

    L.KMP_KW.clear(); L.KMP_KW.update(base_kw)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, default=float))

    print(f"\n{'arm':10} {'on-face':>8} {'vert med':>9} {'lat med':>8} "
          f"{'miss':>5} {'vert':>5} {'lat':>4} {'low':>4} {'high':>5}")
    for a in ARMS:
        r = out["arms"][a]
        print(f"  {a:10} {r['on_face_pct']:8.2f} {r['vertical_median_mm']:9.2f} "
              f"{r['lateral_median_mm']:8.2f} {r['n_miss']:5d} "
              f"{r['miss_vertical_only']:5d} {r['miss_lateral_only']:4d} "
              f"{r['miss_low']:4d} {r['miss_high']:5d}")
    print(f"\ntaller face (half-height mm) ->  " +
          "  ".join(f"{h:g}" for h in HALF_HEIGHTS))
    for a in ARMS:
        print(f"  {a:10} " + "  ".join(
            f"{out['arms'][a]['taller_face'][f'{h:g}mm']:5.1f}"
            for h in HALF_HEIGHTS))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
