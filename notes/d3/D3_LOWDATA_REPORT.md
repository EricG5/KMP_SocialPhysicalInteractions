# D3 — DATA EFFICIENCY AND THE ESTIMATOR: does the KMP earn its place when demonstrations are scarce?

> **Self-contained report, 2026-09-01.** Written to be read WITHOUT `kmp_development.md`; the
> full record is there as **§120** (Arm A) and **§121** (Arms C1/C2), and the frozen
> pre-registration is `W_LOWDATA_WORK_ORDER.md`.
> **Scope: D3 ONLY.** Ethics covers D3; D2 informs decisions and never appears in the paper.
> ⛔ **Adopts nothing.** `P0 [sep, closing]` remains the shipped input under every outcome below.
> ⛔ **§78 binds throughout:** these are offline proxies for fidelity to a recorded demonstration,
> **COMMANDED not executed**, scored against a **FROZEN partner**.

---

## 1. The empty cell this work was written to fill

After §91 (the k-NN gated fairly), §110 (the amplification gate does not replicate on D3) and
§118/§119 (at matched accuracy there is no readable smoothness difference), **the KMP's
estimator-specific case on D3 was thin.** Everything that survived was a statement about the
*framing* — commit-relative output, derived commit, zero enrollment — which a k-NN inherits free.

⚑ **But every one of those comparisons ran at FULL corpus volume** — ~5.9 × 10⁴ stored frames from
~253 takes. **That is the regime most favourable to a local averager and least favourable to a
global map, and it is not the regime pHRI LfD deploys in.** The open question was whether the
KMP earns its place when demonstrations are scarce — the case that matters for **an interaction
that is expensive to record.**

Two axes, both LOSO wherever a transfer claim is at stake:

* **Recruitment axis** — does the KMP's standing depend on the number of *bodies*? (Arm A)
* **Scarcity axis** — how few demonstrations reach the same performance, and does the answer
  differ between estimators? (Arms C1, C2)

---

## 2. What was run

| arm | question | training range | scoring | cells |
|---|---|---|---|---|
| **A** | bodies | `k ∈ {1,7}` bodies, `natural` + `volume_matched` (29 takes fixed) | LOSO | 4 |
| **C1** | within-person scarcity | `m ∈ {3,5,8,12,18}` takes/person — **529 → 4 760 frames** | fixed 1/3 held-out split | 20 |
| **C2** | cross-person scarcity | `m ∈ {1,2,3}` takes/body × 7 bodies = **7 / 14 / 21 takes TOTAL** | LOSO | 12 |

**Four take-selection rules**, all operating on a normalised design space
(`d_realized`, δ_y, δ_z, speed, standoff, start posture):

| rule | construction | answers |
|---|---|---|
| `bounds` | farthest-point sampling from the pool centroid | *"if you could only record ten, record these"* |
| `stratified` | proportional allocation across design cells | what a well-designed short session buys |
| `random` | uniform | the null the others are read against |
| `clustered` | a seed take plus its nearest neighbours | what a lazy session costs — negative control |

**Primary metric pair:** `arr∧face` (arrives AND lands on the prop face) and `place_mm`.
**Floors applied before anything was read:** `arr∧face` 3.59 pts pooled / 19.05 per fold;
`place_mm` 3.45 mm; approach RMSE 4.43 mm.

⚑ **Every gap is PAIRED** — KMP minus k-NN *within* a fit, same training set, same test takes —
and its null is the spread **of the gap**, never of either arm.
⚑ **The k-NN runs on an ORACLE `k`** (best-of-grid per fit), so **every gap below is a LOWER
bound on the k-NN's advantage.**

**Gates, all passed at 0.000e+00:** full-volume reproduction of the shipped artifacts per take per
metric; demonstration invariance; `k/pool` arithmetic; the `k=100` identity; fixed test set
byte-identical across every rule / volume / draw; and the degenerate rule cell (at `m = all` every
rule selects the same set, so every arm must agree exactly).

---

## 3. THE RESULT — the range is closed, and the estimator never wins

**36 cells, 3 → 253 demonstrations, within-person and cross-person, k-NN on an oracle `k`:
the KMP is never ahead beyond a floor, in any cell.**

**Arm C1 — within person (paired gap, KMP − k-NN, `arr∧face`):**

| m (frames) | bounds | stratified | random | clustered |
|---|---|---|---|---|
| 3 (~550) | −5.5 | −6.5 | −4.7 | **−0.7** |
| 5 (~900) | −5.3 | −8.3 | −3.5 | −5.4 |
| 8 (~1 500) | −13.4 | −11.5 | −10.3 | −5.8 |
| 12 (~2 300) | −6.7 | −9.4 | −8.2 | −9.0 |
| 18 (~4 200) | −7.7 | −8.5 | −9.3 | −9.5 |

Zero of 20 positive; best gap −0.68; the KMP leads in at most 31 % of fits in any cell.

**Arm C2 — cross person, LOSO, same test population as the shipped LOSO** (40 takes/fold,
demonstration 86.9):

| total takes | rule | design cells | KMP | k-NN* | gap |
|---|---|---|---|---|---|
| **7** | bounds | 3.2 | 78.1 | 85.9 | −7.8 |
| 7 | random | 4.2 | 71.9 | 76.0 | −4.1 |
| 7 | clustered | 1.9 | 71.6 | 74.5 | −2.9 |
| 7 | stratified ⚠ | **1.0** | 63.6 | 72.3 | −8.7 |
| **14** | **bounds** | 5.5 | **85.6** | **87.5** | **−1.9** |
| 14 | clustered | 2.7 | 75.3 | 80.1 | −4.8 |
| 14 | random | 5.9 | 69.3 | 79.0 | −9.7 |
| 14 | stratified | 2.0 | 62.5 | 73.1 | −10.6 |
| **21** | clustered | 3.0 | 81.8 | 82.3 | −0.5 |
| 21 | random | 6.6 | 75.5 | 82.4 | −6.9 |
| 21 | bounds | 6.1 | 75.3 | 80.6 | −5.3 |
| 21 | stratified | 3.0 | 72.0 | 78.8 | −6.7 |

⚑ **Why this is stronger than a flat null: it CLOSES the range.** The previous position ("the
framing is the contribution; the estimator choice is free") was established only at full corpus
volume, leaving open the most plausible objection — *"but the KMP would win with less data."*
It does not, anywhere from three demonstrations upward. **The contribution is the FRAMING,
at every training volume this corpus can reach.**

---

## 4. THE DATA-EFFICIENCY RESULT — selection beats volume, and beats estimator choice

⚑ **14 takes chosen at the design bounds — two per body, seven bodies, 5.5 % of the corpus —
reach `arr∧face` 87.5 against 89.1 for the full 253-take corpus.** That is **98 % of full-corpus
performance from 5.5 % of the data**, and it **matches the human demonstration's own 86.9** on
the same 320 test takes.

**`bounds` over `random`, absolute performance:**

| | KMP | k-NN |
|---|---|---|
| within-person, pooled over the grid | **+3.71** | **+4.21** |
| within-person at 3 takes | +6.7 | +7.5 |
| within-person at 5 takes | **+8.8** | **+10.5** |

Both pooled figures clear the 3.59-pt floor, and the low-volume figures are **larger than any
estimator gap in the same table.** Cross-person, `bounds` is best of four in absolute terms at
7 and 14 takes for **both** estimators.

⚠ **The rule ordering is NOT universal and must not be stated as one.** At 21 takes `bounds` is
not best (clustered 81.8 / random 82.4 lead). The claim that survives is the low-volume one.

**For the capture side this is the actionable line: at the volumes an expensive interaction can
afford, WHICH demonstrations you record matters more than how many, and far more than which
estimator consumes them.**

---

## 5. ⚠ ONE HYPOTHESIS, DELIBERATELY NOT A FINDING

For the KMP specifically, 14 curated takes beat all 253 — same folds, same 320 test takes:

| fold | KMP, 253 takes | KMP, 14 bounds | Δ |
|---|---|---|---|
| P1 | 57.5 | 90.0 | **+32.5** |
| P5 | 37.5 | 72.5 | **+35.0** |
| P6 | 70.0 | 82.5 | +12.5 |
| P3 / P7 | 95.0 / 77.5 | 97.5 / 80.0 | +2.5 |
| P2 / P4 | 97.5 / 95.0 | unchanged | 0.0 |
| P8 | 82.5 | 70.0 | −12.5 |
| **mean** | **76.6** | **85.6** | **+9.1**, 5/8 improved |

The two folds that fail worst at full volume are the two rescued, both beyond the **19.05
per-fold floor**; pooled +9.1 clears the 3.59 pooled floor. **The mechanism already exists in
the record — §86: the KMP fits a GLOBAL map, so one bad take corrupts its hold region
everywhere, while a k-NN averages locally and outvotes outliers.** §86 measured that as training
hygiene worth +1.1 to the KMP and 0.0 to the k-NN; this would be the same mechanism an order of
magnitude larger, and the k-NN correctly shows no such effect here (87.5 at 14 takes vs 89.1 at
253).

⛔ **DO NOT WRITE THIS AS A FINDING — it rests on ONE cell.** `bounds` is deterministic, so the
cell has 8 fits and **no draw spread**, and the neighbouring volumes do not replicate it:
`m=1` 78.1 and `m=3` 75.3 against the full corpus's 76.6 — non-monotone, only `m=2` clearly above.
**It is the strongest hypothesis this work produced and it needs its own pre-registered test:
curated selection at several volumes with stochastic near-bounds draws, so the cell has a null.**

---

## 6. Method findings that travel beyond this order

1. ⚑ **A fixed-`k` low-volume comparison manufactures a large fake KMP win.** Measured: at 28
   training takes an absolute `k = 100` collapses `arr∧face` **82.5 → 32.5** while the
   fraction-matched arm holds **82.5 → 80.0**. Same two models, opposite verdicts, decided by
   parameterisation alone. `k = 100` is 0.17 % of the full pool and 1.5 % of a thinned one.
2. ⚑ **But the optimal `k` is invariant in NEITHER parameterisation.** Median winning `k` =
   2, 2, 2, 1, 1 across `m` = 3→18, but **50** at full corpus; `k/pool` falls 12× inside the low
   range then rises again. **Fixing `k`, OR fixing `k/pool`, across volumes is confounded —
   best-of-grid is the only safe choice, and it is conservative because the oracle favours the
   baseline.**
3. ⚑ **A paired comparison needs a PAIRED null.** A per-arm within-fold spread and the
   paired-gap spread give different answers about power. In Arm A the per-arm spread was 30–36
   pts and the paired 20–29; both said the one-body cell was underpowered, and reading the mean
   alone (−0.4) would have looked like clean parity.
4. ⚑ **Report the fraction of fits favouring each arm beside the mean gap.** 11/32 versus 0/8 is
   what exposed one cell as noise-centred while the means looked like a monotone trend.
5. ⚑ **A selection rule can be degenerate at the boundary of its own parameter.** `stratified` at
   one take per body allocates to a single design cell for every body — a coordinated `clustered`
   draw wearing the wrong name. **Report the coverage a rule ACHIEVES, never what its name
   implies.**
6. ⚑ **Mean pairwise design distance is not coverage.** Farthest-point sampling maximises
   *distance* and can concentrate on extremes living in few cells: at 7 takes `random` reached
   4.2 design cells against coordinated `bounds`' 3.2 at nearly identical spread.
7. ⚑ **`n_ref` stops being a hyperparameter at low volume.** It moves the gap 5.9–6.1 pts against
   a ~5.0 gap — **any low-volume KMP number must state its `n_ref`.** Here the direction is
   conservative: the primary (120) is the KMP's best of {40, 80, 120}.
8. ⚑ **`np.ptp` raises on an empty slice where `np.mean` returns a readable `nan`.** A crash on
   an all-`None` fold was caught only because the reduction happened to be `ptp`.
9. ⚑ **Checkpoint the FITS before the derived summary** — a crash in a cheap reduction cost 32
   fits that were already paid for.
10. ⚑ **A hypothesis raised mid-run gets tested ONCE, on the complete grid.** *"The k-NN's
    advantage scales with coverage"* held at m=3, failed at m=5, held at m=8, failed at m=12 —
    2-of-4, a coin flip. Final test: pooled r = −0.03, per-m r sign-flipping (−0.96 → +0.65), and
    the pooled version is **mechanically confounded** with volume anyway (design spread falls as
    `m` rises by construction). **No support.**

---

## 7. What is writable, and what is not

**Writable:**

* The estimator question is **closed across the full range this corpus can reach** — 3 to 253
  demonstrations, within- and cross-person, with an oracle `k` for the baseline. The contribution
  is the **framing**, not the estimator, at every volume.
* **Selection beats volume at low volume**, and beats estimator choice roughly 2× at 3–5 takes.
* **14 well-chosen takes reach 98 % of full-corpus arrival performance and match the human
  demonstration** — a capture-design contribution, directly actionable for an expensive-to-record
  interaction.
* The **method findings in §6**, particularly the fixed-`k` confound and the
  neither-parameterisation-is-invariant correction.

**NOT writable:**

* ⛔ *"The KMP's advantage is a low-data advantage."* There is no KMP advantage at any volume.
* ⛔ *"14 curated takes beat 253"* as a finding — one cell, no draw spread, neighbours do not
  replicate (§5).
* ⛔ Any within-person result as a **transfer** claim. Zero per-user enrollment is a hard
  invariant; the within-person arm is an estimator-efficiency measurement only. ⚑ **Its LEVELS are
  also not comparable to the LOSO record** — its test set is drawn from train-admissible takes and
  is easier (the unfitted demonstration scores 95.6 there against 86.9 under LOSO, which is pure
  test-set composition since a demonstration cannot depend on training).
* ⛔ A universal rule ordering (§4).

---

## 7b. ⚑ PARITY CHECK — was the k-NN itself under-developed? (§122)

The k-NN entered as a comparator and became a candidate for adoption, so before any adoption
decision it was checked for the asymmetries above: **it had never had a P0-vs-P1-style input
investigation, its distance metric had never been scaled, and its neighbour mean had never been
weighted.** Measured metric shares were **sep_x 49.2 / sep_z 45.8 / sep_y 1.1 / closing 3.8 %** —
the velocity channel governing under 4 % of neighbour selection, set by unit accident.

**Result: nothing beats the shipped configuration.** Standardising costs **−7.2 pts** of
`arr∧face`, adding P1's `progress` channel −7.2, P4's `elapsed` −14.7, inverse-distance weighting
−6.2; the closing-weight sweep on the raw metric spans −2.5 to +0.0. ⚑ **Parity established —
the k-NN was already fairly developed and every comparison in this report stands as run.**

⚑ **Why standardising hurts:** it *equalises* channels, inflating `sep_y` (the lateral δ ladder,
mostly zeros) from 1.1 % to 25 % of the metric. **The raw metric accidentally down-weights exactly
the channel worth down-weighting. A small metric share is not a defect until it is tested.**

⚑ **But the velocity channel IS load-bearing.** Removing it from the shipped metric costs **8.1 pts**
(88.8 → 80.6, beyond floor, better on 5/8 folds) and **`v*` goes negative, −0.047 m/s — the arm
retreats at contact.** So `[sep, closing]` is the right input for the k-NN too, and ⛔ **its
advantage was NOT achieved without velocity.** Weight *above* zero is inert: `v*` spans 0.095–0.121
across `w ∈ {0.5…8}`, inside its own 0.0517 floor.

---

## 7c. ⚑ THE LAST CHANNEL — the gap input, given the k-NN its own `k` (§123)

§122 deferred one channel: `gap` is **closed-loop** (its value is a function of the arm's own
output), so it needs a rollout rather than a rescaling. That deferral is now closed, and the
reason it was deferred turned out not to hold — the closed-loop rollout is **0.006 s/take**,
measured. **26 880 predictions, 9.4 min, all four gates at 0.000e+00 on 320/320 takes.**

| arm | `k*` | `arr∧face` | Δ | `place` | jerk |
|---|---|---|---|---|---|
| **`Kp0` (control)** | 21 | **88.8** | — | 19.41 | 924 |
| `Kg ×0.5` | 21 | 89.1 | **+0.3** | 18.89 | 772 |
| `Kg ×1` | 55 | 86.9 | −1.9 | **18.04** | 565 |
| `Kg ×2` | 55 | 80.9 | −7.9 | 19.62 | 530 |
| `Kg ×4` | 89 | 69.1 | **−19.7** | 20.71 | 454 |

**The channel does nothing for the k-NN even when tuned.** +0.30 pts against a 3.59 floor,
**positive on 2 of 8 folds**, pairing spread 10.0 — noise with a sign. Under the *more generous*
per-fold oracle the control widens its lead (92.2 vs 91.6).

⚑ **§117.3 was right for a partly wrong reason.** It scored the channel at `k = 100`, which is not
the k-NN's operating point. Tuning lifts the **control** 1.3 pts and halves the gain
(+0.6 → **+0.3**). **A handicapped control biases the answer in the direction of the effect being
tested — it does not merely add noise.**

⚑ **And this corrects a generalisation §122 invited.** §122 found the velocity *weight* inert above
zero. Gap scale spans **19.7 pts**. So *"presence is everything, weight is nothing"* is a property
of the **velocity channel, not of the k-NN** — §116.2's *"the weight matters more than the idea"*
extends to the k-NN intact. **The contrast is channel-driven, not estimator-driven.**

⛔ **Nothing is adopted.** The gap channel is still worth **+6.5 pts to the KMP** (§116/§117) —
that is not withdrawn. What is established is the §116.6 reading sharpened: **the channel removes a
KMP-specific deficit rather than conferring a capability**, and it now holds against a k-NN tuned
on its own grid. ⛔ §118.3's abort failure on the gap arms (advance 234.9 mm vs 45.8) is **not
re-tested here.**

**k-NN input parity is now complete:** `progress`, `elapsed`, velocity weight, weighting scheme
(§122) and `gap` across five scales × 14 `k` (§123). **Nothing beats `P0 [sep, closing]` raw.**

---

## 8. What is open

**No pre-registered evaluation remains.** Everything frozen in the work order has run.

| # | open item | what it needs |
|---|---|---|
| 1 | **§5's hypothesis** — does curating a small training set beat a large one for the KMP? | a new pre-registration; stochastic near-bounds draws at several volumes so the cell has a null. **Cheap** (~1 h) and the strongest lead here |
| 2 | Why did **distance-to-support stop predicting error** on D3? | no analysis plan; localised to the second link, body count eliminated as the cause |
| 3 | Is body diversity required for the gap channel at all? | **a capture decision** — needs a corpus with high volume *per body* |
| 4 | **COMMANDED ≠ EXECUTED** | **hardware only.** Every jerk / overshoot / terminal-velocity number in the record is a *command*, scored against a frozen partner |

**The next priorities are the live/hardware list, not analysis** — the two first-hour checks
(is the commanded jerk executable; does the commanded back-off at contact survive a compliant
arm) and the single-arm feasibility trial.

---

## 9. Provenance

**Scripts** (siblings; no existing experiment was modified, so every prior number stays
independently reproducible): `experiments/d3_lowdata_cell.py` (shared runner, a verbatim fork of
the k-sweep fold loop), `d3_lowdata_select.py` (the four rules + coordinated cross-body
selection), `d3_lowdata_stage0.py` (gates), `d3_lowdata_curve.py` (Arm A), `d3_lowdata_thin.py`
(C1), `d3_lowdata_cross.py` (C2), `d3_lowdata_read.py` (verdicts), `d3_knn_input.py` (§122 parity),
`d3_knn_gap.py` + `d3_knn_gap_read.py` (§123 — ⚑ the rollout and scorer are **imported** from
`d3_phase_within`, not copied, so §117.3's loop body cannot drift from this one).

**Artifacts:** `notes/d3/knn_gap.json`, `knn_gap_read.json`, `knn_input.json`,
`notes/d3/lowdata_stage0.json`, `lowdata_curve.json`, `lowdata_thin.json`,
`lowdata_cross.json`, `lowdata_read.json`. All checkpointed per cell and resumable;
`--resummarise` rebuilds every derived section from raw per-fit aggregates without refitting.

**Pre-registration:** `W_LOWDATA_WORK_ORDER.md`, frozen before any code, amended A1–A5 against
what the code and corpus actually do (the amendments and their justifications are in its §8), with
Arm C added in §9 after Arm A returned and before any Arm C code was written.
