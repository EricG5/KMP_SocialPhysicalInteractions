#!/usr/bin/env python3
"""W-KNN-INPUT — the k-NN's own P0-vs-P1.  Scoping, not confirmatory.

⚑ THE GAP THIS EXISTS TO CLOSE.  Every scored k-NN in this project is built on
``in_sep_close`` -- the same input and target as P0 -- but ``cKDTree`` uses RAW
Euclidean distance over mixed units and **nobody ever scaled it**.  Measured on
D3's training pool: sep_x 49.2 %, sep_z 45.8 %, sep_y 1.1 %, **closing 3.8 %**.
The velocity channel governs 3.8 % of neighbour selection, set by nothing but
the accident that metres and m/s have similar magnitudes here.  The KMP's
GMM/GMR front-end adapts its own metric; the k-NN was never given the
equivalent.  And ``d3_phase_input.py`` contains NO k-NN at all, so the P0/P1/P2/
P4 exploration was KMP-only.

⛔ Adopts nothing.  ⛔ ``gap`` (P2/P3) is deferred -- it is closed-loop and needs
a rollout, which is a mechanism rather than a scaling change.

Run:  experiments/run_guarded.sh experiments.d3_knn_input
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments import d3_lowdata_cell as LD                       # noqa: E402
from experiments.d1_kmp import SUB, _tgt                            # noqa: E402
from experiments.d2_deadband import apply_variant                   # noqa: E402
from experiments.d2_kmp import KMP_KW, in_sep_close                 # noqa: E402
from experiments.d3_loso import GATE_C                              # noqa: E402
from experiments.d3_ref_construction import (                       # noqa: E402
    input_sorted_gmr_reference,
)
from experiments.features_d2 import onsets                          # noqa: E402
from kmp_core.reactive import fit_reactive_kmp                      # noqa: E402

OUT = Path("notes/d3/knn_input_raw.json")
SWEEP = Path("notes/d3/knn_k_sweep.json")
K_GRID = (1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377)
KNN_CHUNK = 256
PROGRESS_SCALE = 1.0        # as in d3_phase_input
ELAPSED_SCALE = 0.25
KMP_REF = "KMP P0 (reference)"
CHECKED = ("rmse_approach_mm", "frac_err", "endpoint_mm", "place_mm",
           "along_mm", "on_face", "never_arrives", "jerk60", "jerk240",
           "v_star", "v_peak")


# ------------------------------------------------------------- the inputs --
def chan_p0(d, f, ci):
    return np.vstack([d[6:9], d[15:16]])


def _progress(d):
    """1 - min(sep so far)/sep(0).  CAUSAL: depends only on the observed fist,
    never on the EE, so a k-NN can compute it at test time without a rollout.
    (`gap` is not, which is why it is deferred.)"""
    run = np.minimum.accumulate(np.linalg.norm(d[6:9], axis=0))
    return PROGRESS_SCALE * (1.0 - run / max(float(run[0]), 1e-6))


def _elapsed(d, f, ci):
    t = f["t_rel"]
    el = np.maximum(t - t[onsets(f)["oa_onset_idx"]], 0.0)
    if ci:
        el = np.append(el, el[-1])
    return ELAPSED_SCALE * el[:d.shape[1]]


def chan_prog(d, f, ci):
    return np.vstack([d[6:9], d[15:16], _progress(d)[None]])


def chan_elap(d, f, ci):
    return np.vstack([d[6:9], d[15:16], _elapsed(d, f, ci)[None]])


def chan_spatial(d, f, ci):
    return d[6:9]


# ---- the arms.  (id, channel fn, scaling, closing weight, weighting) -------
# scaling: "raw" = the shipped metric (scale vector of ones); "std" = each
# channel divided by its own TRAINING standard deviation.
ARMS_ALL = [
    ("S0 raw (shipped)",        chan_p0,      "raw", 1.0, "uniform"),
    ("S1 std",                  chan_p0,      "std", 1.0, "uniform"),
    ("K2 std w=0 (spatial)",    chan_p0,      "std", 0.0, "uniform"),
    ("K2 std w=0.5",            chan_p0,      "std", 0.5, "uniform"),
    ("K2 std w=2",              chan_p0,      "std", 2.0, "uniform"),
    ("K2 std w=4",              chan_p0,      "std", 4.0, "uniform"),
    ("C1 std + progress",       chan_prog,    "std", 1.0, "uniform"),
    ("C2 std + elapsed",        chan_elap,    "std", 1.0, "uniform"),
    ("W1 std, inverse-distance", chan_p0,     "std", 1.0, "invdist"),
    ("G2 spatial-only (gate)",  chan_spatial, "std", 1.0, "uniform"),
    # ⚑ ADDED after the first run: the velocity sweep above is in the
    # STANDARDISED family, and standardising turned out to COST 7.2 pts on its
    # own -- so every K2 cell confounds "changed the velocity weight" with
    # "rescaled everything".  The question the order exists to answer ("is the
    # shipped k-NN's performance achieved WITHOUT velocity?") needs the sweep on
    # the RAW metric, from the shipped baseline.  R0 is the shipped arm minus
    # its velocity channel and is the single most informative cell here.
    ("R0 raw, spatial-only",    chan_spatial, "raw", 1.0, "uniform"),
    ("R1 raw w=0.5",            chan_p0,      "rawv", 0.5, "uniform"),
    ("R2 raw w=2",              chan_p0,      "rawv", 2.0, "uniform"),
    ("R3 raw w=4",              chan_p0,      "rawv", 4.0, "uniform"),
    ("R4 raw w=8",              chan_p0,      "rawv", 8.0, "uniform"),
]
ARMS = [a for a in ARMS_ALL if a[0][:2] in ("R0","R1","R2","R3","R4")]


def scale_of(X, mode, w):
    """Per-channel divisor.  ⚑ At mode='raw' this is EXACTLY ones, so the
    scaling machinery is provably inert and G1 can reproduce the shipped k-NN
    bit-for-bit rather than approximately."""
    if mode == "raw":
        return np.ones(X.shape[1])
    if mode == "rawv":
        # RAW metric, with ONLY the closing channel reweighted. Isolates the
        # velocity weight from the rescaling that K2 confounded it with.
        sc = np.ones(X.shape[1])
        if X.shape[1] >= 4:
            sc[3] = np.inf if w == 0.0 else 1.0 / w
        return sc
    sd = X.std(axis=0)
    sd[sd <= 0] = 1.0
    sc = sd.copy()
    if X.shape[1] >= 4:                 # channel 3 is closing speed
        if w == 0.0:
            sc[3] = np.inf              # divide it out entirely
        else:
            sc[3] = sd[3] / w
    return sc


def knn_predict(tree, Y, Q, ks, kmax, weighting):
    """Neighbour means for every k in one pass.  ⚑ Fresh gather + .mean(axis=1)
    per k, never a cumulative sum -- a cumsum reassociates the additions and
    breaks the 0.000e+00 reproduction gate."""
    n = Q.shape[0]
    out = {k: np.empty((n, Y.shape[1])) for k in ks}
    for a in range(0, n, KNN_CHUNK):
        b = min(a + KNN_CHUNK, n)
        dd, ii = tree.query(Q[a:b], k=kmax)
        dd = np.atleast_2d(dd); ii = np.atleast_2d(ii)
        for k in ks:
            nb = Y[ii[:, :k]]
            if weighting == "uniform" or k == 1:
                out[k][a:b] = nb.mean(axis=1)
            else:
                w = 1.0 / np.maximum(dd[:, :k], 1e-9)
                w = w / w.sum(axis=1, keepdims=True)
                out[k][a:b] = (nb * w[:, :, None]).sum(axis=1)
    return out


def main() -> int:
    t0 = time.time()
    C = LD.load_corpus()
    subj = C["subj"]
    print(f"corpus loaded in {time.time() - t0:.1f} s", flush=True)

    out = dict(
        test="W-KNN-INPUT — the k-NN's own P0-vs-P1 (scoping, not confirmatory)",
        status="EXPLORATORY, PRE-REGISTERED (W_KNN_INPUT_WORK_ORDER.md). "
               "⛔ Adopts nothing; KMP P0 remains shipped.",
        purpose="(1) is there performance available to the k-NN that was never "
                "looked for, and (2) raise PARITY between how the two "
                "estimators were developed and evaluated",
        motivation=dict(
            finding="every scored k-NN uses RAW Euclidean over mixed units; the "
                    "closing channel governs 3.8 % of neighbour selection",
            metric_share_measured={"sep_x": 0.492, "sep_z": 0.458,
                                   "sep_y": 0.011, "closing": 0.038},
            knn_absent_from="d3_phase_input.py has no k-NN; d3_phase_eval.py "
                            "builds its tree on in_p0 OUTSIDE the KMP arm loop",
            untried="every k-NN prediction in the record is an UNWEIGHTED mean"),
        frozen=dict(
            k_grid=list(K_GRID), k_reading="BEST-OF-GRID per fold, winner "
                                           "reported with its k/pool (§121.7)",
            arms=[a[0] for a in ARMS],
            deferred="gap (P2/P3) — closed-loop, needs a rollout; §117.3's "
                     "'+0.6 for the k-NN' is NOT re-tested and remains suspect",
            primary=["arrives_and_on_face_pct", "place_mm"],
            secondary=["v_star_mps", "jerk_rms_60hz", "never_arrives_rate"],
            floors=dict(arr_face_pts=3.59, place_mm=3.45, jerk=210.2,
                        v_star=0.0517),
            paired="every comparison paired, read against the spread OF THE "
                   "PAIRING (§120.3)",
            builder="input_sorted_gmr_reference (§104)",
            commanded_not_executed="§78, §115.2"),
        arms={}, gates={})

    base_kw = dict(KMP_KW)
    for s in C["subs"]:
        te = [i for i in np.where(subj == s)[0] if i in C["SC"]]
        tr = [i for i in np.where(subj != s)[0] if i in C["TR"]]
        tr_demos = [C["demos_tr"][i] for i in tr]

        KMP_KW.clear(); KMP_KW.update({**base_kw,
                                       "ref_builder": input_sorted_gmr_reference})
        try:
            kmp, _ = fit_reactive_kmp(tr_demos, in_sep_close, _tgt,
                                      with_var=True, **KMP_KW)
        finally:
            KMP_KW.clear(); KMP_KW.update(base_kw)
        Y = np.hstack([_tgt(d) for d in tr_demos]).T
        bnd = LD.band_of(C["bands"], s)
        print(f"  {s[3:5]}: {len(tr)} takes, {Y.shape[0]} frames, "
              f"{len(te)} test takes  [{time.time() - t0:.0f} s]", flush=True)

        # ---- the KMP reference and the demonstration, once per fold --------
        for i in te:
            g = LD.grids(C, i)
            sw = in_sep_close(C["demos_ex"][i])[:, ::SUB]
            sf = in_sep_close(C["demos_ex"][i])
            sa = in_sep_close(C["demos_sc"][i])[:, g["idx"]]
            out["arms"].setdefault(KMP_REF, []).append(LD.score(
                C, g, LD.kmp_pred(kmp, sw, g["close_w"]),
                LD.kmp_pred(kmp, sf, g["close_f"]),
                LD.kmp_pred(kmp, sa, g["close_a"]), s, bnd))
            out["arms"].setdefault(LD.DEMO, []).append(LD.score(
                C, g, g["true_w"], C["demos_ex"][i][0:3],
                C["demos_sc"][i][0:3][:, g["idx"]], s, bnd))

        # ---- every k-NN arm ------------------------------------------------
        for name, fn, mode, w, weighting in ARMS:
            Xtr = np.hstack([fn(C["demos_tr"][i], C["feats"][i], False)
                             for i in tr]).T
            sc = scale_of(Xtr, mode, w)
            keep = np.isfinite(sc)
            tree = cKDTree(Xtr[:, keep] / sc[keep])
            ks = [k for k in K_GRID if k < Y.shape[0]]
            kmax = min(max(ks), Y.shape[0])
            for i in te:
                g = LD.grids(C, i)
                f_ = C["feats"][i]
                qw = fn(C["demos_ex"][i], f_, False)[:, ::SUB]
                qf = fn(C["demos_ex"][i], f_, False)
                qa = fn(C["demos_sc"][i], f_, True)[:, g["idx"]]
                pw = knn_predict(tree, Y, (qw.T[:, keep] / sc[keep]), ks, kmax,
                                 weighting)
                pf = knn_predict(tree, Y, (qf.T[:, keep] / sc[keep]), ks, kmax,
                                 weighting)
                pa = knn_predict(tree, Y, (qa.T[:, keep] / sc[keep]), ks, kmax,
                                 weighting)
                for k in ks:
                    out["arms"].setdefault(f"{name} | k={k}", []).append(
                        LD.score(C, g,
                                 apply_variant(pw[k].T[:3], g["close_w"],
                                               "gate", GATE_C),
                                 apply_variant(pf[k].T[:3], g["close_f"],
                                               "gate", GATE_C),
                                 apply_variant(pa[k].T[:3], g["close_a"],
                                               "gate", GATE_C), s, bnd))
            out["scales"] = out.get("scales", {})
            out["scales"][name] = dict(
                mode=mode, closing_weight=w, weighting=weighting,
                n_channels=int(Xtr.shape[1]),
                divisor=[None if not np.isfinite(x) else round(float(x), 6)
                         for x in sc])
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(out, indent=1, default=float))
        print(f"    [checkpoint] fold {s[3:5]} done, "
              f"{len(out['arms'])} arm-rows", flush=True)

    OUT.write_text(json.dumps(out, indent=1, default=float))
    print(f"\nwrote {OUT}  [{time.time() - t0:.0f} s]")
    print("⛔ COMMANDED, not executed (§78, §115.2).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
