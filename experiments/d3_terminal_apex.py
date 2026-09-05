#!/usr/bin/env python3
"""E — WHEN does the arm reach its deepest point?  (§127.20)

⚑ RAISED BY ERIC, and it is the right challenge to `v_star`.  `v_star` is a
SPEED sampled at the DEMONSTRATION's `t*`.  Even conditioned on arrival
(§127.18) it still asks "how fast were you at MY contact instant", which
conflates two very different arms:

  * one that reaches full extension 30 ms early and eases 1 mm  -> FINE,
  * one that parks 500 ms early and withdraws 40 mm            -> BAD,

and both can score the same `v_star`.  The question "how EARLY is the arm
done?" is a TIME, and a phase fault should be measured in time.

METRICS, per take, on the EE's displacement along the demonstrated face normal:
  * ``apex_lead_ms``  = t* - argmax_t z(t).  0 = deepest AT contact (the human).
  * ``park_lead_ms``  = t* - the first t after which z stays within PARK_MM of
                        its final value.  "How long has it been done?"
  * ``backoff_mm``    = z.max() - z[-1]  (identical to d3_contact_velocity).

⚑ THE PAIR IS THE POINT: `apex_lead_ms` WITH `backoff_mm`.  A large lead with a
sub-millimetre back-off is a plateau, not a retreat, and must not be reported as
one.

⛔ GATE.  This re-implements `d3_contact_velocity`'s loop to reach the series it
does not store, so it MUST reproduce that artifact's per-take `v_star_w100` and
`backoff_mm` for every arm.  If it does not, the trajectories differ and no
timing number here is trustworthy.

⚠ `hold` is degenerate by construction (z is constant, so argmax is arbitrary);
it is reported and must never be read as "parks earliest".
⚑ The demonstration's apex-at-contact is NOT definitional: the cut is
min(t_FT_onset, t_fist_deepest), set by the F/T channel and the FIST, never by
the EE.  So a demo apex_lead of ~0 is an empirical fact about the human.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import eval.d1_arrival as A                                          # noqa: E402
from experiments.d1_kmp import _tgt, comparators                     # noqa: E402
from experiments.d2_arrival import sc_index                          # noqa: E402
from experiments.d2_contact_velocity import (                        # noqa: E402
    QUOTE_W, _at, _slope_series,
)
from experiments.d2_kmp import demo16, in_sep_close                  # noqa: E402
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_loso import GATE_C, KMP_KW, KNN_K, apply_variant, to_base
from experiments.d3_ref_construction import input_sorted_gmr_reference
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold   # noqa: E402
from kmp_core.reactive import (                                      # noqa: E402
    correspondence_gmr_reference, fit_reactive_kmp,
)

OUT = Path("notes/d3/terminal_apex.json")
REF = Path("notes/d3/contact_velocity_d3_recut.json")
ARMS = ("demo", "kmp gated", f"knn k={KNN_K}", "dist", "hold")
PARK_MM = 5.0
LATE_MS = 250.0          # "parked early" bar, stated before running
BUILDER = correspondence_gmr_reference   # gate target used `shipped`

FROZEN = dict(
    question="is v_star measuring a genuine terminal-velocity deficit, or is "
             "it a proxy for an arm that finished early?",
    primary="apex_lead_ms, READ WITH backoff_mm",
    park_mm=PARK_MM, late_bar_ms=LATE_MS,
    prediction=("if the models' apex_lead is small (<~50 ms) then v_star is "
                "measuring a real terminal deceleration and the metric stands; "
                "if it is large (>~250 ms) then 'negative v_star' is largely "
                "'the arm finished long ago' and apex_lead is the better "
                "primary. Written before running."),
    control="the demonstration, unfitted; its apex_lead is the bar",
    commanded="COMMANDED, not executed (§78 / hardware check 2)",
)


def main() -> int:
    subs = subjects()
    demos_tr, demos_sc, feats, meta_all, segs_sc, subj = [], [], [], [], [], []
    for s in subs:
        segs, meta = load_d3(s)
        f = [featurize_take(sg, m) for sg, m in zip(segs, meta)]
        for k, (sg, m) in enumerate(zip(segs, meta)):
            demos_tr.append(demo16(f[k])[:, subsample_hold(f[k])[0]])
            demos_sc.append(demo16(f[k], m, contact_inclusive=True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k]); meta_all.append(m); subj.append(s)
    subj = np.array(subj)
    S = sets(meta_all)
    TR = set(S["train"])
    SC = {i for i in S["score"] if meta_all[i]["cell"] != "A"}

    rows = {a: [] for a in ARMS}
    for s in subs:
        te = np.array([i for i in np.where(subj == s)[0] if i in SC])
        tr = np.array([i for i in np.where(subj != s)[0] if i in TR])
        tr_demos = [demos_tr[i] for i in tr]
        kmp, _ = fit_reactive_kmp(tr_demos, in_sep_close, _tgt,
                                  **{**KMP_KW, "ref_builder": BUILDER})
        X = np.hstack([in_sep_close(d) for d in tr_demos]).T
        Y = np.hstack([_tgt(d) for d in tr_demos]).T
        tree = cKDTree(X)

        for i in te:
            f, m, sc = feats[i], meta_all[i], segs_sc[i]
            idx = sc_index(len(sc["t"]))
            t_idx = np.asarray(sc["t"], float)[idx]
            p_demo = np.asarray(sc["p_ctrl"], float)[idx]
            q_demo = np.asarray(sc["q_ctrl"], float)[idx]
            p0, R_base = f["p0"], f["R_base"]
            n = R.from_quat(q_demo[-1]).as_matrix()[:, 2]
            t_star = float(t_idx[-1])

            s_a = in_sep_close(demos_sc[i])[:, idx]
            pred = np.array([kmp.predict_mean(s_a[:, k])
                             for k in range(s_a.shape[1])]).T
            close_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
            gated = apply_variant(pred, close_a, "gate", GATE_C)
            knn = Y[tree.query(s_a.T, k=KNN_K)[1]].mean(axis=1).T
            cmp_a = comparators(tr_demos, demos_sc[i], len(idx), idx=idx)
            ee = {"demo": p_demo,
                  "kmp gated": to_base(gated, p0, R_base),
                  f"knn k={KNN_K}": to_base(knn, p0, R_base),
                  "dist": to_base(cmp_a["dist"], p0, R_base),
                  "hold": to_base(np.zeros((3, len(idx))), p0, R_base)}

            for a in ARMS:
                P = np.asarray(ee[a], float)
                if P.shape[0] == 3 and P.shape[1] != 3:
                    P = P.T
                z = (P @ n) * 1e3                       # mm along the normal
                j = int(np.nanargmax(z))
                # last index at which |z - z_end| exceeds PARK_MM; everything
                # after it is "parked".  If never, the arm parked immediately.
                far = np.where(np.abs(z - z[-1]) > PARK_MM)[0]
                t_park = t_idx[far[-1]] if far.size else t_idx[0]
                t, v = _slope_series(P, t_idx, n, QUOTE_W)
                rows[a].append(dict(
                    subject=s, segment_idx=int(m["segment_idx"]), cell=m["cell"],
                    apex_lead_ms=round((t_star - t_idx[j]) * 1e3, 1),
                    park_lead_ms=round((t_star - t_park) * 1e3, 1),
                    backoff_mm=round(float(z.max() - z[-1]), 3),
                    v_star_w100=float(_at(t, v, t_star))))
        print(f"  {s}: {len(te)} takes", flush=True)

    # ------------------------------------------------------- reproduction ----
    ref = json.loads(REF.read_text())["arms"]["shipped"]["rows"]
    per, n_cmp = {}, 0
    for a in ARMS:
        R0 = {(r["subject"], r["segment_idx"]): r for r in ref[a]}
        for r in rows[a]:
            o = R0.get((r["subject"], r["segment_idx"]))
            if o is None:
                continue
            # ⚑ PRECISION-AWARE.  `backoff_mm` is stored here at round(...,3),
            # so an exact comparison against the reference's full float fails by
            # up to 5e-4 -- quantisation, not disagreement.  Compare each field
            # at the precision it is STORED at, and keep them separate so a real
            # trajectory difference cannot hide behind a rounding tolerance.
            for k, nd in (("v_star_w100", None), ("backoff_mm", 3)):
                if np.isfinite(o[k]) and np.isfinite(r[k]):
                    ov = o[k] if nd is None else round(o[k], nd)
                    per[k] = max(per.get(k, 0.0), abs(ov - r[k])); n_cmp += 1

    def summ(rs):
        al = np.array([r["apex_lead_ms"] for r in rs], float)
        pl = np.array([r["park_lead_ms"] for r in rs], float)
        bo = np.array([r["backoff_mm"] for r in rs], float)
        return dict(
            n=len(rs),
            apex_lead_ms_median=round(float(np.nanmedian(al)), 1),
            apex_lead_ms_p90=round(float(np.nanpercentile(al, 90)), 1),
            park_lead_ms_median=round(float(np.nanmedian(pl)), 1),
            backoff_mm_median=round(float(np.nanmedian(bo)), 2),
            pct_apex_earlier_than_bar=round(100.0*float(np.mean(al > LATE_MS)), 1),
            pct_backoff_over_5mm=round(100.0 * float(np.mean(bo > 5.0)), 1))

    worst = max(per.values(), default=float("nan"))
    out = dict(
        test="E — apex / park lead time: is v_star the right primary? (§127.20)",
        status="8-fold LOSO refit (shipped builder), re-cut pool",
        frozen_before_running=FROZEN,
        arms={a: summ(rows[a]) for a in ARMS},
        rows=rows,
        reproduction_gate=dict(
            what="per take v_star_w100 and backoff_mm vs contact_velocity_d3_recut (shipped arm)",
            n_values_compared=n_cmp, worst_abs_delta=worst,
            per_field_worst=per,
            passes=bool(n_cmp > 0 and worst < 1e-6)),
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, default=str))

    print(f"\n{'arm':14s} {'apex_lead ms':>13} {'p90':>7} {'park ms':>8} "
          f"{'backoff mm':>11} {'>%dms'%LATE_MS:>8} {'bo>5mm%':>8}")
    for a in ARMS:
        v = out["arms"][a]
        print(f"{a:14s} {v['apex_lead_ms_median']:13.1f} {v['apex_lead_ms_p90']:7.1f} "
              f"{v['park_lead_ms_median']:8.1f} {v['backoff_mm_median']:11.2f} "
              f"{v['pct_apex_earlier_than_bar']:8.1f} {v['pct_backoff_over_5mm']:8.1f}")
    g = out["reproduction_gate"]
    print(f"\nGATE {'PASS' if g['passes'] else 'FAIL'}  worst |Δ| {worst:.3e} "
          f"over {n_cmp} values")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
