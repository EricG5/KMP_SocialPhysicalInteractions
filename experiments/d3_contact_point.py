#!/usr/bin/env python3
"""Reconstruct the CONTACT POINT from each latch, and re-test both questions.

⚑ Everything in §106 was computed from `Observed_Hand`, a MARKER sitting 65-82 mm
from where the fist actually touches (D3 README).  §107 showed the fist reorients
8-13 deg between the up/down/left/right presses, so that lever moves the marker
~12-18 mm while the contact point stays on the plate.  Both of §106's numbers
inherit it: the apparent plane tilt AND the acceptance band's extents.

THE FIX, and it needs no new data.  The per-subject reference presses DEFINE the
contact point: `landing()` is constructed so a take reproducing `r_ref` lands at
FACE_CENTRE with zero gap, i.e. the reference press's contact point is
``[FACE_CENTRE_x, FACE_CENTRE_y, 0]`` in prop coordinates, by construction.  So
for each reference press::

    marker->contact, expressed in the HAND frame
        = R_hand_in_prop^T ( contact_prop - marker_prop )

That vector is a property of the FIXTURE ON THAT HAND, so it can be carried to
the bound latches, where the hand attitude is different, and used to place their
contact points.  ⚑ This is the §84 correction done properly: §84 said the
marker->contact vector is BEHAVIOURAL and no per-subject constant fixes it --
true across takes, where people contact with different parts of the fist.  Within
one calibration block, pressing deliberately, it is far more nearly constant, and
the reference presses measure it.

TWO RE-TESTS:
  A. Are the CONTACT POINTS coplanar with z = 0?  If the marker-based tilt was a
     lever artefact it must collapse.  Residual tilt is the plate's own.
  B. What is the acceptance band in CONTACT coordinates?  §106.2's band was
     marker-based and inherits the same lever.

⚠ The reference presses' own scatter bounds this: the vector is estimated from
3-5 presses, and its spread is reported as the correction's noise floor.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as R

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from experiments.d2_prop_face import FACE_CENTRE, FACE_X, FACE_Y     # noqa: E402
from experiments.d3_contact_offset import run as offset_run          # noqa: E402
from experiments.dataset_d3 import ROOT, _npz, subjects              # noqa: E402

OUT = Path("notes/d3/contact_point.json")
SPREAD_BAR_MM = 25.0
HALF_V, HALF_L = 0.5 * (FACE_X[1] - FACE_X[0]), 0.5 * (FACE_Y[1] - FACE_Y[0])


def _plane(P):
    c = P.mean(0)
    n = np.linalg.svd(P - c)[2][-1]
    if n[2] < 0:
        n = -n
    r = (P - c) @ n
    return (float(np.degrees(np.arctan2(-n[0], n[2]))),
            float(np.degrees(np.arctan2(-n[1], n[2]))),
            float(np.sqrt((r ** 2).mean())))


def main() -> int:
    refs = {s: np.asarray(v, float) for s, v in offset_run()["reference_mm"].items()}
    art = dict(method="marker->contact vector estimated from the reference "
                      "presses (whose contact point is FACE_CENTRE by "
                      "construction), then applied at the bound latches",
               per_subject={})
    print(f"{'sub':4} {'v_hand |mm|':>12} {'spread':>8} | "
          f"{'MARKER tilt lat/vert':>22} | {'CONTACT tilt lat/vert':>23} | "
          f"{'resid':>6}")
    band_rows = []
    for s in subjects():
        rec = json.loads((Path(ROOT) / s / "takes.json").read_text())
        win = _npz(Path(ROOT) / s / "contact_ref_windows.npz")
        # --- marker->contact in the HAND frame, from the reference presses ---
        vs = []
        for lat in rec["contact_ref_poses"]:
            lid = lat["latch_id"]
            T = np.asarray(lat["T_base_mocap"], float)
            R_bm, t_bm = R.from_matrix(T[:3, :3]), T[:3, 3]
            hp = win[f"{lid}/mocap_Observed_Hand_pose"]
            ep = win[f"{lid}/ee_pose"]
            p_h = (R_bm.apply(hp[:, :3]) + t_bm).mean(0)
            q_h = (R_bm * R.from_quat(hp[:, 3:])).mean()
            p_e, q_e = ep[:, :3].mean(0), R.from_quat(ep[:, 3:]).mean()
            marker_prop = q_e.inv().apply(p_h - p_e) * 1e3
            contact_prop = np.array([FACE_CENTRE[0], FACE_CENTRE[1], 0.0])
            R_hp = q_e.inv() * q_h                      # hand in prop
            vs.append(R_hp.inv().apply(contact_prop - marker_prop))
        V = np.array(vs)
        v_hand, v_sd = V.mean(0), float(np.linalg.norm(V.std(0)))

        # --- bound latches: marker point vs reconstructed contact point ------
        M, C, ax = [], [], []
        for e in rec.get("contact_bounds", []):
            if (e.get("event") != "bound_latch" or e["pass"] != 2
                    or e["hold_spread_mm"] > SPREAD_BAR_MM):
                continue
            q_e = R.from_quat(np.asarray(e["ee_quat_xyzw_base"], float))
            q_h = R.from_quat(np.asarray(e["hand_quat_xyzw_base"], float))
            d = (np.asarray(e["hand_xyz_base"], float)
                 - np.asarray(e["ee_xyz_base"], float))
            m_prop = q_e.inv().apply(d) * 1e3
            M.append(m_prop)
            C.append(m_prop + (q_e.inv() * q_h).apply(v_hand))
            ax.append(e["axis"])
        if len(M) < 3:
            print(f"{s[3:5]:4} {np.linalg.norm(v_hand):12.1f} {v_sd:8.1f} |"
                  f"  (too few bound latches)")
            continue
        M, C = np.array(M), np.array(C)
        mt = _plane(M)
        ct = _plane(C)
        print(f"{s[3:5]:4} {np.linalg.norm(v_hand):12.1f} {v_sd:8.1f} | "
              f"{mt[0]:10.1f} {mt[1]:10.1f} | {ct[0]:11.1f} {ct[1]:11.1f} | "
              f"{ct[2]:6.2f}")

        # ⛔ Do NOT apply the reference offset here.  The reconstruction has
        # ALREADY used it: the marker->contact vector was solved by asserting
        # that the reference press's contact point IS FACE_CENTRE.  Subtracting
        # `r_ref - FACE_CENTRE` again double-counts it and drops every bound
        # latch ~90 mm below the plate — which is what caught it.
        band = {}
        for a, c in zip(ax, C):
            band[a] = (float(c[0] - FACE_CENTRE[0]), float(c[1] - FACE_CENTRE[1]))
        art["per_subject"][s] = dict(
            v_hand_mm=[round(float(x), 1) for x in v_hand],
            v_hand_norm_mm=round(float(np.linalg.norm(v_hand)), 1),
            v_hand_spread_mm=round(v_sd, 1),
            marker_tilt_deg=[round(mt[0], 1), round(mt[1], 1)],
            contact_tilt_deg=[round(ct[0], 1), round(ct[1], 1)],
            contact_plane_resid_mm=round(ct[2], 2),
            band_contact_mm={k: [round(v[0], 1), round(v[1], 1)]
                             for k, v in band.items()})
        band_rows.append((s, band))

    print(f"\nACCEPTANCE BAND in CONTACT coordinates (face is ±{HALF_V:g} v, "
          f"±{HALF_L:g} l)")
    print(f"{'sub':4} {'up':>7} {'down':>7} {'left':>7} {'right':>7}   "
          f"{'v span':>7} {'l span':>7}")
    for s, b in band_rows:
        g = lambda k, i: (f"{b[k][i]:7.1f}" if k in b else "     — ")  # noqa: E731
        vs_ = (f"{b['up'][0] - b['down'][0]:7.1f}"
               if "up" in b and "down" in b else "     — ")
        ls_ = (f"{abs(b['left'][1] - b['right'][1]):7.1f}"
               if "left" in b and "right" in b else "     — ")
        print(f"{s[3:5]:4} {g('up', 0)} {g('down', 0)} {g('left', 1)} "
              f"{g('right', 1)}   {vs_} {ls_}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(art, indent=1))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
