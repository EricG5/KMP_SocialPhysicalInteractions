#!/usr/bin/env python3
"""Tilted plate, or a rotating fist on a lever? — the discriminator, measured.

§106.3 said "the face is square" for a reason that was WRONG: it supposed the
acceptance-bound latches might be held in space.  ⚑ The operator states every
latch was a PRESSED contact (Eric, 2026-08-25), and `d3_face_plane.py` confirms
they are coplanar to 0.1-3.8 mm rms.  So the ~20-25 deg apparent tilt of that
plane is real geometry and needs a real explanation.

THE COMPETING EXPLANATION.  We track `Observed_Hand`, a marker **65-82 mm** from
the contact point (D3 README, per-subject fixture offset, donning 2).  If the
participant REORIENTS their fist between the up / down / left / right presses,
that lever sweeps the marker through an arc while every CONTACT POINT stays on
one flat plate.  A 70 mm lever needs only ~10 deg to move the marker ~12 mm
along the face normal — the entire observed effect.

THE TEST, and it needs no assumption about the plate:
  1. Does the fist attitude actually change between axes?  (If it does not, the
     lever cannot be the cause and the plate is tilted.)
  2. Solve for the LEVER LENGTH that the observed normal-axis displacement would
     require, and compare it against the INDEPENDENTLY DOCUMENTED fixture
     offset.  ⚑ If the required lever lands on the measured one, the lever
     explains the effect and no plate tilt is needed.  If it is 5x too long,
     it does not.

⛔ WHAT THIS CANNOT DO.  It cannot prove the plate is perfectly square — a few
degrees of real tilt would hide inside the same effect.  It can only say whether
a tilt is REQUIRED.  Report it that way.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as R

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from experiments.dataset_d3 import ROOT, subjects                    # noqa: E402

OUT = Path("notes/d3/latch_lever.json")
SPREAD_BAR_MM = 25.0
# D3 README §"fixture offset, donning 2 (mm)" — measured, independent of this.
FIXTURE_OFFSET_MM = dict(D3_P1_Session=81.6, D3_P2_Session=74.7,
                         D3_P3_Session=67.6, D3_P4_Session=65.8,
                         D3_P5_Session=73.4, D3_P6_Session=65.4,
                         D3_P7_Session=70.4, D3_P8_Session=65.5)


def main() -> int:
    art = dict(question="is a plate tilt REQUIRED, or does the fist lever explain it?",
               cannot="prove the plate is perfectly square — a few degrees hides "
                      "inside the same effect; only whether a tilt is REQUIRED",
               per_subject={})
    print(f"{'sub':4} {'pair':14} {'Δattitude°':>11} {'Δnormal mm':>11} "
          f"{'lever REQUIRED':>15} {'lever MEASURED':>15} {'ratio':>7}")
    req, meas = [], []
    for s in subjects():
        rec = json.loads((Path(ROOT) / s / "takes.json").read_text())
        B = {e["axis"]: e for e in rec.get("contact_bounds", [])
             if e.get("event") == "bound_latch" and e["pass"] == 2
             and e["hold_spread_mm"] <= SPREAD_BAR_MM}
        rows = {}
        for a, b in (("up", "down"), ("left", "right")):
            if a not in B or b not in B:
                continue
            out = []
            for e in (B[a], B[b]):
                qe = R.from_quat(np.asarray(e["ee_quat_xyzw_base"], float))
                qh = R.from_quat(np.asarray(e["hand_quat_xyzw_base"], float))
                d = (np.asarray(e["hand_xyz_base"], float)
                     - np.asarray(e["ee_xyz_base"], float))
                out.append((qe.inv() * qh, qe.inv().apply(d) * 1e3))
            dth = float((out[0][0].inv() * out[1][0]).magnitude())
            dz = float(out[1][1][2] - out[0][1][2])
            if dth < np.radians(1.0):
                continue
            L = abs(dz) / np.sin(dth)
            m = FIXTURE_OFFSET_MM[s]
            rows[f"{a}-{b}"] = dict(d_attitude_deg=round(np.degrees(dth), 1),
                                    d_normal_mm=round(dz, 1),
                                    lever_required_mm=round(L, 1),
                                    lever_measured_mm=m,
                                    ratio=round(L / m, 2))
            req.append(L); meas.append(m)
            print(f"{s[3:5]:4} {a + '-' + b:14} {np.degrees(dth):11.1f} {dz:11.1f} "
                  f"{L:15.1f} {m:15.1f} {L / m:7.2f}")
        art["per_subject"][s] = rows

    req, meas = np.array(req), np.array(meas)
    art["pooled"] = dict(
        n_pairs=int(len(req)),
        lever_required_mm=dict(median=round(float(np.median(req)), 1),
                               lo=round(float(req.min()), 1),
                               hi=round(float(req.max()), 1)),
        lever_measured_mm=dict(lo=float(meas.min()), hi=float(meas.max())),
        ratio=dict(median=round(float(np.median(req / meas)), 2),
                   lo=round(float((req / meas).min()), 2),
                   hi=round(float((req / meas).max()), 2)),
        verdict=None)
    r = float(np.median(req / meas))
    art["pooled"]["verdict"] = (
        "the lever ACCOUNTS for the apparent tilt — no plate tilt is required"
        if 0.5 <= r <= 2.0 else
        "the lever CANNOT account for it — a real plate tilt is implicated")
    print(f"\nlever required: median {np.median(req):.1f} mm "
          f"({req.min():.1f}-{req.max():.1f});  measured fixture offset "
          f"{meas.min():.1f}-{meas.max():.1f} mm")
    print(f"ratio required/measured: median {r:.2f} "
          f"({(req/meas).min():.2f}-{(req/meas).max():.2f})")
    print(f"VERDICT: {art['pooled']['verdict']}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(art, indent=1))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
