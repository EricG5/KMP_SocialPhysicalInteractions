"""D2 person curve — how does cross-subject performance progress with more BODIES?

Beyond the seven declared work orders, so the **corpus-fatigue rule binds**: every
threshold and definition below is frozen into the output JSON *before* the run,
and the exploratory status travels with the numbers.

The question, and why LOSO alone cannot answer it
--------------------------------------------------
``notes/d2/loso.json`` answers *"what does an unseen body cost?"* — measured
against a volume-matched control at **one** training size (four bodies).  It does
not answer *"what would a fifth, sixth, tenth body buy?"*, which is the question
that decides whether recruiting subjects 6-10 is worth a week of sessions.

Track C ran this curve and it flattened at k = 2-3 while plateauing 1.5-2x above
the floor.  **That result does not transfer**: track C's controlled side was a
constant-output regressor (within-subject relative-pose R^2 ~ -0.03), so its curve
measured how fast a *constant* becomes learnable.  D2 is the first corpus where
the controlled side carries genuine variance, so the curve is being measured for
the first time on data where it can mean something.

THE CONFOUND THAT DEFINES THE DESIGN — two arms, not one
---------------------------------------------------------
k bodies also means 58k training takes.  A curve that rises with k measures
**diversity + volume together** and cannot separate them.  This is the recurring
failure mode catalogued in kmp_development.md section 77 — a number that looks
like a result until its null is drawn from the right place — so both nulls are
drawn explicitly:

* **``natural``** — train on all 58k takes from k bodies.  *What recruiting k
  people actually buys.*  This is the operational curve and the one that answers
  "should we book subjects 6-10".
* **``volume_matched``** — train on ``N_FIX`` takes total, balanced across the k
  bodies.  Take count is held constant, so the only thing that changes is **how
  many bodies those takes came from**.  *What DIVERSITY alone buys.*

Reading them together is the point.  If ``natural`` rises while
``volume_matched`` is flat, more subjects are buying data, not bodies — and the
cheaper purchase is more takes per subject.  If both rise, diversity is real.

THE REPRODUCTION GATE
----------------------
At ``k = 4`` the ``natural`` arm **is** the shipped LOSO fold — same training
pool, same test takes, same fit.  It must therefore reproduce
``notes/d2/prop_face.json`` (on-face %, latch reference, 0 mm dilation) and
``notes/d2/loso.json`` (approach RMSE) to numerical tolerance.  A curve whose
right-hand endpoint disagrees with the frozen tables is wrong regardless of how
plausible its shape is.  Pattern earned in section 88.

Frozen, not tuned
------------------
Input ``[sep, closing speed]``; hold subsampled; hyperparameters unchanged from
the D1 fit; gate constant 0.10 m/s; k-NN at k = 100.  Training pool is **all**
takes (as shipped), not the section 86 admitted pool — changing the QC pool and the
training size in the same experiment would make neither readable.

Run::

    python3 -m experiments.d2_ntrain_curve
"""

from __future__ import annotations

import os

# Set BEFORE numpy/scipy import: one BLAS thread per process.  A LOSO fold is
# ~40 s single-threaded and ~36 s on 16 threads (sys time ~= user time -- the
# runtime is thrashing, not computing), so the parallelism belongs at the JOB
# level, where 145 independent fits scale nearly linearly.
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import itertools
import json
import multiprocessing as mp
import sys
import time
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
from experiments.d2_prop_face import (FACE_CENTRE, GATE_C, KNN_K, SUBJECTS,
                                      eval_instant, face_margin,
                                      latch_reference, landing, marker_in_prop)
from experiments.dataset_d2 import load_d2
from experiments.features_d2 import featurize_take, subsample_hold
from kmp_core.reactive import fit_reactive_kmp

OUT = "notes/d2/ntrain_curve.json"
N_FIX = 58                 # volume-matched training size = one subject's worth
SEED = 20260818
ARMS = ("kmp_gated", "knn", "dist")
K_LEVELS = (1, 2, 3, 4)

# Draws per (held-out subject, k, arm).  Exhaustive over subject COMBINATIONS
# where there are several; repeated random subsamples where there is only one.
VM_REPEATS = {1: 1, 2: 1, 3: 1, 4: 4}

FROZEN = dict(
    status="EXPLORATORY — beyond W1-W7; thresholds frozen before the run",
    question=("does cross-subject performance saturate in the NUMBER OF BODIES, "
              "and is any rise diversity or merely training volume?"),
    primary_metric=("on_face_pct, latch reference, 0 mm dilation — the section 80/81 "
                    "contact headline"),
    secondary_metrics=["rmse_approach_mm", "frac_err", "cov_median",
                       "support_dist_median"],
    arms=list(ARMS),
    curves=dict(
        natural="train on all 58k takes from k bodies — what recruiting buys",
        volume_matched=(f"train on {N_FIX} takes balanced across k bodies — "
                        "what DIVERSITY buys, volume held constant")),
    reproduction_gate=("natural k=4 must reproduce prop_face.json (on-face %, "
                       "latch, 0 mm) and loso.json (rmse_approach) — it IS the "
                       "shipped LOSO fold"),
    saturation_read=(
        "REPORTED AS A SHAPE AND A MAGNITUDE, NOT A PASS/FAIL. An asymptote is "
        "claimed only if the k=3 -> k=4 step is smaller than the spread ACROSS "
        "DRAWS at k=3. With four bodies available to train on, the curve reaches "
        "k=4 and CANNOT observe an asymptote beyond it — an extrapolation past "
        "the measured range is not licensed by this corpus and must not be "
        "written as one."),
    n_bodies_caveat=("k is capped at 4 because LOSO holds one of five out. The "
                     "curve constrains the shape up to four bodies and is silent "
                     "past it."),
    frozen_from_W5=dict(input="[sep, closing speed]", hold="subsampled",
                        hyperparameters="D1 fit", gate_mps=GATE_C, knn_k=KNN_K),
    training_pool=("ALL takes, as shipped — NOT the section 86 admitted pool; two "
                   "changes at once would make neither readable"),
)


# --------------------------------------------------------------------------
def load_corpus():
    """Load every subject once.  Everything downstream indexes into these."""
    D = dict(demos_tr=[], demos_ex=[], demos_sc=[], feats=[], meta=[],
             segs_sc=[], subj=[])
    for s in SUBJECTS:
        segs, meta = load_d2(s)
        for sg, m in zip(segs, meta):
            f = featurize_take(sg, m)
            D["demos_ex"].append(demo16(f))
            D["demos_tr"].append(demo16(f)[:, subsample_hold(f)[0]])
            D["demos_sc"].append(demo16(f, m, contact_inclusive=True))
            D["segs_sc"].append(A.scoring_seg(sg, m))
            D["feats"].append(f)
            D["meta"].append(m)
            D["subj"].append(s)
    D["subj"] = np.array(D["subj"])
    return D


def fit_and_score(D, tr_idx, te_idx, r_ref):
    """One fit on ``tr_idx``; score every arm on ``te_idx``.

    Both grids in one pass: the contact-EXCLUSIVE ``::SUB`` grid that
    ``eval.d1_metrics`` scores, and the contact-INCLUSIVE ``sc_index`` grid the
    prop-face landing test needs.
    """
    tr_demos = [D["demos_tr"][i] for i in tr_idx]
    kmp, _ = fit_reactive_kmp(tr_demos, in_sep_close, _tgt, with_var=True,
                              **KMP_KW)
    X = np.hstack([in_sep_close(d) for d in tr_demos]).T
    Y = np.hstack([_tgt(d) for d in tr_demos]).T
    tree = cKDTree(X)

    rows_w = {a: [] for a in ARMS}
    cov, dsup, face = [], [], {a: [] for a in ARMS}

    for i in te_idx:
        f, m, sc = D["feats"][i], D["meta"][i], D["segs_sc"][i]
        p0, R_base = f["p0"], f["R_base"]

        # ---- windowed grid ------------------------------------------------
        s_w = in_sep_close(D["demos_ex"][i])[:, ::SUB]
        mu, var = [], []
        for k in range(s_w.shape[1]):
            u, S = kmp.predict_mean_var(s_w[:, k])
            mu.append(u)
            var.append(float(np.trace(S)))
        pred_w = np.array(mu).T
        true_w = D["demos_ex"][i][0:3, ::SUB]
        t_w = f["t_rel"][::SUB]
        close_w = f["closing_mps"][::SUB]
        cmp_w = comparators(tr_demos, D["demos_ex"][i], true_w.shape[1])
        disp_w = dict(
            kmp_gated=apply_variant(pred_w, close_w, "gate", GATE_C),
            knn=Y[tree.query(s_w.T, k=KNN_K)[1]].mean(axis=1).T,
            dist=cmp_w["dist"])
        for a in ARMS:
            rows_w[a].append(M.score(disp_w[a], true_w, t_w))
        cov.append(float(np.median(var)))
        dsup.append(float(np.median(tree.query(s_w.T, k=1)[0])))

        # ---- arrival grid -> prop-face landing -----------------------------
        idx = sc_index(len(sc["t"]))
        p_fist = np.asarray(sc["p_obs"], float)[idx]
        q_demo = np.asarray(sc["q_ctrl"], float)[idx]
        s_a = in_sep_close(D["demos_sc"][i])[:, idx]
        pred_a = np.array([kmp.predict_mean(s_a[:, k])
                           for k in range(s_a.shape[1])]).T
        close_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
        cmp_a = comparators(tr_demos, D["demos_sc"][i], len(idx), idx=idx)
        disp_a = dict(
            kmp_gated=apply_variant(pred_a, close_a, "gate", GATE_C),
            knn=Y[tree.query(s_a.T, k=KNN_K)[1]].mean(axis=1).T,
            dist=cmp_a["dist"])
        for a in ARMS:
            r = marker_in_prop(p_fist, to_base(disp_a[a], p0, R_base), q_demo)
            xy, gap = landing(r, r_ref)
            k_ev, reached = eval_instant(gap)
            face[a].append(dict(reached=bool(reached),
                                margin=float(face_margin(xy[k_ev][None])[0]),
                                vert=float(xy[k_ev, 0] - FACE_CENTRE[0]),
                                lat=float(xy[k_ev, 1] - FACE_CENTRE[1])))

    out = {}
    for a in ARMS:
        agg = M.aggregate(rows_w[a])
        mg = np.array([x["margin"] for x in face[a]])
        out[a] = dict(
            on_face_pct=float(100.0 * np.mean(mg >= 0)),
            reach_pct=float(100.0 * np.mean([x["reached"] for x in face[a]])),
            miss_vert_pct=float(100.0 * np.mean(
                [(x["margin"] < 0) and (abs(x["vert"]) > 25.0)
                 for x in face[a]])),
            rmse_approach_mm=float(agg["rmse_approach_mm"]),
            frac_err=float(agg["frac_err_approach"]))
    out["cov_median"] = float(np.median(cov))
    out["support_dist_median"] = float(np.median(dsup))
    out["n_train_takes"] = int(len(tr_idx))
    return out


def demo_reference(D, r_refs):
    """The demonstration's own on-face rate — not fitted, so k-invariant."""
    per = {}
    for s in SUBJECTS:
        mg = []
        for i in np.where(D["subj"] == s)[0]:
            sc = D["segs_sc"][i]
            idx = sc_index(len(sc["t"]))
            r = marker_in_prop(np.asarray(sc["p_obs"], float)[idx],
                               np.asarray(sc["p_ctrl"], float)[idx],
                               np.asarray(sc["q_ctrl"], float)[idx])
            xy, gap = landing(r, r_refs[s])
            k_ev, _ = eval_instant(gap)
            mg.append(float(face_margin(xy[k_ev][None])[0]))
        per[s] = float(100.0 * np.mean(np.array(mg) >= 0))
    return dict(per_subject=per,
                pooled=float(np.mean(list(per.values()))),
                note=("the demonstration is NOT fitted, so this is a horizontal "
                      "line on the curve — the control that prices the test"))


# --------------------------------------------------------------------------
def balanced_subsample(D, subs, n_fix, rng):
    """``n_fix`` take indices, spread as evenly as possible across ``subs``."""
    per = [n_fix // len(subs)] * len(subs)
    for j in range(n_fix - sum(per)):
        per[j] += 1
    out = []
    for s, want in zip(subs, per):
        pool = np.where(D["subj"] == s)[0]
        out.append(rng.choice(pool, size=min(want, len(pool)), replace=False))
    return np.concatenate(out)


_W: dict = {}


def _init_worker():
    """Load the corpus once per worker process, not once per fit."""
    _W["D"] = load_corpus()
    _W["r"] = dict(latch_reference()["ref"])


def _run_job(spec):
    """One fit.  ``tr`` is drawn in the PARENT so the volume-matched subsample is
    reproducible from SEED regardless of how the pool schedules the work."""
    arm, s, k, combo, rep, tr = spec
    D = _W["D"]
    te = np.where(D["subj"] == s)[0]
    res = fit_and_score(D, np.asarray(tr), te, _W["r"][s])
    res.update(curve=arm, held_out=s, k=k, train_subjects=list(combo), rep=rep)
    return res


def run(nproc: int = 0) -> dict:
    t_start = time.time()
    nproc = nproc or max(1, min(8, (os.cpu_count() or 2) - 2))
    D = load_corpus()
    latch = latch_reference()
    r_refs = {s: latch["ref"][s] for s in SUBJECTS}
    rng = np.random.default_rng(SEED)

    out = dict(test="D2 person curve — performance vs number of training BODIES",
               frozen=FROZEN, demo_reference=demo_reference(D, r_refs),
               draws=[], n_fits=0)

    jobs = []
    for s in SUBJECTS:
        others = [o for o in SUBJECTS if o != s]
        for k in K_LEVELS:
            for combo in itertools.combinations(others, k):
                jobs.append(("natural", s, k, combo, 0))
            n_rep = VM_REPEATS[k] if len(list(
                itertools.combinations(others, k))) == 1 else 1
            if k > 1:                      # k=1 volume-matched == k=1 natural
                for combo in itertools.combinations(others, k):
                    for rep in range(n_rep):
                        jobs.append(("volume_matched", s, k, combo, rep))

    specs = []
    for arm, s, k, combo, rep in jobs:
        tr = (np.where(np.isin(D["subj"], combo))[0] if arm == "natural"
              else balanced_subsample(D, combo, N_FIX, rng))
        specs.append((arm, s, k, combo, rep, tr.tolist()))

    print(f"[ntrain] {len(specs)} fits queued on {nproc} workers", flush=True)
    del D                                   # each worker loads its own copy
    with mp.get_context("spawn").Pool(nproc, initializer=_init_worker) as pool:
        for j, res in enumerate(pool.imap_unordered(_run_job, specs)):
            out["draws"].append(res)
            if res["curve"] == "natural" and res["k"] == 1:
                out["draws"].append({**res, "curve": "volume_matched"})
            print(f"[ntrain] {j+1}/{len(specs)}  {res['curve']:14s} "
                  f"hold={res['held_out']} k={res['k']} "
                  f"{'+'.join(c[-2:] for c in res['train_subjects']):12s} "
                  f"onface={res['kmp_gated']['on_face_pct']:5.1f} "
                  f"rmse={res['kmp_gated']['rmse_approach_mm']:5.1f} "
                  f"({time.time()-t_start:5.0f}s)", flush=True)

    out["n_fits"] = len(specs)
    out["nproc"] = nproc
    out["curves"] = summarize(out["draws"])
    out["saturation"] = saturation(out["curves"], out["draws"])
    out["gate"] = reproduction_gate(out["curves"])
    out["runtime_s"] = round(time.time() - t_start, 1)
    return out


def summarize(draws) -> dict:
    """Pool draws to (curve, k) cells.  Spread across draws is the read."""
    res = {}
    for curve in ("natural", "volume_matched"):
        res[curve] = {}
        for k in K_LEVELS:
            sel = [d for d in draws if d["curve"] == curve and d["k"] == k]
            if not sel:
                continue
            # Sorted so the aggregation order does not depend on which worker
            # finished first: `imap_unordered` returns in completion order, and
            # np.mean over a differently-ordered list differs at ~1e-14. The
            # numbers are the same either way; a byte-reproducible artifact is
            # worth the one line.
            sel.sort(key=lambda d: (d["held_out"], tuple(d["train_subjects"]),
                                    d["rep"]))
            cell = dict(n_draws=len(sel),
                        n_train_takes=int(np.median(
                            [d["n_train_takes"] for d in sel])))
            for a in ARMS:
                for met in ("on_face_pct", "rmse_approach_mm", "frac_err",
                            "reach_pct"):
                    v = np.array([d[a][met] for d in sel])
                    cell[f"{a}.{met}"] = float(np.mean(v))
                    cell[f"{a}.{met}.sd"] = float(np.std(v))
            for met in ("cov_median", "support_dist_median"):
                v = np.array([d[met] for d in sel])
                cell[met] = float(np.mean(v))
                cell[f"{met}.sd"] = float(np.std(v))
            # The sd above pools two different things: which bodies TRAIN, and
            # which body is HELD OUT.  They are not the same quantity and the
            # second is much the larger, so it is broken out rather than left
            # inside one number.
            cell["per_held_out"] = {
                s: float(np.mean([d["kmp_gated"]["on_face_pct"] for d in sel
                                  if d["held_out"] == s])) for s in SUBJECTS}
            res[curve][str(k)] = cell
    return res


def _within_fold_spread(draws, curve, k, met_arm, met) -> float:
    """Spread across TRAINING COMBINATIONS, with the held-out body fixed.

    The pooled sd conflates two things and is dominated by the wrong one: at any
    k, most of the variance across draws is *which body is being tested*
    (D2_05 sits ~25 points below the rest at every k), not *which bodies train*.
    But the question "does one more body help?" is asked with the test body
    fixed, so the null has to be drawn with it fixed too.  section 77's pattern
    again -- the formula was never wrong, the null was drawn from the wrong place.
    """
    per = []
    for s in SUBJECTS:
        v = [d[met_arm][met] if met_arm else d[met]
             for d in draws if d["curve"] == curve and d["k"] == k
             and d["held_out"] == s]
        if len(v) > 1:
            per.append(np.std(v))
    return float(np.mean(per)) if per else float("nan")


def saturation(curves, draws=None) -> dict:
    """Apply the frozen saturation read.  A shape and a magnitude, not a verdict.

    The bar was frozen before the run: an asymptote is claimed only if the
    k=3 -> k=4 step is smaller than the spread ACROSS DRAWS at k=3.
    """
    out = {}
    for curve, cells in curves.items():
        if "3" not in cells or "4" not in cells:
            continue
        blk = {}
        for met, better_is in (("kmp_gated.on_face_pct", "higher"),
                               ("kmp_gated.rmse_approach_mm", "lower"),
                               ("cov_median", "lower")):
            spread = cells["3"][f"{met}.sd"]     # pooled across all draws
            step = cells["4"][met] - cells["3"][met]
            wf = float("nan")
            if draws is not None:
                arm, _, sub = met.partition(".")
                wf = _within_fold_spread(draws, curve, 3,
                                         arm if sub else None, sub or met)
            seq = [cells[str(kk)][met] for kk in K_LEVELS if str(kk) in cells]
            dif = np.diff(seq)
            mono = bool(np.all(dif <= 1e-9) or np.all(dif >= -1e-9))
            blk[met] = dict(
                k1=round(cells["1"][met], 4), k4=round(cells["4"][met], 4),
                total_change=round(cells["4"][met] - cells["1"][met], 4),
                step_3_to_4=round(step, 4),
                spread_at_k3_pooled=round(spread, 4),
                spread_at_k3_within_fold=round(wf, 4),
                step_over_spread_within_fold=(round(abs(step) / wf, 3)
                                              if wf == wf and wf > 0 else None),
                monotone_in_k=mono, better_is=better_is,
                saturated_by_frozen_bar=bool(abs(step) < spread))
        # Per-held-out saturation: a pooled flat curve can hide one body that
        # never improves, which is a different fact and the more useful one.
        blk["per_held_out_on_face"] = {
            s: dict(k1=round(cells["1"]["per_held_out"][s], 2),
                    k4=round(cells["4"]["per_held_out"][s], 2),
                    gain=round(cells["4"]["per_held_out"][s]
                               - cells["1"]["per_held_out"][s], 2))
            for s in SUBJECTS}
        out[curve] = blk
    out["rule"] = FROZEN["saturation_read"]
    out["diversity_vs_volume"] = dict(
        note=("natural k=4 (232 takes, 4 bodies) MINUS volume_matched k=4 "
              "(58 takes, 4 bodies) is what 4x the TAKES buys once the bodies "
              "are already there. volume_matched k=4 MINUS k=1 (58 takes, 1 "
              "body) is what the BODIES buy at constant take count."),
        takes_buy={m: round(curves["natural"]["4"][m]
                            - curves["volume_matched"]["4"][m], 4)
                   for m in ("kmp_gated.on_face_pct",
                             "kmp_gated.rmse_approach_mm", "cov_median")},
        bodies_buy={m: round(curves["volume_matched"]["4"][m]
                             - curves["volume_matched"]["1"][m], 4)
                    for m in ("kmp_gated.on_face_pct",
                              "kmp_gated.rmse_approach_mm", "cov_median")})
    return out


def reproduction_gate(curves) -> dict:
    """natural k=4 IS the shipped LOSO fold — it must reproduce the tables."""
    g = dict(rule=FROZEN["reproduction_gate"], checks=[])
    got = curves["natural"].get("4")
    if got is None:
        return {**g, "passed": False, "note": "k=4 cell missing"}

    pf = Path("notes/d2/prop_face.json")
    lo = Path("notes/d2/loso.json")
    if pf.exists():
        P = json.loads(pf.read_text())
        want = _dig_on_face(P)
        for arm, key in (("kmp_gated", "kmp gated"), ("knn", f"knn k={KNN_K}"),
                         ("dist", "dist")):
            if key in want:
                d = abs(got[f"{arm}.on_face_pct"] - want[key])
                g["checks"].append(dict(metric=f"on_face_pct[{arm}]",
                                        shipped=round(want[key], 3),
                                        here=round(got[f"{arm}.on_face_pct"], 3),
                                        delta=round(d, 4), ok=bool(d < 0.35)))
    if lo.exists():
        L = json.loads(lo.read_text())
        ship = float(np.mean([L["folds"][s]["windowed"]["rmse_approach_mm"]
                              for s in SUBJECTS]))
        d = abs(got["kmp_gated.rmse_approach_mm"] - ship)
        g["checks"].append(dict(
            metric="rmse_approach_mm[kmp]", shipped=round(ship, 3),
            here=round(got["kmp_gated.rmse_approach_mm"], 3),
            delta=round(d, 4), ok=bool(d < 1.0),
            note=("loso.json's KMP arm is UNGATED; the gate leaves approach RMSE "
                  "unchanged to the digit (section 57), so a sub-mm delta is the "
                  "expected agreement, not a loose bar")))
    g["passed"] = bool(g["checks"]) and all(c["ok"] for c in g["checks"])
    return g


def _dig_on_face(P) -> dict:
    """Pull the latch / 0 mm-dilation on-face % per arm out of prop_face.json."""
    return {a: float(v["on_face_pct"])
            for a, v in P["results"]["latch/dilate_0mm"]["arms"].items()}


def main() -> int:
    out = run()
    Path(OUT).write_text(json.dumps(out, indent=2))
    print(f"\nwrote {OUT}")
    for curve in ("natural", "volume_matched"):
        print(f"\n{curve}")
        print(f"  {'k':>2} {'takes':>6} {'on-face%':>9} {'sd':>5} "
              f"{'rmse':>6} {'cov':>8}")
        for k in K_LEVELS:
            c = out["curves"][curve].get(str(k))
            if not c:
                continue
            print(f"  {k:>2} {c['n_train_takes']:>6} "
                  f"{c['kmp_gated.on_face_pct']:>9.1f} "
                  f"{c['kmp_gated.on_face_pct.sd']:>5.1f} "
                  f"{c['kmp_gated.rmse_approach_mm']:>6.1f} "
                  f"{c['cov_median']:>8.4f}")
    g = out["gate"]
    print(f"\nreproduction gate: {'PASS' if g['passed'] else 'FAIL'}")
    for c in g["checks"]:
        print(f"  {'ok ' if c['ok'] else 'BAD'} {c['metric']:26s} "
              f"shipped={c['shipped']:8.3f} here={c['here']:8.3f} "
              f"d={c['delta']:.4f}")
    return 0 if g["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
