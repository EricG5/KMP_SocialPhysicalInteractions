# Closing out the phase/proximity input — what is left before a final KMP decision

> **STATUS 2026-08-28: ALL WORK ORDERS COMPLETE — W-P0…W-P6. OFFLINE WORK IS CLOSED.**
> Result written up as `kmp_development.md` §117. **Verdict: nothing adopted;
> `P0 [sep, closing]` remains the shipped input.** W-P1b (the volume-matched
> control) was added mid-flight and **withdrew** W-P1's transfer reading.
> **Still open: W-P5 (D2 cross-corpus replication) and W-P6 (pre-registration
> for the next corpus)** — see the amended notes at the foot of this file.

**Written 2026-08-28.** Companion to `kmp_development.md` §116. Everything below is
offline and runnable in this workspace; nothing here needs the robot.

**Where the investigation stands.** Tiers 1–3 established that a closed-loop CA↔OA gap
channel improves arrival at no measured placement cost, and priced three operating
points (`P0`, `gap ×0.5`, `gap ×1`). Four reproduction gates pass at 0.000e+00. **Every
one of those numbers is LOSO.** Two things are therefore still missing before a final
decision can be defended: a **within-subject** read of the same arms, and a **matched
comparator** at the gap input.

---

## The five gaps, stated plainly

| # | Gap | Why it blocks the decision |
|---|---|---|
| 1 | **No within-subject comparison of the arms.** `kmp_w5.json` is a one-subject sanity read on the baseline input only. | Cannot separate *"the channel helps the map"* from *"the channel helps transfer."* If gap wins within-subject too, it is a better model; if it wins **only** LOSO, it is a **transfer** mechanism — a stronger and more specific claim, and the one that matches this project's contribution. |
| 2 | **The k-NN comparator reads the baseline input only** (`d3_phase_eval.py:225` builds the tree query from `in_p0`). | §91's standing rule: *a change applied to one arm must be applied to every arm before any column is read.* The gap arm currently beats a k-NN that was never given the channel. |
| 3 | **`gap ×0.5` was chosen post-hoc from a five-point sweep on the same eight bodies.** | This is a tuning result by construction. `×1` was pre-declared from the channel definition; `×0.5` was not. Un-fixed, the frontier cannot be reported as a selection. |
| 4 | **No frozen decision rule.** Three arms, six metrics, no pre-registered statement of which one decides. | With the numbers already visible, any rule written *after* reading them is retro-fitted. |
| 5 | **The §70 amplification gate does not discriminate on D3.** P0 is below 1 on 5/8 folds; gap ×0.5 is below 1 on the same 5/8. | §91 again: a metric that behaves the same for every arm prices the **corpus**, not the estimator. Either it is retired on D3 or the reason it fails here and passed on D2 is named. |

---

## Work orders, in order — do not reorder W-P0 and W-P1

### W-P0 — Freeze the decision rule. Costs nothing; must be first.

Write, into a JSON that the later scripts read rather than re-derive:

* **The primary metric** and the arms it ranks. Candidate: `arr∧face %` (arrives *and*
  lands on the face) as primary, with `accept %` (the measured tolerance band) as the
  companion that must not regress by more than a stated margin.
* **The tolerance-cost bar** — `overshoot > 10 mm` and `accept %` are the gap arms'
  only measured costs. State the maximum acceptable overshoot rate **before** looking
  at W-P1's table.
* **What a within-subject/LOSO disagreement means.** Pre-register the reading:
  *gap wins both* → better map; *gap wins LOSO only* → transfer mechanism, and that is
  the claim to write; *gap wins within-subject only* → overfitting to the training
  bodies, do not adopt.
* **The §77 trap that applies here:** `on-face %` is blind to an arm that never reaches
  the plane, and `accept %` rewards central tendency — **neither may be read alone**
  (`d3-metric-reading-traps`).

Deliverable: `notes/d3/phase_decision_rule.json`, written and committed **before**
W-P1 is run.

### W-P1 — Within-subject evaluation of the three arms. *The user-facing gap.*

`experiments/d3_phase_within.py`, a **sibling** of `d3_phase_eval.py` — do not edit
that file.

* **Folds:** K = 5 within each of the 8 subjects, stratified by cell so every fold
  carries the ladder. Admitted training takes per subject are 29–42
  (`admission.json:per_subject_train`), so each fit sees ~23–34 takes — thin, and that
  must be stated as the read's own scope condition.
* **Arms:** `P0`, `gap ×0.5`, `gap ×1`, plus `hold` / `dist` / `knn k=100` at the
  **matched input** (W-P2).
* **Held fixed and inherited unchanged:** the §57 gate at `GATE_C = 0.10` applied
  inside the rollout, the `input_sorted_gmr_reference` builder (order floor 0.000,
  §104), the frozen hyperparameters, hold subsampling, BUMP takes only.
* **Reproduction gate — the harness is proven against the shipped table by changing
  only the fold definition.** Run `P0` through the *same* script with LOSO folds and
  require it to reproduce `loso_n8.json` per fold at 0.000e+00. A within-subject
  harness with no shipped artifact to gate against otherwise proves nothing.
* **Degenerate cell (§97):** one setting where the arms must agree exactly — score
  `gap ×0` (channel present, weight zero) against `P0` and require 0.000e+00.

**Cost:** 8 × 5 × 3 = 120 fits on small training sets, plus 24 LOSO gate fits.
Run under `experiments/run_guarded.sh`.

### W-P2 — Matched comparators at the gap input. Rides along inside W-P1's run.

Build the k-NN tree on the **gap input** as well as on `in_p0`, and report both
columns. `dist` is a 1-D lookup on separation and is unaffected by construction —
say so rather than leaving it unexplained.

⚑ **Pre-register the uncomfortable outcome:** if a k-NN given the gap channel also
recovers the arrival gain, then — exactly as in §89.5 — the finding is about the
**input representation**, not about the KMP. That is still on-message for this project
(*bet on the framing, not the kernel*), and it is a different sentence from the one
currently written. Decide now which sentence each outcome licenses.

### W-P3 — Nested scale selection. The test that converts ×0.5 into a defensible choice.

`experiments/d3_gap_scale_nested.py`.

For each outer LOSO fold, select the gap scale by an **inner LOSO over the seven
training bodies only**, then score the selected scale on the held-out body. The test
body never participates in the choice.

Three outcomes, all informative, all pre-registered here:

* **Inner folds agree on a scale and the outer score matches the ×0.5 row** → the
  selection is real and reportable as a selected operating point.
* **Inner folds disagree** (different scale per fold) → the scale is **not identified
  at n = 8**. The honest ship is the **pre-declared `×1`**, with the sweep reported as
  a frontier and `×0.5` named as an observed but unselected optimum.
* **Nested score falls below the fixed-`×1` score** → selection is costing more than
  it buys; ship `×1`.

**Cost:** 8 outer × 7 inner × 5 scales ≈ 280 fits + the outer scoring fits.
The longest item on this list; run it overnight under the guard script.

### W-P4 — Resolve the §70 amplification gate on D3.

Read-only first. P0 and gap fail on the same five folds, so on D3 the gate currently
prices the corpus. Two things to establish before it is quoted or retired:

1. **Does the same code pass on D2?** `d2_knn_covariance.json` is the reference. If the
   D2 KMP passes and the D3 KMP does not, the gate is measuring something real about
   D3 (thinner per-body support, a different commit rule) and that is a **corpus
   finding**, not an arm finding.
2. **If it does not discriminate on D3, retire it there and say so** — §91's rule
   applied for the third time. Do not quote a gate that returns the same verdict for
   every arm.

⛔ Do **not** compare `cov_median` or `support_dist` across arms of different input
dimensionality (§90.3). Amplification is a ratio of ratios and is the only
cross-arm-comparable uncertainty quantity.

### W-P5 — *Optional, decide after W-P1/W-P3:* cross-corpus replication on D2.

Run the gap arm on D2's five bodies, LOSO, against the shipped D2 tables. This is the
only remaining **external-validity** check and it is the difference between "a result
on one corpus" and "a result replicated on two." It is also where §92's phase fault was
originally characterised, so it is the natural home for the mechanism claim.

**Held deliberately** until the within-subject and nested-selection results are in —
if the scale is not identified at n = 8, running it on n = 5 will not settle it either,
and the corpus-fatigue rule binds.

### W-P6 — Pre-registration for the next corpus.

Whatever W-P1–W-P3 return, the adopted configuration is **pre-registered against the
next corpus before it is run**, with thresholds frozen in the output JSON. Add it to
the capture-side list beside §98's three routes.

---

## Two things explicitly NOT on this list

* **A rate ablation of the gap channel.** The live decision is Vicon (§67), so this is
  a future-work bound, not a live constraint. ⚑ But state the argument honestly in the
  write-up rather than dismissing it: **half of the gap is self-generated** (the arm's
  own last command) and **half is mocap** (the fist), so it is *less* rate-exposed than
  closing speed but **not immune** — and nobody has measured it. One cheap 26 Hz run is
  available if a reviewer asks; do not claim immunity without it.
* **Any new metric.** The apparatus is already more thorough than the venue expects.
  The metrics above all exist and are already gated.

---

## Sequencing

```
W-P0  (write the rule)          — minutes, do first
W-P1 + W-P2  (one run)          — ~30 min guarded
W-P3  (nested selection)        — overnight guarded
W-P4  (read + one check)        — ~1 h
   → DECISION: which arm ships, on the frozen rule
W-P5  (D2 replication)          — only if the decision is stable
W-P6  (pre-registration)        — writing, no compute
```

**The decision cannot be made before W-P0, W-P1 and W-P3 are all in.** Two of the five
gaps above are hygiene failures that would be found by a reviewer (the unmatched k-NN,
the post-hoc scale) and one is the user-facing comparison that has not been run at all.


---

## AMENDED AFTER THE RUNS (2026-08-28)

**W-P0 done** — `notes/d3/phase_decision_rule.json`, with a *blindness declaration*
naming what was already visible.
**W-P1 done** — `notes/d3/phase_within.json`, three gates at 0.000e+00.
**W-P1b ADDED and done** — `notes/d3/phase_volume.json`. Not in the original plan;
added because the within/LOSO comparison is **not volume-matched**. It withdrew
W-P1's reading, which is why it was worth running.
**W-P2 done** — `notes/d3/phase_within_loso.json`. The k-NN had never been given
the channel; giving it one adds +0.6 pts.
**W-P3 done** — `notes/d3/gap_scale_nested.json`. Scale **NOT IDENTIFIED** at n=8;
per-fold selection loses to its own fixed default by 4.7 pts.
**W-P4 done** — `notes/d3/phase_amplification_scope.json`. The §70 gate prices the
corpus on D3, not the estimator.

### ✅ ALL CLOSED — outcomes

* **W-P5 — RAN, and it is a NON-REPLICATION** (`notes/d2/phase_crosscorpus.json`, §117.7):
  **−5.84 / −5.52** against D3's +6.56. ⛔ **And its own design failed** — a total non-replication
  cannot discriminate volume from bodies. What it establishes is that **§116/§117 are a
  single-corpus finding**.
* **The `arr ∧ face` floor — MEASURED** (`conj_floor.json`, §117.1). Per-fold max 19.05, pooled 3.59.
* **The amplification question — ONE CANDIDATE ELIMINATED** (`amp_bodycount.json`, §117.8): body
  count is not the mechanism. §110's diagnosis stands.
* **W-P6 — RETARGETED.** There is no next corpus; it became **check 2b** in
  `HARDWARE_CHECKS_FIRST_HOUR.md`, pricing the gap arm's overshoot on the bench with no participant.

### Superseded plan text below (kept for the reasoning, not as a task list)

* ~~**W-P5 — D2 cross-corpus replication.**~~ ⚑ **Its value went UP, not down.** §117.2
  showed the gain is volume-contingent and D3 cannot say whether body diversity is
  additionally required. **D2 is 290 takes over 5 bodies against D3's 289 over 8** —
  near-identical volume, different body count. That is the closest thing to the
  missing 2×2 cell this project owns, and it is the one comparison that could
  separate volume from diversity without a new recording.
* **W-P6 — pre-registration for the next corpus.** ⚑ Pre-register **BOTH** `x1` and
  `x0.5`, with **`accept %` as the declared discriminator** — the arms fail on
  different axes (`x1` tolerance, `x0.5` provenance) and D3 resolved the deciding
  bar to within one-sixth of a single take.
* **The open question §117.4 names, not answers:** why the amplification gate
  passes on D2 and fails on D3. Not diagnosed; a simple thinness explanation does
  not fit.
