"""LOSO error vs NUMBER OF TRAINING PEOPLE — 5-subject curve (2026-07-10).

The RESEARCH_NOTE_person_curve.md run: per held-out subject, train on every
subset of the other 4 subjects with sizes k = 1..4, **always volume-matched**
— every pool subsampled to N_MATCH = 13 demos (the smallest single-subject
usable count, fb0710), stratified so the k subjects contribute as evenly as
possible (people and demos confound otherwise; person share = 13/k by
design). SEEDS = (0, 1, 2) average the subsample draw. Channels:

- raw KMP-A position (pos_rmse + pos@contact) — the verdict channel;
- calibrated near-contact hybrid orientation@contact — secondary channel
  (contact-derived per-subsession C, the attribution read of the 3-subj run);
- shape-test identity gap vs k (calibrated A, seed-0 pools): cross-subject
  minus within-subject binned error on shared distance-to-support bins;
  within baseline = per-subject LOTO, computed once.

Unmatched full-volume points (each single subject; pooled 4 = the LOSO
training) are reported alongside for continuity, never on the curve.

The go/no-go read (pre-registered in the research note): does the
volume-matched cross-person curve flatten toward the within-person LOTO
floor by k = 4, or is it still dropping ~linearly?

Run: python3 -m experiments.loso_ntrain_curve_5subj
Outputs: notes/fistbump_loso/ntrain_curve_5subj.json + ntrain_curve_5subj.png
"""
from __future__ import annotations

import itertools
import json
import zlib

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from eval.loo import run_cross_session
from eval.score import score_prediction_fullrot
from experiments.dataset_fistbump import load_fistbump, split_by_subject
from experiments.loso_fistbump_3subj import (make_cached_kmp_fn,
                                             make_hybrid_fn)
from experiments.loso_fistbump_calibrated import calibrate_set
from experiments.loso_fistbump import shape_points

OUT_JSON = "/home/eric/Devel/kmp/notes/fistbump_loso/ntrain_curve_5subj.json"
OUT_PNG = "/home/eric/Devel/kmp/notes/fistbump_loso/ntrain_curve_5subj.png"
N_MATCH = 13
SEEDS = (0, 1, 2)
C_BLUE, C_AQUA, C_RED, C_GRID = "#2a78d6", "#1baf7a", "#e34948", "#e8e8e4"


def stratified_indices(counts: dict[str, int], n: int, rng) -> dict[str, list]:
    """Per-subject index lists totalling ``n``, as even as possible across
    subjects; remainder subjects chosen by the rng."""
    subs = sorted(counts)
    base, extra = divmod(n, len(subs))
    quota = {s: base for s in subs}
    for s in rng.permutation(subs)[:extra]:
        quota[s] += 1
    for s in subs:                       # a small subject may not cover quota;
        give = quota[s] - counts[s]      # spill to the others (never happens
        if give > 0:                     # at N_MATCH=13 with counts >= 13)
            quota[s] = counts[s]
            spill = [o for o in subs if quota[o] < counts[o]]
            for o in itertools.islice(itertools.cycle(spill), give):
                quota[o] += 1
    return {s: list(rng.choice(counts[s], size=quota[s], replace=False))
            for s in subs}


def main():
    demos, meta = load_fistbump()
    by_raw = split_by_subject(demos, meta)
    cal_demos, _ = calibrate_set(demos, meta)
    by_cal = split_by_subject(cal_demos, meta)
    subjects = sorted(by_raw)
    print(f"subjects: { {s: len(d) for s, d in by_raw.items()} }  "
          f"N_MATCH={N_MATCH}")

    fnA = make_cached_kmp_fn("A")

    # within-subject LOTO baseline for the shape gap (calibrated A) — once
    d_w, e_w = [], []
    for s in subjects:
        ds = by_cal[s]
        for i in range(len(ds)):
            di, ei, _ = shape_points([d for j, d in enumerate(ds) if j != i],
                                     [ds[i]])
            d_w.append(di); e_w.append(ei)
    d_w, e_w = np.concatenate(d_w), np.concatenate(e_w)

    res = {"N_MATCH": N_MATCH, "seeds": list(SEEDS), "folds": {}}
    shape_by_k: dict[int, list] = {k: [] for k in (1, 2, 3, 4)}

    for test in subjects:
        others = [s for s in subjects if s != test]
        fold = {"unmatched": {}, "matched": {}}

        # unmatched reference points (full volume)
        for tr in others:
            agg = run_cross_session(by_raw[tr], by_raw[test], fnA,
                                    score_fn=score_prediction_fullrot,
                                    verbose=False)
            fold["unmatched"][f"1p:{tr}(n={len(by_raw[tr])})"] = [
                round(agg["pos_rmse_mm"], 1),
                round(agg["pos_endpoint_err_mm_mean"], 1)]
        pool4 = [d for s in others for d in by_raw[s]]
        agg = run_cross_session(pool4, by_raw[test], fnA,
                                score_fn=score_prediction_fullrot,
                                verbose=False)
        fold["unmatched"][f"4p:full(n={len(pool4)})"] = [
            round(agg["pos_rmse_mm"], 1),
            round(agg["pos_endpoint_err_mm_mean"], 1)]

        # matched curve: k = 1..4, all subsets, SEEDS
        for k in (1, 2, 3, 4):
            per_subset = []
            for subset in itertools.combinations(others, k):
                per_seed = []
                for seed in SEEDS:
                    rng = np.random.default_rng(
                        zlib.crc32(repr((test, subset, seed)).encode()))
                    idx = stratified_indices(
                        {s: len(by_raw[s]) for s in subset}, N_MATCH, rng)
                    tr_raw = [by_raw[s][i] for s in subset for i in idx[s]]
                    tr_cal = [by_cal[s][i] for s in subset for i in idx[s]]
                    agg = run_cross_session(
                        tr_raw, by_raw[test], fnA,
                        score_fn=score_prediction_fullrot, verbose=False)
                    hyb = make_hybrid_fn()      # fresh cache per pool
                    agg_h = run_cross_session(
                        tr_cal, by_cal[test], hyb,
                        score_fn=score_prediction_fullrot, verbose=False)
                    per_seed.append((agg["pos_rmse_mm"],
                                     agg["pos_endpoint_err_mm_mean"],
                                     agg_h["orient_deg_grasp_mean"]))
                    if seed == SEEDS[0]:        # shape points, calibrated A
                        dc, ec, _ = shape_points(tr_cal, by_cal[test])
                        shape_by_k[k].append((dc, ec))
                per_subset.append(np.mean(per_seed, axis=0))
                print(f"  test={test} k={k} {'+'.join(subset):32s} "
                      f"pos_rmse {per_subset[-1][0]:6.1f} mm  "
                      f"pos@c {per_subset[-1][1]:6.1f} mm  "
                      f"hyb orient@c {per_subset[-1][2]:5.1f}°")
            arr = np.array(per_subset)
            fold["matched"][f"k={k}"] = dict(
                n_subsets=len(arr),
                pos_rmse_mm=dict(mean=round(float(arr[:, 0].mean()), 1),
                                 min=round(float(arr[:, 0].min()), 1),
                                 max=round(float(arr[:, 0].max()), 1)),
                pos_contact_mm=dict(mean=round(float(arr[:, 1].mean()), 1),
                                    min=round(float(arr[:, 1].min()), 1),
                                    max=round(float(arr[:, 1].max()), 1)),
                hybrid_orient_deg=dict(mean=round(float(arr[:, 2].mean()), 2),
                                       min=round(float(arr[:, 2].min()), 2),
                                       max=round(float(arr[:, 2].max()), 2)))
        res["folds"][f"test={test}"] = fold

    # within-person LOTO floor (raw A, volume-matched: 12 ≈ N_MATCH-1 by LOTO)
    floor = {}
    for s in subjects:
        own = by_raw[s]
        rs = []
        rng = np.random.default_rng(7)
        for i in range(len(own)):
            tr = [d for j, d in enumerate(own) if j != i]
            if len(tr) > N_MATCH - 1:
                sel = rng.choice(len(tr), size=N_MATCH - 1, replace=False)
                tr = [tr[int(j)] for j in sel]
            agg = run_cross_session(tr, [own[i]], fnA,
                                    score_fn=score_prediction_fullrot,
                                    verbose=False)
            rs.append((agg["pos_rmse_mm"], agg["pos_endpoint_err_mm_mean"]))
        floor[s] = [round(float(np.mean([r[0] for r in rs])), 1),
                    round(float(np.mean([r[1] for r in rs])), 1)]
        print(f"  LOTO floor {s}: pos_rmse {floor[s][0]} mm  "
              f"pos@c {floor[s][1]} mm  (train matched to {N_MATCH - 1})")
    res["within_person_floor_matched"] = floor

    # shape identity gap vs k (shared bins from all queries)
    d_all = np.concatenate([np.concatenate([p[0] for p in ps])
                            for ps in shape_by_k.values() if ps] + [d_w])
    edges = np.quantile(d_all, np.linspace(0, 1, 8))
    gaps = {}
    for k, ps in shape_by_k.items():
        d_c = np.concatenate([p[0] for p in ps])
        e_c = np.concatenate([p[1] for p in ps])
        g = []
        for lo, hi in zip(edges[:-1], edges[1:]):
            mw = (d_w >= lo) & (d_w <= hi)
            mc = (d_c >= lo) & (d_c <= hi)
            if mw.sum() >= 20 and mc.sum() >= 20:
                g.append(float(e_c[mc].mean() - e_w[mw].mean()))
        gaps[f"k={k}"] = round(float(np.median(g)), 1)
        print(f"  shape identity gap k={k}: {np.median(g):+.1f} mm "
              f"({len(g)} bins)")
    res["identity_gap_vs_k_mm"] = gaps

    with open(OUT_JSON, "w") as f:
        json.dump(res, f, indent=1)

    # plot: per-fold matched curves + mean, floor band
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    ks = np.array([1, 2, 3, 4])
    for ci, (ax, key, lbl) in enumerate((
            (axes[0], "pos_rmse_mm", "pos RMSE (mm)"),
            (axes[1], "pos_contact_mm", "pos @contact (mm)"))):
        curves = []
        for test in subjects:
            f_ = res["folds"][f"test={test}"]["matched"]
            y = [f_[f"k={k}"][key]["mean"] for k in ks]
            curves.append(y)
            ax.plot(ks, y, "o-", color=C_AQUA, alpha=0.45, lw=1.1, ms=3.5)
        ax.plot(ks, np.mean(curves, axis=0), "o-", color=C_BLUE, lw=2.2,
                label="mean over folds")
        fl = [floor[s][ci] for s in subjects]
        ax.axhspan(min(fl), max(fl), color=C_RED, alpha=0.10,
                   label="within-person LOTO floor")
        ax.set_xticks(ks)
        ax.set_xlabel("training people (volume-matched, 13 demos)")
        ax.set_ylabel(lbl)
        ax.grid(color=C_GRID, lw=0.7); ax.set_axisbelow(True)
        ax.legend(frameon=False, fontsize=8)
    fig.suptitle("fist-bump LOSO error vs number of training people "
                 "(5 subjects)", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT_PNG, dpi=110)
    plt.close(fig)
    print(f"-> {OUT_JSON}, {OUT_PNG}")


if __name__ == "__main__":
    main()
