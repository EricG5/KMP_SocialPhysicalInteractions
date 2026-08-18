"""Agenda item 1 — does a deadband fix the hold-phase creep without disturbing
launch timing?

The defect (§54)
-----------------
The fitted KMP carries a **standing bias of 1–11 mm through the hold**, where the
demonstration holds within 1.2–2.7 mm. It is invisible to every RMSE number (the
hold window has ~0 true displacement and small absolute errors), it will read as
twitchy on a real arm, and on D2_01 it crosses the 10 mm launch-detection
threshold — which is what makes that fold's launch error look like −1608 ms when
the arm is not actually lunging.

The trade under test
---------------------
Any suppression that removes the creep can also **delay the genuine launch**, and
late is the worse failure: the fist arrives at a robot that is not there. So this
is not "does a deadband reduce the bias" (it must, by construction) but **"is
there a setting that removes the creep while leaving launch timing and contact
accuracy intact?"**

Variants, and why both families are tested
-------------------------------------------
* **hard** ``|p| < δ → 0``. Simplest, but **discontinuous**: the output jumps by δ
  the moment the threshold is crossed. On a real arm that is a step command, which
  is the opposite of the fluidity this seam exists to buy. Tested because it is
  the obvious thing to try, and to show why it is not the answer.
* **soft** (shrinkage) ``p → p · max(0, 1 − δ/|p|)``. Continuous everywhere,
  reaches zero at ``|p| = δ``, and approaches the identity for large ``|p|``.
  Costs a constant δ of amplitude on the genuine correction, which is the price.
* **gate** — zero the output until the *input* closing speed exceeds a threshold.
  Uses only the causal input, never the model's own output, so it is a deployment
  state machine rather than an output filter. Cannot be trivially fooled by the
  bias it is meant to suppress.

Predictions do not depend on the variant, so they are computed **once per fold**
and every variant is applied post-hoc — the comparison is exactly paired, which
matters because `never_arrives` is a paired-only metric (§51).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from eval import d1_arrival as A
from eval import d1_metrics as M
from experiments.d1_arrival import to_base
from experiments.d1_kmp import SUB, _tgt
from experiments.d2_arrival import sc_index
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close
from experiments.dataset_d2 import SUBJECTS, load_d2
from experiments.features_d2 import featurize_take, onsets, subsample_hold
from kmp_core.reactive import fit_reactive_kmp

OUT = "notes/d2/deadband.json"
LAUNCH_TOL_M = 0.010          # same threshold every metric here uses


def apply_variant(pred: np.ndarray, closing: np.ndarray, kind: str,
                  param: float) -> np.ndarray:
    """``(3,N)`` prediction → suppressed prediction."""
    if kind == "none":
        return pred
    n = np.linalg.norm(pred, axis=0)
    if kind == "hard":
        return np.where(n < param, 0.0, pred)
    if kind == "soft":
        scale = np.maximum(0.0, 1.0 - param / np.maximum(n, 1e-12))
        return pred * scale
    if kind == "gate":
        # zero until the INPUT closing speed has exceeded `param` at least once
        armed = np.cumsum(closing > param) > 0
        return pred * armed
    raise ValueError(kind)


VARIANTS = ([("none", 0.0)]
            + [("hard", d) for d in (0.005, 0.010)]
            + [("soft", d) for d in (0.005, 0.010, 0.015)]
            + [("gate", c) for c in (0.05, 0.10)])


def launch_time(disp, t):
    n = np.linalg.norm(disp, axis=0)
    i = np.where(n > LAUNCH_TOL_M)[0]
    return float(t[i[0]]) if i.size else np.nan


def run() -> dict:
    demos_tr, demos_ex, demos_sc, feats, meta_all, segs_sc, subj = \
        [], [], [], [], [], [], []
    rb = []
    for s in SUBJECTS:
        segs, meta = load_d2(s)
        f = [featurize_take(sg, m) for sg, m in zip(segs, meta)]
        rb.append(A.calibrate_contact_surface(meta)["_r_bar"])
        for k, (sg, m) in enumerate(zip(segs, meta)):
            demos_ex.append(demo16(f[k]))
            demos_tr.append(demo16(f[k])[:, subsample_hold(f[k])[0]])
            demos_sc.append(demo16(f[k], m, contact_inclusive=True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k])
            meta_all.append(m)
            subj.append(s)
    subj = np.array(subj)
    r_bar = np.mean(rb, axis=0)

    acc = {f"{k}:{p}": dict(rows_m=[], rows_a=[], hold=[], dlaunch=[])
           for k, p in VARIANTS}

    for s in SUBJECTS:
        te = np.where(subj == s)[0]
        tr = np.where(subj != s)[0]
        kmp, _ = fit_reactive_kmp([demos_tr[i] for i in tr], in_sep_close, _tgt,
                                  with_var=False, **KMP_KW)
        for i in te:
            f = feats[i]
            # ---- windowed grid ----
            s_in = in_sep_close(demos_ex[i])[:, ::SUB]
            pred = np.array([kmp.predict_mean(s_in[:, k])
                             for k in range(s_in.shape[1])]).T
            true = demos_ex[i][0:3, ::SUB]
            t_w = f["t_rel"][::SUB]
            close_w = f["closing_mps"][::SUB]
            j_hold = onsets(f)["ca_launch_idx"] // SUB
            lt = launch_time(true, t_w)

            # ---- arrival grid ----
            sc = segs_sc[i]
            idx = sc_index(len(sc["t"]))
            t_pred = np.asarray(sc["t"], float)[idx]
            s_a = in_sep_close(demos_sc[i])[:, idx]
            pred_a = np.array([kmp.predict_mean(s_a[:, k])
                               for k in range(s_a.shape[1])]).T
            close_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
            p0, R_base = f["p0"], f["R_base"]

            for kind, prm in VARIANTS:
                key = f"{kind}:{prm}"
                pw = apply_variant(pred, close_w, kind, prm)
                pa = apply_variant(pred_a, close_a, kind, prm)
                acc[key]["rows_m"].append(M.score(pw, true, t_w))
                acc[key]["rows_a"].append(A.score_arrival(
                    to_base(pa, p0, R_base), t_pred, sc, meta_all[i], r_bar))
                if j_hold >= 2:
                    acc[key]["hold"].append(
                        float(np.median(np.linalg.norm(pw[:, :j_hold], axis=0))
                              * 1e3))
                lp = launch_time(pw, t_w)
                if np.isfinite(lt) and np.isfinite(lp):
                    acc[key]["dlaunch"].append((lp - lt) * 1e3)

    out = {"variants": {}, "frozen": dict(
        question=("is there a setting that removes the hold-phase creep while "
                  "leaving launch timing and contact accuracy intact?"),
        note=("predictions are computed once per fold and every variant applied "
              "post-hoc, so the comparison is exactly PAIRED — required, since "
              "never_arrives is a paired-only metric"),
        launch_threshold_mm=LAUNCH_TOL_M * 1e3,
        true_hold_bias_mm="demonstration holds within 1.2-2.7 mm")}

    for kind, prm in VARIANTS:
        key = f"{kind}:{prm}"
        a = acc[key]
        am, aa = M.aggregate(a["rows_m"]), A.aggregate_arrival(a["rows_a"])
        dl = np.array(a["dlaunch"])
        out["variants"][key] = dict(
            kind=kind, param_mm=prm * 1e3,
            hold_bias_mm=float(np.median(a["hold"])),
            launch_err_ms=float(np.median(dl)),
            launch_abs_ms=float(np.median(np.abs(dl))),
            launch_late_frac=float(np.mean(dl > 0)),
            appr_mm=am["rmse_approach_mm"], frac_err=am["frac_err_approach"],
            pos_contact_mm=am["endpoint_mm"],
            never_rate=aa["never_arrives_rate"],
            min_g_mm=aa["min_g_pred_median_mm"],
            perp_mm=aa["perp_median_mm"])
    return out


def main() -> int:
    res = run()
    Path("notes/d2").mkdir(parents=True, exist_ok=True)
    Path(OUT).write_text(json.dumps(res, indent=1, default=float))
    print("Deadband / hold-state sweep — LOSO, all 5 folds, paired\n")
    print(f"  {'variant':14s} {'hold bias':>10s} {'launch err':>11s} "
          f"{'|err|':>7s} {'late%':>7s} {'appr':>7s} {'pos@c':>7s} "
          f"{'never%':>7s} {'min_g':>7s}")
    for key, v in res["variants"].items():
        lbl = ("none" if v["kind"] == "none" else
               f"{v['kind']} {v['param_mm']:.0f}"
               + ("mm" if v["kind"] != "gate" else ""))
        if v["kind"] == "gate":
            lbl = f"gate {v['param_mm'] / 1000:.2f}m/s"
        print(f"  {lbl:14s} {v['hold_bias_mm']:10.1f} "
              f"{v['launch_err_ms']:+11.0f} {v['launch_abs_ms']:7.0f} "
              f"{v['launch_late_frac'] * 100:7.1f} {v['appr_mm']:7.1f} "
              f"{v['pos_contact_mm']:7.1f} {v['never_rate'] * 100:7.1f} "
              f"{v['min_g_mm']:7.1f}")
    print("\n  demonstration holds within 1.2-2.7 mm; launch threshold is 10 mm.")
    print("  LATE launches are the dangerous direction (the fist arrives at an "
          "arm that is not there).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
