# CLAUDE.md — KMP development workspace

This file provides guidance to Claude Code (claude.ai/code) when working in the
**KMP development / falsification** workspace. Companion to `kmp_development.md`
(the workspace's **outbound** decision record) and the eBIP `KNOWLEDGE_TRANSFER.md`.
Current as of **2026-08-13**.

> ## STATUS (2026-08-13) — THE D2 CORPUS EXISTS. Read this, then **D2 CORPUS —
> AS RECORDED**, then **CURRENT FOCUS (2026-08-13)**.
>
> **Five subjects are recorded, exported and verified.** `exports/D2_corpus_20260812/`
> — **290 take segments / 288 distinct conditions across 5 subjects**, 2.7 GB distilled
> from 8.3 GB of rosbag2,
> plus **five calibration bags** exported alongside. Head heights span **256 mm**
> (1.5228 → 1.7789 m), which is the recruitment axis and is past the ≥120 mm target.
> Target is 8–10 subjects with **leave-one-subject-out as the primary evaluation**;
> five is where the modelling starts, not where it ends.
>
> **This is the first corpus in the project on which a cross-subject KMP can be
> fitted at all.** Track C had one structural defect (mean-locked controlled side);
> D1 had one subject. D2 has neither.
>
> ---
>
> ### UPDATE 2026-08-14 (workspace) — **ALL OFFLINE WORK IS COMPLETE. §72 is the table to quote (as amended by §74–§79).**
>
> The "UNMODELLED / nothing has been fitted on it" language below is **superseded**.
> A KMP is fitted, evaluated within-subject and leave-one-subject-out, and scored
> against `hold` / `dist` / `sched` on both the windowed and observed-fist arrival
> metrics. **W1–W7, the three agenda items, and all five queue items are closed or
> diagnosed.** Full record: `kmp_development.md` §45–§79.
>
> **§55 IS SUPERSEDED BY §72 — quote §72.** Three things §55 gets wrong, all found
> 2026-08-14 and all load-bearing:
>
> 1. Its closing-speed arrival figure (**70.4 % → 25.9 %**) is the **within-subject**
>    W5 fit on D2_03, printed inside a table headed *"unseen person"*. The **LOSO gap
>    is 13.7 points** (§62).
> 2. The **timing result collapses at a simulated 26 Hz** (+13.7 → **−0.9** points,
>    §62), reproducing D1's inversion across five bodies. Scoped by the **§67 decision
>    to deploy live on Vicon**, with camera/markerless transfer as future work — but
>    the cross-*body* shrinkage in (1) is unaffected by that decision.
> 3. **"The learned map beats non-learned alternatives" is too strong.** It beats
>    `dist`; it does **not** beat a k-NN regressor on accuracy, arrival, hold creep or
>    launch timing (§69). `dist` itself was audited and is **near-optimal for its
>    class** — within 0.6 % of the irreducible 1-D bound (§68) — so the margin over it
>    is real but measures *what a scalar-keyed lookup cannot do*, not what learning
>    buys.
>
> **The KMP's defensible advantages are invisible to every accuracy metric and were found
> only because they were looked for** (§70, §71, §75): **command smoothness** (3–6× better
> than any k-NN), **zero hold creep** in the deployment configuration, and **calibrated
> uncertainty** — the only arm whose uncertainty always rises faster than its error on an
> unfamiliar body, usable at **79.7 % detection / 10 % false alarms**.
>
> **§69's "the machinery does not earn its place" is WITHDRAWN (§75)** — it scored the
> **ungated** KMP. With the §57 gate the KMP takes creep 5.95 → **0.00 mm** (beating the
> k-NN's 1.92) and launch −67 → **−33 ms** (a tie). **Score the configuration you intend to
> deploy.**
>
> **Profile shaping is reproduced by NOTHING (§74)** — speed-profile r ≈ 0 for every arm,
> and a constant ramp fits best. **This is largely correct for the task:** a fist bump needs
> **velocity into contact** — the impact is the point — so the demonstration's terminal
> decel ratio of 0.724 is task-appropriate, not deficient. **Onset timing is reproduced;
> within-approach shaping is not.**
>
> **⚑ `pos@contact` IS CONFLATED AND DEMOTED (§79).** `endpoint_mm` is the full 3-D error at
> the **demonstration's** contact frame, so it charges **temporal lag as spatial error** — the
> 25.6 mm headline has timing baked in. Decomposed against the **observed fist** on the base
> **+Y** axis: **perpendicular alignment 15.5 mm** (the demonstration's own is **14.9 mm**) and
> **along-axis shortfall 4.1 mm**. **49 % of takes are *aligned but short*** — recoverable by a
> human still closing — and genuine misalignment is **10.7 %** against the demonstration's own
> **10.0 %**. **Lead with the decomposed pair; keep `pos@contact` only for continuity with §55/§72
> and D1 comparability.** Two consequences: it separates **`dist` decisively** (misaligned on
> **52.4 %** of takes, on every fold — a capability gap, not a margin) and it does **NOT** separate
> the KMP from a k-NN (paired McNemar **p = 0.122**, 263/290 takes agree).
>
> **⚑ THE ALIGNMENT BAR IS NOW PHYSICAL (§80, 2026-08-17) — quote `on-face %`.** §79's bar was
> the demonstration's own p90, a *statistic*, because the referent could not be fixed: `/t_ee` is
> one point on a 3-D prop and `Observed_Hand` is one marker **above** the hand, so **neither
> tracked point is where contact happens**. With the prop's face geometry (**50 × 86 mm**, tracked
> point on the upper edge) and a reference offset anchored on **D2_01's three deliberate
> contact-reference presses** (agreeing with the demo-derived offset to **5.6 mm**), contact
> becomes a **hit/miss against a physical rectangle**.
> ⚑ **RESOLVED (§81, 2026-08-17): the `k`-press latches are EXPORTED and the reference is now an
> independent per-subject MEASUREMENT** — `data/D2_contact_alignment_20260817/`
> (`d2_contact_ref_poses_v1`, 55 latches, 46 usable, all five subjects, full EE pose).
> **Sign trap: the export stores `d_ee = EE − body`; the scorer works in `fist − EE`. They are
> negatives.** Admission = `usable_for_offset` + `corpus_role == scoring_demos` + a declared 20 mm
> stillness bar → 3 latches/subject (**D2_05: n = 1**, 3 dropped for motion).
> **The result is ROBUST to the reference:** the two references differ by **5–14 mm in-face** yet
> the demonstration's on-face rate is **93.4 % under both**; KMP 92.8 → 91.7, k-NN 91.7 → 92.1.
> `dist` 66.2 → 72.8 % — gap narrows, holds decisively. **`reach %` rises to 75.9 %** and is now
> better founded. **At 15 mm fist dilation the demonstration is 100.0 % on-face** — end-to-end
> validation of face geometry + reference + axis convention.
> ⚑ **FIXTURE REPRODUCIBILITY, open item 25 answered:** D2_01 latched across **8 donnings** —
> within-donning sd **[3.1, 4.1, 3.2] mm**, across-donning **[4.1, 10.4, 5.3] mm**. Lateral is the
> least reproducible axis but has ±43 mm of tolerance; the tight vertical axis reproduces to
> 4.1 mm. **This is the floor on any per-subject reference, and it is why the demo-vs-latch deltas
> are scatter, not a systematic landing offset.** Also newly measurable: a **per-subject
> contact-detector bias** along the closing axis (−0.4 / +10.7 / −1.6 / −4.4 mm, D2_01–04 —
> D2_02 fires ~11 mm early) and the **hand-frame fixture offset** (59–75 mm across subjects).
> **THE HEADLINE TABLE — primary is the LATCH reference; the demo-derived one is the robustness
> check, and it agrees:**
>
> | arm | on-face % (**latch, primary**) | on-face % (demo-derived) |
> |---|---|---|
> | demonstration | **93.4** | **93.4** |
> | **kmp (gated)** | **91.7** | 92.8 |
> | `knn k=100` | 92.1 | 91.7 |
> | `dist` | **72.8** | 66.2 |
> | `hold` | 9.7 | 4.5 |
>
> `dist` misses the prop on **more than one bump in four** (27.2 %), **on every fold**, against
> the KMP's 8.3 %. Still **no KMP↔k-NN separation** (latch: 7 vs 8 discordant; demo-derived:
> 11 vs 8).
> ⚑ **EVERY miss is VERTICAL** (lateral 0.0–0.3 %): the face is ±43 mm laterally but only
> **±25 mm vertically**, so **vertical commit placement — the axis the α finding lives on — is
> worth more than any further lateral accuracy**, and a taller prop face buys more than a better
> estimator. Also settled: the **~52 mm "contact separation"** carried as a fixture mystery since
> D1 is **marker-above-hand (47–55 mm) plus a lateral term, and ~0 along the closing axis**.
> **Caveat: quote `on-face %`, not `reach %`** — the landing test is immune to the reference's
> normal component, the gap crossing is not.
>
> **⚑ METRIC AUDIT (§82) — `pos@contact` needs NO contact-offset correction, and applying one
> would be a SECOND error.** `endpoint_mm` compares **predicted EE to demonstrated EE** — the same
> tracked point on the same rigid prop — so the fixture offset appears in both terms and
> **cancels exactly**. Same for `rmse_*`, `frac_err_*`, `shape_r`, hold creep, jerk and eq.26
> covariance. Its defect is the §79 temporal/spatial **conflation**, a different problem with a
> different fix. **The affected family is everything derived from the fist↔EE gap**:
> `never_arrives`, `min_gap`, signed `Δt`, residual gap, §79's decomposition.
> `experiments/d2_contact_offset.py` is the single source of truth for the offset;
> `d2_arrival.py` takes `demo` (shipped) or `latch` (§81) into separate artifacts.
> ⚑ **Pooled, the swap looks harmless (never% +1.1 pts, Δt +3.8 ms — inside the 25 ms ceiling).
> PER FOLD it is not: `dist` never-arrives goes D2_02 50.9 → 100.0 % and D2_05 58.2 → 31.0 %,
> opposite directions cancelling in the pool.** §77's pattern again. **`never_arrives` is a
> paired, SINGLE-REFERENCE statistic — state the reference, never compare across them.** The two
> references answer different questions: the latch says where contact *is*, the demo-derived says
> where the *detector fires*; their difference is the §81 detector bias. **Do not silently swap.**
> §79's pair under the latch reference: demonstration perp **15.6 → 12.5 mm**, KMP 14.5 → 15.2 —
> the gap widens to +2.7 mm, same conclusion, no longer flattered by a pooled bar.
> **⚑ D2_02 RESOLVED (§84) — TWO unrelated events; the contact one is BEHAVIOUR.** §82's
> registration hypothesis is **falsified** (`robot_top` moved **0.13 mm** across the 19.8-min
> session; deviation uncorrelated with the contact residual, |r| ≤ 0.13), and §83's follow-up
> attribution to the *hand* body is **also wrong** — it came from a hand-vs-forearm comparison,
> which cannot say which member moved. Scoring all ten body pairs: **every pair containing
> `Observed_LA` steps, none without it** → the **forearm cluster** moved, at order ~28,
> **irrelevant to the fist↔EE chain**. The contact geometry changes separately at **order ~39**,
> and is **bimodal, not a step**: the marker→face vector rotates **37.6°** in the prop frame and
> **47.2 mm** in the hand frame at **constant length** (66.0 → 64.2 mm) while the hand's attitude
> moves only 11.9° — i.e. **the subject contacted with a different part of the fist**, plausibly
> adapting to D2_02's commit sitting ~50 mm high. Ruled out with evidence: fixture slip (hand vs
> Torso/UA/Head flat, 0.2–1.7×), detector firing early (fires at the true minimum, 0.0 mm, every
> take), tracking dropout (max dt 4.2 ms, no flips), prop-frame artifact (steps in base too).
> ⚑ **CORPUS-WIDE CONSEQUENCE: the marker→contact-point vector is a BEHAVIOURAL variable, not a
> fixture constant — no per-subject calibration can fix it.** It is why **`on-face %` is robust**
> (it asks whether face and fist *met*, independent of which part landed — D2_02's demos still
> land 89.7 %) while **`never_arrives` swung 49 points** (a threshold on a *specific plane*).
> ⚑ **THE BALL MODEL IS TESTED AND REJECTED (§88, 2026-08-18) — §84's recommendation is
> WITHDRAWN; do not re-score anything under it.** §84 parked a direction-independent option —
> model the fist as a **ball of radius ~64 mm** about the marker — for use if arrival ever became
> load-bearing. It fails, and the reason is visible before any model is scored: **at contact the
> marker sits 54 mm ABOVE the face's top edge and only ~4 mm off its plane**, so a marker-centred
> ball is tangent to the plane *outside* the rectangle and can only graze its top edge in 3-D —
> **an arrival test, not a placement test**. Measured consequence: the demonstration's takes that
> *reached* the plane pass at **64.1 %** against **87.1 %** for takes that did not, and the
> demonstration's own rate falls **93.4 → 69.7 %** on real successful bumps. §84's own
> formulation (gap = plane distance − radius) fails identically because **the offset is
> 57.7–75.5 mm IN-PLANE and only 0.1–19.9 mm along the normal** — the radius is applied on the
> axis where the offset does not exist, declaring arrival ~64 mm early on every take. Centring the
> ball on the *fist* restores the offset direction the proposal existed to remove and **collapses
> to the point model + a dilation, which already ships** (0–7 discordant takes of 290; `hold`
> exactly 0). **The per-subject-extent question is VOID, not answered** — but fist size *is*
> already handled: the per-subject **centre** correction from the latches absorbs it (tangency
> radius 51.2 → 68.5 mm across subjects). **Nothing in §45–§87 moves** — the primary family is
> EE-vs-EE and immune (§82), `on-face %` is robust under both references, and arrival is already
> demoted. **Method rule: before adopting a geometric model of a body, check where its tracked
> point sits relative to the surface being scored** — the ball model was proposed from a
> *magnitude* without checking the *axis* it lived on. §77's fourteenth instance.
> ⚑ **CROSS-USER IS NOW MEASURED, NOT ASSUMED (§89, 2026-08-18) — and the recruitment answer is
> BODIES, NOT TAKES.** Three questions, three artifacts, both new scripts gated against the
> shipped tables (`d2_ntrain_curve.py` reproduces `prop_face.json` to **0.0000 pt**).
> **(1) What an unseen body costs.** Against the volume-matched control the **mean identity cost
> is +0.52 mm** (per fold −0.85 → +3.78, control draw spread 0.50 mm) — and **two of five folds
> beat the control.** eq.26 covariance and distance-to-support order together and both peak on the
> **two stature extremes** (cov ratio 2.63 on the shortest, **5.31** on the tallest): *the model's
> uncertainty rises exactly where the body is unlike the training set.*
> ⚑ **One fold does fail and it must be named, not averaged: D2_05 at 67.2 % on-face** against its
> own demonstration's 87.9 %. Diagnosed: its misses sit **2.7× further off-support** than its hits,
> **all 19 are the same vertical direction (+29.0 mm high** on a ±25 mm face**)**, and the
> demonstration's own D2_05 misses are **+26.7 mm high** — *the model amplifies a placement bias
> already in the corpus.* **Confounded twice** (stature extreme AND the different commit rule), and
> **this corpus cannot separate them.**
> **(2) Does it asymptote? YES — at TWO bodies.** on-face 88.4 → **91.7** → 91.5 → 91.7; approach
> RMSE 23.83 → 22.01 → 21.40 → 21.43 mm. Step ÷ within-fold spread at k=3→4: **0.27** (on-face),
> **0.03** (RMSE). ⚑ **The null had to be re-drawn to read this** — the *pooled* spread at k=3 is
> **10.9 pts** and is dominated by *which body is tested* (D2_05 sits ~25 pts below the rest at
> every k); the **within-fold** spread is **0.95**. §77 again: the formula was fine, the null came
> from the wrong place.
> ⚑ **BODIES BUY; TAKES DO NOT.** At fixed 58 takes, going 1 body → 4 bodies buys **+3.19 pts /
> −2.33 mm / cov −0.182**; going 58 → 232 takes at 4 bodies buys **+0.17 pts / −0.08 mm /
> −0.022**. **~19–30× in favour of people over repetitions.** The only channel still moving at k=4
> is the covariance, and the volume-matched arm shows that residual movement is **volume, not
> bodies**.
> ⚑ **The plateau is the CORPUS's ceiling, not a modelling limit** — 91.7 % against the
> demonstration's own **93.4 %**, with four of five subjects at 93–100 % from a *single* training
> body and D2_05 never rescued (64.2 → 71.8 → 70.3 → 67.2). **k is capped at 4 by LOSO — the curve
> is SILENT past four bodies.** Falsifiable prediction for subjects 6–10: *coverage and covariance
> move, accuracy does not.*
> **(3) Do body factors matter under a commit-relative frame? ⚑ THERE IS NO IDENTITY CLIFF, and
> the covariate question is NOT IDENTIFIED at n=5.** Within subject **no** body covariate predicts
> distance-to-support (|ρ| ≤ 0.07); between subjects it is **unlikeness, not stature** —
> **|head height − corpus mean| → support distance ρ = +0.90** (robust to jackknife) against
> **linear head height ρ = +0.40** (fragile). Support distance then predicts error **smoothly and
> back-loaded**: on-face 96.6 / 100.0 / 98.3 / 89.7 / **74.1 %** by quintile, RMSE 20.1 → **23.9 mm**.
> After removing that trend the **per-subject residual span is 7.97 mm against a within-subject
> scatter of 10.18 mm → NO CLIFF.** *A body costs no more than its queries being off-support* —
> the strongest form of §72's finding 1 the corpus can produce.
> ⚑ **At n=5 the covariates are RANK-COLLINEAR (max |ρ| = 0.90) — head height, own α, preferred
> bump height and commit-height residual are the SAME ordering, so no effect can be attributed.**
> Tested with an **exact** permutation over all 120 orderings (floor p = 0.017; best observed
> 0.083) plus a **jackknife**, because at five points one body carries an ordering. **The
> demonstration is the control and it settles the direction:** head height orders the model at
> ρ = −0.90 but the **de-tautologised** target (model minus demonstration) only at **−0.40,
> fragile** — *the corpus cannot separate "the model is worse on tall bodies" from "this corpus is
> harder on tall bodies".*
> ⚑ **WHAT KIND OF CONTRIBUTION THIS IS (§89.5) — two mis-citations to head off.**
> **(1) It is NOT "the KMP generalizes across bodies."** A **k-NN at k = 100 tracks the KMP at
> every point on the curve** (−0.5 → +1.7 pts; McNemar p = 0.122). The accuracy half of §89 is a
> result about the **commit-relative FRAMING plus the derived commit** — on-message for this
> project (*bet on the framing, not the kernel*) but a **different claim**, and the k-NN column is
> in this workspace's own tables. **The KMP-specific cross-user finding is the COVARIANCE:** eq.26
> rises 2.63× / 5.31× on the stature extremes and (§70) **never drops below amplification 1** on
> any fold while **both** k-NN proxies do. *On an unfamiliar body the accuracy is matched by a
> simpler estimator; the self-knowledge is not.*
> *One logged direction, not a separation:* the KMP leads at **every** k in the volume-matched arm
> (+0.17/+0.86/+0.43/+1.72) — a **global** map beats a local averager on a thin but diverse
> training set. Mirror of §86; ~5 takes at the widest point.
> **(2) It is NOT "saturates at two bodies, so recruitment is done."** The curve is flat because
> **four of five subjects are at 93–100 % from a SINGLE training body** and **the fifth is never
> rescued.** The project's standing rule binds verbatim: *absence of a stressor plus failure on
> the one real stressor is not a generalization result.* **Never quote the saturation without
> D2_05 attached.**
> **Quote instead, narrowly:** no identity cliff at take level across bodies (7.97 mm span <
> 10.18 mm scatter); the recruitment axis measured rather than argued (bodies ≈ 19–31× takes);
> calibrated competence transferring across bodies. **And run the curve again at n = 6** — if
> accuracy moves, the plateau was a five-body artifact.
> ⚑ **AND THE PLATEAU IS NOW JACKKNIFED (§89.6, 140 fits) — SHAPE robust, LEVEL not.** First, a
> correction: §89.5 said "re-run the curve at n = 6, it's cheap". **The compute is cheap; the sixth
> body is a recording session.** The corpus is five and this workspace is offline — **the n = 6
> prediction is NOT testable here.** What is: drop each body, rebuild the whole curve over the
> other four. **4 of 5 sub-corpora flatten by k = 2** (the exception steps *downward*, so it is not
> a still-rising curve). But the k = 3 plateau **spans 7.76 points**, and **dropping D2_05 puts it
> at 97.0 %** against 89.2–91.4 for every other drop, rising only **+1.4 pts from one body to
> three**. ⚑ **The pooled 91.7 % is four easy bodies near 97 % plus one at 67 % — §89.5's warning
> is now a MEASUREMENT.** Among mutually similar bodies **one** training body already reaches
> 95.5 %. Free one-step check: last-step extrapolation predicts k=4 to **+0.52** (inside the 0.95
> spread), **mean-step over-predicts by −1.29 (outside)** — *extrapolating the early rise
> over-predicts, which is exactly the optimism to avoid.* ⚠ **Every sub-corpus is SMALLER than the
> real one, so this bounds composition-dependence DOWNWARD only** and is **not** evidence the curve
> stays flat at 5, 6 or 10 bodies. **Recruit for bodies UNLIKE the corpus, not for more of the ones
> already at 97 %.**
> **Reference sheet: `notes/d2/D2_cross_user_tables.png` / `.pdf` (T1–T4) and
> `notes/d2/D2_cross_user.png` / `.pdf`.** Both render from the gated artifacts — regenerate,
> never hand-edit.
> **CONSEQUENCES: (a) do NOT add a body measurement to the model** — D2-9 #7 is untouched and there
> is nothing left for a covariate to explain; **(b) recruit to BREAK the stature/preferred-height
> collinearity** (a tall subject with a low preferred bump height), not on stature alone, or n=10
> reproduces the same confound; **(c) the calibration re-export (§65) is not housekeeping** —
> `functional_reach_mean` is the one covariate §22 independently identified as load-bearing, reach
> *shape* is **orthogonal to stature**, and head height must NOT be substituted or the proxy
> manufactures a null; **(d) the tall-body loss lives in the COMMIT RULE, not the estimator** —
> both model and demonstration miss ~+27–29 mm **high**, which is α's functional form (D2-6) and a
> capture-side decision.
> **§83's "treat D2_02 as two donning segments" is WITHDRAWN** — it is not a donning event.
> EE-vs-EE metrics are untouched (third finding in a row decided by that split).
> **⚑ AND THE REGISTRATION CONCERN DISSOLVES (§85) — `reg_dev_mm` IS THE WRONG METRIC.** It
> measures the **translation component** of a rigid transform, which is origin-dependent and not
> geometric; the rotation partly compensates. Displacement of an **interaction-volume point** is
> **2.1–2.7× smaller**, consistently: D2_02's headline p90 **18.14 → 6.73 mm**, worst take
> corpus-wide **8.0 mm** (not 20.2), median take 0.5–1.2 mm. D2_02's 14 outlier takes share
> near-identical deviation vectors (≈ `[−9, +8, −13]`), so the node published **two discrete
> registration solutions**, not noise. **`notes/d2/OPEN_ITEMS.md` #1 CLOSES** — nothing needs
> re-scoring, and field authority costs ~1 mm typically. **Read any `reg_dev_mm` as ~2.5× the
> geometric effect.** General rule: *a quantity is only an error if it is expressed where the error
> would be felt.*
> **Completeness (§85): D2_02's forearm is the ONLY body-movement event in the corpus** — it is
> flagged in 4/4 of its pairs with 0 flagged pairs without it, while D2_01/03/04/05 fail that
> signature. D2_05's earlier "4.0×" is a **small-denominator artifact** (5.1° step on a 1.3° noise
> floor) — **a ratio needs an absolute-magnitude companion.**
>
> **⚑ THE ADMISSION GATE THAT NEVER EXISTED (§86, 2026-08-17) — every D2 number in §45–§85 was
> fitted and scored on ALL 290 segments with NO take-level QC.** Verified in code: the loader
> computes per-take quality fields and asserts *corpus-level* counts, and **nothing downstream ever
> filtered on them.** The gap opened because **the export arrived with the contact cut already
> applied and that was read as the takes having been vetted** — cutting the segment decides its
> *boundaries*, not its *quality*. Gate now built (`experiments/d2_take_qc.py`), thresholds frozen
> and **anchored physically, never on the realized distribution**: `demo_on_face` (margin ≥ 0 on the
> §80 face, latch reference), `no_lunge` (`ca_wait_ms > 0` — CA-led means hold *then* launch),
> `not_too_late` (`sep_at_ca_launch ≥ 100 mm` — below one fixture-offset the human closed
> everything). **33 of 290 rejected (11.4 %)**; instrumental QC does **not** bind (labelled fraction
> 1.000 on every take, one stall corpus-wide) — **on D2 the QC that matters is behavioural.**
> ⚑ **The two families are LARGELY DISJOINT — contact-only 12, coordination-only 9, both 5.** A
> contact check alone passes **nine takes where the arm lunged at a stationary human** (up to
> 1.58 s early): **`on-face %` is a landing test and is blind to how the landing was reached.**
> D2_02's 13 rejects are spread across session orders 0–55, so they are **not** §84's behavioural
> change, which starts at order ~39 — independent defects, §84 unmodified.
> ⚑ **THE 2×2 IS THE POINT — filtering the TEST set is not a result.** Training and scoring are
> independent choices (`experiments/d2_qc_effect.py`); **the demonstration is the control** because
> it is not fitted, so its movement between score columns is *pure bar movement*:
>
> | arm | tr=all/sc=all (**shipped**) | tr=all/sc=admitted (*bar movement*) | **tr=admitted/sc=all** (*training hygiene*) |
> |---|---|---|---|
> | demonstration | 93.4 | **100.0** (by construction) | 93.4 (leakage check **passes**) |
> | **kmp (gated)** | 91.7 | 92.6 | **92.8** |
> | `knn k=100` | **92.1** | 92.6 | 92.1 |
> | `dist` | 72.8 | 72.4 | 72.4 |
>
> **Every model gains far less than the demonstration** (+0.9 / +0.5 vs **+6.6**), and `dist`/`hold`
> get *worse* — so that column removes takes the **demonstration** failed, not takes the models
> failed. **Training hygiene helps the KMP (+1.1) and does NOTHING for the k-NN (0.0):** the KMP
> fits a **global** map, so one lunge corrupts its hold region *everywhere*, while a k-NN at k=100
> averages locally and outvotes outliers. **First result where the KMP's global structure is a
> liability cleaning fixes** — mirror of §70, where the same structure buys calibrated uncertainty.
> ⚠ **Do NOT read the ordering swap as separation** — ~2 takes in 290; McNemar p = 0.122 stands and
> §78 binds. The carryable finding is the **asymmetry in sensitivity**, not a win.
> **RECOMMENDATION: apply the gate to TRAINING (quote `train_admitted / score_all`); do NOT quote
> the filtered scoring column as a headline** — it is an easier question, and if reported it travels
> with the demonstration's row attached. **§72/§80 numbers stand; §86 amends, it does not replace.**
> Design cost, reported per fold: D2_02 loses H 6→3, X 18→14, Z 6→4; D2_05 X 20→15 — **any per-cell
> statistic on the filtered corpus is unbalanced there.**
>
> **⚑ `pos@contact` IS NOW DECOMPOSED (§87, 2026-08-17) — quote `place_mm`.** §79 demoted
> `endpoint_mm` as conflated; §87 splits it in the **demonstrated prop frame**, EE-vs-EE, so the
> fixture offset cancels and **no reference choice can move it** (unlike §79's fist-vs-EE pair).
> **M1 `place_mm`** = in-plane placement, reported as a signed vert/lat pair because the face
> tolerance is asymmetric. **M2 `along_mm`** = closing-axis displacement.
> ⚑ **62–69 % of `pos@contact` was never placement at all**, and **the KMP's deficit against the
> k-NN is entirely on the closing axis** — placement is a **tie** (16.6 vs 16.3 mm; vertical 11.7
> vs 10.7), the gap is lag (−14.7 vs −11.5 mm). *"As well-placed, slightly laggier"* — still not
> separation, §78 binds. **`short_pct` 48.3 %**: on half of takes the EE is stalled at `t*`, so the
> shortfall is **irrecoverable**, not a delay.
> ⚑ **THE FROZEN GATE CAME BACK VOID, NOT FAILED — and the check that caught it is general.**
> ρ(`along_ms`, arrival Δt) = −0.09…−0.17 looks like a clean failure, but arrival **Δt takes four
> values (0/4.17/8.33/12.50 ms) on 97.7 % of takes — exact frame-period multiples, in IDENTICAL
> proportions for every arm including `hold`.** A quantity distributed the same for a stationary
> arm and a fitted model carries no model signal; it measures the grid. Logged as §58's
> *indeterminate* bucket. **New standing check: before correlating against a reference, count its
> distinct values and confirm it differs between a real model and a null.**
> Replaced **post-hoc** by a reference-free **path-match test** (does the prediction lie on the
> demonstration's own earlier path?). **`hold` = 0.00 is the positive control** (the commit pose
> *is* on that path) and **`dist` = 0.52** is the most delay-like learned arm, as a
> separation-keyed lookup must be. **Learned arms are on a DIFFERENT PATH (KMP 0.77, k-NN 0.84)**,
> so **`along_ms` is an UPPER BOUND on the temporal component, never "the lag"** — qualified,
> not accepted and not withdrawn. **`on-face %` stays the primary contact headline; `pos@contact`
> stays in the tables with DEMOTED status for §55/§72 and D1 comparability.**
>
> **⚑ STANDING RULE (§78) — OFFLINE NUMBERS ARE A PROXY; THE REAL-WORLD INTERACTION IS THE
> OBJECT.** Every metric in this project scores **fidelity to a July demonstration**. The
> object is **a robot that meets a stranger's fist in a way that works for them**, and the
> two have now come apart three times: hold creep (invisible to RMSE, reads as twitchy),
> command smoothness (a k-NN wins accuracy columns while being **14.7× rougher**), and
> calibrated uncertainty (in no accuracy metric at all). **Decision rules:** (1) when offline
> numbers are comparable, **do not decide on decimal places** — decide on smoothness,
> predictability, competence awareness and failure behaviour; (2) **a real-world advantage no
> metric captures is still an advantage** — both of the KMP's were found only because they
> were looked for; (3) the acceptance bar has always been live — *"good enough that the
> human's own loop closes the residual"* — and **none of that is measurable offline.** When
> positional tolerance and a live trial exist, **they outrank the offline tables.**
>
> **⚑ RECURRENT FAILURE MODES (§77) — read before designing any comparison.** Thirteen
> instances now, and **never once a wrong formula**: always a number that looks like a result
> until its **null, its scope or its configuration** is drawn from the right place. Newest:
> a constant-speed `ramp` null showing the **highest** speed correlation of any arm, from
> **one** `np.gradient` frame at the launch step — which **survived the first fix**, because
> the null was rebuilt inside the trimmed window so its artifact moved with the trim.
> §77 carries the catalogue and the twelve checks that catch them.
>
> **VALUE ORDERING (§76), set by the project's goals — it determines which results are
> load-bearing:** **1. onset timing → 2. spatial adaptation to an intermediate point →
> 3. smoothness + covariance.** Ranks 1–2 are properties of the **approach** and a simpler
> estimator reproduces them; rank 3 is where the **KMP itself** earns its place. Smoothness
> is **functional, not cosmetic** — the human is closing the gap, so the motion must be
> predictable enough for them to close it (the track-A acceptance bar).
>
> **The honest characterisation of this work: a method for producing physically
> plausible contact interactions with unseen people, with calibrated competence
> awareness — not a state-of-the-art trajectory predictor.** That is the claim the data
> carries, and it is the one that matches the goal: two parties converge and the human
> closes the residual through their own loop, so being 1 mm closer to a July
> demonstration is worth little, while being smooth and knowing when you are out of
> your depth is worth a lot.
>
> | | pos@contact | approach RMSE | frac_err | residual gap |
> |---|---|---|---|---|
> | **KMP `[sep, closing]`, unseen person** | **25.6 mm** | 20.6 mm | 0.325 | +4.4 mm |
> | `dist` (1-D lookup, no learning) | 34.2 mm | 28.3 mm | 0.45 | +15.3 mm |
> | `hold` (stay at commit) | 100.9 mm | 59.5 mm | 1.000 | +84.8 mm |
> | *demonstrated EE travel (the target)* | *95–117 mm* | | | |
>
> **Five results that change what this file says elsewhere:**
>
> 1. **No identity cliff.** Against a **volume-matched control**, holding out an entire
>    body costs **−2.9 to +3.8 mm**, and the eq.26 covariance rises on the two stature
>    extremes. New-user-ness has dissolved into a task parameter — the architecture's
>    central claim, tested across bodies for the first time.
> 2. **Standoff substantially cancels under the derived commit** — D1's 141.5 mm per
>    231 mm falls to **36.9 mm**, a 3.8× reduction, with **lateral cancellation
>    essentially perfect (0.2 mm)** and the residual confined to the reach axis governed
>    by the frozen `reach_offset` constant. *Same shape as the α finding: the value is
>    not the problem, the functional form is.*
> 3. **`hold` never arrives** — on **99.6 %** of takes — leaving a 70.8 mm residual.
>    **RMSE structurally cannot see this.** Arrival against the observed fist is
>    therefore mandatory alongside RMSE, not optional.
> 4. **The closing-speed channel.** ⚠ **These figures are WITHIN-SUBJECT (W5, D2_03) and
>    were quoted for months as though they were cross-subject — see §62.** Within subject,
>    never-arrives 70.4 % → 25.9 % while RMSE moves only 22.5 → 20.5 mm; the **scalar**
>    closing speed beats the 3-D vector (25.9 % vs 53.7 %), so **D1's `in_posvel` used the
>    weaker spec**. **ACROSS SUBJECTS the gap is 13.7 points, and at a simulated 26 Hz it
>    inverts to −0.9 points (§62).** The input spec `[sep, closing speed]` stands; the
>    *magnitude* of its arrival benefit does not transfer as written.
> 5. **The human does ~71 % of the accommodating** (robot 29 %, CI [0.21, 0.41]),
>    tightly across five bodies, and **the split is not a constant** — it rises
>    +0.128 per 100 mm of |δ| within the lateral ladder.
>
> **Two defects found, one fixed:**
>
> * **Hold-phase creep** — the fitted map drifts **1–11 mm during the hold** where the
>   demonstration holds within 1.2–2.7 mm. Invisible to every RMSE number. **FIXED by
>   gating the output on input closing speed** (~0.05–0.10 m/s): creep → 0, launch
>   timing *improves* (−67 → −33 ms), and approach RMSE, pos@contact, never-arrives and
>   min-gap are all unchanged. **An output deadband is the wrong fix** — see the
>   AGENDA UPDATE at the end of CURRENT FOCUS.
> * **The vertical accommodation split is confounded** with commit-height placement
>   (r = −0.56, n = 5, the direction the artifact predicts) and is **not interpretable**
>   on this corpus. The lateral split is, and is better powered.
>
> **Three method rules earned, all the same shape — *a number that looks like a result
> until its null is drawn from the right place*:**
>
> 1. A loader gate needs one check that exercises the transform **end to end** against an
>    independently-computed quantity; counts and labels are blind to geometry.
> 2. A frozen criterion needs a bucket for **"the effect shrank a lot but is still
>    measurable."** Pass/fail/indeterminate forced a real result into a wrong label.
> 3. **`never_arrives` is a PAIRED-comparison metric** — valid comparing models on the
>    same takes, invalid across different test sets (draw noise ~25 points). It must also
>    be read beside **launch timing**: a model that starts early always arrives.
>
> **Positional task tolerance is now demonstrably the top blocker.** The residual the
> human's loop must close is measured (`hold` 70.8 mm, KMP 25.6 mm); the tolerance study
> is the only thing that converts these into "good enough" or "not yet". Protocol is
> written and ready to schedule: `notes/POSITIONAL_TOLERANCE_PROTOCOL.md`.
>
> ---
>
> **Four things about D2 differ from the D2 this file spent July designing.** They are
> load-bearing and they are the reason large parts of the sections below now carry
> supersession banners:
>
> 1. **The commit rule as recorded is `α · head_height` with α frozen at 0.7128** —
>    *not* the `M = O + R_yaw·[γ·L, 0, β·h]` meeting-point/back-off decomposition
>    specified in the COMMIT POSE section. `functional_reach_mean` **never entered
>    the rule**; the horizontal term is a frozen `reach_offset` constant (~282 mm)
>    plus the stratified back-off `d`.
> 2. **α's functional form is falsified by the corpus it was frozen for.** Preferred
>    bump height is **essentially uncorrelated with stature** (r = −0.081 across
>    256 mm); a constant height fits **2.4× better** than a ratio. **D2_05 is
>    therefore not on the same commit rule as the other four** — it was re-recorded at
>    a constant commit height (α_equiv 0.6339). Any pooled analysis treating commit
>    placement as a corpus constant must exclude or condition on it.
> 3. **Coverage is robot-side, not subject-side.** The cued ±45° azimuth grid was
>    built, run and **measured to be geometrically impossible** (L45 → −8.6°,
>    R45 → −14.4° — both extremes on the same side). It was retired and replaced by
>    **lateral displacement of the commit pose itself**. Consequence: **bearing is
>    confounded with displacement**, and **start location is still a tube**.
> 4. **The interaction is CA-led** — the robot presents a derived offer and holds, the
>    human approaches from rest. Anywhere this file says the observed agent leads in
>    D2, it is wrong; that decision was reversed and the corpus was recorded CA-led.
>
> **The output the model must produce is small.** Across every subject the fist travels
> **594–657 mm** while the EE travels **100–117 mm**. That asymmetry is the corpus's
> central evaluation hazard — see **THE ZERO-CORRECTION HAZARD** in CURRENT FOCUS. It
> is the structural mirror of track C's mean-locked controlled side, arriving from the
> opposite direction, and it will make a bad model look good if it is not pre-empted.

This workspace is **offline**: no robot, no live mocap, no live ROS2 nodes.
Reading **rosbag2 files offline** is in scope; anything that runs against hardware or
a live stream is not. **For D2 the primary input is not a bag at all** — it is the
**exported long-format corpus** produced by the capture workspace's `d2_export.py`
(see D2 CORPUS — AS RECORDED). The D2 bags stay in the capture workspace as the
authoritative source; **do not ship or read raw D2 bags here** (the two F/T topics
alone are 7.8 M messages per session and the training segment is a few seconds of a
~15 s cycle).

> **WORKSPACE BOUNDARY (2026-07-29, reaffirmed 2026-08-13) — recording lives in the
> ROS2 workspace.** Capture, bagging, export and any live node are the ROS2
> workspace's job. **This workspace stays the isolated offline evaluation workspace**
> — all evaluation lives here and it stays the single place results are produced.
> Data arrives by **copy** and is then **immutable**. Flow is **one-directional**
> (ROS2 workspace → copy → here): no symlinks back into the ROS2 tree, no live topic
> subscription from analysis code. **A result must be reproducible from the copied
> export alone, months later, with the robot switched off.** Consequence for tooling:
> new readers are **siblings of `experiments/dataset_fistbump.py`**, not extensions of
> the ROS2-side exporter. **The split is deliberate and it defines this workspace's
> job:** the capture side owns a thin, lossless extractor; **this workspace owns every
> decision downstream of it — reframing, onset detection, hold subsampling, smoothing,
> featurization.** Those are the choices that will be revisited, which is exactly why
> they must not be baked into an export.


> **DOCUMENT FLOW — which file is inbound and which is outbound (read this before
> editing any doc).** The two companion docs move in **opposite directions** and must
> not be confused:
>
> - **`CLAUDE.md` (this file) is INBOUND.** It is authored in the claude.ai project
>   and copied in. It carries direction, scope decisions, invariants and gates.
>   **Treat it as authoritative and do not edit it to record progress** — an edit
>   here is overwritten on the next copy-in, and the project never sees it.
> - **`kmp_development.md` is OUTBOUND.** It is the **workspace's** development and
>   decision record, written *here*, and attached back to the claude.ai project. It
>   is how completed work, results and mechanism findings travel back. When a track
>   lands a result, **write it there** — that is the only channel the project reads.
>
> Practical consequence: if this file states an expectation and the workspace's own
> work contradicts it, the resolution goes in `kmp_development.md`, not in a local
> patch to this file. Where the two disagree about a **past result**,
> `kmp_development.md` wins; about a **plan or an invariant**, this file wins.

## Workspace tracks (know which one you are in)

| Track | Data | Status |
|---|---|---|
| **A. Handover BH1/BH2 POC** (invariants 1–8 below) | Vicon CSV, `BH*_2026_06_12` | **PAUSED 2026-06-26** pending re-record. Stages 0–2 built and validated (letter-G reproduced; eval adapter; frames); BH1 Variant A validated. Resume = BH2 position/shape test + Variant B. |
| **B. HR deployment dataset** (section near end) | rosbag2, robot EE FK + RGB-D hand | HR Variant A (position-input KMP, 10 demos) built + tuned 2026-07-02: nested-CV ≈ 25 mm, beats kNN (38 mm) and naive-mean (58 mm). |
| **C. Fist-bump Vicon dataset** | rosbag2 via vicon bridge, 5 sessions `FB*` (07-07 → 07-10), 98 demos, 5 subjects | **CLOSED for new analysis.** 5-subject LOSO DONE (GO, asymmetric); §22 scaling + §23 reactive-content audits DONE; commit-relative re-analysis DONE (`kmp_development.md` §25). **Multiple-comparisons budget spent — do not re-open.** |
| **D1. CA-led kinesthetic pilot** | `D1_pilot_Initial_Calibration/` + `D1_1_Demos` (1 subject, **62 takes**, world-fixed preset commit, 2026-07-31) | **CLOSED as a data question, RETAINED as the comparator.** Calibration pipeline C0/C1/C2 built and run; registration 1.378 mm; protocol battery scored; KMP fitted (`kmp_development.md` §30–§33). Its four limits are what D2 was built to fix. **D1 remains the only corpus where a D1↔D2 delta is measurable — keep it loadable.** |
| **D2. CA-led cross-subject corpus** (**ACTIVE — the live track**) | `exports/D2_corpus_20260812/` — 5 subjects, **290 take segments**, derived commit, robot-side coverage; + 5 calibration bags | **RECORDED, EXPORTED, MODELLED, AND ALL OFFLINE WORK CLOSED (2026-08-14).** W1–W7, three agenda items and five queue items are complete or diagnosed. Loader → featurizer → baselines → KMP → LOSO all built and run. **Quote `kmp_development.md` §72** (as amended by §74–§79); §55 is superseded. See **D2 CORPUS — AS RECORDED** for the corpus contract, which is unchanged. |

Track A's invariants (1–8) are scoped to the BH1/BH2 handover data; track C, track D
(calibration) and **track D2 (modelling)** each have their own invariant block. The
shared principles (**bet on the framing, not the kernel**; one-level hierarchy;
**zero per-user enrollment**) apply to all tracks. `interaction_origin` on the input
is **retired for the fist-bump/track-D path** — the frame is commit-relative — and
survives only as a track-A/B/C construction and a head-height covariate.

**D1 take count is 62, resolved.** The export settles it: the runsheet's 62 is right
and is the α basis; the "≈71" is the A–G *design* total with block G never recorded;
the "60" that appeared in earlier revisions of this file was a scored-subset count and
has been corrected. Finding it required a **dialect-specific pairing rule** — D1 emits
its label 12–62 µs *after* the commit event where D2 emits it 7.5 s *before*, so the D2
rule silently drops a D1 take. Any loader that reads both must carry both dialects.

---

---

# D2 CORPUS — AS RECORDED, AS EXPORTED, AND THE CONSUMER CONTRACT (2026-08-13)

> **EXTERNAL-DOCUMENT NOTE.** The authoritative specification is
> `pilot_testing_notes.md` §H1–H8 and `system_overview.md` §4–§6, which live **only in
> the claude.ai project and cannot be opened from this workspace**. **Everything
> load-bearing is inlined below**, because this is the section the loader is written
> against. A bare `§NN` is a label for where the fuller external discussion lives, not
> something to look up locally. That contract was **verified against the bags on disk
> rather than the design documents, and where the two disagreed the bags won** — so
> where this section and any older section of this file conflict about what is *in* the
> data, **this section wins**.

## D2-0 — What exists

| bag | subject | takes | note |
|---|---|---|---|
| `D2_01_Demos_Full` | D2_01, 1.5946 m | 58 | full pilot, all cells |
| `D2_02_Demos_3` | D2_02, 1.6901 m | 58 segments / **56 conditions** | 9 refusals, 2 conditions never recorded, messiest labels |
| `D2_03_Demos` | D2_03, 1.5874 m | 58 | best streams in corpus |
| `D2_04_Demos` | D2_04, **1.5228 m** | 58 | shortest subject; manipulability low-water mark 0.0286 |
| `D2_05_Demos_2` | D2_05, **1.7789 m** | 58 | tallest; **recorded at α_equiv 0.6339, not 0.7128**; only bag with a real sync-tap strike |

Plus five `D2_<nn>_Calibration` bags, and `D1_1_Demos` (62 takes, preset commit) as
the comparator. **Bag selection was by message count, not by name** — each subject has
partial or aborted attempts on disk. The trap: **`D2_05_Demos` is NOT the D2_05
session** — it is the first attempt at the frozen α, 55 of 60 derivations refused, 6
commit events. The usable bag is `D2_05_Demos_2`. `bag_selection` provenance is in the
export's `corpus_manifest.json`; read it rather than pattern-matching folder names.

**Rig quality, so it is not re-litigated per analysis** (ranges are over the sessions
where each was scored — D2_02's QC row is largely blank and D2_05's frame-loss figure
was not recorded): commit accuracy at the mode switch **0.89–1.23 mm**; hold stillness
1.3–2.1 mm; frame loss **0.006–0.018 %**; arrival gaps 0.025–0.036 %; body labelling
**99.78–100 %**. The mocap sender stall that
dominated D1 is **fixed at source** — see invariant **D2-9**, which is a trap in the
opposite direction.

## D2-1 — Recording structure: the two bag types, and how a take is recovered

**Two bags per subject, and they are structurally different.** Getting the second one
wrong is the single most likely way to waste a week here.

### (a) The calibration bag — segmented by writer stop/start, keyed by ORDER

Unchanged from the D1 pilot in structure (six steps, writer stopped/started between
them, **identified by index-in-order** — calibration invariant 1 still binds), and now
recorded **once per subject alongside their demos**, so the calibration artifact is
**per-subject-per-session**. Two changes that matter:

- **They carry no `/commit_event`**, so the export's take-window filter empties them
  silently. They were exported in **`--full` mode**; a calibration read that returns
  nothing is this defect, not an empty bag.
- **Step 2 is now load-bearing, not a covariate of convenience.** The flat fist held at
  a comfortable bump height is the independent measurement that falsified α's
  functional form (D2-6). It is the *only* per-subject measurement of preferred contact
  height that does not come from the interaction itself, so it is the instrument that
  makes commit-height residual a covariate rather than an unknown.

### (b) The demo bag — ONE BAG PER SESSION, takes recovered by a label-pairing rule

**All 58 takes live in one `.db3`.** This differs from track C (gap-split) and from the
handover corpus (`read_rosbag.py` segmented on writer gaps, which a D2 session does not
have). Take boundaries come from `/commit_event`, **filtered**:

> An event counts as a take **only if a `/cell_label` was published since the previous
> event.** The arm publishes the label before it moves, so a real take is always
> label-then-event; a setup press (the contact-orientation latch needs gravity comp)
> fires an event with **no** label in front of it.

**Every bag has exactly one unpaired event** (59 events → 58 takes). This is not
defensive coding: keying off the raw event stream once reported commit accuracy at
**948 mm** against a true 0.24 mm, and hold stillness at 287 mm, because both were
measuring the operator hand-guiding the prop during the latch. Verified on the worst
case, `D2_02_Demos_3`: **72 labels, 70 derivations, 59 events → 58 takes.**

```
  take k  :=  [ commit_event_k , contact_k )          contact-EXCLUSIVE
  contact :=  closest approach, /t_ee tool point <-> Observed_Hand,
              windowed for impact ringing, WITH A POSITIVE FLOOR
```

**Ownership: the contact cut is applied CAPTURE-SIDE, at export.** The take window
arrives already cut, so this workspace's job is to **verify the offsets, not re-derive
them**. Re-derivation is legitimate only as a validation check — and if you run one,
the positive floor below is why a naive detector returns nothing.

**The positive floor is mandatory and is now measured per subject.** The EE↔hand
convergence residual is fixture geometry — the tool point sits **~47–54 mm below** the
hand marker by construction — so a zero-crossing detector never fires. Realized offsets:
**−48.4 / −53.4 / −54.0 / −51.9 / −48.0 mm** (D2_01…05). This is the same 52 mm
constant D1 measured; it is a fixture property, not registration error.

**Inter-take spacing is comfortable** (minimum 11.7 s, median 14.9–16.7 s), so there is
no risk of a take running into the next commit.

## D2-2 — The segment is `commit_event → contact` and it INCLUDES the hold

**Trimming to approach-onset → contact is the most dangerous available mistake.** At
deployment the model is queried the instant the arm arrives at commit, with the human
stationary and ~650 mm away. Without the hold in training that query is **off-support**
and the output is unconstrained — the **lunge**. The hold is where the model learns
*fist far and stationary ⇒ hold position*.

**Consequence for this workspace, and it is a decision to pre-register, not to make
casually:** the hold is also a dense stationary cluster that will dominate any
unweighted fit and deflate any pooled RMSE. **Cap or subsample it at model-fit time,
never at load time**, so the choice stays revisitable, and **report the subsampling
policy alongside every number it touches**. Fitting on raw frames and fitting on a
capped hold are different experiments.

**Post-contact is operator artifact.** The retreat is operator-driven backdrive and is
DMP-owned at deployment. Recorded (≥2 s) for contact-cut validation only — **never
train on it**.

## D2-3 — Field authority: which field wins

Every one of these has already produced a wrong number on the capture side. They are
silent failures.

| use | NOT this | this |
|---|---|---|
| **per-take primary key** | **`take_idx`** — not unique | **`segment_idx`** |
| back-off | `d` | **`d_realized`** — the reachability cap moves it |
| displacement | `delta_vec`, `delta_dir` | **`delta_vec_realized`**, else `delta_vec` |
| δ direction | `delta_dir` | **the vector** — the names were inverted until 2026-08-10 |
| take validity | label present | **`derivation_status == 'ok'`** *and* a paired commit event |
| commit pose | `/commit_event` (commanded) | **achieved FK**, median over the settle window |
| registration | re-solve it | **`L2.t_base_mocap_*`**, as published per take |
| latch state | `session_metadata.json` | **`/contact_ref`, `L6.source`** — the metadata is a bag-open snapshot and lies |
| **δ units** | metres, like every other position field | **MILLIMETRES** — `delta_vec` / `delta_vec_realized` alone. Treat them uniformly and the whole displacement ladder, the corpus's only coverage instrument, is 1000× off |
| **registration direction** | infer it from the field name | **FORWARD**: `p_base = R·p_mocap + t`. Verified numerically — carries `L2.p_robot_mocap` to the base origin within 2 µm and `L7.p_capped_mocap` to `out.t_goal_base_xyz` within 0.1 µm |

> **Both rows above were added 2026-08-13 (workspace, W1) and neither is in the export
> README.** The registration one is the dangerous one: applied **inverted** it leaves the
> fist and EE **1.47 m** apart at contact and **every other check still passes** — counts,
> labels, cell composition, travel distances, contact offsets. The only thing that caught
> it was reproducing the export's own `contact.sep_mm` from the loaded streams.
> **Standing rule: a loader gate needs one check that exercises the transform end to end
> against an independently-computed quantity.** Counts and labels are blind to geometry.

**`take_idx` IS NOT A UNIQUE KEY — this is a corpus fact, not a tool detail.**
`D2_02_Demos_3` records **take 58 three times** (segments 55, 56, 57), all `status: ok`,
all with genuine contact separations (64.1 / 55.8 / 65.8 mm). These are **three real
Z-cell bumps, not corruption** — re-arming re-records the *current* take because the
cursor only moves on `n`/`p`. Three consequences:

- **A join from takes to the manifest on `take_idx` fans out 3:1 on D2_02** and
  silently triple-counts a take in any per-take statistic.
- **Repeats are legitimate data and must not be de-duplicated.** Averaging or dropping
  them is a modelling choice, not a cleaning step — declare it either way.
- **Coverage arithmetic must use distinct conditions, not segment counts.** D2_02 is
  **58 segments / 56 conditions**, with two conditions (`up 100`, `left_up 99` — the
  vertical/oblique ladder) never recorded. The other four are 58/58/0.

**Amendments: take the chronologically LAST `/cell_label` for a `take_idx`, not the
highest `revision`.** `D2_01_Demos_Full` take 40 carries **two labels both at
`revision: 1`**; `D2_02_Demos_3` take 30 carries **eight** at revisions 0,0,0,1,1,2,2,3.
**Revision is not a discriminator; message order is.**

**SCHEMA DRIFT, and `schema:` does not announce it.** `delta_vec_realized` and
`delta_shrink_frac` exist **only in D2_03 and D2_04**, while every bag still reports
`schema: commit_derivation/1`. **Feature-detect the keys; do not trust the version
string.** The fallback is exact: the δ-shrink feature postdates D2_01/D2_02, so where
the key is absent no shrink happened and realized ≡ requested.

**Three denominators, and the interesting failures live in the gap.** Cap and remedy
fields are populated on the way *into* the remedy search, so a **refused** take carries
them too. Every statistic must declare whether it is over *attempts*, *recorded takes*
or *refusals*. D2_02: **70 attempts, 61 `ok`, 9 refusals, 58 takes recorded.** Refusals
emit no `/commit_event`, so the paired-event count is the honest take count.

## D2-4 — Frames: two bearings, and they are not the same

The trap that has now bitten five times in this project is a quantity measured at the
wrong point of the kinematic chain. The live instance:

- **`L2.u_horiz_mocap` is the robot→TORSO bearing.** It builds `R_derivation`, so it is
  the frame `delta_vec` is expressed in, and it is the **coverage-metric** frame.
- **The model frame's +X is the robot→FIST bearing**, measured post-hoc from achieved FK.

They differ by the fist's lateral offset — **+9.2° to +10.1°, measured across all five
subjects** (per-subject sd 0.4–1.3°; D2_01 specifically is +9.25°). *This file previously
said "about 7° on D2_01"; the measured value is ~9.4° and the tightness of the spread
confirms it is a structural lateral offset, not a per-take accident — workspace, W2.*
**Both are needed** to
reconcile a δ label against a commit-frame displacement, and **a consumer that assumes
one frame throughout will mis-attribute the entire lateral ladder** — which is the
corpus's only coverage instrument.

The model frame itself is **unchanged from D1 — changing it would be a method change,
not a detail**:

```
  origin    = commit pose, from ACHIEVED FK (median over the settle window),
              at the prop CONTACT FACE
  vertical  = meta['up_base']          # base +X is up; mocap +Z is up
  +X        = horizontal robot->FIST bearing
```

**Build any floor/origin construction in mocap coordinates and convert once.** A floor
plane constructed in base coordinates passes through the robot. `mocap_pose_to_base()`
is the single named conversion on the capture side; mirror that discipline here.

**Quaternions are `xyzw` (scalar-last) on every ROS topic.** The `intprim_py3` heritage
is scalar-first `wxyz`. Audit every conversion — this is track-C invariant 1 and it has
not stopped applying.

## D2-5 — Clocks: what is trustworthy, and the hard ceiling on timing claims

- **`/observed_skeleton` `header.stamp` is the reconstructed CAPTURE clock**, unwrapped
  from the sender's mod-256 frame counter. **Use it.** Bag receive time is *arrival*.
- **Never compute velocity on the arrival clock.** Sub-millisecond arrival intervals are
  the block-then-burst signature and yield **70 m/s for a 2.6 m/s hand** — a 13× error
  that looks plausible until plotted.
- **If median latency reads ~0, `header.stamp` IS arrival** and the capture clock was
  never reconstructed. Unrecoverable after the fact; the two look identical in-bag.
- **Robot topics' native stamps are on the FRI epoch**, ~429 million seconds from ROS
  time. `t_bag − t_native` on a robot stream is the **epoch gap, not latency**. Latency
  is only recoverable after alignment; post-alignment the residual is 0.9 ms.
- **mocap↔robot alignment is measured on ONE subject and it is over budget.** D2_05
  produced the corpus's only real strike (the *marked fist* struck the prop, start and
  end tap sets): **+26.6 ms, mocap late**, 5 taps, sd 2.3 ms, stable across 900 s.
  D2_01–D2_04 never produced a co-observed event — the discriminator is the hand's peak
  deceleration at the tap, 3–6× larger on D2_05 — so those four rest on an **affine fit
  to the bag's own timestamps, not an observed event**. On the robot side the fit is now
  confirmed rather than assumed (tap drift −8.809 µs/s vs the fit's −8.784, agreeing to
  0.02 ms).

> **HARD CEILING, and it constrains what can be claimed from this corpus: no
> cross-stream timing claim tighter than ~25 ms is supported.** The D1 contact-agreement
> gate (±3 frames = ±12.5 ms at 240 Hz) is **narrower than the measured offset and
> cannot be scored as written**. Operator lag, arrival `Δt` and any synchrony-style
> number inherit this and **must state it**. The offset is also not a pure clock term —
> it carries mocap pipeline latency and the physical lag between the contact face
> touching and the *wrist marker* decelerating through hand compliance, and 240 Hz
> quantisation alone floors it near 4 ms. **Do not "correct" for +26.6 ms as if it were
> a known constant**; report timing numbers with the ceiling attached.

## D2-6 — The commit rule as recorded, and the α finding that conditions every analysis

**As recorded, per take, from the live observed body:**

```
commit_contact_face = P_floor(Observed_Torso)      # stance, mocap coords
                    + α · head_height · up          # α FROZEN at 0.7128
                    − d · û_horiz(robot → person)   # back-off along the bearing
                    + δ_cell                        # crossed displacement factor
```

with `reach_offset` a **frozen constant (~282 mm)** that is *not* part of `d` but rides
with it through the cap. Commit **orientation** is not in the formula — it is a contact
attitude latched at session time, then **re-yawed about the vertical** to face the
derived bearing. **Feasibility is checked before every traverse**, and a reachability
cap walks remedies in a fixed order (increase back-off → shrink δ → clamp height); past
40 mm of total correction the take is **refused rather than recorded**, with cap flags
in-bag. Cap engaged on 0 / 0 / 1 / 3 / 2 takes across the five subjects. δ shrunk on
1 / 1 / 2 takes for D2_03 / D2_04 / D2_05; for **D2_01 and D2_02 the shrink feature did
not yet exist**, which is *not* the same as "shrunk on zero takes" — it is why
`delta_shrink_frac` is absent from those two bags and why the fallback in D2-3
(realized ≡ requested where the key is missing) is exact rather than an assumption.

**The finding, and it is the pilot's main result:**

> **SIGN CONVENTION CORRECTED 2026-08-13** (workspace, W7 — `kmp_development.md` §52).
> The table below previously mixed two conventions: four rows carried `own α − frozen α`
> while the D2_05 row carried its negation, and the magnitude was right in both cases.
> **The convention is now: POSITIVE = the commit sat ABOVE that subject's own preferred
> bump height**, so a positive residual means the subject had to reach up and **their
> accommodation share is inflated by construction** — which is the direction that matters
> for any split analysis. All five rows below follow it.

| subject | head height | own α (calibration step 2) | residual vs frozen α<br>(+ = commit ABOVE preference) | residual vs the rule<br>actually recorded |
|---|---|---|---|---|
| D2_04 | 1.5228 m | 0.7107 | **+3.2 mm** | +3.2 mm |
| D2_03 | 1.5874 m | 0.7211 | **−13.2 mm** | −13.2 mm |
| D2_01 | 1.5946 m | 0.7320 | **−30.6 mm** | −30.6 mm |
| D2_02 | 1.6901 m | 0.6829 | **+50.5 mm** | +50.5 mm |
| D2_05 | 1.7789 m | 0.6128 | **+177.9 mm** | **+37.5 mm** |

**The last column is why D2_05 is not an outlier under its own rule.** On the constant
height it was actually recorded at (1.1277 m, α_equiv 0.6339) its residual is **+37.5 mm**,
in family with D2_02's +50.5. The re-record worked; the frozen ratio was the problem.

**Preferred bump height is essentially uncorrelated with stature** — r = **−0.081**
across a 256 mm span. D2_04 (1.5228 m) holds step 2 at 1.1310 m; D2_05 (1.7789 m) holds
it at 1.1372 m. **254 mm of stature, 7 mm of preference.** A ratio through the origin
over-scales badly at the tall end; a **constant commit height fits 2.4× better**
(RMS 34.7 mm vs 84.0 mm). At n = 4 the pooled α looked like a vindication of the freeze
(0.7117 vs 0.7128); **D2_05 inverted the picture**, refusing 55 of 60 takes at the
frozen ratio and forcing the retake at a constant height (1.1277 m, α_equiv 0.6339)
derived from the *other four* subjects — so it consumes nothing about D2_05 and
**zero-enrollment holds**.

> **THIS IS A MODELLING PROBLEM, NOT A CAPTURE FOOTNOTE.** A mis-placed commit does not
> present as a failed bump. **It converts silently into the human doing all the
> accommodating** — which is precisely the quantity this corpus exists to measure. Any
> subject whose commit sat high has an **inflated human accommodation share**. Two
> consequences that bind every analysis in this workspace:
>
> 1. **`commit_height_residual` (own α × head height − frozen-rule height) is a
>    per-subject covariate and must be carried into every accommodation, split or
>    reactivity analysis.** It is known for all five subjects from the table above. This
>    is not an exclusion flag for D2_05; D2_02 sat ~50 mm high and D2_01 ~31 mm low, and
>    both are inside the "clean" four.
> 2. **D2_05 is on a different commit rule and must be excluded or conditioned on** in
>    anything that treats commit placement as a corpus constant. It is not a bad
>    session — its contact offset (−48.0 mm) is the *smallest deviation in the corpus*
>    and its seed residual fell from 19.1° to 10.9° with no seed change, which is
>    independent support that the constant-height rule placed that offer well.
>
> **α is not retuned per subject, and must never be.** Per-subject fitting is the
> forbidden enrollment path and it makes the cross-subject claim circular. The re-freeze
> is a question of **functional form** (affine, or constant) decided once, externally,
> on the capture side — **not something this workspace fixes by rescaling the data.**

## D2-7 — The design matrix, and the confounds to carry in rather than discover

Per take, from `/cell_label` joined to `/commit_derivation`:

| field | role |
|---|---|
| `subject`, `donning_id` | **LOSO fold key** |
| `segment_idx` | primary key |
| `realized_order_idx` | session order — drift checks. **`take_idx` is the manifest index and is NOT monotonic in time** |
| `cell` (S/X/N/H/P/Z) | factor label, **not a session block** — cells are interleaved by design, with a recorded seed |
| `d_realized` | primary model-input axis, {100…240} mm |
| `delta_vec_realized` | commit displacement — **accommodation instrument and coverage instrument** |
| `speed_cue` | slow / natural / fast — the velocity channel |
| `start_elevation`, `start_radius` | posture (`low`/`far` = arm at side, nominal; `mid`/`near` = chest) |
| `hesitation{flag, cue_point}` | the hold/go test |
| `standoff_level` | stance probe — **the standoff-cancellation test** |
| `seed`, `droppable_rank` | provenance |

**Cells as recorded:** S (start-posture backbone, 2 postures × 3 speeds × 2) 12 ·
X-lat (6 signed δ levels × 2 — *the bearing instrument*) 12 · X-vert/X-obl 8 ·
N (near-field density, 5 `d` levels × 2, speed held natural) 10 · H (hesitation) 6 ·
P (stance probe) 6 · Z (δ = 0 reference, distributed at order 0/17/37/57) 4 = **58**.
Two rules make LOSO interpretable: **every factor level appears within every subject**,
and combinations are balanced **across** the corpus rather than within a subject.

**One exception, and it must be carried into fold construction.** D2_02 never recorded
`up 100` or `left_up 99`, so **the vertical/oblique ladder is not level-complete within
that subject** and any X-vert/X-obl statistic computed per subject is unbalanced on that
fold. The **lateral ladder — the corpus's actual coverage instrument — is unaffected**,
which is fortunate rather than designed. Assert level-completeness per fold at load time
rather than assuming it; the corpus-level rule held for four subjects out of five.

**Five confounds. Carry them; do not rediscover them.**

1. **Azimuth is confounded with δ.** Lateral δ is *both* the accommodation perturbation
   and the coverage instrument that replaced the retired azimuth stands. **"The map
   degrades at wide bearing" and "the map degrades under large displacement" are no
   longer separable.** Accepted deliberately, because the cued grid measurably did not
   work. Measured transfer: `azimuth = −0.133·δ_y − 8.3`, 18 % steeper than predicted and
   asymmetric. **The strongest number is the δ = 0 control: ten takes at sd 1.7°**, which
   reproduces D1's thin tube exactly — so essentially *all* realized bearing spread is
   robot-generated. That is the claim the whole redesign rests on and it held.
2. **Cell N holds speed at `natural` on purpose.** Balancing speed across its 10 takes
   would confound it with `d`. **N is the clean `d`-response estimate; S and H carry the
   speed span.** Do not pool them into one "speed effect".
3. **`d` and δ are independent regressors on this corpus.** `δ_x = 0.0 mm` on every
   subject, so the along-bearing collinearity that affects pre-2026-08-10 bags is
   **absent from the whole scoring corpus** — no workaround needed. `reach_offset`
   (~282 mm) is a frozen constant and is **not** part of `d`.
4. **Start location is still a tube.** δ moves the *offer*, not where the hand begins,
   so **D1's start-location finding has no instrument in D2.** The input space is
   expanded on the offer side only. Any claim about robustness to *where the human
   starts* is out of reach on this corpus — say so rather than inferring it from the
   bearing spread.
5. **Z (δ = 0) is the reference every gate scores against**, anchored at order
   0/17/37/57 — distributed, not clustered, so it doubles as the within-session drift
   check that D1 could not run.

## D2-8 — Known defects the consumer must handle

| defect | consequence | handling |
|---|---|---|
| **Operator lag 240–270 ms** | in a stateless map this is a **spatial bias, not a timing error**: the map **under-leads**, scaling with speed and decaying as both parties slow | the terminal region that sets contact placement is nearly unbiased; the bias lives mid-approach. **Time-shift correction runs only as an ablation, never as the default** — shifting manufactures anticipation that was never demonstrated, and D1 already proved `pad` fabricates a plateau |
| Low peak correlation on a take | the lag estimate is meaningless | D2_03 median r = 0.763, min 0.322. **A low r means the two speed profiles do not resemble each other — read that take's lag as meaningless, not as fast** |
| Hunting / multi-valued correspondence | the kernel averages distinct modes to mush | monotonicity exclusion is the main quality filter; **budget ≤ 20 %** and report it per cell |
| D2_02's 9 refusals | 2 conditions lost outright | frozen α placed that subject's commit ~50 mm high; the δ-shrink landed afterwards and D2_03 lost none |
| No `/t_hand` in D2 bags | mocap only | the deployment-domain tracker is a separate future question; **D2 is a Vicon corpus** |
| `body` is `<U14` **str**, not bytes | a filter that matches nothing rather than raising — reads downstream as *"the fist never moves"* | the consumer README documented this wrongly once; **assert non-empty after every body filter** |

**F/T is recorded but is NOT a contact signal.** The operator's grip contaminates the
wrench during kinesthetic capture. It is there so the contact-agreement gate becomes
scoreable offline and as the comparison you will want when F/T becomes the *deployment*
contact detector. **The contact cut stays mocap-based and offline**, and the detector —
tuned on two *compliant* human fists — must stay validated against visual inspection now
that it faces a rigid prop.

## D2-9 — Hard invariants for D2 modelling (do not change without flagging)

1. **`segment_idx` is the primary key.** Any per-take join, statistic or fold assignment
   goes through it. Assert `n_segments`, `n_conditions`, `repeated_take_idx` and
   `missing_take_idx` per subject on load and fail loudly on a mismatch.
2. **The training segment is `commit_event → contact`, contact-exclusive, and it
   INCLUDES the hold.** Export-time frames are all frames; **hold subsampling is a
   fit-time decision that must be declared with every number**.
3. **The contact cut is inherited from the export, not re-derived here.** Verify the
   per-subject offsets (−48.0 → −54.0 mm) on load and fail loudly on a mismatch. Any
   re-derivation is a validation check only and **must use a positive floor** — a
   zero-crossing detector never fires, because the fixture puts the tool point ~47–54 mm
   below the hand marker by construction.
4. **The model frame is commit-relative from ACHIEVED FK**, contact face, `+X` =
   robot→fist bearing, vertical from `up_base`. **The derivation frame (robot→torso,
   ~7° away) is the coverage-metric frame and is not interchangeable with it.**
5. **Capture clock only.** Never derive velocity on arrival time. State the ~25 ms
   cross-stream ceiling on any timing number.
6. **`commit_height_residual` is a mandatory covariate** on any accommodation,
   reactivity or split analysis; **D2_05 is excluded or conditioned on** wherever commit
   placement is treated as constant.
7. **Zero per-user enrollment is invariant.** `functional_reach_mean`, the arm-length
   calibration and the shoulder/elbow fits are **offline covariates for attribution and
   recruitment spanning only**. **The body reaches the model through exactly one
   channel — the observed fist trajectory in the commit frame.** A per-subject
   calibration file is not licence for per-user correction; that is the forbidden
   enrollment path wearing a new name.
8. **Scalar-last `xyzw` quaternions** on every D2 topic; convert before any
   `pose_helper.py` / `process.py` reuse; the near-π `rotvec_canonical` fix is
   **mandatory** on any Vicon orientation stream.
9. **Do NOT apply `stall_aware_velocity` to D2 by default.** It is a **D1-legacy
   repair** for a sender defect that is **fixed at source** — D2 frame loss is
   0.006–0.018 % against D1's every-take stall. Applying a repair to a clean stream is
   an unpriced smoother on the channel that carries the timing claim. **Check the `dt`
   distribution first and record what you found**; if it is clean, take the raw
   derivative and say so.
   **SETTLED 2026-08-13 (workspace, W1): the stream is clean — `dt` median 4.167 ms with
   ONE frame above 20 ms across all 290 segments.** The raw derivative is taken and the
   repair is not applied. `experiments/dataset_d2.py` records `n_stall` per take so this
   stays checkable rather than remembered.
10. **No resampling, no zero-order hold, no reframing decisions inherited from the
    export.** The export is deliberately thin. Reframing, onset detection, hold
    subsampling, smoothing and featurization are **this workspace's decisions**, made
    here, versioned here, and revisitable here.
11. **Never train on post-contact.** It is operator-driven retreat and is DMP-owned at
    deployment.
12. **D1 stays loadable and comparable.** `/t_ee` is the prop **contact face**, not the
    flange, on both corpora — which is the one thing that makes a D1↔D2 delta meaningful
    at all. **Two `h_tool` values exist and BOTH are correct — do not "reconcile" them
    by picking one.** `h_tool 0.1865` belongs to the **registration tool**, a separate
    fixture used only for the Vicon→base solve; `h_tool 0.378` is the **interaction
    prop**, and it is the one on the arm for every D1 and D2 demonstration and therefore
    the one behind `/t_ee` in both corpora. The D1↔D2 comparison is sound *because* both
    demo corpora ran the same prop. **The failure mode is applying the registration
    constant to demo FK or vice versa — a silent 191 mm offset**, which is exactly the
    class of error this project keeps finding. Assert which fixture a number came from
    at every boundary, and **keep using the same prop for KMP development and
    deployment** — a prop change re-defines the contact face and invalidates the
    measured contact offsets in D2-1.

---

# FORMER CURRENT FOCUS (2026-08-13) — the W1–W7 work plan

> **SUPERSEDED 2026-08-14 — W1–W7 ARE COMPLETE and all offline work is closed.** The status
> language in this section ("nothing has been fitted", "the whole of the live work is here")
> is **historical**. Read it for the **work-order specifications and the gates each was built
> against**, not as a task list. Results: `kmp_development.md` §45–§79; **quote §72**.

**The job is now narrow and it is the one the whole project has been building toward:
fit a reactive KMP on D2 and evaluate it leave-one-subject-out.** Everything upstream —
the seam, the frame, the input spec, the capture design — is settled and recorded. What
is not settled is whether the map earns its place on a corpus where the controlled side
finally has genuine variance and five different bodies are in the training set.

**Read in this order:** the STATUS block at the top → **D2 CORPUS — AS RECORDED** (the
loader is written against it) → this section. The **FORMER CURRENT FOCUS (2026-08-04)**
below is retained for the D1 results and the metric design; four of its work orders are
still live and are carried forward explicitly in W4–W6 here.

## THE ZERO-CORRECTION HAZARD — pre-empt this before fitting anything

**The fist travels 594–657 mm; the EE travels 100–117 mm.** The output is a bounded
correction on an arm that starts at commit and ends at contact, and **the hold is
inside the training segment by design** (D2-2). Three things follow, and they are one
problem:

- **"Stay at commit" (zero correction) is a strong baseline by construction.** It is
  right for the majority of frames and approximately right for many takes.
- **Pooled RMSE is dominated by the hold** and will look excellent for reasons that have
  nothing to do with the model.
- **This is the structural mirror of track C's mean-locked controlled side**, arriving
  from the opposite direction. Track C's failure was *output does not vary with input*
  because the controlled agent was pinned; D2's exposure is *output barely needs to vary*
  because the correction is small. Same emptiness, different mechanism.

**It is not a defect in the corpus** — the correction is genuinely small because the
derived commit does most of the placement work, which is the architecture working as
designed. **It is a defect in any evaluation that does not pre-empt it.** Four rules,
frozen before the first fit:

1. **`hold` (stay at commit) is a mandatory baseline in every table**, alongside `dist`
   (distance-keyed lookup) and `sched`. A margin over naive-mean measures nothing here.
2. **Every headline number is reported on the approach window**, with `frac_err` (error
   ÷ demonstrated displacement) as the companion that is immune to hold dilution. On D1
   the whole-segment 11.3 mm and the approach-window 23.0 mm were the same model;
   quoting the first was the error the whole Tier-0 exercise had to correct.
3. **The hold-subsampling policy is declared and held fixed** across every comparator.
4. **Pre-register that absolute RMSE will be SMALL, and that small is not success.**
   D1's band and track C's 21–57 mm are not the reference — the denominator changed
   again, in the opposite direction from the D2 prediction this file made in July.
   **The question is not "is the error small"; it is "does the output vary with the
   input in a way `hold` and `dist` cannot reproduce."**
5. **ARRIVAL AGAINST THE OBSERVED FIST IS MANDATORY ALONGSIDE RMSE** *(added 2026-08-13,
   workspace W4 — the hazard has a sharper form than this section anticipated).* `hold`
   is not merely a strong baseline: scored against the actual meeting event it **never
   arrives on 99.6 % of takes** and leaves a **70.8 mm** residual, while looking merely
   mediocre on RMSE and *better than `const` and `sched`* whole-segment. **A model that
   holds forever scores respectably on a segment that is 69–80 % hold and never meets
   anyone.** RMSE structurally cannot see this; arrival can.

> **AND: the high hold fraction is PROTOCOL, not dilution** *(workspace, W4)*. The robot
> holds stationary until the human is approaching — measured at **346–594 ms** past OA
> onset, launching at **279–415 mm** separation, i.e. a distance-keyed launch. So `hold`
> being a strong *RMSE* baseline is a design consequence, not a corpus defect, and the
> model's job is **hold, then launch at the right moment**. Early is a lunge; late is an
> empty meeting; neither is visible in RMSE.
>
> **Three incompatible "hold fractions" exist — always state which is meant:**
> fist-speed **0.33–0.63**, closing-speed **0.51–0.70**, and true-EE-displacement
> **0.69–0.80** (the one the scoring windows use, and the correct one for scoring the
> output, because the output *is* the CA's motion). `features_d2.onsets` returns the
> CA/OA split explicitly.

## Work orders, in order. Do not reorder W1–W3.

> **ALL SEVEN ARE COMPLETE (2026-08-13, workspace).** Every gate below was cleared; the
> results are in `kmp_development.md` §45–§79 and the consolidated table is **§72**
> (§55 is superseded — see the STATUS block). The three
> follow-ups they generated are resolved in §57–§59 (see AGENDA UPDATE above). **The table
> below is retained as the specification each work order was built against** — read it for
> the gates, not as a task list.

| # | Work order | Gate to clear before moving on |
|---|---|---|
| **W1** | **Loader** — `experiments/dataset_d2.py`, a **sibling** of `dataset_fistbump.py` (do not edit that file). Reads the **export**, not bags. Enforces the segmentation contract (D2-1), field authority (D2-3), schema feature-detection and label-by-message-order; **verifies** the inherited contact cut against the per-subject offsets rather than re-deriving it. Emits a per-take manifest with every field tagged in-bag / derived / operator-reported. | **Round-trip physics reproduces the known numbers**: fist travel 594–657 mm vs EE 100–117 mm per subject; contact offsets −48.4/−53.4/−54.0/−51.9/−48.0; D2_02 resolves to **58 segments / 56 conditions** with takes 26 and 30 absent and take 58 present three times. If any of these disagree, **the loader is wrong, not the corpus.** |
| **W2** | **Frame + featurizer** — commit-relative from achieved FK (D2-4); input `[separation vector, closing speed]`; output correction (position + orientation) relative to commit. **Check the `dt` distribution before choosing a derivative** (D2-9 #9). Reconcile the two bearings explicitly and assert the ~7° relationship rather than assuming one frame. | **Standoff cancellation is testable here and is the first real result available.** D1's preset commit left **141.5 mm of correction change per 231 mm of stance shift**, against within-level scatter of 24.7–37.0 mm. Score the P cell in commit-relative coordinates and report the residual dependence. **This is the derived commit's central falsifiable prediction and it has never been tested.** Do it before fitting anything. **Power caveat, stated up front:** P is 6 takes per subject (2 standoffs × 2 reps + 2 nominal), 30 corpus-wide — thin, but **stratified within every subject and interleaved**, unlike D1's contiguous 7-take block F. Expect a direction and an interval, not a tight coefficient, and say which you got. |
| **W3** | **Baselines before the KMP** — `hold`, `dist` (1-D table on separation), `sched`, on the frozen metric set, within-subject first. | A baseline table nobody can dispute. **When a trivial baseline wins one metric and loses the rest, suspect the baseline** — that rule was earned on D1's `sched` and `geom` and it will fire again here. |
| **W4** | **Arrival metric against the OBSERVED FIST** (carried forward from Tier 1.2 — full spec in the FORMER CURRENT FOCUS section, and now *implementable*: the contact-surface offset is measured per subject rather than inferred). Signed `Δt`, perpendicular spatial miss, never-arrives flag rate. | **State the ~25 ms cross-stream ceiling (D2-5) on every timing number**, and quote the per-subject contact-offset dispersion as the metric's noise floor. The old 90 %-of-own-final-value synchrony is **retired**: it is self-referential and *improved* off-support on D1. |
| **W5** | **First KMP fit, within-subject**, one subject, against W3's baselines. | The reactivity question in its D2 form: **does the map beat `hold` and `dist` on the approach window and on arrival**, with both §23 confound guards where any "does X explain Y" claim is made. |
| **W6** | **LOSO across 5 subjects**, with the distance-to-support shape test and eq.26 covariance. **Meaningful for the first time in the project.** | Gate for an off-support fold is **covariance honesty and smooth degradation with distance**, reported as a magnitude, not a pass/fail. D1 earned this against volume-matched controls (covariance ×8123 while error rose ~2×); check it holds across *bodies* rather than across blocks. |
| **W7** | **Accommodation split per subject**, conditioned on `commit_height_residual` (D2-6) and regressed on `functional_reach_mean`. | This is plausibly **D2's headline result**. It is also the analysis most exposed to the α finding: **a subject whose commit sat high has an inflated human share by construction.** Carrying the covariate is what separates a result from an artifact. |

**Two ablations that ride along, not ahead.** ⚠ **BOTH HAVE SINCE RUN (2026-08-14) and both
returned negatives — read the specifications below, not the status language:**
**(1) the H-cell input ablation FAILS its frozen ≤ 0.5 bar** (demo ratio 0.592 against a
calibrated null of 1.060; the genuine sustained hesitations show no differentiation at all; the
metric is degenerate for any separation-only model — `dist` "passes" at 0.033), §63.
**(2) the rate ablation COLLAPSES** — the closing-speed arrival advantage goes +13.7 → **−0.9
points** at 26 Hz, reproducing D1's inversion across five bodies, §62. Scoped by the **§67
decision to deploy live on Vicon**.


- **Input ablation `[sep]` vs `[sep, closing speed]`**, scored **on the H cell
  specifically**. D1 could not test hold/go because the operator never demonstrated it;
  D2's operator was instructed to stop when the fist stops. **Score it twice** —
  in-training (can the map represent hold/go at all? metric = EE speed during hesitation
  ÷ EE speed at matched separation on non-hesitation takes; **1.0 = no differentiation,
  pass at ≤ 0.5**) and held-out. Only the second was run on D1 and it was uninterpretable
  because the first was never true.
- **Rate ablation at 26 Hz / 50 ms** (carried forward from Tier 1.1; **RUN 2026-08-14 — it
  COLLAPSES**, §62). On D1 the velocity advantage **inverted** under degradation (−27 ms
  against +133 ms clean) and **the lookup was never scored at the degraded rate** — the
  head-to-head that decides whether the timing contribution is a Vicon-only claim.
  **D2 is a Vicon corpus** (D2-8), so this stays a simulated bound, not a measurement.

## AGENDA UPDATE (2026-08-13, workspace) — W1–W7 done; the three follow-ups resolved

Full record: `kmp_development.md` §57–§59. **Recommended deployment configuration:
`[sep, closing speed]` + a closing-speed gate at 0.05–0.10 m/s, hold subsampled at fit
time, `n_ref` left at 120.**

**1. Hold-phase creep — FIXED, at zero cost.** The fitted map drifts **1–11 mm through the
hold** where the demonstration holds within 1.2–2.7 mm. Invisible to every RMSE number.
**Gate the output on the INPUT closing speed** (0.05–0.10 m/s): creep → 0, launch timing
*improves* (−67 → −33 ms, |err| 108 → 83 ms), and approach RMSE, pos@contact,
never-arrives and min-gap are unchanged to the digit. It reads only causal input, so it is
a deployment **state machine**, not an output filter, and cannot be fooled by the bias it
suppresses. One stated cost: late launches rise 29 % → ~33 %, and late is the worse
direction.

> **An output deadband is the WRONG fix, and one row of that table is a trap.** Soft
> thresholding shifts launches from early to **late** (29 % → 53–83 % of takes) and degrades
> pos@contact to 30–38 mm. A **hard deadband at 10 mm looks free on every column** — but only
> because the deadband threshold *equals the launch-detection threshold*, so the metric is
> blind to it **by construction**. Its real cost is a **10 mm step command** on a compliant
> arm, which is the opposite of the fluidity this seam exists to buy. Do not adopt it on the
> strength of that row.

**2. `n_ref` — NO ACTION.** Flat on the full five-fold LOSO: approach RMSE moves **0.3 mm**
across a 4× range, pos@contact 0.2 mm, never-arrives non-monotonic inside its own noise.
**The ~7-point figure reported earlier was a single control fold and does not replicate.**
`n_ref` stays at 120; no method change, no D1 re-issue. *Lesson, and it is general: a
caveat established in one analysis has to be applied to the speculations in that same
analysis — the `n_ref` hypothesis was generated from `never_arrives`, the statistic that
same section had just shown to be unusable across folds.*

**3. Positional task tolerance — PROTOCOL WRITTEN, ready to schedule.**
`notes/POSITIONAL_TOLERANCE_PROTOCOL.md`. **Still the top blocker, and nothing offline can
substitute for it.** One design change from the spec in this file: **30 mm is added to both
axes**, because the 0/20/40/60/80 grid predates knowing the residuals and the decision that
now matters is between **26 mm (KMP)** and **34 mm (`dist`)** — a 20 mm step cannot resolve
it. The protocol names the uncomfortable outcome explicitly: **if `dist`'s 34 mm is also
inside tolerance, the spatial margin buys nothing perceptible and the whole case for the
KMP rests on timing.** That is a real possible result and the study is powered for it.

## NEXT SESSION QUEUE (written 2026-08-13) — **CLOSED 2026-08-14**

> ## THE QUEUE IS CLOSED (2026-08-14). Items 1–4 RAN; item 5 is BLOCKED AT THE EXPORT.
>
> **Nothing in this table is outstanding analysis.** Retained for the specifications each item
> was built against. Outcomes — full record `kmp_development.md` §61–§73:
>
> | # | Outcome |
> |---|---|
> | 1 | **DONE — negative** (§61). Orientation is a stereotyped profile; the map adds ~0.3° on 3.4°. |
> | 2 | **DONE — FAILS the frozen ≤0.5 bar** (§63). Demo ratio **0.592** against a calibrated null of **1.060**: real differentiation, better than D1's ~1.0, short of the bar. The *genuine* sustained hesitations (≥250 ms) show **none at all**. The metric is also **degenerate as a model comparator** — `dist` "passes" at 0.033 by construction. Only **11 of 30** takes carry an instrument, because under CA-led capture a pause before launch is absorbed by the hold already in progress. |
> | 3 | **DONE** (§64). Assembled from frozen artifacts. The within-corpus margin over `dist` is **preserved and slightly larger** on D2 (frac_err +0.111 → +0.166). Nothing is identified — every confound moves together. |
> | 4 | **DONE — the closing-speed arrival advantage COLLAPSES** at 26 Hz (+13.7 → −0.9 points, §62). Placement untouched. Scoped by the **§67 Vicon decision**. |
> | 5 | **BLOCKED AT THE EXPORT, not built** (§65). The six-step structure is absent — **1 writer gap per bag, not 5**, and still-episode counts range 5–11, so no fallback segmentation has ground truth. Building one would manufacture `functional_reach_mean` for W7's regression. **Fix is capture-side**: re-export preserving writer segments, or ship `calibration_manifest.json`. |
>
> **Four follow-ups then closed the estimator question** (§68–§72): `dist` audited as
> near-optimal for its class; a k-NN regressor matches or beats the KMP on accuracy and arrival;
> the KMP wins **command smoothness** (3–6×) and **calibrated uncertainty** (79.7 % detection at
> 10 % false alarms). **The corpus-fatigue budget on D2 is now genuinely spent.**
>
> **One hardware check is outstanding and it is the only thing that could invalidate a live
> session:** the KMP's commanded correction is **×4.3 the demonstration's RMS jerk** (§71) —
> best of every arm tested, but not proven executable. Check it in the first hour on the arm.

Full statement `kmp_development.md` **§60**; workspace-local copy `notes/d2/OPEN_ITEMS.md`.
**Items 1–2 are gaps in W1–W7, not new work** — both are pre-registered *in this file* and were
simply not executed, so neither needs a fresh threshold freeze. **Items 3–5 are beyond the seven
declared work orders, so the corpus-fatigue rule binds**: freeze thresholds into the output JSON
before running, or the result does not get quoted.

| # | Item | Est. | Status |
|---|---|---|---|
| **1** | ~~The ORIENTATION half of the output has never been scored.~~ **DONE 2026-08-13 — NEGATIVE RESULT, `kmp_development.md` §61.** The channel is real but tiny (demonstrated **2.7–4.2° at contact**) and **dominated by a stereotyped profile**: KMP 2.20° vs `dist` 2.38°, `const` 3.00°, `hold` 3.45°, and a leakage-flagged **no-input** time profile lands within **0.15°** of the learned map. Margin over the best legitimate baseline ≈ **0.3° on a 3.4° correction (~8 %)**. Frozen bar met pooled (0.669 ≤ 0.7) but **2 of 5 folds fail** — recorded as *bar met, substantively marginal*, the §58 intermediate bucket. **Nothing in §55's position numbers changes** (though §55 itself is superseded by §72, and the *timing* half of "position + timing" did not survive §62). Two side results: **no orientation creep** (§57's gate covers this channel unmodified), and carrying orientation costs position **25.6 → 26.4 mm** at contact, inside the identity band. **Parked, not claimed:** within-subject R² on *assigned* `[δ, d]` reaches **0.72** on the axis about the approach direction — task content the frozen input spec does not extract — but heterogeneous (0.15–0.72), δ/bearing confounded by design, and ~half the correction is a per-subject constant. | done | was pre-registered |
| **2** | **DONE 2026-08-14 — FAILS the frozen bar (§63).** ~~The input ablation was never scored on the H CELL.~~ W5 scored it pooled. The two-part test specified in the HESITATIONS section — *in-training* (EE speed during hesitation ÷ EE speed at matched separation, **pass ≤ 0.5**) and *held-out* — has only ever had its second half run, on D1, where it was void because the first was never true. **D2 is the first corpus where the first half is answerable**, and it is the sharpest remaining test of the velocity channel. 30 takes. | ~45–75 min | pre-registered, threshold frozen |
| **3** | **DONE 2026-08-14 (§64) — margin over `dist` preserved and slightly larger on D2; nothing identified.** ~~D1 ↔ D2 delta, model side, never computed.~~ **Hazard: the label dialect** — D1 emits its label 12–62 µs *after* the commit event, D2 7.5 s *before*, so the D2 pairing rule silently drops a D1 take. | ~60–90 min | freeze first |
| **4** | **DONE 2026-08-14 (§62) — the closing-speed arrival advantage COLLAPSES (+13.7 → −0.9 pts).** ~~26 Hz / 50 ms rate ablation, still decision-gating.~~ **D2 is a Vicon corpus, so this is a simulated bound, not a measurement.** If the closing-speed channel collapses at deployment rate, the arrival result is a **Vicon-only claim** and the contribution rests on placement + covariance honesty instead. | ~45–60 min | freeze first |
| **5** | **BLOCKED AT THE EXPORT 2026-08-14 (§65) — not built, deliberately: 1 writer gap per bag, not 5.** ~~Calibration-export reader (C0/C1/C2 on the five D2 calibration bags).~~ Blocks W7's `functional_reach_mean` regression and the independent α evidence. `dataset_calibration.py` reads **bags**; D2 ships **exports**, and the calibration exports carry no `/commit_event` (exported `--full`) so the take-window filter empties them silently. **Head height must NOT be substituted** — reach shape is orthogonal to stature (§22), so the proxy would manufacture a null. | ~2–3 hrs | freeze first |

**ALL FIVE ARE CLOSED (items 1–4 ran; item 5 is blocked capture-side).** The two negatives
compound and are worth reading together: item 1 found the orientation channel to be a
**stereotyped profile** carrying little learned content, which made item 2 — the H-cell hold/go
test — **the last pre-registered probe of reactive content beyond position and timing**. Item 2
then **failed its frozen bar**. That is why the KMP's case rests on **smoothness and calibrated
uncertainty** (§70, §71, §75) rather than on any further reactive channel, and why §76's value
ordering puts the estimator's own contribution at rank 3.

**Capture tasks, not analysis tasks — they do not belong in this queue:** positional task
tolerance (top blocker, protocol written); **facing/yaw cancellation, for which no instrument
exists in D2 at all**; subjects 6–10; and α's re-freeze, which is a capture-side decision about
functional form that this workspace reports and does not patch.

## What the corpus can and cannot establish

**Can — and this is what it exists for:** whether standoff cancels under a derived
commit (W2, the 141.5 mm prediction); whether a reactive map generalizes **across
bodies** rather than across blocks; whether the correction the model produces varies
with the input in a way `hold` and `dist` cannot reproduce; whether hold/go is
demonstrable and learnable now that it was deliberately demonstrated; how error and
covariance behave as a query leaves support, measured across five real bodies.

**Cannot — and must not be written as establishing:** robustness to **where the human
starts** (start location is still a tube, D2-7 #4); **bearing effects separable from
displacement effects** (confounded by design, D2-7 #1); any **deployment-tolerability**
claim (positional task tolerance is *still unmeasured* — so D2's gates must be stated
as **margins over baselines, not absolute millimetres**, and that is the honest form
until the tolerance study is run); anything about the **deployment sensor** (Vicon
corpus); **contact-agreement timing at ±3 frames** (the gate is narrower than the
measured clock offset, D2-5); and **cross-subject anything at n = 5 with confidence** —
five is where LOSO becomes possible, eight to ten is where it becomes a claim.

## What carries forward unchanged from 2026-08-04

- **The arrival metric redefinition** (Tier 1.2 → W4) and its three scope conditions:
  the counterfactual is coupled (an upper bound under a frozen partner, not a
  simulation); it does not price the operator lag; and it will produce **larger, less
  flattering numbers than synchrony did** — frozen as an expectation before re-scoring.
- **The rate-conditional caveat** on every timing claim (Tier 1.1 → the rate ablation).
- **Positional task tolerance is a PREREQUISITE**, not an orthogonal extra. No robot, no
  KMP, ~1 day, ≥8 participants, graded 0/2/4/6/8 cm lateral + vertical offsets with
  participant-reported success/awkwardness. **Until it exists, no D2 threshold can be
  pre-registered in absolute units.**
- **Every standing rule in "Standing rules added by the D1 analysis"** — state the frame
  before regressing two quantities; draw null controls from the window the statistic
  lives in; never index a timing baseline on the test episode's own duration; state
  whether a regressor was assigned or chosen; a negative control that passes is not a
  capability demonstration; a repaired channel must be priced before a claim is built
  on it.
- **The §23 confound-guard rule**: any "does X explain Y" claim needs **both** a
  de-tautologized (relative) target **and** within-subject blocking. Inadmissible
  without both, on any corpus.

## Corpus-fatigue warning, and it now has teeth

D2 is 290 segments and it is the corpus every remaining claim in this project will be
built on. **The multiple-comparisons budget that was declared spent on track C, and
then spent again on D1, is the same budget.** W1–W7 is seven work orders and should
stay seven. **Anything beyond them is pre-registered before it is run**, with
thresholds frozen in the output JSON, or it does not get quoted.

---

# FORMER CURRENT FOCUS (2026-08-04) — the D1 results, the metric design, and the D2 that was PLANNED

> **SUPERSEDED 2026-08-13 as a work plan; RETAINED as the D1 record and the metric
> design.** D2 is recorded — see **CURRENT FOCUS (2026-08-13)**. Read this section for
> three things and nothing else: **(a) what D1 established and at what strength** (it is
> the comparator and the numbers are canonical), **(b) the ARRIVAL METRIC spec**, which
> is carried forward verbatim as work order W4 and is now *implementable* because the
> contact-surface offset is measured per subject, and **(c) the standing rules**, which
> all still bind.
>
> **What in this section is now WRONG about D2, stated plainly so it is not re-inherited:**
>
> - **The COMMIT POSE section specifies a rule that was not recorded.** The
>   `M = O + R_yaw·[γ·L, 0, β·h]` meeting-point/back-off decomposition, with `γ` on
>   measured `functional_reach_mean`, **was not implemented**. The realized rule is
>   `α · head_height` with α frozen at 0.7128 plus a frozen `reach_offset` constant and
>   the stratified back-off `d` — see **D2-6**. `functional_reach_mean` never entered the
>   commit rule and remains a pure offline covariate.
> - **`β` on head height is falsified, not merely imprecise.** Preferred bump height is
>   uncorrelated with stature (r = −0.081 over 256 mm); a constant height fits 2.4×
>   better. The "well founded" reasoning below — bump height tracks shoulder height,
>   head height proxies shoulder height — **did not survive contact with five bodies.**
>   The shoulder fit's precision was never the weak link; the *functional form* was.
> - **The ±45° approach-bearing grid is retired.** It was built, run and measured
>   impossible: L45 → −8.6°, R45 → −14.4°, both extremes on the same side, because a
>   standing subject's fist lives within ~250 mm of their own midline while the commit
>   sits ~456 mm in front of the torso. **Coverage moved to robot-side lateral
>   displacement of the commit**, which works (δ = 0 control at sd 1.7° vs the realized
>   spread) at the cost of confounding bearing with displacement.
> - **Hesitations were not delivered blind-to-operator via a runtime OA cue.** The H
>   cell is 6 takes carried by subject + operator with the operator instructed to stop
>   when the fist stops. The two-way (in-training / held-out) scoring below **stands and
>   is the right test**; the blinding mechanism was not realized as specified.
> - **"Recruit 8–10 subjects" is in progress, not pending** — five are recorded.
> - **The pre-registration that RMSE would RISE is inverted.** It was written for an
>   observed-agent-led corpus with an un-clamped meeting point. Under the realized CA-led
>   design with a derived commit, the output is a bounded correction and **absolute error
>   will be small** — see THE ZERO-CORRECTION HAZARD in CURRENT FOCUS (2026-08-13).
>
> Everything else below — the D1 numbers, the threat analysis, the arrival metric, the
> gate reading rules, the standing rules — **is current.**

> **EXTERNAL-DOCUMENT NOTE.** Decided against `kmp_development.md` §30–§34 and
> `RESEARCH_PLAN.md` §10–§13, both of which live **only in the claude.ai project**.
> Everything load-bearing is inlined here; a bare `§NN` is a label for where the fuller
> discussion lives, not something to look up locally.

## What D1 established, at the strength it will bear

**The settled scope (§32): the KMP owns the post-commit dynamic motion into contact —
nothing more.** The DMP delivers the robot to commit; from there the KMP produces the
motion to meet the observed fist at an online-determined contact point; contact ends
the segment. **The justification is fluidity, not accuracy.**

Four results, and they are not equally strong:

1. **Mutual convergence is real and measured.** Displacing the commit pose is absorbed
   ~**50/50** by the two parties, at **r ≈ 0.9 in all three axes**. This is the first
   corpus in the project of which that is true (track C's controlled side was a
   constant-output regressor in costume, within-subject relative-pose R² ≈ −0.03).
   **The commit displacement is experimenter-imposed, not subject-selected** — that is
   what defeats the fists-touch tautology and makes this identified rather than
   correlational. **Qualification:** the 12 cells ran in fixed, non-re-randomised order,
   twice, inside a contiguous block, so exogeneity holds but **order effects do not**.
   Honest form: *exogenously assigned, order-confounded*. **Randomise cell order in D2.**
2. **The learned map beats both non-learned alternatives.** **CANONICAL NUMBER SET
   (frozen 2026-08-04, stall-repaired, uncorrected for lag — quote these and no
   others):** synchrony **67 ms**, approach-window RMSE **23.0 mm**, `frac_err`
   **0.311**, pos@contact **27.2 mm**, shape r **0.982**. Against DMP-alone
   (83 ms / 69.5 mm / 0.895 / 50.5 mm) and the distance-keyed lookup
   (191 ms / 33.8 mm / 0.422 / 41.2 mm). **Do not quote the whole-segment 11.3 mm**
   (`frac_hold` = 0.828; the right answer there is ~0 and predicting ~0 is nearly free,
   `frac_err` 0.85). The earlier 22.9 / 29.9 / 0.32 are the same quantities **before**
   the stall repair, which the published model never actually applied.
3. **The decomposition is the finding, not the win.** Separation alone buys the spatial
   path — a lookup with no learning reaches 33.8 mm approach / shape r 0.965. **Velocity
   buys the arrival timing and requires a learned map:** `[sep]`-only synchrony is
   199 ms, indistinguishable from the lookup's 191 ms; with velocity it is **67 ms**.
   That is the specific, defensible reason the KMP earns this seam — **and it is now
   known to be conditional on high-rate sensing** (see threat 1 below).
4. **Block E is a passed negative control, NOT a generalization result.** The EE does
   not respond to hesitations *at all* (~0.10 m/s through the entire hold while the
   fist moves at 0.4–1.3 m/s) — the operator never demonstrated hold/go, so a low error
   on the E holdout means the output is insensitive in the region the input excursion
   probes. **Re-scored on the approach window it is worse than the old whole-segment
   read implied: 32.0 mm vs a 24.1 mm reference, `frac_err` 0.488 vs 0.341, and
   synchrony 175 ms vs 83 ms — the model does not synchronise on hesitation takes at
   all.** What it does show: the map extrapolated safely at `[sep ≈ 350 mm, speed ≈ 0]`,
   off-support in the velocity channel. **Correct the claim wherever it appears:**
   velocity buys **phase alignment on monotonic approaches**, not responsiveness to
   interruption.
5. **It degrades predictably and flags it** (added 2026-08-04, and it is the replacement
   for the withdrawn item 4). On the bearing holdout the predicted eq.26 covariance
   rises **8123×** while error rises only ~2×, and error tracks distance-to-support
   monotonically across all three block probes — earned against a **volume-matched
   control**, so it is not a training-volume artefact. **The model degrades and says
   so**, which is the architecture's actual generalization claim and the one claim in
   this list that does not depend on 240 Hz derivatives.

## The two things that most threaten the headline claim

**1. The synchrony margin is fragile in three independently measured directions — and it
is the only KMP-unique claim.** The stall-repair threat is **CLOSED and passed**: the
gain survives every repair setting by ~2× (67 ms repaired vs 83 ms as-run vs 199 ms
without velocity), and on the mildest-stall tertile naive and repaired are **identical**
(96/96 ms), so the repair does not manufacture the signal — it improves it, and the
published numbers were the worst of the family. Still fix the sender at source; it is no
longer on the critical path of the claim. What replaced that threat is worse:

- **Sensing rate inverts it.** At 26 Hz / 50 ms, `[sep]` gives 142 ms and `[sep,vel]`
  **169 ms** — a **−27 ms** velocity advantage against **+133 ms** clean. Every metric
  degrades when velocity is added to a degraded stream.
- **Re-timing shrinks it.** Under an honest (`truncate`) lag correction the lookup
  reaches **67 ms** against the KMP's 74 ms — the margin over `dist` nearly vanishes on
  a retimed target.
- **It is non-discriminating off-support.** On held-out blocks synchrony *improves*
  (50 ms on C, 33 ms on F, vs 67 ms reference) while every other metric degrades,
  because a badly scaled prediction still crosses 90 % of **its own** final value at
  roughly the right moment. **Synchrony as currently defined is self-referential.** It
  is the right primary metric in-support and must always carry `frac_err` and
  pos@contact as companions off-support — and it is the reason the metric is being
  redefined against the observed fist (see the ARRIVAL METRIC section below).

**Consequence for sequencing:** whether the *deployed* system is Vicon or markerless was
parked as a pre-deployment question. It is now the question the entire timing
contribution rests on, and Tier 1.1 makes it decidable offline.

**2. Standoff does NOT cancel, because D1's commit was a fixed preset.** A **231 mm**
stance shift changes the required correction by **141.5 mm**, against within-level
scatter of 24.7–37.0 mm — the largest single driver of correction variation in the
corpus, larger than the block-B grid (41 mm). The dependence is **linear** (fit through
near and far predicts nominal at 139.1 vs an actual 141.6 mm). The commit-relative
frame cancels standoff **only if commit is derived from the observed agent**; D1 used a
preset (nominal `[−0.310, 0.775, 0.500]`, EE within 1–2 mm of commanded every take).
**This is a 141 mm measured argument for deriving the commit pose in D2, not a
preference.** D1 sampled standoff 3 / 53 / 4 — thin coverage on the dominant axis.

## Tier 0 — offline work orders on D1 — **ALL CLOSED 2026-08-04**

| # | Work order | Outcome |
|---|---|---|
| 0.1 | Declare what the lag correction does | **CLOSED — the gain was an artefact and is WITHDRAWN.** `shift_target` produces *a different dataset, not a different scorer* (commit-and-hold itself moves 34.3 → 49.4 mm), so corrected and uncorrected rows must not share a column. `mode="pad"` clamped the final 58 samples to the last EE pose, manufacturing a plateau over a window in which the real EE moves a median **53.8 mm** — and endpoint and synchrony are both measured inside it. Under `mode="truncate"` the endpoint is **40.8 mm**, *worse* than uncorrected, and `frac_err` degrades (0.358 vs 0.341). **Stop quoting 29.9 → 24.0 as an improvement.** Only `frac_err`, `shape_r` and window fractions compare across the correction. |
| 0.2 | Price the stall repair | **CLOSED — GATE PASSES by ~2×.** Every repair setting keeps the `[sep]`→`[sep,vel]` synchrony gain ≥ 60 ms (realized +133 ms); the repair *improves* the number (83 → 67 ms, 29.9 → 27.2 mm) rather than creating it; on the mild-stall tertile naive and repaired are identical (96/96 ms). Smoothing width matters, the dt window is nearly inert. **`d1_kmp` never actually called the repair — it now does, and the canonical set is the repaired one.** Degraded condition: see threat 1. |
| 0.3 | 3-way input-frame test | **CLOSED — the frame buys SPACE, velocity buys TIME, and they are orthogonal.** Velocity takes both frames to **exactly 67 ms** (159 → 67 body-anchored, 199 → 67 commit-relative), so **the commit frame contributes nothing to synchrony**; the frame moves the approach window 8–15 mm, pos@contact 14.4–26.2 mm, and is the only thing that moves `frac_err`. Position-only, the body-anchored frame is *better* on timing (159 vs 199 ms). **`T_torso` is not better than `T_head` on any metric** (167 vs 159 ms, 55.9 vs 54.5 mm). The frozen F1 verdict was keyed on synchrony and so could not express "tie on timing, large win on placement" — **reported as frozen, not retro-fitted.** Commit-relative input is **kept on spatial grounds**, and §32.2's synchrony credit is reassigned to the velocity channel. |
| 0.4 | Block-holdout probes | **CLOSED — bearing is the expensive axis and the covariance is honest.** Against **volume-matched controls** (same-size random holdouts, which is what licenses the claim): C/bearing **+17.4 mm approach, +29.4 mm at contact, covariance ×8123**; F/standoff +11.4 / +12.8, ×140; B/commit-displacement **−2.6 mm, i.e. free**. Support distance orders identically (0.137 > 0.046 > 0.035 > 0.011) — smooth degradation, not an identity cliff. **Synchrony misbehaved** (improves off-support) and must not be read as better extrapolation. |
| 0.5 | Correct the block-E claim | **CLOSED** — corrected in item 4 above, in §31.3/§32.2/§33.2 outbound, and in the hesitation section below. |
| 0.6 | Fix the mocap sender stall at source | **STILL OPEN, ROS2-side** — but downgraded: 0.2 shows it is not propping up the claim. Fix it because repairing in post is not a place to live, not because a number depends on it. |

**Two things Tier 0 settled that change the D2 design, not just the record:** the
commit-displacement grid is **inside the map's support and buys no generalization**
(so D1's 24-take block was spent on nothing, and D2 is right to fold it in as a crossed
factor); and **approach bearing is priced**, which upgrades the ±45° bearing grid from a
reasoned choice to a measured requirement.

## Tier 1 — the offline items to tackle FIRST, before D2 is designed or booked *(title historical — D2 is recorded; 1.1 and 1.2 carry forward as W4 and the rate ablation, 1.3 and 1.4 are D1-only and optional)*

*Tier 0 answered "are the D1 numbers real?". Tier 1 answers "are they the right
numbers, and do they survive the deployment condition?" All four run on the existing
60 takes. **Items 1.1 and 1.2 are decision-gating; run them before anything else.***

| # | Work order | Why it is first |
|---|---|---|
| **1.1** | **Score `dist` and `sched` under the 26 Hz / 50 ms degraded condition** — the head-to-head that was never run. The degraded table reports `[sep]` 142 ms and `[sep,vel]` 169 ms but **not the lookup**, which is the actual competitor. Same simulation, same shared-stream rule (re-derive both channels from the degraded stream; never decimate a clean derivative). Report the full comparator set at both rates in one table. | **This decides what the contribution IS.** If the lookup also collapses toward ~190 ms degraded, the KMP keeps a margin and the story is *the learned map is what tolerates rate loss*. If the lookup lands near 142 ms, the timing claim is conditional on Vicon-rate sensing and the seam must be justified on **placement** (23.0 vs 33.8 mm approach, 27.2 vs 41.2 at contact) **and covariance honesty** instead. Both are real claims; only one is currently written. Carry the known confound: a 50 ms input delay partially compensates the 242 ms operator lag, which is why `[sep]`-alone *improves* under degradation — read as a direction, not a calibrated estimate. |
| **1.2** | **Re-define arrival against the OBSERVED FIST and re-score everything through it.** Full spec in the ARRIVAL METRIC section below. Replaces the self-referential 90 %-of-own-final-value synchrony, yields spatial and temporal error from one construct, and is the only version of the metric that can be pre-registered honestly for D2. | The current metric references the model's own output and a **242 ms-late** demonstrated EE. It is the metric promoted to primary, and Tier 0.4 showed it *improves* off-support — a metric that gets better where the model gets worse cannot be primary. Re-scoring is cheap and every D2 threshold depends on it. |
| **1.3** | **Separate the bearing AXIS from the block-C EFFECT.** The +29.4 mm is a *block* effect: block C varies start location, which moves bearing, path length and possibly standoff together, at n = 9, contiguous, confounded with time-in-session. Within block C, regress held-out error on per-take approach bearing directly and check whether the effect is monotone in bearing or is a start-location step. | It is the measurement the D2 backbone is being sized on. Underpowered at n = 9, so expect a direction, not a coefficient — but "we checked and it is underpowered" is a different statement from "we assumed". |
| **1.4** | **Report the accommodation split with its per-take spread and its dependence on commit-displacement magnitude**, not only the pooled ~50/50 at r ≈ 0.9. The split is nominated as plausibly D2's headline result and is currently a single pooled number on one subject. | If the split varies systematically with displacement magnitude, "the split" is not a constant and the D2 regression on `functional_reach_mean` needs a different model. Cheap to check now; expensive to discover at n = 10. |

> **Corpus-fatigue warning, and it now applies here.** D1 is 60 takes and has already
> carried the protocol battery, the model comparison, the stall sweep, the frame
> ablation, the lag re-scoring and the block holdouts. The multiple-comparisons budget
> that was declared spent on track C is being spent here. **Tier 1 is four items and
> should stay four.** Anything beyond it must be pre-registered, and preferably must be
> confirmatory of something D2 will test anyway.

## BLOCKING before any further demos are recorded *(items 1, 3 and 4 are CLOSED by the D2 recording; item 2 — positional task tolerance — is STILL OPEN and still blocking absolute thresholds)*

*Not D1 analysis — these gate the next capture and are listed separately so they do not
get scheduled as if they were.*

1. **Freeze the commit-pose definition, including its anthropometric scaling.** See the
   COMMIT POSE section below. **No D2 take should be recorded against an unfrozen
   commit rule** — it is the origin of the model frame, so changing it invalidates
   every take recorded before the change.
2. **Positional task tolerance.** Already a prerequisite; unchanged. No robot, no KMP,
   ~1 day. D2 thresholds cannot be pre-registered honestly without it.
3. **Re-don repeat**, so `functional_reach_mean` has an error bar before it is used as
   the recruitment axis for 8–10 subjects. Note the covariate is getting *worse*, not
   better, across sessions (reach sd 2.5 mm → 10.29 mm, marginal FAIL; one rep 23 mm
   short). Add an **on-the-spot accept/repeat check** on each reach rep rather than
   discovering a bad rep in post.
4. **F/T stream and in-bag per-cell labels.** Both already listed; repeated here because
   they are recording-time-only and cannot be recovered afterwards.

## ARRIVAL METRIC — score against the OBSERVED FIST, not the demonstrated EE

**The change (2026-08-04).** Every timing number so far compares the predicted EE to the
**demonstrated** EE — synchrony is the time at which each crosses 90 % of **its own**
final displacement. That referent is wrong twice: it is self-referential (a badly scaled
prediction still crosses 90 % of its own final value at about the right moment, which is
why synchrony *improved* on held-out blocks where everything else degraded), and the
demonstrated EE is **242 ms late by construction** because the operator was dragging a
compliant arm. **Replace it with an arrival scored against the observed fist**, which is
an external event the model cannot define its way into matching.

**Construction.** All in the base frame, with the frame of every quantity stated (the
input side is Vicon, the output side is FK, and the commit frame is rotated from base —
this is exactly where the gate-3 axis permutation happened).

1. **Calibrate the contact surfaces.** The registration cross-check already measured
   this implicitly: composing `T_vicon←robot_top ∘ X ∘ /t_ee`, the EE and
   `Observed_Hand` converge on all 62 takes at a **minimum separation of 52 mm median
   (range 29–71)**. That residual is the flange→contact-face plus marker-body→skin
   offset. Estimate it properly as a **vector in the EE frame**: take the
   `Observed_Hand` origin expressed in EE coordinates at each detected contact frame,
   and report mean **and dispersion**. The 29–71 mm range says it is not a clean
   constant — part is genuine variation in where on the fist the prop lands, part is
   contact-detection timing error. **Whatever that dispersion is, it is the metric's
   noise floor and must be quoted next to every number the metric produces.** A static
   contact-pose check at the head of each D2 session measures it directly instead of
   inferring it; add one.
2. **Define a signed gap.** `g(t) = (p_hand(t) − p_EE(t)) · û − s₀`, with `û` the
   horizontal robot→fist closing direction and `s₀` the calibrated contact-surface
   standoff from step 1. `g > 0` = approaching, `g = 0` = contact, `g < 0` = the fist
   has moved past where the robot was. **This is the positive floor the registration
   result already showed is mandatory** — a zero-crossing detector on raw separation
   never fires — and it turns a tuned threshold into a measured constant.
3. **Two error components from one construct, and they are orthogonal.**
   - **Temporal:** `Δt = t̂ − t*`, where `t*` solves `g = 0` with the demonstrated EE
     and `t̂` solves it with the **predicted** EE against the **actual recorded** fist
     trajectory. **Signed:** positive = the robot is late, the fist arrives at a robot
     that is not there yet.
   - **Spatial:** at `t*`, the component of (predicted EE − demonstrated EE)
     **perpendicular to `û`** — the lateral/vertical miss the human has to absorb.
     Along-axis error is timing and is already counted in `Δt`; keeping them separate
     stops one from laundering the other.
4. **Censoring rule — do not impute.** If the predicted EE never reaches `g = 0`, `t̂`
   is undefined. Report `min g` and a **never-arrives flag**, and quote the flag rate
   alongside the median `Δt`. Silently substituting the time of minimum gap turns a
   qualitative failure into a small number.

**What this buys.** The metric measures the residual the **human's own loop has to
close** — which has been the acceptance bar since track A ("good enough that the human's
own loop closes it") and has never had a number attached to it. Paired with the
positional-tolerance study it becomes a **grounded pass/fail** for the first time:
tolerance says how much residual a person will absorb without the bump feeling wrong,
and this metric says how much residual the model leaves. Neither is interpretable alone.

**Three scope conditions, stated up front rather than discovered.**

- **The counterfactual is coupled.** The recorded fist trajectory is partly a *response*
  to the demonstrated EE — the accommodation split is ~50/50 at r ≈ 0.9, so the human
  moved because the robot did. Replaying that fist against a *predicted* EE assumes the
  human would not have re-adapted, which they would have. The metric is therefore an
  **upper bound on the residual** under a frozen partner, not a simulation of the
  interaction. That is the standard offline limitation and it is the honest form of it.
- **It does not price the operator lag.** Contact is defined by the two parties meeting,
  and they did meet, so `t*` is not corrupted by the lag and a model that perfectly
  reproduces a lagged demonstration scores `Δt ≈ 0`. The lag's real cost shows up
  elsewhere — in the **accommodation split** (the robot covers only ~17 % of the closing
  distance) — so keep reporting the split; it is where the lag is visible.
- **It changes the numbers and that is not a regression.** Pre-register that `Δt` will
  be larger and less flattering than the 67 ms synchrony, because it is measured against
  an external event rather than the model's own scaling. **Freeze this expectation
  before re-scoring.**

**Re-score the full comparator set through it** (hold, const, sched, dist, kmp `[sep]`,
kmp `[sep,vel]`) at both sensing rates, so Tier 1.1 and 1.2 land as one table.

## COMMIT POSE — the definition to freeze before D2, including anthropometric scaling

> **SUPERSEDED BY WHAT WAS RECORDED (2026-08-13). Read D2-6 first; this section is the
> design reasoning, not the rule the corpus was captured under.** Three specific
> corrections: (1) the meeting-point/back-off decomposition below **was not
> implemented** — the realized rule is `P_floor(torso) + α·head_height·up − d·û + δ`
> with **α frozen at 0.7128** and a frozen `reach_offset` (~282 mm) in place of `γ·L`;
> (2) **`functional_reach_mean` never entered the commit rule** and stays a pure offline
> covariate, which means the zero-enrollment argument below holds *more* strongly than
> written; (3) **the vertical scaling `β·h` is falsified** — preferred bump height is
> uncorrelated with stature (r = −0.081 across 256 mm) and a constant height fits 2.4×
> better. The reachability cap **was** implemented, binds on 0–3 takes per subject, and
> **every take carries its cap flags in-bag** — which is what makes the capped takes
> visible rather than inferred. The α re-freeze is a capture-side decision about
> functional form; **this workspace does not fix it by rescaling data** (D2-6).

**Status: REQUIRED BEFORE RECORDING. Not a D1 analysis item.** The commit pose is the
origin of the model frame, so changing it mid-corpus invalidates every take recorded
before the change. Freeze it, then record.

**Why it must scale with the person.** D1 used a fixed preset and a 231 mm stance shift
changed the required correction by **141.5 mm** against within-level scatter of
24.7–37.0 mm — the largest single driver of correction variation in the corpus.
Un-scaled, body geometry re-enters as an **off-support query displacement**, which is
precisely the mechanism behind the track-C outlier folds. **A commit pose that scales
with the body is what keeps the query in-support across bodies**; it is not a comfort
feature.

**Structure — separate the meeting point from the back-off. This is the key move.**

```
O        = interaction_origin: floor-projected head/torso position, yaw only,
           built in VICON coordinates (+Z up). Do NOT construct it in lbr_link_0,
           where the vertical is +X — a "yaw" about a horizontal axis and a "floor"
           plane through the robot is the trap that was caught once already.
M        = O + R_yaw · [ γ·L , 0 , β·h ]          # the intended MEETING point
commit   = M − d · û ,   û = horizontal robot→M unit vector,   d ∈ {130,160,200} mm
```

- **`β·h` — vertical scaling on head height `h`.** Well founded: bump height tracks
  shoulder height, head height is a stable proxy for shoulder height, and the shoulder
  fit is the best-conditioned quantity in the calibration (split-half **2.54 mm**).
- **`γ·L` — horizontal scaling on reach `L`.** This is the **weak leg and must be
  treated as such.** Head-height normalization was already tested as a *representation*
  on track C and did **essentially nothing** (0 mm on the short-stature outlier);
  approach-axis reach shape was found **orthogonal to stature**. So *do not assume head
  height scales standoff.* Use **measured `functional_reach_mean`** at capture time —
  it exists per subject from the calibration and capture is not deployment — and use
  head height only as the **deployment fallback**.
- **`γ` should target comfortable extension, not full reach** (~0.6–0.7 of functional
  reach, frozen from the track-C/D corpus before D2, not tuned during it).
- **`d` stays the back-off from `M` and stays stratified.** Anthropometry scales *where
  the meeting point is*; `d` remains the map's primary input axis. Folding body scaling
  into `d` would destroy both its interpretation and the commit-relative frame's
  cancellation property.

**Zero-enrollment check — this is admissible, and the reason should be written down.**
Head height and floor-projected position are measurable on a stranger with no enrollment
step, and this is a **placement rule computed from a live observation**, not a fitted
per-user model parameter. The body still reaches the model through exactly one channel:
the observed fist trajectory in the commit frame. `functional_reach_mean` is used at
**capture** time only and stays an offline covariate — it must not appear in the
deployment rule.

**What D2 then measures, and this is a contribution rather than a housekeeping detail.**
With `M` scaled per subject, the residual is *where each person actually meets relative
to their own scaled `M`* — bump short, bump long, bump high. Regress that residual on
`functional_reach_mean` across 8–10 subjects and you get (a) the error bar on the
head-height proxy, which is what makes the deployment fallback defensible or not, and
(b) a direct measurement of how body geometry enters a reactive model after the obvious
scaling has been removed. **Pre-register `β` and `γ` before D2 and report the residual
against them** — that is what turns "roughly scale by head height" from an assumption
into a measured coefficient.

**Reachability cap.** Check `M` against the LBR reachable envelope for the extremes of
the recruited stature/reach range **before** recruiting, record the envelope boundary,
and log every take where the cap binds. A capped `M` on tall or long-armed subjects is
the clamped-standoff artefact returning in new costume, and it must be visible in the
labels rather than inferred later.

## HESITATIONS — how to include them so they measure something

> **PARTIALLY REALIZED (2026-08-13).** What landed: **the operator was instructed to
> stop when the fist stops** (rule 1 — the change that matters), hesitations are
> **interleaved rather than blocked** (rule 2's structural half), and **cue point is
> labelled in-bag** (rule 4 — D1's timing loss does not repeat). What did not land: the
> runtime OA-only cue with the operator blind, and an explicit **abort** outcome. The H
> cell is **6 takes per subject, 30 across the corpus**, carried by subject + operator.
> **Rules 3, 5 and 6 stand unchanged and are the live test** — the reaction floor to
> pre-register, the two-way in-training/held-out scoring, and the fact that this is where
> the velocity channel is decided. Scored as the input ablation in CURRENT FOCUS
> (2026-08-13). **Keep the block-aware exclusion rule**: a hesitation is input
> non-monotonicity *by design*, and a naive monotonicity filter deletes all of it.

**What D1 proved:** hesitations are demonstrable by the OA (the fist pauses at
0.26–0.52 m separation, clearly visible), and **the EE does not respond to them at all**
— ~0.10 m/s through the whole hold and hesitation. The operator never demonstrated
hold/go, so the block tested nothing. Re-scored on the approach window it degrades to
32.0 mm / `frac_err` 0.488 / **175 ms** against 24.1 / 0.341 / 83.

**Six rules for D2. The protocol change is the point, not the block count.**

1. **Instruct the operator to stop when the fist stops.** Without this the block
   reproduces an uninformative negative control at D2 scale.
2. **Do not run hesitations as a block — sprinkle them, and surprise the operator.**
   Designate ~20 % of takes as hesitation takes, delivered as a **run-time cue to the OA
   only** (light or tone), with the operator **blind** to which take it will be. If the
   operator knows it is coming they pre-plan the stop, and what gets demonstrated is an
   anticipated pause rather than a reaction. A terminal block also confounds hesitation
   with fatigue and lets the operator learn the pattern.
3. **Pre-register the reaction floor.** The demonstrated hold/go response is bounded by
   the operator's own reaction time plus the ~242 ms backdrive lag, so expect EE
   deceleration onset ~250–400 ms after fist deceleration onset. **The model can be no
   more responsive than the demonstration.** If that floor is too slow for the
   interaction, hold/go must come from somewhere other than kinesthetic imitation — an
   explicit velocity gate or a reactive term — and that is a decision to take **after**
   measuring the floor, not before.
4. **Vary and label: separation at hesitation (early/mid/late), duration, and outcome.**
   D1's hesitation timing is **already lost** because it was not in the bag. Include an
   **abort** outcome (hesitate, then withdraw) as well as resume — abort is the
   safety-relevant case and the one where a robot that ploughs on is worst, and there is
   still no independent safety envelope.
5. **Score them separately, and score them twice.** Pooled numbers dilute the effect
   because the other cells contain little of this structure. (a) **In-training:** can
   the map represent hold/go at all? Metric = EE speed during hesitation ÷ EE speed at
   **matched separation** on non-hesitation takes; **1.0 = no differentiation (D1's
   result), pre-register a pass at ≤ 0.5.** (b) **Held out:** does the velocity channel
   generalize to interruptions it never saw? Both are needed; only (b) was run on D1 and
   it was uninterpretable because (a) was never true.
6. **This is where the velocity channel is decided.** At a hesitation the separation is
   momentarily static while the correct output differs — hold vs go — so **position
   alone is multi-valued by construction** and `[sep, closing speed]` is exactly what
   disambiguates it. Given that the velocity advantage **inverts at 26 Hz**, run the
   degraded-sensing arm *specifically on the hesitation takes*: if velocity cannot buy
   hold/go at the deployment rate, the input spec is a Vicon-only spec and that must be
   stated, not discovered at deployment.

**Keep the block-aware exclusion rule.** A hesitation is OA-side input non-monotonicity
**by design**; a naive "monotonic decrease in EE-to-target distance" QC pass deletes all
of it. Exclude only **operator hunting within the correction**, and report the exclusion
rate per cell.

## Two conflicts in the D2 spec as previously written — both resolved here *(historical; the realized commit rule is D2-6 and `d` WAS stratified, over {100…240} mm)*

**1. Fist-derived commit is incompatible with the realized protocol.** The architecture
section below specifies `commit = fist at presentation − d·û`. But D1 is
**controlled-agent-led**: the robot commits *before* the OA presents, so there is no
fist pose to derive from without reintroducing present-then-adjust — which the gate
battery already retired (gate 2 is N/A by construction under CA-led). Independently,
the track-C follow-up warned that a fist-derived commit makes separation ≈ `d` along
+X **by construction**, which is the "input does not vary after commitment" degeneracy.

> **RESOLUTION: derive commit from the head/torso floor-projection, not the fist.**
> Available before any arm motion; cancels the 141 mm standoff dependence by
> construction; reuses the validated `interaction_origin` construction; no degeneracy,
> because the fist still has to travel to meet it. Fist-at-raise stays documented as a
> fallback. **Now specified in full, with anthropometric scaling, in the COMMIT POSE
> section above — that is the version to freeze.**
>
> **Tier 0.3 outcome, and it narrows the justification.** The 3-way input-frame test
> found `T_torso` **not better than `T_head` on any metric** (167 vs 159 ms, 55.9 vs
> 54.5 mm at contact), so this resolution gains **no support from the input side**. Its
> justification is entirely the **141.5 mm standoff-cancellation** argument, which is
> about where the commit pose is *placed*, not about the frame the map is posed in.
> **Those are different claims and must stop being argued as one.** Note also that D1's
> commit is a fixed preset, so the commit-relative arm there is a proxy for the D2
> geometry, not the thing itself — the choice should be re-confirmed on the first D2
> corpus in which commit actually moves with the person.

**2. `d` and standoff are different quantities and BOTH need stratifying.** Standoff is
where the person stands; `d` is how far back the robot commits. D1 fixed `d` (open item
6 resolves to "genuinely fixed" — hold the deployment `d` at the demonstrated value, do
not extrapolate the map in `d`) and under-sampled standoff. Measured `d` = **155 mm**,
stratification set **{130, 160, 200} mm**. Committing further back is the same lever: a
**17 %** share of the closing distance is a modest contribution if the robot visibly
meeting the person is the point.

## D2 design — settled decisions

> **SUPERSEDED BY THE REALIZED DESIGN (2026-08-13) — see D2-7 for the design matrix as
> recorded.** Item-by-item: **(1) commit derivation** landed, torso floor-projected,
> with `d` stratified over {100…240} mm — but on the α rule, not the `γ·L` rule.
> **(2) The approach grid was retired**: the cued ±45° azimuth stands were built, run and
> measured impossible (L45 → −8.6°, R45 → −14.4°), and coverage moved to **robot-side
> lateral commit displacement**, which is the bearing instrument that actually works.
> The general lesson was cheap to learn the hard way and is worth carrying: **check a new
> cue against the geometry it has to operate in *before* spending a session on it** —
> the offline check that falsified the grid took minutes and could have been run at
> design time. **(3) Hold/go** landed as an operator instruction; the blinding did not.
> **(4) 8–10 subjects** — five recorded. **(5) Bag hygiene** landed in full: per-cell
> labels in-bag, F/T recorded (as a diagnostic, **not** a contact signal), cells
> interleaved with a recorded seed. **(6) The facing-variation cell was NOT recorded** —
> yaw cancellation remains untested, now on two corpora.
>
> **The cell structure as recorded** — S 12 · X-lat 12 · X-vert/X-obl 8 · N 10 · H 6 ·
> P 6 · Z 4 = **58 per subject**, interleaved in randomized order with a recorded seed,
> every factor level present within every subject, combinations balanced across the
> corpus. **D1's contiguous A→F blocks are gone** and with them the block×time-in-session
> confound; Z at order 0/17/37/57 is the within-session drift check D1 could not run.

1. **Commit derivation → head/torso floor-projected** (above), `d` stratified.
2. **Replace the commit-displacement grid with an APPROACH grid, crossed and
   interleaved.** D1's input space is a **thin tube**: azimuth sd 6.6–12.3° and
   elevation sd 5.9–6.7° across separation shells; approach direction sits a median
   **2.6°** from the pooled mean (p90 12.4°). **Every take traverses essentially the
   same path**, so the training set is a near-1-D curve in a 3-D (6-D with velocity)
   input space — the kernel-extrapolation exposure, exactly. Direction diversity is
   carried almost entirely by **one nine-take block (C, 17.0°)**.
   - **Approach bearing** to roughly **±45°** azimuth, against D1's ±12°. Drive it with
     per-take start positions or a called lane; left free, participants return to one
     habitual path.
   - **Approach elevation** — the thinnest axis (sd ≈ 6°). Vary the height the fist
     comes in at, not only where it ends.
   - **Closing speed** labelled on **every** take, spanning ≥ 0.7–1.8 m/s, **crossed
     against bearing** rather than run as its own block. D1 labelled 6 takes of 60.
   - **Commit displacement folded in as a crossed factor** at 6–8 levels **including
     oblique directions** and **randomised order** — not a 24-take block. A per-axis
     slope does not need 12 cells × 2 reps, and the crossing preserves the one
     instrument that measures the accommodation split.
   - **Standoff stratified**; block A kept small as the zero reference.
   - **Cross the cells; do not run them as sequential blocks.** D1 ran A→F contiguously,
     confounding block with time-in-session. This is the Qian capture design this
     project already endorsed (*take the capture design, not the model*): stratified
     subregions with deliberate repeats. Reps per cell feed the eq.26 covariance;
     variety across cells feeds coverage; **repeats of an identical motion buy neither**.
3. **Instruct the operator to demonstrate a differentiated hold/go — stop when the fist
   stops** — and **sprinkle hesitations across the grid with the operator blind to which
   take carries one**, rather than running them as a block. This converts hesitation
   takes from an uninformative negative control into the sharpest available test of the
   velocity channel. Highest-value protocol change after the coverage grid. **Full
   protocol in the HESITATIONS section above**, including the reaction floor to
   pre-register and the two-way (in-training / held-out) scoring.
4. **Recruit 8–10 subjects at ~50 takes across `functional_reach_mean`.** This is the
   only thing between the current result and a transferable claim.
5. **Bag hygiene:** per-cell labels in-bag (D1's block-E hesitation timing is
   **already lost**); **F/T stream** so gate 9 becomes scoreable; **re-don repeat** so
   donning becomes an error bar rather than an assumption; interleaved cells.
6. **Add a deliberate FACING-variation cell.** Yaw cancellation is untested on track D
   (block F was standoff-only) and yaw-through-a-lever is precisely the mechanism the
   track-C frame study identified.

## Gate revision for D2

> **REVISED AGAINST THE RECORDED CORPUS (2026-08-13).** Four changes:
>
> - **Contact agreement (D1 gate 9) is NOT SCOREABLE as written.** ±3 frames is
>   ±12.5 ms at 240 Hz, **narrower than the measured mocap↔robot offset of +26.6 ms**
>   (D2-5), and F/T is contaminated by the operator's grip so it is not a second
>   detector anyway. Either widen the window with the ceiling stated, or score contact
>   agreement against **visual inspection** on a sampled subset. Do not report a pass.
> - **Dropout and sample-timing continuity: the sender defect is FIXED at source.**
>   D1 failed sample-timing on every take; D2 runs 0.006–0.018 % frame loss with
>   99.78–100 % labelling. **This inverts invariant D2-9 #9** — the stall repair is now
>   a D1-legacy tool and applying it to D2 by default is an unpriced smoother.
> - **Occlusion is CLOSED** — the prediction held; the operator standing at the robot is
>   a non-issue: body labelling is **99.78–100 %** on every session where it was
>   scored (D2_02's labelling row was not recorded). The one sub-100 % figure is
>   `Observed_Hand` on D2_04.
> - **Registration residual, operator lag and cap/refusal rates are reported ALONGSIDE,
>   never absorbed into, model error** — unchanged, plus **`commit_height_residual` and
>   the D2_05 commit-rule exception** join that list (D2-6).
>
> **Absolute thresholds remain un-pre-registerable** until positional task tolerance is
> measured. Until then **state D2 gates as margins over the `hold` and `dist`
> baselines**, not as millimetre bars. That is the honest form, not a deferral.

- **RETIRE as gates, keep only as diagnostics:** gate 1 (correction variation), gates 4
  / 4b (direction span) — spatial adjustment is **out of scope** per §32.1, not failed;
  **gate 2** — not applicable to CA-led, there is no presentation hold by construction
  and the statistic degenerates to the full closing traverse at both extremes of the
  hold fraction; **orientation thresholds** — a bolted prop leaves **1.51° at contact**
  and **0.04° at commit**, so there is nothing to gate and the re-freeze is a formality.
- **KEEP as binding:** occlusion; **dropout AND sample-timing continuity** (D1 passed
  the first and failed the second on every take — they are different gates); registration
  residual; hunting rate; contact agreement once F/T exists.
- **PROMOTE arrival to the primary model metric — in its OBSERVED-FIST form**, not the
  90 %-of-own-final-value version, which is self-referential and *improves* off-support.
  See the ARRIVAL METRIC section. Quote signed `Δt`, the perpendicular spatial miss, the
  never-arrives flag rate, and the contact-surface dispersion that floors all three.
- **Report alongside, never absorbed into, model error:** registration residual,
  operator lag, commit-trigger misfire rate.

## D2 evaluation

> **AMENDED 2026-08-13.** Three of the four bullets below stand. The fourth is
> **inverted**: the pre-registration that "RMSE rises once the corpus leaves the tube"
> was written for an observed-agent-led corpus with an un-clamped meeting point. The
> realized corpus is CA-led with a derived commit, so **the output is a bounded
> correction (EE 100–117 mm against the fist's 594–657 mm) and absolute error will be
> SMALL.** Replace that pre-registration with **THE ZERO-CORRECTION HAZARD** in CURRENT
> FOCUS (2026-08-13): `hold` is a mandatory baseline, `frac_err` is a mandatory
> companion, and small absolute error is not evidence of anything on its own. Also add:
> **the accommodation split must be conditioned on `commit_height_residual`** (D2-6), or
> a subject whose commit sat high contributes an inflated human share by construction.

- **LOSO with the distance-to-support shape test** — meaningful on track D for the
  first time. Gate for an off-support fold is **covariance honesty and smooth
  degradation with distance**, reported as a magnitude, not a pass/fail verdict.
- **Observed-fist arrival (primary)** — signed `Δt` and the perpendicular spatial miss —
  plus `frac_err` and pos@contact **on the approach window only**. **Off-support, the
  arrival metric never travels alone:** on the D1 block holdouts the old synchrony
  *improved* while every other metric degraded, so `frac_err` and pos@contact are
  mandatory companions wherever off-support behaviour is being judged.
- **Accommodation split per subject, regressed on `functional_reach_mean`.** This is
  what turns the ~0.5 split from a property of one person into the cross-user design
  result the project is claiming, and it is plausibly the **headline result of D2**.
- **Pre-register:** RMSE rises once the corpus leaves the tube (the denominator
  changed — not a regression); the synchrony advantage over `dist` persists off-tube;
  the split does or does not correlate with reach.

## Standing rules added by the D1 analysis

- **State the frame of every quantity before regressing two of them against each
  other.** The input side is Vicon, the output side is robot FK, and the commit frame
  is rotated from the base frame — a commit-*frame* correction has permuted axes
  relative to base-frame commanded offsets. Gate 3 went FAIL → PASS on that fix alone.
- **Draw null controls from the window the statistic lives in.** A take is 79 %
  pre-approach hold; a whole-take null makes every candidate look artificially stable.
- **Never index a timing baseline on the test episode's own duration.** That is the
  temporal form of the leakage already guarded against spatially, and it made a trivial
  schedule appear to beat a learned model on the one metric that mattered.
- **When a trivial baseline wins one metric and loses the rest, suspect the baseline.**
- **State whether a regressor was assigned or chosen — and check the assignment order.**
  Exogenous assignment defeats the tautology; non-randomised order does not defeat
  learning and drift. Both must hold.
- **A negative control that passes is not a capability demonstration.**
- **A repaired channel must be priced before a claim is built on it.** Labelled
  fraction 1.0 is not dropout-free.

## Elbow — stop spending on it

Two sessions, opposite arms, same signature, worse with larger ROM (114.5° vs 71.3°):
cycles individually clean at 4.15° and 4.8° dispersion whose axes still disagree by
**17.85°**, hinge residual **16.26 mm**. **Two independent recordings now say the UA
cluster mounting cannot support a hinge model**, and the two-segment split (upper arm
262.3 mm / forearm 287.3 mm) inherits a 16 mm centre residual and **must not be used as
a covariate**. Nothing load-bearing needs it: `functional_reach_mean` depends only on
the shoulder fit, which is the best in track D (split-half **2.54 mm**, sphere residual
1.91 mm). Keep the cluster mounted for labelling and the functional-joint-centre sweep;
stop reporting the segment split; revisit only if reach-mean fails to explain
cross-subject residual in D2. **Do not let a re-mount cycle block the capture.**

## Positional task tolerance is now a PREREQUISITE, not an orthogonal extra

29.9 mm, 24.0 mm and the ~52 mm fixture contact floor all have no grounded pass/fail,
and **D2's gate thresholds cannot be pre-registered honestly without one**. Graded
0/2/4/6/8 cm lateral + vertical offsets, ≥8 participants, participant-reported
success/awkwardness per bump. **No robot, no KMP, ~1 day.** It must precede the D2
threshold freeze.

## D2 pilot — one subject, before 8–10 are booked *(DONE — see banner)*

> **DONE, AND IT PAID FOR ITSELF (2026-08-13).** D2_01 was the pilot and everything on
> the list below was exercised on it. The pilot week then ran to **five subjects**. What
> the staged approach caught that a straight multi-subject campaign would not: the
> azimuth grid's geometric impossibility (one session, retired); the δ-direction name
> inversion; the `take_idx` non-uniqueness; and — on the fifth subject — **α's
> functional form**, which cost 55 refused takes to prove and would otherwise have been
> discovered as an unexplained tall-subject failure at n = 10. **The same-day QC rule is
> what made each of those recoverable.** Keep it for subjects 6–10.

Everything changed since D1 gets exercised first: torso-derived commit, crossed and
randomised cells, demonstrated hold/go, F/T, in-bag cell labels, repaired sender, `d`
stratification. **This is the same decision that made D1 worth its cost.**

---

# ARCHITECTURE UPDATE (2026-07-29) — the seam moves: DMP owns the approach, KMP owns the contact segment

> **EXTERNAL-DOCUMENT NOTE.** This section was decided against `RESEARCH_PLAN.md`
> and `kmp_development.md`, both of which live **only in the claude.ai project** —
> **this local workspace cannot open or resolve them.** Every substantive point that
> decision depended on is **inlined below**, not left as a bare `§NN` pointer. Any
> `§NN` reference remaining below is a **label for where the fuller discussion lives
> externally**, not a claim that the local workspace can look it up. If a future edit
> to this section needs to lean on unstated content from those docs, inline the
> content first — don't add another bare reference.

**Plan-level decision. INBOUND and authoritative (DOCUMENT FLOW): it supersedes the
externally-recorded decision that the KMP should own the full reactive segment
including contact, and re-scopes what track D captures. No data invariant changes
and no past result moves** — tracks A/B/C keep their handling rules and GO is
untouched.

**What is being modelled, stated narrowly.** The object of study is the
**spatial-temporal coordination of contact** in a fist bump — fine adjustment and
**hold/go timing** at the meet — *not* an end-to-end interaction policy. This mirrors
the interaction itself: one party leads, the other follows, with **mutual adaptation
confined to an isolated segment** near contact. The segmentation is a claim about the
interaction, not merely an engineering convenience.

**Why the full-reactive-segment plan is retired.** Full end-to-end reactivity that
natively handles timing was idealistic; development has not made it realistic — the
robot cannot match a human's arm-raise from a neutral rest, so the early window is a
**one-to-many input region** where a parked fist maps to every EE pose along the
remaining approach (the same observed-position degeneracy documented for the track-D
kinesthetic pilot below). The underlying principle survives — **reactive content
stays in the learned component** — but the part that never carried reactive content
moves out. That claim rests on an **already-run confound-guarded analysis on the
98-demo fist-bump corpus** (external record; not re-derivable from this repo): once
(a) the tautology of two fists occupying the same point at contact and (b) per-person
identity are both statistically controlled for, the controlled agent's contact pose
does **not** track the observed agent's approach **within a fixed person** — the
observed corpus was captured with the controlled side raised to a fixed reference and
standoff clamped, so its contact pose was close to a stereotyped constant that merely
followed the touch geometry to the endpoint. That is **gross placement**, and it is
what moves to the DMP.

| Segment | Owner | Note |
|---|---|---|
| rest → commit | **DMP**, goal from the observed fist at a commit trigger | This is the externally-recorded "endpoint-follower" baseline (predict controlled = observed position + mean training offset, settle-detect, drive there) **promoted from comparator to system component** |
| commit → contact | **KMP** — fine adjustment + hold/go timing | The only learned part; the contribution lives here |
| contact → retreat | F/T detection + DMP | Unchanged |

**Two consequences that must be absorbed, not glossed:**

1. **The endpoint-follower can no longer be the baseline** — it is inside the system.
   The comparator becomes **DMP-alone** (commit and hold, or a fixed schedule to the
   goal). Naive-mean and endpoint-follower are **obsolete as comparators** for this
   architecture.
2. **The discrete-seam count goes from one to two** (commit trigger + contact
   detection). "No discrete trigger to misfire" is no longer the architectural claim,
   so the seam count and **trigger misfire rate must be measured and reported, never
   tuned away** — this was already the standing rule for the contact-detection seam
   and now applies equally to the commit trigger.

## Frame: `interaction_origin` is DROPPED here; input and output are COMMIT-RELATIVE

`interaction_origin` was inherited from eBIP and has done real work, but an
externally-recorded offline study (offset/scale decomposition + representation
ablation on the 98-demo corpus) found its limit precisely: head-anchored and
yaw-only, it cancels **stance** while leaving *where the fist sits relative to the
body* unnormalized. On that corpus, two stature-outlier subjects sat at the edge of
support and missed by 84–154 mm at contact — one because their whole reach was offset
from the training mean (tall stature, tracked reach-extent scaling), the other by a
reach-*shape* anomaly at near-median stature (orthogonal to head height, i.e. **not**
explained by any single anthropometric scalar). Neither stature-scaling nor a
relational (inter-fist) reframe closed the second person's gap; the diagnosis was
that arm length — never directly measured in that corpus — is the missing covariate.

- **Both input and output are expressed relative to the commit pose.** Stance,
  standoff and yaw cancel **by construction**. Unlike the head origin this frame is
  defined by **interaction geometry, not anthropometry**, so it does not carry that
  body-geometry residual into the input at all.
- **Commit pose position:** back off from the observed fist at commit along the
  **horizontal robot→fist line** by a distance `d`. Body geometry then enters as
  *where the fist is* — **measured, not learned**. Do **not** use the eBIP-style
  fixed interpersonal distance + height: that is anchored to the body and
  re-imports the same residual through the endpoint definition.
  > **SUPERSEDED 2026-08-04 — see CURRENT FOCUS.** Fist-derived commit is incompatible
  > with the realized **controlled-agent-led** protocol (the robot commits before the
  > OA presents) and risks the separation ≈ `d` degeneracy. **Derive commit from the
  > head/torso floor-projection instead**, with fist-at-raise as a documented fallback.
  > The principle above is unchanged — the anchor must be interaction geometry, not
  > anthropometry, and the torso floor-projection satisfies that while also cancelling
  > the measured 141 mm standoff dependence.
- **Commit frame orientation from robust quantities ONLY** — gravity vertical plus
  horizontal bearing to the fist. **Never from the observed fist's own
  orientation:** the hand fixture carries donning and roll noise (the 98-demo
  representation ablation found relative-orientation variance is **82% between-person
  rather than reactive**), and a frame built on it propagates that noise into *every*
  output sample. The fist's actual facing belongs in the KMP **output**, where it is
  scored honestly and the large task roll tolerance absorbs it.
- **Stratify `d` across takes; do not fix it.** A single commit separation gives
  **zero coverage in the map's own primary input dimension**, and at deployment the
  commit trigger will have real error, so a fixed-`d` model is queried off-support
  immediately. Sample `d` over a few discrete values.
- **Scope of the drop:** this is the frame for the fist-bump/track-D reactive model.
  Track A/B/C export code is **unchanged** — `interaction_origin` stays constructed
  (head-height covariate, parity checks, and so track-C-comparable numbers remain
  producible). Track-C invariant 5 stands *for track-C numbers*; it is not the frame
  of the new model.

## Model I/O under the new seam

> **CONFIRMED BY THE RECORDED CORPUS (2026-08-13) — this is the spec D2 was captured
> against, not a proposal.** Input `[separation vector, closing speed]` at 240 Hz
> (`[separation]` alone at tracker rate); output a **correction (position +
> orientation) relative to the commit pose**, in the commit-relative frame from achieved
> FK. Two amendments:
>
> - **The "coverage stops being a data-volume problem" claim is now testable rather
>   than assumed.** The reasoning was that the DMP absorbs gross placement so the KMP
>   spans only displacements around a nominal. D2 makes that concrete — the EE moves
>   **100–117 mm** against the fist's **594–657 mm** — but it cuts both ways: a
>   low-dimensional bounded output is also one a trivial baseline can approximate. **See
>   THE ZERO-CORRECTION HAZARD.** The claim to test is not "is the space small" but
>   "does the map beat `hold` and `dist` inside it."
> - **The hold/go rationale for velocity is testable for the first time.** D1 could not
>   test it — the operator never demonstrated the differentiation. D2's operator was
>   instructed to stop when the fist stops, and the H cell (6 takes × 5 subjects) is the
>   instrument. **The rationale stays a rationale until the in-training half of that
>   test passes** (EE speed during hesitation ÷ EE speed at matched separation ≤ 0.5).

- **Input:** inter-fist **separation vector + closing speed**, in the commit frame.
- **Velocity is now STRUCTURALLY required, not a marginal win.** Whether the arm
  holds or goes at a given separation is set by how fast the target is arriving —
  hold and go are **multi-valued in separation alone**. This supersedes the earlier
  `[pos]` vs `[pos,vel]` justification, which was about telling "arrived" from
  "passing through" near contact — that fix does **not** rescue the parked-fist
  degeneracy here (hand velocity is ≈0 throughout the parked window, so
  `(p*, 0)` is equally degenerate as `p*` alone).
  > **MEASURED ON D1 (2026-08-04), and the claim narrows.** Velocity earns its place —
  > synchrony **199 → 83 ms**, an improvement a lookup table cannot represent at any
  > resolution — but what it buys is **phase alignment on monotonic approaches**, not
  > hold/go responsiveness. D1's block E shows the EE not responding to hesitations at
  > all, so the hold/go rationale above is **untested, not confirmed**: the operator
  > never demonstrated the differentiation. It stays the design rationale and becomes
  > testable only once D2 demonstrates hold/go deliberately. Also note this supersedes
  > the earlier "velocity adds ~1 %" reading, which was measured by *linear* regression
  > — the kernel can exploit what a linear fit cannot.
- **Output:** a small **correction** (position + orientation) relative to the commit
  pose. Square-to-user orientation stays task-defined; roll tolerance stays large.
- **The sensing-realism velocity ablation (downsample/latency/dropout the velocity
  channel to deployment-tracker statistics) becomes load-bearing, not a check.**
  Velocity now carries the *timing* signal, and the deployment tracker runs
  ~20–26 Hz with latency and dropout against the 240 Hz Vicon derivatives the corpus
  numbers are built on. Price it before committing `[pos,vel]`.
- **Coverage largely stops being a data-volume problem.** The DMP absorbs gross
  placement, so the KMP spans only **displacements around an arbitrary nominal** —
  low-dimensional, which 5 subjects sample densely rather than thinly (the earlier
  concern was that un-clamped standoff plus a free meeting point would expand the
  input space faster than 5 subjects could cover it; that concern applied to a
  full-placement model, not to a bounded correction).
- **The arm-length residual is moved, not solved.** Reach shape and stature now
  determine *where the commit pose lands* — a geometry problem with a measured
  answer rather than a learned one. That is the "measure the body, don't model it"
  discipline this project treats as its strongest contribution, so the **seam
  placement is itself a contribution**, not a retreat from one. Keep the track-D body
  markers (torso + upper-arm clusters, functional shoulder-centre calibration).

## The NEW failure mode (the one the protocol must be designed against)

The old collapse (documented externally on the 98-demo corpus) was *"output does not
vary with input"* — a stereotyped, standardized controlled side that endpoint-follows
the touch geometry. The residual collapse here is **"input does not vary after
commitment"**: if the OA presents a fist and holds still, the correct correction is
**zero on every demo**, the KMP learns ≈0, and the system is the endpoint-follower
with extra machinery. Same emptiness, different mechanism — and this one **is
capturable**:

- **Present-then-adjust is mandatory.** The OA presents, *then* moves — raise, shift,
  lean in, withdraw slightly. This is an instruction that does **not** fight
  participant habit, unlike "vary your comfortable meeting point across takes."
- **Include a fraction of no-adjustment demos**, or the map acquires a standing
  correction bias.
- **Restate the standing monotonicity exclusion for kinesthetic capture.**
  Overshoot/correction/hunting during a kinesthetic demo revisits the same observed
  hand position with different EE poses, which makes the map multi-valued and lets
  the kernel average distinct modes into mush. Adjustment demos are deliberately
  non-monotonic *in the old sense* (the fist genuinely moves after commit);
  multi-valuedness is now guarded by velocity in the input instead. **Exclude only
  hunting *within* the correction** (the operator revisiting the same displacement
  target with different paths), not the deliberate presented-then-adjusted motion.
- **Operator lag is more tolerable here for placement, LESS for timing.** In a
  stateless position→pose map, backdrive operator lag (~150–300 ms) renders not as a
  timing error but as a spatial bias: at observed position *p*, the demonstrated EE
  is wherever it was some time earlier along its own path, so the map under-leads.
  That bias **scales with speed and decays toward zero as both parties slow** — which
  is why it was judged tolerable for *placement* (a held terminal pose is nearly
  unbiased). Placement is no longer the object of study here: a 150–300 ms lag hits
  the **hold/go decision** directly and does **not** decay with speed the same way.
  Treat the operator-lag measurement (per-demo cross-correlation of OA fist velocity
  vs EE velocity) as a **gate on the timing claim specifically**, not just a
  documented price, and keep any available human–human timing reference (e.g. the
  98-demo corpus's controlled-launch-distance statistics, which showed the launch was
  distance-keyed per subject even though placement was not reactive) as a **measured
  reference**, not a training source.

## Hierarchical KMP — settled, and the dismissal is now cleaner

Source: Qian, Yue & Bai, "Hierarchical kernelized movement primitives for learning
human-robot collaborative trajectories in referred object handover," *Applied
Intelligence* 55:38 (2025) — **not in this repo**; summarized here in full because the
paper itself is external.

**Take the capture design, not the model.** The paper trains on 8 spatial subregions
× 5 trajectories each, with leave-one-out CV over all 40 — i.e. **stratified
subregions with deliberate repeats**, not free sampling of wherever a hand happened
to reach. That is published support for the cell/repeat structure this project's
capture protocols use, and against a freely self-selected meeting point (which tends
to collapse to one region per person).

- **Its "subregion transform" is the IDENTITY in commit-relative coordinates.** The
  paper's second-level KMP exists to map a baseline-subregion relationship onto a new
  subregion via a rigid transform (rotation + translation) fit from one demonstration
  in the new region. In commit-relative coordinates that transform is trivial by
  construction, because every demo is already expressed relative to its own local
  origin. So the second level is being **done by the frame definition**, not
  declined — a stronger statement than simply "our origin already does this."
- **Its Assumption 2** — that human hand start points differ across subregions but
  reach lengths are approximately equal, because people minimize effort — is the
  published form of "self-selection normalizes comfortable extension." The two
  stature-outlier subjects on the 98-demo corpus (approach-axis reach extent measured
  at ×1.29 and ×0.68 of the group mean, in opposite directions) are a **measured
  falsification** of that assumption on atypical bodies, in a way that a single
  anthropometric scalar (head height) does not predict. Useful as a citable
  counterexample, not as a reason to adopt the paper's scaling layer.
- **Do NOT port the model.** It is **position-only**, there is **no contact event**
  (the paper's ground truth stops at the hand-EE intersection point), and there is
  **no timing content anywhere** in its evaluation (success is defined as smooth
  acceleration under a fixed bound plus endpoint error under 4 cm, which sits at the
  top of this project's own in-family accuracy floor and is generous precisely
  because a receiving human closes the position loop). It is silent on both things
  this project now cares about. Its via-point/goal-conditioning idea is
  implementable inside a plain KMP, but functionally *is* the endpoint-follower
  described above wearing a KMP architecture — score any such variant against the
  DMP-alone comparator, don't adopt it as *the* model.

---

# TRACK C RE-ANALYSIS under the commit-relative framing (2026-07-29) — **DONE 2026-07-30**

> **STATUS: COMPLETE.** This study ran and delivered its results (`kmp_development.md`
> §25). The headline: **express the KMP OUTPUT commit-relative, not in
> `interaction_origin`** — the 2×2 localises the effect entirely to the output side
> (input-only **+14.9 mm, hurts**; output-only **−24.1 mm**), because the head-anchored
> frame was re-expressing a world-stereotyped output through five per-person frames and
> **manufacturing cross-person variance that is not physically there**. Mechanism: OA
> head **yaw** through a 0.468 m lever (yaw spans 7.7° between subjects, 21.7° across
> takes → 63–177 mm of CA-target displacement). Freezing yaw cuts `fb0710b` 81.2 → 42.8 mm;
> freezing *position* makes it worse. **General principle earned here: spend frame
> quality on the OUTPUT side first** — a displaced query still lands near the right
> answer because the map is smooth; a wrong output frame passes into the predicted pose
> 1:1. **Two cautions that travel with the numbers:** the track-C CA reference is
> **pinned** (31 mm pooled dispersion), so K is close to a session-constant world frame
> and much of its win is the pinning showing through — do **not** read it as "the commit
> frame generalizes"; and the `Kin` arm was **confounded** (commit input paired with the
> broken head output) and its input-side reading is **withdrawn** — the clean test, with
> output held commit-relative, reverses it. **Do not re-open this corpus.**

> **EXTERNAL-DOCUMENT NOTE.** `kmp_development.md` is the workspace's outbound
> decision record and lives **only in the claude.ai project** — not resolvable from
> this local workspace. This section inlines everything from it that the plan below
> depends on. When this study runs, its write-up belongs in `kmp_development.md`
> (see "Sequencing" below) — but that write-up is an *export*, not something this
> workspace can read back.

*An offline study on the **98-demo / 5-subject corpus already in hand**. No new
recording, no robot, no live mocap; existing loaders and QC. It runs **before** the
track-D kinesthetic pilot, and its job is to **price the architecture change and
parameterize the next protocol** — not to validate the architecture. Asymmetric as
always: it can **falsify** and it can **parameterize**; it **cannot confirm**.*

## Why the old corpus became informative again

The reframe that unlocks it: **the corpus already contains a commit→contact
segment.** In that capture, the controlled agent (CA) started every take with fist
outstretched at one pinned reference position, and the observed agent (OA) converged
on it. That pinned reference is a crude, fixed-in-advance stand-in for a commit pose.
A previously-run confound-guarded analysis on this corpus found that the CA's
**launch timing** — the inter-fist distance at which the CA began moving — was tight
per subject (SD 16-50 mm) and weakly predictable from the OA's approach features (R²
≈ +0.20), while the CA's **contact placement** was not predictable from the approach
once the "two fists end up in the same place" tautology and per-person identity were
both controlled for (within-subject R² ≈ -0.03 for placement). So: **the timing
channel showed a real, if weak, signal; the placement channel showed none.** The
segment the KMP would now own — commit-relative fine adjustment and hold/go timing —
**exists, at least in timing form, in this data.**

The corpus was fatal for *placement* reactivity — and placement is exactly the part
now assigned to the DMP. So the seam change moves this corpus from **"wrong data" to
"partially right data"**: a pinned endpoint is far less damaging once the endpoint is
no longer the learned quantity. This is the cheapest information available anywhere
in the project right now, and it is available **before** a session is booked.

## Desired outcomes (three, in priority order)

1. **Price the proposed input: does `[separation, closing speed]` predict CA
   motion state (speed / hold-vs-go), WITHIN subject, timestep-wise?** This is the
   hold/go controller question and the highest-value analysis available on existing
   data. The launch-timing result above gives it a **positive prior**. *Desired
   outcome:* a mechanism-backed answer on whether the timing decision is learnable
   from the proposed 2-channel input **before paying for a capture designed around
   it**.
   - **Both confound guards used in the original analysis apply here, unchanged and
     mandatorily**: (a) score against a **de-tautologized target** — for a timing
     quantity like CA speed this mostly avoids the touch-geometry tautology that
     applied to *position*, but check explicitly, since CA speed could still
     covary with time-to-contact, which is itself touch-geometry-determined; (b)
     **within-subject blocking** — a pooled fit's neighbours are mostly same-subject,
     so a pooled R² mostly measures per-person means, not reactivity. Either guard
     missing makes the claim inadmissible.
   - Report R² per subject and pooled-with-blocking, **alongside output dispersion**,
     so "R² ≈ 0" reads as *"nothing to explain"* and not *"the fit failed."*
2. **Parameterize the next protocol from correction-space geometry.** Distribution of
   **(contact pose - commit pose)** in magnitude and direction, per subject and
   pooled. *Desired outcome:* measured numbers, not intuitions, for (a) the back-off
   distance **`d`** and its stratification range, (b) the **adjustment-cell grid**
   (direction × magnitude) the present-then-adjust protocol must span, and (c) a
   **quantitative meaning for "materially above the noise floor"** in the track-D
   pilot gate. Same role a task-tolerance study plays for grounding a threshold —
   turn a design constant from intuition into a measurement.
3. **Dry-run the commit-relative reframe and the correction-space scorer on real
   data.** Build them as **siblings** of the existing fist-bump dataset loader and
   scorer (do not modify either — see "Sequencing" below) and exercise them on 98
   demos whose origin-frame answers are already known and can be used to sanity-check
   the new code. *Desired outcome:* the track-D analysis path is built and behaving
   **before** the pilot bag arrives, so the pilot is a data question and not
   simultaneously a code question. The one-person pilot is the highest-leverage
   scheduling decision available and must not be spent debugging a loader.

## What this re-analysis CANNOT confirm (state this wherever the numbers appear)

- **It cannot establish correction / placement content.** Both ends were pinned (CA
  to a fixed reference, OA converging on a pre-declared point, standoff clamped), so
  **correction-magnitude variance is near-floor by construction**. A null here is
  **predicted by the protocol** — evidence about the corpus, not about the
  architecture. Do **not** report small correction variance as "the KMP has no job."
- **The commit pose in this corpus is world-pinned, not fist-derived.** The new
  architecture derives commit from the observed fist at trigger time. The
  commit-relative reframe on this data is therefore an **approximation of the new
  geometry**; numbers carry that mismatch. Good enough to parameterize; **not
  comparable to any track-D number** (track-D numbers additionally carry an
  unquantified Vicon→robot-base registration term that this corpus does not have).
- **A positive timing result does NOT substitute for the track-D pilot gate.** Any
  coupling found here belongs to a **human** CA under a **pre-declared** meeting
  point. It says nothing about whether a **kinesthetically taught** CA tracking a
  **self-selected, moving** target reproduces it — operator lag hits the hold/go
  decision specifically and does not decay with speed (see ARCHITECTURE UPDATE,
  above).
- **Corpus fatigue is real and the multiple-comparisons budget is spent.** This data
  has now been mined by the 5-subject leave-one-subject-out evaluation, a
  training-diversity ("person curve") ablation, a `[pos]` vs `[pos,vel]` input
  ablation, an offset/scale cross-user decomposition, and the reactive-content audit
  referenced above. Anything found now is **hypothesis-generating, not
  confirmatory**. **Freeze thresholds and the feature/target definitions into the
  output JSON before running**, and label the exploratory status wherever it is
  written up.
- **It cannot price the registration residual or the operator lag** — both are
  robot-side and unrecorded here; they belong to track D's own open items.
- **It does not reopen the 5-subject GO verdict, and it does not re-litigate the
  offset/scale or reactive-content findings.** Those diagnoses stand; this is a
  **re-scoring of the same corpus under a different seam**, not a correction to them.

## What WOULD falsify — the cheap kill, and why it runs first

If within-subject CA-motion-state R² on `[separation, closing speed]` is ≈ 0 **while
CA speed dispersion is genuine** (i.e. there *is* something to explain), then the
proposed 2-channel input is **insufficient for the timing decision**, and the options
are a richer input (observed acceleration; early-approach features for anticipation
via hindsight relabeling — labelling early-reach hand states with the demo's actual
recorded contact outcome rather than with a lagging operator's motion, so the
anticipation signal is immune to operator lag) or an honest statement that the timing
claim is not reachable with this input. **That is a cheap falsification of the input
spec, and it is the entire reason to run this before the capture** — it tells you
which result you are building toward before committing a capture session to it.

## Sequencing, cost, and where the result goes

- **Runs in parallel with track-D's calibration-pipeline build-out** — different
  data, different code paths, no contention. Both precede the kinesthetic pilot.
- **Cheap by construction:** existing corpus, existing QC/manifest, existing loader;
  the only new code is a commit-frame adapter and a correction-space scorer, both
  built as **siblings of the existing track-C dataset loader and scorer, not edits to
  them** — every prior track-C number must stay reproducible unchanged.
- **This is exploratory, not part of the offline evaluation spine below** (see the
  scope note at the start of CURRENT FOCUS) — an existing-data result that motivates
  the next capture at no data cost, but it must not displace or be confused with the
  offset/scale + representation work that *is* part of that spine.
- **Outbound:** when it runs, its write-up (with the frozen definitions, the three
  outcomes, and the cannot-confirm list intact) is external content for
  `kmp_development.md`, not something stored only in this file.

---

# FORMER CURRENT FOCUS (2026-07-21) — offline cross-user generalization & representation study

> **NO LONGER THE LIVE WORK (2026-07-31).** This study is **complete**, its verdicts
> stand, and it is what **parameterized the D1 protocol** now being scored (the
> correction-magnitude range behind `d`, the arm-length verdict behind the marker set,
> the §23 confound guards behind the reactivity gate). The live work is **TRACK D — D1
> INTERACTION CORPUS**. Read this section as **background and as the source of the
> constants and guards D1 inherits** — not as a task list.

> **SCOPE NOTE (2026-07-29):** this section's **diagnoses stand unchanged** (the
> honest re-characterization, §22 offset/scale, §23 reactive content) and remain the
> September spine. What is superseded is its **architectural framing**: the model is
> no longer an end-to-end reactive map in `interaction_origin`, and the
> representation question below is answered differently by the commit-relative frame
> (see ARCHITECTURE UPDATE). Read the representation discussion as *why the origin
> frame was insufficient*, which is the argument for the new frame.

*The active work and the September offline-paper spine. Track C's 5-subject LOSO
is done; this is what comes next on the **same data**, plus the spec for the set
that would make the result definitive. It uses the track-C data-handling
invariants unchanged; it questions only the input **representation**, never the
data pipeline. Paper strategy: `deployment_and_publication_plan.md` (EXTERNAL —
in the claude.ai project, not this repo). Corpus: `kmp_development.md` §18.*

> **STATUS (2026-07-21) — Tests 1–3 RAN; the diagnostic below is ANSWERED. Do not
> re-run as if open.** Full plan + numbers: `notes/CROSS_USER_SCALING_PLAN.md`;
> condensed writeup: `kmp_development.md` §22; scripts registered in the reuse
> table (`offset_scale_decomp.py`, `loso_scaling_ablation.py`,
> `frames/handrel.py::relational_input`). **Outcome:** the two stature outliers
> fail by *different* mechanisms — **fb0710 offset-dominated** (75 mm whole-traj
> translation), **fb0710b a stature-ORTHOGONAL reach-shape** anomaly. **Head-height
> scaling does essentially nothing** (flat ±6 mm; 0 mm on fb0710b). **Relational
> `p_obs−p_ctrl` is double-edged** — cuts pos_rmse everywhere but its pos@contact
> benefit is capped/inverted by the **clamped standoff** (it discards the
> body-displaced endpoint the clamp creates: −41 mm on fb0710b but +18 mm on
> fb0708). **Verdict = branch 3: the residual is arm-length-shaped and NOT closable
> on current data → the next capture must MEASURE THE BODY (shoulder/upper-arm
> markers) and UN-CLAMP STANDOFF.** Scope: n=5, 2 real outliers — a mechanism-first
> diagnosis that specifies the next dataset, NOT a solved cross-user method. The
> per-track machinery below is what the study built on and remains valid.*

## Honest re-characterization of the 5-subject LOSO (read before citing those numbers)

The 5-subject result (`kmp_development.md` §19) is **weaker than "passes all gates"
implies and must not be written up as a strong generalization result.** Two
structural facts about the corpus cap it:

1. **The demonstrations are near-uniform.** Interpersonal distance (standoff) is
   **clamped by design** (track-C invariant 7, floor tape), and each person's
   trajectory is **near-constant across their own takes** (low within-person
   variation). The corpus is effectively **5 near-delta per-person trajectories at
   one standoff.** "Cross-user generalization" measured on it is **interpolation
   among 5 similar points**, not evidence of generalizing across bodies/behaviours.
   It also starves the eq.26 covariance / GMR front-end, which needs genuine
   within-condition variation to mean anything (§14).

2. **It transfers where people are similar and fails where they differ.** The
   person curve saturating by k=2–3 reads more honestly as *"two bodies already
   span this corpus's small cross-person variance"* — the data does not **stress**
   cross-user generalization. The one place real body-geometry variance appears —
   the two stature outliers — is exactly where it fails (flat in k, pos@contact
   84–154 mm). Absence of a stressor plus failure on the one real stressor is **not
   a generalization result.** Same trap as the eBIP handover: modestly beating a
   mean/kNN baseline on a stereotyped low-variance interaction says the task is
   easy, not that the method generalizes.

**Claim ceiling on current data:** *"the port works; reactive position transfers
among similar bodies at fixed standoff; task-defined orientation is identifiable
and in tolerance; degradation is covariance-flagged"* — a feasibility + methodology
result. It does **not** support *"reactive KMP generalizes cross-user."* The
September paper must **earn** that claim via the representation work below and, for
a definitive version, a better set.

## Reactive-content audit — how prescribed was the controlled side? (NEW diagnostic, 2026-07-22)

> **STATUS (2026-07-22) — RAN; hypothesis CONFIRMED.** Script
> `experiments/reactive_content.py` → `notes/fistbump_loso/reactive_content.json`/`.png`
> (registered in the reuse table; frozen feature/target defs logged in the JSON).
> **Result, after stripping two confounds a naive R² falls for:** (1) the controlled
> contact *position* looks highly predictable from the observed approach (LOO-R²
> +0.92) but **89 % of that is the fists-touch tautology** — the controlled fist is
> where the observed fist went *because they touched*; predicting the meeting
> endpoint is not reactive content (it is the endpoint-following a geometric
> settle-and-drive policy also does, §"Making the meeting-point variation the RIGHT
> variance"). (2) The de-tautologised target — controlled pose **relative** to the
> observed fist (the square-to-user offset, Variant-B target) — scores pooled R²
> +0.58, but that is **per-person donning/identity** (rel-orient variance is 82 %
> between-person; kNN's pooled neighbours are same-subject). **Blocking per-person
> identity (within-subject), the reactive content is ABSENT: within-R² ≈ −0.03**
> (OLS and kNN agree — no hidden nonlinearity). So for a *fixed body* the
> square-to-user pose does **not** track the approach → the controlled side is a
> stereotyped constant-output that endpoint-follows the observed fist == a
> **constant-output regressor in costume**, exactly as hypothesised. **Timing split
> (coupling spot-check):** launch-distance is *tight per protocol subject* (sd
> 16–50 mm; pilot loose at 262 mm, different protocol) and weakly approach-predictable
> (R² +0.20); meet-duration is noise (within ≈ pooled 120 ms, R² −0.11) → the CA was
> distance-keyed in *when* it launched but **stereotyped in *where* it ended**, the
> predicted when-not-where split. This is the quantitative justification for the
> OA-leading recapture; it does **not** retract GO (scope guard below).

The §"Honest re-characterization" facts (clamped standoff + near-delta per-person
trajectories) have a sharper consequence for the KMP than "low variance," and it is
the load-bearing reason to rethink the **capture**, not just the representation. The
KMP fits observed-fist state → controlled pose as a **function**; that function
carries *reactive* content only if the controlled output **varies with the input
across demos**. In this corpus the controlled agent raised its fist to the **same
fixed reference** every take and standoff was clamped — so the controlled-side output
is near-constant and the map being fit is **output ≈ const**. A KMP (Variant A
specifically) then reaches near-floor error by predicting the mean, because the mean
*is* the answer. This is exactly why absolute Variant A sat near-floor in §19–20:
predicting a constant is trivial and is **not** evidence of reactivity. It is the
eBIP-handover trap (re-characterization fact 2) in a new guise — beating a mean/kNN
baseline on a stereotyped low-variance **output** measures task easiness, not
reactive generalization.

**Quantify it before the next capture — the number is both the redesign
justification and the baseline the next set must beat.** Metric = fraction of
controlled-side variance explained by the observed input:

- **Regress controlled *contact pose* (position + orientation) and *contact timing*
  on observed-agent approach features** — observed-fist start offset in
  `interaction_origin`, approach bearing/direction, incoming speed, and the
  distance-keyed launch trigger — over the 98-demo corpus, per-person and pooled.
  Report explained variance (R²) per output dimension. **[DONE — `experiments/
  reactive_content.py`; but the honest number required de-confounding: the raw
  contact-*position* R² is dominated by the fists-touch tautology, and the relative
  (square-to-user) pose R² is dominated by per-person identity. The reactivity read
  is the WITHIN-SUBJECT relative-pose R² ≈ 0. See STATUS block above.]**
- **Expectation: small.** The controlled side was pinned to a reference, so most
  controlled-pose variance is take-to-take + donning noise, not observed-input-
  driven. If explained variance is ≈ 0, the "reactive KMP" on this data is a
  **constant-output regressor in costume**, and a reviewer can say so out loud. That
  number is the quantitative justification for the OA-leading redesign below.
- **Separate timing- from placement-reactivity via the coupling spot-check**
  (track-C QC: controlled-fist launch trigger vs observed-fist distance). A tight
  launch-distance distribution means the CA was distance-keyed in *trigger timing*
  but still *stereotyped in placement* — reactive in *when* it moves, not in *where*
  it ends. Report the two separately; they are different claims and the next protocol
  needs both.

**Scope guard — this does NOT retract the GO verdict.** Pinning the controlled side
was not a mistake: it is what made the orientation verdict *identifiable* and the
gates pre-registrable (§17, the Phase-1→Phase-3 payoff — the controlled side had to
be held constant to isolate the cross-user *orientation* question). The audit bounds
what GO covers; it does not overturn it. What a standardized controlled side simply
**cannot** demonstrate is reactivity, because reactivity was held constant —
pos@contact is the *only* reactivity-earned metric in the corpus (§20 limitation 5),
and it is thin. The next set's job is to restore observed-input-driven output
variance; this audit is the offline result that motivates it.

## Load-bearing diagnostic: is the cross-user residual OFFSET or SCALE? (first task)

Cartesian fist-in-head-frame generalizes poorly because `interaction_origin`
cancels **stance** (head-anchored, yaw-only) but **not** where the fist sits
relative to the body — which varies with arm length and build. A cartesian fist
trajectory in a head frame **conflates "where the interaction goes" with "whose
body this is."** The outliers fail because their body geometry puts their
trajectory off-support in that frame.

**This updates the earlier "no per-user position residual left to generalize"
conclusion** (one-level-hierarchy section): that was a **BH1/BH2 handover** finding
(y-extent ratio ≈ 1.07, n=2) and **does not transfer to fist bump** — the outlier
miss is direct evidence the head-origin does *not* fully cancel body geometry here.
The one-*level* conclusion (no 2nd KMP layer) survives; the *premise* that nothing
is left to cancel does not.

**Run the §7.2 decomposition on the fist-bump data — it gates the representation
direction.** Per agent, onset→contact fist trajectory in `interaction_origin`;
per-axis extent + start/contact positions; then per held-out person compare best
**translation-only** alignment vs best **translation+scale** alignment against the
training mean:

- **Offset-dominated** (translation-only already aligns) → a **relational /
  translational encoding fixes it, and is testable NOW** (relative inter-fist frame;
  both fists tracked). Strong September result achievable on existing data.
- **Scale / body-geometry-dominated** (extent ratios track the person) → needs
  **anthropometric normalization**; the only body scalar in current data is
  **head-height** (`Hat_Observed`, stature proxy), so a partial test is possible,
  but true **arm-length normalization needs body markers the current data lacks**
  → September result becomes *diagnosis + best-available (head-height) rep + spec
  for the definitive set.*
- **Both** → need both; honest September paper = decomposition + best-available rep
  + definitive-set spec.

**Do not inherit the handover answer.** Handover was offset-dominated, making scale
the *wrong* model that *amplified* error on de-normalization (§7.2). Fist bump has
both agents moving and standoff clamped, so the relevant offset is body-geometry-
driven (where each fist starts/meets relative to its own head). **Measure it.**

Also parameterize the residual by head-height: does offset/scale correlate with
stature *after* accounting for distance-to-support? If the outliers' residual
tracks head-height, the body-geometry mechanism is confirmed and the body-tracking
spec is justified. This is the **legitimate offline-covariate use of body size —
never a runtime input** (one-level section).

## Can individual user profiles be accounted for on THIS data? (yes — and it doubles as a marker-requirement test)

**Yes, the characterization completes on current data — because the profile enters
the model through exactly one channel.** Arm length and build reach the output only
by shifting and scaling the observed fist trajectory in the origin frame; there is
no back-channel from the body to the target except via the fist. So the fist (+head)
data already contains the profile's *entire footprint* on the system — you do not
need a shoulder marker to see the arm's effect, because the fist trajectory **is**
that effect. What current data cannot do is normalize a reach/scale residual that is
**orthogonal to head-height** — that specifically needs an arm-length measurement you
don't have. But the study *diagnoses* that case cleanly rather than dead-ending: it
tells you you're in it and names the missing marker.

**"Account for a profile" must mean DISSOLVE it via a person-invariant
representation, never IDENTIFY the person and correct per-user** (the forbidden
enrollment path, §7.1). Two dissolving mechanisms are testable now, no body markers:
the **relational / inter-fist encoding** removes the *offset* footprint by
construction (re-expresses the interaction fist-relative-to-fist and pins contact =
zero separation person-invariantly — exactly where the outliers miss); **head-height
normalization** removes a *scale* residual *iff* that residual correlates with
stature.

**This whole study is simultaneously a test of whether further tracked anatomical
markers are required.** It returns one of three verdicts, and the third is itself the
deliverable:

1. Relational encoding flattens the outliers and the degradation shape is smooth →
   **profile accounted for by reframing; NO further markers needed.**
2. Head-height normalization is what works → **accounted for by one zero-enrollment
   scalar already in hand; NO further markers needed** (validates origin-height).
3. Neither works and the residual is orthogonal to head-height → **not accountable
   on current data; arm-length (a shoulder/upper-arm marker) is the identified
   missing measurement** → the definitive-set body-tracking spec is justified by
   evidence, not assumption.

### The four tests (run 1–2 before the ablation — they decide which verdict you're heading for)

1. **Offset/scale decomposition** (the §7.2 probe above). Per held-out person, align
   their onset→contact fist trajectory to the training mean under translation-only vs
   translation+scale; compare residuals and per-axis extent ratios. → *the geometric
   type of the profile footprint: offset, scale, or both.*
2. **Head-height correlation.** Regress each person's offset/scale residual on
   head-height, partialling out distance-to-support. → *whether the one body scalar
   you have captures the profile — i.e. whether head-height normalization is even
   viable, and whether an orthogonal (arm-length) residual remains that would require
   a new marker.*
3. **Representation ablation, LOSO, outliers watched explicitly** (next section).
   Baseline vs relational vs head-height-normalized; primary metric = pos@contact on
   the held-out person, especially the two stature outliers. → *which representation
   moves the outliers on-support, not just the mean.*
4. **Distance-to-support shape** per representation. → *smooth curve (profile
   dissolved into a task parameter — the architecture's claim) vs cliff (profile
   still an identity term).*

Tests 1–2 are the cheap decision procedure; run them first — they point at verdict
1/2/3 (and therefore at whether new markers are needed) before you invest in the
ablation.

## Representation ablation (current data, LOSO, thresholds-before-results)

Baseline = the settled invariant-5 input (fist pose in head-anchored
`interaction_origin`) — the control that makes any win interpretable; do not drop
it. Test augmented/alternative INPUT representations against it, and **watch the
outlier folds specifically, not the mean** (the mean hides the failure that
matters):

- **Relational / inter-fist encoding** — observed fist relative to controlled fist
  (distance, closing velocity, bearing). Computable now (both fists tracked), and
  the most person-invariant encoding because the interaction *is* two fists meeting,
  not one fist's absolute location. Promotes the distance-keyed-coupling principle
  to the input representation. **Note it makes the map a feedback law** (output
  depends on current EE via the relative input) — *more* appropriate for reactive
  control, not a defect; adopt deliberately. Deployment-realizable (observed from
  tracker, controlled from robot FK).
- **Head-height (origin-height) as an offline covariate / optional single scalar** —
  the only anthropometric quantity available now; generalizes §21 #7. Passes the
  runtime filter (measured at onset, zero enrollment) *if* it survives as a feature.
- **Richer body-relative frames** (torso/shoulder; better "square-to-user" than
  head-yaw) **are not testable now** — no body markers — deferred to the better set.

If an augmented representation wins, invariant 5's input frame is updated (with
flagging). Testing alternative input encodings against the invariant-5 baseline is
licensed research, not a violation — the baseline is the control.

## Runtime admissibility filter (what a winning representation must satisfy to deploy)

Offline, investigate freely. Anything that would become a **runtime feature** must
pass: **measurable at interaction onset with ZERO enrollment**, and preferably **one
or two anthropometric scalars** (arm length, shoulder/origin height) used for
normalization — **not a dense continuous skeleton input.** The scalar version keeps
the §7.1 zero-per-user-identification property, tracks far more robustly markerless
at deployment (torso/shoulder track better than fine hand pose), and generalizes
origin-height into a small measured-body vector. **A dense-skeleton input would win
offline and hurt live** — treat any offline-only skeleton win as a diagnostic, not
a deployment recommendation.

## Settled interaction-structure decision (2026-07-22): the OBSERVED agent LEADS

> **REVERSED BY WHAT WAS RECORDED (2026-08-13). This decision did not survive, and the
> reversal is deliberate rather than an oversight.** Both D1 and D2 are
> **controlled-agent-led**: the robot presents a derived offer and holds, and the human
> approaches from rest. The reasoning that replaced OA-leading: it **matches deployment**;
> it keeps the rest→commit traverse out of the training segment **without filtering**;
> and D1 measured **genuine mutual convergence under CA-led capture** — an
> experimenter-imposed commit displacement is absorbed ≈50/50 at r ≈ 0.9, so the
> controlled side already co-adapts without inverting the lead.
>
> **What actually fixed the mean-locking problem this section was written to solve was
> not the lead — it was the commit.** Track C's controlled side was a constant-output
> regressor because it was pinned to a fixed reference with standoff clamped. D2 breaks
> that by making the **commit itself the perturbation instrument** (lateral/vertical/
> oblique δ, stratified back-off `d`, per-take derived placement from the live body), so
> the controlled output varies for a *measured, exogenously assigned* reason. **The
> diagnosis in this section stands; the prescription was replaced by a better one.**
>
> Read everything below for its diagnosis of the track-C defect — that content is intact
> and is why D2 exists. **Do not read it as a description of how any corpus in this
> project was captured.**

> **AMENDED (2026-07-29) by the ARCHITECTURE UPDATE.** OA-leading **stands** — it is
> still the structural fix for §23. Three things change. (i) **Capture modality is
> settled as kinesthetic**, not human–human: the paragraph below argues for
> human–human because the CA anticipates with zero operator lag, but a human CA's
> timing is calibrated to a *human* arm and is **robot-infeasible**, and retargeting
> it requires time-scaling that destroys the thing it was captured for. Kinesthetic
> gives lagged-but-feasible timing; human–human timing (e.g. §23's launch-distance
> distribution) is retained as a **measured reference**, and the demonstrated-vs-human
> timing gap is itself a goal-(2) contribution. (ii) The **MOVER-vs-RECEIVER question
> below is answered**: the robot actively meets, but the meet is **decomposed** — DMP
> to a commit pose, KMP for the contact segment. (iii) The required output variance is
> no longer varying *meeting point* (the DMP absorbs that) but **post-commit target
> motion** — see the next section's amendment.

Direct consequence of the reactive-content audit. In the 5-subject corpus the
controlled agent raised to a fixed reference and the observed agent moved to meet it
— which prescribed **both** sides (CA → a constant; OA → "move toward the fixed
fist") and left almost no observed-input-driven variance in the output. Fixing the
CA start also throws away the one thing human–human capture uniquely buys: a
controlled side that **anticipates naturally with zero operator lag** (§16). The last
set therefore paid the human–human capture cost without collecting its benefit.

**Next set inverts the lead: the observed agent INITIATES and drives the meeting
geometry; the controlled agent starts from a NEUTRAL REST and reacts.** The observed
agent's varying start position, approach angle, height, and speed become the reactive
signal — precisely what a deployed robot must respond to — and the controlled agent's
contact pose and timing now genuinely depend on the observed input, restoring the
output variance the audit found missing. Because the controlled side is a freely
anticipating human, this is also the argument to keep **human–human** capture for the
next set rather than backdrive (the anticipation is the point; §16).

**Stage the un-prescribing by CLAIM, not all at once** (asymmetric-gate discipline —
detonating every control simultaneously yields uninterpretable data). Retain one
standardized/frontal cell for continuity with the frozen n=5 thresholds, then add
cells that each introduce ONE controlled source of variance tied to a specific
contribution: varying meeting point → placement reactivity + the §21 #1 positional
tolerance; approach angle → the regime where Variant B earns its margin (§20
limitation 3); speed/timing → `[pos,vel]` and anticipation (§16, §19). **Un-clamp
standoff and add shoulder/upper-arm markers throughout** (§22 verdict). The concrete
staged sequence is maintained in `deployment_and_publication_plan.md` (EXTERNAL) and
reproduced for the capture crew in the next-capture protocol doc.

**One decision sits upstream of the whole protocol: is the robot the MOVER or the
RECEIVER at deployment?** If deployment is "human walks up and bumps the robot's
stationary offered fist," the robot is a passive receiver, a geometric offer-and-hold
policy suffices, and the KMP has no job (the §15 "static handover is deprioritized"
logic applies to a static bump too). The reactive KMP earns its place only if the
robot **actively meets a varying, moving human fist** — interception with timing. If
a single bump is too brief to carry that even after un-prescribing, the **high five**
(a swing trajectory: DMP approach + KMP contact segment, §15) or a meet-in-motion
bump holds more reactive content and is the better vehicle for the reactivity claim.
Settle the robot's role first; the protocol falls out of it.

## Making the meeting-point variation the RIGHT variance (2026-07-22)

> **AMENDED (2026-07-29) by the ARCHITECTURE UPDATE — the required variance moved.**
> Under the DMP/KMP seam, **meeting-point variation is absorbed by the DMP** (the goal
> is set from the observed fist at commit), so it no longer supplies the *learned*
> component's variance. What the KMP needs is **post-commit target motion** —
> present-then-adjust. Two reasons this is an improvement, not a loss: it is an
> instruction that **does not fight participant habit** (unlike asking someone to keep
> changing where they find it comfortable to bump, which yields between-person spread
> and near-zero within-person spread — the worst case for the within-subject gate);
> and it makes the reactive signal a **live, moving** target rather than a
> once-per-take endpoint choice. The "early predictability / not endpoint-following"
> argument below is **still the right test** and transfers directly: the discriminating
> property is now whether the *correction* tracks the observed motion after commit.
> Keep varying the meeting point anyway — it is what stratifies the commit pose and
> the back-off distance `d` — but score it as coverage, not as reactivity.

Varied meeting point is the strongest, most task-appropriate variance source for the
OA-leading set — it is exactly the axis a deployed robot must react to. Two conditions
keep it from quietly collapsing back toward the near-delta problem the audit flags:

- **Enforce it; don't hope for it.** Left free, an OA gravitates to one comfortable
  meeting point → back to near-delta. Drive it with a per-take cue (a reached-toward
  target / marker / called zone). The variance must be imposed, not assumed.
- **Endpoint variation is necessary but NOT sufficient — the CA *trajectory* must
  depend on the observed input, not just its endpoint.** Moving the contact location
  tests whether the CA *lands* right; the reactive claim needs the CA's *whole reach*
  shaped by the observed approach. If the CA merely servos to wherever the fist ends
  up, that is endpoint-following — which a settle-and-drive geometric policy also does
  (§15) and which does NOT justify a KMP. The discriminating property is **early
  predictability**: the meeting point must be inferable from the OA's *early* approach
  so there is anticipatory signal to learn, not just a moving target to chase. Design
  the OA cue so commit-direction is legible early, and verify offline on the new data
  that CA-trajectory-shape depends on observed-approach features *before* contact, not
  only at it. This is the line between "the KMP earns its place" and "a geometric
  policy would have done this."

**Cross-user reach profile enters through the OBSERVED channel, and this framework
SAMPLES it rather than solving it — which is correct.** Anatomical reach differences
(arm length, build) reach the model only by shifting/scaling the OA fist trajectory in
`interaction_origin` (the one-level-hierarchy point: no back-channel from the body
except via the fist). So different OA reach profiles surface as exactly the offset /
reach-shape variance §22 found the head-origin does not cancel. Unlike the 5-subject
set — where reach-profile variance lived on both sides, confounded, and largely
designed out — the OA-leading set **deliberately samples** it across subjects. That is
the cross-user stressor the last corpus lacked, and it is a feature.

- **Identifiability guard: stratify the meeting-point grid WITHIN each subject.** If
  tall people happen to get bumped at high meeting points, "reaches high because tall"
  and "reaches high because the target was high" are confounded. Give every subject the
  *same* meeting-point envelope, so reach-profile is the residual *after* meeting point
  is accounted for — identifiable, not entangled. This is the fist-bump analogue of the
  §22 discipline (measure the body; don't let stature ride on the task variable).

## Capture modality reconsidered — full-cycle transfer vs anticipation, and a hybrid rig (2026-07-22)

A full CA reach-from-rest cycle is hard to transfer human→robot: retargeting human
kinematics onto the KUKA's 7-DoF structure (joint limits, link geometry, redundancy)
accumulates error over a long trajectory. This reopens the modality question — but the
resolution is *scoping*, not a straight human-human-vs-kinesthetic pick:

- **The reactive model does not consume the full cycle.** rest→raise→approach→contact→
  recoil decomposes: the **raise/approach** (rest → interaction-ready) is single-agent,
  partner-uncoupled → **DMP**, reconstructed to arrive on time, never imitated, needing
  no demonstration in the reactive model; the **interactive contact segment** (the only
  part that must react to the observed fist) is short and local. KMP replaces the
  interactive segment only (standing invariant), so the hard full-reach retarget is
  largely a problem the reactive model doesn't have.
- **The open empirical question that decides modality: how short can the interactive
  segment be and still contain the reactivity?** If the CA commits to the meeting point
  *early* (during approach), a short contact segment cuts off the very anticipation you
  want → more of the reach must go into the KMP → back toward the retarget problem. If
  the reaction is late/local (CA converges only near contact), a short segment suffices
  and the decomposition is clean. This is answerable **offline** — from the
  reactive-content audit and from *where in the CA trajectory the meeting-point
  dependence lives* — and should be checked BEFORE committing a modality, because it
  sets how much trajectory you are asking to transfer.
- **Kinesthetic teaching trades retarget-tractability for anticipation.** Demonstrating
  in robot joint space is already-feasible and smooth (FK), sidestepping retarget
  entirely — but reintroduces the operator lag and off-equilibrium mid-move
  contamination §16 flags, and partially gives up the freely-anticipating CA that
  motivated keeping human–human. Scoped to the short contact segment the lag is more
  tolerable, and §16's hindsight-relabel / DMP-anticipation decomposition is the
  mitigation if it bites.

**The hybrid recording rig (if kinesthetic is chosen).** Kinesthetic teaching also
unlocks a recording structure that directly attacks the §22 missing-measurement
problem. Record **simultaneously** (co-execution, not sequential — §14):

- **Vicon → OA hand + head** — the precise, fast input channel; preserves
  `interaction_origin` construction from `Hat_Observed` unchanged. Keep Vicon here.
- **Robot joint positions → FK EE pose** — the controlled/output stream. Already in
  robot kinematics → **no retargeting**, feasible and smooth by construction.
- **Skeleton-tracker camera → OA body geometry** (shoulder / torso → arm length, origin
  height). The §22 marker the corpus lacked, obtained **markerlessly** — and
  **deployment-realistic**, since the deployed system tracks the human markerless anyway.

Caveats, so the rig doesn't import the track-B failure modes:

- **Skeleton = coarse BODY geometry, NOT a hand replacement.** Markerless is
  noise-dominated for fast precise hand pose (track-B lesson: RGB-D hand ~20–26 Hz,
  dropouts, re-solve flips). Body joints are slower/coarser → robust *for anthropometric
  scalars*. Use skeleton to extract **≤1–2 zero-enrollment scalars** (arm length,
  shoulder/origin height) feeding the runtime-admissible normalization — **never** a
  dense runtime skeleton input (runtime-admissibility filter: a dense-skeleton win
  offline hurts live). Keep the precise input on Vicon.
- **Async multi-stream handling (track-B invariants apply).** Vicon (~240 Hz), FK
  (1 kHz), skeleton (~20–30 Hz) on one bag-receive clock with native timestamps
  retained; build correspondences at export; **smooth the noisy channels (hand,
  skeleton), never the FK**; never interpolate orientation across a tracker dropout.
- **This is a modality shift, not just an added sensor.** It converts capture from
  "human–human, retarget later" to "human–robot co-execution, no retarget" — closer to
  deployment sensing, at the cost of the CA no longer being a freely anticipating human.
  Weigh against the segment-length answer above: if reactivity is late/local, the
  co-execution lag matters less and the hybrid rig is attractive; if reactivity is
  early, human–human capture (accepting the retarget) may preserve more of the
  anticipation the claim rests on.

## What a better-informed recording set needs (the aspects the current corpus lacks)

The corpus's uniformity is the ceiling. A definitive cross-user set must
deliberately introduce the variance the current one designed out — **under the
OA-leading structure above** (the CA reacts from neutral; the OA drives the
variance). In rough priority:

1. **Un-clamp standoff** — vary interpersonal distance across stratified cells (the
   axis invariant 7 clamped). The biggest missing cross-user axis.
2. **Within-person behavioural variety** — each person performs *genuinely
   different* approaches (varied meeting points, heights, speeds), not one habitual
   motion repeated. Reps-per-condition feed the eq.26 covariance; *variety across
   conditions* feeds coverage. Need both — reps of an identical motion do not buy
   generalization.
3. **Stature / arm-length stratification** — recruit deliberately across the
   body-geometry axis that breaks the baseline (§21 #2); 1–2 extreme-stature people
   likely buy more than any modeling change.
4. **Body tracking** — make arm-length normalization and torso-based "square-to-user"
   computable (impossible now: only hand + head are tracked). Either add shoulder/torso
   Vicon rigid bodies, or — if the kinesthetic path is taken — a **skeleton-tracker
   camera** for coarse body geometry (see "Capture modality reconsidered"); the camera
   route doubles as deployment-realistic markerless body sensing, but feeds ≤1–2
   scalars, not a dense runtime input.
5. **Approach-angle variation** — non-frontal bumps, the regime where Variant B is
   predicted to earn its margin over A (§21 #3); pre-register that prediction.

**Data source (settled 2026-07-21; revisited 2026-07-22):** the better set may be
**human–human OR human–robot.** Human–human retargeted is the fidelity gold standard,
but robot-backdrive demos are acceptable despite their lag/inertia timing imperfection,
**because the research contribution is cross-user generalization via imitation
learning, not faithful human–human reproduction.** Prioritize the coverage axes
above (standoff, stature, within-person variety, angle, body tracking) over
human–human timing fidelity — a useful cross-user result on imperfect-timing data
beats an unsuccessful technique constrained to pure human–human capture. **Modality
caveat (2026-07-22):** retargeting a *full* CA reach cycle human→robot is nontrivial
(different kinematics); the trade against kinesthetic teaching and a Vicon+skeleton+FK
hybrid rig is worked in "Capture modality reconsidered" above — settle it against the
segment-length question before capture.

## September scope (offline; small HRI baseline only if it comes free)

Target = an **offline** cross-user generalization result: the offset/scale diagnosis
+ a representation that measurably improves cross-user transfer (**especially on the
stressor/outlier cases**), demonstrated on offline data, which then **motivates** a
future full user study. The **reactive-content audit** belongs to this offline core
— a clean existing-data result quantifying why the corpus cannot demonstrate
reactivity, which motivates the OA-leading recapture with no new data. A **small
human–robot baseline** (n=1 or a handful,
qualitative "the offline-selected representation drives the real arm at all," a few
points) is an acceptable feasibility closer **only if arm integration is trivial
enough not to jeopardize the offline core** — it is not a user study and must not be
scoped as one. No live-mocap / robot / safety-envelope work otherwise (workspace
stays offline).

## Honest risk on the September timeline

If the decomposition returns "offset, like handover," the relational encoding likely
does most of the work and a strong result is reachable on current data. If it
returns "scale / body-geometry," current data can only *diagnose* and partially
address it (head-height), and the strong result waits on the better set — still a
paper (mechanism-first diagnosis + definitive-set spec is publishable in your usual
style), but thinner. **This is exactly why the offset/scale decomposition runs
first** — it tells you which September you are writing before you commit effort.

---

## What track A is for (BH1/BH2 handover POC — paused, kept for resume)

The goal was a **proof of concept that a reactive, receiver-hand KMP works on
the data already in hand** — *not* the full pivot verdict. Concretely, on
BH1/BH2 you can and should:

1. Port the KMP core and prove it correct (letter-G oracle). **[DONE]**
2. Build the eval adapter so KMP numbers are comparable to the eBIP LOO. **[DONE]**
3. Demonstrate that **reactive POSITION transfers** to an unseen participant,
   and that it degrades in the **predictable-with-distance shape** the
   architecture claims (the sharpened §7.2 probe — see below). **[OPEN — the
   resume point]**
4. Build and exercise the **live hand-relative output frame** (Variant B)
   machinery so it is one run away from a verdict when good data lands.
   **[frames DONE; Variant B run OPEN]**

What you **cannot** do on this data is **certify orientation** — and orientation
is the actual pivot verdict. That is deferred to a re-record (see Invariant 1).
So the honest claim ceiling of this POC is *"the port works, reactive position
transfers predictably, the relative-frame machinery is built and behaves"* — it
is **not** *"reactive KMP closes the cross-user orientation gap."*

The gate is **asymmetric**: this data can cheaply **falsify** the direction (if
the port fails, or position/reactive framing don't transfer, or degradation is a
cliff not a curve) but **cannot confirm** it (orientation is unidentifiable
here). Treat a clean position POC as *"not killed, proceed to re-record,"* never
as *"pivot justified."*

---

## Hard invariants — track A (do not change without flagging)

Correctness constraints, not style. If a change seems to require violating one,
stop and surface it.

1. **ORIENTATION is the verdict, and it is UNIDENTIFIABLE on BH1/BH2.** Do NOT
   certify orientation on this data and do NOT lock the orientation threshold on
   it. The reasons are data, not method (§4 of `kmp_development.md`): the
   `Receiver_Hand` marker is a **dorsal-wrist** marker, **inconsistently placed
   across the two users**, never the grasp surface; the segment cutoff is
   **distance-only** (proximity, not a seated grasp); **n = 2, no calibration
   pose**. You may and should still **score orientation separately as a
   diagnostic/feasibility read**, but it is reported, never a pass/fail here.

2. **Score POSITION through the eBIP LOO metric *definitions*** so numbers are
   comparable (eBIP BH1 LOO ≈ 21.9 mm). The eBIP metric fn is phase/filter-
   coupled and can't be called on a KMP — reuse the error *definitions* from
   `evaluate_6d_metrics`, not the function.

3. **Run BOTH variants; the delta is the unit of analysis.**
   - **Variant A (baseline):** bare reactive KMP, input = hand pose in
     `interaction_origin`, output = baton pose **absolute**. *"Does reactive
     framing alone transfer?"*
   - **Variant B (candidate):** same input frame (+ hand orientation in the
     input), output = baton pose in the **live receiver-hand frame**. *"Does the
     relative frame fix orientation?"*
   - The **B−A delta** is the key number even when orientation is only
     diagnostic.

4. **The output hand-relative frame is LIVE, re-anchored every timestep — NOT
   frozen at onset.** Express baton in `H(t)` each step; reconstruct the command
   as `baton = H(t) ∘ predicted_relative`. A frozen-at-onset frame is just a
   constant-offset absolute pose and does not capture the grasp invariant.

5. **Set every threshold you DO decide on this data BEFORE looking at output.**
   That means the position sanity bound and the distance-shape criterion (§
   "Decision criteria"). The orientation threshold is *not* set here at all
   (Invariant 1).

6. **Verdict orientation metric (used diagnostically here) = baton body-z axis
   direction error on S² (2 DoF), NOT full-SO(3) geodesic. Leave roll FREE.**
   The baton is a cylinder; body-z is the long/symmetry axis; roll is task-
   irrelevant and the robot picks it for IK. Do not fit the human's habitual
   roll — it over-constrains and injects fake cross-user multimodality.
   (Roll-free is a **baton property** — it does NOT carry over to the fist-bump
   track, where orientation is task-defined; see the fist-bump invariants.)

7. **Bet on the FRAMING, not the kernel.** A Gaussian kernel outside its
   training support extrapolates **smoothly, not correctly**. Never attribute
   unseen-user robustness to kernel extrapolation; it comes from the reactive,
   human-closes-the-loop framing plus keeping queries in-support via a
   person-invariant relative encoding. The kernel's job is smoothness.
   **(Applies to all tracks.)**

8. **Keep `interaction_origin` on the INPUT.** Receiver-head-anchored, yaw-only,
   frozen at onset, zero offset. Observed-side anchoring cancels stance and is
   strictly better than a robot-anchored frame for the standing-position
   problem (fork resolved 2026-06-26). Input and output frame are independent
   choices. **(Applies to all tracks.)**

---

## The POC test on existing data (track A — what to run at resume)

Staged so the data-independent half can be built now.

- **Stage 0 — Port & validate the KMP core.** Gaussian kernel over a generic
  input `s` (NOT the time+velocity derivative kernel); GMM/GMR front-end; eq.21
  mean, eq.26 covariance. **Gate: reproduce the letter-G demo (`demo_KMP01.m`)
  in Python before trusting the port.** **[DONE — gate passed]**
- **Stage 1 — Eval adapter.** Fixed scorer reusing the eBIP error *definitions*
  + the axis-direction orientation metric in degrees. LOO driver mirroring the
  eBIP LOO harness. **[DONE]**
- **Stage 2 — Frames.** Reuse `interaction_origin`; build the live,
  per-timestep-re-anchored receiver-hand output transform; Variant B adds hand
  orientation to the input. **[DONE]**
- **Stage 3 — Variants A & B.** Train BH1, test held-out BH1 (LOO) + unseen BH2.
  Score **position as verdict-grade**, **orientation as diagnostic only**
  (Invariant 1). Decision unit = B−A delta. **[BH1 Variant A validated; BH2 +
  Variant B = the resume point]**
- **The position-predictability shape test (the actual position bet).** The
  architecture predicts unseen-user position error is a **smooth function of
  input-distance-to-support with no separate "new person" identity penalty** —
  new-user-ness dissolves into a hand location (the task parameter): in-envelope
  = interpolation, off-envelope = smooth-but-wrong extrapolation flagged by the
  predicted covariance. Falsify it NOW: parameterize each BH2 query's error by
  its distance to the nearest BH1 demo and check for a **smooth distance curve
  vs a discontinuous identity cliff**. This sharpens the probe from *"does
  position transfer y/n"* into *"is the SHAPE of degradation predictable."*
  Orientation cannot ride along (same confounds), so this validates position-
  predictability and explicitly defers orientation.

---

## Decision criteria (track A position POC — set before looking)

- **Position sanity bound:** stay near eBIP-class ≈ 21.9 mm; a regression
  falsifies. Fix the number before running.
- **Shape criterion:** BH2 error is a smooth function of distance-to-support
  with no discontinuous identity cliff. This is the falsifiable position bet.
- **Acceptance bar framing:** the target is *"enough accuracy + smoothness +
  compliance that the human's own loop can cover the residual,"* NOT *"no
  accuracy needed."* Legibility/smoothness is a **precondition** — a jerky or
  badly-placed motion isn't closeable however reactive the human is. (This loops
  back to position-in-support and output smoothness; relevant downstream, but on
  this offline data it just means don't excuse a bad position result as
  "the human will fix it.")
- **Orientation:** report the B−A axis-error delta as a **feasibility signal**,
  explicitly not a verdict. For context, on BH1/BH2 the axis-only cross-user
  pointing gap is ≈ 8° (roll not exercised; single habitual giver) — encouraging
  for feasibility, but confounded per §4.

---

## Cylindrical symmetry — roll is a free DoF (baton/handover only)

Body-z = long/symmetry axis. Rotation about body-z is task-irrelevant.
`demo_KMP_orientation.m` (quaternion KMP) fits a *unique* orientation including
roll and would fight the free roll — **reduce the target to the S² axis (or
quotient the symmetry) BEFORE** applying any quaternion KMP. Do not pull in
quaternion orientation-KMP until the cheap rotation-vector / axis test passes.
**This section does not apply to the fist bump** — a fist is not a cylinder and
"square to the user" constrains what roll-freedom discarded.

---

## Hierarchy collapses to ONE level (do not build a 2nd level here)

> **NOTE (2026-07-21):** the premise below — *"there is no per-user position
> residual left to generalize"* — was a **BH1/BH2 handover** finding (extent ratio
> ≈ 1.07, n=2) and **does not transfer to fist bump**; the 5-subject stature-outlier
> miss (84–154 mm) is direct evidence of a body-geometry residual the head-origin
> does not cancel (see CURRENT FOCUS). What survives is the one-**level** conclusion
> below: the fix for that residual is input **representation** (a relational frame,
> or ≤1–2 zero-enrollment anthropometric scalars) — **not** a 2nd KMP layer or a
> dense runtime input. Read the arm-length bullet with that update in mind.

Under origin-frame reactivity, the per-user variation a 2nd level would handle
(start-offset, reach-profile) has **already rendered into the live
hand-in-origin position** — the origin is head-anchored, so a resting hand's
coordinate in that frame *is* the hand-relative-to-head offset, and reach extent
is near person-invariant (≈ 1.07). There is **no per-user position residual left
to generalize**; a base reactive KMP in the origin frame is the whole position
structure. Therefore:

- **No across-users / hierarchical KMP** (Qian). It interpolates only across
  *demonstrated* users, so a live stranger is off-axis; and it can only better-
  guess quantities that *trend* across users — redundant on position (already
  working), impotent on an untrended orientation. Park strictly for
  enrolled-cohort fusion (≥ 3 known users), off the unseen-stranger path.
- **No arm-length marker as a runtime input.** It re-channels what the live hand
  already delivers, rebuilds a small predict-the-person-then-act loop, and
  breaks the zero-per-user-identification property. Legitimate **only as an
  offline analysis covariate** (check whether position error correlates with
  body size *after* accounting for hand-location distance — i.e. to validate the
  input suffices, never as a runtime input).
- **No standoff-conditioned layer either** (2026-07-07): standoff differs from
  the per-user case — it IS measurable at runtime with zero enrollment (origin
  position in robot frame), so it passes the no-per-user-identification filter —
  but it is a rigid, measured geometric quantity handled by construction (live
  hand-relative output near contact + the DMP handoff bridging the
  standoff-dependent early stretch). Parked, not forbidden: it earns a place
  only if data shows a standoff-shaped residual near contact that the frames
  can't cancel, and even then the cheap mechanism is **one scalar input
  dimension**, not a second KMP layer. The fist-bump dataset deliberately clamps
  standoff (floor tape), so it cannot answer this — a post-verdict single-person
  three-standoff sweep can.

---

## Why Variant B still matters even without an orientation verdict on BH1/BH2

Orientation is **task-dependent, not uniformly droppable.** "Position over
orientation" holds for *handover* (cylindrical, roll-free, user adjusts grip),
but it breaks for the other interactions: fist bump must stay **square to the
user** throughout; high five = square + swing toward the user. "Square to the
user" *is* a constant pose in the user-hand frame — exactly what Variant B's
live hand-relative output encodes natively and person-invariantly. So building B
is justified as the correct **task encoding** for square-contact interactions,
independent of the cross-user verdict. (Also: the human closes the *position*
loop freely but does **not** close orientation freely — limited wrist range —
so an orientation error is paid in grasp awkwardness or refusal, not absorbed.)
**The fist-bump dataset below is where this claim gets exercised.**

---

# Fist-bump Vicon dataset (FB_2026_07_07 + FB2_2026_07_07) — TRACK C, **CLOSED**

> **NOTE (2026-07-21):** this section was written for the two 07-07 pilot bags. The
> campaign expanded to a **5-subject / 98-demo** corpus over 07-07 → 07-10 (5
> sessions: pilot 26, fb0708 19, fb0709 23, fb0710 13, fb0710b 17);
> `kmp_development.md` §18 is the authoritative corpus description. The
> dataset-identity and invariants below apply **unchanged** to all sessions —
> same bodies, same construction, same handling; only the subject/take counts grow.

Captured **2026-07-07** per `FISTBUMP_CAPTURE.md` (the capture protocol doc —
read it before touching these bags; its invariants are assumed here). This
workspace hosts BOTH the **recording-quality analysis** and the **fist-bump KMP
development** on this data.

## Dataset identity

- **Human–human fist bumps, Vicon, recorded as rosbag2** through the vicon
  bridge — NOT Vicon-native CSVs. Four rigid bodies, as recorded
  (`/vicon/<Body>` topics): `Controlled_Hand` (output stream), `Observed_Hand`
  (input stream), `Hat_Observed` (feeds `interaction_origin` ONLY),
  `Hat_Controlled` (fed the start-gate ONLY — a QC frame with no deployment
  counterpart; it must NEVER enter reframing, model inputs, or output frames).
  `FISTBUMP_CAPTURE.md` (written pre-capture) calls the fist bodies
  `Controlled_Fist`/`Observed_Fist` — same bodies, planning names; the bags
  say `*_Hand`.
- **Two sessions are ONE logical capture split by an interruption.** Same
  participants, same controlled agent, same start-gate reference across both.
  Default handling: treat as one dataset **after** the session-boundary check
  passes (below). Do not silently assume continuity — verify it.
- **NAMING — new data is `FB*`, old convention unchanged.** The recorded bags
  use the `FB*` prefix (`FB2_2026_07_07` = *"second bag after the
  interruption, same people"*), NOT the `BH_*` names planned pre-capture — so
  the once-feared `BH2` collision never materialized. The `BH*` prefix
  remains exclusively the 2026-06-12 Vicon-CSV **handover** family
  (`BH2_2026_06_12` = the role-swapped second handover pair), with its
  original conventions (scalar-first quats, one CSV per object) intact.
  Docs/notes written before 2026-07-08 (incl. `FISTBUMP_CAPTURE.md`) may
  still say `BH_2026_07_07`/`*_Fist` — read those as `FB_2026_07_07`/
  `*_Hand`.

## Hard invariants — track C

1. **Quaternions in the bags are scalar-last `(x,y,z,w)`** (ROS convention).
   The BH1/BH2 CSV tooling assumes scalar-first `(w,x,y,z)`. Any reuse of
   `pose_helper.py` / `process.py` helpers on this data must convert first —
   the standing parity trap; audit every quaternion read.
2. **Do NOT route this data through the eBIP pipeline** — no
   `build_trajectories`, no BH reframe, no phase indexing, no
   `compute_cutoff`. Segmentation is gap-split takes (writer stopped/started
   between takes), one bag per participant × tempo cell.
3. **Training segment = onset → contact, contact-EXCLUSIVE.** Bags carry
   through recoil (~1–2 s past) by design, but recoil never reaches the model:
   at deployment the F/T event ends the interactive segment and triggers the
   DMP retreat. This also removes round-trip multi-valuedness (in/out legs
   revisiting the same input positions). Never train on frames past the
   contact cut.
4. **Contact cut is export-time, from mocap:** conjunction of inter-fist
   closest-approach distance AND approach-velocity sign-change, evaluated on a
   short window (never a single sample — impact ringing lives exactly there).
   Must be validated against visual inspection on the pilot participant before
   being trusted session-wide. A mis-fired mid-approach cut is a bug; a few
   frames of ambiguity at the impact is acceptable.
5. **Input frame = `interaction_origin` built from `Hat_Observed`** (yaw-only,
   floor-projected, frozen at onset, `legacy_euler`) — same construction as
   ever, applied at export/analysis time. **Output frames:** Variant A =
   absolute (origin); Variant B = live observed-fist frame `H(t)`, re-anchored
   every timestep. For fist bump, Variant B is the *native* task encoding
   (square-to-user = constant pose in the user-fist frame) — not merely a
   candidate.
6. **Orientation is task-defined here — the roll-free baton rule does NOT
   apply.** Score full contact orientation (the square-to-user constant),
   not an S² axis with roll quotiented out. Decide the exact orientation
   metric and the 2·σ_within threshold from the *training* data
   (per-session within-person spread, pooled) BEFORE looking at any held-out
   output. Never pool cross-person spread into the tolerance.
7. **Standoff is clamped by design** (floor tape, both agents, world frame).
   Log it as a scope condition: this dataset supports no standoff-robustness
   claim. Do not "fix" the clamp by re-anchoring anything to the observed
   agent.
8. **Per-interaction model.** The fist-bump KMP is a separate model from the
   handover KMP (HR Variant A) — only the machinery (port, eval adapter,
   frame code) transfers. Do not fold handover demos into fist-bump training
   or vice versa.
9. **Evaluation is leave-one-SUBJECT-out** (LOSO) across observed agents,
   never trajectory-level splits. Fold definition: all of one observed
   agent's takes held out; both sessions' takes for that agent go to the same
   side of the split.

## Recording-quality analysis (do this BEFORE any model work)

Run per bag, per the `FISTBUMP_CAPTURE.md` QC checklist; produce a QC manifest
(per-take: participant, tempo cell, session, clean/rejected + reason, contact
frame, gate residual). Additions specific to this workspace:

- **Session-boundary check (gates treating the two bags as one dataset):**
  compare the controlled-fist start-pose residual distribution
  (`/start_gate/status`) and the static-grasp/contact-pose cluster **before vs
  after the interruption**. No step change → pool freely (one logical session,
  including for σ_within). Step change (plate re-donned differently, posture
  drift) → treat as two sessions: σ_within still pools *within*-session
  spreads, and the offset becomes a logged confound. Same reference position
  was used, so a step change would implicate the marker plate, not the gate.
- **Contact-window integrity:** zero fist-body (`*_Hand`) dropout in the
  contact window is the pass bar; characterize impact-ringing
  amplitude/duration on the pilot and set the contact-cut window from it.
- **Coupling spot-check (single-valuedness of the demos):** per participant,
  extract the controlled-fist launch trigger (observed-fist distance at
  controlled-motion onset) across takes. Tight distribution = distance-keyed
  meet held; drift or bimodality = flag those takes (they inject exactly the
  multi-valuedness the segment design removed).
- **Onset definition is an OPEN item to settle on the pilot data:** the
  interaction has two stages (raise to ready, then approach). Training onset
  should be the *approach* onset (observed fist net-closing on the controlled
  fist), not the raise — the old z-rise detector
  (`get_interaction_start_indices`) keys on the wrong stage. Define, validate
  visually on the pilot, freeze, and record the definition in the manifest.
- **σ_within extraction:** per participant per session, compute the
  within-person contact-orientation spread from clean takes; pool per
  invariant 6. This number sets the threshold — it is computed from training
  folds only, before any held-out scoring.

## Model plan (after QC passes)

1. **Variant B first-class:** input = observed fist pose in
   `interaction_origin`; output = controlled fist pose in live `H(t)`
   (observed-fist frame). Variant A (absolute output) runs as the baseline;
   B−A on the orientation metric remains the unit of analysis.
2. **Input ablation `[pos]` vs `[pos, vel]` on identical LOSO folds.** With
   the recoil cut, position-only is structurally sufficient (monotonic
   approach + distance-keyed meet is single-valued); velocity is an empirical
   question the tempo cells were designed to answer. If `[pos, vel]` wins,
   price it: tempo/velocity is the first channel to degrade on unseen users,
   and a Vicon-240 Hz derivative overstates deployment sensing quality. Mixed
   units need per-dimension kernel length scales or input normalization.
3. **Position-predictability shape test carries over:** parameterize each
   held-out query's error by distance to nearest training demo; smooth curve
   vs identity cliff.
4. **Combined-vs-per-person LOSO readout:** if combining all observed agents
   costs little over per-person fits, the eBIP-style mean-collapse is gone;
   if it blurs, localize the disagreement in input space before concluding
   anything.

## Open items — track C

1. Session-boundary check (pool-or-split decision) — first analysis task.
2. Onset (approach-start) detector definition + pilot validation.
3. Contact-cut implementation + pilot validation vs visual inspection.
4. Static-grasp gate scoring (contact-axis collapse across people; decides
   whether the plate alone gives frame consistency).
5. Extend the bag reader for the two-human four-body layout
   (`read_rosbag.py` handles the HR EE+hand layout; this capture has four
   pose streams and gap-split takes — same pattern, new schema).
6. Orientation metric + 2·σ_within threshold frozen from training data before
   any held-out scoring.

**Items 1–6 above are the original capture-era list and are complete** (see the
track-C toolchain rows in the reuse table). **The live track-C work is the
commit-relative re-analysis (2026-07-29)** — full statement in the TRACK C
RE-ANALYSIS section; work items:

7. Freeze the definitions **first**: commit-pose construction on this corpus, CA
   motion-state target, `[separation, closing speed]` features, and the pass/interest
   thresholds — written into the output JSON before any fitting.
8. `frames/commitrel.py` + correction-space scorer as **siblings** (do not touch
   `dataset_fistbump.py`); sanity-check against known origin-frame numbers.
9. Timing coupling: within-subject, timestep-wise R² of CA motion state on
   `[separation, closing speed]`, **both §23 confound guards applied**, dispersion
   reported alongside R².
10. Correction-space geometry → the protocol constants track D needs (`d` range,
    adjustment-cell grid, quantitative pilot-gate floor).
11. Write it into `kmp_development.md` (next free §) **labelled exploratory**, with
    the cannot-confirm list carried over intact.

---

# Controlled-agent-led kinesthetic capture — TRACK D, PART 1: CALIBRATION INSTRUMENTATION

> **UPDATED 2026-08-13 — this pipeline is now RUNNING PER SUBJECT, and step 2 became
> load-bearing.** Five `D2_<nn>_Calibration` bags exist and are exported alongside the
> demo corpus. Four things changed:
>
> 1. **The calibration is per-subject-per-session and its gates run FIRST**, before that
>    subject's takes are scored. Unchanged in principle; now actually five subjects deep.
> 2. **The exported calibration bags carry no `/commit_event`**, so the take-window
>    filter empties them silently — they were exported in **`--full` mode**. A
>    calibration read that returns nothing is this defect, not an empty bag.
> 3. **Step 2 (flat fist at comfortable bump height) is now the corpus's most
>    consequential calibration measurement.** It is the independent per-subject estimate
>    of preferred contact height, and it is what **falsified α's functional form**
>    (D2-6): own α of 0.7320 / 0.6829 / 0.7211 / 0.7107 / 0.6128 against a frozen 0.7128,
>    giving residuals of +30.6 / −50.5 / +13.2 / −3.2 / **+177.9 mm**. Its caveat below —
>    *with no partner present this is a self-report proxy for the meeting point, not the
>    meeting point* — **still binds and matters more than ever**, because the proxy is
>    now carrying a corpus-level conclusion. Treat it as a covariate with a stated
>    limitation, never as ground truth.
> 4. **The elbow verdict is unchanged and final** — two independent recordings say the UA
>    cluster mounting cannot support a hinge model. `functional_reach_mean` depends only
>    on the shoulder fit (split-half 2.54 mm) and survives as the recruitment axis.
>    **Do not revive the two-segment split.**
>
> **Still open on the calibration side:** `calibration_manifest.json` at record time
> (steps are still keyed by index-in-order — **calibration invariant 1 still binds**),
> and the **re-don repeat**, which is now five sessions overdue.

> **Terminology corrected 2026-08-04** (was "observed-agent-led"). The realized protocol is
> CA-led: the robot moves first to commit, the OA then approaches. The marker set, six-step
> sequence and gates below are unaffected — they are observed-*side* instrumentation, which is
> orthogonal to who initiates.

> **The interaction corpus now exists** — see **TRACK D — D1 INTERACTION CORPUS**
> immediately after this section. This part covers the **calibration bag and the
> per-subject covariate pipeline only**, and it is unchanged by the D1 recording
> except that (a) the same six-step sequence is now run **once per subject alongside
> their demos**, and (b) folders carry the `D1_pilot_` prefix (open item 5, CLOSED).
> **The calibration gates below run FIRST on every session** — a failed torso or
> shoulder fit means that subject's covariates are unusable and the demo bag inherits
> a stated scope condition, however good the takes look.

**Both recorded corpora are CA-led** (the robot moves first to a commit pose and holds;
the OA then approaches from rest) and are captured by **kinesthetic teaching of the
LBR**, with **body markers on the OA** per the §22 arm-length verdict. Any text below
or above describing the observed agent as initiating is a **retired plan**, not a
description of the data — see the reversal banner under "Settled interaction-structure
decision". Track D is the instrumentation that had to land
first; its first data was a **calibration bag**.

Plan-of-record for the capture design: `RESEARCH_PLAN.md` plan §4 (EXTERNAL — in
the claude.ai project), **as amended by the ARCHITECTURE UPDATE (2026-07-29)**: plan
§2 is retired, the interaction segment is now DMP-to-commit + KMP-from-commit, the
model frame is commit-relative, and the protocol gains **present-then-adjust**, a
**stratified back-off distance `d`**, and a fraction of **no-adjustment** demos. The
**instrumentation and calibration work below is unaffected** — the marker set, the
registration anchor and the covariate extraction are needed identically under either
seam, which is why it was right to record the calibration bag before the protocol
settled. **Track D has no `kmp_development.md` record yet** — writing
one is part of the work: when the calibration pipeline runs and the gates below are
scored, add a track-D section to `kmp_development.md` (next free §, as Phase 4) and
attach it back to the project. That is the outbound channel; nothing recorded only
in this file reaches the project (see DOCUMENT FLOW at the top).

## Dataset identity — `Initial_Calibration/` (recorded 2026-07-29, n = 1 subject)

- **rosbag2 via the vicon bridge**, same transport and conventions as track C:
  `/vicon/<Body>` topics, quaternions **scalar-last `(x,y,z,w)`**.
- **One folder, six segments.** The writer was **stopped/started between steps**,
  so each calibration step is an isolated segment — the same gap-split pattern as
  track C takes, applied to calibration steps instead of demos.
- **Purpose:** validate the new OA marker set and the calibration procedure, and
  establish the per-subject covariate extraction that every future participant will
  run. **Not** interaction data; **not** training data; **not** a model result.

### Bodies

| Rigid body | What it is | Role |
|---|---|---|
| `robot_top` | Marker body on the LBR | **Vicon → robot-base registration anchor** (invariant 3). New in track D. |
| `Observed_Hand` | Right-hand fixture | Model input. **Name parity with track C** — existing loaders and the origin gate apply unchanged. |
| `Hat_Observed` | Head | `interaction_origin` construction (yaw-only, floor-projected, frozen at onset, `legacy_euler`) — **construction unchanged, but as of the 2026-07-29 ARCHITECTURE UPDATE this is no longer the model's input frame** (that is now commit-relative). Keep recording and constructing it: head-height covariate, parity/continuity checks, and so track-C-comparable numbers stay producible. |
| `Observed_Torso` | Chest strap, centre-mounted marker at a high chest point (strap passes under the arms) | Intended **non-rotating reference frame** for the shoulder-centre fit. **Verify it is genuinely 6-DoF — invariant 2.** |
| `Observed_UA` | Upper-arm cluster | Functional shoulder-centre (sphere fit in torso frame); proximal end of the elbow fit. |
| `Observed_LA` | Lower-arm (forearm) cluster | Elbow centre/axis; forearm long axis and roll; distal segment. |

`Observed_UA` + `Observed_LA` exceed the planned minimum (torso + hand): arm length
stops being one lumped shoulder-to-fist scalar and becomes a **two-segment model**
(upper arm, forearm), so an approach-axis reach-shape residual can be attributed to
a segment rather than to "the arm."

### Calibration sequence as recorded (order is fixed; durations are estimates)

| # | Step | ≈ | Yields | Check |
|---|---|---|---|---|
| 1 | Static, hands at side | 2 s | Neutral reference posture; per-donning constellation snapshot | All six bodies simultaneously labelled; **static noise floor** (per-marker jitter, rigid-body residual at zero motion) — the reference every later residual is judged against |
| 2 | Flat fist held at comfortable fist-bump height | 2 s | Self-selected fist pose → per-subject covariate (fist height + extension in `interaction_origin`); static square-to-user orientation reference | Pose stability over the hold; reuse `static_check_session.py --compare` for donning comparison. **Caveat: with no partner present this is a self-report proxy for the meeting point, not the meeting point** — covariate, never ground truth |
| 3 | Shoulder circumduction | 20 s | **Functional shoulder joint centre** — sphere fit of `Observed_UA` in the torso frame | Sphere-fit residual; **swept-cone extent** (a narrow sweep is ill-conditioned regardless of residual); trunk motion during the sweep |
| 4 | Elbow flex/extension, 3× in different planes | — | **Functional elbow centre + axis** → splits upper-arm from forearm length | Hinge-fit residual; **axis agreement across the three planes** (varying the plane is what conditions the centre; disagreement means the hinge model or a cluster is wrong) |
| 5 | Pronation / supination | 5 s | Forearm **long axis**; **fist-roll-per-forearm-roll coupling** | This is the first direct measurement of the DoF blamed for Variant B hurting the outlier folds (§20 limitation 3) — B inherits exactly this channel |
| 6 | Raise arm to full extension at ~shoulder height, 3× | — | **Arm length** = shoulder-centre-to-fist at the extension plateau | Take the datum at each rep's **plateau** (velocity minimum / max shoulder–fist distance), never the mean over the motion; report **sd across the 3 reps** = the measurement precision on the primary covariate |

**Step 6 yields *functional reach*, not anatomical arm length** — shoulder-centre-to-fist
at extension includes scapular contribution and the hand-fixture offset. That is the
better quantity here (it is what sets where a person's fist can comfortably be, i.e.
what the input distribution is made of), but label it as functional reach so it is
never compared against anthropometric tables.

## Hard invariants — track D

1. **Step order is the only step metadata.** Steps are distinguished solely by
   position in the recorded order. The loader must key steps by **index-in-order**,
   and any future calibration **must preserve this exact order**. Do **not** segment
   on the estimated durations — the stop/start boundaries are the segmentation.
   *Fix at the ROS2 side before the multi-subject session:* write a
   `calibration_manifest.json` at record time (subject, donning id, step names,
   order, notes) so labelling stops being positional.
2. **`Observed_Torso` must be verified as a genuine 6-DoF rigid body — this gates
   the shoulder fit.** The sphere fit runs on `Observed_UA` **expressed in torso
   coordinates**, so a *frame* is required. A single centre-mounted marker (or a
   near-collinear constellation) gives a **point, not a frame**: trunk translation
   can be subtracted, trunk rotation cannot, and any trunk rotation over a 20 s
   circumduction smears the sphere and biases the centre. **Check this first.** If
   the body is position-only or its orientation is unstable, the fix is **markers**
   (3+ non-collinear on the strap) before the multi-subject session, not a smarter
   fit. Loose interim diagnostic: trunk excursion between steps 1 and 3, with
   `Hat_Observed` yaw as an upper bound on trunk rotation (imperfect — the neck is
   in series — but enough to separate "essentially still" from "rotating with the
   sweep").
3. **`robot_top` introduces an error channel with no track-C analogue.** In the
   human–human corpus both agents lived in one Vicon frame. Under kinesthetic
   capture the **input side is Vicon** (`interaction_origin` from `Hat_Observed`)
   and the **output side is the EE in the robot base frame from FK**, joined by a
   static Vicon→base registration anchored on `robot_top`. Registration residual is
   therefore a **direct additive bias on the output** of the reactive map.
   Consequences, all binding:
   - **Measure it, never assume it:** a separate short robot-motion bag, EE through
     ≥10 well-spread poses, FK-predicted vs Vicon-observed, translation/rotation RMS
     residual reported. **That recording is a ROS2-workspace task**; this workspace
     consumes the bag and reports the number.
   - **Report the residual alongside model error**, never absorbed into it.
   - Registration dies on any bump to the arm or the cameras. **Re-verify at session
     start and log which registration each session used** — same discipline as the
     `KNOWLEDGE_TRANSFER.md` §10 logged constants: there is no automatic link.
   - Keep `robot_top` **tracked throughout every session**: a step change in its
     pose is a free continuous **registration-drift monitor** and invalidates
     everything after it.
   - Until it is quantified, the §19 **21–57 mm band is not comparable** to anything
     scored on the inverted corpus. This compounds the pre-registered expectation
     that RMSE rises (output variance) — it now also carries a registration term.
4. **Calibration is offline covariate extraction, NOT enrollment.** Segment lengths,
   functional reach and joint centres are **offline covariates and capture-geometry
   drivers** (recruitment spanning, standoff/rectangle sizing). **No calibration
   output is ever a runtime model input** — the zero-per-user-identification property
   (§7.1, runtime-admissibility filter) is untouched. The word "calibration" is
   dangerous in this project's vocabulary: state the scope wherever these numbers are
   used. Conditional exception unchanged: *if* the deployment RGB-D tracker ever
   exposes body pose, shoulder position becomes measurable on a stranger with zero
   enrollment and would then pass the same filter as origin-height (§21 #7) — capture
   it now so the option exists, do not build on it.
5. **Track-C handling rules carry over unchanged:** scalar-last quats and convert
   before any `pose_helper.py` / `process.py` reuse (track-C invariant 1); the
   mandatory near-π `rotvec_canonical` fix; no eBIP pipeline, no `build_trajectories`,
   no `compute_cutoff`, no phase indexing.

## What this bag can and cannot establish (asymmetric, as usual)

**It can falsify the procedure — cheaply, now, before participants are booked.**
One subject and one donning is enough to kill any of: bodies not simultaneously
trackable through the sweeps; `Observed_Torso` unusable as a frame (invariant 2);
circumduction too narrow to condition a sphere fit; elbow hinge residual too large
for a two-segment model to mean anything; arm-length rep-to-rep scatter too large to
resolve the spread recruitment is meant to span. Any of these is a **redesign signal
now** rather than a lost session later.

**It cannot establish** — and must not be written as establishing:

- **Donning repeatability** (n = 1 donning). Cheap fix, worth adding to the pilot:
  **doff and re-don the hand fixture and chest strap, repeat steps 1, 2 and 6**, and
  report the shift in fist orientation and functional reach. Since §20 limitation 3
  traced part of Variant B's roll penalty to per-person donning, this turns donning
  from an assumed constant into a measured error bar.
- **Cross-subject anything.** Fit residuals on one body say nothing about a short or
  tall one — which is the entire recruitment axis.
- **Occlusion at interaction time.** No operator was standing at the robot in this
  bag. Operator occlusion of the OA is predicted a non-issue *to be verified*; that
  needs the kinesthetic pilot, not this recording. **Still open.**
- **Anything robot-side.** No robot motion → no registration validation (invariant 3),
  no monotonic-approach check, no contact-cut validation, no operator-lag measurement.
- **Anything about the model.** No track A/B/C result moves; GO is untouched.

## Calibration pipeline — TO BUILD (deliverable is the pipeline, not this bag's numbers)

Every future participant runs the same six steps and produces the same artifact.
Build as siblings of the track-C toolchain; **reuse, do not rebuild** (reuse table).

- **Stage C0 — reader + signal-quality report** (`experiments/dataset_calibration.py`,
  mirroring `dataset_fistbump.py`). Loads `Initial_Calibration/`, splits on the
  stop/start boundaries, labels steps by index-in-order (or by
  `calibration_manifest.json` once invariant 1's fix lands), applies the parity rules.
  Emits **per-body per-step** quality: labelled-frame fraction, gap count and max gap,
  rate, rigid-body residual, and — from step 1 — the **static noise floor**. Report
  per-step, not per-bag: occlusion is expected worst in steps 3 and 6 (arm across the
  torso; arm at full extension).
- **Stage C1 — fits** (`experiments/calibration_fit.py`), in dependency order so a
  failure localizes:
  1. **Torso frame validation** (invariant 2) — 6-DoF or not; orientation stability;
     trunk excursion during step 3. Everything downstream of the shoulder is
     conditional on this.
  2. **Elbow** (step 4) — hinge fit of `Observed_LA` in `Observed_UA`; centre, axis,
     residual, axis agreement across planes. **Torso-independent → this is the code
     validator.** Run it before the shoulder fit: if the elbow residual is bad, the
     problem is the code or the clusters, not the trunk.
  3. **Shoulder** (step 3) — sphere fit of `Observed_UA` in the torso frame; centre as
     a fixed offset in torso coords; residual, swept-cone extent, and a **split-half
     refit stability check** (fit each half of the sweep, compare centres) — more
     informative than residual alone, since a narrow well-fit arc gives a small
     residual and a badly determined centre.
  4. **Forearm axis + roll coupling** (step 5) — long axis; fist-roll-per-forearm-roll
     coefficient (feeds the §20 limitation 3 / Variant-B roll question).
  5. **Segment lengths + functional reach** (steps 4, 6) — upper arm (shoulder→elbow),
     forearm (elbow→fist), functional reach (shoulder→fist at each of the 3 plateaus,
     mean ± sd).
  6. **Task covariates** (steps 1, 2) — head height at rest (**parity with the
     existing `head_height_m`** in `dataset_fistbump.load_fistbump`), self-selected
     fist-bump height and fist pose in `interaction_origin`.
- **Stage C2 — the artifact.** One `subject_calibration.json` per subject per session,
  versioned with the code that produced it:

  ```
  subject_id, session, donning_id, date, marker_set_version
  torso_frame: {is_6dof, orientation_residual, trunk_excursion_during_sweep}
  shoulder_centre_in_torso: {xyz, fit_residual, swept_cone, split_half_disagreement}
  elbow: {centre, axis, fit_residual, axis_spread_across_planes}
  forearm: {long_axis, fist_roll_coupling}
  segments: {upper_arm_len, forearm_len, functional_reach_mean, functional_reach_sd_over_reps}
  task_covariates: {head_height_m, fist_bump_height, fist_pose_in_origin}
  qc: {per_step signal-quality summary, static_noise_floor, flags}
  ```

  **Consumed offline only** — recruitment spanning, standoff/rectangle sizing, and as
  the covariate axis for cross-user analysis. Never loaded by anything that would run
  at interaction time (invariant 4).

## Acceptance gates — freeze the numbers BEFORE scoring this bag

Thresholds-before-results applies here as everywhere. These are the go/no-go for
booking a multi-subject session; fix them, then look.

- **`Observed_Torso` is a 6-DoF body** with stable orientation across step 3 —
  pass/fail, no threshold.
- **Elbow hinge residual ≤ ~5 mm**; axis agreement across the three planes **≤ ~5°**.
- **Shoulder centre: split-half disagreement ≤ ~10 mm** (primary); sphere-fit RMS
  residual of the same order; swept cone reported.
- **Functional-reach repeatability: sd over the 3 reps ≤ ~10 mm AND ≤ ~10 % of the
  between-subject arm-length span recruitment intends to cover.** *The relative form
  is the load-bearing one* — a covariate is only useful if its measurement noise is
  small against the spread it must explain, and the §22 failure mode was exactly an
  underpowered anthropometric axis (n = 5, unstable partial correlations).
- **Static noise floor** consistent with the track-C sessions; no per-body dropout in
  any step exceeding the track-C QC thresholds.

---

# TRACK D — D1 INTERACTION CORPUS (recorded 2026-07-31) — **SCORED 2026-07-31**

> **SUPERSEDED AS THE ACTIVE CORPUS (2026-08-13); RETAINED AS THE COMPARATOR AND THE
> MACHINERY.** D2 exists — see **D2 CORPUS — AS RECORDED**. This section stays for
> three reasons and should be read for those only: **(a) D1 is the only corpus against
> which a D1↔D2 delta is measurable** (world-fixed preset commit vs derived commit —
> the 141.5 mm standoff-cancellation prediction is exactly this delta, and W2 is where
> it gets tested); **(b) the frozen gate definitions and their reading rules**, which
> D2 inherits with the four revisions listed under "Gate revision for D2"; and **(c)**
> the **dialect difference** any dual-corpus loader must carry — **D1 emits its label
> 12–62 µs *after* the commit event; D2 emits it 7.5 s *before***, so the D2 pairing
> rule silently drops a D1 take. **D1's take count is 62.**
>
> **Do not re-score D1.** Its numbers are canonical and frozen (CURRENT FOCUS
> 2026-08-04); its multiple-comparisons budget is spent alongside track C's. The one
> exception is **loading it through the new D2 featurizer for the delta**, which is a
> comparison, not a re-analysis.

> **STATUS: SCORED AND MODELLED.** The mandated order was followed; results are in
> `kmp_development.md` §30–§33 and summarized in **CURRENT FOCUS (2026-08-04)**, which
> is the section to act on. **This section is retained as the machinery and the frozen
> gate definitions — they are still the reference for D2** — but its status language
> ("unscored", "TO SCORE", "resolve FIRST") is historical. Three specific corrections:
> the session is **controlled-agent-led**, not observed-agent-led; **`d` is genuinely
> fixed** (open item 6 resolved — hold deployment `d` at the demonstrated value, do not
> extrapolate, stratify in D2); and **registration is measured** at 1.378 mm translation
> RMS, verified out-of-sample, so no D1 number carries an unknown offset.

> **EXTERNAL-DOCUMENT NOTE.** The plan of record for this recording is
> `kmp_development.md` §26–§29 and `RESEARCH_PLAN.md` §4 — both live **only in the
> claude.ai project and cannot be opened from this workspace**. Everything the scoring
> depends on, including every gate threshold, is **inlined below**. A bare `§NN` below
> is a label for where the fuller external discussion lives, not something to look up.

**Status (historical).** Written when the session was unscored. It is now scored and modelled —
see the banner above and CURRENT FOCUS (2026-08-04). The scoring order below was followed and is
the order to follow again for D2.

**Why this corpus matters more than its size suggests.** It is the first in the
project in which the controlled side can *earn* reactive content. The 98-demo track-C
corpus structurally could not: its controlled agent started every take outstretched at
a pinned reference, and once the fists-touch tautology and per-person identity were
both controlled for, within-subject relative-pose R² came out ≈ **−0.03** — a
constant-output regressor in costume. Read every D1 number against that. **The
question is not "is RMSE low"; it is "does the output vary with the input in a way an
endpoint-follower cannot reproduce."**

## Data layout, naming, labelling *(D1 — for D2 see D2-1, which is structurally different: one bag per session, label-paired events, no gap-split)*

**Two bags per subject**, both rosbag2 via the vicon bridge, `/vicon/<Body>` topics,
quaternions **scalar-last `(x,y,z,w)`**:

| Bag | Contents | Segmentation |
|---|---|---|
| **Calibration bag** | the six-step calibration sequence (PART 1) | six segments, writer stopped/started between steps, **identified by order** (calibration invariant 1) |
| **Demo bag** | **all interaction takes, blocks A–F** | one bag; takes split by writer stop/start or time gap — the same gap-split pattern as track C. **Block and take are recorded in-bag**, so interaction takes are **NOT positionally labelled** |

- **A fresh calibration is recorded for every subject, alongside their demos.** The
  calibration artifact is therefore **per-subject-per-session**, and PART 1's gates run
  on each one before that subject's demos are scored.
- **Naming (track-D open item 5, CLOSED).** Session-1 artifacts carry the `D1_pilot_`
  prefix so "pilot" cannot collide with the track-C subject `pilot` (a fold name in
  every LOSO table): `data/D1_pilot_Initial_Calibration/`,
  `notes/calibration/D1_pilot_calib_qc.json`,
  `notes/calibration/D1_pilot_calib_subject_calibration.json`. The C2 artifact is keyed
  `<subject>_subject_calibration.json` so a second subject cannot silently overwrite the
  first. **Extend the same scheme to the D1 session bags** — subject and session in the
  path, not only inside the JSON. If the copied folders arrived under other names,
  **rename them to the scheme rather than special-casing loaders.**
- **The in-bag block/take labels are the labelling authority.** Read them; do not
  reconstruct block membership from the data. Track C lost its tempo labels by not
  recording them and had to reconstruct them from the trajectories — this is the
  failure that fixes. **First load task: verify every take resolves to exactly one
  `(block, take)` label, record the realized count per block, then treat the labels as
  immutable.**
- **Check whether the calibration bag got the same treatment.** If it did not,
  calibration invariant 1 still binds there: steps are keyed by **index-in-order** and
  the order must be preserved exactly.
- The scoring wants this field set per take regardless of where it lives: **subject,
  donning id, take index, block, `d`, cue pair, tempo, standoff, notes.** Anything on
  that list not actually captured is a reconstruction problem — **establish which
  fields exist, per take, before scoring anything.**

## Standing plan facts the scoring inherits (inlined — they are not in this file elsewhere)

- **The OA is captured by VICON at 240 Hz. The RGB-D / skeleton-camera route for the
  OA is RETIRED.** Consequence for the sensing ablation: **the clean 240 Hz row is the
  operating point**, and the degraded rows (+5.7 mm at 26 Hz/50 ms, +8.2 mm at
  20 Hz/100 ms, +29.2 mm once dropout enters) are a **documented bound** in case the OA
  sensor ever changes — not a description of D1. Two rules survive regardless of
  sensor: derive separation and closing speed from the **same stream**, and treat
  **dropout through commit→contact as fatal**. Whether the *deployed* system is also
  Vicon is an open question to settle before deployment, not before scoring D1.
- **The prop is bolted to the ROBOT's end-effector** — it is the controlled-side
  contact surface, the robot's fist. It is not a target on the observed side. Two
  consequences that reach the numbers: `d` is **measured from FK** rather than
  reconstructed post-hoc from mocap (the track-C 17.6 mm anchor-localization spread
  drops out of the `d` estimate entirely), and the controlled-side contact surface is
  **rigid and identical on every take** — which removes, rather than models, the
  donning/roll channel that was 82 % between-person on track C.
- **Prefer MORE SUBJECTS over more takes each.** The person curve flattened at k = 2–3
  while plateauing above the floor; reps of an identical motion do not buy
  generalization. The target shape is **8–10 subjects at ~50 takes**, recruited
  deliberately **across arm length** — `functional_reach_mean` from the calibration
  artifact is the axis, and its measurement precision (sd 2.5 mm over 3 reps) is small
  against the between-subject spread it has to explain. D1 is one body; it is a
  protocol test, not a step along that curve.

## Blocks AS RECORDED (A–F)

| Block | As recorded | What it is for |
|---|---|---|
| **A — regular** | present and hold, no adjustment | the **zero reference**. Without no-adjustment demos the map acquires a standing correction bias, and gate 1b is defined on this block. Never cut. |
| **B — adjustment grid** | present at cue 1, hold, then adjust to cue 2 across a direction × magnitude grid | the **primary correction-space coverage**; gates 1, 3, 4, 4b are scored here. The correction is the displacement between the two cues — **measured by construction**, not estimated by a participant told to "move about 40 mm right". |
| **C — start-location variation** | 12 reps, OA starting from **different locations**, capturing different **paths** to the CA | **approach-path / bearing coverage.** It varies *how the fist arrives*, not where the correction goes — see the gate-4 reading rule. |
| **D — tempo** | slow / natural / fast | the closing-speed axis. Prices the `[separation, closing speed]` input and stresses operator lag, which renders as a spatial under-lead that **scales with speed**. |
| **E — hesitations** | deliberate pauses injected **early / mid / late** in the OA trajectory | **NEW — no counterpart in the plan of record, and the highest-information block in the session.** Two rules below. |
| **F — stance** | 2 different standoffs | empirical test of the commit-relative **translation-cancellation** claim. |

**Record the realized order and check it.** The plan's instruction was to
**interleave cells, not run them in blocks** — track C's FB6 session recorded tempo as
natural-then-slow-then-fast and thereby confounded tempo with fatigue and posture
drift. If A–F were recorded contiguously, **block is confounded with time-in-session**,
and any block-to-block difference (especially in D and E, which are late-session
candidates) carries a fatigue/drift term. That is a scope condition to state, not a
result to explain away; check for within-session drift in the block-A statistics
(they are the zero reference and should not move) before attributing anything to a
block.

### Three divergences from the plan of record — all three change how D1 is read

1. **The `d`-stratification block is GONE.** The plan's block C was
   `d` ∈ {130, 200} × 3 directions × 2 reps; the realized block C is start-location
   variation instead. `d` is **the map's primary input dimension**, so this is not a
   cosmetic substitution — see the next subsection.
2. **Block E (hesitations) is new.** It targets the **hold/go timing** channel the KMP
   owns under the moved seam. No previous corpus in this project contains that
   structure at all.
3. **Block F is the stance probe reduced to standoff only** — 2 standoffs, no angled
   facings. So the cancellation claim is tested **for translation only**;
   facing/yaw cancellation is **untested and must be declared a scope condition**, the
   way track-C invariant 7 had to be. Two levels can detect a **linear** standoff
   dependence and cannot detect a nonlinear one. Report it that way.

## The `d` question — resolve FIRST, before any commit-relative fitting

Commit pose = `observed fist at presentation − d · (horizontal robot→fist unit
vector)`, defined at the **prop's contact face, not the flange** (otherwise every `d`
carries a silent prop-length offset that is invisible afterwards). `d` is therefore not
a nuisance parameter: it is **the dimension the KMP is queried on**, and at deployment
the commit trigger has real error, so a model trained at a single `d` is queried
off-support on its first live take. The planned {130, 160, 200} came from the measured
track-C correction magnitude — median **155 mm**, p10–p90 **128–198 mm**.

**Three outcomes. Decide from the labels and the geometry; do not assume:**

- **`d` varied and was logged per take** → proceed. Report the realized distribution
  and treat it as the coverage in that dimension.
- **`d` was nominally fixed but varies incidentally** (operator commit-trigger scatter)
  → quantify the realized spread and label it **observational, not designed**. It is
  coverage you got, not coverage you controlled, and it cannot be crossed against the
  other factors.
- **`d` is genuinely fixed** → D1 can still price adjustment, tempo, hesitation and
  standoff, but it **cannot support a `d`-conditioned map**. Say so, hold the
  deployment `d` at the demonstrated value, stratify `d` in D2, and **do not
  extrapolate the map in `d`.**

Log the **flange→contact-face transform as a session constant** and re-verify it after
any detach or refit — same discipline as the registration anchor, and with the same
absence of an automatic link.

## Block E (hesitations) — two rules, both easy to get wrong

1. **The monotonicity / hunting exclusion must be BLOCK-AWARE.** The standing
   kinesthetic-capture rule excludes takes where the **operator** revisits the same
   displacement target along different paths — that is what makes the map multi-valued
   and lets the kernel average distinct modes into mush. A hesitation is **OA-side
   input non-monotonicity by design**, and a naive "monotonic decrease in
   EE-to-target distance" QC pass will delete all of block E and much of block B.
   **Exclude only hunting *within* the correction**, and report the exclusion rate
   **per block** (gate 6, ≤ 20 %).
2. **Block E is the sharpest test the project has of the input spec — and on D1 it did
   not run.** At a hesitation the separation is momentarily static while the correct
   output differs — **hold** vs **go** — so **position alone is multi-valued by
   construction**, and `[separation, closing speed]` is exactly what disambiguates it.
   Score `[sep]` vs `[sep, closing speed]` **on block E specifically**, not only pooled.
   Derive both channels **from the same stream** — mixing a clean separation with a
   degraded derivative cost **+8.8 mm** in the track-C sensing ablation, worse than
   degrading both.
   **REALIZED ON D1 (2026-07-31/2026-08-04): the test was void, because the OUTPUT side
   contains no hold/go to explain.** The EE sits at ~0.10 m/s through the entire hold and
   hesitation while the fist moves at 0.4–1.3 m/s; hold and go look identical on the
   output. The E holdout is therefore a **passed negative control, not a capability** —
   re-scored on the approach window it gives 32.0 mm / `frac_err` 0.488 / **175 ms**
   against 24.1 / 0.341 / 83, i.e. it does not synchronise on hesitation takes at all.
   **A low error where the output is insensitive is insensitivity, not generalization.**
   The one supported claim is that the map extrapolated *safely* at
   `[sep ≈ 350 mm, speed ≈ 0]`, off-support in the velocity channel. **The fix is a
   protocol change, not a bigger block — see the HESITATIONS section in CURRENT FOCUS.**

**Hesitation is also where operator lag stops being a price and becomes a threat.** In
a stateless position→pose map, backdrive lag (~150–300 ms) renders as a spatial bias
that decays toward zero as both parties slow — tolerable for *placement*. It does
**not** decay that way for **hold/go timing**, which is what this model now owns. Gate
5 is therefore a **gate on the timing claim**, not a documented cost. Expect the lag to
be worst at hesitation onsets and report it per block.

## Order of first analysis — do not reorder

1. **Calibration C0/C1/C2 on this subject's calibration bag**, then PART 1's acceptance
   gates, in the dependency order **torso 6-DoF → elbow → shoulder** so a failure
   localizes. A failed torso or shoulder fit means this subject's covariates are
   unusable and the demo bag inherits that as a stated scope condition, however good
   the takes look.
2. **Vicon→robot-base registration residual** (track-D invariant 3), from the dedicated
   robot-motion bag. **If that bag was not recorded, state it plainly and carry the
   registration as an unquantified additive output-side bias.** Until it is measured,
   **no D1 number is comparable to the track-C 21–57 mm band** and every model error
   carries an unknown offset term.
3. **The D1 protocol-gate battery** — `experiments/d1_protocol_check.py`, already built
   and calibrated against a known-negative corpus. Thresholds are **frozen** (below).
4. **Only then anything model-side.** A protocol failure at step 3 means the corpus
   does not contain the structure the model would be fitted to; a model number computed
   before that is scored on a corpus not yet established as informative.

## D1 protocol-gate battery — thresholds FROZEN (transcribed; do not re-derive)

Frozen before the session, and **validated as a negative control on the 98-demo
track-C corpus, where all three adjustment gates correctly FAIL.** The battery
discriminates — which is what makes a pass here informative rather than a
construction.

| # | Gate | Threshold | Track-C negative control | Scored on (realized blocks) |
|---|---|---|---|---|
| 1 | Correction **variation** (not magnitude) | ≥ **70 mm** | **28.8 mm — FAIL ✔** | **B** (plus C if it carries corrections) |
| 1b | Same statistic, no-adjustment block | ≤ **35 mm** | — | **A** |
| 2 | Separation change after the presentation hold | ≥ **40 mm** | read with hold fraction | **B, E** |
| 3 | Correction tracks the cue | R² ≥ **0.5**, direction err ≤ **25°** | requires D1 | **B** |
| 4 | Azimuth span of correction direction | ≥ **60°** | **10.1° — FAIL ✔** | **B** |
| 4b | Elevation span | ≥ **40°** | **14.3° — FAIL ✔** | **B** |
| 5 | **Operator lag** (OA fist vel × EE vel cross-correlation) | ≤ **150 ms** | requires D1 | all; report per block — **E is binding** |
| 6 | Hunting exclusion rate | ≤ **20 %** | requires D1 | per block (block-aware rule above) |
| 7 | Vicon→robot-base registration residual | ≤ **10 mm** translation RMS | requires D1 | registration bag |
| 8 | Occlusion with the operator at the robot | all 6 bodies ≥ **99 %** labelled | requires D1 | all |
| 9 | Contact cut: mocap vs F/T agreement | ≤ **±3 frames** on ≥ 90 % of takes | requires D1 | all |
| 10 | Dropout / labelled fraction through commit→contact | ≥ **99 %**, zero gaps | requires D1 | all |

**Reading rules — part of the gates, not commentary:**

- **Gate 1 is defined on VARIATION, not magnitude, deliberately.** Raw correction size
  is dominated by the stereotyped closing traverse (≈ `d`) and would have passed on
  track C's 155 mm traverse while measuring nothing about whether the participant
  adjusted at all.
- **Gate 2 must be read together with the presentation-hold fraction.** On track C the
  hold fraction is 0.12 and gate 2 reads 549 mm — with no presentation the statistic
  degenerates to the full closing traverse. **A take with a near-zero hold fraction
  means the OA never presented, and gate 2 is meaningless for that take.**
- **Gates 4/4b are about correction direction in block B.** Block C's start-location
  spread is **approach-bearing** coverage and does **not** satisfy them. Do not let C's
  spread launder a narrow correction envelope — that substitution is exactly how track
  C ended up with an 11° × 19° correction envelope while looking varied.
- **Gate 9 is re-validated, not inherited.** Track C's contact cut is mocap-based
  (closest approach ∧ approach-velocity sign change) and was tuned on two *compliant
  human fists*. A rigid EE-mounted prop against a human fist has a sharper impact
  signature, and F/T is usable on the robot side here — which is what makes gate 9 an
  agreement check rather than a single-detector assumption.
- **Dropout through commit→contact is fatal, not smoothable** (gate 10). A 300–700 ms
  gap inside a ~670 ms segment removes 45–100 % of it. This is a tracker requirement,
  not an input-spec problem.
- **Do not inherit track C's orientation thresholds.** Its frozen 2σ_within values pool
  a *human* controlled agent's donning spread; with a rigid bolted prop the CA-side
  orientation variance collapses toward zero and those thresholds would pass almost
  anything. **Re-freeze from D1 training folds.** The upside: with CA orientation
  fixed, the remaining orientation variance is purely OA-side plus operator — more
  identifiable than it has ever been.

## Comparators, baselines, and the reactivity gate

- **The endpoint-follower is no longer a baseline — it is inside the system**, as the
  DMP's rest→commit segment. The comparator is **DMP-alone** (commit and hold, or a
  fixed schedule to the goal). **Naive-mean and endpoint-follower are obsolete as
  comparators** here; a margin over them measures output range, not skill.
- **The reactivity gate is unchanged and still primary:** confound-clean
  **within-subject** relative-pose R² moving materially off ≈ 0, with **both** guards
  applied — a de-tautologized target (controlled pose **relative to the observed fist**,
  which subtracts the endpoint) **and within-subject blocking**. Any "does X explain Y"
  claim on this corpus without both guards is inadmissible. That rule was earned on
  track C and carries over intact.
- **Expect RMSE to rise above the track-C 21–57 mm band.** The controlled output now
  carries genuine variance, and it carries a registration term. **The denominator
  changed; that is not a regression** — state it before the numbers appear rather than
  explaining it afterwards.
- **Two discrete seams now exist** (commit trigger + contact detection), so "no
  discrete trigger to misfire" is no longer the architectural claim. **Trigger misfire
  rate is measured and reported, never tuned away.**

> **UPDATED 2026-08-04 by the D1 result.** Two changes. (1) **The comparator set is
> settled and the pre-registered prediction FAILED in both directions** — it predicted a
> *tie* on endpoint and a *win* on synchrony and shape; realized, the KMP **won** the
> endpoint outright and **tied** the strongest baseline on shape. Recorded as a failed
> prediction, not retro-fitted. (2) **The real competitor is the distance-keyed lookup,
> not DMP-alone.** A 1-D table on separation reaches 33.8 mm on the approach window and
> shape r 0.965 with no learning; **the KMP's defensible margin is arrival timing
> (191 → 67 ms with velocity), which a table cannot represent at any resolution.** Also:
> `sched` **collapses** under lag correction (29.3 → 52.0 mm, 83 → 354 ms) while `dist`
> and the KMP hold — a fixed schedule cannot follow a target whose timing has moved.
> **AMENDED 2026-08-04 (Tier 0):** the lookup had **never been scored under
> degradation** *(on D1 — it was finally scored on D2 in §62, where `dist` degrades from
> 84.5 % to 68.6 % never-arrives while the closing-speed advantage collapses)*, and at 26 Hz the KMP's velocity advantage inverts — so the sentence
> above is a **240 Hz** claim until Tier 1.1 runs. Under an honest `truncate` re-timing
> the lookup reaches 67 ms against the KMP's 74 ms, a second independent signal that the
> margin is fragile to timing manipulation. **State the margin as rate-conditional
> wherever it appears.**
> **Comparator-design rule earned here:** a timing baseline must **never** be indexed on
> the test episode's own duration (the first run handed `sched` the contact time and
> produced an unbeatable 33 ms), and a geometric baseline must be sign-checked (the first
> `geom` scored shape **−0.92** because fist-to-commit distance *shrinks* while EE
> displacement *grows*). On that run the KMP appeared to lose. **When a trivial baseline
> wins one metric and loses the rest, suspect the baseline.**
> **Scope note:** the reactivity gate above (within-subject relative-pose R²) was the
> gate for a *placement* claim. §32 narrowed the KMP to the post-commit dynamic segment,
> so **arrival synchrony is now the primary metric**; the reactivity gate and its two
> confound guards remain **mandatory for any "does X explain Y" claim** on any corpus.

## What D1 can and cannot establish

**Can — and this is what it exists for:** whether the protocol produces correction
variation at all (the entire point of present-then-adjust); whether the operator
demonstrates monotonically enough to keep the map single-valued; whether hesitations
are demonstrable and whether closing speed disambiguates them; whether standoff
**translation** cancels in commit-relative coordinates; occlusion with the operator
standing at the robot; contact-cut agreement; the registration residual. These are
procedure questions, and D1 exists to **kill a bad protocol before subjects are
booked**.

**Cannot — and must not be written as establishing:** cross-subject anything (n = 1
subject; the recruitment axis is arm length and this is one body); donning
repeatability beyond whatever re-don repeat was actually recorded; **facing/yaw
cancellation** (block F is standoff-only); a `d`-conditioned map if `d` was fixed; and
**any deployment-tolerability claim** — positional task tolerance is still unmeasured,
so "is a 65 mm residual fine or fatal?" still has no grounded answer. Nothing here
moves track A/B/C, and **GO is untouched**.


## Open items — track D (calibration + D1) — STATUS UPDATED 2026-08-04

1. `Observed_Torso` rigid body — **CLOSED.** Torso 6-DoF static sd **0.267°** (≤2°),
   all six bodies 100 % labelled in all six calibration steps, zero dropout gaps.
2. `calibration_manifest.json` at record time — **OPEN, ROS2-side.** Interaction side is
   solved (block/take in-bag); the calibration bag is still keyed by step order.
3. **Re-don repeat — STILL OPEN, and worse than assumed.** Neither bag contains one,
   **and the pilot and D1 instrumented OPPOSITE ARMS** (D1 = right, matching the
   documented right-hand fixture; the pilot = left, a donning error). So they are **not
   a comparable pair**: the pilot's reach and segment numbers are for the other arm and
   **must not be pooled with D1's or read as a repeat measurement** (the 0.5 mm
   upper-arm agreement between them is left-right anatomical symmetry, not measurement
   repeatability). A new `instrumented_arm` field now records the side. **Add a re-don
   repeat in D2.**
4. Vicon→robot-base registration — **CLOSED.** AX=ZB over 25 samples: refined
   translation RMS **1.378 mm** (max 2.095), rotation RMS 0.861°, independent
   position-only Kabsch cross-check agreeing to 2.35 mm / 0.205°. Verified
   out-of-sample: composing the transform, EE and `Observed_Hand` converge on **all 62
   takes**, minimum separation median **52 mm** (range 29–71) — that residual is the
   **flange→contact-face fixture constant, now measured**, and it means **a
   zero-crossing contact detector would never fire; the cut must use a positive floor.**
   Registration held throughout (`robot_top` identical to 0.1 mm across bags, 0.70 mm
   drift over the 17-minute demo bag). Tied to `h_base 0.340`, `h_tool 0.1865` and the
   listed DH — **a change to any of those invalidates it.**
5. Naming convention — **CLOSED** (`D1_pilot_` scheme; extended to the D1 session bags).
6. `d` stratification — **RESOLVED as "genuinely fixed".** Hold the deployment `d` at
   the demonstrated value, do not extrapolate the map in `d`, **stratify in D2** over
   {130, 160, 200} mm. Note `d` and standoff are different quantities and both need it.
7. Realized cell order — **RESOLVED: blocks ran contiguously A→F**, so block is
   confounded with time-in-session and all block-A takes sit at session start, meaning
   **the prescribed drift check on the zero reference cannot be run.** Mitigating
   measurement: within-block blocking removes only **7–28 %** of the variance in every
   launch-trigger candidate, so the confound is real but not dominant. **Interleave in D2.**
8. **Facing/yaw cancellation — STILL UNTESTED** (block F was standoff-only). Add a
   deliberate facing-variation cell in D2; this is the mechanism the track-C frame study
   identified as load-bearing.
9. Previously deferred, now answered on D1: **occlusion is a non-issue** (all six bodies
   100 % labelled on every take, including with the operator standing at the robot);
   **hunting is absent** (max EE backtrack 0.054, exclusion rate 0.000 in every block —
   the block-aware rule was never stressed); **contact detection fires reliably** (61/62
   takes) but **gate 9 is NOT SCOREABLE — the demo bag carries no F/T topic**, so the
   mocap cut has no second detector to agree with. Declared, not worked around. **Add an
   F/T stream in D2.** Operator lag **fails gate 5 at 271 ms** (223–324 ms per block;
   three takes at the 350 ms search cap, so it is a lower bound) — decomposed into a
   **242 ms tracking component** (sd 33 ms, invariant to tempo: slow 245, fast 244 ms —
   the signature of dragging a compliant arm, **a capture artifact that will not exist
   when the robot moves under its own power**) and a trigger delay **not resolvable in
   time** (sd 1193 ms).
10. **Positional task tolerance — STILL UNMEASURED, and now a PREREQUISITE**, not an
    orthogonal extra: D2's thresholds cannot be pre-registered without it. See CURRENT
    FOCUS.
11. Write the track-D record into `kmp_development.md` — **CLOSED.** §30–§33 carry the
    calibration gates, registration, protocol battery, model comparison, settled scope
    and the D2 recording critique.

**NEW open items from the D1 scoring:**

12. **Sample-timing continuity is a FAILED gate hiding behind a passed one.** Labelled
    fraction 1.0, but the track-C mocap sender stall persists: intra-take `dt` reaches
    **84.5 ms**, exceeds 20 ms on 0.52 % of frames, and **every one of the 62 takes
    contains at least one stall**. Naive finite differences put **38/62 takes above a
    physically impossible 5 m/s**. Routing velocity through
    `input_ablation_posvel.stall_aware_velocity` is **mandatory, not optional** — it is
    what turned the lag estimate from incoherent into coherent. **Fix at the sender;
    price the repair before quoting the synchrony number.**
13. **The launch trigger is keyed to nothing measured.** Ranked by how tightly the CA
    holds them at launch (within-block, null drawn from the **approach** window):
    time-to-contact is tightest but **tautological**; separation is the tightest genuine
    candidate at **CV 0.321 (±32 %)**; closing speed 0.359; tau **0.968** and *not* the
    invariant (0.502 s slow vs 0.234 s fast); time since OA onset is the **loosest**, so
    it is **not a fixed reaction delay**. In **10 of 60 takes the EE launched before the
    OA had any sustained closing motion.** This **stopped mattering** for the model — the
    go behaviour emerges continuously from the map (demonstrated displacement 9 mm at
    650 mm separation, 105 mm at 100 mm) — but if launch timing matters to the
    interaction's impact, **give it a defined go-cue rather than more takes of free
    timing.**
14. **The two tightest non-tautological launch candidates are separation and closing
    speed** — exactly the two channels of the frozen input spec. Neither alone is a tight
    invariant; a map over both may do better than either. Keep expectations low.

**Added by the Tier-0 results (2026-08-04):**

15. **The synchrony margin is conditional on high-rate sensing — OPEN and gating.** At
    26 Hz / 50 ms the velocity advantage inverts (−27 ms against +133 ms clean). Whether
    the *deployed* system is Vicon or markerless was parked as a pre-deployment question
    and is now **the question the entire timing contribution rests on**. **Tier 1.1**
    makes it decidable offline by scoring the lookup at the same rate — the comparison
    that was never run.
16. **The arrival metric is self-referential and is being replaced — OPEN, Tier 1.2.**
    Synchrony *improves* on held-out blocks while every other metric degrades. Re-define
    against the observed fist; re-score the full comparator set through it; re-freeze
    every D2 threshold afterwards.
17. **The lag-corrected numbers are WITHDRAWN as an improvement — CLOSED.** `pad`
    manufactured a plateau over a window in which the real EE moves 53.8 mm; under
    `truncate` the endpoint is 40.8 mm, worse than uncorrected. Corrected and
    uncorrected rows must not share a column; only `frac_err`, `shape_r` and window
    fractions compare. Keep `truncate` as the variant for the capture-modality thought
    experiment; do not quote it as a gain.
18. **The commit-displacement grid buys no generalization — CLOSED, and it changes the
    D2 budget.** Holding out the whole 23-take block costs **−2.6 mm** against a
    volume-matched control. Fold it into D2 as a crossed factor at 6–8 randomised levels;
    do not spend 24 takes on it. Conversely **bearing is priced at +29.4 mm at contact**
    and becomes the backbone — though **Tier 1.3** must first separate the bearing axis
    from the block-C effect, since block C moves bearing, path length and start location
    together at n = 9.
19. **The commit-pose definition is not frozen — BLOCKING on D2 recording.** It must
    include the anthropometric scaling (vertical on head height, horizontal on measured
    functional reach with head height as the deployment fallback) and the reachability
    cap. See the COMMIT POSE section in CURRENT FOCUS. **No D2 take is valid against an
    unfrozen commit rule** — it is the origin of the model frame.

**Added by the D2 recording (2026-08-13):**

20. **CLOSED 2026-08-14 — D2 is modelled and all offline work is complete.** W1–W7, the three
    §55 agenda items and all five queue items are done or diagnosed (`kmp_development.md`
    §45–§79). **The remaining work is capture and live, not analysis:** positional task
    tolerance (top blocker), the calibration re-export (§65), and a hardware jerk check
    before any participant (§71).
21. **Two `h_tool` values, both correct — CLOSED, and recorded so it is not
    re-litigated.** `h_tool 0.1865` is the **registration tool** (used only for the
    Vicon→base solve, hence its appearance in the D1 registration record); `h_tool
    0.378` is the **interaction prop**, on the arm for every D1 and D2 demonstration and
    therefore the definition behind `/t_ee` in both corpora. **The D1↔D2 EE comparison is
    valid because both demo corpora ran the same prop.** Two standing consequences:
    (a) never cross the constants between the registration path and the demo path —
    a 191 mm silent offset; (b) **the same prop must be used through KMP development and
    deployment**, because a prop change re-defines the contact face and invalidates both
    the measured per-subject contact offsets and the positive contact floor (D2-1).
22. **Standoff cancellation is untested and is the derived commit's central claim.**
    D1 measured **141.5 mm of correction change per 231 mm of stance shift** under a
    preset commit. The P cell (stance probe, 6 takes × 5 subjects) is the instrument.
    **This is the first real result available from the corpus and it comes before any
    model fit** (W2).
23. **Facing / yaw cancellation — STILL UNTESTED, now on two corpora.** D1's block F was
    standoff-only; D2 recorded no facing-variation cell. It is the mechanism the track-C
    frame study identified as load-bearing. **Add it at subjects 6–10 or state it as a
    permanent scope limitation.**
24. **Contact-agreement timing is unscoreable at the specified tolerance.** ±3 frames is
    ±12.5 ms; the measured mocap↔robot offset is +26.6 ms and exists on **one subject
    only**. Widen with the ceiling stated, or validate against visual inspection on a
    sampled subset. **Do not report a pass on the gate as written.**
25. **Re-don repeat — STILL OPEN, five sessions overdue.** `functional_reach_mean` is
    the recruitment axis and still has no error bar from a re-donning. Cheap; add it to
    the next session before subjects 6–10.
26. **α's re-freeze is a capture-side decision this workspace must not pre-empt.** The
    finding (functional form wrong, not value) is reported; the fix belongs to the
    capture workspace and is decided once. **This workspace does not rescale data to
    compensate** — it conditions on `commit_height_residual` and says so.
27. **Positional task tolerance — STILL UNMEASURED**, and it is now the only thing
    standing between D2's results and an absolute pass/fail. Until it exists, **D2 gates
    are margins over baselines, not millimetre bars.**

---

## What NOT to build (yet / here)

**Added for D2 (2026-08-13) — these are the ways this corpus gets wasted:**

- **Do not read raw D2 bags here.** The export is the interface. The bags stay in the
  capture workspace; the two F/T topics alone are 7.8 M messages per session and the
  training segment is a few seconds of a ~15 s cycle. If the export is missing a field,
  **the fix is a re-export request, not a bag reader in this workspace.**
- **Do not trim the hold out of the training segment.** It is the most dangerous
  available mistake on this corpus: it is what makes the deployment query on-support and
  its absence produces the lunge. Subsample at **fit** time, declared, never at load time.
- **Do not join on `take_idx`.** It fans out 3:1 on D2_02 and silently triple-counts.
- **Do not de-duplicate D2_02's three take-58 segments.** They are three real Z-cell
  bumps. Averaging or dropping them is a modelling choice to declare, not cleaning.
- **Do not apply `stall_aware_velocity` to D2 by reflex.** It is a D1-legacy repair for
  a sender defect fixed at source; on a clean stream it is an unpriced smoother on the
  channel that carries the timing claim (D2-9 #9).
- **Do not quote a pooled whole-segment RMSE as the model result.** The hold dominates
  it. Approach window plus `frac_err`, always — the same error Tier 0 had to correct on
  D1, and it is worse here because the correction is smaller.
- **Do not pool D2_05 into anything that treats commit placement as a corpus constant**,
  and do not treat it as a bad session — it has the smallest contact-offset deviation in
  the corpus.
- **Do not rescale, re-derive or "correct" the commit rule offline to compensate for α.**
  That is a per-user correction wearing an analysis costume, and it makes the
  cross-subject claim circular. Condition on the residual instead.
- **Do not claim robustness to where the human starts.** Start location is still a tube;
  δ moved the offer, not the hand's origin.
- **Do not separate bearing from displacement.** They are confounded by design and the
  design reason is good. Report the joint effect and say which two readings it admits.
- **Do not build a per-subject calibration into the model path.** Five calibration files
  now exist and their existence is not licence. The body reaches the model through one
  channel: the observed fist trajectory in the commit frame.

- **No orientation certification on BH1/BH2** (track A Invariant 1). The
  fist-bump data is where an orientation verdict becomes identifiable —
  provided its own QC gates pass.
- **No scoring on position alone as the *pivot* verdict.**
- **No hierarchical / across-users KMP; no arm-length runtime input; no
  standoff-conditioned layer** (see the one-level section). **But offline
  representation / feature investigation — relational inter-fist encodings,
  body-relative frames, anthropometric covariates — IS in scope and is the current
  focus** (CURRENT FOCUS section). Only the *runtime commitment* of any winning
  representation is gated (zero-enrollment, ≤1–2 measured scalars, no dense
  skeleton). Do not conflate the licensed offline exploration with the forbidden
  runtime hierarchy. **Track D sharpens this, it does not relax it:** the new
  torso/upper-arm/lower-arm bodies exist to make arm length *measurable offline*.
  Segment lengths, joint centres and functional reach are **capture-geometry drivers
  and analysis covariates only** — do not route any of them into a model input, and
  do not treat a per-subject calibration file as licence for per-user correction
  (that is the forbidden enrollment path wearing a new name).
- **No quaternion orientation-KMP** until the cheap rotation-vector / axis
  test passes on the relevant track's data.
- **No live ROS2 / robot / live-mocap / safety-envelope / interlock work** —
  migration concerns. (Offline rosbag2 *reading* is in scope.) **This now also means
  recording:** capture, bagging and the Vicon→robot-base registration *recording* are
  ROS2-workspace tasks (workspace-boundary note at the top). This workspace analyses
  the copied bag and reports the residual; it does not acquire it.
- **Do not build the calibration pipeline as a one-off analysis of
  `Initial_Calibration/`.** The deliverable is a **repeatable per-subject pipeline**
  (C0/C1/C2 → `subject_calibration.json`) that every future participant runs. A
  script that only works on the pilot bag has to be written twice.
- **KMP replaces the INTERACTIVE segment only** (downstream) — DMP
  approach/retreat, orchestration, IK, FRI all stay. For fist bump this now
  includes: F/T ends the segment, DMP handles retreat, compliance handles the
  physical give (tuning deferred, separate work item). **NARROWED 2026-07-29:** the
  interactive segment is now **commit→contact only**. The DMP also owns the
  rest→commit approach (goal from the observed fist), so the KMP's job is fine
  adjustment + hold/go timing, not the whole meet. Do **not** train the KMP on the
  rest→commit traverse — at deployment it never sees that segment, so those samples
  are a domain mismatch *and* the one-to-many region that motivated the seam.
- **Do not "fix" the parked-fist / timescale-mismatch degeneracy by FILTERING the
  transit samples.** Dropping them leaves quasi-static settled pairs only — one
  high-value point per demo, sparse in the meeting-location space: §14's static-map
  trap in a new costume. The repair is **protocol** (create genuine post-commit target
  motion), never sample selection.
- **Do not treat the TRACK C RE-ANALYSIS as confirmatory.** It parameterizes and can
  falsify the input spec; it cannot establish correction content (both ends were
  pinned → near-floor variance **by construction**), and the corpus's
  multiple-comparisons budget is spent. Freeze definitions/thresholds into the output
  JSON before running, and do **not** modify `dataset_fistbump.py` — the commit-frame
  adapter and correction-space scorer go in as **siblings** so every prior track-C
  number stays reproducible.
- **Do not fix the commit back-off distance `d`.** A single commit separation leaves
  the map with zero coverage in its own primary input dimension and guarantees an
  off-support query the first time the live commit trigger errs. Stratify it.
- **Do not quote the whole-segment D1 RMSE (11.3 mm) as the model result.** The segment
  is **79 % pre-approach hold**, where the true displacement is ~0 and commit-and-hold
  already predicts exactly that (`frac_err` **0.85** there). The trajectory number is
  **22.9 mm over the approach window**; quote that, **29.9 mm at contact**, `frac_err`
  **0.32** and **83 ms synchrony**. `frac_err` is immune to the dilution because the hold
  cancels from numerator and denominator.
- **Do not chase spatial-correction coverage.** Gates 1, 4 and 4b fail on D1 and are
  **out of scope** per the settled scope, not a target. The correction envelope is narrow
  (41 mm variation, 26° × 17°) and that is accepted.
- **Do not build a trigger model.** The go behaviour emerges continuously from the map;
  no discrete trigger is needed at all.
- **Do not treat block E as evidence the map handles hesitation.** The EE never
  differentiated hold from go, so it is a passed **negative control**, not a capability.
- **Do not re-open the 98-demo track-C corpus.** Its multiple-comparisons budget is spent
  and the commit-relative re-analysis was the last licensed study on it.
- **Do not rely on the two-segment arm model (upper arm / forearm).** The elbow hinge fit
  fails on two independent recordings and the split inherits a 16 mm centre residual.
  `functional_reach_mean`, which depends only on the shoulder fit, survives and is the
  recruitment axis.

---

## Reuse surface (don't rebuild)

| Need | Reuse | Location |
|---|---|---|
| **Track D2 — the recorded corpus (2026-08-13). This is the live data; everything here is INPUT, not to be rebuilt:** | | |
| **The D2 corpus itself** — long-format streams + per-take label/derivation records + `corpus_manifest.json` (carries `bag_selection`, `n_segments`, `n_conditions`, `repeated_take_idx`, `missing_take_idx` per subject) | `exports/D2_corpus_20260812/` — 5 subjects, 290 segments, 2.7 G; produced by the capture workspace's `d2_export.py`. **Consumer guide `d2_export_README.md` ships inside the export** — read it, but note it documented `body` as bytes when it is `<U14` **str** | copied in from the ROS2 workspace |
| **The five calibration bags** (`D2_<nn>_Calibration`) — six-step sequence, per-subject α cross-check, shoulder/elbow articulation | exported in **`--full` mode** (no `/commit_event`); consumed by the existing C0/C1/C2 pipeline | copied in |
| **D1 comparator** | `D1_1_Demos`, **62 takes**, preset commit — exported via `--d1`. Its `/block_label` is a **bare block letter**, so the exporter refuses to back-fill displacement rather than fabricate zeros | copied in |
| **BUILT (2026-08-13):** D2 loader — segmentation contract, field authority, schema feature-detection, contact-offset verification, per-take manifest | `experiments/dataset_d2.py` → `notes/d2/<subject>_manifest.json`; **sibling of `dataset_fistbump.py`, do NOT edit it**; `read_rosbag.py` has **zero** D2 awareness and cannot read this data | this workspace |
| **BUILT (2026-08-13):** commit-relative featurizer for D2 (achieved-FK origin, robot→fist +X, `[sep, closing speed]` → correction) | `frames/commitrel.py::commit_frame_d2` / `bearing_delta_deg` / `closing_speed_d2` (ADDITIVE) + `experiments/features_d2.py`; extends `frames/commitrel.py` — built for the track-C re-analysis; **the D2 commit is genuinely body-derived, so re-run rather than inherit its conclusions** | this workspace |
| **BUILT (2026-08-13):** baseline set incl. `hold` (stay at commit) | `experiments/d2_baselines.py` → `notes/d2/baselines.json`; `demo12_d2` lets `d1_kmp.comparators` + `eval.d1_metrics` run on D2 **unmodified** | this workspace |
| **BUILT (2026-08-13):** observed-fist arrival metric (signed `Δt`, perpendicular miss, never-arrives flag) | `experiments/d2_arrival.py` → `notes/d2/arrival.json`; metric machinery is `eval/d1_arrival.py` **unmodified** — D2 supplies `contact_state` + `commit_pos` + a `t` alias. NOT a new `eval/arrival.py` — spec in the FORMER CURRENT FOCUS ARRIVAL METRIC section; now implementable with per-subject contact offsets | this workspace |
| **BUILT (2026-08-13):** orientation-channel scoring (output rows 3:6) — full-SO(3) geodesic, the complete null set (`hold` / `const` / `dist` / leakage-flagged `const_prof`), and the within-subject reactivity check on assigned `[δ, d]` | `experiments/d2_orientation.py` → `notes/d2/orientation.json`; `_tgt6` is the 6-row target and `_dist6` generalizes the lookup past row 3 **without editing `d1_kmp`**. **Result is negative (§61)** — the channel is a stereotyped profile; do not re-run expecting a win | this workspace |
| **BUILT (2026-08-14):** H-cell hold/go, two-part pre-registered test, with a calibrated null and a post-hoc pause-duration split | `experiments/d2_hesitation.py` → `notes/d2/hesitation.json`. **Result: FAILS the ≤0.5 bar (§63)**; the raw ratio is **degenerate for any separation-only model** — read model rows through `diff_err_vs_demo`, never the raw ratio | this workspace |
| **BUILT (2026-08-14):** 26 Hz / 50 ms rate ablation, LOSO | `experiments/d2_rate_ablation.py` → `notes/d2/rate_ablation.json`; `degrade16` re-derives **both** channels from the degraded stream via `closing_speed_d2` and handles the duplicated contact timestamp. **Never decimate a clean derivative** | this workspace |
| **BUILT (2026-08-14):** D1↔D2 delta, **assembled from frozen artifacts — neither corpus re-fitted** | `experiments/d1_d2_delta.py` → `notes/d2/d1_d2_delta.json`. Excludes `never_arrives` (paired metric, different test sets); normalises pos@contact by each corpus's own `hold_approach_mm` | this workspace |
| **BUILT (2026-08-14):** `dist` baseline-validity audit — irreducible 1-D bound, resolution sweep, bin occupancy, clamping, estimator choice | `experiments/d2_dist_audit.py` → `notes/d2/dist_audit.json`. **`dist` is near-optimal for its class** (within 0.6 % of the bound), so the margin over it is real — but it measures *what a scalar lookup cannot do*, not what learning buys | this workspace |
| **BUILT (2026-08-14):** KMP vs k-NN on the **full** metric set incl. hold creep and launch timing; oracle-k in the baseline's favour | `experiments/d2_knn_full.py` → `notes/d2/knn_full.json`. **k-NN k=100 matches or beats the KMP on accuracy, arrival, creep and launch (§69)** | this workspace |
| **BUILT (2026-08-14):** §51's covariance gate applied to k-NN proxies; **amplification** = uncertainty rise ÷ error rise | `experiments/d2_knn_covariance.py` → `notes/d2/knn_covariance.json`. **eq.26 never drops below 1; both k-NN proxies do (§70)** | this workspace |
| **BUILT (2026-08-14):** deployment readiness — RMS jerk vs the demonstration, covariance detection operating point | `experiments/d2_deployment_readiness.py` → `notes/d2/deployment_readiness.json`. **KMP 3–6× smoother than k-NN but ×4.3 the demo — check on hardware.** Covariance usable at 79.7 % / 10 % (§71) | this workspace |
| **BUILT (2026-08-14):** output speed-profile characterisation with an oracle `ramp` / `fist_mirror` null hierarchy, raw vs smoothed | `experiments/d2_profile_shaping.py` → `notes/d2/profile_shaping.json`. **Result: r ≈ 0 for EVERY arm (§74)** — nothing reproduces the profile, and for a bump that is largely correct. **Build the `ramp` null at the TRUE launch and analyse strictly inside it** — built inside the trimmed window its `np.gradient` step artifact carries a whole spurious correlation | this workspace |
| **BUILT (2026-08-14):** `pos@contact` decomposed — alignment vs shortfall at the contact plane, against the **observed fist**, corrected for the expected fixture geometry `R_ee·r_bar` | `experiments/d2_contact_alignment.py` → `notes/d2/contact_alignment.json`. **§79 — the conflated metric charged temporal lag as spatial error.** Axis sensitivity (base +Y vs robot→fist) is 4.4° median and **not** load-bearing | this workspace |
| **BUILT (2026-08-17):** contact scored against the **PROP FACE** — a physical hit/miss, not a distance. 50 × 86 mm rectangle; **two references scored on identical takes** (`latch` = primary, `demo_loso` = what it first shipped with) | `experiments/d2_prop_face.py` → `notes/d2/prop_face.json`. **§80–§81 — the alignment bar is physical and the reference is an independent measurement.** Quote **`on-face %`**, not `reach %`. **The prop's 50 mm VERTICAL extent is the binding constraint — every miss is vertical** | this workspace |
| **BUILT (2026-08-18):** D2 **person curve** — performance vs number of training BODIES, two arms (`natural` = all takes from k bodies; `volume_matched` = 58 takes, k bodies) | `experiments/d2_ntrain_curve.py` → `notes/d2/ntrain_curve.json`. **§89.2 — saturates at TWO bodies; BODIES buy ~19–30× more than TAKES.** 145 fits, parallel (BLAS pinned to 1 thread — 16-way threading thrashes on fits this size). **The `k=4` natural point IS the shipped LOSO fold and gates against it** (0.0000 pt). ⚑ **Draw the saturation null WITHIN fold** — the pooled spread is 10.9 pts and is dominated by *which body is tested*, the within-fold spread is 0.95 | this workspace |
| **BUILT (2026-08-18):** does body geometry reach a commit-relative model? — the A1→A2→A3 chain (n=290) plus the n=5 covariate question | `experiments/d2_body_covariates.py` → `notes/d2/body_covariates.json`. **§89.3 — NO IDENTITY CLIFF** (residual span 7.97 mm < within-subject scatter 10.18 mm). It is **unlikeness to the corpus, not stature**, that moves queries off-support (\|Δheight\| ρ=+0.90 vs linear ρ=+0.40). ⚑ **At n=5 the covariates are rank-collinear (max \|ρ\|=0.90) — NOT IDENTIFIED**; exact permutation over all 120 orderings + jackknife, never an asymptotic p | this workspace |
| **BUILT (2026-08-18):** is the k=2 plateau a five-body artifact? — **corpus jackknife**, drop each body and rebuild the whole curve | `experiments/d2_ntrain_curve_jackknife.py` → `notes/d2/ntrain_curve_jackknife.json`, 140 fits. **§89.6 — SHAPE robust (4/5 flatten by k=2), LEVEL not (7.76 pt span, driven by D2_05).** Sibling of `d2_ntrain_curve.py`, which is NOT modified. ⚠ **Bounds composition-dependence DOWNWARD only** — every sub-corpus is smaller than the real one | this workspace |
| **EXPORT (2026-08-18):** cross-user **reference tables** T1–T4 — unseen-body cost, person curve (**with the k-NN column**), bodies-vs-takes, mechanism + cliff test | `experiments/d2_cross_user_tables.py` → `notes/d2/D2_cross_user_tables.png` / `.pdf`. **This is the sheet to cite for §89.** Rendered from `loso.json` / `ntrain_curve.json` / `body_covariates.json` / `prop_face.json`, so it cannot drift. **The k-NN column is carried deliberately** — without it T2 reads as a KMP-specific generalization result, which §89.5 says it is not | this workspace |
| **EXPORT (2026-08-18):** cross-user one-page figure — person curve, support-distance degradation, cliff test | `experiments/d2_cross_user_figure.py` → `notes/d2/D2_cross_user.png` / `.pdf`. Rendered from the two gated artifacts, so it cannot drift. **Deliberately NO error bars on the curve** — the pooled spread would show fold identity while looking like sampling noise; per-subject lines are drawn instead | this workspace |
| **BUILT (2026-08-18):** §84's ball model — fist as a ball about the marker — **tested and REJECTED** | `experiments/d2_ball_model.py` → `notes/d2/ball_model.json`. **§88 — do not re-score anything under it.** The marker sits **54 mm above the face's top edge**, so a marker-centred ball is an ARRIVAL test; the fix collapses to the point model + dilation already shipped. Runs off the frozen prediction cache behind a **reproduction gate** (reproduces `prop_face.json` to 0.0000 pt) — copy that pattern for any cached re-analysis | this workspace |
| **BUILT (2026-08-17):** per-take **admission QC** — the gate D2 never had. Contact (demo lands on the face) + coordination (no lunge, not too late); thresholds frozen and physically anchored | `experiments/d2_take_qc.py` → `notes/d2/take_qc.json`. **§86 — 33/290 rejected; the two families are largely DISJOINT** (contact-only 12, coordination-only 9). Instrumental QC does not bind. **A loader gate proves the loader; an admission gate proves the take** | this workspace |
| **BUILT (2026-08-17):** the 2×2 that separates *training hygiene* from *bar movement* when takes are excluded | `experiments/d2_qc_effect.py` → `notes/d2/qc_effect.json`. **Never quote a filtered TEST set as a result** — the demonstration is the control, and its +6.6 prices the easier test. Apply the gate to **training only**: KMP +1.1, k-NN 0.0 | this workspace |
| **STANDING RULE (2026-08-17):** an export is NOT a quality-checked dataset — segmentation decides a take's boundaries, never its quality | `notes/EXPORT_IS_NOT_VETTED.md` — the §86 checklist for every future corpus. **A loader gate proves the loader; an admission gate proves the take** | this workspace |
| **REFERENCE (2026-08-17):** complete D2 metric inventory — every metric, what it measures, its headline value, and whether it is primary / demoted / retired | `notes/d2/METRICS_INVENTORY.md`. Read the **status column first** — six metrics have been demoted or retired since first quoted | this workspace |
| **EXPORT (2026-08-17):** the metric matrix — selected metrics × arms × **test conditions** (LOSO 240 Hz, 26 Hz, both contact references, both QC training pools) | `experiments/d2_metrics_table.py` → `notes/d2/metrics_table.csv` (long, machine-readable) + `.md` (wide, readable). **Assembled from frozen artifacts — regenerate, never hand-edit.** `kmp` is the GATED arm; `knn_full.json`'s KMP is **ungated** and is carried separately | this workspace |
| **EXPORT (2026-08-17):** shareable one-page metric headline — **PNG + PDF** | `experiments/d2_metrics_figure.py` → `notes/d2/D2_metrics_headline.png` / `.pdf`. Rendered from `metrics_table.csv`, so it cannot drift. **Deliberately does NOT bold a per-row winner** — on the accuracy block that would manufacture a visual claim McNemar p = 0.122 does not support | this workspace |
| **BUILT (2026-08-17):** M1/M2 — `pos@contact` decomposed into **placement** (in-plane) and **lag** (closing axis), EE-vs-EE in the prop frame, so **no reference can move it** | `experiments/d2_endpoint_decomp.py` → `notes/d2/endpoint_decomp.json`. **§87 — 62–69 % of `pos@contact` was never placement.** Quote **`place_mm`**; `along_ms` is an **UPPER BOUND** only. The frozen gate is **VOID** (arrival Δt is frame-quantised) — replaced post-hoc by a path-match test with `hold` = 0.00 as its positive control | this workspace |
| **BUILT (2026-08-17):** single source of truth for the per-subject fixture offset, + the metric audit of what depends on it | `experiments/d2_contact_offset.py` (`latch_reference`, `donning_reproducibility`). **Returns METRES** — the export is mm. **Negate `d_ee_*`** (export is EE−body). §82 lists which metrics are structurally immune | this workspace |
| **DATA (2026-08-17):** every `k`-press contact latch with **full EE pose** + all mocap bodies in-window — the per-subject alignment reference the corpus export stored orientation-only | `data/D2_contact_alignment_20260817/` (`d2_contact_ref_poses_v1`). Read `d_ee_*` for the prop-frame reference (**negate it** — it is EE−body) and `d_body_frame_mm` for the pose-invariant fixture offset. Filter `usable_for_offset` + `corpus_role == scoring_demos`; **judge stillness yourself** via `pos_sd_mm` | copied in |
| Confound-guard structure for any "does X explain Y" claim on D2 (**both** guards mandatory) | `experiments/reactive_content.py` — copy the guard + dispersion-reporting structure | this workspace |
| Stall-aware velocity repair — **D1-LEGACY, do not apply to D2 by default** | `input_ablation_posvel.stall_aware_velocity` — the sender defect it repairs is fixed at source (D2-9 #9) | this workspace |
| Reframed 12D demos (input frame applied) — track A | `build_trajectories(["BH1_2026_06_12"])` / `["BH2_2026_06_12"]` → `(12,T)` `[Baton pos+rotvec \| Receiver_Hand pos+rotvec]` | `intprim_py3/dev/Handover/vicon_handover_loo.py` |
| Rotation reduction (rotvec) | `rotation_dim_reduction_continuous` (scalar-first input — convert ROS quats first) | `intprim_py3/dev/util/pose_helper.py` |
| Metric defs / comparability target | error defs in `evaluate_6d_metrics`; eBIP BH1 LOO ≈ 21.9 mm | `intprim_py3/dev/util/visualize.py` |
| Origin construction to replicate | `rebase_to_observed_head_floor_yaw_quat` (yaw-only, floor-projected, `legacy_euler`) | `intprim_py3/dev/util/process.py` |
| Bag reader pattern (gap-split takes, async streams, QC/export) | `read_rosbag.py` — extend for the four-body two-human layout | `learning_from_demo/scripts/` |
| KMP core (ported + letter-G-validated) | the Stage-0 Python port | this workspace |
| KMP algorithm spec | `kmp_estimateMatrix_mean.m`, `kmp_pred_mean.m`, `*_mean_var.m`, GMM/GMR | `robInfLib-matlab/fcts/` |
| Capture protocol + QC checklist for the 07-07 bags | `FISTBUMP_CAPTURE.md` | project docs |
| **Track-C toolchain (built + validated 2026-07-08 — do NOT rebuild):** | | |
| FB bag reader + per-take QC/manifest (rates, takes, contact/onset detectors, gate, session-boundary) | `experiments/fistbump_qc.py` → `notes/fistbump_qc/` (reads mcap via `rosbag2_py`; `read_rosbag.py` is NOT on this machine) | this workspace |
| QC any NEW protocol session (FB4 = pilot recapture, FB5 = fb0709, future bags): registry + onset-anchored gate + manual overrides + gap report | `experiments/fistbump_qc_session.py` — add bags to its `SESSIONS` dict; do NOT copy `fistbump_qc_fb0708.py` again | this workspace |
| Static contact-pose analysis per session + cross-donning compare (axis collapse, static-C, roll decomposition) | `experiments/static_check_session.py` (`--compare`; emits `static_check.json`, FB3 schema) | this workspace |
| FB export/loader: QC-filtered takes → onset→contact cut → fresh `interaction_origin` → `(12,T)` handrel layout | `experiments/dataset_fistbump.py` — incl. `rotvec_canonical` (near-π branch fix, MANDATORY for fist-bump orientation) and `fb_variant_b_target` | this workspace |
| Track-C origin-frame validation gate (run before trusting any FB orientation number) | `experiments/validate_frames_fistbump.py` (incl. parity vs production reframe) | this workspace |
| Full-geodesic orientation scorer (task-defined orientation, FB invariant 6) | `eval/score.py::score_prediction_fullrot` | this workspace |
| FB Variant A/B experiment + kNN/naive baselines, LOTO + cross-session, shape/covariance reads | `experiments/variant_ab_fistbump.py` (`--grid` sensitivity) | this workspace |
| 3-subject LOSO (pooled training): raw/calibrated A+B, near-contact hybrid (R_NC=0.25m), static-C deployment read, roll split, shape, combined-vs-per-person | `experiments/loso_fistbump_3subj.py` → `notes/fistbump_loso/results_3subj.json` (all gates PASS 2026-07-09) | this workspace |
| 5-subject LOSO (same design + per-tempo readout; thresholds from the 5-subj freeze) | `experiments/loso_fistbump_5subj.py` → `notes/fistbump_loso/results_5subj.json` (pass/fail gates PASS 2026-07-10; hybrid−A splits by cohort — see run_log) | this workspace |
| Person curve (LOSO error vs n training people, volume-matched k=1..4) | `experiments/loso_ntrain_curve_5subj.py` → `notes/fistbump_loso/ntrain_curve_5subj.json`/`.png` (flattens k=2–3, plateau above floor; geometry-outlier folds flat) | this workspace |
| Input ablation [pos] vs [pos,vel] incl. stall-aware velocity (TAU=0.1 s) | `experiments/input_ablation_posvel.py` → `notes/fistbump_loso/input_ablation_posvel.json` (velocity ≈ free on RMSE, wins pos@contact) | this workspace |
| Frozen 5-fold orientation thresholds (pooling unit = subsession × tempo cell) | `experiments/freeze_thresholds_fistbump.py` → `notes/fistbump_qc/frozen_thresholds_loso_5subj.json` (2/3-subj freeze preserved in `frozen_thresholds_loso.json`) | this workspace |
| **Cross-user scaling study (2026-07-21 — DONE, see CURRENT FOCUS status):** | | |
| Offset-vs-scale decomposition (Test 1) + head-height correlation (Test 2) on the observed-fist channel | `experiments/offset_scale_decomp.py` → `notes/fistbump_loso/offset_scale.json`/`.png` (outliers fail by different mechanisms: fb0710 offset, fb0710b stature-orthogonal reach-shape) | this workspace |
| Representation ablation (Test 3): baseline-A vs relational-B (`p_obs−p_ctrl`) vs head-height-norm-C, 5-subj LOSO, pos@contact primary | `experiments/loso_scaling_ablation.py` → `notes/fistbump_loso/scaling_ablation.json`/`.png` (neither rep wins the frozen bar; C≈flat, B double-edged via standoff clamp; arm-length gap confirmed) | this workspace |
| Relational inter-fist input adapter (arm B) | `frames/handrel.py::relational_input` (separation vector; feedback law — uses the controlled channel) | this workspace |
| Head-height covariate (sole anthropometric scalar; offline-only) | `head_height_m` in `dataset_fistbump.load_fistbump` meta (`Hat_Observed` z at onset) | this workspace |
| Full plan + analysis for the above | `notes/CROSS_USER_SCALING_PLAN.md` (Tests 1–3, verdict tree, capture spec) | this workspace |
| **Reactive-content audit (2026-07-22 — DONE, CONFIRMS constant-output):** | | |
| Fraction of controlled-side output variance explained by observed approach features; de-confounds the fists-touch tautology (relative target) + per-person identity (within-subject); timing coupling spot-check | `experiments/reactive_content.py` → `notes/fistbump_loso/reactive_content.json`/`.png` (endpoint pos R²+0.92 is 89% tautology; within-subject relative-pose R²≈−0.03 → no reactivity; launch distance-keyed but placement stereotyped). Exposes `launch_dist_m`/`peak_closure_mps`/`approach_dur_s`/`p_ctrl_contact_world`/`q_ctrl_contact_world` as read-only meta covariates in `dataset_fistbump.load_fistbump` | this workspace |
| **Commit-relative re-analysis of the track-C corpus (2026-07-29, TO BUILD — siblings only, do NOT edit `dataset_fistbump.py`):** | | |
| Commit-pose derivation + commit-relative reframe adapter (approximate on this corpus: CA reference is world-pinned, not fist-derived — record the mismatch) | `frames/commitrel.py` (new) — build on `frames/handrel.py::relational_input` for the separation vector; reuse `rotvec_canonical` for orientation | this workspace |
| Correction-space scorer: error on (contact pose − commit pose), magnitude + direction | `eval/score.py` — new fn alongside `score_prediction_fullrot`, same conventions | this workspace |
| Timing-coupling analysis: within-subject, timestep-wise R² of CA motion state on `[separation, closing speed]`; **both §23 confound guards mandatory** | `experiments/timing_coupling.py` (new) → `notes/fistbump_loso/timing_coupling.json` — copy the confound-guard + dispersion-reporting structure from `reactive_content.py`; reuse its `launch_dist_m` / `peak_closure_mps` meta covariates | this workspace |
| Correction-space geometry → protocol constants (`d` range, adjustment-cell grid, pilot-gate floor) | same script family, emitted into the JSON as **frozen-before-run** definitions | this workspace |
| **Track D — calibration (2026-07-29, TO BUILD — reuse these patterns, do not start from scratch):** | | |
| Bag reading + gap-split segmentation + QC/manifest pattern for a vicon-bridge rosbag2 | `experiments/dataset_fistbump.py`, `experiments/fistbump_qc_session.py` (registry pattern: add the calibration folder to a `SESSIONS`-style dict rather than copying a script) | this workspace |
| Near-π rotation-vector branch fix (MANDATORY on any Vicon orientation stream) | `rotvec_canonical` in `experiments/dataset_fistbump.py` | this workspace |
| `interaction_origin` construction + parity gate (steps 1–2 covariates are expressed in it) | `experiments/validate_frames_fistbump.py`; origin spec `rebase_to_observed_head_floor_yaw_quat` | this workspace / `intprim_py3/dev/util/process.py` |
| Donning comparison (re-don repeat; static held-pose cluster compare) | `experiments/static_check_session.py --compare` (emits `static_check.json`) | this workspace |
| Head-height covariate — keep the calibration artifact's field name in parity | `head_height_m` in `dataset_fistbump.load_fistbump` meta | this workspace |
| **NEW, to write:** calibration reader + per-step signal-quality report (stage C0) | `experiments/dataset_calibration.py` → `notes/calibration/<subject>_qc.json` | this workspace |
| **NEW, to write:** joint-centre / segment fits (stage C1) + artifact (stage C2) | `experiments/calibration_fit.py` → `notes/calibration/<subject>_subject_calibration.json` | this workspace |
| **Track D — D1 interaction corpus (2026-07-31, SCORED — reuse, do not rebuild; D1's numbers are frozen, do not re-score):** | | |
| D1 protocol-gate battery (gates 1–10, thresholds frozen) — **already built and calibrated** | `experiments/d1_protocol_check.py`; negative control `--negative-control` → `notes/d1/trackC_negative_control_protocol_check.json` (all three adjustment gates correctly FAIL on track C) | this workspace |
| Demo-bag reader: gap-split takes + **in-bag block/take labels** (do NOT re-derive block membership) | new sibling of `experiments/dataset_fistbump.py` — registry/`SESSIONS`-dict pattern, **do not edit `dataset_fistbump.py`** | this workspace |
| Commit-pose derivation + commit-relative reframe | `frames/commitrel.py` (built for the track-C re-analysis; the D1 commit pose is genuinely fist-derived, so re-run the 3-way input test rather than inheriting its conclusion) | this workspace |
| Correction-space scorer (error on contact pose − commit pose, magnitude + direction) | `eval/score.py::score_correction`, alongside `score_prediction_fullrot` | this workspace |
| Reactivity gate with **both** confound guards (relative target + within-subject blocking) | `experiments/reactive_content.py` — copy the guard and dispersion-reporting structure; the guards are mandatory, not optional | this workspace |
| Input ablation `[sep]` vs `[sep, closing speed]` — **score on block E specifically** | `experiments/loso_commitrel_ablation.py` / `velocity_sensing_ablation.py` (clean 240 Hz row is the operating point; degraded rows are a documented bound only) | this workspace |
| **Track D — built and run during the D1 scoring (2026-07-31, do NOT rebuild):** | | |
| D1 KMP fit + full model comparison (`hold` / `const` / `sched` DMP-alone / `dist` lookup / `kmp [sep]` / `kmp [sep,vel]` / lag-corrected) | `experiments/d1_kmp.py` → `notes/d1/D1_1_kmp.json`; windowed split → `notes/d1/D1_1_kmp_windows.json` | this workspace |
| Instantaneous-correspondence reference construction (no phase) | `correspondence_gmr_reference` — same tool track B uses; **do not reach for a phase-indexed reference here** | this workspace |
| **Stall-aware velocity repair — MANDATORY on any track-D velocity channel** | `input_ablation_posvel.stall_aware_velocity`; without it 38/62 takes exceed 5 m/s and the lag estimate is incoherent | this workspace |
| Calibration C0/C1/C2 pipeline (built, run on two bags) | `experiments/dataset_calibration.py`, `experiments/calibration_fit.py` → `notes/calibration/<session>_calib_qc.json`, `<session>_calib_subject_calibration.json`; artifact identity now **derived from the bag path and first timestamp**, and carries `instrumented_arm` | this workspace |
| D1 protocol battery as run (gate 3 computed in the **base frame** — mandatory; a commit-frame correction has permuted axes) | `experiments/d1_protocol_check.py --d1` → `notes/d1/D1_1_protocol_check.json` | this workspace |
| Per-take manifest with every field tagged in-bag / derived / operator-reported | `notes/d1/d1_1_take_manifest.json` | this workspace |
| Registration result (AX=ZB, 25 samples, + Kabsch cross-check) | `notes/d1/registration_1785276260_result.txt` | this workspace |

Track-D data layout: **two bags per subject.** (1) One folder per calibration
(`D1_pilot_Initial_Calibration/`), rosbag2 via the vicon bridge, **scalar-last
quaternions**, six segments split by writer stop/start, **identified by order**
(invariant 1). (2) One **demo bag** per session holding all interaction takes across
**blocks A–F**, gap-split into takes, with **block and take labels carried in-bag** —
so interaction takes are *not* positionally labelled and the labels are the authority.
Bodies in both: `robot_top`, `Observed_Hand`, `Hat_Observed`, `Observed_Torso`,
`Observed_UA`, `Observed_LA`.

Track-A CSV schema: one file per object `traj_vicon_<Object>.csv`, header
`t,x,y,z,qw,qx,qy,qz`, **scalar-first quaternion**, ~243 Hz, takes concatenated
and split by time-gap. Model objects are Baton + Receiver_Hand; heads feed
`interaction_origin` only. **Screen BH2_2026_06_12 before use** — it has 58
*unscreened* demos vs BH1's 53 screened.

---

## Do regardless of variant outcome

- **Fix/quantify the ~25° rotation-reframe parity bug** in the shared reframe
  pipeline (representation / frame / hemisphere-continuity; masked by the eBIP
  first-frame calibration; confounds Variant B orientation if untouched). NOTE:
  the hand-relative *grasp* finding in §4 is reframing-invariant, so it is NOT
  this bug — don't conflate the two orientation problems. **This now gates the
  fist-bump Variant B too** — the fist-bump orientation verdict inherits the
  same reframe code path.
- **Vicon→robot-base registration — DONE for D1** (1.378 mm translation RMS, 0.861°,
  verified out-of-sample on all 62 takes). It remains a **per-session** requirement:
  re-measure for every subject/session and re-verify after any change to `h_base`,
  `h_tool` or the DH parameters. Carry the residual **alongside** every model number,
  never absorbed into it. Note the 52 mm EE↔hand convergence floor is the
  **flange→contact-face fixture constant**, not registration error — log it as a session
  constant and re-verify after any detach or refit.


## Reactive-KMP HR dataset (2026-07-02) — TRACK B, invariants and handling

### Dataset identity

This is the deployment-domain robot–human dataset, distinct from BH1/BH2 and from the fist-bump capture. Capture = operator backdrives the gravity-compensated LBR so the baton co-moves with the receiver's reaching hand; both streams logged to one rosbag2. Robot EE pose = live FK (true 1 kHz). Hand pose = local markerless RGB-D tracker (~20–26 Hz). It replaces the Vicon/PosEulerStamped path entirely.
Form is instantaneous correspondences (hand pose → EE pose), NOT the phase-indexed trajectories eBIP consumes. No phase, no onset-phase seed, no distance-cutoff segment. Do not route this data through the eBIP pipeline, build_trajectories, or the BH reframe.
Exported as one long-format CSV + JSON manifest; downstream segments on the demo_id column. Reader/QC/export tool is learning_from_demo/scripts/read_rosbag.py (ROS2 learning_from_demo workspace, not intprim_py3); it auto-detects the async 1 kHz-EE / native-rate-hand layout vs the legacy shared-timestamp layout.
**Status: HR Variant A (position-input KMP, 10 demos) built + tuned 2026-07-02 — nested-CV ≈ 25 mm, beats kNN (38 mm) and naive-mean (58 mm). Use the `correspondence_gmr_reference`, not phase.**

### Hard invariants (track B)

Quaternions here are scalar-last (x,y,z,w) (ROS convention) — the eBIP/BH source is scalar-first (w,x,y,z). Any reuse of eBIP helpers (rotation_dim_reduction_continuous, process.py, pose_helper.py) on this data must convert first. Same parity trap as system_overview §7.3; audit every quaternion read.
Alignment is async, not row-aligned. The eBIP "no resampling — rows are time-aligned" invariant does NOT hold here. EE is 1 kHz, hand is ~20–26 Hz, recorded on a shared bag-receive clock with native sensor timestamps retained (hand latency ~5 ms median, recoverable). Correspondences are built by the export tool; do not assume row i of the two streams is a simultaneous sample outside that tooling.
Smooth the HAND only, never the EE. EE is analytic FK with sub-mm step noise — leave it untouched. --smooth applies median + Savitzky–Golay to hand position and hemisphere-align + isolated-flip-slerp to hand orientation, per contiguous run and never across a dropout gap (validated: 1–4 mm median displacement, 4–7× roughness cut). Do not extend smoothing across gaps or apply it to the output stream.
Never interpolate hand ORIENTATION across a tracking dropout. Across a mid-reach gap, position interpolates acceptably (~2 cm typical, ~6 cm worst) but orientation does NOT — slerp across the gap errs up to ~165° (mid-reach rotation is non-monotonic and the tracker throws large single-step re-solve flips). This is the reason the first model is position-input.
--trim-onset runs BEFORE quality scoring. Onset = first frame the EE leaves its start pose for good AND the hand is net-approaching; keep a short pre-roll. Running it first is deliberate — a dropout in the discarded lead-in must not disqualify an otherwise-good demo. Do not reorder.
First model is position-input by design: hand position → full 6-DoF EE pose. Hand orientation is held OUT of the input because it is the least trustworthy channel (re-solve discontinuities, #4). Output stays full 6-DoF (FK is clean). Do not add hand orientation to the input for this model citing kmp_development.md's "include hand orientation in the input" — that guidance was written for Vicon-clean BH Variant B; on this deployment data the input-orientation channel is noise-dominated. Different dataset, different input-quality profile — this is not abandoning the relative-frame candidate. (The fist-bump track is Vicon-clean, so hand orientation IS admissible in its Variant-B input — track-B's exclusion is a sensor-quality rule, not a principle.)

### Notes / open items (track B)

Yield: 10 demos pass QC and are the first training set. ~9 more with larger mid-reach holes are held back (correspondences genuine but sparse mid-reach). Plan: trained on the 10 first; decide from HR Variant A behaviour whether the held-back demos are needed — do not silently fold them in.
Recurring defect is a single speed-correlated hand-tracking dropout (300–700 ms) during the fast part of the reach; tracker re-acquires 25–40 cm away near the baton. In the async structure these produce no false correspondences (unlike the earlier ZOH artifact) but leave a mid-reach coverage hole.
Frame to resolve before further training: §7.8 does not state what frame the exported hand/EE poses are in. kmp_development.md §6 assumes the input is in interaction_origin (receiver-head-anchored, yaw-only). This capture logs RGB-D hand + FK EE with no head stream, so the head-anchored origin may not be constructible from this bag. Confirm whether the export is raw sensor/base-frame or already reframed, and reconcile with the input-frame architecture before training — this is a parity risk on par with track-A invariant 1. (The fist-bump capture does NOT share this risk — it records `Hat_Observed`, so the origin is constructible by design.)