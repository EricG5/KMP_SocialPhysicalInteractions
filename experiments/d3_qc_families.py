#!/usr/bin/env python3
"""Phase 1.2 — how the three admission families overlap on D3.

Four independent ways a D3 take can be called bad -- three automatic, one human:

  CONTACT       `demo_on_face`  — the demonstration landed on the 50 x 86 mm face
  COORDINATION  `no_lunge` + `not_too_late` — the arm held, then launched, and
                the human had not already closed everything
  ABORT SCREEN  §102's cell-A operator-issue screen (a DIFFERENT population — it
                scores only the 32 aborts, so it is unioned into "automatic" for
                the verdict but reported separately in the Venn, because pooling
                it would change the other families' denominators)
  CAPTURE       the export's own `DEFECTS.md` register — a second observer,
                written at capture time, and free
  OPERATOR      Eric's noted takes (`notes/d3/operator_notes.json`)

⚑ PRE-REGISTERED READING (`D3_EVALUATION_PLAN.md` §1.2), frozen before running:
if the operator family is largely disjoint from both automatic ones it earns a
permanent place in the pipeline; if it is a subset, the automatic gate already
covers it and the finding is that the gate suffices.  **Both outcomes are
useful and neither is a failure.**

⛔ THE ASYMMETRY THAT MUST TRAVEL WITH EVERY NUMBER HERE.  The two automatic
families are **exhaustive** — every one of the 352 takes was scored.  The
operator family is **not**: Eric noted what he happened to notice, so a take's
ABSENCE from his list is not a judgement that it was fine.  Consequently:

  * "automatic caught k of the operator's n" is computable and meaningful;
  * "the operator caught k of the automatic family's m" is NOT a recall — the
    denominator is an audit that never happened;
  * ⛔ **no false-negative rate for the automatic gates can be estimated from
    this**, and any such figure would be an artefact of how many takes one
    person happened to write down.

§86's finding that the two AUTOMATIC families are largely disjoint is a
different statement and is unaffected — both of those are exhaustive.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

OUT = Path("notes/d3/qc_families.json")

PREREG = ("if the operator family is largely disjoint from both automatic "
          "families it earns a permanent place in the pipeline; if it is a "
          "subset, the automatic gate already covers it and the finding is "
          "that the gate suffices — both are useful, neither is a failure")


def main() -> int:
    qc = json.load(open("notes/d3/take_qc.json"))["per_take"]
    ops = json.load(open("notes/d3/operator_notes.json"))
    ab = json.load(open("notes/d3/abort_screen.json"))

    key = lambda r: f"{r['subject']}:{r['segment_idx']}"          # noqa: E731
    contact = {key(r) for r in qc if not r["gates"]["demo_on_face"]}
    coord = {key(r) for r in qc
             if not (r["gates"]["no_lunge"] and r["gates"]["not_too_late"])}
    operator = {f"{r['subject']}:{r['segment_idx']}" for r in ops["takes"]}
    # A fourth, cell-A-only automatic screen (§102) — reported, not merged: it
    # scores a different population, so pooling it would change denominators.
    # `roles` keys are already `<full subject>:<segment_idx>` — do not re-prefix.
    abort_drop = set(ab["roles"]["drop"])
    assert all(k.startswith("D3_") and k.count(":") == 1 for k in abort_drop), \
        f"abort_screen role key shape changed: {sorted(abort_drop)[:2]}"
    from dataset_d3 import _defects
    capture = {f"{k[0]}:{k[1]}" for k, v in _defects().items() if v.get("defect")}

    auto = contact | coord | abort_drop
    cells = dict(
        contact_only=sorted(contact - coord - operator),
        coordination_only=sorted(coord - contact - operator),
        operator_only=sorted(operator - contact - coord - abort_drop),
        operator_and_abort_screen=sorted((operator & abort_drop) - contact - coord),
        contact_and_coordination=sorted((contact & coord) - operator),
        contact_and_operator=sorted((contact & operator) - coord),
        coordination_and_operator=sorted((coord & operator) - contact),
        all_three=sorted(contact & coord & operator))

    art = dict(
        preregistered_reading=PREREG,
        asymmetry=("the two automatic families are EXHAUSTIVE (all 352 takes "
                   "scored); the operator family is NOT — absence from it is "
                   "not a judgement. No false-negative rate for the automatic "
                   "gates is estimable from this."),
        n_takes=len(qc),
        sizes=dict(contact=len(contact), coordination=len(coord),
                   operator=len(operator), automatic_union=len(auto),
                   abort_screen_drop=len(abort_drop)),
        venn={k: len(v) for k, v in cells.items()}, members=cells,
        operator_caught_by_automatic=dict(
            n=len(operator & auto), of=len(operator),
            takes=sorted(operator & auto)),
        capture_family=dict(
            n=len(capture), takes=sorted(capture),
            caught_by_automatic=sorted(capture & auto),
            n_caught_by_automatic=len(capture & auto),
            in_operator_list=sorted(capture & operator),
            note=("the export's DEFECTS.md is EXHAUSTIVE over what the capture "
                  "side chose to register, which is not the same as over takes")),
        operator_verdict=None, abort_screen_drop=sorted(abort_drop))

    caught = operator & auto
    frac = len(caught) / len(operator)
    art["operator_verdict"] = (
        "SUBSET — the automatic gate already covers the operator family"
        if frac == 1.0 else
        "LARGELY DISJOINT — the operator family sees takes the gates do not"
        if frac <= 0.34 else
        f"PARTIAL — the automatic gate caught {len(caught)} of {len(operator)}; "
        f"the rest pass and are KEPT (a note alone never removes a take)")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(art, indent=1))

    print(f"n takes {len(qc)}   contact {len(contact)}   coordination "
          f"{len(coord)}   operator {len(operator)}   automatic union {len(auto)}\n")
    print("three-family Venn:")
    for k, v in cells.items():
        print(f"  {k:26} {len(v):3d}  {v if v and len(v) <= 6 else ''}")
    print(f"\noperator notes caught by an automatic family: "
          f"{len(caught)}/{len(operator)}  {sorted(caught)}")
    print(f"VERDICT: {art['operator_verdict']}")
    print(f"\ncell-A abort screen (scores only the 32 aborts): {sorted(abort_drop)}")
    print(f"\ncapture-side DEFECTS.md family: n={len(capture)}")
    for k in sorted(capture):
        tags = [n for n, fam in (("contact", contact), ("coordination", coord),
                                 ("abort", abort_drop), ("operator", operator))
                if k in fam]
        print(f"  {k:24} caught by: {tags if tags else '— NOTHING'}")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
