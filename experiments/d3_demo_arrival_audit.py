#!/usr/bin/env python3
"""D3 — WHY does the DEMONSTRATION fail to arrive on ~21 % of takes?

⚑ RAISED BY ERIC 2026-09-05.  The demonstration is ground truth: every non-abort
take carries a real F/T impulse > 8 N (``d3_contact_cut`` gate G1, 280/280).  Yet
``person_arrival_recut.json`` scores the demonstration ``arrives_pct`` 79.06 and
``arr_face_pct`` 74.06.  **Those two statements cannot both be true**, so one of
the instruments is wrong.  This script decides which, and it fits NOTHING —
the "prediction" is the demonstrated EE itself, so ``never_arrives`` reduces to
*"the demonstration's own gap function never reaches zero"*.

WHAT IS MEASURED
================
For every scored bump take, at the FROZEN cut:

``min_g_true_mm``   the closest the gap ever gets, in mm.  A take that fails
                    arrival by 2 mm and one that fails by 40 mm are different
                    diagnoses: the first is a threshold sitting in the wrong
                    place, the second is a geometric miss.
``sep3d_mm``        the 3-D marker<->EE separation at the cut (the README's
                    50-90 mm fixture band).
``s0_mm``           the calibrated offset resolved along the closing axis.
``perp_frac``       how much of the fixture offset is PERPENDICULAR to the
                    closing axis.  ``standoff()``'s docstring asserts the offset
                    is "mostly perpendicular", which is what makes s0 small; if
                    that fails per-take, g never closes.

⚑ NOTHING IS TUNED HERE AND NO THRESHOLD IS PROPOSED.  This is a diagnosis.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as R

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import eval.d1_arrival as A                                          # noqa: E402
import eval.d1_metrics as M                                          # noqa: E402
from experiments.d3_admission import sets                            # noqa: E402
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402

OUT = "notes/d3/demo_arrival_audit.json"


def main() -> int:
    subs = subjects()
    meta, rows = [], []
    segs_sc, r_bars = [], {}
    for s in subs:
        segs, m_ = load_d3(s)
        r_bars[s] = A.calibrate_contact_surface(m_)["_r_bar"]
        for sg, m in zip(segs, m_):
            segs_sc.append(A.scoring_seg(sg, m))
            meta.append(m)
    r_bar = np.mean([r_bars[s] for s in subs], axis=0)

    S = sets(meta)
    SC = [i for i in S["score"] if meta[i]["cell"] != "A"]

    for i in SC:
        sc, m = segs_sc[i], meta[i]
        t = np.asarray(sc["t"], float)
        p_obs = np.asarray(sc["p_obs"], float)
        p_true = np.asarray(sc["p_ctrl"], float)
        j = M.approach_onset((p_true - m["commit_pos"]).T)
        u = A.closing_axis(sc, m, j)
        s0 = A.standoff(sc, j, u, r_bar)
        g = A.gap(p_obs, p_true, u, s0)
        t_star = A.crossing_time(g, t, j)

        # the fixture offset as a vector, and how it splits about the closing axis
        rb = R.from_quat(sc["q_ctrl"][j]).apply(r_bar)
        along = float(np.dot(rb, u))
        perp = float(np.linalg.norm(rb - along * u))

        d3 = p_obs[-1] - p_true[-1]
        rows.append(dict(
            subject=m["subject"], segment_idx=int(m["segment_idx"]),
            cell=str(m.get("cell")), take_idx=int(m.get("take_idx", -1)),
            arrives=bool(np.isfinite(t_star)),
            min_g_true_mm=round(float(g[j:].min() * 1e3), 3),
            g_at_cut_mm=round(float(g[-1] * 1e3), 3),
            sep3d_at_cut_mm=round(float(np.linalg.norm(d3) * 1e3), 3),
            sep_along_u_mm=round(float(np.dot(d3, u) * 1e3), 3),
            s0_mm=round(float(s0 * 1e3), 3),
            rbar_along_mm=round(along * 1e3, 3),
            rbar_perp_mm=round(perp * 1e3, 3),
        ))

    arr = np.array([r["arrives"] for r in rows], bool)
    mg = np.array([r["min_g_true_mm"] for r in rows], float)
    sep = np.array([r["sep3d_at_cut_mm"] for r in rows], float)

    def q(v, p):
        return round(float(np.percentile(v, p)), 3)

    fail = mg[~arr]
    summary = dict(
        n_takes=len(rows),
        demo_arrives_pct=round(100.0 * float(arr.mean()), 2),
        demo_never_arrives_n=int((~arr).sum()),
        min_g_all=dict(p10=q(mg, 10), median=q(mg, 50), p90=q(mg, 90),
                       max=round(float(mg.max()), 3)),
        min_g_failing_takes=dict(
            n=int(fail.size),
            min=round(float(fail.min()), 3) if fail.size else None,
            median=round(float(np.median(fail)), 3) if fail.size else None,
            p90=q(fail, 90) if fail.size else None,
            max=round(float(fail.max()), 3) if fail.size else None,
            under_5mm=int((fail < 5).sum()), under_10mm=int((fail < 10).sum()),
            under_20mm=int((fail < 20).sum())),
        sep3d_at_cut=dict(p10=q(sep, 10), median=q(sep, 50), p90=q(sep, 90)),
        per_subject={},
    )
    for s in subs:
        k = [n for n, r in enumerate(rows) if r["subject"] == s]
        if not k:
            continue
        a = arr[k]
        summary["per_subject"][s] = dict(
            n=len(k), arrives_pct=round(100.0 * float(a.mean()), 2),
            min_g_median=round(float(np.median(mg[k])), 3),
            s0_mm=round(float(np.median([rows[n]["s0_mm"] for n in k])), 3),
            rbar_along_mm=round(
                float(np.median([rows[n]["rbar_along_mm"] for n in k])), 3),
            rbar_perp_mm=round(
                float(np.median([rows[n]["rbar_perp_mm"] for n in k])), 3))

    doc = dict(
        test="Why the DEMONSTRATION fails the arrival metric (Eric, 2026-09-05)",
        contradiction=("d3_contact_cut G1 proves an F/T impulse >8N on 100 % of "
                       "non-abort takes; the arrival metric says the fists never "
                       "met on ~21 %.  Both cannot be true."),
        note=("No fit.  pred_ee IS the demonstrated EE, so never_arrives reduces "
              "to 'the demonstration's own gap never reaches zero'."),
        summary=summary, per_take=rows,
        status="DIAGNOSTIC — nothing tuned, no threshold proposed")
    Path(OUT).write_text(json.dumps(doc, indent=1, default=str))
    print(json.dumps(summary, indent=1))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
