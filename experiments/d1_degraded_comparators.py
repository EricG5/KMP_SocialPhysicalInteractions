"""Tier 1.1 — the full comparator set under DEGRADED sensing.  ⚠ DECISION GATE

Plan: ``notes/TIER1_D1_PLAN.md`` §1.1.  Sibling of ``experiments.d1_kmp`` and
``experiments.d1_arrival``; the comparator constructions are **imported**, not
copied, so the degraded table scores the same baselines the clean table does.

The hole this fills
--------------------
Tier 0.2 reported the degraded condition for the KMP arms only: at 26 Hz / 50 ms,
``[sep]`` gives 142 ms and ``[sep,vel]`` **169 ms** — a **-27 ms** velocity
advantage against **+133 ms** clean.  Every metric degrades when velocity is
added to a degraded stream.  But it never scored **the actual competitor**: the
distance-keyed lookup ``dist`` has never been run under degradation at all, and
it is the baseline the KMP's margin is defined against.

**This decides what the contribution IS**, which is why it is a gate:

> If the lookup ALSO collapses degraded, the KMP keeps a margin and the story is
> *the learned map is what tolerates rate loss* — a robustness claim, stronger
> than the current fidelity claim.
>
> If the lookup holds up while the KMP's velocity advantage inverts, the timing
> claim is **conditional on Vicon-rate sensing**, and the seam must be justified
> on **placement** and **covariance honesty** instead.  Both are real claims;
> only one is currently written.  **State the one the data supports.**

Rules, all inherited and all binding
-------------------------------------
* **Shared-stream rule.**  Both channels are re-derived from the degraded stream.
  Never decimate a clean derivative.  ``d1_stall_pricing.degrade`` does the
  honest ZOH + transport-delay simulation on the separation rows; the stall
  repair then runs **on the degraded stream**, so the velocity channel is exactly
  what a deployed estimator would see.
* **The lookup is rebuilt from the degraded training separations**, not queried
  with a degraded input against a clean table.  A table keyed on a clean axis is
  a different — and unfairly good — model.  This is what ``comparators(..., )``
  receiving degraded ``tr`` and ``te`` achieves by construction.
* **Both metrics, one table.**  The Tier-1.2 observed-fist arrival metric is
  primary; legacy synchrony / approach RMSE / pos@contact are carried for
  continuity with the record.

KNOWN CONFOUND, carried explicitly rather than in prose only
-------------------------------------------------------------
A 50 ms input delay **partially compensates** the 242 ms operator lag, which is
why ``[sep]``-alone can *improve* under degradation.  Read the degraded rows as a
**direction, not a calibrated estimate**.  This is recorded in the output JSON.

Run: python3 -m experiments.d1_degraded_comparators
Outputs: console + notes/d1/D1_1_degraded_comparators.json
"""

from __future__ import annotations

import json

import numpy as np

from eval import d1_arrival as A
from experiments.d1_arrival import MODELS, score_condition
from experiments.d1_kmp import augment_repaired, in_pos, in_posvel_repaired
from experiments.d1_stall_pricing import DEG_HZ, DEG_LAT_S, degrade
from experiments.dataset_d1 import demos12, load_d1

OUT = "notes/d1/D1_1_degraded_comparators.json"


def main() -> int:
    segs, meta = load_d1(verbose=True, apply_exclusions=True)
    demos = demos12(segs, meta)
    times = [s["t"] for s in segs]

    segs_sc = [A.scoring_seg(s, m) for s, m in zip(segs, meta)]
    times_sc = [s["t"] for s in segs_sc]
    demos_sc = demos12(segs_sc, meta)

    # degrade the observed-fist channel; the EE side is analytic FK and is left
    # untouched (track-B invariant: degrade the mocap channel only)
    deg = [degrade(d, t) for d, t in zip(demos, times)]
    deg_sc = [degrade(d, t) for d, t in zip(demos_sc, times_sc)]

    out = {
        "scope": ("n=1 subject, leave-one-take-out. Every number carries the "
                  "1.378 mm registration term and the 242 ms instrumental lag."),
        "sensing": {"clean_hz": 240.0, "degraded_hz": DEG_HZ,
                    "degraded_latency_s": DEG_LAT_S},
        "known_confound": (
            "a 50 ms input delay PARTIALLY COMPENSATES the 242 ms operator lag, "
            "which is why [sep]-alone can improve under degradation. Read the "
            "degraded rows as a DIRECTION, not a calibrated estimate."),
        "rules": [
            "both channels re-derived from the degraded stream (shared-stream "
            "rule); the stall repair runs ON the degraded stream",
            "the dist lookup is rebuilt from the DEGRADED training separations, "
            "never queried with a degraded input against a clean table",
            "arrival metric primary; legacy synchrony carried for continuity"],
        "gate": (
            "if dist ALSO collapses degraded -> the learned map is what tolerates "
            "rate loss, and the contribution is robustness. If dist holds while "
            "the KMP's velocity advantage inverts -> the timing claim is "
            "conditional on Vicon-rate sensing and the seam is justified on "
            "PLACEMENT and covariance honesty instead. State the supported one."),
        "conditions": {}}

    arms = (
        ("clean 240Hz  [sep]", demos, demos_sc, in_pos, False),
        ("clean 240Hz  [sep,vel]", demos, demos_sc, in_posvel_repaired, True),
        (f"deg {DEG_HZ:.0f}Hz+{DEG_LAT_S * 1e3:.0f}ms [sep]", deg, deg_sc,
         in_pos, False),
        (f"deg {DEG_HZ:.0f}Hz+{DEG_LAT_S * 1e3:.0f}ms [sep,vel]", deg, deg_sc,
         in_posvel_repaired, True),
    )
    for label, dm, dsc, fn, need_v in arms:
        if need_v:                       # velocity derived from THIS arm's stream
            dm = augment_repaired(dm, times)
            dsc = augment_repaired(dsc, times_sc)
        out["conditions"][label] = score_condition(
            dm, dsc, times_sc, segs_sc, meta, fn, label=label)

    # ---------------------------------------------------------------- summary #
    print("\n" + "=" * 88)
    print("TIER 1.1 DECISION TABLE — the comparison that was never run")
    print("=" * 88)
    print(f"  {'model / condition':34s} {'min g mm':>9s} {'perp mm':>8s} "
          f"{'never%':>7s} | {'sync ms':>8s} {'appr mm':>8s} {'pos@c mm':>9s}")
    print("  " + "-" * 84)
    for label in out["conditions"]:
        for nm in MODELS:
            if nm in ("hold", "const"):
                continue
            a = out["conditions"][label]["arrival"][nm]
            l = out["conditions"][label]["legacy"][nm]
            print(f"  {nm + '  ' + label:34s} {a['min_g_pred_median_mm']:9.1f} "
                  f"{a['perp_median_mm']:8.1f} "
                  f"{a['never_arrives_rate'] * 100:7.1f} | {l['sync_ms']:8.0f} "
                  f"{l['rmse_approach_mm']:8.1f} {l['endpoint_mm']:9.1f}")
        print()

    # the gate, read off the numbers rather than asserted
    def g(label, nm, key, which="legacy"):
        return out["conditions"][label][which][nm][key]

    cl, dg = arms[1][0], arms[3][0]
    cl0, dg0 = arms[0][0], arms[2][0]
    verdict = {
        "dist_sync_clean_ms": g(cl, "dist", "sync_ms"),
        "dist_sync_degraded_ms": g(dg, "dist", "sync_ms"),
        "kmp_sync_clean_ms": g(cl, "kmp", "sync_ms"),
        "kmp_sync_degraded_ms": g(dg, "kmp", "sync_ms"),
        "kmp_sep_only_sync_degraded_ms": g(dg0, "kmp", "sync_ms"),
        "velocity_advantage_clean_ms": g(cl0, "kmp", "sync_ms") - g(cl, "kmp", "sync_ms"),
        "velocity_advantage_degraded_ms": g(dg0, "kmp", "sync_ms") - g(dg, "kmp", "sync_ms"),
        "kmp_min_g_clean_mm": g(cl, "kmp", "min_g_pred_median_mm", "arrival"),
        "kmp_min_g_degraded_mm": g(dg, "kmp", "min_g_pred_median_mm", "arrival"),
        "dist_min_g_clean_mm": g(cl, "dist", "min_g_pred_median_mm", "arrival"),
        "dist_min_g_degraded_mm": g(dg, "dist", "min_g_pred_median_mm", "arrival"),
    }
    # WITHIN-condition margins.  Absolute levels are NOT comparable across the
    # sensing conditions — the 50 ms delay partially cancels the 242 ms operator
    # lag, which is why several degraded numbers *improve*.  The gate turns on
    # the margin between models AT THE SAME sensing condition, which is immune to
    # that shift because both models see the same shifted stream.
    for tag, lab in (("clean", cl), ("degraded", dg)):
        verdict[f"kmp_vel_minus_dist_{tag}_sync_ms"] = (
            g(lab, "kmp", "sync_ms") - g(lab, "dist", "sync_ms"))
        verdict[f"kmp_vel_minus_dist_{tag}_appr_mm"] = (
            g(lab, "kmp", "rmse_approach_mm") - g(lab, "dist", "rmse_approach_mm"))
    for tag, lab in (("clean", cl0), ("degraded", dg0)):
        verdict[f"kmp_sep_minus_dist_{tag}_sync_ms"] = (
            g(lab, "kmp", "sync_ms") - g(lab, "dist", "sync_ms"))
        verdict[f"kmp_sep_minus_dist_{tag}_appr_mm"] = (
            g(lab, "kmp", "rmse_approach_mm") - g(lab, "dist", "rmse_approach_mm"))
    out["verdict_numbers"] = verdict
    print("GATE READ-OFF")
    for k, v in verdict.items():
        print(f"  {k:40s} {v:9.1f}")
    print("\n  Read the *_minus_* rows, not the levels: absolute degraded values "
          "shift because the 50 ms\n  delay partly cancels the 242 ms operator "
          "lag. Model-vs-model margins at the SAME sensing\n  condition are "
          "immune to that, because both models see the same shifted stream.")
    print("\n" + A.READING)
    print("\n" + out["known_confound"])

    with open(OUT, "w") as f:
        json.dump(out, f, indent=2, default=float)
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
