#!/usr/bin/env python3
"""Does ``n_ref`` move the KMP on D3 **under the builder the reported set uses**?

⚑ WHY THIS EXISTS — a hole in the crossing, not a new idea.  ``n_ref`` has been
swept on D3 twice and BOTH sweeps ran under the RETIRED builder:

* **§104 test A** — {60,120,240,480} on two folds, under
  ``correspondence_gmr_reference``.  Its own pre-registered prediction was NOT
  met, and §104.3 records why the design was weak: *the statistic under test was
  itself a dispersion* (a range over 4 draws), whose sampling variance shrinks
  like log n.  §104.4 logged the LEVELS moving (P6 approach RMSE 20.79 -> 15.73)
  as "incidental and out of scope".
* **§121.6** — {40,80,120} at LOW volume, where ``n_ref`` moved the KMP-kNN gap
  by 5.86-6.14 against a gap of ~4.97.  Rescued only by DIRECTION (120 is the
  KMP's best of the three, so the null was conservative, not manufactured).

⛔ **Neither touches the shipped configuration.**  Every number in the reported
set (§128.8) is fitted with ``input_sorted_gmr_reference`` (§127.12), and the
only invariant-builder cell anywhere is §104's test B at ``n_ref = 120`` — a
single point with no neighbours.  This module fills the row.

⚑ AND IT IS CHEAPER THAN §104's, not more expensive.  Under the invariant
builder the order floor is EXACTLY 0.000 (§104 test B, §130.4), so **one fit per
cell is the whole measurement** — no shuffles, no draws.  8 folds x 4 n_ref = 32
fits, against §104's 2 folds x 4 n_ref x 4 orderings.

PRE-REGISTERED, FROZEN BEFORE RUNNING
-------------------------------------
QUESTION (single, and it is a DECISION question, not a discovery one): does
``n_ref`` move any primary metric further than that metric's own volume-matched
control floor at LOSO volume?

PREDICTION: **NO on every metric.**  §58 found ``n_ref`` flat on D2 across a 4x
range (0.3 mm approach RMSE), and D3 is the same corpus scale.

FALSIFIER: any primary metric moving beyond its floor.  If that fires, ``n_ref``
is a LIVE hyperparameter on D3, §121.6's caveat HARDENS from a low-volume
footnote to a standing one, and every KMP number in the record must state its
``n_ref``.

⛑ FLOORS ARE READ LIVE from ``knn_k_sweep_recut.json``'s own control spread —
never hardcoded.  §128.9 is the whole reason: eleven stale constants, one of
which flipped a headline when it was finally made live.  §130.4 adds the
matching requirement: these fits use the ORDER-INVARIANT builder, so the floor
must be the volume-matched CONTROL spread and NOT ``d3_order_floor_v2``'s order
floor, which was measured on a different estimator.

⛔ NOTHING IS ADOPTED HERE.  ``d2_kmp.KMP_KW`` is overridden per cell and
restored.  A change to ``n_ref`` would be a METHOD CHANGE requiring its own
decision, and it carries a REAL-TIME COST: `d3_control_cost` measures the KMP
mean-only query at 0.698 ms median / 0.803 ms p99 for ``n_ref = 120`` against a
4.167 ms budget at 240 Hz, and that cost is ~linear in ``n_ref``.  The predicted
p99 at each swept value is reported so the accuracy question and the deadline
question are never read apart.

⛔ COMMANDED, not executed (§78).

    experiments/run_guarded.sh --mem 6G --slots 4 \
        python3 experiments/d3_recut_rerun.py d3_nref_sweep
⛔ NEVER directly — bare execution silently scores the SHIPPED cut (§127.11).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import experiments.d3_loso as L                                    # noqa: E402
from experiments.d3_admission import sets                          # noqa: E402
from experiments.d3_contact_offset import run as offset_run        # noqa: E402
from experiments.d3_loso_n8 import _load                           # noqa: E402
from experiments.d3_ref_construction import (                      # noqa: E402
    input_sorted_gmr_reference,
)

OUT = Path("notes/d3/nref_sweep.json")

N_REFS = (60, 120, 240, 480)      # §104's grid, so the two are comparable
PRIMARY = 120                     # the shipped value (§58), the reference cell

# §d3_control_cost, measured at n_ref=120 on this workstation.  Reported as a
# SCALING, never as a robot measurement — the ratios transfer, the ms do not.
COST_AT_120 = dict(median_ms=0.6978, p99_ms=0.8031, budget_ms=4.1666666666666667)

METRICS = ("rmse_approach_mm", "frac_err_approach", "on_face_pct",
           "arrives_and_on_face_pct", "cov_median", "endpoint_mm",
           "perp_median_mm", "never_arrives_rate")

# metric -> key in knn_k_sweep's control spread.  ⛔ A metric with no measured
# floor is reported WITHOUT a verdict rather than judged against a borrowed one
# (§128.9 / §130.5: borrowing a floor from another estimator is the error this
# whole family of scripts exists to stop repeating).
FLOOR_KEY = dict(rmse_approach_mm="rmse_approach_mm",
                 on_face_pct="on_face_pct",
                 arrives_and_on_face_pct="arrives_and_on_face_pct")


def _floors() -> dict:
    p = Path("notes/d3/knn_k_sweep_recut.json")
    if not p.exists():                     # the harness redirects reads; if the
        p = Path("notes/d3/knn_k_sweep.json")   # redirect is armed this is dead
    d = json.loads(p.read_text())
    return {m: float(d["controls"]["spread"][k]) for m, k in FLOOR_KEY.items()}


def _cell_metrics(f: dict) -> dict:
    """Pull the reported-set metrics out of one ``L._fold`` return."""
    w, a = f["windowed"]["kmp_gated"], f["arrival"]["kmp_gated"]
    never = np.asarray(f["never_flags"]["kmp_gated"], bool)
    face = np.asarray(f["face_margin_mm"]["kmp_gated"], float) >= 0
    return dict(
        rmse_approach_mm=float(w["rmse_approach_mm"]),
        frac_err_approach=float(w["frac_err_approach"]),
        endpoint_mm=float(w["endpoint_mm"]),
        perp_median_mm=float(a["perp_median_mm"]),
        never_arrives_rate=float(a["never_arrives_rate"]),
        on_face_pct=float(f["on_face_pct"]["kmp_gated"]),
        # ⚑ the CONJUNCTION, formed per take.  §90.6: `on-face %` is a landing
        # test and is blind to an arm that never reaches the plane, so it never
        # travels alone.  §117.1 had to add `never_flags` for exactly this.
        arrives_and_on_face_pct=100.0 * float(np.mean(~never & face)),
        cov_median=float(f["cov_median"]),
        n_test=int(f["n_test"]), n_train=int(f["n_train"]))


def main() -> int:
    subs, subj, r_bars, args, meta = _load()
    refs = {s: np.asarray(v, float) for s, v in offset_run()["reference_mm"].items()}
    r_bar = np.mean([r_bars[s] for s in subs], axis=0)
    S = sets(meta)
    TR, SC = set(S["train"]), set(S["score"])
    # ⚑ identical to d3_loso_n8: BUMP takes only.  Cell A never reaches the
    # prop, so a landing test cannot score it; aborts stay in TRAINING.
    SC = {i for i in SC if meta[i]["cell"] != "A"}
    base_kw = dict(L.KMP_KW)
    floors = _floors()

    def fold(s, n_ref):
        te = np.array([i for i in np.where(subj == s)[0] if i in SC])
        tr = np.array([i for i in np.where(subj != s)[0] if i in TR])
        L.KMP_KW.clear()
        L.KMP_KW.update({**base_kw, "n_ref": n_ref,
                         "ref_builder": input_sorted_gmr_reference})
        try:
            return L._fold(*args, tr, te, r_bar, refs, subj)
        finally:
            L.KMP_KW.clear(); L.KMP_KW.update(base_kw)

    out = dict(
        test="does n_ref move the KMP under the ORDER-INVARIANT builder?",
        status="MEASUREMENT — nothing adopted",
        frozen=dict(
            question="does n_ref move any primary metric further than that "
                     "metric's own volume-matched control floor at LOSO volume?",
            prediction="NO on every metric — §58 found n_ref flat on D2 across "
                       "a 4x range (0.3 mm approach RMSE)",
            falsifier="any primary metric beyond its floor => n_ref is a LIVE "
                      "hyperparameter, §121.6's caveat hardens, and every KMP "
                      "number must state its n_ref",
            n_refs=list(N_REFS), primary_cell=PRIMARY,
            builder="input_sorted_gmr_reference (§127.12) — the builder the "
                    "REPORTED SET uses; both prior sweeps (§104 test A, §121.6) "
                    "ran under the retired correspondence_gmr_reference",
            one_fit_per_cell="the order floor is EXACTLY 0.000 under this "
                             "builder (§104 test B / §130.4), so shuffles would "
                             "measure a known zero",
            floors_source="notes/d3/knn_k_sweep_recut.json controls/spread — "
                          "read LIVE (§128.9), volume-matched at LOSO volume "
                          "under the SAME builder (§130.4)",
            floors=floors,
            no_floor_metrics="metrics with no measured control spread are "
                             "reported WITHOUT a verdict, never judged against "
                             "a borrowed floor (§130.5)",
            adopted="NOTHING — KMP_KW is overridden per cell and restored",
            cost_note="⛔ raising n_ref is not free: the KMP query cost is "
                      "~linear in n_ref against a 4.167 ms cycle at 240 Hz",
            commanded_not_executed=True),
        cost_projection={}, cells={}, deltas={}, verdict={}, gate={})

    for nr in N_REFS:
        scale = nr / 120.0
        out["cost_projection"][str(nr)] = dict(
            median_ms=round(COST_AT_120["median_ms"] * scale, 3),
            p99_ms=round(COST_AT_120["p99_ms"] * scale, 3),
            pct_of_cycle_p99=round(
                100.0 * COST_AT_120["p99_ms"] * scale / COST_AT_120["budget_ms"], 1),
            basis="LINEAR extrapolation of d3_control_cost's n_ref=120 "
                  "measurement — an ESTIMATE ON THIS WORKSTATION, not a robot "
                  "measurement, and it prices NOTHING ELSE in the loop")

    for nr in N_REFS:
        print(f"\n=== n_ref = {nr} ===", flush=True)
        per = {}
        for s in subs:
            m = _cell_metrics(fold(s, nr))
            per[s] = m
            print(f"  {s[3:5]}  rmse {m['rmse_approach_mm']:6.2f}  "
                  f"on-face {m['on_face_pct']:5.1f}  "
                  f"arr^face {m['arrives_and_on_face_pct']:5.1f}  "
                  f"cov {m['cov_median']:.4f}", flush=True)
        pooled = {k: round(float(np.mean([per[s][k] for s in subs])), 4)
                  for k in METRICS}
        out["cells"][str(nr)] = dict(per_fold=per, pooled=pooled)

    base = out["cells"][str(PRIMARY)]["pooled"]
    worst = {}
    for nr in N_REFS:
        if nr == PRIMARY:
            continue
        row = {}
        for m in METRICS:
            d = out["cells"][str(nr)]["pooled"][m] - base[m]
            e = dict(delta=round(d, 4))
            if m in floors:
                e.update(floor=round(floors[m], 4),
                         beyond_floor=bool(abs(d) > floors[m]),
                         frac_of_floor=round(abs(d) / floors[m], 3))
                worst[m] = max(worst.get(m, 0.0), abs(d) / floors[m])
            else:
                e["floor"] = None
                e["beyond_floor"] = None      # ⛔ no floor => no verdict
            row[m] = e
        out["deltas"][str(nr)] = row

    fired = sorted(m for m, v in worst.items() if v > 1.0)
    out["verdict"] = dict(
        metrics_with_a_floor=sorted(floors),
        worst_frac_of_floor={m: round(v, 3) for m, v in sorted(worst.items())},
        falsifier_fired=bool(fired), metrics_beyond_floor=fired,
        reading=(
            "⛔ FALSIFIER FIRED — n_ref is a LIVE hyperparameter on D3 under "
            "the reported builder. §121.6 hardens; every KMP number must state "
            "its n_ref, and the shipped 120 needs its own justification."
            if fired else
            "✅ NULL as predicted — no primary metric moves beyond its own "
            "volume-matched control floor across a 8x n_ref range. n_ref = 120 "
            "stands, §121.6's caveat stays scoped to LOW VOLUME, and n_ref is "
            "NOT a live risk to the online implementation."),
        scope="⛔ metrics WITHOUT a measured control spread carry no verdict "
              "and are reported for continuity only. ⛔ A null here is about "
              "the POOLED LOSO read; §121.6's low-volume effect is a DIFFERENT "
              "regime and is NOT retired by this.")

    # ---- reproduction gate: the n_ref=120 cell IS the reported LOSO arm ----
    p = Path("notes/d3/loso_n8_recut.json")
    if p.exists():
        ref = json.loads(p.read_text())["arms"]["invariant"]["folds"]
        dev = {}
        for s in subs:
            if s not in ref:
                continue
            a, b = ref[s], out["cells"][str(PRIMARY)]["per_fold"][s]
            dev[s] = dict(
                rmse=abs(a["windowed"]["kmp_gated"]["rmse_approach_mm"]
                         - b["rmse_approach_mm"]),
                on_face=abs(a["on_face_pct"]["kmp_gated"] - b["on_face_pct"]),
                cov=abs(a["cov_median"] - b["cov_median"]))
        mx = max((max(v.values()) for v in dev.values()), default=None)
        out["gate"] = dict(
            what="the n_ref=120 / invariant cell must reproduce loso_n8's "
                 "`invariant` arm fold-for-fold — same pool, same builder, "
                 "same hyperparameters, so any deviation is a harness fault",
            n_folds=len(dev), worst_abs_deviation=mx,
            passes=bool(mx is not None and mx < 1e-6), per_fold=dev)
    else:
        out["gate"] = dict(what="loso_n8_recut.json absent", passes=None)

    OUT.write_text(json.dumps(out, indent=1))

    print(f"\n{'n_ref':>7}" + "".join(f"{m[:11]:>13}" for m in METRICS))
    for nr in N_REFS:
        p_ = out["cells"][str(nr)]["pooled"]
        print(f"{nr:>7}" + "".join(f"{p_[m]:>13.4g}" for m in METRICS))
    print(f"\nDELTAS vs n_ref={PRIMARY}, as a FRACTION OF EACH METRIC'S FLOOR")
    for m, v in sorted(worst.items()):
        print(f"  {m:<28} worst {v:>6.3f} x floor ({floors[m]:.3f})"
              f"   {'⛔ BEYOND' if v > 1 else '✅ inside'}")
    print("\nCOST PROJECTION (workstation estimate, ~linear in n_ref)")
    for nr in N_REFS:
        c = out["cost_projection"][str(nr)]
        print(f"  n_ref {nr:>4}  p99 {c['p99_ms']:.2f} ms  "
              f"= {c['pct_of_cycle_p99']:.1f}% of the 240 Hz cycle")
    g = out["gate"]
    print(f"\nreproduction gate: {g.get('passes')}  "
          f"worst |dev| {g.get('worst_abs_deviation')}")
    print(f"\n{out['verdict']['reading']}\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
