#!/usr/bin/env python3
"""D3 — the CONTROL floor for the eq.26 AMPLIFICATION gate (§132.6).

⛑ WHY.  §132.6 found that on the frozen re-cut the KMP's eq.26 amplification
median falls to **0.959 — below 1** — while the k-NN's distance proxy sits at
**1.140**, i.e. **the simpler estimator is the better-calibrated one**, reversing
§70 on D2.  ⛔ That was recorded as a **DIRECTION, not a measurement**, because
amplification had no control spread (§130.5).  This supplies one.

⚑ AND IT IS A READING, NOT A NEW RUN — the measurement already exists.
``d3_amplification`` already fits **8 volume-matched control draws** (random
40-take test set, ~254 training takes) and stores every draw's raw quantities.
What was missing is that the amplification STATISTIC was never computed ON those
controls, only on the folds.  ⚑ This is §130.7's situation exactly: *the LOSO
control already existed; the fix was a READING, not a missing measurement.*
⛔ So no model is re-fitted here and nothing can drift.

THE CONSTRUCTION
================
``d3_amplification`` defines, per held-out body ``f`` against the control mean
``cm``::

    amp_eq26(f) = (eq26_f / eq26_cm) / (appr_kmp_f / appr_kmp_cm)

A control draw is a fit at the same volume on a random test set — **no body is
held out**, so its amplification is a draw from the NULL.  Computing it
**leave-one-control-out** (each draw against the mean of the other seven) gives
the null distribution of the statistic, and its **peak-to-peak spread is the
floor**.

⚑ WHAT THE FLOOR DOES AND DOES NOT COVER.  The controls hold out 40 RANDOM
takes; the folds hold out a BODY.  So this null carries **test-composition and
training-composition noise but not body identity** — which is correct, because
body identity is precisely the effect amplification exists to measure.  ⛔ It is
therefore a floor on *"how much does amplification move when nothing about the
body changed"*, which is the right null for *"is 0.959 vs 1.140 a real gap?"*

⚠ ``knn_var`` is included and is expected to be wild — its control values are
~1e-6 and a ratio on a near-zero denominator is unstable.  Reported, not hidden.

    experiments/run_guarded.sh python3 experiments/d3_recut_rerun.py d3_amp_floor
⛔ NEVER directly — it would read the SHIPPED-cut amplification artifact (§130.2).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

SRC = Path("notes/d3/amplification.json")     # redirected to _recut by the driver
OUT = Path("notes/d3/amp_floor.json")

CHANNELS = (("kmp_eq26", "appr_kmp_mm"),
            ("knn_distk", "appr_knn_mm"),
            ("knn_var", "appr_knn_mm"))


def null_amplification(runs):
    """Leave-one-control-out amplification for each control draw."""
    out = {ch: [] for ch, _ in CHANNELS}
    n = len(runs)
    for i in range(n):
        others = [runs[j] for j in range(n) if j != i]
        for ch, errk in CHANNELS:
            cm_u = float(np.mean([o[ch] for o in others]))
            cm_e = float(np.mean([o[errk] for o in others]))
            ratio_u = runs[i][ch] / max(cm_u, 1e-30)
            ratio_e = runs[i][errk] / max(cm_e, 1e-12)
            out[ch].append(ratio_u / max(ratio_e, 1e-9))
    return out


def main() -> int:
    doc_src = json.loads(SRC.read_text())
    res = {}
    for arm in ("shipped", "invariant"):
        if arm not in doc_src.get("arms", {}):
            continue
        a = doc_src["arms"][arm]
        runs = a["controls"]["runs"]
        nulls = null_amplification(runs)
        obs = a["verdict"]
        block = {"n_controls": len(runs), "channels": {}}
        for ch, _ in CHANNELS:
            v = np.array(nulls[ch], float)
            block["channels"][ch] = dict(
                null_mean=round(float(v.mean()), 4),
                null_spread=round(float(v.max() - v.min()), 4),
                null_sd=round(float(v.std(ddof=1)), 4),
                observed_median=obs[ch]["median"],
                observed_min=obs[ch]["min"],
                n_folds_below_1=len(obs[ch]["folds_below_1"]))
        # ⚑ THE COMPARISON THE CLAIM NEEDS: KMP vs k-NN, against the floor of
        # the wider of the two channels' nulls.
        k = block["channels"]
        gap = k["kmp_eq26"]["observed_median"] - k["knn_distk"]["observed_median"]
        flo = max(k["kmp_eq26"]["null_spread"], k["knn_distk"]["null_spread"])
        block["kmp_vs_knn"] = dict(
            gap_median=round(float(gap), 4), floor=round(float(flo), 4),
            ratio=round(float(abs(gap) / max(flo, 1e-12)), 3),
            resolvable=bool(abs(gap) > flo),
            reading=("the KMP's amplification median MINUS the k-NN distance "
                     "proxy's, against the wider of the two control nulls"))
        res[arm] = block

    doc = {
        "test": "D3 — control floor for the eq.26 amplification gate (§132.6)",
        "status": "MEASUREMENT — a floor, not a result. No fit; derived from "
                  "d3_amplification's OWN volume-matched control draws.",
        "frozen": dict(
            source=str(SRC),
            construction="leave-one-control-out amplification over the existing "
                         "volume-matched control draws",
            formula="amp = (uncertainty / control_mean) / (error / control_mean)",
            read="PEAK-TO-PEAK spread of the null draws (§97)",
            covers="training- and test-composition noise, NOT body identity — "
                   "which is the effect amplification exists to measure",
            caveat="knn_var's controls are ~1e-6; a ratio on a near-zero "
                   "denominator is unstable and its null is expected to be wide"),
        "arms": res,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(doc, indent=1))

    for arm, b in res.items():
        print(f"\n=== arm: {arm}  ({b['n_controls']} control draws) ===")
        print(f"{'channel':<12}{'null mean':>10}{'null spread':>13}"
              f"{'observed med':>14}{'folds<1':>9}")
        for ch, d in b["channels"].items():
            print(f"{ch:<12}{d['null_mean']:>10.3f}{d['null_spread']:>13.3f}"
                  f"{d['observed_median']:>14.3f}{d['n_folds_below_1']:>9d}")
        kv = b["kmp_vs_knn"]
        print(f"  KMP - kNN median gap {kv['gap_median']:+.3f}  floor "
              f"{kv['floor']:.3f}  -> {kv['ratio']:.2f}x  "
              f"{'RESOLVABLE' if kv['resolvable'] else 'INSIDE THE FLOOR'}")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
