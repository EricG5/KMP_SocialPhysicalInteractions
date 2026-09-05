#!/usr/bin/env python3
"""D3 — is a MATCHED low-pass an acceptable treatment for jerk? (Eric, 2026-09-05)

⚑ **THE QUESTION AND THE CORRECTION IT NEEDS FIRST.**  The proposal was to smooth
the demonstration, on the grounds that the CA is **backdriven** and so its signal
may be noisy.  ⛔ **Backdriven is not the same as noisy.**  The CA is the robot and
its EE comes from **analytic FK** (sub-mm step noise; the standing rule is *smooth
the HAND, never the EE*).  The demonstration's jerk is therefore **real motion** --
the operator's tremor physically moved the arm -- not sensor noise.

⚑ **AND THE BIAS RUNS OPPOSITE TO INTUITION.**  Smoothing the demonstration LOWERS
its jerk, so the model/demo ratio RISES and the model looks WORSE.  Smoothing the
reference is a *conservative* move, not a flattering one.

**THREE RULES, FROZEN, that this experiment obeys.**

1. ⚑ **§91 -- a suppression rule applied to one arm must be applied to EVERY arm
   before any column is read.**  The filter here is applied identically to the
   demonstration and to every model arm.  Smoothing only the reference
   MANUFACTURES the gap.
2. ⛔ **Filtering the MODEL's output is simulating the controller**, which is what
   the hardware check must MEASURE, not assume (§71: *a heavily filtered
   controller passes a jerk plot by DISCARDING the command*).  ⚑ So this
   experiment is scoped as a **spectral decomposition of the existing signals**,
   NOT as a proposal to ship filtered commands.
3. ⚠ §115.1 -- a third-derivative statistic is meaningless without its rate, so
   every cutoff is reported at **both 60 and 240 Hz**.

**THE DECISIVE STATISTIC IS THE ORDER FLOOR, NOT THE VALUE.**  §128.9 measured
`jerk240`'s training-order floor at **1970.6 median / 3076.7 max**: re-ordering the
training set alone moves the 240 Hz band by ~2000, so that band is
**fit-dependent content, not task motion**.  ⚑ **If a matched filter collapses that
floor, `jerk240` becomes usable and the 240 Hz gap is real.  If it does not, jerk
is a 60 Hz-only statistic** and §115.1's *report both rates* narrows to *state the
rate, report one*.

⚑ **THE FIT IS UNCHANGED BY THE FILTER**, so every cutoff is computed inside ONE
pass of the same 48 fits -- the sweep costs one run, not four.

⛔ **PRE-REGISTERED, and no cutoff is chosen from the answer.**  The sweep is
anchored physiologically: **physiological tremor sits at 8-12 Hz** and the bump's
own reach-and-contact dynamics are well below it, so cutoffs bracket that band
from both sides.  **Report the FRONTIER; do not adopt the best cell.**
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.signal import butter, filtfilt
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import eval.d1_arrival as A                                          # noqa: E402
from experiments.d1_arrival import to_base                           # noqa: E402
from experiments.d1_kmp import SUB, _tgt                             # noqa: E402
from experiments.d2_deadband import apply_variant                    # noqa: E402
from experiments.d2_deployment_readiness import jerk_rms             # noqa: E402
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close          # noqa: E402
from experiments.d2_kmp import correspondence_gmr_reference as _corr_ref  # noqa: E402
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_loso import GATE_C, KNN_K                        # noqa: E402
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import (featurize_take, onsets,         # noqa: E402
                                     subsample_hold)
from kmp_core.reactive import fit_reactive_kmp                       # noqa: E402

assert KMP_KW["ref_builder"] is _corr_ref, "default builder changed (§127.12)"

OUT = "notes/d3/jerk_filter.json"
N_SHUFFLE = 5
SEED = 20260905
# ⛔ PRE-REGISTERED, bracketing physiological tremor (8-12 Hz) from both sides.
CUTOFFS_HZ = (None, 20.0, 12.0, 8.0, 5.0)
ARMS = ("demo", "kmp_gated", f"knn_k{KNN_K}", "hold")


def _lp(traj, t, fc):
    """Zero-phase Butterworth low-pass on a (3,T) trajectory.

    ⚑ `filtfilt` (zero-phase) deliberately: a causal filter would introduce lag,
    and lag is the very quantity `along_mm` measures — a phase-shifting filter
    would contaminate one metric while treating another."""
    if fc is None or traj.shape[1] < 16:
        return traj
    dt = float(np.median(np.diff(t)))
    if not np.isfinite(dt) or dt <= 0:
        return traj
    nyq = 0.5 / dt
    if fc >= nyq * 0.95:                 # cutoff at/above Nyquist: no-op, flagged
        return traj
    b, a = butter(4, fc / nyq, btype="low")
    return filtfilt(b, a, traj, axis=1)


def _fold(demos_tr, demos_ex, feats, meta, tr, te, shuffle_seed=None):
    tr = list(tr)
    if shuffle_seed is not None:
        np.random.default_rng(shuffle_seed).shuffle(tr)
    tr_demos = [demos_tr[i] for i in tr]
    kmp, _ = fit_reactive_kmp(tr_demos, in_sep_close, _tgt, with_var=False,
                              **KMP_KW)
    X = np.hstack([in_sep_close(d) for d in tr_demos]).T
    Y = np.hstack([_tgt(d) for d in tr_demos]).T
    tree = cKDTree(X)

    acc = {fc: {a: {"j60": [], "j240": []} for a in ARMS} for fc in CUTOFFS_HZ}
    for i in te:
        f = feats[i]
        t_f = f["t_rel"]
        t_w = t_f[::SUB]
        j0f = min(onsets(f)["ca_launch_idx"], max(len(t_f) - 1, 0))
        j0 = min(onsets(f)["ca_launch_idx"] // SUB, max(len(t_w) - 1, 0))

        s_f = in_sep_close(demos_ex[i])
        pf = np.array([kmp.predict_mean(s_f[:, k])
                       for k in range(s_f.shape[1])]).T
        kmp_f = apply_variant(pf, f["closing_mps"][:pf.shape[1]], "gate", GATE_C)
        knn_f = Y[tree.query(s_f.T, k=KNN_K)[1]].mean(axis=1).T
        paths = {"demo": demos_ex[i][0:3, :],
                 "kmp_gated": kmp_f,
                 f"knn_k{KNN_K}": knn_f,
                 "hold": np.zeros_like(kmp_f)}

        for fc in CUTOFFS_HZ:
            for a, P in paths.items():
                Pf = _lp(np.asarray(P, float), t_f, fc)
                Pw = Pf[:, ::SUB]
                acc[fc][a]["j240"].append(
                    jerk_rms(Pf[:, j0f:], t_f[j0f:])
                    if (len(t_f) - j0f) >= 8 else np.nan)
                acc[fc][a]["j60"].append(
                    jerk_rms(Pw[:, j0:], t_w[j0:])
                    if (len(t_w) - j0) >= 8 else np.nan)
    return {fc: {a: {k: float(np.nanmedian(v)) if len(v) else np.nan
                     for k, v in d.items()}
                 for a, d in arms.items()} for fc, arms in acc.items()}


def main() -> int:
    subs = subjects()
    demos_tr, demos_ex, feats, meta, subj = [], [], [], [], []
    for s in subs:
        segs, m_ = load_d3(s)
        f_ = [featurize_take(sg, m) for sg, m in zip(segs, m_)]
        for k, (sg, m) in enumerate(zip(segs, m_)):
            demos_ex.append(demo16(f_[k]))
            demos_tr.append(demo16(f_[k])[:, subsample_hold(f_[k])[0]])
            feats.append(f_[k]); meta.append(m); subj.append(s)
    subj = np.array(subj)
    S = sets(meta); TR, TE = set(S["train"]), set(S["score"])

    per_fold = {}
    for s in subs:
        te = np.array([i for i in np.where(subj == s)[0]
                       if i in TE and meta[i]["cell"] != "A"])
        tr = np.array([i for i in np.where(subj != s)[0] if i in TR])
        runs = [_fold(demos_tr, demos_ex, feats, meta, tr, te)] + \
               [_fold(demos_tr, demos_ex, feats, meta, tr, te, SEED + i)
                for i in range(N_SHUFFLE)]
        per_fold[s] = runs
        print(f"  {s}: {len(te)} takes", flush=True)

    out = {}
    for fc in CUTOFFS_HZ:
        key = "none" if fc is None else f"{fc:g}Hz"
        vals, floors = {}, {}
        for a in ARMS:
            for band in ("j60", "j240"):
                loader = [per_fold[s][0][fc][a][band] for s in subs]
                vals.setdefault(a, {})[band] = round(
                    float(np.nanmedian(loader)), 2)
                spreads = [np.nanmax([r[fc][a][band] for r in per_fold[s]])
                           - np.nanmin([r[fc][a][band] for r in per_fold[s]])
                           for s in subs]
                floors.setdefault(a, {})[band] = dict(
                    median=round(float(np.nanmedian(spreads)), 2),
                    max=round(float(np.nanmax(spreads)), 2))
        d = vals["demo"]
        out[key] = dict(
            median_jerk=vals, order_floor=floors,
            ratio_to_demo={a: {b: (round(vals[a][b] / d[b], 2)
                                   if d[b] else None) for b in ("j60", "j240")}
                           for a in ARMS if a != "demo"},
            usable_240hz=bool(
                floors["kmp_gated"]["j240"]["max"]
                < abs(vals["kmp_gated"]["j240"] - d["j240"])),
            usable_60hz=bool(
                floors["kmp_gated"]["j60"]["max"]
                < abs(vals["kmp_gated"]["j60"] - d["j60"])))

    doc = dict(
        test="matched low-pass: is smoothing an acceptable treatment for jerk?",
        status="FULL CORPUS — 8 of 8 subjects",
        frozen=dict(
            cutoffs_hz=[c if c else "none" for c in CUTOFFS_HZ],
            cutoff_rationale="brackets physiological tremor (8-12 Hz) from both "
                             "sides; NOT chosen from the answer",
            filter="4th-order Butterworth, ZERO-PHASE (filtfilt) — a causal "
                   "filter would add lag, and lag is what along_mm measures",
            applied_to="EVERY arm identically, demonstration included (§91)",
            n_shuffles=N_SHUFFLE, seed=SEED,
            decisive_statistic="the ORDER FLOOR, not the value: jerk240's floor "
                               "is 1970.6/3076.7 unfiltered (§128.9)",
            scope="a spectral DECOMPOSITION of existing signals, NOT a proposal "
                  "to ship filtered commands (§71: COMMANDED vs EXECUTED)",
            report="the FRONTIER; do not adopt the best cell"),
        by_cutoff=out)
    Path(OUT).write_text(json.dumps(doc, indent=1, default=str))

    print(f"\n{'cutoff':>8} {'demo j60':>9}{'kmp j60':>9}{'flr60':>9}"
          f"{'demo j240':>11}{'kmp j240':>10}{'flr240':>10}  240Hz usable?")
    for key, v in out.items():
        m, fl = v["median_jerk"], v["order_floor"]
        print(f"{key:>8} {m['demo']['j60']:>9.1f}{m['kmp_gated']['j60']:>9.1f}"
              f"{fl['kmp_gated']['j60']['max']:>9.1f}"
              f"{m['demo']['j240']:>11.1f}{m['kmp_gated']['j240']:>10.1f}"
              f"{fl['kmp_gated']['j240']['max']:>10.1f}"
              f"   {'YES' if v['usable_240hz'] else 'no'}")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
