#!/usr/bin/env python3
"""D3 §135 — CAN eq.26 COVARIANCE GATE THE ARM BACK TO COMMIT ON AN ABORT?

PRE-REGISTERED 2026-09-06, before running.  ⛔ SCOPE: D3 ONLY.

THE QUESTION (Eric, 2026-09-06)
================================
The premise was that the KMP already falls back to the commit pose when it does
not recognise its input (high covariance).  ⛔ **It does not.**  In
``d3_abort_frontier.commanded`` the ONLY fallback is the §57 closing-speed gate::

    corr = mu if (armed[k] and valid[k]) else np.zeros(3)

``armed`` is LATCHED with a cumsum, so once the approach fires it never
disarms; ``var`` (eq.26) is computed and RECORDED but never acted on.  So on an
abort the gate is already armed, the query goes off-support, and the arm follows
the kernel wherever it goes (§134: backwards, up to 33 mm past the training
hull).

⚑ This tests the mechanism Eric assumed was there, because it is the one thing a
k-NN structurally cannot do: its distance proxy carries no calibrated scale.

THE TEST, AND THE ORDER IS THE POINT
=====================================
⚑ **STAGE 1 IS THE CHEAP KILL AND IT RUNS FIRST.**  A gate can only exist if the
covariance SEPARATES the two windows.  Measure the eq.26 trace on the in-support
APPROACH window and the off-support ABORT window and compute the overlap.  ⛔ If
the distributions overlap, NO threshold works, the idea dies here, and the sweep
below is not worth reading.

STAGE 2 — the threshold sweep, POST-HOC and EXACT, no refit.  With
``gap_scale=None`` the stream is OPEN-LOOP: ``corr[k]`` depends only on
``x[k]``, never on the previous command.  So re-gating is exact::

    corr'[k] = corr[k] if (armed & valid & var[k] < thr) else 0

⚑ This is §91's post-hoc-mask pattern (W9), and it is why this costs ONE fit per
fold rather than one per threshold.

⛔ **BOTH SIDES ARE SCORED OR THE NUMBER IS MEANINGLESS.**  A gate that fires on
aborts is worthless if it also fires mid-approach: that is not a safety feature,
it is a broken model.  Every threshold reports its abort BENEFIT and its
approach COST on the same row.

PRE-REGISTERED READING RULES
=============================
1. ⛔ Stage 1 overlap > 0.5 => report the null and STOP.  Do not tune a threshold
   into a distribution that does not separate.
2. The operating point must fire on < 5 % of ARMED approach samples.  A gate
   firing more than that is re-gating normal operation.
3. ⚑ The benefit is measured on the SAME statistic §134 corrected: commanded
   advance toward the fist, signed, plus envelope excursion split by direction.
4. ⚠ Whatever this returns, eq.26's amplification FAILED to replicate on D3
   (§132.6/§134: 0.27-0.41x its floor) and its MAGNITUDE is n_ref-conditional
   (§133.3).  ⛔ A working gate here would be a mechanism built on a signal with
   no demonstrated calibration -- report it as such, never as vindication of §70.

⛔ COMMANDED, not executed (§78, §115.2).

Run::

    experiments/run_guarded.sh python3 experiments/d3_cov_gate.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.d1_kmp import _tgt                                  # noqa: E402
from experiments.d2_kmp import KMP_KW, demo16                        # noqa: E402
from experiments.d3_abort_frontier import commanded                  # noqa: E402
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_phase_input import extend, in_p0                 # noqa: E402
from experiments.d3_post_window import extended_segs                 # noqa: E402
from experiments.d3_ref_construction import (                        # noqa: E402
    input_sorted_gmr_reference,
)
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold   # noqa: E402
from kmp_core.reactive import fit_reactive_kmp                       # noqa: E402

OUT = Path("notes/d3/cov_gate.json")
POST_S = 4.0
QS = (50, 75, 90, 95, 97.5, 99, 99.5)   # threshold percentiles of ARMED approach var


def _advance(st, ka):
    """Signed commanded advance toward the fist after the abort instant."""
    cmd, t = st["cmd_ee"], st["t"]
    ka = int(min(ka, len(t) - 1))
    d = cmd[ka:] - cmd[ka]
    u = st["p_fist"][ka] - cmd[ka]
    u = u / max(np.linalg.norm(u), 1e-9)
    return float(1e3 * np.max(d @ u)) if len(d) else 0.0


def _regate(st, thr):
    """Exact post-hoc re-gate. Open-loop => corr[k] depends only on x[k]."""
    keep = st["armed"] & st["valid"] & (st["var"] < thr)
    corr = np.where(keep[None, :], st["corr"], 0.0)
    p0, R = st["_p0"], st["R_base"]
    cmd = np.asarray(_to_base(corr, p0, R), float)
    if cmd.shape[0] == 3 and cmd.shape[1] != 3:
        cmd = cmd.T
    return dict(st, corr=corr, cmd_ee=cmd)


def main() -> int:
    from experiments.d3_abort_frontier import to_base as _tb
    global _to_base
    _to_base = _tb

    subs = subjects()
    demos_tr, feats, meta, subj = [], [], [], []
    for s in subs:
        segs, m_ = load_d3(s)
        for sg, m in zip(segs, m_):
            f = featurize_take(sg, m)
            ex = extend(demo16(f), f, False)
            demos_tr.append(ex[:, subsample_hold(f)[0]])
            feats.append(f); meta.append(m); subj.append(s)
    subj = np.array(subj)
    S = sets(meta)
    TR = set(S["train"])
    SC = {i for i in S["score"] if meta[i]["cell"] != "A"}
    base_kw = dict(KMP_KW)
    KMP_KW.clear(); KMP_KW.update({**base_kw, "ref_builder": input_sorted_gmr_reference})

    streams = {"approach": [], "abort": []}
    for s in subs:
        tr = [i for i in np.where(subj != s)[0] if i in TR]
        kmp, _ = fit_reactive_kmp([demos_tr[i] for i in tr], in_p0, _tgt,
                                  with_var=True, **KMP_KW)
        segs_x, keys = extended_segs(s, cells=None)
        mm = {m["segment_idx"]: m for m in meta if m["subject"] == s}
        for sg, key in zip(segs_x, keys):
            m = mm.get(key[1])
            if m is None:
                continue
            is_ab = m["cell"] == "A"
            if not is_ab and key[1] not in {meta[i]["segment_idx"] for i in SC
                                            if meta[i]["subject"] == s}:
                continue
            end = sg["t_abort"] + (POST_S if is_ab else 0.0)
            cut = np.where(sg["t"] <= end)[0]
            if len(cut) < 8:
                continue
            sub = {k: (v[cut] if isinstance(v, np.ndarray) and v.ndim
                       and len(v) == len(sg["t"]) else v) for k, v in sg.items()}
            st = commanded(kmp, None, sub, m, gap_scale=None)
            st["_p0"] = featurize_take(sub, m)["p0"]
            st["_ka"] = int(np.searchsorted(st["t"], sg["t_abort"]))
            st["_subject"] = s; st["_seg"] = int(key[1])
            streams["abort" if is_ab else "approach"].append(st)
        print(f"  {s[3:5]} done", flush=True)

    # ---- STAGE 1: does eq.26 separate the two windows at all? -------------
    def armed_var(sts):
        v = [st["var"][st["armed"] & st["valid"] & np.isfinite(st["var"])]
             for st in sts]
        return np.concatenate(v) if v else np.array([])

    va, vb = armed_var(streams["approach"]), armed_var(streams["abort"])
    # overlap = 1 - total-variation between the two empirical distributions
    edges = np.histogram_bin_edges(np.concatenate([va, vb]), bins=200)
    ha = np.histogram(va, edges, density=False)[0] / max(len(va), 1)
    hb = np.histogram(vb, edges, density=False)[0] / max(len(vb), 1)
    overlap = float(np.minimum(ha, hb).sum())
    auc = float((np.searchsorted(np.sort(va), vb, "right").mean()) / max(len(va), 1))

    stage1 = dict(
        n_armed_samples=dict(approach=int(len(va)), abort=int(len(vb))),
        approach=dict(median=float(np.median(va)), p90=float(np.percentile(va, 90)),
                      p99=float(np.percentile(va, 99))),
        abort=dict(median=float(np.median(vb)), p90=float(np.percentile(vb, 90)),
                   p99=float(np.percentile(vb, 99))),
        overlap=overlap, auc_abort_above_approach=auc,
        separates=bool(overlap <= 0.5))

    # ---- STAGE 2: threshold sweep, benefit AND cost on every row ----------
    sweep = []
    for q in QS:
        thr = float(np.percentile(va, q))
        adv_g = [_advance(_regate(st, thr), st["_ka"]) for st in streams["abort"]]
        adv_u = [_advance(st, st["_ka"]) for st in streams["abort"]]
        fire_ap = float(np.mean([
            np.mean((st["var"] >= thr)[st["armed"] & st["valid"]])
            for st in streams["approach"] if (st["armed"] & st["valid"]).any()]))
        fire_ab = float(np.mean([
            np.mean((st["var"] >= thr)[st["armed"] & st["valid"]])
            for st in streams["abort"] if (st["armed"] & st["valid"]).any()]))
        # cost: how much of the approach command is suppressed, in mm of endpoint
        cost = []
        for st in streams["approach"]:
            g = _regate(st, thr)
            cost.append(1e3 * float(np.linalg.norm(g["corr"][:, -1] - st["corr"][:, -1])))
        sweep.append(dict(
            pct=q, thr=thr,
            abort_advance_median_mm=float(np.median(adv_g)),
            abort_advance_worst_mm=float(np.max(adv_g)),
            abort_advance_median_ungated_mm=float(np.median(adv_u)),
            abort_advance_worst_ungated_mm=float(np.max(adv_u)),
            fires_frac_approach_samples=fire_ap,
            fires_frac_abort_samples=fire_ab,
            approach_endpoint_shift_median_mm=float(np.median(cost)),
            approach_endpoint_shift_p90_mm=float(np.percentile(cost, 90)),
            meets_rule2=bool(fire_ap < 0.05)))

    out = dict(
        test="D3 §135 — can eq.26 covariance gate the arm back to commit on an abort?",
        status="EXPLORATORY, PRE-REGISTERED. Tests a MECHANISM; adopts nothing.",
        frozen=dict(
            premise_corrected="the shipped KMP has NO covariance fallback; the only "
                              "fallback is the §57 closing-speed gate, latched by cumsum",
            stage1_kill="overlap > 0.5 => no threshold can work; report the null and STOP",
            rule2="operating point must fire on < 5 % of ARMED approach samples",
            exactness="post-hoc re-gate is EXACT because gap_scale=None is open-loop "
                      "(corr[k] depends only on x[k]) — §91's W9 mask pattern",
            caveat="eq.26 amplification FAILED to replicate on D3 (§132.6/§134, "
                   "0.27–0.41x floor) and its magnitude is n_ref-conditional (§133.3). "
                   "A working gate is a mechanism on an uncalibrated signal, NOT a "
                   "vindication of §70.",
            commanded_not_executed="§78, §115.2"),
        stage1=stage1, sweep=sweep)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1))
    print(f"\nwrote {OUT}")
    print(f"STAGE 1: overlap {overlap:.3f}  separates={stage1['separates']}  "
          f"AUC {auc:.3f}")
    print(f"  approach var median {stage1['approach']['median']:.4g}  "
          f"abort median {stage1['abort']['median']:.4g}")
    print("⛔ COMMANDED, not executed (§78, §115.2).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
