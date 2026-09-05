#!/usr/bin/env python3
"""D3 — the PERSON CURVE on the phase-input frontier: does "bodies buy" change?

Why this run, and why it is motivated by a measurement rather than by completeness
-----------------------------------------------------------------------------------
§116.7 measured the gap channel's **identity cost** — what an unseen body costs
against volume-matched controls — rising from **0.25** control sd on the shipped
input to **0.94** at ``gap x0.5`` and **1.34** at ``gap x1``.  Recruitment is
scored on exactly that quantity: §89.2's *"bodies buy 19–31× more than takes"* and
§108's *"covariance is the channel bodies buy"* are claims about how error and
coverage fall as **bodies** are added.  ⚑ **A measured jump in what an unseen body
costs is a direct reason to expect the curve to differ under this input**, so this
is the outstanding piece of the structural story, not a box to tick.

⚑ **AND IT IS THE STRUCTURAL AXIS, NOT THE TRACKING ONE.**  §116.6 found a plain
k-NN matching the frontier on arrival; §76 and §89.5 have always put the
contribution in smoothness, calibrated uncertainty and *how the model degrades*,
never in tracking parity.  The person curve is a degradation-shape measurement,
so it is on the axis that carries the claim.

Design — inherited from ``d3_ntrain_curve_n8`` unmodified
----------------------------------------------------------
Same ``KS``, same ``N_DRAW`` = 4, same ``SEED``, same volume-matched budget rule
(the **minimum** takes any one body contributes — §104.3's trap, where a median
budget silently dropped four of eight folds), same two sub-arms, same
``invariant`` reference builder (order floor 0.000, §104 — at small ``k`` the
shipped arm's ±4.4 mm floor would be a large fraction of the effect).

⚑ **THE P0 ARM RUNS THROUGH ``d3_loso._fold`` UNMODIFIED**, with a **fresh RNG
seeded identically per input arm and the same loop order**, so its draws are the
same draws.  That makes it a **reproduction gate against
``ntrain_curve_n8.json``** rather than a re-implementation that merely ought to
agree.  The gap arms use a sibling fold that differs *only* by rolling the input
out closed-loop.

READING RULES INHERITED, ALL BINDING
--------------------------------------
1. ⚑ **Draw the saturation null WITHIN fold** (§89.2) — the pooled spread is
   dominated by *which body is tested*, and reading the wrong one inverted the
   conclusion on D2 (10.9 pts pooled vs 0.95 within fold).
2. ⚑ **Report accuracy, coverage and covariance SEPARATELY** — the prediction is
   about their *divergence*.
3. ⛔ **Never quote a saturation figure without the worst fold attached** (§89.5).
4. ⚑ ``natural`` grows bodies AND volume together; ``volume_matched`` holds takes
   fixed.  Their difference is what separates *more people* from *more data*.
5. ⛔ ``cov`` and ``dsup`` are functions of the input space (§90.3) — compare them
   **along k within an arm**, never **across arms**.  The cross-arm uncertainty
   quantity is amplification (§116.7), which cancels the input space.

Pre-registered, frozen before running
---------------------------------------
* **The curve SHAPE is unchanged by the input** — accuracy flat past k = 2 on all
  three arms.
* **The gap arms sit BELOW P0 at small k and converge by k = 7** — i.e. the
  §116.7 identity cost shows up as a *steeper* curve, because a feedback law has
  more to learn about an unfamiliar body.
⛔ **If the gap arms are flat and P0 is not, the identity cost is not a coverage
effect and §116.7 needs a different explanation.  Both outcomes are results.**

⚑ **~6 h of fits.  Checkpoints after every cell and resumes** — the shipped curve
was killed mid-run once and lost everything.

Run::

    experiments/run_guarded.sh experiments.d3_phase_curve
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import eval.d1_arrival as A                                          # noqa: E402
import eval.d1_metrics as M                                          # noqa: E402
import experiments.d3_loso as L                                      # noqa: E402
from experiments.d1_arrival import to_base                           # noqa: E402
from experiments.d1_kmp import SUB, _tgt                             # noqa: E402
from experiments.d2_arrival import sc_index                          # noqa: E402
from experiments.d2_kmp import demo16                                # noqa: E402
from experiments.d2_prop_face import (eval_instant, face_margin,     # noqa: E402
                                      landing, marker_in_prop)
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_contact_offset import run as offset_run          # noqa: E402
from experiments.d3_phase_input import R_GAP, extend, rollout        # noqa: E402
from experiments.d3_ref_construction import (                        # noqa: E402
    input_sorted_gmr_reference,
)
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold   # noqa: E402
from kmp_core.reactive import fit_reactive_kmp                       # noqa: E402

OUT = Path("notes/d3/phase_curve.json")
KS = (1, 2, 3, 4, 7)
N_DRAW = 4
SEED = 20260825                      # ⚑ same as d3_ntrain_curve_n8 — the gate
GAP_SCALES = (0.5, 1.0)
INPUT_ARMS = ["P0"] + [f"gap x{g:g}" for g in GAP_SCALES]


def _in_gap(g):
    def f(d, _g=g):
        return np.vstack([d[6:9], d[15:16], _g * d[R_GAP:R_GAP + 1]])
    return f


def fold_gap(demos_tr, demos_ex, demos_sc, feats, meta, segs_sc, tr, te,
             r_bar, refs, subj, in_fn, gap_scale):
    """Sibling of ``d3_loso._fold`` differing ONLY by the closed-loop rollout.

    Returns the same four quantities the curve consumes, so the two paths are
    interchangeable at the call site and the P0 arm can keep using the shipped
    one.
    """
    tr_demos = [demos_tr[i] for i in tr]
    kmp, _ = fit_reactive_kmp(tr_demos, in_fn, _tgt, with_var=True, **L.KMP_KW)
    tree = cKDTree(np.hstack([in_fn(d) for d in tr_demos]).T)

    rm, fr, face, cov, dsup = [], [], [], [], []
    for i in te:
        f, m, sc = feats[i], meta[i], segs_sc[i]
        p0, R_base = f["p0"], f["R_base"]
        true = demos_ex[i][0:3, ::SUB]
        t_w = f["t_rel"][::SUB]
        close_w = f["closing_mps"][::SUB][:true.shape[1]]
        s_w = in_fn(demos_ex[i])[:, ::SUB]
        pred, var = rollout(kmp, s_w, close_w, gap_scale=gap_scale)
        sw = M.score(pred, true, t_w)
        rm.append(sw["rmse_approach_mm"]); fr.append(sw["frac_err_approach"])
        cov.append(float(np.median(var)))

        # the queries the arm ACTUALLY visits — support must be read there
        Q = s_w.copy(); corr = np.zeros(3)
        for j in range(Q.shape[1]):
            Q[4, j] = gap_scale * float(np.linalg.norm(s_w[:3, j] - corr))
            corr = pred[:, j]
        dsup.append(float(np.median(tree.query(Q.T, k=1)[0])))

        idx = sc_index(len(sc["t"]))
        s_a = in_fn(demos_sc[i])[:, idx]
        close_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
        d_a, _ = rollout(kmp, s_a, close_a, gap_scale=gap_scale)
        P = to_base(d_a, p0, R_base)
        xy, gp = landing(marker_in_prop(np.asarray(sc["p_obs"], float)[idx], P,
                                        np.asarray(sc["q_ctrl"], float)[idx]),
                         refs[subj[i]])
        ke, _ = eval_instant(gp)
        face.append(float(face_margin(xy[ke][None])[0]))

    return dict(windowed={"kmp_gated": dict(
                    rmse_approach_mm=float(np.median(rm)),
                    frac_err_approach=float(np.median(fr)))},
                on_face_pct={"kmp_gated": round(
                    100.0 * float(np.mean(np.array(face) >= 0)), 1)},
                cov_median=float(np.median(cov)),
                support_dist_median=float(np.median(dsup)))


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
    args = (demos_tr, demos_ex, demos_sc, feats, meta, segs_sc)
    S = sets(meta)
    TR = set(S["train"])
    SC = {i for i in S["score"] if meta[i]["cell"] != "A"}
    base_kw = dict(L.KMP_KW)
    L.KMP_KW.update(ref_builder=input_sorted_gmr_reference)
    per_body = int(min(len([i for i in TR if subj[i] == s]) for s in subs))

    out = dict(
        test="D3 — person curve on the phase-input FRONTIER (P0 / gap x0.5 / gap x1)",
        motivation="§116.7 measured identity cost rising 0.25 -> 0.94 -> 1.34 "
                   "control sd across the frontier; recruitment is scored on "
                   "exactly that quantity",
        preregistered=dict(
            shape="curve SHAPE unchanged by the input — accuracy flat past k=2 "
                  "on all three arms",
            level="gap arms BELOW P0 at small k, converging by k=7 — the §116.7 "
                  "identity cost showing up as a steeper curve",
            falsifier="if the gap arms are flat and P0 is not, the identity cost "
                      "is not a coverage effect and §116.7 needs another "
                      "explanation. Both outcomes are results.",
            null="within fold (§89.2)", n_draws=N_DRAW, ks=list(KS),
            reference_arm="invariant (order floor 0.000, §104)",
            volume_matched_budget_takes=per_body,
            gate="the P0 arm runs through d3_loso._fold UNMODIFIED with an "
                 "identically seeded RNG and loop order, so it must reproduce "
                 "ntrain_curve_n8.json",
            not_comparable="cov and dsup are functions of the input space "
                           "(§90.3) — compare along k WITHIN an arm, never "
                           "across arms; use amplification (§116.7) for that"),
        cells={})

    if OUT.exists():
        prev = json.loads(OUT.read_text()).get("cells", {})
        for a, sub in prev.items():
            out["cells"].setdefault(a, {})
            for b, cs in sub.items():
                out["cells"][a].setdefault(b, {}).update(cs)
        print(f"resuming — have { {a: {b: sorted(c) for b, c in v.items()} for a, v in out['cells'].items()} }",
              flush=True)

    for ia in INPUT_ARMS:
        gscale = None if ia == "P0" else float(ia.split("x")[1])
        in_fn = None if ia == "P0" else _in_gap(gscale)
        out["cells"].setdefault(ia, {})
        for arm in ("volume_matched", "natural"):
            # ⚑ FRESH rng PER SUB-ARM, not per input arm — and this is not a
            # style choice, it is what the reference artifact actually did.
            #
            # `d3_ntrain_curve_n8.py` READS as one continuous RNG across both
            # sub-arms, but `ntrain_curve_n8.json` was not produced that way: its
            # own comment records that `natural` was already done when
            # `volume_matched` was added, and its cached-cell `continue` fires
            # BEFORE the per-subject loop, so a skipped cell does NOT advance the
            # RNG.  Each shipped arm was therefore drawn from a FRESH SEED at its
            # own start.  ⛔ Reproducing it with one continuous RNG matches
            # `volume_matched` exactly (0.00e+00) and misses `natural` by up to
            # 1.97 mm — which is exactly what the early gate check found.
            #
            # ⚑ It also matters independently of the gate: the three input arms
            # must see the SAME body draws for the frontier comparison to be
            # paired, and a fresh RNG per (input arm, sub-arm) guarantees that.
            rng = np.random.default_rng(SEED)
            out["cells"][ia].setdefault(arm, {})
            for k in KS:
                done = str(k) in out["cells"][ia][arm]
                rows = []
                for s in subs:
                    others = [o for o in subs if o != s]
                    combos = list(itertools.combinations(others, k))
                    pick = [combos[i] for i in rng.choice(
                        len(combos), size=min(N_DRAW, len(combos)), replace=False)]
                    te = np.array([i for i in np.where(subj == s)[0] if i in SC])
                    for c in pick:
                        tr = [i for i in TR if subj[i] in c]
                        if arm == "volume_matched" and len(tr) > per_body:
                            tr = list(rng.choice(tr, size=per_body, replace=False))
                        if done:
                            continue          # rng consumed, cell already stored
                        fd = (L._fold(*args, np.array(tr), te, r_bar, refs, subj)
                              if ia == "P0" else
                              fold_gap(*args, np.array(tr), te, r_bar, refs,
                                       subj, in_fn, gscale))
                        w = fd["windowed"]["kmp_gated"]
                        rows.append(dict(fold=s, bodies=list(c), n_train=len(tr),
                                         rmse=w["rmse_approach_mm"],
                                         frac=w["frac_err_approach"],
                                         on_face=fd["on_face_pct"]["kmp_gated"],
                                         cov=fd["cov_median"],
                                         dsup=fd["support_dist_median"]))
                if done:
                    print(f"{ia:9} {arm:14} k={k}  (cached; rng advanced)",
                          flush=True)
                    continue
                wf = [np.ptp([r["rmse"] for r in rows if r["fold"] == s])
                      for s in subs if sum(r["fold"] == s for r in rows) > 1]
                wf_of = [np.ptp([r["on_face"] for r in rows if r["fold"] == s])
                         for s in subs if sum(r["fold"] == s for r in rows) > 1]
                cell = dict(
                    n_fits=len(rows),
                    n_train_median=int(np.median([r["n_train"] for r in rows])),
                    rmse=round(float(np.mean([r["rmse"] for r in rows])), 3),
                    frac=round(float(np.mean([r["frac"] for r in rows])), 4),
                    on_face=round(float(np.mean([r["on_face"] for r in rows])), 2),
                    cov=round(float(np.mean([r["cov"] for r in rows])), 5),
                    dsup=round(float(np.mean([r["dsup"] for r in rows])), 6),
                    within_fold_spread_rmse=round(float(np.mean(wf)), 3) if wf else None,
                    within_fold_spread_on_face=round(float(np.mean(wf_of)), 3) if wf_of else None,
                    pooled_spread_on_face=round(float(np.ptp([r["on_face"] for r in rows])), 2),
                    per_fold={s: dict(
                        rmse=round(float(np.mean([r["rmse"] for r in rows if r["fold"] == s])), 2),
                        on_face=round(float(np.mean([r["on_face"] for r in rows if r["fold"] == s])), 1))
                        for s in subs})
                out["cells"][ia][arm][str(k)] = cell
                out["status"] = "PARTIAL — checkpointed after each cell"
                OUT.parent.mkdir(parents=True, exist_ok=True)
                OUT.write_text(json.dumps(out, indent=1))
                print(f"{ia:9} {arm:14} k={k}  n_tr {cell['n_train_median']:3d}  "
                      f"rmse {cell['rmse']:6.2f}  on-face {cell['on_face']:5.2f}  "
                      f"cov {cell['cov']:.5f}  dsup {cell['dsup']:.5f}  "
                      f"| within-fold rmse {cell['within_fold_spread_rmse']} "
                      f"on-face {cell['within_fold_spread_on_face']}", flush=True)

    L.KMP_KW.clear(); L.KMP_KW.update(base_kw)

    # ---- reproduction gate: P0 vs the shipped curve ----
    gate = []
    ref = json.load(open("notes/d3/ntrain_curve_n8.json"))["cells"]
    for arm in ("volume_matched", "natural"):
        for k in KS:
            a = out["cells"]["P0"].get(arm, {}).get(str(k))
            b = ref.get(arm, {}).get(str(k))
            if a and b:
                # ⚑ GATE ON `cov`, NOT `rmse`.  Some shipped cells store rmse
                # rounded to 2 dp (they carry a `source` key and were written by
                # an earlier revision), so an rmse gate at 1e-9 reports a
                # spurious ~4e-3 FAIL on those cells alone.  `cov` is carried at
                # full precision in BOTH artifacts and is the more sensitive
                # discriminator of a differing draw anyway — it moved 3.6 -> 0.3
                # across the curve while rmse moved 30.6 -> 25.9.
                gate.append(dict(arm=arm, k=k, got=a["cov"], want=b["cov"],
                                 d=abs(a["cov"] - b["cov"]),
                                 rmse_got=a["rmse"], rmse_want=b["rmse"]))
    worst = max((g["d"] for g in gate), default=float("nan"))
    out["reproduction_gate"] = dict(
        what="P0 cells vs ntrain_curve_n8.json (same seed, same draw order) — compared on `cov`, which both artifacts carry at full precision",
        worst_abs_delta_cov=worst, passes=bool(worst < 1e-9), cells=gate,
        note="gated on cov: some shipped rmse cells are stored at 2 dp")
    out["status"] = "COMPLETE"
    OUT.write_text(json.dumps(out, indent=1))
    print(f"\nreproduction gate (P0 vs ntrain_curve_n8, on cov): worst |Δ| = {worst:.3e} "
          f"{'PASS' if worst < 1e-9 else 'FAIL'}")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
