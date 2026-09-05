#!/usr/bin/env python3
"""Is the §70 amplification gate measuring the ESTIMATOR, the CORPUS, or just
HOW MANY BODIES you trained on?

The question (2026-08-28, §117.4 left it open)
-----------------------------------------------
§70 rested on the KMP's eq.26 amplification staying **above 1 on every D2 fold**
while both k-NN proxies dropped below.  On D3 it is **below 1 on 5 of 8 folds**,
and §117.4 established that this is **not the gap arm's fault** — all three
uncertainty channels fail on overlapping bodies — so per §91 it prices the
corpus rather than the estimator.  ⛔ **Why** D3 differs was NOT established, and
a thinness explanation does not fit: total volume is 289 vs 290 takes, and the
failing folds are not ordered by per-body take count.

⚑ **One difference was never tested, and it is mechanical rather than corporal:
D2's LOSO trains on FOUR bodies, D3's on SEVEN.**  Amplification is a rise in
predictive uncertainty on a held-out body relative to a volume-matched control.
With seven training bodies the held-out body sits **closer to support**, so the
covariance rise is smaller and amplification falls toward 1 — *for reasons that
have nothing to do with either corpus's contents*.

If that is the mechanism, then §70's headline is partly an artifact of D2 having
had only five bodies, and **the gate gets harder to pass as a corpus improves** —
which is worth knowing before it is quoted again.

CONSTRUCTION — mirror D2 exactly, inside D3
--------------------------------------------
Draw **5-body sub-corpora** from D3's 8 (the §89.6 jackknife pattern) and run
``d3_amplification``'s construction unchanged inside each: LOSO over the five
(train 4, test 1) plus **volume-matched controls drawn from that sub-corpus's own
score pool**.  Every fit, control and ratio is the shipped code path
(``score_split``), so the only thing that changes is **how many bodies are in
training**.

⚑ **MULTIPLE SUB-CORPUS DRAWS, read against their SPREAD** (§97).  A single draw
is a null with an unknown variance.

**Pre-registered reading, frozen before the run:**

* **k=4 amplification rises above 1 like D2's** → the gate is substantially a
  **BODY-COUNT** effect. §70's D2 result is then partly an artifact of n=5, and
  §117.4's "prices the corpus" becomes "prices the training-set body count".
* **k=4 stays below 1 like D3's k=7** → body count is NOT the mechanism; the
  difference is genuinely between the corpora, and §117.4's open question stays
  open with one candidate eliminated.
* **k=4 rises but not to D2's level** → both contribute; report the size of each
  and claim neither exclusively.

⚠ **Every sub-corpus is SMALLER than the real one**, so like §89.6 this bounds
the effect **downward only** and is not evidence about what happens at 8+ bodies.

⛔ Sibling of ``d3_amplification.py``; that module and its artifact are NOT
modified.

Run::

    experiments/run_guarded.sh experiments.d3_amp_bodycount
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import eval.d1_arrival as A                                          # noqa: E402
import experiments.d3_loso as L                                      # noqa: E402
from experiments.d2_kmp import demo16                                # noqa: E402
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_amplification import score_split                 # noqa: E402
from experiments.d3_ref_construction import (                        # noqa: E402
    input_sorted_gmr_reference,
)
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold   # noqa: E402

OUT = Path("notes/d3/amp_bodycount.json")
N_SUBCORPUS = 4        # 5-body sub-corpora drawn from D3's 8
N_CONTROL = 4          # volume-matched controls per sub-corpus (§97: >1)
K_BODIES = 5           # matches D2's corpus size -> 4 training bodies per fold
SEED = 20260828

D2_REF = dict(kmp_eq26=dict(min=1.184, median=1.287, below_1=0, n=5),
              knn_distk=dict(min=0.820, below_1=2),
              knn_var=dict(min=0.693, below_1=2))
D3_K7 = dict(kmp_eq26=dict(min=0.457, median=0.660, below_1=5, n=8))


def main() -> int:
    subs = subjects()
    demos_tr, demos_ex, feats, meta_all, subj = [], [], [], [], []
    for s in subs:
        segs, meta = load_d3(s)
        f = [featurize_take(sg, m) for sg, m in zip(segs, meta)]
        for k, (sg, m) in enumerate(zip(segs, meta)):
            demos_ex.append(demo16(f[k]))
            demos_tr.append(demo16(f[k])[:, subsample_hold(f[k])[0]])
            feats.append(f[k]); meta_all.append(m); subj.append(s)
    subj = np.array(subj)
    S = sets(meta_all)
    TR, SC = set(S["train"]), set(S["score"])
    L.KMP_KW.update({"ref_builder": input_sorted_gmr_reference})

    out = dict(
        test="Is the §70 amplification gate measuring BODY COUNT?",
        status="EXPLORATORY. Nothing adopted.",
        frozen=dict(
            question="D2 LOSO trains on 4 bodies and passes on 5/5; D3 trains on "
                     "7 and fails on 5/8. Is the difference the CORPUS or the "
                     "training-set BODY COUNT?",
            construction="5-body sub-corpora drawn from D3's 8 (the §89.6 "
                         "jackknife pattern); d3_amplification.score_split "
                         "UNCHANGED inside each, so only body count varies",
            n_subcorpus=N_SUBCORPUS, n_control=N_CONTROL, k_bodies=K_BODIES,
            seed=SEED,
            draws="MULTIPLE sub-corpus draws, read against their SPREAD (§97)",
            bounds_downward="every sub-corpus is SMALLER than the real one, so "
                            "like §89.6 this bounds the effect DOWNWARD only",
            reading={"rises_like_D2": "the gate is substantially a BODY-COUNT "
                                      "effect; §70's D2 headline is partly an "
                                      "artifact of n=5",
                     "stays_below_1": "body count is NOT the mechanism; one "
                                      "candidate eliminated, §117.4 stays open",
                     "rises_partway": "both contribute; claim neither exclusively"},
            d2_reference=D2_REF, d3_k7_reference=D3_K7),
        subcorpora=[])

    rng_master = np.random.default_rng(SEED)
    keys = ("appr_kmp_mm", "appr_knn_mm", "kmp_eq26", "knn_distk",
            "knn_var", "support_dist")

    for d in range(N_SUBCORPUS):
        rng = np.random.default_rng(int(rng_master.integers(1 << 30)))
        picked = sorted(rng.choice(subs, size=K_BODIES, replace=False).tolist())
        pool = np.array(sorted(i for i in TR if subj[i] in picked))
        scr = np.array(sorted(i for i in SC if subj[i] in picked))
        print(f"\n=== sub-corpus {d}: {[x[3:5] for x in picked]} "
              f"({len(pool)} train / {len(scr)} score) ===", flush=True)

        folds = {}
        for s in picked:
            te = np.array([i for i in scr if subj[i] == s])
            tr = np.array([i for i in pool if subj[i] != s])
            folds[s] = score_split(demos_tr, demos_ex, feats, tr, te)
            print(f"  {s[3:5]}: err {folds[s]['appr_kmp_mm']:6.2f}  "
                  f"eq26 {folds[s]['kmp_eq26']:.4g}  "
                  f"({len(set(subj[tr]))} training bodies)", flush=True)

        n_te = int(np.median([folds[s]["n_test"] for s in picked]))
        ctrl = []
        for c in range(N_CONTROL):
            te = rng.choice(scr, size=n_te, replace=False)
            tr = np.array([i for i in pool if i not in set(te)])
            ctrl.append(score_split(demos_tr, demos_ex, feats, tr, te))
        cm = {k: float(np.mean([c[k] for c in ctrl])) for k in keys}
        csd = {k: float(np.std([c[k] for c in ctrl], ddof=1)) for k in keys}

        ampl = {}
        for s in picked:
            f = folds[s]
            er_k = f["appr_kmp_mm"] / max(cm["appr_kmp_mm"], 1e-12)
            er_n = f["appr_knn_mm"] / max(cm["appr_knn_mm"], 1e-12)
            ampl[s] = dict(
                kmp_eq26=(f["kmp_eq26"] / max(cm["kmp_eq26"], 1e-30))
                / max(er_k, 1e-9),
                knn_distk=(f["knn_distk"] / max(cm["knn_distk"], 1e-12))
                / max(er_n, 1e-9),
                knn_var=(f["knn_var"] / max(cm["knn_var"], 1e-30))
                / max(er_n, 1e-9))
        a = np.array([ampl[s]["kmp_eq26"] for s in picked], float)
        out["subcorpora"].append(dict(
            draw=d, bodies=picked, n_train=len(pool), n_score=len(scr),
            folds=folds, controls=dict(mean=cm, sd=csd, runs=ctrl),
            amplification=ampl,
            kmp_eq26=dict(min=round(float(a.min()), 3),
                          median=round(float(np.median(a)), 3),
                          below_1=int((a < 1).sum()), n=len(a))))
        print(f"  -> kmp_eq26 amplification: min {a.min():.3f}  "
              f"median {np.median(a):.3f}  below 1: {(a < 1).sum()}/{len(a)}",
              flush=True)
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(out, indent=1, default=float))

    allamp = np.array([v["kmp_eq26"] for sc in out["subcorpora"]
                       for v in sc["amplification"].values()], float)
    meds = np.array([sc["kmp_eq26"]["median"] for sc in out["subcorpora"]])
    below = int((allamp < 1).sum())
    if below <= 0.25 * len(allamp):
        verdict = ("RISES LIKE D2 — the gate is substantially a BODY-COUNT "
                   "effect; §70's D2 headline is partly an artifact of n=5")
    elif below >= 0.55 * len(allamp):
        verdict = ("STAYS BELOW 1 — body count is NOT the mechanism; one "
                   "candidate eliminated and §117.4 stays open")
    else:
        verdict = ("RISES PARTWAY — both body count and corpus contribute; "
                   "claim neither exclusively")
    out["summary"] = dict(
        n_folds_total=len(allamp),
        kmp_eq26_min=round(float(allamp.min()), 3),
        kmp_eq26_median=round(float(np.median(allamp)), 3),
        below_1=below, below_1_frac=round(below / len(allamp), 3),
        per_subcorpus_median=[round(float(x), 3) for x in meds],
        subcorpus_median_spread=round(float(meds.max() - meds.min()), 3),
        d3_k7_median=D3_K7["kmp_eq26"]["median"],
        d3_k7_below_1_frac=round(D3_K7["kmp_eq26"]["below_1"]
                                 / D3_K7["kmp_eq26"]["n"], 3),
        d2_k4_median=D2_REF["kmp_eq26"]["median"], d2_k4_below_1_frac=0.0,
        verdict=verdict)
    OUT.write_text(json.dumps(out, indent=1, default=float))

    print("\n================ VERDICT ================")
    print(f"D3 at k=4 training bodies : median {np.median(allamp):.3f}  "
          f"below 1: {below}/{len(allamp)} ({below/len(allamp):.0%})")
    print(f"D3 at k=7 (shipped)       : median {D3_K7['kmp_eq26']['median']:.3f}"
          f"  below 1: 5/8 (62%)")
    print(f"D2 at k=4 (§70)           : median {D2_REF['kmp_eq26']['median']:.3f}"
          f"  below 1: 0/5 (0%)")
    print(f"\n{verdict}")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
