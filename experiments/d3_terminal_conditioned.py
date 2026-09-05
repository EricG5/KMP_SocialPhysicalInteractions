#!/usr/bin/env python3
"""A — is `v_star` a VELOCITY statistic or a LAG statistic?  (§127.18)

⚑ WHY.  ``v_star`` is sampled at the DEMONSTRATION's ``t*`` on EVERY take,
whether or not the arm ever got there.  ``d3_contact_velocity`` says so in its
own header.  When ``v_star`` was defined, ``never_arrives`` was 0.163; under the
frozen combined cut it is **0.550**, so most samples are now taken from an arm
that is still mid-approach.  Measuring an arm that has not arrived and reporting
"arrives retreating" is §79's conflation — charging temporal lag as a velocity
deficit — in a new place.

⛔ THIS IS A RE-READ OF A CACHED ARTIFACT, NOT A REFIT.  It runs off
``phase_input_recut.json``'s per-take rows and adds no model.  Everything it
reports is a RE-PARTITION of numbers already published; if the partition is
empty on a fold, that is reported, never imputed.

GATE.  Unconditioned, this must reproduce the shipped pooled ``v_star`` for
every arm to 0.  If it does not, the partition is wrong, not the cache.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

SRC = Path("notes/d3/phase_input_recut.json")
OUT = Path("notes/d3/terminal_conditioned.json")

FROZEN = dict(
    question="does the negative terminal velocity survive conditioning on "
             "ARRIVAL, or is it an artifact of scoring un-arrived takes?",
    rule="arrived := not never_arrives, per take, per arm",
    pre_registered=(
        "If v_star on the ARRIVED subset is still <= 0, the retreat is REAL and "
        "the conflation caveat is bounded.  If it goes clearly positive, then "
        "'the models arrive retreating' is substantially a LAG statement and "
        "§127.15 must be amended."),
    reading=("⚑ the two subsets answer DIFFERENT questions and must never be "
             "differenced (§82): 'arrived' is conditional on success, so it is "
             "a BIASED-favourable subset — it is the arm's best case, not its "
             "average.  Report the arrived FRACTION beside every conditioned "
             "number or the number is unreadable."),
    demonstration_is_the_control="the demo is unfitted; its two subsets should "
                                 "differ far less than any model's",
)


def main() -> int:
    doc = json.loads(SRC.read_text())
    rows, summ = doc["rows"], doc["summary"]

    out, gate = {}, []
    for arm, rs in rows.items():
        v = np.array([r["v_star"] for r in rs], float)
        arrived = np.array([not r["never_arrives"] for r in rs], bool)
        bo = np.array([r["backoff_mm"] for r in rs], float)
        vp = np.array([r["v_peak"] for r in rs], float)

        def block(mask):
            if mask.sum() == 0:
                return dict(n=0, v_star=None, v_peak=None, backoff_mm=None,
                            retreating_pct=None)
            return dict(
                n=int(mask.sum()),
                v_star=round(float(np.nanmedian(v[mask])), 4),
                v_peak=round(float(np.nanmedian(vp[mask])), 4),
                backoff_mm=round(float(np.nanmedian(bo[mask])), 2),
                retreating_pct=round(100.0 * float(np.nanmean(v[mask] < 0)), 1))

        allb, arrb, notb = block(np.ones_like(arrived)), block(arrived), block(~arrived)
        out[arm] = dict(
            all_takes=allb, arrived=arrb, never_arrived=notb,
            arrived_frac=round(float(arrived.mean()), 3),
            # the quantity the whole test exists to produce
            v_star_shift_from_conditioning=(
                None if arrb["v_star"] is None
                else round(arrb["v_star"] - allb["v_star"], 4)))

        # ---- reproduction gate: unconditioned must equal the shipped summary
        ref = summ.get(arm, {}).get("v_star_mps")
        if ref is not None:
            gate.append((arm, ref, allb["v_star"], abs(ref - allb["v_star"])))

    worst = max((g[3] for g in gate), default=float("nan"))
    demo = summ.get("demonstration", {})
    doc_out = dict(
        test="A — v_star conditioned on ARRIVAL (§127.18)",
        status="cached re-read; no model fitted",
        frozen_before_running=FROZEN,
        source=str(SRC),
        arms=out,
        demonstration_reference=dict(
            v_star_mps=demo.get("v_star_mps"),
            retreating_pct=demo.get("retreating_pct"),
            note="unfitted control"),
        reproduction_gate=dict(
            what="unconditioned pooled v_star vs the shipped summary, per arm",
            n_arms=len(gate), worst_abs_delta=worst,
            passes=bool(np.isfinite(worst) and worst < 1e-9),
            detail=[dict(arm=a, shipped=r, here=h, delta=d) for a, r, h, d in gate]),
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(doc_out, indent=1, default=str))

    print(f"{'arm':30s} {'arr%':>6} {'v* all':>8} {'v* ARR':>8} {'v* not':>8} "
          f"{'shift':>7} {'retr%arr':>9}")
    for a, d in out.items():
        print(f"{a:30s} {100*d['arrived_frac']:6.1f} "
              f"{d['all_takes']['v_star']:8.4f} "
              f"{str(d['arrived']['v_star']):>8} {str(d['never_arrived']['v_star']):>8} "
              f"{str(d['v_star_shift_from_conditioning']):>7} "
              f"{str(d['arrived']['retreating_pct']):>9}")
    print(f"\ndemonstration v* {demo.get('v_star_mps')}  "
          f"retreating {demo.get('retreating_pct')} %")
    g = doc_out["reproduction_gate"]
    print(f"\nGATE {'PASS' if g['passes'] else 'FAIL'}  worst |Δ| {worst:.3e} "
          f"over {g['n_arms']} arms")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
