"""W9 — SCORE THE k-NN THROUGH THE §57 GATE, and settle the smoothness arm.

**Sibling of :mod:`experiments.d2_knn_full` and
:mod:`experiments.d2_deployment_readiness`; neither is modified.**

The asymmetry this closes
-------------------------
§75 corrected §69 by scoring the **gated** KMP — and left the k-NN **ungated**.
The §57 gate reads only the **input** closing speed and never touches the model's
output, so it wraps a k-NN, a lookup table or a GP identically.  **The comparison
therefore scores one arm in its deployment configuration and the other in a
configuration nobody would deploy** — which is §75's own rule ("score the
configuration you intend to deploy") applied in one direction only.

That is the first thing a reviewer will say, and it is a post-hoc mask on cached
predictions, not a refit.

PRE-REGISTERED — including the uncomfortable outcome
-----------------------------------------------------
Written into the output JSON before the run.  ⚑ **If gating takes the k-NN's
creep to ~0 and its launch error to ~−33 ms, then the KMP's only behavioural win
outside smoothness is WITHDRAWN, and the estimator case rests on smoothness plus
covariance alone.**  That is still a coherent case (§76 rank 3) and it is the one
to write.  **Run it and take the answer.**

The ungated table already points that way — ``knn k=100`` sits at creep 1.92 mm
and launch −33.3 ms *before* any gating, which is where the *gated* KMP lands —
so the prediction is made with the outcome in plain view.  It is recorded as a
prediction anyway, because the alternative is deciding what counts as a result
after seeing it.

PART B — the smoothness arm, which is separately unsafe as it stands
---------------------------------------------------------------------
The jerk ratio is **monotone in k** (×27.5 at k=20, ×14.7 at k=100, **×7.1 at
k=500**) while **k=500 has the best approach RMSE of any arm (20.8 mm)**.
Scoring smoothness at k=100 and accuracy at k=500 lets the competitor be
represented by whichever setting is weaker on the axis in question — which is not
a comparison, it is a choice made twice in one direction.

So: **a jerk-vs-accuracy Pareto over k, with the KMP as a single point on it.**
If the KMP sits on the frontier the smoothness claim is far stronger than it
currently reads; **if k=500 dominates it, the claim reduces to "we picked a good
bandwidth" and must be written that way.**

TWO GATES, because this runs off cached and re-derived quantities
------------------------------------------------------------------
* **Part A** recomputes the **ungated** creep / launch / late from the frozen
  prediction cache and requires them to reproduce ``knn_full.json``.  Only then
  is the gate applied.  §88's pattern: *any cached re-analysis runs behind a
  reproduction gate.*
* **Part B** re-derives the k-NN sweep from the corpus and requires its **ungated**
  jerk to reproduce ``deployment_readiness.json``.

⚑ **A note on the gate's implementation, from §90.6.**
``d2_deadband.apply_variant`` encodes the §57 gate as ``pred * armed`` — multiply
by zero until the input closing speed fires.  Zero is the right thing to hold
**only when the output is commit-relative**, where zero *means* "stay at the
commit pose".  Every arm here is commit-relative, so ``apply_variant`` is correct
and is used **unmodified**.  (It is *not* safe under a general output frame; W8
had to generalise it.)
"""

from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from eval import d1_metrics as M
from experiments.d1_kmp import SUB, _tgt
from experiments.d2_deadband import apply_variant
from experiments.d2_deployment_readiness import jerk_rms
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close
from experiments.dataset_d2 import SUBJECTS, load_d2
from experiments.features_d2 import featurize_take, onsets, subsample_hold

OUT = "notes/d2/w9_gated_knn.json"
CACHE = Path("notes/d2/predictions")
GATE_C = 0.10                 # §57, the deployment configuration
LAUNCH_TOL_M = 0.010          # §69/§75, unchanged
# The FROZEN grid from §69/§75 — used for the accuracy comparison, with k
# oracle-selected in the BASELINE's favour.
KNN_K_FROZEN = (20, 100, 500, 2000)
# ⚑ EXTENSION, declared as such. Jerk is MONOTONE DECREASING in k and the frozen
# grid's endpoint (2000) is still falling, so a Pareto computed on it is a
# truncation rather than a frontier — its extreme point is an artifact of where
# the grid stopped. Worse, the frozen grid was used for ACCURACY at [20..2000]
# but jerk was only ever computed at [20..500] (`deployment_readiness`), so the
# two axes of the same comparison were drawn from different grids. That is §77's
# pattern: not a wrong formula, a configuration drawn from the wrong place.
# Extending gives the competitor its best shot, which is the only way the
# question "is the KMP on the frontier" has an answer.
KNN_K_EXT = (5000, 10000, 20000)
KNN_K = KNN_K_FROZEN + KNN_K_EXT
TOL = 0.02                    # reproduction tolerance, mm / ms

PREREG = {
    "question": ("§75 scored the GATED KMP against the UNGATED k-NN. The §57 "
                 "gate reads only the INPUT closing speed and wraps any "
                 "estimator identically, so the comparison scored one arm in its "
                 "deployment configuration and the other in one nobody would "
                 "deploy."),
    "uncomfortable_outcome": (
        "⚑ If gating takes the k-NN's creep to ~0 and its launch error to "
        "~-33 ms, the KMP's only behavioural win outside smoothness is "
        "WITHDRAWN and the estimator case rests on smoothness plus covariance "
        "alone. That is still coherent (§76 rank 3) and is the case to write. "
        "RUN IT AND TAKE THE ANSWER."),
    "expected": ("The ungated k-NN already sits at creep 1.92 mm / launch "
                 "-33.3 ms, which is where the GATED KMP lands, so the "
                 "withdrawal is expected. Recorded as a prediction anyway "
                 "rather than decided after the fact."),
    "part_b": ("Jerk is monotone in k while k=500 has the best approach RMSE of "
               "any arm. Scoring smoothness at k=100 and accuracy at k=500 lets "
               "the competitor be represented by whichever setting is weaker on "
               "the axis in question. A PARETO over k settles it: if the KMP is "
               "on the frontier the smoothness claim strengthens; IF k=500 "
               "DOMINATES IT, the claim reduces to 'we picked a good bandwidth' "
               "and must be written that way."),
    "exploratory": "beyond W1-W7; the corpus-fatigue label travels with it.",
}


def launch_time(disp, t):
    n = np.linalg.norm(disp, axis=0)
    i = np.where(n > LAUNCH_TOL_M)[0]
    return float(t[i[0]]) if i.size else np.nan


def behaviour(corr, t, true, closing=None):
    """``(creep_mm, launch_delta_ms)`` for one take, §69/§75 definitions.

    ``creep`` is the median ``|predicted correction|`` over the frames **before
    the demonstrated CA launch** — the window in which the arm is supposed to be
    perfectly still and in which the demonstration holds to 1.2–2.7 mm (§54).
    RMSE cannot see it, which is why it exists.
    """
    if closing is not None:
        corr = apply_variant(corr, closing, "gate", GATE_C)
    j = np.where(np.linalg.norm(true, axis=0) > LAUNCH_TOL_M)[0]
    j_hold = int(j[0]) if j.size else len(t) - 1
    creep = (float(np.median(np.linalg.norm(corr[:, :j_hold], axis=0)) * 1e3)
             if j_hold >= 2 else np.nan)
    lt, lp = launch_time(true, t), launch_time(corr, t)
    d = (lp - lt) * 1e3 if np.isfinite(lt) and np.isfinite(lp) else np.nan
    return creep, d, corr


def part_a() -> dict:
    """Gated vs ungated, every arm, from the frozen prediction cache.  No refit."""
    arms = ("demo", "kmp_gated", "kmp_ungated", "knn", "dist", "hold")
    acc = {f"{a}/{g}": dict(creep=[], dlaunch=[], rmse=[], endpoint=[])
           for a in arms for g in ("ungated", "gated")}

    for s in SUBJECTS:
        z = np.load(CACHE / f"{s}.npz", allow_pickle=True)
        seg = z["w_segment_idx"]
        for sg in np.unique(seg):
            m = seg == sg
            t, cl = z["w_t"][m], z["w_closing"][m]
            true = z["w_corr_demo"][m].T
            for a in arms:
                corr0 = z[f"w_corr_{a}"][m].T
                for g, c in (("ungated", None), ("gated", cl)):
                    cr, dl, corr = behaviour(corr0, t, true, c)
                    k = f"{a}/{g}"
                    if np.isfinite(cr):
                        acc[k]["creep"].append(cr)
                    if np.isfinite(dl):
                        acc[k]["dlaunch"].append(dl)
                    sc = M.score(corr, true, t)
                    acc[k]["rmse"].append(sc["rmse_approach_mm"])
                    acc[k]["endpoint"].append(sc["endpoint_mm"])

    out = {}
    for k, v in acc.items():
        dl = np.array(v["dlaunch"])
        out[k] = dict(
            creep_mm=float(np.median(v["creep"])) if v["creep"] else None,
            launch_err_ms=float(np.median(dl)) if dl.size else None,
            launch_abs_ms=float(np.median(np.abs(dl))) if dl.size else None,
            launch_late_pct=float(np.mean(dl > 0) * 100) if dl.size else None,
            approach_rmse_mm=float(np.median(v["rmse"])),
            pos_at_contact_mm=float(np.median(v["endpoint"])),
            n=len(v["rmse"]))
    return out


def gate_a(res: dict) -> dict:
    """The UNGATED rows must reproduce ``knn_full.json``.  Fails loudly."""
    kf = json.loads(Path("notes/d2/knn_full.json").read_text())["arms"]
    pairs = (("knn/ungated", "knn [sep,closing] k=100"),
             ("kmp_ungated/ungated", "kmp [sep,closing]"),
             ("dist/ungated", "dist"))
    g = {"checked": [], "passed": True}
    for mine, ship in pairs:
        for f_mine, f_ship in (("creep_mm", "hold_drift_mm"),
                               ("launch_err_ms", "launch_err_ms"),
                               ("launch_late_pct", "launch_late_pct"),
                               ("approach_rmse_mm", "approach_rmse_mm")):
            want, got = kf[ship].get(f_ship), res[mine][f_mine]
            if want is None or got is None:
                continue
            # knn_full rounds nothing but computes j_hold on the full grid and
            # divides by SUB; this recomputes it on the ::SUB grid directly. The
            # two coincide except at a take whose launch lands mid-stride, so the
            # tolerance is a fraction of a millimetre, not "close enough".
            ok = abs(got - want) <= max(TOL, abs(want) * 1e-3)
            g["checked"].append(dict(check=f"{ship}.{f_ship}", want=float(want),
                                     got=float(got), ok=bool(ok)))
            g["passed"] = bool(g["passed"] and ok)
    return g


# --------------------------------------------------------------------------- #
# PART B — the jerk vs accuracy Pareto over k                                  #
# --------------------------------------------------------------------------- #
def part_b() -> dict:
    """k-NN swept over ``k``, gated and ungated, with jerk and accuracy together.

    **No KMP is fitted here.**  The KMP's point comes from the frozen prediction
    cache, so this pass is a KD-tree query per fold — which is the whole reason
    the smoothness arm can be settled cheaply.

    Jerk is measured over the **approach window** (``ca_launch_idx``), matching
    ``d2_deployment_readiness`` exactly, and the ungated rows are gated against
    its published values.
    """
    demos_tr, demos_ex, feats, subj = [], [], [], []
    for s in SUBJECTS:
        segs, meta = load_d2(s)
        for sg, m in zip(segs, meta):
            f = featurize_take(sg, m)
            demos_ex.append(demo16(f))
            demos_tr.append(demo16(f)[:, subsample_hold(f)[0]])
            feats.append(f)
            subj.append(s)
    subj = np.array(subj)

    names = ["demo"] + [f"knn k={k}" for k in KNN_K]
    acc = {f"{n}/{g}": dict(jerk=[], rmse=[], creep=[], dlaunch=[])
           for n in names for g in ("ungated", "gated")}

    for s in SUBJECTS:
        te, tr = np.where(subj == s)[0], np.where(subj != s)[0]
        tr_demos = [demos_tr[i] for i in tr]
        X = np.hstack([in_sep_close(d) for d in tr_demos]).T
        Y = np.hstack([_tgt(d) for d in tr_demos]).T
        tree = cKDTree(X)

        for i in te:
            f = feats[i]
            t_w = f["t_rel"][::SUB]
            true = demos_ex[i][0:3, ::SUB]
            j0 = onsets(f)["ca_launch_idx"] // SUB
            if (len(t_w) - j0) < 8:
                continue
            sl = slice(j0, None)
            s_w = in_sep_close(demos_ex[i])[:, ::SUB]
            cl = f["closing_mps"][::SUB]

            preds = {"demo": true}
            nbr = tree.query(s_w.T, k=min(max(KNN_K), len(Y)))[1]
            for k in KNN_K:
                kk = min(k, nbr.shape[1])
                preds[f"knn k={k}"] = Y[nbr[:, :kk]].mean(axis=1).T

            for n, p in preds.items():
                for g, c in (("ungated", None), ("gated", cl)):
                    q = p if c is None else apply_variant(p, c, "gate", GATE_C)
                    cr, dl, _ = behaviour(p, t_w, true, c)
                    key = f"{n}/{g}"
                    acc[key]["jerk"].append(jerk_rms(q[:, sl], t_w[sl]))
                    acc[key]["rmse"].append(M.score(q, true, t_w)["rmse_approach_mm"])
                    if np.isfinite(cr):
                        acc[key]["creep"].append(cr)
                    if np.isfinite(dl):
                        acc[key]["dlaunch"].append(dl)

    out = {}
    for k, v in acc.items():
        j = np.array(v["jerk"], float)
        out[k] = dict(jerk_rms=float(np.median(j[np.isfinite(j)])),
                      approach_rmse_mm=float(np.median(v["rmse"])),
                      creep_mm=(float(np.median(v["creep"]))
                                if v["creep"] else None),
                      launch_err_ms=(float(np.median(v["dlaunch"]))
                                     if v["dlaunch"] else None),
                      n=len(v["rmse"]))
    for k in list(out):
        out[k]["jerk_ratio_to_demo"] = float(
            out[k]["jerk_rms"] / out[f"demo/{k.split('/')[1]}"]["jerk_rms"])
    return out


def gate_b(res: dict) -> dict:
    """UNGATED jerk must reproduce ``deployment_readiness.json``."""
    dr = json.loads(Path("notes/d2/deployment_readiness.json").read_text())
    want = dr["smoothness"]["median_rms_jerk_m_s3"]
    g = {"checked": [], "passed": True}
    for n in ("demo", "knn k=20", "knn k=100", "knn k=500"):  # frozen grid only
        if n not in want:
            continue
        got = res[f"{n}/ungated"]["jerk_rms"]
        ok = abs(got - want[n]) <= max(0.5, abs(want[n]) * 2e-3)
        g["checked"].append(dict(check=f"jerk {n}", want=float(want[n]),
                                 got=float(got), ok=bool(ok)))
        g["passed"] = bool(g["passed"] and ok)
    return g


# The accuracy noise floor. W8 measured the volume-matched control draw-to-draw
# spread at 0.98 mm on the shipped arm; d2_loso reports ~0.5 mm. A frontier
# margin smaller than this is not a margin — §78 decision rule 1, "when offline
# numbers are comparable, DO NOT DECIDE ON DECIMAL PLACES."
RMSE_NOISE_MM = 0.5


def pareto(res_b: dict, kmp_point: dict) -> dict:
    """Is the KMP on the jerk-vs-accuracy frontier — strictly, and within noise?

    **Both readings are reported, and the second is the one to quote.**  Strict
    domination is a binary test on floats and will call a 0.08 mm accuracy edge a
    win; the project's own standing rule says that is not a win.  So the
    noise-aware test asks the question that matters: *is there a k that is
    smoother while being no worse on accuracy THAN THE METRIC CAN RESOLVE?*
    """
    pts = {f"knn k={k}": (res_b[f"knn k={k}/gated"]["jerk_rms"],
                          res_b[f"knn k={k}/gated"]["approach_rmse_mm"])
           for k in KNN_K}
    kj, kr = kmp_point["jerk_rms"], kmp_point["approach_rmse_mm"]

    strict = {n: dict(jerk=v[0], rmse=v[1]) for n, v in pts.items()
              if v[0] <= kj and v[1] <= kr and (v[0] < kj or v[1] < kr)}
    within = {n: dict(jerk=v[0], rmse=v[1], rmse_delta_mm=float(v[1] - kr),
                      jerk_pct_lower=float(100 * (1 - v[0] / kj)))
              for n, v in pts.items()
              if v[0] < kj and (v[1] - kr) <= RMSE_NOISE_MM}

    allp = dict(pts, kmp=(kj, kr))
    frontier = [n for n, (j, r) in allp.items()
                if not any(j2 <= j and r2 <= r and (j2 < j or r2 < r)
                           for m, (j2, r2) in allp.items() if m != n)]

    if strict:
        verdict = ("KMP IS STRICTLY DOMINATED — some k is both smoother and more "
                   "accurate. The smoothness claim reduces to 'we picked a good "
                   "bandwidth' and must be written that way.")
    elif within:
        best = min(within, key=lambda n: within[n]["jerk"])
        verdict = (
            f"⚑ KMP IS NOT STRICTLY DOMINATED, BUT IT IS NOT SEPARATED EITHER. "
            f"{best} is {within[best]['jerk_pct_lower']:.0f} % SMOOTHER while "
            f"giving up only {within[best]['rmse_delta_mm']:+.2f} mm of approach "
            f"RMSE — inside the {RMSE_NOISE_MM} mm control-draw noise floor. The "
            f"KMP sits ON a frontier THE k-NN TRACES OUT BY ITSELF, wedged "
            f"between two k values it cannot be told apart from. §78 rule 1 "
            f"applies: this is not a win on decimal places. THE '3-6x SMOOTHER "
            f"THAN ANY k-NN' CLAIM IS WITHDRAWN AS WRITTEN — it was measured on "
            f"a k grid that stopped at 500.")
    else:
        verdict = ("KMP IS ON THE FRONTIER with a margin wider than the noise "
                   "floor — no k is smoother without a resolvable accuracy cost, "
                   "so the smoothness claim is a real trade-off the competitor "
                   "cannot dodge by retuning k.")

    return dict(
        kmp=dict(jerk_rms=kj, approach_rmse_mm=kr),
        knn_points=pts,
        rmse_noise_floor_mm=RMSE_NOISE_MM,
        kmp_strictly_dominated=bool(strict),
        kmp_dominated_within_noise=bool(within),
        strictly_dominated_by=strict,
        dominated_within_noise_by=within,
        frontier=sorted(frontier),
        grid=dict(frozen=list(KNN_K_FROZEN), extension=list(KNN_K_EXT),
                  why_extended=("jerk is monotone decreasing in k and the frozen "
                                "grid's endpoint was still falling, so a Pareto "
                                "on it is a truncation whose extreme point is an "
                                "artifact of where the grid stopped. The frozen "
                                "grid also used k up to 2000 for ACCURACY but "
                                "only up to 500 for JERK — the two axes of one "
                                "comparison drawn from different grids.")),
        verdict=verdict)


def kmp_jerk_from_cache() -> dict:
    """The GATED KMP's jerk + approach RMSE, from the frozen cache.  No refit.

    ``deployment_readiness``'s ``kmp`` row is the **ungated** arm; §75's rule says
    score the configuration you intend to deploy, so the Pareto point has to be
    the gated one.  Jerk is measured over the same approach window, where the gate
    is already armed — so the two should be close, and any gap is reported rather
    than assumed away.
    """
    out = {}
    for a in ("kmp_gated", "kmp_ungated"):
        j, r = [], []
        for s in SUBJECTS:
            z = np.load(CACHE / f"{s}.npz", allow_pickle=True)
            seg = z["w_segment_idx"]
            for sg in np.unique(seg):
                m = seg == sg
                t, true = z["w_t"][m], z["w_corr_demo"][m].T
                corr = z[f"w_corr_{a}"][m].T
                k = np.where(np.linalg.norm(true, axis=0) > LAUNCH_TOL_M)[0]
                j0 = int(k[0]) if k.size else len(t) - 1
                if (len(t) - j0) < 8:
                    continue
                j.append(jerk_rms(corr[:, j0:], t[j0:]))
                r.append(M.score(corr, true, t)["rmse_approach_mm"])
        j = np.array(j, float)
        out[a] = dict(jerk_rms=float(np.median(j[np.isfinite(j)])),
                      approach_rmse_mm=float(np.median(r)), n=len(r))
    return out


def run() -> dict:
    out = dict(test="W9 — the k-NN through the §57 gate, and the smoothness Pareto",
               preregistered=PREREG,
               frozen=dict(
                   gate=f"§57 closing-speed gate at {GATE_C} m/s, on the INPUT "
                        f"closing speed only — it never reads the model output, "
                        f"so it wraps any estimator identically",
                   part_a="POST-HOC MASK on the frozen prediction cache, NO refit",
                   part_b="k-NN swept over k; no KMP is fitted (its point comes "
                          "from the cache)",
                   launch_tol_mm=LAUNCH_TOL_M * 1e3,
                   creep=("median |predicted correction| over frames BEFORE the "
                          "demonstrated CA launch; the demonstration holds to "
                          "1.2-2.7 mm (§54). RMSE cannot see it."),
                   jerk="RMS jerk over the approach window, matching "
                        "d2_deployment_readiness exactly",
                   cross_stream_ceiling_ms=25.0))

    out["part_a"] = part_a()
    out["gate_a"] = gate_a(out["part_a"])
    out["kmp_cache"] = kmp_jerk_from_cache()
    out["part_b"] = part_b()
    out["gate_b"] = gate_b(out["part_b"])
    out["pareto"] = pareto(out["part_b"], out["kmp_cache"]["kmp_gated"])
    return out


def report(r: dict) -> None:
    ga, gb = r["gate_a"], r["gate_b"]
    print("\n" + "=" * 78)
    print("W9 — THE k-NN THROUGH THE §57 GATE" + " " * 12 + "EXPLORATORY (beyond W1-W7)")
    print("=" * 78)
    for nm, g in (("A (cache vs knn_full.json)", ga),
                  ("B (jerk vs deployment_readiness.json)", gb)):
        bad = [c for c in g["checked"] if not c["ok"]]
        print(f"\nGATE {nm}: {'PASS' if g['passed'] else 'FAIL'} "
              f"— {len(g['checked']) - len(bad)}/{len(g['checked'])}")
        for c in bad[:8]:
            print(f"   FAIL {c['check']}: got {c['got']:.4f} want {c['want']:.4f}")
    if not (ga["passed"] and gb["passed"]):
        print("   ⚑ A gate failed. Nothing below is admissible.")
        return

    A = r["part_a"]
    print("\n--- PART A: the SAME gate on both arms ---------------------------")
    print(f"  {'arm':16s} {'cfg':>8s} {'creep mm':>9s} {'launch ms':>10s} "
          f"{'|lnch| ms':>10s} {'late %':>7s} {'appr mm':>8s} {'pos@c':>7s}")
    for a in ("demo", "kmp_ungated", "kmp_gated", "knn", "dist", "hold"):
        for g in ("ungated", "gated"):
            v = A[f"{a}/{g}"]
            if a in ("demo", "hold") and g == "gated":
                continue
            f = lambda x, d=1: ("%*.*f" % (0, d, x)) if x is not None else "-"
            print(f"  {a:16s} {g:>8s} {f(v['creep_mm'], 2):>9s} "
                  f"{f(v['launch_err_ms']):>10s} {f(v['launch_abs_ms']):>10s} "
                  f"{f(v['launch_late_pct']):>7s} "
                  f"{v['approach_rmse_mm']:8.1f} {v['pos_at_contact_mm']:7.1f}")

    kg, ku = A["knn/gated"], A["knn/ungated"]
    mg = A["kmp_gated/gated"]
    print("\n  ⚑ THE PRE-REGISTERED QUESTION:")
    print(f"     gated k-NN  creep {kg['creep_mm']:.2f} mm  launch "
          f"{kg['launch_err_ms']:+.1f} ms   (ungated: {ku['creep_mm']:.2f} mm, "
          f"{ku['launch_err_ms']:+.1f} ms)")
    print(f"     gated KMP   creep {mg['creep_mm']:.2f} mm  launch "
          f"{mg['launch_err_ms']:+.1f} ms")

    B, P = r["part_b"], r["pareto"]
    print("\n--- PART B: the jerk-vs-accuracy PARETO over k (GATED) ------------")
    print(f"  {'arm':14s} {'jerk':>9s} {'x demo':>7s} {'appr mm':>8s} "
          f"{'creep mm':>9s} {'launch ms':>10s}")
    print(f"  {'demonstration':14s} {B['demo/gated']['jerk_rms']:9.1f} "
          f"{1.0:7.2f} {'-':>8s} {'-':>9s} {'-':>10s}")
    kp = r["kmp_cache"]["kmp_gated"]
    print(f"  {'kmp (gated)':14s} {kp['jerk_rms']:9.1f} "
          f"{kp['jerk_rms'] / B['demo/gated']['jerk_rms']:7.2f} "
          f"{kp['approach_rmse_mm']:8.1f} "
          f"{A['kmp_gated/gated']['creep_mm']:9.2f} "
          f"{A['kmp_gated/gated']['launch_err_ms']:10.1f}")
    for k in KNN_K:
        v = B[f"knn k={k}/gated"]
        print(f"  {'knn k=' + str(k):14s} {v['jerk_rms']:9.1f} "
              f"{v['jerk_ratio_to_demo']:7.2f} {v['approach_rmse_mm']:8.1f} "
              f"{v['creep_mm'] if v['creep_mm'] is not None else float('nan'):9.2f} "
              f"{v['launch_err_ms'] if v['launch_err_ms'] is not None else float('nan'):10.1f}")
    print(f"\n  frontier: {', '.join(P['frontier'])}   "
          f"(noise floor {P['rmse_noise_floor_mm']} mm on approach RMSE)")
    if P["dominated_within_noise_by"]:
        print("  smoother than the KMP at an accuracy cost INSIDE the noise floor:")
        for n, v in sorted(P["dominated_within_noise_by"].items(),
                           key=lambda kv: kv[1]["jerk"]):
            print(f"     {n:14s} {v['jerk_pct_lower']:5.0f} % smoother, "
                  f"{v['rmse_delta_mm']:+.2f} mm RMSE")
    import textwrap
    print("  ⚑ " + "\n     ".join(textwrap.wrap(P["verdict"], 72)))
    print("\n  ⚠ Launch-error medians are FRAME-QUANTISED (§87: arrival Δt takes")
    print("    frame-period multiples on 97.7 % of takes), and Part A and Part B")
    print("    score slightly different take sets (B drops takes with <8 approach")
    print("    frames). A one- or two-frame (4.2-8.3 ms) difference is the grid,")
    print("    not the model.")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    r = run()
    Path("notes/d2").mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(r, indent=1, default=float))
    report(r)
    print(f"\n  -> {a.out}")
    return 0 if (r["gate_a"]["passed"] and r["gate_b"]["passed"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
