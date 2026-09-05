#!/usr/bin/env python3
"""D3 — does the closed-loop GAP arm keep §70's amplification gate?

Why this run is required, not optional
---------------------------------------
§91 withdrew the estimator's behavioural case; what survived is **calibrated
uncertainty alone** (§70, §89.5).  Any change to the INPUT changes the space that
uncertainty is measured in, so an input change cannot be adopted without
re-running this gate — that is exactly what §95 did to the §94 rate arm, and the
rate arm **failed** (amplification 0.59) and was not adopted.

⚑ **The bar here is NOT "amplification > 1".**  §111's run already found the
shipped D3 arm **below 1 on five of eight folds** (median 0.66, min 0.457).  The
calibrated-uncertainty claim is *already* not replicating on D3.  So the question
this run answers is the comparative one:

    does the gap channel make the model's self-report BETTER or WORSE
    at tracking its own error, against the shipped input on the same folds?

Reading it as a pass/fail against 1.0 would score the corpus, not the arm.

Design — inherited from ``d3_amplification`` unmodified
-------------------------------------------------------
Same eight folds, same admission pools, same ``invariant`` reference builder
(§104's order floor swings median covariance 0.325→2.654 under the shipped one —
larger than the effect), same **8 volume-matched control draws read against their
SPREAD** (§97), same degenerate cell, same seed.  ⚑ **The P0 arm is a
reproduction gate**: with the same seed and draw order it must reproduce
``notes/d3/amplification.json``'s ``invariant`` folds exactly.

⚑ THE ONE THING THAT MAKES THIS COMPARABLE ACROSS ARMS
--------------------------------------------------------
Raw ``cov_median`` and ``support_dist`` are **functions of the input space** and
are NOT comparable between a 4-D and a 5-D input (§90.3).  **Amplification is
not** — it is a ratio of ratios, each arm scored against **its own**
volume-matched controls, so the input space cancels.  That is what licenses the
comparison, and it is the same argument §95 used to compare the rate arm.

⚑ THE UNCERTAINTY IS READ ALONG THE ROLLED-OUT QUERY PATH
-----------------------------------------------------------
The gap arm is a feedback law: at deployment it is queried at states it generated
itself.  Reading eq.26 along the *teacher-forced* path would score a trajectory
the arm never visits.  All channels — eq.26 and both k-NN proxies — are therefore
evaluated on the **same rolled-out queries**, so the comparison between channels
is held fixed while only the estimator changes.

Run::

    experiments/run_guarded.sh experiments.d3_phase_covariance
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import eval.d1_metrics as M                                          # noqa: E402
import experiments.d3_loso as L                                      # noqa: E402
from experiments.d1_kmp import SUB, _tgt                             # noqa: E402
from experiments.d2_kmp import demo16                                # noqa: E402
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_phase_input import (R_GAP, extend, in_p0,        # noqa: E402
                                        rollout)
from experiments.d3_ref_construction import (                        # noqa: E402
    input_sorted_gmr_reference,
)
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold   # noqa: E402
from kmp_core.reactive import fit_reactive_kmp                       # noqa: E402

OUT = Path("notes/d3/phase_covariance.json")
N_CONTROL = 8
SEED = 20260826          # ⚑ same as d3_amplification — the gate depends on it
KNN_K = 100
GAP_SCALES = (0.5, 1.0)  # the §116.6 FRONTIER — both operating points


def _in_gap(g):
    def f(d, _g=g):
        return np.vstack([d[6:9], d[15:16], _g * d[R_GAP:R_GAP + 1]])
    return f


# ⚑ The FRONTIER, not a point (§116.5/§116.6): amplification is the one
# uncertainty quantity comparable across input dimensionalities, so it is what
# prices the trade surface rather than a single chosen weight.
ARMS = ([("P0 [sep,closing]", in_p0, None)]
        + [(f"gap x{g:g} (closed loop)", _in_gap(g), g) for g in GAP_SCALES])


def score_split(demos_tr, demos_ex, feats, tr_idx, te_idx, in_fn, gap_scale):
    """Approach RMSE + all three uncertainty channels on one train/test split."""
    tr_demos = [demos_tr[i] for i in tr_idx]
    kmp, _ = fit_reactive_kmp(tr_demos, in_fn, _tgt, with_var=True, **L.KMP_KW)
    X = np.hstack([in_fn(d) for d in tr_demos]).T
    Y = np.hstack([_tgt(d) for d in tr_demos]).T
    tree = cKDTree(X)

    err_kmp, err_knn = [], []
    u_eq26, u_distk, u_var, dsup = [], [], [], []
    for i in te_idx:
        s_w = in_fn(demos_ex[i])[:, ::SUB]
        true = demos_ex[i][0:3, ::SUB]
        t_w = feats[i]["t_rel"][::SUB]
        close_w = feats[i]["closing_mps"][::SUB][:true.shape[1]]

        if gap_scale is not None:
            pred, var = rollout(kmp, s_w, close_w, gap_scale=gap_scale)
            # the queries the arm ACTUALLY visits — rebuilt from its own output
            Q = s_w.copy()
            corr = np.zeros(3)
            for j in range(Q.shape[1]):
                Q[4, j] = gap_scale * float(np.linalg.norm(s_w[:3, j] - corr))
                corr = pred[:, j]
        else:
            pv = [kmp.predict_mean_var(s_w[:, j]) for j in range(s_w.shape[1])]
            pred = np.array([p[0] for p in pv]).T
            var = np.array([float(np.trace(p[1])) for p in pv])
            Q = s_w

        err_kmp.append(M.score(pred, true, t_w)["rmse_approach_mm"])
        u_eq26.append(float(np.median(var)))

        d, nb = tree.query(Q.T, k=KNN_K)
        err_knn.append(M.score(Y[nb].mean(axis=1).T, true, t_w)["rmse_approach_mm"])
        u_distk.append(float(np.median(d[:, -1])))
        u_var.append(float(np.median(Y[nb].var(axis=1).sum(axis=1))))
        dsup.append(float(np.median(d[:, 0])))

    return dict(appr_kmp_mm=float(np.median(err_kmp)),
                appr_knn_mm=float(np.median(err_knn)),
                kmp_eq26=float(np.median(u_eq26)),
                knn_distk=float(np.median(u_distk)),
                knn_var=float(np.median(u_var)),
                support_dist=float(np.median(dsup)),
                n_test=int(len(te_idx)), n_train=int(len(tr_idx)))


def main() -> int:
    subs = subjects()
    demos_tr, demos_ex, feats, meta, subj = [], [], [], [], []
    for s in subs:
        segs, m_ = load_d3(s)
        for sg, m in zip(segs, m_):
            f = featurize_take(sg, m)
            ex = extend(demo16(f), f, False)
            demos_ex.append(ex)
            demos_tr.append(ex[:, subsample_hold(f)[0]])
            feats.append(f); meta.append(m); subj.append(s)
    subj = np.array(subj)
    S = sets(meta)
    TR = set(S["train"])
    SC = {i for i in S["score"] if meta[i]["cell"] != "A"}
    base_kw = dict(L.KMP_KW)
    L.KMP_KW.clear()
    L.KMP_KW.update({**base_kw, "ref_builder": input_sorted_gmr_reference})

    keys = ("appr_kmp_mm", "appr_knn_mm", "kmp_eq26", "knn_distk", "knn_var",
            "support_dist")
    rng_master = np.random.default_rng(SEED)
    pool = np.array(sorted(TR))
    scr = np.array(sorted(SC))

    out = dict(
        test="D3 — does the closed-loop GAP arm keep §70's amplification gate?",
        status="EXPLORATORY — the gate any input change must pass before adoption",
        frozen=dict(
            bar="COMPARATIVE, not pass/fail against 1.0 — the shipped D3 arm is "
                "already below 1 on 5 of 8 folds (§111). The question is whether "
                "the gap channel makes self-report better or worse.",
            design="inherited from d3_amplification unmodified: same folds, "
                   "pools, invariant builder, 8 volume-matched control draws "
                   "read against their SPREAD (§97), degenerate cell, seed",
            seed=SEED, n_control=N_CONTROL, knn_k=KNN_K, gap_scales=list(GAP_SCALES),
            comparability="raw cov_median / support_dist are NOT comparable "
                          "across input dimensionalities (§90.3); AMPLIFICATION "
                          "is, because each arm is scored against its OWN "
                          "volume-matched controls and the input space cancels",
            rolled_out="all channels evaluated on the queries the closed-loop "
                       "arm ACTUALLY visits, not the teacher-forced path",
            gate="P0 must reproduce notes/d3/amplification.json `invariant`",
            scope="offline, frozen partner (§78, §98.2) — self-report tracking "
                  "error, NOT good behaviour under uncertainty"),
        arms={})

    for name, in_fn, gscale in ARMS:
        print(f"\n=== arm: {name} ===", flush=True)
        folds = {}
        for s in subs:
            te = np.array([i for i in scr if subj[i] == s])
            tr = np.array([i for i in pool if subj[i] != s])
            folds[s] = score_split(demos_tr, demos_ex, feats, tr, te, in_fn,
                                   gscale)
            print(f"  {s[3:5]} err {folds[s]['appr_kmp_mm']:6.2f}  "
                  f"eq26 {folds[s]['kmp_eq26']:.4g}", flush=True)

        rng = np.random.default_rng(rng_master.integers(1 << 30))
        n_te = int(np.median([folds[s]["n_test"] for s in subs]))
        ctrl = []
        for c in range(N_CONTROL):
            te = rng.choice(scr, size=n_te, replace=False)
            tr = np.array([i for i in pool if i not in set(te)])
            ctrl.append(score_split(demos_tr, demos_ex, feats, tr, te, in_fn,
                                    gscale))
            print(f"  control {c} err {ctrl[-1]['appr_kmp_mm']:6.2f}", flush=True)

        cm = {k: float(np.mean([c[k] for c in ctrl])) for k in keys}
        csd = {k: float(np.std([c[k] for c in ctrl], ddof=1)) for k in keys}

        s0 = subs[0]
        deg = score_split(demos_tr, demos_ex, feats,
                          np.array([i for i in pool if subj[i] != s0]),
                          np.array([i for i in scr if subj[i] == s0]),
                          in_fn, gscale)
        degen = {k: round(deg[k] - folds[s0][k], 12) for k in keys}
        print(f"  degenerate cell ({s0[3:5]}): max |Δ| "
              f"{max(abs(v) for v in degen.values()):.3g}", flush=True)

        gate, ampl = {}, {}
        for s in subs:
            f = folds[s]
            g = dict(
                identity_cost_kmp_mm=f["appr_kmp_mm"] - cm["appr_kmp_mm"],
                err_ratio_kmp=f["appr_kmp_mm"] / max(cm["appr_kmp_mm"], 1e-12),
                err_ratio_knn=f["appr_knn_mm"] / max(cm["appr_knn_mm"], 1e-12),
                ratio_kmp_eq26=f["kmp_eq26"] / max(cm["kmp_eq26"], 1e-30),
                ratio_knn_distk=f["knn_distk"] / max(cm["knn_distk"], 1e-12),
                ratio_knn_var=f["knn_var"] / max(cm["knn_var"], 1e-30),
                support_dist_ratio=f["support_dist"] / max(cm["support_dist"], 1e-12),
                cost_in_control_sd=((f["appr_kmp_mm"] - cm["appr_kmp_mm"])
                                    / max(csd["appr_kmp_mm"], 1e-12)))
            gate[s] = g
            ampl[s] = dict(
                kmp_eq26=g["ratio_kmp_eq26"] / max(g["err_ratio_kmp"], 1e-9),
                knn_distk=g["ratio_knn_distk"] / max(g["err_ratio_knn"], 1e-9),
                knn_var=g["ratio_knn_var"] / max(g["err_ratio_knn"], 1e-9))

        verdict = {ch: dict(
            min=round(float(min(ampl[s][ch] for s in subs)), 3),
            median=round(float(np.median([ampl[s][ch] for s in subs])), 3),
            folds_below_1=[s for s in subs if ampl[s][ch] < 1.0])
            for ch in ("kmp_eq26", "knn_distk", "knn_var")}

        out["arms"][name] = dict(
            folds=folds, controls=dict(runs=ctrl, mean=cm, sd=csd),
            degenerate_cell=dict(subject=s0, delta=degen,
                                 max_abs=max(abs(v) for v in degen.values())),
            gate=gate, amplification=ampl, verdict=verdict)
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(out, indent=1, default=float))

    # ---- reproduction gate on the P0 arm ----
    ref = json.load(open("notes/d3/amplification.json"))["arms"]["invariant"]["folds"]
    mine = out["arms"]["P0 [sep,closing]"]["folds"]
    worst, where = 0.0, None
    for s in subs:
        for k in keys:
            dd = abs(mine[s][k] - ref[s][k])
            if dd > worst:
                worst, where = dd, f"{s[3:5]}.{k}"
    out["reproduction_gate"] = dict(
        what="P0 folds vs amplification.json invariant", worst_abs_delta=worst,
        where=where, passes=bool(worst < 1e-9))
    OUT.write_text(json.dumps(out, indent=1, default=float))

    print(f"\nreproduction gate (P0 vs amplification.json invariant): "
          f"worst |Δ| = {worst:.3e} at {where}  "
          f"{'PASS' if worst < 1e-9 else 'FAIL'}\n")
    print(f"{'fold':5} " + " ".join(f"{n.split()[0]:>12}" for n, _, _ in ARMS)
          + "     (eq.26 amplification)")
    for s in subs:
        print(f"{s[3:5]:5} " + " ".join(
            f"{out['arms'][n]['amplification'][s]['kmp_eq26']:12.3f}"
            for n, _, _ in ARMS))
    print()
    for n, _, _ in ARMS:
        v = out["arms"][n]["verdict"]["kmp_eq26"]
        print(f"{n:26} eq26 min {v['min']:.3f}  median {v['median']:.3f}  "
              f"below 1: {len(v['folds_below_1'])}/8")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
