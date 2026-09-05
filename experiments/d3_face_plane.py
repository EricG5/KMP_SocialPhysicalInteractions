#!/usr/bin/env python3
"""Fit the prop's CONTACT PLANE from every pressed latch, in EE coordinates.

⚑ CORRECTION TO §106.3, and it is the operator's (Eric, 2026-08-25): **every**
latch -- the contact-reference presses AND the acceptance-bound latches -- was
taken with the fist PRESSED AGAINST THE PROP.  §106.3 treated the bound poses as
possibly held in space and explained their gap-vs-height slope as a shoulder
arc.  If they are contacts, that explanation is unavailable and the slope is
geometry.

WHY THIS IS THE RIGHT DATASET AND THE EARLIER ONE WAS NOT
-----------------------------------------------------------
Pressed latches are **in the face plane by construction**.  The reference
presses sit near the face CENTRE and the bound latches at its EDGES, so pooled
they span the plate -- which is exactly the leverage a plane fit needs and
exactly what §106.3 threw away by using the bounds alone (4-6 points, all at
extremes) and the demonstrations alone (huge §84 behavioural scatter).

⚑ THE FIT IS DONE IN **PROP/EE COORDINATES DIRECTLY**, with no per-subject
reference subtracted.  The reference is a per-subject CONSTANT, so subtracting
it can only move a plane's offset -- never its tilt -- but working in raw prop
coordinates means the offset is a measured quantity too, not an artefact of a
choice made elsewhere.

THE DISCRIMINATOR, unchanged and still the whole argument
------------------------------------------------------------
A MOUNTING tilt is a property of the fixture: it must be the **same on every
subject**, because the plate does not know who is pressing it.  §84's behavioural
marker->contact-point variation is a property of the person and need not be.
⛔ So the per-subject spread of the fitted normal is the test, not the pooled
value -- and the residual of the plane fit says whether "coplanar" is even true.

⚠ WHAT A TILT WOULD COST IF IT IS REAL.  ``landing()`` splits the fist-to-EE
vector as ``xy = c[:, :2]`` (placement) and ``gap = c[:, 2]`` (along-normal).
Under a tilted face those axes are the wrong ones: placement is sheared and the
gap is contaminated by in-plane position.  It would touch `on-face %`, the
acceptance band, `never_arrives` and §79's decomposition -- but NOT §87's
`place_mm`/`along_mm`, which are EE-vs-EE in the demonstrated prop frame and
cancel any fixed fixture transform (§82).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from experiments.d3_contact_offset import latch_offsets              # noqa: E402
from experiments.dataset_d3 import ROOT, _npz, subjects              # noqa: E402
from scipy.spatial.transform import Rotation as R                    # noqa: E402

OUT = Path("notes/d3/face_plane.json")
SPREAD_BAR_MM = 25.0


def _plane(P: np.ndarray) -> dict:
    """Total-least-squares plane through (N,3) prop-frame points."""
    c = P.mean(axis=0)
    u, s, vt = np.linalg.svd(P - c)
    n = vt[-1]
    if n[2] < 0:
        n = -n
    res = (P - c) @ n
    return dict(n=n, centroid=c, resid_rms_mm=float(np.sqrt((res ** 2).mean())),
                resid_max_mm=float(np.abs(res).max()),
                tilt_deg=float(np.degrees(np.arccos(np.clip(n[2], -1, 1)))),
                tilt_about_lat_deg=float(np.degrees(np.arctan2(-n[0], n[2]))),
                tilt_about_vert_deg=float(np.degrees(np.arctan2(-n[1], n[2]))),
                extent_mm=[round(float(x), 1) for x in (P.max(0) - P.min(0))],
                n_pts=int(len(P)))


def points(subject: str) -> dict:
    """Every PRESSED latch of one subject, in prop coordinates (mm)."""
    ref, bnd = [], []
    for l in latch_offsets(subject):
        if l["calibration_pass"] == 2:
            ref.append((l["r_mm"], f"ref_rep{l['rep']}"))

    rec = json.loads((Path(ROOT) / subject / "takes.json").read_text())
    for e in rec.get("contact_bounds", []):
        if (e.get("event") != "bound_latch" or e["pass"] != 2
                or e["hold_spread_mm"] > SPREAD_BAR_MM):
            continue
        d = np.asarray(e["hand_xyz_base"], float) - np.asarray(e["ee_xyz_base"], float)
        r = R.from_quat(np.asarray(e["ee_quat_xyzw_base"], float)).inv().apply(d) * 1e3
        bnd.append((r, f"bound_{e['axis']}"))
    return dict(ref=ref, bound=bnd)


def main() -> int:
    subs = subjects()
    art = dict(
        correction="§106.3 assumed the bound latches might be held in space; "
                   "the operator states every latch was a PRESSED contact, so "
                   "they are in-plane samples and this refits accordingly",
        discriminator="a MOUNTING tilt is the same on every subject; §84's "
                      "behavioural variation need not be — read the SPREAD",
        per_subject={}, pooled={})

    print(f"{'sub':4} {'set':8} {'n':>3} {'resid rms':>10} {'resid max':>10} "
          f"{'tilt':>7} {'about lat':>10} {'about vert':>11} {'extent (v,l,n) mm'}")
    allP = []
    for s in subs:
        p = points(s)
        art["per_subject"][s] = {}
        for name, pts in (("ref", p["ref"]), ("bound", p["bound"]),
                          ("pooled", p["ref"] + p["bound"])):
            if len(pts) < 3:
                print(f"{s[3:5]:4} {name:8} {len(pts):3d}   (too few)")
                continue
            P = np.array([r for r, _ in pts], float)
            f = _plane(P)
            art["per_subject"][s][name] = {k: (v if not isinstance(v, np.ndarray)
                                               else [round(float(x), 4) for x in v])
                                           for k, v in f.items()}
            print(f"{s[3:5]:4} {name:8} {f['n_pts']:3d} {f['resid_rms_mm']:10.2f} "
                  f"{f['resid_max_mm']:10.2f} {f['tilt_deg']:7.2f} "
                  f"{f['tilt_about_lat_deg']:10.2f} {f['tilt_about_vert_deg']:11.2f} "
                  f"  {f['extent_mm']}")
            if name == "pooled":
                allP.append((s, P))
        print()

    lat = [art["per_subject"][s]["pooled"]["tilt_about_lat_deg"]
           for s in subs if "pooled" in art["per_subject"].get(s, {})]
    ver = [art["per_subject"][s]["pooled"]["tilt_about_vert_deg"]
           for s in subs if "pooled" in art["per_subject"].get(s, {})]
    res = [art["per_subject"][s]["pooled"]["resid_rms_mm"]
           for s in subs if "pooled" in art["per_subject"].get(s, {})]
    art["pooled"] = dict(
        n_subjects=len(lat),
        tilt_about_lat_deg=dict(mean=round(float(np.mean(lat)), 2),
                                sd=round(float(np.std(lat, ddof=1)), 2),
                                lo=round(float(min(lat)), 2),
                                hi=round(float(max(lat)), 2)),
        tilt_about_vert_deg=dict(mean=round(float(np.mean(ver)), 2),
                                 sd=round(float(np.std(ver, ddof=1)), 2),
                                 lo=round(float(min(ver)), 2),
                                 hi=round(float(max(ver)), 2)),
        resid_rms_mm=dict(mean=round(float(np.mean(res)), 2),
                          hi=round(float(max(res)), 2)))
    print("per-subject POOLED fits — the fixture test is the SPREAD, not the mean")
    print(f"  tilt about lateral axis : mean {np.mean(lat):+6.2f}°  sd {np.std(lat, ddof=1):5.2f}°  "
          f"range {min(lat):+.2f} … {max(lat):+.2f}")
    print(f"  tilt about vertical axis: mean {np.mean(ver):+6.2f}°  sd {np.std(ver, ddof=1):5.2f}°  "
          f"range {min(ver):+.2f} … {max(ver):+.2f}")
    print(f"  plane residual rms      : mean {np.mean(res):.2f} mm, worst {max(res):.2f} mm")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(art, indent=1, default=float))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
