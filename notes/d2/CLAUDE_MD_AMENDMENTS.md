# Proposed CLAUDE.md amendments after D2 W1–W7 (2026-08-13)

> ## STATUS: **APPLIED 2026-08-13.** This file is now a CHANGELOG, not a to-do list.
>
> Originally staged rather than applied, because `CLAUDE.md` is **inbound** per its own
> DOCUMENT FLOW section. **Eric then authorised editing it directly** — it carries
> important workspace context, and it will be refreshed if the claude.ai project
> re-distils. Every amendment below is now in `CLAUDE.md` itself.
>
> Retained because it records **what changed and why**, which the amended file does not
> — useful if the project's own copy is later re-distilled and the two have to be
> reconciled.

**Why this file originally existed rather than an edit to `CLAUDE.md`.** That file is **INBOUND** per its own
DOCUMENT FLOW section: it is authored in the claude.ai project and copied in, and *"an edit here is
overwritten on the next copy-in, and the project never sees it."* So the changes below are staged
here for **copy-in to the project**, not applied locally. The evidence for each lives in
`kmp_development.md` §45–§56, which is the outbound channel the project reads.

Ordered by how much damage the current text would do if left unamended.

---

## A. STATUS block — D2 is no longer unmodelled

The banner says *"UNMODELLED — nothing has been fitted on it"* and *"the whole of the live work is
here"*. **W1–W7 are complete.** Suggested replacement for that clause:

> **MODELLED. W1–W7 complete (2026-08-13).** A KMP is fitted, evaluated within-subject and
> leave-one-subject-out, and scored against `hold`/`dist`/`sched` on both the windowed and
> observed-fist arrival metrics. Headline: **25.6 mm at contact on an unseen person** against
> `dist` 34.2 mm and `hold` 100.9 mm, with **no identity cliff** (unseen body costs ~2 mm against a
> volume-matched control). Consolidated table: `kmp_development.md` §55.

---

## B. D2-6 — the `commit_height_residual` sign convention is internally inconsistent

**This is the highest-value correction, because the covariate decides whether W7 is a result or an
artifact.**

The D2-6 table prints D2_05 as **+177.9 mm** while its other four rows use `own α − frozen α`, which
gives **−177.9** for D2_05. The magnitude is right and agrees with the surrounding prose ("put its
commit 182 mm above where they actually bump"), so it is the sign convention that is inconsistent,
not the number.

**Suggested fix:** state the convention explicitly as **positive = the commit sat ABOVE the subject's
own preferred bump height** (so a positive residual means the subject reached up and their
accommodation share is inflated by construction), and flip the four non-D2_05 rows to match:

| subject | residual vs frozen α, positive = commit above preference |
|---|---|
| D2_01 | −30.6 mm |
| D2_02 | +50.5 mm |
| D2_03 | −13.2 mm |
| D2_04 | +3.2 mm |
| D2_05 | +177.9 mm |

**Worth adding:** on the rule D2_05 was actually recorded under (constant height, α_equiv 0.6339) its
residual is **+37.5 mm**, in family with D2_02's +50.5. The re-record worked; the subject is not an
outlier under its own rule.

---

## C. D2-4 — the two-bearing separation is ~9.4°, not ~7°

D2-4 says the model frame's +X (robot→**fist**) and the derivation frame's +X (robot→**torso**)
"differ by the fist's lateral offset — **about 7°** on D2_01".

**Measured across all five subjects: +9.2° to +10.1°**, per-subject sd 0.4–1.3° (D2_01 specifically
is +9.25°). The tightness confirms it is a structural lateral offset rather than a per-take accident.
Suggest replacing "about 7°" with "**~9–10°, measured across all five subjects**".

---

## D. D2-9 #9 — the stall-repair question is now settled empirically

The invariant says "check the `dt` distribution first and record what you found". Done, and it can be
stated as a fact rather than an instruction:

> **D2's mocap stream is clean: `dt` median 4.167 ms, with ONE frame above 20 ms across all 290
> segments** (against D1's every-take stall). The raw derivative is taken and the repair is not
> applied. `experiments/dataset_d2.py` records `n_stall` per take so this stays checkable.

---

## E. Export-contract additions (D2-3) — two traps not in the export README

1. **`delta_vec` / `delta_vec_realized` are in MILLIMETRES**, while every other position field in the
   corpus is metres. A loader that treats them uniformly puts the displacement ladder — the corpus's
   only coverage instrument — 1000× off. Worth a row in the field-authority table.
2. **`T_base_mocap` is the FORWARD mocap→base transform** (`p_base = R·p_mocap + t`), determined
   numerically, not from the field name. Applied inverted it leaves the fist and EE **1.47 m** apart
   at contact **while every other check still passes**. Worth stating in D2-4 alongside "do not
   re-solve the registration".

---

## F. THE ZERO-CORRECTION HAZARD — the framing needs one correction and one addition

**Correction.** The section treats the high hold fraction as dilution. It is **protocol**: the robot
holds stationary until the human is approaching (measured: **346–594 ms** past OA onset, launching at
**279–415 mm** separation — a distance-keyed launch). So `hold` being a strong *RMSE* baseline is a
design consequence, not a corpus defect.

**Addition — the hazard has a sharper form than the section anticipates.** `hold` is not merely a
strong baseline; scored against the actual meeting event it **never arrives on 99.6 % of takes** and
leaves a **70.8 mm** residual. RMSE structurally cannot see this. Suggest adding a fifth rule:

> 5. **Arrival against the observed fist is mandatory alongside RMSE.** A model that holds forever
>    scores respectably on a segment that is 69–80 % hold and never meets anyone.

Also worth recording, since it bit here: **there are three incompatible "hold fractions"** —
fist-speed (0.33–0.63), closing-speed (0.51–0.70), and true-EE-displacement (0.69–0.80, the one the
scoring windows use). Always state which is meant. `features_d2.onsets` returns the CA/OA split.

---

## G. Model I/O — the input spec is now measured, and D1's was the weaker one

The ARCHITECTURE UPDATE specifies `[separation vector, closing speed]`. **Confirmed, and the scalar
matters:** the scalar closing speed beats the 3-D velocity vector on arrival (**25.9 % vs 53.7 %**
never-arrives) while being slightly *worse* on windowed RMSE. **D1's `in_posvel` used the 3-D
vector**, so the D1 input spec was the weaker one for the metric later promoted to primary. Worth
stating that `[sep, closing speed]` is now measured rather than assumed.

---

## H. Gate revision — three method rules to carry into any future work order

Earned in this phase, all the same shape — *a number that looks like a result until its null is drawn
from the right place*:

1. **A loader gate needs one check that exercises the transform end to end** against an
   independently-computed quantity. Counts and labels verify bookkeeping and are blind to geometry.
2. **A frozen criterion needs a bucket for "the effect shrank a lot but is still measurable."**
   Pass/fail/indeterminate forced a real intermediate result into a label that misdescribed it.
3. **`never_arrives` is a PAIRED-comparison metric** — valid comparing models on the same takes,
   invalid across different test sets (draw noise ~25 points). It must also be paired with **launch
   timing**: a model that starts early always arrives.

---

## I. New open items for the track-D list

* **Hold-phase creep (new, and it gates a live trial).** The fitted model carries a **1–11 mm
  standing bias during the hold** where the demonstration holds within 1.2–2.7 mm. Invisible to
  every RMSE number, reads as twitchy, and trips the 10 mm launch-detection threshold. Deadband or
  explicit hold state; **measure after fixing**.
* **`n_ref` is under-provisioned for pooled multi-body training** — frozen at 120 from a 62-take
  single-subject corpus, now covering 232 takes across four bodies; worth ~7 points of arrival. A
  **method** change requiring D1 to be re-scored identically, not a tuning knob.
* **Calibration-export reader** — blocks W7's `functional_reach_mean` regression. The D2 calibration
  pipeline has not been run and the existing reader takes bags, not exports.
* **Positional task tolerance — now demonstrably the top blocker.** The residual the human's loop
  must close is measured (`hold` 70.8 mm, KMP ~25.6 mm at contact); the tolerance study is what
  converts these into "good enough" or "not yet".
* **Vertical accommodation split is confounded** with commit-height placement (r = −0.56, n = 5, the
  direction the artifact predicts) and is not interpretable on this corpus.

---

## J. What did NOT change

Stated so the project can see these were checked rather than skipped: the workspace boundary; the
contact-cut inheritance and its positive floor; `segment_idx` as primary key; the D2_02 58/56 and
take-58×3 facts; the ~25 ms cross-stream ceiling; zero per-user enrollment; scalar-last quaternions;
the confound list (azimuth×δ, cell N speed, start location a tube). All held as written and are
enforced in `experiments/dataset_d2.py`.

One nuance on the start-location tube: **the S cell is a 2-level start-posture probe**
(`low/far` vs `mid/near`, 52 vs 6 takes per subject), so the honest form is *"no continuous coverage
of start location"* rather than *"no instrument"*.

---

## K. Applied BEYOND the original list (2026-08-13, after the agenda items ran)

Items A–J were written before the three §55 agenda items were investigated. These were
applied to `CLAUDE.md` as well:

* **AGENDA UPDATE block** in CURRENT FOCUS — the three follow-ups and their outcomes:
  hold-phase creep **fixed** by an input closing-speed gate (0.05–0.10 m/s) at zero cost;
  `n_ref` **no action** (the ~7-point figure does not replicate on the full LOSO);
  positional tolerance **protocol written**. Includes the warning that a hard 10 mm
  deadband *looks* free only because its threshold equals the launch-detection threshold.
* **Work-order table** — banner marking W1–W7 complete and the table as a specification
  rather than a task list.
* **Reuse table** — the four "NEW, to write" D2 rows changed to **BUILT**, with the
  as-built paths. Note the arrival metric did **not** become a new `eval/arrival.py`: it
  reuses `eval/d1_arrival.py` unmodified, which is what keeps D1 and D2 comparable.

**Item I is partly superseded by this:** the hold-phase creep it lists as a new open item
is now **closed and fixed**, and the `n_ref` item is **closed with no action**. The
remaining open items from I stand — calibration-export reader, positional tolerance, and
the confounded vertical split.

---

# Round 2 — amendments after Phase 14–15 (2026-08-14). **APPLIED.**

Same standing as round 1: applied directly to `CLAUDE.md` with Eric's authorisation, recorded
here so the change is reconstructable if the claude.ai project re-distils its own copy.
Evidence lives in `kmp_development.md` §62–§73.

| # | What changed in `CLAUDE.md` | Why |
|---|---|---|
| **1** | **STATUS block rewritten.** Now states all offline work is complete, **§55 → §72** as the table to quote, and carries the three §55 errors explicitly. | §55 was labelled *"the single table to quote from"* and is materially wrong in three ways. Left unamended it is the most damaging text in the file. |
| **2** | Added the **honest characterisation** to the STATUS block: *"a method for producing physically plausible contact interactions with unseen people, with calibrated competence awareness — not a state-of-the-art trajectory predictor."* | The file's framing implied an accuracy claim the data does not carry, and understated the two properties (smoothness, calibrated uncertainty) that it does. |
| **3** | **NEXT SESSION QUEUE marked CLOSED** with per-item outcomes, and the four estimator follow-ups noted. | The queue read as outstanding work. It is not — items 1–4 ran, item 5 is blocked at the export. |
| **4** | `§45–§56` → `§45–§73`; the ORIENTATION queue row's *"Nothing in §55 changes"* qualified. | Stale cross-references; the timing half of "position + timing" did not survive §62. |
| **5** | **Seven rows added to the reuse table** for the Phase 14–15 tooling. | The registry is the "do not rebuild" contract; seven new scripts were unregistered. |
| **6** | Hardware jerk check flagged in the STATUS block. | ×4.3 the demonstration's RMS jerk is the only remaining item that could invalidate a live session, and it is not answerable offline. |

**Not amended, deliberately.** The D2-0 to D2-9 corpus contract, the invariants, and the
capture-side sections are unchanged — Phase 14–15 found nothing wrong with them. The α
re-freeze remains a capture-side decision this workspace reports and does not patch.

---

# Round 3 — after Phase 16 (2026-08-14). **APPLIED.**

| # | What changed in `CLAUDE.md` | Why |
|---|---|---|
| **1** | STATUS block: **§69's headline WITHDRAWN (§75)** — it scored the **ungated** KMP; the deployment config takes creep to **0.00 mm** and ties launch timing. | The file would otherwise carry a conclusion drawn against a configuration the project does not deploy. |
| **2** | STATUS block: **profile shaping reproduced by nothing (§74)**, framed as **task-appropriate** — a fist bump needs velocity into contact. | Prevents the negative being re-read as a capture defect; it is not one. |
| **3** | STATUS block: **value ordering (§76)** — onset timing → spatial adaptation → smoothness + covariance, with the note that ranks 1–2 are **framing** properties and rank 3 is where the KMP earns its place. | Determines which results are load-bearing; the ordering is inverted relative to the KMP-specific evidence and that should not be discovered in review. |
| **4** | Smoothness restated as **functional, not cosmetic** — the human is closing the gap. | Ties it to the track-A acceptance bar rather than aesthetics. |
| **5** | Reuse-table row for `d2_profile_shaping.py`, carrying the `ramp`-null construction trap. | Registry contract; the trap cost two wrong runs. |
| **6** | `§45–§73` → `§45–§76`. | Cross-reference. |

---

# Round 4 — standing rules after Phase 17 (2026-08-14). **APPLIED.**

| # | What changed in `CLAUDE.md` | Why |
|---|---|---|
| **1** | **⚑ §78 added to the STATUS block — offline numbers are a proxy; the real-world interaction is the object.** With the three decision rules: don't decide on decimal places when numbers are comparable; an advantage no metric captures is still an advantage; the acceptance bar has always been live and outranks the offline tables. | The file's tables invite selection on the fourth decimal place. The proxy and the object have now come apart **three times** (creep, smoothness, covariance), and in every case the real-world property was invisible to accuracy metrics and found only because it was looked for. |
| **2** | **⚑ §77 added — recurrent failure modes, read before designing any comparison.** 13 instances, **never once a wrong formula**. | This is the single highest-frequency source of wrong conclusions in the project, and it was scattered across sections rather than catalogued. |
| **3** | `§45–§76` → `§45–§78`. | Cross-reference. |

**New failure-mode categories this round** (previous rounds had only "wrong null"):

* **Metric degenerate for the arms compared** — `dist` "passes" the hold/go test at 0.033 by
  construction; `never_arrives` used as a fine-grained ranking when it is a knife-edge threshold
  on a plane uncertain by 11.6–17.5 mm.
* **Wrong scope** — a within-subject figure quoted as LOSO.
* **Wrong configuration** — a research config scored and a product conclusion drawn.
* **Artifact that survives its own fix** — the `ramp` null's discontinuity moved with the trim.


---

# Round 2 — the contact metric (2026-08-17). APPLIED.

Second batch, applied directly to `CLAUDE.md` under the same authorisation. Evidence:
`kmp_development.md` §80–§85. Ordered by how much damage the un-amended text would do.

## A. STATUS block — the alignment bar, and the headline table

Added: contact is scored against the **prop face** (50 × 86 mm about `/t_ee`), not a statistical
bar; the reference is the **independent `k`-press latch** (`data/D2_contact_alignment_20260817/`);
the headline table with **both** references so the robustness is visible; **every miss is
vertical**; the ~52 mm "contact separation" is explained (marker-above-hand, ~0 along the closing
axis); **fixture reproducibility over 8 donnings** (open item 25).

## B. STATUS block — the metric audit

Added: **`pos@contact` needs NO offset correction** (EE-vs-EE, the fixture cancels); only fist↔EE
quantities depend on it; the swap is **pooled-safe but fold-fragile** (`dist` never-arrives
D2_02 50.9 → 100.0 %); **`never_arrives` is a paired, single-reference statistic.**

## C. STATUS block — D2_02, and two withdrawn claims

Added the §84 resolution. **Two claims were published and then withdrawn inside this batch** — a
registration hypothesis (§82, falsified in §83) and a hand-body attribution (§83, corrected in
§84). Both are recorded in `kmp_development.md` with their corrections in place rather than
silently edited, because the *method errors* are the transferable part: *a coincidence of
magnitudes is a reason to look, never to believe*, and *a relative measurement cannot attribute
motion to either of its members*.

## D. Reuse table — three rows

`experiments/d2_prop_face.py`, `experiments/d2_contact_offset.py` (single source of truth for the
fixture offset; **returns metres**, and `d_ee_*` must be **negated**), and the
`data/D2_contact_alignment_20260817/` data row.

## E. Elsewhere in the workspace

- `notes/d2/OPEN_ITEMS.md` #1 **CLOSED** — `reg_dev_mm` overstates the geometric effect 2.1–2.7×.
- `notes/POSITIONAL_TOLERANCE_PROTOCOL.md` — grid **re-sized** against the prop geometry rather
  than the demoted `pos@contact` pair; **power the vertical axis**; log the contact point on the
  fist.
- `notes/FORWARD_PLAN_2026_08_14.md` — supersession banner: the "everything answerable is
  answered" framing was true of the data *then* in hand.

---

# Batch 2026-08-18 — the ball model is tested and rejected (§88). APPLIED.

Triggered by Eric asking two questions in sequence: *why is the demonstration only ~93 % on-face,
and shouldn't training be trimmed to successful contacts?* — then, *fists differ in size, so the
contact latches should inform the acceptable contact region per subject; is that implemented?*

The first was already answered (§86: the gate exists, apply it to **training**, quote
`train_admitted / score_all`). The second is §84's parked ball model, which had never been run.
It was run, and **it fails** — so this batch **retracts an instruction rather than recording a
result**, which is the reason it earned outbound space at all.

## A. STATUS block — §84's ball-model recommendation WITHDRAWN

Replaced the three-line "direction-independent option … buys robustness, not precision" with the
§88 retraction: the marker sits **54 mm above the face's top edge** and ~4 mm off its plane, so a
marker-centred ball is an **arrival** test (demonstration 93.4 → 69.7 %; takes that *reached* pass
**64.1 %** vs **87.1 %** for takes that did not). §84's own formulation fails identically because
the offset is **57.7–75.5 mm in-plane against 0.1–19.9 mm along the normal**. The fix collapses to
the shipped point model + dilation (0–7 discordant of 290; `hold` exactly 0).

**Kept explicit that nothing moves:** EE-vs-EE family immune (§82), `on-face %` robust under both
references (§81), arrival already demoted (§80).

## B. Reuse table — one row

`experiments/d2_ball_model.py` → `notes/d2/ball_model.json`, flagged **REJECTED**, and carrying
the transferable bit: it runs off the frozen prediction cache behind a **reproduction gate** that
reproduces `prop_face.json` to **0.0000 pt** before computing anything new.

## C. Elsewhere in the workspace

- `kmp_development.md` **§84** — retraction banner over the ball-model paragraph (the paragraph is
  retained; its radius figures are correct, its recommendation is not) and the handling-table row
  `Optionally re-score under the ball model` struck through.
- `kmp_development.md` **§88** — new section, the full four-diagnostic record.
- `notes/d2/METRICS_INVENTORY.md` §3 — rejected-variant bullet, plus the clarification that the
  demonstration's worst margin corpus-wide is **−14.4 mm**, so its 6.6 % "misses" are landings
  inside one fist-radius of an edge under a *point* model, not failed bumps.

## D. Method rules earned

1. **Before adopting a geometric model of a body, check where its tracked point sits relative to
   the surface being scored.** The ball model was proposed from a *magnitude* (‖offset‖ ≈ 64 mm,
   consistent between subjects to 3.6 mm) without checking the *axis* that magnitude lived on.
   §77's fourteenth instance — again not a wrong formula.
2. **A cached re-analysis needs a reproduction gate.** Reproduce the shipped number from the cache
   before computing the new one, or a cache/artifact mismatch is indistinguishable from a result.

## E. Still open, deliberately not done in this batch

The **§86 2×2 covers `on-face %` only.** The effect of QC'd *training* on `place_mm`, approach
RMSE, arrival Δt, **hold creep** and smoothness has never been computed — and creep is where a
lunge in training should hurt most. That is a real gap, not a documentation fix.

---

# Batch 2026-08-18 (second) — CROSS-USER (§89)

Requested by Eric: export **and properly investigate** the cross-user result — LOSO cost of an
unseen user, whether performance asymptotes in the number of subjects, and whether body factors
(arm length, stature) matter given the commit-relative frame.

## A. New in `CLAUDE.md`

- **Status block** — a §89 entry after the §88 ball-model block, carrying the three answers, the
  bodies-vs-takes ratio, the no-cliff result, and the four consequences (a)–(d).
- **Reuse table** — three rows: `d2_ntrain_curve.py`, `d2_body_covariates.py`,
  `d2_cross_user_figure.py`.

## B. New artifacts

| script | artifact | scale |
|---|---|---|
| `experiments/d2_ntrain_curve.py` | `notes/d2/ntrain_curve.json` | 145 LOSO fits |
| `experiments/d2_body_covariates.py` | `notes/d2/body_covariates.json` | 290 takes / 5 bodies |
| `experiments/d2_cross_user_figure.py` | `notes/d2/D2_cross_user.png` / `.pdf` | — |

Both scripts carry a **reproduction gate**: the curve's `k = 4` natural point *is* the shipped
LOSO fold and reproduces `prop_face.json` to **0.0000 pt** on all three arms and `loso.json`
approach RMSE to **0.033 mm**; the covariate script reproduces `prop_face.json` from the frozen
prediction cache before computing anything new.

## C. Elsewhere in the workspace

- `kmp_development.md` **§89** — new section (89.1 LOSO re-export, 89.2 the person curve, 89.3
  body covariates, 89.4 what it does and does not license).
- `notes/d2/METRICS_INVENTORY.md` **§8b** — new cross-user metric family with the three rules
  specific to it.
- `notes/d2/OPEN_ITEMS.md` — **item 7 (calibration re-export) UPGRADED** from housekeeping to the
  missing arm of a completed analysis, plus a new dated block with the recruitment rule and the
  falsifiable prediction.

## D. Method rules earned

1. ⚑ **Draw the saturation null WITHIN fold.** The pooled spread across draws is dominated by
   *which body is being tested*, not by which bodies train — 10.9 points pooled against 0.95
   within-fold at k = 3. Using the pooled spread makes every step look saturated trivially.
   §77's pattern again, and again not a wrong formula.
2. ⚑ **At n = 5, use an EXACT permutation test plus a jackknife.** 120 orderings, floor
   two-sided p = 0.017; an asymptotic p at this n reports confident nonsense, and one body can
   carry an entire ordering.
3. ⚑ **Check covariate collinearity BEFORE attributing an effect to one of them.** At n = 5 the
   body covariates are one ordering (max |ρ| = 0.90). Identification needs bodies that break the
   collinearity, not a better test.
4. **A person curve needs a volume-matched arm.** k bodies is also 58k takes; without the fixed
   take-count arm, "more bodies help" and "more data helps" are the same number.
5. *(operational)* **Pin BLAS to one thread and parallelise at the job level** for many small
   fits — 145 fits went from ~100 min to 7 min, and the results are bit-identical.

## E. Still open, carried forward from the previous batch

The **§86 2×2 still covers `on-face %` only.** The effect of QC'd *training* on `place_mm`,
approach RMSE, arrival Δt, **hold creep** and smoothness remains uncomputed. Unchanged by this
batch.


## F. Added after review, same batch — the framing challenge (§89.5)

Eric asked whether the cross-user analysis is an important contribution. **It is, but not for the
reason the numbers most obviously suggest**, and the outbound record was missing the column that
makes the difference visible. Added:

- `kmp_development.md` **§89.2** — the **KMP − k-NN table** across both curve arms (−0.5 → +1.7
  pts), which was omitted from the first draft. Omitting it is what would have let §89 be cited as
  a KMP-specific generalization result.
- `kmp_development.md` **§89.5** — new subsection naming the two mis-citations: *"the KMP
  generalizes across bodies"* (it is a **framing** result; the KMP-specific half is the
  covariance) and *"saturates at two bodies, so recruitment is done"* (the curve is flat because
  four of five subjects were never the stressor and the fifth is never rescued).
- `CLAUDE.md` status block, `METRICS_INVENTORY` §8b (rule 4 + the framing caveat), `OPEN_ITEMS`.
- **New:** `experiments/d2_cross_user_tables.py` → `notes/d2/D2_cross_user_tables.png` / `.pdf` —
  T1–T4, the sheet to cite. Rendered from the gated artifacts; **T2 carries the k-NN column on
  purpose**.


## G. Added after "re-run the curve" — the corpus jackknife (§89.6)

**Correction recorded first:** §89.5 said *"run the curve again at n = 6 ... cheap, 7 minutes"*.
That conflated compute cost with data cost. **The corpus is five subjects; a sixth is a recording
session in the capture workspace.** The n = 6 prediction is not testable here and is now logged in
`OPEN_ITEMS` as blocked on a subject.

- The curve was re-run as asked and reproduces **bit-identically** (draws, curves, saturation and
  gate all identical; gate 0.0000 pt).
- **New:** `experiments/d2_ntrain_curve_jackknife.py` → `notes/d2/ntrain_curve_jackknife.json`,
  140 fits, thresholds frozen before the run. Sibling of `d2_ntrain_curve.py`, which is unmodified.
- `kmp_development.md` **§89.6** — shape robust / level not; the 7.76-point span; the
  drop-D2_05 curve at 97.0 %; the one-step extrapolation check (mean-step over-predicts).
- `CLAUDE.md` status block + reuse row; `METRICS_INVENTORY` §8b (jackknife row, rules 4–5);
  `OPEN_ITEMS` (n=6 blocked, sharpened recruitment target).
- **T5** added to `notes/d2/D2_cross_user_tables.png` / `.pdf`.

**Method note:** the frozen extrapolation criterion required *both* naive extrapolators to land
within the within-fold spread. On the `natural` arm one does and one does not, so it is recorded
as **failed** rather than re-specified after seeing the answer — §58's rule about not retro-fitting
a bar, and the failure direction (early-rise extrapolation over-predicts) is the useful part.
