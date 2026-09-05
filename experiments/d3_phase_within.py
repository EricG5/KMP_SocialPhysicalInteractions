#!/usr/bin/env python3
"""D3 W-P1/W-P2 — WITHIN-SUBJECT evaluation of the phase-input frontier,
plus the MATCHED comparators the shipped table never had.

Why this exists (Eric, 2026-08-28)
-----------------------------------
Every number in §116 is **LOSO**.  `notes/d3/kmp_w5.json` is a one-subject
sanity read on the baseline input and is labelled "not a result".  So the
frontier has never been asked the question that separates its two possible
mechanisms:

* **gap wins within-subject too**  → the channel makes a better MAP.
* **gap wins LOSO only**           → the channel is a **TRANSFER** mechanism.
  It does not help a model that already knows the body; it helps a model
  meeting an unfamiliar one.  ⚑ This is the stronger and more specific claim,
  and LOSO performance is this project's contribution.
* **gap wins within-subject only** → it is fitting the training bodies.  ⛔ Do
  not adopt.

The reading is **pre-registered** in `notes/d3/phase_decision_rule.json`
(W-P0), written before this ran.  Do not re-derive it here.

W-P2 — THE COMPARATOR WAS NEVER MATCHED
----------------------------------------
⚑ `d3_phase_eval.py` builds its k-NN tree from ``in_p0``.  **The gap arms have
been beating a k-NN that was never given the gap channel** — §91's rule (*a
change applied to one arm must be applied to EVERY arm before any column is
read*) unapplied.  It matters here more than usual: on the shipped LOSO table
the ungated k-NN at ``k=100`` already reaches **87.5 %** arrives-and-on-face,
**above all three KMP arms**, so the gap channel's headline is partly the KMP
closing a gap to a local averager.

Matched set, all four scored through the SAME rollout machinery so the
comparison is not confounded by the gate or by open- vs closed-loop:

* ``knn k=100``               — shipped, ungated, open loop.  Continuity only.
* ``knn k=100 [p0,gated]``    — the matched CONTROL.
* ``knn k=100 [gap x0.5]``    — matched test, closed loop.
* ``knn k=100 [gap x1]``      — matched test, closed loop.

FOLDS
------
K = 5 **within each subject**, stratified by cell (deterministic round-robin
over cell-sorted takes — **no RNG**, because a draw is exactly what broke the
person-curve gate at §77 instance 23).  Admitted training takes per subject are
29–42, so each fit sees ~23–34 takes.  ⚠ **That thinness is this read's own
scope condition and must travel with every number it produces.**

THREE GATES
------------
1. **LOSO reproduction** — run P0 through THIS harness with LOSO folds and
   require it to reproduce ``notes/d3/loso_n8.json`` per fold.  A within-subject
   harness has no shipped artifact of its own to gate against; changing only the
   fold definition is what proves the machinery.
2. **Rollout equivalence** — the generic ``_rollout(predict_fn)`` here must
   reproduce ``d3_phase_input.rollout(kmp)`` exactly.  Two loops that could
   drift are worse than one.
3. **Degenerate comparator cell** (§97) — ``knn [gap x0]`` must equal
   ``knn [p0,gated]`` EXACTLY.  A constant-zero appended dimension cannot change
   a Euclidean KD-tree query, so any difference is a plumbing bug.

⛔ **NOT comparable across arms:** ``cov_median`` and ``support_dist`` are
functions of the input space (§90.3).  Amplification is the comparable quantity
and lives in ``d3_phase_covariance``.

⛔ Nothing is adopted here.  Reference builder is ``invariant`` only (order
floor 0.000, §104) — this is a D3-internal read.

Run::

    experiments/run_guarded.sh experiments.d3_phase_within
"""

from __future__ import annotations

import argparse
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
from experiments.d1_kmp import SUB, _tgt, comparators                # noqa: E402
from experiments.d2_arrival import sc_index                          # noqa: E402
from experiments.d2_contact_velocity import STALL_EPS                # noqa: E402
from experiments.d2_deadband import apply_variant                    # noqa: E402
from experiments.d2_deployment_readiness import jerk_rms             # noqa: E402
from experiments.d2_kmp import KMP_KW, demo16                        # noqa: E402
from experiments.d2_prop_face import (eval_instant, face_margin,     # noqa: E402
                                      landing, marker_in_prop)
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_contact_offset import run as offset_run          # noqa: E402
from experiments.d3_loso import GATE_C, KNN_K                        # noqa: E402
from experiments.d3_phase_eval import (OVERSHOOT_MM, band_of,        # noqa: E402
                                       in_band)
from experiments.d3_phase_input import (R_GAP, extend, in_p0,        # noqa: E402
                                        rollout, terminal)
from experiments.d3_ref_construction import (                        # noqa: E402
    input_sorted_gmr_reference,
)
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import (featurize_take, onsets,         # noqa: E402
                                     subsample_hold)
from kmp_core.reactive import fit_reactive_kmp                       # noqa: E402

OUT = Path("notes/d3/phase_within.json")
K_FOLDS = 5
# G2/G3 are CODE-IDENTITY checks, not statistical ones: a rollout that agrees on
# the first N takes agrees on all of them or the loops differ. Capped so the
# gates do not double the run's cost.
GATE_CAP = 24
GAP_SCALES = (0.5, 1.0)


def _in_gap(g):
    def f(d, _g=g):
        return np.vstack([d[6:9], d[15:16], _g * d[R_GAP:R_GAP + 1]])
    return f


KMP_ARMS = [("P0 [sep,closing]", in_p0, None)] + \
           [(f"gap x{g:g}", _in_gap(g), g) for g in GAP_SCALES]

# matched comparators: (label, input_fn, gap_scale or None, gated?)
KNN_ARMS = [(f"knn k={KNN_K} [p0,gated]", in_p0, None, True)] + \
           [(f"knn k={KNN_K} [gap x{g:g}]", _in_gap(g), g, True)
            for g in GAP_SCALES]
BASELINES = ("hold", "dist", f"knn k={KNN_K}")
ALL_ARMS = ([a for a, _, _ in KMP_ARMS] + list(BASELINES) +
            [a for a, _, _, _ in KNN_ARMS])


def _rollout(predict, S_phase, closing, gap_scale=None):
    """Generic closed-loop rollout.

    ``predict(s) -> (mu3, var_scalar)``.  When ``gap_scale`` is None the phase
    row is absent and this degenerates to gated open-loop prediction, which is
    exactly what makes the k-NN control matched rather than merely adjacent.
    Gated with the §57 rule applied INSIDE the loop (cumulative "armed" mask),
    identical to ``d3_phase_input.rollout``.
    """
    n = S_phase.shape[1]
    armed = np.cumsum(closing > GATE_C) > 0
    out = np.zeros((3, n))
    var = np.zeros(n)
    corr = np.zeros(3)
    for k in range(n):
        s = S_phase[:, k].copy()
        if gap_scale is not None:
            s[4] = gap_scale * float(np.linalg.norm(S_phase[:3, k] - corr))
        mu, v = predict(s)
        var[k] = v
        corr = np.asarray(mu, float)[:3] if armed[k] else np.zeros(3)
        out[:, k] = corr
    return out, var


def _knn_predict(tree, Y, k):
    def f(s):
        return Y[tree.query(np.asarray(s, float)[None], k=k)[1][0]].mean(axis=0), \
            float("nan")
    return f


def _kmp_predict(kmp):
    def f(s):
        mu, sg = kmp.predict_mean_var(s)
        return np.asarray(mu, float)[:3], float(np.trace(sg))
    return f


def cell_folds(idxs, cells, k=K_FOLDS):
    """Deterministic cell-stratified K folds. No RNG (§77 instance 23)."""
    order = sorted(range(len(idxs)), key=lambda j: (str(cells[j]), int(idxs[j])))
    fold = np.empty(len(idxs), int)
    for rank, j in enumerate(order):
        fold[j] = rank % k
    return fold


def agg(r):
    if not r:
        return None
    vs = np.array([x["v_star"] for x in r], float)
    al = np.array([x["along_mm"] for x in r], float)
    acc = [x["accept"] for x in r if x["accept"] is not None]
    return dict(
        n=len(r),
        rmse_approach_mm=round(float(np.nanmedian(
            [x["rmse_approach_mm"] for x in r])), 2),
        frac_err=round(float(np.nanmedian([x["frac_err"] for x in r])), 3),
        on_face_pct=round(100.0 * float(np.mean([x["on_face"] for x in r])), 1),
        accept_pct=(round(100.0 * float(np.mean(acc)), 1) if acc else None),
        n_accept_scored=len(acc),
        never_arrives_rate=round(float(np.mean(
            [x["never_arrives"] for x in r])), 4),
        arrives_and_on_face_pct=round(100.0 * float(np.mean(
            [(not x["never_arrives"]) and x["on_face"] for x in r])), 1),
        place_mm=round(float(np.nanmedian([x["place_mm"] for x in r])), 2),
        along_mm=round(float(np.nanmedian(al)), 2),
        overshoot_over_10mm_pct=round(100.0 * float(
            np.mean(al > OVERSHOOT_MM)), 1),
        overshoot_p90_mm=round(float(np.percentile(al, 90)), 1),
        short_over_10mm_pct=round(100.0 * float(np.mean(al < -OVERSHOOT_MM)), 1),
        v_star_mps=round(float(np.nanmedian(vs)), 4),
        v_peak_mps=round(float(np.nanmedian([x["v_peak"] for x in r])), 4),
        stalled_pct=round(100 * float(np.mean(np.abs(vs) < STALL_EPS)), 1),
        retreating_pct=round(100 * float(np.mean(vs < -STALL_EPS)), 1),
        jerk_rms=round(float(np.nanmedian([x["jerk"] for x in r])), 1))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--modes", default="within,loso")
    ap.add_argument("--loso-arms", default="p0", choices=("p0", "all"),
                    help="'all' scores the MATCHED comparators under LOSO — "
                         "which is where W-P2's question actually lives")
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()
    out_path = Path(args.out)
    modes = tuple(m.strip() for m in args.modes.split(",") if m.strip())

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
    bands = json.load(open("notes/d3/accept_band.json"))["bands"]
    r_bar = np.mean([r_bars[s] for s in subs], axis=0)
    S = sets(meta)
    TR = set(S["train"])
    SC = {i for i in S["score"] if meta[i]["cell"] != "A"}
    KMP_KW.update({"ref_builder": input_sorted_gmr_reference})

    out = dict(
        test="D3 W-P1/W-P2 — within-subject evaluation of the phase-input "
             "frontier, with MATCHED comparators",
        status="EXPLORATORY. Nothing adopted. The reading is pre-registered in "
               "notes/d3/phase_decision_rule.json (W-P0).",
        frozen=dict(
            decision_rule="notes/d3/phase_decision_rule.json — written BEFORE "
                          "this run; do not re-derive the reading here",
            folds=f"K={K_FOLDS} within subject, cell-stratified, deterministic "
                  f"round-robin — NO RNG (§77 instance 23)",
            train_takes_per_subject="29–42 admitted, so each within fit sees "
                                    "~23–34 takes. THIS THINNESS IS A SCOPE "
                                    "CONDITION and travels with every number.",
            builder="input_sorted_gmr_reference only (order floor 0.000, §104) "
                    "— D3-internal read",
            matched_comparators="§91 — the shipped knn read in_p0 only. All four "
                                "knn arms here go through the SAME rollout so "
                                "the gate and open/closed loop are not confounds",
            gate="§57 closing-speed gate at 0.10, applied INSIDE the rollout",
            score_population="BUMP takes only (cell A never reaches the prop)",
            accept_band="4 of 8 subjects have a complete band (P1/P2/P3/P7); "
                        "accept % is over THAT SUBSET, never in place of on-face",
            measurement_floor="training-order permutation alone moves results "
                              "4.67 mm / 6.8 pts on a corpus this size "
                              "(d3-measurement-floors) — differences below that "
                              "floor are not readable",
            not_comparable_across_arms="cov_median / support_dist are functions "
                                       "of the input space (§90.3)"),
        modes={}, gates={})

    gate_rows, roll_gate = [], []

    for mode in modes:
        if mode == "within" or args.loso_arms == "all":
            arms_needed = ALL_ARMS
        else:
            arms_needed = ["P0 [sep,closing]"]
        if mode == "loso" and args.loso_arms == "all":
            # KMP LOSO arms already exist in phase_eval.json and are gated
            # there; refitting them would spend the corpus twice for nothing.
            arms_needed = [a for a in ALL_ARMS
                           if a == "P0 [sep,closing]" or not a.startswith("gap")]
        rows = {a: [] for a in arms_needed}
        print(f"\n=== mode: {mode} ===", flush=True)

        # -- build the (train_idx, test_idx) task list for this mode --
        tasks = []
        if mode == "within":
            for s in subs:
                mine = list(np.where(subj == s)[0])
                cells = [meta[i]["cell"] for i in mine]
                fold = cell_folds(mine, cells)
                for kf in range(K_FOLDS):
                    te = [i for j, i in enumerate(mine)
                          if fold[j] == kf and i in SC]
                    tr = [i for j, i in enumerate(mine)
                          if fold[j] != kf and i in TR]
                    if te and len(tr) >= 8:
                        tasks.append((f"{s}/f{kf}", s, tr, te))
        else:
            for s in subs:
                te = [i for i in np.where(subj == s)[0] if i in SC]
                tr = [i for i in np.where(subj != s)[0] if i in TR]
                tasks.append((s, s, tr, te))

        for tag, s, tr, te in tasks:
            tr_demos = [demos_tr[i] for i in tr]
            models, knn = {}, {}
            for a, fn, _g in KMP_ARMS:
                if a in arms_needed:
                    models[a], _ = fit_reactive_kmp(tr_demos, fn, _tgt,
                                                    with_var=True, **KMP_KW)
            Y = np.hstack([_tgt(d) for d in tr_demos]).T
            tree0 = cKDTree(np.hstack([in_p0(d) for d in tr_demos]).T)
            if any(a in arms_needed for a, _, _, _ in KNN_ARMS):
                for a, fn, _g, _ in KNN_ARMS:
                    knn[a] = (cKDTree(np.hstack([fn(d) for d in tr_demos]).T),
                              _g)
                # degenerate cell: gap x0 must equal [p0,gated] exactly
                knn["_deg gap x0"] = (
                    cKDTree(np.hstack([_in_gap(0.0)(d) for d in tr_demos]).T),
                    0.0)
            bnd = band_of(bands, s)
            print(f"  {tag}: {len(tr)} train -> {len(te)} score", flush=True)

            for i in te:
                f, m, sc = feats[i], meta[i], segs_sc[i]
                p0, R_base = f["p0"], f["R_base"]
                t_w = f["t_rel"][::SUB]
                true_w = demos_ex[i][0:3, ::SUB]
                close_w = f["closing_mps"][::SUB][:true_w.shape[1]]
                j0 = onsets(f)["ca_launch_idx"] // SUB
                sl = slice(j0, None)
                ok_j = (len(t_w) - j0) >= 8

                idx = sc_index(len(sc["t"]))
                t_a = np.asarray(sc["t"], float)[idx]
                p_fist = np.asarray(sc["p_obs"], float)[idx]
                p_demo = np.asarray(sc["p_ctrl"], float)[idx]
                q_demo = np.asarray(sc["q_ctrl"], float)[idx]
                close_a = np.append(f["closing_mps"],
                                    f["closing_mps"][-1])[idx]
                Rc = R.from_quat(q_demo[-1])
                nrm = Rc.as_matrix()[:, 2]
                t_star = float(t_a[-1])

                cmp_w = comparators(tr_demos, demos_ex[i], true_w.shape[1])
                cmp_w["hold"] = np.zeros_like(true_w)
                cmp_a = comparators(tr_demos, demos_sc[i], len(idx), idx=idx)
                cmp_a["hold"] = np.zeros((3, len(idx)))
                s0w = in_p0(demos_ex[i])[:, ::SUB]
                s0a = in_p0(demos_sc[i])[:, idx]
                cmp_w[f"knn k={KNN_K}"] = \
                    Y[tree0.query(s0w.T, k=KNN_K)[1]].mean(axis=1).T
                cmp_a[f"knn k={KNN_K}"] = \
                    Y[tree0.query(s0a.T, k=KNN_K)[1]].mean(axis=1).T

                deg = {}
                want_deg = ("_deg gap x0" in knn and len(gate_rows) < GATE_CAP)
                for a in arms_needed + (["_deg gap x0"] if want_deg else []):
                    gk = dict((n, g) for n, _, g in KMP_ARMS)
                    if a in gk:
                        fn = dict((n, fx) for n, fx, _ in KMP_ARMS)[a]
                        S_w = fn(demos_ex[i])[:, ::SUB]
                        S_a = fn(demos_sc[i])[:, idx]
                        pr = _kmp_predict(models[a])
                        g = gk[a]
                        if g is not None:
                            d_w, var_w = _rollout(pr, S_w, close_w, g)
                            d_a, _ = _rollout(pr, S_a, close_a, g)
                            # GATE 2: generic rollout == shipped rollout
                            if len(roll_gate) < GATE_CAP:
                                r_w, _ = rollout(models[a], S_w, close_w,
                                                 gap_scale=g)
                                roll_gate.append(
                                    float(np.max(np.abs(d_w - r_w))))
                        else:
                            d_w, var_w = _rollout(pr, S_w, close_w, None)
                            d_a, _ = _rollout(pr, S_a, close_a, None)
                            if len(roll_gate) < GATE_CAP:
                                pv = [models[a].predict_mean_var(S_w[:, j])
                                      for j in range(S_w.shape[1])]
                                r_w = apply_variant(
                                    np.array([p[0] for p in pv]).T, close_w,
                                    "gate", GATE_C)
                                roll_gate.append(
                                    float(np.max(np.abs(d_w - r_w))))
                        cov = float(np.median(var_w))
                    elif a in knn:
                        tk, g = knn[a]
                        fn = (_in_gap(g) if g is not None else in_p0)
                        S_w = fn(demos_ex[i])[:, ::SUB]
                        S_a = fn(demos_sc[i])[:, idx]
                        pr = _knn_predict(tk, Y, KNN_K)
                        d_w, _ = _rollout(pr, S_w, close_w, g)
                        d_a, _ = _rollout(pr, S_a, close_a, g)
                        cov = float("nan")
                        if a == "_deg gap x0":
                            deg["x0"] = d_w
                            continue
                        if a == f"knn k={KNN_K} [p0,gated]":
                            deg["p0"] = d_w
                    else:
                        d_w, d_a, cov = cmp_w[a], cmp_a[a], float("nan")

                    sw = M.score(d_w, true_w, t_w)
                    P = to_base(d_a, p0, R_base)
                    Pn = np.asarray(P, float)
                    if Pn.shape[0] == 3 and Pn.shape[1] != 3:
                        Pn = Pn.T
                    dd = Rc.inv().apply(Pn[-1] - p_demo[-1]) * 1e3
                    xy, gp = landing(marker_in_prop(p_fist, P, q_demo), refs[s])
                    ke, _ = eval_instant(gp)
                    arr = A.score_arrival(P, t_a, sc, m, r_bar)
                    rec = dict(
                        subject=s, fold=tag, segment_idx=int(m["segment_idx"]),
                        cell=m["cell"],
                        rmse_approach_mm=sw["rmse_approach_mm"],
                        frac_err=sw["frac_err_approach"],
                        endpoint_mm=float(np.linalg.norm(dd)),
                        place_mm=float(np.hypot(dd[0], dd[1])),
                        along_mm=float(dd[2]),
                        on_face=bool(face_margin(xy[ke][None])[0] >= 0),
                        accept=in_band(xy[ke], bnd),
                        never_arrives=bool(arr["never_arrives"]),
                        jerk=jerk_rms(d_w[:, sl], t_w[sl]) if ok_j else np.nan,
                        cov_median=cov)
                    rec.update(terminal(P, t_a, nrm, t_star))
                    rows[a].append(rec)

                if "x0" in deg and "p0" in deg:
                    gate_rows.append(float(np.max(np.abs(deg["x0"]
                                                         - deg["p0"]))))

        out["modes"][mode] = {a: rows[a] for a in arms_needed}
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(out, indent=1, default=float))

    # ---------------- summaries ----------------
    out["summary"] = {mo: {a: agg(r) for a, r in out["modes"][mo].items()}
                      for mo in out["modes"]}

    # ---------------- gates ----------------
    ref = json.load(open("notes/d3/loso_n8.json"))["arms"]
    folds = ref.get("invariant", {}).get("folds", {})
    g1 = []
    for s in subs:
        want = (folds.get(s, {}).get("windowed", {}).get("kmp_gated", {})
                .get("rmse_approach_mm"))
        if want is None:
            continue
        got = float(np.median([x["rmse_approach_mm"]
                               for x in out["modes"].get("loso", {}).get("P0 [sep,closing]", [])
                               if x["subject"] == s]))
        g1.append(dict(subject=s, got=round(got, 6), want=round(float(want), 6)))
    w1 = max((abs(g["got"] - g["want"]) for g in g1), default=float("nan"))
    w2 = max(roll_gate) if roll_gate else float("nan")
    w3 = max(gate_rows) if gate_rows else float("nan")
    out["gates"] = dict(
        G1_loso_reproduction=dict(
            what="P0 approach RMSE per fold vs loso_n8 kmp_gated (invariant)",
            worst_abs_delta_mm=w1, passes=bool(w1 < 1e-6), per_fold=g1),
        G2_rollout_equivalence=dict(
            what="generic _rollout vs d3_phase_input.rollout / apply_variant",
            n_checked=len(roll_gate), worst_abs_delta_m=w2,
            passes=bool(w2 < 1e-12)),
        G3_degenerate_comparator=dict(
            what="knn [gap x0] == knn [p0,gated] exactly (constant-zero dim "
                 "cannot change a Euclidean KD-tree query)",
            n_checked=len(gate_rows), worst_abs_delta_m=w3,
            passes=bool(w3 == 0.0)))

    out_path.write_text(json.dumps(out, indent=1, default=float))

    print("\n================ GATES ================")
    for k, g in out["gates"].items():
        d = g.get("worst_abs_delta_mm", g.get("worst_abs_delta_m"))
        print(f"{k:26} worst |Δ| = {d:.3e}  "
              f"{'PASS' if g['passes'] else 'FAIL'}")

    for mo in out["summary"]:
        print(f"\n--- {mo.upper()} ---")
        print(f"{'arm':26} {'n':>5} {'RMSE':>7} {'onface':>7} {'accept':>7} "
              f"{'arr+f':>7} {'never':>6} {'place':>6} {'along':>7} "
              f"{'over10':>7} {'v*':>8} {'jerk':>7}")
        for a, r in out["summary"][mo].items():
            if r is None:
                continue
            ap = (f"{r['accept_pct']:6.1f}%" if r["accept_pct"] is not None
                  else f"{'—':>7}")
            print(f"{a:26} {r['n']:5d} {r['rmse_approach_mm']:7.2f} "
                  f"{r['on_face_pct']:6.1f}% {ap} "
                  f"{r['arrives_and_on_face_pct']:6.1f}% "
                  f"{r['never_arrives_rate']:6.3f} {r['place_mm']:6.2f} "
                  f"{r['along_mm']:7.2f} "
                  f"{r['overshoot_over_10mm_pct']:6.1f}% "
                  f"{r['v_star_mps']:8.4f} {r['jerk_rms']:7.1f}")
    print(f"\nwrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
