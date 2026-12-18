#!/usr/bin/env python3
"""D3 — the training-ORDER floor for the §128.8 REPORTED METRIC SET.

⚑ **THE PRECONDITION ON THE WHOLE RE-EVALUATION** (§128.7 #2).  §104's floor covers
approach RMSE / `frac_err` / `on-face` / `never_arrives` / covariance and NOTHING
ELSE.  The set the paper will report -- `place_vert/lat_mm`, `along_mm`, jerk at
60 and 240 Hz, `apex_lead_ms` + `backoff_mm`, `survival`, and the §128.4 contact
envelope -- has **no measured floor at all**, and the two floors that do exist for
it (`place_mm` 3.45, `v_star` 0.0517) were measured under the **RETIRED cut** and
are stale (§128.6).  ⛔ Until this runs, no number in that set is quotable.

MANIPULATION, and it is the same degenerate cell §104 used: **the SAME training
demonstrations in a different ORDER, nothing else changed.**  The result MUST be
zero.  It is not, because `correspondence_gmr_reference` draws its reference
inputs from `np.linspace` over the CONCATENATED sample index (§97), so re-ordering
moves where they land.  ⛔ **Do not "fix" this by sorting** -- a canonical order
makes the number reproducible without making it correct, and hides the
sensitivity instead of removing it (§104).

⚑ **THE DEFAULT BUILDER IS ASSERTED, NOT ASSUMED.**  This module exists to
quantify the floor OF THAT BUILDER; running it on the `invariant` builder would
drive the floor to zero BY CONSTRUCTION and destroy the instrument.

⚑ **READ AGAINST THE SPREAD ACROSS SHUFFLES, NEVER A SINGLE DRAW** (§97) -- one
draw is a number without a variance, and on D2 a single draw returned the
OPPOSITE verdict.

⚠ SCOPE.  This is a floor on **training order** only.  It is not the whole
measurement noise: the contact reference, the frozen partner and the
COMMANDED-not-executed gap are all separate and larger (§78).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import eval.d1_arrival as A                                          # noqa: E402
import eval.d1_metrics as M                                          # noqa: E402
from experiments.d1_arrival import to_base                           # noqa: E402
from experiments.d1_kmp import SUB, _tgt                             # noqa: E402
from experiments.d2_arrival import sc_index                          # noqa: E402
from experiments.d2_deadband import apply_variant                    # noqa: E402
from experiments.d2_deployment_readiness import jerk_rms             # noqa: E402
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close          # noqa: E402
from experiments.d2_kmp import correspondence_gmr_reference as _corr_ref  # noqa: E402
from experiments.d2_prop_face import (FACE_CENTRE, eval_instant,     # noqa: E402
                                      face_margin, landing, marker_in_prop)
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_contact_offset import run as offset_run          # noqa: E402
from experiments.d3_loso import GATE_C, KNN_K                        # noqa: E402
from experiments.d3_phase_input import terminal                      # noqa: E402
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import (featurize_take, onsets,         # noqa: E402
                                     subsample_hold)
from kmp_core.reactive import fit_reactive_kmp                       # noqa: E402

assert KMP_KW["ref_builder"] is _corr_ref, (
    "the default reference builder has changed -- this floor would be measured "
    "on the wrong builder (§127.12 / §104)")

OUT = "notes/d3/order_floor_v2.json"
N_SHUFFLE = 5
SEED = 20260905
ENV_K = 2.0          # ⚑ FROZEN BY CONVENTION (2 sigma), never by coverage (§128.4)

# Every metric read from the shuffles.  ⚑ Signed pairs, not magnitudes (§128.8).
KEYS = ("rmse_approach_mm", "place_vert_mm", "place_lat_mm", "place_mm",
        "along_mm", "jerk60", "jerk240", "apex_lead_ms", "backoff_mm",
        "survival", "v_star", "on_face_pct", "envelope_pct")


def _fit(tr_demos):
    kmp, _ = fit_reactive_kmp(tr_demos, in_sep_close, _tgt, with_var=False,
                              **KMP_KW)
    X = np.hstack([in_sep_close(d) for d in tr_demos]).T
    Y = np.hstack([_tgt(d) for d in tr_demos]).T
    return kmp, cKDTree(X), Y


def _score_fold(demos_tr, demos_ex, demos_sc, feats, meta, segs_sc,
                tr, te, r_bar, refs, shuffle_seed=None, fitted_model=None):
    """All §128.8 metrics for the KMP arm, plus the demo rows the envelope needs."""
    tr = list(tr)
    if shuffle_seed is not None:
        np.random.default_rng(shuffle_seed).shuffle(tr)
    if fitted_model is None:
        kmp, tree, Y = _fit([demos_tr[i] for i in tr])
    else:
        kmp = fitted_model

    rec, demo_xy, kmp_xy = [], [], []
    for i in te:
        f, m, sc = feats[i], meta[i], segs_sc[i]
        # ---- windowed (60 Hz) and full-rate (240 Hz) for jerk ----
        s_w = in_sep_close(demos_ex[i])[:, ::SUB]
        pred = np.array([kmp.predict_mean(s_w[:, k])
                         for k in range(s_w.shape[1])]).T
        close_w = f["closing_mps"][::SUB][:pred.shape[1]]
        d_w = apply_variant(pred, close_w, "gate", GATE_C)
        true_w = demos_ex[i][0:3, ::SUB]
        t_w = f["t_rel"][::SUB]
        sw = M.score(d_w, true_w, t_w)

        s_f = in_sep_close(demos_ex[i])
        pf = np.array([kmp.predict_mean(s_f[:, k])
                       for k in range(s_f.shape[1])]).T
        d_f = apply_variant(pf, f["closing_mps"][:pf.shape[1]], "gate", GATE_C)
        t_f = f["t_rel"]
        j0 = min(onsets(f)["ca_launch_idx"] // SUB, max(len(t_w) - 1, 0))
        j0f = min(onsets(f)["ca_launch_idx"], max(len(t_f) - 1, 0))

        # ---- contact-inclusive grid: placement, envelope, terminal ----
        idx = sc_index(len(sc["t"]))
        t_a = np.asarray(sc["t"], float)[idx]
        s_a = in_sep_close(demos_sc[i])[:, idx]
        pa = np.array([kmp.predict_mean(s_a[:, k])
                       for k in range(s_a.shape[1])]).T
        close_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
        d_a = apply_variant(pa, close_a, "gate", GATE_C)
        P = to_base(d_a, f["p0"], f["R_base"])
        Pn = np.asarray(P, float)
        if Pn.shape[0] == 3 and Pn.shape[1] != 3:
            Pn = Pn.T

        p_fist = np.asarray(sc["p_obs"], float)[idx]
        p_demo = np.asarray(sc["p_ctrl"], float)[idx]
        q_demo = np.asarray(sc["q_ctrl"], float)[idx]
        Rc = R.from_quat(q_demo[-1])
        dd = Rc.inv().apply(Pn[-1] - p_demo[-1]) * 1e3
        xy, gp = landing(marker_in_prop(p_fist, P, q_demo), refs[m["subject"]])
        ke, _ = eval_instant(gp)
        tm = terminal(P, t_a, Rc.as_matrix()[:, 2], float(t_a[-1]))
        vp = tm["v_peak"]

        kmp_xy.append([float(xy[ke][0] - FACE_CENTRE[0]),
                       float(xy[ke][1] - FACE_CENTRE[1])])
        xyd, gpd = landing(marker_in_prop(p_fist, p_demo, q_demo),
                           refs[m["subject"]])
        ked, _ = eval_instant(gpd)
        demo_xy.append([float(xyd[ked][0] - FACE_CENTRE[0]),
                        float(xyd[ked][1] - FACE_CENTRE[1])])

        rec.append(dict(
            subject=m["subject"], segment_idx=int(m["segment_idx"]),
            rmse_approach_mm=sw["rmse_approach_mm"],
            place_vert_mm=float(dd[0]), place_lat_mm=float(dd[1]),
            place_mm=float(np.hypot(dd[0], dd[1])), along_mm=float(dd[2]),
            jerk60=(jerk_rms(d_w[:, j0:], t_w[j0:])
                    if (len(t_w) - j0) >= 8 else np.nan),
            jerk240=(jerk_rms(d_f[:, j0f:], t_f[j0f:])
                     if (len(t_f) - j0f) >= 8 else np.nan),
            apex_lead_ms=float((t_a[-1] - t_a[int(np.nanargmax(Pn @ Rc.as_matrix()[:, 2]))]) * 1e3),
            backoff_mm=float(tm["backoff_mm"]), v_star=float(tm["v_star"]),
            survival=(float(tm["v_star"] / vp)
                      if np.isfinite(vp) and abs(vp) > 0.02 else np.nan),
            on_face=bool(face_margin(xy[ke][None])[0] >= 0)))

    # ---- the §128.4 envelope, k frozen by convention ----
    D = np.asarray(demo_xy, float)
    c, sd = D.mean(0), D.std(0, ddof=1)
    K = np.asarray(kmp_xy, float)
    env = float(np.mean(np.all(np.abs(K - c) <= ENV_K * sd, axis=1))) * 100.0

    agg = {}
    for k in KEYS:
        if k == "on_face_pct":
            agg[k] = 100.0 * float(np.mean([r["on_face"] for r in rec]))
        elif k == "envelope_pct":
            agg[k] = env
        else:
            v = np.array([r[k] for r in rec], float)
            v = v[np.isfinite(v)]
            agg[k] = float(np.median(v)) if v.size else np.nan
    return agg


def main() -> int:
    subs = subjects()
    demos_tr, demos_ex, demos_sc, feats, meta, segs_sc, subj = \
        [], [], [], [], [], [], []
    r_bars = {}
    for s in subs:
        segs, m_ = load_d3(s)
        f_ = [featurize_take(sg, m) for sg, m in zip(segs, m_)]
        r_bars[s] = A.calibrate_contact_surface(m_)["_r_bar"]
        for k, (sg, m) in enumerate(zip(segs, m_)):
            demos_ex.append(demo16(f_[k]))
            demos_tr.append(demo16(f_[k])[:, subsample_hold(f_[k])[0]])
            demos_sc.append(demo16(f_[k], m, contact_inclusive=True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f_[k]); meta.append(m); subj.append(s)
    subj = np.array(subj)
    r_bar = np.mean([r_bars[s] for s in subs], axis=0)
    refs = {s: np.asarray(v, float)
            for s, v in offset_run()["reference_mm"].items()}
    args = (demos_tr, demos_ex, demos_sc, feats, meta, segs_sc)
    S = sets(meta); TR, TE = set(S["train"]), set(S["score"])

    folds = {}
    for s in subs:
        te = np.array([i for i in np.where(subj == s)[0]
                       if i in TE and meta[i]["cell"] != "A"])
        tr = np.array([i for i in np.where(subj != s)[0] if i in TR])
        runs = [_score_fold(*args, tr, te, r_bar, refs)] + \
               [_score_fold(*args, tr, te, r_bar, refs, shuffle_seed=SEED + i)
                for i in range(N_SHUFFLE)]
        folds[s] = {k: dict(
            loader_order=round(runs[0][k], 4),
            spread=round(float(np.nanmax([r[k] for r in runs])
                               - np.nanmin([r[k] for r in runs])), 4),
            sd=round(float(np.nanstd([r[k] for r in runs], ddof=1)), 4))
            for k in KEYS}
        print(f"  {s}: {len(te)} takes  "
              f"place_v {folds[s]['place_vert_mm']['spread']:.2f}  "
              f"along {folds[s]['along_mm']['spread']:.2f}  "
              f"apex {folds[s]['apex_lead_ms']['spread']:.1f}  "
              f"env {folds[s]['envelope_pct']['spread']:.2f}", flush=True)

    floor = {k: dict(
        median_spread=round(float(np.median([folds[s][k]["spread"]
                                             for s in folds])), 4),
        max_spread=round(float(np.max([folds[s][k]["spread"]
                                       for s in folds])), 4)) for k in KEYS}
    doc = dict(
        test="training-ORDER floor for the §128.8 reported metric set",
        status="FULL CORPUS — 8 of 8 subjects",
        frozen=dict(
            manipulation="the SAME training demonstrations in a different ORDER",
            must_be="zero",
            mechanism="correspondence_gmr_reference draws reference inputs from "
                      "np.linspace over the CONCATENATED sample index (§97)",
            n_shuffles=N_SHUFFLE, seed=SEED, envelope_k=ENV_K,
            envelope_k_note="frozen by 2-sigma CONVENTION, never by coverage (§128.4)",
            read="against the SPREAD across shuffles, never a single draw (§97)",
            scope="training order ONLY — not the contact reference, not the frozen "
                  "partner, not COMMANDED-vs-EXECUTED (§78)"),
        resolution_floor=floor, folds=folds)
    Path(OUT).write_text(json.dumps(doc, indent=1, default=str))
    print("\nRESOLUTION FLOOR (median / max spread across 8 folds):")
    for k in KEYS:
        print(f"  {k:<18} {floor[k]['median_spread']:>10.3f} "
              f"{floor[k]['max_spread']:>10.3f}")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
