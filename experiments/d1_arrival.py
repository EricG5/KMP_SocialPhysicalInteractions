"""Tier 1.2 — re-score D1 against the OBSERVED-FIST arrival metric.

Plan: ``notes/TIER1_D1_PLAN.md`` §1.2.  Sibling of ``experiments.d1_kmp``; the
only change made there is the parity-gated extraction of ``comparators``, so
every prior number stays reproducible (``notes/d1/D1_1_kmp.json`` regenerates
bit-identical).

What this replaces, and why
----------------------------
The record's timing number is ``sync_ms`` — |t90(pred) - t90(true)| where each
profile crosses 90 % of **its own** final displacement.  Tier 0.4 showed that
metric *improves* off-support (50 ms on block C, 33 ms on F, against a 67 ms
in-support reference) while every other metric degrades, because a badly scaled
prediction still crosses 90 % of its own final value at about the right moment.
**A metric that gets better where the model gets worse cannot be primary.**  It
is also measured against a demonstrated EE that is 242 ms late by construction.

``eval.d1_arrival`` scores instead against an **external event**: the moment the
recorded fist reaches the robot's calibrated contact surface.  Construction,
censoring rule and scope conditions are frozen in that module's docstring.

This script does three things
------------------------------
1. **Calibrates the contact surface** and reports its dispersion — the metric's
   noise floor, quoted beside every number it produces.
2. **Validates the metric** before using it: how often ``t*`` is defined, what
   ``s₀`` comes to, how the never-arrives rule behaves.
3. **Re-scores the full clean-condition comparator set** (hold / const / sched /
   dist / kmp[sep] / kmp[sep,vel]) through **both** metrics, so the new numbers
   can be read against the ones the record currently quotes.

``score_condition`` is the shared scoring path; ``experiments.d1_degraded_comparators``
(Tier 1.1) imports it and runs it at both sensing rates.

PRE-REGISTERED EXPECTATIONS (frozen before the first run)
----------------------------------------------------------
* **|Δt| will be larger and less flattering than the 67 ms synchrony**, because
  it is measured against an external event rather than the model's own scaling.
  **This is not a regression.**
* The comparator ORDERING may change.  If ``dist`` beats ``kmp`` on Δt where it
  lost on synchrony, **that is the finding** and it gets reported as such.
* The perpendicular miss will be **floored by the contact-surface dispersion**
  for the better models; a 23.0 vs 33.8 mm approach-window difference is close to
  that floor and must be stated as such, not quoted as a clean margin.

Run: python3 -m experiments.d1_arrival
Outputs: console + notes/d1/D1_1_arrival.json
"""

from __future__ import annotations

import json

import numpy as np

from eval import d1_arrival as A
from eval import d1_folds as F
from eval import d1_metrics as M
from experiments.d1_kmp import (SUB, _tgt, augment_repaired, comparators,
                                in_pos, in_posvel_repaired)
from experiments.dataset_d1 import commit_frames, demos12, load_d1
from kmp_core.reactive import correspondence_gmr_reference, fit_reactive_kmp

OUT = "notes/d1/D1_1_arrival.json"
MODELS = ("hold", "const", "sched", "dist", "kmp")


def sc_index(T_sc: int) -> np.ndarray:
    """Scoring grid on a contact-INCLUSIVE take of ``T_sc`` frames.

    ``::SUB`` with the **contact frame forced in as the last sample**.  Without
    that, truth would be scored on a grid containing the meeting moment while the
    prediction stopped short of it, and the never-arrives rate would measure the
    grid rather than the model.
    """
    idx = list(range(0, T_sc - 1, SUB))
    if idx[-1] != T_sc - 1:
        idx.append(T_sc - 1)
    return np.array(idx, dtype=int)


SC_IDX = sc_index          # re-exported under the name the metric docstring cites


def to_base(disp: np.ndarray, p0: np.ndarray, R_base: np.ndarray) -> np.ndarray:
    """(3,N) commit-FRAME displacement -> (N,3) absolute EE position in base.

    The commit frame is rotated from base, so this rotation is not optional: a
    commit-frame displacement added straight to a base-frame origin is the axis
    permutation that took gate 3 from FAIL to PASS when it was fixed.
    """
    return (np.asarray(disp).T @ np.asarray(R_base).T + np.asarray(p0))


def score_condition(demos, demos_sc, times_sc, segs_sc, meta, input_fn,
                    label="", verbose=True):
    """Leave-one-take-out over every model, scored through BOTH metrics.

    ``demos`` are the contact-exclusive demos the KMP **trains** on (unchanged
    from the published fits); ``demos_sc`` the contact-inclusive copies used for
    the arrival grid.  The legacy ``d1_metrics`` column is computed on the
    published ``::SUB`` contact-exclusive grid so it reproduces the record; the
    arrival column is computed on :func:`sc_index`.  Two grids, stated, rather
    than one grid and a silent change to the legacy numbers.
    """
    cal = A.calibrate_contact_surface(meta)
    r_bar = cal["_r_bar"]
    frames = commit_frames(meta)
    rows = {nm: [] for nm in MODELS}
    arr = {nm: [] for nm in MODELS}

    for i in range(len(demos)):
        tr = [demos[j] for j in range(len(demos)) if j != i]
        te, te_sc = demos[i], demos_sc[i]
        p0, Rb = frames[i]

        kmp, _ = fit_reactive_kmp(
            tr, input_fn, _tgt, n_states=8, n_ref=120, lamda=1.0, lamda2=1.0,
            ref_builder=correspondence_gmr_reference)

        # ---- legacy grid: contact-exclusive, ::SUB (reproduces the record) ---
        s_in = input_fn(te)[:, ::SUB]
        pred = np.array([kmp.predict_mean(s_in[:, k])
                         for k in range(s_in.shape[1])]).T
        true = _tgt(te)[:, ::SUB]
        t = times_sc[i][:-1][::SUB]                  # drop the appended frame
        cmp_ = comparators(tr, te, true.shape[1])
        legacy = {"kmp": pred, "hold": np.zeros_like(true), **cmp_}
        for nm in MODELS:
            rows[nm].append(M.score(legacy[nm], true, t))

        # ---- arrival grid: contact-INCLUSIVE, contact frame forced last ------
        idx = sc_index(te_sc.shape[1])
        s_in_sc = input_fn(te_sc)[:, idx]
        pred_sc = np.array([kmp.predict_mean(s_in_sc[:, k])
                            for k in range(s_in_sc.shape[1])]).T
        true_sc = _tgt(te_sc)[:, idx]
        cmp_sc = comparators(tr, te_sc, len(idx), idx=idx)
        preds_sc = {"kmp": pred_sc, "hold": np.zeros_like(true_sc), **cmp_sc}
        tp = times_sc[i][idx]
        for nm in MODELS:
            arr[nm].append(A.score_arrival(to_base(preds_sc[nm], p0, Rb), tp,
                                           segs_sc[i], meta[i], r_bar))

    # Takes arriving under every NON-DEGENERATE model — the survivorship-free
    # comparison set.  ``hold`` and ``const`` never arrive by construction (one
    # parks at commit, the other is a constant), so including them empties the
    # set and hides the comparison it exists to protect.
    cmp_models = [nm for nm in MODELS if nm not in ("hold", "const")]
    common = [all(not arr[nm][i]["never_arrives"] for nm in cmp_models)
              for i in range(len(demos))]
    subs = F.subjects_of(meta)
    out = {"calibration": {k: v for k, v in cal.items() if not k.startswith("_")},
           "n_common_arriving": int(sum(common)),
           "legacy": {nm: F.aggregate_by_subject(rows[nm], subs) for nm in MODELS},
           "arrival": {nm: A.aggregate_arrival(arr[nm], common) for nm in MODELS},
           "per_take": {nm: arr[nm] for nm in MODELS}}

    if verbose:
        print(f"\n{label}")
        print(A.header() + f" | {'sync ms':>8s} {'appr mm':>8s} {'pos@c mm':>9s}")
        print("  " + "-" * 84)
        for nm in MODELS:
            a, l = out["arrival"][nm], out["legacy"][nm]
            print(A.fmt(nm, a) + f" | {l['sync_ms']:8.0f} "
                                 f"{l['rmse_approach_mm']:8.1f} "
                                 f"{l['endpoint_mm']:9.1f}")
        print(f"  (n common-arriving across sched/dist/kmp: "
              f"{out['n_common_arriving']})")
    return out


def main() -> int:
    segs, meta = load_d1(verbose=True, apply_exclusions=True)
    demos = demos12(segs, meta)
    times = [s["t"] for s in segs]

    segs_sc = [A.scoring_seg(s, m) for s, m in zip(segs, meta)]
    times_sc = [s["t"] for s in segs_sc]
    demos_sc = demos12(segs_sc, meta)

    cal = A.calibrate_contact_surface(meta)
    print("\nCONTACT-SURFACE CALIBRATION (the metric's noise floor)")
    print(f"  r_bar in EE coords (mm) : "
          f"{[round(v, 1) for v in cal['r_bar_ee_mm']]}")
    print(f"  |r| median / range (mm) : {cal['norm_median_mm']:.1f}  "
          f"[{cal['norm_range_mm'][0]:.1f}, {cal['norm_range_mm'][1]:.1f}]")
    print(f"  dispersion about mean   : median {cal['dispersion_median_mm']:.1f} mm, "
          f"p90 {cal['dispersion_p90_mm']:.1f}, max {cal['dispersion_max_mm']:.1f}")
    print("  -> the scalar separation spans 29-71 mm but the VECTOR dispersion is "
          f"{cal['dispersion_median_mm']:.1f} mm median:")
    print("     most of the scalar spread is DIRECTION, not magnitude. Quote the "
          "vector dispersion as the floor.")

    # ---- metric validation, before it is used for anything ------------------
    r_bar = cal["_r_bar"]
    val = []
    for s_sc, m in zip(segs_sc, meta):
        j = M.approach_onset((s_sc["p_ctrl"] - m["commit_pos"]).T)
        u = A.closing_axis(s_sc, m, j)
        s0 = A.standoff(s_sc, j, u, r_bar)
        g = A.gap(s_sc["p_obs"], s_sc["p_ctrl"], u, s0)
        val.append(dict(block=m["block"], s0_mm=s0 * 1e3,
                        min_g_mm=float(g[j:].min() * 1e3),
                        t_star_defined=bool(np.isfinite(A.crossing_time(g, s_sc["t"], j)))))
    nd = [v for v in val if not v["t_star_defined"]]
    s0s = np.array([v["s0_mm"] for v in val])
    print("\nMETRIC VALIDATION")
    print(f"  s0 along u (mm)         : median {np.median(s0s):.1f}  "
          f"[{s0s.min():.1f}, {s0s.max():.1f}]  "
          f"-> the fixture offset is mostly PERPENDICULAR to closing, so the")
    print("                            projection removes most of the 52 mm "
          "geometrically and s0 is a correction, not the whole term")
    print(f"  t* defined              : {len(val) - len(nd)}/{len(val)} takes "
          f"(contact-inclusive grid)")
    if nd:
        miss = sorted(v["min_g_mm"] for v in nd)
        print(f"  t* UNDEFINED on {len(nd)} takes, min g = "
              f"{[round(x, 1) for x in miss]} mm — "
              f"{sum(x < 10 for x in miss)} of them inside the "
              f"{cal['dispersion_median_mm']:.1f} mm dispersion floor")
        print("  these are EXCLUDED from Δt and the rate is reported; the excluded "
              "set depends only on ground truth,")
        print("  so it is identical for every comparator and every sensing "
              "condition — which is what keeps the comparison fair")

    out = {"scope": (
        "n=1 subject, leave-one-take-out, within-subject only. Every number "
        "carries the 1.378 mm registration term, the 242 ms instrumental lag, "
        "and the contact-surface dispersion floor reported under 'calibration'. "
        "The metric is an UPPER BOUND on the residual under a frozen partner: "
        "the recorded fist is partly a response to the demonstrated EE "
        "(accommodation ~50/50 at r~0.9), so replaying it against a predicted EE "
        "assumes the human would not have re-adapted, which they would have."),
        "frozen_expectations": [
            "|dt| will be LARGER and less flattering than the 67 ms synchrony "
            "because it is measured against an external event, not the model's "
            "own scaling; that is not a regression",
            "comparator ORDERING may change; if dist beats kmp on dt where it "
            "lost on synchrony, that is the finding",
            "the perpendicular miss is floored by the contact-surface dispersion"],
        "grids": {
            "legacy": "contact-EXCLUSIVE, ::SUB — reproduces the record",
            "arrival": "contact-INCLUSIVE, ::SUB with the contact frame forced "
                       "in as the last sample, so never-arrives measures the "
                       "model and not the grid"},
        "calibration": {k: v for k, v in cal.items() if not k.startswith("_")},
        "metric_validation": {"per_take": val,
                              "n_t_star_undefined": len(nd),
                              "s0_median_mm": float(np.median(s0s))},
        "conditions": {}}

    for nm, dm, dsc, fn in (
            ("kmp [sep]", demos, demos_sc, in_pos),
            ("kmp [sep,vel] stall-repaired",
             augment_repaired(demos, times),
             augment_repaired(demos_sc, times_sc), in_posvel_repaired)):
        res = score_condition(dm, dsc, times_sc, segs_sc, meta, fn,
                              label=f"CLEAN 240 Hz — input {nm}")
        out["conditions"][nm] = res

    print("\n" + A.READING)
    print(f"\nEvery number above is floored by the "
          f"{cal['dispersion_median_mm']:.1f} mm contact-surface dispersion "
          f"(p90 {cal['dispersion_p90_mm']:.1f} mm).")
    out["reading_rule"] = A.READING

    with open(OUT, "w") as f:
        json.dump(out, f, indent=2, default=float)
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
