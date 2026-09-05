"""D3 Phase 2.1 — per-take ADMISSION QC, at D2's thresholds, unchanged.

§86's gate ported to D3.  **The thresholds are not re-derived and not re-tuned**
— they are physically anchored (the prop face, the CA-led protocol, the fixture
geometry), and re-deriving them on D3's realized distribution would destroy the
one thing this port is for: **a D2↔D3 admission rate that means the same thing on
both sides**.  D2 rejected **33 of 290 = 11.4 %**, and that is the number D3's
rate is read against.

The three gates, and what each is anchored on
----------------------------------------------
``demo_on_face``     margin ≥ 0 on the 50 × 86 mm face under the pass-2 latch
                     reference — the bump landed on the prop or it did not.
                     ⚑ **Scoped to bump takes: cell A is exempt by
                     construction.**  An abort is *defined* by not completing the
                     approach (an early-cue abort moves the EE 1–4 mm), so
                     scoring it against a landing test asks whether a take that
                     was told to stop stopped.  This scope follows the standing
                     pre-registration that aborts are held out and scored
                     separately, not a post-hoc rescue — but it was **found by
                     running**, because D2 had no cell A, and it is declared
                     here rather than folded in silently.  Cost: 5 of the 23
                     contact failures were early-cue aborts.
``no_lunge``         ``ca_wait_ms > 0``: CA-led means the arm holds its offer
                     until the human is approaching, so launching before OA
                     onset is a demonstrated lunge.
``not_too_late``     ``sep_at_ca_launch ≥ 100 mm``: the marker sits 46–53 mm
                     above the hand and the face is 50 mm tall, so below ~100 mm
                     the fist is already within one fixture-offset of the face
                     and the human has closed everything.

⚑ **The two families are separate ideas and D2 found them largely disjoint**
(contact-only 12, coordination-only 9, both 5).  A contact check alone passes
takes where the arm lunged at a stationary human — ``on-face %`` is a landing
test and is blind to how the landing was reached.  The overlap is recomputed
here rather than assumed.

⚠ WHAT EXCLUSION COSTS — unchanged from §86 and it binds here too
-----------------------------------------------------------------
1. **It moves the reference bar.**  Drop every take whose demonstration missed
   the face and the demonstration scores 100 % *by construction*.  ⛔ **Never
   quote a filtered TEST set as a result**; apply the gate to **training** and
   score on all (§86's recommendation).
2. **It is not free of the design.**  Levels are balanced within subject, so
   dropping takes can break level-completeness on a fold.  The per-cell damage
   is reported.
3. **Whether takes are removed is Eric's call.**  This module scores and
   reports; it does not rewrite the corpus.

⚠ **D3-specific caveat, and it is large.**  The ``demo_on_face`` gate inherits
the reference question raised in ``notes/d3/prop_face.json``: on D3 the
demonstration's on-face rate is **not robust to the reference** the way D2's was
(93.4 % under both), so this gate's rejection count carries that uncertainty.
It is reported under **both** references here for exactly that reason — not as
two results, but so the gate's sensitivity to an unresolved reference is visible
instead of hidden inside a single count.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as R

import eval.d1_arrival as A
from experiments.d2_arrival import sc_index
from experiments.d2_prop_face import (FACE_CENTRE, eval_instant, face_margin,
                                      landing, marker_in_prop)
from experiments.d3_contact_offset import run as offset_run
from experiments.dataset_d3 import load_d3, subjects
from experiments.features_d2 import featurize_take, onsets

OUT = Path("notes/d3/take_qc.json")

D2_REJECT_PCT = 11.4
D2_FAMILIES = dict(contact_only=12, coordination_only=9, both=5, total=33,
                   n_takes=290)

FROZEN = dict(
    gates=dict(
        demo_on_face=dict(rule="face_margin_mm >= 0", family="contact",
                          anchor="the 50 x 86 mm prop face under the pass-2 "
                                 "latch reference"),
        no_lunge=dict(rule="ca_wait_ms > 0", family="coordination",
                      anchor="CA-led: the arm holds until the human approaches"),
        not_too_late=dict(rule="sep_at_ca_launch_mm >= 100", family="coordination",
                          anchor="fixture geometry: marker 46-53 mm above the "
                                 "hand, face 50 mm tall"),
        no_post_arrival_retreat=dict(
            rule="ee_retreat_mm < 25", family="coordination",
            anchor="the prop face is 50 mm TALL, i.e. +/-25 mm about its "
                   "centre, and every miss in this corpus is vertical (§81). "
                   "A commanded withdrawal larger than the face's own "
                   "half-height means the EE has left the contact region by "
                   "more than the target's tolerance -- so the take teaches "
                   "'arrive, then reverse'.  ANCHORED ON THE FIXTURE, NOT ON "
                   "THE REALIZED DISTRIBUTION (§86).",
            measured="ee_retreat_mm = max_t ||p_ctrl(t) - p_ctrl(0)|| - "
                     "||p_ctrl(end) - p_ctrl(0)||, on the scoring segment. "
                     "3-D on purpose: an x-only 'curl' test is blind to a "
                     "retreat that is purely vertical, and the eye is keyed "
                     "on the ENDPOINT, not the path -- the three largest "
                     "retreats in D3 all end somewhere plausible and were "
                     "missed by visual inspection.",
            scope="bump takes only -- cell A (abort) withdraws BY DEFINITION "
                  "and is exempt, exactly as for demo_on_face"),
    ),
    thresholds_unchanged_from_d2=False,
    d3_added_gate=("no_post_arrival_retreat -- D2 had no such gate and did not "
                   "need one; D3's cell-Z take_idx 44 carries a scripted "
                   "post-arrival withdrawal on 6 of 8 subjects.  §127.13"),
    contact_gate_scope=("bump takes only — cell A (aborts) is exempt by "
                        "construction; an abort is defined by not completing "
                        "the approach"),
    d2_reference=dict(reject_pct=D2_REJECT_PCT, families=D2_FAMILIES),
    recorded_not_gated=dict(min_labelled_frac=0.99, max_stall_frames=0,
                            dt_max_ms=20.0),
    flagged_not_gated=["duration_s", "ee_travel_mm"],
    hazard="excluding takes moves the DEMONSTRATION's bar as well as the "
           "models'; apply to TRAINING, score on all",
)


def score_takes() -> list[dict]:
    off = offset_run()
    refs = {s: np.asarray(v, float) for s, v in off["reference_mm"].items()}

    subs = subjects()
    loaded = {s: load_d3(s) for s in subs}

    # The robustness reference: each subject's own demonstrated contact median,
    # combined leave-one-out.  Carried so the contact gate's sensitivity to the
    # unresolved reference question (notes/d3/prop_face.json) is visible rather
    # than hidden inside a single count — never as a second verdict.
    demo_ref = {s: np.median([
        R.from_quat(np.asarray(m["contact_state"]["q_ctrl"], float)).inv().apply(
            np.asarray(m["contact_state"]["p_obs"], float)
            - np.asarray(m["contact_state"]["p_ctrl"], float)) * 1e3
        for m in loaded[s][1]], axis=0) for s in subs}

    out = []
    for s in subs:
        segs, meta = loaded[s]
        r_loo = np.mean([demo_ref[o] for o in subs if o != s], axis=0)
        for sg, m in zip(segs, meta):
            f = featurize_take(sg, m)
            o = onsets(f)
            sc = A.scoring_seg(sg, m)
            idx = sc_index(len(sc["t"]))
            r = marker_in_prop(np.asarray(sc["p_obs"], float)[idx],
                               np.asarray(sc["p_ctrl"], float)[idx],
                               np.asarray(sc["q_ctrl"], float)[idx])
            marg = {}
            for name, rr in (("latch", refs[s]), ("demo_loo", r_loo)):
                xy, gap = landing(r, rr)
                k, reached = eval_instant(gap)
                marg[name] = dict(margin_mm=float(face_margin(xy[k][None])[0]),
                                  vert_mm=float(xy[k, 0] - FACE_CENTRE[0]),
                                  lat_mm=float(xy[k, 1] - FACE_CENTRE[1]),
                                  reached=bool(reached))
            is_abort = m["cell"] == "A"
            # §127.13 post-arrival retreat, 3-D, on the EE's own path.
            _pc = np.asarray(sc["p_ctrl"], float)
            _r = np.linalg.norm(_pc - _pc[0], axis=1) * 1e3
            ee_retreat_mm = float(_r.max() - _r[-1])
            g = dict(
                # Cell A is exempt from the landing test by construction.
                demo_on_face=bool(is_abort
                                  or marg["latch"]["margin_mm"] >= 0.0),
                no_lunge=bool(o["ca_wait_ms"] > 0.0),
                not_too_late=bool(o["sep_at_ca_launch_mm"] >= 100.0),
                no_post_arrival_retreat=bool(is_abort or ee_retreat_mm < 25.0))
            out.append(dict(
                subject=s, segment_idx=int(m["segment_idx"]),
                take_idx=int(m["take_idx"]), cell=m["cell"],
                speed_cue=m["speed_cue"], hand_start_cue=m["hand_start_cue"],
                realized_order_idx=int(m["realized_order_idx"]),
                export_defect=m["defect"],
                margin_mm=round(marg["latch"]["margin_mm"], 1),
                margin_demo_loo_mm=round(marg["demo_loo"]["margin_mm"], 1),
                vert_mm=round(marg["latch"]["vert_mm"], 1),
                lat_mm=round(marg["latch"]["lat_mm"], 1),
                demo_reached=marg["latch"]["reached"],
                ca_wait_ms=round(float(o["ca_wait_ms"]), 1),
                sep_at_ca_launch_mm=round(float(o["sep_at_ca_launch_mm"]), 1),
                frac_hold_ca=round(float(o["frac_hold_ca"]), 3),
                duration_s=round(m["duration_s"], 2),
                ee_travel_mm=round(m["ee_travel_mm"], 1),
                ee_retreat_mm=round(ee_retreat_mm, 1),
                min_labelled_frac=round(m["min_labelled_frac"], 4),
                n_stall=m["n_stall"], dt_max_ms=round(m["dt_max_ms"], 1),
                gates=g, is_abort=bool(is_abort),
                gate_demo_on_face_demo_loo=bool(
                    is_abort or marg["demo_loo"]["margin_mm"] >= 0.0),
                admit=bool(all(g.values())),
                fail=[k for k, v in g.items() if not v]))
    return out


def summarise(rows: list[dict]) -> dict:
    n = len(rows)
    gates = list(FROZEN["gates"])
    pct = lambda c: round(100.0 * c / n, 1)

    per_gate = {k: dict(n_fail=sum(1 for r in rows if not r["gates"][k]),
                        pct_fail=pct(sum(1 for r in rows if not r["gates"][k])))
                for k in gates}

    contact = {(r["subject"], r["segment_idx"]) for r in rows
               if not r["gates"]["demo_on_face"]}
    coord = {(r["subject"], r["segment_idx"]) for r in rows
             if not (r["gates"]["no_lunge"] and r["gates"]["not_too_late"])}
    families = dict(contact_only=len(contact - coord),
                    coordination_only=len(coord - contact),
                    both=len(contact & coord),
                    total=len(contact | coord),
                    n_takes=n,
                    disjoint_note="if the two families were the same takes, one "
                                  "gate would be enough")

    rej = [r for r in rows if not r["admit"]]
    bump = [r for r in rows if not r["is_abort"]]
    bump_rej = [r for r in bump if not r["admit"]]
    per_subject = {}
    for s in sorted({r["subject"] for r in rows}):
        sr = [r for r in rows if r["subject"] == s]
        per_subject[s] = dict(
            n=len(sr), n_reject=sum(1 for r in sr if not r["admit"]),
            pct_reject=round(100.0 * sum(1 for r in sr if not r["admit"])
                             / len(sr), 1),
            by_gate={k: sum(1 for r in sr if not r["gates"][k]) for k in gates},
            cells_damaged=dict(Counter(r["cell"] for r in sr if not r["admit"])))

    # Sensitivity of the contact gate to the unresolved reference question.
    alt = sum(1 for r in rows if not r["gate_demo_on_face_demo_loo"])
    ref_sensitivity = dict(
        n_fail_latch=per_gate["demo_on_face"]["n_fail"],
        n_fail_demo_loo=alt,
        n_disagree=sum(1 for r in rows if r["gates"]["demo_on_face"]
                       != r["gate_demo_on_face_demo_loo"]),
        note=("D2's on-face rate was 93.4 % under BOTH references (§81), so its "
              "gate did not depend on the choice. D3's does — this is the count "
              "of takes whose admission flips with the reference"))

    # Independent cross-check on the featurizer: `ca_wait_ms` is computed here
    # from the streams, while the export declares a median operator lead of
    # +0.41 / +0.50 / +0.49 s per session from its own pipeline.  The two are
    # differently defined, so agreement to ~0.1 s is a sanity check that
    # `features_d2.onsets` is behaving on D3, not an identity.
    export_lead_ms = {"D3_P1_Session": 410, "D3_P2_Session": 500,
                      "D3_P3_Session": 490}
    onset_check = {s: dict(
        ca_wait_median_ms=round(float(np.median(
            [r["ca_wait_ms"] for r in rows if r["subject"] == s])), 1),
        export_operator_lead_ms=export_lead_ms.get(s),
        delta_ms=round(float(np.median(
            [r["ca_wait_ms"] for r in rows if r["subject"] == s]))
            - export_lead_ms.get(s, np.nan), 1))
        for s in sorted({r["subject"] for r in rows})}

    return dict(
        n_takes=n, n_admitted=n - len(rej), n_rejected=len(rej),
        onset_cross_check=onset_check,
        pct_rejected=pct(len(rej)),
        # The comparable figure: D2 had no abort cell, so the bump-take rate is
        # what reads against its 11.4 %.
        bump_takes=dict(n=len(bump), n_rejected=len(bump_rej),
                        pct_rejected=round(100.0 * len(bump_rej) / len(bump), 1)),
        d2_reference_pct_rejected=D2_REJECT_PCT,
        per_gate=per_gate, families=families, per_subject=per_subject,
        reference_sensitivity=ref_sensitivity,
        instrumental_qc=dict(
            min_labelled_frac_min=round(min(r["min_labelled_frac"]
                                            for r in rows), 4),
            n_takes_with_stall=sum(1 for r in rows if r["n_stall"] > 0),
            dt_max_ms=round(max(r["dt_max_ms"] for r in rows), 1),
            note="recorded, not gated — as on D2, the QC that matters here is "
                 "behavioural, not instrumental"),
        rejected=[dict(subject=r["subject"], segment_idx=r["segment_idx"],
                       cell=r["cell"], fail=r["fail"],
                       margin_mm=r["margin_mm"], ca_wait_ms=r["ca_wait_ms"],
                       sep_at_ca_launch_mm=r["sep_at_ca_launch_mm"],
                       export_defect=r["export_defect"]) for r in rej],
    )


def main() -> int:
    rows = score_takes()
    summ = summarise(rows)
    b = summ["bump_takes"]
    print(f"admitted {summ['n_admitted']}/{summ['n_takes']} — rejected "
          f"{summ['pct_rejected']} % all takes; "
          f"{b['pct_rejected']} % on the {b['n']} BUMP takes "
          f"(D2, no abort cell: {D2_REJECT_PCT} %)")
    print("\nper gate:")
    for k, v in summ["per_gate"].items():
        print(f"  {k:16s} fail {v['n_fail']:3d}  ({v['pct_fail']} %)")
    f = summ["families"]
    print(f"\nfamilies: contact-only {f['contact_only']}, coordination-only "
          f"{f['coordination_only']}, both {f['both']}  "
          f"(D2: {D2_FAMILIES['contact_only']}/{D2_FAMILIES['coordination_only']}"
          f"/{D2_FAMILIES['both']})")
    print("\nper subject:")
    for s, v in summ["per_subject"].items():
        print(f"  {s:16s} {v['n_reject']:2d}/{v['n']} ({v['pct_reject']:4.1f} %)  "
              f"by gate {v['by_gate']}  cells {v['cells_damaged']}")
    rs = summ["reference_sensitivity"]
    print(f"\ncontact-gate reference sensitivity: {rs['n_fail_latch']} fail under "
          f"latch, {rs['n_fail_demo_loo']} under demo-LOO, {rs['n_disagree']} "
          f"takes flip")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(dict(
        test="D3 per-take admission QC at D2's frozen thresholds",
        status="FULL CORPUS — 8 of 8 subjects; scores and reports, does not rewrite "
               "the corpus",
        frozen_before_running=FROZEN,
        summary=summ, per_take=rows), indent=1))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
