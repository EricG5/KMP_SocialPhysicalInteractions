# Forward plan — after Phase 14 (2026-08-14)

Written at the point where **every question answerable on the data in hand has been
answered.** W1–W7, the three §55 agenda items, and all five queue items are closed or
diagnosed. What remains needs either new capture, a capture-side fix, or a live trial.

Companion record: `kmp_development.md` §62–§79. Workspace-local status:
`notes/d2/OPEN_ITEMS.md`.

> **Two standing rules now govern how this plan is read** (`kmp_development.md` §77–§78):
>
> * **§78 — offline numbers are a proxy; the real-world interaction is the object.** When
>   offline numbers are comparable, decide on **smoothness, predictability, competence
>   awareness and failure behaviour**, not decimal places. When positional tolerance and a
>   live trial exist, **they outrank every offline table below.**
> * **§77 — 13 recurrent failure modes**, never once a wrong formula. Read before designing
>   any comparison in this plan.
>
> **Also amended since writing:** §75 withdrew §69's headline (it scored the **ungated** KMP;
> the deployment gate takes creep to **0.00 mm** and ties launch timing), and §74 found
> **profile shaping reproduced by nothing** — which for a fist bump is largely correct, since
> **velocity into contact is the point**. §76 records the value ordering: **onset timing →
> spatial adaptation → smoothness + covariance.**

> ## ⚑ SUPERSEDED IN PART — 2026-08-17 (`kmp_development.md` §80–§85)
>
> Written when *"every question answerable on the data in hand has been answered."* That was
> true of the data **then in hand**. Two inputs arrived since and reopened real work:
>
> 1. **The prop's face geometry and the marker-offset rationale** (Eric) → contact became a
>    **physical hit/miss** against a 50 × 86 mm rectangle instead of a statistical bar.
>    **KMP lands on the face 92.8 %** of takes against the **demonstration's own 93.4 %** and
>    **`dist`'s 66.2 %**. ⚑ **Every miss is vertical** — the face is ±43 mm laterally but only
>    ±25 mm vertically, so **vertical commit placement is worth more than any further lateral
>    accuracy** (§80).
> 2. **The `k`-press contact-latch export** (`data/D2_contact_alignment_20260817/`) → the
>    reference offset is now an **independent per-subject measurement**, and the result **holds
>    under it** (demonstration 93.4 % either way). It also delivered **fixture reproducibility
>    over 8 donnings** — the re-don repeat open since D1 (§81).
>
> **Three things this plan should now carry:**
>
> * **`pos@contact` is demoted and needs NO offset correction** — it is EE-vs-EE, so the fixture
>   cancels exactly. Only fist↔EE quantities (`never_arrives`, `min_gap`, `Δt`) depend on the
>   offset, and they are **fold-fragile**: swapping the reference moves `dist`'s never-arrives
>   from 50.9 → 100.0 % on one fold while the pooled figure moves 1.1 points (§82).
> * **D2_02 is understood** — a forearm-cluster move (irrelevant) plus a **behavioural** change in
>   where on the fist the prop lands. Registration, hand fixture and the contact detector are all
>   exonerated (§84). **`notes/d2/OPEN_ITEMS.md` #1 closes**: `reg_dev_mm` overstates the
>   geometric effect **2.1–2.7×**; the real worst-case is **8 mm**, typical ~1 mm (§85).
> * **The positional-tolerance protocol has been re-sized** against the prop geometry rather than
>   the demoted `pos@contact` pair — denser inside the face, one point past it per axis, and
>   **power the vertical axis** (`notes/POSITIONAL_TOLERANCE_PROTOCOL.md`).
>
> **What has not changed:** the §72 characterisation, the §76 value ordering, the §67 Vicon
> decision, and the hardware jerk check before any participant. Positional tolerance remains the
> top blocker.

---

## 1. What today changed about the claim

> **AMENDED later the same day (§68–§72).** This section originally read *"the seam's case must
> lead with placement, not timing."* That is **half right**. Placement survives degradation and
> cross-corpus transfer — but §69 then showed a **k-NN regressor matches or beats the KMP on
> placement, arrival, creep and launch timing**, so placement is not evidence for *this*
> estimator. **The case leads with the FRAMING** (commit-relative seam, derived commit, zero
> enrollment, no identity cliff) **plus the two estimator-level properties no accuracy metric
> sees: command smoothness (3–6× better than k-NN) and calibrated uncertainty (the only arm whose
> amplification never drops below 1, usable at 79.7 % detection / 10 % false alarms).**
> `kmp_development.md` §72 is the consolidated statement.

**Placement vs timing, as originally written:**

| claim | status after Phase 14 |
|---|---|
| **Placement** — 20.6 mm approach; **pos@contact 25.6 mm is CONFLATED (§79)** and demoted. Decomposed: **perpendicular alignment 15.5 mm** (demonstration 14.9) + **along-axis shortfall 4.1 mm** | **Durable, and stronger than it looked.** Stable across corpora (§64) and sensing rates (§62). Alignment matches the demonstration's own; `dist` is **misaligned on 52.4 % of takes vs the KMP's 10.7 %** — a capability gap, not a margin. |
| **No identity cliff** — unseen body costs ~2 mm | **Unchanged** (§51). |
| **Standoff cancels under a derived commit** — 3.8× reduction, lateral essentially perfect | **Unchanged** (§46). |
| **Covariance honesty** — degrades smoothly and says so | **Unchanged** (§51). |
| **Timing / arrival** — closing speed takes never-arrives 70 % → 26 % | **Substantially weakened.** That figure is **within-subject**; across bodies the gap is 13.7 points, and at a simulated 26 Hz it is **−0.9 points** (§62). |
| **Hold/go** | **Not demonstrated well enough to test.** Demo ratio 0.592 against a ≤0.5 bar, and the genuine sustained hesitations show none (§63). |

The honest one-line summary: **a learned reactive map places the robot's fist markedly
better than any non-learned alternative, transfers across bodies essentially for free, and
degrades legibly — but its timing advantage is a Vicon-rate artifact and its hold/go
behaviour has never been demonstrated well enough to learn.**

---

## 2. Data collection, in priority order

### P0 — Positional task tolerance. *Unchanged as the top blocker.*

**No robot, no KMP, ~1 day, ≥8 participants.** Protocol written:
`notes/POSITIONAL_TOLERANCE_PROTOCOL.md`, including the **30 mm level added to both axes**
because the decision that now matters is between 26 mm (KMP) and 34 mm (`dist`), which a
20 mm grid cannot resolve.

**Why it is still first.** Every number the project has is a *margin over a baseline*. This
is the only thing that converts them into "good enough" or "not yet". It also names its own
uncomfortable outcome: **if `dist`'s 34 mm is inside tolerance too, the spatial margin buys
nothing perceptible** — and after §62, timing can no longer be the fallback argument. That
makes this study more decision-critical than it was yesterday, not less.

### P1 — Calibration re-export. *Zero new capture.*

The six-step structure is absent from the exported calibration bags (§65). Either re-export
preserving the writer segments, or ship `calibration_manifest.json` with step names, order
and boundaries. **Unblocks W7's reach regression and the independent α evidence.** This is
track-D open item 2, open since 2026-07-29, and it is now blocking a result rather than a
convenience.

### P2 — The sensing fork. *A decision, not a capture, and it gates what can be claimed.*

§62 makes this unavoidable: **at 26 Hz the closing-speed channel contributes nothing to
arrival.** Three options, and the project should pick one deliberately:

1. **Deploy on Vicon.** The timing claim transfers as measured. Limits the deployment story
   to instrumented spaces.
2. **Deploy markerless and drop the timing claim.** Argue the contribution on placement,
   cross-body transfer and covariance honesty — all of which survive degradation. **This is
   currently the best-supported position.**
3. **Record a corpus on the deployment sensor** and find out. Largest cost; only route that
   turns the simulated bound into a measurement.

**RESOLVED 2026-08-14 (§67): option 1 — deploy live on Vicon.** Camera/markerless transfer is
future work. §62's rate collapse therefore becomes a **documented bound on future tracker
work** rather than a live constraint. The cross-*body* shrinkage (44.5 → 13.7 points) is
unaffected by this decision and still needs stating. Note the rate ablation is a *simulated* bound — a real tracker differs in
dropout and noise structure, not just rate, and §40's D1 result plus §62's D2 result agree
only on direction.

### P3 — Subjects 6–10, with four protocol changes

Five is where LOSO becomes possible; eight to ten is where it becomes a claim. **But do not
re-run the same protocol** — four changes are earned, and three of them cost nothing:

1. **Cue hesitations on the ROBOT's state, not the human's approach.** Under CA-led capture
   with a distance-keyed launch, a pause before the robot launches is absorbed by the hold it
   is already performing. That is why only **11 of 30** H takes carry any instrument (§63).
   Trigger the cue when the EE has left commit.
2. **Add a facing / yaw-variation cell.** Untested on **two** corpora now; no instrument
   exists in D2 at all. Either add it or state it as a permanent scope limitation.
3. **Add the re-don repeat.** Five sessions overdue. `functional_reach_mean` is the
   recruitment axis and still has no error bar from a re-donning.
4. **Longer, more deliberate hesitations.** The pauses that actually occurred were mostly
   < 250 ms, which is inside the operator's own reaction floor and reads as coupled
   deceleration rather than hold/go.

### P4 — α's re-freeze. *Capture-side, and this workspace must not pre-empt it.*

Preferred bump height is uncorrelated with stature (r = −0.081 over 256 mm) and a constant
height fits 2.4× better. The fix is a decision about **functional form**, made once,
externally. This workspace reports it and conditions on `commit_height_residual`; it does
not rescale data.

---

## 3. Evaluation plan

**Offline is done.** No further offline analysis is queued, and the corpus-fatigue budget is
spent — W1–W7, five queue items, and the §68–§79 estimator/metric follow-ups on one 290-segment
corpus. Anything further must be
pre-registered with thresholds frozen, or it does not get quoted.

**The deployment configuration is settled** (§57–§59) and should be carried into any trial
unchanged: **`[sep, closing speed]` input, an input-closing-speed gate at 0.05–0.10 m/s,
hold subsampled at fit time, `n_ref` = 120.** The gate reads only causal input, so it is a
deployment state machine rather than an output filter; it takes hold-phase creep to zero and
*improves* launch timing.

---

## 4. Live human–robot evaluation — opening the discussion

*Flagged by Eric as a later conversation. Sketched here because two of today's results bear
directly on how it should be designed, and one of them constrains it hard.*

### What only a live trial can answer

**The offline arrival metric is an upper bound under a frozen partner.** The recorded fist
trajectory is partly a *response* to the demonstrated EE — the human does ~71 % of the
accommodating at r ≈ 0.9 — so replaying it against a *predicted* EE assumes the human would
not have re-adapted, which they would have. Four things follow that no amount of offline work
resolves:

1. **Does the accommodation split hold when the robot's motion is actually different?**
   Offline it is 71/29. Live, the human is responding to the model, not to the operator.
2. **Is the residual good enough?** Quote the **decomposed** pair, not 25.6 mm: perpendicular
   alignment **15.5 mm** and along-axis shortfall **4.1 mm** (§79). The tolerance study answers
   the alignment half for a *static* offset; live it is entangled with timing and smoothness.
3. **Does the residual close?** The acceptance bar since track A has been "good enough that
   the human's own loop closes it". That has never been observed.
4. **Does it feel right?** Legibility, twitchiness, and whether the launch reads as
   anticipatory or reactive.

### The constraint §62 places on the design

**Run the live trial on Vicon first.** The model was trained on 240 Hz derivatives, and §62
shows the velocity channel is what degrades. A markerless first trial would confound *sensing
degradation* with *everything else about going live* — and when it underperformed, nothing
would be attributable. Vicon first isolates the model; a markerless arm afterwards prices the
sensor, and §62 already predicts what it will cost.

### Design sketch

* **Within-subject, counterbalanced, participant blind to condition.** Arms: **KMP**,
  **`dist`** (the real competitor — 1-D lookup, no learning), and **`hold`** (offer and wait).
  Three arms, not two: `dist` is what decides whether learning earns its place, and `hold` is
  what decides whether *any* reactive motion does.
* **Primary measures:** the accommodation split under live coupling; contact-surface residual;
  launch timing relative to the human's approach; and participant-reported success /
  awkwardness per bump, on the same instrument as the tolerance study so the two are
  commensurable.
* **Pre-register that the live numbers will be worse than offline**, and freeze that
  expectation before running — the same discipline that was applied to the arrival metric and
  that Tier 0 had to retrofit when it was not.
* **Report the seam count.** Two discrete seams now exist (commit trigger + contact
  detection). Trigger misfire rate is measured and reported, never tuned away.
* **Safety, compliance tuning, F/T contact detection and the DMP retreat are ROS2-workspace
  work** and out of scope here. This workspace stays offline and consumes the resulting bags.

### Sequencing

**Positional tolerance (P0) should precede the live trial**, not run in parallel. Without it
the live trial produces another set of margins with no absolute reading, and its subjective
measures have nothing to calibrate against. Tolerance first, live trial second, markerless
arm third if the timing claim needs defending.

---

## 4b. Added by §68–§71 — what the estimator audit changed

* **Do not re-frame the paper around the estimator.** Re-frame around the seam, the derived
  commit and the evaluation method. All are stronger than the estimator result and none is
  touched by it.
* **A hardware jerk check is now the first thing to do on the arm** (OPEN_ITEMS #13). The KMP is
  ×4.3 the demonstration's RMS jerk — best of the arms tested, still unproven as executable.
* **The live trial must surface the covariance** as a slow-down/abstain signal and report its
  firing rate (OPEN_ITEMS #14). It is the one KMP-specific property this corpus supports, and a
  trial that ignores it forfeits the argument.
* **Optional, cheap, and it would close the estimator question entirely:** re-check the
  no-identity-cliff result (§51) on the k-NN arm. It is currently claimed as a property of the
  approach; if k-NN reproduces it, that confirms it belongs to the **framing** rather than the
  estimator — which is the paper's argument anyway.

## 5. Recommended next sitting

> **Items 3 and 4 as first written are DONE** (later the same day) and are struck through below
> rather than deleted, so the list reads as a record rather than a to-do that was never worked.

1. **Schedule the positional tolerance study.** It is ~1 day, needs no robot, and it is the
   only thing that converts the whole D2 result set into a verdict. **Still P0.**
2. **Request the calibration re-export** — one message to the capture side, unblocks W7.
   **Still outstanding**; it is track-D open item 2, open since 2026-07-29.
3. ~~Correct §55 per §62.~~ **DONE** — §55 carries a supersession banner and **§72 is the table
   to quote**, as amended by §74–§79. Note the "lead with placement" half of this item was
   itself superseded within hours: §69 showed a k-NN matches the KMP on placement, so the case
   leads with the **framing** plus **smoothness and calibrated uncertainty**.
4. ~~Decide the sensing fork (P2).~~ **DONE — §67, option 1: deploy live on Vicon.** Camera /
   markerless transfer is future work.
5. **Before any participant is in the room: the hardware jerk check** (OPEN_ITEMS #13). The
   commanded correction is **×4.3 the demonstration's RMS jerk** — best of every arm tested,
   still unproven as executable. First hour on the arm, and it is the only remaining item that
   could invalidate a live session.
