"""⚑ Is the commit-height DOSE measured in the frame it is compared against?

Raised while re-examining the P4 recruitment ask.  The answer is no, in **both**
corpora, and the sign of the published dose flips when it is fixed.

The two quantities being differenced
-------------------------------------
* ``h_commit`` — D3's corpus constant, 1.1277 m.  **Verified here** to be the EE
  tracked point (``/t_ee``, the prop face's TOP edge) in floor coordinates,
  reproduced to **0.1 mm** on all three sessions.
* ``preferred_bump_height`` — from the export's ``recover_step2.py``, which reads
  ``Observed_Hand`` **marker z**.  D2's ``own_alpha`` is the same measurement in
  ratio form.

So the published ``dose = h_commit - preferred`` differences a **prop contact
face** against a **fist marker**, and the fist marker sits tens of millimetres
above the part of the fist that touches the prop (D2-1: the tool point is 47–54 mm
below the hand marker *by construction*).  This is the project's standing failure
mode — a quantity compared at the wrong point of the kinematic chain — and it is
the third instance of the same fixture-offset trap after the two ``h_tool`` values
and §88's ball model.

What is corrected and what is not
-----------------------------------
⚑ **Sign: robust.** The at-contact marker offset is 49–83 mm in every session of
both corpora, so no plausible value leaves the published negative dose intact.

⚠ **Magnitude: ±~25 mm.** The offset used is marker-above-*tracked point*, and the
tracked point is the face's top edge while contact lands somewhere in the 50 mm
below it.  Both corpora are converted by the identical convention, so the
**corpus comparison** is the reliable part and the absolute value is not.

⛔ **This does NOT explain D3's on-face deficit** — D2's excess is *larger*
(+61.3 mm mean against D3's +50.4) and D2 scored 93.4 %.  Checked, and eliminated
as the mechanism.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from experiments.dataset_d2 import ROOT as D2ROOT, _registration as reg2, load_d2
from experiments.dataset_d3 import (H_COMMIT_M, ROOT as D3ROOT,
                                    _registration as reg3, load_d3, subjects)

OUT = Path("notes/d3/dose_frame.json")

# D2's step-2 measurement, in ratio form, from notes/d2/body_covariates.json
D2_OWN_ALPHA = {"D2_01": 0.7320, "D2_02": 0.6829, "D2_03": 0.7211,
                "D2_04": 0.7107, "D2_05": 0.6128}
D2_HEAD = {"D2_01": 1.5906, "D2_02": 1.6824, "D2_03": 1.6031,
           "D2_04": 1.5133, "D2_05": 1.7872}
# D3's step-2 recovery, pass 2 (the authoritative donning), from the export
D3_PREF = {"D3_P1_Session": 1.1427299, "D3_P2_Session": 1.1689154,
           "D3_P3_Session": 1.1440722}


def _measure(subject, root, loader, reg):
    """Commit tracked-point height and the at-contact marker offset, both in
    FLOOR coordinates (mocap z; ``floor_z_mocap`` is 0.0 in every session)."""
    rec = json.loads((root / subject / "takes.json").read_text())
    tk = rec["takes"] if isinstance(rec, dict) else rec
    segs, _ = loader(subject, verbose=False)
    ee, off = [], []
    for t, sg in zip(tk, segs):
        R_bm, t_bm = reg(t)
        to_moc = lambda p: R_bm.inv().apply(p - t_bm)
        P = np.asarray(sg["p_ctrl"], float)
        F = np.asarray(sg["p_obs"], float)
        ee.append(to_moc(P[:20]).mean(axis=0)[2])       # commit settle window
        off.append(to_moc(F[-1])[2] - to_moc(P[-1])[2])  # marker above t_ee
    return float(np.median(ee)), 1e3 * float(np.median(off))


def run() -> dict:
    out = {"D2": {}, "D3": {}}
    for s in subjects():
        ee, off = _measure(s, D3ROOT, load_d3, reg3)
        pref = D3_PREF[s]
        out["D3"][s] = dict(
            commit_tracked_point_m=ee,
            h_commit_declared_m=H_COMMIT_M,
            h_commit_check_mm=1e3 * (ee - H_COMMIT_M),
            marker_above_tracked_point_mm=off,
            preferred_marker_m=pref,
            dose_published_mm=1e3 * (ee - pref),
            dose_contact_referenced_mm=1e3 * (ee - pref) + off)
    for s in D2_OWN_ALPHA:
        ee, off = _measure(s, D2ROOT, load_d2, reg2)
        pref = D2_OWN_ALPHA[s] * D2_HEAD[s]
        out["D2"][s] = dict(
            commit_tracked_point_m=ee,
            marker_above_tracked_point_mm=off,
            preferred_marker_m=pref,
            dose_published_mm=1e3 * (ee - pref),
            dose_contact_referenced_mm=1e3 * (ee - pref) + off)

    summ = {}
    for c in ("D2", "D3"):
        d = [v["dose_contact_referenced_mm"] for v in out[c].values()]
        p = [v["dose_published_mm"] for v in out[c].values()]
        summ[c] = dict(n=len(d),
                       dose_published_mean_mm=float(np.mean(p)),
                       dose_published_spread_mm=float(max(p) - min(p)),
                       dose_contact_mean_mm=float(np.mean(d)),
                       dose_contact_spread_mm=float(max(d) - min(d)),
                       dose_contact_min_mm=float(min(d)),
                       dose_contact_max_mm=float(max(d)),
                       marker_offset_range_mm=[
                           float(min(v["marker_above_tracked_point_mm"]
                                     for v in out[c].values())),
                           float(max(v["marker_above_tracked_point_mm"]
                                     for v in out[c].values()))])
    return dict(
        test="does the commit-height dose difference two points on the same chain?",
        status="INTERIM (D3 n = 3); the D2 arm is a re-measurement, not a re-score",
        finding=("the published dose differences a prop CONTACT FACE against a "
                 "fist MARKER; reconciled, the commit sits ABOVE preference in "
                 "every session of both corpora, not below"),
        h_commit_identity=("h_commit 1.1277 m IS the EE tracked point height in "
                           "floor coordinates — reproduced to 0.1 mm on all "
                           "three D3 sessions"),
        sign_robust=("marker offsets are 49-83 mm in every session; no plausible "
                     "value leaves the published negative dose intact"),
        magnitude_caveat=("+/-~25 mm: the offset is marker-above-TRACKED-POINT "
                          "and contact lands within the 50 mm below it. Both "
                          "corpora use the identical convention, so the CORPUS "
                          "COMPARISON is the reliable part"),
        not_the_on_face_mechanism=("D2's excess is LARGER (+61.3 mm mean vs "
                                   "D3's +50.4) and D2 scored 93.4 % — so the "
                                   "commit-height excess does not explain D3's "
                                   "on-face deficit. Checked and eliminated"),
        per_subject=out, summary=summ)


def main() -> int:
    r = run()
    for c in ("D2", "D3"):
        print(f"\n{c}")
        print(f"  {'subject':16s} {'commit z':>9s} {'marker+':>8s} "
              f"{'pref(marker)':>12s} {'dose PUB':>9s} {'dose CONTACT':>13s}")
        for s, v in r["per_subject"][c].items():
            print(f"  {s:16s} {v['commit_tracked_point_m']:9.4f} "
                  f"{v['marker_above_tracked_point_mm']:8.1f} "
                  f"{v['preferred_marker_m']:12.4f} "
                  f"{v['dose_published_mm']:+9.1f} "
                  f"{v['dose_contact_referenced_mm']:+13.1f}")
        s_ = r["summary"][c]
        print(f"  -> contact-referenced: mean {s_['dose_contact_mean_mm']:+.1f} mm, "
              f"range {s_['dose_contact_min_mm']:+.1f} to "
              f"{s_['dose_contact_max_mm']:+.1f}, spread "
              f"{s_['dose_contact_spread_mm']:.1f} mm")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(r, indent=1, default=float))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
