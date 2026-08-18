"""Is the k=2 plateau a five-body artifact?  Jackknife the CORPUS and rebuild.

Sibling of :mod:`experiments.d2_ntrain_curve`, which is **not modified** — every
number in section 89.2 stays reproducible.

Why this exists
----------------
Section 89.2 found the person curve flat after two training bodies, and section 89.5
immediately flagged that as the most over-readable number in the set: the curve
may be flat because **four of five subjects were never the stressor**, in which
case the plateau is a property of *this* five-body corpus rather than of the
method.  The obvious test is a sixth body.  **There is no sixth body** — the
corpus on disk is five, and a sixth is a recording session in the capture
workspace, not a re-run here.

The test that *is* available is a **jackknife on the corpus**: drop each body in
turn, rebuild the entire curve over the remaining four (LOSO within them,
k = 1..3), and ask two things:

* **Is the SHAPE stable?**  If every four-body sub-corpus also flattens by k = 2,
  the plateau is not carried by one subject and does not depend on which four
  bodies you happen to have.
* **How much of the LEVEL is one body?**  The sub-corpus that drops D2_05 is the
  curve *without the stressor*, which is the cleanest available measurement of
  section 89.5's claim that the plateau is flattered by four easy subjects.

This is the same discipline section 89.3 applied to the n = 5 rank correlations, moved
up a level: **at five bodies, check whether one body carries the result before
believing it.**

A SECOND, FREE CHECK — one-step-ahead extrapolation
----------------------------------------------------
The full curve already contains its own weak test: does k = 1..3 predict k = 4?
Reported alongside, with no new fits, because it costs nothing and it is the
question a reader asks first.  It is a *one-step* check and is not evidence about
k = 5 or beyond.

WHAT THIS STILL CANNOT DO
--------------------------
**It cannot show the curve stays flat at five, six or ten bodies.**  Every
sub-corpus here is *smaller* than the real one, so this bounds the plateau's
dependence on corpus composition **downward** and says nothing upward.  A
sub-corpus curve that flattens is consistent with a real plateau AND with a
plateau that would break at k = 5.  **The n = 6 prediction in section 89.5 stands
untested and requires a subject, not compute.**

Run::

    python3 -m experiments.d2_ntrain_curve_jackknife
"""

from __future__ import annotations

import os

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

from experiments.d2_ntrain_curve import (SUBJECTS, _within_fold_spread,
                                         fit_and_score, load_corpus)
from experiments.d2_prop_face import latch_reference

OUT = "notes/d2/ntrain_curve_jackknife.json"
CURVE = Path("notes/d2/ntrain_curve.json")
K_LEVELS = (1, 2, 3)

FROZEN = dict(
    status="EXPLORATORY — beyond W1-W7; frozen before the run",
    question=("is the k=2 plateau in section 89.2 a property of the METHOD or of THIS "
              "five-body corpus?"),
    design=("jackknife the corpus: drop each body, rebuild the full person "
            "curve over the remaining four (LOSO within them, k=1..3, natural "
            "arm), and compare shape and level across the five sub-corpora"),
    primary_metric="on_face_pct, KMP gated, latch reference, 0 mm dilation",
    shape_criterion=(
        "the plateau is SHAPE-STABLE if every sub-corpus curve's k=2 -> k=3 step "
        "is smaller than that sub-corpus's own WITHIN-FOLD spread at k=2. Drawn "
        "within fold for the reason given in section 89.2: the pooled spread is "
        "dominated by which body is tested, not which bodies train."),
    level_read=("the spread of the k=3 plateau LEVEL across the five "
                "sub-corpora, reported as a magnitude. The drop-D2_05 "
                "sub-corpus is called out separately — it is the curve without "
                "the stressor and prices section 89.5's claim directly."),
    extrapolation_check=("free, no new fits: fit the full corpus's k=1..3 "
                         "points and predict k=4; report the error against the "
                         "within-fold spread. ONE STEP ONLY — not evidence "
                         "about k=5+."),
    cannot=("every sub-corpus is SMALLER than the real one, so this bounds the "
            "plateau's dependence on composition DOWNWARD only. It cannot show "
            "the curve stays flat at 5, 6 or 10 bodies. The n=6 prediction "
            "requires a SUBJECT, not compute."),
    frozen_from_section_89_2=("same fit, same gate constant, same k-NN k, same "
                              "hold policy; only the corpus membership changes"),
)

_W: dict = {}


def _init_worker():
    _W["D"] = load_corpus()
    _W["r"] = dict(latch_reference()["ref"])


def _run_job(spec):
    dropped, held, k, combo, tr = spec
    D = _W["D"]
    te = np.where(D["subj"] == held)[0]
    res = fit_and_score(D, np.asarray(tr), te, _W["r"][held])
    res.update(dropped=dropped, held_out=held, k=k, train_subjects=list(combo))
    return res


def summarize_sub(draws, dropped) -> dict:
    sel_all = [d for d in draws if d["dropped"] == dropped]
    cells = {}
    for k in K_LEVELS:
        sel = sorted([d for d in sel_all if d["k"] == k],
                     key=lambda d: (d["held_out"], tuple(d["train_subjects"])))
        if not sel:
            continue
        v = np.array([d["kmp_gated"]["on_face_pct"] for d in sel])
        cells[str(k)] = dict(
            n_draws=len(sel), on_face_pct=float(v.mean()),
            on_face_sd_pooled=float(v.std()),
            rmse_approach_mm=float(np.mean(
                [d["kmp_gated"]["rmse_approach_mm"] for d in sel])),
            cov_median=float(np.mean([d["cov_median"] for d in sel])),
            per_held_out={s: float(np.mean(
                [d["kmp_gated"]["on_face_pct"] for d in sel
                 if d["held_out"] == s]))
                for s in SUBJECTS if s != dropped})
    # within-fold spread at k=2, the null the shape criterion is defined on
    per = []
    for s in [x for x in SUBJECTS if x != dropped]:
        vv = [d["kmp_gated"]["on_face_pct"] for d in sel_all
              if d["k"] == 2 and d["held_out"] == s]
        if len(vv) > 1:
            per.append(np.std(vv))
    wf = float(np.mean(per)) if per else float("nan")
    step = cells["3"]["on_face_pct"] - cells["2"]["on_face_pct"]
    return dict(
        cells=cells, k2_to_k3_step=float(step),
        within_fold_spread_at_k2=wf,
        step_over_spread=float(abs(step) / wf) if wf == wf and wf > 0 else None,
        shape_stable=bool(abs(step) < wf) if wf == wf else None,
        rise_k1_to_k3=float(cells["3"]["on_face_pct"] - cells["1"]["on_face_pct"]))


def extrapolation_check() -> dict:
    """Does the full corpus's k=1..3 predict its own k=4?  No new fits."""
    if not CURVE.exists():
        return dict(available=False)
    C = json.loads(CURVE.read_text())
    out = {}
    for arm in ("natural", "volume_matched"):
        c = C["curves"][arm]
        y = [c[str(k)]["kmp_gated.on_face_pct"] for k in (1, 2, 3)]
        obs = c["4"]["kmp_gated.on_face_pct"]
        # Two naive extrapolations, both stated rather than one chosen after
        # seeing the answer: continue the last step, and continue the mean step.
        pred_last = y[2] + (y[2] - y[1])
        pred_mean = y[2] + (y[2] - y[0]) / 2.0
        wf = _within_fold_spread(C["draws"], arm, 3, "kmp_gated",
                                 "on_face_pct")
        out[arm] = dict(
            k123=[round(v, 3) for v in y], observed_k4=round(obs, 3),
            predict_last_step=round(pred_last, 3),
            predict_mean_step=round(pred_mean, 3),
            err_last_step=round(obs - pred_last, 3),
            err_mean_step=round(obs - pred_mean, 3),
            within_fold_spread_at_k3=round(wf, 3),
            within_spread=bool(abs(obs - pred_last) < wf
                               and abs(obs - pred_mean) < wf))
    out["available"] = True
    out["scope"] = FROZEN["extrapolation_check"]
    return out


def run(nproc: int = 0) -> dict:
    t0 = time.time()
    nproc = nproc or max(1, min(8, (os.cpu_count() or 2) - 2))
    D = load_corpus()

    specs = []
    for dropped in SUBJECTS:
        pool = [s for s in SUBJECTS if s != dropped]
        for held in pool:
            others = [s for s in pool if s != held]
            for k in K_LEVELS:
                for combo in itertools.combinations(others, k):
                    tr = np.where(np.isin(D["subj"], combo))[0]
                    specs.append((dropped, held, k, combo, tr.tolist()))

    print(f"[jk] {len(specs)} fits on {nproc} workers", flush=True)
    del D
    draws = []
    with mp.get_context("spawn").Pool(nproc, initializer=_init_worker) as pool_:
        for j, res in enumerate(pool_.imap_unordered(_run_job, specs)):
            draws.append(res)
            if (j + 1) % 20 == 0 or j + 1 == len(specs):
                print(f"[jk] {j+1}/{len(specs)}  ({time.time()-t0:4.0f}s)",
                      flush=True)

    draws.sort(key=lambda d: (d["dropped"], d["held_out"], d["k"],
                              tuple(d["train_subjects"])))
    subs = {d: summarize_sub(draws, d) for d in SUBJECTS}

    lv = [subs[d]["cells"]["3"]["on_face_pct"] for d in SUBJECTS]
    out = dict(
        test="is the k=2 plateau a five-body artifact? — corpus jackknife",
        frozen=FROZEN, n_fits=len(specs), nproc=nproc,
        sub_corpora=subs,
        shape=dict(
            all_stable=all(subs[d]["shape_stable"] for d in SUBJECTS),
            step_over_spread={d: subs[d]["step_over_spread"] for d in SUBJECTS},
            verdict=FROZEN["shape_criterion"]),
        level=dict(
            k3_plateau={d: round(subs[d]["cells"]["3"]["on_face_pct"], 3)
                        for d in SUBJECTS},
            span_pts=round(max(lv) - min(lv), 3),
            without_the_stressor=dict(
                dropped="D2_05",
                plateau=round(subs["D2_05"]["cells"]["3"]["on_face_pct"], 3),
                rise_k1_to_k3=round(subs["D2_05"]["rise_k1_to_k3"], 3),
                note=("this is the curve WITHOUT the one failing body. If it is "
                      "both higher AND flatter than the others, section 89.5's claim "
                      "is priced: the pooled plateau is four easy subjects.")),
            read=FROZEN["level_read"]),
        extrapolation=extrapolation_check(),
        cannot=FROZEN["cannot"],
        runtime_s=round(time.time() - t0, 1),
        draws=draws)
    return out


def main() -> int:
    out = run()
    Path(OUT).write_text(json.dumps(out, indent=2))
    print(f"\nwrote {OUT}\n")
    print(f"  {'dropped':9s}{'k=1':>8}{'k=2':>8}{'k=3':>8}"
          f"{'rise':>8}{'step2-3':>9}{'wf sd':>8}{'ratio':>7}  shape")
    for d in SUBJECTS:
        b = out["sub_corpora"][d]
        c = b["cells"]
        print(f"  {d:9s}{c['1']['on_face_pct']:>8.1f}{c['2']['on_face_pct']:>8.1f}"
              f"{c['3']['on_face_pct']:>8.1f}{b['rise_k1_to_k3']:>+8.1f}"
              f"{b['k2_to_k3_step']:>+9.2f}{b['within_fold_spread_at_k2']:>8.2f}"
              f"{b['step_over_spread']:>7.2f}"
              f"  {'STABLE' if b['shape_stable'] else 'NOT STABLE'}")
    L = out["level"]
    print(f"\n  k=3 plateau across sub-corpora: span {L['span_pts']} pts "
          f"{L['k3_plateau']}")
    w = L["without_the_stressor"]
    print(f"  without the stressor (drop D2_05): plateau {w['plateau']} , "
          f"rise k1->k3 {w['rise_k1_to_k3']:+.2f}")
    E = out["extrapolation"]
    if E.get("available"):
        for arm in ("natural", "volume_matched"):
            e = E[arm]
            print(f"\n  one-step extrapolation, {arm}: k123={e['k123']} -> "
                  f"predict {e['predict_last_step']}/{e['predict_mean_step']}, "
                  f"observed {e['observed_k4']}  "
                  f"(err {e['err_last_step']:+.2f}/{e['err_mean_step']:+.2f} vs "
                  f"within-fold spread {e['within_fold_spread_at_k3']}) -> "
                  f"{'WITHIN' if e['within_spread'] else 'OUTSIDE'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
