# Live feasibility trial — protocol

**Status: SPEC, ready to schedule. Not run, and NOT runnable from this workspace.**
Written 2026-08-19 after W12. **Gated on ethics approval and on an independent safety envelope
— neither is this workspace's to grant**, and both are prerequisites, not paperwork.

⚑ **Scope it as a FEASIBILITY DEMONSTRATION, not a user study.** Underpowered subjective
measures on a handful of people are **worse than none**: they invite a claim the sample cannot
support and they spend the credibility the offline work has earned. The deliverable is *"the
system works with strangers, here is what happened, here is what broke"* — plus **two specific
questions that only a live run can answer** (§§4–5 below).

**Prerequisite:** `notes/HARDWARE_CHECKS_FIRST_HOUR.md`, **all three checks**, **no participant in
the room**. ✅ Check 0 (the streaming gate) **passed on the D3 artifact** 2026-08-26. If check 2
finds the commanded back-off executes, §5 changes from a preference question into a safety-adjacent
one; ⚑ **and if it finds the ABORT ADVANCE executes (§5b, new), recruitment does not start until
there is a mitigation.** Re-read this protocol after check 2 either way.

---

## 1. What is being demonstrated, stated narrowly

The deployed configuration is **`[sep, closing speed]` + the §57 closing-speed gate at
0.05–0.10 m/s**, hold subsampled at fit time, `n_ref` 120, **fitted leave-one-subject-out on the
five D2 bodies** — i.e. **every participant is an unseen body, with zero enrollment.** That is
the architecture's central claim and the trial is its existence proof.

**On Vicon**, per the §67 decision. Camera / markerless transfer is future work and §62's rate
collapse is a documented bound, **not a live constraint.**

---

## 2. Measures — objective, pre-registered, and all of them cheap

| measure | how | why it is here |
|---|---|---|
| **on-face rate** | prop-face hit/miss, same 50 × 86 mm geometry as §80 | the offline headline is 91.7 % against the demonstration's 93.4. **This is the number that transfers or does not** |
| **covariance firing rate** | fraction of takes where eq.26 exceeds the §71 operating point (79.7 % detection / 10 % FA) | ⚑ the KMP's **only** remaining unique claim (§91). If it fires on nobody, or on everybody, the operating point does not transfer |
| **F/T false-trigger rate during approach** | contact detector firing before contact | safety-adjacent and unmeasured live |
| **terminal closing velocity, EXECUTED** | §92's `v*`, from executed FK | §92 measured it **commanded**. This is the first executed number |
| **incident record** | free text, every event, no threshold | the only measure that catches what nobody predicted |
| **abort / refusal count** | per participant | — |

**Pre-register before the first participant:** on-face rate ≥ ~85 % is a pass at this n;
below ~70 % is a fail worth stopping for; **between is a result, not a failure.** Freeze that in
writing, because the temptation to re-read the bar after seeing five people is exactly what the
offline discipline has spent three months resisting.

⚑ **Do NOT collect Likert-scale naturalness / comfort ratings and report them.** At n ≈ 5–8 they
are noise wearing the costume of a user study. Structured free-text (§4) is both more honest and
more informative at this sample size.

---

## 3. Participants and structure

* **6–10 participants, none of them a D2 subject.** Every one is an unseen body by construction.
* **Recruit to BREAK the stature / preferred-bump-height collinearity** (§89.3) — ideally at
  least one **tall participant with a low preferred bump height**. At n = 5 those covariates are
  the same ordering (max |ρ| = 0.90) and nothing is identified; a trial that recruits on stature
  alone reproduces the confound at n = 10.
* **~10–15 bumps each**, interleaved, with the robot leading (CA-led) exactly as D2 was recorded.
* **Record everything** the D2 export records, so the session is analysable in this workspace
  afterwards by the same loader.

**Two configurations, if and only if check 1 warrants it.** The default is the shipped arm alone.
Do **not** A/B the §94 rate arm on participants: it **fails the covariance gate** (§95) and
running it on people would be presenting a configuration this workspace has already declined.

---

## 4. ⚑ THE TERMINAL-VELOCITY QUESTION — ask it explicitly, it will not be volunteered

**This is the single most important thing the trial adds and it is why §92 is not just a table.**

**The finding:** the commanded arm arrives at contact essentially stopped — `v*` **+0.009 m/s**
against the demonstration's **+0.160**, stalled on 50 % of takes and retreating on 42 %. The
robot supplies **44 %** of the demonstrated 0.368 m/s closing rate, and the model withdraws
essentially all of it (§92). **A fist bump's contact is the point.**

⚑ **AND THIS TRIAL IS ALSO ROUTE 1 OF §98, so record what it needs for that too.** §94–§96
priced the fix: buying terminal velocity costs **18.3 points of `on-face %` — 53 discrete misses
out of 290** (approach RMSE actually *improves*, so the cost is misses, not millimetres). That
cost is measured with a **frozen partner trajectory**; live, the human is still closing. **So add
one objective measure to §2: on takes where the robot's placement is off, does the participant
re-aim and still make contact, and in which direction?** ⚠ **`on-face %` is an in-plane test
(§87), so this is *placement*, not §79's recoverable "aligned but short" residue — do not assume
the 49 % transfers.** If humans absorb vertical misplacement freely, the α frontier reopens; if
they do not, the shipped configuration is confirmed and §98's route 1 closes.

**The fork this trial must resolve, and the offline tables cannot:**

* **(a)** the meet feels **inert** — the human does all the work and notices — in which case a
  **terminal-velocity term belongs in the deployment controller**, which is a DMP/KMP seam
  decision, and §94/§95 say the fix is not free: 18.2 points of on-face % and a **failed
  covariance gate** at α = 0.10; or
* **(b)** the human's own **0.208 m/s carries the bump** and nobody notices — which is a
  perfectly good outcome, and it **retires *"the robot meets you"* as a claim.** Both are
  publishable; only one is currently written.

**How to ask, in this order** — the ordering matters more than the wording, because a leading
question here manufactures the answer:

1. **Unprompted, after the first few bumps:** *"Describe what that felt like."* Record verbatim.
   **Do not mention movement, speed, or the robot's contribution.**
2. **Unprompted probe:** *"Was there anything you'd change about how it met you?"*
3. **Only then, directed:** *"Did the robot feel like it came to meet you, or like you went to
   it?"*
4. **Only if (3) elicits nothing:** describe the two and ask which is closer.

⚑ **Record at which of the four steps the participant raised it, and count that.** *A property
nobody mentions until step 4 is a different finding from one they raise at step 1*, and that
distinction is the actual result — it is the live analogue of §78's rule that a real-world
advantage no metric captures is still an advantage, applied in reverse to a real-world
*deficit*.

---

## 5. The second question — does the withdraw get noticed?

Conditional on hardware check 2. If the commanded back-off executes (ratio > ~0.7), ask
specifically whether the robot ever felt like it **pulled away** at the moment of contact, using
the same unprompted-first ordering. **If it does not execute, do not ask** — a question about a
behaviour the arm does not exhibit manufactures a false positive.

### ⚑ 5b. ADDED 2026-08-26 — the abort advance, and it is the safety-relevant half (§109, §115.3)

D3 added an abort cell. ⚑ **When the human turns away, the model keeps closing**, where the
demonstration never exceeds 3.5 mm. Measured on the **gated, causal, 240 Hz command** over all 32
aborts: **11.0 mm median, 45.8 mm worst** toward the withdrawing fist (**18.2 / 63.4 mm** on
§109's commit-frame +X axis; §109's *ungated, centred* 15.1 / 58 mm is a different quantity).

⛔ **This is COMMANDED.** Hardware check 2 now measures the executed advance as well as the
back-off, using `exports/kmp_runtime/preflight/check2_abort.npz`, and the fork is:

| check 2 finds | consequence for this protocol |
|---|---|
| compliance **absorbs** it | a **disclosure**. Record it in the limitations; do not raise it with participants |
| the arm **executes** it | a **defect**. ⛔ **Do not recruit** until a mitigation is in place — the human is moving away so the gap is opening, but the *direction* is wrong, and it is not something to discover with a person in front of the arm |

⚑ **Mitigating context, not an excuse:** the arm **returns toward commit on 82 % of aborts within
2 s**, which falls out of the commit-relative structure for free. That bounds how long the wrong
direction lasts; it does not make the first 45 mm acceptable by itself.

---

## 6. What this trial can and cannot establish

**Can:** that the system meets unseen strangers at all, with zero enrollment; whether the on-face
rate transfers off the D2 corpus; whether the covariance operating point fires usefully on new
bodies — ⚑ **but read §110 first: on D3 eq.26 is a faithful DISTANCE-TO-SUPPORT meter (ρ = +0.93)
and support no longer predicts error (ρ = +0.24), so it is ⛔ not an error predictor and ⛔ not an
abort detector**; the first **executed** terminal velocity; and an incident record. **It is the existence
proof the third contribution rests on** (§76, §78).

**Cannot — and must not be written as establishing:**

* **Tolerability in absolute terms.** `notes/POSITIONAL_TOLERANCE_PROTOCOL.md` is **still
  unrun** and is still the top blocker. Without it, *"25.6 mm is fine"* has no grounding, and
  every number stays a **margin over a baseline**.
* **Anything comparative.** No k-NN arm, no `dist` arm, no A/B. **Offline says the k-NN is a
  dead tie** (McNemar p = 0.122) and a live n = 8 cannot separate what 290 takes could not.
* **A user-study claim of any kind.** n ≈ 5–10, no control condition, unblinded operator.
* **Camera / markerless transfer.** Vicon corpus, Vicon trial (§67).
* **That the saturation at two bodies means recruitment is done.** ⚑ It never did — four of five
  subjects sit at 93–100 % from a single training body and **D2_05 is never rescued** (§89.5).

---

## 7. Falsifiable predictions — freeze these before the first participant

1. **On-face rate lands near the offline 91.7 %**, not near the demonstration's 93.4 %.
2. **Coverage and covariance move; accuracy does not** — the §89.2 prediction, now testable on
   real new bodies for the first time.
3. **Terminal velocity is raised at step 3 or 4, not step 1** — i.e. it is a real deficit that
   people do not spontaneously name. *If it is raised at step 1 by two or more participants, the
   §94 trade-off must be re-opened despite §95.*
4. **The covariance fires on the participants furthest from the corpus in head height**, per
   §89.1's 2.63× / 5.31× on the two stature extremes.

**Record which of these fail.** A falsified prediction recorded before the run is worth more
than four confirmed ones chosen after it — that is the practice that produced §90's falsified
prediction 2, §91's uncomfortable outcome, §93's dead boundary-bias hypothesis and §94's four
falsified predictions out of six.
