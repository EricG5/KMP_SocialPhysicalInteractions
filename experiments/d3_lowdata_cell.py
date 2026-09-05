#!/usr/bin/env python3
"""W-LOWDATA — the shared CELL RUNNER for both arms.  Fork of
``experiments/d3_knn_k_sweep.py``'s fold loop, parameterised on a
**training-index selector**.

⚑ WHY THIS IS A FORK OF THE SWEEP AND NOT OF THE PERSON CURVE (work order A4).
The order first named ``d3_ntrain_curve_n8.py``.  That script scores through
``d3_loso._fold``, which returns RMSE / ``on-face`` / ``cov`` / ``dsup`` and
**hardcodes ``KNN_K = 100``** -- it has NEITHER primary metric (``place_mm``
needs the prop-frame decomposition) and no multi-``k`` path at all.  The sweep
already carries ``place_mm``, the per-take ``never_arrives`` flag that forms
``arr and face``, the chunked one-pass multi-``k`` tree query, the gated/ungated
split, jerk at both rates and the global-mean positive control.

⛔ ``d3_knn_k_sweep.py`` and ``d3_ntrain_curve_n8.py`` are NOT modified (§89.6's
sibling pattern): §118.1's and §108.2's numbers must stay independently
reproducible.  ``grids`` / ``score`` / ``knn_all`` below are copied from the
sweep VERBATIM, which is what makes the full-volume reproduction gate exact.

⚑ ``k`` IS A FRACTION OF THE POOL (work order §1).  A low-volume comparison run
at fixed ``k = 100`` would flatter the KMP for a reason that has nothing to do
with the KMP: at 29 takes a fixed ``k = 100`` is 1.5 % of the pool against 0.17 %
at full volume, so the k-NN's effective bandwidth widens ~9x as the corpus
shrinks -- and §118.1 shows large ``k`` is exactly where ``arr and face``
collapses.  Every k-NN arm here is keyed by ``k/pool`` and the REALIZED absolute
``k`` is recorded per cell (gate G4).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from experiments.d3_floors import floor as _floor, source as _fsrc  # noqa: E402
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R

import eval.d1_arrival as A
import eval.d1_metrics as M
from experiments.d1_arrival import to_base
from experiments.d1_kmp import SUB, _tgt
from experiments.d2_arrival import sc_index
from experiments.d2_contact_velocity import STALL_EPS
from experiments.d2_deadband import apply_variant
from experiments.d2_deployment_readiness import jerk_rms
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close
from experiments.d2_prop_face import (FACE_CENTRE, eval_instant, face_margin,
                                      landing, marker_in_prop)
from experiments.d3_admission import sets
from experiments.d3_contact_offset import run as offset_run
from experiments.d3_loso import GATE_C
from experiments.d3_phase_input import terminal
from experiments.d3_ref_construction import input_sorted_gmr_reference
from experiments.dataset_d3 import load_d3, subjects
from experiments.features_d2 import featurize_take, onsets, subsample_hold
from kmp_core.reactive import fit_reactive_kmp

# ---- frozen before the run (work order §2.1 as amended, A3) ----------------
# Five fractions, each a NAMED LANDMARK on knn_k_sweep.json's own full-corpus
# curve rather than a round number.  0.0002 = the low-k end (roughest, highest
# v*); 0.0009 = the `arr and face` PEAK (89.1); 0.0017 = the shipped comparator
# (and the G6 identity); 0.0069 = the `place_mm` PEAK (17.29); 0.0553 = the
# collapsed / over-smoothed regime (62.2).  The four dropped k values sit on
# monotone stretches between retained points, so the U-shape (§119.3) survives.
FRACS = (0.0002, 0.0009, 0.0017, 0.0069, 0.0553)
ABS_KS = (100,)                 # the MIS-PARAMETERISED reference (§1) + G6
KNN_CHUNK = 256                 # frames per gather block; memory, not values
SEED = 20260825                 # §105.2 / loso_n8 / ntrain_curve seed
P0 = "P0 [sep,closing]"
GLOBAL = "knn k=N_train (global mean)"
DEMO = "demonstration"
GMEAN_K = -1
# ⚑ READ LIVE (§128.6) — were 3.59 / 3.45, both measured on the retired cut.
FLOOR_ARRFACE_PTS = _floor("arr_face_pts", "median_spread")
FLOOR_PLACE_MM = _floor("place_mm")


def frac_name(f):
    return f"knn k/pool={f:g}"


def abs_name(k):
    return f"knn k={k} [absolute]"


def realized_k(frac, pool):
    """⚑ A3c: ``max(1, round(frac * pool))``, and the REALIZED value is what
    gets reported (gate G4).  At Arm B ``m = 4`` the pool is ~6.4e3 frames, so
    0.0002 -> k = 1 and 0.0009 -> k = 6: the two lowest fractions lose
    resolution exactly where P1 is being tested, and k = 1 is a genuine 1-NN
    returning a single stored frame.  ⛔ Where two fractions collapse to the
    same realized k the cell is reported ONCE, merged -- never twice as though
    it were two measurements."""
    return max(1, int(round(frac * pool)))


# ============================================================== the corpus ==
def load_corpus():
    """Everything arm-independent.  Loaded once; every cell reuses it."""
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
    subj = np.array(subj)
    S = sets(meta)
    # ⚑ A1: TR is taken AS SHIPPED and is A-ELIGIBLE.  `sets()` sends only
    # role == "drop" and role == "eval_only" out of `train`; the HOLD-CONFIRMING
    # aborts stay in (13 of 289 takes, 1-2 per body) and `d3_loso.py` fits on
    # them.  A thinning rule that never draws from A would NOT reproduce
    # loso_n8.json, so G1 would fail for a reason unrelated to thinning.
    # A-cell exclusion applies to CONTACT STATISTICS only -- which SC enforces.
    return dict(
        subs=subs, subj=subj, meta=meta, feats=feats, segs_sc=segs_sc,
        demos_tr=demos_tr, demos_ex=demos_ex, demos_sc=demos_sc,
        TR=set(S["train"]),
        SC={i for i in S["score"] if meta[i]["cell"] != "A"},
        refs={s: np.asarray(v, float)
              for s, v in offset_run()["reference_mm"].items()},
        bands=json.load(open("notes/d3/accept_band.json"))["bands"],
        r_bar=np.mean([r_bars[s] for s in subs], axis=0))


def band_of(bands, subject):
    b = bands.get(subject, {}).get("25")
    return b if b and b["complete"] else None


def in_band(xy, b):
    if b is None:
        return None
    v, lat = xy[0] - FACE_CENTRE[0], xy[1] - FACE_CENTRE[1]
    lo, hi = sorted((b["left"], b["right"]))
    return bool(b["down"] <= v <= b["up"] and lo <= lat <= hi)


# ========================== copied VERBATIM from d3_knn_k_sweep.main() =====
def grids(C, i):
    """Everything about take ``i`` that does not depend on the arm."""
    f, m, sc = C["feats"][i], C["meta"][i], C["segs_sc"][i]
    t_w = f["t_rel"][::SUB]
    true_w = C["demos_ex"][i][0:3, ::SUB]
    close_w = f["closing_mps"][::SUB][:true_w.shape[1]]
    j0 = onsets(f)["ca_launch_idx"] // SUB
    true_f = C["demos_ex"][i][0:3]
    t_f = f["t_rel"][:true_f.shape[1]]
    close_f = f["closing_mps"][:true_f.shape[1]]
    j0f = min(onsets(f)["ca_launch_idx"], max(len(t_f) - 1, 0))
    idx = sc_index(len(sc["t"]))
    t_a = np.asarray(sc["t"], float)[idx]
    q_demo = np.asarray(sc["q_ctrl"], float)[idx]
    Rc = R.from_quat(q_demo[-1])
    return dict(
        f=f, m=m, sc=sc, t_w=t_w, true_w=true_w, close_w=close_w,
        sl=slice(j0, None), ok60=(len(t_w) - j0) >= 8,
        t_f=t_f, close_f=close_f, slf=slice(j0f, None),
        ok240=(len(t_f) - j0f) >= 8,
        idx=idx, t_a=t_a, p_fist=np.asarray(sc["p_obs"], float)[idx],
        p_demo=np.asarray(sc["p_ctrl"], float)[idx], q_demo=q_demo,
        close_a=np.append(f["closing_mps"], f["closing_mps"][-1])[idx],
        Rc=Rc, nrm=Rc.as_matrix()[:, 2], t_star=float(t_a[-1]))


def score(C, g, d_w, d_f, d_a, s, bnd):
    """One arm on one take.  ``d_w`` 60 Hz, ``d_f`` 240 Hz (jerk only),
    ``d_a`` the contact-inclusive grid."""
    f, m = g["f"], g["m"]
    sw = M.score(d_w, g["true_w"], g["t_w"])
    P = to_base(d_a, f["p0"], f["R_base"])
    Pn = np.asarray(P, float)
    if Pn.shape[0] == 3 and Pn.shape[1] != 3:
        Pn = Pn.T
    dd = g["Rc"].inv().apply(Pn[-1] - g["p_demo"][-1]) * 1e3
    xy, gp = landing(marker_in_prop(g["p_fist"], P, g["q_demo"]), C["refs"][s])
    ke, _ = eval_instant(gp)
    arr = A.score_arrival(P, g["t_a"], g["sc"], m, C["r_bar"])
    rec = dict(
        subject=s, segment_idx=int(m["segment_idx"]), cell=m["cell"],
        rmse_approach_mm=sw["rmse_approach_mm"],
        frac_err=sw["frac_err_approach"],
        endpoint_mm=float(np.linalg.norm(dd)),
        place_mm=float(np.hypot(dd[0], dd[1])),
        along_mm=float(dd[2]),
        on_face=bool(face_margin(xy[ke][None])[0] >= 0),
        accept=in_band(xy[ke], bnd),
        never_arrives=bool(arr["never_arrives"]),
        jerk60=jerk_rms(d_w[:, g["sl"]], g["t_w"][g["sl"]])
        if g["ok60"] else np.nan,
        jerk240=jerk_rms(d_f[:, g["slf"]], g["t_f"][g["slf"]])
        if g["ok240"] else np.nan)
    rec.update(terminal(P, g["t_a"], g["nrm"], g["t_star"]))
    return rec


def kmp_pred(kmp, Sm, close):
    mu = np.array([np.asarray(kmp.predict_mean(Sm[:, j]), float)[:3]
                   for j in range(Sm.shape[1])]).T
    return apply_variant(mu, close, "gate", GATE_C)


def knn_all(tree, Y, Sm, close, ks, kmax, gmean):
    """kNN corrections for EVERY k in one pass of the tree.

    ⚑ The per-k mean is taken with ``.mean(axis=1)`` on a fresh gather, NOT
    from a cumulative sum -- a cumsum reassociates the additions and would break
    the 0.000e+00 reproduction gate.  ⚑ CHUNKED over frames: a
    (15895, 12800, 3) gather is 4.6 GiB.  The per-row mean is independent of the
    chunking, so this is EXACT -- it changes memory, not values.
    """
    n = Sm.shape[1]
    acc = {k: np.empty((n, Y.shape[1])) for k in ks}
    for a in range(0, n, KNN_CHUNK):
        b = min(a + KNN_CHUNK, n)
        _, ii = tree.query(Sm.T[a:b], k=kmax)
        ii = np.atleast_2d(ii)
        for k in ks:
            acc[k][a:b] = Y[ii[:, :k]].mean(axis=1)
    out = {(GMEAN_K, True): apply_variant(
        gmean[None, :].repeat(n, 0).T[:3], close, "gate", GATE_C)}
    for k in ks:
        out[(k, True)] = apply_variant(acc[k].T[:3], close, "gate", GATE_C)
    return out


# ================================================================ the cell ==
def run_fold(C, s, tr, fracs=FRACS, abs_ks=ABS_KS, want_demo=True,
             want_cov=True, te=None, n_ref=None):
    """Fit on training indices ``tr``, score every BUMP take of subject ``s``.

    ⚑ G7: the ``invariant`` reference builder is pinned for EVERY cell.  §104
    measured a +/-4.4 mm training-ORDER floor on the shipped arm, and at low
    ``m`` that is a large fraction of the effect being measured -- while
    thinning re-orders the demos on every draw.  The realized order is returned
    so the §2.3 ``np.linspace`` dependence is controlled, not sampled.
    """
    tr = list(tr)
    # ⚑ ``te`` OVERRIDE (Arm C, gate G8).  Arm A scores the whole held-out
    # subject; Arm C scores a FIXED per-subject test set that must be identical
    # across every rule, every m, every draw and every n_ref -- a test set that
    # moves with the draw makes the cells incomparable, and `bounds` trained on
    # the extremes and scored on the interior would win BY CONSTRUCTION.
    te = ([i for i in np.where(C["subj"] == s)[0] if i in C["SC"]]
          if te is None else list(te))
    tr_demos = [C["demos_tr"][i] for i in tr]

    base_kw = dict(KMP_KW)
    KMP_KW.clear()
    KMP_KW.update({**base_kw, "ref_builder": input_sorted_gmr_reference})
    # ⚠ n_ref is the ONE hyperparameter that is not frozen at Arm C volumes
    # (work order §9.4): at m = 3 the training set is ~700 frames and n_ref=120
    # is ~17 % of the data, so a low-data KMP advantage could be an n_ref-DENSITY
    # artifact rather than a KMP advantage.  Swept, never silently varied.
    if n_ref is not None:
        KMP_KW["n_ref"] = int(n_ref)
    try:
        kmp, _ = fit_reactive_kmp(tr_demos, in_sep_close, _tgt,
                                  with_var=True, **KMP_KW)
    finally:
        KMP_KW.clear(); KMP_KW.update(base_kw)

    X = np.hstack([in_sep_close(d) for d in tr_demos]).T
    Y = np.hstack([_tgt(d) for d in tr_demos]).T
    tree = cKDTree(X)
    gmean = Y.mean(axis=0)
    pool = int(Y.shape[0])

    # ---- fraction -> absolute k, with the collision merge (A3c / G4) --------
    kmap, collisions = {}, []
    for f in fracs:
        k = min(realized_k(f, pool), pool)
        if k in kmap.values():
            collisions.append(dict(frac=f, k=k,
                                   merged_into=[a for a, b in kmap.items()
                                                if b == k][0]))
        kmap[frac_name(f)] = k
    for k in abs_ks:
        kmap[abs_name(k)] = min(int(k), pool)
    ks = sorted(set(kmap.values()))
    kmax = max(ks)

    bnd = band_of(C["bands"], s)
    rows = {}
    cov, dsup = [], []
    for i in te:
        g = grids(C, i)
        s_w = in_sep_close(C["demos_ex"][i])[:, ::SUB]
        s_f = in_sep_close(C["demos_ex"][i])
        s_a = in_sep_close(C["demos_sc"][i])[:, g["idx"]]

        # ⚑ eq.26 covariance + distance-to-support, computed on a SEPARATE
        # pass so the scored prediction arrays are untouched and G1's
        # 0.000e+00 reproduction of knn_k_sweep.json still holds.  P5 needs the
        # covariance; §110 needs it labelled as a SUPPORT METER, not competence
        # -- on D3 support does not predict error (rho = +0.24).
        if want_cov:
            cov.append(float(np.median(
                [float(np.trace(kmp.predict_mean_var(s_w[:, j])[1]))
                 for j in range(s_w.shape[1])])))
            dsup.append(float(np.median(tree.query(s_w.T, k=1)[0])))

        rows.setdefault(P0, []).append(score(
            C, g, kmp_pred(kmp, s_w, g["close_w"]),
            kmp_pred(kmp, s_f, g["close_f"]),
            kmp_pred(kmp, s_a, g["close_a"]), s, bnd))

        kw_ = knn_all(tree, Y, s_w, g["close_w"], ks, kmax, gmean)
        kf_ = knn_all(tree, Y, s_f, g["close_f"], ks, kmax, gmean)
        ka_ = knn_all(tree, Y, s_a, g["close_a"], ks, kmax, gmean)
        for nm, k in kmap.items():
            rows.setdefault(nm, []).append(
                score(C, g, kw_[(k, True)], kf_[(k, True)], ka_[(k, True)],
                      s, bnd))
        rows.setdefault(GLOBAL, []).append(score(
            C, g, kw_[(GMEAN_K, True)], kf_[(GMEAN_K, True)],
            ka_[(GMEAN_K, True)], s, bnd))
        if want_demo:
            rows.setdefault(DEMO, []).append(score(
                C, g, g["true_w"], C["demos_ex"][i][0:3],
                C["demos_sc"][i][0:3][:, g["idx"]], s, bnd))

    info = dict(fold=s, n_train_takes=len(tr), n_train_frames=pool,
                n_test=len(te),
                test_keys=[f"{C['meta'][i]['subject']}:"
                           f"{C['meta'][i]['segment_idx']}" for i in te],
                n_ref=int(KMP_KW.get("n_ref", 120)), k_realized=kmap,
                k_requested={frac_name(f): f for f in fracs},
                k_collisions=collisions,
                train_order=[f"{C['meta'][i]['subject']}:"
                             f"{C['meta'][i]['segment_idx']}" for i in tr],
                cov_median=(float(np.median(cov)) if cov else None),
                support_dist_median=(float(np.median(dsup)) if dsup else None),
                reference_builder="input_sorted_gmr_reference (§104, G7)")
    return rows, info


def agg(r):
    """Pooled summary of one arm's per-take rows.  Same reductions as
    ``d3_knn_k_sweep.agg`` / ``d3_phase_eval.agg`` so columns are comparable."""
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
        never_arrives_rate=round(float(np.mean(
            [x["never_arrives"] for x in r])), 4),
        arrives_and_on_face_pct=round(100.0 * float(np.mean(
            [(not x["never_arrives"]) and x["on_face"] for x in r])), 1),
        place_mm=round(float(np.nanmedian([x["place_mm"] for x in r])), 2),
        along_mm=round(float(np.nanmedian(al)), 2),
        v_star_mps=round(float(np.nanmedian(vs)), 4),
        stalled_pct=round(100 * float(np.mean(np.abs(vs) < STALL_EPS)), 1),
        jerk_rms_60hz=round(float(np.nanmedian([x["jerk60"] for x in r])), 1),
        jerk_rms_240hz=round(float(np.nanmedian([x["jerk240"] for x in r])), 1))
