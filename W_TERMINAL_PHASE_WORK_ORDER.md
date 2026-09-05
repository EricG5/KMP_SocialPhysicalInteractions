# W-TERMINAL-PHASE — recovering velocity into contact

**Written 2026-09-04, BEFORE either arm is run.** Thresholds, gates, controls and kill
criteria are frozen here. Nothing below may be edited after a result lands; corrections go in
`kmp_development_D3.md` as a new §.

---

## 0. What is established, so this order does not re-litigate it

| finding | § |
|---|---|
| The demonstration contacts at **98 % of its own peak speed** (`v*` 0.234, `v_peak` 0.242) and retreats on **0.3 %** of takes | §127.19 |
| Every model's `v_peak` **EXCEEDS** the human's (0.31 / 0.39 / 0.30 vs 0.242) while survival is **negative** (−0.11 … −0.13) | §127.19 |
| The retreat is **not** a lag artifact — conditioning on arrival makes it **worse** on every arm | §127.18 |
| It is a **PHASE** fault, not a magnitude fault | §127.19 |

⛔ **Therefore nothing that scales the output can fix it.** Four independent results agree:
the α rate family (§95, fails the covariance gate), kernel bandwidth (§96 — narrowing
*lowers* `v*`), joint `[p;v]` output (§96, pre-registered null), and the `k` sweep (§127.15 —
the whole axis moves `v*` by 0.016 against its own 0.055 floor). **Do not re-run these.**

**The live mechanism: phase-misaligned averaging.** Both estimators average over neighbours in
input space whose contact instants differ. Averaging misaligned edges attenuates — and can
reverse — the endpoint slope. Measured at ~54 % on D2 (§97).

---

## 1. FIRST — the metric must be settled before the arms are judged (§127.20, running)

⚑ **Raised by Eric and it is the correct challenge.** `v_star` is a *speed at the
demonstration's `t*`*. It cannot distinguish an arm that peaks 30 ms early and eases 1 mm from
one that parks 500 ms early and withdraws 40 mm. A phase fault should be measured **in time**.

`experiments/d3_terminal_apex.py` → `notes/d3/terminal_apex.json` supplies `apex_lead_ms`
(t* − argmax of EE displacement along the face normal) and `park_lead_ms`, **read with
`backoff_mm`**. Pre-registered reading, frozen in that script:

* **apex lead small (< ~50 ms)** ⇒ `v_star` is measuring a genuine terminal deceleration; it
  stays primary and C/D are judged on it.
* **apex lead large (> ~250 ms)** ⇒ "negative `v_star`" is substantially "the arm finished long
  ago", and **`apex_lead_ms` becomes the primary** for this work order.

⛔ **NO ARM OF THIS ORDER IS READ UNTIL THAT LANDS.** Optimising against a metric that has not
been shown to mean what it is being used for is how this project produced §79 and §92.

### 1b. And the new metrics need their OWN order floor before anything is read

⚑ **Mandatory, and it is the single most common failure in this record.** The conjunction's
order floor is **8.33 median / 16.67 max pts** (§127.15) — larger than most effects anyone has
tried to report. `apex_lead_ms` and `survival` have **no measured floor at all**.

**Run the training-order permutation (`d3_order_dependence`'s design) over the SAME grid,
reporting the floor for `apex_lead_ms`, `park_lead_ms` and `survival`, before reading C or D.**
An arm that moves a metric by less than its floor has not moved it.

---

## 2. Arm C — phase-aligned reference construction *(the mechanism fix)*

**Hypothesis.** `correspondence_gmr_reference` builds the KMP's reference by *instantaneous*
correspondence over input values. Near contact, takes at the same input state are at different
distances from their own contact instant, so the averaged reference has an attenuated terminal
slope — the estimator is *taught* to arrive stopped. Aligning takes on their contact instant
**before** building the reference removes that attenuation at source.

**Method.** Time-warp each training take to a common contact instant, build the reference in
the warped coordinate, map the reference points back to input space, fit unchanged.

⚑ **THE ARCHITECTURAL DISTINCTION THAT MAKES THIS ADMISSIBLE, and it must be stated in the
write-up or a reviewer will call it a violation:** this is a **training-time reference
construction**, not a phase **input**. The deployed query remains the instantaneous
`[sep, closing]` state — no phase, no clock, no progress variable enters the input. §32's scope
and the zero-enrollment property are untouched. **If any implementation requires phase at query
time, the arm is abandoned, not repaired.**

**Gates (all mandatory).**
1. ⚑ **Degenerate cell (§97):** with every training take already contact-aligned, warped and
   unwarped **must** be bit-identical. If it is not, the warp is wrong. *This costs one fit and
   it is the only check that catches a nuisance variable nobody thought of.*
2. **Reproduction:** the unwarped path must reproduce `loso_n8_recut.json` per take at 0.
3. ⚑ **§70 COVARIANCE GATE — amplification ≥ 1 on every fold.** §95 killed the entire α family
   on exactly this, *after* it looked like a win on accuracy. **Run it before quoting anything
   else.**
4. **Order floor** from §1b applied to every metric read.

**Kill criteria, frozen.** Abandon C if: the covariance gate fails on any fold; **or**
`apex_lead_ms` improves by less than its measured floor; **or** on-face falls more than 5 pts
(half the §127.15 control spread) — the §94 lesson that a demoted metric flatters a new
parameterisation binds here, so **`on-face %` and `arrives∧on-face` are reported beside every
timing gain, in discrete takes, not percentages.**

---

## 3. Arm D — terminal-region-only local-linear *(the cheap control for C)*

**Hypothesis.** At contact the query sits at the extreme edge of training support, and
Nadaraya-Watson regression is biased toward the interior at a boundary — it pulls the
prediction back, which reads exactly as "stop short, then reverse". Local-linear regression is
first-order unbiased at a boundary; NW is not.

**Why it is not already dead.** §93 falsified boundary bias — **under the OLD cut, where the
"boundary" was the end of a post-contact dwell.** The boundary has since moved to true contact,
so that falsification does not transfer. §96 tested local-linear **globally** and lost 47 takes
and gained 0. **Boundary bias is a boundary problem: apply the correction only in the terminal
region and keep NW elsewhere.** That has never been run.

**Method.** Local-linear inside the final region only, NW outside, with a blend across the
seam. Sweep the region width; **report the frontier, do not tune to the best cell.**

**Gates.** ⚑ **A seam is a discontinuity and a discontinuity is jerk.** `jerk_rms` at **both**
60 and 240 Hz (§115.1 — a third-derivative statistic is meaningless without its rate), against
the demonstration's 24.2 @ 60 Hz. **A terminal-velocity gain bought with a jerk step is not a
gain** — it is the §57 output-deadband trap in new clothing. Plus gates 2–4 from C.

**Kill criteria.** Abandon D if jerk@60Hz exceeds the shipped P0 arm's 139.8 by more than the
control spread, or if the §96 result reproduces (takes lost ≫ gained) when restricted to the
terminal region.

---

## 4. Standing traps that bind on both arms

* ⚑ **Volume-matched controls need MULTIPLE draws, read against their SPREAD** (§97). One draw
  returned the *opposite* verdict on D2.
* ⚑ **A reproduction gate must assert its own COVERAGE** (§123.7) — a gate that passed on 44 of
  320 takes reported PASS.
* ⛔ **During a data-definition change, gate on INVARIANTS, never on the artifact being
  migrated from** (§127.11) — and note `phase_eval.json`-class **cross-cut contamination**
  (§127.17): check every hard-coded read.
* ⛔ **`never_arrives` is single-reference — quote it, never difference it** (§82).
* ⛔ **COMMANDED, not executed.** Every number here is a command to a compliant arm. **If the
  hardware check (`HARDWARE_CHECKS_FIRST_HOUR.md` (b)) shows the arm does not execute the
  commanded back-off, this entire work order is a disclosure, not a defect** — and C/D would be
  optimising something the robot never does. ⚑ **That check is cheap and it OUTRANKS both arms.
  If a lab hour is available before this runs, spend it there first.**

## 5. What may NOT be claimed, whatever lands

⛔ That a faster meet is better for the human — **nobody has measured it** (standing rule).
⛔ That the fix generalizes beyond D3 — the sub-8-subject artifacts conflate cut with corpus
growth (§127.14).
⛔ Any live claim. §78 stands: the trial outranks these tables.
