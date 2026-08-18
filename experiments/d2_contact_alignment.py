"""`pos@contact` decomposed — alignment vs. shortfall at the contact plane.

**The problem with `pos@contact` (`endpoint_mm`).** It is
``‖pred[:, -1] − true[:, -1]‖`` — the full 3-D Euclidean error at the **last
frame of the segment**, i.e. at the *demonstration's* contact instant.  That
**conflates two errors that mean opposite things**:

* a model that lags is charged its **along-axis shortfall as if it were spatial
  misalignment** — when in reality the human is still closing and would absorb
  it;
* a model that is laterally off gets the same number as one that is merely early
  or late.

So the headline 25.6 mm has timing error baked into it, and cannot distinguish
*"the robot is in the right place, slightly behind"* from *"the robot is going to
miss the fist."*  Those are different failures: the first the human closes, the
second they cannot.

**The decomposition, per Eric's specification (2026-08-14).**

* **Axis** — the robot base **+Y**, which is the direction the arm faces the user
  and stands for the interpersonal axis.  The per-take horizontal robot→fist
  bearing is carried as a **declared sensitivity arm**, because D2-4 records the
  two differing by **+9.2° to +10.1°** and at that angle a 30 mm along-axis error
  leaks ~5 mm into the perpendicular component.
* **Referent** — the **observed fist**.  The robot is meeting the person, not
  reproducing the operator, so the demonstrated EE is the wrong thing to be
  perpendicular to.
* **Both cases scored** — reaching the plane and failing to reach it.  Failing to
  reach is itself information and is reported, but **the alignment error is
  reported in both cases**, because that is what separates a temporal miss from a
  spatial one.

**The fixture correction, without which this metric measures the prop.** At a
true bump the fist does **not** sit at zero offset from the EE: the prop's tool
point is ~47–54 mm from the hand marker, and ``standoff``'s docstring records
that this offset is **mostly perpendicular** to the closing direction.  The
expected relationship at contact is therefore ``p_fist − p_EE = R_ee · r_bar``,
and the error is the deviation from *that*, not from zero:

    e(t)      = (p_fist − p_EE) − R_ee · r_bar
    along(t)  = e · u          ← this is exactly the existing gap g(t)
    perp(t)   = ‖e − (e·u) u‖  ← the lateral/vertical miss

The two components are orthogonal by construction and the along component
reproduces the existing ``gap()``, so this is a decomposition of the metric
already in use, not a new one.

**EE orientation for the predicted arm** is taken from the demonstration.  The
prop is bolted and its attitude barely moves (1.51° at contact on D1, 2.7–4.2° on
D2, §61), so ``R_ee · r_bar`` is near-constant; using the demonstrated attitude
avoids making this metric depend on the orientation channel that §61 showed
carries almost no learned content.

**The alignment bar is data-derived, not chosen.** A take counts as *aligned* if
its perpendicular error is within the **demonstration's own** perpendicular error
distribution (p90).  The demonstrations are by definition successful bumps, so
their own alignment spread is the only non-arbitrary bar available — and it is
the §77 rule that a null must come from the right place.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R

from eval import d1_arrival as A
from eval import d1_metrics as M
from experiments.d1_arrival import to_base
from experiments.d1_kmp import SUB, _tgt, comparators
from experiments.d2_arrival import sc_index
from experiments.d2_deadband import apply_variant
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close
from experiments.dataset_d2 import load_d2
from experiments.features_d2 import featurize_take, subsample_hold
from kmp_core.reactive import fit_reactive_kmp

OUT = "notes/d2/contact_alignment.json"
SUBJECTS = ("D2_01", "D2_02", "D2_03", "D2_04", "D2_05")
KNN_K = 100
GATE_C = 0.10

FROZEN = dict(
    problem=("pos@contact = ||pred[:,-1] - true[:,-1]|| at the DEMO's contact "
             "frame — conflates along-axis shortfall (temporal) with "
             "perpendicular miss (spatial)"),
    axis_primary="robot base +Y — the interpersonal axis (Eric, 2026-08-14)",
    axis_sensitivity=("per-take horizontal robot->fist bearing; D2-4 records the "
                      "two differing by +9.2 to +10.1 deg"),
    referent="the OBSERVED FIST — the robot is meeting the person",
    fixture=("expected offset at contact is R_ee . r_bar, NOT zero: the prop tool "
             "point sits ~47-54 mm from the hand marker and that offset is mostly "
             "PERPENDICULAR to the closing direction. Error is deviation from the "
             "expected geometry"),
    eval_instant=("plane-crossing time if the plane is reached; otherwise the "
                  "MINIMUM-GAP instant. Both cases scored, reach flagged"),
    alignment_bar=("p90 of the DEMONSTRATION's own perpendicular error — the "
                   "demos are successful bumps by definition, so their spread is "
                   "the only non-arbitrary bar"),
    classification=dict(
        contact="plane reached AND aligned",
        temporal="aligned but short — the human is still closing; recoverable",
        spatial="misaligned — contact is not imminent regardless of timing"),
    ee_orientation=("demonstrated attitude used for R_ee; the prop is bolted and "
                    "moves 2.7-4.2 deg (section 61), so this avoids making the "
                    "metric depend on a channel with no learned content"),
)


def decompose(p_fist, p_ee, q_ee, u, r_bar):
    """(along, perp) error streams against the expected fixture geometry.

    Accepts (N,3) or (3,N) for the EE stream — `to_base` returns (3,N) while the
    scoring segment stores (N,3), and silently transposing one of them would put
    the whole decomposition on the wrong axis.
    """
    p_ee = np.asarray(p_ee, float)
    if p_ee.shape[0] == 3 and p_ee.shape[1] != 3:
        p_ee = p_ee.T
    exp = R.from_quat(q_ee).apply(r_bar)             # (N,3) expected fist-minus-EE
    e = (np.asarray(p_fist) - p_ee) - exp
    along = e @ u
    perp = np.linalg.norm(e - np.outer(along, u), axis=1)
    return along, perp


def eval_instant(along):
    """Index of the plane crossing, else of the minimum gap. (idx, reached)."""
    i = np.where(along <= 0)[0]
    if i.size:
        return int(i[0]), True
    return int(np.argmin(along)), False


def main() -> int:
    demos_tr, demos_ex, demos_sc, feats, meta_all, segs_sc, subj = \
        [], [], [], [], [], [], []
    r_bars = {}
    for s in SUBJECTS:
        segs, meta = load_d2(s)
        f = [featurize_take(sg, m) for sg, m in zip(segs, meta)]
        r_bars[s] = A.calibrate_contact_surface(meta)["_r_bar"]
        for k, (sg, m) in enumerate(zip(segs, meta)):
            demos_ex.append(demo16(f[k]))
            demos_tr.append(demo16(f[k])[:, subsample_hold(f[k])[0]])
            demos_sc.append(demo16(f[k], m, contact_inclusive=True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k])
            meta_all.append(m)
            subj.append(s)
    subj = np.array(subj)
    r_bar = np.mean([r_bars[s] for s in SUBJECTS], axis=0)

    arms = ["demo", "kmp gated", "kmp ungated", f"knn k={KNN_K}", "dist", "hold"]
    rows = {a: {"Y": [], "horiz": []} for a in arms}
    axis_angle = []

    for s in SUBJECTS:
        te = np.where(subj == s)[0]
        tr = np.where(subj != s)[0]
        tr_demos = [demos_tr[i] for i in tr]
        kmp, _ = fit_reactive_kmp(tr_demos, in_sep_close, _tgt, **KMP_KW)
        X = np.hstack([in_sep_close(d) for d in tr_demos]).T
        Y = np.hstack([_tgt(d) for d in tr_demos]).T
        tree = cKDTree(X)

        for i in te:
            f, m, sc = feats[i], meta_all[i], segs_sc[i]
            idx = sc_index(len(sc["t"]))
            t_g = np.asarray(sc["t"], float)[idx]
            p_fist = np.asarray(sc["p_obs"], float)[idx]
            p_demo = np.asarray(sc["p_ctrl"], float)[idx]
            q_demo = np.asarray(sc["q_ctrl"], float)[idx]
            p0, R_base = f["p0"], f["R_base"]

            j = M.approach_onset((np.asarray(sc["p_ctrl"], float)
                                  - m["commit_pos"]).T)
            u_h = A.closing_axis(sc, m, j)
            u_y = np.array([0.0, 1.0, 0.0])
            axis_angle.append(float(np.degrees(np.arccos(
                np.clip(abs(np.dot(u_h, u_y)), -1, 1)))))

            s_a = in_sep_close(demos_sc[i])[:, idx]
            pred = np.array([kmp.predict_mean(s_a[:, k])
                             for k in range(s_a.shape[1])]).T
            close_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
            gated = apply_variant(pred, close_a, "gate", GATE_C)
            nb = tree.query(s_a.T, k=KNN_K)[1]
            knn = Y[nb].mean(axis=1).T
            cmp_a = comparators(tr_demos, demos_sc[i], len(idx), idx=idx)

            ee = {
                "demo": p_demo,
                "kmp gated": to_base(gated, p0, R_base),
                "kmp ungated": to_base(pred, p0, R_base),
                f"knn k={KNN_K}": to_base(knn, p0, R_base),
                "dist": to_base(cmp_a["dist"], p0, R_base),
                "hold": to_base(np.zeros((3, len(idx))), p0, R_base),
            }
            for a in arms:
                for tag, u in (("Y", u_y), ("horiz", u_h)):
                    al, pp = decompose(p_fist, ee[a], q_demo, u, r_bar)
                    k_ev, reached = eval_instant(al)
                    rows[a][tag].append(dict(
                        subject=s, segment_idx=int(m["segment_idx"]),
                        reached=bool(reached),
                        shortfall_mm=float(max(al[k_ev], 0.0) * 1e3),
                        perp_mm=float(pp[k_ev] * 1e3),
                        t_eval_s=float(t_g[k_ev] - t_g[0])))

    out = dict(
        test="pos@contact decomposed — alignment vs shortfall at the contact plane",
        frozen_before_running=FROZEN,
        axis_disagreement_deg=dict(
            median=float(np.median(axis_angle)),
            p90=float(np.percentile(axis_angle, 90)),
            note="angle between base +Y and the per-take robot->fist bearing"),
        results={})

    for tag in ("Y", "horiz"):
        demo_perp = np.array([r["perp_mm"] for r in rows["demo"][tag]])
        bar = float(np.percentile(demo_perp, 90))
        res = {}
        for a in arms:
            rr = rows[a][tag]
            perp = np.array([r["perp_mm"] for r in rr])
            short = np.array([r["shortfall_mm"] for r in rr])
            reach = np.array([r["reached"] for r in rr])
            aligned = perp <= bar
            res[a] = dict(
                perp_median_mm=float(np.median(perp)),
                perp_p90_mm=float(np.percentile(perp, 90)),
                shortfall_median_mm=float(np.median(short)),
                reached_pct=float(reach.mean() * 100),
                aligned_pct=float(aligned.mean() * 100),
                contact_pct=float((reach & aligned).mean() * 100),
                temporal_pct=float((~reach & aligned).mean() * 100),
                spatial_pct=float((~aligned).mean() * 100),
                n=len(rr))
        # ---- per-fold, and the PAIRED per-take comparison ----
        # All arms are scored on the SAME takes, which is the valid use of a
        # paired reading (section 51). A pooled 3-point difference on 290
        # correlated takes is not readable on its own.
        subs = np.array([r["subject"] for r in rows["demo"][tag]])
        per_fold = {}
        for sj in SUBJECTS:
            msk = subs == sj
            per_fold[sj] = {a: dict(
                spatial_pct=float(np.mean(
                    np.array([r["perp_mm"] for r in rows[a][tag]])[msk] > bar) * 100),
                aligned_pct=float(np.mean(
                    np.array([r["perp_mm"] for r in rows[a][tag]])[msk] <= bar) * 100))
                for a in arms}
        km = np.array([r["perp_mm"] for r in rows["kmp gated"][tag]]) <= bar
        kn = np.array([r["perp_mm"] for r in rows[f"knn k={KNN_K}"][tag]]) <= bar
        paired = dict(
            kmp_aligned_knn_not=int(np.sum(km & ~kn)),
            knn_aligned_kmp_not=int(np.sum(kn & ~km)),
            both_aligned=int(np.sum(km & kn)),
            neither=int(np.sum(~km & ~kn)),
            folds_kmp_better=int(sum(
                per_fold[sj]["kmp gated"]["spatial_pct"]
                < per_fold[sj][f"knn k={KNN_K}"]["spatial_pct"]
                for sj in SUBJECTS)),
            note=("discordant pairs are what carry a paired comparison; if they "
                  "are balanced the pooled difference is noise"))
        out["results"][tag] = dict(alignment_bar_mm=bar, arms=res,
                                   per_fold=per_fold, paired_kmp_vs_knn=paired)

    Path(OUT).write_text(json.dumps(out, indent=1, default=float))
    print(f"wrote {OUT}\n")
    aa = out["axis_disagreement_deg"]
    print(f"base +Y vs robot->fist bearing: median {aa['median']:.1f} deg, "
          f"p90 {aa['p90']:.1f} deg\n")
    for tag in ("Y", "horiz"):
        r = out["results"][tag]
        lbl = "base +Y (PRIMARY)" if tag == "Y" else "robot->fist (sensitivity)"
        print(f"--- axis: {lbl} --- aligned-bar = "
              f"{r['alignment_bar_mm']:.1f} mm (demo p90)")
        print(f"{'arm':14s} {'perp_med':>9} {'perp_p90':>9} {'short':>8} "
              f"{'reach%':>7} {'CONTACT%':>9} {'temporal%':>10} {'spatial%':>9}")
        for a, v in r["arms"].items():
            print(f"{a:14s} {v['perp_median_mm']:9.1f} {v['perp_p90_mm']:9.1f} "
                  f"{v['shortfall_median_mm']:8.1f} {v['reached_pct']:7.1f} "
                  f"{v['contact_pct']:9.1f} {v['temporal_pct']:10.1f} "
                  f"{v['spatial_pct']:9.1f}")
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
