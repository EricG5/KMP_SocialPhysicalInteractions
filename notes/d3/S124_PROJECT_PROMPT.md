# §124 — W-GATE-AUDIT: reproduction-gate coverage audit (verification only)

**Paste this into the claude.ai project. It is a delta note, not a document upload.**

## What ran and why

§123.7 earned a rule: *a reproduction gate must assert its own coverage.* It was earned the
hard way — a gate passed at **0.000e+00 over 44 of 320 takes and reported PASS**, because it
joined on `segment_idx`, which is unique *within* a subject but not across the corpus
(320 D3 takes carry 44 distinct values), collapsing the join 7:1. The conclusion did not
move, but the gate protecting it was nearly decorative.

§124 applies that rule **reflexively** to every reproduction gate in §99–§123.
⛔ **Verification only: no re-run, no re-score, nothing adopted, no result moved.**

## Result

**36 verification gates across 23 artifacts. All 36 opened. Every one reconciles.**

| class | n | meaning |
|---|---|---|
| ASSERTED | 4 | coverage is part of the `passes` condition |
| RECONCILED | 31 | denominator recoverable and correct; prose needed the fix |
| AT RISK | 1 | numeric denominator unrecoverable without re-running |

**Corpus denominator, derived independently of any gate** (from `take_qc.json`):
**352 recorded takes = 8 × 44**, minus **32 cell-A aborts** → **320 bump takes, 40 per fold**.

## Three findings

**1. §120.1's G1 reconciles exactly to its pre-registered expectation.**
`440 = 40 takes × 11 metrics`, where 40 is the fold's *full* complement; 40 matched on both
sides, 0 unmatched, on each of four arms; key is `(subject, segment_idx)` — the pair, so the
§123.7 fan-out cannot occur. **The defect was an unstated denominator in the prose, not the
gate.** Stage 0 is one fold of eight, which the prose also did not say. Both fixed.

**2. ⚑ G1 was RE-POINTED, and the work order's version never ran.**
`W_LOWDATA_WORK_ORDER.md` §206 defined G1 as *Arm B at `m = all` reproduces `loso_n8.json`
per fold*. **Arm B never ran** — superseded by Arm C, and `d3_lowdata_thin.py`, listed in the
order as the Arm B driver, was **rewritten as the Arm C1 driver**. The name carries onto a
strictly *stronger* reference (per take per metric rather than per fold). Legitimate, and the
same pattern as §118.1's re-pointing; what was missing was the note saying so. Work order NOT
retro-edited — its banner already records the supersession.

**3. ⚑ `segment_idx` alone appears in three joins and is safe in all three** — each is built
and consumed inside one subject's loop. **The key was never the defect; the key's scope not
matching the join's scope is.** That is why the audit had to read each site rather than grep
for the key.

⚠ **The one AT RISK: §121.1's G9** (the degenerate rule cell). Its set-identity half covers
all four selection rules and holds; its **numeric** half compares **two** of the four over an
**unrecorded** field count. It protects a control, and **none of §121.1's twenty all-negative
cells depends on it.** Recorded, not re-run.

## The rule, sharpened

⚑ **A reproduction gate's `passes` should be a function of its own set difference, not only of
its worst |Δ|.** `knn_k_sweep`'s gate is the model:
`passes = worst == 0.0 and not (set(ref) ^ set(mine))` — a dropped row *fails* it.
**Only 4 of 36 gates in the D3 record are written that way.**
⛔ **This is a build-it-in rule for the NEXT corpus, not a retrofit** — retrofitting the other
31 means re-running 23 artifacts to change no number, which is exactly the corpus-fatigue spend
the standing rule forbids. **No new §77 instance is logged, because no new failure was found.**

## What the audit does NOT cover, stated rather than left implicit

(a) Gates that exist only as a **printed line** and were never serialised are invisible to the
census. (b) It checks that each gate compared **what it claims, over a complete denominator** —
**not** that the gate was the *right* reference to choose. §116.9 (a gate binding on a stale
reference artifact) and §122.5 (a gate VOID because the reference contained no matching value)
are both **choice-of-reference** failures, and a coverage audit is structurally blind to them.

## Scope

⛔ **D3 only. D2 is not reportable** (ethics approval covers D3).
⛔ **§78 binds: COMMANDED not executed, scored against a FROZEN partner.**
⛔ **Nothing here re-opens an evaluation or changes a published number.**
