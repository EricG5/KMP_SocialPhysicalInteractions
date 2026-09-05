#!/usr/bin/env python3
"""D3 W-FT.3 — validate the OA (fist) side of the proposed cut, before adopting it.

⛔ A cut is only defensible if it makes sense for BOTH agents.  W-FT.2 showed the
CA's back-off at the shipped cut is post-contact dwell.  This asks the mirror
question, which is the one that could kill the F/T cut:

  Q1  At the SHIPPED cut, was the fist already retreating too?
  Q2  At the F/T ONSET cut, does the fist end at its extension INTO contact —
      or would the new cut TRUNCATE genuine approach by landing before the fist
      has arrived?

⚑ Q2 is the falsifier.  If the F/T onset systematically precedes the fist's
deepest penetration by more than the compliance travel, the force is firing on
something that is not the bump (README C5: the operator's grip is in the wrench)
and the cut must not move.

AXIS AND SIGNS — the trap this check exists to avoid
====================================================
``n`` = demonstrated prop **+z** at the shipped ``t*``, pointing TOWARD the human
(``d3_contact_velocity``'s own definition, imported not re-derived).  The EE
closes along ``+n``; **the fist closes along ``-n``**, which is why the shipped
script writes ``v_fist = -slope``.  So for the fist, "deepest penetration" is
``argmin(z)``, and retreat after it is ``z_end - z_min > 0``.  ⛔ Getting this
sign backwards reports the approach as a retreat — §77's standing failure.

Also reported: the AXIAL GAP ``z_fist - z_EE`` at each cut.  At true contact it
should sit near the per-subject fixture offset (README: the ``Observed_Hand``
fixture is ~64 mm behind the contact face, so a perfect bump reads 50–90 mm,
never 0).  A cut where the gap is far above that band is not at contact.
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

OUT = Path("notes/d3/ft_cut_oa_check.json")
FT = Path("notes/d3/ft_contact.json")


def q(v, p):
    return round(float(np.percentile(np.asarray(v, float), p)), 2)


def main() -> int:
    ft = {(r["subject"], r["segment_idx"]): r
          for r in json.loads(FT.read_text())["per_take"] if r.get("detected")}
    segs_all, meta_all = [], []
    for s in subjects():
        a, b = load_d3(s)
        segs_all += a
        meta_all += b
    score = set(sets(meta_all)["score"])

    rows = []
    for i, (sc, m) in enumerate(zip(segs_all, meta_all)):
        if i not in score or m["abort_flag"] or m["take_idx"] == 44:
            continue
        f = ft.get((m["subject"], m["segment_idx"]))
        if f is None:
            continue
        idx = sc_index(len(sc["t"]))
        t = np.asarray(sc["t"], float)[idx]
        Pf = np.asarray(sc["p_obs"], float)[idx]
        Pe = np.asarray(sc["p_ctrl"], float)[idx]
        n = R.from_quat(np.asarray(sc["q_ctrl"], float)[idx][-1]).as_matrix()[:, 2]
        zf, ze = Pf @ n, Pe @ n
        k = min(max(int(np.searchsorted(t, f["t_rate"])), 3), len(t) - 1)

        tf_, vf_ = _slope_series(Pf, t, n, QUOTE_W)
        rec = dict(subject=m["subject"], segment_idx=m["segment_idx"],
                   take_idx=m["take_idx"], dwell_ms=float((t[-1] - t[k]) * 1e3))
        for tag, j in (("ship", len(t) - 1), ("ft", k)):
            jmin = int(np.argmin(zf[:j + 1]))            # deepest penetration
            rec[f"fist_retreat_mm_{tag}"] = float((zf[j] - zf[:j + 1].min()) * 1e3)
            rec[f"ms_from_fist_deepest_{tag}"] = float((t[j] - t[jmin]) * 1e3)
            rec[f"v_fist_{tag}"] = float(-_at(tf_, vf_, float(t[j])))
            rec[f"axial_gap_mm_{tag}"] = float((zf[j] - ze[j]) * 1e3)
            rec[f"sep3d_mm_{tag}"] = float(np.linalg.norm(Pf[j] - Pe[j]) * 1e3)
        # Q2's falsifier: how much deeper does the fist still go AFTER the F/T
        # cut?  ⛔ The minimum must be taken over [k:] ONLY.  Against the GLOBAL
        # minimum this conflates "approach the cut would truncate" with "retreat
        # that already happened before the cut" — they have opposite meanings and
        # the second is an argument FOR the new cut, not against it.
        rec["fist_further_after_ft_mm"] = float(max(0.0, (zf[k] - zf[k:].min()) * 1e3))
        rec["fist_already_retreated_at_ft_mm"] = float(
            max(0.0, (zf[k] - zf[:k + 1].min()) * 1e3))
        rows.append(rec)

    def stats(tag):
        rt = [r[f"fist_retreat_mm_{tag}"] for r in rows]
        vf = [r[f"v_fist_{tag}"] for r in rows]
        return dict(
            n=len(rows),
            fist_retreat_mm=dict(median=q(rt, 50), p90=q(rt, 90), max=round(max(rt), 2)),
            fist_retreating_over_2mm_pct=round(100 * float(np.mean(np.array(rt) > 2)), 1),
            ms_from_fist_deepest=dict(
                median=q([r[f"ms_from_fist_deepest_{tag}"] for r in rows], 50),
                p90=q([r[f"ms_from_fist_deepest_{tag}"] for r in rows], 90)),
            v_fist_mps=dict(median=round(float(np.median(vf)), 4),
                            p10=round(float(np.percentile(vf, 10)), 4)),
            fist_still_closing_pct=round(100 * float(np.mean(np.array(vf) > STALL_EPS)), 1),
            fist_receding_pct=round(100 * float(np.mean(np.array(vf) < -STALL_EPS)), 1),
            axial_gap_mm=dict(median=q([r[f"axial_gap_mm_{tag}"] for r in rows], 50),
                              p10=q([r[f"axial_gap_mm_{tag}"] for r in rows], 10),
                              p90=q([r[f"axial_gap_mm_{tag}"] for r in rows], 90)),
            sep3d_mm=dict(median=q([r[f"sep3d_mm_{tag}"] for r in rows], 50),
                          p90=q([r[f"sep3d_mm_{tag}"] for r in rows], 90)))

    trunc = [r["fist_further_after_ft_mm"] for r in rows]
    res = dict(
        frozen=dict(axis="prop +z at shipped t*, toward the human; fist closes along -n",
                    population="d3_admission score set, bumps only, take_idx 44 excluded"),
        shipped_cut=stats("ship"), ft_cut=stats("ft"),
        truncation_risk=dict(
            note="mm the fist still travels INTO contact after the F/T cut — "
                 "this is what an F/T cut would remove",
            median=q(trunc, 50), p90=q(trunc, 90), max=round(max(trunc), 2),
            over_5mm_pct=round(100 * float(np.mean(np.array(trunc) > 5)), 1),
            over_20mm_pct=round(100 * float(np.mean(np.array(trunc) > 20)), 1)),
        per_subject={}, per_take=rows)
    for sb in sorted({r["subject"] for r in rows}):
        g = [r for r in rows if r["subject"] == sb]
        res["per_subject"][sb] = dict(
            n=len(g), dwell_ms=q([r["dwell_ms"] for r in g], 50),
            fist_retreat_ship=q([r["fist_retreat_mm_ship"] for r in g], 50),
            fist_retreat_ft=q([r["fist_retreat_mm_ft"] for r in g], 50),
            v_fist_ship=round(float(np.median([r["v_fist_ship"] for r in g])), 4),
            v_fist_ft=round(float(np.median([r["v_fist_ft"] for r in g])), 4),
            trunc=q([r["fist_further_after_ft_mm"] for r in g], 50),
            already_retreated=q([r["fist_already_retreated_at_ft_mm"] for r in g], 50))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1))

    print(f"OA (fist) at the two cuts — n={len(rows)} admitted bumps, take-44 excluded\n")
    print(f"  {'':34} {'shipped cut':>12} {'F/T onset':>12}")
    for lbl, path in (
            ("fist retreat, median (mm)", ("fist_retreat_mm", "median")),
            ("fist retreat, p90 (mm)", ("fist_retreat_mm", "p90")),
            ("fist retreating > 2 mm (%)", ("fist_retreating_over_2mm_pct",)),
            ("ms since fist's deepest point", ("ms_from_fist_deepest", "median")),
            ("v_fist, median (m/s, + = closing)", ("v_fist_mps", "median")),
            ("fist still closing (%)", ("fist_still_closing_pct",)),
            ("fist RECEDING (%)", ("fist_receding_pct",)),
            ("axial gap fist-EE, median (mm)", ("axial_gap_mm", "median")),
            ("3-D separation, median (mm)", ("sep3d_mm", "median"))):
        a, b = res["shipped_cut"], res["ft_cut"]
        for p in path:
            a, b = a[p], b[p]
        print(f"  {lbl:34} {a:12} {b:12}")

    tr = res["truncation_risk"]
    print(f"\n  Q2 FALSIFIER — mm the fist still travels into contact after the F/T cut:")
    print(f"     median {tr['median']}  p90 {tr['p90']}  max {tr['max']} mm   "
          f"| >5 mm: {tr['over_5mm_pct']}%   >20 mm: {tr['over_20mm_pct']}%")

    print(f"\n  {'subj':6} {'n':>3} {'dwell':>8} {'fistRet ship':>13} {'fistRet FT':>11} "
          f"{'v_fist ship':>12} {'v_fist FT':>10} {'trunc':>7} {'late':>6}")
    for k, v in res["per_subject"].items():
        print(f"  {k[3:5]:6} {v['n']:3d} {v['dwell_ms']:7.0f}ms {v['fist_retreat_ship']:12.1f} "
              f"{v['fist_retreat_ft']:10.1f} {v['v_fist_ship']:12.4f} {v['v_fist_ft']:10.4f} "
              f"{v['trunc']:6.1f} {v['already_retreated']:6.1f}")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
