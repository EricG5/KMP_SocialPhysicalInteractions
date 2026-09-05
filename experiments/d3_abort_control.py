#!/usr/bin/env python3
"""D3 — the VOLUME-MATCHED CONTROL floor for the ABORT ADVANCE (§132.5).

⛑ WHY THIS EXISTS.  §132.5 found that under the frozen re-cut the KMP's
commanded advance at a withdrawing human is **lower than the k-NN's** (median
1.46 vs 2.72 mm, worst 19.75 vs 25.65) — which **REVERSES §118.3 / §119.1**,
where the k-NN was the safer arm and §119.1 proposed a convex-combination
mechanism to explain it.  ⛔ That reversal was recorded as a **DIRECTION, not a
measurement**, because `cmd_advance_mm` has **no control spread anywhere in the
record** (§130.5's rule).  This measures one.

WHAT IS BEING FLOORED, stated precisely
=======================================
⚑ The claim is a **PAIRED, WITHIN-TRAINING-SET ordering**: both arms are fitted
on the SAME takes and scored on the SAME 32 aborts, so **test-draw noise is
absent by construction** (§130.7's reasoning, which is why that control varied
training composition only).  The nuisance that remains is **WHICH takes the two
arms were fitted on**.

So each draw re-fits BOTH arms on a different training sample of the same size
and re-scores the same aborts.  Three floors come out, and they answer different
questions:

  ``advance_median_mm`` / ``advance_worst_mm`` per arm
      how far one arm's abort advance moves on a different training draw
  ``kmp_minus_knn_median`` / ``_worst``   ⚑ THE ONE THE CLAIM NEEDS
      how far the PAIRED ORDERING moves.  A reversal that is smaller than this
      spread is not a reversal.
  ``sign_flips``
      ⚑ the directly decisive statistic: on how many draws does the ordering
      come out the other way?  A claim that survives 8/8 draws is different in
      kind from one that survives 5/8, and neither is visible in a spread alone.

DESIGN — §97's construction, and its ONE conservative compromise
================================================================
⛔ **A single draw is a null with an unknown variance** (§97: on D2 one draw
returned the OPPOSITE verdict).  ``N_DRAW = 8``, read as **peak-to-peak spread**.

⚠ **THE COMPROMISE, DECLARED.**  A LOSO fold trains on ALL takes from the other
seven bodies, so at exactly that volume there is only ONE composition — nothing
to vary.  Varying it at full volume would require drawing from a pool that
INCLUDES the held-out body, which destroys the LOSO property the whole number
depends on.  ⚑ So each draw takes a **random ``FRAC`` = 0.9 subsample of that
fold's eligible pool**, preserving LOSO exactly and varying composition.
⛔ **This makes the floor CONSERVATIVE (a smaller training set is noisier, so the
spread is if anything too LARGE)** — which is the safe direction for a floor: it
can only make a claim harder to call resolvable, never easier.

⛔ SCORING ONLY.  D2-2 is unchanged: nothing post-abort enters training.  ⛔ These
are COMMANDED streams, not executed (§78, §115.2).

    experiments/run_guarded.sh --mem 6G --slots N \
        python3 experiments/d3_recut_rerun.py d3_abort_control
⛔ NEVER directly — it would measure the floor on the SHIPPED cut (§130.2).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import experiments.d3_abort_frontier as AF                          # noqa: E402
from experiments.d1_kmp import _tgt                                 # noqa: E402
from experiments.d2_kmp import KMP_KW, demo16                       # noqa: E402
from experiments.d3_admission import sets                           # noqa: E402
from experiments.d3_post_window import extended_segs                # noqa: E402
from experiments.d3_ref_construction import (                       # noqa: E402
    input_sorted_gmr_reference,
)
from experiments.dataset_d3 import load_d3, subjects                # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold  # noqa: E402
from kmp_core.reactive import fit_reactive_kmp                      # noqa: E402

OUT = Path("notes/d3/abort_control.json")

N_DRAW = 8                 # §97 — multiple draws, read against their SPREAD
FRAC = 0.9                 # see THE COMPROMISE above; conservative by design
SEED = 20260905
KNN_K = 100                # §126's deployed k


def main() -> int:
    subs = subjects()
    demos_tr, meta, subj = [], [], []
    for s in subs:
        segs, m_ = load_d3(s)
        for sg, m in zip(segs, m_):
            f = featurize_take(sg, m)
            ex = AF.extend(demo16(f), f, False)
            demos_tr.append(ex[:, subsample_hold(f)[0]])
            meta.append(m); subj.append(s)
    subj = np.array(subj)
    S = sets(meta)
    TR = set(S["train"])                       # §109.1 — cell A is FREE in training

    base_kw = dict(KMP_KW)
    KMP_KW.clear()
    KMP_KW.update({**base_kw, "ref_builder": input_sorted_gmr_reference})
    # ⛑ ASSERT THE BUILDER, as d3_loto_control does (§130.4): a floor measured
    # under one reference builder is meaningless applied to another.
    assert KMP_KW["ref_builder"] is input_sorted_gmr_reference

    # the two arms in the §132.5 claim, and only those
    ARMS = [("P0 [sep,closing]", AF.in_p0, False),
            ("knn [p0]", AF.in_p0, True)]

    # pre-load the abort windows once — they do not depend on the draw
    aborts = {}
    for s in subs:
        segs_x, keys = extended_segs(s)
        mm = {m["segment_idx"]: m for m in meta if m["subject"] == s}
        got = []
        for sg, key in zip(segs_x, keys):
            m = mm.get(key[1])
            if m is None:
                continue
            cut = np.where(sg["t"] <= sg["t_abort"] + AF.POST_S)[0]
            sub = {k: (v[cut] if isinstance(v, np.ndarray) and v.ndim
                       and len(v) == len(sg["t"]) else v)
                   for k, v in sg.items()}
            got.append((sub, m, int(min(sg["k_abort"], len(cut) - 1)),
                        int(key[1])))
        aborts[s] = got
    n_aborts = sum(len(v) for v in aborts.values())
    print(f"[control] {n_aborts} aborts, {N_DRAW} draws, frac={FRAC}", flush=True)

    runs = []
    for i in range(N_DRAW):
        rng = np.random.default_rng(SEED + i)
        per_arm = {a: [] for a, _, _ in ARMS}
        n_tr_seen = []
        for s in subs:
            elig = [j for j in np.where(subj != s)[0] if j in TR]
            n_take = max(2, int(round(FRAC * len(elig))))
            tr = list(rng.choice(elig, size=n_take, replace=False))
            n_tr_seen.append(len(tr))
            tr_demos = [demos_tr[j] for j in tr]
            models, knns = {}, {}
            for name, fn, is_knn in ARMS:
                if is_knn:
                    X = np.hstack([fn(d) for d in tr_demos]).T
                    Y = np.hstack([_tgt(d) for d in tr_demos]).T
                    knns[name] = (cKDTree(X), Y)
                else:
                    models[name], _ = fit_reactive_kmp(
                        tr_demos, fn, _tgt, with_var=True, **KMP_KW)
            for sub, m, ka, seg in aborts[s]:
                for name, fn, is_knn in ARMS:
                    st = AF.commanded(models.get(name), knns.get(name), sub, m,
                                      gap_scale=None)
                    per_arm[name].append(AF.measure(st, ka)["advance_mm"])
        rec = {"draw": i, "seed": SEED + i,
               "n_train_median": int(np.median(n_tr_seen))}
        for name, _, _ in ARMS:
            v = np.array(per_arm[name], float)
            rec[f"{name}|median"] = float(np.median(v))
            rec[f"{name}|worst"] = float(v.max())
        km, kn = ARMS[0][0], ARMS[1][0]
        rec["kmp_minus_knn_median"] = rec[f"{km}|median"] - rec[f"{kn}|median"]
        rec["kmp_minus_knn_worst"] = rec[f"{km}|worst"] - rec[f"{kn}|worst"]
        runs.append(rec)
        print(f"  draw {i}: KMP {rec[f'{km}|median']:6.2f}/{rec[f'{km}|worst']:6.2f}  "
              f"kNN {rec[f'{kn}|median']:6.2f}/{rec[f'{kn}|worst']:6.2f}  "
              f"Δmed {rec['kmp_minus_knn_median']:+6.2f}", flush=True)

    def floor(key):
        v = np.array([r[key] for r in runs], float)
        return dict(mean=round(float(v.mean()), 4),
                    spread=round(float(v.max() - v.min()), 4),
                    sd=round(float(v.std(ddof=1)), 4))

    km, kn = ARMS[0][0], ARMS[1][0]
    dm = np.array([r["kmp_minus_knn_median"] for r in runs], float)
    dw = np.array([r["kmp_minus_knn_worst"] for r in runs], float)
    doc = {
        "test": "D3 — volume-matched CONTROL floor for the abort advance (§132.5)",
        "status": "MEASUREMENT — a floor, not a result",
        "frozen": dict(
            n_draws=N_DRAW, frac=FRAC, seed=SEED, knn_k=KNN_K,
            arms=[a for a, _, _ in ARMS], n_aborts=n_aborts,
            builder="input_sorted_gmr_reference (ASSERTED in code)",
            varies="WHICH takes are in the training set, at fixed volume; LOSO "
                   "preserved (each draw samples only the other seven bodies)",
            read="PEAK-TO-PEAK spread across draws, never a single draw (§97)",
            compromise=("a LOSO fold has ONE composition at full volume, so each "
                        f"draw uses a {FRAC:g} subsample. A smaller training set "
                        "is noisier, so this floor is CONSERVATIVE — it can only "
                        "make a claim harder to call resolvable."),
            scoring_only="D2-2 unchanged — nothing post-abort trains",
            commanded_not_executed="§78, §115.2"),
        "floor": {k: floor(k) for k in
                  [f"{km}|median", f"{km}|worst", f"{kn}|median", f"{kn}|worst",
                   "kmp_minus_knn_median", "kmp_minus_knn_worst"]},
        "ordering": dict(
            draws_kmp_safer_median=int((dm < 0).sum()),
            draws_kmp_safer_worst=int((dw < 0).sum()),
            n_draws=N_DRAW,
            note=("⚑ the decisive statistic: on how many draws does the KMP come "
                  "out safer? a spread alone cannot say whether the ORDERING "
                  "ever flips")),
        "runs": runs,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(doc, indent=1))

    print(f"\nABORT-ADVANCE VOLUME-MATCHED FLOOR ({N_DRAW} draws)")
    print(f"{'quantity':<28}{'mean':>10}{'spread':>10}{'sd':>10}")
    for k, v in doc["floor"].items():
        print(f"{k:<28}{v['mean']:>10}{v['spread']:>10}{v['sd']:>10}")
    print(f"\nKMP safer on median: {doc['ordering']['draws_kmp_safer_median']}"
          f"/{N_DRAW} draws | on worst: "
          f"{doc['ordering']['draws_kmp_safer_worst']}/{N_DRAW}")
    print(f"\nwrote {OUT}\n⛔ COMMANDED, not executed (§78).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
