"""Tier 1.4 — the accommodation split, with its spread and its magnitude dependence.

Plan: ``notes/TIER1_D1_PLAN.md`` §1.4.  Sibling; **``d1_protocol_check.py`` is not
touched**, so the frozen gate battery stays reproducible.  Geometry only — no
fitting.

Why now, rather than at D2
---------------------------
The ~50/50 split at r ≈ 0.9 is the strongest result on this corpus and is
nominated as plausibly **D2's headline**.  It is currently a **single pooled
number on one subject**, produced as ``1 + slope`` from the per-axis gate-3
regression over block B.  If the split varies systematically with displacement
magnitude, *"the split"* is not a constant and the planned D2 regression on
``functional_reach_mean`` needs a different model.  **Cheap to check now,
expensive to discover at n = 10.**

FROZEN DEFINITIONS (written before any number is read)
-------------------------------------------------------
Everything is in the **base frame** ``lbr_link_0``, matching gate 3: the commanded
commit offsets are in base, and the commit quaternion is a -90 deg rotation about
x, so a commit-FRAME correction has permuted axes and cannot be regressed against
those offsets axis-by-axis.

* ``O``  = commanded commit offset (mm, base).  Block B displaces **one axis at a
  time** at |O| in {40, 90} mm, two reps per cell.
* ``C``  = realized robot correction = ``p_ctrl[contact] - commit_pos``.
* ``C̄₀`` = the same quantity averaged over block A (the 9 undisplaced takes) —
  the zero reference.  This is what block A is *for*.
* **robot_share** (per displaced axis) = ``-(C_k - C̄₀_k) / O_k``.  1.0 = the robot
  absorbs the whole displacement (the human's contact point is invariant to where
  the robot commits); 0.0 = the human absorbs all of it (they simply follow the
  commit).
* **Preferred estimator: regress the absorbed DISTANCE on ``O``**, not the ratio.
  At small ``|O|`` the ratio's denominator vanishes and the per-take fraction
  explodes; the slope of ``-(C - C̄₀)`` against ``O`` is the same quantity, stably
  estimated.  The per-take ratio is reported as a **descriptive distribution
  only**.

A consistency check, NOT a second measurement
----------------------------------------------
The fist and the EE meet, so the fist's contact position satisfies
``H = commit_nominal + O + C`` up to the contact-surface offset.  Hence
``human_share = (H - H̄₀)/O = 1 + (C - C̄₀)/O = 1 - robot_share`` **algebraically**.
Computing it from the fist stream is therefore a check that the geometry and the
frames are right — it is *not* independent evidence for the split, and it must
not be presented as such.

KNOWN LIMITS, stated before the numbers
----------------------------------------
* **Two magnitudes only** (40 and 90 mm).  The magnitude dependence is a
  **two-point comparison, not a curve**.  D2's crossed levels have to span more
  if the dependence is to be identified.
* **Order is confounded.**  The 12 cells ran in fixed, **non-re-randomised**
  order, twice, inside a contiguous block.  Exogeneity of the displacement holds
  (it was experimenter-imposed); **order effects do not**.  The honest form of
  the headline stays *"exogenously assigned, order-confounded"*.
* **n = 1 subject.**  This is one body's split.

PRE-REGISTERED OUTCOMES
------------------------
* *Split flat in |O|* -> the pooled ~50/50 is a constant and the D2 plan to
  regress it on ``functional_reach_mean`` stands as written.
* *Split varies systematically with |O|* -> **the D2 headline needs re-specifying
  before recruitment**: the regressand is a function, not a scalar, and D2's
  commit-displacement levels must span enough magnitude range to identify it.
* Either way, **the per-take spread is quoted wherever the split is quoted.**

Run: python3 -m experiments.d1_accommodation
Outputs: console + notes/d1/D1_1_accommodation.json (+ .png)
"""

from __future__ import annotations

import json

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from eval import d1_metrics as M
from experiments.dataset_d1 import load_d1

OUT = "notes/d1/D1_1_accommodation.json"
PNG = "notes/d1/D1_1_accommodation.png"
C_BLUE, C_AQUA, C_RED, C_GREY = "#2a78d6", "#1baf7a", "#e34948", "#9aa0a6"


def _fit(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = x[ok], y[ok]
    if len(x) < 3 or x.std() < 1e-9:
        return dict(n=int(len(x)), slope=float("nan"), r=float("nan"))
    sl, ic = np.polyfit(x, y, 1)
    r = float(np.corrcoef(x, y)[0, 1])
    return dict(n=int(len(x)), slope=float(sl), intercept=float(ic), r=r,
                r2=r ** 2)


def main() -> int:
    segs, meta = load_d1(verbose=True, apply_exclusions=True)
    blocks = [m["block"] for m in meta]

    O = np.array([np.asarray(m["commit_offset_mm"], float) for m in meta])
    C = np.array([(s["p_ctrl"][-1] - m["commit_pos"]) * 1e3
                  for s, m in zip(segs, meta)])
    H = np.array([s["p_obs"][-1] * 1e3 for s in segs])
    isA = np.array([b == "A" for b in blocks])
    isB = np.array([b == "B" for b in blocks])

    C0 = C[isA].mean(axis=0)                    # zero reference, from block A
    H0 = H[isA].mean(axis=0)

    out = {"frozen_definitions": {
        "frame": "base (lbr_link_0), matching gate 3 — the commanded offsets are "
                 "in base and the commit quaternion permutes axes",
        "O": "commanded commit offset, block B displaces ONE axis at a time",
        "C": "realized robot correction = p_ctrl[contact] - commit_pos",
        "C0": f"block-A mean correction (n={int(isA.sum())}), the zero reference",
        "robot_share": "-(C_k - C0_k) / O_k on the displaced axis; 1 = robot "
                       "absorbs everything, 0 = human absorbs everything",
        "preferred_estimator": "slope of -(C - C0) regressed on O; the per-take "
                               "ratio is descriptive only because its "
                               "denominator vanishes at small |O|",
        "consistency_check": "human_share from the fist stream equals "
                             "1 - robot_share ALGEBRAICALLY (the two parties "
                             "meet), so it validates the frames, it is NOT an "
                             "independent measurement of the split"},
        "known_limits": [
            "two magnitudes only (40, 90 mm): the magnitude dependence is a "
            "TWO-POINT comparison, not a curve",
            "the 12 cells ran in fixed, non-re-randomised order, twice, inside a "
            "contiguous block: exogenous assignment holds, order effects do not",
            "n = 1 subject"],
        "C0_mm": C0.tolist(), "n_block_A": int(isA.sum()),
        "n_block_B": int(isB.sum())}

    # ------------------------------------------------- per-take robot share --
    rows = []
    for i in np.where(isB)[0]:
        k = int(np.argmax(np.abs(O[i])))
        if abs(O[i, k]) < 1e-6:
            continue
        rs = -(C[i, k] - C0[k]) / O[i, k]
        hs = (H[i, k] - H0[k]) / O[i, k]
        j = M.approach_onset((segs[i]["p_ctrl"] - meta[i]["commit_pos"]).T)
        ee_travel = float(np.linalg.norm(
            np.diff(segs[i]["p_ctrl"][j:], axis=0), axis=1).sum())
        fist_travel = float(np.linalg.norm(
            np.diff(segs[i]["p_obs"][j:], axis=0), axis=1).sum())
        rows.append(dict(
            take=int(i), axis="xyz"[k], O_mm=float(O[i, k]),
            absO_mm=float(abs(O[i, k])),
            absorbed_mm=float(-(C[i, k] - C0[k])),
            robot_share=float(rs), human_share_from_fist=float(hs),
            index_in_block=int(meta[i].get("index_in_block") or -1),
            order=int(np.sum(isB[:i])),
            ee_closing_share=float(ee_travel / max(ee_travel + fist_travel, 1e-9))))
    out["per_take"] = rows

    rs_all = np.array([r["robot_share"] for r in rows])
    ab = np.array([r["absorbed_mm"] for r in rows])
    oo = np.array([r["O_mm"] for r in rows])
    ao = np.array([r["absO_mm"] for r in rows])
    axes = np.array([r["axis"] for r in rows])

    print("\nACCOMMODATION SPLIT — pooled and per axis")
    print("  (robot_share: 1 = robot absorbs the whole displacement, "
          "0 = human absorbs it)")
    pooled = _fit(oo, ab)
    out["pooled_slope_fit"] = pooled
    print(f"\n  POOLED slope estimator : robot_share = {pooled['slope']:+.3f}  "
          f"(r {pooled['r']:+.3f}, n={pooled['n']})")
    print(f"  per-take ratio         : median {np.median(rs_all):.3f}, "
          f"sd {rs_all.std():.3f}, "
          f"IQR [{np.percentile(rs_all, 25):.3f}, "
          f"{np.percentile(rs_all, 75):.3f}], "
          f"range [{rs_all.min():.3f}, {rs_all.max():.3f}]")
    print("  ^ THE SPREAD IS THE POINT: quote it wherever the split is quoted.")
    out["per_take_ratio"] = dict(
        median=float(np.median(rs_all)), mean=float(rs_all.mean()),
        sd=float(rs_all.std()), p25=float(np.percentile(rs_all, 25)),
        p75=float(np.percentile(rs_all, 75)),
        min=float(rs_all.min()), max=float(rs_all.max()), n=len(rs_all))

    print(f"\n  {'axis':5s} {'n':>3s} {'slope':>8s} {'r':>7s} "
          f"{'ratio med':>10s} {'ratio sd':>9s}")
    per_axis = {}
    for a in "xyz":
        k = axes == a
        f_ = _fit(oo[k], ab[k])
        per_axis[a] = dict(fit=f_, ratio_median=float(np.median(rs_all[k])),
                           ratio_sd=float(rs_all[k].std()), n=int(k.sum()))
        print(f"  {a:5s} {int(k.sum()):3d} {f_['slope']:+8.3f} {f_['r']:+7.3f} "
              f"{np.median(rs_all[k]):10.3f} {rs_all[k].std():9.3f}")
    out["per_axis"] = per_axis

    # ------------------------------------------ magnitude dependence (2 pts) --
    print(f"\nMAGNITUDE DEPENDENCE — TWO POINTS ONLY "
          f"({sorted(set(ao.astype(int)))} mm), so this is a comparison, "
          f"not a curve")
    mag = {}
    for lev in sorted(set(ao)):
        k = ao == lev
        f_ = _fit(oo[k], ab[k])
        mag[f"{lev:.0f}mm"] = dict(n=int(k.sum()), slope=f_["slope"], r=f_["r"],
                                   ratio_median=float(np.median(rs_all[k])),
                                   ratio_sd=float(rs_all[k].std()))
        v = mag[f"{lev:.0f}mm"]
        print(f"  |O| = {lev:5.0f} mm  n={v['n']:2d}  slope {v['slope']:+.3f}  "
              f"ratio median {v['ratio_median']:.3f} (sd {v['ratio_sd']:.3f})")
    out["by_magnitude"] = mag

    ratio_vs_mag = _fit(ao, rs_all)
    out["ratio_vs_absO"] = ratio_vs_mag
    levs = sorted(mag)
    d_ratio = mag[levs[-1]]["ratio_median"] - mag[levs[0]]["ratio_median"]
    pooled_sd = float(rs_all.std())
    flat = bool(abs(d_ratio) < 0.5 * pooled_sd)
    out["magnitude_dependence"] = dict(
        delta_ratio_median=float(d_ratio), pooled_ratio_sd=pooled_sd,
        ratio_vs_absO_slope_per_mm=ratio_vs_mag["slope"],
        ratio_vs_absO_r=ratio_vs_mag["r"],
        verdict="flat" if flat else "varies",
        rule="flat if |delta median| < 0.5 * the pooled per-take sd — i.e. the "
             "between-level difference is small against the within-level scatter")
    print(f"  delta(ratio median) across levels = {d_ratio:+.3f}  vs pooled "
          f"per-take sd {pooled_sd:.3f}")
    print(f"  ratio vs |O|: slope {ratio_vs_mag['slope']:+.5f} /mm "
          f"(r {ratio_vs_mag['r']:+.3f}, n={ratio_vs_mag['n']})")
    print(f"  -> magnitude dependence: {out['magnitude_dependence']['verdict'].upper()}")

    # ------------------------------------------------------- order effects ---
    ordfit = _fit([r["order"] for r in rows], rs_all)
    out["order_effect"] = ordfit
    print(f"\nORDER EFFECT (the confound that does NOT go away with exogeneity)")
    print(f"  robot_share vs position within block B: slope "
          f"{ordfit['slope']:+.5f}/take, r {ordfit['r']:+.3f}, n={ordfit['n']}")
    print("  the 12 cells ran in fixed, non-re-randomised order, twice: the "
          "honest form of the")
    print("  headline stays 'exogenously assigned, ORDER-CONFOUNDED'. "
          "Randomise cell order in D2.")

    # --------------------------------------------------- consistency check ---
    hs = np.array([r["human_share_from_fist"] for r in rows])
    resid = float(np.median(np.abs(hs - (1.0 - rs_all))))
    out["consistency_check"] = dict(
        median_abs_residual=resid,
        note="human_share + robot_share should equal 1 by construction; this "
             "validates the frames and the contact geometry, it is NOT an "
             "independent measurement of the split")
    print(f"\nCONSISTENCY CHECK  median |human_share - (1 - robot_share)| = "
          f"{resid:.3f}")
    print("  (algebraically zero if the frames are right — a check, not evidence)")

    # ------------------------------------- closing-distance share (the lag) --
    ecs = np.array([r["ee_closing_share"] for r in rows])
    out["ee_closing_distance_share"] = dict(
        median=float(np.median(ecs)), sd=float(ecs.std()))
    print(f"\nEE SHARE OF THE CLOSING DISTANCE: median {np.median(ecs):.3f} "
          f"(sd {ecs.std():.3f})")
    print("  this is where the 242 ms operator lag is visible; the arrival "
          "metric explicitly does NOT price it")

    # ---------------------------------------------------------- verdict -----
    out["verdict"] = (
        "flat_in_magnitude__D2_headline_stands" if flat else
        "varies_with_magnitude__D2_headline_needs_respecifying")
    print(f"\nVERDICT: {out['verdict']}")

    # ------------------------------------------------------------- plot -----
    fig, ax = plt.subplots(1, 3, figsize=(14, 4.2))
    for a, c in zip("xyz", (C_BLUE, C_AQUA, C_RED)):
        k = axes == a
        ax[0].scatter(oo[k], ab[k], s=34, c=c, label=f"{a} (n={int(k.sum())})")
    lim = np.array([oo.min(), oo.max()])
    ax[0].plot(lim, pooled["slope"] * lim + pooled["intercept"], "-", c=C_GREY,
               lw=1.5, label=f"slope {pooled['slope']:+.2f}")
    ax[0].plot(lim, lim, "--", c="k", lw=.8, label="robot absorbs all")
    ax[0].plot(lim, 0 * lim, ":", c="k", lw=.8, label="human absorbs all")
    ax[0].set_xlabel("commanded offset O (mm)")
    ax[0].set_ylabel("absorbed by robot, -(C - C0) (mm)")
    ax[0].set_title("the split, as a slope\n(stable at small |O|)")
    ax[0].legend(fontsize=7)

    ax[1].scatter(ao + np.random.default_rng(0).normal(0, 1.5, len(ao)),
                  rs_all, s=34, c=C_BLUE, alpha=.8)
    ax[1].axhline(float(np.median(rs_all)), color=C_GREY, lw=1.2)
    ax[1].set_xlabel("|O| (mm)  [jittered]")
    ax[1].set_ylabel("per-take robot_share")
    ax[1].set_title(f"spread, and the 2-point magnitude test\n"
                    f"median {np.median(rs_all):.2f}, sd {rs_all.std():.2f}")

    ax[2].scatter([r["order"] for r in rows], rs_all, s=34, c=C_RED, alpha=.8)
    ax[2].set_xlabel("position within block B")
    ax[2].set_ylabel("per-take robot_share")
    ax[2].set_title(f"order effect\nslope {ordfit['slope']:+.4f}/take, "
                    f"r {ordfit['r']:+.2f}")
    for a_ in ax:
        a_.grid(alpha=.25)
    fig.suptitle("Tier 1.4 — the accommodation split: spread, magnitude "
                 "dependence, order", fontsize=11)
    fig.tight_layout()
    fig.savefig(PNG, dpi=130)

    with open(OUT, "w") as f:
        json.dump(out, f, indent=2, default=float)
    print(f"\nwrote {OUT} and {PNG}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
