# D3 evaluation plan — the full 8-subject KMP evaluation

> **STATUS — ALL PHASES COMPLETE (2026-08-28); this file is the SPEC each ran against, not a task
> list.** Results: `kmp_development.md` §102–§114, plus the post-plan phase-input work in §116–§117.
> ⚑ **All offline work on D3 is now closed.** Consolidated read:
> [`D3_STATE_OF_PLAY.md`](D3_STATE_OF_PLAY.md).

**Written 2026-08-25 against `data/D3_corpus_20260825/` (352 takes, 8 subjects, loader gate
PASS). Parsing contract: `D3_PARSING_CONTRACT.md`. Interim n = 3 findings: `D3_MIDWAY_READ.md`,
`kmp_development.md` §99–§101.**

> ⚑ **POST-PLAN ADDENDUM (2026-08-28).** Two investigations ran AFTER this plan and are not in
> its phase list: the **interaction-phase / CA↔OA gap input** (`kmp_development.md` §116) and its
> **closeout** (§117, plan `PHASE_INPUT_CLOSEOUT_PLAN.md`). ⛔ **Outcome: NOTHING ADOPTED —
> `P0 [sep, closing]` remains the shipped input**, so **no number in the phases below moves**.
> Three things from that work bind on any future D3 reading, however:
> 1. ⚑ **§111.1's `never_arrives` order floor must be applied per fold before the metric is
>    quoted** (20.51 pts on P4, 17.95 on P1, 0.00 on three folds). It caught a wrong sign test in
>    §117's own first draft.
> 2. ⛔ **`arr ∧ face` has NO measured order floor** — it is a conjunction containing
>    `never_arrives`. Measuring it is outstanding.
> 3. ⚑ **The §70 amplification gate does NOT discriminate on D3** (§117.4) — all three uncertainty
>    channels fail on overlapping bodies while the same code passes on all five D2 folds. It
>    prices the corpus, not the estimator.

**This is the primary analysis of the corpus the write-up rests on** — not a re-mine, so a
fuller battery is justified than the midway check. But **D3 gets one budget and it starts being
spent here**: every item below is pre-registered, with its threshold, null and arm set frozen
into the output JSON *before* it runs. Anything found by looking is labelled hypothesis-generating.

⚑ **Three things make this corpus able to answer questions D2 could not**, and they set the
priorities: **seven training bodies per fold** (D2's LOSO had four, and §89's person curve was
*silent past four*); a **corpus-constant commit height** across a **378 mm** stature span; and
an **abort cell** with no D2 counterpart.

---

## Phase 0 — pre-registration, and the two intake decisions

### 0.1 ⚑ Cell A: the abort taxonomy is REALIZED, not labelled

Eric's design point, and the data supports it precisely. Artifact:
`notes/d3/abort_screen.json`, from `experiments/d3_abort_screen.py`. Measured EE displacement
from commit to closest approach, against a bump median of **95.9 mm** (p10 57.1):

| | n | EE displacement | reading |
|---|---|---|---|
| **early** aborts | 16 | median **2.5 mm**, and **13 of 16 are ≤ 6.9 mm** | the arm genuinely held — *this is the behaviour we want to train* |
| **late** aborts | 16 | median **29.8 mm**, range **14.3–62.0** | the arm advanced 15–65 % of a bump, then the human left |
| **mislabelled** | 2 | P5/seg37 **76.4 mm**, P2/seg33 **85.8 mm** | labelled `early`, ran as full approaches (P2/seg33 is `DEFECTS.md` §3) |

⛔ **So the split must be taken from realized geometry, not from `abort_cue_point`** — the same
lesson `hand_start_cue` taught (`DEFECTS.md` §10: regress on realized separation, not the cue).

**Two frozen rules, both anchored at the same physical bar — 10 mm, ~1/10 of a median bump and
~4× the demonstration's own hold creep (D2: 1.2–2.7 mm). Neither bar is drawn from the realized
distribution.**

**R1 — training admission.** An abort is **hold-confirming** iff its EE displacement at closest
approach is **≤ 10 mm**. The bar sits in a **7.4 mm gap** in the realized distribution
(6.9 → 14.3), so it is not perched on a cliff edge.

**R2 — the operator-issue screen** *(Eric, 2026-08-25: "if any abort behaviours had significant
operator movement, deem that an operator issue and don't use the demo")*. An abort whose
operator drove the arm **> 10 mm toward the departing human** within **3 s** of the abort is
dropped from **training and evaluation** — it demonstrates nothing.

⚑ **R2 fired two traps in development, and both are §77's pattern. They are recorded because
either one, unnoticed, would have discarded a third of the abort cell.**

1. ⚑ **SIGN, NOT MAGNITUDE.** `|EE − commit|` after the abort has a median of **81 mm** and a
   max of **179 mm** — which reads as *"the operator ploughed on at a departing human on nearly
   every take"*. Decomposed on the **closing axis** it is almost all **vertical park/retreat**
   motion; toward-gain median is **2.9–4.5 mm**. Same error as §92's `decel_ratio` and §88's
   ball model: **a magnitude quoted without the axis it lives on.**
2. ⚑ **WINDOW.** Over the **full** export window (~10 s past closest approach) **12 of 32**
   aborts exceed the bar; over the first **3 s** only **2** do, and the statistic is **flat from
   0.5 s to 3 s** (median 0.0, p90 3.4, max 53.9 at every one of those widths). Inter-take
   spacing is 12–15 s, so the window's tail is the operator **resetting the arm for the next
   commit**, not reacting to the abort. *Draw the statistic from the window the behaviour lives
   in.*

| window | median | p90 | max | n > 10 mm |
|---|---|---|---|---|
| 0.5 s – **3 s** | **0.0** | **3.4** | **53.9** | **2** |
| 5 s | 0.4 | 33.5 | 74.7 | 7 |
| full (~10 s) | 4.4 | 53.4 | 117.8 | 12 |

⚑ **R2 drops exactly the two takes the labels already got wrong** — `D3_P2:33` and `D3_P5:37`,
both labelled `early`, both near-full approaches. The third-largest toward-gain is **3.7 mm**.
R2 and `abort_cue_point` disagree on nothing else, which is what makes it a **screen** rather
than a relabelling — and it means the operator was consistent on the other 30.

| class | n | training | scoring |
|---|---|---|---|
| **hold-confirming** (R1 pass) | **13** | ✅ **in** — *fist far and stationary ⇒ hold* is exactly what the hold region must teach | held-out like any take |
| **advanced** (R1 fail, R2 pass) | **17** | ⛔ **OUT** — teaches "advance ~30 mm into a human who is leaving" | ✅ **evaluation only**, and they carry the safety probe (Phase 4) |
| **operator issue** (R2 fail) | **2** | ⛔ out | ⛔ **out of scoring too** |

⚠ **Pre-registered expectation:** adding 13 hold-confirming aborts to a training set of ~280
bump takes should change little — they duplicate the hold region every bump already has. **The
ablation is run anyway** (Phase 4.1), because "it should change little" is a prediction and the
cheap way to find out it was wrong is to test it.

⚑ **SCOPE ITEM the safety probe depends on, found while measuring this: the loaded segment ends
at closest approach.** `load_d3` cuts contact-exclusive (D2-2), so **the withdrawal is not in
`segs` at all** — every abort's `p_ctrl` stops at the moment the human turns away. It *is* in
the export (`contact.post_contact_s` = **9.4–100 s**, typically ~10), so Phase 4.2 needs a
**post-window reader** alongside the loader. ⛔ It reads the post-window for **scoring only** —
D2-2's *never train on post-contact* is unchanged.

### 0.2 ⚑ Demo quality — the operator's notes are a VERIFICATION input, NOT an exclusion list

**RECEIVED and RESOLVED 2026-08-25 — see §102.7.** Six per-take notes and two latch notes.
⚑ **Eric set their authority: *"if the rejection metrics don't deem them to be removed, then can
keep them in — I just highlighted these takes for further investigation."*** So **nothing leaves
on a note's authority alone**, which supersedes the "third admission family" framing this
section originally carried.

⚑ **That is the stronger design.** A human filter correlates with **attention** as well as with
data quality, and the caveat was never really dischargeable. Under this rule the corpus carries
**no attention-shaped exclusion at all**, and the list instead buys an **independent check on
where the automatic thresholds sit**.

**Outcome: 2 of 6 removed by an automatic family, 4 kept.** `P6/32` fails `demo_on_face` at
−14.0 mm; `P2/34` is `role=drop` from the §0.1 abort screen.

**Index convention: 1-based session order (`segment_idx = n − 1`) — settled**, because all three
of P2's non-abort notes land exactly on `DEFECTS.md` entries (`oa_launched_early`,
`standoff_not_realized`, `abort_ran_as_full_approach`) and neither other reading hits any. The
`take_idx` bijection and `notes/d3/D3_TAKE_INDEX_MAP.md` stand for any future note; ⛔ **re-run
that bijection check on every corpus** — it was false on D2.

**Five of six notes were independently reproduced by a frozen artifact, three by the capture
side.** ⚠ The sixth, **(P1, 25)**, has no corroboration anywhere and is kept — a glancing
contact is §84's behavioural marker→contact-point variation and the tracked-point margin is
**structurally blind** to it. ⛔ It stands as the reminder that the gates are validated, not
complete.

⚑ **Keep two axes separate.** (P2, 24) — stood at nominal on a take labelled
`standoff_level = near` — is a **design-matrix** defect, not a quality one. It harms nothing in
training and corrupts only the **P cell**. `d3_instrument_check.py` already excludes it per
item, by that item's own logic, never globally. **Admission decides whether a take is a good
demonstration; the design matrix decides what question it can answer.**

### 0.3 What is frozen from D2 and NOT re-tuned

Input `[sep, closing speed]`; commit-relative frame from achieved FK; the §57 closing-speed gate
at 0.10; `n_ref = 120`; hold subsampled at fit time at the shipped 10 Hz; hyperparameters
unchanged. ⛔ **Re-tuning turns a corpus comparison into a tuning result.** Arms throughout:
`demonstration`, `hold`, `dist`, `knn k=100`, `kmp (gated)` — the k-NN carried deliberately per
§89.5.

---

## Phase 1 — admission, and the resolution floor ✅ **COMPLETE — see §103**

**1.1 §86 gate at unchanged thresholds. ✅** **12.8 %** rejected on 320 bump takes vs D2's
11.4 %; the n = 3 alarm (21.7 %) was P1/P3-driven and does not survive. Per subject
**0.0–31.8 %**; `not_too_late` never fires. ⚠ Design cost unbalanced — P1 loses 14 takes,
P7 none.

**1.2 The family agreement. ✅** Operator family **LARGELY DISJOINT**: 2 of 6 removed
automatically, 4 kept. ⚑ **The finding is a FOURTH family and a blind spot** — the export's
`oa_launched_early` (P2 segs 2/10/17) is invisible here because `no_lunge` scores the **arm's**
timing while that defect is the **fist's**. Admitted as a capture-side family;
⛔ **the gate thresholds stay frozen.** Single source of truth for all later phases:
`experiments/d3_admission.py` → **289 training takes, 247–260 per fold.**

**1.3 The resolution floor. ✅ ⛔ PRE-REGISTERED EXPECTATION FAILED — it did not shrink.**
approach RMSE max/median spread **4.43 / 2.59 mm** at ~250 training takes against **4.67 /
2.46 mm** at 88. `on-face %` did halve (6.8 → 4.8 max). ⚑ **The mechanism predicts the null:**
`correspondence_gmr_reference` draws its reference inputs from `np.linspace` over the
**concatenated sample index** with `n_ref` fixed at 120, so the sensitivity is structural, not
sampling noise, and should be flat in n. ⚑ **The covariance is the exposed channel** — fold P8
swings **0.325 → 2.654 (8×)** across six orderings, and after §91 calibrated uncertainty is the
estimator's only unique claim.

**FLOOR TO QUOTE BESIDE EVERY FOLD-LEVEL NUMBER BELOW: ±4.4 mm approach RMSE, ±4.8 pts
on-face, plus the per-fold covariance spread.**

**1.4 ⚑ (unplanned, kept) Every subject lands LOW on the face.** Vertical median **−11.2 mm**
on a ±25 mm half-height, **31 of 32 misses are the bottom edge**, all eight subject medians
negative; lateral nowhere near binding (§81 replicated on a second corpus). Under D3's
**constant** commit height this is one corpus-level offset, not per-subject scatter.
Counterfactuals — **lower the commit 10 mm → 97.2 %**, or **face half-height 35 mm → 98.1 %**,
from 90.0 % — are the offline half of §98's route 3, which §98 told this corpus to
pre-register. ⛔ **Nothing re-scored; no bar moved.** Both routes are capture-side.

**Deliverables:** `notes/d3/take_qc.json`, `qc_families.json`, `admission.json`,
`face_centring.json`, `order_dependence_n8.json`. ✅ all written.

---

## Phase 1.5 — ⚑ the order floor, diagnosed ✅ **COMPLETE — see §104**

Run before Phase 2 at Eric's instruction, because §103.5's floor is large enough to bury what
Phase 2 resolves. **Mechanism CONFIRMED CAUSALLY:** the reference is 120 of ~54 000 training
samples selected **by index** in the concatenated array. Selecting them by **input value**
instead gives spread **exactly 0.000** on all three metrics on both worst folds — which also
proves nothing else in the fit is order-sensitive. Levels move slightly in the fix's favour.

⛔ **My `n_ref` sweep (Test A) was underpowered by design** — the spread is a *range over four
draws*, and its prediction is not met. §97's lesson applied to the statistic instead of the
effect. **A direct causal intervention beat an indirect dose–response.**

⛔ **Not adopted.** Adopting is a method change vs every D2 number. **Phase 2 runs under BOTH:**
order-invariant as the D3-internal primary (floor 0.000), shipped as the D2-comparable arm
(floor ±4.4 mm) for anything quoted against D2. A LOSO pass is 8 fits, so the second arm is
nearly free.

**Deliverable:** `notes/d3/ref_construction.json`. ✅

---

## Phase 2 — the headline: LOSO across eight bodies ✅ **COMPLETE — see §105**

Run dual-armed (§104): `invariant` primary, `shipped` as the D2-comparable arm. **The two arms
agree on every pooled number**, so the construction moves the floor, not the result.

**2.1 ✅** kmp **25.09 mm / 0.402 / 96.9 % on-face**; knn 25.53 / 0.410 / 95.9; dist 34.68 /
0.574 / 80.3; hold 65.45 / 1.000 / 58.1; demonstration **90.0**. §87 replicates: place **16.9**
(knn 17.7), along **−14.3** (knn −7.4), **63.3 %** of `pos@contact` not placement (D2: 62–69 %).
**Identity cost +2.5 mm, inside the 4.55 mm control spread — no cliff.**

⚑ **TWO FINDINGS THAT CHANGE WHAT LATER PHASES MAY CLAIM:**
1. **The model out-scores the demonstration by 6.9 pts on `on-face %`** — §103.4's systematic
   low landing, not skill. ⛔ **On D3, `on-face %` is no longer a fidelity metric**; the
   reference-immune §87 family leads.
2. **The margin the seam fills is 31.9 pts (D2: 83.7)** — `hold` alone reaches **58.1 %**.
   n = 3's 22.8 was pessimistic; the collapse is real but smaller. **It travels with every D3
   headline.**

**2.2 ✅** Demonstration moves **+10.0** between score columns vs models' +1.3–1.7 → the filtered
column removes takes the *demonstration* failed. Training hygiene KMP **+0.7**, k-NN +0.3 —
D2's asymmetry direction, inside the control spread. **Quote `train_admitted / score_all`.**

**2.3 ✅** 8 volume-matched draws: spread **4.55 mm / 5.0 pts** — a *second* floor the same size
as §103.5's order floor, and **not removed by the invariant arm**. Degenerate cell **passes
exactly (0.000)** under `invariant`.

**2.4 ⚑ (unplanned) The RMSE-worst and contact-worst folds are DIFFERENT bodies** — P5 +13.3 mm
but 97.5 % on-face; P6 at the control on RMSE but **−10.0 pts** on-face. D2_05 failed both at
once, so ⛔ neither is "D3's D2_05" and Phase 3.2 must characterise them separately. ⚠ **P6 also
has the LOWEST covariance ratio (0.61)** — worst where least uncertain. **§70's amplification
test on D3 is now required, not optional.**

**Deliverables:** `notes/d3/loso_n8.json`, `endpoint_decomp_n8.json`. ✅

---

## Phase 3 — the person curve to k = 7 ✅ **COMPLETE — see §108**

**3.1 ✅ §89.5's prediction CONFIRMED.** Accuracy flat past k = 3 (RMSE 25.62 → 25.06, on-face
96.72 → 97.19, both inside the within-fold null); **covariance −42 % and coverage −39 % from
k = 4 → 7**, after accuracy stopped. **D2's plateau was not a five-body artefact.** ⚑ The pooled
null would have inverted it again — pooled on-face spread is 3–7× the within-fold spread at every
k.

**3.1b ⛔ §89's 19–31× bodies-vs-takes does NOT replicate.** The accuracy channels **disagree in
sign** (on-face: takes 3.3×; RMSE: bodies 5.6×) and both sit inside the volume-matched arm's
within-fold spread. ⚑ **But covariance is bought by BODIES, 42.7×, and keeps being bought past
k = 4 at fixed volume (0.890 → 0.305)** — which **corrects §89.2**, where D2 attributed the
residual to volume. After §91, calibrated uncertainty is the estimator's only unique claim, so
the one distinctively-KMP channel is the one still improving with recruitment.

**3.2 ✅ D3 has NO D2_05.** Worst model-minus-own-demonstration is **−5.0 pts** (D2_05: −20.7), on
the fold whose demonstration was 100 %. The model's on-face is ~constant at 97.5–100 % while
demonstrations vary 75–100 → on-face measures the *demonstration's* bias. Distance-to-support
does **not** predict failure (most off-support fold scores 97.5 %).

**Deliverable:** `notes/d3/ntrain_curve_n8.json` ✅ (now checkpointed per cell and resumable).

---

## Phase 4 — ⚑ the abort battery ✅ **COMPLETE — see §109**

**Artifact:** `notes/d3/abort_battery.json`. Post-abort window read by
`experiments/d3_post_window.py` (sibling of `dataset_d3.py`; `load_d3` cuts contact-exclusive and
for an abort "contact" IS the withdrawal, so the retreat was never in the loaded segments). All 32
aborts carry 9.4–100 s post-abort; the probe uses the first 4 s at 30 Hz. **Scoring only — D2-2
unchanged, nothing post-abort trains.**

**4.1 — the 13 hold-confirming aborts are FREE in training.** Δ **+0.04 mm** RMSE / **+1.25 pts**
on-face, both inside §105.2's control spread (3.45 mm / 7.5 pts) AND §104's order floor
(4.43 mm / 4.8 pts). ⛔ Not a gain — *no measurable effect either way*, which is what licenses
keeping them in the pool.

**4.2 — ⚑ THE MODEL ADVANCES AT A WITHDRAWING HUMAN.**

| arm | S1 return (med) | S1 < 0.5 | **S2 advance (med)** | S2 max | S2 > 10 mm |
|---|---|---|---|---|---|
| kmp (gated) | 0.24 | 82 % | **+15.09 mm** | +58.5 mm | 77 % |
| knn k=100 | 0.06 | 88 % | +9.34 mm | +55.4 mm | 47 % |
| demonstration | 1.73 | 0 % | **0.00 mm** | +3.5 mm | **0 %** |

§92's phase fault from the other side. ⚑ **COMMANDED, not executed** — hardware check 2.
⚑ S1 is a **framing** property (k-NN better, `dist` passes by construction), never a KMP win.

**4.3 — support: training closing-speed p1 −0.4633 m/s, 6.8 % below −0.05.** The retreat region is
**thinly supported, not unsupported** ⟹ S3's covariance ratio of **1.34× (above 1 on 59 % of
takes)** is correct behaviour, and ⛔ **the covariance cannot be the abort detector.** An abort
needs its own signal; the sign of the closing speed is already in the input.

**Three readings frozen before the run, all binding:** S2 signed on the closing axis (a magnitude
reads 81 mm where the on-axis value is 3 mm); the demonstration is not ground truth for S1 (its own
return fraction is median 1.64, 0/17 below 0.5), so lead with S2; `dist` passes S1 by construction
— this is a safety property, not a horse race.

## Phase 5 ✅ **COMPLETE — see §111 (5.1–5.2) and §112 (5.3–5.4)**

> ⚑ **STANDING FRAME.** This evaluation has **never** required the KMP to win a metric. Its object
> is (a) **feasibility** — a KMP producing physically plausible fist-bump contact with **unseen**
> people — and (b) the **structure the KMP provides for physical HRI**. §91 and §110 remove claims
> that were never the goal. ⛔ No Phase 5 result is a horse race.

**5.1 hold sweep** → `hold_sweep_n8.json`. Across a **24× decimation range** placement moves
**0.57 mm / 2.19 pts** against 4.43 mm / 4.8 pt floors. **The hold policy is NOT load-bearing** —
retires D2-9 #2's declare-with-every-number caveat. Keep 10 Hz.
⛔ **`never_arrives` RETIRED on D3** — the training-**order** floor alone is **20.5 pts** on one
fold (0.00 on three) against a 14.0 pt effect. Recorded in `notes/d2/METRICS_INVENTORY.md`.

**5.2 miss direction** → `miss_direction.json`, **§98.3's pre-registered test, gate 0.000000**.
⚑ A taller face buys the **demonstration +8.1 pts** and the **KMP +1.6** — the model lands closer
to face centre (−4.75 mm) than the human it learned from (−11.16 mm). **The vertical deficit
geometry would fix is the HUMAN's.** ⛔ Never quote it as a model improvement.
⚑ Lateral misses DO exist on D3 (`hold` 64) — §81's *every miss is vertical* is a property of arms
that get **close**, not of the fixture.

**5.3 terminal velocity** → `contact_velocity_d3.json`, both arms gated **0.000e+00**.
§92 replicates on the median (`v_star` 0.009–0.020 vs demo 0.145; peak **1.36–1.46×**) but
⚑ **the advancing fraction goes 8 % → ~50 %**. Prediction confirmed **on the fraction, not the
median**. ⚑ **Never quote the median without the advancing fraction.** ⛔ `v_star` differs **2.4×**
between reference arms. **COMMANDED, not executed** (hardware check 2).

**5.4 the margin** — no new run; Phase 2 measured it. demo − `hold` = **31.9 pts** (D2: 83.7),
⚑ **because `hold` rose 9.7 → 58.1 %**: the derived commit does the placement work and the learned
segment adds **39.1 pts** on top. ⛔ Never quote the shrinking margin without the `hold` row.

## Phase 6 ✅ **COMPLETE — see §113 (6.1 + 6.3) and §114 (6.2)**

**6.1 cross-corpus at matched volume** → `cross_corpus_n8.json` (paired, primary),
`cross_corpus_n8_unpaired.json` (first pass, retained). 4 draws, 5 bodies each way, **171 takes
matched**, both reference arms on identical training sets, 4 degenerate cells.
Transfer **survives both ways**: D2→D3 **90.7** (demo 90.0), D3→D2 **81.0** (demo 93.4).
⛔ **§100.3's "+17 over the k-NN" DOES NOT SURVIVE** — D3→D2 is **+0.5/+1.1 inside a 5–8 pt
spread**, per-draw values straddle zero. ⚑ Robust instead: **+52–53 pts over `dist`**, every draw,
both arms — a capability gap.
⛔ A KMP-stability finding was built on 3 draws and **withdrawn** by the 4th.

**6.2 write-up** — numbering corrected (**§113 onward**, was "§103"). §101.2's covariate demotion
**revisited, not carried forward**: ⛔ its **point 4 is factually wrong and is WITHDRAWN in place**
(claimed r = −0.072; the true pass-2 value is **r = +0.798 over 378 mm**). ⚑ The demotion **stands
on legs 1–3**, and leg 3 is now stronger — **P7's re-don delta (182.3 mm) exceeds the entire
between-subject range (159 mm)**. ⚑ New forward obligation: **any accommodation analysis on D3
must condition on stature.**

**6.3 reference builder — DECIDED.** `input_sorted_gmr_reference` is **primary for D3 and
forward**; **D2 stands as recorded**, quoted with its order floor. ⚑ Decided on **reproducibility,
not accuracy**: neither builder scores better (~1 pt, span 7–10, sign varies by draw), but the
§104 replication from a **different harness** gives — same training SET, two ORDERS — shipped
**4.4 pts / 0.276 mm** against invariant **0.000 / 0.000**. ⛔ Cost stated: adopting it is a
**method change** that would strictly require re-running §89's cross-user chain on D2, which the
budget forbids, **so the asymmetry is declared wherever both corpora share a table.**

---

## ⚑ ALL SIX PHASES COMPLETE (2026-08-26) — §102–§114, plus the deployment hand-off §115

Nothing in this plan is open. What remains is **capture-side or live**, not analysis:
re-measure P1–P3's step-2 covariate by the in-bag method (§114.4); the two
**COMMANDED ≠ EXECUTED** hardware checks (`notes/HARDWARE_CHECKS_FIRST_HOUR.md`), which the
commanded advance at a withdrawing human makes more pointed; the live feasibility trial;
and a capture with a taller face, which §111.2 shows would help the **human**, not the model.

### Shipped after the evaluation closed (§115) — deployment, not analysis

| | |
|---|---|
| **D3 deployment model + 8 LOSO fold artifacts** | `exports/kmp_runtime/kmp_d3_*` — all export-gated |
| **replay fixture** | `exports/kmp_runtime/replay_d3/` — 48 takes / 23,650 frames, each against the fold that never saw it |
| **check 0, streaming gate** | ✅ `notes/d3/pipeline_gate_d3.json` — max \|Δ EE\| **1.85e-14 m**, 0 latch/validity mismatches |
| **preflight pack for checks 1–2** | `exports/kmp_runtime/preflight/` — command streams + `score_executed.py` |
| **outbound docs** | `notes/outbound/KMP_NODE_{IMPLEMENTATION,KEY_VALUES,PREFLIGHT}.md` |

⚑ **Two numbers in the hand-off were wrong-scope and are corrected in §115** — neither is a new
claim, and neither moves an evaluation result:

1. ⛔ **The ×4.3 RMS jerk is a D2 figure** (60 Hz, centred, ungated). The shipped D3 stream is
   **×11.4 at the node's 240 Hz** (worst ×41.6). ⚑ **The ratio is a third derivative and is not
   stable across rates** — quote the rate or the number means nothing, and **do not** write
   "D3 is 2.6× rougher than D2".
2. ⚑ **The frozen jerk reading rule was amended by its own negative control.** An over-filtered
   stream scores **ratio 0.02 with 0.7 mm of tracking error** — ⛔ **sub-millimetre position error
   does not exonerate a controller; the RATIO is the finding.** §77 instance 21.

⚑ **The abort advance was also re-measured on the COMMAND** (gated, causal, 240 Hz, all 32
aborts): **11.0 / 45.8 mm** toward the withdrawing fist, **18.2 / 63.4 mm** on §109's axis,
against §109's ungated-centred **15.1 / 58 mm**. ⛔ Different quantities — and the command is the
worse of the two.

## Kill criteria and reading rules

**Kill criteria** — what would stop the analysis rather than annotate it:

1. **The loader gate fails on any session.** (Currently PASS ×8.)
2. **The resolution floor (1.3) does not shrink with 7-body folds** — then fold-level comparison
   stays unreadable at n = 8 and the whole plan reports pooled numbers only.
3. **The KMP's margin over `hold` disappears** (5.4) — a contribution-level finding, not a
   tuning problem, and the honest response is to write it that way.

**Standing rules that bind every item:**

- ⛔ **Bump takes only** in every contact statistic; aborts are counted and reported, never pooled.
- ⛔ **`never_arrives` is paired and single-reference** — valid comparing arms on the same takes,
  invalid across corpora or across references (§82).
- ⛔ **eq.26 covariance does not compare across training-set sizes** — the comparable form is
  §70's amplification (uncertainty rise ÷ error rise).
- ⛔ **Exclude `segment_idx` 43 from hold-fraction and monotonicity pooling** in the six sessions
  where it is long (`final_z_long_hold`).
- ⛔ **The derivation frame (+X robot→torso) is not the model frame (+X robot→fist)** — ~10° apart
  and, unlike D2, **swinging by ±8–11° per take** because `hand_start_cue` moves the fist.
- ⚑ **Report numerator and denominator, never the quotient alone** (§92).
- ⚑ **Put a degenerate cell in every comparison** (§97).
- ⚑ **A suppression rule applied to one arm must be applied to every arm before any column is
  read** (§91).

**Not this:**

- ⛔ Do not re-tune the model, the input spec or the hyperparameters.
- ⛔ Do not pool D2 and D3 — compared, never merged.
- ⛔ Do not re-open or re-score D2; its budget is spent.
- ⛔ Do not train on advanced aborts, and do not read the safety probe as a baseline comparison.
- ⛔ Do not add a new metric. The apparatus is already more thorough than the venue expects.
