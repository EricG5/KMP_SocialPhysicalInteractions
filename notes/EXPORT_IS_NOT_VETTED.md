# ⚑ STANDING RULE — AN EXPORT IS NOT A QUALITY-CHECKED DATASET

*Written 2026-08-17, from the §86 finding. Applies to **every** corpus this workspace
consumes, present and future. Read it before fitting anything on newly-arrived data.*

## The rule

> **Exported data has NOT been checked for quality. Segmentation is not vetting.**
>
> An export that arrives pre-segmented has had its **boundaries** decided, not its
> **quality** judged. The capture side decides *where a take begins and ends*. Nobody has
> decided *whether the take is any good*. Those are different jobs, they are done by
> different people at different times, and **only the first one is visible in the file
> layout.**

## What it cost, so the rule has a price attached

Every D2 result in `kmp_development.md` §45–§85 — the KMP fit, the LOSO evaluation, the
baseline comparisons, the k-NN head-to-head, the prop-face table — was **fitted and scored
on all 290 segments with no take-level admission criterion at all.**

The mechanism was not carelessness about QC in general. It was specific and it is the part
worth remembering:

* The D2 export arrived with the **contact cut already applied** (D2-1: the cut is
  capture-side, and this workspace's job is to *verify* the offsets, not re-derive them).
* A take therefore arrived looking finished — trimmed, labelled, offset-verified.
* **That was tacitly read as the take having been vetted.**
* Track C had `fistbump_qc.py` with per-take rejects. D1 had `d1_protocol_check.py` scoring
  gates 1–10. **D2 had neither, for two months, and nobody noticed** — because the loader
  gate passed loudly and repeatedly.

## The near-miss that made it invisible

`experiments/dataset_d2.py` **does** compute per-take quality fields — `n_stall`,
`labelled_frac`, `hold_frac`, travel distances, the reproduced contact separation — and its
`verify()` asserts corpus-level counts, contact offsets and travel distances, and it is a
*good* gate: it caught the registration transform applied inverted, which every count and
label check had passed silently.

**But nothing downstream ever filtered on any of those fields.** They were computed and
printed. `d2_kmp.py` and `d2_loso.py` both take `load_d2`'s output whole.

> **A loader gate proves the LOADER. An admission gate proves the TAKE. Build both, and
> never let the first stand in for the second.**
>
> The failure mode is that a passing loader gate *feels* like a passing data-quality
> check. It is not one. It answers "did I read this correctly?", never "is this worth
> learning from?"

## Checklist for the next corpus that arrives

Before the first fit on any new export:

1. **Ask what the export decided and what it did not.** Segmentation, cuts, offsets and
   labels usually come decided. Quality almost never does. Write down which is which.
2. **Build the admission gate as a separate artifact from the loader gate**, with its own
   output JSON, and make a downstream consumer actually call it.
3. **Anchor every threshold physically** — on protocol or fixture geometry, never on the
   realized distribution. A bar read off the data it filters is the §77 failure mode
   wearing a QC costume.
4. **Check the behavioural axes, not only the instrumental ones.** On D1 the instrumental
   QC was the whole story (the sender stall). On D2 it does not bind at all — labelled
   fraction is **1.000** on every take and there is **one** stall corpus-wide — and the
   real defects are **behavioural**: bumps that missed the prop, and arms that lunged at a
   stationary human. **Assuming the D1 shape would have found nothing.**
5. **Score at least two independent failure families and check whether they overlap.** On
   D2, contact failures and coordination failures were **largely disjoint** (contact-only
   12, coordination-only 9, both 5) — so a single check would have passed nine takes in
   which the two agents were visibly uncoordinated. **If two families overlap completely,
   one gate is enough; if they are disjoint, both earn their place, and the overlap number
   is what proves it rather than asserts it.**
6. **Never quote a filtered TEST set as a result.** Filtering removes the takes every arm
   finds hardest, so every arm improves and the improvement measures nothing. Separate
   *training hygiene* from *bar movement* with a 2×2, and use an **unfitted control** (on
   D2, the demonstration itself) to price the easier test.

## Current state

* Gate: `experiments/d2_take_qc.py` → `notes/d2/take_qc.json` — **33/290 rejected (11.4 %)**.
* Effect: `experiments/d2_qc_effect.py` → `notes/d2/qc_effect.json` — training hygiene helps
  the KMP (+1.1) and does nothing for the k-NN (0.0); the demonstration's **+6.6** between
  scoring columns is the price of the easier test.
* **The shipped §72 / §80 numbers stand as published.** §86 amends them; it does not replace
  them. Whether the corpus is refiltered is a decision, not an analysis step — see
  `notes/d2/OPEN_ITEMS.md` item 6.

Full record: `kmp_development.md` **§86**.
