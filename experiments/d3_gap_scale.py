#!/usr/bin/env python3
"""D3 — is the closed-loop gap result an artifact of ONE channel scale?

``d3_phase_input`` froze the gap channel at **metres, unscaled**, on the grounds
that it is a distance in the same units as separation.  That is a defensible
choice but it is still *a* choice, and ``fit_reactive_kmp`` uses one kernel width
over the whole input vector — so the channel's numeric scale sets its weight.
⚑ **A result that holds at exactly one scale is a tuning result.**  This sweeps
it.

Two things are measured, and the second is the one that could kill the idea:

1. **Scale sensitivity** — gap × {0.25, 0.5, 1, 2, 4}.  The frozen arm is ×1.
   If the composite (arrives ∧ on-face) and ``v*`` gains survive across the
   sweep, the choice was not load-bearing.  If they peak sharply at ×1, the
   §98-style honest statement is that the arm is tuned and the number does not
   travel.
2. **Does the closed loop drive itself OFF-SUPPORT?**  A feedback law cloned
   open-loop is queried, at test time, at states it generated itself.  For every
   take the distance to the nearest training input is measured **twice** — once
   along the teacher-forced query path and once along the rolled-out one — and
   the ratio is the closed loop's own drift.  ⚑ A ratio > 1 does not by itself
   condemn the arm; a ratio that grows with rollout *length* does, because that
   is compounding.  Both are reported.

Everything else is inherited from ``d3_phase_input`` unchanged: folds, admission
pools, gate, reference builder, hyperparameters.  Only the gap scale moves.

Run::

    OMP_NUM_THREADS=1 python3 -m experiments.d3_gap_scale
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
import eval.d1_metrics as M                                          # noqa: E402
from experiments.d1_arrival import to_base                           # noqa: E402
from experiments.d1_kmp import SUB, _tgt                             # noqa: E402
from experiments.d2_arrival import sc_index                          # noqa: E402
from experiments.d2_kmp import KMP_KW, demo16                        # noqa: E402
from experiments.d2_prop_face import (eval_instant, face_margin,     # noqa: E402
                                      landing, marker_in_prop)
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_contact_offset import run as offset_run          # noqa: E402
from experiments.d3_phase_input import (GATE_C, R_GAP, extend,       # noqa: E402
                                        open_loop, rollout, terminal)
from experiments.d3_ref_construction import (                        # noqa: E402
    input_sorted_gmr_reference,
)
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold   # noqa: E402
from kmp_core.reactive import fit_reactive_kmp                       # noqa: E402

OUT = Path("notes/d3/gap_scale.json")
SCALES = [0.25, 0.5, 1.0, 2.0, 4.0]     # 1.0 is the frozen arm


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
            ex = extend(demo16(f[k]), f[k], False)
            demos_ex.append(ex)
            demos_tr.append(ex[:, subsample_hold(f[k])[0]])
            demos_sc.append(extend(demo16(f[k], m, contact_inclusive=True),
                                   f[k], True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k]); meta.append(m); subj.append(s)
    subj = np.array(subj)
    refs = {s: np.asarray(v, float) for s, v in offset_run()["reference_mm"].items()}
    r_bar = np.mean([r_bars[s] for s in subs], axis=0)
    S = sets(meta)
    TR = set(S["train"])
    SC = {i for i in S["score"] if meta[i]["cell"] != "A"}

    base_kw = dict(KMP_KW)
    KMP_KW.clear()
    KMP_KW.update({**base_kw, "ref_builder": input_sorted_gmr_reference})

    out_rows = {f"gap x{g:g}": [] for g in SCALES}
    support = {f"gap x{g:g}": [] for g in SCALES}

    for g in SCALES:
        tag = f"gap x{g:g}"

        def in_gap_s(d, _g=g):
            return np.vstack([d[6:9], d[15:16], _g * d[R_GAP:R_GAP + 1]])

        for s in subs:
            te = [i for i in np.where(subj == s)[0] if i in SC]
            tr = [i for i in np.where(subj != s)[0] if i in TR]
            tr_demos = [demos_tr[i] for i in tr]
            kmp, _ = fit_reactive_kmp(tr_demos, in_gap_s, _tgt, with_var=True,
                                      **KMP_KW)
            tree = cKDTree(np.hstack([in_gap_s(d) for d in tr_demos]).T)

            for i in te:
                f, m, sc = feats[i], meta[i], segs_sc[i]
                p0, R_base = f["p0"], f["R_base"]
                t_w = f["t_rel"][::SUB]
                true_w = demos_ex[i][0:3, ::SUB]
                close_w = f["closing_mps"][::SUB][:true_w.shape[1]]

                idx = sc_index(len(sc["t"]))
                t_a = np.asarray(sc["t"], float)[idx]
                p_fist = np.asarray(sc["p_obs"], float)[idx]
                p_demo = np.asarray(sc["p_ctrl"], float)[idx]
                q_demo = np.asarray(sc["q_ctrl"], float)[idx]
                close_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
                Rc = R.from_quat(q_demo[-1])
                nrm = Rc.as_matrix()[:, 2]

                S_w = in_gap_s(demos_ex[i])[:, ::SUB]
                S_a = in_gap_s(demos_sc[i])[:, idx]
                d_w, _ = rollout(kmp, S_w, close_w, gap_scale=g)
                d_a, _ = rollout(kmp, S_a, close_a, gap_scale=g)

                # off-support: the rolled-out query path vs the teacher-forced one
                Q = S_w.copy()
                corr = np.zeros(3)
                for k in range(Q.shape[1]):
                    Q[4, k] = g * float(np.linalg.norm(S_w[:3, k] - corr))
                    corr = d_w[:, k]
                d_tf = float(np.median(tree.query(S_w.T, k=1)[0]))
                d_cl = float(np.median(tree.query(Q.T, k=1)[0]))

                sw = M.score(d_w, true_w, t_w)
                P = to_base(d_a, p0, R_base)
                Pn = np.asarray(P, float)
                if Pn.shape[0] == 3 and Pn.shape[1] != 3:
                    Pn = Pn.T
                dd = Rc.inv().apply(Pn[-1] - p_demo[-1]) * 1e3
                xy, gp = landing(marker_in_prop(p_fist, P, q_demo), refs[s])
                ke, _ = eval_instant(gp)
                arr = A.score_arrival(P, t_a, sc, m, r_bar)

                rec = dict(subject=s, segment_idx=int(m["segment_idx"]),
                           rmse_approach_mm=sw["rmse_approach_mm"],
                           place_mm=float(np.hypot(dd[0], dd[1])),
                           along_mm=float(dd[2]),
                           on_face=bool(face_margin(xy[ke][None])[0] >= 0),
                           face_xy=[float(xy[ke][0]), float(xy[ke][1])],
                           never_arrives=bool(arr["never_arrives"]),
                           n_steps=int(Q.shape[1]))
                rec.update(terminal(P, t_a, nrm, float(t_a[-1])))
                out_rows[tag].append(rec)
                support[tag].append(dict(subject=s, teacher=d_tf, closed=d_cl,
                                         ratio=d_cl / max(d_tf, 1e-9),
                                         n_steps=int(Q.shape[1])))
        print(f"  {tag} done", flush=True)

    KMP_KW.clear(); KMP_KW.update(base_kw)

    summary = {}
    for tag, r in out_rows.items():
        sp = support[tag]
        rat = np.array([x["ratio"] for x in sp], float)
        ln = np.array([x["n_steps"] for x in sp], float)
        summary[tag] = dict(
            n=len(r),
            arrives_and_on_face_pct=round(100.0 * float(np.mean(
                [(not x["never_arrives"]) and x["on_face"] for x in r])), 1),
            on_face_pct=round(100.0 * float(np.mean(
                [x["on_face"] for x in r])), 1),
            never_arrives_rate=round(float(np.mean(
                [x["never_arrives"] for x in r])), 4),
            rmse_approach_mm=round(float(np.nanmedian(
                [x["rmse_approach_mm"] for x in r])), 2),
            place_mm=round(float(np.nanmedian([x["place_mm"] for x in r])), 2),
            along_mm=round(float(np.nanmedian([x["along_mm"] for x in r])), 2),
            v_star_mps=round(float(np.nanmedian([x["v_star"] for x in r])), 4),
            support_ratio_closed_over_teacher=round(float(np.median(rat)), 3),
            support_ratio_p90=round(float(np.percentile(rat, 90)), 3),
            # compounding check: does drift GROW with rollout length?
            rho_ratio_vs_length=round(float(np.corrcoef(ln, rat)[0, 1]), 3))

    out = dict(
        test="D3 — gap-channel scale sweep + closed-loop off-support drift",
        status="EXPLORATORY sensitivity check on d3_phase_input's frozen arm",
        frozen=dict(
            frozen_arm="gap x1 (metres, unscaled) — the arm d3_phase_input quotes",
            scales=SCALES,
            question_1="does the composite / v* gain survive the channel scale, "
                       "or is x1 a tuned peak?",
            question_2="does the closed loop query itself off-support, and does "
                       "the drift COMPOUND with rollout length? A ratio > 1 is "
                       "not condemning; a ratio that grows with length is.",
            everything_else="folds, pools, gate, reference builder and "
                            "hyperparameters inherited unchanged"),
        baseline_P0=dict(arrives_and_on_face_pct=76.6, on_face_pct=97.2,
                         never_arrives_rate=0.234, rmse_approach_mm=24.75,
                         place_mm=17.87, along_mm=-12.64, v_star_mps=0.0204,
                         source="notes/d3/phase_input.json"),
        summary=summary, rows=out_rows, support=support)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, default=float))

    print(f"\n{'arm':12} {'arr+face':>9} {'onface':>7} {'never':>7} {'RMSE':>7} "
          f"{'place':>7} {'along':>7} {'v*':>8} {'supp':>6} {'rho(len)':>9}")
    print(f"{'P0 (base)':12} {76.6:8.1f}% {97.2:6.1f}% {0.234:7.3f} {24.75:7.2f} "
          f"{17.87:7.2f} {-12.64:7.2f} {0.0204:8.4f} {'—':>6} {'—':>9}")
    for tag in summary:
        r = summary[tag]
        print(f"{tag:12} {r['arrives_and_on_face_pct']:8.1f}% "
              f"{r['on_face_pct']:6.1f}% {r['never_arrives_rate']:7.3f} "
              f"{r['rmse_approach_mm']:7.2f} {r['place_mm']:7.2f} "
              f"{r['along_mm']:7.2f} {r['v_star_mps']:8.4f} "
              f"{r['support_ratio_closed_over_teacher']:6.2f} "
              f"{r['rho_ratio_vs_length']:9.3f}")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
