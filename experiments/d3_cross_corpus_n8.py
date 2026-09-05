#!/usr/bin/env python3
"""D3 Phase 6.1 — cross-corpus transfer at MATCHED training volume, both arms.

§100.3 found transfer intact and, under corpus shift, the KMP separating from
both baselines (+50 pts over ``dist``, +17 over the k-NN).  ⛔ **Those were
SINGLE fits at deliberately unmatched volumes** (290 D2 takes against 132 D3
takes), so the separation was a direction with no interval around it.  Phase 6.1
repeats it properly:

* **five bodies each way** — D2 has exactly five, so D3 contributes a random
  five of its eight;
* **matched TAKE volume** — both directions train on the same number of takes,
  the minimum achievable across every draw;
* ⚑ **MULTIPLE DRAWS, read against their SPREAD, never their mean alone (§97).**
  §97's first run drew one control per cell and returned the **opposite verdict**.
  A separation that does not exceed the draw spread is not a separation.
* ⚑ **TWO DEGENERATE CELLS (§97).**  (a) **Pool ORDER** — the same training set
  passed in two orders, which must agree exactly.  ⚑ This is an **independent
  replication of §104** from a different script: the invariant builder must
  return 0.000 and the shipped builder need not, and §104's case for adopting the
  invariant reference currently rests on one harness.  (b) **Identity subsample**
  — the budget set to the full pool, where subsampling is a no-op, which must
  reproduce the unmatched fit exactly.
* **Both reference-construction arms** (§104), because §110 and §112 showed the
  arms disagreeing materially and Phase 6.3 has to decide between them on
  assembled evidence.

⛔ CONFOUNDS, DECLARED AND NOT REMOVABLE — inherited from §100.3 unchanged.
Different commit rule (α·head_height vs a corpus constant); ``hand_start_cue``
exists **only in D3**, so the asymmetry should make D2→D3 harder; different cells
(H vs A); D3's demonstration lands **10.8 pts lower**, so the D3 test is harder
independently of any model.  ⚑ **Matching volume removes ONE confound of five.
It does not make this a controlled experiment**, and the reading stays "transfer
survives / does not survive the protocol change", never "corpus X is better".

⛔ Aborts are excluded from every test set — an abort is not a bump.
⛔ D2 and D3 are **compared, never merged** into one training pool.
⚑ ``r_bar`` comes from the TRAINING corpus; the on-face reference is the test
subject's own latch — a scoring reference, never a model input.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import experiments.d3_loso as L                                      # noqa: E402
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_cross_corpus import _corpus, _merge              # noqa: E402
from experiments.d3_contact_offset import run as d3_offset           # noqa: E402
# ⛔ MUST be d2_prop_face, NOT d2_contact_offset: the latter returns METRES
# (CLAUDE.md reuse table) and the scorer works in MILLIMETRES. Importing the
# wrong one puts D2's reference in 1000x too small and every D2 take lands off
# the face — it read as `on-face 0.0 %`, i.e. a defect that looks like a result.
from experiments.d2_prop_face import latch_reference as d2_latch
from experiments.d3_ref_construction import (                        # noqa: E402
    input_sorted_gmr_reference,
)
from kmp_core.reactive import correspondence_gmr_reference           # noqa: E402

OUT = Path("notes/d3/cross_corpus_n8.json")
N_DRAW = 4
N_BODIES = 5
SEED = 20260826
ARMS = ("kmp_gated", "knn_k100", "dist", "hold")
BUILDERS = dict(invariant=input_sorted_gmr_reference,
                shipped=correspondence_gmr_reference)


def main() -> int:
    d2, d3 = _corpus("D2"), _corpus("D3")
    refs = {s: np.asarray(v, float) for s, v in d3_offset()["reference_mm"].items()}
    refs |= {s: v for s, v in d2_latch()["ref"].items()}
    args, i_d2, i_d3, subj = _merge(d2, d3)
    abort = np.concatenate([d2["is_abort"], d3["is_abort"]])
    meta = args[4]

    # D3 training obeys the §102 admission pool; D2 has no such gate (§86 built
    # one but the shipped D2 numbers are ungated) — declared, not silently mixed.
    S3 = sets(d3["meta"])
    d3_train_ok = np.zeros(len(subj), bool)
    d3_train_ok[i_d3[np.array(sorted(S3["train"]))]] = True
    d2_train_ok = np.zeros(len(subj), bool)
    d2_train_ok[i_d2] = True
    d2_train_ok &= ~abort

    d3_subs = list(d3["subs"])
    rng = np.random.default_rng(SEED)

    # matched budget: the largest volume every draw can supply
    d2_pool = np.array([i for i in i_d2 if d2_train_ok[i]])
    d3_pools = [np.array([i for i in i_d3
                          if d3_train_ok[i] and subj[i] in set(pick)])
                for pick in [rng.choice(d3_subs, N_BODIES, replace=False)
                             for _ in range(N_DRAW)]]
    budget = int(min([len(d2_pool)] + [len(p) for p in d3_pools]))
    print(f"D2 pool {len(d2_pool)}  D3 pools {[len(p) for p in d3_pools]}  "
          f"-> matched budget {budget} takes", flush=True)

    te_d3 = np.array([i for i in i_d3 if not abort[i]])
    te_d2 = np.array([i for i in i_d2 if not abort[i]])
    base_kw = dict(L.KMP_KW)

    out = dict(
        test="D3 Phase 6.1 — cross-corpus transfer at MATCHED volume, both arms",
        status="FULL CORPUS — 8 D3 subjects",
        frozen=dict(
            n_draws=N_DRAW, n_bodies=N_BODIES, matched_budget_takes=budget,
            seed=SEED,
            read="against the SPREAD across draws, never the mean alone (§97)",
            degenerate_cells=dict(
                order="the same training SET in two orders — the invariant "
                      "builder must return 0.000; the shipped builder need not, "
                      "and that asymmetry is an INDEPENDENT replication of §104",
                identity_subsample="budget = full pool, subsampling a no-op — "
                                   "must reproduce the unmatched fit exactly"),
            paired_draws="the rng is RESET per arm, so both builders train on "
                         "identical take sets; without it every cross-arm "
                         "comparison is confounded with draw identity",
            confounds=["different commit rule (alpha vs corpus constant)",
                       "hand_start_cue exists only in D3 — ASYMMETRIC, should "
                       "make D2->D3 harder",
                       "different cells (H vs A)",
                       "D3's demonstration lands 10.8 pts lower — the D3 test is "
                       "harder independently of any model"],
            scope="matching volume removes ONE confound of five; this is NOT a "
                  "controlled experiment and the reading is 'transfer survives "
                  "the protocol change', never 'corpus X is better'",
            aborts="excluded from every test set",
            merging="D2 and D3 are COMPARED, never merged into one pool"),
        arms={})

    if OUT.exists():
        out["arms"] = json.loads(OUT.read_text()).get("arms", {})

    def ckpt():
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(out, indent=1, default=float))

    def score(tr, te, src):
        r_bar = np.mean([src["r_bars"][s] for s in src["subs"]], axis=0)
        f = L._fold(*args, tr, te, r_bar, refs, subj)
        return dict(on_face={a: f["on_face_pct"][a] for a in ("demo",) + ARMS},
                    rmse=round(f["windowed"]["kmp_gated"]["rmse_approach_mm"], 3),
                    cov=f["cov_median"], support=f["support_dist_median"],
                    n_train=int(len(tr)), n_test=int(len(te)))

    for name, builder in BUILDERS.items():
        if name in out["arms"]:
            print(f"[cached] {name}", flush=True)
            continue
        L.KMP_KW.clear(); L.KMP_KW.update({**base_kw, "ref_builder": builder})
        print(f"\n=== arm: {name} ===", flush=True)
        # ⚑ PAIRED DRAWS. The rng is RESET per arm, so both builders train on
        # IDENTICAL take sets. Without this the rng is consumed sequentially and
        # arm 2 draws different takes than arm 1 — which makes every cross-arm
        # comparison confounded with draw identity. It showed up as the
        # builder-INDEPENDENT arms (`knn`, `dist`) moving between arms, e.g.
        # D2->D3 knn 78.8 -> 59.7, which no reference builder can cause.
        rng = np.random.default_rng(SEED + 1)
        draws = {"D2_to_D3": [], "D3_to_D2": []}
        for d in range(N_DRAW):
            tr2 = rng.choice(d2_pool, budget, replace=False)
            tr3 = rng.choice(d3_pools[d], budget, replace=False)
            draws["D2_to_D3"].append(score(tr2, te_d3, d2))
            draws["D3_to_D2"].append(score(tr3, te_d2, d3))
            for dn in ("D2_to_D3", "D3_to_D2"):
                o = draws[dn][-1]["on_face"]
                print(f"  draw {d} {dn}: demo {o['demo']:.1f}  "
                      f"kmp {o['kmp_gated']:.1f}  knn {o['knn_k100']:.1f}  "
                      f"dist {o['dist']:.1f}  hold {o['hold']:.1f}", flush=True)

        # ---- degenerate cell (a): same SET, two ORDERS -> §104 replication
        perm = np.random.default_rng(SEED + 7).permutation(d2_pool)
        deg_a = score(np.array(sorted(d2_pool)), te_d3, d2)
        deg_b = score(perm, te_d3, d2)
        deg = round(abs(deg_a["on_face"]["kmp_gated"]
                        - deg_b["on_face"]["kmp_gated"]), 12)
        deg_rmse = round(abs(deg_a["rmse"] - deg_b["rmse"]), 12)
        print(f"  degenerate (a) pool ORDER: |Δ on-face| = {deg}  "
              f"|Δ rmse| = {deg_rmse}", flush=True)
        # ---- degenerate cell (b): identity subsample
        sub = rng.choice(d2_pool, len(d2_pool), replace=False)
        deg2 = round(abs(score(np.array(sorted(sub)), te_d3, d2)
                         ["on_face"]["kmp_gated"]
                         - deg_a["on_face"]["kmp_gated"]), 12)
        print(f"  degenerate (b) identity subsample: |Δ| = {deg2}", flush=True)

        summ = {}
        for dname, rows in draws.items():
            summ[dname] = {}
            for a in ("demo",) + ARMS:
                v = np.array([r["on_face"][a] for r in rows], float)
                summ[dname][a] = dict(mean=round(float(v.mean()), 2),
                                      spread=round(float(v.max() - v.min()), 2),
                                      lo=round(float(v.min()), 2),
                                      hi=round(float(v.max()), 2))
            rm = np.array([r["rmse"] for r in rows], float)
            summ[dname]["_rmse_kmp"] = dict(
                mean=round(float(rm.mean()), 2),
                spread=round(float(rm.max() - rm.min()), 2))
            # separation vs its own spread — the §97 reading
            k = np.array([r["on_face"]["kmp_gated"] for r in rows], float)
            for b in ("knn_k100", "dist"):
                o = np.array([r["on_face"][b] for r in rows], float)
                sep = k - o
                summ[dname][f"sep_vs_{b}"] = dict(
                    mean=round(float(sep.mean()), 2),
                    spread=round(float(sep.max() - sep.min()), 2),
                    exceeds_spread=bool(abs(sep.mean()) >
                                        (sep.max() - sep.min())))
        out["arms"][name] = dict(reference_builder=builder.__name__,
                                 draws=draws, summary=summ,
                                 degenerate_cells=dict(
                                     order=dict(abs_delta_on_face=deg,
                                                abs_delta_rmse=deg_rmse,
                                                must_be_zero=(name == "invariant"),
                                                note="§104 replication"),
                                     identity_subsample=dict(abs_delta=deg2,
                                                             must_be_zero=True)))
        ckpt()

    L.KMP_KW.clear(); L.KMP_KW.update(base_kw)
    ckpt()
    for name, a in out["arms"].items():
        print(f"\n--- {name} ---")
        for dname, s in a["summary"].items():
            print(f"  {dname}: kmp {s['kmp_gated']['mean']:.1f} "
                  f"(spread {s['kmp_gated']['spread']:.1f})  "
                  f"demo {s['demo']['mean']:.1f}  "
                  f"knn {s['knn_k100']['mean']:.1f}  dist {s['dist']['mean']:.1f}  "
                  f"hold {s['hold']['mean']:.1f}")
            for b in ("knn_k100", "dist"):
                sp = s[f"sep_vs_{b}"]
                print(f"      sep vs {b:9} {sp['mean']:+6.2f} pts "
                      f"(spread {sp['spread']:.2f}) -> "
                      f"{'EXCEEDS spread' if sp['exceeds_spread'] else 'INSIDE spread'}")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
