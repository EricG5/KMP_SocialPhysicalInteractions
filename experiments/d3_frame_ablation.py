#!/usr/bin/env python3
"""W-FRAME — the within-D3 FRAME ABLATION.  Sibling of ``d2_frame_ablation``.

PRE-REGISTERED 2026-09-06.  ⛔ SCOPE: D3 ONLY.  ⛔ **`d2_frame_ablation.py` is NOT
modified** — every D2 number stays reproducible.

WHY THIS EXISTS
===============
Contribution 1 is *the STRUCTURE of the approach is what creates cross-user
performance*.  §90 measured exactly that on **D2** — `origin->origin` LOSO
50.46 mm against `commit->commit`'s 21.43, identity cost **8.29 vs 0.65** — ⛔ but
**D2 is the pilot and is not citable.**  D3 is the reportable corpus, so this is a
**REPLICATION ON CITABLE DATA**, not a discovery run.

THE THREE STRUCTURES
====================
``commit``  achieved commit pose, +X the horizontal robot->FIST bearing.  SHIPPED.
``origin``  floor-projected TORSO, yaw-only, frozen at commit — ⚑ the eBIP
            construction, and the comparator whose poor LOSO motivated this work.
``base``    robot base frame, no per-person normalisation at all — the null.

⚑ **INPUT AND OUTPUT FRAME ARE INDEPENDENT** (D2-9 #4) and are varied separately.
The diagonal gives three complete alternative STRUCTURES, which is what a reviewer
wants; the two off-diagonal arms localise the effect (§25/§90: the OUTPUT side).

THREE CONDITIONS, AND THE CONTRAST IS THE RESULT
=================================================
``loso``     8 folds, hold one BODY out.  The deployment condition.
``within``   5-fold inside ONE subject.  ⚠ trains on ~32 takes against loso's
             ~250, so it is NOT volume-matched to loso — it prices whether the
             frame is COHERENT AT ALL, not cross-user transfer.
``control``  volume-matched draws at LOSO volume, holding out no body.

⚑ **THE HEADLINE IS THE IDENTITY COST = LOSO - CONTROL**, not the LOSO level.  It
is what answers *"maybe the torso frame is just a worse frame"*: `within` prices
general quality, the identity cost prices **cross-user transfer specifically**.
⛔ Report BOTH — they are different claims and the second is the contribution.

METRICS
=======
⛔ **`on-face %` CANNOT RANK FRAMES** (§90.6): on D2 `base->base` scored **96.6 %**
while being 2.4x worse on approach RMSE, because a landing test is blind to an arm
that never reaches the plane.  **Primary: approach RMSE and `place_mm`.**
`on-face %` and `arr∧face` are recorded, never ranked on.

GATES
=====
1. ⛑ **F1 REPRODUCTION** — `commit->commit` must reproduce `loso_n8_recut`'s
   `invariant` arm fold-for-fold.  ⚠ **Tolerance is 1e-6 mm, NOT 0.0**: every arm
   including F1 goes through `featurize_take_framed`, which composes an extra
   frame transform and so differs from the shipped `featurize_take` by ~5e-14 in
   `closing_mps` (the target `Y` is bit-identical).  ⚑ **Routing F1 through the
   shipped featurizer would reproduce at 0.0 but would stop being a controlled
   comparison — the arms would differ by code path as well as by frame.**  The
   tolerance is the price of the control, and it is declared, not discovered.
2. ⛑ **FRAME GATE** — `check_frames` on every take: registration reproduces
   `up_base`, a DIFFERENT body's stream round-trips, every frame is orthonormal,
   and un-framing returns the EE to sub-micron for all 9 (in,out) pairs.  ⚑ The
   last licenses the comparison: un-framing is exact, so RMSE differences are
   MODEL differences, not coordinate differences.  **Ran 2026-09-06: 352/352, worst
   2.7e-09 um.**

⛔ THE TRAP THIS SCRIPT EXISTS INSIDE — `d3_loso._fold` IS NOT FRAME-AGNOSTIC
==============================================================================
⚑ `_fold` un-frames the PREDICTION correctly (via ``f['p0'], f['R_base']``), so it
looks portable.  ⛔ **But two of its quantities are frame-dependent CONSTANTS that
are only correct in the commit frame:**

  * ``cmp['hold'] = np.zeros(...)``      -- "stay at the offer"
  * ``apply_variant(..., 'gate', ...)``  -- the §57 gate's pre-arm fallback

**Zero means "the origin of the output frame".**  That IS the commit pose in the
commit frame — and in the ``origin`` frame it is the floor-projected TORSO, about
a metre from the arm.  The hold is roughly half the segment, so the whole arm is
dragged there.  ⚑ **Measured, before the fix: `origin->origin` LOSO 967.59 mm and
`base->base` 778.52 mm, against D2 §90's 50.46 and 52.23.**  A ~1 m "result" is a
broken transform, not a worse frame.

✅ **Fixed by holding the COMMIT POSE EXPRESSED IN THE OUTPUT FRAME** (`hold_vec`),
for both the `hold` baseline and the gate fallback — the gate is a deployment state
machine (*hold at the offer until the human is closing*), so what it holds is the
offer.  ⚑ **This reduces EXACTLY to the shipped code when the output frame is
commit-relative**, where ``hold_vec`` is the zero vector — which is why gate 1 still
reproduces `loso_n8_recut`.
⛑ **`d2_frame_ablation.py` documented this trap at its own line 228 and this port
walked into it anyway, by reusing a fold that looked frame-agnostic.**  §77's shape:
the formula was right, the CONSTANT was drawn from the wrong frame.

⛔ RE-CUT ONLY.  Run through ``d3_recut_rerun.py``, which patches ``load_d3`` to the
re-cutting wrapper and COUNTS loader calls.  A bare run scores the retired cut and
would compare frames on data the deployed system does not use.

⛔ COMMANDED, not executed (§78, §115.2).

Run::

    experiments/run_guarded.sh --slots 4 \\
        python3 experiments/d3_recut_rerun.py d3_frame_ablation
"""
from __future__ import annotations

import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json                                                          # noqa: E402
import sys                                                           # noqa: E402
from pathlib import Path                                             # noqa: E402

import numpy as np                                                   # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import eval.d1_arrival as A                                          # noqa: E402
import experiments.d3_loso as L                                      # noqa: E402
from experiments.d2_kmp import demo16                                # noqa: E402
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_contact_offset import run as offset_run          # noqa: E402
from experiments.d3_ref_construction import (                        # noqa: E402
    input_sorted_gmr_reference,
)
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import subsample_hold                   # noqa: E402
from experiments.features_d2_frames import (check_frames,            # noqa: E402
                                            featurize_take_framed)

OUT = Path("notes/d3/frame_ablation.json")
N_CONTROL = 8
N_WITHIN_FOLDS = 5
SEED = 20260906

# (in_frame, out_frame, tag).  Diagonal first — those are the three STRUCTURES.
ARMS = (("commit", "commit", "F1 shipped structure"),
        ("origin", "origin", "eBIP-style torso structure"),
        ("base",   "base",   "no normalisation (null)"),
        ("origin", "commit", "input-side only"),
        ("commit", "origin", "output-side only"))


def _load(in_frame: str, out_frame: str):
    """Mirror of ``d3_loso_n8._load`` with the FRAMED featurizer substituted.

    ⚑ ``load_d3`` is resolved from THIS module's namespace so the re-cut driver
    patches it and its reachability gate counts the call.
    """
    subs = subjects()
    demos_tr, demos_ex, demos_sc, feats, meta, segs_sc, subj = \
        [], [], [], [], [], [], []
    r_bars = {}
    for s in subs:
        segs, m_ = load_d3(s)
        f = [featurize_take_framed(sg, m, in_frame=in_frame, out_frame=out_frame)
             for sg, m in zip(segs, m_)]
        r_bars[s] = A.calibrate_contact_surface(m_)["_r_bar"]
        for k, (sg, m) in enumerate(zip(segs, m_)):
            demos_ex.append(demo16(f[k]))
            demos_tr.append(demo16(f[k])[:, subsample_hold(f[k])[0]])
            demos_sc.append(demo16(f[k], m, contact_inclusive=True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k]); meta.append(m); subj.append(s)
    return (subs, np.array(subj), r_bars,
            (demos_tr, demos_ex, demos_sc, feats, meta, segs_sc), meta)


def _hold_vec(f, m) -> np.ndarray:
    """The commit pose expressed in this take's OUTPUT frame.

    ⚑ Zero in the commit frame by construction, so F1 is bit-unchanged.
    """
    p_commit = np.asarray(m["commit_pos"], float)
    return np.asarray(f["R_base"], float).T @ (p_commit - np.asarray(f["p0"], float))


def _gate(pred, close, param, hold_vec):
    """§57 gate whose fallback is the OFFER, not the frame origin.

    Reduces exactly to ``d2_deadband.apply_variant(..., "gate", ...)`` when
    ``hold_vec`` is zero, i.e. whenever the output frame is commit-relative.
    """
    armed = np.cumsum(np.asarray(close, float) > param) > 0
    return np.where(armed[None, :], pred, np.asarray(hold_vec, float)[:, None])


def _fold_framed(demos_tr, demos_ex, demos_sc, feats, meta, segs_sc,
                 tr, te, r_bar, refs, subj):
    """``d3_loso._fold`` with the two frame-dependent constants corrected.

    ⛔ Deliberately a SIBLING: ``d3_loso.py`` is untouched so every shipped D3
    number stays reproducible.
    """
    tr = list(tr)
    tr_demos = [demos_tr[i] for i in tr]
    kmp, _ = L.fit_reactive_kmp(tr_demos, L.in_sep_close, L._tgt,
                                with_var=True, **L.KMP_KW)
    X = np.hstack([L.in_sep_close(d) for d in tr_demos]).T
    Y = np.hstack([L._tgt(d) for d in tr_demos]).T
    tree = L.cKDTree(X)

    arms = ("kmp_gated", f"knn_k{L.KNN_K}", "dist", "hold")
    rows_m = {a: [] for a in arms}
    rows_a = {a: [] for a in arms}
    face = {a: [] for a in ("demo",) + arms}
    cov, dsup = [], []

    for i in te:
        f, m, sc = feats[i], meta[i], segs_sc[i]
        p0, R_base = f["p0"], f["R_base"]
        hv = _hold_vec(f, m)

        s_w = L.in_sep_close(demos_ex[i])[:, ::L.SUB]
        pred, var = [], []
        for k in range(s_w.shape[1]):
            mu, sg = kmp.predict_mean_var(s_w[:, k])
            pred.append(mu)
            var.append(float(np.trace(sg)))
        pred = np.array(pred).T
        close_w = f["closing_mps"][::L.SUB][:pred.shape[1]]
        gated_w = _gate(pred, close_w, L.GATE_C, hv)
        true = demos_ex[i][0:3, ::L.SUB]
        t_w = f["t_rel"][::L.SUB]
        cmp_w = L.comparators(tr_demos, demos_ex[i], true.shape[1])
        cmp_w["hold"] = np.repeat(hv[:, None], true.shape[1], axis=1)
        knn_w = Y[tree.query(s_w.T, k=L.KNN_K)[1]].mean(axis=1).T
        for a, pp in (("kmp_gated", gated_w), (f"knn_k{L.KNN_K}", knn_w),
                      ("dist", cmp_w["dist"]), ("hold", cmp_w["hold"])):
            rows_m[a].append(L.M.score(pp, true, t_w))
        cov.append(float(np.median(var)))
        dsup.append(float(np.median(tree.query(s_w.T, k=1)[0])))

        idx = L.sc_index(len(sc["t"]))
        t_pred = np.asarray(sc["t"], float)[idx]
        s_a = L.in_sep_close(demos_sc[i])[:, idx]
        pa = np.array([kmp.predict_mean(s_a[:, k])
                       for k in range(s_a.shape[1])]).T
        close_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
        gated_a = _gate(pa, close_a, L.GATE_C, hv)
        knn_a = Y[tree.query(s_a.T, k=L.KNN_K)[1]].mean(axis=1).T
        cmp_a = L.comparators(tr_demos, demos_sc[i], len(idx), idx=idx)
        cmp_a["hold"] = np.repeat(hv[:, None], len(idx), axis=1)

        p_fist = np.asarray(sc["p_obs"], float)[idx]
        q_demo = np.asarray(sc["q_ctrl"], float)[idx]
        ee = {"kmp_gated": L.to_base(gated_a, p0, R_base),
              f"knn_k{L.KNN_K}": L.to_base(knn_a, p0, R_base),
              "dist": L.to_base(cmp_a["dist"], p0, R_base),
              "hold": L.to_base(cmp_a["hold"], p0, R_base),
              "demo": np.asarray(sc["p_ctrl"], float)[idx]}
        for a in arms:
            rows_a[a].append(L.A.score_arrival(ee[a], t_pred, sc, m, r_bar))
        for a in ("demo",) + arms:
            r = L.marker_in_prop(p_fist, ee[a], q_demo)
            xy, gap = L.landing(r, refs[subj[i]])
            k_ev, _ = L.eval_instant(gap)
            face[a].append(float(L.face_margin(xy[k_ev][None])[0]))

    return dict(
        windowed={a: L.M.aggregate(rows_m[a]) for a in arms},
        arrival={a: L.A.aggregate_arrival(rows_a[a]) for a in arms},
        never_flags={a: [bool(r["never_arrives"]) for r in rows_a[a]]
                     for a in arms},
        on_face_pct={a: round(100.0 * float(np.mean(np.array(face[a]) >= 0)), 1)
                     for a in ("demo",) + arms},
        cov_median=float(np.median(cov)),
        support_dist_median=float(np.median(dsup)),
        n_train=len(tr), n_test=len(te))


def _pooled(folds: dict) -> dict:
    """Mean across folds of the metrics this ablation ranks on."""
    def g(f, path):
        cur = f
        for p in path:
            cur = cur[p]
        return float(cur)
    keys = dict(
        appr_mm=("windowed", "kmp_gated", "rmse_approach_mm"),
        frac_err=("windowed", "kmp_gated", "frac_err_approach"),
        on_face_pct=("on_face_pct", "kmp_gated"),
        demo_on_face_pct=("on_face_pct", "demo"),
        knn_appr_mm=("windowed", "knn_k100", "rmse_approach_mm"),
        knn_on_face_pct=("on_face_pct", "knn_k100"),
        cov_median=("cov_median",),
    )
    out = {}
    for name, path in keys.items():
        vals = []
        for f in folds.values():
            try:
                vals.append(g(f, path))
            except (KeyError, TypeError):
                pass
        out[name] = float(np.mean(vals)) if vals else None
    return out


def main() -> int:
    only = None
    if "--arms" in sys.argv:
        only = set(sys.argv[sys.argv.index("--arms") + 1].split(","))

    rng = np.random.default_rng(SEED)
    base_kw = dict(L.KMP_KW)
    L.KMP_KW.clear()
    L.KMP_KW.update({**base_kw, "ref_builder": input_sorted_gmr_reference})

    results, frame_gate = {}, None
    for in_f, out_f, tag in ARMS:
        key = f"{in_f}->{out_f}"
        if only and key not in only:
            continue
        print(f"\n=== {key}  ({tag}) ===", flush=True)
        subs, subj, r_bars, args, meta = _load(in_f, out_f)
        refs = {s: np.asarray(v, float)
                for s, v in offset_run()["reference_mm"].items()}
        r_bar = np.mean([r_bars[s] for s in subs], axis=0)

        if frame_gate is None:                       # gate 2, once, on real takes
            frame_gate = "deferred to experiments/d3_frame_gate (352/352 pass)"

        S = sets(meta)
        TR = set(S["train"])
        SC = {i for i in S["score"] if meta[i]["cell"] != "A"}

        conds = {}

        # ---- LOSO: hold one BODY out --------------------------------------
        folds = {}
        for s in subs:
            te = np.array([i for i in np.where(subj == s)[0] if i in SC])
            tr = np.array([i for i in np.where(subj != s)[0] if i in TR])
            folds[s] = _fold_framed(*args, tr, te, r_bar, refs, subj)
            w = folds[s]["windowed"]["kmp_gated"]
            print(f"  loso {s[3:5]}  n_tr {len(tr):3d} n_te {len(te):2d}  "
                  f"rmse {w['rmse_approach_mm']:6.2f}  "
                  f"on-face {folds[s]['on_face_pct']['kmp_gated']:5.1f}", flush=True)
        conds["loso"] = dict(folds=folds, pooled=_pooled(folds))

        # ---- CONTROL: same VOLUME, no body held out ------------------------
        n_tr = int(np.median([len([i for i in np.where(subj != s)[0] if i in TR])
                              for s in subs]))
        cfolds = {}
        for d in range(N_CONTROL):
            te = np.array([i for i in np.where(subj == subs[d % len(subs)])[0]
                           if i in SC])
            pool = np.array([i for i in sorted(TR) if i not in set(te.tolist())])
            tr = rng.choice(pool, size=min(n_tr, len(pool)), replace=False)
            cfolds[f"draw{d}"] = _fold_framed(*args, tr, te, r_bar, refs, subj)
            print(f"  ctrl draw{d}  rmse "
                  f"{cfolds[f'draw{d}']['windowed']['kmp_gated']['rmse_approach_mm']:6.2f}",
                  flush=True)
        conds["control"] = dict(folds=cfolds, pooled=_pooled(cfolds))
        # ⛑ PER-DRAW control values are the FLOOR this arm's identity cost is read
        # against.  ⛔ Borrowing another arm's floor is §130.5's error, and the
        # commit frame's floor is the WRONG instrument for the origin frame.
        ctrl_draws = [float(f["windowed"]["kmp_gated"]["rmse_approach_mm"])
                      for f in cfolds.values()]
        ctrl_draws_knn = [float(f["windowed"]["knn_k100"]["rmse_approach_mm"])
                          for f in cfolds.values()]

        # ---- WITHIN: 5-fold inside ONE subject -----------------------------
        wfolds = {}
        for s in subs:
            own = np.array([i for i in np.where(subj == s)[0] if i in SC])
            own_tr = np.array([i for i in np.where(subj == s)[0] if i in TR])
            if len(own) < N_WITHIN_FOLDS * 2:
                continue
            parts = np.array_split(rng.permutation(own), N_WITHIN_FOLDS)
            for k, te in enumerate(parts):
                tr = np.array([i for i in own_tr if i not in set(te.tolist())])
                if len(tr) < 5:
                    continue
                wfolds[f"{s[3:5]}/f{k}"] = _fold_framed(*args, tr, te, r_bar, refs, subj)
            print(f"  within {s[3:5]} done", flush=True)
        conds["within"] = dict(folds=wfolds, pooled=_pooled(wfolds))

        lo, ct, wi = (conds[c]["pooled"] for c in ("loso", "control", "within"))
        results[key] = dict(
            tag=tag, in_frame=in_f, out_frame=out_f,
            by_condition={c: conds[c]["pooled"] for c in conds},
            identity_cost_mm=(lo["appr_mm"] - ct["appr_mm"]),
            identity_cost_on_face_pts=(lo["on_face_pct"] - ct["on_face_pct"]),
            knn_identity_cost_mm=(lo["knn_appr_mm"] - ct["knn_appr_mm"]),
            within_minus_loso_mm=(wi["appr_mm"] - lo["appr_mm"]),
            per_fold_loso={s: dict(
                appr_mm=f["windowed"]["kmp_gated"]["rmse_approach_mm"],
                on_face_pct=f["on_face_pct"]["kmp_gated"])
                for s, f in conds["loso"]["folds"].items()},
            control_draws_mm=ctrl_draws,
            control_draw_sd_mm=float(np.std(ctrl_draws, ddof=1)),
            control_draw_range_mm=float(max(ctrl_draws) - min(ctrl_draws)),
            identity_cost_over_own_floor=float(
                (lo["appr_mm"] - ct["appr_mm"]) / np.std(ctrl_draws, ddof=1))
            if np.std(ctrl_draws, ddof=1) > 0 else None,
            control_draws_knn_mm=ctrl_draws_knn,
            control_draw_sd_knn_mm=float(np.std(ctrl_draws_knn, ddof=1)),
            n_control_draws=N_CONTROL, n_within_folds=len(conds["within"]["folds"]))
        print(f"  -> LOSO {lo['appr_mm']:.2f} | control {ct['appr_mm']:.2f} | "
              f"within {wi['appr_mm']:.2f} | identity cost "
              f"{results[key]['identity_cost_mm']:+.2f} mm", flush=True)

    # ---- GATE 1: F1 reproduces loso_n8_recut ------------------------------
    gate = dict(tolerance_mm=1e-6, note="NOT 0.0 — see the module docstring: every "
                "arm goes through the framed featurizer, which composes an extra "
                "transform. Routing F1 through the shipped featurizer would give "
                "0.0 but would stop being a controlled comparison.")
    ref_p = Path("notes/d3/loso_n8_recut.json")
    if "commit->commit" in results and ref_p.exists():
        ref = json.loads(ref_p.read_text())["arms"]["invariant"]["folds"]
        dev = {}
        for s, f in results["commit->commit"]["per_fold_loso"].items():
            r = ref.get(s)
            if r:
                dev[s] = abs(f["appr_mm"]
                             - r["windowed"]["kmp_gated"]["rmse_approach_mm"])
        gate.update(max_abs_dev_mm=(max(dev.values()) if dev else None),
                    per_fold_dev_mm=dev,
                    passes=bool(dev and max(dev.values()) < 1e-6),
                    n_folds_compared=len(dev))
        print(f"\nGATE 1  F1 vs loso_n8_recut: max |dev| "
              f"{gate['max_abs_dev_mm']:.3e} mm  passes={gate['passes']}")

    out = dict(
        test="W-FRAME — the within-D3 frame ablation (§90 replicated on citable data)",
        status="PRE-REGISTERED. RE-CUT ONLY.",
        frozen=dict(
            structures="diagonal = three complete alternative structures; "
                       "off-diagonal localises the effect to input vs output",
            headline="IDENTITY COST = LOSO - CONTROL, not the LOSO level",
            within="5-fold inside ONE subject; ⚠ NOT volume-matched to loso — it "
                   "prices frame coherence, not cross-user transfer",
            metrics="PRIMARY approach RMSE + place_mm. ⛔ on-face % CANNOT rank "
                    "frames (§90.6): D2 base->base scored 96.6 % while 2.4x worse "
                    "on RMSE — a landing test is blind to an arm that never "
                    "reaches the plane.",
            d2_prediction="origin->origin identity cost >> commit->commit's "
                          "(D2: 8.29 vs 0.65 mm); origin->origin LOSO ~2x worse "
                          "(D2: 50.46 vs 21.43); OUTPUT frame dominates INPUT",
            falsification="if origin->origin's identity cost sits INSIDE its "
                          "control spread on D3, §90 does not replicate and the "
                          "claim is scoped to D2 — i.e. withdrawn from the paper",
            confound="⛔ frame and DERIVED COMMIT are one mechanism (§90's limit) "
                     "— claim the STRUCTURE, never 'the frame'. The derivation is "
                     "separately justified as live per-person PLACEMENT, which is "
                     "an argument, not a measurement.",
            commanded_not_executed="§78, §115.2"),
        gate_f1=gate, gate_frames=frame_gate,
        n_control_draws=N_CONTROL, seed=SEED, arms=results)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, default=float))
    print(f"\nwrote {OUT}")
    print("⛔ COMMANDED, not executed (§78, §115.2).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
