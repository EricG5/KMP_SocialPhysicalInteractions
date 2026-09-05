#!/usr/bin/env python3
"""D3 — §70's amplification gate on eight bodies: does the model still SAY SO?

Why this is required rather than optional
------------------------------------------
§91 withdrew the estimator's behavioural case: gated, the k-NN matches the KMP
on creep (both 0.00) and beats it on launch.  What survived is **calibrated
uncertainty alone** (§70) — the eq.26 covariance rose faster than error on every
D2 fold while both k-NN proxies fell below 1 somewhere.  Two D3 results make
re-testing it mandatory rather than nice-to-have:

* **§105.6** — P6 is the worst fold on contact and the *least* uncertain one.
  That is the wrong direction for a calibrated estimator, and it is the single
  observation that could falsify the one claim the estimator still owns.
* **§108.3** — covariance is the channel BODIES buy (42.7×, against accuracy's
  flat curve past k=3).  If bodies buy a channel that is not informative, the
  recruitment argument loses its object.

The gate is NOT "uncertainty went up"
--------------------------------------
Difficulty alone raises both error and uncertainty.  **Amplification** is the
ratio of ratios — uncertainty rise ÷ error rise, each against the controls.
Below 1 means the channel rose *slower* than the error it exists to warn about,
which is a channel that tells you least exactly when you need it most.

⚑ THE REFERENCE BUILDER IS LOAD-BEARING HERE, MORE THAN ANYWHERE ELSE.
§104 measured the order floor on D3: permuting the training order alone swings
the median covariance from 0.325 to 2.654 on P8 — a factor of 8, which is larger
than most amplification effects worth reporting.  Read through the shipped
builder, this test is unreadable.  **`invariant` is the primary arm**; `shipped`
is carried only so the floor stays visible in the same artifact.

⚑ CONTROLS ARE MULTIPLE DRAWS AND ARE READ AGAINST THEIR SPREAD (§97).
D2 ran three draws and read the mean.  §97 then showed a single draw is a null
with an unknown variance, and its first run returned the OPPOSITE verdict on one
control per cell.  Eight draws here, and every fold effect is quoted against the
**control spread**, never against the control mean alone.

⚑ A DEGENERATE CELL IS INCLUDED (§97).  One "control" is constructed with the
exact index sets of a LOSO fold.  It MUST reproduce that fold to 0.000 on every
channel.  It costs one fit and it is the only thing that catches a nuisance
variable nobody thought to control — on §97 it exposed order-dependence latent
in every KMP fit in this project.

Pre-registered, before running
-------------------------------
1. `kmp_eq26` amplification stays **above 1 on all eight folds** (the D2 §70
   result, on new bodies).  ⚑ **P6 is the fold that can falsify it** — §105.6
   already flagged it as worst-on-contact and least-uncertain.
2. At least one k-NN proxy drops below 1 on at least one fold (D2: both did).
3. `knn_distk` orders the folds roughly as support distance does, because it IS
   a distance-to-support measure.

**Scope, stated before the numbers:** this is a fidelity-adjacent property
scored offline against a frozen partner (§78, §98.2).  It says the model's
self-report tracks its own error on unseen bodies; it does NOT say the robot
behaves well when uncertain.  That is a live question.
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
from experiments.d2_kmp import demo16, in_sep_close                  # noqa: E402
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_ref_construction import (                        # noqa: E402
    input_sorted_gmr_reference,
)
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold   # noqa: E402
from kmp_core.reactive import (                                      # noqa: E402
    correspondence_gmr_reference,
    fit_reactive_kmp,
)

OUT = Path("notes/d3/amplification.json")
N_CONTROL = 8
SEED = 20260826
KNN_K = 100

BUILDERS = dict(invariant=input_sorted_gmr_reference,
                shipped=correspondence_gmr_reference)


def score_split(demos_tr, demos_ex, feats, tr_idx, te_idx) -> dict:
    """Approach RMSE + all three uncertainty channels on one train/test split."""
    tr_demos = [demos_tr[i] for i in tr_idx]
    kmp, _ = fit_reactive_kmp(tr_demos, in_sep_close, _tgt, with_var=True,
                              **L.KMP_KW)
    X = np.hstack([in_sep_close(d) for d in tr_demos]).T
    Y = np.hstack([_tgt(d) for d in tr_demos]).T
    tree = cKDTree(X)

    err_kmp, err_knn = [], []
    u_eq26, u_distk, u_var, dsup = [], [], [], []
    for i in te_idx:
        s_w = in_sep_close(demos_ex[i])[:, ::SUB]
        true = demos_ex[i][0:3, ::SUB]
        t_w = feats[i]["t_rel"][::SUB]

        pv = [kmp.predict_mean_var(s_w[:, j]) for j in range(s_w.shape[1])]
        pred = np.array([p[0] for p in pv]).T
        err_kmp.append(M.score(pred, true, t_w)["rmse_approach_mm"])
        u_eq26.append(float(np.median([np.trace(p[1]) for p in pv])))

        d, nb = tree.query(s_w.T, k=KNN_K)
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
            demos_ex.append(demo16(f))
            demos_tr.append(demo16(f)[:, subsample_hold(f)[0]])
            feats.append(f); meta.append(m); subj.append(s)
    subj = np.array(subj)
    S = sets(meta)
    TR = set(S["train"])
    # ⚑ score BUMP takes only — cell A never reaches the prop (Phase 2's fix)
    SC = {i for i in S["score"] if meta[i]["cell"] != "A"}
    base_kw = dict(L.KMP_KW)

    out = dict(
        test="D3 — §70's amplification gate on eight bodies",
        status="FULL CORPUS — 8 folds, each training on 7 bodies",
        frozen=dict(
            gate="amplification = uncertainty ratio ÷ error ratio; a RISE alone "
                 "is not the result",
            channels=["kmp_eq26", "knn_distk", "knn_var"],
            knn_k=KNN_K, n_control=N_CONTROL, seed=SEED,
            controls="volume-matched, MULTIPLE draws, read against their SPREAD "
                     "(§97) — never against the mean alone",
            degenerate_cell="one control built with a LOSO fold's exact index "
                            "sets; must reproduce it to 0.000 (§97)",
            reference_primary="invariant — the §104 order floor swings median "
                              "covariance 0.325→2.654 on P8, larger than the "
                              "effect being measured",
            score_population="BUMP takes only",
            predictions=[
                "kmp_eq26 amplification > 1 on all eight folds; P6 is the fold "
                "that can falsify it (§105.6: worst on contact, least uncertain)",
                "at least one k-NN proxy drops below 1 on at least one fold",
                "knn_distk orders the folds roughly as support distance does"],
            scope="offline, frozen partner (§78, §98.2) — self-report tracking "
                  "error, NOT good behaviour under uncertainty"),
        arms={})

    if OUT.exists():                       # resume — this box kills long jobs
        prev = json.loads(OUT.read_text())
        out["arms"] = prev.get("arms", {})

    def ckpt():
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(out, indent=1, default=float))

    rng_master = np.random.default_rng(SEED)
    n = len(demos_ex)
    pool = np.array(sorted(TR))
    scr = np.array(sorted(SC))

    for arm, builder in BUILDERS.items():
        if arm in out["arms"]:
            print(f"[cached] {arm}", flush=True)
            continue
        L.KMP_KW.clear(); L.KMP_KW.update({**base_kw, "ref_builder": builder})
        print(f"\n=== arm: {arm} ({builder.__name__}) ===", flush=True)

        folds = {}
        for s in subs:
            te = np.array([i for i in scr if subj[i] == s])
            tr = np.array([i for i in pool if subj[i] != s])
            folds[s] = score_split(demos_tr, demos_ex, feats, tr, te)
            print(f"  {s} err {folds[s]['appr_kmp_mm']:6.2f}  "
                  f"eq26 {folds[s]['kmp_eq26']:.4g}", flush=True)

        rng = np.random.default_rng(rng_master.integers(1 << 30))
        n_te = int(np.median([folds[s]["n_test"] for s in subs]))
        ctrl = []
        for c in range(N_CONTROL):
            te = rng.choice(scr, size=n_te, replace=False)
            tr = np.array([i for i in pool if i not in set(te)])
            ctrl.append(score_split(demos_tr, demos_ex, feats, tr, te))
            print(f"  control {c} err {ctrl[-1]['appr_kmp_mm']:6.2f}", flush=True)

        keys = ("appr_kmp_mm", "appr_knn_mm", "kmp_eq26", "knn_distk",
                "knn_var", "support_dist")
        cm = {k: float(np.mean([c[k] for c in ctrl])) for k in keys}
        csd = {k: float(np.std([c[k] for c in ctrl], ddof=1)) for k in keys}
        crange = {k: [float(min(c[k] for c in ctrl)),
                      float(max(c[k] for c in ctrl))] for k in keys}

        # ---- degenerate cell: a "control" that IS the first LOSO fold ----
        s0 = subs[0]
        te0 = np.array([i for i in scr if subj[i] == s0])
        tr0 = np.array([i for i in pool if subj[i] != s0])
        deg = score_split(demos_tr, demos_ex, feats, tr0, te0)
        degen = {k: round(deg[k] - folds[s0][k], 12) for k in keys}
        print(f"  degenerate cell ({s0}): max |Δ| "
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

        out["arms"][arm] = dict(
            reference_builder=builder.__name__,
            folds=folds,
            controls=dict(runs=ctrl, mean=cm, sd=csd, range=crange,
                          reading="every fold effect is quoted against this "
                                  "SPREAD, not the mean alone (§97)"),
            degenerate_cell=dict(subject=s0, delta=degen,
                                 max_abs=max(abs(v) for v in degen.values())),
            gate=gate, amplification=ampl, verdict=verdict)
        ckpt()

        print(f"\n  {'fold':6} {'errx':>7} {'eq26x':>9} {'AMP eq26':>9} "
              f"{'AMP distk':>10} {'AMP var':>9} {'supdx':>7}")
        for s in subs:
            g, a = gate[s], ampl[s]
            print(f"  {s[3:5]:6} {g['err_ratio_kmp']:7.2f} "
                  f"{g['ratio_kmp_eq26']:9.3f} {a['kmp_eq26']:9.3f} "
                  f"{a['knn_distk']:10.3f} {a['knn_var']:9.3f} "
                  f"{g['support_dist_ratio']:7.2f}")
        for ch, v in verdict.items():
            print(f"  {ch:10} min {v['min']:.3f}  median {v['median']:.3f}  "
                  f"below 1: {v['folds_below_1'] or 'none'}")

    L.KMP_KW.clear(); L.KMP_KW.update(base_kw)
    ckpt()
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
