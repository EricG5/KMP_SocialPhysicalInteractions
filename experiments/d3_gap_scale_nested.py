#!/usr/bin/env python3
"""D3 W-P3 — NESTED selection of the gap scale.

The problem this fixes (Eric, 2026-08-28)
------------------------------------------
`gap x0.5` was chosen **on results**, from a five-point sweep scored on the same
eight bodies it is now quoted against (§116.5).  That is a tuning result by
construction: the test body participated in the choice.  Reporting it as a
selected operating point without this run would be exactly the failure this
project keeps catching — *a number that looks like a result until you ask where
its selection came from*.

⚑ **`x1` is NOT in that position.**  It was set from the channel definition
(gap is already a distance in metres, so it is left alone) **before** any sweep,
and is therefore already honest.  This run exists to decide whether `x0.5` can
join it.

CONSTRUCTION
-------------
For each **outer** LOSO fold (the held-out body), the scale is selected by an
**inner LOSO over the seven training bodies only**.  The held-out body never
participates in the choice.  Then one model is fitted on all seven at the
selected scale and scored on the held-out body.

    outer fold s:
        for inner body u in (subjects - s):
            for scale g in SCALES:
                fit on (subjects - s - u), score on u
        g*(s) = argmax over g of mean inner arrives-and-on-face %
        fit on (subjects - s) at g*(s), score on s

THE THREE OUTCOMES, PRE-REGISTERED
-----------------------------------
Written into `notes/d3/phase_decision_rule.json` (W-P0) before this ran:

* **inner folds agree AND the nested score matches the x0.5 row** → the
  selection is real; ship the selected scale and quote the NESTED score, never
  the in-sample sweep row.
* **inner folds disagree** → the scale is **NOT IDENTIFIED at n = 8**.  Ship the
  pre-declared `x1`; report the sweep as a measured frontier with `x0.5` named
  as an observed but unselected optimum.
* **nested score below fixed `x1`** → selection costs more than it buys.  Ship
  `x1`.

⚑ All three are publishable.  Only silently quoting the `x0.5` sweep row as if
it had been selected is not.

⚠ **Read the disagreement against the measurement floor, not against zero.**
Permuting the training order alone moves results 4.67 mm / 6.8 pts on a corpus
this size (`d3-measurement-floors`).  Inner folds that "disagree" by less than
that floor are not disagreeing — they are reading noise, which is *itself* the
not-identified verdict.

⛔ Nothing is adopted here.  Reference builder is `invariant` only (§104).

Run::

    experiments/run_guarded.sh experiments.d3_gap_scale_nested          # all 8
    experiments/run_guarded.sh experiments.d3_gap_scale_nested --outer 1  # time it
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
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
from experiments.d3_phase_eval import band_of, in_band               # noqa: E402
from experiments.d3_phase_input import (R_GAP, extend, rollout,      # noqa: E402
                                        terminal)
from experiments.d3_ref_construction import (                        # noqa: E402
    input_sorted_gmr_reference,
)
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold   # noqa: E402
from kmp_core.reactive import fit_reactive_kmp                       # noqa: E402
from experiments.d3_floors import (floor as _floor,  # noqa: F401
                                   source as _fsrc,
                                   control as _control,
                                   control_source as _csrc)  # noqa: E402

OUT = Path("notes/d3/gap_scale_nested.json")
# The candidate set is the PRE-DECLARED sweep grid from d3_gap_scale.py.
# It is not narrowed here — narrowing it on knowledge of the sweep would be the
# same error this run exists to fix, one level up.
SCALES = (0.25, 0.5, 1.0, 2.0, 4.0)
PRIMARY = "arrives_and_on_face_pct"
# ⚑ READ LIVE (§128.6) — was 6.8, a training-order permutation on the retired cut.
FLOOR_PTS = _control("arr_face_pts")   # §130.4: order-invariant builder


def _in_gap(g):
    def f(d, _g=g):
        return np.vstack([d[6:9], d[15:16], _g * d[R_GAP:R_GAP + 1]])
    return f


def score_fold(kmp, g, te, ctx):
    """Score one fitted model on a list of take indices. Returns metric dict."""
    (demos_ex, demos_sc, feats, meta, segs_sc, refs, bands, r_bar) = ctx
    ok, arr_face, al, vs = [], [], [], []
    fn = _in_gap(g)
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

        d_w, _ = rollout(kmp, fn(demos_ex[i])[:, ::SUB], close_w, gap_scale=g)
        d_a, _ = rollout(kmp, fn(demos_sc[i])[:, idx], close_a, gap_scale=g)
        sw = M.score(d_w, true_w, t_w)
        P = to_base(d_a, p0, R_base)
        Pn = np.asarray(P, float)
        if Pn.shape[0] == 3 and Pn.shape[1] != 3:
            Pn = Pn.T
        dd = Rc.inv().apply(Pn[-1] - p_demo[-1]) * 1e3
        xy, gp = landing(marker_in_prop(p_fist, P, q_demo), refs[i])
        ke, _ = eval_instant(gp)
        on_face = bool(face_margin(xy[ke][None])[0] >= 0)
        never = bool(A.score_arrival(P, t_a, sc, m, r_bar)["never_arrives"])
        ok.append(sw["rmse_approach_mm"])
        arr_face.append((not never) and on_face)
        al.append(float(dd[2]))
        vs.append(terminal(P, t_a, nrm, float(t_a[-1]))["v_star"])
    return dict(n=len(te),
                arrives_and_on_face_pct=round(100.0 * float(np.mean(arr_face)), 1),
                rmse_approach_mm=round(float(np.nanmedian(ok)), 2),
                along_mm=round(float(np.nanmedian(al)), 2),
                overshoot_over_10mm_pct=round(
                    100.0 * float(np.mean(np.array(al) > 10.0)), 1),
                v_star_mps=round(float(np.nanmedian(vs)), 4))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--outer", type=int, default=0,
                    help="limit to the first N outer folds (timing runs)")
    ap.add_argument("--resume", action="store_true",
                    help="keep outer folds already in the output file and skip "
                         "them. The file is checkpointed after EVERY outer "
                         "fold, so an interrupted run costs at most one fold.")
    args = ap.parse_args()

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

    ref_mm = {s: np.asarray(v, float)
              for s, v in offset_run()["reference_mm"].items()}
    refs = [ref_mm[s] for s in subj]
    bands = json.load(open("notes/d3/accept_band.json"))["bands"]
    r_bar = np.mean([r_bars[s] for s in subs], axis=0)
    S = sets(meta)
    TR, SC = set(S["train"]), {i for i in S["score"]
                               if meta[i]["cell"] != "A"}
    KMP_KW.update({"ref_builder": input_sorted_gmr_reference})
    ctx = (demos_ex, demos_sc, feats, meta, segs_sc, refs, bands, r_bar)

    out = dict(
        test="D3 W-P3 — nested selection of the gap scale",
        status="EXPLORATORY. Nothing adopted. Reading pre-registered in "
               "notes/d3/phase_decision_rule.json (W-P0).",
        frozen=dict(
            candidate_scales=list(SCALES),
            candidate_set_note="the PRE-DECLARED d3_gap_scale.py grid, not "
                               "narrowed on knowledge of the sweep",
            primary=PRIMARY,
            construction="outer LOSO over 8 bodies; scale selected by inner "
                         "LOSO over the 7 TRAINING bodies only — the held-out "
                         "body never participates in the choice",
            measurement_floor_pts=FLOOR_PTS,
            floor_note="inner folds disagreeing by less than the floor are "
                       "reading noise, which is ITSELF the not-identified "
                       "verdict (d3-measurement-floors)",
            builder="input_sorted_gmr_reference (§104)",
            x1_is_not_selected="x1 was set from the channel definition before "
                               "any sweep and is already honest; this run "
                               "decides only whether x0.5 can join it"),
        outer=[], timing={})

    todo = subs if args.outer <= 0 else subs[:args.outer]
    if args.resume and OUT.exists():
        prev = json.load(open(OUT))
        keep = [o for o in prev.get("outer", []) if o["subject"] in todo]
        if keep:
            out["outer"] = keep
            done = {o["subject"] for o in keep}
            todo = [u for u in todo if u not in done]
            print(f"resuming: {len(keep)} outer fold(s) kept "
                  f"({', '.join(sorted(x[3:5] for x in done))}), "
                  f"{len(todo)} to run", flush=True)
    t00 = time.time()
    for s in todo:
        t0 = time.time()
        pool = [u for u in subs if u != s]
        inner = {g: [] for g in SCALES}
        for u in pool:
            tr = [i for i in range(len(meta))
                  if subj[i] not in (s, u) and i in TR]
            te = [i for i in range(len(meta)) if subj[i] == u and i in SC]
            trd = [demos_tr[i] for i in tr]
            for g in SCALES:
                k, _ = fit_reactive_kmp(trd, _in_gap(g), _tgt,
                                        with_var=True, **KMP_KW)
                inner[g].append(dict(held=u, **score_fold(k, g, te, ctx)))
            print(f"  {s[3:5]} inner {u[3:5]}: "
                  + "  ".join(f"x{g:g}={inner[g][-1][PRIMARY]:.1f}"
                              for g in SCALES), flush=True)
        mean_in = {g: float(np.mean([r[PRIMARY] for r in inner[g]]))
                   for g in SCALES}
        g_star = max(SCALES, key=lambda g: mean_in[g])
        spread = max(mean_in.values()) - min(mean_in.values())

        tr = [i for i in range(len(meta)) if subj[i] != s and i in TR]
        te = [i for i in range(len(meta)) if subj[i] == s and i in SC]
        trd = [demos_tr[i] for i in tr]
        fixed = {}
        for g in (g_star, 0.5, 1.0):
            if g in fixed:
                continue
            k, _ = fit_reactive_kmp(trd, _in_gap(g), _tgt,
                                    with_var=True, **KMP_KW)
            fixed[g] = score_fold(k, g, te, ctx)
        out["outer"].append(dict(
            subject=s, selected_scale=g_star,
            inner_mean=mean_in, inner_spread_pts=round(spread, 2),
            inner_per_body={f"x{g:g}": inner[g] for g in SCALES},
            nested=fixed[g_star], fixed_x05=fixed[0.5], fixed_x1=fixed[1.0]))
        dt = time.time() - t0
        print(f"  {s[3:5]}: selected x{g_star:g}  (inner spread "
              f"{spread:.1f} pts)  nested {PRIMARY}="
              f"{fixed[g_star][PRIMARY]:.1f}  [{dt/60:.1f} min]", flush=True)
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(out, indent=1, default=float))

    # ---------------- verdict ----------------
    sel = [o["selected_scale"] for o in out["outer"]]
    nested = float(np.mean([o["nested"][PRIMARY] for o in out["outer"]]))
    fx05 = float(np.mean([o["fixed_x05"][PRIMARY] for o in out["outer"]]))
    fx1 = float(np.mean([o["fixed_x1"][PRIMARY] for o in out["outer"]]))
    agree = len(set(sel)) == 1
    below_floor = all(o["inner_spread_pts"] < FLOOR_PTS for o in out["outer"])
    if not agree or below_floor:
        verdict = ("NOT IDENTIFIED at n=8 — ship the pre-declared x1; report "
                   "the sweep as a frontier with x0.5 named as an observed but "
                   "UNSELECTED optimum")
    elif nested < fx1:
        verdict = "selection costs more than it buys — ship x1"
    else:
        verdict = (f"selection is real — ship x{sel[0]:g} and quote the NESTED "
                   f"score, never the in-sample sweep row")
    out["verdict"] = dict(
        selected_per_fold={o["subject"]: o["selected_scale"]
                           for o in out["outer"]},
        unanimous=agree,
        all_inner_spreads_below_floor=below_floor,
        mean_nested=round(nested, 2), mean_fixed_x05=round(fx05, 2),
        mean_fixed_x1=round(fx1, 2), text=verdict)
    out["timing"] = dict(total_min=round((time.time() - t00) / 60, 1),
                         outer_folds=len(out["outer"]))
    OUT.write_text(json.dumps(out, indent=1, default=float))

    print("\n================ VERDICT ================")
    print(f"selected per fold : {dict(out['verdict']['selected_per_fold'])}")
    print(f"unanimous         : {agree}")
    print(f"all spreads < {FLOOR_PTS} pts floor : {below_floor}")
    print(f"mean {PRIMARY}: nested {nested:.2f} | "
          f"fixed x0.5 {fx05:.2f} | fixed x1 {fx1:.2f}")
    print(f"\n{verdict}")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
