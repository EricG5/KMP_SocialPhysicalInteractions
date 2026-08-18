# Tier-1 offline work orders on D1 — plan (2026-08-04)

> **STATUS 2026-08-04: ALL FOUR ITEMS RAN.** Results in `kmp_development.md` **§39–§44**
> (Phase 9). Headlines: **1.2** the arrival metric is built and the contact surface is a
> well-conditioned *vector* (9.7 mm dispersion, not the 29–71 mm scalar spread) — but `Δt`
> is censored on 58–94 % of takes, so `min g` + `perp` are primary and `Δt` is secondary.
> **1.1 the gate resolved against the timing claim:** the lookup is rate-insensitive
> (191 → 177 ms) while the KMP's velocity margin collapses 124 → 7 ms at 26 Hz — **but the
> position-only KMP holds ~8 mm approach margin at both rates**, so the seam survives on
> placement and the input spec becomes rate-conditional. **1.3** block C is **three start
> locations**, not a bearing axis (slopes disagree in sign; largest gap 3.3× median) — D2
> must vary start location, not only called bearing. **1.4** the split **varies with
> displacement magnitude** (0.20 at 40 mm vs 0.56 at 90 mm) with per-take sd 0.43 — the D2
> headline regressand is a function, not a scalar.
>
> The one **ordering correction** below (1.2 before 1.1) was applied and mattered.

> **Original plan follows.** Working plan for the four items CLAUDE.md
> **CURRENT FOCUS (2026-08-04)** lists as Tier 1. Sibling of `TIER0_D1_PLAN.md` and
> follows the same discipline: **definitions and thresholds frozen into the output
> JSON before any fitting**, exploratory status labelled, cannot-confirm list carried
> with the numbers. Outbound write-up goes to `kmp_development.md` **§39–§42**
> (Phase 9). Nothing recorded only here reaches the project.

---

## 0. What Tier 1 is for, and why it is not more Tier 0

Tier 0 asked *"are the D1 numbers real?"* and answered yes with two corrections
(the lag-corrected gain is withdrawn; block E is a negative control). Tier 1 asks
**"are they the right numbers, and do they survive the deployment condition?"**

All four items run on the existing 60 takes. **The multiple-comparisons budget
declared spent on track C is being spent here** — D1 has already carried the protocol
battery, the model comparison, the stall sweep, the frame ablation, the lag re-scoring
and the block holdouts. **Tier 1 is four items and stays four.** Anything beyond it
must be pre-registered and must be confirmatory of something D2 will test anyway.

### The one ordering correction to CLAUDE.md, and it matters

CLAUDE.md lists 1.1 and 1.2 as co-equal and says *"run them before anything else"*,
then asks that they land as one table. Taken literally that is not executable in the
order written: **1.1's decision is read on a metric 1.2 retires.** If 1.1 is scored on
90 %-of-own-final-value synchrony, its verdict ("does the lookup also collapse at
26 Hz?") is made on a statistic already known to be self-referential and to *improve*
where the model degrades.

**Resolution — this is the order:**

1. **1.2 first, as a construction:** build and validate the observed-fist arrival
   metric, calibrate the contact surface, quote its dispersion floor.
2. **1.1 second, scored through 1.2's metric** *and* through the legacy synchrony, in
   one table, both rates, full comparator set. The legacy column is kept **only** so
   the new metric can be read against the number the record currently quotes — not as
   a second opinion.
3. **1.3 and 1.4** are independent of both and can run in any order afterwards. They
   do not gate the metric question; they size the D2 grid and the D2 headline claim.

The degraded-simulation harness for 1.1 can be built in parallel with 1.2 — the two
touch different code — so this ordering costs no wall-clock time.

---

## 1.2 — Re-define arrival against the OBSERVED FIST  ← run first, it is a construction

**The defect being fixed.** Every timing number in the record compares the predicted
EE to the **demonstrated** EE, at the time each crosses 90 % of **its own** final
displacement. That referent is wrong twice: it is self-referential (a badly scaled
prediction still crosses 90 % of its own final value at roughly the right moment,
which is why synchrony *improved* on the Tier 0.4 block holdouts while every other
metric degraded), and the demonstrated EE is **242 ms late by construction** because
the operator was dragging a compliant arm.

### Construction — frozen before any re-scoring

State the frame of every quantity before combining two of them (standing rule; gate 3
went FAIL → PASS on exactly this). The input side is Vicon-registered, the output side
is FK, both are expressed in **`lbr_link_0`** here; the commit frame is rotated from
base and is **not** used by this metric.

1. **Calibrate the contact surfaces.** At each take's detected contact frame, express
   the `Observed_Hand` origin in **EE coordinates** and report the vector's mean **and
   dispersion** across the 60 takes. The registration cross-check already showed the
   scalar version of this: minimum EE↔hand separation is **52 mm median (range
   29–71)** on all 62 takes. That residual is flange→contact-face plus
   marker-body→skin; the 29–71 range says it is **not a clean constant** — part is
   genuine variation in where on the fist the prop lands, part is contact-detection
   timing error.
   **Whatever that dispersion is, it is this metric's noise floor and is quoted next to
   every number the metric produces.** No exceptions, including in the D2 tables.
2. **Signed gap.** `g(t) = (p_hand(t) − p_EE(t)) · û − s₀`, with `û` the horizontal
   robot→fist closing unit vector and `s₀` the calibrated standoff from step 1.
   `g > 0` approaching, `g = 0` contact, `g < 0` the fist has passed where the robot
   was. **The positive floor is mandatory, not a tuning choice** — the registration
   result already proved a zero-crossing detector on raw separation never fires.
   `û` is frozen per take at the approach-onset frame (`eval.d1_metrics.approach_onset`),
   not re-derived per sample: a per-sample `û` rotates with the fist's own jitter and
   would inject input noise into a timing statistic.
3. **Two orthogonal error components from one construct.**
   - **Temporal** `Δt = t̂ − t*`: `t*` solves `g = 0` with the **demonstrated** EE;
     `t̂` solves it with the **predicted** EE against the **actual recorded** fist.
     **Signed** — positive = the robot is late, the fist arrives at a robot that is not
     there yet. Solve by linear interpolation on the first downward crossing.
   - **Spatial** at `t*`: the component of (predicted EE − demonstrated EE)
     **perpendicular to `û`** — the lateral/vertical miss the human has to absorb.
     Along-axis error is timing and is already in `Δt`; separating them stops one from
     laundering the other.
4. **Censoring — do not impute.** If the predicted EE never reaches `g = 0`, `t̂` is
   undefined. Report `min g` and a **never-arrives flag**; quote the flag rate beside
   the median `Δt`. Substituting the time of minimum gap turns a qualitative failure
   into a small number. **Added for 1.1:** when comparing conditions with different
   flag rates, also report `Δt` on the **subset arriving under both** conditions — a
   median over survivors alone is a biased comparison when the survivors differ.

### Blocking prerequisite (small, additive)

`dataset_d1.load_d1` cuts each segment **contact-exclusive** at index `k`, so the
contact frame itself is not in `segs`. Step 1 needs it. Add
`meta[i]["contact_state"] = {p_obs, p_ctrl, q_ctrl}` at index `k` — **additive only**;
`demos12` and every existing consumer are untouched, and every prior number stays
reproducible.

### Frozen expectations, written before running

- **`Δt` will be larger and less flattering than the 67 ms synchrony**, because it is
  measured against an external event rather than the model's own scaling. **This is
  not a regression.** Freeze the expectation now so the result cannot be re-read
  afterwards.
- The metric ordering of the comparator set may change. If `dist` beats `kmp` on `Δt`
  where it lost on synchrony, **that is the finding** — report it.
- Pre-register that the **spatial** component will be dominated by the contact-surface
  dispersion for the better models: if the floor is ~±20 mm, a 23.0 vs 33.8 mm approach
  difference is close to it and must be stated as such rather than quoted as a clean
  margin.

### Three scope conditions, stated up front rather than discovered

- **The counterfactual is coupled.** The recorded fist is partly a *response* to the
  demonstrated EE (accommodation ~50/50 at r ≈ 0.9), so replaying it against a
  *predicted* EE assumes the human would not have re-adapted — they would have. The
  metric is an **upper bound on the residual under a frozen partner**, not a simulation
  of the interaction. Standard offline limitation; this is its honest form.
- **It does not price the operator lag.** Contact is defined by the two parties
  meeting, and they did meet, so `t*` is not corrupted by the lag, and a model that
  perfectly reproduces a lagged demonstration scores `Δt ≈ 0`. The lag's cost shows up
  in the **accommodation split** (the robot covers only ~17 % of the closing distance)
  — which is why 1.4 keeps reporting it.
- **n = 1 subject, leave-one-take-out.** Within-subject only. Every number carries the
  1.378 mm registration term.

**New code:** `eval/d1_arrival.py` (metric, sibling of `eval/d1_metrics.py`);
`experiments/d1_arrival.py` (calibration + re-scoring driver) →
`notes/d1/D1_1_arrival.json`. **Do not edit `eval/d1_metrics.py`** — the legacy
synchrony must stay reproducible for the side-by-side column.

**Cost:** small–moderate. The metric is cheap; the re-scoring rides on 1.1's fits.

---

## 1.1 — Score the FULL comparator set under the degraded condition  ⚠ DECISION GATE

**The hole.** The Tier 0.2 degraded table reports `[sep]` 142 ms and `[sep,vel]`
169 ms at 26 Hz / 50 ms — a **−27 ms** velocity advantage against **+133 ms** clean —
but it never scored **the actual competitor**. `dist` (the 1-D distance-keyed lookup)
has never been run under degradation at all, and it is the baseline the KMP's margin
is defined against.

**Work.** One table, both sensing conditions, every comparator:

| | clean 240 Hz | degraded 26 Hz / 50 ms |
|---|---|---|
| `hold` (commit-and-hold null) | ✓ | ✓ |
| `const` | ✓ | ✓ |
| `sched` (DMP-alone) | ✓ | ✓ |
| `dist` (lookup) | ✓ | **the missing cell** |
| `kmp [sep]` | ✓ | ✓ |
| `kmp [sep,vel]` stall-repaired | ✓ | ✓ |

Rules, all inherited and all binding:

- **Shared-stream rule:** re-derive *both* channels from the degraded stream. **Never
  decimate a clean derivative.** Reuse `d1_stall_pricing.degrade`, which already does
  the honest ZOH + transport-delay simulation on the commit-relative separation rows.
- The degraded `dist` table must be **rebuilt from the degraded training separations**,
  not queried with a degraded input against a clean table — a lookup keyed on a clean
  axis is a different (and unfairly good) model.
- Scored through **both** metrics: the 1.2 arrival metric (primary) and legacy
  synchrony / `frac_err` / pos@contact / shape r (for continuity with the record).

### Frozen before running — what each outcome means

> **If the lookup also collapses toward ~190 ms degraded**, the KMP keeps a margin and
> the story is *the learned map is what tolerates rate loss* — a stronger claim than
> the current one, because it is a robustness claim rather than a fidelity claim.
>
> **If the lookup lands near 142 ms**, the timing claim is **conditional on
> Vicon-rate sensing**, and the seam must be justified on **placement**
> (23.0 vs 33.8 mm approach, 27.2 vs 41.2 at contact) **and covariance honesty**
> instead. Both are real claims; only one is currently written. **State the one the
> data supports; do not defend the other.**

**Carry the known confound explicitly:** a 50 ms input delay partially compensates the
242 ms operator lag, which is why `[sep]`-alone *improves* under degradation. Read that
as a **direction, not a calibrated estimate**, and say so in the JSON, not only in the
prose.

**Refactor note, with a parity gate.** The comparator constructions (`const`, `sched`,
`dist`) are currently inline inside `d1_kmp.evaluate`. Duplicating them into a new
script guarantees the two copies drift. **Factor them into `experiments/d1_kmp.py` as
a `comparators(tr, te, ...)` function and import it** — then **re-run
`python3 -m experiments.d1_kmp` and diff `notes/d1/D1_1_kmp.json` against the committed
version.** A non-empty numeric diff is a bug in the refactor, not a new result. This is
the one place Tier 1 edits an existing script, and the parity re-run is what licenses it.

**New code:** `experiments/d1_degraded_comparators.py` →
`notes/d1/D1_1_degraded_comparators.json`.

**Cost:** moderate. 4 KMP LOO sweeps (2 inputs × 2 rates) × 60 folds; comparators are
free once the folds exist.

---

## 1.3 — Separate the bearing AXIS from the block-C EFFECT

**Why it cannot be skipped.** Tier 0.4 priced holding out block C at **+17.4 mm
approach, +29.4 mm at contact, covariance ×8123** over a volume-matched control, and
that number is what the D2 backbone (a ±45° bearing grid) is being sized on. But it is
a **block** effect: block C varies start location, which moves bearing, path length and
possibly standoff **together**, at n = 9, contiguous, confounded with time-in-session.

**Work.**

1. **Per-take approach bearing** for all 60 takes — azimuth and elevation of the fist's
   closing direction, measured over the approach window in the base frame, frozen
   definition written to the JSON before fitting.
2. **Within block C**, regress held-out error (LOO, `[sep,vel]` repaired) on per-take
   bearing directly. Check the shape: **monotone in bearing** vs a **start-location
   step** (two clusters). Plot it; at n = 9 the picture carries more than the coefficient.
3. **Pooled continuous read across all 60 takes** — LOO error vs per-take bearing
   deviation from the corpus mean. Far more power, far less range (the corpus is a
   ±6–12° tube), so it probes the *near-support* slope while (2) probes the tail. **Run
   both, report both; they answer different questions and neither alone is sufficient.**
4. **Confound checks, reported not corrected:** per-take path length and standoff
   against bearing within C (are they separable at all?), and take index within block
   (time-in-session).

**Frozen before running.** This is **underpowered by construction** and the deliverable
is a **direction with an error bar, not a coefficient**. Pre-register the honest
outcomes:

- *Monotone in bearing, consistent sign in both (2) and (3)* → the ±45° grid is
  measured-justified and the D2 grid can be sized on the slope.
- *Step-shaped, or (2) and (3) disagree in sign* → the +29.4 mm is a **start-location**
  effect, bearing is not established as the expensive axis, and the D2 grid must vary
  **start location** as well as called bearing to avoid designing against the wrong
  variable.
- *No resolvable structure* → report exactly that. **"We checked and it is
  underpowered" is a different statement from "we assumed"**, and it is the statement
  this item exists to be able to make.

**New code:** `experiments/d1_bearing.py` → `notes/d1/D1_1_bearing.json` (+ `.png`).

**Cost:** small. Reuses the Tier 0.4 fold machinery; one extra LOO sweep at most.

---

## 1.4 — The accommodation split, with spread and displacement dependence

**Why now.** The ~50/50 split at r ≈ 0.9 is the strongest result on the corpus and is
nominated as plausibly **D2's headline**. It is currently a **single pooled number on
one subject**, produced as `1 + slope` from the per-axis gate-3 regression over block B.
If the split varies systematically with displacement magnitude, *"the split"* is not a
constant, and the planned D2 regression on `functional_reach_mean` needs a different
model. **Cheap to check now; expensive to discover at n = 10.**

**Work.**

1. **Per-take split, defined explicitly** (this definition is the item's main design
   decision and is frozen into the JSON before running). For a take with commanded
   commit displacement `O` (unit `Ô`, magnitude `|O|`), against the block-A/undisplaced
   reference means:
   `robot_share = (C − C̄₀) · Ô` and `human_share = (H − H̄₀) · Ô`,
   where `C` is the realized EE contact position and `H` the realized fist contact
   position. Report `robot_share / |O|` per take and its **distribution**, not only the
   pooled regression slope.
2. **Regress absorbed distance on `|O|`, not the ratio.** At small `|O|` the ratio's
   denominator vanishes and the per-take fraction explodes; the slope of
   `robot_share` vs `|O|` is the same quantity, stably estimated. Report the ratio's
   spread as a **descriptive distribution only**.
3. **Per-axis and per-direction**, matching gate 3's convention — the grid displaces one
   axis at a time and the three axes are known to behave differently; a pooled slope
   averages a strong approach-axis effect against two null ones.
4. **Check for order effects.** The 12 cells ran in fixed, **non-re-randomised** order,
   twice, inside a contiguous block. Exogeneity holds; **order effects do not**. Regress
   per-take split on index-within-block and report it. Honest form of the headline
   stays *"exogenously assigned, order-confounded"*.
5. Keep reporting the **17 % closing-distance share** alongside — it is where the
   operator lag is visible, and 1.2 explicitly does not price it.

**Frozen before running.**

- *Split flat in `|O|` (slope of the ratio indistinguishable from zero)* → the pooled
  ~50/50 is a constant, and the D2 plan to regress it on `functional_reach_mean` across
  8–10 subjects stands as written.
- *Split varies systematically with `|O|`* → **the D2 headline needs re-specifying
  before recruitment**: the regressand is a function, not a scalar, and the D2 crossed
  commit-displacement levels must span enough magnitude range to identify it. This is
  the outcome that changes the D2 design, which is why it is Tier 1 and not Tier 2.
- Either way, **quote the per-take spread wherever the split is quoted.** A pooled
  number at r ≈ 0.9 with unreported dispersion is exactly the shape of claim this
  project has twice had to walk back.

**New code:** `experiments/d1_accommodation.py` → `notes/d1/D1_1_accommodation.json`
(+ `.png`). Sibling; **do not edit `d1_protocol_check.py`** — the frozen gate battery
stays reproducible.

**Cost:** small. Geometry only, no fitting.

---

## What Tier 1 changes downstream, by item

| Item | What it decides | Downstream artefact it unblocks |
|---|---|---|
| 1.2 | which metric is primary | **every D2 threshold** — none can be pre-registered honestly until arrival is redefined and its noise floor quoted |
| 1.1 | whether the contribution is *timing* or *placement + covariance honesty* | the paper's headline claim; whether the deployment sensor spec is "Vicon-rate or the timing claim dies" |
| 1.3 | whether **bearing** or **start location** is the expensive axis | the D2 coverage grid's backbone (±45° bearing vs start-location cells) |
| 1.4 | whether the split is a constant | the D2 headline regression on `functional_reach_mean`, and the commit-displacement level spacing |

**Two things Tier 1 does NOT unblock, and they remain BLOCKING on D2 recording** (they
are listed here only so they are not mistaken for Tier-1 work):

1. **Freeze the commit-pose definition**, including anthropometric scaling and the
   reachability cap. It is the origin of the model frame; no D2 take is valid against
   an unfrozen rule.
2. **Positional task tolerance** (~1 day, no robot, no KMP), the **re-don repeat**, and
   the **F/T stream + in-bag per-cell labels**. Tolerance is what turns 1.2's residual
   into a grounded pass/fail — the two are only interpretable together.

---

## Cannot-confirm list — carried with every Tier-1 number

- **n = 1 subject.** Leave-one-take-out is **within-subject** generalization. Nothing
  here says anything about cross-user transfer; that needs D2.
- **Blocks ran contiguously A→F**, so block is confounded with time-in-session, and the
  block-A drift check prescribed for the zero reference **cannot be run** (all block-A
  takes sit at session start). Within-block blocking removed only 7–28 % of the variance
  in the launch-trigger analysis: the confound is real but not dominant. Stated, not
  corrected.
- Every number carries the **1.378 mm registration** term and the **242 ms instrumental
  lag**, and — for anything the arrival metric produces — the **contact-surface
  dispersion floor** measured in 1.2.
- D1's commit is a **fixed preset**, so any commit-frame quantity here is a proxy for
  the D2 geometry, not the thing itself. Re-confirm on the first D2 corpus in which the
  commit pose actually moves with the person.
- **Exploratory status.** The corpus's multiple-comparisons budget is being spent;
  label these hypothesis-generating unless D2 tests them confirmatorily.
