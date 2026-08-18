"""Stage 0 of the visualization plan — the per-take PREDICTION ARTIFACT.

Plan: ``notes/VISUALIZATION_PLAN.md`` §3.  Sibling of :mod:`experiments.d2_loso`
and :mod:`experiments.d2_contact_alignment`; **neither is modified**, so every
frozen number stays reproducible.

Why this exists as its own stage
---------------------------------
Every scored script in this workspace fits a model, computes an aggregate, and
**throws the trajectories away**.  That is correct for scoring and useless for
looking: there is currently no way to see what the model did on a single take
without re-running a fit.  A plotting layer that refits per figure is both slow
and dangerous — its numbers can silently drift from the frozen tables.

So the fit happens **once, here**, and the rendering layer (``viz/``) reads this
artifact and fits nothing.

What is stored
--------------
One LOSO pass (the W6 fold structure, unchanged), every arm, on **both** grids
already in use — no third grid is invented:

* **``w``** — the contact-EXCLUSIVE ``::SUB`` grid that ``eval.d1_metrics`` scores.
* **``a``** — the contact-INCLUSIVE ``sc_index`` grid that ``eval.d1_arrival``
  scores, with the contact frame forced in as the last sample.

Streams are written **long-format** (concatenated frames + a ``segment_idx``
column), which is the same shape the export itself uses and avoids ragged object
arrays.  Per-take scalars, the commit frame, the design-matrix row and the
per-take scored rows go to a companion JSON.

The arms are frozen from §75 — draw the configuration you intend to deploy
--------------------------------------------------------------------------
``demo`` (the target and the null for §79's alignment bar and §74's profile bar),
``kmp_gated`` (**the deployment configuration**: creep 0.00 mm, launch −33 ms),
``kmp_ungated`` (declared, because §69's withdrawn headline scored this one),
``knn`` (k=100 — matches the KMP on accuracy, which is what makes the smoothness
panel worth drawing), ``dist`` (misaligned on 52.4 % of takes) and ``hold`` (the
floor: never arrives on 99.6 % of takes).

THE ACCEPTANCE GATE
--------------------
``--gate`` re-aggregates the per-take rows written here and compares them against
``notes/d2/loso.json`` and ``notes/d2/contact_alignment.json``.  **Nothing may be
drawn from an artifact that has not passed it.**

This is the D2-3 registration lesson in its general form: *a loader gate needs
one check that exercises the transform end to end against an independently
computed quantity.*  Applied inverted, the registration left the fist and EE
**1.47 m** apart at contact and every other check still passed — counts, labels,
cell composition, travel distances.  Plausible-looking curves are no better: a
wrong frame produces a figure that reads perfectly and means nothing.

Run::

    python3 -m experiments.d2_predictions          # export + gate
    python3 -m experiments.d2_predictions --gate   # gate only, no refit
"""

from __future__ import annotations

import argparse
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
from experiments.d2_contact_alignment import decompose, eval_instant
from experiments.d2_deadband import apply_variant
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close
from experiments.dataset_d2 import SUBJECTS, load_d2
from experiments.features_d2 import featurize_take, onsets, subsample_hold
from kmp_core.reactive import fit_reactive_kmp

OUTDIR = Path("notes/d2/predictions")

# Frozen from §75 / §69 / §57 — the same constants the scored scripts use.
KNN_K = 100
GATE_C = 0.10                 # closing-speed gate, the deployment configuration
ARMS = ("demo", "kmp_gated", "kmp_ungated", "knn", "dist", "hold")

# Tolerances for the acceptance gate.  Not "close enough" — these are the
# floating-point reassociation floor for the same arithmetic in a different
# order.  A real disagreement is orders of magnitude larger than this.
TOL_MM = 1e-6
TOL_PCT = 1e-6


def _u_axes(sc: dict, m: dict) -> tuple:
    """``(u_horiz, u_y, j)`` — the two decomposition axes and the onset index.

    ``u_horiz`` is the closing axis frozen at the approach-onset frame; ``u_y`` is
    base **+Y**, §79's primary axis.  D2-4 records the two differing by
    +9.2° to +10.1°, so which one a figure uses is a labelled choice, never an
    assumption.
    """
    j = M.approach_onset((np.asarray(sc["p_ctrl"], float) - m["commit_pos"]).T)
    return A.closing_axis(sc, m, j), np.array([0.0, 1.0, 0.0]), j


def run_subject_fold(subject, demos_tr, demos_ex, demos_sc, feats, meta_all,
                     segs_sc, subj, r_bar):
    """Fit on the other four bodies, predict + score every take of ``subject``."""
    te = np.where(subj == subject)[0]
    tr = np.where(subj != subject)[0]
    tr_demos = [demos_tr[i] for i in tr]

    # with_var=True so the eq.26 covariance is available; the MEAN is unchanged
    # by it (`KMP.predict_mean_var` shares `_Kinv`/`_Y` with `predict_mean`), so
    # this artifact reproduces both the loso.json and contact_alignment.json
    # arms from one fit rather than two that could drift.
    kmp, _ = fit_reactive_kmp(tr_demos, in_sep_close, _tgt, with_var=True,
                              **KMP_KW)
    Xtr = np.hstack([in_sep_close(d) for d in tr_demos]).T
    Ytr = np.hstack([_tgt(d) for d in tr_demos]).T
    tree = cKDTree(Xtr)

    takes = []
    frames_w, frames_a = [], []

    for i in te:
        f, m, sc = feats[i], meta_all[i], segs_sc[i]
        p0, R_base = f["p0"], f["R_base"]
        seg = int(m["segment_idx"])

        # ---------------- windowed grid (contact-EXCLUSIVE ::SUB) -------------
        s_w = in_sep_close(demos_ex[i])[:, ::SUB]
        mu, var = [], []
        for k in range(s_w.shape[1]):
            u, S = kmp.predict_mean_var(s_w[:, k])
            mu.append(u)
            var.append(float(np.trace(S)))
        pred_w = np.array(mu).T                                   # (3,Nw)
        var_w = np.array(var)
        dsup_w = tree.query(s_w.T, k=1)[0]

        true_w = demos_ex[i][0:3, ::SUB]
        t_w = f["t_rel"][::SUB]
        close_w = f["closing_mps"][::SUB]
        gated_w = apply_variant(pred_w, close_w, "gate", GATE_C)
        knn_w = Ytr[tree.query(s_w.T, k=KNN_K)[1]].mean(axis=1).T
        cmp_w = comparators(tr_demos, demos_ex[i], true_w.shape[1])
        cmp_w["hold"] = np.zeros_like(true_w)

        disp_w = {"demo": true_w, "kmp_gated": gated_w, "kmp_ungated": pred_w,
                  "knn": knn_w, "dist": cmp_w["dist"], "hold": cmp_w["hold"]}

        # ---------------- arrival grid (contact-INCLUSIVE) --------------------
        idx = sc_index(len(sc["t"]))
        t_a = np.asarray(sc["t"], float)[idx]
        s_a = in_sep_close(demos_sc[i])[:, idx]
        pred_a = np.array([kmp.predict_mean(s_a[:, k])
                           for k in range(s_a.shape[1])]).T
        close_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
        gated_a = apply_variant(pred_a, close_a, "gate", GATE_C)
        knn_a = Ytr[tree.query(s_a.T, k=KNN_K)[1]].mean(axis=1).T
        cmp_a = comparators(tr_demos, demos_sc[i], len(idx), idx=idx)
        cmp_a["hold"] = np.zeros((3, len(idx)))
        demo_a = demos_sc[i][0:3, idx]

        disp_a = {"demo": demo_a, "kmp_gated": gated_a, "kmp_ungated": pred_a,
                  "knn": knn_a, "dist": cmp_a["dist"], "hold": cmp_a["hold"]}

        p_fist_a = np.asarray(sc["p_obs"], float)[idx]
        q_demo_a = np.asarray(sc["q_ctrl"], float)[idx]
        u_h, u_y, j_onset = _u_axes(sc, m)

        # ---------------- score, with the unmodified eval modules -------------
        rows_w, rows_a, align = {}, {}, {}
        for a in ARMS:
            rows_w[a] = M.score(disp_w[a], true_w, t_w)
            rows_a[a] = A.score_arrival(to_base(disp_a[a], p0, R_base), t_a, sc,
                                        m, r_bar)
            align[a] = {}
            for tag, u in (("Y", u_y), ("horiz", u_h)):
                al, pp = decompose(p_fist_a, to_base(disp_a[a], p0, R_base),
                                   q_demo_a, u, r_bar)
                k_ev, reached = eval_instant(al)
                align[a][tag] = dict(
                    reached=bool(reached),
                    shortfall_mm=float(max(al[k_ev], 0.0) * 1e3),
                    perp_mm=float(pp[k_ev] * 1e3),
                    t_eval_s=float(t_a[k_ev] - t_a[0]),
                    idx_eval=int(k_ev))

        # ---------------- long-format frames ---------------------------------
        base_w = dict(segment_idx=np.full(len(t_w), seg),
                      t=t_w, closing=close_w, var=var_w, dsup=dsup_w,
                      sep=f["X"][:3, ::SUB].T,
                      fist=np.asarray(sc["p_obs"], float)[:len(f["t_rel"])][::SUB])
        for a in ARMS:
            base_w[f"ee_{a}"] = to_base(disp_w[a], p0, R_base)
            base_w[f"corr_{a}"] = disp_w[a].T
        frames_w.append(base_w)

        base_a = dict(segment_idx=np.full(len(t_a), seg),
                      t=t_a - t_a[0], closing=close_a,
                      sep=(demos_sc[i][6:9, idx]).T, fist=p_fist_a,
                      q_demo=q_demo_a)
        for a in ARMS:
            base_a[f"ee_{a}"] = to_base(disp_a[a], p0, R_base)
            base_a[f"corr_{a}"] = disp_a[a].T
        frames_a.append(base_a)

        # ---------------- per-take record ------------------------------------
        on = onsets(f)
        takes.append(dict(
            subject=subject, segment_idx=seg, take_idx=int(m["take_idx"]),
            realized_order_idx=int(m["realized_order_idx"]),
            cell=m["cell"], d_realized_mm=float(m["d_realized_mm"]),
            delta_vec_mm=list(map(float, m["delta_vec_mm"])),
            delta_dir=m["delta_dir"], speed_cue=m["speed_cue"],
            start_elevation=m["start_elevation"],
            start_radius=m["start_radius"],
            hesitation=bool(m["hesitation"]),
            hesitation_cue=m["hesitation_cue"],
            standoff_level=m["standoff_level"],
            standoff_m=float(m["standoff_m"]),
            head_height=float(m["head_height"]),
            # frame — everything drawn commit-relative needs these
            p0=list(map(float, p0)), R_base=[list(map(float, r))
                                             for r in R_base],
            up_base=list(map(float, m["up_base"])),
            u_horiz=list(map(float, u_h)),
            bearing_delta_deg=float(f["frame"]["bearing_delta_deg"]),
            approach_onset_idx_full=int(j_onset),
            # Where `score_arrival` starts looking for the gap crossing, as an
            # index into the ARRIVAL grid.  Stored rather than reconstructed:
            # `never_arrives` is "g never reaches zero AT OR AFTER this index",
            # and a figure that starts the search one sample earlier draws a
            # crossing the metric did not count.
            arrival_search_idx_a=int(np.searchsorted(
                t_a, np.asarray(sc["t"], float)[j_onset])),
            oa_onset_s=float(on["oa_onset_s"]),
            ca_launch_s=float(on["ca_launch_s"]),
            ca_wait_ms=float(on["ca_wait_ms"]),
            frac_hold_ca=float(on["frac_hold_ca"]),
            sep_at_ca_launch_mm=float(on["sep_at_ca_launch_mm"]),
            n_w=int(len(t_w)), n_a=int(len(t_a)),
            fist_travel_mm=float(m["fist_travel_mm"]),
            ee_travel_mm=float(m["ee_travel_mm"]),
            contact_sep_mm=float(m["contact"]["sep_mm"]),
            windowed=rows_w, arrival=rows_a, alignment=align))

    return takes, frames_w, frames_a


def _stack(frames: list[dict]) -> dict:
    """Long-format concatenation; every key must be present on every take.

    The row-count assertion is not defensive padding: ``np.concatenate`` happily
    joins streams of *different* lengths, so a stream that is one sample short
    would silently shift every take after it against ``segment_idx`` and produce
    figures that look entirely reasonable.  That is the same class of failure as
    the inverted registration — wrong, and invisible to every count.
    """
    keys = list(frames[0])
    for i, f in enumerate(frames):
        n = {k: len(f[k]) for k in keys}
        if len(set(n.values())) != 1:
            raise ValueError(f"take {i}: ragged streams {n}")
    return {k: np.concatenate([f[k] for f in frames], axis=0) for k in keys}


def export() -> dict:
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

    # Pooled across subjects, exactly as W6 and the alignment study do: a
    # held-out subject's own contact calibration is not available at deployment,
    # and using it would be a per-user correction wearing an analysis costume.
    r_bar = np.mean([r_bars[s] for s in SUBJECTS], axis=0)

    OUTDIR.mkdir(parents=True, exist_ok=True)
    manifest = dict(
        artifact="d2 per-take predictions (Stage 0 of the visualization plan)",
        generated_by="experiments/d2_predictions.py",
        purpose=("DIAGNOSTIC rendering input. Produces no rows in any table; "
                 "anything a figure suggests is hypothesis-generating and must "
                 "be pre-registered before it becomes a result."),
        folds="leave-one-SUBJECT-out, the W6 structure unchanged",
        arms=list(ARMS),
        frozen=dict(
            input="[sep, closing speed]",
            hold_policy=("training demos SUBSAMPLED; the stored streams are the "
                         "FULL ::SUB / sc_index grids — displayed grid is not "
                         "the fitted grid, and figures must say so"),
            hyperparameters="unchanged from the D1 fit; nothing tuned here",
            gate_c_mps=GATE_C,
            knn_k=KNN_K,
            r_bar_pooled_ee_mm=list(map(float, r_bar * 1e3)),
            cross_stream_ceiling_ms=25.0,
            post_contact="never stored — operator backdrive, DMP-owned"),
        grids=dict(
            w=("contact-EXCLUSIVE ::SUB (240 Hz -> 60 Hz); what eval.d1_metrics "
               "scores"),
            a=("contact-INCLUSIVE sc_index with the contact frame forced in as "
               "the last sample; what eval.d1_arrival scores")),
        subjects={})

    for s in SUBJECTS:
        takes, fw, fa = run_subject_fold(s, demos_tr, demos_ex, demos_sc, feats,
                                         meta_all, segs_sc, subj, r_bar)
        W, Aa = _stack(fw), _stack(fa)
        np.savez_compressed(OUTDIR / f"{s}.npz",
                            **{f"w_{k}": v for k, v in W.items()},
                            **{f"a_{k}": v for k, v in Aa.items()})
        (OUTDIR / f"{s}_takes.json").write_text(
            json.dumps(takes, indent=1, default=float))
        manifest["subjects"][s] = dict(
            n_takes=len(takes), n_frames_w=int(len(W["t"])),
            n_frames_a=int(len(Aa["t"])),
            different_commit_rule=(s == "D2_05"))
        print(f"  {s}: {len(takes)} takes, {len(W['t'])} w-frames, "
              f"{len(Aa['t'])} a-frames")

    (OUTDIR / "manifest.json").write_text(json.dumps(manifest, indent=1))
    return manifest


# --------------------------------------------------------------------------- #
# acceptance gate                                                             #
# --------------------------------------------------------------------------- #
def _load_takes() -> list[dict]:
    out = []
    for s in SUBJECTS:
        out += json.loads((OUTDIR / f"{s}_takes.json").read_text())
    return out


def gate() -> bool:
    """Re-aggregate the stored rows and compare against the frozen JSONs.

    Two independent scripts, two metric families, one artifact.  If the artifact
    carries a wrong frame or a mismatched fold, at least one of these moves —
    and every one of them is an end-to-end check on the transform rather than a
    count or a label.
    """
    takes = _load_takes()
    by_subj = {s: [t for t in takes if t["subject"] == s] for s in SUBJECTS}
    ok = True

    print("\nGATE 1 — per-fold windowed + arrival vs notes/d2/loso.json")
    print(f"  {'fold':9s} {'appr mm':>18s} {'frac_err':>18s} {'never%':>18s}")
    ref = json.loads(Path("notes/d2/loso.json").read_text())
    for s in SUBJECTS:
        rs = by_subj[s]
        got_w = M.aggregate([t["windowed"]["kmp_ungated"] for t in rs])
        got_a = A.aggregate_arrival([t["arrival"]["kmp_ungated"] for t in rs])
        exp_w = ref["folds"][s]["windowed"]
        exp_a = ref["folds"][s]["arrival"]
        cells, bad = [], False
        for got, exp, key, tol in (
                (got_w, exp_w, "rmse_approach_mm", TOL_MM),
                (got_w, exp_w, "frac_err_approach", TOL_PCT),
                (got_a, exp_a, "never_arrives_rate", TOL_PCT)):
            d = abs(got[key] - exp[key])
            bad |= not (d <= tol)
            cells.append(f"{got[key]:8.4f}/{exp[key]:8.4f}")
        ok &= not bad
        print(f"  {s:9s} " + " ".join(f"{c:>18s}" for c in cells)
              + ("" if not bad else "   <-- MISMATCH"))

    print("\nGATE 2 — baselines inside the same folds vs notes/d2/loso.json")
    for b in ("hold", "dist"):
        bad = False
        for s in SUBJECTS:
            rs = by_subj[s]
            got = M.aggregate([t["windowed"][b] for t in rs])
            exp = ref["folds"][s]["baselines_windowed"][b]
            bad |= not (abs(got["rmse_approach_mm"]
                            - exp["rmse_approach_mm"]) <= TOL_MM)
        ok &= not bad
        print(f"  {b:9s} approach RMSE across all five folds"
              f"{'  OK' if not bad else '   <-- MISMATCH'}")

    print("\nGATE 3 — §79 alignment decomposition vs "
          "notes/d2/contact_alignment.json")
    ca = json.loads(Path("notes/d2/contact_alignment.json").read_text())
    name_map = {"demo": "demo", "kmp_gated": "kmp gated",
                "kmp_ungated": "kmp ungated", "knn": f"knn k={KNN_K}",
                "dist": "dist", "hold": "hold"}
    for tag in ("Y", "horiz"):
        exp_bar = ca["results"][tag]["alignment_bar_mm"]
        demo_perp = np.array([t["alignment"]["demo"][tag]["perp_mm"]
                              for t in takes])
        got_bar = float(np.percentile(demo_perp, 90))
        bad_bar = not (abs(got_bar - exp_bar) <= TOL_MM)
        ok &= not bad_bar
        print(f"  axis {tag:5s} alignment bar {got_bar:7.3f} / {exp_bar:7.3f}"
              f"{'' if not bad_bar else '   <-- MISMATCH'}")
        for a, ref_name in name_map.items():
            e = ca["results"][tag]["arms"][ref_name]
            perp = np.array([t["alignment"][a][tag]["perp_mm"] for t in takes])
            reach = np.array([t["alignment"][a][tag]["reached"] for t in takes])
            aligned = perp <= got_bar
            got = dict(perp_median_mm=float(np.median(perp)),
                       reached_pct=float(reach.mean() * 100),
                       spatial_pct=float((~aligned).mean() * 100),
                       temporal_pct=float((~reach & aligned).mean() * 100))
            bad = any(abs(got[k] - e[k]) > TOL_MM for k in got)
            ok &= not bad
            print(f"    {a:12s} perp {got['perp_median_mm']:6.2f}/"
                  f"{e['perp_median_mm']:6.2f}  reach "
                  f"{got['reached_pct']:5.1f}/{e['reached_pct']:5.1f}  "
                  f"spatial {got['spatial_pct']:5.1f}/{e['spatial_pct']:5.1f}  "
                  f"temporal {got['temporal_pct']:5.1f}/"
                  f"{e['temporal_pct']:5.1f}"
                  + ("" if not bad else "   <-- MISMATCH"))

    print(f"\n  GATE {'PASSED' if ok else 'FAILED'} — "
          + ("the artifact reproduces the frozen tables end to end; "
             "figures may be drawn from it."
             if ok else
             "DO NOT DRAW FROM THIS ARTIFACT. A wrong frame produces plausible "
             "curves that mean nothing."))
    return ok


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gate", action="store_true",
                    help="run the acceptance gate only, without re-exporting")
    args = ap.parse_args()
    if not args.gate:
        print("exporting per-take predictions (LOSO, 5 folds)...")
        export()
    return 0 if gate() else 1


if __name__ == "__main__":
    raise SystemExit(main())
