# D2 open items — raised during W1 (2026-08-13)

Workspace-local record. Anything that lands a result goes to `kmp_development.md`
(the outbound channel); this file is for items raised and parked.

## 1. D2_02 per-take registration jitter — ## CLOSED 2026-08-17 (§85). NOT a real error.

> **The metric that raised this is the wrong metric.** `reg_dev_mm` measures the **translation
> component** of a rigid transform, which is origin-dependent and **not a geometric quantity** —
> the rotation partly compensates it. Asking instead where a point in the **interaction volume**
> lands under each per-take registration:
>
> | subject | `reg_dev_mm` p90 | **actual point displacement** p90 |
> |---|---|---|
> | D2_01 | 3.32 mm | **1.24 mm** |
> | **D2_02** | **18.14 mm** | **6.73 mm** |
> | D2_03 | 6.70 mm | **2.72 mm** |
> | D2_04 | 2.65 mm | **1.16 mm** |
> | D2_05 | 1.99 mm | **0.96 mm** |
>
> **`reg_dev_mm` overstates the geometric effect by 2.1–2.7×, consistently.** Worst single take
> corpus-wide is **8.0 mm** (not 20.2); the median take is **0.5–1.2 mm**. D2_02's 14 outlier
> takes also share near-identical deviation vectors (≈ `[−9, +8, −13] mm`), so the node published
> **two discrete registration solutions**, not noise — and substituting the session median moves
> the contact geometry by under 1 mm, which is what a decomposition difference looks like.
>
> **So D2_02 is not "~5× the others and ~18 % of the modelled signal"; it is 6.7 mm p90 against a
> ~100 mm correction, in family with D2_03.** Nothing needs re-scoring. Field authority (per-take
> values) costs at most ~8 mm on one take, ~1 mm typically. **Read any existing `reg_dev_mm`
> figure as ~2.5× the geometric effect;** the field is retained unchanged so prior manifests stay
> reproducible.
>
> It was also **not** the cause of D2_02's contact anomaly — that is behavioural (§84).

**Original record, retained.**

**Why it may matter.** The registration is an **additive output-side bias** with
no track-C analogue (track-D invariant 3). The EE correction the model has to
produce is only ~100 mm on D2_02, so 18 mm of registration jitter is ~18 % of
the signal — not a rounding error on the channel being modelled.

> ## ⚑ RESOLVED 2026-08-17 (§83) — NOT the cause of D2_02's contact anomaly, but partly real.
>
> §82 proposed that this jitter was displacing D2_02's apparent contact plane. **Falsified:**
> registration deviation does not correlate with the per-take contact-offset residual on any
> subject (|r| ≤ 0.13), it is an order of magnitude too small (median 1.0–2.3 mm against
> 11.7–16.8 mm of contact scatter), and **`robot_top` moved 0.13 mm across D2_02's entire
> 19.8-minute session**. The real cause is **behavioural** — the subject contacted with a different
> part of the fist from order ~39 (§84). A forearm-cluster move at order ~28 is a *separate*
> instrumentation event that does not touch the fist↔EE chain.
>
> **What survives, and it is new:** ~5 D2_02 takes publish a `t_base_mocap` deviating
> **18–19.6 mm** from the session median while `robot_top` says the geometry moved 0.13 mm. So
> **the published per-take registration is wrong on those takes**, and `robot_top` is the
> independent check this item was parked for want of. It is a capture-side registration-solve
> question, it affects a handful of takes, and it does **not** block anything — but "field
> authority says use the per-take value" is no longer the end of the argument, because there is
> now a physical measurement that contradicts the published value on specific takes.

**Why it is parked rather than fixed.** Field authority says use the per-take
value; substituting a session median would be a modelling decision, and W1's job
was to load faithfully, not to smooth. `reg_dev_mm` is recorded per take in
`notes/d2/<subject>_manifest.json`, so the decision stays available and visible.

**Trigger to revisit.** If D2_02 behaves anomalously as a LOSO fold (W6), or if
its accommodation split (W7) is out of family, test the session-median
registration as a declared sensitivity arm before concluding anything about that
subject. Do **not** switch to it silently — corrected and uncorrected rows must
not share a column (the D1 Tier-0.1 rule).

Not yet known whether this is `robot_top` marker noise, a genuine rig bump
mid-session, or momentary occlusion at derivation time. Deciding that needs the
`robot_top` stream over the whole session, which is in the export.

## 2. `commit_height_residual` sign convention in CLAUDE.md D2-6 — FLAGGED

The D2-6 table prints D2_05 as **+177.9 mm** while its other four rows carry the
opposite convention (`own α − frozen α`, which gives −177.9 for D2_05). The
magnitude is right and agrees with the surrounding prose ("put its commit 182 mm
above where they actually bump").

Resolved here as **positive = the commit sat ABOVE the subject's own preferred
bump height**, so a positive residual means the subject reached up and their
accommodation share is inflated by construction — which is the direction that
matters for W7. Both values are emitted (`commit_height_residual_mm` against the
rule each subject was actually recorded on, and
`commit_height_residual_vs_frozen_mm` for comparability with the D2-6 table).

Worth correcting in CLAUDE.md, since this covariate is what separates a W7 result
from an artifact.

**Related, and it is a result rather than a defect:** D2_05's α was adjusted
because the frozen ratio placed its nominal commit too high — it refused 55 of 60
takes. The constant-height re-record cut that subject's residual from **+177.9 mm
to +37.5 mm**, putting it in family with D2_02's +50.5 rather than leaving it an
outlier. Independent support that the constant-height rule placed that offer well.
D2_05 still carries `different_commit_rule: true` and must be excluded or
conditioned on wherever commit placement is treated as a corpus constant.

## 3. `delta_vec` units — RESOLVED, recorded so it is not rediscovered

`delta_vec` / `delta_vec_realized` are in **millimetres**; every other position
field in the corpus is in metres. Not stated in the export README. Exposed by the
loader as `delta_vec_mm`. A loader that treats them uniformly puts the entire
displacement ladder — the corpus's only coverage instrument — 1000× off.

## 4. Registration transform direction — RESOLVED, kept as a permanent gate

`T_base_mocap` is the **forward** mocap→base transform (`p_base = R·p_mocap + t`),
determined numerically, not from the field name: it carries `L2.p_robot_mocap` to
the base origin within 2 µm and `L7.p_capped_mocap` to `out.t_goal_base_xyz`
within 0.1 µm.

Applied inverted it leaves the fist and EE **1.47 m** apart at contact, never
converging — and **every other W1 check still passes** (counts, labels, travel
distances, contact offsets). The only check that caught it was reproducing the
export's independently-annotated `contact.sep_mm` from the loaded streams, which
is now a permanent gate (`contact_sep_reproduced_mm`, currently 0.25–0.46 mm).

---

# Added by W3–W7 (2026-08-13)

## 5. Hold-phase creep — **CLOSED 2026-08-13, FIXED** (`kmp_development.md` §57)

**Fix: gate the output on the INPUT closing speed at 0.05–0.10 m/s.** Creep → 0, launch
timing *improves* (−67 → −33 ms), and approach RMSE, pos@contact, never-arrives and
min-gap are unchanged to the digit. It reads only causal input, so it is a deployment
state machine rather than an output filter and cannot be fooled by the bias it suppresses.

**An output deadband is the wrong fix.** Soft thresholding shifts launches from early to
**late** (29 % → 53–83 % of takes) and degrades pos@contact to 30–38 mm. A hard deadband at
10 mm *looks* free only because the threshold equals the launch-detection threshold, so the
metric is blind to it by construction; its real cost is a 10 mm **step command** on a
compliant arm.

Original description retained below for the record.

### (original) Hold-phase creep — FIX BEFORE ANY LIVE TRIAL

The fitted KMP carries a **standing bias of 1–11 mm during the hold**, where the demonstration holds
within 1.2–2.7 mm (`kmp_development.md` §54). Per fold: D2_01 10.8 mm, D2_02 7.0, D2_03 1.2,
D2_04 6.4, D2_05 5.3.

**Why it matters more than its size suggests.** It is invisible to every RMSE number (it is inside
the hold window, where the true displacement is ~0 and the errors are small), but a robot that drifts
a centimetre while waiting reads as twitchy. It also **trips the 10 mm launch-detection threshold**
used by every metric in this workspace, which is what makes D2_01's launch error look like −1608 ms
when the arm is not actually lunging.

**Likely fix:** a deadband on the predicted correction, or an explicit hold state until the query
leaves the hold region. **Measure after fixing rather than assuming** — and note the fix interacts
with the launch threshold, so the metric moves too.

**Related trap:** early launch and `never_arrives` trade off directly — a model that starts early
always arrives. D2_01 has the corpus's *best* never-arrives rate (24.5 %) for exactly this bad
reason. Never read `never_arrives` without launch timing beside it.

## 6. `n_ref` under-provisioning — **CLOSED 2026-08-13, NO ACTION** (`kmp_development.md` §58)

**The hypothesis does not replicate.** On the full five-fold LOSO, approach RMSE moves
**0.3 mm** across `n_ref` 120 → 480 and pos@contact **0.2 mm**; never-arrives wanders
non-monotonically (50.4 → 55.3 → 52.7 %) inside its own ~25-point draw noise.

**`n_ref` stays at 120.** No method change, no D1 re-issue.

§51's ~7-point figure was measured on a **single control fold** and should not be quoted.
The lesson is the one §51 itself established, turned on §51's own speculation: **a one-fold
measurement of a high-variance metric is not a measurement** — and `never_arrives` is
exactly the statistic that section had just disqualified for cross-fold use.

**Left unmeasured by decision:** whether D1's published numbers are `n_ref`-sensitive. The
D1 arm was killed mid-run because with no re-provisioning warranted there is nothing to
re-issue. Only worth answering if someone re-fits D1.

## 7. Calibration-export reader — BLOCKS W7's reach regression

`functional_reach_mean` needs the C1 fit (shoulder centre from step 3, shoulder-to-fist at the step-6
plateau). The D2 calibration pipeline has not been run, and `experiments/dataset_calibration.py`
reads **bags** while D2 ships **exports**. The five calibration bags are in hand.

Unblocks: W7's reach regression (§52), and the independent per-subject α evidence. **Head height must
not be substituted** — §22 measured approach-axis reach shape as orthogonal to stature, so it is a
known-bad proxy and would manufacture a null.

⚑ **UPGRADED 2026-08-18 by §89.3 — this is no longer housekeeping, it is the missing arm of a
completed analysis.** §89.3 ran the whole body-covariate chain on what *is* available and found the
per-subject question **NOT IDENTIFIED at n = 5**: head height, own α, preferred bump height and
commit-height residual are **rank-collinear at max |ρ| = 0.90**, i.e. the same ordering, so no
effect can be attributed to one of them. `functional_reach_mean` is the one candidate that is
**independently known to be orthogonal to stature** (§22) and would therefore *break* the
collinearity rather than add to it. **Every other covariate on the list is redundant with head
height on this corpus; this one is not.** Fix stays capture-side: re-export preserving writer
segments, or ship `calibration_manifest.json`.

## 8. Positional task tolerance — STILL THE TOP BLOCKER

Unchanged from CLAUDE.md, restated because W1–W7 sharpened exactly what it would buy. Every D2 number
is a **margin over a baseline**; none is an absolute pass/fail. The measured residual the human's own
loop must close is now known — and **quote the decomposed pair, not the conflated `pos@contact`**
(§79): the KMP leaves **15.5 mm perpendicular alignment** (demonstration 14.9) and a **4.1 mm
along-axis shortfall**, against `hold`'s 70.8 mm. So the
tolerance study is the one thing that converts these into "good enough" or "not yet".

No robot, no KMP, ~1 day, ≥8 participants, graded 0/2/4/6/8 cm lateral + vertical offsets with
participant-reported success/awkwardness.

## 9. Vertical accommodation split is confounded — needs the α re-freeze

Vertical robot share is ≈ 0 on three of five subjects, and it correlates with
`commit_height_residual` at r = −0.56 (n = 5) — the direction the artifact predicts (§52). **Not
interpretable on this corpus.** The lateral split is the interpretable one and is better powered
(60 takes vs 19). Unblocking is a capture-side decision about α's functional form, which this
workspace reports and does not patch.

---

# QUEUE STATUS (updated 2026-08-14) — items 2, 3, 4 RAN; item 5 BLOCKED

Full record: `kmp_development.md` **§62–§66**.

| # | Item | Outcome |
|---|---|---|
| 1 | Orientation channel | **DONE 2026-08-13 — negative** (§61) |
| 2 | H-cell hold/go | **DONE — FAILS the frozen ≤0.5 bar.** Demo ratio **0.592** against a calibrated null of **1.060**: real differentiation, better than D1's ~1.0, short of the bar. Two sharper findings: the metric is **degenerate as a model comparator** (`dist` "passes" at 0.033 by construction), and the genuine sustained hesitations (≥250 ms) show **no** differentiation at all (1.343, n=3) while the sub-threshold ratios come from brief coupled decelerations. Only **11 of 30** takes carry an instrument. (§63) |
| 3 | D1↔D2 delta | **DONE — assembled from frozen artifacts.** The within-corpus margin over `dist` is **preserved and slightly larger** on D2 (frac_err +0.111 → +0.166). Not identified: every confound moves together. (§64) |
| 4 | 26 Hz rate ablation | **DONE — the closing-speed arrival advantage COLLAPSES** (+13.7 → −0.9 points). Placement survives untouched. Also caught: **§55 quotes a within-subject 44.5-point gap inside a table headed "unseen person"; the LOSO gap is 13.7.** (§62) |
| 5 | Calibration reader | **BLOCKED AT THE EXPORT — not built, deliberately.** The six-step structure is absent: **1 writer gap per bag, not 5**, and still-episode counts range 5–11, so no fallback segmentation has ground truth. Building one would manufacture `functional_reach_mean` for W7's regression. **Fix is capture-side**: re-export preserving writer segments, or ship `calibration_manifest.json` (track-D open item 2, open since 2026-07-29). (§65) |

## 12. The estimator question — RESOLVED 2026-08-14, and it narrows the claim (§68–§71)

`dist` was audited and is **near-optimal for its class** (within 0.6 % of the irreducible 1-D
bound; resolution, occupancy and clamping all clean). So the margin over it is real — but it
measures *what a scalar-keyed lookup cannot do*, **not what learning buys**.

**A k-NN regressor at k = 100 matches or beats the KMP on accuracy, arrival, hold creep and
launch timing.** The KMP's defensible advantages are the two axes no accuracy metric sees:

| axis | winner |
|---|---|
| approach RMSE, `frac_err` | tie (KMP +0.7 mm) |
| pos@contact, arrival, creep, launch | **k-NN** |
| **command smoothness** | **KMP, 3–6×** |
| **calibrated uncertainty** | **KMP** (only arm whose amplification never drops below 1) |

**Consequence:** stop writing "the learned KMP beats non-learned alternatives". Write *"a simpler
regressor reproduces the demonstrations at least as accurately, but the KMP produces a markedly
smoother command and is the only arm with a calibrated notion of its own competence."*

## 19. `pos@contact` IS DEMOTED — it is conflated (§79)

`endpoint_mm` = ‖pred[:,−1] − true[:,−1]‖ at the **demonstration's** contact frame, so it charges
**temporal lag as spatial error**. Decomposed against the observed fist on the base +Y axis:
**perpendicular alignment 15.5 mm** (demo 14.9) and **along-axis shortfall 4.1 mm**; 49 % of
takes are *aligned but short*, and genuine misalignment is **10.7 %** vs the demo's own 10.0 %.

**It separates `dist` decisively** (misaligned on 52.4 % of takes, on every fold) and **does NOT
separate the KMP from the k-NN** (paired McNemar p = 0.122, 263/290 takes agree).

**Keep reporting `pos@contact` for continuity with §55/§72 and D1 comparability, flagged as
conflated. Lead with the decomposed pair.**

## 18. TWO STANDING RULES ADDED 2026-08-14 — read before designing any comparison

**§77 — recurrent failure modes.** 13 instances now, **never once a wrong formula**: always a
number that looks like a result until its **null, scope or configuration** is checked. Newest and
most instructive: a **constant-speed `ramp` null** showed the **highest** speed correlation of any
arm, from **one** `np.gradient` frame at the launch step — and **survived the first fix**, because
the null was rebuilt inside the trimmed window so its artifact moved with the trim. §77 carries
the catalogue and twelve default checks.

**§78 — offline numbers are a proxy; the real-world interaction is the object.** When offline
numbers are comparable, **do not decide on decimal places** — decide on smoothness,
predictability, competence awareness and failure behaviour. A real-world advantage that no metric
captures is still an advantage: **both of the KMP's were found only because they were looked
for.** When positional tolerance and a live trial exist, **they outrank the offline tables**.

## 15. §69's headline is WITHDRAWN — it scored the ungated KMP (§75)

The deployment config includes the §57 closing-speed gate. With it, **creep 5.95 → 0.00 mm**
(beating the k-NN's 1.92) and **launch −67 → −33 ms** (tie). **Score the configuration you intend
to deploy** — the third time this shape of error has appeared in two days.

## 16. Profile shaping is reproduced by NOTHING, and that is largely fine (§74)

Speed-profile r ≈ 0 for every arm; a constant ramp has the best normalised RMSE. The
demonstration's terminal decel ratio is **0.724** — it arrives at ~72 % of peak speed, because
**a fist bump needs velocity into contact; the impact is the point.** Not a capture defect.
**Onset timing is reproduced; within-approach shaping is not.** The acceleration-matching claim
is withdrawn by its author.

## 17. Value ordering set 2026-08-14 (§76) — and it is inverted vs the KMP-specific evidence

**1. Onset timing → 2. Spatial adaptation to an intermediate point → 3. Smoothness + covariance.**
Ranks 1 and 2 are properties of the **approach** and are reproduced by a simpler estimator; rank
3 is where the **KMP itself** earns its place. Coherent, but it means the argument is
*framing first, estimator second*.

**Smoothness is now a functional requirement, not a nicety:** the human is closing the gap, so
the motion must be predictable enough for them to close it — the track-A acceptance bar. A
14.7× rougher k-NN command is not cosmetic under that bar.

## 13. HARDWARE CHECK REQUIRED BEFORE A PARTICIPANT IS IN THE ROOM — RAISED 2026-08-14

**The KMP's commanded correction is ×4.3 the demonstration's RMS jerk** (§71). Far better than
any k-NN (×7.1–27.5) but **not obviously executable**. Three unknowns, none answerable offline:

1. does command interpolation to the control rate absorb it,
2. does the compliant arm's own low-pass make it moot,
3. does the §57 input gate already reduce it — it was scored on **creep**, never on jerk.

**Check in the first hour on hardware.** This is the only remaining item that could invalidate a
live session, and it is cheap.

## 14. The covariance has a usable operating point — USE IT (§71)

79.7 % detection at a 10 % false-alarm threshold (×26 median separation, lift ×8), off-support
defined geometrically rather than by outcome. **If the covariance is what justifies the KMP, the
live trial must surface it** as a slow-down/abstain signal and report how often it fires. An
unused covariance is not a contribution.

## 10. §55 needed a correction and a re-ordering — **DONE 2026-08-14; §55 IS SUPERSEDED BY §72**

Two things, both from §62, and both now carried in a supersession banner on §55 itself:

1. **The "70.4 % → 25.9 %, 44.5-point" closing-speed gap is the W5 WITHIN-SUBJECT fit on
   D2_03**, quoted in a §55 table headed "unseen person". The LOSO gap is **13.7 points**.
2. **The seam's case should lead with placement, not timing.** The timing result is ~3×
   smaller across bodies than quoted and is **gone at a simulated deployment rate**.
   Placement holds across corpora and across rates.

**Quote §72, as amended by §74–§79.** Two later amendments changed the ordering again and must
travel with it: §75 withdrew §69's "the machinery does not earn its place" (it scored the
**ungated** KMP), and §79 demoted `pos@contact` as conflated. **The case leads with the FRAMING
plus smoothness and calibrated uncertainty** — not with placement, because §69 showed a k-NN
matches the KMP there.

## 20. A few segments carry post-peak EE motion — ## CLOSED 2026-08-19 (§92.5). Trigger satisfied; nothing re-scored.

> **The 26 takes DO behave anomalously in a per-take statistic — §92's terminal closing velocity.**
> Recomputing this item's statistic from the prediction cache reproduces **26 / 290 = 9.0 %**
> exactly. **100 % of them are "stalled" in §92** (demonstration `v*` ≤ 0.01 m/s) and 92.3 % back
> off > 2 mm, against 4.9 % / 3.4 % for every other take — so they are **two thirds of the
> demonstration's whole stalled population**.
>
> **Consequence: the demonstration baseline is CLEANER than §92 reported.** Excluding them the
> demonstration stalls on **4.9 %** of takes (not 13.4 %) while the gated KMP moves only 50.3 →
> 46.2 %. **The contrast widens; §92's conclusion is strengthened, not qualified.**
>
> **Parking reasons 1–3 hold unchanged. Nothing is re-scored, no take is excluded from any frozen
> number, and the "clean" column is a diagnostic on the DEMONSTRATION only** — §86's rule binds
> (*filtering the test set is not a result*), and the models' stalls are not caused by the cut.

**Original record, retained.**


**Observed while building the playback layer** (`notes/VISUALIZATION_PLAN.md` Stage 4),
which is exactly the class of thing a figure is for: the gap curve on
`D2_04 seg23` **reopens** after its crossing, and panel D shows the demonstrated EE
peaking and then retreating ~60 mm inside the training segment.

**Measured across the corpus** (time from the demonstration's displacement peak to
the segment's last sample):

| statistic | value |
|---|---|
| median | **0.000 s** |
| p90 | 0.111 s |
| takes with > 0.15 s of post-peak segment | **26 / 290 (9.0 %)** |
| median drop from peak on those 26 | 22.9 mm |
| worst | **D2_03 seg00 — 19.65 s** (peak 137 mm → 108 mm at the end) |

**Why it may matter.** D2-9 #11 is *never train on post-contact* — it is
operator-driven backdrive and DMP-owned at deployment. If the inherited contact cut
fires late on these takes, that window is inside the fitted segment. D2_03 seg00 is
the unambiguous case: a **21.96 s** segment against a corpus median of 1.8 s, and it
is `realized_order_idx 0` — the session's first take.

**Why it is parked rather than acted on.**

1. **A displacement peak is not contact.** The EE can legitimately peak and settle
   slightly before the two parties meet, and a p90 of 0.111 s is well inside normal
   settling. The headline number here (91 % of takes ending at or within 0.11 s of
   the peak) says the cut is **clean on the overwhelming majority**.
2. **The contact cut is inherited, not re-derived here** (D2-9 #3). Changing it is a
   capture-side decision; re-deriving it in this workspace is a validation check only,
   and re-deriving it *because a figure looked wrong* is how a cleaning step becomes an
   undeclared modelling choice.
3. **Nothing is re-scored on this.** Every frozen number in `kmp_development.md` was
   computed on the segments as exported; this observation does not retro-actively move
   any of them, and it must not be used to.

**Trigger to revisit.** If the per-take manifest's `contact.method` differs on those 26,
or if D2_03 seg00 behaves anomalously in any per-take statistic. The cheap check is
whether the 26 concentrate in a subject, a cell or a session position. **Do not exclude
them silently** — an exclusion is a declared modelling choice, and the §51 rule that
`never_arrives` is a paired metric means dropping takes changes the test set.

---

## 11. Hold/go needs a robot-state-cued hesitation — RAISED 2026-08-14

Under CA-led capture with a distance-keyed launch, a hesitation before the robot launches is
absorbed by the hold it is already performing. Cue the hesitation on the **robot's** state,
not at a fixed point in the human's approach, or the H cell keeps yielding ~1/3 usable takes.

---

# NEXT SESSION QUEUE (written 2026-08-13) — **CLOSED 2026-08-14**

> ## THE QUEUE IS CLOSED. Items 1–4 RAN; item 5 is BLOCKED AT THE EXPORT.
>
> **Nothing in the table below is outstanding analysis.** It is retained for the specification
> each item was built against and for the hazards named in the entry-point column, several of
> which fired exactly as written. Outcomes are in each row; full record `kmp_development.md`
> §61–§73, with §74–§79 the follow-ups the queue generated.
>
> **Four follow-ups then closed the estimator question** (§68–§72, §74–§75, §79) and **the
> corpus-fatigue budget on D2 is now genuinely spent.** Anything further is pre-registered with
> thresholds frozen into the output JSON, or it does not get quoted.

Full statement with rationale: `kmp_development.md` **§60**. Summarized here because this is
the file a new session opens first.

**Items 1 and 2 were gaps in W1–W7, not new work** — both were pre-registered in `CLAUDE.md`
and simply not executed, so neither needed a fresh threshold freeze. **Items 3–5 are beyond the
seven declared work orders**, so the corpus-fatigue rule bound them: thresholds were frozen into
the output JSON before running.

| # | Item | Est. | Entry point |
|---|---|---|---|
| **1** | ~~Orientation half of the output is unscored.~~ **DONE 2026-08-13 — NEGATIVE RESULT** (`kmp_development.md` §61). Demonstrated correction is only **2.7–4.2° at contact**; KMP leaves **2.20°** against `dist` 2.38°, `const` 3.00°, `hold` 3.45°. A leakage-flagged **no-input** profile lands within **0.15°** of the learned map, so the channel is **dominated by a stereotyped profile** and the map adds ~0.3° (~8 %). Frozen bar met pooled (0.669 ≤ 0.7) but **2 of 5 folds fail** — recorded as *bar met, substantively marginal*. **Nothing in §55 changes**; the seam's case was always position + timing. Parked: within-subject R² on assigned `[δ,d]` reaches **0.72** on one axis (rotation about the approach direction), i.e. task content the frozen input spec does not extract — heterogeneous (0.15–0.72), δ/bearing confounded, and ~half the correction is a per-subject constant. | done | `experiments/d2_orientation.py` → `notes/d2/orientation.json` |
| **2** | ~~Input ablation never scored on the H cell.~~ **DONE 2026-08-14 — FAILS the frozen ≤0.5 bar** (§63). Demo ratio **0.592** against a **calibrated null of 1.060**: real differentiation, better than D1's ~1.0, short of the bar. The *genuine* sustained hesitations (≥250 ms) show **none at all**. The metric is also **degenerate as a model comparator** — `dist` "passes" at 0.033 by construction, so model rows must be read through `diff_err_vs_demo`, never the raw ratio. Only **11 of 30** takes carry an instrument: under CA-led capture a pause before launch is absorbed by the hold already in progress. | done | `experiments/d2_hesitation.py` → `notes/d2/hesitation.json` |
| **3** | ~~D1 ↔ D2 delta — never computed on the model side.~~ **DONE 2026-08-14** (§64). Assembled from **frozen artifacts; neither corpus re-fitted.** The within-corpus margin over `dist` is **preserved and slightly larger** on D2 (frac_err +0.111 → +0.166). **Nothing is identified** — every confound moves together. The label-dialect hazard was real and is carried. | done | `experiments/d1_d2_delta.py` → `notes/d2/d1_d2_delta.json`. Excludes `never_arrives` (paired metric, different test sets); normalises pos@contact by each corpus's **own** `hold_approach_mm` — a mixed-construction normalizer made D2 look 0.13 worse for purely definitional reasons. |
| **4** | ~~26 Hz / 50 ms rate ablation.~~ **DONE 2026-08-14 — the closing-speed arrival advantage COLLAPSES**: +13.7 → **−0.9** points (§62). Placement untouched. Reproduces D1's inversion across five bodies. **Scoped by the §67 decision to deploy live on Vicon**, so it is a documented bound on future tracker work, not a live constraint. | done | `experiments/d2_rate_ablation.py` → `notes/d2/rate_ablation.json`. **The frozen bar as first written cited the WITHIN-SUBJECT 44.5-point figure from §55** — corrected transparently in the JSON via `freeze_correction`, and it is what exposed the §55 defect. |
| **5** | ~~Calibration-export reader.~~ **BLOCKED AT THE EXPORT 2026-08-14 — not built, deliberately** (§65). The six-step structure is absent: **1 writer gap per bag, not 5**, and still-episode counts range 5–11, so no fallback segmentation has ground truth. Building one would **manufacture `functional_reach_mean`** for W7's regression. **Fix is capture-side.** | blocked | Re-export preserving writer segments, or ship `calibration_manifest.json`. **Head height must NOT be substituted** — reach shape is orthogonal to stature (§22), so the proxy would manufacture a null. |

**All five are closed.** Item 1's negative result raised item 2's value — with the orientation
channel measured as a stereotyped profile, the H-cell test was the last pre-registered probe of
reactive content beyond position and timing — and item 2 then **failed its bar**, which is why
the KMP's case now rests on smoothness and calibrated uncertainty rather than on any additional
reactive channel.

**Capture tasks, not analysis tasks — do not queue them here:** positional task tolerance (top
blocker, protocol written); facing/yaw cancellation (**no instrument exists in D2**); subjects
6–10; α's re-freeze (capture-side decision about functional form, which this workspace reports
and does not patch).

---

## Added 2026-08-17 — the admission gate (§86)

**Item 6 — DECISION PENDING, not analysis.** D2 has been fitted and scored on **all 290
segments** with no take-level admission criterion; the gate now exists
(`experiments/d2_take_qc.py`, `notes/d2/take_qc.json`) and rejects **33/290 (11.4 %)** on three
physically-anchored bars: `demo_on_face`, `no_lunge`, `not_too_late`. The contact and
coordination families are **largely disjoint** (contact-only 12, coordination-only 9), so both
earn their place — a contact check alone passes nine takes where the arm lunged at a stationary
human.

**The analysis is done; what is open is whether to refilter the corpus.** The 2×2
(`experiments/d2_qc_effect.py`) separates the two effects:

* **Training hygiene** — defensible without qualification. KMP **+1.1**, k-NN **0.0**;
  demonstration **0.0**, which is the leakage check passing. Recommend adopting:
  **quote `train_admitted / score_all`.**
* **Bar movement** — the filtered *scoring* column is a **different, easier question**. The
  demonstration moves **+6.6** (to 100.0 by construction) while models move +0.9/+0.5 and
  `dist`/`hold` get *worse*. **Do not quote it as a headline**; if reported at all it travels
  with the demonstration's row attached.

**Blocking nothing.** §72/§80 numbers stand as shipped. The open part is a judgement call for
Eric: post-hoc selection on a corpus whose multiple-comparisons budget was declared spent is
defensible here *because every threshold is physical and was frozen before the first score* —
but it is a decision, not an analysis step, and this workspace should not apply it silently.

**Design cost if adopted, per fold:** D2_02 loses H 6→3, X 18→14, Z 6→4; D2_05 loses X 20→15,
P 6→4. **Any per-cell statistic on the filtered corpus is unbalanced on those folds and must say
so** (D2-7 level-completeness).

---

## Added 2026-08-17 — item 7, PLANNED NOT BUILT

**Item 7 — ✅ DONE 2026-08-17 (§87).** ~~Decompose `pos@contact` into placement vs lag.~~ Built and run; M1 `place_mm` promoted as the reference-free spatial metric, M2 `along_ms` reported as an **upper bound** because the frozen gate came back **VOID** (its reference was frame quantisation) and the post-hoc path-match test says the deficit is **not a pure delay** (KMP 0.77; `hold` 0.00 validates the test).
`notes/d2/ENDPOINT_DECOMP_PLAN.md` — definitions, thresholds, the validation gate and the
preserved probe are all in that one file; it is self-contained for a cold pickup.

Two new EE-vs-EE metrics resolved in the demonstrated prop frame: **M1 `place_mm`** (in-plane,
signed vert/lat pair because the face tolerance is asymmetric) and **M2 `along_mm`/`along_ms`**
(closing axis, split into recoverable `lag` vs irrecoverable `short`).

**Why it is worth the 60–90 min:** the probe shows **62–69 % of `pos@contact` sits on the
closing axis, not on placement**, and **the KMP's entire deficit against the k-NN is there**
(16.5 vs 12.9 mm) while placement is a **tie** (16.6 vs 16.3). The conflated metric cannot say
that.

**Freeze that must be honoured on resume:** the temporal reading of the normal axis is *not*
assumed — it is gated on Spearman ρ(`along_ms`, arrival `Δt`) ≥ 0.5 per arm, run **first**. If
it fails, M2 ships as a signed displacement with no time reading.

**Not a replacement.** `on-face %` stays the primary contact headline; `pos@contact` stays in
the tables with its DEMOTED status for §55/§72 and D1 comparability.


---

## Added 2026-08-18 — cross-user (§89) closes three questions and opens one recruitment rule

**CLOSED.** `experiments/d2_ntrain_curve.py` (145 fits) and `experiments/d2_body_covariates.py`,
both gated against the shipped tables. Full record `kmp_development.md` §89; figure
`notes/d2/D2_cross_user.png`.

| question | answer |
|---|---|
| what does an unseen body cost? | **+0.52 mm mean** identity cost vs a volume-matched control; two of five folds beat it. **No identity cliff** at take level (residual span 7.97 mm < within-subject scatter 10.18 mm) |
| does performance asymptote in subjects? | **Yes, at TWO bodies** for accuracy. The only channel still moving at k = 4 is the covariance, and the volume-matched arm shows that residual is **volume, not bodies**. **k ≤ 4 by construction — silent past four** |
| do body factors matter under a commit-relative frame? | For the **model**, no — within subject nothing body-related predicts anything, and the between-subject residual is fully accounted for by distance-to-support. For **recruitment**, yes, but **unidentified at n = 5** |

### ⚑ NEW RECRUITMENT RULE — recruit to BREAK the collinearity, not to span stature

Recruiting subjects 6–10 on stature alone **reproduces the same confound at n = 10**, because on
this corpus stature, own α, preferred bump height and commit-height residual are one ordering
(max |ρ| = 0.90). The identifying subject is one who **separates** them — e.g. **a tall subject
with a low preferred bump height**, or a short subject with a high one. This is cheap to screen
for: calibration **step 2** measures preferred bump height in 2 seconds and is already in the
protocol.

### ⚑ AND A FALSIFIABLE PREDICTION TO TEST ON THE FIRST NEW BODY

§89.2 predicts that subjects 6–10 will move **coverage and covariance** and will **not** move
accuracy — because the residual error is not coverage-limited (support distance falls 2.6× across
the curve while approach RMSE falls 10 %). **If accuracy does move, the curve was wrong and the
plateau was a five-body artifact.** Either outcome is worth having; run the curve again at n = 6.

### Still open, and sharpened rather than closed

* **D2_05 is the one failing fold** (67.2 % on-face vs its own demonstration's 87.9 %) and is
  **confounded between stature and its different commit rule** — this corpus cannot separate them.
  All 19 of its misses are **+29.0 mm high** on a ±25 mm face, and the demonstration's own misses
  are **+26.7 mm high**, so the loss points at **α's functional form** (D2-6) and is capture-side.
* **Item 7 (calibration re-export) is upgraded** — see above.

### ⚑ AND A FRAMING WARNING FOR THE WRITE-UP (§89.5)

**The accuracy half of §89 is not a KMP result** — a k-NN at k = 100 tracks it at every point on
the person curve. It is a result about the **commit-relative framing plus the derived commit**,
which is the project's actual bet and a defensible contribution, but a **different claim**. The
KMP-specific cross-user finding is the **covariance**. And **"saturates at two bodies" must never
travel without D2_05 attached**, or it reads as "recruitment is done" when the data says the one
body that mattered was not fixed by more bodies.

**Cite from `notes/d2/D2_cross_user_tables.png` / `.pdf`** — the k-NN column is carried in T2 on
purpose.


### ⚑ THE n = 6 TEST IS BLOCKED ON A SUBJECT, NOT ON COMPUTE (raised 2026-08-18, §89.6)

§89.5 proposed re-running the curve at n = 6 and described it as cheap. **The compute is cheap
(7 min, parallel); the sixth body is a recording session.** The corpus on disk is five and this
workspace is offline by design, so **the prediction — coverage and covariance move, accuracy does
not — remains untested and cannot be tested here.** It is the cheapest available check on §89 and
it should be run on the *first* new subject, before subjects 7–10 are booked.

**What was run instead (§89.6):** a corpus jackknife, 140 fits. The plateau's **shape** is robust
(4 of 5 four-body sub-corpora flatten by k = 2; the exception steps *downward*, so it is not a
still-rising curve). Its **level** is not — 7.76 points of span, with **dropping D2_05 putting the
curve at 97.0 %** and rising only +1.4 pts from one body to three. **The pooled 91.7 % is four easy
bodies near 97 % plus one at 67 %.**

⚠ **This bounds composition-dependence downward only** — every sub-corpus is smaller than the real
one, so it is *not* evidence the curve stays flat at 5, 6 or 10 bodies.

**Recruitment consequence, sharper than §89's:** subjects 6–10 are worth recruiting for bodies
**unlike the corpus**, not for more of the ones already at 97 %. Combined with the §89.3
collinearity finding, the target profile is a body that is **both** far from the corpus centre
**and** breaks the stature/preferred-height ordering — e.g. a tall subject with a low preferred
bump height. Calibration step 2 screens for this in 2 seconds.


### ⚑ PARKED FOR THE NEXT CORPUS — the terminal-velocity trade's three recovery routes (2026-08-20, §98)

**Not open work; a deliberate park.** §92–§97 measured the terminal-velocity/placement trade in
full: the arm arrives stopped (`v*` +0.009 vs the demonstration's +0.160), no intervention across
two families and four arms fixes it without cost, and arrival jitter is a confirmed mechanism
explaining ≤ 54 %.

⚑ **The cost is 18.3 points of `on-face %` — 53 discrete misses out of 290 — and NOT
millimetres.** The rate arm is *better* on approach RMSE (20.61 vs 20.97 mm) and 4× smoother.
Anyone re-reading these tables through `pos@contact` alone will reach the opposite conclusion.

**That cost is measured with a frozen partner trajectory and a fixed 50 × 86 mm face. Live,
neither holds.** Three routes could recover it; the corpus can settle **none**:

| # | route | evidence needed | cost |
|---|---|---|---|
| 1 | the human's own loop closes it (they do ~71 %, §72) — ⚠ but `on-face %` is **in-plane** (§87), so this is *placement*, **not** §79's recoverable "aligned but short" 49 % | live trial; the terminal-velocity fork in `LIVE_TRIAL_PROTOCOL.md` already specifies it | live |
| 2 | positional tolerance is wider than the face | `POSITIONAL_TOLERANCE_PROTOCOL.md` | ~1 day, no robot |
| 3 | ⚑ **a taller contact face** — §81 measured that *every* miss is vertical (±43 mm lateral vs **±25 mm vertical**); if the α arms' *extra* misses are vertical too, much of the cost is a **fixture** property | miss-direction decomposition of the α arms from the cached `output_param.json` per-take margins | **cheap, offline — the only one answerable here** |

**Why route 3 was not run anyway:** it is a fifth exploratory pass on the same 290 takes, past a
budget already declared spent twice over, to sharpen a claim the paper is not making. **Run it
against the new corpus, pre-registered.**

⛔ **And do not write that a faster meet reads better.** Nobody has measured it — which is exactly
why §92 is a *disclosure* and not a defect. If a live trial finds participants do not notice an
arm arriving stopped, the whole trade is moot and the shipped configuration is simply correct.
