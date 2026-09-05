#!/usr/bin/env python3
"""Is the prop's CONTACT PLANE square to the end-effector frame?

⚑ THE ASSUMPTION UNDER EVERY CONTACT NUMBER IN THIS PROJECT.  `landing()` takes
the fist-relative-to-EE vector in prop coordinates and splits it as
``xy = c[:, :2]`` (in-plane placement) and ``gap = c[:, 2]`` (along-normal
distance).  That split is only valid if the **physical contact face is the
z = 0 plane of the EE frame**.  The prop is bolted to the flange and its pose is
INHERITED from EE FK, so any mounting tilt is invisible to every check run so
far: §80's axis convention verified prop axes against BASE axes, which says
nothing about whether the face is square to the frame it is expressed in.

⚑ IT IS DIRECTLY TESTABLE AND NEEDS NO NEW DATA.  If the face is square, the
along-normal gap at contact is INDEPENDENT of where on the face the fist landed.
If it is tilted by θ about the lateral axis, the gap acquires a slope
``tan θ`` against the vertical coordinate.  So: **regress `gap` on `vert` and
`lat` across the corpus's contact points; the slopes ARE the tilt.**

Two populations, and they are independent:
  * **contact points** of all 320 bump takes -- many samples, but the fist is a
    deformable body and the marker sits ~50 mm above it (§84), so scatter is
    large;
  * **bound latches** (`/contact_bounds`) -- the participant slides their fist
    across the face to each acceptable extreme, so those poses are IN the face
    plane by construction.  Few samples, much more direct.

⚠ WHAT A NON-ZERO SLOPE WOULD AND WOULD NOT MEAN.  §84 established that the
marker->contact-point vector is a BEHAVIOURAL variable -- people contact with
different parts of the fist -- so a slope could be a systematic change in fist
presentation with height rather than a tilted plate.  The two are separable:
a mounting tilt is a **fixture** constant and must be the SAME on every subject;
a presentation effect is behavioural and will vary.  ⛔ Report the per-subject
slopes, not just the pooled one -- the pooled number cannot tell them apart.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import eval.d1_arrival as A                                          # noqa: E402
from experiments.d2_prop_face import (FACE_CENTRE, eval_instant,     # noqa: E402
                                      landing, marker_in_prop)
from experiments.d3_contact_offset import run as offset_run          # noqa: E402
from experiments.dataset_d3 import ROOT, load_d3, subjects           # noqa: E402

OUT = Path("notes/d3/face_squareness.json")


def _fit(v, l, g):
    """gap ~ a + b_v * vert + b_l * lat  -> tilt angles in degrees."""
    X = np.column_stack([np.ones_like(v), v, l])
    beta, *_ = np.linalg.lstsq(X, g, rcond=None)
    res = g - X @ beta
    ss = 1.0 - res.var() / g.var() if g.var() > 0 else 0.0
    return dict(intercept_mm=round(float(beta[0]), 2),
                slope_vs_vert=round(float(beta[1]), 4),
                slope_vs_lat=round(float(beta[2]), 4),
                tilt_about_lat_deg=round(float(np.degrees(np.arctan(beta[1]))), 2),
                tilt_about_vert_deg=round(float(np.degrees(np.arctan(beta[2]))), 2),
                r2=round(float(ss), 3), n=int(len(g)),
                resid_sd_mm=round(float(res.std()), 2))


def main() -> int:
    refs = {s: np.asarray(v, float) for s, v in offset_run()["reference_mm"].items()}
    subs = subjects()

    # ---- population 1: demonstration contact points -----------------------
    rows = []
    for s in subs:
        segs, meta = load_d3(s, verbose=False)
        for sg, m in zip(segs, meta):
            if m["cell"] == "A":
                continue
            sc = A.scoring_seg(sg, m)
            p_f = np.asarray(sc["p_obs"], float)
            p_e = np.asarray(sc["p_ctrl"], float)
            q_e = np.asarray(sc["q_ctrl"], float)
            r = marker_in_prop(p_f, p_e, q_e)
            xy, gap = landing(r, refs[s])
            k, reached = eval_instant(gap)
            rows.append(dict(subject=s, vert=float(xy[k, 0] - FACE_CENTRE[0]),
                             lat=float(xy[k, 1] - FACE_CENTRE[1]),
                             gap=float(gap[k]), reached=bool(reached)))

    # ---- population 2: bound latches (in-plane by construction) -----------
    bl = []
    for s in subs:
        rec = json.loads((Path(ROOT) / s / "takes.json").read_text())
        for e in rec.get("contact_bounds", []):
            if e.get("event") != "bound_latch" or e["hold_spread_mm"] > 25.0:
                continue
            r = marker_in_prop(np.asarray(e["hand_xyz_base"], float)[None],
                               np.asarray(e["ee_xyz_base"], float)[None],
                               np.asarray(e["ee_quat_xyzw_base"], float)[None])
            xy, gap = landing(r, refs[s])
            bl.append(dict(subject=s, axis=e["axis"],
                           vert=float(xy[0, 0] - FACE_CENTRE[0]),
                           lat=float(xy[0, 1] - FACE_CENTRE[1]),
                           gap=float(gap[0])))

    art = dict(
        question="is the physical contact face the z=0 plane of the EE frame?",
        method="regress the along-normal gap on the in-plane coordinates; the "
               "slopes ARE the tilt. A square face gives slope 0.",
        caveat="§84 — the marker→contact-point vector is BEHAVIOURAL, so a "
               "slope may be a presentation effect. A FIXTURE tilt must be the "
               "SAME on every subject; a behavioural one will not be.",
        contacts=dict(pooled={}, per_subject={}),
        bound_latches=dict(pooled={}, per_subject={}))

    for name, data in (("contacts", rows), ("bound_latches", bl)):
        v = np.array([r["vert"] for r in data])
        l = np.array([r["lat"] for r in data])
        g = np.array([r["gap"] for r in data])
        art[name]["pooled"] = _fit(v, l, g)
        for s in subs:
            d = [r for r in data if r["subject"] == s]
            if len(d) >= 4:
                art[name]["per_subject"][s] = _fit(
                    np.array([r["vert"] for r in d]),
                    np.array([r["lat"] for r in d]),
                    np.array([r["gap"] for r in d]))

    for name in ("contacts", "bound_latches"):
        p = art[name]["pooled"]
        print(f"\n=== {name}  (n={p['n']})")
        print(f"  pooled: gap = {p['intercept_mm']:+.2f} "
              f"{p['slope_vs_vert']:+.4f}·vert {p['slope_vs_lat']:+.4f}·lat   "
              f"R² {p['r2']:.3f}  resid sd {p['resid_sd_mm']:.2f} mm")
        print(f"  → tilt about the LATERAL axis {p['tilt_about_lat_deg']:+.2f}°, "
              f"about the VERTICAL axis {p['tilt_about_vert_deg']:+.2f}°")
        print(f"  {'sub':4} {'n':>4} {'tilt_lat°':>10} {'tilt_vert°':>11} {'R²':>6}")
        for s, f in art[name]["per_subject"].items():
            print(f"  {s[3:5]:4} {f['n']:4d} {f['tilt_about_lat_deg']:10.2f} "
                  f"{f['tilt_about_vert_deg']:11.2f} {f['r2']:6.3f}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(art, indent=1))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
