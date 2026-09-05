#!/usr/bin/env python3
"""D3 PHASE 2 — leave-one-subject-out across EIGHT bodies, both reference arms.

A fold trains on **seven** bodies.  ⚑ D2's shipped LOSO trains on FOUR and §89's
person curve is **capped at four and explicitly silent past it**, so **there is
no like-for-like D2 number for a 7-body fold.**  Both comparators are carried and
labelled; ⛔ quoting the 7-body result against D2's 4-body LOSO as a corpus
difference is §89.5's mis-citation with the corpora swapped.

TWO REFERENCE-CONSTRUCTION ARMS (§104), and the reason is not cosmetic
--------------------------------------------------------------------
``shipped``   — reference inputs picked by POSITION in the concatenated sample
                array.  Order floor ±4.4 mm / ±4.8 pts (§103.5).  **This is the
                D2-comparable arm**: every D2 number was produced under it, and
                a cross-corpus comparison must hold the method fixed.
``invariant`` — reference inputs picked by a linspace over samples sorted by
                their INPUT values.  Order floor measured at **exactly 0.000**
                (§104.2).  **This is the D3-internal primary**, because the
                shipped arm's floor is large enough to bury what this phase is
                trying to resolve.

⛔ Neither is adopted globally.  ``KMP_KW`` is overridden per cell and restored;
``kmp_core/reactive.py`` and ``d2_kmp.py`` are untouched.

WHAT IS FROZEN (§0.3) — and nothing is re-tuned
-------------------------------------------------
Input ``[sep, closing speed]``; commit-relative frame from achieved FK; the §57
closing-speed gate; ``n_ref`` 120; hold subsampled at fit time; hyperparameters
unchanged.  Arms: ``demonstration`` / ``hold`` / ``dist`` / ``knn k=100`` /
``kmp (gated)`` — ⚑ the k-NN carried deliberately (§89.5), because without it
the table reads as a KMP-specific generalization claim it does not support.

⚑ THE SCORE SET IS BUMP TAKES ONLY -- and this caught a live bug
-----------------------------------------------------------------
Cell A NEVER reaches the prop, so scoring an abort against a landing test asks
whether a take that was not supposed to make contact made contact.  The first
run of this module put the 13 hold-confirming aborts in the score set and the
demonstration's own on-face fell to **71.4 %** on P1 against its true **75.0 %**
(30 hits over 42 takes instead of over 40) -- charged to EVERY arm alike, so no
column looked wrong and nothing failed.  ``D3_PARSING_CONTRACT.md`` §1 already
records this exact defect from ``d3_prop_face.py``; it recurred here because
``_fold`` scores on-face over whatever test set it is handed.

⚑ **A landing test needs its population screened at the CALL SITE, not once in
the scorer** -- the scorer cannot know which takes were meant to land.

The hold-confirming aborts therefore stay in TRAINING (that is what admitting
them is for, §102.1) and their SCORING moves to Phase 4.1, where the question is
about hold behaviour rather than contact.

THE 2x2 (§86), and what it is allowed to vary
-----------------------------------------------
⚑ The ABORT POLICY IS HELD FIXED across all four cells — advanced aborts are out
of training on BEHAVIOURAL grounds (§102.1), not QC grounds.  Only the §86 QC
gate varies, so the 2x2 isolates *training hygiene* rather than conflating two
different decisions.  ⛔ ``score_admitted`` is never a headline: filtering the
test set asks an easier question, and the **demonstration is the control**
because it is not fitted, so its movement between score columns is pure bar
movement.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import eval.d1_arrival as A                                        # noqa: E402
import experiments.d3_loso as L                                    # noqa: E402
from experiments.d2_kmp import demo16                              # noqa: E402
from experiments.d3_admission import sets                          # noqa: E402
from experiments.d3_contact_offset import run as offset_run        # noqa: E402
from experiments.d3_ref_construction import (                      # noqa: E402
    input_sorted_gmr_reference)
from experiments.dataset_d3 import load_d3, subjects               # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold  # noqa: E402
from kmp_core.reactive import correspondence_gmr_reference         # noqa: E402

OUT = Path("notes/d3/loso_n8.json")
N_CONTROL = 8
SEED = 20260825
ARMS = ("kmp_gated", "knn_k100", "dist", "hold")

BUILDERS = dict(shipped=correspondence_gmr_reference,
                invariant=input_sorted_gmr_reference)

# D2 comparators, both labelled — neither is like-for-like with 7 bodies.
D2 = dict(
    loso_4body=dict(on_face_pct=91.7, rmse_approach_mm=21.5,
                    source="D2 shipped LOSO, trains on 4 bodies"),
    curve_k4=dict(on_face_pct=91.7, rmse_approach_mm=21.43,
                  source="notes/d2/ntrain_curve.json k=4 — the curve's LAST "
                         "point; §89 is SILENT past four bodies"))


def _load():
    subs = subjects()
    demos_tr, demos_ex, demos_sc, feats, meta, segs_sc, subj = \
        [], [], [], [], [], [], []
    r_bars = {}
    for s in subs:
        segs, m_ = load_d3(s)
        f = [featurize_take(sg, m) for sg, m in zip(segs, m_)]
        r_bars[s] = A.calibrate_contact_surface(m_)["_r_bar"]
        for k, (sg, m) in enumerate(zip(segs, m_)):
            demos_ex.append(demo16(f[k]))
            demos_tr.append(demo16(f[k])[:, subsample_hold(f[k])[0]])
            demos_sc.append(demo16(f[k], m, contact_inclusive=True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k]); meta.append(m); subj.append(s)
    return (subs, np.array(subj), r_bars,
            (demos_tr, demos_ex, demos_sc, feats, meta, segs_sc), meta)


def main() -> int:
    subs, subj, r_bars, args, meta = _load()
    refs = {s: np.asarray(v, float) for s, v in offset_run()["reference_mm"].items()}
    r_bar = np.mean([r_bars[s] for s in subs], axis=0)
    S = sets(meta)
    TR, SC = set(S["train"]), set(S["score"])
    # `train_all` keeps the abort policy but drops the QC filter (see docstring).
    TR_ALL = SC - set(S["dropped"])
    QC_OK = {(r["subject"], r["segment_idx"])
             for r in json.load(open("notes/d3/take_qc.json"))["per_take"]
             if r["admit"]}
    SC_ADM = {i for i in SC if (meta[i]["subject"], meta[i]["segment_idx"]) in QC_OK}
    # ⚑ score BUMP takes only — see the docstring.  Training pools keep the
    # hold-confirming aborts; only the scoring population is screened.
    SC = {i for i in SC if meta[i]["cell"] != "A"}
    SC_ADM = {i for i in SC_ADM if meta[i]["cell"] != "A"}
    base_kw = dict(L.KMP_KW)

    def fold(name, s, train_pool, score_pool, **over):
        te = np.array([i for i in np.where(subj == s)[0] if i in score_pool])
        tr = np.array([i for i in np.where(subj != s)[0] if i in train_pool])
        L.KMP_KW.clear(); L.KMP_KW.update({**base_kw, **over})
        try:
            return L._fold(*args, tr, te, r_bar, refs, subj, **(
                {} if "shuffle_seed" not in over else {}))
        finally:
            L.KMP_KW.clear(); L.KMP_KW.update(base_kw)

    out = dict(
        test="D3 Phase 2 — LOSO across 8 bodies, two reference-construction arms",
        status="FULL CORPUS — 8 folds, each training on 7 bodies",
        frozen=dict(
            input="[sep, closing speed]", hold_policy="subsampled at fit time",
            hyperparameters="unchanged from D1/D2 — nothing re-tuned",
            gate=f"§57 closing-speed gate at {L.GATE_C}",
            n_ref=base_kw["n_ref"], knn_k=100,
            take_sets="experiments/d3_admission.sets",
            score_population="BUMP takes only — cell A never reaches the prop, "
                             "so a landing test cannot score it (D3_PARSING_"
                             "CONTRACT §1). Hold-confirming aborts stay in "
                             "TRAINING; their scoring is Phase 4.1.",
            arms=list(ARMS),
            reference_arms={k: v.__name__ for k, v in BUILDERS.items()},
            primary="invariant (order floor 0.000) for D3-internal reads; "
                    "shipped for anything quoted against D2",
            abort_policy="advanced aborts out of TRAINING in every cell — a "
                         "behavioural decision (§102.1), held fixed so the 2x2 "
                         "isolates QC hygiene",
            controls=f"{N_CONTROL} volume-matched draws, read against SPREAD (§97)",
            cross_stream_ceiling_ms=25.0),
        d2_comparators=D2,
        order_floor_shipped=dict(rmse_approach_mm=4.43, on_face_pct=4.8,
                                 source="§103.5 / notes/d3/order_dependence_n8.json"),
        arms={}, two_by_two={}, degenerate_cell={}, controls={})

    for name, builder in BUILDERS.items():
        print(f"\n=== reference arm: {name} ===", flush=True)
        folds = {}
        for s in subs:
            f = fold(name, s, TR, SC, ref_builder=builder)
            folds[s] = f
            w = f["windowed"]["kmp_gated"]
            print(f"  {s[3:5]}  n_tr {f['n_train']:3d} n_te {f['n_test']:2d}  "
                  f"rmse {w['rmse_approach_mm']:6.2f}  frac {w['frac_err_approach']:.3f}  "
                  f"on-face kmp {f['on_face_pct']['kmp_gated']:5.1f} "
                  f"demo {f['on_face_pct']['demo']:5.1f}  cov {f['cov_median']:.4f}",
                  flush=True)
        out["arms"][name] = dict(folds=folds)

        # pooled means across folds, per arm
        pooled = {}
        for a in ARMS + ("demo",):
            row = {}
            if a != "demo":
                for k in ("rmse_approach_mm", "frac_err_approach"):
                    row[k] = round(float(np.mean(
                        [folds[s]["windowed"][a][k] for s in subs])), 3)
                row["never_arrives_rate"] = round(float(np.mean(
                    [folds[s]["arrival"][a]["never_arrives_rate"] for s in subs])), 4)
            row["on_face_pct"] = round(float(np.mean(
                [folds[s]["on_face_pct"][a] for s in subs])), 1)
            pooled[a] = row
        pooled["_cov_median"] = round(float(np.mean(
            [folds[s]["cov_median"] for s in subs])), 4)
        out["arms"][name]["pooled"] = pooled

        # degenerate cell — must be 0 for `invariant`, is the floor for `shipped`
        s0 = subs[0]
        te0 = np.array([i for i in np.where(subj == s0)[0] if i in SC])
        tr0 = np.array([i for i in np.where(subj != s0)[0] if i in TR])
        L.KMP_KW.clear(); L.KMP_KW.update({**base_kw, "ref_builder": builder})
        try:
            sh = L._fold(*args, tr0, te0, r_bar, refs, subj, shuffle_seed=SEED)
        finally:
            L.KMP_KW.clear(); L.KMP_KW.update(base_kw)
        b = folds[s0]
        out["degenerate_cell"][name] = dict(
            fold=s0, must_be_zero=True,
            rmse_delta_mm=round(float(sh["windowed"]["kmp_gated"]["rmse_approach_mm"]
                                      - b["windowed"]["kmp_gated"]["rmse_approach_mm"]), 4),
            on_face_delta_pts=round(float(sh["on_face_pct"]["kmp_gated"]
                                          - b["on_face_pct"]["kmp_gated"]), 4),
            cov_delta=round(float(sh["cov_median"] - b["cov_median"]), 6))
        print(f"  degenerate cell: {out['degenerate_cell'][name]}", flush=True)

        # volume-matched controls, multiple draws (§97)
        rng = np.random.default_rng(SEED)
        pool = np.array(sorted(SC))
        n_te = int(np.median([folds[s]["n_test"] for s in subs]))
        ctrl = []
        for _ in range(N_CONTROL):
            te = rng.choice(pool, size=n_te, replace=False)
            tr = np.array([i for i in TR if i not in set(te)])
            L.KMP_KW.clear(); L.KMP_KW.update({**base_kw, "ref_builder": builder})
            try:
                ctrl.append(L._fold(*args, tr, te, r_bar, refs, subj))
            finally:
                L.KMP_KW.clear(); L.KMP_KW.update(base_kw)
        pull = lambda k: np.array(                                   # noqa: E731
            [c["on_face_pct"]["kmp_gated"] if k == "on_face_pct"
             else c[k] if k in ("cov_median", "support_dist_median")
             else c["windowed"]["kmp_gated"][k] for c in ctrl], float)
        keys = ("rmse_approach_mm", "frac_err_approach", "on_face_pct",
                "cov_median", "support_dist_median")
        out["controls"][name] = dict(
            n_draws=N_CONTROL,
            mean={k: round(float(pull(k).mean()), 4) for k in keys},
            spread={k: round(float(np.ptp(pull(k))), 4) for k in keys},
            note="the spread across identically-constructed draws is the noise "
                 "floor for every fold-level comparison (§97)")
        print(f"  controls spread: "
              f"{ {k: out['controls'][name]['spread'][k] for k in keys} }", flush=True)

    # ---- §86 2x2, on the D2-comparable (shipped) arm only ----
    print("\n=== 2x2 training hygiene (shipped arm) ===", flush=True)
    for tr_name, tr_pool in (("train_all", TR_ALL), ("train_admitted", TR)):
        for sc_name, sc_pool in (("score_all", SC), ("score_admitted", SC_ADM)):
            cell = {}
            for s in subs:
                cell[s] = fold("shipped", s, tr_pool, sc_pool,
                               ref_builder=BUILDERS["shipped"])
            row = {a: round(float(np.mean([cell[s]["on_face_pct"][a] for s in subs])), 1)
                   for a in ("demo",) + ARMS}
            row["_rmse_kmp"] = round(float(np.mean(
                [cell[s]["windowed"]["kmp_gated"]["rmse_approach_mm"] for s in subs])), 2)
            out["two_by_two"][f"{tr_name}/{sc_name}"] = row
            print(f"  {tr_name}/{sc_name}: {row}", flush=True)

    out["reading"] = (
        "PRIMARY = arms.invariant (order floor 0.000). arms.shipped is the "
        "D2-comparable arm and carries the ±4.4 mm / ±4.8 pt order floor. "
        "⛔ A 7-body fold has no like-for-like D2 number — both D2 comparators "
        "train on 4 bodies (§89.5).")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
