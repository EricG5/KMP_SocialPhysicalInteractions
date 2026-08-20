# KMP Development — Handover & Contact Interactions (claude.ai project context)

Self-contained development + decision record for the KMP work. **Nine phases:**

- **Phase 1 — BH1/BH2 offline orientation decision experiment (§1–§12), current as of 2026-06-24.**
  Offline only, on data already recorded (BH1, BH2) — days, not months. No ROS2, no robot, no live
  mocap. This is the *pivot-verdict* track; **PAUSED 2026-06-26** pending a re-record (§9).
- **Phase 2 — deployment-domain HR dataset + interaction use-case direction (§13–§16), added
  2026-07-03.** Real robot–human data; reactive position-input KMP built (HR Variant A); scope
  broadened from handover to **fist bump / high five**. This is the *deployment* track.
- **Phase 3 — fist-bump Vicon campaign + 5-subject verdict (§17–§21), added 2026-07-20.**
  Human–human fist bumps, 5 subjects, 98 demos; full LOSO evaluation; the orientation verdict that
  BH1/BH2 could not deliver becomes identifiable and passes. **This is the track that produced an
  actual verdict.** Outcome: **GO** (asymmetric — architecture not falsified; not a deployment
  claim).

- **Phase 4 — track-D calibration instrumentation (§24), added 2026-07-29.** The observed-agent
  marker set and six-step per-subject calibration; C0/C1/C2 pipeline built. Instrumentation only.
- **Phase 5 — commit-relative re-analysis of the track-C corpus (§25–§28), added 2026-07-30.**
  The frame question, the capture-design decisions it settled, and the pre-capture offline items.
- **Phase 6 — the D1 recording plan (§29), added 2026-07-30.**
- **Phase 7 — the D1 session: as recorded, as scored, and modelled (§30–§32), added 2026-07-31.**
  First kinesthetic **controlled-agent-led** capture. Instrumentation validated; **mutual convergence
  on a shared contact point measured** (~50/50 split at r ≈ 0.9); a KMP over
  `[separation, closing speed]` beats both DMP-alone and a distance-keyed lookup. **This is the
  strongest result in the project to date**, and §32 narrows the KMP's scope onto it. n = 1 subject.
  Phases 8–9 correct and narrow several of its numbers in place; read them together with it.
- **Phase 8 — Tier-0 offline work orders on D1 (§34–§38), added 2026-08-04.** *Are the D1 numbers
  real?* Mostly yes: the synchrony survives the stall repair, the frame buys space while velocity buys
  time, and the covariance is honest. Two corrections: the lag-corrected gain is **withdrawn** as an
  edge artefact, and block E is a **passed negative control**, not a capability.
- **Phase 9 — Tier-1 offline work orders on D1 (§39–§44), added 2026-08-04.** *Are they the right
  numbers, and do they survive deployment sensing?* Three design-changing answers: the timing claim is
  **240 Hz-only** (the position-only KMP is what survives at 26 Hz), block C is **three start
  locations** rather than a bearing axis, and the accommodation split is **a function of displacement
  magnitude with per-take sd 0.43**, not a constant. A non-self-referential **observed-fist arrival
  metric** is built and is the new primary.

Companion to the eBIP `KNOWLEDGE_TRANSFER.md` and to `CLAUDE.md` (workspace guide + full data
invariants for all tracks).

> **Reader's shortcut (updated 2026-08-04).** If you only read one part, read **§43 (what Tier 1
> changes in the D2 design)**, then **§40 (the rate-conditional timing verdict)**, **§32 (the settled
> scope)** and **§39 (the arrival metric that replaces synchrony)**. Phases 1–6 are the reasoning that
> led here and remain valid; Phase 7 is where the evidence lives and Phases 8–9 are where it is
> corrected and narrowed — §31, §35 and §37 all carry in-place correction blocks, so **do not quote
> them without reading the block at the top**.
>
> **Three things in the earlier text are superseded by Phase 7 and should not be read forward:**
> (1) track D is **controlled-agent-led**, not observed-agent-led — the robot moves first, to the
> commit pose, under the DMP (§30.0); (2) the "velocity adds ~1 %" reading in §28.1 and §30.7 was
> measured by *linear* regression and is wrong — velocity carries the arrival timing and needs a
> kernel to exploit (§31.3) — **but see §40: that is a 240 Hz statement**; (3) protocol gate 2 is
> **not applicable** to a CA-led recording, since the DMP pre-positions the robot and there is no OA
> presentation hold by construction (§30.5).
>
> **⚑ NEWEST WORK (2026-08-18), and it changes what to quote from §72.** **§90** is the
> **within-D2 frame ablation** — contribution 1 becomes a measurement rather than an assertion:
> the **output** frame is worth **14×** the input frame, and bodies are **3× less dispersed** in
> the commit frame than within-subject scatter. **§91** scores the **k-NN through the same §57
> gate** and withdraws the KMP's behavioural claims: creep → 0 for *every* gated arm, launch is a
> tie the KMP does not win, and `knn k=2000` is **smoother** than the KMP at equal accuracy.
> **§72 now carries three withdrawal banners — read them before quoting it.** Net: **the estimator
> case rests on calibrated uncertainty alone; the framing case is stronger and now measured.**
>
> **And three more superseded by Phase 9:** (4) the arrival **synchrony** statistic used throughout
> §31/§34–§37 is **self-referential** and is replaced by the observed-fist metric (§39) — the
> comparator ordering survives, the verifiability did not; (5) "**bearing** is the expensive axis"
> (§37) is a **start-location** effect (§41); (6) the ~50/50 accommodation split (§30.6) is a median
> with **sd 0.430** that **varies with displacement magnitude** (§42).

---

## 1. The one question

**Does a reactive, receiver-hand-relative KMP close the cross-user ORIENTATION gap on an unseen
participant?**

- **Pass** → justification to pivot the interactive segment from eBIP to KMP, and a deliberate
  thesis shift from predictive/anticipatory coordination to **reactive** coordination.
- **Fail** → the gap is data/sensing, not method. Keep eBIP, collect more participants. This is a
  real, publishable result, not a dead end.

## 2. Why the pivot (design philosophy, not just "eBIP failed")

- eBIP works **same-user** but does not generalize to unseen participants. Its BH2 failure is
  **off-support**: the unseen person sweeps a longer y-extent from further back to the *same*
  endpoint — a reach-SHAPE / start-offset divergence mid-trajectory, NOT an endpoint error
  (verified by an offline retarget test, 2026-06-24).
- The genuine value of KMP is going **reactive / position-driven**: it eliminates the entire
  phase-inference apparatus (phase-zero stall, tail collapse, train/live step-density mismatch,
  time roughness). Those are structural consequences of inferring a latent phase from a weakly
  phase-discriminative signal — not bugs to finish fixing.
- **Bet on the FRAMING, not the kernel.** A Gaussian kernel outside its training support
  extrapolates **smoothly, not correctly** — the same trap eBIP fell into. Robustness comes from
  (a) the reactive, human-closes-the-loop framing and (b) keeping queries in-support via a
  person-invariant relative encoding. The kernel's job is smoothness, not generalization.
- **Infrastructure framing:** the interactions must work with **unseen people**. KMP is meant to
  be **adaptive** (react to the observed hand), not a faithful recreation of a trained model.

## 3. Hard invariants (getting these wrong invalidates the experiment)

1. **ORIENTATION is the verdict, not position.** Position already transfers across people. Always
   score orientation separately and treat it as the decision.
2. **Set the acceptable orientation threshold BEFORE looking at results** (see §7).
3. **Run BOTH variants** — the baseline makes the candidate interpretable:
   - **Variant A (baseline):** bare reactive KMP, input = hand pose in `interaction_origin`,
     output = baton pose **absolute**. "Does reactive framing alone transfer?"
   - **Variant B (candidate):** same input frame (+ hand orientation in the input), output = baton
     pose in the **live receiver-hand frame**. "Does the relative frame fix orientation?"
   - The **delta B−A on the orientation metric** is the key number.
4. **The output hand-relative frame is LIVE, re-anchored every timestep — NOT frozen at onset.**
   Express baton in H(t) each step; reconstruct command as `baton = H(t) ∘ predicted_relative`.
5. **Output is full pose; orientation is the point** (but see §5 — score the axis, not roll).
6. **Score through the same metric definitions as the eBIP LOO harness** so numbers are
   comparable (eBIP BH1 LOO ≈ 21.9 mm position).

## 4. KEY FINDING — the existing BH1/BH2 data cannot deliver the orientation verdict

Offline investigation (2026-06-24). Recording quality is clean (0 NaNs, unit quats, ~243 Hz,
comparable reach extent, ratio ≈ 1.07). But the **orientation verdict is unidentifiable** on this
data, independent of KMP vs eBIP:

- **`Receiver_Hand` is a dorsal-wrist marker** (near the base of the hand), **inconsistently
  placed across the two users**. It captures wrist/forearm pronation + a per-user placement
  offset — NOT the grasp surface. The relative-pose invariant is a claim about the grasping
  surface, which was never measured.
- **The segment cutoff is distance-only.** `compute_cutoff` ends the segment at the first frame
  the baton↔hand *distance* settles — onset of proximity, not a seated grasp. Final grasp
  orientation is sampled before a confirmed rigid hold.
- **n = 2 users, no calibration pose** → genuine cross-person grasp difference cannot be separated
  from marker placement.

Measured (for the record, all confounded as above):
- Cross-user mean grasp difference: **12° absolute**, **35° hand-relative** (the relative frame
  made it *worse* — but this is confounded, NOT a falsification of Variant B).
- Receiver-hand orientation differs 30° (onset) → 45° (grasp) across users, pose-dependent (35.6°
  change) → rules out a constant marker-convention bug; the wrist variability is genuine.

**Conclusion:** Variant B is **untestable here, not falsified.** The orientation verdict moves to a
re-record. BH1/BH2 are scoped to validating the KMP port + eval mechanics, position, and reactive
framing — and to informing the capture protocol. **Do not lock the orientation threshold on
BH1/BH2.** (Also: BH2 has 58 *unscreened* demos vs BH1's 53 screened — screen before using BH2.)

## 5. Cylindrical symmetry — roll is a free DoF

The baton is a cylinder. **Body-z = long/symmetry axis** (body-x held vertical, body-y points
right when squared up; x and y are the *roll phase*).

- Rotation about body-z is **task-irrelevant** (and end-flip too, if ends are indistinguishable —
  symmetry group still to confirm).
- **Verdict metric = baton body-z direction error on S² (2 DoF)**, NOT full-SO(3) geodesic.
- **Learning target = the body-z axis; leave roll FREE** — when the robot is giver it chooses roll
  for IK/grasp. Don't fit the human's habitual roll (over-constraining + multimodal across unseen
  users). Removing this DoF also removes a source of the multimodality that made eBIP combining
  illegitimate.
- `demo_KMP_orientation.m` (quaternion KMP) fits a *unique* orientation incl. roll → would fight
  the free roll. **Reduce the target to the S² axis (or quotient the symmetry) BEFORE** applying
  quaternion KMP.
- On BH1/BH2 roll was NOT exercised (single habitual giver; all baton body axes 2–7° within
  session), so axis-only cross-user pointing diff (**~8°**) ≈ full-SO(3) (~12°) here. The symmetry
  bites in DEPLOYMENT (varying users / robot-chosen roll), not in this dataset. The ~8° pointing
  gap is **encouraging for feasibility**.

## 6. Frame architecture (settled)

- **Input frame = `interaction_origin`** — receiver-head-anchored, yaw-only, frozen at onset, zero
  offset. KEEP IT. Observed-side anchoring cancels the user's stance; strictly better than a
  robot-anchored frame for the standing-position problem.
- **Output frame:** Variant A = absolute (origin); Variant B = **live receiver-hand frame H(t)**,
  re-anchored every timestep (invariant #4).
- Input and output frame are **independent choices.**
- **Cross-user frame consistency is required for the orientation verdict** and is NOT waivable by
  "KMP is adaptive." KMP adaptivity buys POSITION robustness (human closes the loop); a per-user
  *orientation*-frame offset is off-support → kernel smooths but doesn't correct. Achieve
  consistency via **hardware** (repeatable-donning back-of-hand fixture) OR **software**
  (calibration pose). Decide empirically (see §9).

## 7. Decision criteria (set from training data, BEFORE any variant output)

Decision metric: geodesic **axis-direction** error (degrees) at the handover/grasp point on the
unseen user. **PASS requires BOTH:**

1. **Absolute (transferred):** error ≤ **2·σ_within**, where σ_within = RMS of the *per-session*
   within-session grasp-axis spread (pool within-session spreads — **never** the combined
   cross-session spread, which would bake the bias into the tolerance and manufacture a false
   pass). 2σ ≈ "within ~95% of natural human grasp variation."
2. **Causal (delta):** the relative frame closes **≥ 50%** of the Variant-A axis error:
   `(errorA − errorB) ≥ 0.5 · errorA`.

Plus a position sanity bound (must stay near eBIP-class ≈ 21.9 mm, not a regression).

## 8. Staged build plan

- **Stage 0 — Port & validate the KMP core.** Gaussian kernel over a generic input `s` (NOT the
  time+velocity derivative kernel); GMM/GMR front-end; eq.21 mean, eq.26 covariance. **Validation
  gate: reproduce the letter-G demo** (`demo_KMP01.m`) in Python before trusting the port.
- **Stage 0.5 — Grasp-invariant gate.** RESOLVED for BH1/BH2: orientation verdict is
  unidentifiable here (§4) → move it to the re-record. Screen BH2.
- **Stage 1 — Eval adapter.** Fixed scorer reusing the eBIP error *definitions* (the eBIP metric
  fn is phase/filter-coupled and can't be called on a KMP) + the **axis-direction orientation
  metric in degrees**. LOO driver mirroring the eBIP LOO.
- **Stage 2 — Frames.** `interaction_origin` (reused) + live, per-timestep-re-anchored
  receiver-hand output transform; Variant B adds hand orientation to the input.
- **Stage 3 — Variants A & B.** Train BH1, test held-out BH1 (LOO) + unseen BH2 (position +
  framing only on current data; orientation verdict awaits re-record). Decision = delta B−A.
- **Stage 4 — Combine readout.** Only meaningful if Variant B works: combined-LOO vs per-session
  LOO. Combining ≠ generalizing.
- **Do regardless:** fix/quantify the ~25° rotation-reframe parity bug in the shared reframe
  pipeline (masked by first-frame calibration; confounds Variant B orientation if untouched).
  NOTE: the hand-relative *grasp* finding in §4 is reframing-invariant, so it is NOT this bug.

The KMP port + eval (Stage 0–2) is **data-independent** and can be built now, in parallel with
data collection, so the verdict is one run away when good data lands.

## 9. Re-record protocol + capture sequence

The orientation verdict depends on the capture, not on KMP. **Capture sequence — step 2 is a
go/no-go gate:**

1. **Remake the `Receiver_Hand` marker** as a back-of-hand (metacarpal) constellation, distal to
   the wrist joint (drops wrist flex/deviation noise), with **repeatable donning** (rigid plate /
   fixture). Keep pipeline parity: same rigid-body name, scalar-first quat `(w,x,y,z)`. Do a
   1-person signal-quality sanity check before multi-person capture.
2. **Static grasp, ≥3 people, WITHOUT calibration first** + a deliberate **roll-about-body-z
   sweep**. Score cross-user spread as **body-z axis direction (S²)**.
   - **GATE:** axis collapses across people → premise validated, proceed. Doesn't collapse even in
     a static held grasp → cheap, profound result; rethink before (3).
   - Also decides whether software calibration is needed vs the fixture alone (if cross-user axis
     spread is within grasp tolerance ~≤10–15° → skip calibration).
   - The roll sweep also confirms the symmetry group (roll-only vs roll+end-flip vs grip-feature).
3. **Re-record handovers, same users.** Seating-aware cutoff (baton↔hand relative pose stabilizes —
   orientation + distance, not distance alone), enough post-contact frames, `interaction_origin`
   construction preserved.

**Optional calibration pose (software fallback):** flat hand, palm down on the table, fingers
along a marked line — fixes two anatomical axes (palm-normal = table-up, long axis = finger line).
Per-user offset `C_user = R_marker⁻¹ ∘ R_anat`, applied to all frames so "hand orientation" means
the same anatomical thing for every user.

## 10. What NOT to build (yet / here)

- **No hierarchical KMP** (Qian) — reach is near person-invariant (y-extent ratio ≈ 1.07);
  `interaction_origin` already does the subregion job; H-KMP is position-only. Hierarchical KMP ≠
  TP-KMP — don't assume the TP-GMM multi-frame formulation.
- **No quaternion orientation-KMP** until the cheap rotation-vector / axis test passes.
- **No scoring on position alone** (invariant #1). **No ROS2 / robot / live-mocap** here.
- **KMP replaces the INTERACTIVE segment only** — keep the DMP approach/retreat, orchestration,
  IK, FRI.

## 11. Reuse surface (don't rebuild)

| Need | Reuse | Location |
|---|---|---|
| Reframed 12D demos (input frame applied) | `build_trajectories(["BH1_2026_06_12"])` / `["BH2_2026_06_12"]` → `(12,T)` `[Baton pos+rotvec \| Receiver_Hand pos+rotvec]` | `intprim_py3/dev/Handover/vicon_handover_loo.py` |
| Rotation reduction (rotvec) | `rotation_dim_reduction_continuous` | `intprim_py3/dev/util/pose_helper.py` |
| Metric defs / comparability target | error defs in `evaluate_6d_metrics`; eBIP BH1 LOO ≈ 21.9 mm | `intprim_py3/dev/util/visualize.py` |
| Cutoff/onset/reframe pipeline | `process.py` (`compute_cutoff`, `get_interaction_start_indices`, `rebase_to_observed_head_floor_yaw_quat`) | `intprim_py3/dev/util/process.py` |
| KMP algorithm spec to port | `kmp_estimateMatrix_mean.m`, `kmp_pred_mean.m`, `*_mean_var.m`, GMM/GMR | `robInfLib-matlab/fcts/` |
| Port-validation oracle (letter-G) | `demo_KMP01.m` (octave-jupyter runnable) | `robInfLib-matlab/` |

Data CSV schema: one file per object `traj_vicon_<Object>.csv`, header `t,x,y,z,qw,qx,qy,qz`,
**scalar-first quaternion**, ~243 Hz, takes concatenated and split by time-gap. Model objects are
Baton + Receiver_Hand; heads feed `interaction_origin` only.

## 12. Open items

1. **Re-make hand marker** (back-of-hand, repeatable donning).
2. **Static-grasp gate** (≥3 people, no calibration, roll sweep) — validates/kills the relative-
   pose premise cheaply; decides calibration necessity; confirms symmetry group.
3. **Re-record handovers** with seating-aware cutoff.
4. **Port KMP core + eval (Stage 0–2)** in parallel — data-independent.
5. **Identify baton long axis from rigid-body/CAD** — confirmed body-z; confirm symmetry group.
6. **Fix/quantify the ~25° rotation-reframe parity bug** in the shared pipeline.

---

# Phase 2 — Deployment (HR) dataset & interaction use-cases (added 2026-07-03)

## 13. Current development status (2026-07-03)

Two workstreams:

- **A. BH1/BH2 offline orientation decision (§1–§12) — PAUSED 2026-06-26.** Stages 0–2 built and
  validated (KMP core reproduces letter-G; eval adapter; frames); BH1 Variant A built and
  validated. Orientation verdict is unidentifiable on this data (§4) → deferred to the re-record
  (§9). Resume = BH2 position/shape test + Variant B. This is the *pivot-verdict* track.
- **B. Deployment-domain HR dataset — ACTIVE.** A real robot–human dataset (operator backdrives the
  gravity-comp LBR so the baton co-moves with the receiver's reaching hand; EE = live FK @1 kHz,
  hand = markerless RGB-D @~20–26 Hz). Data is **instantaneous hand→EE correspondences, NOT
  phase-indexed** — do not route through the eBIP pipeline / `build_trajectories` / BH reframe.
  **HR Variant A** (reactive position-input KMP: hand position → full 6-DoF EE, 10 demos) built +
  tuned **2026-07-02**: nested-CV ≈ **25 mm**, beats kNN (38 mm) and naive-mean (58 mm); use the
  `correspondence_gmr_reference`, not phase. Full data invariants live in CLAUDE.md
  "Reactive-KMP dataset (2026-07-02)".

The interaction use-case discussion (§14–§16) came out of reviewing the HR recording methodology.

## 14. HR recording-methodology critique

The first HR handover demos were recorded as **coordinated co-motion** (operator drives the baton
to track the receiving hand throughout the reach) at varied handover locations, intending a dense
"position→position map with matching points throughout a motion."

Assessment:

- Empirically the streams are NOT tightly co-moving — in demo 0 the hand travels ~0.58 m while the
  EE moves ~0.15 m (~4×). Closer to "receiver reaches to a mostly-held baton" than active
  co-motion. So no degenerate identity map — but the deeper problem is a **static/dynamic
  mismatch**: the deployed model answers a *static* question ("hand rests HERE now → where should
  EE be?"), which coordinated recording samples cleanly **only at the terminal settle**.
- The transient (within-demo) correspondences are contaminated three ways: operator visuomotor lag
  (~150–300 ms), off-equilibrium EE (mid-move, not the resting response), and they coincide exactly
  with the speed-correlated **300–700 ms tracking dropout**. Per demo the one clean high-value
  datapoint is the settled meet → 10 demos ≈ **10 points in a 3-D handover-location space**
  (sparse), which threatens the in-support / distance-to-support bet.
- **KMP needs multiple demos per condition** for the eq.26 covariance / GMR reference — one settled
  point per location defeats the variance front-end. Repeat each location×speed ~3–5×.
- Recording must be **simultaneous co-execution**, not sequential — "reach, then position the
  robot" captures only the endpoint (= the static map).

## 15. Use-case fit — which interactions suit the reactive KMP

Direction lean (exploratory, not locked):

- **Static handover: DEPRIORITIZED.** A settle-detect + fixed grasp-offset + drive-there geometric
  policy solves it without a KMP. The KMP only earns its place when the **dynamics** carry the
  interaction.
- **Fist bump & high five: the BETTER fits.** The interaction *is* the dynamics (synchronized
  contact timing, orientation held through motion, recoil/give) → no cheap geometric baseline.
  "Square to the user" is a constant pose in the user frame = **person-invariant Variant-B**
  (live hand-relative output) encoding, and orientation here is **task-defined and identifiable** —
  unlike the ill-posed cross-user orientation of §4. Division of labor: for high five (a swing
  trajectory) let the **DMP handle approach/retreat, KMP the interactive contact segment**
  (consistent with §10 / "KMP replaces the interactive segment only").
- **Anticipatory (meet-in-motion) handover: still of interest, CONDITIONAL.** Viable only with
  velocity in the input AND the fast-phase dropout fixed. Weaker fit than fist bump / high five.
- **Gating risk for ALL dynamic variants = tracking that survives the fast/ballistic phase.** The
  speed-correlated 300–700 ms dropout eats the contact moment (the whole event) for fist bump /
  high five; handover tolerates it via the terminal settle, these do not. Validate **zero dropout
  in the contact window** as the first gate before any dynamic-interaction demo counts.

## 16. Anticipatory-interaction design (predictive handover, fist bump, high five)

- **Sample time-alignment ≠ behavioral anticipation.** The export tool aligns the async
  EE(1 kHz)/hand(~20–26 Hz) streams on the shared clock (recovers ~5 ms sensor latency) but does
  NOT remove the operator's ~150–300 ms reaction lag. Reactive backdrive teleoperation demonstrates
  a **lagging** EE; a map learned from it lags at deployment.
- **Velocity in the input `[hand_pos, hand_vel]` is necessary but not sufficient** — it makes the
  map an anticipation-*capable* policy, but a policy only reproduces the lead present in its
  targets. If the demonstrated EE lagged, the policy lags.
- **Anticipation comes from predicting the KNOWN future contact from the EARLY hand state
  (hindsight relabeling)** — label early-reach hand states with the recording's actual contact
  outcome, not with the lagging operator's EE. Immune to operator lag.
- **Decomposition:** (1) contact-point + ETA **predictor** from early `[hand_pos, hand_vel]` (the
  learned/predictive part); (2) **DMP / min-jerk anticipatory approach** to arrive on time
  (reconstructed, not copied); (3) **KMP for the interactive contact segment** (square orientation,
  give/recoil). This shrinks the operator's capture job to nailing the contact correspondence + the
  give.
- **Handover tolerates residual lag** (human closes the position loop, waits) → hindsight relabel
  is an upgrade. **Fist bump / high five do NOT** (timing IS the event) → gold standard is genuine
  **human–human capture retargeted** onto the robot (giver anticipates naturally, no operator lag).
- **Data-quality reminders (CLAUDE.md HR invariants):** quaternions here are scalar-last
  `(x,y,z,w)`; smooth the hand only, never the EE; never interpolate hand orientation across a
  dropout; hand orientation is held OUT of the input (noise-dominated) — so anticipation features
  come from **position + its derivative**, not measured orientation.

**Open next step:** write the concrete model spec — contact-predictor I/O, how hindsight labels are
constructed from a recorded demo, and the DMP↔KMP hand-off point.

---

# Phase 3 — Fist-bump Vicon campaign & the 5-subject verdict (added 2026-07-20)

Phase 2 (§15) argued the fist bump was the *better* fit — orientation is task-defined and
identifiable there, unlike the ill-posed handover orientation of §4. Phase 3 acted on that: a
human–human fist-bump campaign captured over 2026-07-07 → 2026-07-10, built the full track-C
toolchain, and ran the evaluation that Phase 1 could never run on BH1/BH2. **This is the phase that
produced a verdict.** Full data invariants live in CLAUDE.md "Fist-bump Vicon dataset — TRACK C".

## 17. Current state (2026-07-20) — one-paragraph version

A **5-subject, 98-demo** human–human fist-bump corpus is captured, QC'd, and evaluated end-to-end.
The reactive KMP architecture (person-invariant `interaction_origin` input; Variant A absolute /
Variant B live hand-relative output) **passes all five pre-registered leave-one-SUBJECT-out (LOSO)
gates on all five folds**: position transfers and beats the baselines, the task-defined orientation
lands inside a threshold frozen from training data, and degradation is smooth and honestly
covariance-flagged rather than a per-person cliff. **Verdict = GO, in the asymmetric sense the study
was scoped for** (the architecture had every chance to be falsified and was not) — explicitly *not*
a deployment-tolerability claim. The two things that block a deployment claim are now sharply
identified (§20): a **body-geometry support-coverage** gap (stature outliers) and an **unmeasured
positional task tolerance**. An offline follow-up (§22, 2026-07-21) then diagnosed the body-geometry
gap: the outliers fail by *different* mechanisms (offset vs stature-orthogonal reach-shape), stature
scaling does not fix it, a relational reframe helps the path but is capped by the clamped standoff,
and the residual is arm-length-shaped — so the next capture must **measure the body** (shoulder
markers) and **un-clamp standoff**, not just re-model. A second offline audit (§23, 2026-07-22) then
established the deeper limit: the controlled side carries **no within-person reactive content** — once
the fists-touch tautology and per-person identity are stripped, the controlled contact pose does not
track the observed approach — so the corpus can demonstrate cross-user *orientation* but not
*reactivity*, motivating an **observed-agent-leading** recapture (controlled reacts from rest).

## 18. What was captured and built

- **Corpus:** 98 usable onset→contact segments over 5 observed subjects (pilot 26, fb0708 19,
  fb0709 23, fb0710 13, fb0710b 17), from 5 capture sessions (2026-07-07 pilot + recapture, 07-08,
  07-09, two on 07-10). Human–human, Vicon via the ROS2 bridge, four rigid bodies
  (`Controlled_Hand`, `Observed_Hand`, `Hat_Observed`→origin, `Hat_Controlled`→gate only).
  Quaternions scalar-last `(x,y,z,w)` — the standing parity trap (CLAUDE.md track-C invariant 1).
- **Training segment = onset → contact, contact-EXCLUSIVE.** Recoil never reaches the model; this
  also removes the in/out round-trip multi-valuedness. Onset = *approach* onset (observed fist
  net-closing), NOT the raise; contact cut = closest-approach ∧ approach-velocity sign-change on a
  short window, validated against visual inspection.
- **Orientation is task-defined here — the roll-free baton rule of §5 does NOT apply.** "Square to
  the user" is a genuine constant to hit; scored as full contact orientation, threshold = 2·σ_within
  frozen from *training* data (pooling unit = subsession × tempo cell — a per-cell roll-offset
  finding from FB6), **never** cross-person spread.
- **Toolchain (built + validated, do not rebuild — see CLAUDE.md reuse table):** FB bag reader +
  per-take QC/manifest; per-session onset/contact/gate detectors with the session-boundary
  (pool-or-split) check; static contact-pose analysis + cross-donning compare; the FB export/loader
  (`dataset_fistbump.py`, incl. the mandatory near-π `rotvec_canonical` fix); the origin-frame
  validation gate; the full-geodesic orientation scorer; Variant A/B experiment + baselines; the
  3- and 5-subject LOSO drivers; the person-curve and `[pos]`-vs-`[pos,vel]` ablations.

## 19. The 5-subject evaluation (2026-07-10) — results

Thresholds re-frozen **before** any held-out scoring (2σ = 10.1–11.7° across folds). All five
gates were pre-registered.

- **(a) Position transfers, beats baselines — everywhere.** Raw Variant A position RMSE = **21–57 mm**
  across the 5 held-out subjects (pilot 21.3, fb0708 32.4, fb0709 34.6, fb0710b 49.7, fb0710 56.8),
  vs kNN 37.2–59.8 mm and naive-mean (much worse at contact). **This is the `[pos]` input.**
- **(b) Task-defined orientation lands in tolerance.** The calibrated near-contact hybrid = **4.7–10.6°**
  on every fold, all inside the frozen 2σ. The orientation verdict that §4 declared *unidentifiable*
  on BH1/BH2 is **identifiable here and passes** — the central Phase-1→Phase-3 payoff.
- **(c) Degradation is predictable, not a cliff.** Held-out error is a smooth function of
  distance-to-support and the predicted covariance tracks it (corr **+0.73**). The cross-user
  identity gap over the within-person floor is **+13 mm median and flat** — a smooth offset, exactly
  the §2 "bet on the framing" prediction; no discontinuous "new person" penalty.
- **Person curve (the flagged HRI research read).** Volume-matched LOSO position: **47.9 → 43.1 →
  41.0 → 41.3 mm** at k = 1→4 training subjects. Diversity's benefit arrives by **k = 2–3**;
  generalization is *not* bought linearly with bodies. Interpretation: the stranger tax is a support
  **coverage** cost, not a per-person identity term.
- **Input ablation `[pos]` vs `[pos,vel]`.** Velocity is ≈**free on RMSE** (−2.7 to +0.2 mm/fold) but
  **wins position-at-contact substantially** (e.g. pilot 48→24, fb0709 52→30 mm) — near the contact
  plateau, position alone cannot tell "arrived" from "passing through." `[pos,vel]` is now the
  default deployment candidate, pending a sensing-realistic re-run (Vicon-240 Hz derivatives flatter
  deployment sensing; price it).

## 20. Current strengths and limitations (the honest ledger)

**Strengths (validated at n = 5):**
- The reactive, person-invariant framing **transfers position to unseen people** and beats the cheap
  baselines on every fold — the §2 core bet holds.
- The **task-defined orientation is now certifiable** and passes a pre-frozen tolerance — the verdict
  BH1/BH2 could not deliver.
- Failure is **smooth and self-reported** by the model's own covariance — the deployment-relevant
  safety property (know when you're off-support).
- The **one-level hierarchy held** — no across-users KMP, no arm-length runtime input, no
  standoff layer was needed; `interaction_origin` did the subregion job as claimed.

**Limitations (what blocks a deployment claim):**
1. **Body-geometry support coverage is the binding constraint.** The two stature-outlier subjects
   (fb0710 tall, fb0710b short) sit at the edge of the pooled training support; their person curve is
   **flat at ~50–60 mm** regardless of k, and their **position-at-contact reaches 84–106 mm**
   (fb0710b's slow cell 127–154 mm). That magnitude is a miss for a fist-sized target — **not
   deployable performance for those bodies.** It fails the way the architecture *predicts* (smooth,
   covariance-flagged extrapolation off-support), not the way that would kill it (identity cliff), so
   the fix is **data, not model**: recruit stature-diverse demonstrators.
2. **Positional task tolerance is unmeasured.** We have a task-grounded *orientation* tolerance (the
   roll sweeps, 49–89° spans) but **no positional equivalent** — "2–4 cm is fine, 10 cm is not" is
   currently a guess. Without it "acceptable" has no defined threshold.
3. **Variant B imports the observed fist's own roll noise.** The B−A orientation delta splits by
   cohort — B helps/ties in-family but *hurts* the two outlier folds (+1.9°/+4.9°), because the
   controlled side is stereotyped (absolute-A already near-floor) while the relative encoding inherits
   the user's tempo-/donning-dependent roll. The square-only capture never tested the regime
   (non-frontal approach) where B is predicted to *earn* its margin.
4. **Sensing optimism.** The velocity win rides on 240 Hz Vicon derivatives; the deployment tracker is
   ~20–26 Hz with latency and dropout (the Phase-2 lesson). Real but unpriced.
5. **Reactivity is only partially demonstrated offline.** The controlled side was standardized, so
   orientation numbers measure output consistency; **pos@contact is the only reactivity-earned
   metric**, and the co-adaptation question (does a live human converge with the model or fight it?)
   is structurally unanswerable by offline replay.
6. **Scope caveats:** standoff clamped by design (no robustness claim); tempo cells ran in blocks on
   some sessions (confounded with warm-up drift); Vicon-PC sender stall growing (67 → 323 ms).

## 21. Required next steps (prioritized — full list in `notes/FUTURE_WORK.md`)

**Data before models — the campaign's clearest lesson.** §23 adds a structural constraint over all of
the below: the next capture should be **observed-agent-leading** (the observed agent initiates and
drives the meeting geometry; the controlled agent reacts from a neutral rest), so the controlled output
carries observed-input-driven variance — otherwise the reactivity claim stays unearnable however the
coverage axes are filled. The un-clamp-standoff and body-marker requirements (§22) and the coverage
axes below all sit *inside* that inverted structure.
1. **Positional task-tolerance capture (top priority).** Graded deliberate offsets (0/2/4/6/8 cm,
   lateral + vertical), participant reports success/awkwardness per bump — turns the position metric
   into a task-grounded threshold the way the roll sweeps grounded orientation. Cheap, fits existing
   machinery, and it is what makes "100 mm is unacceptable" quantitative instead of intuitive.
2. **Stature-diverse demonstrators.** 1–2 extreme-stature people likely buy more than any modeling
   change; the flat outlier curves are a coverage residual, and same-stature bodies are flat by k = 3.
3. **Approach-angle variation** (non-frontal bumps) — the dataset that decides whether Variant B
   earns its place; pre-registered prediction: B's margin over A *grows* with approach angle.
4. Fix the sender stall and interleave tempo cells before the next capture.

**Modeling (each gated by an observed defect, not speculation):**
5. **B-arm roll fix** — roll-quotient the near-contact B blend (task roll tolerance is huge) or gate
   B by observed-side orientation stability; must not leak into the full-geodesic fold gate.
6. **Sensing-realistic velocity ablation** — downsample/latency/dropout the velocity channel to
   RGB-D-tracker statistics before committing `[pos,vel]` to deployment.
7. **Origin-height as one scalar input** — only if (2) confirms the flat curves are stature-driven;
   passes the no-per-user-identification filter (measurable at runtime, zero enrollment).
8. **World-frame person-curve ablation** — pure compute; the publishable contrast (the architecture
   predicts the world-frame curve keeps needing bodies).

**Deployment-side (migration, out of this offline workspace):**
9. **Live human-in-the-loop pilot** — the only thing that resolves co-adaptation; score task success
   / correction effort / refusal, not mm; use the honest covariance to slow/soften when off-support.

**Explicitly NOT next:** more same-stature demonstrators; hierarchical / across-users KMP;
arm-length runtime input; quaternion orientation-KMP. The one-level invariant and the framing bet
both survived the campaign.

## 22. Cross-user scaling & representation study (offline, on the existing corpus, 2026-07-21)

The §20 #1 binding constraint — the two stature outliers (fb0710 tall, fb0710b) missing at
**84–154 mm pos@contact** — was interrogated directly: *is the cross-user residual an OFFSET or a
SCALE, and does normalizing it (stature scaling / relational reframing) move the outliers
on-support?* Three offline tests on the same data (plan + full numbers:
`notes/CROSS_USER_SCALING_PLAN.md`; scripts `experiments/offset_scale_decomp.py`,
`experiments/loso_scaling_ablation.py`; the only new datum is `head_height_m` — `Hat_Observed` z at
onset, the sole anthropometric scalar in the corpus, a legitimate offline covariate never a runtime
input). All thresholds frozen before results.

**Object = the OBSERVED-fist channel (the KMP input); the controlled side is standardized, so all
cross-user body-geometry variance lives there.**

- **Test 1 — offset/scale decomposition.** The two outliers fail by **different mechanisms.**
  **fb0710 (tall, height-z +1.74) is OFFSET-dominated** — its whole observed-fist trajectory is
  translated **75 mm** from the training mean while its *shape* matches to ~9 mm; its residual reach
  stretch (approach-axis extent ×1.29) tracks its tall stature. **fb0710b (height-z −0.41, near
  MEDIAN) is a reach-SHAPE anomaly** — small offset (28 mm) but approach-axis extent **×0.68**
  (32 % short) at near-median stature ⇒ **orthogonal to head height.** The body-geometry effect is
  **anisotropic along the approach axis** (per-axis scale cuts the residual 25–40 %; isotropic zoom
  barely helps).
- **Test 2 — head-height correlation.** Underpowered at n = 5 (only 5 distinct statures; the partial
  correlations are unstable and not load-bearing). The robust per-subject geometry: stature tracks
  reach for fb0710 but **not** fb0710b.
- **Test 3 — representation ablation, 5-subject LOSO** (baseline obs-position **A** vs relational
  inter-fist **B** = `p_obs−p_ctrl` vs head-height-normalized **C**; identical folds, same absolute
  output + scorer; all reps within the frozen orientation 2σ; A beats kNN every fold). **Neither B
  nor C passes the pre-registered win bar.**
  1. **Stature scaling (C) does essentially nothing** — flat within ±6 mm on every fold, **0 mm** on
     fb0710b (105.8 → 106.1). Head height is not the scalar that closes the gap. Confirms Tests 1–2.
  2. **Relational (B) is genuine but DOUBLE-EDGED.** It removes the whole-trajectory offset →
     **cuts pos_rmse on every fold** (outliers −20 / −18 mm), but at **contact** it splits: −41 mm on
     fb0710b and −10 mm on pilot, yet **+18 / +5 / +4 mm** on fb0708 / fb0709 / fb0710. Mechanism =
     the **clamped standoff**: with interpersonal distance fixed, the contact ENDPOINT is partly
     body-determined (a taller partner displaces the meeting point), and the relational encoding —
     which discards absolute location and predicts the *mean* contact at separation≈0 — places
     person-invariant endpoints well and **body-displaced ones badly.** So B trades path-offset
     robustness for loss of body-displaced endpoint placement, an artifact of the clamp, not a
     property of relational encoding. (B's RMSE win is mildly optimistic — feedback input uses the
     simultaneous controlled pose — so pos@contact is the trustworthy read; at contact separation≈0,
     no leakage.) Degradation stays smooth and covariance-honest for all reps.
  3. **The arm-length gap is confirmed and quantified.** fb0710b pos@contact A 105.8 → best-rep B
     **64.7** → C 106.1 — still far above the in-family floor (~33–48 mm), and head-height touches
     none of it. **The stature-orthogonal reach residual is not closable with the scalars this corpus
     has.**

**Verdict = branch 3 (evidence-justified, not assumed): the profile cannot be dissolved on current
data; arm length (a shoulder / upper-arm marker) is the identified missing measurement.** This
sharpens §21 with mechanism-backed priority: **(1) un-clamp standoff** — needed both to stress
transfer AND to let the relational encoding carry the endpoint; **(2) add shoulder/upper-arm
markers** — the only route to the arm-length/reach-shape residual (arm-length normalization);
**(3) recruit arm-length / stature diversity.** Scope discipline: n = 5, two real outliers, standoff
clamped, controlled side standardized — this is a **mechanism-first diagnosis that specifies the next
dataset**, not a solved cross-user method, and must not be written up as one. The one-*level*
hierarchy and the framing bet are untouched; only the input **representation** was questioned, and
the answer is "reframing + one scalar are not enough here — the next capture must measure the body."

## 23. Reactive-content audit — is the controlled side actually reactive? (offline, existing corpus, 2026-07-22)

§22 questioned the *input* representation; this audit questions whether the *output* carries reactive
content at all. The KMP fits observed-fist state → controlled pose as a **function**; that function is
only *reactive* if the controlled output **varies with the observed input across demos**. In this
corpus the controlled agent raised to a **fixed reference** every take and standoff was clamped, so
the map risks being **output ≈ const** — in which case a KMP reaches near-floor error by predicting
the mean *because the mean is the answer* (the eBIP-handover trap, §20 #5, in a new guise: beating a
mean/kNN baseline on a stereotyped low-variance output measures task easiness, not reactivity).
Quantified directly (`experiments/reactive_content.py` → `notes/fistbump_loso/reactive_content.json`):
regress the controlled contact pose + timing on the observed-agent **approach features** (observed-fist
start offset in `interaction_origin`, approach bearing/elevation, reach length, incoming closing speed;
frozen defs logged in the JSON) over the 98-demo corpus; metric = LOO-cross-validated R² (OLS + a kNN
nonlinearity guard) reported **alongside** the raw output dispersion so "R²≈0" reads as "nothing to
explain," not "the fit failed."

**The honest number required stripping two confounds a naive R² falls for — catching them is the
result.**

- **Confound 1 — the fists-touch tautology.** Predicting the controlled *contact position* from the
  observed approach scores **LOO-R² +0.92** — but **89 % of that variance is shared with the observed
  contact location.** When the fists touch they are at the same place *by definition*; the observed
  approach features reconstruct where the observed fist went, and the controlled fist is there because
  they touched. Predicting the meeting endpoint is **endpoint-following**, exactly what a geometric
  settle-and-drive policy already does — it does **not** justify a KMP and is not reactive content.
  *Fix:* score the controlled pose **relative** to the observed fist (the ctrl−obs separation +
  `q_rel_contact` — the Variant-B square-to-user target), which subtracts the endpoint.
- **Confound 2 — per-person identity.** The relative-pose target still scores **pooled R² +0.58** —
  but its variance is **82 % between-person** (per-person donning / the static-C roll bias, §20), and
  a pooled kNN's neighbours are mostly same-subject, so both fits score **per-person means**, not
  reactivity. *Fix:* **block per person** — within-subject R² (does the relative pose track the
  approach for a *fixed body*?).

**Confound-clean result: reactive content is ABSENT.** Within-subject relative-pose R² ≈ **−0.03**
(OLS and kNN agree → no hidden nonlinearity; relative dispersion only ~20 mm / ~14° pooled, ~15 mm /
~8° within-person). For a fixed body the square-to-user pose does **not** vary with the observed
approach. The controlled side is a **stereotyped constant-output that endpoint-follows** the observed
fist — a *constant-output regressor in costume*, confirming the hypothesis. The +0.92 that looked like
strong reactivity is 89 % touch-geometry and the remainder is body identity.

**Timing vs placement split (coupling spot-check).** Reported separately because they are different
claims. The controlled launch trigger (inter-fist distance at controlled-motion onset) is **tight per
protocol subject** (sd 16–50 mm; the pilot is loose at 262 mm on a different protocol) and only weakly
approach-predictable (R² +0.20); meet-duration is noise (within ≈ pooled ~120 ms, R² −0.11). ⇒ the
controlled agent was **distance-keyed in *when* it launched but stereotyped in *where* it ended** —
reactive in timing, not in placement, precisely the predicted when-not-where signature.

**What it justifies, and scope.** This is the offline datum that motivates inverting the capture to
**observed-agent-leading** (the observed agent initiates and drives the meeting geometry; the controlled
agent reacts from a neutral rest), restoring the observed-input-driven output variance this corpus
lacks — the missing anticipation the human–human capture uniquely buys (§16). It is a **within-person**
result and does **not retract GO** (§17): pinning the controlled side is what made the cross-user
*orientation* verdict identifiable and pre-registrable; the audit **bounds** what GO covers (pos@contact
is the only reactivity-earned metric, and it is thin) — it does not overturn it. Method note for reuse:
**any "does X explain Y" analysis on this corpus must guard both confounds** — a de-tautologised
(relative) target and within-subject blocking — before a coupling or reactivity claim is admissible.

---

# Phase 4 — Inverted-capture calibration instrumentation (added 2026-07-29)

> **TERMINOLOGY (corrected 2026-07-31).** Phases 4–6 were written expecting an **observed-agent-led**
> protocol. The realized D1 recording is **controlled-agent-led** — the robot moves first, to the
> commit pose, under the DMP, and the OA then approaches it (§30.0). Read "OA-led" / "inverted"
> below as *the plan at the time*, not as a description of the corpus. **The seam is unchanged**:
> the KMP owns commit→contact either way (§26, §32). The calibration instrumentation in this phase
> is unaffected — the marker set and covariates are identical under either lead.

§22 issued the binding requirement for the next corpus — **measure the body** (shoulder / upper-arm
markers) and **un-clamp standoff** — and §23 fixed the interaction structure that consumes it
(observed-agent-leading; the controlled agent reacts from neutral rest). Track D is the
instrumentation that has to land before any of that is recordable. Its first data is a single-subject
**calibration** bag: validate the new observed-agent marker set and the per-subject covariate-extraction
procedure every future participant will run. It is **instrumentation validation, not interaction data,
not a model result** — nothing in §17–§23 moves and **GO is untouched**.

## 24. Calibration instrumentation validation — the first track-D bag (`D1_pilot_Initial_Calibration/`, n=1)

> **RENAMED 2026-07-30** from `Initial_Calibration/` — see §26.1 for the `D1_pilot_` scheme (track-D open item 5).

**Marker set (observed agent).** Head (`Hat_Observed`, feeds `interaction_origin` only), right-hand
fixture (`Observed_Hand`, model-input parity with track C), chest-strap torso (`Observed_Torso`,
intended non-rotating reference frame for the shoulder fit), upper-arm cluster (`Observed_UA`) and
lower-arm cluster (`Observed_LA`), plus `robot_top` (the Vicon→robot-base registration anchor, new to
track D). `UA`+`LA` exceed the planned torso+hand minimum, so arm length stops being one lumped scalar
and becomes a **two-segment model** (upper arm, forearm) — an approach-axis reach residual can be
attributed to a segment, not just to "the arm." **Six-step sequence** (order is the only step key):
(1) static hands-at-side, (2) flat fist at comfortable bump height, (3) shoulder circumduction ~20 s,
(4) elbow flex/extend ×3 in different planes, (5) pronation/supination, (6) raise to full extension ×3.

**Transport reality — differs from the assumed `/vicon/<Body>` layout.** The bag is a rosbag2
**sqlite3** store; the skeleton arrives on a single `/observed_skeleton` topic of custom type
`hri_interfaces/msg/MocapObjects` (`Header; string system; int32 count; int64 frame; string[] obj_names;
geometry_msgs/Pose[] obj_poses`, scalar-last quats). That package is not installed on the offline
evaluation machine, so the reader parses the CDR **by hand** — deliberately, to keep the result
reproducible from the copied bag alone with no ROS workspace built. Robot streams (`/q_pos`, `/t_ee`)
were recorded incidentally (stationary robot, full-capture code) and are ignored. The six steps are
**gap-split within one continuous stream** (writer stopped/started between steps); duration corroborates
the order (the 24 s segment is unambiguously the circumduction).

**Pipeline built (reusable per-subject C0/C1/C2, siblings of the track-C toolchain — do not rebuild):**
`experiments/dataset_calibration.py` (C0: reader + per-step signal-quality → `notes/calibration/<subj>_qc.json`)
and `experiments/calibration_fit.py` (C1 fits in dependency order + C2 artifact →
`notes/calibration/<subj>_subject_calibration.json`). Fits run torso→elbow→shoulder→forearm→segments→covariates
so a failure localizes; the elbow (UA→LA, torso-independent) is the code validator, run before the
torso-dependent shoulder fit.

**Gate outcomes (thresholds frozen before scoring, per the track-D acceptance gates):**

| Quantity | Frozen gate | Result | |
|---|---|---|---|
| Capture / tracking | no dropout; track-C rate | all 6 bodies **100 %** labelled every step, 244 Hz, zero dropout even in the occlusion-risk steps 3 & 6 | ✅ |
| Static noise floor | ≈ track-C | 3–7 mm (human bodies), **0.15 mm** (`robot_top`, the pure Vicon floor) | ✅ |
| Torso is 6-DoF, stable orientation | pass/fail | static orient sd **0.62°**; 11° range through the sweep | ✅ |
| Shoulder centre (sphere fit of UA in torso frame) | split-half ≤ 10 mm | **7.8 mm**; swept cone 65.6°; sphere resid 3.8 mm | ✅ |
| Functional reach (**primary covariate**) | sd over 3 reps ≤ 10 mm | **sd 2.5 mm** (reach 0.577 m) | ✅ |
| Elbow two-segment split | resid ≤ 5 mm, axis ≤ 5° | **6.9 mm**, **13.4°** | ✗ vs anatomical gate |

Forearm (no frozen gate): long-axis dispersion 8°, fist-roll-per-forearm-roll coupling 1.11 (hand
tracks forearm roll, sensible). **Independent chain cross-check:** upper-arm (0.262 m) + forearm
(0.295 m) = 0.556 m ≈ functional reach (0.577 m) — two fits from two different steps agreeing to ~4 %,
which validates that the whole kinematic chain is internally consistent.

**Verdict: the calibration succeeds at its purpose; the elbow segment-split is the one flagged
weakness, and its "failure" is against a stricter bar than the use demands.** Tracking is flawless, the
torso frame is usable, and the shoulder centre and — critically — the **primary** covariate (functional
reach) pass comfortably. The elbow misses both sub-gates, mechanism understood: *within* a single
flexion the hinge is excellent (axis dispersion 1–4°), but *across* the three planes the axis wanders
**~13°** (first-plane axis y-component 0.34 vs ~0.12 later) — the signature of **upper-arm-cluster
soft-tissue artifact** (the elbow axis is anatomically fixed in the humerus, but the UA cluster rides on
soft tissue that shifts with arm plane). The 6.9 mm SCoRE centre residual is intrinsic (6.7 mm on
clean-cycle frames only), i.e. genuine cluster/STA, not a segmentation artifact.

**Reframing the elbow gate to the actual use (2026-07-29, per the intended-use clarification).** The
5 mm / 5° gate was set as if the clusters targeted **anatomical skeletal ground truth**. They do not:
these are **self-made clusters approximating the skeleton to supply additional body-geometry data to
the KMP** and to drive recruitment — not a ground-truth skeleton. Against *that* purpose the operative
acceptance criterion is not anatomical fidelity but **per-subject repeatability** — is the extracted
quantity stable enough donning-to-donning to be a useful covariate? A 13° plane-dependent axis wander
and 7 mm centre residual may be entirely tolerable at that bar, especially as the primary covariate
(functional reach) is rock-solid at 2.5 mm. This is **not** a post-hoc relaxation of a frozen gate: the
anatomical FAIL stands as reported; what changes is which gate is *load-bearing* for the downstream use,
and the correct one — donning repeatability — is not yet measured (n = 1 donning). See the re-don repeat
below.

**Can calibration account for inherent between-person landmark/anatomy differences? — Yes, and this is
exactly what functional fits are for, with one firm scope limit.** Landmarks will be placed on
anatomically consistent points, but placement and build differ person to person. Two properties handle
this: (1) the joint centres and segment lengths here are **functional** (defined by the *motion* — SCoRE
centre, circumduction sphere, extension plateau), so they are robust to *where* the cluster was stuck —
a functional shoulder centre is the centre of the sphere the arm sweeps, not the marker location, and
absorbs inter-person placement differences by construction; (2) each quantity is expressed **in the
subject's own body frame**, so it is a genuine per-subject descriptor rather than a marker artifact. So
the calibration *does* let you account for between-person differences — but **as an offline covariate**:
for recruitment spanning (span the reach/stature axis §22 found the corpus lacked), standoff/geometry
sizing, and as the analysis axis to **attribute a cross-user residual to a segment**. It must **not**
become a runtime per-user correction — that is the forbidden enrollment path the whole architecture
avoids (the body reaches the model through exactly one channel, the observed fist trajectory in the
origin frame; calibration's job is to let you *sample and attribute* that channel across bodies, not to
feed the body in as a model input). The conditional exception is unchanged: *if* the deployment RGB-D
tracker ever exposes body pose, a functional shoulder/reach becomes measurable on a stranger with zero
enrollment and would then pass the same filter as origin-height.

**Add the re-don repeat — it converts donning from an assumed constant into a measured error bar, and
it is the test that actually gates the elbow for its intended use.** Doff and re-don the hand fixture
and chest strap, repeat steps 1, 2 and 6, and report the donning-to-donning shift in functional reach,
fist orientation, and the elbow axis/centre. This does two things at once: (a) it separates the
measured between-person spread into *real anatomy* vs *marker-placement/donning noise* — a covariate is
only trustworthy if its donning noise is small against the between-subject span it must explain (the
§22 failure mode was an underpowered anthropometric axis); and (b) it supplies the repeatability number
that is the right acceptance bar for the self-made clusters, replacing the anatomical-fidelity gate the
elbow failed. It also directly informs the §20-limitation-3 roll question, since part of Variant B's
roll penalty traced to per-person donning.

**Fit-method note (fixed, reusable).** A first-pass axis estimator was noise-dominated: at 240 Hz the
per-frame rotation increment (~0.2°) is *below* the ~0.3° orientation noise floor, so frame-to-frame
angular-velocity PCA gave 28–55° spurious dispersion. Fix in `_rotation_axis`: PCA the rotation vectors
of **displacement from the least-rotated reference frame** (these accumulate to tens of degrees and are
noise-robust), magnitude-weighted, high-displacement frames only. This is what the spec means by
"elbow bad → suspect the code/clusters first" — the code was the first culprit and, once fixed, exposed
the smaller genuine STA signal underneath.

**What this bag cannot establish (asymmetric, as everywhere):** donning repeatability (n = 1 donning →
the re-don repeat above), cross-subject anything, interaction-time operator occlusion, the
Vicon→robot-base registration residual (no robot motion in this bag — a separate robot-motion bag is
required, and until it is quantified no inverted-corpus number is comparable to the §19 21–57 mm band),
and anything model-side.

**Open items carried forward:** (1) re-don repeat added to the sequence; (2) `calibration_manifest.json`
written at record time (ROS2-side) to remove positional step labelling; (3) Vicon→robot-base
registration validation from a dedicated robot-motion bag; (4) a subject/session/donning naming scheme
for calibration folders — **CLOSED 2026-07-30, see §26.1**; (5) decide whether to
iterate the UA cluster or accept lumped functional reach as the covariate — deferred pending the
repeatability number, since for a covariate-not-ground-truth use the reach may already suffice.

---

# Phase 5 — Commit-relative re-analysis of the track-C corpus (added 2026-07-30)

## 25. The frame question: `interaction_origin` vs a controlled-agent-anchored frame (offline, existing corpus, EXPLORATORY)

**Status: EXPLORATORY — hypothesis-generating, not confirmatory.** The 98-demo corpus has now been
mined by the 5-subject LOSO (§19), the person curve, the `[pos]`/`[pos,vel]` ablation, the §22
offset/scale decomposition and the §23 reactive-content audit; **the multiple-comparisons budget is
spent**. Everything below was frozen into `notes/COMMIT_RELATIVE_PLAN.md` and into the output JSONs
*before* any fitting. **Nothing here reopens GO, §22 or §23.**

**The question (Eric, 2026-07-30).** Drop `interaction_origin` (observed-agent head-anchored,
yaw-only) and re-express the fist bump relative to the **controlled agent's initial outstretched
pose** — the "offer" — on the grounds that the offer already tells the observed agent roughly where
contact will happen, so what remains to model is the spatial-temporal detail of the meet. This is the
commit-relative seam realised on existing data with back-off `d = 0`: the pinned CA start pose is the
corpus's crude stand-in for a commit pose.

**Build discipline.** `experiments/dataset_fistbump.py` and `eval/score.py::score_prediction_fullrot`
were **not modified**. New siblings only: `frames/commitrel.py`,
`experiments/dataset_fistbump_commitrel.py`, `experiments/validate_frames_commitrel.py`,
`experiments/commit_geometry.py`, `experiments/timing_coupling.py`,
`experiments/loso_commitrel_ablation.py`, plus an additive `eval/score.py::score_correction`. Arm A
regenerated through the sibling loader reproduces `load_fistbump` at **max abs deviation 0.0** on all
98 demos, and re-running `loso_scaling_ablation.py` reproduces `scaling_ablation.json`
**byte-identically** — every prior track-C number is untouched.

### 25.1 A pre-check falsified the anchor definition before it was frozen

The plan's anchor was the median CA pose over `[take start, i_launch)`. Ran first, as designed, and it
**failed**: the frozen QC launch detector is **not** a pre-contact launch on this corpus — it fires on
the CA raise / postural drift (79 of 98 takes *before* the approach onset, and at index 0 on 3 takes
that start mid-raise), landing **471 mm** from the CA pose at approach onset. **There is no
raise-then-launch structure to key on.** The CA *holds* the offer (1.82 s median; CA speed **0.01 m/s**
over the 0.3 s before onset — genuinely settled), and moves to the meet during the approach itself
(0.67 s). Anchor redefined before freezing as the median CA pose over a ≤ 0.20 s hold window ending at
the approach onset (fallback on 2/98). Recorded because the discipline is the point.

### 25.2 Correction geometry — the track-D protocol constants, measured

`experiments/commit_geometry.py` → `notes/fistbump_loso/commit_geometry.json`/`.png`.

- **Correction (contact − offer) = 155 mm median** (p10–p90 128–198, max 253). **This overturns the
  plan's own prediction P2** that correction magnitude would be near-floor: the commit→contact segment
  is a real 15 cm reach, not a nub. What *is* near-floor is its OA-driven **variation** (§23), which is
  a protocol consequence, not an architecture result.
- **Direction is very tight:** azimuth −4.3° ± 4.0° (p10–p90 span **11°**), elevation +32.8° ± 7.7°
  (span **19°**), 84 % of the correction along the CA→OA bearing. Orientation correction is only
  **7.1°** — the CA barely rotates, consistent with §23's stereotyped square-to-user pose.
- **`fb0710` (tall) is distinct on the controlled side too:** 203 mm correction at +43° elevation vs
  146–157 mm at +26–34° for everyone else. Body geometry shows up in how far the CA must travel.
- Within-subject correction spread (24.1 mm) **exceeds** between-subject spread of the per-subject
  median (16.6 mm) — most correction variance is take-to-take, not person-driven. §23 again.
- **Track-D constants:** back-off **`d` = 155 mm**, stratify over **{130, 160, 200} mm**;
  adjustment-cell grid 128–198 mm magnitude; **pilot-gate noise floor 35 mm** (2 × the 17.6 mm
  within-subsession anchor-localization spread). **Protocol warning:** the measured direction envelope
  (11° × 19°) is *one cell*. Present-then-adjust must deliberately **widen** it — this corpus is the
  lower bound to exceed, not a target to reproduce.

### 25.3 Timing — the proposed 2-channel input is NOT falsified

`experiments/timing_coupling.py` → `notes/fistbump_loso/timing_coupling.json`/`.png`. Timestep-wise,
**three** guards: §23's de-tautologization and within-subject blocking, plus a new **demo-blocked CV**
(timesteps inside a demo are autocorrelated, so leave-one-timestep-out would let the fit interpolate
its own neighbours). De-tautologization here is against a **phase-only baseline** (time-to-contact) —
the timing analogue of §23's "89 % of the +0.92 was the fists-touch tautology".

`[separation, closing speed]` predicts within-subject CA speed at **R² +0.76 (OLS) / +0.81 (kNN)**,
consistent across all five subjects (+0.63 … +0.87), beating the phase-only baseline (+0.66/+0.78) by
**+0.106 / +0.033**. CA-speed dispersion is genuine (sd 0.23 m/s; 58 % of timesteps in "go").

**Read narrowly.** Most of that R² is a **stereotyped time profile**, so this is *not* a demonstration
of reaction to the observed agent — §23's discipline applies unchanged. What it does establish is the
load-bearing engineering point: **the 2-channel input recovers the timing profile without a clock**,
which is exactly the deployed controller's situation. The timing decision is *learnable from the
proposed input*; whether what is learned is *reactive* only a capture with a free controlled side can
answer — realized as the CA-led D1 session (§30), which measured it (§30.6).

### 25.4 The frame ablation — and the mechanism, which is not what was proposed

`experiments/loso_commitrel_ablation.py` → `notes/fistbump_loso/commitrel_ablation.json`/`.png`.
Identical folds/hyperparameters/frozen 2σ thresholds; the §22 win bar reused verbatim. Arms: **A**
origin baseline, **W** world (control that separates *dropping the head anchor* from *anchoring on the
offer*), **K** commit-relative, **K+v** with closing speed, **Kin/Kout** the 2×2 that swaps one side at
a time, **H** commit-and-hold.

pos@contact per fold (mm), A → K+v: fb0708 33.7 → 31.0, fb0709 51.8 → 22.3, **fb0710 84.4 → 54.7**,
**fb0710b 105.8 → 41.5**, pilot 48.2 → 22.8. pos_rmse roughly halves everywhere (e.g. 49.7 → 14.2).
**W, K and K+v all pass the §22 bar** — which no §22 representation did — with orientation within the
frozen 2σ on every fold and A still beating kNN on every fold. Notably **`fb0710b`, the
stature-orthogonal outlier §22 declared not closable on current data, lands at 41.5 mm — inside the
in-family floor band (33–48 mm)** — against §22's best rep at 64.7 mm.

**The 2×2 says the effect is entirely OUTPUT-SIDE, and the proposed rationale is wrong.** Median Δ
pos@contact vs A: **input-only +14.9 mm (hurts)**, **output-only −24.1 mm**, both −26.3 mm. So:

> `interaction_origin` was re-expressing a **world-stereotyped controlled output** through five
> different per-person head-anchored frames, **manufacturing cross-person output variance that is not
> physically there.** §23 measured the stereotypy; this measures what the frame *cost* — 14–58 mm of
> pos@contact on the outlier folds.

**Mechanism, isolated (2026-07-30).** The manufactured variance is **OA head YAW through a lever arm**,
not head position and not body size. Measured on the corpus: OA head *positions* are near-identical
across subjects (**3.4 mm** between-subject spread — the floor tape clamps stance), while head *yaw*
spans **7.7° between subjects and 21.7° across takes**. The horizontal lever from the head anchor to
the CA fist is **0.468 m**, so that yaw displaces the CA target by **63 mm** (between-subject) to
**177 mm** (take-to-take). Isolating it by rebuilding `interaction_origin` with **yaw frozen at the
pooled median** cuts `fb0710b`'s held-out CA-contact target from **81.2 → 42.8 mm** off-support;
freezing *position* instead makes it *worse* (80.1 mm). So the origin frame was importing **habitual
head facing — posture, not anthropometry** — into the output.

**What it does NOT remove: reach profile.** `fb0710`, §22's genuine reach-extent/offset outlier, barely
moves — 64.2 mm off-support in origin, 66.2 mm in commit, and yaw-freezing does nothing for it (62.7).
The two outliers again fail by **different mechanisms**, the same split §22 found on the input, now on
the output: `fb0710b` is posture (the frame fixes it, 81.2 → 17.5 mm), `fb0710` is body geometry (the
frame does not touch it). **§22's arm-length verdict is untouched — the commit frame cancels a frame
artefact, it does not measure the body**, and the track-D upper/lower-arm clusters remain necessary.

Input and output frame were always independent choices (invariant 8 is explicit about this); it is the
**Variant-A output frame** that was the wrong one.

> **CORRECTION (same day, 25.7).** `Kin` was first read as vindicating invariant 8 — "the commit-frame
> input is worse on 3 of 5 folds". **That reading is withdrawn: `Kin` is a confounded arm.** It pairs a
> commit-anchored *input* with the head-anchored *output*, so it varies the input while the output sits
> in the frame §25.4 just showed to be the broken one. The clean test — output held at commit-relative,
> input varied — reverses the result (§25.7). The **output**-side conclusion above is unaffected;
> only the input-side inference drawn from `Kin` is.

**The seam question.** Every learned arm beats **commit-and-hold** (the DMP-alone comparator the
architecture update requires in place of naive-mean/endpoint-follower): A 0.35×, W 0.29×, K 0.20×,
K+v **0.19×**. So the commit→contact segment is **not empty** — there is a 155 mm correction and the
KMP predicts it to ~30 mm, 5× better than committing and holding. But on this corpus that correction
is a *stereotyped* approach to a pre-declared point, so "beats commit-and-hold" means "learned the
habitual 15 cm reach", **not** "is reactive".

### 25.5 What this cannot establish

- **The CA reference is PINNED here.** Its pose at approach onset disperses only **31 mm pooled**
  across all five sessions — barely worse than the 15–31 mm *within* a session. So K is close to a
  **session-constant world frame**, and much of its win is **the pinning showing through** (pre-
  registered as P1, and confirmed). Deployment derives the commit pose from the **observed fist** at
  trigger time and it moves take to take. **Do not read 25.4 as "the commit frame generalizes."** The
  portable finding is the *diagnosis*: the head-anchored **output** frame was costing accuracy.
- **Cannot establish correction/placement content** — both ends pinned, standoff clamped, so OA-driven
  variation is near-floor **by construction**. A null is predicted by the protocol.
- **Not comparable to any track-D number** — the commit pose here is world-pinned rather than
  fist-derived, and track-D additionally carries an unquantified Vicon→robot-base registration term.
- **A positive timing result does not substitute for the track-D pilot gate** — operator lag hits
  hold/go directly and does not decay with speed.
- **Corpus fatigue**; exploratory throughout.

### 25.6 What this changes going forward

1. **Express the KMP output commit-relative, not in `interaction_origin`** — the single actionable
   modelling change, and it is independent of (and consistent with) invariant 8's input rule.
2. **`d` = 155 mm, stratified {130, 160, 200}**; adjustment-cell grid and the 35 mm pilot-gate floor
   are now measured numbers for the track-D protocol.
3. **Widen the adjustment envelope deliberately** — the corpus spans only 11° × 19° of direction.
4. **The 2-channel input spec survives pricing** and can be built toward; the sensing-realism velocity
   ablation (downsample/latency/dropout to ~20–26 Hz tracker statistics) is still owed before
   committing to it.
5. **Reuse-table rows to add on the project side** (this workspace must not edit the inbound
   `CLAUDE.md`): the six new scripts above, keyed as the commit-relative sibling family.

### 25.7 Which INPUT frame, with the output held commit-relative (2026-07-30, follow-up)

§25.4's `Kin` arm was confounded (see the correction above). The clean test fixes the output at
commit-relative — the settled choice — and varies **only** the input. Track C has no torso marker, so
a torso frame cannot be built directly; **"origin with yaw frozen at the pooled median" is used as an
optimistic proxy** for a stable-facing reference (it keeps the head's anchor position and stance
cancellation but removes head-yaw wobble; optimistic because it also removes genuine per-person
facing, which a real torso frame would keep). pos@contact / pos_rmse, mm:

| fold | head (`interaction_origin`) | stable-yaw [torso proxy] | commit-relative |
|---|---|---|---|
| fb0708 | 38.9 / 14.7 | 38.0 / 15.1 | **32.8** / 15.1 |
| fb0709 | 27.7 / 10.1 | 30.1 / 9.9 | **25.5** / 9.1 |
| **fb0710** | 55.5 / 17.5 | 56.0 / 17.4 | **51.1** / 16.8 |
| **fb0710b** | 52.1 / 17.1 | 46.6 / 17.1 | **44.3** / 15.2 |
| pilot | 29.5 / 11.1 | 30.6 / 11.4 | **28.0** / 11.5 |
| median | 38.9 | 38.0 | **32.8** |
| outlier mean | 53.8 | 51.3 | **47.7** |

1. **Commit-relative input wins, modestly but on every fold** (median −6.1 mm, outliers −6.1 mm) once
   input and output share the frame. The earlier "keep the origin on the input" recommendation, drawn
   from `Kin`, is withdrawn.
2. **Input-frame errors are attenuated; output-frame errors are not.** The OA-head→OA-fist horizontal
   lever is **0.299 m** (vs 0.468 m to the CA), so head yaw injects ~40 mm of between-subject input
   displacement and ~113 mm of take-to-take input noise — yet freezing yaw buys only ~1 mm median /
   ~2.5 mm on the outliers. A displaced *query* still lands near the right answer because the map is
   smooth; a wrong output *frame* passes into the predicted pose 1:1. **General principle: spend frame
   quality on the output side first.**
3. **Neither frame tolerates reach profile.** `fb0710` — §22's genuine reach-extent/offset outlier — is
   essentially flat across three quite different input frames (55.5 / 56.0 / 51.1, a 4 mm spread).
   `fb0710b` moves (52.1 / 46.6 / 44.3) because its problem was **posture**, not reach. **Frame choice
   is not the lever for reach profile; the arm markers are.** §22's verdict is untouched and the
   track-D upper/lower-arm clusters remain necessary.
4. **Do not extrapolate the commit-input win to track D.** Here standoff is clamped and the CA pinned,
   so the commit input ≈ the OA fist's world position up to a near-constant. Under the real seam the
   commit pose is *fist-derived*, making the separation input ≈ `d` along +X by construction and
   risking the "input does not vary after commitment" degeneracy. Since track D records the torso
   anyway, **both frames stay constructible — re-run this 3-way input test on the pilot data** before
   committing. `experiments/loso_commitrel_ablation.py` already carries the machinery.

## 26. Track-D capture-design decisions settled from the §25 results (2026-07-30)

Decisions taken with Eric after §25 landed. These are **plan-level**, not results; they change what
the next capture records, not any past number.

### 26.1 Naming — the `D1_pilot_` scheme (track-D open item 5, CLOSED)

"pilot" was overloaded: it is both the **track-C subject** `pilot`
(`FB_2026_07_07` / `FB2_2026_07_07` / `FB_2026_07_07_Recapture`, 26 demos, and a fold name in every
LOSO table) and the informal name for the **first track-D recording**. Two referents, one word, in
documents that cross workspaces. Resolved by prefixing all track-D **session 1** artifacts `D1_pilot_`:

| was | now |
|---|---|
| `data/Initial_Calibration/` | `data/D1_pilot_Initial_Calibration/` |
| `notes/calibration/calib_pilot_qc.json` | `notes/calibration/D1_pilot_calib_qc.json` |
| `notes/calibration/subject_calibration.json` | `notes/calibration/D1_pilot_calib_subject_calibration.json` |

`experiments/dataset_calibration.py` and `experiments/calibration_fit.py` updated (default paths, and
the C2 artifact is now keyed `<subject>_subject_calibration.json` so a second subject cannot silently
overwrite the first — the generic name was itself the collision open item 5 named). Both pipelines
re-run clean after the rename; gate outcomes in §24 are unchanged. **The forthcoming kinesthetic
interaction recording is `D1_pilot_<...>` — it does not exist yet**; §24's bag is calibration only.

### 26.2 Standoff may stay FIXED — but `d` may not. They are different quantities.

With the commit pose derived from the **live** observed fist, a rigid translation of the whole
interaction cancels in commit-relative coordinates **by construction**. So standoff can be held fixed
in the demonstrations and the commit frame (the DMP goal) aligned to wherever the user actually is at
deployment. This converts standoff from an axis that must be *sampled* into one that is *cancelled* —
cheaper than un-clamping, and the same "measure, don't model" discipline §22 argued for. It also
dissolves the specific §22 artefact that made the relational encoding double-edged: that arose because
a **pinned** meeting point left the contact endpoint partly body-determined; a fist-derived commit
follows the fist instead.

**The distinction that must not blur:**

- **standoff** — where the human stands relative to the robot. Cancels commit-relative. **Fixable.**
- **`d`** — the back-off from the observed fist to the commit pose. This **is** the map's primary
  input axis, and the live commit trigger will have error. Fixing it gives zero coverage in that
  dimension and guarantees an off-support query on the first take. **Must be stratified** — §25.2
  measures the range: **{130, 160, 200} mm**.

Two consequences to design against:

1. **All input coverage now comes from the adjustment protocol.** Fixed standoff + fist-derived commit
   means the fist sits in roughly the same place every take, so present-then-adjust is the *only*
   generator of input variance. This sharpens §25.2's warning: the track-C correction envelope spans
   only **11° azimuth × 19° elevation**, and that must be deliberately widened, not inherited.
2. **Standoff-dependence of the correction becomes unobservable.** Acceptable if declared, exactly as
   track-C invariant 7 declared its clamp. Cheap insurance: run the bulk of cells at fixed standoff
   plus a handful of takes at two other standoffs as a **probe** (not a full axis) — a few minutes of
   capture converts an assumption into a measured check.

### 26.3 Kinesthetic teaching + an EE-mounted prop — what it buys

> **CORRECTED 2026-07-30.** An earlier draft of this section read "prop" as the contact *target* —
> something on the observed side that the robot bumps — and weighed a statically mounted prop against
> a human-held one. **That framing was wrong and is withdrawn.** The prop is bolted to the **robot's
> end-effector**: it is the controlled-side contact surface, the robot's fist. The concern that draft
> raised (a target that cannot move after commit) lives on the **OA** side and is handled by
> present-then-adjust, not by prop hardware.

Kinesthetic teaching puts the robot side under direct control and lets a prop be attached to the EE in
a repeatable configuration. Two things follow.

**`d` becomes measured rather than inferred.** The prop's contact face is a fixed transform from the
flange, so contact geometry is known from FK instead of reconstructed post-hoc from mocap. §25.2's
**17.6 mm anchor-localization spread drops out of the `d` estimate entirely.**

**The controlled-side contact surface becomes rigid and identical on every take, in every session.**
This is stronger than a reduction in noise: §23 measured relative-orientation variance as **82 %
between-person** — donning and roll of the *human* CA's hand fixture — and §20 limitation 3 blamed the
same channel for Variant B hurting the outlier folds. With a bolted prop that entire side of the
problem is removed from the experiment rather than modelled.

**A repeatable rig is what ENABLES stratification of `d`; it is not a substitute for it.** Fixing the
apparatus lets `d` be *set* deliberately per take. Fixing `d` itself is the failure in §26.2. Likewise
the commit *pose* stays variable and fist-derived (§29.2) — what is fixed is the back-off procedure and
the rig geometry.

**Four consequences to design for:**

1. **Define the commit pose at the prop's contact face, not the flange.** Otherwise `d` carries a
   silent prop-length offset into every geometry number, invisible afterward.
2. **Log flange→contact-face as a session constant** and re-verify after any detach/refit — the same
   discipline as the Vicon→robot-base registration (track-D invariant 3), which has no automatic link
   either.
3. **Do not inherit track C's orientation thresholds.** The frozen 2σ_within values pool a *human*
   CA's donning spread; with a rigid prop the CA-side orientation variance collapses toward zero and
   those thresholds would pass almost anything. Re-freeze from D1 training folds. The upside: with CA
   orientation fixed, the remaining orientation variance is purely OA-side plus operator, which makes
   that channel more identifiable than it has ever been.
4. **Re-validate the contact cut.** Track C's detector is mocap-based (closest approach + velocity
   sign change) and was tuned on two *compliant* human fists. A rigid prop against a human fist has a
   sharper impact signature, and the F/T threshold that ends the segment now does work the mocap
   detector used to do alone.

### 26.4 How LOSO should be framed (agreed stance, for the write-up)

Cross-subject LOSO has carried a lot of weight in this project and the framing needs to be precise, so
that a hard outlier fold reads as what it is.

**LOSO measures two things at once and both are legitimate.** (i) A **coverage diagnostic**: which
body geometries the corpus fails to span — §25.7's `fb0710` is flat across three quite different input
frames (55.5 / 56.0 / 51.1 mm), so no representation can rescue it and the gap is a **recruitment**
problem, not a modelling one. (ii) The **deployment condition**: live, the robot does meet people
outside the training set, so LOSO is the honest estimate of that. The resolution is not to discount
LOSO but to recognise that "how bad is off-support?" is answered at **capture time**, by who gets
recruited.

**For an off-support fold, the gate should be covariance honesty, not raw error.** The architecture's
claim is that new-user-ness dissolves into a task-parameter distance: in-envelope = interpolation,
off-envelope = smooth-but-wrong extrapolation **flagged by the predicted covariance**. So the pass
criterion for an outlier fold is that error degrades *smoothly* with distance-to-support and predicted
variance *rises* with it — a 50 mm miss that is flagged is correct behaviour; a silent one is not.
The machinery already reports this (current arms: `corr(dist,err) +0.30`, `corr(dist,pred_var) +0.76`,
covariance honest). Report the error as a magnitude, not a verdict.

**Recruiting extremes to widen coverage is not free.** With a kernel method and input-adapted bandwidth
(`kh_from_inputs`), widening support can blur the dense middle. The §22 win bar's "no in-family fold
regressing > 5 mm" clause already guards exactly this and should be kept when extreme-geometry
subjects are added.

**Cross-person LOSO is a contribution, not a handicap — say so.** The closest comparable published
work, Qian et al.'s hierarchical KMP (§ARCHITECTURE UPDATE summary), evaluates **leave-one-trajectory-
out over 40 trajectories in 8 spatial subregions** — not cross-person at all — and its Assumption 2
(approximately equal reach lengths across people, from effort minimisation) is precisely what this
corpus falsifies, at approach-axis reach extents of **×1.29 (`fb0710`)** and **×0.68 (`fb0710b`)**.
Reporting cross-person LOSO at all is a stricter evaluation than the comparable literature applies.
The write-up should present it that way rather than apologising for the outlier numbers. *(Scope: this
is a claim about one directly comparable paper held in this project's notes, not a survey claim about
LfD evaluation practice generally — do not write it as the latter.)*

## 27. D1 capture plan — SUPERSEDED BY §29 (2026-07-30)

> This section was an interim pointer written before §29 existed. **§29 is now the authoritative
> recording plan** and is written to be self-contained. The two things this section said that §29 does
> not repeat verbatim:
>
> - The pre-capture offline items it listed as outstanding **have both run** — see §28.
> - Its cell counts (43 takes: 9/16/8/6/4) are **stale**. §29.4 supersedes them with ≈54 per subject
>   (6/24/12/6/6), a 45–55 usable target, and the recommendation to prefer **8–10 subjects** over more
>   takes each.
>
> Local companion file (not resolvable from the claude.ai project): `notes/D1_CAPTURE_PLAN.md`.

## 28. Pre-capture offline items — both ran (2026-07-30)

Full detail in `notes/D1_CAPTURE_PLAN.md` §0. Two items stood between §27 and booking the D1 session;
both are now closed, and one of them changed the deployment spec.

### 28.1 Sensing-realism velocity ablation — `[separation, closing speed]` SURVIVES; position is the fragile channel

> **READ WITH §29.0.** This ablation was run while the OA sensor was assumed to be an RGB-D /
> skeleton camera. **That route was retired the same day: the OA is captured by Vicon at 240 Hz.**
> The degraded rows below are therefore **NOT the operating point** — the clean row is. They are
> retained as a documented bound in case the OA sensor ever changes, plus two sensor-independent
> rules (same-stream derivation; dropout through commit→contact is fatal).

`experiments/velocity_sensing_ablation.py` → `notes/fistbump_loso/velocity_sensing_ablation.json`.
§25.3 priced the 2-channel input on 240 Hz Vicon derivatives; the *then-assumed* RGB-D deployment
tracker runs ~20–26 Hz with latency and dropout, and velocity now carries the timing signal. Closing speed is recomputed
**from the degraded position stream** rather than by decimating a clean derivative. Thresholds frozen
before running: T1 timing increment ≥ 0.05; T2 degraded K+v must not regress > 5 mm pos@contact vs
position-only K **at the same degradation**.

**A first cut of T2 compared the degraded K+v against a CLEAN K and was withdrawn** — that conflates
"adding velocity" with "degrading position" and would have blamed velocity for a cost the position
channel pays. The corrected control shares the sensing condition, and it inverts the reading.

| condition | timing increment | sensing cost (position-only vs clean) | velocity Δ at matched sensing |
|---|---|---|---|
| 26 Hz + 50 ms | +0.088 | +5.7 mm | **−0.3 mm** |
| 20 Hz + 100 ms | +0.037 | +8.2 mm | **+2.3 mm** |
| 20 Hz + 150 ms + dropout | −0.405 | **+29.2 mm** | +20.9 mm |

1. **Velocity earns its place down to 20 Hz / 100 ms** and the derivative itself is robust — with
   separation clean it holds +0.102 even at 20 Hz/150 ms/dropout.
2. **Derive both channels from the same stream.** Mixing a clean separation with a degraded derivative
   costs **+8.8 mm, worse than degrading both** — the kernel cannot reconcile inconsistent channels.
3. **Dropout is the killer and it is a TRACKER requirement, not an input-spec problem.** At the worst
   condition the position channel alone already costs +29.2 mm. A 300–700 ms dropout inside a ~670 ms
   commit→contact segment removes 45–100 % of it. *Requirement:* dropout-free tracking through that
   window, with a deployment track-quality gate that holds or aborts rather than extrapolating.
   **Caveat:** the dropout model may be over-harsh — track-B's gaps were observed in a longer reach.
4. **Latency budget ≤ 100 ms**, independent of and tighter than the 150 ms operator-lag gate.

### 28.2 D1 gate battery built and calibrated on a known-negative corpus

`experiments/d1_protocol_check.py --negative-control` →
`notes/d1/trackC_negative_control_protocol_check.json`. Built before the session so the pilot bag is a
data question and not simultaneously a code question.

**Gate 1 is defined on the correction's VARIATION, not its magnitude** — the §23 lesson applied to gate
design. Raw correction size is dominated by the stereotyped closing traverse (≈ `d`) and would pass on
track C's 155 mm traverse while measuring nothing. Run on track C as a negative control, all three
adjustment gates correctly **FAIL**: variation **28.8 mm** (needs ≥ 70), azimuth span **10.1°**
(needs ≥ 60), elevation span **14.3°** (needs ≥ 40). The battery discriminates.

One reading rule carried into D1: **g2 (input varies after commit) must be read together with the
presentation-hold fraction.** On track C the hold fraction is 0.12 and g2 reads 549 mm — the statistic
degenerates to the full closing traverse when there is no presentation. A D1 take with a near-zero hold
fraction means the OA never presented, and g2 is meaningless for it.

The six remaining gates (cue tracking, operator lag, hunting, registration residual, occlusion,
contact agreement) require D1-only streams and are declared REQUIRES-D1 rather than faked; they
activate once the record-time manifest and the robot streams exist.

# Phase 6 — The D1 recording plan (added 2026-07-30)

## 29. Next recording structure — kinesthetic fist bump (PLANNED as OA-led; RECORDED as CA-led)

> **Superseded in its lead assumption by §30.** What was recorded is **controlled-agent-led**: the
> DMP places the robot at commit first and the OA approaches. The block structure, gates and
> evaluation design below were largely carried through; where they assume the OA presents and then
> adjusts, see §30.5 for what that made inapplicable (gate 2 in particular).

**Self-contained by design** — this section is written to be copied into other workspaces without
needing `notes/` files. Local companion: `notes/D1_CAPTURE_PLAN.md`.

### 29.0 Sensing decision (2026-07-30): the OA is captured by VICON, not a camera

The observed agent is tracked by **Vicon at 240 Hz**, and the RGB-D / skeleton-camera route for the
OA is **retired**. This supersedes the "hybrid rig" option and the markerless-body-scalar route
discussed earlier in this document.

**Consequence for §28.1, stated plainly so the ablation is not over-read.** That ablation degraded the
input to *track-B RGB-D statistics* (20–26 Hz, latency, 300–700 ms dropouts). With Vicon on both sides
of the interaction, **the operating point is the "clean 240 Hz" row**, not the degraded ones. What the
ablation still buys:

1. **A documented bound.** If the OA sensor is ever changed — a markerless deployment, a different lab
   — the numbers say what it costs: +5.7 mm at 26 Hz/50 ms, +8.2 mm at 20 Hz/100 ms, +29.2 mm once
   dropout enters. Nobody has to re-derive that.
2. **Two rules that hold regardless of sensor.** Derive separation and closing speed from the **same**
   stream (mixing a clean position with a degraded derivative cost +8.8 mm — worse than degrading
   both), and treat **dropout through the commit→contact window as fatal** rather than smoothable.
3. **It confirms the input spec is not knife-edge** — `[separation, closing speed]` survives well
   beyond the sensing we will actually use.

**Open question to settle before deployment, not before D1:** whether the *deployed* system is also
Vicon. If it is, the OA wears markers at interaction time, which is a donning step and therefore
interacts with the zero-per-user-enrollment property this project protects — it does not break it
(no per-user *model* parameter is fitted), but it must be stated rather than assumed. If deployment is
markerless while capture is Vicon, there is a train/deploy sensing gap and §28.1 is its price list.

**D1 check that follows from this (Eric, 2026-07-30):** Vicon should make dropout a non-issue, so
**verify it rather than assume it** — per-body labelled fraction through the commit→contact window is a
first-recording gate (§29.5 g10), and the calibration bag already sets the expectation at 100 % on all
six bodies at 244 Hz with zero dropout.

### 29.1 Structure — who leads, who is taught, what is fixed

| Element | Decision |
|---|---|
| Lead | **OA leads.** Presents a fist, holds, *then* adjusts. The robot reacts. |
| CA | **Kinesthetically taught LBR**, prop bolted to the EE (rigid, repeatable contact surface) |
| Segment the KMP owns | **commit → contact only.** The DMP owns rest → commit. |
| OA reference body | **`Observed_Torso`** (head retired as the anchor; `Hat_Observed` still recorded) |
| Model frame | **commit-relative**: origin at the commit pose, +Z gravity, +X horizontal robot→fist bearing |
| Input | commit-frame **separation vector + closing speed** |
| Output | **correction** (position + orientation) relative to the commit pose |
| Comparator | **DMP-alone = commit-and-hold** (naive-mean and endpoint-follower are obsolete) |

**Procedural recommendation that falls out of the seam:** have the **DMP drive the robot to the
computed commit pose automatically**, and let the operator kinesthetically demonstrate **only the
commit→contact correction**. Three benefits: the training data begins exactly where deployment begins;
the operator's task is small and consistent, which reduces backdrive lag on the segment that lag
actually damages; and the rest→commit traverse — which must never be trained on — is never recorded as
demonstration in the first place.

### 29.2 Robot commit position: **VARIABLE, and derived from the observed fist**

**Fix the procedure, not the pose.** Each take, the commit pose is computed as

```
commit = observed fist at presentation  −  d · (horizontal robot→fist unit vector)
d ∈ {130, 160, 200} mm, drawn per take
```

- **Why not a fixed world commit pose.** It would reproduce the exact track-C failure — a pinned
  controlled-side reference — and §25 showed that much of the commit frame's apparent win on that
  corpus was the pinning showing through. Worse, it creates a **train/deploy mismatch**: at deployment
  the commit pose is fist-derived, so the separation at commit is always ≈ `d` along +X. A model
  trained with a fixed commit and a varying fist would see a separation distribution deployment never
  produces.
- **Why `d` must be stratified and not fixed.** `d` is the map's **primary input dimension**. A single
  value gives zero coverage in it, and the live commit trigger will have error, so the first
  deployment take queries off-support. `d` = 155 mm median with p10–p90 128–198 mm is the measured
  correction magnitude on the track-C corpus, which is where {130, 160, 200} comes from.
- **What *is* fixed:** the back-off rule, the prop's flange→contact-face transform (measure once, log
  as a session constant, re-verify after any refit), and the commit-pose *definition point* — the
  **prop's contact face, not the flange**, or every `d` carries a silent prop-length offset.

### 29.3 User stance: **FIXED for the main blocks, with a deliberate probe block**

- **Fixed for blocks A–D.** With a fist-derived commit pose, a rigid translation of the whole
  interaction **cancels in commit-relative coordinates by construction**. Standoff therefore does not
  need to be sampled — it can be held fixed in demonstration and the commit frame aligned to wherever
  the user actually stands at deployment. This is cheaper than un-clamping and it removes a confound.
- **But probe it, do not assume it.** Block E varies stance deliberately — 2 additional standoff
  distances and 2 angled facings. Three reasons this is worth ~6 takes: it **verifies the cancellation
  empirically**; the torso-anchored frame's entire justification is stance and facing cancellation, and
  D1 is the cheapest place to test that claim; and without it, standoff-dependence of the *correction*
  is unobservable and would have to be declared an untested scope condition (as track-C invariant 7
  had to).
- **Identifiability guard:** give **every subject the same cue envelope**. If taller people happen to
  receive higher or further cues, "reaches high because tall" and "reaches high because the cue was
  high" become inseparable, and reach profile stops being identifiable as the residual after the cue is
  accounted for.

### 29.4 Cell structure and demo counts

**Variation is imposed by physical cues, never hoped for.** Left free, a participant converges on one
comfortable meeting point — that is how the track-C corpus ended up with a correction-direction
envelope of only 11° azimuth × 19° elevation. Each take has **two cued positions**: present at cue 1,
hold ~1 s, then adjust to cue 2. The correction is the displacement between them, **measured by
construction** rather than estimated by a participant told to "move about 40 mm right".

| Block | Content | Takes |
|---|---|---|
| **A — no adjustment** | present and hold; `d` ∈ {130, 160, 200} × 2 reps | 6 |
| **B — adjustment grid** | 6 directions (in, out, left, right, up, down) × 2 magnitudes (≈40, ≈90 mm) × 2 reps, at `d` = 160 | 24 |
| **C — `d` stratification** | `d` ∈ {130, 200} × 3 directions × 2 reps | 12 |
| **D — tempo** | slow / natural / fast × 2 reps, nominal cell | 6 |
| **E — stance probe** | 2 standoffs + 2 facings, nominal cell | 6 |
| | **≈ 54 per subject** | |

- **Target ~45–55 usable takes per subject.** Reduced fallback if fatigue bites (kinesthetic teaching
  is slower than human–human): cut **D** first, then halve **C**. **Never cut A** — without
  no-adjustment demos the map acquires a standing correction bias, and A is also the zero reference the
  §29.5 gates score against.
- **Prefer MORE SUBJECTS over more takes per subject.** The person curve flattened at k = 2–3 while
  plateauing above the floor, and the honest reading of the track-C corpus is that *reps of an
  identical motion do not buy generalization*. Target **8–10 subjects at ~50 takes** rather than 4
  subjects at 100. **Recruit deliberately across arm length** — the calibration artifact's
  `functional_reach_mean` is the axis, and its measurement precision (sd 2.5 mm over 3 reps) is now
  known to be small against the between-subject spread it must explain.
- **INTERLEAVE cells; do not run them in blocks.** Track C's FB6 session recorded tempo as
  natural-then-slow-then-fast, which confounds tempo with fatigue and posture drift. Randomize cell
  order within a subject, and record the realized order.
- **Write an `interaction_manifest.json` AT RECORD TIME** — subject, donning id, take index, block,
  `d`, cue pair, tempo, standoff, notes. Track C lost its tempo labels by not doing this and had to
  reconstruct them from the data. One gap-split segment per take.
- **Per-subject session order:** calibration (six steps + **re-don repeat**) → static contact-pose
  check → registration bag → interaction cells. Check the calibration gates *before* the interaction
  block; a failed torso or shoulder fit means the covariates are unusable and the session should stop.

### 29.5 Analysis gate after the FIRST recording — before more subjects are booked

Thresholds frozen before looking. The battery is **already built and calibrated**
(`experiments/d1_protocol_check.py`), validated as a negative control on the track-C corpus, where all
three adjustment gates correctly fail.

| # | Gate | Threshold | Track-C negative control |
|---|---|---|---|
| 1 | Correction **variation** (not magnitude) in B/C | ≥ **70 mm** | **28.8 mm — FAIL ✔** |
| 1b | Same statistic, block A | ≤ **35 mm** | — |
| 2 | ~~Separation change after the presentation hold~~ **RETIRED for CA-led — see below** | ~~≥ 40 mm~~ | read with hold fraction |
| 3 | Correction tracks the cue | R² ≥ **0.5**, direction err ≤ **25°** | requires D1 |
| 4 | Azimuth span of correction direction | ≥ **60°** | **10.1° — FAIL ✔** |
| 4b | Elevation span | ≥ **40°** | **14.3° — FAIL ✔** |
| 5 | **Operator lag** (OA fist vel × EE vel cross-correlation) | ≤ **150 ms** | requires D1 |
| 6 | Hunting exclusion rate | ≤ **20 %** | requires D1 |
| 7 | Vicon→robot-base registration residual | ≤ **10 mm** translation RMS | requires D1 |
| 8 | Occlusion with the operator at the robot | all 6 bodies ≥ **99 %** labelled | requires D1 |
| 9 | Contact cut: mocap vs F/T agreement | ≤ **±3 frames** on ≥ 90 % of takes | requires D1 |
| 10 | Dropout / labelled fraction through commit→contact | ≥ **99 %**, zero gaps | requires D1 |

**Gate 1 is defined on VARIATION, not magnitude — deliberately.** The raw correction size is dominated
by the stereotyped closing traverse (≈ `d`) and would pass on track C's 155 mm traverse while measuring
nothing about whether the participant adjusted. This is the §23 lesson applied to gate design.

**Gate 5 is a gate on the timing claim specifically**, not a documented price. In a stateless
position→pose map, backdrive lag renders as a spatial bias that decays as both parties slow — tolerable
for placement. It does **not** decay that way for hold/go timing, which is what this model now owns.

**Gate 2 is RETIRED for controlled-agent-led sessions (corrected 2026-07-31; scored in §30.5).**
It was written for an OA-led **present-then-adjust** protocol, where the OA presents a fist, holds, and
*then* moves — the statistic measures whether anything changes after that hold. Under CA-led capture
the DMP pre-positions the robot and recording begins at commit, so **there is no OA presentation hold
at all** and the gate has nothing to measure.

Its failure mode is symmetric and instructive. The statistic degenerates to the **full closing
traverse** at *both* extremes of the hold fraction: track C has hold fraction **0.12** (the OA never
presented) and reads 549 mm; D1 has hold fraction **0.79** (the OA held, but 700 mm away, then made a
single reach) and reads 671 mm. Both are the reach, not an adjustment. **A number well above the 40 mm
threshold is therefore not evidence of anything** — which is why it is retired rather than reported as
a pass. Where a presentation hold genuinely exists, the standing rule still applies: read gate 2 only
together with the hold fraction, and treat it as meaningless for any take whose hold fraction is near
zero.

**Two things to re-do on D1 data rather than inherit:**

1. **Re-freeze the orientation thresholds.** Track C's 2σ_within values pool a *human* CA's donning
   spread; against a rigid prop the CA-side orientation variance collapses and those thresholds would
   pass almost anything.
2. **Re-run the 3-way input-frame test** (torso-anchored vs commit-relative vs commit + velocity, with
   the output held commit-relative). The commit-input win measured on track C came from a
   **world-pinned** commit pose and does not extrapolate to a fist-derived one.

### 29.6 Evaluation once multi-subject data exists

- **LOSO as a coverage diagnostic *and* the deployment condition** — not a pass/fail verdict. For an
  off-support fold the gate is **covariance honesty and smooth degradation with distance-to-support**,
  with the error reported as a magnitude. Keep the "no in-family fold regressing > 5 mm" clause when
  extreme-geometry subjects are recruited.
- **Primary metrics:** pos@contact; correction-space `corr_frac_err` (at 1.0 the model is doing no
  better than commit-and-hold); contact-timing error (ms); hold/go classification.
- **Report alongside, never absorbed into, the model error:** registration residual, operator lag, and
  the **commit-trigger misfire rate** — the seam count went from one to two and that cost is measured
  and reported, never tuned away.

---

# Phase 7 — The D1 session: as recorded and as scored (added 2026-07-31)

## 30. D1 session results — instrumentation validated, mutual convergence measured, timing weak

*First observed-agent capture with a kinesthetically taught controlled side. Two bags,
`data/D1_1_Calibration/` and `data/D1_1_Demos/`, one subject, recorded 2026-07-31 and scored the
same day. Scored in the mandated order: calibration gates → registration → protocol battery → nothing
model-side. **No model has been fitted to this corpus and none should be until the §30.8 items are
settled.** Nothing here moves tracks A/B/C; GO is untouched.*

### 30.0 Terminology settled — this is CONTROLLED-AGENT-LED

§29 and the inbound `CLAUDE.md` call track D "observed-agent-led". The realized protocol is the
opposite and the term should change everywhere: **the robot moves first**, reaching the commit pose
under the DMP, and the OA then approaches it. The KMP owns commit→contact exactly as §26 settled —
what inverted is who initiates, not where the seam sits. The recording starts *at* commit, so the
rest→commit traverse is not in the bag at all and no filtering is needed to keep the DMP's segment out
of the KMP's training set.

### 30.1 What was recorded

Both bags are rosbag2 **sqlite3** with the custom `hri_interfaces/msg/MocapObjects` payload on a single
`/observed_skeleton` topic — **not** the `/vicon/<Body>` topics §29 assumed. The §24 hand-rolled CDR
reader applies unchanged. Six bodies throughout: `robot_top`, `Observed_Hand`, `Hat_Observed`,
`Observed_Torso`, `Observed_UA`, `Observed_LA`.

The demo bag additionally carries the **robot side in-bag**: `/t_ee` (TransformStamped, 1 kHz FK,
`lbr_link_0`→`lbr_link_ee`), `/q_pos` (JointState), `/block_label` (String) and `/commit_event`
(PoseStamped, `lbr_link_0`). 61 writer gaps → **62 takes**, 1:1 with the label and commit topics.

| Block | n | As recorded |
|---|---|---|
| A | 9 | commit at nominal, no adjustment |
| B | 24 | **12 cells × 2 reps** — commit displaced ±40 and ±90 mm along each of ±x, ±y, ±z; second rep in identical, non-re-randomised order |
| C | 9 | start-location variation (8 planned + 1 extra) |
| D | 6 | tempo: 3 slow + 3 fast (natural covered by A) |
| E | 7 | hesitations |
| F | 7 | standoff: 3 near + 4 far (incl. one extra long-standoff demo) |

**The commit pose is a preset, not fist-derived** (nominal `[-0.310, 0.775, 0.500]`, orientation
identical on all 62 takes). The EE starts every take within **1–2 mm** of its commanded commit pose.
So block B varies *where the robot commits*, not a cue the OA moves between — the §29 gate-3 sign
convention inverts accordingly (§30.5).

**Per-take metadata beyond the block letter is not in the bag.** Tempo, hesitation timing, standoff
level and exclusions were reconstructed and are recorded in `notes/d1/d1_1_take_manifest.json` with
every field tagged in-bag / derived / operator-reported. Tempo and standoff were independently
corroborated from the data (peak speed 0.93–1.10 vs 1.68–1.71 m/s; hand rest x +0.14 vs −0.10 m).
**Block-E hesitation timing (early/mid/late) is unrecoverable** — the §29 lesson about recording cell
labels was only half-applied. Excluded on operator report: B/4, E/3 → **60 takes scored**.

**Blocks ran contiguously A→B→C→D→E→F**, not interleaved, so block is confounded with time-in-session,
and all block-A takes sit at the session start — the prescribed drift check on the zero reference
cannot be run. Mitigating measurement: within-block blocking removes only **7–28 %** of the variance in
every launch-trigger candidate (§30.7), so the confound is real but not dominant.

### 30.2 Calibration (C0/C1/C2) — 2 gates pass, 2 fail

`notes/calibration/D1_1_calib_qc.json`, `notes/calibration/D1_1_calib_subject_calibration.json`.
Six segments in the mandated order (3.6 / 3.2 / 22.1 / 6.8 / 6.7 / 10.4 s), 238–246 Hz, **all six
bodies 100 % labelled in all six steps, zero dropout gaps** — including steps 3 and 6 where occlusion
was predicted worst.

| Gate | D1_1 | Threshold | |
|---|---|---|---|
| Torso 6-DoF | static sd 0.267° | ≤2° | **PASS** |
| Elbow hinge residual | 16.26 mm | ≤5 mm | **FAIL** |
| Elbow cross-plane axis agreement | 17.85° | ≤5° | **FAIL** |
| Shoulder split-half | 2.54 mm | ≤10 mm | **PASS** |
| Functional reach sd (3 reps) | 10.29 mm | ≤10 mm | **FAIL (marginal)** |

- **Shoulder is the best fit in track D so far** — split-half 2.54 mm, sphere residual 1.91 mm, swept
  cone 41.4°, better conditioned than the pilot (7.81 mm) despite a *narrower* sweep.
- **The elbow failure is structural and now reproducible.** Cycles 1 and 3 are individually clean
  single-axis motions (dispersion 4.15° and 4.8°) whose axes still disagree by **17.8°**; all three
  pairwise disagreements are 15.2 / 17.8 / 18.3°. §24 saw the same signature at 6.93 mm / 13.36°, and
  it is worse here with a larger ROM (114.5° vs 71.3°) — consistent with soft-tissue movement of the
  UA cluster scaling with flexion range. **Two independent recordings now say the UA cluster mounting
  cannot support a hinge model.** Consequence: **functional reach survives** (it depends only on the
  shoulder fit) but the **two-segment split — upper arm 262.3 mm, forearm 287.3 mm — inherits a 16 mm
  centre residual and must not be used as a covariate.**
- **The reach failure is execution, not instrumentation.** Reps 579.0 / 555.9 / 576.2 mm; rep 2 is
  23 mm short. Drop it and the other two agree to **1.98 mm**, and §24 hit 2.5 mm on the same
  procedure. (The pipeline reports population sd on n=3; the sample sd is 12.61 mm. Fails either way,
  so the frozen implementation was left alone.) The gate's *relative* form — ≤10 % of the
  between-subject span, which §24 called the load-bearing one — remains unevaluable at n=1.

**The "static noise floor" is not a tracker noise floor and §24's number should be re-read.**
`robot_top` — rigid, bolted — sits at 0.086 mm / 0.010°. The human bodies sit at 7.7–10.2 mm /
0.18–0.45°. The gap is postural sway over a 3.6 s standing hold. D1_1's human figures are ~2× the
pilot's (3.3–6.6 mm) purely because the subject swayed more. **Only `robot_top` measures the tracker**,
and on that measure the two sessions are identical.

### 30.3 Two pipeline defects found and fixed

1. **Artifact identity was hardcoded.** `session`, `date` and `donning_id` were literals from the pilot
   run, so the D1_1 artifact initially declared itself session `D1_pilot_Initial_Calibration` dated
   `2026-07-29`. Now derived from the bag path and the bag's own first timestamp. Left unfixed this
   would have mislabelled every future subject's artifact.
2. **The pilot and D1_1 instrumented opposite arms** — and nothing in the artifact said so. Sign flips
   in `shoulder_centre_in_torso` y (+0.177 vs −0.163) and `fist_pos_in_origin` x (+0.169 vs −0.171)
   read as a frame bug until the arm side was resolved: the UA rests **286.9 mm to the subject's right
   in D1_1 and 255.5 mm to their left in the pilot**. **D1_1 is the right arm, matching the documented
   right-hand fixture; §24's pilot recorded the left** — a donning error, corrected deliberately for
   this session. A new `instrumented_arm` field now records it. Two consequences: **§24's reach and
   segment numbers are for the other arm** and must not be pooled with D1_1's or read as a repeat
   measurement (the 0.5 mm agreement in upper-arm length between them is left-right anatomical
   symmetry, not measurement repeatability); and **track-D open item 3 stays open** — neither bag
   contains a re-don repeat and these two are not a comparable pair, so donning is still an assumption
   rather than a measured error bar.

### 30.4 Registration — gate 7 passes, and it was verified out-of-sample

AX=ZB over 25 samples (`notes/d1/registration_1785276260_result.txt`): refined translation RMS
**1.378 mm** (max 2.095), rotation RMS 0.861°, with an independent position-only Kabsch cross-check
agreeing to 2.35 mm / 0.205°. Tied to `h_base 0.340`, `h_tool 0.1865` and the listed DH — a change to
any invalidates it.

Verified rather than trusted: composing `T_vicon←robot_top ∘ X ∘ /t_ee`, the EE and `Observed_Hand`
converge on **all 62 takes**, minimum separation median **52 mm** (range 29–71). Unregistered they
never came within 580 mm. The residual 52 mm is fixture geometry — the fist marker-body origin is not
the skin and the prop face is not the flange — i.e. **the unlogged flange→contact-face constant, now
measured**. It also means **a zero-crossing contact detector would never fire**; the cut must use a
positive floor.

The calibration predates the session by 2.9 days, but `robot_top` has an identical mean pose in both
bags (0.1 mm) and drifts 0.70 mm across the 17-minute demo bag, so registration held throughout.

### 30.5 The protocol gate battery

`experiments/d1_protocol_check.py --d1` → `notes/d1/D1_1_protocol_check.json`. 60 takes.

| # | Gate | Value | Threshold | Result |
|---|---|---|---|---|
| 1 | correction variation (B) | 41.2 mm | ≥70 | **FAIL** |
| 1b | no-adjust variation (A) | 23.2 mm | ≤35 | **PASS** |
| 2 | post-hold separation change | 670.7 mm | ≥40 | **N/A by design** |
| 3 | correction tracks the cue | R² 0.83 | ≥0.5 | **PASS** |
| 4 | azimuth span (B) | 26.0° | ≥60 | **FAIL** |
| 4b | elevation span (B) | 17.4° | ≥40 | **FAIL** |
| 5 | operator lag | 271 ms | ≤150 | **FAIL** |
| 6 | hunting rate | 0.000 | ≤0.20 | **PASS** |
| 7 | registration residual | 1.378 mm | ≤10 | **PASS** |
| 8 | occlusion | 1.0000 | ≥0.99 | **PASS** |
| 9 | contact vs F/T | — | — | **NOT SCOREABLE** |
| 10 | labelled fraction | 1.0000 | ≥0.99 | **PASS, with a caveat** |

**Gate 2 is not applicable to this recording and should be retired for CA-led sessions.** The DMP
pre-positions the robot and recording begins at commit, so there is no OA presentation hold by
construction. The 670.7 mm reading is the full closing traverse — the same degeneracy §29 flagged for
track C, reached from the opposite direction (track C hold fraction 0.12, D1 **0.79**).

**Gate 9 cannot be scored: the demo bag carries no force/torque topic.** The mocap contact cut has no
second detector to agree with, and it now runs against a rigid EE-mounted prop rather than two
compliant human fists. Declared, not worked around. Detection itself is sound — closest approach with
a confirmed approach-velocity sign change fires on 61/62 takes.

**Gate 10 passes on labelled fraction but not on sample-timing continuity.** The track-C mocap sender
stall persists: intra-take `dt` reaches **84.5 ms**, exceeds 20 ms on 0.52 % of frames, and **every one
of the 62 takes contains at least one stall**. An 84.5 ms stall inside a 0.88 s approach is ~10 % of
the segment. Naive finite differences put **38/62 takes above a physically impossible 5 m/s**; routing
the velocity channels through the validated `input_ablation_posvel.stall_aware_velocity` repair is
mandatory, not optional, and is what turned the lag estimate from incoherent (peak r 0.08–0.75,
estimators disagreeing per take) into the coherent result below.

**Segment structure:** median hold fraction **0.79**, approach **0.88 s**, separation at approach onset
**714 mm**. Each take is: robot parks at commit, subject stands at rest ~0.7 m away, then one
approach to contact. The robot travels a median **137 mm** (sd 33) from commit to the meeting point —
about **17 % of the closing distance**, the subject covering the other ~690 mm.

### 30.6 The load-bearing result: both agents converge on a shared contact point

Block B displaces the commit pose and both parties move to meet. Scored in the **base frame**:

| Commit displaced along | OA fist at contact | EE correction | split |
|---|---|---|---|
| x (approach) | +0.50 (r +0.90) | −0.54 (r −0.91) | OA 46 % / robot 54 % |
| y (lateral) | +0.55 (r +0.95) | −0.49 (r −0.94) | OA 51 % / robot 49 % |
| z (vertical) | +0.69 (r +0.96) | −0.32 (r −0.89) | OA 68 % / robot 32 % |

> **QUALIFIED 2026-08-04 (Tier 1.4; see §42).** The pooled figure reproduces (slope estimator 0.448,
> r 0.822), but **"consistently" does not survive per-take inspection**: the per-take robot share has
> **sd 0.430**, IQR [0.121, 0.748], range [−0.580, 0.937]. It also **varies with displacement
> magnitude** — 0.197 at |O| = 40 mm vs 0.556 at 90 mm. **The split is a median over a wide
> distribution and a function of magnitude, not a constant.** Quote the spread wherever the split is
> quoted; the D2 headline regression on `functional_reach_mean` needs re-specifying because of it.

**The commit displacement is split roughly 50/50, consistently, at r ≈ 0.9 in every axis.** This is
mutual adaptation to a shared contact point, measured — and **no previous corpus in this project
contains it**: §23 established that track C's controlled side was a constant-output regressor in
costume (within-subject relative-pose R² ≈ −0.03). It is the strongest content in D1 and the thing
worth building on.

**What is limited is the envelope, not the signal.** Correction variation is 41 mm against a 70 mm bar
and the direction fan is 26° × 17° against 60° × 40°. Corrections point nearly the same way with modest
magnitude spread, so a map fitted here is valid only near the demonstrated meeting geometry. That is a
**coverage** limitation. It is *not* the §23 finding repeating — the content is present and strongly
correlated; there is simply not much of it.

**Caveat that determines whether any of this transfers: the ~0.5 split factor is one subject.**
Whether it is a property of the interaction or of this person is unknown, and it is exactly what
decides cross-user transfer. `functional_reach_mean` remains the recruitment axis.

### 30.7 Timing — weak, and honestly so

**Operator lag fails gate 5**: 271 ms median over all takes, 223–324 ms per block, peak
cross-correlations 0.51–0.93. Three takes sit at the 350 ms search cap (a 0.88 s window cannot resolve
more), so that is a lower bound. §26's predicted 150–300 ms band is met at its top.

**Decomposed, one half is instrumental and one is unresolved:**

- **Tracking lag ≈ 242 ms** (sd 33 ms, median r 0.82) and **invariant to tempo** (slow 245, fast
  244 ms). A behavioural delay would scale with the situation; a constant transport delay independent
  of target speed is the signature of dragging a compliant arm. **This component is a capture artifact
  and will not exist when the robot moves under its own power** — correcting only it is legitimate.
- **Trigger delay is not resolvable in time** (sd 1193 ms; the OA-onset detector locks onto the final
  run above threshold on multi-phase approaches).

**Block E is the sharpest negative result.** The hesitations are genuinely demonstrated — the fist
pauses mid-approach at separations of 0.26–0.52 m, clearly visible. **The EE does not respond to them
at all**: EE speed sits at ~0.10 m/s through the entire hold and hesitation while the fist moves at
0.4–1.3 m/s, rising to ~0.28 m/s only in the final ~0.45 s. Hold and go look identical on the output
side. The block designed to be the sharpest test of `[separation, closing speed]` contains **no
differentiated hold/go response** for that input to explain.

**The launch trigger is loose and keyed to nothing measured.** Invariance test (rank candidates by how
tightly the CA holds them at launch; a regression of launch separation on OA position would be
circular), within-block, null = a random instant in the *approach* window:

| Candidate at launch | median | within-block CV |
|---|---|---|
| time-to-contact remaining | 0.670 s | 0.252 — **tautological** |
| separation | 476 mm | **0.321** |
| closing speed | 1.18 m/s | 0.359 |
| OA distance travelled | 226 mm | 0.559 |
| tau (sep / closing speed) | 0.407 s | 0.968 |
| time since OA onset | 282 ms | 1.276 |

- **Time-to-contact is tightest but unusable**: at launch it is largely the CA's own traverse duration,
  measured backwards from a contact the CA partly determines — the §23 tautology in temporal form.
- **It is NOT a fixed reaction delay.** Time since OA onset is the *loosest* candidate and the only one
  held less tightly at launch than at a random approach instant.
- **Tau is not the invariant either** (0.502 s slow vs 0.234 s fast). Constant-tau launching would have
  made the trigger trivially learnable from the frozen input spec. It is not there.
- **Separation is the tightest genuine candidate at ±32 %** — a loose trigger. The 158 mm spread in
  launch separation is essentially unexplained by any single OA-state variable measured.
- In **10 of 60 takes the EE launched before the OA had any sustained closing motion** — the CA went
  first outright.

One positive: the two tightest non-tautological candidates are **separation and closing speed**,
exactly the two channels of the frozen input spec. Neither alone is a tight invariant, but a map over
both may do better than either — testable by the KMP itself, with expectations set low.

### 30.8 Verdict, and what D1 does and does not license

**The instrumentation is validated; the protocol content is partial.** That is the outcome this bag
existed to produce — it kills a bad protocol before subjects are booked, cheaply. Closed by this
session: **occlusion with the operator standing at the robot is a non-issue** (all six bodies 100 %
labelled on every take); **registration is measured and holds**; **hunting is absent** (max EE backtrack
0.054, exclusion rate 0.000 in every block, so the block-aware rule was never even stressed); **contact
detection fires reliably**, with the fixture floor now quantified.

**Licensed by D1:** that the CA-led protocol produces genuine mutual convergence on a shared contact
point (§30.6); that the robot's commit→contact motion is real, consistent and geometry-coupled; that
the capture rig, registration and marker set work end to end.

**NOT licensed, and not to be written as such:** cross-subject anything (n=1); donning repeatability
(no re-don repeat, and the pilot is the other arm); facing/yaw cancellation (block F is standoff-only,
and its two levels can detect a linear standoff dependence but not a nonlinear one); a `d`-conditioned
map (commit was a fixed preset — track-D open item 6 resolves to "genuinely fixed": hold the deployment
`d` at the demonstrated value, stratify in D2, do not extrapolate); any deployment-tolerability claim
(positional task tolerance is still unmeasured); and **any timing claim** — gate 5 fails, block E shows
no hold/go differentiation, and the trigger is keyed to nothing measured.

**Before a model is fitted:** correct the 242 ms instrumental tracking lag (but **not** the behavioural
trigger delay — the CA waiting until the hand is raised is the phenomenon, not an artifact); score the
KMP against the **DMP-alone** comparator with the prediction pre-registered as *tie on endpoint error,
win on arrival synchrony and trajectory shape* — that is the falsifiable form of the claim that the
learned component contributes something a fixed schedule does not; re-freeze the orientation thresholds
from D1 folds (§29.5); and report registration residual, operator lag and commit-trigger misfire rate
alongside, never absorbed into, the model error.

**For D2:** record the per-cell labels in-bag (block E's hesitation timing is already lost); interleave
blocks; stratify `d`; add a re-don repeat; add an F/T stream so gate 9 becomes scoreable; re-mount or
re-design the UA cluster before the two-segment model is relied on; recruit across `functional_reach_mean`;
and if launch timing matters to the interaction's impact, give it a defined go-cue rather than more
takes of free timing. Consider also committing the robot further back — a 17 % share of the closing
distance is a modest contribution if the robot visibly meeting the person is the point.

### 30.9 Method corrections made during this analysis (recorded so they do not recur)

Three of the analyst's own statistics were wrong and were caught by re-checking rather than by the
data disagreeing. All three are frame/window errors of a kind this project has hit before.

1. **Gate 3 regressed mismatched axes.** The commit quaternion is a −90° rotation about x, so a
   commit-*frame* correction has permuted axes relative to the base-frame commanded offsets. The first
   per-axis table reported "OA absorbs 100 %/111 %" for y and z from that mismatch. Corrected: the
   correction is now computed in the base frame, with a comment in the code explaining why that is
   mandatory there. **Gate 3 went from FAIL to PASS on the fix.**
2. **A null-control window sampled the wrong region.** The launch-trigger null drew instants from the
   whole take, which is 79 % pre-approach hold, making every candidate look artificially stable.
   Corrected to draw from the approach window.
3. **A fixed-reaction-delay conclusion was inferred from a median coincidence on n=3** and is
   contradicted by the direct test (§30.7). Withdrawn.

**Standing lesson:** on this corpus the input side is Vicon and the output side is robot FK, joined by
a registration and separated by a commit-frame rotation. **State the frame of every quantity before
regressing two of them against each other**, and draw null controls from the window the statistic
actually lives in.

## 31. D1 model results — the KMP beats DMP-alone; velocity buys the timing **at 240 Hz** (2026-07-31)

> **NARROWED 2026-08-04 (Tier 1.1; see §40), on top of the Tier-0 corrections already applied below.**
> The comparison against the distance-keyed lookup is **rate-conditional**. At 26 Hz / 50 ms the lookup
> is essentially unchanged (191 → 177 ms) while the velocity-armed KMP loses its margin (−124 → −7 ms
> synchrony; approach RMSE +0.5 mm, i.e. marginally worse). **The seam still earns its place, but on
> placement, not timing:** the *position-only* KMP holds −7.1 mm clean and −8.2 mm degraded on approach
> RMSE and beats the lookup on every metric at 26 Hz. Stop writing "the KMP's defensible margin is
> arrival timing" unqualified.
>
> **Also re-scored 2026-08-04 (Tier 1.2; see §39):** the synchrony statistic used throughout this
> section is self-referential. Under an observed-fist arrival metric the comparator *ordering* survives
> (kmp 5.9 < sched 18.8 < dist 26.9 mm of along-axis shortfall), so the rankings here are not wrong —
> but they were unverifiable, and `min g` + `perp` are now the primary pair.

*Follows §30. The gates were scored first, as mandated. `experiments/d1_kmp.py` →
`notes/d1/D1_1_kmp.json`. **Leave-one-TAKE-out over 60 takes, n=1 subject — within-subject
generalization only. Nothing here speaks to cross-user transfer.***

### 31.1 Orientation is not modelling work on D1

CA-side orientation sd is **0.04° at commit** (the DMP places it exactly) and **1.51° at contact**;
the prop rotates a median of **3.73°** over the entire commit→contact segment. §29.5 predicted track
C's frozen 2σ_within thresholds would pass anything here — confirmed, and the stronger statement is
that there is nothing to pass. **Orientation is excluded from the target**; predicting the constant is
at the noise floor. The threshold re-freeze is a formality, not work.

### 31.2 Standoff does NOT cancel in the commit-relative frame

| standoff | n | \|correction\| | fist at rest, commit-relative |
|---|---|---|---|
| near | 3 | 77.9 mm | [−349, 514, 28] |
| nominal (A–E) | 53 | 144.3 mm | [−331, 633, 54] |
| far | 4 | 211.4 mm | [−348, 744, 29] |

A 231 mm stance shift changes the required correction by **141.5 mm**, against within-level scatter of
only 24.7–37.0 mm. **Standoff is the largest single driver of correction variation in the corpus** —
larger than the block-B grid (41 mm). Using A–E as a third level the dependence is **linear**: a fit
through near and far predicts nominal at 139.1 mm against an actual 141.6 mm (2.5 mm deviation). That
is the nonlinearity check §30.8 said two levels could not support.

**Mechanism, and why it is informative rather than a failure.** The commit-relative frame cancels
standoff **only if commit is derived from the observed fist**, which is what the architecture specifies
(`commit = fist at presentation − d · unit vector`). D1 used a **fixed preset**, so a person standing
further back leaves their fist further from a commit pose that did not move. **This is a 141 mm,
measured argument for implementing fist-derived commit in D2** — not a preference.

It does not break the current model, because standoff enters through the input (the fist-relative
vector shifts 514 → 633 → 744 mm). But the map must be *trained* across standoffs to cover it, and D1
has 3 near / 4 far against 53 nominal — thin coverage on the corpus's dominant axis. **Stratify
standoff deliberately in D2.** Facing/yaw cancellation stays untested (block F was standoff-only).

### 31.3 The model comparison

Input = observed fist relative to commit (+ velocity); output = EE displacement from commit.
Reference built with `correspondence_gmr_reference` (instantaneous correspondences, no phase).

| model | RMSE | endpoint | synchrony | shape r |
|---|---|---|---|---|
| `hold` — park at commit | 34.3 mm | 34.3 mm | — | — |
| `const` — mean displacement, input ignored | 32.4 | 130.6 | 4133 ms | 0.000 |
| `sched` — **DMP-alone**: trigger at a learned separation threshold, then a fixed-duration mean profile | 29.3 | 50.5 | 83 ms | 0.558 |
| `dist` — distance-keyed lookup, mean displacement vs separation | 15.3 | 41.2 | 191 ms | 0.965 |
| **`kmp` `[sep,vel]`** | **11.3** | **29.9** | **83 ms** | **0.976** |
| `kmp` `[sep]` only | 12.6 | 40.1 | 199 ms | 0.976 |
| `kmp` `[sep,vel]`, 242 ms instrumental lag removed | 15.6 | **24.0** | **70 ms** | 0.969 |

**The KMP beats DMP-alone on every metric** — 61 % lower RMSE, 41 % lower endpoint, shape 0.98 vs 0.56.
`frac_err` = 0.349, i.e. the model closes ~65 % of the commit-and-hold error.

**The §30.8 pre-registered prediction FAILED in both directions.** It predicted a *tie* on endpoint and
a *win* on synchrony and shape. Realized: the KMP **won** the endpoint outright, and against the
strongest baseline it **tied** on shape. Recorded as a failed prediction, not retro-fitted.

**The real competitor is `dist`, not the DMP, and this is where the finding is.** A 1-D lookup on
separation reaches 15.3 mm and shape 0.965 with no learning at all. So:

- **Separation alone buys the spatial path** — most of the gain over commit-and-hold (34.3 → 15.3) is
  available from a table.
- **Velocity buys the TIMING, and a learned map is required to use it.** The `[sep]`-only KMP has
  synchrony 199 ms, indistinguishable from the lookup's 191 ms. Adding velocity gives **83 ms**, a
  57 % improvement the lookup cannot represent at any resolution.

**What the 11.3 mm is averaging over — quote it with this decomposition.** The segment is ~79 %
pre-approach hold, where the true displacement is ~0 and predicting ~0 is nearly free. Splitting the
same LOO evaluation by window (`notes/d1/D1_1_kmp_windows.json`):

| window | KMP error | commit-and-hold | `frac_err` |
|---|---|---|---|
| whole segment | 11.3 mm | 34.3 mm | 0.33 |
| hold only (79 % of frames) | 3.4 mm | 3.9 mm | **0.85** |
| **approach only** | **22.9 mm** | **72.7 mm** | **0.32** |
| at contact | 29.9 mm | — | — |

Two things follow. **During the hold the model adds almost nothing (frac_err 0.85)** — correctly, since
the right answer there is ~zero and commit-and-hold already predicts exactly that; the hold is not where
the contribution lives. **The real trajectory number is 22.9 mm over the approach**, a 68 % reduction on
the 72.7 mm the same window costs a robot that stays parked. **`frac_err` is immune to the dilution**
(0.32 on the approach vs 0.33 whole-segment, because the hold cancels from numerator and denominator),
which is why it, the 29.9 mm contact error and the 83 ms synchrony are the three numbers to quote —
**not the whole-segment 11.3 mm**, which flatters the model by averaging in a long window where there
is nothing to predict.

**This supersedes §28.1's and §30.7's reading of the velocity channel.** Both concluded velocity added
~1 % — measured by *linear* regression, which cannot exploit it. The kernel can. Velocity's
contribution is specifically synchrony and endpoint, not trajectory RMSE.

**Lag correction** improves the endpoint (29.9 → 24.0 mm) and `frac_err` (0.349 → 0.327). Note `sched`
**collapses** under lag correction (29.3 → 52.0 mm RMSE, 83 → 354 ms synchrony) while `dist` and the
KMP hold — a fixed schedule cannot follow a target whose timing has moved, which is the same weakness
in a second guise.

**Block-E holdout — CORRECTED 2026-08-04 (Tier 0.5; see §36.3).** *As originally written:* "trained on
A/B/C/D/F with hesitations never seen, RMSE on E is **15.1 mm** against an 11.3 mm pooled reference — a
34 % degradation but far inside the 34.3 mm floor. The map handles input structure it was not shown."

**That reading was wrong twice over and is withdrawn.**

1. *It was scored on the diluted whole-segment window.* Re-scored on the approach window (§36.3):
   **32.0 mm against a 24.1 mm reference**, `frac_err` **0.488 vs 0.341**, and synchrony **175 ms vs
   83 ms**. The degradation is substantially larger than 15.1/11.3 implied, and synchrony *more than
   doubles* — the model does not synchronise on hesitation takes at all.
2. *It is a passed negative control, not a capability.* The EE **does not respond to hesitations at
   all** — ~0.10 m/s through the entire hold while the fist moves at 0.4–1.3 m/s (§30, and the
   "sharpest negative result" paragraph above already says so). The operator never demonstrated
   hold/go, so a low error on the E holdout means the output is **insensitive in the region the input
   excursion probes**. Insensitivity is not generalization.

**What it does show, and the only claim it supports:** the map **extrapolated safely** at
`[sep ≈ 350 mm, speed ≈ 0]`, which is off-support in the velocity channel. Stated generally —
**velocity buys phase alignment on monotonic approaches, not responsiveness to interruption.** Whether
hold/go is learnable at all is **untested**, and becomes testable only once D2 instructs the operator to
demonstrate a differentiated hold/go (§33).

### 31.4 A comparator-design error, recorded

The first run used a `sched` baseline that interpolated the training-mean profile onto **the test
take's own duration**, handing it the contact time and producing an unbeatable 33 ms synchrony; and a
`geom` baseline (α·separation) whose shape correlation was **−0.92**, because the fist-to-commit
distance *shrinks* while the EE displacement *grows*. Both were oracle-leaking or sign-inverted, and
on that run the KMP appeared to *lose* synchrony and shape. Fixed: `sched` now fires on a learned
separation threshold and runs a fixed absolute duration, and `geom` was replaced by the distance-keyed
lookup. **Standing rule: a timing baseline must never be indexed on the test episode's own duration** —
that is the temporal form of the leakage the project already guards against spatially.

### 31.5 What this licenses

**Licensed:** on this subject, a KMP over `[separation, closing speed]` in commit-relative coordinates
reproduces the robot's move to an online-determined meeting point — sitting at commit while the fist is
far (demonstrated displacement 9 mm at 650 mm separation), then moving smoothly to meet it (105 mm at
100 mm separation) — with **23.0 mm held-out error over the approach window** and **27.2 mm at
contact**, beating both a fixed schedule and a distance lookup. **No discrete trigger is needed; the go
behaviour emerges from the map.** That is the interaction property the capture was for.

> **Numbers updated 2026-08-04.** This paragraph originally read "11.3 mm held-out trajectory error and
> 30 mm at contact". The 11.3 mm is the **whole-segment** figure, 83 % of which is pre-approach hold
> where the right answer is ~0 — §31.3 already retired it as a headline and this sentence had not
> caught up. The figures above are the approach-window equivalents with the **stall repair applied**
> (§34.3, which the published model never actually called). Canonical set: **67 ms synchrony, 23.0 mm
> approach, `frac_err` 0.311, 27.2 mm at contact** (§36.2).

**NOT licensed:** cross-user transfer (n=1, and the ~0.5 accommodation split may be personal);
deployment tolerability (positional task tolerance still unmeasured, so 27 mm has no grounded
pass/fail); anything about standoff beyond a linear dependence over 621–822 mm; facing/yaw
cancellation; **any hold/go or interruption-response claim** (§31.3 corrected, §36.3). Every number
carries the 1.378 mm registration term. **The 242 ms instrumental lag is carried, not corrected** — the
lag-corrected variant is a re-timed dataset whose apparent endpoint gain was an artefact of a clamped
tail (§36.1), so it is not an improvement and is not quoted as one. **And the synchrony margin is
conditional on high-rate sensing:** it inverts to −27 ms under a 26 Hz / 50 ms tracker (§34.4).

## 32. SETTLED SCOPE (2026-07-31) — the KMP owns the post-commit dynamic segment, and that is the deliverable

*Plan-level decision, taken on the §30–§31 evidence. It narrows the KMP's remit deliberately and
should be read as the current definition of what this component is for.*

### 32.1 The decision

**The KMP encodes the dynamic post-commit motion into contact — nothing more.** The DMP delivers the
robot to a commit pose; from there the KMP produces the robot's motion to meet the observed fist at an
online-determined contact point. Contact ends the segment; F/T and the DMP own the retreat.

**The justification is fluidity, not accuracy.** The claim being made is that this segment is what
makes the interaction feel like a real fist bump rather than a robot executing a plan while a person
happens to be nearby. That is a legitimate and narrow objective, and it is what the evidence supports.

**Explicitly OUT of scope, and dropped as goals rather than deferred:**

- **Spatial adjustment / correction-space coverage.** §30.5's gates 1, 4 and 4b fail and are not being
  chased. The correction envelope is narrow (41 mm variation, 26° × 17°) and that is accepted.
  *Confirmed independently 2026-08-04 (§37):* holding out the entire 23-take commit-displacement grid
  costs **−2.6 mm** against a volume-matched control, i.e. nothing — that grid is inside the map's
  support and buys no generalization. Dropping it as a goal was correct, and D2 is right to fold it in
  as a crossed factor rather than spend 24 takes on it.
- **Anticipation.** The CA cannot know where the OA is going before the arm is raised, and does not
  try to. The early approach is a cue to begin, not a prediction target. This is also the more
  faithful account of the human interaction.
- **A trigger model.** §30.7 found the launch trigger keyed to nothing measured (separation is the
  tightest candidate at ±32 %). **This stopped mattering** once §31.3 showed the go behaviour emerges
  continuously from the map — demonstrated displacement is 9 mm at 650 mm separation and 105 mm at
  100 mm, so *no discrete trigger is needed at all*.
- **Timing control.** Gate 5 fails at 271 ms and block E shows no hold/go differentiation. What the
  model does deliver is **arrival synchrony**, which is a weaker and different claim (§32.2).
  *Sharpened 2026-08-04:* the block-E holdout re-scored on the approach window gives **175 ms
  synchrony** against an 83 ms reference (§36.3) — the model does not synchronise on hesitation takes
  at all, which is the positive confirmation that hold/go is out of scope rather than merely unproven.
  Hold/go becomes testable only once D2 demonstrates it deliberately.

### 32.2 What the evidence actually supports, stated at the strength it will bear

1. **Mutual convergence is real and measured** (§30.6): displacing the commit pose is absorbed ~50/50
   by the two parties, at r ≈ 0.9 in all three axes. The controlled side is genuinely co-adapting —
   the first corpus in this project of which that is true (§23 established the opposite for track C).
   **QUALIFIED 2026-08-04 (Tier 1.4, §42): the split is a median with per-take sd 0.430 and it varies
   with displacement magnitude (0.197 at 40 mm vs 0.556 at 90 mm). The convergence is real; "the
   split" as a constant is not.**
2. **The learned map beats both non-learned alternatives** (§31.3, figures refreshed §36.2): **23.0 mm
   held-out RMSE over the approach window**, **27.2 mm at contact**, `frac_err` **0.311** and **67 ms
   synchrony**, against 69.5 mm approach / 50.5 mm contact for DMP-alone and 33.8 mm / 41.2 mm for a
   distance-keyed lookup. *(The whole-segment 11.3 mm quoted elsewhere is diluted by the 83 % hold and
   is not the headline — see §31.3. The 22.9/29.9/0.32 previously quoted here are the same quantities
   **before** the stall repair, which the published model never actually applied; §34.3 prices it and
   it is strictly better.)*
3. **The decomposition is the finding, not the win.** Separation buys the spatial path — a lookup
   table with no learning reaches 15.3 mm and shape r 0.965. **Velocity buys the arrival timing and
   requires a learned map:** `[sep]`-only synchrony is 199 ms, indistinguishable from the lookup's
   191 ms; with velocity it is **83 ms**. A schedule or a table cannot represent that at any
   resolution. **This is the specific, defensible reason the KMP earns its place in this seam**, and
   it maps directly onto the fluidity objective.
4. ~~**It survives structure it never saw** (§31.3, block-E holdout): 15.1 mm on hesitation takes
   excluded from training, against an 11.3 mm reference.~~ **WITHDRAWN 2026-08-04 (Tier 0.5).** Block E
   is a **passed negative control, not a capability**: the EE never differentiates hold from go, so the
   output is insensitive in the region the input excursion probes. Re-scored on the approach window it
   degrades to 32.0 mm / `frac_err` 0.488 / **175 ms synchrony** against 24.1 / 0.341 / 83. See §31.3
   (corrected) and §36.3. **The supported claim is narrower: the map extrapolates safely at
   `[sep ≈ 350 mm, speed ≈ 0]`, off-support in the velocity channel.**
5. **It degrades predictably and flags it** (§37, added 2026-08-04) — the replacement for item 4, and a
   stronger claim because it was earned against a volume-matched control. On the bearing holdout the
   predicted eq.26 covariance rises **8123×** while error rises ~2×, and error tracks
   distance-to-support monotonically across all three block probes. **The model degrades and says so**,
   which is the architecture's actual generalization claim.

### 32.3 The honest ceiling

**n = 1 subject, leave-one-TAKE-out.** This is within-subject generalization. The accuracy figures and
the ~0.5 accommodation split may both be properties of this person; whether either transfers is the
open question and the reason D2 recruits across `functional_reach_mean`. **Do not write this up as a
cross-user result** — the §19–§20 lesson about beating a baseline on a low-variance interaction applies
here with more force, not less, at n = 1.

**Positional task tolerance remains unmeasured**, so 27.2 mm at contact has no grounded pass/fail. It
sits alongside track C's 21–57 mm band and below the ~52 mm fixture contact floor, which is
*suggestive of adequacy* and nothing more.

**Added 2026-08-04 — a second ceiling that is not about subject count.** §37 shows the map is on a
**thin tube**: holding out the one block carrying bearing diversity costs **+29.4 mm at contact** over a
volume-matched control. So even *within* this subject, the result is "works on this person's habitual
approach path", and the bearing axis is priced. Recruiting more subjects without also widening the
approach grid would buy a cross-user claim on a one-dimensional input manifold — §33's crossed bearing
× speed grid is not optional garnish, it is what makes the subject axis interpretable.

Uncorrected numbers carry the **242 ms instrumental lag**; every number carries the **1.378 mm
registration** term; and D1's commit is a **fixed preset**, so standoff does not cancel in the
commit-relative frame (§31.2) — a 141 mm effect and the largest single driver of correction variance
in the corpus.

### 32.4 What this scope decision changes for D2

The narrowed scope makes the next capture's requirements sharper, not looser:

1. **Fist-derived commit pose**, per the architecture spec — §31.2 prices the preset at 141 mm of
   uncancelled standoff dependence.
2. **Stratify standoff deliberately.** It is the dominant variance axis and D1 sampled it 3 / 53 / 4.
3. **Recruit across arm length** — 8–10 subjects at ~50 takes. This is now the *only* thing between
   the current result and a transferable claim, which makes it the top priority.
4. **Record per-cell labels in-bag.** Block E's hesitation timing is already lost.
5. **Add an F/T stream** so gate 9 becomes scoreable, and a re-don repeat so donning becomes an error
   bar rather than an assumption.
6. **Retire as gates, keeping only as diagnostics:** correction variation and direction span (1, 4,
   4b) — out of scope per §32.1; gate 2 — not applicable to CA-led (§30.5); orientation thresholds —
   the bolted prop leaves 1.5° at contact, so there is nothing to gate (§31.1).
7. **Keep as binding:** occlusion, dropout and timing continuity, registration residual, hunting
   rate, contact agreement once F/T exists — and **arrival synchrony as the primary model metric**,
   since §32.2 makes it the quantity the contribution rests on.

### 32.5 Standing methodological lessons from this session

Three analysis errors and one comparator error were caught by re-checking rather than by results
looking wrong; all are recorded in §30.9 and §31.4. The generalizable forms:

- **State the frame of every quantity before regressing two of them against each other.** The input
  side is Vicon, the output side is robot FK, and the commit frame is rotated from the base frame.
- **Draw null controls from the window the statistic lives in.** A take is 79 % pre-approach hold; a
  whole-take null makes everything look stable.
- **Never index a timing baseline on the test episode's own duration.** That is the temporal form of
  the tautology this project already guards against spatially, and it made a trivial schedule appear
  to beat a learned model on the one metric that mattered.
- **When a trivial baseline wins one metric and loses the rest, suspect the baseline.**

## 33. D2 recording structure — the block design predates the settled scope and must be inverted (2026-07-31)

*The D1 block structure (§29, §30.1) was designed for an OA-led **present-then-adjust** protocol whose
object of study was spatial correction. §32 narrowed the KMP to the **post-commit dynamic motion into
contact**, whose input is `[separation vector, closing speed]`. The recording structure was never
designed against that input, and the coverage measurement below shows the cost.*

### 33.1 The measurement: D1's input space is a thin tube

The KMP's input is the observed fist expressed relative to commit. Measured at matched separation
shells across all 60 takes:

| separation shell | n | azimuth sd | elevation sd |
|---|---|---|---|
| 500 mm | 60 | 6.6° | 6.4° |
| 400 mm | 60 | 8.3° | 6.7° |
| 300 mm | 60 | 12.3° | 6.6° |
| 200 mm | 54 | 12.0° | 5.9° |

Approach direction (fist travel, onset→contact) sits a median **2.6°** from the pooled mean, p90
**12.4°**, max **21.8°**. **Every take traverses essentially the same path**, so the training set is a
near-1-D curve inside a 3-D (6-D with velocity) input space.

**This is the track-A invariant-7 exposure, exactly.** A Gaussian kernel outside its training support
extrapolates **smoothly, not correctly**. A deployment approach from a different bearing or height is an
off-support query that returns a plausible-looking and wrong motion — and nothing in the D1 numbers
would have predicted it, because D1 never leaves the tube.

**Direction diversity is carried almost entirely by ONE nine-take block.** Median deviation from the
mean approach direction, per block: A 1.6° · B 2.9° · **C 17.0°** · D 1.7° · E 1.9° · F 2.5°. Block C
(start-location variation) is the only real source of approach-path coverage in the corpus.

Closing-speed coverage is similarly narrow: median 1.36 m/s, p10 0.91, p90 1.80 — and only **6 takes**
carry a deliberate tempo label (3 slow, 3 fast), with 45 of 60 takes unlabelled for tempo at all.
*(One block-F take reads 19 m/s; that is an uncorrected mocap-stall artifact, not data — see §30.5.)*

### 33.2 The priority inversion

Take allocation was set by the old scope and is now close to backwards:

| block | D1 takes | targets | under §32 | D2 |
|---|---|---|---|---|
| B — commit-displacement grid | **24** | spatial correction | **out of scope** | shrink to a handful, diagnostic only — §37 measures the whole grid as **free** (−2.6 mm held out) |
| C — start location / approach path | 9 | approach bearing | **core input axis** | **becomes the largest block** — §37 prices it as **the** expensive axis (+29.4 mm at contact held out) |
| D — tempo | 6 | closing speed | **core — velocity buys the timing** | grow substantially, label every take |
| E — hesitations | 7 | hold/go | ~~generalization stressor~~ **passed negative control** | keep, but **only useful once the operator demonstrates a differentiated hold/go** — see below |
| F — standoff | 7 | stance | **dominant variance axis (141 mm)** | grow and stratify |
| A — no adjustment | 9 | zero reference | still needed | keep small |

> **Block-E row corrected 2026-08-04 (Tier 0.5).** It previously read *"keep; the map survived it
> (15.1 mm)"*. The map did not survive it in any meaningful sense — the EE never differentiates hold
> from go, and re-scored on the approach window block E gives **175 ms synchrony against an 83 ms
> reference** (§31.3 corrected, §36.3). Keeping the block as recorded would reproduce an uninformative
> negative control at D2 scale. **The protocol change is the point, not the block count:** instruct the
> operator to stop when the fist stops. That converts block E from the least informative cell in the
> session into the sharpest available test of the velocity channel, which is the one thing the learned
> component uniquely buys.

The justification is direct: **velocity is what the learned component uniquely buys** (§31.3, synchrony
199 → 83 ms), and it was sampled with 6 labelled takes; **approach direction is the axis the map is
queried on**, and it was sampled with 9.

### 33.3 What D2 should stratify instead

**Replace the commit-displacement grid with an approach grid.** The cells should span the *input*, not
the correction:

1. **Approach bearing** — deliberately spread to roughly **±45°** in azimuth, against D1's ±12°. Drive
   it with per-take start positions or a called approach lane; left free, participants return to one
   habitual path (D1's 2.6° median is that failure already realized).
2. **Approach elevation** — the thinnest axis in D1 (sd ≈ 6°). Vary the height the fist comes in at,
   not only where it ends.
3. **Closing speed** — labelled per take, spanning at least the 0.7–1.8 m/s range D1 touched, and
   crossed against bearing rather than run as its own block.
4. **Standoff** — stratified, per §31.2; it is the largest single driver of correction variance and D1
   sampled it 3 / 53 / 4.

**Cross the cells; do not run them as sequential blocks.** D1 ran A→F contiguously, confounding block
with time-in-session (§30.1). A bearing × speed grid with repeats, interleaved, fixes both problems at
once.

**This is the Qian capture design, which this project already endorsed** (`CLAUDE.md`, hierarchical-KMP
section: *take the capture design, not the model*). That paper trains on 8 spatial subregions × 5
trajectories with leave-one-out over all 40 — **stratified subregions with deliberate repeats**, and
explicitly against a freely self-selected meeting point. D1's block C is a 9-take version of it; D2
should make it the backbone. Reps per cell feed the eq.26 covariance; variety across cells feeds
coverage; both are needed, and repeats of an identical motion buy neither.

### 33.4 Consequence for how D2 is evaluated

With genuine approach diversity, the **distance-to-support shape test** becomes meaningful for the first
time on track D: parameterize each held-out query's error by its distance to the nearest training demo
and check for a smooth curve rather than an identity cliff. On D1 that test is vacuous — every query is
in the same tube, so there is no off-support region to probe. Together with recruitment across arm
length (§32.4), this is what converts the §31 result from "works on one person's habitual approach" into
a claim about the map.

# Phase 8 — Tier-0 offline work orders on D1 (added 2026-08-04)

*Plan: `notes/TIER0_D1_PLAN.md`. These are the offline items owed on the D1 corpus before any D2
design is frozen. Items 0.2 and 0.3 ran first at Eric's direction (0.1 was to run first in the plan;
both are scored on synchrony and approach-window metrics, which do not depend on 0.1's resolution, so
the reorder costs nothing). Same corpus, same 60 takes, leave-one-TAKE-out, **n = 1 subject,
within-subject generalization only**. Every number carries the 1.378 mm registration term and the
242 ms instrumental lag; no lag correction is applied anywhere in this phase.*

## 34. The 83 ms synchrony is not a repair artefact — and a shared scorer now exists (Tier 0.1/0.2)

*`experiments/d1_stall_pricing.py` → `notes/d1/D1_1_stall_pricing.json`. Thresholds frozen into the
JSON before any fitting. `eval/d1_metrics.py` is new and shared with §35.*

### 34.1 Two defects found while building, both in the record's favour to know

**`d1_kmp.py` never called the stall repair.** It *imports* `stall_aware_velocity` and then uses
`np.gradient(sep, axis=1) * 50` — an unnormalised **per-sample delta**, not a dt-normalised velocity.
So the published 83 ms was produced with the **unrepaired** derivative. (The "repair is mandatory" rule
in §30.7 and open item 12 is about the *lag estimate*, which it genuinely did fix — it was never about
this model. The two were being conflated.) This inverts the Tier-0.2 question from "does the repair
prop the number up" into "is the number an artefact of an unrepaired channel, and does it survive
repair" — a sharper test, and the sweep below spans both directions.

**`TAU` is not a repair parameter.** It is the velocity *input scale* in `input_ablation_posvel`. The
repair's actual settings are the dt-acceptance window `DT_GOOD` and the smoothing width, and those are
what was swept. Velocity scale was held fixed at 0.208 s across every arm so the sweep isolates the
estimator.

**The approach-window numbers were not reproducible.** `notes/d1/D1_1_kmp_windows.json` — the source of
the 22.9 mm §32.2 promotes to headline — had no generating script in the repo. `eval/d1_metrics.py` now
carries the frozen window definition (approach onset = first frame where the *true* displacement exceeds
10 mm, reusing the threshold `d1_kmp` already uses to locate the launch, so the hold/approach split and
the `sched` trigger cannot drift apart). Realized `frac_hold`: median **0.828**, range 0.224–0.950.

### 34.2 Stall statistics, confirmed on the loaded corpus

Max intra-take `dt` **84.5 ms**; **60/60 takes stall**; 0.512 % of frames exceed 20 ms; **34/60 takes**
give naive derivatives above a physically impossible 5 m/s, max **235 m/s**. Labelled fraction 1.0 is
not dropout-free — the standing form of this remains correct.

### 34.3 The gate PASSES, and the repair improves the number rather than creating it

Frozen gate G1: the `[sep]` → `[sep,vel]` synchrony gain must stay ≥ 60 ms (half the published 116 ms
gain) under every repair setting and on the mild-stall subset, control held at the same sensing
condition.

| estimator | sync ms | approach mm | frac_err | pos@contact | gain vs `[sep]` |
|---|---|---|---|---|---|
| `[sep]` no velocity | 199 | 26.7 | 0.341 | 40.1 | — |
| as-run (per-sample δ, ×50) | **83** | 24.1 | 0.341 | **29.9** | +117 ms |
| naive m/s, unrepaired | 92 | 25.1 | 0.355 | 29.5 | +108 ms |
| repair-strict (3,6) ms | 67 | 22.1 | 0.308 | 28.2 | +133 ms |
| repair-default (2,8) ms | 67 | 23.0 | 0.311 | 27.2 | +133 ms |
| repair-loose (1,20) ms | 66 | 22.6 | 0.316 | 27.4 | +133 ms |
| repair, no smoothing | 83 | 24.1 | 0.326 | 29.0 | +116 ms |
| repair, boxcar 11 | **50** | 22.8 | 0.314 | **24.1** | +149 ms |

**Every arm passes, by a factor of ~2.** The as-run row reproduces §31.3 exactly (83 ms / 29.9 mm /
11.3 mm whole-segment), which validates the re-implementation. Two readings:

1. **The synchrony margin is a property of the velocity channel, not of the repair.** It survives the
   unrepaired derivative in both forms, and *every* repair setting makes it better, not worse.
2. **The repair is worth applying and `d1_kmp` should adopt it** — 83 → 67 ms and 29.9 → 27.2 mm at
   contact for free, and 50 ms / 24.1 mm with heavier smoothing. The published numbers are the *worst*
   of the family. Smoothing width matters more than the dt window, which is nearly inert (67/67/66).

**Mild-stall subset (cleanest tertile, n = 20, max dt 39.6–54.4 ms vs 84.5 worst).** The only condition
where the naive derivative is admissible, and therefore the cleanest read on whether the repair
manufactures the signal: `[sep]` 200 ms, naive **96 ms**, repaired **96 ms** — *identical*. The repair
does not create the gain; on clean data it does nothing, which is what a correct repair should do.

**DECISION GATE RESOLVED: the KMP's synchrony justification stands.** §32.2 item 3 does not narrow. The
83 ms is, if anything, conservative.

### 34.4 The one place velocity does NOT survive — and it is the deployment question

Frozen G2: the degraded condition is reported as a magnitude, not pass/fail. Honest simulation —
26 Hz ZOH + 50 ms transport delay, **both** separation and velocity re-derived from the degraded
stream (never by decimating a clean derivative).

| 26 Hz / 50 ms | sync ms | approach mm | frac_err | pos@contact | shape r |
|---|---|---|---|---|---|
| `[sep]` | **142** | 25.4 | 0.335 | 36.6 | 0.979 |
| `[sep,vel]` repaired | 169 | 34.0 | 0.440 | 46.6 | 0.941 |

**The velocity advantage inverts: −27 ms, against +133 ms clean.** Adding velocity to a degraded stream
makes every metric worse. So the 83/67 ms margin is **conditional on high-rate sensing**, and the
standing rule it was thought to violate (*derive separation and closing speed from the same stream*)
turns out to bind in the opposite direction from the one assumed: on D1 the shared-stream requirement is
satisfied and the channel is fine; it is the *rate* that the margin depends on.

This makes one open question load-bearing that was previously parked. The OA is captured by Vicon at
240 Hz and the RGB-D route for the OA is retired, so **D1's operating point is not in question** — but
"whether the *deployed* system is also Vicon" was recorded as an open question to settle before
deployment rather than before scoring D1. It is now the question the **entire synchrony contribution
rests on**: at 26 Hz the KMP's unique margin over the `dist` lookup disappears.

*Caveat, stated rather than buried:* under degradation `[sep]`-alone synchrony **improves** (199 → 142
ms), which is not intuitive. The plausible mechanism is that a 50 ms input delay partially compensates
the demonstrated 242 ms operator lag, so a late-firing prediction matches a lagged demonstration better.
That entangles this condition with the lag question Tier 0.1 owns, and it means the degraded row should
be read as a **direction with a known confound**, not a calibrated deployment estimate.

### 34.5 What §34 does not license

n = 1 subject, leave-one-take-out. The gate result says the repair is not propping up the number on
*this* corpus; it says nothing about whether the synchrony margin transfers across bodies. The degraded
condition is a bound computed by simulation on 240 Hz data, not a measurement of any tracker.

## 35. The owed 3-way input-frame test: the frame buys SPACE, velocity buys TIME **at 240 Hz** (Tier 0.3)

> **NARROWED 2026-08-04 (Tier 1.1; see §40).** "Velocity buys time" is a **240 Hz** statement. At
> 26 Hz / 50 ms the velocity advantage inverts (−27.5 ms against +132.8 ms clean) and the KMP's synchrony
> margin over the unlearned lookup collapses from **−124 ms to −7 ms**, with approach RMSE flipping to
> +0.5 mm. The frame's spatial contribution below is unaffected. **The input spec is rate-conditional:**
> `[sep, closing speed]` at Vicon rate, `[sep]` at tracker rate.

*`experiments/d1_frame_ablation.py` → `notes/d1/D1_1_frame_ablation.json`. The test mandated twice and
never run. Output held **commit-relative in every arm**, so only the input frame varies.*

### 35.1 Why it had to run, and a prerequisite that had to be built

§31 adopted commit-relative *input* without ever comparing it against the body-anchored control, and the
track-C result that motivated it (§25) came from a **world-pinned** commit pose whose input-side reading
was **withdrawn as confounded** — the clean test there, with output held commit-relative, *reversed* it
(input-only +14.9 mm, i.e. it hurt). So the current D1 input spec rested on a withdrawn finding plus an
unrun test.

**The loader could not support the control.** `dataset_d1.load_d1` surfaced only `Observed_Hand`;
`Hat_Observed` and `Observed_Torso` were in the bag and never extracted. Added additively — `demos12`
and every existing consumer are untouched.

**A frame trap that would have silently produced nonsense.** `interaction_origin` floor-projects and
takes yaw about **global +Z**, which is only meaningful where +Z is up — the **Vicon** frame. D1's model
frame is `lbr_link_0`, where the vertical is **+X** (Vicon +Z maps to base +X under the registration).
Constructing the origin from base-frame coordinates would have produced a "yaw" about a horizontal axis
and a "floor" plane through the robot. The origin is therefore built in Vicon coordinates and the output
side stays in base. Same class as the gate-3 axis permutation that went FAIL → PASS on the fix alone —
§32.5's *state the frame of every quantity* earning its place a second time.

### 35.2 A design error in the first run, corrected

The first run compared `K+v` against a **position-only** `T_head`, which confounds the frame with the
velocity channel — precisely what `velocity_sensing_ablation`'s T2 guard exists to prevent (*the control
must share the sensing condition*). Re-run as a clean **2 × 2, frame × velocity**. Recorded rather than
quietly fixed, because it is the same error the project has now made in three different guises.

### 35.3 The result

| arm | sync ms | approach mm | frac_err | pos@contact | shape r |
|---|---|---|---|---|---|
| `T_head` (interaction_origin) | 159 | 35.0 | 0.459 | 54.5 | 0.959 |
| `T_torso` | 167 | 35.7 | 0.464 | 55.9 | 0.953 |
| `K` (commit-relative) | 199 | **26.7** | **0.341** | **40.1** | 0.976 |
| `T_head+v` | **67** | 38.4 | 0.450 | 53.4 | 0.968 |
| `T_torso+v` | 83 | 36.3 | 0.469 | 55.7 | 0.965 |
| `K+v` | **67** | **23.0** | **0.311** | **27.2** | 0.982 |

**The two effects are orthogonal, and that is the finding.**

- **Velocity buys the timing, in either frame.** 159 → 67 ms body-anchored, 199 → 67 ms commit-relative.
  Both land on **exactly 67 ms**. The commit frame contributes **nothing** to synchrony.
- **The frame buys the space, in either velocity condition.** K improves the approach window by
  8–15 mm and pos@contact by **14.4 mm** (position-only) and **26.2 mm** (with velocity), and it is the
  only thing that moves `frac_err` (0.459 → 0.341 → 0.311).
- **Position-only, the body-anchored frame is BETTER on timing** (159 vs 199 ms). The commit frame
  actively costs 41 ms of synchrony until velocity is supplied.

**This corrects a conflation in §31/§32.** §32.2 item 3 credits velocity with the arrival timing — that
survives intact and is now measured in two frames. But the commit-relative *input* frame has been
carrying implicit credit for the timing result it does not earn; its contribution is **spatial**.

### 35.4 The frozen verdict keyed on the wrong metric — reported as frozen

F1 required K to beat the better body-anchored arm by ≥ 10 ms synchrony and not regress > 5 mm at
contact. Realized: **position-only → "BODY-ANCHORED WINS ON TIMING"** (−41 ms, though K is 14.4 mm
better at contact); **with velocity → "TIE"** (+0 ms, K 26.2 mm better at contact).

The rule assumed the frame would compete on **timing**, so it cannot express "tie on synchrony, large
win on placement" — which is what actually happened. **Reported as frozen and not retro-fitted.** The
substantive reading is that the commit-relative input is **licensed on spatial grounds and is neutral on
the primary metric**, which is a different and better-supported claim than the one the spec was adopted
on. The lesson for D2's pre-registration: freeze a threshold per *mechanism*, not one threshold on the
primary metric for every arm.

### 35.5 Standoff split — a direction only

| arm | near (n=3) | nominal (n=53) | far (n=4) |
|---|---|---|---|
| `T_head` | 67 ms / 35.4 mm | 167 / 51.0 | 328 / 132.3 |
| `T_torso` | 117 / 28.8 | 166 / 54.1 | 240 / 103.6 |
| `K` | 216 / 27.8 | 190 / 38.7 | 175 / 88.9 |
| `T_head+v` | 44 / 44.2 | 67 / 53.2 | 191 / 102.9 |
| `K+v` | **51 / 31.8** | **66 / 24.9** | **116 / 54.1** |

Every arm degrades at far standoff — it is off-support for all of them, which is what §31.2's 3/53/4
sampling guarantees. `K+v` degrades **least** (54.1 mm vs 102.9–132.3 mm). Note this does **not**
contradict §31.2: that result is about the *correction magnitude* varying 141.5 mm with stance under a
**fixed preset** commit, which is a statement about coverage, not about which frame the map is posed in.
With n = 3 and n = 4 this is a direction, not a result.

### 35.6 What §35 settles for D2, and what it does not

**Settles:** the commit-relative input spec is **kept**, on spatial grounds, with the synchrony credit
reassigned to the velocity channel where it belongs. `T_torso` is **not** better than `T_head` on any
metric here (167 vs 159 ms, 55.9 vs 54.5 mm), so the CURRENT FOCUS resolution to derive D2's commit from
the head/torso floor-projection gains **no support from the input side** — its justification remains the
141.5 mm standoff-cancellation argument, which is about where the commit pose is *placed*, not about the
frame the map is posed in. Those are different claims and should stop being argued as one.

**Does not settle:** D1's commit is a **fixed preset**, so `K` here approximates the D2 geometry in
exactly the way §25's `K` approximated D1's. This is the closest available proxy, not the thing itself,
and the D2 commit-derivation choice should be confirmed against a corpus where commit actually moves
with the person.

## 36. The lag correction is not an improvement — the published gain was an edge artefact (Tier 0.1)

*`experiments/d1_kmp.py`, rewritten to score through `eval/d1_metrics.py` → `notes/d1/D1_1_kmp.json`.
The approach-window figures are now produced by a committed script for the first time.*

### 36.1 What the lag correction actually does

`shift_target` advances the **target** rows by 242 ms; training, prediction and truth all use the
shifted stream. So a lag-corrected row is **a different dataset, not a different scorer** — internally
consistent, but its absolute millimetres do not compare with the uncorrected rows, because
commit-and-hold itself moves 34.3 → 49.4 mm on the retimed target. `frac_err`, `shape_r` and the window
fractions are the quantities that compare. **The rows must not share a column**, and no longer do.

**The defect that mattered.** `mode="pad"` clamps the final 58 samples (242 ms) to the last EE pose,
manufacturing a constant plateau at the end of every take — and the original EE moves a median
**53.8 mm** over exactly that window. Endpoint error and synchrony are both measured inside that
plateau. Adding `mode="truncate"` (drop the tail instead of flattening it, costing 5.3 % of each take)
separates the artefact from the effect:

| condition | sync ms | approach mm | frac_err | pos@contact |
|---|---|---|---|---|
| `[sep,vel]` as-published, **no** correction | 83 | 24.1 | **0.341** | **29.9** |
| lag-corrected, `pad` (as published) | 70 | 29.7 | 0.320 | **24.0** |
| lag-corrected, `truncate` (honest) | 74 | 28.6 | **0.358** | **40.8** |

**The 29.9 → 24.0 mm endpoint gain does not survive.** Under truncation the endpoint is **40.8 mm**,
*worse* than uncorrected, and `frac_err` also degrades (0.358 vs 0.341). What survives is a modest
synchrony gain (83 → 74 ms), far smaller than the 83 → 70 ms headline implied.

**Consequence: stop quoting the lag-corrected numbers as an improvement.** §31.3's "lag correction
improves the endpoint (29.9 → 24.0 mm) and `frac_err`" is **withdrawn** — it measured a flattened
target. The correction remains interesting as a thought experiment about the capture modality, and
`truncate` is the variant to use, but it does not make the model better.

One further caution: in the `truncate` condition the distance-keyed lookup reaches **67 ms** synchrony
against the KMP's 74 ms, i.e. the KMP's margin over `dist` nearly vanishes on a retimed target. This is
a hypothetical re-timing rather than the data, so it does not touch the canonical result (67 vs 191 ms)
— but it is the second independent signal that the synchrony margin is fragile to timing manipulations,
alongside §34.4's sensing-rate finding.

### 36.2 The canonical number set

Frozen and emitted into the JSON: **`sync_ms`, `rmse_approach_mm`, `frac_err_approach`, `endpoint_mm`,
uncorrected, stall-repaired.** `frac_hold` is **0.828**, so the whole-segment column is dilution and is
labelled as such in the table itself.

| model | sync ms | approach mm | frac_err | pos@contact | shape r |
|---|---|---|---|---|---|
| `const` | 4133 | 70.6 | 0.889 | 130.6 | 0.000 |
| `sched` (DMP-alone) | 83 | 69.5 | 0.895 | 50.5 | 0.558 |
| `dist` (lookup) | 191 | 33.8 | 0.422 | 41.2 | 0.965 |
| `kmp [sep]` | 199 | 26.7 | 0.341 | 40.1 | 0.976 |
| `kmp [sep,vel]` as-published | 83 | 24.1 | 0.341 | 29.9 | 0.976 |
| **`kmp [sep,vel]` stall-repaired** | **67** | **23.0** | **0.311** | **27.2** | **0.982** |
| commit-and-hold null | — | 80.3 | 1.000 | — | — |

The stall-repaired row is the one to quote going forward (§34.3).

### 36.3 Block E, re-scored on the right window

The old whole-segment read (15.1 mm vs 11.3 mm, "the map handles input structure it was not shown") is
replaced. On the approach window: **32.0 mm vs a 24.1 mm reference, `frac_err` 0.488 vs 0.341, and
synchrony 175 ms vs 83 ms.** The degradation is substantially larger than the whole-segment number
suggested, and **synchrony more than doubles** — the model does not synchronise on hesitation takes at
all. This strengthens rather than softens the correction owed under Tier 0.5: block E is a **passed
negative control**, not a capability, and the script now prints that reading next to the numbers.

## 37. Block holdouts: ~~bearing is the expensive axis~~, and the covariance is honest (Tier 0.4)

> **TITLE CORRECTED 2026-08-04 (Tier 1.3; see §41).** The block-C penalty measured here is real and the
> magnitudes below stand. **Its attribution to *bearing* does not.** Block C turns out to be **three
> discrete start locations** (azimuths clustered `−33.8,−27.8,−22.0 | −2.3,−0.3,0.9 | 11.9,19.7,25.5`,
> largest gap 3.3× the median), and within block C the error slope against |azimuth| is **negative**
> (−0.186 mm/deg) while the pooled slope is **positive and ~zero** (+0.120 mm/deg, r +0.08) — the two
> disagree in sign, and |azimuth| is confounded with path length at r = −0.62. **Read every "bearing"
> below as "start location".** The consequence is a D2 design change: the grid must vary start location,
> not only called bearing.

*`experiments/d1_block_holdout.py` → `notes/d1/D1_1_block_holdout.json`. Input = `[sep, stall-repaired
closing speed]`, commit-relative.*

The pooled distance-to-support test is **vacuous on D1** (median support distance 0.007 under LOTO —
every query is a near-neighbour of every other), so the block structure is the only off-support
structure the corpus contains. Each probe is run against a **volume-matched control**: random holdouts
of the *same size* drawn from the whole corpus, so "block C is hard" is separated from "6 fewer training
takes is hard". Without that control the probe measures training volume and calls it generalization.

| probe | n | sync ms | approach mm | frac_err | pos@contact | median cov | support dist |
|---|---|---|---|---|---|---|---|
| LOTO reference | 60 | 67 | 23.0 | 0.311 | 27.2 | 6.05e−02 | 0.007 |
| **hold out C** (bearing) | 9 | 50 | **38.0** | 0.489 | **53.3** | **2.69e+02** | **0.137** |
| — volume-matched control | 9 | 67 | 20.6 | 0.301 | 23.9 | 3.31e−02 | 0.011 |
| **hold out F** (standoff) | 7 | 33 | **32.9** | 0.530 | **47.3** | 6.36e+00 | 0.046 |
| — volume-matched control | 7 | 67 | 21.5 | 0.247 | 34.4 | 4.54e−02 | 0.013 |
| **hold out B** (commit displacement) | 23 | 67 | 21.8 | 0.294 | 25.9 | 3.20e−01 | 0.035 |
| — volume-matched control | 23 | 67 | 24.4 | 0.294 | 25.0 | 3.72e−02 | 0.011 |

Excess over the volume-matched control — the block effect with training-set size removed:

| probe | Δ approach | Δ pos@contact | covariance ratio |
|---|---|---|---|
| C (bearing) | **+17.4 mm** | **+29.4 mm** | **8123×** |
| F (standoff) | +11.4 mm | +12.8 mm | 140× |
| B (commit displacement) | −2.6 mm | +0.9 mm | 8.6× |

**Three findings.**

1. **Approach bearing is by far the most expensive axis.** Holding out block C nearly *doubles*
   pos@contact (53.3 vs 23.9 mm at matched training volume) — and block C is the only bearing diversity
   in the corpus (17.0° median deviation vs 1.6–2.9° elsewhere). This is direct, measured support for
   §33's decision to make a **±45° bearing grid** the backbone of D2, and it upgrades that from a
   reasoned design choice to a priced one. The volume-matched control is what licenses the claim: random
   9-take holdouts cost nothing (20.6 mm, better than LOTO), so the loss is bearing, not data volume.
2. **The covariance is honest, and this is the D2 gate rehearsed successfully.** The predicted eq.26
   covariance rises by **8123×** on the bearing fold and **140×** on the standoff fold, while error
   rises only ~2×. The model degrades *and says so*. Support distance orders identically
   (0.137 > 0.046 > 0.035 > 0.011), so degradation is a **smooth function of distance-to-support** — the
   "smooth curve, not an identity cliff" shape the architecture predicts, demonstrated on track D for
   the first time.
3. **Commit displacement is interpolation, and costs nothing.** Block B holds out 23 takes and is −2.6
   mm *better* than its control. This independently confirms §32.1's decision to drop spatial-correction
   coverage as a goal: the ±40/±90 mm grid is inside the map's support and buys nothing. **D2 is right
   to fold it in as a crossed factor rather than spend 24 takes on it.**

**One metric behaved badly and it should be said.** Synchrony *improves* on the held-out blocks (50 ms
on C, 33 ms on F, vs 67 ms reference) while every other metric degrades. At the 60 Hz evaluation rate
33 ms is two frames, i.e. at the resolution floor, and a badly-scaled prediction can still cross 90 % of
its own final value at roughly the right moment. **Synchrony is not discriminating in the off-support
regime**, so it should not be read as "extrapolates with better timing". This matters because synchrony
is the metric §32.4 promotes to primary for D2: it is the right primary metric *in-support*, and it
needs a companion (`frac_err` and pos@contact) wherever off-support behaviour is being judged.

### 37.1 Scope

n = 1 subject. These probe input-space extrapolation **within one body**, not cross-user transfer.
Blocks ran contiguously A→F, so block is confounded with time-in-session; within-block blocking removed
only 7–28 % of variance in the launch-trigger analysis, so the confound is real but not dominant. Stated,
not corrected.

## 38. Multi-subject readiness, built now rather than retrofitted

*`eval/d1_folds.py`. No result of its own; recorded because it changes what the next corpus costs.*

D1 is n = 1, so every evaluation above is leave-one-take-out and the subject axis is degenerate. D2
recruits **8–10 subjects at ~50 takes across `functional_reach_mean`**, at which point the primary
evaluation becomes leave-one-**subject**-out and every number has to be re-read per subject. Two things
were built in advance so the D1 scripts run against a multi-subject corpus unchanged:

1. **Grouped folds.** `leave_one_group_out` holds out every take sharing a key, which enforces track-C
   invariant 9 (all of one subject's takes on the same side of the split) by construction. "Leave one
   subject out" and "leave one block out" are the same call with a different key — §37 already runs
   through it, so the D2 LOSO evaluation is a one-line change, not a rewrite.
2. **Subject-balanced aggregation.** `aggregate_by_subject` takes the median within each subject, then
   across subjects, so each body carries equal weight regardless of take count. Pooling takes lets a
   prolific subject dominate — the pooled-neighbour trap §23 caught on track C, where a pooled fit's
   neighbours are mostly same-subject and a pooled statistic mostly measures per-person means. `d1_kmp`
   already reports through it; at n = 1 it is a no-op.

`support_distance` is also provided, so the distance-to-support shape test is ready for the corpus that
can support it. On D1 it is reported precisely to show how degenerate it is (0.007 median under LOTO),
which is the honest way to record a test that cannot run yet.

**This is deliberately not a claim about cross-user transfer.** It is the machinery so that when the
data exists, the analysis is a data question and not simultaneously a code question — the same reasoning
that made the track-C loader a prerequisite for the D1 pilot rather than a task inside it.

---

# Phase 9 — Tier-1 offline work orders on D1 (added 2026-08-04)

*Plan: `notes/TIER1_D1_PLAN.md`. Tier 0 asked "are the D1 numbers real?"; Tier 1 asks **"are they the
right numbers, and do they survive the deployment condition?"** Same corpus, same 60 takes,
leave-one-TAKE-out, **n = 1 subject, within-subject generalization only**. Every number carries the
1.378 mm registration term and the 242 ms instrumental lag, and every arrival number additionally
carries the contact-surface dispersion floor established in §39. No lag correction is applied anywhere
in this phase.*

*One ordering correction was made to the plan of record and it mattered: CLAUDE.md lists 1.1 and 1.2 as
co-equal, but **1.1's verdict would have been read on the metric 1.2 retires**. 1.2 therefore ran first
as a construction, and 1.1 is scored through it. The four items produced **three results that change
the D2 design** and one that confirms it.*

*Two edits were made to existing code, both parity-gated. `experiments/dataset_d1.py` gained
`meta['contact_state']` (the contact frame itself, which the contact-exclusive cut removes) and
`meta['up_base']` (gravity-up in base — **≈ base +X, not +Z**); both are additive keys.
`experiments/d1_kmp.py` had its comparator constructions factored into `comparators()` so the degraded
table scores the same baselines rather than a drifting copy. **`notes/d1/D1_1_kmp.json` regenerates
bit-identical** (0 numeric diffs against the committed file, verified before and after the refactor) —
that gate is what licenses the edit.*

## 39. The arrival metric: scoring against the observed fist, and what it costs (Tier 1.2)

*`eval/d1_arrival.py` (metric, sibling of `eval/d1_metrics.py` — nothing there is modified) and
`experiments/d1_arrival.py` → `notes/d1/D1_1_arrival.json`. Construction, censoring rule and scope
conditions frozen in the module docstring before any re-scoring.*

**Why the legacy synchrony had to go.** It compares predicted to demonstrated EE at the time each
crosses 90 % of **its own** final displacement — self-referential, which is why §37 saw it *improve*
off-support (50 ms on C, 33 ms on F, against a 67 ms in-support reference) while every other metric
degraded. Its referent is also 242 ms late by construction.

**39.1 The contact surface is far better conditioned as a vector than as a scalar — and this is a
methodological finding, not bookkeeping.** The raw EE↔hand separation at contact spans **29–71 mm**
(median 52.0), which is what §30 recorded and what made the offset look like an unusable constant.
Expressed as the plan mandated — **the `Observed_Hand` origin as a vector in EE coordinates** — the
mean is `[47.4, −16.6, −6.9] mm` and the dispersion about it is **9.7 mm median, 18.7 p90, 24.9 max**.
**Most of the scalar spread is direction, not magnitude.** The 9.7 mm dispersion is the metric's noise
floor and is quoted beside every number it produces.

Consequence for `s₀`: resolved along the closing axis the standoff is only **−5.1 mm** (range −11.9 to
+2.6). The fixture offset is mostly *perpendicular* to closing, so projecting onto `û` removes most of
the 52 mm geometrically and `s₀` is a correction rather than the whole term. **That is a property of
this fixture, not a general one — recompute it per session**, and a static contact-pose check at the
head of each D2 session measures it directly instead of inferring it.

**39.2 The censoring is far heavier than the plan anticipated, and it changes which statistic is
primary.** `t*` is defined on **53/60** takes (contact-inclusive grid; six of the seven failures miss by
1.2–5.8 mm, inside the dispersion floor). But `t̂` — the predicted EE reaching the surface — is defined
on only **6–42 %** of takes depending on the model. The mechanism is structural: **`t*` sits at the very
end of the take, so any model that under-reaches is censored.** Medians of `Δt` are therefore drawn from
different subsets per model and **must not be compared across models**; only 2 takes arrive under
sched, dist and kmp simultaneously.

**The replacement, and it is better than what it replaces.** Two quantities are defined on every
scorable take and together *are* the residual the human's own loop has to close, decomposed:

* **`min g`** — the closest the predicted EE brings the gap to the contact surface (along-axis shortfall)
* **`perp`** — the lateral/vertical miss at `t*` (across-axis)

| model | `min g` mm | `perp` mm | never-arrives % | legacy sync ms | appr mm | pos@c mm |
|---|---|---|---|---|---|---|
| hold | 120.3 | 66.2 | 100.0 | 87 | 80.3 | 142.5 |
| const | 109.6 | 60.8 | 100.0 | 4133 | 70.6 | 130.6 |
| sched (DMP-alone) | 18.8 | 44.6 | 66.0 | 83 | 69.5 | 50.5 |
| dist (lookup) | 26.9 | 24.2 | 94.3 | 191 | 33.8 | 41.2 |
| kmp `[sep]` | 25.6 | 17.2 | 92.5 | 199 | 26.7 | 40.1 |
| **kmp `[sep,vel]`** | **5.9** | 21.8 | **58.5** | 67 | 23.0 | 27.2 |

The legacy columns reproduce §34's canonical set exactly (67 ms / 23.0 mm / 27.2 mm), so the new metric
is measured against a verified baseline rather than a re-fit.

**39.3 The pre-registered expectation was half right, and the half that failed is the interesting one.**
It was frozen that `Δt` would be *larger and less flattering* than the 67 ms synchrony. Instead `Δt`
turned out to be *largely undefined*, which is a harsher result than "larger" — the models mostly do not
reach the fist inside the recorded window. The *ordering* of the comparator set, however, **survives the
metric change**: kmp 5.9 < sched 18.8 < dist 26.9 on `min g`, the same order as 67 < 83 < 191 ms on
synchrony. So the self-referential metric was not producing a *wrong ranking* on-support; it was
producing an unverifiable one. **Both statements go in the record.**

**39.4 Velocity's contribution is re-characterised, and more physically.** `[sep]` → `[sep,vel]` moves
`min g` **25.6 → 5.9 mm** while `perp` moves **17.2 → 21.8 mm** (slightly worse). Under the legacy
metric velocity bought "phase alignment"; under the arrival metric it buys **actually closing the gap to
the fist**, at a small lateral cost. That is a stronger and more concrete claim than the one in §35, and
it is the form to use.

**Scope conditions, restated because they are easy to drop.** The recorded fist is partly a *response*
to the demonstrated EE (accommodation ~50/50, §42), so replaying it against a predicted EE assumes the
human would not have re-adapted — they would have. **This is an upper bound on the residual under a
frozen partner, not a simulation.** It also does not price the operator lag: contact is defined by the
two parties meeting and they did meet, so a model reproducing a lagged demonstration scores `Δt ≈ 0`.
The lag is visible in the closing-distance share instead (§42.4).

## 40. THE TIMING CLAIM IS CONDITIONAL ON VICON-RATE SENSING (Tier 1.1) ⚠ decision

*`experiments/d1_degraded_comparators.py` → `notes/d1/D1_1_degraded_comparators.json`. Both sensing
rates × the full comparator set × both metrics, in one table. Comparators imported from `d1_kmp`, not
copied. The lookup is **rebuilt from the degraded training separations**, never queried with a degraded
input against a clean table.*

**The hole this filled.** §34 reported the degraded condition for the KMP arms only and never scored the
actual competitor: the distance-keyed lookup had **never been run under degradation at all**.

**40.1 The lookup does not collapse. It is essentially rate-insensitive.**

| condition | model | sync ms | appr mm | pos@c mm | `min g` mm | `perp` mm |
|---|---|---|---|---|---|---|
| clean 240 Hz | dist | 191 | 33.8 | 41.2 | 26.9 | 24.2 |
| clean 240 Hz | kmp `[sep]` | 199 | 26.7 | 40.1 | 25.6 | 17.2 |
| clean 240 Hz | kmp `[sep,vel]` | **67** | **23.0** | **27.2** | **5.9** | 21.8 |
| deg 26 Hz/50 ms | dist | 177 | 33.5 | 40.3 | 20.0 | 22.0 |
| deg 26 Hz/50 ms | kmp `[sep]` | **142** | **25.4** | **36.6** | **18.5** | **13.7** |
| deg 26 Hz/50 ms | kmp `[sep,vel]` | 169 | 34.0 | 46.6 | 21.3 | 24.1 |

**Read the model-vs-model margins at the same sensing condition, never the levels across conditions** —
a 50 ms input delay partially cancels the 242 ms operator lag, which is why several degraded numbers
*improve*. Both models see the same shifted stream, so within-condition margins are immune to it.

| margin (KMP − dist) | clean | degraded |
|---|---|---|
| `[sep,vel]` synchrony | **−124.4 ms** | **−7.4 ms** |
| `[sep,vel]` approach RMSE | −10.7 mm | **+0.5 mm** |
| `[sep]` synchrony | +8.4 ms | −34.9 ms |
| `[sep]` approach RMSE | −7.1 mm | −8.2 mm |

**40.2 The verdict is the gate's second branch, with a twist that rescues the seam.** The velocity-armed
KMP's entire margin over the unlearned lookup evaporates at 26 Hz: 124 ms → 7 ms on synchrony, and it
becomes **marginally worse** on approach RMSE. So **the timing contribution is a 240 Hz claim and must be
stated as rate-conditional wherever it appears.** The velocity advantage inverts (+132.8 ms clean,
−27.5 ms degraded).

**But the position-only KMP holds a stable margin at both rates** — −7.1 mm clean and −8.2 mm degraded on
approach RMSE, and at 26 Hz it beats the lookup on *every* metric (142 vs 177 ms, 25.4 vs 33.5 mm,
36.6 vs 40.3 mm, 18.5 vs 20.0 mm, 13.7 vs 22.0 mm). **The learned map earns the seam at deployment rates;
the velocity channel does not.**

**40.3 The claim to write, and the one to stop writing.** Write: *the learned map beats a distance-keyed
lookup on placement at both 240 Hz and 26 Hz, degrades predictably, and flags its own degradation
(§37)*. Stop writing: *the KMP's defensible margin is arrival timing* — that is true only at 240 Hz.
**The input spec is now rate-conditional: `[sep, closing speed]` at Vicon rate, `[sep]` at tracker rate**,
and adding velocity to a degraded stream is a **net harm on every metric**, not a wash.

## 41. Block C is three start locations, not a bearing axis (Tier 1.3)

*`experiments/d1_bearing.py` → `notes/d1/D1_1_bearing.json` + `.png`. **No fitting**: held-out errors are
read from the committed `D1_1_block_holdout.json` (off-support, trained without C) and `D1_1_kmp.json`
(in-support LOO), so this cannot silently produce a different model than the one the record describes.*

**What was being sized on the block-C number.** §37 priced holding out block C at +17.4 mm approach /
+29.4 mm at contact / covariance ×8123 over a volume-matched control, and **D2's ±45° bearing grid is
being designed on it**. But block C varies *start location*, which moves bearing, path length and start
position together, at n = 9, contiguous.

**41.1 The corpus tube, quantified.** Azimuth sd by block: A 2.2°, B 5.7°, **C 19.7°**, D 3.1°, E 3.0°,
F 2.0°. Elevation sd: A 1.6°, B 3.5°, C 6.5°, D 3.8°, E 5.3°, **F 12.5°** (standoff moves elevation).
Direction diversity is carried almost entirely by block C, as §33 said.

**41.2 Block C's azimuths are clustered, not continuous.** Sorted: `−33.8, −27.8, −22.0 | −2.3, −0.3,
0.9 | 11.9, 19.7, 25.5`. That is **three start locations of three takes each**; the largest gap is 19.7°,
**3.3× the median gap**. It is a step, not an axis.

**41.3 The two regressions disagree in sign, and both are weak.** Within block C, off-support approach
RMSE vs |azimuth| has slope **−0.186 mm/deg (r −0.28, n = 9)** — *larger* bearing deviation associated
with *lower* error, the opposite of the design assumption. Pooled over all 60 takes, in-support LOO error
vs |azimuth| gives **+0.120 mm/deg (r +0.08, n = 60)**: positive but indistinguishable from zero. Inside
block C, |azimuth| is confounded with path length at **r = −0.62**.

**41.4 Verdict: `step_or_sign_disagreement` — the pre-registered negative branch.** The +29.4 mm is a
**start-location effect and cannot be attributed to bearing.** **D2 must vary start location as well as
called bearing**; a bearing-only grid would be designed against a variable that has not been shown to
carry the cost. Underpowered at n = 9 — this is a direction with an error bar, not a coefficient — but
*"we checked and it is underpowered"* is a different statement from *"we assumed"*, and that distinction
is the whole deliverable of this item.

## 42. The accommodation split is not a constant (Tier 1.4)

*`experiments/d1_accommodation.py` → `notes/d1/D1_1_accommodation.json` + `.png`. Geometry only, no
fitting. `d1_protocol_check.py` untouched, so the frozen gate battery stays reproducible. Base frame
throughout, matching gate 3.*

**42.1 The pooled number reproduces, and its spread is enormous.** Slope estimator (absorbed distance
regressed on commanded offset, stable at small |O| where the ratio's denominator vanishes):
**robot_share = 0.448, r = 0.822, n = 23** — consistent with the recorded ~50/50 at r ≈ 0.9. Per axis:
x 0.541 (r 0.909), y 0.488 (r 0.938), z 0.323 (r 0.894).

**The per-take ratio has median 0.504 and sd 0.430, IQR [0.121, 0.748], range [−0.580, 0.937].** The
"50/50" is a median over a distribution running from *"the human absorbed more than all of it"* to
*"the robot absorbed nearly all of it"*. **Quote the spread wherever the split is quoted.**

**42.2 The split varies with displacement magnitude — the pre-registered "varies" branch.** At
**|O| = 40 mm**: slope 0.256, ratio median 0.197 (sd 0.537, n = 11). At **|O| = 90 mm**: slope 0.482,
ratio median 0.556 (sd 0.268, n = 12). The between-level difference in the median (+0.359) is comparable
to the pooled per-take sd (0.430), and the *slope* — the estimator that is not inflated by a small
denominator — also nearly doubles. **At small displacements the human absorbs most of it; at large
displacements it is roughly even.**

**Consequence for D2, and this is why the item was Tier 1 rather than later: the headline regressand is a
function, not a scalar.** Regressing "the split" on `functional_reach_mean` across 8–10 subjects assumes a
per-subject constant that D1 says does not exist. **D2's commit-displacement levels must span more than
two magnitudes** — the plan's 6–8 crossed levels are the right shape provided they span magnitude and not
only direction. Caveat carried: **two magnitudes is a comparison, not a curve**, at n ≈ 11 per level.

**42.3 The order confound is present by design and shows no detectable drift.** robot_share vs position
within block B: slope −0.006/take, **r = −0.098, n = 23**. The 12 cells still ran in fixed,
non-re-randomised order twice, so the honest form of the headline stays **"exogenously assigned,
order-confounded"** and D2 still randomises cell order — but the measurable drift is nil, which is worth
recording as reassurance rather than leaving as an open worry.

**42.4 The EE covers 21.0 % of the closing distance** (sd 0.041, over the approach window) — the §30
~17 % figure, recomputed on path length. This is where the 242 ms operator lag is visible, and it is why
the split keeps being reported even though the arrival metric explicitly does not price the lag.

**42.5 A consistency check, not a second measurement.** The fist and the EE meet, so
`human_share = 1 − robot_share` **algebraically**; computing it from the fist stream gives a median
absolute residual of **0.065**, which validates the frames and the contact geometry. It is **not**
independent evidence for the split and must not be presented as such.

## 43. What Tier 1 changes in the D2 design

Three of the four items moved the design; one confirmed it.

1. **The input spec becomes rate-conditional (§40).** `[sep, closing speed]` is a Vicon-rate spec.
   At 26 Hz, adding velocity is a net harm on every metric and the KMP's margin over an unlearned lookup
   disappears. **D2 must settle whether the deployed sensor is Vicon before the timing contribution is
   claimed**, and the degraded-sensing arm should run specifically on the hesitation takes — because
   hesitation is the one place velocity is *structurally* required (separation is momentarily static
   while the correct output differs), and if it cannot buy hold/go at deployment rate the spec is
   Vicon-only and must be stated, not discovered at deployment.
2. **The D2 coverage grid must vary start location, not only called bearing (§41).** The block-C penalty
   that justified the ±45° grid is a start-location step, and the within-C bearing slope points the wrong
   way. Bearing stays in the grid — but it is no longer the measured-justified backbone, and a
   bearing-only grid would be designed against the wrong variable.
3. **The nominated headline needs re-specifying before recruitment (§42).** The accommodation split
   varies with displacement magnitude and has a per-take sd of 0.43. Regressing a per-subject scalar on
   `functional_reach_mean` is the wrong model; D2's crossed commit-displacement levels must span
   magnitude, and the split must be reported as a function with its spread.
4. **Confirmed: the arrival metric is the right primary, and it is ready (§39).** It is grounded in a
   measured 9.7 mm contact-surface floor, it is not self-referential, and it decomposes the residual into
   the along-axis shortfall and the across-axis miss — exactly the two numbers the positional
   task-tolerance study must be read against. **`min g` and `perp` are the primary pair; `Δt` is
   secondary and is quoted only with its censoring rate.** No D2 threshold can be frozen until the
   tolerance study gives these a pass/fail, which remains blocking.

**Still blocking on D2 recording, and none of it is Tier-1 work:** the frozen commit-pose definition with
its anthropometric scaling and reachability cap; the positional task-tolerance study; the re-don repeat;
and the F/T stream plus in-bag per-cell labels.

## 44. Tier-1 tooling registry (do not rebuild)

*Recorded here rather than in `CLAUDE.md` — that file is **inbound** and an edit to it is overwritten on
the next copy-in. The reuse rows below belong in the project's copy of the reuse table.*

| Need | Reuse | Output |
|---|---|---|
| Observed-fist arrival metric: contact-surface calibration, signed gap `g(t)`, signed `Δt`, perpendicular miss, censoring rule | `eval/d1_arrival.py` (sibling of `eval/d1_metrics.py`; the legacy synchrony is untouched and still reproducible) | — |
| Arrival calibration + validation + clean-condition re-scoring; **`score_condition` is the shared LOO path both Tier-1.1 and 1.2 use** | `experiments/d1_arrival.py` | `notes/d1/D1_1_arrival.json` |
| Full comparator set × both sensing rates × both metrics, one table | `experiments/d1_degraded_comparators.py` | `notes/d1/D1_1_degraded_comparators.json` |
| Bearing axis vs block-C effect (reads committed errors; **no fitting**) | `experiments/d1_bearing.py` | `notes/d1/D1_1_bearing.json` + `.png` |
| Accommodation split: slope estimator, per-take spread, magnitude dependence, order effect | `experiments/d1_accommodation.py` | `notes/d1/D1_1_accommodation.json` + `.png` |
| Non-learned comparators (`const` / `sched` / `dist`), now callable from any scoring grid | `experiments.d1_kmp.comparators(tr, te, n, idx=None)` — **parity-gated extraction**, `D1_1_kmp.json` regenerates bit-identical | — |
| Contact frame (removed by the contact-exclusive cut) and gravity-up in base | `meta['contact_state']`, `meta['up_base']` in `experiments/dataset_d1.py` — additive keys | — |

**Two handling rules earned in this phase.**

1. **`up` in the base frame is ≈ `+X`, not `+Z`.** The registration maps Vicon `+Z` onto base `+X`
   (measured: a 0.78 m head-above-hand offset in Vicon appears as 0.77 m in base X). Anything that says
   "horizontal" — the arrival metric's closing axis, the commit back-off direction, the D2 commit-pose
   construction — needs `meta['up_base']` explicitly. This is the same trap the COMMIT POSE note flags
   for `interaction_origin`, and it is now guarded in code rather than in prose.
2. **A refactor of a script whose outputs are canonical needs a parity re-run, not care.** The comparator
   extraction was verified by regenerating `D1_1_kmp.json` and diffing every numeric leaf against the
   committed file — before the change as well as after, so a diff could be attributed. Both runs: 0
   diffs. The loader change was checked the same way against `D1_1_protocol_check.json` (0 numeric
   diffs; the 5 text diffs are a stale gate-2 retirement annotation in the committed file, now
   regenerated).

---

# Phase 10 — D2: the cross-subject corpus (added 2026-08-13)

## 45. W1 — the D2 loader, and a registration trap that every other check survives

`experiments/dataset_d2.py`, a **sibling** of `dataset_d1.py` / `dataset_fistbump.py`; neither is
modified, so every prior track-C/D number stays reproducible. It reads the **export**, never a bag
(workspace boundary). Segment is `commit_event → contact`, contact-exclusive, **hold included**;
the retreat present in the export's commit→commit window is cut.

**The W1 gate passes on all five subjects: 290 segments, 288 distinct conditions.**

| subject | segs/cond | fist travel | EE travel | contact `dz` | hold frac | reg dev p90 |
|---|---|---|---|---|---|---|
| D2_01 | 58/58 | 657 mm | 111 mm | −48.4 mm | 0.63 | 3.3 mm |
| D2_02 | **58/56** | 625 | 100 | −53.4 | 0.33 | **18.1 mm** |
| D2_03 | 58/58 | 609 | 116 | −54.0 | 0.43 | 6.7 mm |
| D2_04 | 58/58 | 594 | 102 | −51.9 | 0.45 | 2.7 mm |
| D2_05 | 58/58 | 636 | 95 | −48.0 | 0.53 | 2.0 mm |

D2_02 resolves exactly as the export declares: takes 26 and 30 absent, take 58 present three times,
9 refusals, one unpaired commit event per bag.

**The trap, and it is the finding of W1.** The mocap→base registration was initially applied
**inverted**. Every other check still passed — counts, labels, cell composition, travel distances,
contact offsets — while the fist and the EE sat **1.47 m** apart at contact and never converged. The
only check that caught it was reproducing the export's independently-annotated `contact.sep_mm` from
the loaded streams. `T_base_mocap` is the **forward** transform (`p_base = R·p_mocap + t`), settled
numerically rather than from the field name: it carries `L2.p_robot_mocap` to the base origin within
**2 µm** and `L7.p_capped_mocap` to `out.t_goal_base_xyz` within **0.1 µm**.

> **Standing rule earned here: a loader gate must include one check that exercises the transform
> end to end against an independently-computed quantity.** Counts and labels verify bookkeeping and
> are blind to geometry. `contact_sep_reproduced_mm` is now permanent (realized 0.25–0.46 mm).

**Three corpus facts not in the export README, recorded so they are not rediscovered.**

1. **`delta_vec` is in millimetres**; every other position field is metres. A uniform loader puts the
   displacement ladder — the corpus's only coverage instrument — 1000× off.
2. **The mocap stream is clean, so the stall repair stays off.** `dt` median 4.167 ms with **one**
   frame above 20 ms across all 290 segments, against D1's every-take stall. D2-9 #9 is settled
   empirically: raw derivative, and the check is recorded per take (`n_stall`) rather than asserted.
3. **Hold fraction varies 0.33–0.63 across subjects.** An unweighted pooled RMSE is therefore
   silently subject-weighted by how long each person stood still — the zero-correction hazard
   arriving through the back door. The subsampling policy is load-bearing, not tidy.

**Parked:** D2_02's per-take registration jitter (p90 18.1 mm against 2–7 mm elsewhere) is ~18 % of
the EE correction that subject's model must produce. Field authority says use the per-take value, so
that is what the loader does; `reg_dev_mm` is recorded per take and `notes/d2/OPEN_ITEMS.md` carries
the trigger to revisit (anomalous LOSO fold or out-of-family accommodation split), as a **declared
sensitivity arm**, never a silent switch.

## 46. W2 — standoff substantially cancels under a derived commit, and the residual is on one axis

**The derived commit's central falsifiable prediction, tested before any model fit.** D1 used a fixed
preset commit and measured **141.5 mm of correction change per 231 mm of stance shift** — the largest
single driver of correction variation in that corpus. D2 derives the commit per take from the live
torso, so stance should cancel by construction.

Scored on the **P cell**: 30 takes, 5 subjects, standoff span **255 mm**, with `d` fixed at 160 mm,
δ = 0 and speed held at `natural`, so standoff is the only factor moving. Both §23 guards applied —
de-tautologized target (the **correction**, not the contact pose) and within-subject blocking.

| target | mm/mm | per 231 mm | 95 % CI |
|---|---|---|---|
| absolute contact position (base frame) — trivial control | 0.854 | 197.3 mm | [185.1, 208.6] |
| **correction from commit (commit frame)** | **0.160** | **36.9 mm** | **[22.7, 52.8]** |
| *D1 comparator, preset commit* | *0.613* | *141.5 mm* | — |

Within-level scatter (the noise floor) is **13.4 mm**, itself improved from D1's 24.7–37.0 mm.

**Reading: substantial but INCOMPLETE cancellation — a 3.8× reduction, with the CI excluding both
D1's 141.5 mm and zero.** The absolute-contact control behaves as it must (near 1:1 — the person is
standing somewhere else, so their fist arrives somewhere else), which is what makes the correction
row interpretable rather than a scaling artefact.

**The residual is confined to one axis, and that is the mechanistic part:**

| commit-frame axis | per 231 mm |
|---|---|
| **+X (robot→fist bearing, the reach axis)** | **−35.8 mm** |
| +Y (lateral) | −0.2 mm |
| +Z (vertical) | −8.9 mm |

**Lateral cancellation is essentially perfect (0.2 mm),** which is the strongest available evidence
that the commit-relative frame construction is correct. The leak is almost entirely along the reach
axis — which is the axis governed by the frozen `reach_offset` constant (~282 mm). That constant does
not scale with the person or their stance, so when someone stands further away the commit follows
them but the distance they must reach does not, and the residual correction absorbs the difference.
**This is the same class of finding as α's functional form: the value is not the problem, the
functional form is** — and like α, it is a capture-side decision this workspace reports rather than
patches.

**Frozen criterion, and an honest note about it.** `CANCELS` required the residual to fall below the
within-level scatter **and** the CI to exclude 141.5 mm. The second holds decisively; the first does
not (36.9 vs 13.4 mm), so the frozen rule outputs `UNDERPOWERED`. **That label is wrong for what
happened and is reported unchanged rather than retro-fitted.** The rule anticipated three outcomes —
clean cancel, no cancel, cannot tell — and the realized outcome is a fourth: a *resolved,
substantially reduced, non-zero* residual, with a tight CI excluding both endpoints. Note also that
the bar moved down as the effect did: judged against D1's 24.7–37.0 mm scatter the residual would be
marginal; against D2's own 13.4 mm it is resolved.

> **Rule for the remaining work orders: a frozen criterion needs a bucket for "the effect shrank a
> lot but is still measurable."** Freezing only pass / fail / indeterminate forces a real intermediate
> result into a label that misdescribes it.

**Scope.** 30 takes is thin and this was pre-registered as expecting a direction and an interval, not
a tight coefficient — an interval is what was obtained. D2_05 is included: the test is within-subject
and subject-centred, which removes any commit-placement offset, so its different commit rule does not
enter. The P cell holds δ at 0, so the corpus-wide azimuth/δ confound does not apply here.

## 47. W1/W2 tooling registry (do not rebuild)

| Need | Reuse | Output |
|---|---|---|
| D2 loader: segmentation contract, field authority, schema feature-detection, contact verification, per-take manifest | `experiments/dataset_d2.py` (`load_d2`, `load_corpus`, `verify`, `write_manifest`) | `notes/d2/<subject>_manifest.json` |
| D2 commit-relative frame (up explicit, achieved-FK origin, robot→fist +X); two-bearing reconciliation; raw closing speed | `frames/commitrel.py::commit_frame_d2` / `bearing_delta_deg` / `closing_speed_d2` — **additive**, nothing above them touched | — |
| D2 featurizer: `[sep, closing speed]` → correction, approach window, declared hold subsampling | `experiments/features_d2.py` | — |
| Standoff cancellation (P cell), frozen criterion, per-axis decomposition | `experiments/d2_standoff.py` | `notes/d2/standoff_cancellation.json` |
| Parked items and their revisit triggers | `notes/d2/OPEN_ITEMS.md` | — |

**Measured frame constants, for anything that reconciles a δ label against a commit-frame
displacement.** The model frame's +X (robot→**fist**) sits **+9.2° to +10.1°** from the derivation
frame's +X (robot→**torso**), per-subject sd 0.4–1.3°. `CLAUDE.md` D2-4 says "about 7°"; measured
across all five subjects it is **~9.4°**. The two frames are not interchangeable, and the tightness
of that spread confirms it is a structural lateral offset rather than a per-take accident.

## 48. W3 — the D2 baseline table: `dist` is the competitor, and `hold` is not weak

Run **before any KMP is fitted**, within-subject leave-one-take-out, 58 takes × 5 subjects.
Comparators come from `experiments.d1_kmp.comparators` and scoring from `eval.d1_metrics`, **both
unmodified** — so the D2 baseline definitions are bit-identical to the D1 ones and any D1↔D2 delta is
a corpus difference rather than a scorer difference. The D2 featurizer emits the same 12-row layout
those helpers expect, which is what makes the reuse free.

**Pooled (median over subjects of per-subject medians — deliberately not pooled over takes, which
would weight subjects by their hold fraction).**

| condition | sync ms | **appr mm** | **frac_err** | pos@c mm | shape r | all mm |
|---|---|---|---|---|---|---|
| `hold` (stay at commit) | *33* | **59.5** | **1.000** | 100.9 | 0.000 | 30.8 |
| `const` | 1708 | 48.6 | 0.818 | 88.6 | 0.000 | 27.3 |
| `sched` (DMP-alone) | 50 | 46.4 | 0.837 | 45.6 | 0.767 | 22.5 |
| **`dist` (1-D lookup on separation)** | 183 | **26.4** | **0.419** | 32.9 | 0.957 | 14.3 |

**`dist` is again the real competitor**, as it was on D1: 26.4 mm on the approach window and shape
r 0.957 with no learning and no timing knowledge, beating `hold` by 2.3×. **The bar for W5 is `dist`,
not `hold` and certainly not naive-mean.**

**The hold-dilution prediction is confirmed quantitatively.** Every comparator's whole-segment column
is roughly half its approach-window column (`hold` 30.8 vs 59.5; `dist` 14.3 vs 26.4). Quoting the
whole-segment number would make every model look ~2× better for reasons that have nothing to do with
the model. Realized `frac_hold` is **0.69–0.80** by the scorer's definition.

> **Note the three different "hold fractions" now in play, because they are not interchangeable.**
> Fist-speed-based (loader): 0.33–0.63. Closing-speed-based (featurizer): 0.51–0.70. True-EE-
> displacement-based (`eval.d1_metrics`, the one the windows use): 0.69–0.80. The EE stays put
> substantially longer than the fist moves — which is what CA-led capture plus a 240–270 ms operator
> lag predicts. **State which definition is meant whenever a hold fraction is quoted.**

### Two baseline artifacts, verified rather than suspected

Both are instances of the standing rule *"when a trivial baseline wins one metric and loses the rest,
suspect the baseline"* — which has now fired on three corpora.

1. **`hold`'s 33 ms synchrony is degenerate and must never be read as timing performance.** A
   zero prediction is flat, so the scorer's `t90` falls back to the last index; the true `t90` also
   lands near the segment end (141 of 147 on D2_01 take 0), so the two coincide **by construction**.
   `hold` posts the best `sync_ms` in the table while scoring `frac_err` 1.000 and shape r 0.000. It
   has no timing content whatsoever.
2. **`sched` is not invariant to the training-frame policy.** It derives its run duration as a
   *fraction of frames*, so thinning the hold inflates it — measured **0.196 → 0.445** on D2_01 —
   and its subsampled-arm row (57.4 mm) is an artifact of the policy × baseline interaction, not a
   property of the baseline. **Read `sched` from the raw arm only.** `hold` is identical across arms
   (59.5 mm, confirming scoring is untouched) and `dist` is stable (26.4 → 25.4 mm), so the
   comparison that matters is unaffected. Not fixed, because fixing it means editing
   `d1_kmp.comparators` and forfeiting the D1 parity that makes these definitions shared — a bad
   trade for a baseline that loses anyway.

### The hold-subsampling policy, and why both arms are reported

The policy must be declared and held fixed across every comparator. It is held fixed *within* each
arm, and both arms are run so the size of the choice is visible rather than buried:

| arm | training frames | `dist` appr mm |
|---|---|---|
| `raw` | every frame | 26.4 |
| `subsampled` | stationary hold thinned to ~10 Hz (0.53 → 0.05 hold fraction) | 25.4 |

**`dist` barely moves**, which is the useful finding: the hold's dominance of the *fit* is not what
sets the approach-window error, so the subsampling choice is not load-bearing for the baselines.
Whether it is load-bearing for the **KMP** is a W5 question, and both arms carry forward.

### Per-subject, approach-window RMSE (mm), subsampled arm

| subject | `hold` | `const` | `sched` | `dist` | frac_hold |
|---|---|---|---|---|---|
| D2_01 | 72.0 | 52.6 | 70.6 | 31.4 | 0.80 |
| D2_02 | 57.0 | 37.9 | 52.0 | 22.0 | 0.72 |
| D2_03 | 74.5 | 50.1 | 69.6 | 33.5 | 0.69 |
| D2_04 | 57.6 | 40.8 | 54.8 | 25.4 | 0.77 |
| D2_05 | 59.5 | 38.6 | 57.4 | 24.2 | 0.77 |

The `hold`/`dist` ratio is stable at 2.2–2.6× across all five subjects, so no single subject is
carrying the result — worth knowing before LOSO, where a subject that behaves differently under
`dist` would be the one to watch.

**Tooling:** `experiments/d2_baselines.py` → `notes/d2/baselines.json`.

## 49. W4 — arrival against the observed fist: `hold` never arrives, and RMSE cannot see it

Metric machinery is `eval.d1_arrival`, **unmodified**. D2 supplies the two keys it needs
(`meta['contact_state']`, `meta['commit_pos']`) plus a `t` alias; everything else runs as written, so
these numbers are directly comparable to D1's rather than approximately so. Implementable here for
the first time because the contact-surface offset is **measured per subject** (−48.0 to −54.0 mm).

**Pooled over 290 takes.** Column order encodes the D1 reading rule: `min g` and `perp` are defined
on every take, `Δt` only where the model actually closes the gap.

| condition | min g mm | perp mm | never % | Δt ms | n Δt |
|---|---|---|---|---|---|
| `hold` | 70.8 | 61.7 | **99.6** | +21 | 1 |
| `const` | 57.5 | 53.4 | 99.2 | +8 | 2 |
| `sched` | 19.1 | 39.7 | 62.1 | +2 | 96 |
| **`dist`** | **8.2** | **20.6** | 64.4 | −10 | 90 |

### The headline: `hold` never arrives, on 99.6 % of takes

This is the result W4 existed to produce. In the W3 RMSE table `hold` looks merely mediocre — 59.5 mm
on the approach window, 30.8 mm whole-segment, better on the latter than `const` or `sched`. Scored
against the **actual meeting event**, it closes the gap on **1 take out of 290**. It leaves a
**70.8 mm residual** for the human's own loop to absorb.

**RMSE structurally cannot see this failure and arrival can**, which is the argument for the metric
swap in its sharpest available form. A model that holds forever scores respectably on a segment that
is 69–80 % hold, and never meets anyone.

> **This is also the first number in the project for the quantity the acceptance bar has always been
> stated in.** Since track A the bar has been *"good enough that the human's own loop closes the
> residual"*, and it has never had a number attached. It now does: `hold` leaves **70.8 mm**, `dist`
> leaves **8.2 mm**. Whether 70.8 mm is fine or fatal is **still unanswerable** — positional task
> tolerance remains unmeasured, and it is the standing prerequisite. The metric is now ready for it;
> the study is not done.

### `dist` is again the competitor, and its perpendicular miss is near the noise floor

`dist` reaches 8.2 mm min gap and a 20.6 mm perpendicular miss. Against a contact-surface dispersion
of **11.6–17.5 mm median (p90 19.6–37.5)**, that miss is **only marginally above the metric's own
noise floor** — so there is little room for a model to demonstrate a *spatial* win on this axis, and
W5's case will have to be made on the **never-arrives rate** and on Δt, not on perpendicular miss.

Its Δt of −10 ms sits **below the ~25 ms cross-stream ceiling** and is therefore not a supported
difference from zero. Every Δt in this table carries that ceiling.

**Even `dist` fails to arrive on 64 % of takes.** That is the clearest bar W5 has: the question is
not whether the KMP shaves millimetres off an RMSE that is already near the fixture noise floor, but
whether it **closes the gap on takes where a 1-D lookup does not**.

### Contact-surface calibration — the noise floor, per subject

| subject | \|r\| mm | dispersion med | p90 |
|---|---|---|---|
| D2_01 | 60.1 | 12.8 | 29.8 |
| D2_02 | 65.2 | 17.5 | 37.5 |
| D2_03 | 58.6 | 16.6 | 30.2 |
| D2_04 | 68.5 | 11.6 | 19.6 |
| D2_05 | 64.6 | 16.6 | 30.5 |

Per-subject rather than D1's single pooled figure, and quoted beside every number the metric produces.

### The CA hold is PROTOCOL, not dilution — and it changes what W5 must show

Correction to the framing in §48. The protocol is CA-led: **the robot holds stationary until the
human is approaching.** Measured:

| subject | CA wait after OA onset | fist separation at CA launch | `frac_hold_ca` |
|---|---|---|---|
| D2_01 | 373 ms | 279 mm | 0.80 |
| D2_02 | 444 ms | 332 mm | 0.72 |
| D2_03 | 379 ms | 323 mm | 0.69 |
| D2_04 | 594 ms | 319 mm | 0.76 |
| D2_05 | 346 ms | 415 mm | 0.77 |

The robot waits 346–594 ms past OA onset and launches at ~280–415 mm of separation — a
**distance-keyed launch**, consistent with D1's finding that separation was the tightest
non-tautological launch candidate (CV 0.321).

Three consequences:

1. **A high hold fraction is the system behaving correctly**, so `hold` being a strong *RMSE*
   baseline is a design consequence, not a corpus defect. Its 99.6 % never-arrives rate is what
   reveals that the strength is hollow.
2. **The CA-motion definition (`ca_launch`, = `d1_metrics.approach_onset`) is the correct one for
   scoring the output**, because the output *is* the CA's motion. The OA-motion definition describes
   the input and must not be substituted. `features_d2.onsets` now returns both explicitly, ending
   the three-incompatible-hold-fractions problem flagged in §48.
3. **W5's target is restated: hold, then launch at the right moment.** Early is a lunge, late is an
   empty meeting. Neither is visible in RMSE. `ca_wait_ms` is *not* a clean operator-lag estimate —
   it mixes the 240–270 ms instrumental backdrive lag with the deliberate behavioural wait, and it
   carries the ~25 ms ceiling.

**Scope.** The counterfactual is **coupled**: the recorded fist partly responds to the demonstrated
EE, so replaying it against a predicted EE is an **upper bound on the residual under a frozen
partner**, not a simulation. The +26.6 ms mocap-late offset is measured on **D2_05 only** and is not
corrected for anywhere — it is not a pure clock term, so correcting it would manufacture precision.

**Tooling:** `experiments/d2_arrival.py` → `notes/d2/arrival.json`; `features_d2.onsets` for the
CA/OA onset split.

## 50. W5 — the first D2 KMP fit clears its gate, and the closing-speed channel is what does it

**Subject D2_03, declared before running** (best streams in corpus, 58/58 conditions with no repeats
or missing takes, mid-stature, on the frozen-α commit rule). Within-subject leave-one-take-out, 58
folds. **Hyperparameters taken unchanged from the D1 fit and not tuned here** — a first fit tuned on
the corpus it is evaluated on is not a first fit. Baselines are recomputed inside the same folds
rather than copied from the W3/W4 JSONs, so every row comes from one identical fold structure.

**Frozen gate: beat `dist` on approach-window RMSE/`frac_err` AND on the never-arrives rate.
`hold` is the floor, not the target. Both cleared.**

### Windowed metric (approach window is the headline)

| condition | sync ms | **appr mm** | **frac_err** | pos@c mm | shape r | all mm |
|---|---|---|---|---|---|---|
| `kmp [sep]` | 133 | 22.5 | 0.328 | 29.9 | 0.955 | 18.7 |
| **`kmp [sep,closing]`** | 67 | **20.5** | **0.288** | **21.7** | 0.947 | 20.2 |
| `kmp [sep,vel3]` | 100 | 19.4 | 0.264 | 26.8 | 0.967 | 16.4 |
| `kmp [sep,closing]` RAW-hold | 83 | 22.3 | 0.289 | 22.1 | 0.962 | 16.6 |
| `hold` | *33* | 74.5 | 1.000 | 114.7 | 0.000 | 39.6 |
| `sched` | 42 | 69.6 | 0.939 | 96.1 | 0.854 | 37.9 |
| `dist` | 142 | 33.5 | 0.454 | 36.9 | 0.922 | 22.3 |

### Arrival metric

| condition | min g mm | perp mm | **never %** | Δt ms | n Δt |
|---|---|---|---|---|---|
| `kmp [sep]` | 9.4 | 13.4 | 70.4 | −3 | 16 |
| **`kmp [sep,closing]`** | −8.7 | 15.1 | **25.9** | +14 | 40 |
| `kmp [sep,vel3]` | 1.7 | 14.0 | 53.7 | +17 | 25 |
| `kmp [sep,closing]` RAW-hold | −7.4 | 14.5 | 35.2 | +16 | 35 |
| `hold` | 84.8 | 62.6 | **100.0** | — | 0 |
| `dist` | 15.3 | 27.4 | 83.3 | −4 | 9 |

### Four findings, in order of how much they change the plan

**1. The KMP beats `dist` on every column that matters.** 20.5 vs 33.5 mm on the approach window,
`frac_err` 0.288 vs 0.454, pos@contact 21.7 vs 36.9 mm — and **never-arrives 25.9 % vs 83.3 %**, a
3.2× reduction. Against `hold` the arrival comparison is not close: `hold` reaches the fist on **0 of
58 takes**.

**2. The closing-speed channel is what closes the gap, and this is a much stronger claim than D1's
synchrony argument.** `[sep]` alone leaves 70.4 % never-arriving — barely better than `dist`'s
83.3 % — while `[sep, closing]` cuts it to 25.9 %. On the *windowed* metric the same channel is worth
only 22.5 → 20.5 mm, i.e. **the velocity channel's value is nearly invisible to RMSE and decisive on
arrival.** D1 had to argue this through synchrony, which Tier 0.4 later showed was self-referential;
here it is measured against an external event the model cannot define its way into matching.

**3. The SCALAR closing speed beats the 3-D velocity vector on arrival — 25.9 % vs 53.7 % — while
being slightly worse on windowed RMSE (20.5 vs 19.4 mm).** This matters because **D1's `in_posvel`
used the 3-D vector**, so the D1 input spec was the weaker one for the metric that was eventually
promoted to primary. The task-relevant projection is the scalar; the extra two dimensions dilute the
kernel with components orthogonal to closing. **Freeze `[sep, closing speed]` as the D2 input spec** —
which is what `CLAUDE.md` specified all along, and it is now measured rather than assumed.

**4. The hold-subsampling policy IS load-bearing for the model, unlike for the baselines.** W3 left
this open (`dist` moved only 26.4 → 25.4 mm). For the KMP: never-arrives **25.9 % subsampled vs
35.2 % raw**, with windowed RMSE barely moving (20.5 vs 22.3 mm). The dense stationary hold cluster
dominates the GMM front-end and costs ~9 points of arrival. **Policy: subsample, declared, held fixed
across every comparator** — and once again the cost is visible only on arrival.

### What must NOT be read from this table

* **Δt is inside the noise.** `+14 ms` for the primary arm sits **below the ~25 ms cross-stream
  ceiling** (D2-5), so it is not a supported difference from zero, and the sign must not be read as
  "the robot is late". Every Δt here carries that ceiling.
* **The survivorship-corrected subset is too thin to read.** Only **5 of 58** takes arrive under every
  KMP arm *and* `dist`, because `dist` itself arrives on just 16.7 %. The `*_common` columns are
  reported in the JSON for completeness and should not be quoted. Note the fix that was needed:
  computing the common subset over *all* conditions returns **0 takes**, because `hold` never arrives
  at all — a survivorship correction that silently reports nothing. The subset is taken over the
  conditions actually being compared.
* **Perpendicular miss is not a win.** 15.1 mm against a contact-surface dispersion of 16.6 mm median
  on this subject: the KMP's spatial residual is **at the metric's noise floor**, so the improvement
  over `dist`'s 27.4 mm is real but the absolute figure cannot be refined further by any model. This
  was pre-registered in W4 and held.
* **One subject.** Nothing here is a cross-subject claim; that is W6.

**Tooling:** `experiments/d2_kmp.py` → `notes/d2/kmp_w5.json` (per-take rows persisted, so every
aggregate is auditable and the subset can be recut without a re-run).

## 51. W6 — LOSO across five bodies: there is no identity cliff, and the covariance is honest

The first evaluation in this project where holding out a **body** is both possible and
interpretable. Track C's LOSO ran on a corpus whose controlled side was a constant-output regressor;
D1 had one subject and could only hold out blocks, which confounds an off-support probe with
time-in-session.

Input `[sep, closing speed]`, hold subsampled, hyperparameters unchanged — **all frozen from W5 and
not re-tuned**, since re-tuning at the LOSO stage would make the cross-subject claim a tuning result.
D2_05 is included: its different commit rule is a commit-*placement* offset, and the model frame is
commit-relative, so the offset is removed by construction rather than needing exclusion.

**The gate is not an error threshold** — positional task tolerance is still unmeasured, so no
absolute millimetre bar can be pre-registered honestly. The gate is **covariance honesty and smooth
degradation with distance, as a magnitude**.

| fold | appr mm | frac_err | pos@c | cov | d_sup | **cov ratio** | **id cost** |
|---|---|---|---|---|---|---|---|
| D2_01 | 20.6 | 0.280 | 28.1 | 4.00e−2 | 0.004 | 1.16 | −0.4 |
| D2_02 | 20.1 | 0.351 | 24.5 | 4.25e−2 | 0.006 | 1.23 | −0.8 |
| D2_03 | 24.7 | 0.325 | 29.6 | 4.94e−2 | 0.005 | 1.43 | +3.8 |
| D2_04 | 18.0 | 0.307 | 24.9 | 9.07e−2 | 0.010 | 2.63 | −2.9 |
| D2_05 \* | 23.9 | 0.405 | 25.6 | 1.83e−1 | 0.016 | 5.31 | +3.0 |
| **CONTROL** (volume-matched) | 20.9 | 0.318 | — | 3.44e−2 | 0.005 | — | — |

\* different commit rule. Baselines inside the same folds: `hold` 59.5 mm / 100 % never-arrives,
`dist` 28.3 mm / 84.9 %.

### 1. The identity cost is approximately ZERO — this is the headline

Against a **volume-matched random holdout** (same train/test sizes, but the test takes' own subjects
represented in training), holding out an entire body costs **−2.9 to +3.8 mm** on the approach
window. The control's own draw-to-draw spread is **0.5 mm**, so these differences are small but
readable — and they straddle zero.

**There is no identity cliff.** A new body is not a separate penalty on top of the query moving
off-support; new-user-ness has dissolved into a task parameter, which is precisely the architectural
claim this project has been making since track A and has never been able to test across bodies. The
volume-matched control is what licenses it: without it, "cross-subject generalization" and "fewer
training takes" are the same number.

### 2. The covariance is honest and orders with distance-to-support

| fold | d_sup | cov ratio |
|---|---|---|
| D2_01 | 0.004 | 1.16 |
| D2_03 | 0.005 | 1.43 |
| D2_02 | 0.006 | 1.23 |
| D2_04 | 0.010 | 2.63 |
| D2_05 | 0.016 | 5.31 |

Covariance rises monotonically with support distance apart from one adjacent swap (D2_02/D2_03,
whose support distances differ by 0.001). **The two flagged folds are the two stature extremes** —
D2_04 the shortest subject at 1.5228 m and D2_05 the tallest at 1.7789 m — which is the physically
right answer and was not built in anywhere.

So the model **degrades smoothly and says when it does not know**, across bodies rather than across
blocks. Magnitudes are far smaller than D1's ×8123 on the bearing holdout, which is the expected
direction: D2's input space is genuinely wider, so a held-out body sits much closer to support than
a held-out bearing block did.

### 3. A metric-usability finding that corrects a conclusion I had started to draw

**The never-arrives rate is not usable as a fold-level statistic, and it nearly produced a wrong
result.** Three identically-constructed control draws give **75.0 / 50.0 / 57.5 %** — a **25-point
spread** — while their approach RMSE spans **0.5 mm**.

The within-subject reference (leave-one-take-out, all five subjects, same input and policy) is:

| subject | appr mm | frac_err | never % |
|---|---|---|---|
| D2_01 | 19.0 | 0.264 | 46.9 |
| D2_02 | 18.0 | 0.306 | 43.9 |
| D2_03 | 20.5 | 0.288 | 25.9 |
| D2_04 | 17.1 | 0.301 | 71.1 |
| D2_05 | 16.4 | 0.285 | 25.5 |
| **median** | **18.0** | 0.288 | **43.9** |

Within-subject 43.9 % vs pooled ~60 % looks like "pooling across bodies costs arrival" — and I
started to write that. **It is not supportable:** the difference is inside the control's own
25-point draw noise, and within-subject never-rates themselves span 25.5–71.1 % across subjects, so
per-subject difficulty dominates everything else. I also tested the leading mechanistic explanation
(reference capacity — `n_ref` frozen at 120 from a 62-take single-subject corpus, now representing
232 takes across four bodies) and it recovers only ~7 points across `n_ref` 120 → 600, so it does not
explain the gap either.

> **Standing rule earned here: `never_arrives` is a PAIRED-comparison metric.** It is valid in W5,
> where models are compared on the *same* takes and take difficulty cancels — so §50's 83.3 % → 25.9 %
> stands. It is invalid for comparing *different* test sets, where it is dominated by which takes
> were drawn. **Report it per fold, never difference it across folds.** RMSE and covariance carry the
> cross-fold comparisons; arrival carries the within-fold ones.

This is the same class of error as the D1 `sched` leakage and the W3 `hold`-synchrony artifact: a
number that looks like a result until its null is drawn from the right place.

### Scope

Five subjects is where LOSO becomes possible, not where it becomes a claim — eight to ten is the
target, and nothing here changes that. `n_ref` remains frozen from D1 and is now demonstrably
under-provisioned for pooled multi-body training (~7 points of arrival on the table); re-provisioning
it is a **method** change to make deliberately, with D1 re-scored identically, not a tuning knob to
turn during an evaluation.

**Tooling:** `experiments/d2_loso.py` → `notes/d2/loso.json`;
`notes/d2/within_subject_reference.json`. `support_distance` is re-implemented on a KD-tree
(exact, same numbers) because the brute-force form in `eval.d1_folds` is O(T×N) and D2's training set
is ~50 000 inputs against D1's ~4 000.

## 52. W7 — the accommodation split: the human does ~70 %, and the vertical axis is confounded

**The question.** The commit pose is displaced by an experimenter-imposed δ (the X cell) and contact
still happens. **Who moved?** With `c = EE_contact − commit` in the derivation frame and `c_ref` its
median over that subject's own δ = 0 takes:

```
robot_share = −( (c − c_ref) · δ̂ ) / |δ|          human_share = 1 − robot_share
```

**Identified, not correlational.** δ is *experimenter-imposed*, which is what defeats the
"two fists end up in the same place" tautology that made this question unanswerable on track C. Both
§23 guards hold by construction: the target is the *change* in the robot's correction against the
subject's own δ = 0 reference (de-tautologized), and the reference is per subject (within-subject
blocked). Two structural facts make the estimator clean: **δ_x = 0.0 mm on all five subjects**, so δ
is orthogonal to the back-off `d` and no `d` control is needed; and every non-X cell holds δ = 0,
giving **38 reference takes per subject** against 20 displaced.

| subject | n | robot | human | IQR | lat | vert | obl | h_resid mm |
|---|---|---|---|---|---|---|---|---|
| D2_01 | 20 | 0.27 | 0.73 | [+0.20,+0.43] | 0.27 | 0.23 | 0.43 | −30.6 |
| D2_02 | 18 | 0.41 | 0.59 | [+0.36,+0.47] | 0.41 | 0.02 | 0.49 | +50.5 |
| D2_03 | 20 | 0.30 | 0.70 | [+0.16,+0.47] | 0.43 | −0.02 | 0.27 | −13.2 |
| D2_04 | 20 | 0.21 | 0.79 | [+0.11,+0.35] | 0.18 | 0.26 | 0.19 | +3.2 |
| D2_05 \* | 20 | 0.29 | 0.71 | [+0.07,+0.43] | 0.30 | −0.08 | 0.41 | +37.5 |

**Pooled (within-subject blocked): robot 0.29 / human 0.71, 95 % CI on the robot share
[0.21, 0.41].** D1's comparator was ≈ 0.50 / 0.50.

### 1. The split moved toward the human, and the CI excludes D1's 50/50

The robot covers **~29 %** of an imposed displacement against D1's ~50 %, and the interval excludes
0.50. The per-subject spread is tight (0.21–0.41 across five bodies), so this is a property of the
setup rather than of one person.

**Read "robot share" correctly: it is what the OPERATOR demonstrated through backdrive**, not what an
autonomous robot did. At deployment it is the KMP's job, so this is the share the model is being
asked to reproduce — and it is *smaller* than D1's, consistent with the derived commit already doing
most of the placement work (which is the architecture behaving as designed, and the same reason the
correction is only ~105 mm).

### 2. The vertical axis is where the robot does nothing — and it is CONFOUNDED

Vertical robot share is **≈ 0** on three of five subjects (−0.08, −0.02, 0.02) against a lateral
0.18–0.43. The human absorbs essentially all vertical displacement.

**This must not be reported as a finding, because the mandatory covariate predicts it.** A subject
whose commit sat *above* their preferred bump height has an inflated human share **by construction** —
they had to reach up regardless of δ. Measured: **r = −0.56 between `commit_height_residual` and
vertical robot share (n = 5)** — exactly the direction the artifact predicts. At n = 5 that is a
direction, not a coefficient, but it is the *wrong* direction to be able to dismiss.

> **So the vertical split is reported as confounded with commit-height placement and is not
> interpretable on this corpus.** This is precisely the failure mode D2-6 warned about — "a mis-placed
> commit converts silently into the human doing all the accommodating, which is exactly the quantity
> this corpus exists to measure" — and carrying the covariate is what caught it. **The lateral split
> is the interpretable one**, and it is also the better-powered one (60 takes vs 19).

### 3. The split is NOT a constant — it rises with displacement magnitude

**+0.144 robot share per 100 mm of |δ|** pooled. Checked for the obvious confound, because lateral δ
reaches 140 mm while vertical reaches only 100 mm: **within the lateral ladder alone the slope is
+0.128 per 100 mm (n = 60, 40–140 mm)**, so it is not direction in disguise. Vertical gives +0.035
(n = 19, narrow range) and oblique −0.141 (n = 19); the directions disagree, and lateral is the
well-powered instrument.

This **confirms D1 Tier 1.4 on five bodies**: "the split" is not a single number, and any future
regression that treats it as a per-subject constant is mis-specified. Mechanistically it is what you
would expect — a small displacement is inside what the human absorbs without noticing, and a large
one forces the robot to give ground.

### 4. BLOCKED, and not silently substituted

The work order also calls for the split to be **regressed on `functional_reach_mean`**. That is
**not available**: it comes from the C1 calibration fit (shoulder centre from step 3,
shoulder-to-fist at the step-6 plateau), the D2 calibration pipeline has not been run, and
`experiments/dataset_calibration.py` reads **bags** while D2 ships **exports**. Unblocking it needs a
calibration-export reader — a separate deliverable, and the five calibration bags are in hand.

**Head height was NOT substituted for reach.** §22 measured approach-axis reach shape as *orthogonal
to stature*, so head height is a known-bad proxy and using it would have manufactured a null. Reported
as blocked rather than approximated.

**Tooling:** `experiments/d2_accommodation.py` → `notes/d2/accommodation.json`.

---

## 53. Phase 10 close — what W1–W7 established, and what it did not

> **Amended after §54 was added.** §54 (launch timing and hold-phase creep) post-dates this close and
> is folded into the lists below; read the two together. The headline consolidated table is §55.

**All seven work orders are run. The corpus-fatigue budget says the sequence stays seven**; anything
further is pre-registered before it is run.

**Established.**

* **Launch timing is good on four of five folds** (−33 to −125 ms median against a ~25 ms ceiling),
  and the fifth is a **threshold artifact of a ~1 cm hold-phase standing bias, not a lunge** (§54).

* **The loader reproduces the corpus** (290 segments / 288 conditions) and the registration path is
  gated end-to-end against an independently annotated quantity (§45).
* **Standoff substantially cancels under a derived commit** — 141.5 → 36.9 mm per 231 mm, a 3.8×
  reduction, with lateral cancellation essentially perfect and the residual confined to the reach
  axis governed by the frozen `reach_offset` constant (§46).
* **`dist` is the competitor, not `hold`** (§48), and **`hold` never arrives** — 99.6 % of takes —
  which RMSE structurally cannot see (§49).
* **The KMP clears its gate**: 20.5 vs 33.5 mm approach against `dist`, and never-arrives 25.9 % vs
  83.3 %. **The closing-speed channel is what closes the gap** (70.4 % → 25.9 %), and its value is
  nearly invisible to RMSE — a much stronger form of D1's velocity claim, because it is measured
  against an external event (§50).
* **The scalar closing speed beats the 3-D velocity vector on arrival**, so D1's input spec was the
  weaker one; `[sep, closing speed]` is now measured rather than assumed (§50).
* **There is no identity cliff.** Against a volume-matched control, holding out an entire body costs
  −2.9 to +3.8 mm, and the predicted covariance rises on the two stature extremes (§51).
* **The human does ~71 % of the accommodating**, tightly across five bodies, and the split rises with
  displacement magnitude (§52).

**Not established, and must not be written as such.**

* Any **absolute** pass/fail — positional task tolerance is still unmeasured, so every D2 gate is a
  **margin over a baseline**, never a millimetre bar. This is now the single most blocking item.
* **That the arm holds still while waiting.** It carries a 1–11 mm standing bias through the hold
  where the demonstration holds within 1.2–2.7 mm (§54). Invisible to every RMSE number here.
* **The vertical accommodation split** — confounded with commit-height placement (§52).
* **The reach regression** — blocked on the D2 calibration pipeline (§52).
* **Robustness to where the human starts** — start location is still a tube; the S cell is a 2-level
  probe, not continuous coverage.
* **Bearing effects separable from displacement effects** — confounded by design.
* **Cross-subject anything with confidence** — five is where LOSO becomes possible, eight to ten is
  where it becomes a claim.

**Three method rules earned in this phase, all the same shape — a number that looks like a result
until its null is drawn from the right place.**

1. **A loader gate needs one check that exercises the transform end to end** against an
   independently-computed quantity. Counts and labels are blind to geometry (§45).
2. **A frozen criterion needs a bucket for "the effect shrank a lot but is still measurable."**
   Pass/fail/indeterminate forced a real intermediate result into a label that misdescribed it (§46).
3. **`never_arrives` is a PAIRED-comparison metric.** Valid comparing models on the same takes,
   invalid comparing different test sets, where its draw noise (~25 points) swamps any effect (§51).

**Highest-value next steps, in order:** positional task tolerance (unblocks every absolute
threshold); the calibration-export reader (unblocks W7's reach regression and the α re-freeze
evidence); subjects 6–10; and a deliberate `n_ref` re-provisioning as a *method* change with D1
re-scored identically (§51 measured it at ~7 points of arrival).

> **AMENDED 2026-08-14.** Two of those four have since been resolved and one is blocked:
> **`n_ref` re-provisioning is CLOSED with NO ACTION (§58)** — the ~7-point figure was a
> single control fold and does not replicate (0.3 mm across a 4× range on the full LOSO), so
> **do not quote it and do not re-issue D1**. **The calibration-export reader is BLOCKED at the
> export (§65)** — the six-step structure is absent (1 writer gap per bag, not 5), and the fix
> is capture-side. **Positional task tolerance and subjects 6–10 stand**, and tolerance is
> still the top blocker.

## 54. Launch timing and hold-phase creep — the deployment-relevant reading of W5/W6

Added because W5/W6 scored *where* the arm goes but under-reported **when it starts**, which is the
behaviour the seam exists to produce. LOSO, `[sep, closing speed]`, launch defined as the first frame
the displacement exceeds 10 mm (`d1_metrics.approach_onset`, the same threshold used throughout).

| fold | launch err (median) | pred \|disp\| during HOLD | true \|disp\| during HOLD | sep@true launch |
|---|---|---|---|---|
| D2_01 | **−1608 ms** | **10.8 mm** | 1.2 mm | 279 mm |
| D2_02 | −125 ms | 7.0 mm | 2.3 mm | 332 mm |
| D2_03 | −50 ms | 1.2 mm | 2.7 mm | 323 mm |
| D2_04 | −50 ms | 6.4 mm | 2.3 mm | 319 mm |
| D2_05 | −33 ms | 5.3 mm | 2.3 mm | 415 mm |

**The D2_01 outlier is a threshold artifact, not a lunge — and the distinction matters.** The model
carries a small **standing bias during the hold**: it predicts 1.2–10.8 mm of displacement where the
demonstration holds within 1.2–2.7 mm. On D2_01 that bias reaches 10.8 mm and **crosses the 10 mm
launch threshold**, which is what produces the −1608 ms figure. The arm is not driving at the human
1.6 s early; it is sitting ~1 cm off commit and tripping a detector.

Two consequences:

1. **Reported timing on the other four folds is good**: −33 to −125 ms median, |err| 83–358 ms,
   against a ~25 ms cross-stream ceiling. The model launches **slightly early**, consistently.
2. **The hold-phase creep is a real deployment defect and an easy one** — a deadband on the predicted
   correction, or an explicit hold state until the query leaves the hold region. **Measure it after
   fixing rather than assuming the fix works**, and note it interacts with the launch-detection
   threshold used in every metric here.

**This also explains D2_01's suspiciously good never-arrives rate in §51 (24.5 %, the best fold): a
model that starts early always arrives.** Early launch and never-arrives trade off directly, which is
a further reason never-arrives cannot be read alone — it must be paired with launch timing.

## 55. CONSOLIDATED RESULT — D2 KMP performance, and what it does and does not support

> ## ⚠ SUPERSEDED 2026-08-14 BY **§72**. Do not quote this section as the consolidated result.
>
> The **placement numbers below are correct and unchanged**. Three things about the section are
> not, and all three were found in Phase 14:
>
> 1. **The closing-speed arrival figure quoted below (70.4 % → 25.9 %, a 44.5-point gap) is the
>    W5 WITHIN-SUBJECT fit on D2_03**, printed here inside a table headed "unseen person". The
>    **LOSO gap is 13.7 points** (§62).
> 2. **The timing result does not survive a simulated deployment rate** — at 26 Hz / 50 ms the
>    gap inverts to −0.9 points (§62). Scoped by the §67 decision to deploy on Vicon, but the
>    cross-*body* shrinkage in (1) is unaffected by that decision.
> 3. **"The learned map beats non-learned alternatives" is too strong.** It beats `dist`; it does
>    **not** beat a k-NN regressor on accuracy or arrival (§69). The KMP's defensible advantages
>    are **command smoothness** and **calibrated uncertainty** (§70, §71) — neither of which
>    appears anywhere in this section.
>
> **§72 is the section to quote from.**

*Every number is leave-one-**subject**-out (an unseen person) unless stated. All are **margins over
baselines**, not absolute pass/fail — positional task tolerance is still unmeasured (§53).*

### Headline performance

| | pos@contact | approach RMSE | frac_err | residual gap at closest approach |
|---|---|---|---|---|
| **KMP `[sep, closing]`, unseen person** | **25.6 mm** (24.5–29.6) | 20.6 mm | 0.325 | +4.4 mm |
| KMP, same person | 23.2 mm (18.7–29.1) | 18.0 mm | 0.288 | — |
| `dist` (1-D lookup, no learning) | 34.2 mm | 28.3 mm | 0.45 | +15.3 mm |
| `hold` (stay at commit) | 100.9 mm | 59.5 mm | 1.000 | +84.8 mm |
| *demonstrated EE travel (the target)* | *95–117 mm* | | | |
| *metric noise floor (contact-surface dispersion)* | *11.6–17.5 mm* | | | |

**Reading it.** 25.6 mm at contact against ~105 mm of demonstrated motion is ~¾ of the correction
reproduced, and `frac_err` 0.325 says the residual is a third of what doing nothing costs. Unseen
person vs known person costs **~2 mm** — the no-identity-cliff result (§51) expressed on the metric
that matters. The absolute figure is ~1.5× the measurement noise floor and the fixture already sits
~60 mm from the wrist marker, so **this is not a number modelling can drive much lower**.

### Against the three things the seam exists to do

| goal | measured | verdict |
|---|---|---|
| **Know when to begin moving** | launch error −50 ms median; −33 to −125 ms on 4/5 folds; ~25 ms ceiling | **yes**, launches slightly early — but see the hold-phase creep below |
| **Make small spatial changes** | 20.6 mm through the approach, shape r ≈ 0.95, on a ~105 mm correction | **yes**, and this is the most robust part |
| **Meet at an intermediate point** | robot absorbs **29 %** of an imposed displacement (human 71 %); ~17 % of closing distance; prop reaches within **4.4 mm** of the contact surface | **yes** — contact is genuinely produced by both parties |

The residual gap of 4.4 mm sits **inside the metric's own noise floor on four of five folds**, so
whether the model formally "arrives" is not resolvable at this measurement precision. Practically it
is touching.

### Why the result is stronger than the RMSE alone suggests

**The closing-speed channel buys almost nothing on RMSE (22.5 → 20.5 mm) and is decisive on actually
reaching the hand (70 % → 26 % failure to arrive).** That is the model doing specifically the thing
the seam was created for — using the human's approach *rate* to decide when to move — and it is a
claim D1 could only make through synchrony, which Tier 0.4 later showed was self-referential. Here it
is measured against an external event the model cannot define its way into matching.

Add to that: transfer across bodies is essentially free (§51), and the derived commit cut standoff
dependence 3.8× with lateral cancellation essentially perfect (§46).

### The two caveats that should shape the discussion

1. **Hold-phase creep (§54) is the one thing to fix before any live trial.** The arm drifts 1–11 mm
   while waiting, where the demonstration holds within 1.2–2.7 mm. It will read as twitchy, it is
   invisible in every RMSE number here, and it is what makes D2_01's launch metric look catastrophic.
   Likely a deadband or an explicit hold state — **measure after fixing, do not assume**.
2. **There is still no absolute pass/fail.** Whether 25.6 mm at contact feels like a good fist bump
   or a slightly awkward one is genuinely unknown. Since the human closes the residual through their
   own loop, the positional-tolerance study (no robot, no KMP, ~1 day, ≥8 participants, graded
   0/2/4/6/8 cm offsets) is what converts "beats the baselines by 1.3×" into "good enough". **It is
   the highest-value outstanding item in the project.**

### Open questions worth discussing before more capture

* Does the hold-phase creep survive a deadband, and does fixing it move the launch timing?
* `n_ref` is frozen at 120 from a 62-take single-subject corpus and is now demonstrably
  under-provisioned for pooled multi-body training (~7 points of arrival, §51). Re-provisioning is a
  **method** change requiring D1 to be re-scored identically — worth doing deliberately.
* The vertical accommodation split is confounded with commit-height placement (§52); the α re-freeze
  (functional form, not value) is the capture-side decision that would unblock it.
* Subjects 6–10: five is where LOSO becomes possible, eight to ten is where it becomes a claim.
* A facing/yaw-variation cell — still untested on two corpora.

## 56. W3–W7 tooling registry (do not rebuild)

Completes §47, which covered W1/W2 only.

| Need | Reuse | Output |
|---|---|---|
| Baseline table (`hold`/`const`/`sched`/`dist`), within-subject, both hold policies | `experiments/d2_baselines.py`; `demo12_d2` is the adapter that lets `d1_kmp.comparators` and `eval.d1_metrics` run on D2 **unmodified** | `notes/d2/baselines.json` |
| Arrival vs the observed fist on D2 (per-subject contact calibration, CA/OA onset split) | `experiments/d2_arrival.py`; `sc_index`, `demo12_sc`; metric machinery is `eval.d1_arrival`, unmodified | `notes/d2/arrival.json` |
| CA-launch vs OA-onset split (ends the three-hold-fractions problem) | `experiments/features_d2.py::onsets` | — |
| KMP fit + input ablation + hold-policy arm, both metrics in one fold structure | `experiments/d2_kmp.py` (`demo16`, `in_sep`/`in_sep_close`/`in_sep_vel3`) | `notes/d2/kmp_w5.json` (per-take rows persisted) |
| LOSO + volume-matched control + eq.26 covariance + distance-to-support | `experiments/d2_loso.py`; `support_distance` is a KD-tree reimplementation (exact) because the brute-force form in `eval.d1_folds` is O(T×N) and D2 has ~50 000 training inputs | `notes/d2/loso.json`, `notes/d2/within_subject_reference.json` |
| Accommodation split, per subject, conditioned on commit height | `experiments/d2_accommodation.py` | `notes/d2/accommodation.json` |
| Launch timing + hold-phase creep | `notes/d2/launch_timing.json` (generator is the §54 analysis; fold it into `d2_loso.py` if it is re-run) | — |
| Output-gate / deadband variants (§57) | `experiments/d2_deadband.py::apply_variant` — `none`/`hard`/`soft`/`gate`; the `gate` arm latches on **input** closing speed and is the recommended deployment form | `notes/d2/deadband.json` |
| `n_ref` sweep (§58) | `experiments/nref_sweep.py` — **PARTIAL BY DECISION**, the `n_ref=960` point and the D1 arm were killed; the JSON says so in its own `frozen.status` | `notes/d2/nref_sweep.json` |
| **Orientation channel (§61)** — geodesic scoring of output rows 3:6, the full null set (`hold`/`const`/`dist`/leaky `const_prof`), and the within-subject reactivity check on assigned `[δ, d]` | `experiments/d2_orientation.py`; `_tgt6` is the 6-row target, `_dist6` generalizes the lookup past row 3 **without editing `d1_kmp`** (D1's published code) | `notes/d2/orientation.json` |

**Four method rules earned in this phase — all the same shape, a number that looks like a result
until its null is drawn from the right place.**

1. **A loader gate needs one check that exercises the transform end to end** against an
   independently-computed quantity; counts and labels are blind to geometry (§45).
2. **A frozen criterion needs a bucket for "the effect shrank a lot but is still measurable"** (§46).
3. **`never_arrives` is a PAIRED-comparison metric** — valid comparing models on the same takes,
   invalid across different test sets, where its draw noise (~25 points) swamps any effect (§51).
   It must also be paired with **launch timing**: a model that starts early always arrives (§54).
4. **Zero is not automatically the right null.** Where any part of the output is a per-subject or
   corpus constant, the null set must include a **constant-output** arm and a **no-input** arm, or
   the model is credited for recovering the mean. Added §61, where scoring the orientation channel
   against zero alone gave a flattering 1.32° that collapsed to ~0.3° once both were added.

---

# Phase 11 — the three agenda items from §55 (added 2026-08-13)

## 57. Hold-phase creep is FIXED — by an input gate, and NOT by an output deadband

The defect (§54): the fitted map drifts **1–11 mm through the hold** where the demonstration holds
within 1.2–2.7 mm. Invisible to every RMSE number, reads as twitchy on a real arm, and trips the
10 mm launch-detection threshold.

**The trade under test** is not "does suppression reduce the bias" — it must, by construction — but
**"is there a setting that removes the creep while leaving launch timing and contact accuracy
intact?"** Late launches are the dangerous direction: the fist arrives at an arm that is not there.

LOSO, all five folds. Predictions are computed **once per fold** and every variant applied post-hoc,
so the comparison is exactly **paired** — required, since `never_arrives` is a paired-only metric
(§51).

| variant | hold bias | launch err | \|err\| | late % | appr | pos@c | never % | min_g |
|---|---|---|---|---|---|---|---|---|
| none | 6.0 mm | −67 ms | 108 | 29.0 | 21.1 | 26.0 | 50.4 | 4.1 |
| hard 5 mm | 6.0 | −67 | 108 | 29.0 | 21.1 | 26.0 | 50.4 | 4.1 |
| hard 10 mm | 0.0 | −67 | 108 | 29.0 | 21.1 | 26.0 | 50.4 | 4.1 |
| soft 5 mm | 1.0 | **+17** | 83 | **53.4** | 21.1 | 29.6 | 57.5 | 7.8 |
| soft 10 mm | 0.0 | **+67** | 100 | **72.8** | 22.3 | 33.3 | 67.7 | 11.7 |
| soft 15 mm | 0.0 | **+100** | 125 | **82.8** | 24.2 | 37.7 | 74.8 | 15.7 |
| **gate 0.05 m/s** | **0.0** | −50 | 100 | 32.8 | **21.0** | **26.0** | **50.4** | **4.1** |
| **gate 0.10 m/s** | **0.0** | **−33** | **83** | 34.1 | **21.0** | **26.0** | **50.4** | **4.1** |

### The answer: gate the output on the INPUT closing speed

**Gating removes the creep entirely, *improves* launch timing (−67 → −33 ms, |err| 108 → 83 ms), and
costs nothing** — approach RMSE, pos@contact, never-arrives and min-gap are all unchanged to the
digit. It works because it enforces a structure the demonstration already has: the operator did not
move until the human moved either.

It is also the right *kind* of fix. It reads only the **causal input**, never the model's own output,
so it is a deployment state machine rather than an output filter, and it cannot be fooled by the very
bias it is meant to suppress. The gate latches (armed once closing speed has exceeded threshold), so
hesitation behaviour after arming is left entirely to the map.

**Recommend `gate` at 0.05–0.10 m/s**, which is also the threshold already used to define the hold
elsewhere in the pipeline — one constant, not two. The one real cost: late launches rise from 29.0 %
to ~33 %, so the gate converts a few early launches into late ones while cutting the median absolute
error by 25 ms. Worth stating explicitly since late is the worse direction.

### Two traps in this table that would mislead a reader

1. **`hard 10 mm` looks free and is not.** Every column is identical to `none` — but that is an
   artifact: **the deadband threshold equals the launch-detection threshold**, so it cannot by
   construction change a metric defined as "first frame above 10 mm". The metric is blind to it. Its
   real cost is invisible here and physical: the output **jumps by 10 mm** the moment the threshold is
   crossed, which is a step command on a compliant arm — the opposite of the fluidity this seam
   exists to buy. **Do not adopt it on the strength of this row.**
2. **`hard 5 mm` does nothing** because the median hold bias (6.0 mm) is already above it. A deadband
   below the bias it targets is not a weak fix, it is no fix.

**Soft thresholding is the honest failure.** It genuinely removes the creep, and it pays for it
exactly where predicted: launch shifts from early to **late** (29 % → 53–83 % of takes late) and
pos@contact degrades 26.0 → 29.6–37.7 mm. It is the trade this experiment was designed to detect, and
it is a bad one.

**Tooling:** `experiments/d2_deadband.py` → `notes/d2/deadband.json`.

## 58. `n_ref` — NO ACTION. The §51 hypothesis does not replicate

**Question.** `n_ref` (reference points the GMR front-end compresses training demos onto) is frozen at
**120**, chosen for D1's 62 takes from *one* subject. D2 LOSO trains on **232 takes across four
bodies** against the same 120 points. §51 measured ~7 points of never-arrives across `n_ref` 120 → 600
and flagged it as under-provisioning.

**Result — LOSO, all five folds, 290 takes, input `[sep, closing speed]`:**

| n_ref | appr mm | pos@contact | never % | min_g |
|---|---|---|---|---|
| 120 | 21.1 | 26.0 | 50.4 | 4.1 |
| 240 | 20.9 | 25.8 | 55.3 | 6.0 |
| 480 | 21.2 | 25.9 | 52.7 | 5.2 |

**Flat.** Approach RMSE moves **0.3 mm** across a 4× range of `n_ref`, pos@contact **0.2 mm**, and
never-arrives wanders **non-monotonically** (50.4 → 55.3 → 52.7) well inside its own ~25-point
draw noise.

**Verdict: do not re-provision. No method change, no D1 re-issue, and the item comes off the carry
list.**

> **§51's ~7-point figure is superseded and should not be quoted.** It was measured on a **single
> control fold**; on the full five-fold LOSO it does not replicate. **The lesson is the one §51 itself
> established, applied to §51's own hypothesis:** a one-fold measurement of a high-variance metric is
> not a measurement — and `never_arrives` is precisely the statistic that section had just shown to be
> unusable across folds. The hypothesis was generated from the very number the same analysis had
> disqualified. Worth remembering as a pattern: **a caveat established in one section has to be
> applied to the speculations in that same section.**

**Run scope, stated because it was deliberate.** `n_ref = 960` and the D1 re-score were **killed
mid-run**. D2 is the current development stage, the D2 answer was already conclusive and flat, and
with no re-provisioning warranted the D1 re-score is moot — there is nothing to re-issue. The 960
point was confirmatory only and cost ~10 min/fold. **Whether D1's published numbers are `n_ref`-
sensitive remains unmeasured**, and is only worth answering if someone re-fits D1.

**Tooling:** `experiments/nref_sweep.py` → `notes/d2/nref_sweep.json` (partial by decision, with the
rationale recorded in the file).

## 59. Agenda close — where the three items landed

| item | outcome |
|---|---|
| **1. Hold-phase creep** | **FIXED** — gate the output on *input* closing speed at 0.05–0.10 m/s. Creep → 0, launch timing *improves* (−67 → −33 ms), everything else unchanged. An output deadband is the **wrong** fix (§57). |
| **2. `n_ref` re-provisioning** | **NO ACTION** — flat across a 4× range; the §51 hypothesis does not replicate (§58). |
| **3. Positional task tolerance** | **PROTOCOL WRITTEN, ready to schedule** — `notes/POSITIONAL_TOLERANCE_PROTOCOL.md`. Still the top blocker; nothing offline can substitute for it. |

**Net effect on the model:** one real defect fixed at zero cost, one speculative item closed, and the
single genuine blocker now has a runnable protocol. **The recommended deployment configuration is
`[sep, closing speed]` + a closing-speed gate at 0.05–0.10 m/s**, hold subsampled at fit time,
`n_ref` left at 120.

**The tolerance protocol carries one design change worth flagging.** The original 0/20/40/60/80 mm
offset grid predates knowing the residuals. The decision that now matters is between **26 mm (KMP)**
and **34 mm (`dist`)**, which a 20 mm step cannot resolve, so **30 mm is added to both axes**. The
protocol also names the uncomfortable possible outcome explicitly: **if `dist`'s 34 mm is also inside
tolerance, the spatial margin buys nothing perceptible and the entire case for the KMP rests on
timing.** That is a real possible result and the study is powered for it rather than against it.

---

# Phase 12 — NEXT SESSION QUEUE (written 2026-08-13) — **CLOSED 2026-08-14**

> **THE QUEUE IS CLOSED. Items 1–4 RAN; item 5 is BLOCKED AT THE EXPORT.** The status language
> in this phase ("nothing has been run", the time estimates, the entry points) is **historical**.
> Read it for the **specification and hazards each item was built against** — several fired
> exactly as written — not as a task list. Outcomes: §61 (orientation, negative), §63
> (hold/go, fails its bar), §64 (D1↔D2 delta), §62 (rate ablation, collapses), §65 (calibration,
> blocked). The follow-ups the queue generated are §68–§79.

## 60. What is left on D2, in priority order, with what each costs

**Nothing in this section had been run at the time of writing.** It is a queue, written at the
end of Phase 11 so the next session could start from a decision rather than a re-derivation. Two
of the five items are **gaps in W1–W7 rather than new work** — they were pre-registered in
`CLAUDE.md` and simply not executed — which is why they lead the list and why they needed no
fresh threshold freeze.

**The corpus-fatigue rule binds on items 3–5.** W1–W7 was declared as seven work orders.
Items 3, 4 and 5 are beyond that, so each needs its thresholds **frozen into the output JSON
before it is run**, or its result does not get quoted.

| # | Item | Est. | Pre-registered? | Why it matters |
|---|---|---|---|---|
| **1** | **Score the ORIENTATION half of the output** | ~15–25 min | **Yes** — implied by the frozen I/O spec | The featurizer emits a **6-row** correction (3 position + 3 rotvec) and **every metric consumes `d[0:3]` only**. `d1_kmp._tgt` returns position; `eval.d1_metrics.score` takes a (3,T) displacement. So the model predicts an orientation correction that **has never been evaluated on either corpus**. Measured magnitude at contact: median **2.7–4.2°** per subject, p90 5.1–7.0°. Small — but "small" is an assumption until scored, and fist-bump orientation is **task-defined** (square-to-user), not free like the baton's roll. |
| **2** | **Input ablation on the H CELL specifically** | ~45–75 min | **Yes** — threshold already frozen at **≤ 0.5** | W5 scored `[sep]` vs `[sep, closing]` **pooled across all cells**. `CLAUDE.md` pre-registers the hesitation test as **two-part**: (a) *in-training* — can the map represent hold/go at all? metric = EE speed during hesitation ÷ EE speed at matched separation on non-hesitation takes, **1.0 = no differentiation, pass at ≤ 0.5**; (b) *held-out*. **D1 could only run (b) and it was uninterpretable because (a) was never true** — the operator never demonstrated the differentiation. D2's operator was instructed to stop when the fist stops, so **this is the first corpus on which (a) is answerable**, and it is the sharpest remaining test of the velocity channel. 30 takes (6 × 5 subjects). |
| **3** | **D1 ↔ D2 delta** | ~60–90 min | No — freeze first | D1 is **retained specifically because it is the only corpus where this delta is measurable** (world-fixed preset commit vs derived commit), and the model-side delta has never been computed. The standoff half is done (§49); this is the rest. **Hazard: the label dialect.** D1 emits its `/cell_label` **12–62 µs AFTER** the commit event where D2 emits it **7.5 s BEFORE**, so the D2 pairing rule silently drops a D1 take. Any dual-corpus loader must carry both dialects. Tail risk if the frames do not reconcile cleanly. |
| **4** | **26 Hz / 50 ms rate ablation** | ~45–60 min | No — freeze first | Carried forward from Tier 1.1 and **still decision-gating**. On D1 the velocity advantage **inverted** under degradation (−27 ms vs +133 ms clean), and the lookup was never scored at the degraded rate. **D2 is a Vicon corpus**, so this is a **simulated bound, not a measurement** — say so. If the closing-speed channel collapses at deployment rate, the arrival result is a **Vicon-only claim** and the contribution has to be argued on placement and covariance honesty instead. Both are real claims; only one is currently written. Standing rule: **re-derive both channels from the degraded stream; never decimate a clean derivative** (mixing cost +8.8 mm on track C). |
| **5** | **Calibration-export reader (C0/C1/C2 on the five D2 calibration bags)** | ~2–3 hrs | No — freeze first | Blocks **W7's `functional_reach_mean` regression** (§52 recorded it as BLOCKED, not substituted) and the independent per-subject α evidence. `experiments/dataset_calibration.py` reads **bags**; D2 ships **exports**, and the calibration exports carry **no `/commit_event`** so the take-window filter empties them silently (they were exported `--full`). Largest item, and the only one where the estimate could grow materially if the calibration export is not structurally like the demo export. **Head height must NOT be substituted for reach** — §22 measured approach-axis reach shape as orthogonal to stature, so it is a known-bad proxy that would manufacture a null. |

**Recommended first sitting: items 1 + 2 together, ~1–1.5 hrs.** They close both gaps that
`CLAUDE.md` specified and W1–W7 did not run, they need no new pre-registration, and they are
independent of each other and of everything else in the queue.

**Not in this queue, and deliberately so:**

* **Positional task tolerance** — protocol written (`notes/POSITIONAL_TOLERANCE_PROTOCOL.md`),
  still the **top blocker**, but it is a **capture task, not an analysis task**. No robot, no
  KMP, ~1 day, ≥ 8 participants. Nothing offline substitutes for it, and until it runs every D2
  number is a **margin over a baseline**, never an absolute pass/fail.
* **Facing / yaw cancellation** — untested on **two** corpora now. D2 recorded no
  facing-variation cell, so **there is no instrument for it in this data**. Either add it at
  subjects 6–10 or state it as a permanent scope limitation. It is not an analysis item.
* **Subjects 6–10** — five is where LOSO becomes possible; eight to ten is where it becomes a
  claim. A capture decision, informed by the above but not blocked on any of it.
* **α's re-freeze** — a capture-side decision about functional form. **This workspace reports
  the finding and does not patch the data** (D2-6). Not queueable here.

---

# Phase 13 — the queue, item 1 (2026-08-13)

## 61. The ORIENTATION half of the output, scored for the first time — a NEGATIVE result

**Status: RUN. `experiments/d2_orientation.py` → `notes/d2/orientation.json`.**

### What was wrong, and for how long

The featurizer has always emitted a **six-row** correction — rows 0:3 the EE's position
displacement from the commit origin, rows 3:6 the rotation-vector correction against the commit
orientation. **Every metric in this workspace consumes `d[0:3]`.** `d1_kmp._tgt` returns the
position rows; `eval.d1_metrics.score` takes a `(3, T)` displacement. So rows 3:6 were computed,
carried through every fit and every experiment, and dropped at the scorer.

**W1–W7 therefore reported a model whose orientation output had never been scored — on either
corpus.** This was not a new work order: the I/O spec frozen in the ARCHITECTURE UPDATE says
*"output: a small correction (position + orientation) relative to the commit pose"*. The
orientation half was specified and simply not executed, which is why it needed no fresh
threshold freeze.

### Frozen before running

* **Metric: full-SO(3) geodesic**, not the roll-free S² axis metric — fist-bump orientation is
  task-defined (square to the user); roll-free is a **baton** property (track-C invariant 6).
* **Window: the POSITION-defined approach onset**, unchanged. A separately-defined orientation
  window would not be comparable to any published number.
* **Interest bar: `frac_err_rot_approach` ≤ 0.7.** Below it the channel carries content worth
  modelling; above it the honest report is *"empty"*, not *"accurate"*.
* **No absolute-degree pass/fail is claimed.** The angular analogue of positional task tolerance
  has never been specified, let alone measured.
* **Rotation-vector averaging is linear** in the GMR reference, the lookup and the KMP mean.
  Valid at a few degrees; stated because it would NOT hold for large corrections.

### The result

There is very little to model: the demonstration asks for **2.7–4.2° median at contact**
(p90 5.1–7.0°) across the five subjects.

| condition | approach | `frac_err` | @contact | paired vs KMP @contact |
|---|---|---|---|---|
| **KMP `[sep, closing]`** | **1.50°** | **0.669** | **2.20°** | — |
| `dist` (1-D lookup, no learning) | 1.68° | 0.746 | 2.38° | −0.29°, wins 74.5 %, CI [−0.40, −0.23] |
| `const` (one mean rotvec) | 1.86° | 0.822 | 3.00° | −0.81°, wins 81.4 %, CI [−0.93, −0.62] |
| *`const_prof` — **LEAKY diagnostic*** | *1.77°* | *0.769* | *2.40°* | *−0.15°, wins 62.1 %, CI [−0.26, −0.07]* |
| `hold` (stay at commit) | 2.31° | 1.000 | 3.45° | −1.32°, wins 87.9 %, CI [−1.44, −1.12] |

**The `const_prof` row is the one that decides this, and it is NOT a comparator.** It is the
mean correction over **fractional time**, using **no input at all** — and it is indexed on the
**test take's own duration**, which is exactly the oracle leakage the D1 `sched` baseline was
caught on (*"never index a timing baseline on the test episode's own duration"*). It is flagged
in the output JSON and quoted only as a diagnostic, answering one question: **how much of this
channel is an open-loop stereotyped time-course?** Answer: nearly all of it. An open-loop
profile lands **within 0.15°** of the learned map.

**Against the legitimate comparator set the KMP's margin is ~0.3° on a ~3.4° correction — about
8 % of the channel.**

### Why the bar being met is not a result

`frac_err_rot_approach` = 0.669 against a bar frozen at 0.7 — **met pooled**, and reported as
met. But **two of five folds fail it** (span 0.582–0.782), and the pooled figure does not
survive contact with the baseline table above. **This is the intermediate bucket the `n_ref`
episode established the need for** (§58, and method rule 2 from §55): *bar satisfied,
substantively marginal*. Recording it as "CARRIES CONTENT" on the strength of 0.669 would have
been the same error in a new channel.

**The 1.32° gain over `hold` that a first read of this table suggests is mostly the map
recovering the MEAN correction, not reacting to anything** — `const` alone closes a third of it.
That is the zero-correction hazard arriving in the orientation channel, and the reason the
constant nulls had to be added: with only `hold` (zero) as the null, a constant-output regressor
looks like skill. **Track C's finding, in a new channel, caught by the same instrument.**

### One finding that points the other way, and is parked rather than claimed

Regressing the contact orientation on the **exogenously assigned** `[δ, d]`, **within subject**
— both §23 guards satisfied by construction, since the target is already relative to commit
(de-tautologized) and the fit is blocked per person — finds real structure on **one axis**:

| subject | R² ax0 | ax1 | ax2 | constant component | varying component |
|---|---|---|---|---|---|
| D2_01 | 0.147 | 0.300 | 0.219 | 3.54° | 2.39° |
| D2_02 | **0.639** | 0.048 | 0.142 | 2.83° | 2.21° |
| D2_03 | **0.720** | 0.140 | 0.160 | 2.72° | 2.68° |
| D2_04 | 0.233 | 0.083 | 0.118 | 2.14° | 1.89° |
| D2_05 | **0.498** | 0.176 | 0.200 | 3.10° | 2.49° |

Axis 0 is rotation about the commit-frame +X, i.e. **about the approach direction**. So there is
**task-driven content in this channel that the frozen input spec largely fails to extract** —
δ moves the commit, the frame is commit-relative, and the model sees only `[sep, closing]`.

**Three reasons this is parked and not claimed.** It is **heterogeneous** (0.15–0.72 across five
bodies); **δ is confounded with bearing by design** (D2-7 #1), so "responds to displacement" and
"responds to bearing" are not separable; and **roughly half the correction is a per-subject
constant** (mean vector 2.1–3.5° against a varying component of 1.9–2.7°), which is identity,
not learnable zero-enrollment content.

### Two clean secondary results

* **No orientation creep during the hold** — model 0.20° against the demonstration's 0.22°. So
  §57's input closing-speed gate covers this channel unmodified; no separate fix is needed.
* **Carrying orientation costs the position channel 25.6 → 26.4 mm at contact** (approach
  20.6 → 20.7 mm). Fitting a 6-D output changes the GMM/GMR reference, which is built jointly
  over inputs and outputs, so the position numbers from this fit are not guaranteed identical to
  §51's. The shift is **inside the −2.9 to +3.8 mm identity band** W6 established, so it is not
  distinguishable from noise — but it is real and is stated rather than rounded away.

### What this changes

**Nothing in §55 needs revising.** The seam's case rests on **position and timing**, exactly as
recorded, and it never rested on orientation. What changes is that a channel which would
otherwise have sat unexamined in a write-up is now **closed with a measurement instead of an
assumption**. The honest form for any future statement about this model's orientation output is:
*the correction is ~3° and is dominated by a stereotyped profile; the learned map contributes
~0.3° of it; no tolerance study exists to say whether either number matters.*

**Consistent with the D1 precedent rather than contradicting it.** CLAUDE.md's gate revision
retired orientation thresholds because a bolted prop leaves 1.51° at contact and 0.04° at
commit. D2 has roughly twice as much to explain (3.45°), presumably because the derived commit
**re-yaws per take** where D1's preset did not — but twice a very small number is still a very
small number.

---

# Phase 14 — the queue, items 2–5 (2026-08-14)

*All four remaining queue items were taken up. **Three ran and one is blocked at the
export.** Two of the three change how §55 should be quoted, and one of those is the
most consequential result since W6. Items 3–5 were beyond the seven declared work
orders, so each carries thresholds frozen into its output JSON before it was run
(the corpus-fatigue rule).*

## 62. Item 4 — THE CLOSING-SPEED ARRIVAL ADVANTAGE COLLAPSES AT DEPLOYMENT RATE ⚠ decision

`experiments/d2_rate_ablation.py` → `notes/d2/rate_ablation.json`. LOSO, five folds,
290 takes, both metrics, `hold` and `dist` scored at both rates — **the head-to-head Tier
1.1 specified and neither corpus ever ran.**

| | approach RMSE | pos@contact | never-arrives |
|---|---|---|---|
| **clean 240 Hz** | | | |
| `kmp [sep]` | 21.3 mm | 27.7 mm | 64.2 % |
| `kmp [sep, closing]` | 21.1 mm | 26.0 mm | **50.4 %** |
| `dist` | 29.3 mm | 37.5 mm | 84.5 % |
| `hold` | 63.7 mm | 103.5 mm | 100 % |
| **degraded 26 Hz / 50 ms** | | | |
| `kmp [sep]` | 21.3 mm | 26.6 mm | 57.1 % |
| `kmp [sep, closing]` | 21.8 mm | 27.9 mm | **58.0 %** |
| `dist` | 27.8 mm | 36.0 mm | 68.6 % |

**The closing-speed channel's arrival advantage goes from +13.7 points to −0.9 points.**
Sign inverted. Frozen verdict: **COLLAPSES** (the bar was half the clean gap, 6.9 points).
This reproduces D1's inversion (−27 ms against +133 ms clean) on a **five-body** corpus,
so it is no longer a single-subject curiosity.

**Placement is untouched.** Approach RMSE moves 21.1 → 21.8 mm and pos@contact 26.0 →
27.9 mm. **The KMP still beats `dist` decisively at both rates** (21.8 vs 27.8 mm approach;
58.0 vs 68.6 % never-arrives degraded). What degrades is specifically the *velocity
channel's* contribution, not the learned map.

**Three consequences, and the first one is a correction to §55.**

1. **§55 quotes a within-subject number inside a table headed "unseen person".** The
   "never-arrives 70.4 % → 25.9 %, a 44.5-point gap" is the **W5 within-subject fit on
   D2_03**. The **LOSO** gap is **13.7 points** — the closing-speed advantage is ~3×
   smaller across bodies than within one. This run's clean arm reproduces
   `notes/d2/loso.json` exactly (`[sep,closing]` 50.4 % vs published per-fold ~51 %,
   `dist` 84.5 % vs ~85 %), so the discrepancy is a quoting error in §55, not a
   disagreement between runs. *This was caught because the ablation's frozen bar was
   written from §55 and then failed to match the measured clean arm — the parity check
   is what exposed it.*
2. **The arrival result is a Vicon-rate claim.** Stated plainly: at a simulated
   deployment rate the closing-speed channel buys nothing on arrival. **D2 is a Vicon
   corpus, so this is a simulated bound, not a measurement of any tracker** — but it is
   now measured on both corpora and in the same direction.
3. **The contribution rests on placement and covariance honesty**, which both survive.
   Those were always real claims; §55 leads with the timing one, and that ordering should
   change.

**Carried confound:** a 50 ms input delay partially compensates the 240–270 ms operator
lag, which is why `[sep]`-alone *improves* under degradation (64.2 → 57.1 %). Read as a
direction, not a calibrated estimate. Both input channels were re-derived from the
degraded stream through the same `closing_speed_d2` the clean arm uses — never a
decimated clean derivative.

## 63. Item 2 — the H-cell hold/go test FAILS its pre-registered bar, and the sub-threshold takes are the wrong ones

`experiments/d2_hesitation.py` → `notes/d2/hesitation.json`. Threshold **≤ 0.5 was frozen
in CLAUDE.md before D2 was recorded**; no new freeze was required.

| row | ratio (median) | reading |
|---|---|---|
| **null** (non-H, matched window) | **1.060** (p10–p90 0.997–1.109) | the metric is **calibrated** — a non-hesitation window scores 1.0 as designed |
| **`demo`** — the recorded EE | **0.592** | **FAILS the ≤ 0.5 bar** |
| `dist` | 0.033 | **tautological — see below** |
| `kmp [sep, closing]` in-training | 0.289 | not interpretable |
| `kmp [sep]` in-training | 0.094 | not interpretable |

**The demonstration differentiates, but not enough.** 0.592 against a tight null of 1.060
is real differentiation — a genuine improvement on D1, where the ratio was ~1.0 and the
operator never demonstrated hold/go at all. **The protocol instruction partly worked.** But
it does not clear the bar, so **part (a) fails and part (b) remains uninterpretable** for
the same structural reason it was on D1.

**Two findings that matter more than the headline number.**

1. **The pre-registered metric is DEGENERATE as a model comparator.** Any map that is a
   pure function of separation emits ~0 output speed whenever separation is frozen, so it
   scores ~0 **without having detected anything**. `dist` — a 1-D lookup with no timing
   input whatsoever — "passes" at **0.033**. The standing rule fired exactly as written:
   *when a trivial baseline wins one metric and loses the rest, suspect the baseline.* The
   ratio remains **valid for the demonstration row**, which is the pre-registered question;
   model rows must be read through `diff_err_vs_demo`, where the arms are separated by
   0.02–0.05 on n = 11 and are **indistinguishable**.
2. **The takes with genuine sustained hesitations are the ones showing NO differentiation.**
   Post-hoc split at the pre-registered reaction floor: pauses **< 250 ms** give a demo
   ratio of **0.427**; pauses **≥ 250 ms** give **1.343** (n = 3). This **inverts** the
   reaction floor's prediction, and the mechanism is that a brief dip in fist closing speed
   is part of one smooth *coupled* deceleration — the EE slows because the operator is
   tracking the fist, not because hold/go was demonstrated. **The pooled 0.592 is a mixture
   of two populations that mean opposite things**, and on the genuine hesitations the
   operator ploughed on. Declared post-hoc and hypothesis-generating; n on the long side
   is 3.

**Coverage is the limiting factor, and it is structural.** Only **11 of 30** H takes have a
sustained **post-launch** pause. Under a CA-led protocol with a distance-keyed launch, a
hesitation that lands before the robot launches is **absorbed by the hold the robot is
already performing** — there is no output-side event to differentiate. **D2_01 contributes
6 of the 11**, so the pooled median is largely one subject.

**Consequence for capture, not for modelling:** testing hold/go needs the pause to occur
**after** the robot has launched, which means cueing the hesitation on the *robot's* state
rather than at a fixed point in the human's approach. That is a protocol change, and it is
the one thing that would make this test answerable.

## 64. Item 3 — the D1 ↔ D2 delta: the margin over `dist` is preserved and slightly larger

`experiments/d1_d2_delta.py` → `notes/d2/d1_d2_delta.json`. **Assembled from frozen
artifacts, neither corpus re-fitted** — both were already scored through the same two
modules at the same hyperparameters, and regenerating D1 risks drift from its canonical
numbers.

Matched on input spec, because D1's published velocity arm uses the 3-D **vector** and D2's
frozen spec is the **scalar** — W5 ran `[sep,vel3]` for exactly this parity:

| | frac_err | shape_r | approach RMSE | pos@contact ÷ demonstrated |
|---|---|---|---|---|
| D1 `[sep]` | 0.341 | 0.976 | 26.7 mm | 0.500 |
| D2 `[sep]` | 0.328 | 0.955 | 22.5 mm | 0.401 |
| D1 `[sep,vel]` | 0.311 | 0.982 | 23.0 mm | 0.338 |
| D2 `[sep,vel3]` | 0.264 | 0.967 | 19.4 mm | 0.360 |
| D1 `dist` | 0.422 | 0.965 | 33.8 mm | 0.513 |
| D2 `dist` | 0.454 | 0.922 | 33.5 mm | 0.496 |

**The robust statement is the within-corpus margin over `dist`**, because it is the only
comparison not exposed to the cross-corpus confounds — both terms are measured on the same
takes by the same scorer:

> **D1: frac_err +0.111, RMSE +10.7 mm. D2: frac_err +0.166, RMSE +13.0 mm.**

**The learned map's advantage over no-learning did not shrink when the corpus went from one
body to five and from a preset commit to a derived one. It grew slightly.**

**Nothing here is identified.** D1 is one subject, one session, one operator on a preset
commit; D2 is five subjects on a derived commit. Person, session, operator, cell design,
sender fix, input spec and commit rule all move together. The matched-pair frac_err deltas
(−0.014 and −0.047, favouring D2) are quotable as *"the correction became more predictable
relative to its own size on the newer corpus"* and **not** as *"the derived commit caused
it."*

`never_arrives` is **excluded** — it is a paired metric (§51) and D1/D2 are different test
sets, which is precisely the invalid use.

*One error caught and corrected in this file rather than shipped: the first version
normalised pos@contact by 231 mm on D1 (a stance-shift **range**) and 105 mm on D2
(demonstrated **travel**) — two different constructions, which made D2 look ~0.13 worse for
a purely definitional reason. Both sides now use each corpus's own `hold_approach_mm` from
the same scorer.*

## 65. Item 5 — BLOCKED AT THE EXPORT. The six-step structure is not in the calibration bags

**Not a costing miss — the instrument is absent.** `calibration invariant 1` keys steps by
**index-in-order across writer stop/start boundaries**. Measured on the five exported
calibration bags:

| | writer gaps (> 0.05 s) | duration | sustained still-episodes |
|---|---|---|---|
| D2_01 | **1** | 362.2 s | 11 |
| D2_02 | **1** | 216.8 s | 9 |
| D2_03 | **1** | 175.8 s | 8 |
| D2_04 | **1** | 166.0 s | 6 |
| D2_05 | **1** | 172.1 s | 5 |

**One gap, not five, on every subject** — so the six segments the invariant depends on do
not exist in the export. And the obvious fallback does not work either: **still-episode
counts range 5 to 11**, so a motion-based segmenter would assign the six steps differently
per subject **with no ground truth to check against**.

**This was not built, deliberately.** A speculative segmenter would produce
`functional_reach_mean` values that feed W7's reach regression and the independent α
evidence — manufacturing exactly the class of artifact this workspace exists to catch, on
the covariate that is the recruitment axis. **Head height must not be substituted either**
(§22: approach-axis reach shape is orthogonal to stature, so the proxy manufactures a null).

**The fix is capture-side and is already an open item.** Track-D open item 2
(`calibration_manifest.json` at record time) has been open since 2026-07-29. Either:

* **re-export the calibration bags preserving the writer segments** (cheapest, the bags are
  in the capture workspace and are the authoritative source), or
* **ship a `calibration_manifest.json`** with step names, order and time boundaries.

Until one lands, **W7's `functional_reach_mean` regression stays BLOCKED**, and §52's
record of it as blocked-not-substituted stands unchanged.

*Salvage: the step-2 quantity is not lost.* Each subject's preferred bump height is already
recorded in CLAUDE.md D2-6 (own α 0.7320 / 0.6829 / 0.7211 / 0.7107 / 0.6128), extracted
capture-side. So the **α finding is unaffected** — what is blocked is reach shape, which is
a different measurement and the one §22 showed cannot be proxied by stature.

## 66. Phase 14 close — what changed, and what §55 should now say

**Ran:** items 2, 3, 4. **Blocked:** item 5, at the export.

**The single most important change: the seam's case should now lead with placement, not
timing.** §55 leads with the closing-speed arrival result. That result is (a) ~3× smaller
across bodies than the within-subject figure §55 quotes, and (b) **gone entirely at a
simulated deployment rate**. What survives both is placement — 20.6 mm approach, 25.6 mm at
contact, a 1.3–1.6× margin over `dist` that is **stable across corpora** (§64) and **stable
across sensing rates** (§62) — together with covariance honesty and the no-identity-cliff
result.

**Three things are now known not to be reachable on this corpus, and all three are capture
problems:**

1. **Hold/go** — needs the hesitation cued on the robot's state, so the pause lands after
   launch. Currently 11 of 30 takes carry any instrument at all.
2. **Reach shape** — needs a calibration re-export or manifest.
3. **The velocity channel at deployment rate** — needs a corpus recorded on the deployment
   sensor, or the claim stays a simulated bound.

**Unchanged:** every §55 placement number, §51's no-identity-cliff, §46's standoff
cancellation, §57's creep fix, §61's orientation negative. **Positional task tolerance
remains the top blocker** and nothing offline substitutes for it.

## 67. SCOPE DECISION (2026-08-14) — deploy live on Vicon; tracker transfer is future work

**Decided by Eric.** The P2 sensing fork in `notes/FORWARD_PLAN_2026_08_14.md` is resolved
as **option 1: run the KMP live on Vicon.** Transfer to other tracking modalities
(camera/markerless) is **deferred to future work**, not abandoned.

**What this changes.** §62 measured the closing-speed channel's arrival advantage collapsing
at a simulated 26 Hz / 50 ms. Under a Vicon deployment that degradation **is not on the
critical path** — the live system runs at the rate the model was trained on, so the timing
result transfers as measured and §62 becomes a **documented bound on future tracker work**
rather than a live constraint.

**What this does NOT change.** §62's two other consequences stand:

1. **§55 still needs correcting.** The 44.5-point closing-speed gap is within-subject; the
   LOSO gap is **13.7 points**. That is a cross-*body* shrinkage and has nothing to do with
   sensing rate, so it survives this decision intact.
2. **Placement remains the more robust leg of the claim** — it is stable across corpora
   (§64) *and* across rates (§62), where timing is stable across neither.

**What it makes load-bearing.** With markerless deferred, the live trial is the next real
evaluation, and **positional task tolerance becomes its prerequisite rather than a parallel
task** — without it the trial yields another set of margins with no absolute reading and its
subjective measures have nothing to calibrate against.

**Standing scope condition to carry on every live result:** *the timing contribution is
demonstrated at Vicon rate and is not claimed to transfer to a lower-rate or markerless
tracker; §62 is the measured bound and it predicts the advantage does not survive.*

## 68. Is `dist` a fair reference? — the audit says YES for its class, and raises a sharper question

`experiments/d2_dist_audit.py` → `notes/d2/dist_audit.json`. Every D2 headline is quoted as
a margin over `dist`, so the baseline's validity is load-bearing. **Baseline-validity
diagnostic — no threshold here decides anything about the KMP.**

### How `dist` actually works

Built fresh inside every fold from the training takes only (`d1_kmp.comparators`):

1. Pool every training frame as `(‖sep‖, EE displacement from commit)`.
2. Bin `‖sep‖` into **40 equal-width bins**; take the **mean** 3-D displacement per bin.
3. Predict by linear interpolation of that table at the test take's `‖sep‖`.

It is a **stateless 1-D function of scalar separation**. It has **no timing knowledge, no
velocity, no direction, no per-subject term**, and it never sees the test take's contact
time. That is what makes it the honest "no-learning" competitor: it captures *"the closer
the fist, the further the arm has moved"* and nothing else.

### The audit — five checks, LOSO, 290 takes

| check | result | reading |
|---|---|---|
| **Irreducible 1-D bound** (conditional mean of the target given `‖sep‖`, 60 quantile slices) | **29.1 mm** vs `dist`'s **29.3 mm** | **`dist` is within 0.6 % of the best achievable by ANY separation-only predictor** |
| Bin-count sweep, 10 → 320 | 29.4 → 29.1 mm | resolution is **not** what is being measured; the published 40 is fine |
| Bin occupancy | median **1204** samples/bin, min 26, **0 empty** | no thin bins, no silent interpolation across gaps |
| Queries outside table range (silently clamped by `np.interp`) | **0.00 %** | no hidden extrapolation |
| Bin **median** instead of mean | 28.1 mm | the published mean is handicapped by **1.2 mm** — small, and in the conservative direction |

**Verdict: `dist` is a legitimate, near-optimal reference for its model class.** It is not a
strawman, it is not under-resolved, and it is not being extrapolated. The margin over it is
real.

### But the margin is DIMENSIONALITY, not learning — and that needs saying

`dist` sees the **scalar** `‖sep‖`; the KMP sees the **3-D separation vector** plus closing
speed. So the `dist` → KMP gap bundles *scalar→vector* with *table→kernel*. Splitting them
with a **3-D k-NN lookup on the separation vector** — still no timing, no covariance, no
reference trajectory:

| 3-D k-NN, approach RMSE | |
|---|---|
| k = 1 | 32.0 mm |
| k = 5 | 27.7 mm |
| k = 20 | 24.0 mm |
| k = 100 | 22.4 mm |
| **k = 500** | **21.7 mm** |
| *KMP `[sep, closing]`, same folds* | *21.1 mm* |

**On approach RMSE, essentially the whole margin over `dist` is the scalar→vector change.**
A crude 3-D neighbour average lands within ~0.6 mm of the KMP.

**Two honest qualifications, in both directions.** k-NN at k = 500 over ~200 k training
samples is a wide smoothing kernel — that is Nadaraya–Watson regression in all but name, so
calling it "no learning" flatters the comparison; the meaningful contrast is *the KMP's
specific machinery* (GMR reference, kernel mean, eq. 26 covariance) against *a generic
non-parametric regressor*, and on this axis the machinery buys little. Conversely, **this
tests approach RMSE only.** The k-NN arm has **no covariance estimate at all**, so the
"degrades and says so" result (§51) has no counterpart in it, and its **arrival behaviour is
unmeasured** — which is where `dist` fails hardest (84.5 % never-arrives) and where a
stateless spatial average has no obvious mechanism to do better.

### What this changes about how results are quoted

* **Keep quoting the margin over `dist`** — the audit vindicates it. But describe it as
  **"what a scalar-keyed lookup cannot do"**, not as **"what learning buys"**.
* **The placement margin is NOT evidence that the KMP's machinery earns its place.** On
  approach RMSE a 3-D k-NN matches it. The claims that remain KMP-specific are **covariance
  honesty**, **arrival**, and **cross-body transfer** — none of which k-NN was tested on.
* **Open, and it should be answered before the live trial:** score the 3-D k-NN arm through
  the **arrival metric and the LOSO covariance test**. If it also matches there, the case for
  the KMP over a simpler regressor is thin and the contribution is the *framing* (commit-
  relative seam, derived commit, zero enrollment) rather than the estimator — which is a
  defensible result, but a different one from the one currently written. Pre-register and
  freeze before running.

## 69. THE KMP'S MACHINERY DOES NOT EARN ITS PLACE OVER A k-NN REGRESSOR ⚠ decision

> ## ⚠ HEADLINE WITHDRAWN 2026-08-14 — see **§75**. This section scored the **UNGATED** KMP.
>
> The deployment configuration includes the §57 closing-speed gate. With it: **creep 5.95 → 0.00 mm**
> (a decisive KMP win over the k-NN's 1.92) and **launch error −67 → −33 ms** (an exact tie). Two of
> the four columns credited to the k-NN below flip or tie. The accurate statement is *"a k-NN is
> competitive on accuracy and arrival; the KMP wins creep, smoothness and calibrated uncertainty"* —
> **not** that the machinery fails to earn its place. The comparison tables below are otherwise
> correct and are retained.

`experiments/d2_knn_full.py` → `notes/d2/knn_full.json`. LOSO, five folds, 290 takes, the
**full** metric set. Follows §68, which found the `dist` margin was dimensionality rather
than learning **on approach RMSE alone** — this closes the gap by scoring every column.

**Deliberately tilted toward the baseline:** `k` is oracle-selected on the data it is
evaluated on, while the KMP runs on hyperparameters **frozen from D1 and never tuned on D2**.
Both arms get the same two input specs, folds, hold policy, grids and pooled `r_bar`.

| arm | approach | pos@contact | never-arr | **creep** | **launch** | late % | ρ(unc,err) |
|---|---|---|---|---|---|---|---|
| `kmp [sep]` | 21.3 | 27.7 | 64.2 % | 3.0 mm | −50 ms | 27.2 | 0.15 |
| **`kmp [sep,closing]`** | **21.1** | **26.0** | **50.4 %** | **6.0 mm** | **−67 ms** | **29.0** | **0.13** |
| `knn [sep,closing]` k=20 | 23.7 | **24.7** | **31.4 %** | 2.1 mm | −17 ms | 40.3 | 0.14 |
| `knn [sep,closing]` k=100 | 21.8 | **24.8** | **43.8 %** | **1.9 mm** | **−33 ms** | 34.1 | 0.08 |
| `knn [sep,closing]` k=500 | **20.8** | 26.1 | 58.4 % | 1.6 mm | −50 ms | 31.4 | 0.12 |
| `dist` | 29.3 | 37.5 | 84.5 % | 1.3 mm | −67 ms | 26.9 | — |
| `hold` | 63.7 | 103.5 | 100 % | 0.0 mm | — | — | — |

### The finding

**A generic k-NN regressor matches or beats the KMP on every column that matters, and the
oracle-k caveat does not rescue it — a single `k` does the job.** At **k = 100**:

| | KMP | k-NN k=100 |
|---|---|---|
| pos@contact | 26.0 mm | **24.9 mm** |
| never-arrives | 50.4 % | **43.8 %** |
| hold creep | 5.9 mm | **1.9 mm** |
| launch \|err\| | 108 ms | **67 ms** |
| approach RMSE | **21.1 mm** | 21.8 mm |
| `frac_err` | **0.332** | 0.339 |

The KMP retains a **0.7 mm** approach-RMSE edge and a marginally better perpendicular miss.
Everything else goes the other way.

### My prediction was wrong, and the direction matters

I expected the k-NN to fail on **hold-phase creep** and **launch timing** — a stateless
neighbour average has no hold state, and low `k` is spatially noisy. **It does the opposite:
creep 1.9 mm against the KMP's 5.9 mm, and launch error 67 ms against 108 ms.**

The mechanism is legible in hindsight. During the hold, a k-NN's neighbours are
overwhelmingly other hold frames, whose displacement is ~0, so it predicts ~0 **for free**.
The KMP's creep comes from the GMR reference and kernel smoothing pulling the output off
zero — which is exactly the defect §57 had to add an input gate to suppress. **The k-NN does
not need §57's gate.** That gate was recorded as a fix at zero cost; against this comparator
it is a fix for a problem the simpler estimator never had.

### Uncertainty honesty is a wash, and neither is usable per take

Every ρ lands between **0.06 and 0.15**. The eq. 26 covariance does **not** rank per-take
error better than a k-NN's local target variance, and **neither ranks it usefully at all**.

**This does not refute §51.** §51 claimed *coarse off-support* behaviour — covariance ×8123
on a held-out block against error ×2, versus volume-matched controls — not per-take error
ranking. What it does establish is that **the covariance is not usable as a per-take
confidence signal**, which is the form a deployed robot would want ("am I unsure *right
now*?"). **Still untested:** whether the k-NN's distance-to-k-th-neighbour reproduces §51's
*fold-level* off-support spike. It very likely does, since it is literally a
distance-to-support measure — which would close the last KMP-specific gap.

### What this changes

**The contribution is the FRAMING, not the estimator.** What survives intact and is genuinely
this project's:

* the **commit-relative seam** (DMP to commit, learned map from commit to contact),
* the **derived per-subject commit**, which cancels standoff 3.8× with lateral cancellation
  essentially perfect (§46),
* **zero per-user enrollment** — the body reaches the model through one channel,
* the **evaluation apparatus** — arrival against the observed fist, `hold` as a mandatory
  baseline, the paired/unpaired discipline on `never_arrives` (§49, §51),
* **no identity cliff across five bodies** (§51) — which is a property of the *framing*, and
  should be re-checked on the k-NN arm before being claimed as KMP-specific.

**What does not survive as written:** "the learned KMP beats non-learned alternatives" — it
beats `dist`, a scalar-keyed table, and does not beat a vector-keyed neighbour average.

**Two honest counterweights.** (i) k-NN at k = 100 over ~200 k stored samples *is*
Nadaraya–Watson regression — this is "a simpler learned regressor wins", not "learning is
unnecessary"; `hold` and `dist` remain far behind, so the *reactive map* concept is
vindicated even as the *KMP specifically* is not. (ii) The KMP was never tuned on D2, and
`n_ref` is frozen at 120 from a 62-take single-subject corpus (§58 found it flat, but on the
arrival metric it had already disqualified for that use). **A tuned KMP might close the gap —
that is a real possibility and it has not been tested.**

### Recommended before the live trial

1. **Score the k-NN through §51's fold-level covariance gate** (distance-to-k-th-neighbour vs
   volume-matched controls). If it matches, the estimator claim is fully closed.
2. **Decide the deployment estimator on grounds other than these metrics** — smoothness under
   control, latency, memory, and behaviour off-support all differ and none is scored here.
   A k-NN stores the corpus and queries at control rate; the KMP is a fixed-size model.
3. **Do not re-frame the paper around the estimator.** Re-frame it around the seam, the
   derived commit and the evaluation method — all of which are stronger than the estimator
   result and none of which this finding touches.

## 70. The covariance gate — the ONE property that stays KMP-specific

`experiments/d2_knn_covariance.py` → `notes/d2/knn_covariance.json`. Replicates §51's gate
exactly — same five LOSO folds, same `N_CONTROL=3` volume-matched holdouts, same seed — and
scores three uncertainty channels through it.

| fold | error ×<br>(KMP) | **eq.26 ×** | error ×<br>(k-NN) | k-NN dist-k × | k-NN var × | support-dist × |
|---|---|---|---|---|---|---|
| D2_01 | 0.98 | 1.2 | 1.12 | 0.92 | 1.20 | 0.86 |
| D2_02 | 0.96 | 1.2 | 0.94 | 1.00 | 1.08 | 1.14 |
| D2_03 | 1.18 | 1.4 | 1.22 | 1.15 | 0.85 | 1.08 |
| D2_04 | 0.86 | **2.6** | 0.93 | 1.75 | 1.12 | **2.05** |
| D2_05 | 1.14 | **5.3** | 1.10 | 2.08 | 1.07 | **3.12** |

**Amplification** — the gate proper, uncertainty rise ÷ error rise. *A rise alone is not the
result; difficulty alone produces that. The claim is that uncertainty rises **faster** than
the error it is meant to warn about.*

| channel | median | range |
|---|---|---|
| **`kmp_eq26`** | **1.29** | **1.18 – 4.65** |
| `knn_distk` | 1.06 | **0.82** – 1.90 |
| `knn_var` | 1.07 | **0.69** – 1.20 |

### The result — and it is the one that goes the KMP's way

**The eq. 26 covariance never drops below 1 on any fold.** It always warns faster than it
fails. **Both k-NN proxies do drop below 1** (0.82 and 0.69), meaning on at least one held-out
body each was *more* confident than its error warranted — which is the failure mode that
matters, because that is the fold where a robot would proceed when it should hesitate.

The signal is also **located correctly**: eq. 26's two large rises (×2.6, ×5.3) land on
**D2_04 and D2_05** — the shortest and tallest subjects — which are exactly the two folds
with genuinely elevated support distance (×2.05, ×3.12). It is tracking real extrapolation,
not fold difficulty. This reproduces §51's finding on the two stature extremes.

`knn_distk` is **not useless** — it rises ×2.08 on D2_05 and orders roughly with support
distance, which is unsurprising since it *is* a distance-to-support measure. It is simply
weaker and not monotone in the way that matters. `knn_var` carries **no usable signal at all**
(0.85–1.20, flat).

### Three caveats, stated so the result is not over-read

1. **The magnitude is nothing like §51's ×8123.** That figure came from a **bearing-block
   holdout on D1** — a severe, deliberately off-support extrapolation. A held-out *body* is a
   mild extrapolation by comparison, which is precisely the **no-identity-cliff** result
   (§51). ×1.2–5.3 is the honest scale for this condition and the two numbers must not be
   quoted as if comparable.
2. **The fold-ordering Spearman is uninformative at n = 5** (+0.10 / −0.30 / −0.40) and is
   reported but not read. Five points cannot rank anything.
3. **This is a fold-level property, not a per-take one.** §69 established that none of these
   channels ranks per-take error (ρ 0.06–0.15). The covariance tells you *"this person is
   unlike my training set"*, **not** *"I am unsure right now"*. Those are different deployment
   affordances and only the first is supported.

### Where this leaves the estimator question — the close

§69 stands: on accuracy, arrival, hold creep and launch timing a k-NN at k = 100 matches or
beats the KMP, and the machinery does not earn its place on those axes. **§70 identifies the
one axis where it does.**

**The defensible position on the estimator is therefore narrow and specific:** choose the KMP
**not** because it predicts better — it does not — but because it is **the only arm tested
whose uncertainty reliably rises faster than its error when queried on an unfamiliar body.**
For a system whose entire premise is *working with people it has never met*, that is the
property worth paying for, and it is a principled reason rather than a post-hoc one.

**What this does not rescue:** the placement and arrival numbers are not evidence for the KMP
over a simpler regressor, and should stop being written as though they were. The contribution
remains the **framing** (§69) — the seam, the derived commit, zero enrollment, the evaluation
apparatus — now with **one estimator-level property** attached to it.

**Consequence for the live trial:** if the covariance is going to justify the KMP, it should
be *used* — surface it at runtime as a slow-down/abstain signal and report how often it fires.
An unused covariance is not a contribution, and a trial that ignores it forfeits the one
KMP-specific advantage this corpus supports.

## 71. Deployment readiness — the two axes every previous metric was blind to

`experiments/d2_deployment_readiness.py` → `notes/d2/deployment_readiness.json`.
**A readiness check, not a claim about the corpus.** Every metric to date scores *fidelity to
the demonstration*. Neither of these does, and both bear directly on whether the system can be
run with a stranger.

### Command smoothness — and it substantially qualifies §69

RMS jerk of the commanded correction over the approach window, against **the demonstration's
own jerk on the same take** (the operator backdrove a real arm, so the demo is executable by
construction):

| arm | RMS jerk (m/s³) | × demo |
|---|---|---|
| *demonstration* | *29.1* | *1.00* |
| **`kmp [sep,closing]`** | **126.3** | **×4.3** |
| `knn` k=500 | 207.7 | ×7.1 |
| `knn` k=100 | 428.3 | ×14.7 |
| `knn` k=20 | 801.5 | ×27.5 |

**The KMP produces a command 3–6× smoother than any k-NN arm, and the k-NN's advantage on
fidelity metrics is inverted here.** §69's k=100 — the configuration that matched or beat the
KMP on pos@contact, arrival, creep and launch — is **14.7× rougher than the demonstration**.
A neighbour average has no smoothness prior; the kernel does, and this is what it buys.

**This matters because the seam is justified by fluidity, not accuracy (§32.)** A jittery
command on a compliant arm reads as judder regardless of where it ends up, and **RMSE is blind
to it** — the same blindness that hid hold-phase creep (§57).

**But the KMP is flagged too, and that should not be soft-pedalled: ×4.3 the demonstration's
jerk is not obviously executable.** Three things are unknown offline and all are cheap to
settle against the real arm: whether command interpolation to the control rate absorbs it,
whether the compliant arm's own low-pass makes it moot, and whether the §57 input gate (which
was scored on creep, never on jerk) already reduces it. **This is the one open item that
should be checked on hardware early rather than late.**

### The covariance has a usable operating point

§70 recommended surfacing the covariance at runtime; a signal without a threshold and a
false-alarm rate is a slogan. Scored as detection, with off-support defined by **distance to
training support** rather than by outcome, so the test is not circular:

| | |
|---|---|
| in-support median trace | 0.059 |
| off-support median trace | 1.543 (**×26**) |
| **detection rate at a 10 % false-alarm threshold** | **79.7 %** |
| lift | **×8.0** |

**This is actionable.** A threshold set for one false alarm in ten catches ~80 % of
off-support queries. That is a deployable abstain/slow-down signal, not merely a diagnostic —
and it is the concrete form of the §70 claim.

### What §71 changes about the estimator question

§69 concluded the KMP's machinery does not earn its place; §70 found one axis where it does.
**§71 adds a second, and it is the more practical of the two.** The corrected position:

| axis | winner |
|---|---|
| approach RMSE, `frac_err` | tie (KMP +0.7 mm) |
| pos@contact, arrival, creep, launch timing | **k-NN** |
| **command smoothness** | **KMP, by 3–6×** |
| **uncertainty honesty + usable operating point** | **KMP** |

**The two axes the KMP wins are the two that are about behaviour rather than fidelity** —
whether the motion is executable, and whether the system knows when it is out of its depth.
For an interaction whose acceptance bar has always been *"good enough that the human's own
loop closes the residual"*, those are the axes that decide whether it works with a stranger.

**The honest form of the estimator claim is therefore:** a simpler regressor reproduces the
demonstrations at least as accurately, but the KMP produces a **markedly smoother command**
and is the **only arm with a calibrated notion of its own competence**. Neither property is
visible in any accuracy metric, and both were found only because they were looked for.

---

# Phase 15 — consolidation (2026-08-14)

## 72. CONSOLIDATED RESULT — supersedes §55. The section to quote from.

*Replaces §55, which is retained with a supersession banner. Every number is
leave-one-**subject**-out (an unseen person) unless stated. Nothing here is an absolute
pass/fail — positional task tolerance is still unmeasured, so every figure is a **margin over a
baseline**.*

### What the system does

A robot derives an offer pose from a stranger's **live body geometry**, traverses to it, holds,
and then produces a small closing correction to meet their fist. **No enrollment, no per-person
tuning.** The body reaches the model through exactly one channel: the observed fist trajectory
in the commit frame.

### Placement — the primary quantitative result

> **SUPERSEDED AS THE HEADLINE by §80–§81 — contact is now scored against the PROP FACE.**
> The physical criterion, under the **independent `k`-press latch reference** (primary):
> **the KMP lands on the prop face on 91.7 % of takes with an unseen person, against the
> demonstration's own 93.4 %**, `knn` 92.1 % and **`dist` 72.8 %** — which misses the prop on
> **more than one bump in four, on every fold**. The demo-derived reference gives 92.8 / 93.4 /
> 91.7 / 66.2 %: the two differ by 5–14 mm in-face and agree on every conclusion.
> **Every miss is vertical** — the face is
> ±43 mm laterally but only ±25 mm vertically. Robust to the reference: the independent `k`-press
> latch and the demo-derived offset differ by 5–14 mm in-face and give the **same 93.4 %** for the
> demonstration (§81). **`pos@contact` needs no offset correction** — it is EE-vs-EE, so the
> fixture cancels exactly (§82).
>
> **AMENDED by §79 — `pos@contact` is CONFLATED and demoted.** It is the full 3-D error at the
> *demonstration's* contact frame, so it charges **temporal lag as spatial error**. The headline
> pair is now **perpendicular alignment 15.5 mm** (the demonstration's own is 14.9 mm) and
> **along-axis shortfall 4.1 mm**; 49 % of takes are *aligned but short*, and genuine
> misalignment is **10.7 %** vs the demonstration's **10.0 %**. The table below is retained for
> continuity and for D1 comparability, **not as the headline**.

| | pos@contact | approach RMSE | frac_err |
|---|---|---|---|
| **KMP `[sep, closing]`, unseen person** | **25.6 mm** | 20.6 mm | 0.325 |
| KMP, same person | 23.2 mm | 18.0 mm | 0.288 |
| `dist` (1-D lookup) | 34.2 mm | 28.3 mm | 0.45 |
| `hold` (stay at commit) | 100.9 mm | 59.5 mm | 1.000 |
| *demonstrated EE travel* | *95–117 mm* | | |
| *metric noise floor* | *11.6–17.5 mm* | | |

~¾ of the correction reproduced. At ~1.5× the measurement noise floor, **this is not a number
modelling can drive much lower.**

### The four results that carry the contribution

0. **`dist` is a different class, not a nearby margin (§79).** Under the decomposed metric it is
   **misaligned on 52.4 % of takes against the KMP's 10.7 %**, on **every fold** — a capability
   gap. Under the conflated `pos@contact` this looked like 34.2 vs 25.6 mm, a 1.3× margin. **This
   is the strongest evidence in the record that a learned reactive map earns its place.**
1. **No identity cliff (§51).** Holding out an entire body costs **−2.9 to +3.8 mm** against a
   volume-matched control; unseen-vs-known is ~2 mm. New-user-ness dissolves into a task
   parameter — the architecture's central claim, tested across five bodies.
2. **The derived commit works (§46).** Standoff dependence falls from D1's 141.5 mm per 231 mm
   to **36.9 mm** (3.8×), with **lateral cancellation essentially perfect (0.2 mm)**.
3. **Calibrated competence (§70, §71).** The eq. 26 covariance **always rises faster than the
   error** on an unfamiliar body (amplification 1.18–4.65, never below 1), where both k-NN
   proxies drop below 1. As a runtime detector it gives **79.7 % detection at a 10 % false-alarm
   threshold** (×26 median separation, lift ×8).
4. ~~**Command smoothness (§71).** The KMP's commanded correction is **3–6× smoother** than any
   k-NN arm (×4.3 the demonstration's RMS jerk vs ×7.1–27.5).~~ ⚑ **WITHDRAWN BY §91 — DO NOT
   QUOTE.** That figure was measured on a `k` grid that **stopped at 500**, while the *accuracy*
   comparison in the same table already used `k` up to 2000. At **k = 2000 the k-NN is ×3.64
   against the KMP's ×4.08 — smoother than the KMP** — at an accuracy cost of +0.08 mm, inside
   the 0.5 mm noise floor. The KMP is **not strictly dominated but not separated**: it sits *on*
   a frontier the k-NN traces out by itself. The seam is still justified by **fluidity, not
   accuracy** (§32); what is withdrawn is the claim that the *estimator* is what delivers it.

### Contact is genuinely mutual (§52)

The robot absorbs **29 %** of an imposed displacement (human 71 %, CI [0.21, 0.41]), tightly
across five bodies. The split is **not constant** — it rises +0.128 per 100 mm of |δ|. The
**vertical** split is confounded with commit-height placement and is not interpretable; the
lateral one is.

### The estimator question, stated honestly (§68–§71)

**A k-NN regressor at k = 100 matches or beats the KMP on accuracy, arrival, hold creep and
launch timing.** The `dist` baseline is near-optimal for its class (within 0.6 % of the
irreducible 1-D bound, §68), so the margin over it is real — but it measures *what a
scalar-keyed lookup cannot do*, **not what learning buys**.

> **AMENDED by §75, then ⚑ LARGELY WITHDRAWN BY §91.** §75 corrected the paragraph below for
> scoring the **ungated** KMP — but it left the **k-NN ungated**, so it compared a gated arm
> against an ungated one. Scored through the **same** gate: **creep is 0.00 mm for the KMP, the
> k-NN *and* `dist`** — it is a property of the gate, not of any estimator, and is
> **non-discriminating in the deployment configuration**. Launch timing does not rescue it
> either: gated, the k-NN is at **−25.0 ms against the KMP's −33.3** (|launch| 66.7 vs 83.3),
> i.e. a tie the KMP does not win. **Quote neither the creep win nor the launch tie.** What
> survives from §75 is its *rule* — score the configuration you intend to deploy — which §91
> simply applies to both arms. **The framing-first argument is unchanged, and §90 has now
> measured it.** See also §76 for the value
> ordering, and §74 — profile shaping is reproduced by *nothing*, and for a bump that is
> largely correct, since velocity into contact is the point.

**The KMP's defensible advantages are smoothness and calibrated uncertainty.** ⚑ **AMENDED BY
§91: smoothness is NOT separated from a k-NN at k = 2000, so the estimator case rests on
CALIBRATED UNCERTAINTY ALONE.** The sentence below stands with "smoother" struck: Both are
invisible in every accuracy metric and both were found only because they were looked for. The
honest claim: *a simpler regressor reproduces the demonstrations at least as accurately, but the
KMP produces a markedly smoother command and is the only arm with a calibrated notion of its own
competence.* Note also that `hold` (103.5 mm) and `dist` (37.5 mm) remain far behind every
learned arm — **the reactive-map concept is vindicated even where the KMP specifically is not.**

### Negative and null results — all of them

| result | status |
|---|---|
| **Orientation channel** (§61) | **Negative.** 2.7–4.2° demonstrated; a no-input time profile lands within 0.15° of the learned map. |
| **Hold/go** (§63) | **Fails its pre-registered bar** (0.592 vs ≤0.5, null 1.060). The *genuine* sustained hesitations show none at all. |
| **Timing at deployment rate** (§62) | **Collapses** at a simulated 26 Hz (+13.7 → −0.9 points). Scoped by the §67 Vicon decision. |
| **Per-take uncertainty** (§69) | **Not usable.** ρ 0.06–0.15 for every channel. The covariance is a *fold-level* signal only. |
| **`n_ref`** (§58) | No action; the hypothesis does not replicate. |
| **Reach regression** (§65) | **Blocked** — calibration export lacks the six-step boundaries. |

### What this work supports, and what it does not

**Supports:** that a robot can produce a physically plausible, mutually-converging contact
interaction with people it has never met, without enrollment; that transfer across bodies is
essentially free; that the system can tell when it is out of its depth ~80 % of the time.

**Does not support:** that 25.6 mm is *good enough* — nobody has measured what residual a person
absorbs before a bump feels wrong; that the timing contribution generalises beyond Vicon rate;
that hold/go works; that the KMP predicts better than simpler methods; robustness to **where the
human starts** (still a tube); bearing effects **separable** from displacement (confounded by
design); **facing/yaw cancellation** (no instrument on either corpus).

### The realistic characterisation

**A method for producing physically plausible contact interactions with unseen people, with
calibrated competence awareness** — not a state-of-the-art trajectory predictor. That is a
smaller claim than "the learned KMP beats non-learned alternatives", and it is the one the data
carries. It is also the claim that matches the goal: **two parties converge and the human closes
the residual through their own loop, so being 1 mm closer to what an operator did in July is
worth little, while being smooth and knowing when you are out of your depth is worth a lot.**

### The one thing blocking a verdict

**Positional task tolerance.** Every number above is a margin. ~1 day, no robot, ≥8
participants, protocol written (`notes/POSITIONAL_TOLERANCE_PROTOCOL.md`). Until it runs,
"25.6 mm" has no absolute reading.

## 73. Phase 14–15 tooling registry (do not rebuild)

Completes §47 (W1/W2) and §56 (W3–W7).

| Need | Reuse | Output |
|---|---|---|
| H-cell hold/go, two-part pre-registered test, with the calibrated null and the post-hoc duration split | `experiments/d2_hesitation.py` | `notes/d2/hesitation.json` |
| Rate ablation at 26 Hz / 50 ms, LOSO, both channels **re-derived** from the degraded stream via `closing_speed_d2` | `experiments/d2_rate_ablation.py` (`degrade16` handles the duplicated contact timestamp) | `notes/d2/rate_ablation.json` |
| D1↔D2 delta, **assembled from frozen artifacts, neither corpus re-fitted** | `experiments/d1_d2_delta.py` | `notes/d2/d1_d2_delta.json` |
| `dist` baseline validity — irreducible 1-D bound, resolution sweep, occupancy, clamping, estimator | `experiments/d2_dist_audit.py` | `notes/d2/dist_audit.json` |
| KMP vs k-NN on the **full** metric set incl. creep and launch timing; oracle-k in the baseline's favour | `experiments/d2_knn_full.py` | `notes/d2/knn_full.json` |
| §51's covariance gate applied to k-NN proxies; **amplification** = uncertainty rise ÷ error rise | `experiments/d2_knn_covariance.py` | `notes/d2/knn_covariance.json` |
| Deployment readiness — RMS jerk vs the demonstration, covariance detection operating point | `experiments/d2_deployment_readiness.py` | `notes/d2/deployment_readiness.json` |

**Standing rules earned in Phase 14–15, all the same shape — *a comparison whose framing decides
its answer*:**

1. **A baseline must be audited against the best achievable in its own model class** before a
   margin over it is quoted. `dist` passed (within 0.6 %); the margin still turned out to mean
   something narrower than it was being used for.
2. **When a metric is pre-registered, check it is not degenerate for the arms being compared.**
   The hesitation ratio is valid for the demonstration and meaningless for any separation-only
   model — `dist` "passes" it at 0.033 by construction.
3. **Score behaviour, not just fidelity.** Smoothness and calibrated uncertainty decided the
   estimator question, and neither appears in any accuracy metric. Both were found only because
   they were looked for.

---

# Phase 16 — profile shaping, and a correction to §69 (2026-08-14)

## 74. Profile shaping: NOT reproduced — and for a fist bump that is largely correct

`experiments/d2_profile_shaping.py` → `notes/d2/profile_shaping.json`. Every prior metric is
position-based; the three touching time are launch timing, `shape_r` (~0.94–0.97 for
*everything*, so it discriminates nothing) and jerk (roughness, not correctness). **Whether the
predicted EE accelerates and decelerates in the right places had never been checked.**

| arm | speed_r raw | speed_r smoothed | peak ratio | decel ratio | nRMSE |
|---|---|---|---|---|---|
| `knn k=100` | 0.189 | **0.280** | 2.42 | 0.48 | 0.589 |
| `dist` | 0.111 | 0.108 | 1.12 | 0.15 | 0.487 |
| **`ramp`** (zero profile, oracle-leaked) | 0.098 | **0.002** | 0.83 | 1.00 | **0.193** |
| **`kmp [sep,closing]`** | **−0.047** | **−0.045** | 1.45 | 0.42 | 0.405 |
| `fist_mirror` (oracle-scaled) | −0.231 | −0.260 | 1.00 | 0.27 | 0.407 |

*Demonstration terminal decel ratio (v_contact / v_peak): **0.724***

**No arm reproduces the demonstrated speed profile.** Every correlation is near zero with wide
spread (p10 −0.17 to −0.95), the KMP is the worst of the learned arms at ≈ 0, and a
**constant-speed ramp has the best normalised RMSE** (0.193 vs the KMP's 0.405).

### The reading — and the first draft of it was wrong

The demonstration's terminal decel ratio of **0.724** means the EE arrives at ~72 % of peak
speed: it does **not** decelerate into the meet. This was initially written up as a *capture
limitation* — kinesthetic demonstration terminating at contact, so no shaped deceleration to
learn. **That framing is wrong and Eric corrected it.**

> **A fist bump requires velocity into contact — the impact is the point.** A
> decelerate-into-contact profile is a *handover* profile, not a bump. The demonstration is
> **task-correct**, not deficient.

So the honest statement is not *"the corpus cannot show profile shaping"* but **"this task does
not call for much profile shaping, and none of the models produce any."** The near-featureless
target is exactly why a constant ramp fits it best.

### What survives, and the distinction that matters

Two temporal properties had been treated as one. They separate cleanly:

* **Onset timing IS reproduced** — launch error **−33 ms** in the deployment configuration
  (|err| 83 ms) against a ~25 ms cross-stream ceiling. The model gets *when to begin* right.
* **Within-approach shaping is NOT** — r ≈ 0 for every arm.

**The model decides when to start moving; it does not shape the motion after starting.** For a
bump that is a much smaller deficiency than it would be for a handover.

**Two method notes.** Smoothing barely moves the KMP (−0.047 → −0.045) but helps the k-NN
(0.189 → 0.280) — the k-NN's profile is *noisy*, the KMP's is simply *uncorrelated*; different
failures, which is what the raw/smoothed split was built to separate. And **the first run
reported `ramp` with the highest correlation of every arm** (0.354/0.539) — impossible for a
constant profile. It came from a single `np.gradient` artifact at the launch step, twice: once
from the boundary, and again after the trim because the ramp was rebuilt *inside* the trimmed
window so its discontinuity moved with it. Fixed by constructing the ramp at the true launch and
analysing strictly inside it. **The recurring pattern again — a number that looks like a result
until its null is drawn from the right place.**

## 75. CORRECTION to §69 — the k-NN was compared against the UNGATED KMP

**§69 and §71 scored `kmp [sep,closing]` without the §57 closing-speed gate. The deployment
configuration includes it.** The comparison was therefore against a configuration the project
does not intend to deploy. Corrected from `notes/d2/deadband.json`, same LOSO structure and
directly comparable (`none:0.0` reproduces §69's 21.1 mm exactly):

| | §69 as written (ungated) | **`gate:0.1` — deployment** | `knn k=100` |
|---|---|---|---|
| **hold creep** | 5.95 mm | **0.00 mm** | 1.92 mm |
| **launch error** | −67 ms | **−33 ms** | −33 ms |
| launch \|err\| | 108 ms | 83 ms | **67 ms** |
| approach RMSE | 21.1 mm | **21.0 mm** | 21.8 mm |
| late launches | 29.0 % | 34.1 % | 34.1 % |

**Two of the four columns §69 credited to the k-NN flip or tie.** Hold creep goes from a k-NN
win to a **decisive KMP win (0.00 vs 1.92 mm)**; launch error ties exactly. The k-NN retains a
slightly better launch |error| (67 vs 83 ms), pos@contact (24.9 vs 26.0 mm) and never-arrives
(43.8 vs 50.4 %) — **and that last one is a knife-edge threshold on a contact plane whose own
location is uncertain by 11.6–17.5 mm**, so a 6.6-point difference there should not be read as a
capability gap.

### The corrected estimator position

| axis | winner |
|---|---|
| approach RMSE, `frac_err` | **KMP** (21.0 vs 21.8 mm) |
| pos@contact | k-NN, by 1.1 mm |
| never-arrives | k-NN, by 6.6 pts — **inside the metric's own noise** |
| launch timing | tie (−33 ms both) |
| **hold creep** | **KMP** (0.00 vs 1.92 mm) |
| **command smoothness** | **KMP**, 3–6× |
| **calibrated uncertainty** | **KMP** — only arm whose amplification never drops below 1 |
| profile shaping | **neither** — r ≈ 0 for both (§74) |

**§69's headline — "the KMP's machinery does not earn its place" — was too strong and is
withdrawn in that form.** The accurate statement: **a k-NN regressor is competitive on accuracy
and arrival, and the KMP wins on creep, smoothness and calibrated uncertainty once it is scored
in the configuration it will actually be deployed in.** The framing contribution (§72) is
unchanged; the estimator is better supported than §69 concluded.

*Method note, and it is the third time this shape has appeared in two days: **score the
configuration you intend to deploy.** §69 compared a research configuration against a competitor
and drew a conclusion about the product.*

## 76. The value ordering, as set by the project's goals (2026-08-14)

Eric's prioritisation, and what the evidence says about each. **Recorded because the ordering
determines which results are load-bearing and which are supporting.**

| rank | property | evidence | KMP-specific? |
|---|---|---|---|
| **1** | **Onset timing** — when to begin moving | **Supported.** Launch error −33 ms, \|err\| 83 ms, against a ~25 ms ceiling. Late on ~34 %. | **No** — k-NN ties exactly |
| **2** | **Spatial adaptation to an intermediate point** | **Well supported.** 25.6 mm at contact on an unseen body (~2 mm identity cost), robot absorbing 29 % of an imposed displacement, standoff cancelling 3.8×. | **No** — k-NN within ~1 mm |
| **3** | **Smoothness + covariance** — motion predictable for a human who is closing the gap, and low-confidence output catchable | ⚑ **AMENDED BY §91.** ~~3–6× smoother than any k-NN; zero creep gated~~ — **both withdrawn**: creep is 0.00 for *every* gated arm (a gate property), and `knn k=2000` is **smoother** than the KMP at equal accuracy. **Covariance survives intact**: usable at 79.7 % / 10 %, amplification never below 1 where both k-NN proxies drop below it. | ⚑ **COVARIANCE ONLY** |

**The ordering is inverted relative to where the KMP-specific evidence sits**, and that is worth
stating plainly rather than discovering in review. Ranks 1 and 2 are **properties of the
approach** — the commit-relative seam, the derived commit, a reactive map with zero enrollment —
and are reproduced by a simpler estimator. Rank 3 is where the KMP itself earns its place.

**This is coherent, not contradictory:** the framing delivers the two most important properties,
and the estimator choice is justified on the third. It does mean the paper's argument is
*"framing first, estimator second"*, which §72 already says.

**Smoothness is upgraded by rank 3's justification.** It had been recorded as a deployment
nicety. Eric's reasoning makes it functional: **the human is closing the gap, so the robot's
motion has to be predictable enough for them to close it.** That is the track-A acceptance bar —
*"good enough that the human's own loop can close the residual"* — and a jittery command
undermines it directly, independent of where the motion ends up. **A 14.7× rougher k-NN command
is not a cosmetic difference under that bar.**

**Withdrawn by its author:** the acceleration-matching claim ("the fist doesn't move linearly,
it has acceleration control in the right areas"). §74 does not support it, and for a bump it is
not the right thing to want.

---

# Phase 17 — standing rules (2026-08-14)

## 77. RECURRENT FAILURE MODES IN THIS PROJECT'S EVALUATIONS — the catalogue

**Across track C, D1 and D2 the failure has never once been a wrong formula.** It is always a
number that looks like a result until its null, its scope or its configuration is drawn from the
right place. Thirteen instances are now on record. **Read this before designing any comparison.**

### A. The null is drawn from the wrong place

| # | Instance | What made it look real |
|---|---|---|
| 1 | **`sched` indexed on the test episode's own duration** (D1) | Unbeatable 33 ms synchrony. Oracle leakage. |
| 2 | **`hold`'s synchrony best in the table** (W3) | A flat prediction's `t90` falls back to the last index, and truth also lands near the end. `hold` has no timing content at all. |
| 3 | **Null control drawn from the whole take** (D1) | A take is ~79 % pre-approach hold, so every candidate looked artificially stable. |
| 4 | **Orientation scored against a ZERO null** (§61) | A flattering 1.32° gain. Half the correction is a per-subject constant, so a constant-output regressor looks like skill. |
| 5 | **The `ramp` null's `np.gradient` artifact** (§74) | A constant-speed profile showed the **highest** speed correlation of any arm (0.354/0.539). The entire correlation came from **one** boundary frame at the launch step; `std` was 0.000000 over every later frame. **It survived the first fix**, because the ramp was rebuilt *inside* the trimmed window so its discontinuity moved with the trim. |

### B. The metric is degenerate for the arms being compared

| # | Instance | What made it look real |
|---|---|---|
| 6 | **The hesitation ratio** (§63) | `dist` — a 1-D lookup with no timing input — "passes" the hold/go test at **0.033**. Any map that is a pure function of separation emits ~0 output speed whenever separation is frozen, so it scores ~0 **without detecting anything**. Valid for the demonstration; meaningless for any separation-only model. |
| 7 | **`never_arrives` as a fine-grained ranking** (§49 → 2026-08-14) | A 6.6-point difference between two models read as a capability gap. It is a **binary threshold on a contact plane whose own location is uncertain by 11.6–17.5 mm**, and the median shortfall is ~4 mm — so roughly half the takes fall either side by construction. **Valid as a qualitative separator between moving and not moving** (`hold` sits 61–85 mm short); **invalid as a ranking between two models that both arrive within millimetres.** |
| 8 | **A survivorship correction that reported nothing** (W5) | The common subset over all conditions is empty, because `hold` never arrives on any take. |

### C. The comparison is against the wrong scope or configuration

| # | Instance | What made it look real |
|---|---|---|
| 9 | **A within-subject figure quoted as LOSO** (§55 → §62) | The 44.5-point closing-speed gap is the W5 fit on D2_03, printed in a table headed *"unseen person"*. The LOSO gap is **13.7**. Caught only because a frozen bar written from it failed to match the measured clean arm. |
| 10 | **§69 scored the UNGATED KMP** (§75) | A conclusion about the product drawn from a research configuration. With the deployment gate, creep 5.95 → **0.00 mm** and launch −67 → **−33 ms**; two of four columns flip or tie. |
| 11 | **Mixed-construction normaliser** (§64) | pos@contact divided by 231 mm on D1 (a stance-shift *range*) and 105 mm on D2 (demonstrated *travel*). Made D2 look ~0.13 worse for a purely definitional reason. |
| 12 | **Registration applied inverted** (W1) | Fist and EE 1.47 m apart at contact while **every** count, label, travel and offset check passed. |
| 13 | **A caveat not applied to its own analysis's speculation** (§51 → §58) | The `n_ref` hypothesis was generated from `never_arrives` — the statistic that same section had just disqualified for cross-fold use. |

### The checks that catch them, worth running by default

1. **Exercise the transform end to end** against an independently computed quantity. Counts and
   labels verify bookkeeping and are blind to geometry.
2. **Draw the null from the window the statistic lives in.**
3. **Zero is not automatically the right null.** If any part of the output is a per-subject or
   corpus constant, include a **constant-output** arm and a **no-input** arm.
4. **Before comparing arms on a metric, ask whether any arm scores well on it by
   construction.** If a baseline with no relevant information passes, the metric is degenerate
   for that comparison — not the baseline impressive.
5. **When a trivial baseline wins one metric and loses the rest, suspect the baseline.**
6. **Score the configuration you intend to deploy**, not the research one.
7. **Check the scope of every number you quote or freeze a bar against** — within-subject and
   LOSO are different experiments.
8. **Both sides of a ratio must be the same construction**, read from the same scorer.
9. **Build a null so its artifacts fall OUTSIDE the analysis window**, and re-verify after any
   windowing change — the trim can move the artifact with it.
10. **Flag degenerate cases explicitly** (constant profile → correlation undefined) rather than
    emitting a number.
11. **A caveat established in an analysis binds the speculations in that same analysis.**
12. **A frozen criterion needs a bucket for "shrank a lot but still measurable."**

## 78. STANDING RULE — offline numbers are a proxy; the real-world interaction is the object

**This is the rule that should govern how every table in this record is read, and it is written
last because it took the whole of Phase 14–16 to earn.**

Every metric here scores **fidelity to a July demonstration**. That is a *proxy* for what the
project is actually building: **a robot that meets a stranger's fist in a way that works for
them.** The proxy and the object are correlated, but they are not the same thing, and this record
now contains three demonstrations of them coming apart:

* **Hold-phase creep** (§57) — invisible to every RMSE number, and it would have read as a
  twitchy arm.
* **Command smoothness** (§71) — the k-NN wins several accuracy columns while producing a
  command **14.7× rougher than the demonstration**. No accuracy metric sees this.
* **Calibrated uncertainty** (§70) — the only property that tells a robot it is out of its depth,
  and it appears in no accuracy metric at all.

**Three consequences, and they are decision rules, not sentiment.**

1. **When offline numbers are comparable, do not decide on decimal places.** A 0.7 mm RMSE edge
   or a 1.1 mm pos@contact difference is not a reason to prefer a model. **Decide on the
   properties that bear on the live interaction** — smoothness, predictability, competence
   awareness, failure behaviour — even when those are harder to quantify.
2. **A real-world advantage that no offline metric captures is still a real advantage.** The
   smoothness and covariance results are exactly this, and both were found **only because they
   were looked for.** The absence of a metric is not evidence of the absence of value; it is
   usually evidence that the metric set grew around something else.
3. **The acceptance bar has always been a live property.** Since track A it has been *"good
   enough that the human's own loop closes the residual."* The human does ~71 % of the
   accommodating and is still closing while the robot moves — so **predictability matters to
   whether they CAN close it**, and a 4 mm residual to someone still moving toward you is not a
   missed bump. **None of that is measurable offline.**

**The practical instruction:** every offline result in this record is a **margin over a
baseline**, and it stays that way until positional task tolerance and a live trial exist. When
those arrive, **they outrank the offline tables** on any question about whether the interaction
works. Offline evaluation's job is to **rule things out cheaply and to catch defects that a live
trial would blame on the wrong cause** — not to select the deployed system on the fourth decimal
place.

*Corollary for the live trial:* if the KMP is justified by smoothness and calibrated uncertainty,
**those must be exercised and reported** — surface the covariance as a slow-down/abstain signal
and record its firing rate. An advantage that is not used is not a contribution.

---

# Phase 18 — the contact metric, decomposed (2026-08-14)

## 79. `pos@contact` IS CONFLATED — decomposed into alignment and shortfall ⚠ metric change

`experiments/d2_contact_alignment.py` → `notes/d2/contact_alignment.json`.
**Raised by Eric**, and the diagnosis was correct.

### The defect

`pos@contact` is `endpoint_mm` = **‖pred[:, −1] − true[:, −1]‖** — the full 3-D Euclidean error
at the **last frame of the segment**, i.e. at the *demonstration's* contact instant. It
**conflates two errors that mean opposite things**:

* a model that lags is charged its **along-axis shortfall as if it were spatial misalignment**,
  when in reality the human is still closing and would absorb it;
* a laterally-offset model and a merely-early-or-late one receive the same number.

**So the 25.6 mm headline has timing error baked into it**, and cannot distinguish *"in the right
place, slightly behind"* from *"going to miss the fist"*. The first the human closes; the second
they cannot.

### The decomposition

Axis = **robot base +Y** (the interpersonal axis); referent = **the observed fist**, because the
robot is meeting the person, not reproducing the operator. The expected relationship at contact
is **not zero offset** — the prop tool point sits ~47–54 mm from the hand marker and that offset
is *mostly perpendicular* to the closing direction — so error is deviation from the expected
fixture geometry:

```
e(t)     = (p_fist − p_EE) − R_ee · r_bar
along(t) = e · u          ← exactly the existing gap g(t)
perp(t)  = ‖e − (e·u)u‖   ← the lateral/vertical miss
```

Evaluated at the **plane crossing** if reached, else at the **minimum-gap instant** — both cases
scored, because failing to reach is information and the alignment error matters in both. The
alignment bar is **the demonstration's own perpendicular p90**, which is the only non-arbitrary
bar available (§77 rule: the null must come from the right place).

**Axis sensitivity: base +Y vs the per-take robot→fist bearing differ by a median 4.4° (p90
13.9°), and both axes give near-identical results.** The axis choice is not load-bearing here.

### Results, LOSO, 290 takes (base +Y; bar = 26.1 mm)

| arm | perp median | shortfall | reach % | **CONTACT %** | **temporal %** | **spatial %** |
|---|---|---|---|---|---|---|
| **demonstration** | 14.9 mm | 0.0 | 75.2 | 67.6 | 22.4 | **10.0** |
| **kmp (gated)** | **15.5 mm** | **4.1 mm** | 41.7 | 40.3 | **49.0** | **10.7** |
| `knn k=100` | 13.4 mm | 1.0 mm | 47.2 | 43.4 | 42.8 | 13.8 |
| `dist` | 27.1 mm | 17.2 mm | 15.2 | 7.9 | 39.7 | **52.4** |
| `hold` | 62.4 mm | 72.2 mm | 0.0 | 0.0 | 1.4 | 98.6 |

**The KMP's perpendicular alignment to the fist is 15.5 mm — indistinguishable from the
demonstration's own 14.9 mm.** The model aligns with the person about as well as the operator
did, and **49 % of takes are *aligned but short* by a median 4.1 mm** — recoverable by a human who
is still closing. Genuine misalignment is **10.7 %** against the demonstration's **10.0 %**.
Aligned overall: **KMP 89.3 %, demonstration 90.0 %.**

**Two caveats on reading the table.** The demonstration's 10.0 % spatial is **definitional** — the
bar is its own p90, so ~10 % exceed it by construction; read every spatial% against that floor,
not against zero. And the demonstration reaches the plane only **75.2 %** of the time, which is
the **metric's ceiling**, not a property of the bumps: it uses a pooled `r_bar` while the
per-subject contact offset disperses 11.6–17.5 mm.

### `dist` separates properly for the first time

Under `pos@contact`, `dist` was 34.2 vs 25.6 mm — a 1.3× margin that reads like tuning. Under the
decomposition it is **misaligned on 52.4 % of takes against the KMP's 10.7 %**, and it holds on
**every fold** (39.7 / 51.7 / 67.2 / 43.1 / 60.3 %). That is a **capability gap, not a margin**,
and it is the strongest evidence in the record that a learned reactive map earns its place. It
was invisible while the metric conflated the two error types.

### It does NOT separate the KMP from the k-NN

Paired, same takes (the valid use, §51):

| | |
|---|---|
| both aligned | 241 |
| neither | 22 |
| KMP aligned, k-NN not | **18** |
| k-NN aligned, KMP not | **9** |
| **McNemar exact p** | **0.122** (discordant n = 27) |
| folds where KMP better | 4 / 5 |

**263 of 290 takes agree.** The lean is toward the KMP and is consistent across folds, but
**p = 0.122 is not a result** and per-fold rates overlap heavily. **The two estimators remain
indistinguishable on every fidelity axis** — consistent with §69/§75, and it further concentrates
the KMP's case on **smoothness and calibrated uncertainty** (§70, §71).

**Fold note:** D2_05 is the worst fold for *every* arm including the demonstration (17.2 %). It is
the subject on the **different commit rule** (D2-6), so that fold is harder for everyone — not the
model failing there. Condition on it; do not pool it blindly.

### Consequence for how results are reported

**`pos@contact` is DEMOTED.** It stays in the tables for continuity with §55/§72 and for
comparability with D1, but it is **flagged as conflated** and must not be the headline. The
headline pair is:

> **perpendicular alignment 15.5 mm (demonstration 14.9 mm) and along-axis shortfall 4.1 mm.**

That pair also maps directly onto the §76 value ordering: **spatial adaptation is measured by
alignment; onset timing is measured by shortfall.** The conflated metric measured neither
cleanly.

**Method rule earned, and it is the §77 pattern in a new place:** *a Euclidean error at a fixed
time index silently charges temporal error as spatial error.* Whenever two agents converge along
a known axis, decompose before quoting.

# Phase 19 — the contact metric, made physical (2026-08-17)

## 80. CONTACT SCORED AGAINST THE PROP FACE — the alignment bar is now physical ⚑ metric change

`experiments/d2_prop_face.py` → `notes/d2/prop_face.json`.
**Physical context supplied by Eric (2026-08-17); it is what makes this possible.**

### What was missing, and it was missing from every alignment number in the project

Every alignment figure so far compared two **tracked points**: `/t_ee`, a single point on a 3-D
prop, and `Observed_Hand`, a single marker that sits **above** the subject's hand. Neither point
is where contact happens. So a point-to-point distance — `pos@contact`, and §79's perpendicular
error too — cannot answer the question that actually matters: **did the prop face and the fist
meet, or did the robot miss?** §79 caught the *temporal/spatial* conflation and was right to; it
could not fix the referent, so it had to score alignment against **the demonstration's own p90**.
That is a statistical bar, and it fails ~10 % of successful demonstrations by construction.

Two pieces of physical information remove the guesswork:

1. **The prop face.** From the tracked tool point, in the prop frame, the front face extends
   **+28 / −58 mm in prop y** and **−50 mm in prop x** — a **50 × 86 mm rectangle** with the
   tracked point on its **upper edge**, offset laterally.
2. **A normal offset between the two tracked points**, taken from configurations where the prop
   and fist are known to be correctly related, rather than assumed zero.

### The axis check corroborates the spec rather than assuming it

Across all 290 takes, at contact, the prop frame sits (mean, 3.4–3.9° from ideal):

```
prop +x -> base +X   gravity UP        <- the face's 50 mm extent
prop +y -> base -Z   LATERAL           <- the face's 86 mm extent
prop +z -> base +Y   toward the user   <- the FACE NORMAL
```

**The face is exactly perpendicular to the closing direction**, which is what a bump target should
be — and it means the along/across split now comes from the **prop's own attitude per take**.
That **retires §79's axis sensitivity arm**: the face normal is a property of the fixture, not a
choice between base +Y and the robot→fist bearing.

### The reference offset, and the external anchor that breaks the circularity

The marker→contact-patch offset is unobservable, so it is calibrated by asserting that a
reference configuration places the patch at the face centre. The reference is drawn
**leave-one-subject-out** — the mean contact offset of the four *training* subjects — so **a
held-out subject never calibrates its own bar.**

It has an independent anchor. **`D2_01_Calibration` contains three deliberate contact-reference
presses** (the operator holding the prop against the subject's fist to latch the contact
attitude): 5.5–12.1 s each, EE moving, fist held. Their offset is **[49.9, −32.9, −2.1] mm**
against D2_01's demo-derived **[47.1, −36.8, −4.9] mm** — **agreement 5.6 mm**. That is the
end-to-end check D2-3 demands: an independently computed quantity, not a count or a label.

Two things the offsets themselves settle. The vertical term is **47–55 mm across five subjects**
— tight, and exactly the "marker sits above the hand" constant. The **face-normal term is ~0**
(−8 to +11 mm): at contact the fist and the prop face really are coplanar. **The 52 mm "contact
separation" that has been carried as a mysterious fixture constant since D1 is almost entirely
marker-above-hand plus a lateral term, and almost nothing along the closing axis.**

> ### ⚑ THE PER-SUBJECT ALIGNMENT PRESS EXISTS AND IS **NOT IN THE EXPORT** (corrected 2026-08-17)
>
> **Raised by Eric: each demo bag has an initial `k`-press section in which the OA and CA are held
> in a contact-appropriate aligned pose, recorded specifically to supply this offset per person.
> It was NOT used here — for any subject — because the export does not contain it.** What was used
> instead: the **live demo contacts** for all five subjects, with D2_01's calibration-bag presses
> as the only external anchor. Established, not assumed:
>
> * The demo exports retain **take windows plus sync-tap windows, and nothing else**. The
>   `segment_idx == -1` region present in D2_02–05 (9–29 s) is **100 % `is_sync_tap_window`** —
>   clock alignment, not the press. D2_01 has no such region because it recorded no sync taps.
> * The press fires a `/commit_event` with **no `/cell_label` in front of it** — it is precisely
>   the **one unpaired event per bag** that D2-1's pairing rule discards. Every bag: 58 segments,
>   `n_unpaired_commit_events` = 1. **The filter that makes take recovery correct is the filter
>   that drops the press.**
> * `contact_ref` proves the presses happened — **3 latch reps per subject, `window_s` 3.0,
>   ~284 samples each** — but the export saved **only the latched quaternion**. There are **no
>   positions and no timestamp**, so the window cannot even be located in the streams that do
>   cover it.
> * The three genuine held presses used as the anchor (5.5–12.1 s at 58–62 mm, `r` sd 4–12 mm)
>   are in **`D2_01_Calibration`**, found by searching that bag geometrically.
>   **⚠ CORRECTED BY §81: those three holds are NOT the latches.** The contact-latch export shows
>   `D2_01_Calibration` rep1–3 with the fist **1105–1118 mm** from the prop — flagged
>   `usable_for_offset: false`, orientation-only. The close holds were some other deliberate
>   placement in the same bag. They happened to agree with the demo contacts to 5.6 mm, which is
>   why the anchor was not misleading — but **it was not the instrument it was labelled as.**
>
> **Consequence.** The reference offset rests on the live demos for 4 of 5 subjects, which is the
> circularity this metric was meant to break — broken only for D2_01, where the independent press
> agrees to **5.6 mm**. **`on-face %` is the least exposed number to this** (it uses only the two
> in-face coordinates, and the LOSO reference means no subject calibrates its own bar), but the
> honest statement is that **the corpus already contains the right measurement and this workspace
> cannot reach it.**
>
> **The fix is capture-side and cheap, and it is a RE-EXPORT, not a re-record — same shape as
> §65:** retain the unpaired-commit / `contact_ref` latch windows (positions **and** timestamps,
> both streams), or ship the latch `t` so the existing windows can be cut here. Until then this
> stays a one-subject anchor. **Do not record new presses for subjects 6–10 before fixing the
> export — five sessions' worth already exist and are being thrown away at the window filter.**

### The criterion

With `r(t) = R_ee(t)ᵀ (p_fist(t) − p_EE(t))` the marker in prop coordinates and `m` the
calibrated marker→patch offset:

```
gap(t)  = (r − m)_z          along the face normal; 0 = touching
landing = (r − m)_{x,y}      at the gap crossing, else at minimum gap
CONTACT <=> landing inside the 50 × 86 mm rectangle
```

**The tolerance is the prop's actual dimensions, and it is asymmetric: ±25 mm vertical against
±43 mm lateral.** No previous metric in this project could express that, because a scalar
perpendicular error discards the direction of the miss.

### Results — LOSO, 290 takes, fist dilation 0 mm (primary)

| arm | **on-face %** | miss % | miss vert % | miss lat % | \|vert\| med | \|lat\| med | reach % |
|---|---|---|---|---|---|---|---|
| **demonstration** | **93.4** | 6.6 | 6.6 | **0.0** | 8.0 mm | 10.1 mm | 65.5 |
| **kmp (gated)** | **92.8** | 7.2 | 6.9 | **0.3** | 10.3 mm | 6.7 mm | 36.9 |
| `knn k=100` | 91.7 | 8.3 | 8.3 | 0.0 | 9.1 mm | 6.2 mm | 39.3 |
| `dist` | **66.2** | **33.8** | 32.1 | 5.2 | 19.2 mm | 13.9 mm | 12.4 |
| `hold` | 4.5 | 95.5 | 95.5 | 26.2 | 50.9 mm | 32.9 mm | 0.0 |

Dilating the rectangle for the fist's own extent (a fist is not a point): at **15 mm**, demo
99.7 / KMP 98.6 / `dist` 88.3; at **30 mm**, demo 100 / KMP 99.3 / `dist` 95.9.

### Four findings

1. **The KMP lands on the prop face on 92.8 % of takes; the demonstration itself manages
   93.4 %.** *(These are the **demo-derived** reference. Under §81's independent latch reference —
   now the primary — it is KMP **91.7 %** against the demonstration's **93.4 %**. The two agree on
   every conclusion; that agreement is the point of §81.)* That is a **physical** statement about whether a bump would have happened, and it
   replaces §79's "perpendicular alignment 15.5 mm vs 14.9 mm" — same conclusion, but now in
   units anyone can act on. Per fold the KMP beats the demonstration on 2 of 5.
2. **`dist` misses the face on 1 take in 3** (33.8 %), on **every fold** (15.5 / 27.6 / 50.0 /
   27.6 / 48.3 %). §79 reported 52.4 % against a statistical bar and called it a capability gap;
   the physical criterion agrees and states it plainly: **a scalar-keyed lookup misses the prop
   on a third of bumps.** This remains the strongest evidence that a learned reactive map earns
   its place.
3. ⚑ **EVERY miss is vertical — the lateral axis is essentially never the problem.** Lateral
   misses are 0.0 % for the demonstration and the k-NN, **0.3 %** for the KMP. The face is
   ±43 mm laterally against ±25 mm vertically, while the errors are 6–10 mm in both. **The prop's
   50 mm vertical extent is the binding constraint on this task**, and that is the same axis the
   α finding lives on (D2-6: preferred bump height uncorrelated with stature, commit-height
   residual a mandatory covariate). Two consequences: **vertical commit placement is worth more
   than any further lateral accuracy**, and a taller prop face buys more than a better estimator.
4. **It still does NOT separate the KMP from a k-NN.** Paired on the same takes: 258 both on
   face, 13 neither, **11 KMP-only, 8 k-NN-only** — discordant *n* = 19 and balanced. Consistent
   with §79 (p = 0.122), §69 and §75. **The KMP's case remains smoothness and calibrated
   uncertainty**, exactly as §72 and §76 have it.

### Caveats, stated rather than discovered

* ⚑ **`on-face %` is robust to the reference; `reach %` measures FIXTURE DONNING, not the model.**
  The landing test uses only the two in-face coordinates, so an error in the reference's *normal*
  component cannot move it. The gap crossing uses that component directly — and the demonstration's
  per-fold reach rate is a **deterministic function of the sign of that subject's own donning
  residual**, not of anything the bump did:

  | | D2_01 | D2_02 | D2_03 | D2_04 | D2_05 |
  |---|---|---|---|---|---|
  | own face-normal offset | −4.9 | **+10.8** | −6.3 | −8.0 | **+9.2** mm |
  | residual vs its LOSO reference | −6.3 | **+13.3** | −8.0 | −10.2 | **+11.3** mm |
  | demonstration `reach %` | 91.4 | **12.1** | 94.8 | 98.3 | **31.0** |

  The two subjects whose fixture sat ~10 mm proud of the others "never arrive" on their own
  successful bumps. **`reach %` is therefore uninterpretable across subjects under a pooled or
  LOSO reference — quote `on-face %`.** It also puts a number on open item 25: the hand
  fixture's face-normal offset spans **~19 mm across five donnings**, which is the error bar the
  overdue re-don repeat was supposed to supply. That dispersion is a *donning* property; it does
  not touch `on-face %`, and it is a further reason to record a contact-reference press per
  subject.
* **The demonstration's 6.6 % is the metric's floor**, as §79's 10.0 % was. That it drops to
  0.3 % under a 15 mm dilation says the residue is fist extent, not misplacement.
* **Not interchangeable with §79's millimetres.** Different reference (LOSO vs pooled) and
  different axis (prop normal vs base +Y). §79's decomposition stands; **this replaces its bar.**
* **The vertical/lateral assignment was read off the spec, not measured.** Scored both ways:
  swapped, demo 4.8 / KMP 4.1 / `dist` 27.9 %. **Same ordering, same magnitude class — not
  load-bearing** (though finding 3 would invert, so confirm the assignment before quoting it).

### Consequence for how results are reported

**The headline placement result is now:** *the KMP puts the prop on the fist on **92.8 %** of
bumps with an unseen person, against the demonstration's own **93.4 %**, while a non-learned
distance lookup manages **66.2 %**.* `pos@contact` stays demoted (§79); §79's alignment/shortfall
pair stays as the millimetre-level decomposition; **this is the pass/fail layer above both.**

**Method rule earned, and it is §77's pattern once more — the null/scope/configuration was drawn
from the wrong place, never the formula:** *when a metric compares two tracked points, check
first whether either point is where the physics happens.* Both were proxies here, and the fix
was two numbers off a drawing plus one recording in which the fixture was deliberately placed.
It also **retires an arbitrary bar**: the tolerance was a statistic until the prop's dimensions
were available, and a physical bar was reachable the whole time.

**This does not close the positional-tolerance study.** That measures what a *person* accepts;
this measures whether the *prop* would have touched them. They are different questions, and
`on-face %` is a necessary condition for the bump, not evidence that it felt right.

# Phase 20 — the contact latches, exported (2026-08-17)

## 81. THE `k`-PRESS LATCHES ARRIVE — the reference is now an independent measurement, and the result holds

`data/D2_contact_alignment_20260817/` (`d2_contact_ref_poses_v1`, **55 latches, 46 usable,
all five subjects**) → re-run of `experiments/d2_prop_face.py` → `notes/d2/prop_face.json`.
**Eric exported the full EE pose for every `k`-press**, which is exactly what §80 said was
missing and could not be reached from the corpus export.

### First, a correction to §80

§80's external anchor was three held close approaches found geometrically in
`D2_01_Calibration`. **They are not the latches.** The export shows that bag's rep1–3 with the
fist **1105–1118 mm** from the prop — `usable_for_offset: false`, orientation-only, exactly as
the node always claimed. The holds were some other deliberate placement in the same recording.
They agreed with the demo contacts to 5.6 mm, so the anchor was not *wrong*; it was **not the
instrument it was labelled as**, and §80 is amended accordingly.

### The reference, measured rather than inferred

Admission is the export's own `usable_for_offset` **plus** `corpus_role == scoring_demos`
(a subject's latches are not all from its released bag) **plus** a declared stillness bar of
**20 mm** max body position sd — declared here because the export deliberately leaves stillness
a judgement rather than a hidden threshold. That yields 3 latches per subject, except D2_05
where 3 of 4 are dropped for motion (body sd 114–140 mm) leaving **n = 1**.

**Sign trap, recorded because it is the D2-3 pattern:** the export stores
`d_ee = (EE contact face) − (body origin)`; the scorer works in `r = fist − EE`. They are
negatives, and inverting it displaces the reference by twice the offset while leaving every
count and label intact.

| subject | latch `r` [up, lat, norm] mm | demo-derived `r` | in-face Δ |
|---|---|---|---|
| D2_01 | [51.0, −42.7, −4.5] | [47.1, −36.8, −4.9] | 7.1 mm |
| D2_02 | [68.5, −31.7, +0.1] | [54.5, −29.9, +10.8] | 14.0 mm |
| D2_03 | [55.4, −16.3, −4.7] | [52.8, −20.6, −6.3] | 5.0 mm |
| D2_04 | [59.0, −31.2, −3.6] | [50.7, −41.4, −8.0] | 13.2 mm |
| D2_05 | [50.6, −34.0, +19.9] *(n=1)* | [54.1, −29.4, +9.2] | 5.8 mm |

**Demo minus latch is mean [−5.0, −0.4, −1.3] mm, sd [5.8, 6.0, 7.0]** — *scatter, not a
systematic landing offset*, and of the same magnitude as the fixture's own reproducibility
(below). The deliberately-aligned pose and the actual bumps agree to within how well the
fixture can be re-donned.

### ⚑ The headline: the result is ROBUST to the reference

Both references scored on identical takes, LOSO, 290 takes, 0 mm dilation:

| arm | on-face % (**latch**) | on-face % (demo-LOSO) | Δ | reach % (latch) | reach % (demo) |
|---|---|---|---|---|---|
| **demonstration** | **93.4** | **93.4** | **+0.0** | **75.9** | 65.5 |
| **kmp (gated)** | **91.7** | 92.8 | −1.0 | 37.9 | 36.9 |
| `knn k=100` | 92.1 | 91.7 | +0.3 | 41.0 | 39.3 |
| `dist` | **72.8** | 66.2 | +6.6 | 20.3 | 12.4 |
| `hold` | 9.7 | 4.5 | +5.2 | 0.0 | 0.0 |

**The references differ by 5–14 mm in-face and the demonstration's on-face rate does not move at
all (93.4 % both ways).** The KMP moves −1.0 points, the k-NN +0.3 — both inside fold noise.
**§80's conclusions stand under an independent reference**, which is the check that licenses
them. What does move is `dist`, from 66.2 → 72.8 %; the capability gap narrows but holds
decisively (**27.2 % miss against the KMP's 8.3 %**, and on every fold).

**`reach %` improves materially and is now better founded** — the demonstration reaches the face
plane on **75.9 %** against 65.5 %. §80 showed the LOSO reference made reach a deterministic
function of fixture donning; a per-subject measured plane removes that. It is still the weaker
half of the metric and `on-face %` remains the number to quote.

**End-to-end validation, and it is the strongest one available:** at a 15 mm fist dilation the
demonstration is **100.0 %** on-face under the independent reference. **Every demonstrated bump
lands on the modelled prop face** once the fist's own extent is allowed. Face geometry, latch
reference and axis convention are mutually consistent with the physics.

### ⚑ Fixture reproducibility — open item 25 answered by a side door

D2_01 latched in **8 separate bags**, i.e. 8 donnings. That is the re-don repeat that has been
open since D1 and "five sessions overdue", arriving as a by-product:

| | up | lateral | normal |
|---|---|---|---|
| **within**-donning sd | 3.1 | 4.1 | 3.2 mm |
| **across**-donning sd | **4.1** | **10.4** | **5.3** mm |

So the hand fixture reproduces to **~3–4 mm within a donning** and **4–10 mm across donnings**,
with **lateral the least reproducible axis**. Two consequences: this is the floor on how well
*any* per-subject reference can be known, and it is **why the demo-minus-latch deltas above must
not be read as a systematic landing offset** — they are the same size. Note the axis ordering is
fortunate: the least reproducible axis (lateral, 10.4 mm) is the one with ±43 mm of face
tolerance, while the tight axis (vertical, ±25 mm) reproduces to 4.1 mm.

### Two further things the latch export makes measurable

1. **A per-subject contact-detector bias along the closing axis.** The latch normal is a *true*
   contact plane, so the demos' normal deviation from it is how far short or proud the detected
   contact frame fires: **−0.4 / +10.7 / −1.6 / −4.4 mm** for D2_01–04. Three of four sit within
   a few mm; **D2_02 fires ~11 mm early**. That is a *detector* property, not a model error, and
   it was previously invisible because the plane was estimated from the detections themselves.
   D2_05's is not readable at n = 1.
2. **The fixture offset in the hand's OWN frame** (`d_body_frame_mm`, invariant to how the fist
   was held): **59.3 / 74.9 / 58.0 / 67.1 / 74.0 mm** across subjects. This is the
   marker-to-contact-surface distance as a per-subject anatomical constant, and it spans ~17 mm —
   real variation in hand size and how the marker plate sits, now measured rather than absorbed.

### Caveats

* **Three latches per subject in the released bag, and D2_05 has one.** D2_05 is also the
  different-commit-rule subject and is the worst fold for every arm (KMP 32.8 % miss, demonstration
  12.1 %). **That fold's number is the least trustworthy in the table** and should be conditioned
  on, not pooled.
* **Per-subject reference is measurement calibration, not enrollment.** It never touches the model
  — D2-9 #7 is about the input channel, and the latch is an instrument constant. But it *is*
  per-subject information used in scoring, so it is declared, and the `demo_loso` arm is retained
  precisely so the dependence can be read.
* **KMP vs k-NN is, if anything, more clearly a tie**: 259 both on face, 16 neither, **7 KMP-only,
  8 k-NN-only**. Consistent with §69, §75, §79 and §80.

### What this closes

The reference offset is no longer estimated from the data being scored — for any subject. That
was the last circular quantity in the contact metric, and it was closed by a re-export of
recordings that already existed, exactly as §80 predicted. **Method note worth keeping:** the
fix was not a better estimator, it was **asking the capture side for a measurement that had
already been made** — the same shape as §65, and the opposite outcome.

## 82. METRIC AUDIT — which error metrics depend on the contact offset, and which cannot

**Raised by Eric: "do the error metrics need updating — e.g. `pos@contact` to account for the
contact offset?"** The answer splits cleanly, and half of it is a *don't*.

### `pos@contact` needs NO offset correction — and applying one would be a second error

`endpoint_mm = ‖pred[:, −1] − true[:, −1]‖` compares the **predicted EE to the demonstrated EE**.
Both terms are **the same tracked point on the same rigid prop**, so the fixture offset appears
in both and **cancels exactly**. The same holds for `rmse_*`, `frac_err_*`, `shape_r`, `sync_ms`,
hold creep, RMS jerk and the eq. 26 covariance — every one is EE-vs-EE or EE-only.

**`pos@contact`'s defect is the temporal/spatial conflation §79 identified, not a missing
offset.** They are different problems with different fixes, and adding an offset to an
already-cancelling quantity would inject the very bias the metric currently avoids.

### The affected family is everything derived from the fist↔EE gap

`g(t) = (p_fist − p_EE)·û − s₀` with `s₀ = (R_EE·r̄)·û`. `r̄` sets the contact plane directly, so
it drives **`never_arrives`, `min_gap`, signed `Δt`, the residual-gap figure**, §79's
alignment/shortfall decomposition, and §80/§81's prop-face metric (already on the latch).
Consumers: `d2_arrival`, `d2_kmp`, `d2_predictions`, `d2_contact_alignment`, `nref_sweep`.

`experiments/d2_contact_offset.py` is now the **single source of truth** for the fixture offset,
and `d2_arrival.py` takes `demo` (shipped) or `latch` (§81), writing to separate artifacts.

### ⚑ Pooled it looks robust. Per subject it is not — and that is §77's pattern again

| | pooled Δ (latch − demo) |
|---|---|
| `never_arrives` | +0.1 to +1.1 points |
| `min_gap` | +2.0 to +3.8 mm |
| signed `Δt` | +0.3 to +3.8 ms — **inside the ~25 ms cross-stream ceiling** |
| perpendicular miss | −0.3 to +1.1 mm |

That reads as a metric insensitive to its reference. **It is not.** Per fold, `dist`:

| fold | never-arrives, demo ref | latch ref |
|---|---|---|
| D2_01 | 77.6 % | 79.6 % |
| **D2_02** | **50.9 %** | **100.0 %** |
| D2_03 | 61.1 % | 72.0 % |
| D2_04 | 81.6 % | 84.1 % |
| **D2_05** | **58.2 %** | **31.0 %** |

**D2_02 and D2_05 swing 49 and 27 points in opposite directions and cancel in the pool.** A
~10 mm shift in the contact plane is enough to do it, because `never_arrives` is a **binary
threshold on that plane** and the median shortfall is only a few mm.

**This puts a number on a caveat §77 already carried.** `never_arrives` was flagged as a
threshold on a plane uncertain by 11.6–17.5 mm; the measured consequence is **up to 50 points of
fold-level movement**. It is confirmed as a **paired, single-reference** statistic — never
comparable across references, test sets or corpora.

### The two references answer different questions — do NOT silently swap

* the **latch** says where contact physically *is*;
* the **demo-derived** offset says where the *contact detector fires*.

Their difference is precisely the per-subject detector bias of §81. For *"did the robot reach the
person"* the latch is the right plane; for continuity with W4 and §72 the demo-derived one is
what shipped. **Both are retained** (`notes/d2/arrival.json`, `notes/d2/arrival_latch.json`);
swapping silently would move a fold-level headline by up to 50 points.

### §79's headline pair under the per-subject latch reference

| arm | perp median (latch) | perp median (demo-derived) |
|---|---|---|
| demonstration | **12.5 mm** | 15.6 mm |
| kmp (gated) | **15.2 mm** | 14.5 mm |
| `knn k=100` | 14.7 mm | 12.8 mm |
| `dist` | 23.5 mm | 26.5 mm |

**The demonstration improves (15.6 → 12.5 mm)** because a per-subject measured reference removes
the pooling error from its own contacts; the model arms barely move. So the KMP-minus-demonstration
alignment gap **widens from ~+0.6 mm to +2.7 mm** — still small, still the same conclusion (*the
model aligns with the person about as well as the operator did*), but no longer flattered by a
reference that pooled the demonstration's own scatter into its bar.

### A connection worth following: D2_02

D2_02 is simultaneously (a) the subject whose latch-vs-demo offset differs most (**17.9 mm** on
the closing axis), (b) the fold whose arrival swings 49 points, and (c) the holder of the
corpus's worst per-take registration jitter — **p90 18.14 mm**, ~5× every other subject
(`notes/d2/OPEN_ITEMS.md` #1, parked since W1). Those three numbers are the same size.
**Hypothesis, not a result:** the registration jitter is displacing D2_02's apparent contact
plane, and it would explain why its detector appears to fire ~11 mm early. It **upgrades the
parked registration item from cosmetic to load-bearing** and is worth one targeted check before
D2_02 is used in any absolute-contact claim.

### What to quote

Unchanged: **`on-face %` (§80/§81)** for placement, and it is the most reference-robust number
in the set — it uses only the two *in-face* coordinates, so the plane's position cannot move it.
`pos@contact` stays demoted and **uncorrected**. `never_arrives` stays a paired comparator with
its reference stated. **Method rule earned:** *check whether a metric's two terms are the same
physical point before "correcting" it — and check reference sensitivity per fold, never pooled.*

## 83. D2_02, first pass — §82's registration hypothesis FALSIFIED (correct), hand-body attribution WRONG

> **⚠ CORRECTED BY §84.** The falsification of §82 below is sound and stands. **The positive
> attribution — "the hand rigid body changed frame" — is wrong**, and wrong by a method error worth
> keeping: it was inferred from a **hand-versus-forearm** comparison, which cannot say *which of the
> two* moved. It was the **forearm** (`Observed_LA`), at a **different time**, and it does not touch
> the contact geometry at all. The prescription "treat D2_02 as two donning segments" is also
> withdrawn — it is not a donning event. Read §84 for the diagnosis; read this section for the
> falsification and for the error.

§82 closed by proposing that D2_02's registration jitter was displacing its apparent contact
plane. **That hypothesis is wrong, and it is worth recording how it died** — it was the
right-shaped guess (three numbers of the same size) and it still failed every direct test.

### Three independent falsifications

1. **The mechanism should be 1:1 and it is not.** A registration error displaces the *fist*
   relative to the *EE* exactly, so per-take registration deviation must appear in the per-take
   contact-offset residual. Regressed, in the prop frame, per subject: correlation of the
   magnitudes is **0.10 / 0.13 / −0.06 / −0.09 / −0.05** — nothing, on any subject, and the
   per-axis slopes are inconsistent in sign (−3.43 to +1.38 where the hypothesis demands +1).
2. **It is an order of magnitude too small.** Median per-take registration deviation is
   **1.0–2.3 mm**; median contact-offset residual is **11.7–16.8 mm**. D2_02's headline 18.14 mm
   is a **p90**, not a typical take.
3. ⚑ **`robot_top` says the robot never moved.** Tracked continuously as the registration-drift
   monitor (D2-4), its pose shifts by **0.13 mm across D2_02's entire 19.8-minute session**
   (D2_01 0.11 mm, D2_03 0.11 mm). The physical mocap↔base geometry was stable throughout.

### What actually happened: the hand marker body changed frame partway through

Expressing the hand's pose in its **own forearm's** frame during the hold — a quantity anatomy
cannot step — and scanning for a single changepoint:

| subject | best split (order) | step | within-segment noise | ratio | variance explained |
|---|---|---|---|---|---|
| D2_01 | 21 | 1.9° | 2.2° | 0.9× | 4.6 % |
| **D2_02** | **28** | **18.5°** | **3.9°** | **4.7×** | **64.6 %** |
| D2_03 | 24 | 5.1° | 3.4° | 1.5× | 8.0 % |
| D2_04 | 12 | 6.7° | 4.1° | 1.6× | 15.3 % |
| D2_05 | 13 | 5.1° | 1.3° | 4.0× | 14.2 % |

**D2_02 splits into two donning regimes at realized order ~28**, and a single changepoint
explains **two-thirds of the variance**. No other subject comes close on variance explained.
Comparing its two halves directly: the fixture offset **in the hand's own frame** changes by
**44.2 mm** (magnitude preserved, 65.1 → 63.0 mm — so the body's frame *rotated* rather than the
plate travelling), the prop-frame contact offset steps **~34 mm along the contact normal**, and
the hand-vs-prop attitude at contact moves **+10.1°**. D2_01's control values are 5.7 mm and
−1.3°.

**This is track C's failure mode returning**: `fb0709`'s observed plate fell three times in-bag
and had to be split into five donning segments. The precedent and the handling both exist.

### It explains every D2_02 anomaly at once

* the **highest contact-offset dispersion in the corpus** (17.5 mm median, 37.5 p90) — two
  regimes pooled into one median;
* the **17.9 mm latch-vs-demo disagreement on the closing axis** (§81) — the latches are recorded
  at session start, so they measure **regime 1 only**, while the demo median pools both;
* the **49-point arrival swing** when the reference is swapped (§82) — a plane calibrated on one
  regime applied to both;
* the apparent **~11 mm early contact detector** (§81) — not a detector property at all.

### The registration outliers are real but are a SEPARATE, smaller issue

Four or five D2_02 takes carry a published `t_base_mocap` deviating **18–19.6 mm** from the
session median while `robot_top` says the geometry moved 0.13 mm. **The published per-take
registration is wrong on those takes, and `robot_top` is the evidence** — which is new: W1 parked
this as "field authority says use the per-take value" with no independent check available. There
now is one. This is a **capture-side registration-solve question**, not the cause of the contact
anomaly, and it does not block anything.

### What this changes

**D2_02 must be treated as two donning segments**, not one subject, in anything that uses an
absolute fist↔EE relationship — the contact reference, arrival, `never_arrives`, the prop-face
landing. It does **not** affect EE-vs-EE metrics (§82): `pos@contact`, RMSE, `frac_err`,
smoothness and covariance are untouched, because the fixture never enters them. **That is the
second time in three sections that the EE-vs-EE / fist-vs-EE split has decided what a finding
does and does not touch** — it is the right first question to ask of any new defect.

**Method note.** The hypothesis was generated from three numbers of the same magnitude and killed
by asking what mechanism would have to be true and testing it directly. **§77's catalogue gains a
companion rule: a coincidence of magnitudes is a reason to look, never a reason to believe** —
and the corpus carried its own control (`robot_top`) the whole time.

## 84. D2_02 RESOLVED — two independent events, and the contact one is BEHAVIOUR, not instrumentation

Continuation of §83, which got the falsification right and the attribution wrong.

### The method error in §83, because it is a general one

§83 compared the hand's pose **to the forearm's**, saw an 18.5° step, and concluded the *hand*
moved. **A relative measurement cannot attribute motion to either of its two members.** Scoring
all ten body pairs settles it immediately:

| pair | step @ order 28 | ratio |
|---|---|---|
| Hand vs **LA** | 18.5° | **4.7×** |
| Hand vs UA | 3.6° | 1.1× |
| Hand vs Torso | 0.9° | 0.4× |
| Hand vs Head | 0.9° | 0.2× |
| **LA** vs UA | 20.6° | **4.3×** |
| **LA** vs Torso | 25.7° | **6.3×** |
| **LA** vs Head | 23.7° | **4.2×** |
| UA / Torso / Head, pairwise | 1.2–5.6° | 0.3–1.9× |

**Every pair containing `Observed_LA` steps; no pair without it does.** The **forearm cluster**
moved, not the hand. **Rule: to attribute a relative change, score every pair — the member common
to all the moving pairs is the one that moved.**

### D2_02 has TWO unrelated events

**1. `Observed_LA` changed frame at realized order ~28.** Instrumentation. It invalidates D2_02's
forearm- and elbow-derived quantities after that point — and touches **nothing** in this
workspace's model path, because the forearm is not in the fist↔EE chain. (The two-segment arm
model was already retired on independent grounds.)

**2. The contact geometry changes at order ~39 — a different event, and behavioural.** Running the
changepoint on the quantity that actually matters, the **prop-frame contact offset**:

| subject | split @ order | step | ratio | variance explained |
|---|---|---|---|---|
| D2_01 | 24 | 6.3 mm | 0.6× | 3.0 % |
| **D2_02** | **46** | **39.6 mm** | **3.1×** | **35.1 %** |
| D2_03 | 18 | 14.4 mm | 0.7× | 11.8 % |
| D2_04 | 25 | 11.3 mm | 1.2× | 14.0 % |
| D2_05 | 12 | 14.1 mm | 1.1× | 9.4 % |

and it is **bimodal rather than a step** — from ~order 39 the takes alternate between two modes,
the second becoming dominant (44 takes in mode 1, 14 in mode 2).

### What it is: where on the fist the prop lands

Between the two modes, with the offset magnitude **preserved** (66.0 → 64.2 mm):

* prop-frame offset: `[57.7, −30.2, 8.4]` → `[34.5, −29.2, 45.3]` — rotated **37.6°**
* **hand**-frame offset: `[5.8, −17.1, 63.4]` → `[7.5, −54.0, 33.9]` — moved **47.2 mm**
* true relative hand↔prop attitude change: only **11.9°** — far too small to rotate a 65 mm vector
  by 40° (that would give ~13 mm, against 47 observed)

**The vector from the marker to the contact face rotates around the fist at constant length.** A
fist is roughly a ball ~64 mm in radius about a marker sitting above the hand, so this is the
subject **contacting the prop with a different part of their fist** — plausibly an adaptation to
D2_02's commit sitting ~50 mm high (α residual +50.5 mm, D2-6), which is the one thing that
session had to fight all the way through.

**Everything else is ruled out with evidence, not argument:**

| candidate | evidence against |
|---|---|
| registration | `robot_top` moved **0.13 mm** across the 19.8-min session; deviation uncorrelated with the contact residual (\|r\| ≤ 0.13) |
| hand fixture slip | hand vs Torso / UA / Head flat at **both** changepoints (0.2–1.7×) |
| contact detector firing early | fires at the true minimum on **every** take (contact-minus-min separation = **0.0 mm**) |
| tracking dropout / body re-solve | max `dt` **4.2 ms**, max angular step 2.25°/frame, no flips |
| a prop-frame artifact | the step is present in **base** coordinates too (43.5 mm, 3.6×) |

### ⚑ This is a corpus-wide property, not a D2_02 defect — and it explains the metric behaviour

**The marker→contact-point vector is a BEHAVIOURAL variable, not a fixture constant.** D2_02 is
the extreme case; `calibrate_contact_surface`'s own docstring already said it — *"most of the
scalar spread is direction, not magnitude — it is where on the fist the prop lands"*. **No
per-subject calibration can fix this, because it is not a calibration error.**

That is exactly why the two metrics behaved as they did (§82):

* **`on-face %` is robust** — it asks whether the prop face and the fist *met*, a question
  independent of *which part* of the fist landed. D2_02's demonstrations still land on the face
  **89.7 %** of the time straight through the mode change.
* **`never_arrives` swung 49 points** — it is a threshold on a *specific plane*, and the plane's
  position depends on the contact point.

> **⚠ RETRACTED BY §88 (2026-08-18) — the ball model was TESTED and it does not work.** The
> paragraph below is retained because the reasoning is instructive and the radius figures are
> correct; **the recommendation in it is withdrawn.** The offset it treats as a radius is
> **57.7–75.5 mm in-plane and only 0.1–19.9 mm along the face normal**, so applying it as a
> normal-direction gap term declares arrival ~64 mm early on every take, the demonstration
> included. §85's rule, applied to §84's own proposal: *a quantity is only an error if it is
> expressed where the error would be felt.* **Do not re-score anything under the ball model.**

**A direction-independent alternative exists** and is worth considering if arrival is ever
load-bearing: model the fist as a **ball of radius ~64 mm** about the marker, so the gap is
marker-to-face-plane distance minus the radius, with no direction term. The radius is strikingly
consistent **between** subjects (60.1 / 65.2 / 58.6 / 68.5 / 64.6 mm — spread of the medians only
**3.6 mm**), but its **within**-subject sd is 8–15 mm, comparable to the existing noise floor. So
it buys **robustness, not precision** — worth it for `never_arrives`, not a headline change.

### Handling — §83's prescription is withdrawn

**Do NOT treat D2_02 as two donning segments.** It is not a donning event, and splitting it would
segment a *behavioural* distribution the corpus is supposed to contain.

| metric class | action |
|---|---|
| EE-vs-EE (`pos@contact`, RMSE, `frac_err`, smoothness, covariance) | **none** — the fixture never enters (§82). Third finding in a row decided by this split. |
| `on-face %` (§80/§81) | **none** — robust by construction |
| arrival / `never_arrives` / `min_gap` | state the limit; D2_02's rate is **not comparable across references**. ~~Optionally re-score under the ball model~~ — **withdrawn, §88** |
| D2_02 forearm/elbow quantities after order 28 | invalid — unused here |

**Method rules earned, both general:** *to attribute a relative change, score every pair.* And
*run the changepoint on the quantity you care about, not on a proxy for it* — §83 scanned
hand-vs-forearm attitude and found order 28, which turned out to be a real but **irrelevant**
event; the contact offset's own changepoint is at 39–46.

## 85. Plan close — the forearm move is unique to D2_02, and the registration concern dissolves

The two items left open by §84, both now run.

### Item 1 — no other subject has a body that moved

Every body pair, every subject, scored at each subject's strongest candidate changepoint. The
diagnostic signature of a body having moved is **flagged in all of its own pairs, and in no pair
without it** (§84's rule):

| subject | candidate split | verdict |
|---|---|---|
| D2_01 | order 7 | **no** — 5 pairs flagged but diffuse; best common member is in 3/4 of its pairs with **2 flagged pairs without it**. Steps 3–10°, SS 23 %. |
| **D2_02** | order 28 | **YES — `Observed_LA`**, flagged in **4/4** of its pairs, **0** flagged pairs without it. Steps 18.5–25.7°, SS 65 %. |
| D2_03 | order 7 | **no** — nothing flagged; max ratio 1.6×. |
| D2_04 | order 12 | **no** — nothing flagged; max ratio 2.9×. |
| D2_05 | order 13 | **no** — 2 pairs flagged sharing **no common member**; steps 4.2–5.1°, SS 14 %. |

**D2_02's forearm cluster is the only body-movement event in the corpus.**

**D2_05's earlier 4.0× is a small-denominator artifact**, and it is worth recording as a rule.
Its hand-vs-forearm series has an unusually *low* within-segment noise floor (**1.3°** against
3.4–4.1° elsewhere), so a **5.1°** step — trivial in absolute terms, 14 % of variance — clears a
4× ratio bar that means something quite different on a noisier series. **A ratio needs an
absolute-magnitude companion**, exactly as `frac_err` accompanies RMSE elsewhere in this project.

### Item 2 — ⚑ the registration concern DISSOLVES, and the metric that raised it is the wrong one

D2_02's 14 outlier takes (deviation > 15 mm) turn out to share **almost identical deviation
vectors** — all ≈ `[−9, +8, −13] mm`. That is not jitter; the node published **two discrete
registration solutions** across the session, 44 takes on one and 14 on the other.

Substituting the session median barely moves the contact geometry (outlier takes 14.9 → 14.0 mm
residual; controls 14.2 → 13.6). **An 18 mm registration difference that displaces nothing is the
signature of a decomposition difference, not a geometric error** — the two solutions differ in
their (R, t) split while agreeing about where points actually are.

Confirmed directly, by asking where a point in the **interaction volume** lands under each
per-take registration rather than how long the translation vector is:

| subject | `reg_dev_mm` (translation-vector deviation) p90 | **actual displacement of an interaction-volume point** p90 | ratio |
|---|---|---|---|
| D2_01 | 3.32 mm | **1.24 mm** | 0.37 |
| **D2_02** | **18.14 mm** | **6.73 mm** | 0.37 |
| D2_03 | 6.70 mm | **2.72 mm** | 0.41 |
| D2_04 | 2.65 mm | **1.16 mm** | 0.44 |
| D2_05 | 1.99 mm | **0.96 mm** | 0.48 |

Worst single take corpus-wide: **8.0 mm**, not the 20.2 mm `reg_dev_mm` reports. Median take:
**0.5–1.2 mm**.

**`reg_dev_mm` overstates the geometric effect by 2.1–2.7×, consistently.** It measures the
**translation component of a rigid transform**, which is origin-dependent and not a geometric
quantity — the rotation partly compensates it. **The right metric is the displacement of a
representative point where the work happens.** This is the same family as the commit-frame axis
permutation and the prop-frame-vs-base checks: *a quantity is only an error if it is expressed
where the error would be felt.*

**Consequence: `notes/d2/OPEN_ITEMS.md` #1 closes.** D2_02's registration is not "~5× the other
subjects' and ~18 % of the modelled signal"; it is **6.7 mm p90 against a ~100 mm correction**,
in family with D2_03. Nothing in the corpus needs re-scoring for it, and the W1 decision to
follow field authority (per-take values) costs at most ~8 mm on one take and ~1 mm typically.
**Read any existing `reg_dev_mm` figure as ~2.5× the geometric effect**; the field is retained
unchanged so prior manifests stay reproducible.

### Where D2_02 finally lands

Three candidate causes were raised across §82–§85 and **all three are now closed as non-causes**:
registration (a decomposition artifact worth ~7 mm, §85), the hand fixture (flat against Torso,
UA and Head at both changepoints, §84), and the contact detector (fires at the true minimum on
every take, §84). The forearm cluster genuinely moved (§84) and is genuinely irrelevant to the
fist↔EE chain. **What remains is the behavioural finding: from order ~39 the subject contacted
the prop with a different part of the fist**, and that is a property of the interaction, not a
defect in the recording. It is the extreme case of something the corpus has everywhere —
**the marker→contact-point vector is behavioural, not a fixture constant** — and it is why
`on-face %` is robust and `never_arrives` is not.

---

## 86. THE ADMISSION GATE THAT NEVER EXISTED — per-take QC on contact and coordination ⚑ method gap closed

**Eric's question, 2026-08-17:** the demonstration itself scores **93.4 % on-face** (§80–§81),
so ~1 bump in 15 the operator's own contact would have missed the prop. *"Has any passing
criteria been implemented for the demos before being deemed good for the KMP? The
demonstrations are bound to have poor trials and therefore need to be checked and not assumed
that everything is perfect."*

**Answer: no, and it is a real gap.** Every D2 number in §45–§85 was fitted and scored on **all
290 segments** with **no take-level admission criterion of any kind**. Verified in code, not
assumed: `dataset_d2.load_d2` computes per-take quality *fields* — `n_stall`, `labelled_frac`,
`hold_frac`, travel distances, the reproduced contact separation — and `verify()` asserts
**corpus-level** counts, but **no downstream consumer ever filters on any of them.** `d2_kmp.py`
and `d2_loso.py` both take `load_d2` output whole.

**How the gap opened, because the mechanism is more interesting than the omission.** Track C had
`fistbump_qc.py` with a per-take manifest and explicit rejects; D1 had `d1_protocol_check.py`
scoring gates 1–10. D2 has had neither — because **the export arrived with the contact cut
already applied**, and that was tacitly read as the takes having been vetted. **Cutting the
segment is not the same as judging it.** The capture side decided *where the take ends*; nobody
decided *whether the take is any good*. The W1 gate was written to prove the loader was right
(and it did — it caught the inverted registration), and a loader gate answers a different
question from an admission gate.

### 86.1 The two failure families, and they are genuinely different

Frozen before running, into `notes/d2/take_qc.json`; every bar anchored on **protocol or fixture
geometry**, never on the realized distribution — a threshold read off the data it filters is
§77's failure mode wearing a QC costume.

| gate | rule | anchor | family |
|---|---|---|---|
| `demo_on_face` | face margin ≥ 0 mm | the **50 × 86 mm** prop face (§80) under the latch reference (§81) — the bump landed on the prop or it did not | contact |
| `no_lunge` | `ca_wait_ms > 0` | **CA-led protocol**: the arm holds its offer until the human is approaching, so launching *before* OA onset is a demonstrated lunge | coordination |
| `not_too_late` | `sep_at_ca_launch ≥ 100 mm` | **fixture**: marker 47–55 mm above the hand, face 50 mm tall — below ~100 mm the fist is already within one fixture-offset of the face and the human has closed everything | coordination |

**Result: 33 of 290 rejected (11.4 %)** — `demo_on_face` 19 (6.6 %), `no_lunge` 15 (5.2 %),
`not_too_late` 1 (0.3 %).

⚑ **The families are LARGELY DISJOINT, and that is the finding that justifies both gates:
contact-only 12, coordination-only 9, both 5.** A contact check alone would pass **nine takes in
which the two agents were visibly uncoordinated** — the arm lunging at a stationary human, up to
**1.58 s** before the fist began closing — because a lunge that happens to land on the prop still
scores as a hit. **`on-face %` is a landing test; it is blind to how the landing was reached.**
Eric's instinct that coordination needed a separate check was correct, and the overlap number is
what proves it rather than asserts it.

**Instrumental QC does not bind and never did.** `min_labelled_frac` is **1.000** on all 290
takes, exactly **one** take contains a stall, `dt_max` 33.3 ms. Recorded so *"checked"* is
distinguishable from *"assumed"* — but **the QC that matters on D2 is behavioural, not
instrumental.** This is the opposite of D1, where the sender stall was the whole story.

**Distribution of the rejects** — spread, not clustered: D2_01 3, D2_02 13 (22.4 %), D2_03 5,
D2_04 4, D2_05 8. By cell Z 18.2 %, H 16.7 %, X 13.3 %, P 10.0 %, N 8.0 %, S 6.7 %.

⚑ **D2_02's 13 rejections are NOT §84's behavioural change**, checked because it would have been
the obvious confound: they fall at session orders 0, 3, 10, 11, 12, 16, 25, 28, 33, 34, 37, 50, 55
— **spread across the whole session**, where §84's contact-geometry change begins at order ~39.
Independent defects. §84 stands unmodified.

### 86.2 The 2×2 — does exclusion change conclusions, or only make the test easier?

**The tempting next step is the trap.** Re-run the headline table on the survivors and quote the
better number: filtering the test set removes the takes every arm finds hardest, so **every arm
improves and the improvement says nothing about any of them.** Training and scoring are
independent choices, so run both (`experiments/d2_qc_effect.py` → `notes/d2/qc_effect.json`):

**on-face %, latch reference**

| arm | tr=all / sc=all *(shipped)* | tr=all / sc=admitted *(bar movement)* | tr=admitted / sc=all *(training hygiene)* | tr=admitted / sc=admitted |
|---|---|---|---|---|
| **demonstration** | 93.4 | **100.0** | 93.4 | 100.0 |
| **kmp (gated)** | 91.7 | 92.6 | **92.8** | 93.8 |
| `knn k=100` | **92.1** | 92.6 | 92.1 | 92.6 |
| `dist` | 72.8 | 72.4 | 72.4 | 72.0 |
| `hold` | 9.7 | 7.4 | 9.7 | 7.4 |
| *n* | 290 | 257 | 290 | 257 |

**The demonstration is the control, and it works in both directions.** It is not fitted, so
(a) its **+6.6** between score columns is **pure bar movement** — and it is 100.0 *by
construction*, since the contact gate defines it; and (b) its **0.0** between training columns is
the leakage check, which **passes**.

**Read the off-diagonals, never the corner.**

* **Bar movement:** demo **+6.6**, KMP **+0.9**, k-NN **+0.5**, `dist` **−0.4**, `hold` **−2.3**.
  **Every model gains far less than the demonstration does** — so the filter is overwhelmingly
  removing takes the *demonstration* failed, not takes the *models* failed. Those are largely
  different takes. `dist` and `hold` get **worse**, which is the giveaway that this column is not
  measuring model quality at all.
* **Training hygiene:** KMP **+1.1**, k-NN **0.0**, `dist` −0.4, `hold` 0.0.

⚑ **Training hygiene helps the KMP and does nothing for the k-NN, and the mechanism is
structural.** The KMP fits a **global** smooth map, so a single lunge demonstration — EE moving
while the fist is stationary — corrupts the hold region of that map *everywhere*. A k-NN at
k = 100 averages **locally** and a handful of outliers are simply outvoted. **This is the first
result in the project where the KMP's global-fit structure is a liability that cleaning fixes**,
and it is the mirror image of §70's finding that the same structure is what buys calibrated
uncertainty.

**Do not overclaim the direction change.** Shipped, KMP 91.7 < k-NN 92.1; with clean training,
KMP 92.8 > k-NN 92.1. **That is a swing of about two takes out of 290 and it does not separate
the two estimators** — §79's McNemar result (p = 0.122) is unaffected, and **§78's rule binds:
when offline numbers are this close, do not decide on decimal places.** What is worth carrying is
not the ordering but the **asymmetry in sensitivity**: the KMP is the arm that *responds* to
training quality, which is a statement about the estimator, not a win over the other one.

### 86.3 What this does and does not license

**Reported, not gated:** segment duration (median 1.99 s, max **21.96 s**) and EE travel (min
18.2 mm). A long segment is usually the operator waiting; a small EE travel is **correct** on the
Z (δ = 0) cell. **Gating either would delete a designed condition and call it cleaning.**

**Exclusion is applied per TAKE, never within a take.** Dropping frames inside a take is sample
selection — the trap `CLAUDE.md` flags for the parked-fist degeneracy: it leaves a biased
remainder and changes the input distribution without changing the protocol.

**The design cost is real and is reported per fold.** Levels are balanced within subject (D2-7),
and the gate breaks that unevenly: D2_02 loses H 6→3, X 18→14, Z 6→4; D2_05 loses X 20→15,
P 6→4. **Any per-cell statistic on a filtered corpus is unbalanced on those folds** and must say
so.

⚑ **RECOMMENDATION, and the two halves are not the same decision.**

1. **Apply the gate to TRAINING.** It is defensible without qualification: the fit should not
   learn from a demonstrated lunge or a bump that missed the prop, the demonstration control
   proves no leakage, and it is the only cell in the 2×2 that measures anything about the model.
   **Quote `train_admitted / score_all`** — clean fit, untouched test.
2. **Do NOT quote the filtered SCORING column as a headline.** It is a **different, easier
   question**, and the demonstration's +6.6 is the measure of how much easier. If it is reported
   at all it travels with the demonstration's row attached, so the reader can price it.

**And the honest caveat that outranks both:** this is post-hoc selection on a corpus whose
multiple-comparisons budget was declared spent. The gate is defensible because **every threshold
is physical and was frozen before the first score** — but *whether* the corpus is refiltered is a
capture/decision call, not something this workspace should apply silently. **The shipped §72/§80
numbers stay as they are; §86 is the amendment, not a replacement.**

**Standing rule earned (§77 catalogue, fourteenth instance — and the first that is an *absent*
check rather than a wrong null):** *an export that arrives pre-segmented has had its **boundaries**
decided, not its **quality** judged. A loader gate proves the loader; an admission gate proves the
take. Build both, and never let the first stand in for the second.*

---

## 87. M1/M2 — `pos@contact` DECOMPOSED into placement and lag ⚑ new metrics, and a void gate

Implements `notes/d2/ENDPOINT_DECOMP_PLAN.md`, whose definitions and thresholds were frozen
before a line was written. `experiments/d2_endpoint_decomp.py` → `notes/d2/endpoint_decomp.json`.
**Nothing was refitted** — same LOSO harness, one extra projection per take. `endpoint_mm`,
`d2_arrival.py` and `d1_metrics.py` are untouched, so every §55/§72 number stays reproducible.

**Eric's proposal, and the frame already existed.** `pos@contact` is a full 3-D distance, so an
aligned-but-lagging output is charged the same as a misaligned one (§79's conflation). Resolving
`p_pred − p_demo` in the **demonstrated prop frame** splits it: in-plane = placement, normal =
the closing axis, where a timing error shows up as distance.

### 87.1 The results

| arm | `pos@contact` | **M1 place** | \|vert\| | \|lat\| | **M2 along** | M2 as ms | M2 ÷ endpoint | short % | path-match |
|---|---|---|---|---|---|---|---|---|---|
| **kmp gated** | 26.7 | **16.6** | 11.7 | 7.6 | **−14.7** | +69 | 0.67 | 48.3 | 0.77 |
| kmp ungated | 26.7 | 16.6 | 11.7 | 7.6 | −14.7 | +69 | 0.67 | 48.3 | 0.77 |
| `knn k=100` | 25.2 | **16.3** | 10.7 | 8.6 | **−11.5** | +67 | 0.62 | 51.7 | 0.84 |
| `dist` | 37.6 | 24.4 | 18.1 | 11.9 | −24.8 | +126 | 0.69 | 63.4 | **0.52** |
| `hold` | 103.7 | 61.6 | 48.9 | 33.8 | −82.8 | +435 | 0.79 | 100.0 | **0.00** |

⚑ **62–69 % of `pos@contact` was never placement at all.** The conflation §79 named is not a
rounding term; it is most of the metric.

⚑ **The KMP's `pos@contact` deficit against the k-NN is entirely on the closing axis.**
Placement is a **tie** — 16.6 vs 16.3 mm, and on the axis that binds (vertical, ±25 mm of face)
the KMP is 11.7 against 10.7. The whole 1.5 mm endpoint gap is 14.7 vs 11.5 mm of lag.
**"As well-placed, slightly laggier" is a different and more actionable statement than "less
accurate", and the conflated metric could not express it.** It also does not change §78's ruling:
these are ~1 mm differences on 290 takes and still do not separate the two estimators.

**Every arm sits *behind* the demonstrated contact point** — the EE-vs-EE echo of §79's
"aligned but short" (49 %). Here it is `short %`: on **48.3 %** of takes the gated KMP's EE is
stalled or retreating at `t*`, so the shortfall is **irrecoverable**, not a delay.

### 87.2 ⚑ THE FROZEN GATE IS **VOID**, NOT FAILED — its reference was frame quantisation

The plan pre-registered: *Spearman ρ(`along_ms`, arrival `Δt`) ≥ 0.5, per arm; on failure the
temporal reading is withdrawn.* Realized ρ = **−0.09 to −0.17**. Taken at face value that is a
clean failure. **It is not, and the check that caught it is a one-line sanity read on the
reference itself:**

> Arrival `Δt` takes **four values — 0, 4.17, 8.33, 12.50 ms — on 97.7 % of takes**, which are
> exact multiples of the 4.167 ms frame period, **in identical proportions for every arm
> including `hold`.** sd 6.3–7.0 ms, entirely inside the ~25 ms cross-stream ceiling.

**A quantity that is distributed identically for a stationary arm and a fitted model carries no
model signal.** `Δt` here is measuring *which frame the gap crossing lands in*, because `t*` is
by construction the closest-approach frame the contact cut was defined on. Correlating against it
tests the grid, not the hypothesis. Recorded as **VOID** — §58's *indeterminate* bucket, the rule
this project earned precisely so a real effect is not forced into a wrong label by a broken test.

**This is §77's fourteenth instance and the third whose defect is the *reference*, not the
formula.** New standing check, cheap and general: **before correlating against a reference
quantity, count its distinct values and check it differs between a real model and a null.** If
`hold` and the KMP have the same distribution, the reference is instrumentation.

### 87.3 The post-hoc replacement — and it has a working positive control

Declared post-hoc, therefore **weaker than a pre-registered gate**, and labelled so everywhere.

**The path-match test.** If the closing-axis deficit is a *delay*, the prediction at `t*` should
lie on the demonstration's **own earlier path** — so matching on the normal axis alone ought to
collapse the in-plane residual too. Ratio = in-plane residual at the matched time ÷ `place_mm`.
Reference-free: two EE trajectories, no fist, no gap plane, no contact offset.

**Two arms validate the test by construction, and both behave exactly as they must:**

* **`hold` → 0.00.** The commit pose *is* on the demonstration's path (the demo starts there),
  so matching back must find it exactly, residual 0. **Positive control, passed.**
* **`dist` → 0.52, the most delay-like learned arm.** A separation-keyed lookup returns a point
  *on the training path*, re-parameterised by distance — so it should land on the path at the
  wrong time, and it does. **The test recovers a property of `dist` that follows from its
  definition and was not put in by hand.**

**The learned arms are on a DIFFERENT PATH: KMP 0.77, k-NN 0.84.** Matching out the closing-axis
offset removes only ~23 % of the KMP's planar error. Two consequences:

1. **M1 is mostly genuine placement — which is exactly the job it was built for.** The demo's EE
   moves in all three axes during the approach, so a pure time lag would contaminate the in-plane
   error too; the ratio says it largely does not.
2. **M2's deficit is NOT a pure delay.** `along_ms` is therefore reported as an **upper bound on
   the temporal component**, never as "the lag". The temporal interpretation is **qualified, not
   accepted and not withdrawn** — which is the honest third answer the void gate left available.

### 87.4 Status and scope

**M1 `place_mm` is promoted** to the reference-free spatial metric: EE-vs-EE, so the fixture
offset cancels exactly (§82) and **no reference choice can move it** — unlike §79's perp/along
pair, which is fist-vs-EE and shifts when the reference is swapped. Reported as a **signed
vert/lat pair as well as a magnitude**, because the face tolerance is asymmetric (±25 vs ±43 mm)
and a scalar hides the axis that binds.

**`place_on_face_pct`** (planar error alone, latch reference, evaluated at `t*`) is **91.0 %** for
the gated KMP against `on-face %` 91.7 — so the planar channel accounts for essentially all of
the on-face result, and the event choice contributes little.

**Not a replacement.** `on-face %` remains the primary contact headline — it asks the physical
question and is robust to the reference. `pos@contact` stays in the tables with DEMOTED status
for §55/§72 continuity and D1 comparability. **Adding a better metric is not licence to delete
the one every prior number was quoted in.**

**One deviation from the plan, recorded rather than substituted silently.** The plan defined the
lag/short split as "the trajectory crosses the plane later in the segment", but the scoring
segment **ends** at `t*` (`scoring_seg` appends the contact frame last), so there is no "later".
The observable used is the predicted EE's **velocity along +z at `t*`** — still advancing ⇒ lag,
stalled ⇒ short. It is an observable of the prediction, not a yardstick between arms, so it does
not reintroduce the self-referential defect that retired `sync_ms`.

**⚑ §87 AMENDMENT (2026-08-17) — the face-centre offset, checked after Eric flagged it.** `/t_ee`
sits on the face's **top edge** and the 50 mm face runs in **−x** from it, so `FACE_CENTRE` is
**25 mm below** the tracked point. Two consequences, and they point in opposite directions:

* **M1 and M2 are EXACTLY invariant to it, so it cannot explain the vertical bias.** Both are
  differences of the **same tracked point on the same rigid prop**, so a constant fixture offset
  appears in both terms and cancels — the §82 argument, applied to a second offset. The only
  leakage route is the prop *attitude* differing between predicted and demonstrated pose, which
  is 2.7–4.2° (§61) over a 25 mm lever ≈ **1.3 mm**. **The −10.8 mm downward median is real.**
* ⚠ **One derived statistic WAS wrong.** The `|place_vert| > 25` breach rate assumes the
  demonstration landed at the face *centre*, discarding per-take headroom — a downward model
  error from a demo that landed high still stays on the face. It runs **~7 points pessimistic**
  (15.5 % vs the correct 9.0 % off-face). **Demoted to a labelled proxy; quote
  `place_on_face_pct` = 91.0 %**, which shifts the actual landing.

**Measured landing distribution, which is why the proxy is only mildly wrong:** demos land at a
vertical median **−2.5 mm** from face centre (p10–p90 −18.5 → +12.8), i.e. ~27.5 mm *below* the
tracked point — **27.5 mm of upward and 22.5 mm of downward headroom**, near-symmetric.

**New: the model's own contribution.** Of the bumps the demonstration landed (n = 256 at `t*`),
the gated KMP's planar error keeps **93.8 %** on the face, k-NN 92.6 %, `dist` 71.5 %. *(The
n = 256 is evaluated at `t*`; §80's 93.4 % demo rate is at the gap-crossing instant — different
events, and §80's remains the headline.)*

**And the bias is not the estimator's.** A −10.8 / −9.2 / −17.2 mm downward median shared by a
KMP, a k-NN **and** a non-learned lookup is a property of the geometry all three inherit, not of
any of them. It points at **commit height** — the axis the α finding lives on (D2-6) — which is
the same conclusion §80 reached from the miss counts.

---

## 88. The ball model — TESTED and REJECTED ⚑ §84's recommendation withdrawn

**Why this was run.** Eric, 2026-08-18: fists differ in size, so the per-subject contact latches
(§81) ought to inform the *acceptable contact region* per subject, not just its centre. That is
exactly §84's parked proposal — **model the fist as a ball of radius ~64 mm about the marker**,
making the contact test direction-independent and the extent per-subject-measurable. §84
recommended it for `never_arrives`; §80's fist-extent dilation (0/15/30 mm) is currently
**global**, which is the gap the proposal would close.

**It does not work, and the reason is visible before any model is scored.**
`experiments/d2_ball_model.py` → `notes/d2/ball_model.json`.

**Method note — it runs off the frozen prediction cache, with a reproduction gate.** Rather than
refitting, it reads `notes/d2/predictions/` and **first reproduces §80/§81's point-model on-face
% from that cache**. Agreement is exact (worst |Δ| = **0.0000 pt** across all six arms), so the
ball numbers are scored on the same artifact the headline was. *A cheap gate that makes a cached
re-analysis trustworthy: reproduce the shipped number before computing the new one.*

### 88.1 Four diagnostics, in the order that localises the failure

**1. The marker is outside the face.** At contact the marker sits, in the prop frame, at median
**[54.0, −36.2, −4.2] mm**, and the face's top edge is at `x = 0`. **The marker is 54 mm *above*
the rectangle** — and only ~4 mm off its plane. A sphere centred there is tangent to the face
**plane** at the point directly below its centre, i.e. 54 mm above the face. **A marker-centred
ball can never *land* on the face.** It registers a hit only by grazing the rectangle's top
*edge* in 3-D.

**2. So it measures arrival, not placement.** Scored as a 3-D overlap test, on the demonstration:

| | ball-hit rate |
|---|---|
| takes that **reached** the face plane | **64.1 %** |
| takes that **did not** reach | **87.1 %** |

**A placement metric cannot pass non-arriving takes more often than arriving ones.** This is the
§79/§87 conflation returning through a new door — the ball charges along-axis distance as spatial
miss. The demonstration's own on-face rate falls **93.4 → 69.7 %** on takes that were real,
successful bumps.

**3. Neither radius convention rescues it.** Scored under both the naive `R = ‖r_ref‖`
(66.2 ± 6.3 mm) and the geometrically correct tangency radius `R = dist(r_ref → rectangle)`
(57.8 ± 6.6 mm) — demonstration **86.6 %** and **69.7 %** respectively, against 93.4 % shipped.

**4. ⚑ And §84's own formulation fails on its own terms, for the same reason.** §84 defined the
gap as *marker-to-face-**plane** distance minus the radius*. Decomposed, the marker→contact
offset is:

| | in-plane ‖(x,y)‖ | along-normal ‖z‖ |
|---|---|---|
| D2_01…05 | **57.7 / 75.5 / 57.7 / 66.8 / 61.0 mm** | **4.5 / 0.1 / 4.7 / 3.6 / 19.9 mm** |

**The offset is essentially entirely in-plane**, so a radius applied along the normal is applied
on the axis where the offset does not exist. At the demonstration's own closest approach the
marker is a median **2.0 mm** from the plane, so §84's gap is **−63.5 mm** — arrival declared
~64 mm early on **every** take, `hold` and `dist` included. This is §85's rule turned on §84:
*a quantity is only an error if it is expressed where the error would be felt.*

### 88.2 The fix collapses to what already ships

Centring the ball on the **fist** rather than the marker requires the offset `m` — the
direction-dependence the proposal existed to remove. And a sphere is tangent to the plane
directly below its centre, so once `m` is applied the test *is* the point model, dilated by the
ball's in-plane footprint. **Verified rather than argued:**

| arm | point model (§80/§81) | fist-centred ball | discordant |
|---|---|---|---|
| demonstration | 93.4 | 92.4 | 5/290 |
| kmp (gated) | 91.7 | 90.7 | 7/290 |
| `knn k=100` | 92.1 | 91.0 | 3/290 |
| `dist` | 72.8 | 73.4 | 4/290 |
| `hold` | 9.7 | 9.7 | **0/290** |

The 0–7 take discordance is the **evaluation-instant rule** (`argmin |c_z|` vs first plane
crossing), not the solid model. **A fist-centred ball is `on-face %` plus a dilation — which is
already the 0/15/30 mm sensitivity in `prop_face.json`.**

### 88.3 The per-subject-extent question is VOID, not answered

Reported anyway, because a void result and a null result are different things (§58): per-subject
vs LOSO-pooled radius moves each arm by **−1.0 to +2.8 points** with 34–71 discordant takes. Those
are two settings of a metric that does not measure the intended quantity, so **the numbers carry
no signal about fist extent** and must not be quoted as evidence that extent does or does not
matter.

**What survives from the premise, and it is already handled.** Fist size *does* vary — tangency
radius **51.2 → 68.5 mm** across the five subjects — and the **per-subject centre correction from
the latches absorbs it** (§81; `d2_prop_face.py` takes `latch["ref"][s]` per subject, not a
pooled offset). What this corpus cannot support is a *direction-independent extent* term, because
on this fixture the marker is not inside the fist in the direction of the face.

### 88.4 What does not change

**Nothing.** No number in §45–§87 moves, and the reason is §82: the primary accuracy family is
**EE-vs-EE** — `rmse_approach`, `frac_err`, `place_mm`, `along_mm`, `shape_r`, hold creep, jerk,
eq.26 covariance — and the fixture offset cancels exactly in all of it. The one
reference-dependent headline, **`on-face %`, is already documented as robust** (93.4 % under both
references, §81). Arrival, the family §84 scoped the proposal to, is already demoted:
`never_arrives` is **paired-only** and `reach %` is **not a headline** (§80).

**So this section exists to retract an instruction, not to record a result.** §84 carried a live
"optionally re-score under the ball model"; leaving a wrong next-step in the outbound record is
the one cost that staying silent would not have paid. The evidence stays workspace-local
(`experiments/d2_ball_model.py`, `notes/d2/ball_model.json`).

**Method rule earned, and it generalises past this corpus:** *before adopting a geometric model
of a body, check where its tracked point sits relative to the surface being scored.* The ball
model was proposed from a **magnitude** (‖offset‖ ≈ 64 mm, consistent between subjects to 3.6 mm)
without checking the **axis** that magnitude lived on. The magnitude was right and the conclusion
was wrong — the fourteenth instance of §77's pattern, and again not a wrong formula.

---

## 89. CROSS-USER — what an unseen body costs, what more bodies buy, and which body measurement matters

**Why this exists.** Eric, 2026-08-18: the cross-user result needs exporting and, more
importantly, *investigating* — the LOSO cost of an unseen user (generalizability **hinted at, not
claimed**), whether performance **asymptotes** in the number of subjects, and whether body
factors such as arm length or stature matter at all **given that the frame is commit-relative**.

| | artifact | scale | status |
|---|---|---|---|
| **89.1** | `notes/d2/loso.json` (§62) | 5 folds | shipped; re-read and exported here |
| **89.2** | `experiments/d2_ntrain_curve.py` → `notes/d2/ntrain_curve.json` | **145 fits** | **NEW** |
| **89.3** | `experiments/d2_body_covariates.py` → `notes/d2/body_covariates.json` | 290 takes / 5 bodies | **NEW** |
| **89.6** | `experiments/d2_ntrain_curve_jackknife.py` → `notes/d2/ntrain_curve_jackknife.json` | **140 fits** | **NEW** |
| | `experiments/d2_cross_user_tables.py` → `notes/d2/D2_cross_user_tables.png` / `.pdf` | T1–T5 | **NEW — the sheet to cite** |
| | `experiments/d2_cross_user_figure.py` → `notes/d2/D2_cross_user.png` / `.pdf` | 3 panels | **NEW** |

**⚑ CITE FROM THE SHEET, NOT FROM THIS PROSE.** `notes/d2/D2_cross_user_tables.png` / `.pdf`
carries every number below as T1 (unseen-body cost) · T2 (person curve, **with the k-NN column**)
· T3 (bodies-vs-takes) · T4 (mechanism + cliff test) · T5 (corpus jackknife). It renders from the
gated artifacts, so it cannot drift from the JSON; **regenerate, never hand-edit.**

**All three new scripts are beyond W1–W7**, so the corpus-fatigue rule binds: definitions and
thresholds are frozen into the output JSON *before* the run and the exploratory label travels
with the numbers. Each carries a **gate** — the curve's `k = 4` point **is** the shipped LOSO fold
and reproduces `prop_face.json` on-face % to **0.0000 pt** on all three arms and `loso.json`
approach RMSE to **0.033 mm**; the covariate script reproduces `prop_face.json` from the frozen
prediction cache before computing anything new (§88's pattern); the jackknife is a **sibling** of
the curve script, which is unmodified, so §89.2's numbers stay reproducible independently.

### 89.1 What an unseen body costs — the LOSO table, and the honest form of it

Scored against a **volume-matched control** (58 random test takes drawn across all subjects,
232 train), so "cross-subject generalization" and "fewer training takes" are separated. Without
that control they are the same number, which is the trap the D1 block holdouts had to be
redesigned around.

| held out | approach RMSE | `frac_err` | on-face % (gated KMP) | on-face % (demonstration) | eq.26 cov | dist-to-support | **identity cost** |
|---|---|---|---|---|---|---|---|
| D2_01 | 20.56 mm | 0.280 | **100.0** | 96.6 | 0.0400 | 0.0044 | **−0.38 mm** |
| D2_02 | 20.09 | 0.351 | 96.6 | 89.7 | 0.0425 | 0.0058 | **−0.85** |
| D2_03 | 24.72 | 0.325 | 96.6 | 98.3 | 0.0493 | 0.0055 | **+3.78** |
| D2_04 | 18.02 | 0.307 | 98.3 | 94.8 | 0.0907 | 0.0105 | **−2.91** |
| D2_05 | 23.91 | 0.405 | **67.2** | 87.9 | 0.1827 | 0.0159 | **+2.97** |
| *volume-matched control* | *20.94* | *0.318* | — | — | *0.0344* | *0.0051* | *— (draw spread 0.50 mm)* |
| `dist` (no learning) | 28.17 | 0.446 | 72.8 | | | | |
| `hold` | 64.1 | 1.000 | 9.7 | | | | |

**The mean identity cost is +0.52 mm.** Holding out an entire body, against a control that keeps
training volume identical, costs half a millimetre on average — and two of the five folds are
*better* than the control. **That is the architecture's central claim tested across bodies, and
it holds.** What it is not: five folds do not license "generalizes to unseen users". It licenses
*"on five bodies, an unseen body cost no more than a same-size random holdout, and the residual
is bounded by the fold scatter"*, which is the honest form.

**Per-fold scatter is ±3 mm and it exceeds the 0.50 mm control-draw spread — so the folds are
genuinely heterogeneous, they are just not heterogeneous in the direction "unseen is worse".**

⚑ **The covariance and the support distance order together, and both peak at the two stature
extremes.** cov ratio vs control 1.16 / 1.23 / 1.43 / **2.63** / **5.31** against support-distance
ratio 0.86 / 1.14 / 1.08 / **2.05** / **3.12** — the two largest are **D2_04 (1.5133 m, the
shortest)** and **D2_05 (1.7872 m, the tallest)**. **The model's uncertainty rises exactly where
the body is unlike the training set.** That is the calibrated-competence property (§70) measured
across bodies rather than across blocks.

⚑ **One fold does fail, and it is worth naming rather than averaging away: D2_05 at 67.2 %
on-face** against its own demonstration's 87.9 %, i.e. **−20.7 points of model-attributable
loss** where the other four folds are −1.7 to +6.9. Diagnosed, not left as an outlier:

* Its 19 misses sit at **distance-to-support 0.0341 against 0.0125 for its hits — 2.7× further
  off-support.** The failure is a coverage failure, not an identity failure.
* **All 19 misses are in the same vertical direction**, median **+29.0 mm high** against a face
  that is only ±25 mm tall — and **the demonstration's own D2_05 misses are +26.7 mm high**.
  The model amplifies a placement bias that is *already in the corpus*.
* D2_05 is confounded twice over: it is the stature extreme **and** the one subject on a
  different commit rule (D2-6), whose commit still sat **+37.5 mm above** its own preferred bump
  height. **This corpus cannot separate those two.**

Corpus-wide, only **5 of 24** model misses coincide with a demonstration miss, so the model's
misses are mostly its own — except on D2_05, where the direction is shared.

### 89.2 Does it asymptote? — the person curve, and the confound that defines its design

Track C ran a person curve and it flattened at k = 2–3. **That result does not transfer**: track
C's controlled side was a constant-output regressor (within-subject relative-pose R² ≈ −0.03), so
its curve measured how fast a *constant* becomes learnable. D2 is the first corpus where the
curve can mean something.

**k bodies also means 58k takes, so a rising curve measures diversity and volume together.** Both
nulls are drawn explicitly — this is the whole design:

* **`natural`** — all 58k takes from k bodies. *What recruiting k people buys.*
* **`volume_matched`** — **58 takes total**, balanced across the k bodies. Take count fixed, so
  only the **number of bodies** changes. *What diversity buys.*

145 fits, k ∈ {1,2,3,4}, exhaustive over subject combinations, every fold LOSO-scored.

| k | train takes | on-face % | approach RMSE | eq.26 cov | | k | train takes | on-face % | approach RMSE | eq.26 cov |
|---|---|---|---|---|---|---|---|---|---|---|
| **natural** | | | | | | **volume-matched** | | | | |
| 1 | 58 | 88.4 | 23.83 mm | 0.2849 | | 1 | 58 | 88.4 | 23.83 mm | 0.2849 |
| 2 | 116 | **91.7** | 22.01 | 0.1938 | | 2 | 58 | 90.5 | 22.09 | 0.2310 |
| 3 | 174 | 91.5 | 21.40 | 0.1306 | | 3 | 58 | 91.3 | 22.26 | 0.1053 |
| 4 | 232 | **91.7** | **21.43** | **0.0810** | | 4 | 58 | **91.6** | **21.50** | **0.1032** |
| | | *(demonstration 93.4)* | | | | | | | | |

**⚑ AND THE k-NN TRACKS IT THE WHOLE WAY — so this curve is NOT a KMP result.** Carried here
because leaving it out is what would let the section be mis-cited:

| k | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| on-face, KMP − k-NN (`natural`) | +0.17 | +0.40 | **−0.52** | **−0.34** |
| on-face, KMP − k-NN (`volume_matched`) | +0.17 | +0.86 | +0.43 | **+1.72** |

Differences of −0.5 to +1.7 points on 290 takes, against a standing McNemar p = 0.122 (§69, §78).
**The accuracy half of §89 is a property of the commit-relative FRAMING plus the derived commit,
not of the estimator** — which is on-message for this project (*bet on the framing, not the
kernel*) but is a different claim and must be written as one. See §89.5.

*One direction worth logging without over-reading:* the KMP leads at **every** k in the
**volume-matched** arm (+0.17 / +0.86 / +0.43 / **+1.72**), i.e. when takes are scarce but bodies
are not. That is the mirror of §86 — a **global** map extracts more from a thin, diverse training
set than a local averager at k = 100, which needs neighbours. Four of four in the same direction,
but ~5 takes at the widest point. **A direction, not a separation.**

**⚑ IT SATURATES AT TWO BODIES.** Frozen bar: an asymptote is claimed only if the k = 3 → k = 4
step is smaller than the spread across draws at k = 3. Reported as the **magnitude**, as the bar
requires — step ÷ **within-fold** spread:

| | on-face | approach RMSE | eq.26 covariance |
|---|---|---|---|
| `natural` | **0.27** | **0.03** | **1.04** *(and monotone in k)* |
| `volume_matched` | **0.08** | 0.62 | **0.07** |

⚑ **The spread had to be re-drawn to make this readable, and that is §77's pattern again.** The
*pooled* sd across draws at k = 3 is **10.9 points**, which makes every step look saturated
trivially — but most of that spread is **which body is being tested** (D2_05 sits ~25 points below
the rest at every k), not which bodies train. The question "does one more body help?" is asked
with the test body **fixed**, so the null must be drawn with it fixed: the **within-fold** spread
is **0.95 points**, an order of magnitude tighter, and it is the number above. *The formula was
never wrong; the null was drawn from the wrong place.*

**⚑ BODIES BUY; TAKES DO NOT.** The two arms cross at k = 4, which is the comparison the design
exists for:

| going from | to | on-face | approach RMSE | eq.26 cov |
|---|---|---|---|---|
| **58 takes, 1 body** → **58 takes, 4 bodies** *(bodies, volume fixed)* | | **+3.19 pts** | **−2.33 mm** | **−0.182** |
| **58 takes, 4 bodies** → **232 takes, 4 bodies** *(4× the takes, bodies fixed)* | | +0.17 pts | −0.08 mm | −0.022 |

**Four bodies' worth of takes buys ~19× less on-face and ~30× less RMSE than four bodies do.**
Once the bodies are there, more takes per subject are nearly inert. **The recruitment axis is
people, not repetitions** — which is what this project has assumed since track C's person curve
and is now measured on a corpus where the controlled side carries variance.

⚑ **The covariance is the one channel still moving at k = 4 in the `natural` arm — and the
volume-matched arm shows that residual movement is VOLUME, not bodies** (`natural` step/spread
1.04 and monotone; `volume_matched` 0.07, flat from k = 3). So: **diversity cuts the model's
uncertainty 2.8× and then saturates at three bodies; extra takes keep trimming it slowly.**
Neither arm's *accuracy* moves after two.

**⚑ THE CURVE IS FLAT FOR A REASON THAT IS NOT "THE PROBLEM IS SOLVED", AND THE PER-FOLD LINES
SAY SO.** Four of five subjects are at 93–100 % from a **single** training body and cannot
improve; the fifth is at **64.2 → 71.8 → 70.3 → 67.2 %** — non-monotone inside its own scatter,
**not rescued by any number of bodies this corpus can supply.**

| held out | k=1 | k=2 | k=3 | k=4 |
|---|---|---|---|---|
| D2_01 | 97.0 | 95.1 | 96.6 | 100.0 |
| D2_02 | 89.2 | 98.6 | 98.3 | 96.6 |
| D2_03 | 94.0 | 94.0 | 93.1 | 96.6 |
| D2_04 | 97.4 | 99.1 | 99.1 | 98.3 |
| **D2_05** | **64.2** | **71.8** | **70.3** | **67.2** |

**So the honest statement is not "performance asymptotes at two subjects" but "the ceiling this
metric can reach is set by the corpus, and four of five bodies are already at it after one
training body; the fifth is limited by something more bodies did not fix."** The pooled plateau
of 91.7 % sits **1.7 points below the demonstration's own 93.4 %** — the model is at the corpus's
ceiling, not at a modelling limit.

⚑ **Scope, stated rather than left to be inferred: k is capped at 4 because LOSO holds one of
five bodies out. The curve constrains the shape up to four bodies and is SILENT past it.** An
extrapolation to eight or ten subjects is not licensed by this corpus. What the curve *does*
license is a prediction to test: **recruiting subjects 6–10 should move the covariance and the
coverage, and should not move the accuracy** — which is a falsifiable claim and a cheap one to
check on the first new body.

### 89.3 Which body measurement matters — and why n = 5 cannot say

Body geometry reaches a commit-relative model through exactly two channels: **where the commit
was placed** (the rule is `α · head_height`, so head height is *inside the geometry*, it has
simply moved from the model input to the offer placement), and **the shape of the fist trajectory
in that frame**. So the question is not whether the frame cancels the body — it is what the
uncancelled remainder costs. That decomposes into a chain with very different power at each step.

**A1 — does body geometry move queries off-support?** *Within subject, nothing body-related
does*: |ρ| ≤ 0.07 for head height, fist travel and standoff; the only within-subject mover is
`d_realized` at +0.167, which is a **design** variable, not a body. **Between subjects it does**,
but only in the right functional form:

* **|head height − corpus mean| → distance-to-support: ρ = +0.90** (exact p = 0.083, jackknife
  [+0.80, +1.00] — robust to dropping any body).
* **head height *linearly* → distance-to-support: ρ = +0.40** (p = 0.517, **fragile**).

⚑ **It is UNLIKENESS to the training set, not stature, that moves queries off-support** — which
is exactly what the architecture predicts, because distance-to-support is the task parameter
new-user-ness is supposed to dissolve into. A linear-in-stature test is the wrong null shape and
returns nothing.

**A2 — does distance-to-support predict error?** Yes, and smoothly. Within-subject blocked
(§23 guard 2): ρ = **+0.19** on approach RMSE, +0.14 on `frac_err`, **−0.15** on face margin —
consistent in direction, modest in size. The shape test is the quintile table:

| distance-to-support quintile | Q1 | Q2 | Q3 | Q4 | Q5 |
|---|---|---|---|---|---|
| median distance | 0.0032 | 0.0049 | 0.0071 | 0.0115 | **0.0243** |
| approach RMSE | 20.09 mm | 20.20 | 21.93 | 20.51 | **23.92** |
| on-face % | 96.6 | 100.0 | 98.3 | 89.7 | **74.1** |

**The whole cost is in the top quintile.** Contact is at 89.7–100 % across the first four and
falls to 74.1 % in the fifth. **Degradation with distance is smooth and back-loaded, not a step —
and it is the architecture's actual generalization claim**, now measured at take level across
bodies rather than at fold level across blocks.

**A3 — is there an identity cliff left over?** Fit approach RMSE on distance-to-support
(21.94 mm + 124.6 × distance) and take the per-subject mean residual:

| | D2_01 | D2_02 | D2_03 | D2_04 | D2_05 |
|---|---|---|---|---|---|
| residual after the support trend | −1.32 mm | −1.21 | **+4.51** | **−3.46** | +1.48 |

**Span 7.97 mm against a within-subject residual scatter of 10.18 mm → NO CLIFF**, by the
criterion frozen before the run. **A body costs no more than its queries being off-support.**
This is the strongest form of §72's finding 1 the corpus can produce, and it is the sentence the
whole architecture rests on: *new-user-ness has dissolved into a task parameter.*

**B — which per-subject covariate should be measured? ⚑ THE CORPUS CANNOT SAY, AND THE REASON IS
STRUCTURAL, NOT A POWER COMPLAINT.** Every candidate was tested with an **exact** permutation
test over all 120 orderings (an asymptotic p at n = 5 reports confident nonsense) plus a
**jackknife**, because at five points one body can carry an entire ordering — and D2_05 is
exactly the point most able to. Five orderings survive both:

| covariate → outcome | ρ | exact p | jackknife | |
|---|---|---|---|---|
| head height → on-face % | **−0.90** | 0.083 | [−1.00, −0.80] | robust |
| \|head height − mean\| → distance-to-support | **+0.90** | 0.083 | [+0.80, +1.00] | robust |
| \|head height − mean\| → **demonstration** on-face % | **−0.90** | 0.083 | [−1.00, −0.80] | robust |
| own α (preferred bump height) → distance-to-support | −0.90 | 0.083 | [−1.00, −0.80] | robust |
| own α → **demonstration** on-face % | +0.90 | 0.083 | [+0.80, +1.00] | robust |

**Nothing reaches the floor.** At n = 5 the tightest two-sided exact p available is 2/120 =
**0.017**, and the best ordering here returns **0.083**. But the fatal problem is not p:

⚑ **The covariates are rank-collinear — max |ρ| between them is 0.90, so they are the SAME
ordering.** Attributing an effect to head height rather than to preferred bump height or to
commit-height residual is a coin flip. **Identification needs bodies that break the collinearity,
not a better test.**

⚑ **And the demonstration control settles the direction that matters.** The demonstration is not
fitted, so any covariate that orders *it* is ordering the **corpus** — commit placement,
protocol, the subject's own bump — and not the estimator. Head height orders the model at
ρ = −0.90 (robust) but the **de-tautologised** target (model on-face **minus** demonstration
on-face, §23 guard 1) at only **ρ = −0.40, fragile, jackknife [−1.00, +0.20]**. **So the corpus
cannot separate "the model is worse on tall bodies" from "this corpus is harder on tall bodies".**
The per-subject de-tautologised values are +3.45 / +6.90 / −1.72 / +3.45 / **−20.69** — one body
carries the whole thing.

**⚑ WHAT THIS MEANS FOR THE CAPTURE, WHICH IS THE ACTIONABLE PART.**

1. **Do not add a body measurement to the model.** D2-9 #7 is untouched and A1–A3 say why: within
   subject, no body covariate predicts anything, and between subjects the residual is already
   fully accounted for by distance-to-support. There is nothing left for a covariate to explain.
2. **Body measurements remain worth taking — for RECRUITMENT and ATTRIBUTION, which is what
   `functional_reach_mean` was always for.** The instrument that would identify them is more
   bodies chosen to **break the stature/preferred-height collinearity** — e.g. a tall subject with
   a low preferred bump height. Recruiting on stature alone will reproduce the same confound at
   n = 10.
3. ⚑ **The one covariate independently identified as load-bearing is exactly the one this corpus
   cannot test.** `functional_reach_mean` is **BLOCKED at the export** (§65), and §22 found reach
   *shape* to be **orthogonal to stature** — a subject at median stature failed by a reach-shape
   anomaly no anthropometric scalar predicted. **Head height must not be substituted for it: the
   proxy would manufacture a null.** The calibration re-export (open item 5) is therefore not
   housekeeping — it is the missing arm of this analysis.
4. **The commit rule, not the estimator, is where the tall-body loss lives.** Both the model's and
   the demonstration's D2_05 misses are ~+27 to +29 mm **high** on a face only ±25 mm tall, and
   §80 reached the same conclusion from the miss counts: **every miss is vertical**. That points
   at α's functional form (D2-6), which is a **capture-side** decision this workspace reports and
   does not patch.

### 89.4 What this does and does not license

**Does:** an unseen body costs **+0.52 mm on average** against a volume-matched control, with no
identity cliff at take level (span 7.97 mm < scatter 10.18 mm); the model's **uncertainty rises
where the body is unlike the training set**; accuracy **saturates at two bodies** and the
recruitment gain is in **bodies, not takes** (~19–30× on the metrics that move); the residual
error is **not coverage-limited**, so more subjects will buy calibration and coverage rather than
millimetres.

**Does not:** *"the KMP generalizes to unseen users."* **Five bodies is where LOSO becomes
possible, eight to ten is where it becomes a claim** — that has been the standing scope since the
corpus was recorded and none of the above changes it. The curve is silent past four training
bodies; the covariate question is unidentified; D2_05's failure is confounded between stature and
its commit rule; and **§78 still binds — these are offline proxies for fidelity to a July
demonstration, and the object is a robot that meets a stranger's fist in a way that works for
them.**

### 89.5 What kind of contribution this is — and the two ways it will be mis-cited

Recorded because the numbers above are more citable than they are self-explaining, and the two
readings that fit them best are both wrong.

**⚑ MIS-CITATION 1: "the KMP generalizes across bodies."** It does not say that, because **a k-NN
at k = 100 tracks it at every point on the curve** (−0.5 to +1.7 points, McNemar p = 0.122) and
matches it fold-for-fold in §69. What §89.1–89.3 establish is that **a reactive map queried in a
commit-relative frame, with the commit derived per person, transfers across bodies with no
identity cliff** — a result about the **framing and the seam**, which is what this project has bet
on since track A's invariant 7 (*bet on the framing, not the kernel*). That is a real and
defensible contribution. It is not an estimator result and must not be written as one; the k-NN
column is in this workspace's own tables and a reader will find it.

**The KMP-specific cross-user finding is the COVARIANCE, and it is in the same tables.** eq.26
rises **2.63×** on the shortest body and **5.31×** on the tallest, ordered with distance-to-support
— and §70 already showed eq.26 **never drops below amplification 1** on any fold while **both**
k-NN uncertainty proxies do. So the sentence the corpus supports is: *on an unfamiliar body the
map's accuracy is matched by a simpler estimator, and its **self-knowledge** is not.* That is
§76's rank 3 and §78's decision rule, now measured across bodies rather than across blocks, and it
is the half of §89 that is about the KMP.

**⚑ MIS-CITATION 2: "it saturates at two bodies, so recruitment is done."** This is the most
over-readable number in the section and it inverts the actual finding. The curve is flat because
**four of five subjects are at 93–100 % from a *single* training body** — they were never the
stressor — **and the fifth is never rescued** (D2_05: 64.2 → 71.8 → 70.3 → 67.2). The project's own
standing rule applies verbatim: *absence of a stressor plus failure on the one real stressor is
not a generalization result* (written for the eBIP handover and for track C's near-delta corpus;
it binds here too). **Quote the saturation only with D2_05 attached**, or it reads as *"we have
enough subjects"* when the data says *"the one body that matters was not fixed by more bodies."*

**What is genuinely new here, stated as narrowly as it should be quoted:**

1. **No identity cliff, at take level, across bodies** — residual span 7.97 mm against a
   within-subject scatter of 10.18 mm, after removing the distance-to-support trend. This is the
   architecture's central claim and the strongest form of it the corpus can produce. It is also
   the one result here that a simpler estimator matching the KMP does **not** weaken, because the
   claim is about the frame.
2. **The recruitment axis is measured, not argued** — bodies buy ~19–31× what takes buy. Track C
   asserted this from a flattening curve; D2 separates diversity from volume with the
   volume-matched arm and puts a ratio on it.
3. **Calibrated competence transfers across bodies** — the uncertainty rises exactly on the two
   stature extremes, with the support distance, and only for the KMP.
4. **A falsifiable prediction, cheap to test on subject 6** — coverage and covariance move,
   accuracy does not. If accuracy moves, the plateau was a five-body artifact and this section is
   wrong. **Run the curve again at n = 6 before writing any of it up as settled.**

**And what remains the ceiling on all of it: n = 5.** Five bodies is where LOSO becomes possible.
The curve is silent past four training bodies, the covariate question is unidentified by
collinearity rather than by noise, and D2_05's failure is confounded between stature and its
commit rule. **§78 binds throughout — these are offline proxies for fidelity to a July
demonstration, and the object is a robot that meets a stranger's fist in a way that works for
them.**

### 89.6 Is the plateau a five-body artifact? — the corpus jackknife ⚑ §89.5's warning is now PRICED

§89.5 argued the k = 2 plateau is flattered by four subjects who were never the stressor. That was
an argument. **This measures it.** `experiments/d2_ntrain_curve_jackknife.py` →
`notes/d2/ntrain_curve_jackknife.json`, 140 fits, thresholds frozen before the run.

**First, the correction this section exists because of.** §89.5 proposed *"run the curve again at
n = 6"* and called it cheap. **The compute is cheap; the sixth body is not.** The corpus on disk is
five subjects and a sixth is a recording session in the capture workspace — this workspace is
offline by design. **The n = 6 prediction stands untested and is not testable here.** What *is*
available is a jackknife on the corpus: drop each body, rebuild the entire curve over the
remaining four (LOSO within them, k = 1..3), and ask whether the plateau depends on which bodies
you happen to have.

| body dropped | k=1 | k=2 | k=3 | rise k1→k3 | step k2→k3 | within-fold sd | step ÷ sd | shape |
|---|---|---|---|---|---|---|---|---|
| D2_01 | 85.1 % | 89.2 | 89.7 | +4.6 | +0.43 | 3.05 | 0.14 | stable |
| D2_02 | 87.2 | 90.5 | 89.2 | +2.0 | −1.29 | 3.57 | 0.36 | stable |
| D2_03 | 89.5 | 93.7 | 91.4 | +1.9 | **−2.30** | 1.89 | **1.21** | **not stable** |
| D2_04 | 84.5 | 88.6 | 90.1 | +5.6 | +1.44 | 4.22 | 0.34 | stable |
| **D2_05** | **95.5** | **96.6** | **97.0** | **+1.4** | +0.43 | 1.35 | 0.32 | stable |

**⚑ THE SHAPE IS ROBUST; THE LEVEL IS NOT, AND THE DIFFERENCE IS THE WHOLE FINDING.**

**Shape — robust.** Four of five sub-corpora flatten by k = 2 with the k = 2 → k = 3 step well
inside their own within-fold spread. The one exception (drop D2_03) steps **−2.30 points, i.e.
downward**, so it is *not* evidence that the curve is still rising — it is non-monotonicity at
n = 3 training bodies. **No four-body sub-corpus shows a curve still climbing at k = 3.**

**Level — not robust, and one body carries it.** The k = 3 plateau spans **7.76 points** across
sub-corpora. **Dropping D2_05 puts the curve at 97.0 %**, against 89.2–91.4 % for every other
drop — and it rises only **+1.4 points from one training body to three**, the flattest curve in
the set. ⚑ **So the pooled 91.7 % is four easy bodies sitting near 97 % plus one at 67 %, and
§89.5's claim is now a measurement rather than an argument: among mutually similar bodies a
SINGLE training body already reaches 95.5 %.** The cross-user question does not live in the mean;
it lives entirely in D2_05.

**And the free one-step check points the same way.** Does the full curve's k = 1..3 predict its own
k = 4? Two extrapolators, both declared before looking: continuing the **last step** predicts
91.21 against an observed 91.72 — error **+0.52**, inside the 0.95 within-fold spread. Continuing
the **mean step** predicts 93.02 — error **−1.29**, *outside* it. ⚑ **Extrapolating the early rise
OVER-predicts.** The frozen conjunction (both within) therefore **fails** on the `natural` arm and
passes on `volume_matched`; recorded as failed rather than re-specified. The direction matters
more than the verdict: **naive optimism about what more bodies buy is precisely the error this
curve punishes.**

**⚑ WHAT THIS STILL CANNOT DO, stated because the result is the kind that invites over-reading in
the other direction.** Every sub-corpus here is **smaller** than the real one, so the jackknife
bounds the plateau's dependence on corpus composition **downward only**. A four-body curve that
flattens is consistent with a real plateau *and* with a plateau that breaks at k = 5. **It is not
evidence that the curve stays flat at five, six or ten bodies.**

**Net effect on §89.** Nothing in §89.1–89.4 moves. §89.5's second mis-citation warning is
**strengthened and quantified**: quoting "saturates at two bodies" without D2_05 attached now
misstates a measured 7.76-point spread, not merely an intuition. And the recruitment implication
sharpens — **subjects 6–10 are worth recruiting for the bodies that are UNLIKE the corpus, not for
more of the ones already at 97 %.**

---

## 90. W8 — THE WITHIN-D2 FRAME ABLATION ⚑ contribution 1 becomes a measurement, and it localises on the OUTPUT side

**Why this exists.** Eric, 2026-08-18: contribution 1 — *the commit-relative framing is what
enables cross-user transfer* — was **asserted from a different corpus**. The one within-project
number touching it, standoff cancellation **141.5 → 36.9 mm**, is a **D1↔D2** comparison and is
confounded with subjects, commit rule, coverage, take count and take duration. **The frame had
never been varied with everything else held fixed.** This is that run: same corpus, same folds,
same §57 gate, same input spec, same frozen hyperparameters — only the frame changes.

| | artifact | scale | status |
|---|---|---|---|
| **90.1** | `experiments/features_d2_frames.py` — three frames, independent in/out | 290 takes gated | **NEW** |
| **90.2** | `experiments/d2_frame_ablation.py` → `notes/d2/frame_ablation.json` | **594 fits** (18 arms × 33 folds) | **NEW** |
| | model-free half: standoff-by-frame + target-dispersion-by-frame | 30 P-cell / 290 takes | **NEW, and the more robust half** |

**Design.** The **full 3×3 input × output grid** — because input frame and output frame are
independent choices (D2-9 #4) and varying them silently together is how a frame result becomes
uninterpretable — plus **F2b** (`origin` input *plus the commit pose as three extra input
dimensions*) at each output frame. Three conditions: `loso` (body unseen), `control`
(volume-matched, same seed and construction as `d2_loso`), `within` (5-fold inside one body).
Sensitivities: fixed bandwidth, and a velocity channel anchored on each frame's own origin.

**⚑ THE F1 GATE PASSES 20/20, PER FOLD.** `commit→commit` reproduces `loso.json` approach RMSE
(ungated) and `prop_face.json` on-face % (gated, plus the `demo` and `hold` rows) to the digit on
every fold. Checked **per fold, not pooled** — a pooled agreement can hide two folds cancelling,
which is §77's pattern and has fired twice on this corpus already. The frame machinery is gated
separately: registration recovered exactly, cross-body round-trip and un-framing round-trip both
**0.0000 µm** over all 290 takes and all nine (in, out) pairs. That exactness is what licenses
comparing arms at all — RMSE differences are then model differences, not coordinate differences.

### 90.1 The result: the OUTPUT frame is what matters, by 14×

Every arm is un-framed to base and re-expressed as displacement-from-commit before scoring, so
`frac_err`'s commit-and-hold denominator is identical everywhere. **Paired per fold**, because
every arm sees the same folds and fold difficulty cancels — §89.2's lesson, and it is what makes
these readable despite a control-draw spread of **0.98–16.8 mm** across arms (0.98 mm on
`commit→commit`, rising with the output frame's error — the badly-framed arms are noisy as
well as wrong, which is itself consistent with the mechanism in 90.2).

| arm | appr mm | frac_err | pos@c | id cost | d_sup R | cov R | worse than F1 on |
|---|---|---|---|---|---|---|---|
| **`commit→commit`** (shipped) | **21.4** | **0.332** | **26.6** | **+0.65** | 1.65 | 2.35 | — |
| `origin+c→commit` (F2b) | 22.3 | 0.342 | 28.0 | +1.77 | 2.08 | 3.73 | **3/5** (+0.85) |
| `origin→commit` | 23.8 | 0.372 | 32.3 | +0.63 | 3.62 | 3.06 | **4/5** (+2.34) |
| `base→commit` | 24.5 | 0.394 | 31.2 | +1.55 | 6.40 | 15.31 | **5/5** (+3.11) |
| `origin+c→origin` | 29.5 | 0.479 | 40.4 | +4.97 | 2.08 | 3.66 | 5/5 (+8.1) |
| `origin→origin` | 50.5 | 0.811 | 43.0 | +8.29 | 3.62 | 2.04 | 5/5 (+29.0) |
| `base→base` | 52.2 | 0.895 | 42.3 | +9.02 | 6.40 | 6.16 | 5/5 (+30.8) |
| `origin→base` | 66.1 | 1.129 | 63.2 | +13.47 | 3.62 | 1.91 | 5/5 (+44.7) |
| `base→origin` | 71.7 | 1.165 | 73.8 | +20.00 | 6.40 | 6.03 | 5/5 (+50.3) |
| `commit→base` | 73.0 | 1.215 | 71.7 | +6.24 | 1.65 | 1.61 | 5/5 (+51.5) |
| `commit→origin` | 80.5 | 1.301 | 84.9 | +14.31 | 1.65 | 1.63 | 5/5 (+59.1) |

**Mean approach RMSE by OUTPUT frame** (averaged over inputs): `commit` **23.2**, `base` 63.8,
`origin` 67.6 → **spread 44.3 mm**.
**By INPUT frame, output held commit-relative:** `commit` **21.4**, `origin` 23.8, `base` 24.5 →
**spread 3.1 mm**.

> ⚑ **The output frame is worth 14× the input frame.** This is **track C §25 replicated within
> D2** (input-only +14.9 mm, *hurts*; output-only −24.1 mm) — and it removes the caveat that
> weakens the track-C version, whose CA reference was **pinned**. D2's commit is genuinely
> body-derived. **The general principle earned on track C — *spend frame quality on the OUTPUT
> side first* — now has a second, independent confirmation on a corpus built to test it.**

### 90.2 Mechanism: support and error are DIFFERENT axes, and the output frame is why

**Distance-to-support is a pure function of the INPUT frame** — identical to the digit across all
three output frames for a given input (1.65 / 3.62 / 6.40 for commit / origin / base). Error is a
function of the **output** frame. So the pre-registered mechanism prediction 4 (*the ranking
appears in support before it appears in error*) is not so much confirmed as **refined into
something sharper**:

> **The input frame decides how far off-support the queries land. The output frame decides what
> being off-support costs.**

And the cost is small when the output frame is right. `base→commit` sits **6.4× further
off-support** than the control and its eq.26 covariance rises **15.3×** — the model is loudly
aware it is out of its depth — yet its identity cost is **+1.55 mm**.

**⚑ The reason is in the estimator, and it was found by reading it rather than by fitting.**
`KMP.predict_mean` is `k @ Kinv @ Y`; off-support the Gaussian kernel row `k → 0`, so **the
prediction decays to the OUTPUT FRAME'S ORIGIN**. With a commit-relative output that origin is
*zero correction* — **"stay at the offer", which is exactly the `hold` baseline and the safest
available fallback**. With a `base` output it is the **robot's own base**; with `origin`, the
person's floor point. So the commit-relative output frame is not a re-parameterisation: **it makes
the estimator's off-support failure mode benign.** That is a far stronger and more articulable
claim than "it cancels stance", it is pre-registered as prediction 5, and the covariance/identity
-cost dissociation above is its signature.

### 90.3 F2b — on the INPUT side it is the commit as INFORMATION, not as a frame

`origin→commit` 23.8 → `origin+c→commit` **22.3** (worse than F1 on 3/5 folds, +0.85 mm), against
F1's 21.4. **Adding the commit pose as three constant input dimensions recovers ~60 % of the
input-side gap.** On the output side F2b helps far more in absolute terms (`origin→origin` 50.5 →
`origin+c→origin` 29.5) but **never recovers F1**, because the output frame's origin is the thing
doing the work and no input dimension can supply it.

⚑ **One caution that must travel with it:** F2b's identity cost is *higher* than plain `origin`
(+1.77 vs +0.63) even though its absolute error is lower. The commit-pose dimensions carry body
information, which helps within the corpus and transfers slightly worse. **Do not present F2b as a
free improvement.**

### 90.4 Transfer, or just accuracy? ⚑ the two sides answer differently

| arm | within (1 body) | control (volume-matched) | loso | id cost |
|---|---|---|---|---|
| `commit→commit` | **18.8** | 20.8 | 21.4 | **+0.65** |
| `origin→commit` | 22.8 | 23.1 | 23.8 | +0.63 |
| `base→commit` | 22.5 | 23.0 | 24.5 | +1.55 |
| `origin→origin` | 36.1 | 42.2 | 50.5 | +8.29 |
| `base→base` | 38.8 | 43.2 | 52.2 | +9.02 |

⚠ `within` trains on ~46 takes against 232, so it is **not** volume-matched; the clean cross-user
contrast is `id cost = loso − control`.

> **On the INPUT side the frame buys ACCURACY, not TRANSFER.** Identity costs are +0.65 / +0.63 /
> +1.55 — flat, and inside the control-draw spread (0.98–4.01 mm). The commit input frame is
> better at every condition *including within a single body*, which is a real result but is **not
> a cross-user result**.
> **On the OUTPUT side it buys both.** Identity costs go +0.65 → +8.29 / +9.02 / +20.00, an order
> of magnitude outside the noise floor.

**This is the sentence the write-up needs, and it is more precise than the one it replaces:** the
commit-relative framing's cross-user contribution is carried by the **output** frame; the input
frame contributes accuracy that is largely present within a single body too.

### 90.5 The model-free half — and it separates two mechanisms that were being argued as one

Neither of these fits anything. Both are properties of the *target*, computed before an estimator
exists, which makes them the more robust half of this section.

**(a) What each frame cancels — D1's 141.5 mm statistic, recomputed in three frames on the same 30
P-cell takes.** Both §23 guards apply. The `commit` row reproduces `standoff_cancellation.json`
(36.9 mm) and the `base` row its absolute-contact control (197.3 mm) — two free gates.

| frame | mm per 231 mm stance shift | CI95 | within-level scatter |
|---|---|---|---|
| `commit` | 36.9 | [22.7, 52.8] | 28.9 |
| `origin` | **24.5** | [3.3, 50.4] | 39.2 |
| `base` | 197.3 | [185.1, 208.6] | 81.5 |
| *D1, PRESET commit* | *141.5* | | *24.7–37.0* |

⚑ **PRE-REGISTERED PREDICTION 2 IS FALSIFIED, and recorded as such.** `origin` was predicted to sit
*between* `commit` and `base`. It does not — it cancels standoff **at least as well as `commit`**.
On reflection this is obvious and should have been predicted: **both frames anchor on the torso**,
`origin` directly and `commit` through the derivation rule, so both cancel stance by construction.
The CIs overlap heavily at n = 30, so the honest reading is **"`commit` and `origin` are
indistinguishable on standoff; `base` is not"**.

**(b) Does the frame normalise BODIES?** Ratio of between-subject to within-subject dispersion of
the target. Dimensionless, therefore — unlike distance-to-support — genuinely comparable across
frames. ~1 means the frame leaves identity in the quantity the model must produce.

| frame | between-subject sd | within-subject sd | **ratio** |
|---|---|---|---|
| `commit` | 11.3 mm | 34.7 mm | **0.32** |
| `origin` | 52.6 mm | 57.8 mm | **0.91** |
| `base` | 41.5 mm | 61.0 mm | 0.68 |

> ⚑ **CANCELLING STANCE AND NORMALISING BODIES ARE DIFFERENT PROPERTIES, AND ONLY THE COMMIT FRAME
> DOES BOTH.** In the commit frame, between-subject spread is **three times smaller** than
> within-subject spread — bodies are very nearly indistinguishable in the quantity the model must
> produce. In the `origin` frame they are not, and **`origin` is the WORST of the three — worse
> than no normalisation at all.** That is track C §25's mechanism, reproduced on D2: a
> person-anchored frame re-expresses a world-stereotyped output through five per-person frames and
> **manufactures cross-person variance that is not physically there.**

This is the cleanest statement of contribution 1 the corpus can produce, and it owes nothing to an
estimator, a fold structure or a hyperparameter. **It also explains 90.1**: the output frame
dominates because the output frame is where body identity either is or is not removed.

### 90.6 ⚑ METHOD FINDING — `on-face %` CANNOT RANK FRAMES (§77, instance 15)

`base→base` posts the **highest on-face % in the grid — 96.6 %** — above the shipped arm's 91.7
and above **the demonstration's own 93.4**, while being **52.2 mm** on approach RMSE against the
shipped 21.4. On D2_05, the fold nothing rescues, it scores **94.8 %** against the demonstration's
87.9.

**Diagnosis, and it is decisive:** its `reach %` is **23.8** against the demonstration's 75.9, so
on ~76 % of takes it is scored at **minimum gap** rather than at a plane crossing — and there it
sits vertically **dead-centre (2.1 mm)** because it predicts near the **mean EE position**.
`on-face %` is a **placement** test and is blind to along-axis shortfall by construction (§86's
"blind to how the landing was reached", §87's `along_mm`), **and the frames differ mainly ALONG the
closing axis.**

> **CONSEQUENCE: `on-face %` must not be used to rank frames.** W8's headline metrics are approach
> RMSE, `frac_err` and `pos@contact`. Wherever on-face appears it travels with `reach %` attached.
> **This is the zero-correction hazard arriving inside the contact metric** — the landing test
> rewards in-plane regression to the mean, and would have produced a confidently wrong ranking.
> Nothing in §80–§88 moves: on-face remains correct for the question it was built for (did the
> face and the fist meet, on arms that all reach), and D2's shipped arms all reach at comparable
> rates. It fails only when arms differ in *whether they arrive*, which is new to W8.

**A second harness finding, same shape.** `d2_deadband.apply_variant` implements the §57 gate as
`pred * armed` — multiply by zero until the closing speed fires. Zero means "stay at commit" **only
in the commit frame**; in a `base` output frame it commands the arm into its own base throughout
the hold. Reusing it would have made every `base`-output arm fail for a reason with nothing to do
with the frame. `d2_frame_ablation.apply_gate` holds **the commit pose expressed in the output
frame** and provably reduces to the shipped one when that frame is commit-relative — which is what
the 20/20 F1 gate confirms. **General rule: a baseline or a suppression rule that encodes "do
nothing" as a literal zero is frame-dependent, and silently wrong the moment the frame changes.**

### 90.7 Sensitivities, and what this cannot establish

**Fixed bandwidth changes nothing material** — `commit` 21.4 → 21.4, `origin` 50.5 → 50.6, `base`
52.2 → 52.4. ⚑ Note the work order's trap is stated the wrong way round: `fit_reactive_kmp` leaves
`kh=None`, which sets the bandwidth from a **per-fit median heuristic**, so the *shipped* behaviour
is already per-arm-scaled — the arm to quote. The fixed arm is the extra one, and **the ranking is
not a bandwidth artifact.**

**The `vel:own` arm on `origin` is degenerate and is not a frame result** — anchoring closing speed
on the person's own origin makes the fist *open* rather than close, so the §57 gate barely arms and
the arm is largely the `hold` baseline. Reported, not read.

**CANNOT: separate the frame from the derived commit.** On D2 they are the same mechanism — the
frame is anchored *on* the derived commit pose. Separating them needs a preset-commit arm, and D1
is the only such corpus, which reintroduces exactly the corpus confound this ablation exists to
remove. **State this in the write-up rather than let a reviewer find it.**

**CANNOT: close open item 23 (facing / yaw cancellation).** Between-subject torso yaw spans only
**~7°** on D2 and within-subject sd is 2–3°, so `origin`'s yaw cancellation has almost nothing to
cancel; what separates `origin` from `base` here is overwhelmingly floor-**position** anchoring.
Yaw cancellation remains untested **on two corpora**.

**CANNOT** say anything about frames not tested, about transfer to the handover track, or about
n > 5 bodies. The P-cell arm is **30 takes and underpowered**; a direction and an interval, not a
coefficient. **This is beyond W1–W7, so the exploratory label travels with every number.**

---

## 91. W9 — THE k-NN THROUGH THE §57 GATE ⚑ the behavioural case is withdrawn; the estimator case is now calibrated uncertainty ALONE

**Why this exists.** §75 corrected §69 by scoring the **gated** KMP — and left the k-NN
**ungated**. The §57 gate reads only the **input** closing speed and never touches the model's
output, so it wraps a k-NN, a lookup table or a GP identically. **The comparison therefore scored
one arm in its deployment configuration and the other in a configuration nobody would deploy** —
§75's own rule applied in one direction only. It is the first thing a reviewer says, and it is a
post-hoc mask on cached predictions, not a refit.

| | artifact | cost | status |
|---|---|---|---|
| **91.1** | `experiments/d2_w9_gated_knn.py` → `notes/d2/w9_gated_knn.json` | post-hoc mask, **no refit** | **NEW** |
| **91.2** | same script, part B — k-NN swept over `k`, jerk + accuracy together | KD-tree only, **no KMP fitted** | **NEW** |

**Two reproduction gates, both PASS** (§88's pattern — *any cached re-analysis runs behind a
reproduction gate*): the **ungated** creep / launch / late / RMSE recomputed from the frozen
prediction cache reproduce `knn_full.json` (**12/12**), and the **ungated** jerk reproduces
`deployment_readiness.json` (**4/4**). Two further free checks fell out: applying the gate post-hoc
to `kmp_ungated` reproduces the cached `kmp_gated` arm exactly, and the demonstration's own creep
comes out at **2.18 mm**, inside §54's measured 1.2–2.7 mm hold.

### 91.1 The pre-registered uncomfortable outcome FIRES — and the reason is worse than expected

| arm | config | creep mm | launch ms | \|launch\| ms | late % | appr mm | pos@c |
|---|---|---|---|---|---|---|---|
| *demonstration* | — | *2.18* | *0.0* | *0.0* | *0.0* | — | — |
| `kmp` | ungated | 5.96 | −66.7 | 108.3 | 29.0 | 21.1 | 26.0 |
| **`kmp`** | **gated** | **0.00** | **−33.3** | **83.3** | 34.1 | 21.0 | 26.0 |
| `knn k=100` | ungated | 1.92 | −33.3 | 66.7 | 34.1 | 21.8 | 24.8 |
| **`knn k=100`** | **gated** | **0.00** | **−25.0** | **66.7** | 35.2 | 21.8 | 24.8 |
| `dist` | gated | **0.00** | −66.7 | 100.0 | 27.9 | 29.3 | 37.5 |

> ⚑ **CREEP → 0 IS A PROPERTY OF THE GATE, NOT OF ANY ESTIMATOR.** The gate holds the output at
> the commit until the input closing speed fires, so pre-launch creep is **zero by construction for
> every arm** — the KMP, the k-NN *and* `dist` all land on 0.00. §75's headline ("the gate takes
> creep 5.95 → **0.00 mm**, beating the k-NN's 1.92") compared a **gated** arm against an
> **ungated** one. Gated against gated, the metric is **non-discriminating in the deployment
> configuration** and cannot support a comparison at all.

**And launch timing does not rescue it.** Gated, the k-NN's signed launch error is **−25.0 ms**
against the KMP's −33.3, and its **|launch| is 66.7 ms against 83.3** — the k-NN is *better on
both*. ⚠ These are frame-quantised medians (§87: arrival Δt takes frame-period multiples on 97.7 %
of takes), so an 8.3 ms gap is two frames and **is not a separation either way**. The honest
reading is a **tie the KMP does not win**.

> **⚑ §75's "the KMP takes creep to 0.00 and ties on launch" IS WITHDRAWN as a comparison.** §75
> was right that gating improves the KMP and right to insist on scoring the deployment
> configuration; it was wrong to read a gated-vs-ungated difference as a win over the k-NN. **The
> KMP's only behavioural advantages outside smoothness are gone.** This was pre-registered as the
> uncomfortable outcome, with the ungated table already pointing at it, and it is recorded as
> fired.

### 91.2 The smoothness arm — ⚑ the grid was truncated, and it was doing the work

The claim under test was "**command smoothness 3–6× better than any k-NN**". Two problems, and the
second is the one that matters:

1. The jerk ratio is **monotone in `k`** while **`k=500` had the best approach RMSE of any arm**,
   so scoring smoothness at k=100 and accuracy at k=500 lets the competitor be represented by
   whichever setting is weaker on the axis in question.
2. ⚑ **The frozen grid used `k` up to 2000 for ACCURACY but only up to 500 for JERK.** The two axes
   of one comparison were drawn from **different grids**, and jerk was still falling at the jerk
   grid's endpoint. A Pareto computed on that is a **truncation**, whose extreme point is an
   artifact of where the grid stopped. §77's pattern in a new costume: not a wrong formula, a
   *configuration* drawn from the wrong place.

Extending the grid so the competitor gets its best shot (**declared as an extension**, k = 5000 /
10 000 / 20 000; gated throughout, jerk over the approach window):

| arm | jerk | × demo | appr mm |
|---|---|---|---|
| *demonstration* | *31.7* | *1.00* | — |
| **`kmp` (gated)** | **129.4** | **4.08** | **20.86** |
| `knn k=20` | 801.5 | 25.28 | 23.73 |
| `knn k=100` | 428.3 | 13.51 | 21.76 |
| `knn k=500` | 209.0 | 6.59 | **20.75** |
| **`knn k=2000`** | **115.4** | **3.64** | 20.94 |
| `knn k=5000` | 68.1 | 2.15 | 23.02 |
| `knn k=10000` | 40.4 | 1.27 | 25.18 |
| `knn k=20000` | 37.5 | 1.18 | 28.97 |

**Accuracy genuinely turns** (best at k=500, degrading to 29.0 mm by k=20 000), so the k-NN cannot
be made arbitrarily smooth for free — that much of the smoothness argument survives. But:

> ⚑ **THE KMP IS NOT STRICTLY DOMINATED, AND IT IS NOT SEPARATED EITHER.** `knn k=2000` is **11 %
> smoother** than the KMP while giving up **+0.08 mm** of approach RMSE — inside the **0.5 mm**
> control-draw noise floor (W8 measured 0.98 mm on this arm). The KMP is wedged between `k=500`
> (−0.11 mm, 62 % rougher) and `k=2000` (+0.08 mm, 11 % smoother) by margins it cannot be told
> apart from. **It sits ON a frontier the k-NN traces out by itself, not above it.** §78 decision
> rule 1 binds verbatim: *when offline numbers are comparable, do not decide on decimal places.*
>
> **"3–6× smoother than any k-NN" is WITHDRAWN as written.** At k=2000 the k-NN is ×3.64 against
> the KMP's ×4.08 — **smoother than the KMP**. The claim was true of the grid it was measured on
> and false of the grid the accuracy claim already used.

⚑ **And the fallback argument fails too.** One might hope the k-NN needs a *different* `k` per axis
— k=500 for accuracy, k=2000 for smoothness — leaving "one model, no per-axis tuning" as the KMP's
advantage. It does not: **`k=2000` alone matches or beats the KMP on both axes** within the noise
floor. That argument is not available.

### 91.3 What is left, and it is a narrower and more defensible case

Putting §89.5 and W9 together, arm by arm:

| axis | status after W9 |
|---|---|
| approach RMSE / on-face / placement | **matched** by a k-NN (§89.5, McNemar p = 0.122; §87 placement a tie) |
| hold creep | **non-discriminating** — a gate property, 0.00 for every arm |
| launch timing | **no separation**; gated, the k-NN is marginally better and both are frame-quantised |
| command smoothness | **not separated** — `k=2000` is smoother at equal accuracy |
| **calibrated uncertainty** | ⚑ **still KMP-only.** §70: eq.26 never drops below amplification 1 on any fold while **both** k-NN proxies do. §89.5: cov rises **2.63× / 5.31×** on the two stature extremes, i.e. exactly where the body is unlike the training set. §71: usable at **79.7 % detection / 10 % false alarms**. |

> **⚑ THE ESTIMATOR CASE NOW RESTS ON CALIBRATED UNCERTAINTY ALONE.** That is §76 rank 3, narrowed
> further than §75 anticipated, and it is the case to write. It is still a real case — *on an
> unfamiliar body the accuracy is matched by a simpler estimator; the self-knowledge is not* — and
> it is the one an unseen-user deployment actually needs. But it must be written as **one** claim,
> not four.

**This strengthens the paper rather than weakening it, and the reason is structural.** Every
behavioural advantage that dissolves under a fair comparison is an advantage that was never
carrying the contribution. What survives is **contribution 1 — the framing — which §90 has just
converted from an assertion into a measurement** (the output frame is worth 14× the input frame;
bodies are 3× less dispersed in the commit frame than within-subject scatter). **The project's own
standing bet, "bet on the framing, not the kernel", is now the position the evidence forces rather
than the position it started from.** §89.5's first mis-citation warning is upgraded accordingly:
the cross-user result is a result about the **commit-relative framing plus the derived commit**,
and the KMP-specific part of it is the **covariance**, full stop.

**Two method rules earned, both general:**

1. ⚑ **A suppression rule applied to one arm must be applied to every arm before any column is
   read.** A gate, deadband or filter that improves arm A is not evidence about arm A until arm B
   has it too — and if it improves every arm to the same value, the metric it targets is
   **non-discriminating** and must be retired from the comparison, not quoted.
2. ⚑ **When a comparison has two axes, both axes must be swept over the same grid.** Accuracy at
   k ≤ 2000 against smoothness at k ≤ 500 is not a Pareto frontier; it is two different
   experiments sharing an axis label. **Check the grid before reading the frontier — the endpoint
   is a choice, and here it was the whole result.**

---

## 92. W10 — TERMINAL CLOSING VELOCITY ⚑ the arm arrives ALREADY STOPPED, and it is a PHASE fault, not a weak map

**The question (Eric, 2026-08-19).** A fist bump is not a placement task that happens to end
in touch — **the impact is the point**. Every D2 metric to date scores *where* the EE ended up
(`pos@contact`, `place_mm`, `on-face %`) or *when* it got there (arrival `Δt`, `along_ms`).
**None asks how fast it was still moving when the fists met.** An arm that is perfectly placed
but already stopped delivers a dead bump: the human supplies the whole contact and the robot
reads as a target rather than a partner.

⚑ **This is a NEW METRIC, added past the declared budget by explicit request.** CURRENT FOCUS
says to add none. The corpus-fatigue clause therefore binds in full: arms, windows, thresholds
and six predictions were frozen into `experiments/d2_contact_velocity.py` before the run, and
**the exploratory label travels with every number below.** No refit — it runs off the frozen
prediction cache behind a reproduction gate, which **reproduces §87's `v_pred_mps` to
0.000e+00 m/s on all 290 takes** (identical grid, identical window, independent code path).

| | artifact | cost | status |
|---|---|---|---|
| **92.1** | `experiments/d2_contact_velocity.py` → `notes/d2/contact_velocity.json` | post-hoc, **no refit** | **NEW** |
| **92.2** | same script — the back-off diagnostic (own max extension vs `t*`) | same pass | **NEW** |

**Why §74 and §87 did not already answer it.** §74 reported a **`decel_ratio`** (`v_contact /
v_peak`) — demonstration 0.724, KMP 0.424 — which is **a ratio with no absolute-magnitude
companion**, the exact reading error §85 caught on D2_05's "4.0×". A ratio of 0.42 is equally
consistent with 0.20 m/s and 0.02 m/s into the meet, and those are different systems. §87
computes the closing-axis speed at `t*` but uses it only to *classify* takes `lag` vs `short`,
stating explicitly that it is "an observable of the prediction, not a yardstick for comparing
arms". **W10 supplies the magnitudes and turns the observable into a yardstick, which that
sentence warns against — so it never quotes the terminal speed alone.**

### The conflation guard, and why the pair is the metric

`v_star` is measured at **`t*`, the DEMONSTRATION's contact instant**, and the learned arms are
late and short (§87: `short_pct` 48.3 %). **A merely late arm scores a low `v_star` even if it
would have driven through contact a moment later** — §79's temporal/spatial conflation in new
clothes. So `v_star` is read against the arm's **own peak** closing speed `v_peak`, which is
timing-free, and the pair separates two diagnoses with different fixes:

* `v_peak` low → the map produces a **low-energy approach** (a magnitude fault);
* `v_peak` fine, `v_star` ≈ 0 → the arm **spends its speed too early and arrives stopped**
  (a **phase** fault).

Axis = demonstrated prop **+z** at `t*` (face normal, toward the human), so this is EE-vs-EE on
the same tracked point of the same rigid prop: **the fixture offset cancels exactly (§82) and
no contact-reference choice can move any number here.** Speed is always a least-squares slope
over a window, never a one-frame gradient (§74's lost result), with duplicate contact stamps
dropped and edge frames trimmed from the peak.

### The table — 100 ms window, LOSO, all 290 takes

| arm | `v_star` m/s | `v_peak` m/s | decel | ÷demo `v_star` | ÷demo `v_peak` | stalled % | retreating % | `v_star` at `t*`−25 ms |
|---|---|---|---|---|---|---|---|---|
| **demonstration** | **+0.160** | 0.216 | 0.862 | 1.00 | 1.00 | 13.4 | 10.7 | +0.180 |
| **kmp (gated)** | **+0.009** | 0.284 | 0.031 | **0.05** | **1.32** | **50.3** | **42.1** | +0.036 |
| kmp (ungated) | +0.009 | 0.283 | 0.033 | 0.05 | 1.31 | 50.3 | 42.1 | +0.036 |
| `knn k=100` | +0.025 | 0.349 | 0.078 | 0.16 | **1.62** | 44.8 | 37.2 | +0.078 |
| `dist` | −0.002 | 0.240 | −0.010 | −0.01 | 1.11 | **65.2** | 43.4 | +0.010 |
| `hold` | −0.000 | 0.000 | — | 0.00 | 0.00 | 100.0 | 0.0 | +0.000 |

**P1 passes exactly** — `hold` returns 0.000 on every fold, so the pipeline is sound.
**P2 passes** — the demonstration carries a real +0.160 m/s into the meet.
**P3 passes and is not the result** — every learned arm is slower, partly by the §87 lag.
⚑ **P4, the mechanism prediction, PASSES and is the finding.** The learned arms are **not**
short of speed: the KMP peaks at **1.32×** and the k-NN at **1.62×** the demonstration's own
peak. **They carry ample speed and spend it before the meet.** The deficit is **phase, not
magnitude** — and that is a different fix from "the map is too gentle".
**P5 passes** — `dist` is worst (65.2 % stalled): a separation-keyed lookup must decelerate as
separation closes, by construction.

### ⚑ The positional mechanism, measured rather than inferred

A negative commanded velocity at the meet is not a windowing artifact. Each arm's own maximum
extension along +z is reached **before** `t*`, and it then backs off:

| arm | back-off from own max at `t*` | p90 | takes backing off > 2 mm | net +z travel |
|---|---|---|---|---|
| demonstration | **0.00 mm** | 2.37 | **11.4 %** | 82.8 mm |
| **kmp (gated)** | **2.79 mm** | 18.44 | **55.2 %** | 64.3 mm |
| `knn k=100` | 5.47 mm | 21.48 | 62.8 % | 67.0 mm |
| `dist` | 3.26 mm | 15.29 | 63.1 % | 54.2 mm |

**The learned arms reach out, peak early, and are creeping backwards at the moment of contact
on more than half of takes.** The demonstration does not — its median back-off is exactly zero.
This reconciles with §87 rather than contradicting it: the arm is **short in position**
(`along_mm` −14.7 mm) *and* **reversing in velocity**, because it overshot its own trajectory's
timing rather than its extent.

### ⚑ How much this matters — the context that bounds it, and P6 FAILED

**P6 predicted the human would supply most of the meet, bounding how much the robot's terminal
velocity could matter. It is wrong, and is recorded as a failed prediction rather than
retro-fitted.** At `t*` the fist closes at **0.208 m/s** against the demonstration's EE at
**0.160 m/s** — a closing **rate** of 0.368 m/s of which **the robot supplies 44 %**.
*(Sign trap, caught on the first run: the axis points toward the human, so the EE closes at +z
and the fist at −z. Read unnegated it returns a confident "human retreating at −0.208 m/s" —
§77's pattern on an axis rather than on a null.)*

**So the robot's contribution to the impact is nearly half of it in the demonstration, and the
model withdraws essentially all of that.** This is the sharpest form yet of §78's rule: the
KMP's `on-face %` is 91.7 against the demonstration's 93.4 and its `place_mm` is a tie with the
k-NN — **the arm lands in the right place and arrives dead**, and no accuracy metric in the
corpus can see it. It joins hold creep, command smoothness and calibrated uncertainty as the
**fourth** real-world property found only because it was looked for.

### Robustness, and the one fold that breaks the pattern

* **The ~25 ms cross-stream ceiling (D2-5) does not overturn it.** Re-read at `t*`−25 ms the
  gap narrows but the ordering and the conclusion hold (KMP +0.036 vs demonstration +0.180).
* **Window sweep 50 / 100 / 150 ms** — KMP −0.018 / +0.009 / +0.038 against the demonstration's
  +0.143 / +0.160 / +0.170. **An order of magnitude at every window.** 50 ms is only 3 samples
  on the 60 Hz grid and is reported, not quoted.
* ⚑ **D2_05 is the ONLY fold where the KMP drives in** — `v_star` **+0.218 m/s**, 7 % stalled,
  against 57–71 % stalled on the other four. **It is also the fold with the worst `on-face %`
  (67.2, §89.1) and the one recorded under the different, constant-height commit rule.**
  Confounded exactly as §89 found it, and **this corpus cannot separate the two** — do not read
  it as "the constant-height rule fixes terminal velocity", but it is the first place that
  hypothesis has any signal at all and it is cheap to test at subjects 6–10.
* **`decel_ratio` here is 0.862 for the demonstration against §74's 0.724.** Not a
  contradiction: §74 uses 3-D speed on the `w` grid, W10 the closing-axis component on the `a`
  grid. **Different quantities with the same name — quote the grid with the ratio.**

### What this can and cannot establish

* **Can:** that the commanded trajectory arrives at the meet with ~5 % of the demonstrated
  closing speed while carrying 1.32× its peak; that the cause is phase and back-off, not a weak
  map; that no arm in the comparator set escapes it (**the k-NN is no better — §78 binds and
  this is not a separation**); and that the robot's share of the demonstrated closing rate is
  44 %, so what is being withdrawn is substantial.
* **Cannot: say anything about EXECUTED velocity.** These are **commanded** trajectories. What
  a compliant arm under position control actually does at contact is a hardware question,
  unmeasured, and sits in the same bucket as §71's unverified ×4.3 jerk. **Nothing here is an
  impact-force claim.**
* **Cannot** say what terminal velocity *feels* like a fist bump. That is a live-trial question
  (§78), and it is now a second reason — alongside positional tolerance — that the live run is
  the gating item.
* **Cannot** be scored past `t*`: the segment ends there, so "it would have driven through a
  moment later" is untestable on this corpus. That is precisely why `v_peak` is carried.

**Consequence, and it is a design one, not a scoring one.** The obvious fix is not a better
estimator — the k-NN is worse. It is either (a) **a terminal velocity term in the deployment
controller**, which is a seam decision and belongs with the DMP/KMP handover, or (b) **accepting
that the human's 0.208 m/s carries the bump** and saying so, which is defensible but retires
"the robot meets you" as a claim. ⚑ **Decide it against the live trial, not against this
table** — and put the question to the trial explicitly, because it is not one the participants
will volunteer.

**Method rule earned, and it is general:** ⚑ **a ratio metric hides the axis it was normalised
on.** §74's `decel_ratio` was correct, published, and read for four days as "the model
decelerates more than the demonstration" — when the truth is that the model *accelerates harder
and stops sooner*. §85 already said a ratio needs an absolute-magnitude companion; this is the
same rule biting on a different quantity. **Report the numerator and denominator, not only the
quotient.**

### 92.5 ⚑ AMENDMENT (2026-08-19) — two thirds of the demonstration's "stalled" takes are OPEN ITEM 20, and the contrast WIDENS

§92 reported the demonstration as stalled on **13.4 %** of takes and §93 checked that this was
not QC, not off-face and not one subject. It is none of those — **it is `notes/d2/OPEN_ITEMS.md`
item 20**, raised 2026-08-15 from the visualisation layer: on a minority of takes the
demonstrated EE peaks well before the inherited contact cut fires.

Recomputing item 20's own statistic here reproduces it **exactly — 26 / 290 = 9.0 %**, which is
a free reproduction gate on a number derived from a different pipeline. And the association is
total:

| | demonstration stalled | back-off > 2 mm |
|---|---|---|
| item-20 takes (n = 26) | **100.0 %** | 92.3 % |
| all others (n = 264) | **4.9 %** | 3.4 % |

**All 26 item-20 takes are stalled, and they are two thirds of the whole stalled population.**
Excluding them:

| arm | `v*` all | `v*` clean | stalled, all | **stalled, clean** |
|---|---|---|---|---|
| **demonstration** | +0.160 | +0.170 | 13.4 % | **4.9 %** |
| **kmp (gated)** | +0.009 | +0.017 | 50.3 % | **46.2 %** |
| `knn k=100` | +0.025 | +0.030 | 44.8 % | 42.4 % |
| `dist` | −0.002 | −0.003 | 65.2 % | 64.4 % |

⚑ **This strengthens §92 rather than qualifying it.** The demonstration's residual stall was
mostly an artifact of where the cut fires, so the true baseline is **cleaner** than reported —
the operator drives into contact on **95 %** of takes — while the model's stall barely moves.
**The gap goes from 13.4 vs 50.3 to 4.9 vs 46.2.**

**Item 20 is CLOSED by this**: its stated trigger was *"if D2_03 seg00 or the 26 behave
anomalously in any per-take statistic"*, and they do — but its parking reasons hold unchanged.
**Nothing is re-scored and no take is excluded from any frozen number.** The clean column is a
**diagnostic on the demonstration**, not a filtered result: §86's rule binds — *filtering the
test set is not a result* — and the models' own stalls are not caused by the cut.

---

## 93. W11 SCOPING PROBE — the demonstration does NOT stop, and the fault is in the OUTPUT parameterisation

**Two questions from Eric, 2026-08-19, both raised against §92.** First a correctness
challenge — *are the demonstrations also coming to a stop before contact? They should not be.*
Second a design question — *should a different input/output structure be investigated to better
match the demos on impact and speed?*

⚑ **This section is a SCOPING PROBE, not a result.** It scores **only the terminal 200 ms on
the closing axis** and says **nothing** about placement, smoothness, creep or eq.26 covariance —
the four properties any change to the output parameterisation would put at risk. It exists to
decide whether a work order is worth writing. **Do not quote it as a model comparison.**

| | artifact | cost | status |
|---|---|---|---|
| **93.1** | `experiments/d2_output_param_probe.py` → `notes/d2/output_param_probe.json` | cache only, **no KMP fitted** | **NEW** |

### 93.1 The correctness challenge — answered, and §92 survives it

**No. The demonstration does not stop, and the challenge was the right one to make:** had it
been stalling, §92 would have been measuring the **contact detector**, not the model.

Pooled median profile along the closing axis, relative to each arm's own position at `t*`:

| lag from `t*` | demonstration | kmp gated | knn | `dist` |
|---|---|---|---|---|
| −240 ms | −42.4 mm | −22.6 | −25.9 | −11.5 |
| −160 ms | −27.5 mm | −8.3 | −13.8 | −2.5 |
| −80 ms | **−12.5 mm** | −0.9 | −1.8 | +0.3 |
| −40 ms | −5.7 mm | **+0.6** | +0.3 | +0.2 |

⚑ **The demonstration advances 12.5 mm in its final 80 ms and is still moving into the frame
the detector fires on. The models are flat from ~150 ms out**, and the KMP is marginally
*behind* its own maximum by −40 ms. Separation over the same window runs 25.9 → −0.6 mm.

**Three checks that the stalled 13.4 % of demonstration takes are not an artifact:** they are
**not** QC rejects (13.6 % stalled among admitted vs 12.1 % among rejected — §86's gate does not
sort on this), **not** takes where the demonstration missed the face (14.0 % on-face vs 5.3 %
off-face, i.e. the wrong direction), and **not** concentrated in one subject (D2_02 and D2_03 sit
at 24 %, D2_05 at 0 %). **80 % of demonstration takes are still closing at ≥ 0.05 m/s.**

> ⚑ **One precision correction to §92, and it matters for how the number is quoted.** `v_star` is
> a least-squares slope over the final **100 ms**, so it is an *average over the approach into
> contact*, **not the instantaneous velocity at the contact sample**. Measured over the final
> 40 ms the closing rate is 0.221 m/s against 0.388 m/s over 100 ms — there **is** genuine
> terminal deceleration, as there must be near a closest-approach detection. **The demonstration
> is decelerating into contact and still arriving with substantial speed; those are compatible.**
> The §92 comparison is unaffected — the same estimator is applied to every arm — but "closing at
> 0.160 m/s at contact" should read "**averaged over the final 100 ms**".

### 93.2 Is the terminal speed recoverable from the input the model already has? ⚑ YES

The §68 move — **audit the bound before blaming the estimator.** Terminal frames binned on the
model's own input `[|sep|, closing]`, within-bin variance of the demonstrated velocity:

* variance explained by the input: **39.4 %** — most of the take-to-take scatter is *not*
  predictable, and the irreducible sd for **any** stateless map on this input is **0.075 m/s**;
* but the **conditional mean is +0.153 m/s — the demonstrated value.**

⚑ **So the input spec is NOT the bottleneck.** A map on `[sep, closing]` can produce the right
terminal speed *on average*; the shipped KMP returns **+0.009**. **Any proposal to add input
channels has to beat that finding first** — and it also means §90's framing contribution and
§62's rate bound are untouched by whatever is done here.

### 93.3 Where it goes — and boundary bias is FALSIFIED

Input, estimator (k-NN k=100) and training window held identical; **only the output
parameterisation varies.** LOSO, terminal velocity in m/s:

| fold | demonstration | **position** output, differentiated | **velocity** output | local-*linear* |
|---|---|---|---|---|
| D2_01 | +0.184 | −0.004 | +0.106 | +0.100 |
| D2_02 | +0.171 | +0.137 | +0.190 | +0.190 |
| D2_03 | +0.218 | +0.289 | +0.180 | +0.170 |
| D2_04 | +0.188 | +0.090 | +0.189 | +0.188 |
| D2_05 | +0.162 | +0.001 | +0.191 | +0.190 |
| **pooled** | **+0.184** | **+0.103** | **+0.171** | +0.168 |

*(the shipped whole-segment KMP's realised `v_star` is **+0.009**.)*

⚑ **The obvious hypothesis is FALSIFIED and is recorded as such.** Local-constant estimators
under-shoot at the edge of their domain, so boundary bias was the natural explanation — but
**local-linear adds nothing** (+0.168 vs +0.171). It is not an edge effect.

**Two separate causes, and the probe separates them because only one thing moved at a time:**

1. **Whole-segment dilution.** Restricting the *training window* to the terminal region, with
   the position output unchanged, moves +0.009 → **+0.103**. The terminal frames are a few
   percent of a segment that is 69–80 % hold, so the fit barely sees them.
2. **The position parameterisation.** At the same window, predicting **velocity** rather than
   position gives **+0.171** — and, more tellingly, it is **stable across folds** (0.106–0.191)
   where the position output swings from **−0.004 to +0.289**. **Smoothing a position field
   preserves position and destroys its terminal derivative.**

### 93.4 The answer to the design question, and what it would cost

**Yes — investigate the OUTPUT, not the input.** That is the narrow, evidence-backed form:

* ⛔ **Do not add input channels.** §93.2 shows the existing input carries the terminal speed.
* ✅ **The candidate is a rate-aware output** — predict the correction *and* its rate, or a
  hybrid position output with a terminal-velocity term, or terminal-region re-weighting in the
  fit (which §93.3 shows is worth ~half the gap on its own and is by far the cheapest thing to
  try first).

⚑ **The four risks that make this a work order rather than a change, and they are the reason
this section is not a recommendation to adopt anything:**

1. **Commanding an arm from a velocity output requires INTEGRATION, and integration drift is
   why the position output was chosen.** The §57 gate exists to stop drift during the hold; a
   rate output puts that back on the table at the other end of the segment.
2. **Every property the estimator's case now rests on is unscored here.** After §91 that case is
   **calibrated uncertainty alone** — and eq.26 covariance on a rate output is a different
   quantity. A fix that buys terminal velocity and loses the covariance is a net loss.
3. **`place_mm`, creep and jerk are unmeasured by this probe.** A rate output that arrives fast
   and misses the face is worse than what ships.
4. **n = 5 folds, and D2_01 is an outlier in every column** — exactly as it is in §92, where its
   demonstration median is +0.072 against the corpus's +0.160. **The corpus cannot say why.**

**Recommended sequencing, if it is taken up:** terminal re-weighting first (cheapest, no
architecture change, and it is worth roughly half the gap), then the rate-aware output as W11
proper — **pre-registered, and scored on the full §92 + §80 + §70 set, not on terminal velocity
alone.** ⚑ **And it stays a deadline-side judgement:** §78 binds, the object is a live
interaction, and **whether a 0.16 m/s meet actually reads better than a 0.01 m/s one is a
live-trial question this table cannot answer.** Fixing a number that no one has yet shown to
matter is the failure mode this project has caught fourteen times.

**Method note, and it is why the probe was built this way:** three candidate causes — input
insufficiency, boundary bias, output parameterisation — were separated by **moving one thing at
a time on a fixed estimator**, and the most plausible of the three was the one that died.
*A mechanism that explains the observation is not thereby the mechanism; it has to be the one
left standing after the others are given their chance to fail.*

---

## 94. W11 — OUTPUT PARAMETERISATION ⚑ the trade-off is REAL and steep, and the rate family buys smoothness nobody asked for

**Why this exists (Eric, 2026-08-19).** §93 ended by cautioning that nobody has shown a
0.16 m/s meet *reads* better than a 0.01 m/s one. **That caution was over-weighted and the
push-back was right:** terminal velocity is in the ground truth, so reproducing it is a
fidelity question in its own right — and, the operative point, *if a different output framing
buys terminal velocity but costs `pos@contact` or `on-face %`, that is a design trade-off that
has to be measured rather than assumed away.* **This work order measures it.**

| | artifact | cost | status |
|---|---|---|---|
| **94.1** | `experiments/d2_output_param.py` → `notes/d2/output_param.json` | **50 KMP fits**, 10 arms × 5 folds | **NEW** |

⚑ **THE DILUTION MECHANISM, found by reading the code.** §93 inferred it; here is the concrete
form. `correspondence_gmr_reference` picks its `n_ref = 120` reference inputs with
`np.linspace` over the **concatenated sample index** — uniformly over pooled training *frames*.
The segment is 69–80 % hold, so reference points are allocated in proportion to frame density
and the terminal region receives only its frame share. **The KMP was never given the reference
points to represent the terminal region.**

**Held fixed:** input `[sep, closing]`, LOSO folds, the §57 gate **on every arm** (§91's rule),
`KMP_KW`, hold subsampling. **Varied:** the output parameterisation only.

**Reproduction gate — four checks, all PASS.** A0 reproduces the cached `kmp_gated` approach
RMSE to **4.1e-10 mm on all 290 takes**, and §87's `place_mm`, `endpoint_mm` and
`place_on_face_pct` **exactly**.

> ⚑ **The gate's first version FAILED, and the reason is worth more than the gate.** It compared
> A0 against `loso.json`'s `folds[s]["windowed"]` — which is the **`kmp_ungated`** arm. The two
> coincide on four folds and differ by 0.165 mm on D2_01, so it read as harness drift when it was
> a **configuration mismatch**. **§75/§91's own pattern, biting inside the gate built to catch
> it.** *Check which configuration a reference table stores before gating against it.*

### 94.1 The frontier

`x_t = x_{t-1} + v̂_t·dt + α·(p̂_t − x_{t-1})`, gated; **α = 0 is pure rate**, α → 1 anchors on
the position prediction. A0 is the shipped position arm; A1 replicates terminal frames in the
pooled training set to test §93's dilution hypothesis directly.

| arm | `v*` m/s | final-80 ms mm | back-off | stalled % | appr RMSE | `place_mm` | **on-face %** | `pos@c` | **jerk ×demo** |
|---|---|---|---|---|---|---|---|---|---|
| **A0 position (shipped)** | +0.009 | 0.93 | 2.79 | 50.3 | **20.97** | 16.62 | **91.0** | 26.73 | 4.38 |
| A1 terminal-weight | +0.001 | 0.38 | 3.39 | 54.8 | 22.86 | **15.65** | **91.7** | **24.85** | 5.49 |
| **α = 0.00 (pure rate)** | **+0.100** | **7.63** | 0.00 | **24.5** | **20.61** | 20.99 | 72.8 | 30.33 | 1.81 |
| α = 0.05 | +0.085 | 6.38 | 0.00 | 24.1 | 20.90 | 19.63 | 77.9 | 27.41 | 1.50 |
| **α = 0.10** | +0.063 | 4.93 | 0.00 | 25.5 | 20.84 | 18.90 | 78.6 | 26.46 | **1.15** |
| α = 0.15 | +0.046 | 3.13 | 0.00 | 29.3 | 20.93 | 18.17 | 79.3 | 25.96 | 1.17 |
| α = 0.25 | +0.018 | 0.95 | 0.00 | 45.2 | 21.31 | 17.40 | 81.7 | 25.57 | 1.41 |
| α = 0.40 | +0.000 | 0.00 | 0.66 | 56.9 | 22.08 | 17.82 | 82.8 | 26.58 | 1.88 |
| α = 0.60 | +0.000 | 0.00 | 1.37 | 62.4 | 22.60 | 18.38 | 83.1 | 28.53 | 2.41 |
| α = 1.00 | −0.000 | 0.00 | 2.41 | 68.6 | 23.17 | 18.86 | 83.1 | 30.28 | 3.25 |
| *demonstration* | *+0.160* | *12.51* | *0.00* | *13.4* | — | — | ***93.4*** | — | *1.00* |

*(`creep` is **0.00 mm for every arm** and is omitted — the gate halts integration during the
hold, so drift never accumulates. §91's non-discriminating-metric rule applies: it prices the
gate, not the parameterisation.)*

### 94.2 ⚑ P4 CONFIRMED — the trade-off is real, monotone, and steep

**Both axes move monotonically in α and in opposite directions.** Terminal velocity runs
+0.100 → 0.000 as α goes 0 → 1; on-face runs 72.8 % → 83.1 % over the same sweep. **No member
of the family is best on both.** Concretely: **pure rate buys 63 % of the demonstration's
terminal velocity, eliminates the back-off entirely, and halves the stalled rate — and costs
18.2 points of on-face %.**

⚑ **And the ceiling matters more than the slope: the entire rate family tops out at 83.1 %
on-face against the shipped arm's 91.0 %.** Anchoring recovers placement only part-way, because
at large α the command becomes `p̂ + v̂·dt` — the position prediction plus a persistent one-step
lead, which is itself a placement error. **So this is not a frontier that touches the shipped
point.** On this corpus, terminal velocity is bought at a placement cost that does not go to
zero.

### 94.3 ⚑ FOUR OF SIX PREDICTIONS FALSIFIED — recorded, not retro-fitted

* **P1 FALSIFIED.** A1 (terminal weighting) did **not** improve terminal velocity — +0.001
  against A0's +0.009, marginally *worse* — and cost 1.9 mm of approach RMSE. **§93's dilution
  finding does not transfer to this implementation:** restricting the *training window* helped
  (§93.3, +0.009 → +0.103), but *replicating terminal frames inside a whole-segment fit* does
  not, because the GMM/GMR still averages them against everything else. **Reference allocation
  was the wrong lever; the target was.** *A mechanism confirmed in a probe is not thereby
  confirmed in the system.*
  ⚑ **But A1 is the best placement arm in the table** — `place_mm` 15.65, `pos@c` 24.85,
  on-face 91.7 — so terminal weighting buys *placement*, which is not what it was built for and
  is worth its own look.
* **P2 FALSIFIED.** The rate arm's creep is **0.00**, not the worst. The gate halts integration
  during the hold, so the drift P2 predicted never gets started. **The §57 gate turns out to be
  what makes a rate output viable at all.**
* **P3 FALSIFIED in its strong form.** α = 0.15 does not recover A2's velocity at A0's
  placement; it is a genuine midpoint on both axes. There is no free lunch on this curve.
* **P5 FALSIFIED, and this is the finding nobody ordered.** I predicted jerk would **rise** on
  the rate arms — differentiate the demonstration, re-integrate the prediction, amplify noise
  twice. **It falls, hard: 4.38× → 1.15× at α = 0.10, against the demonstration's own 1.00.**
  Integration is a **low-pass filter**, and predicting a rate and integrating it produces a
  command far smoother than predicting position directly. ⚑ **This nearly retires §71's
  outstanding hardware risk** — the shipped arm's unverified ×4.3 commanded jerk becomes ×1.15.

### 94.4 ⚑ THE TWO CONTACT METRICS RANK THESE ARMS IN OPPOSITE DIRECTIONS

`pos@contact` says α = 0.05–0.25 is **better** than the shipped arm (25.57–27.41 against 26.73);
**`on-face %` says it is much worse** (77.9–81.7 against 91.0). **They disagree in direction on
the same comparison** — and this is exactly why §79 demoted `pos@contact` and §80 replaced it
with a physical hit/miss. The demoted metric **flatters the new arm**, because a rate-integrated
command trades in-plane placement for closing-axis advance and `endpoint_mm` sums the two into
one number. **Quote `on-face %`. Had this run been scored on `pos@contact`, W11 would have
reported a free win.**

**Same trap on the accuracy column:** the pure-rate arm has the **best approach RMSE in the
table** (20.61) while having the **worst on-face %** (72.8). A reader who selects on RMSE adopts
the arm that misses the prop most often.

### 94.5 What this settles, and what it does not

**Settles:** the trade-off Eric posed hypothetically is **real, monotone and measurable** on this
corpus; it is **steep** (≈ 18 points of on-face for 63 % of the demonstrated terminal velocity);
and the rate family **cannot reach the shipped arm's placement at any α**. It also settles that
the *output* is the effective lever and the **input spec is not** (§93.2), and that a rate output
is **not** blocked by drift (the gate handles it) or by roughness (it improves it 4×).

**Does not settle — and these are the reasons this is not a recommendation to switch:**

1. ⛔ **The eq.26 covariance is NOT comparable across arms with different targets** (P6, frozen
   in advance): position and rate have different units, so the `var_trace` column is recorded but
   **not compared**. After §91 the covariance is the estimator's **entire** remaining claim, so a
   rate output cannot be adopted until its calibrated-uncertainty behaviour is scored on §70's
   amplification test. **That is the blocking item, not the placement cost.**
2. **COMMANDED, not executed** (§92) — no impact-force claim, and the jerk improvement is also
   commanded-side.
3. **α is a free parameter fitted to nothing.** The sweep is a frontier, not a tuned choice;
   picking a point on it is a design decision, and picking it on these numbers would be tuning on
   the test set.
4. **n = 5 folds**, and §78 binds: **whether 40 % of the demonstrated terminal velocity reads
   better than 6 % is a live-trial question.** What W11 supplies is the **price list** for that
   decision, which is what was missing.

**If one point had to be named** — and it should be named as a *hypothesis for the trial*, not a
recommendation — it is **α ≈ 0.10**: 7× the shipped terminal velocity (+0.063 vs +0.009), no
back-off, approach RMSE unchanged (20.84 vs 20.97), **jerk 1.15× the demonstration against the
shipped 4.38×**, at a cost of **12.4 points of on-face %**. **Whether that trade is worth taking
is exactly what the live trial is for, and it can now be put to it as a concrete pair of
configurations rather than as a question.**

**Method rule earned:** ⚑ **when a new arm changes the shape of the output, re-check which
metrics still mean what they meant.** Three metrics that agree across estimators — `pos@contact`,
approach RMSE and `on-face %` — **split in direction** the moment the output parameterisation
changed. *A metric set validated on one family of models is not thereby validated on another.*

---

## 95. W12 — DOES THE RATE OUTPUT KEEP THE CALIBRATED UNCERTAINTY? ⚑ NO. The α family is not adoptable.

**The blocking question W11 left open.** §94's α family buys terminal velocity and a 4×
smoothness improvement at a real placement cost. Whether that trade is even *available* turns
on the one thing §94 deliberately did not score: after §91 withdrew the behavioural wins,
**calibrated uncertainty is the estimator's entire remaining unique claim** (§70 — eq.26 never
drops below amplification 1 on any fold, while both k-NN proxies do).

| | artifact | cost | status |
|---|---|---|---|
| **95.1** | `experiments/d2_rate_covariance.py` → `notes/d2/rate_covariance.json` | 16 KMP fits, 8 splits | **NEW** |

> ⚑ **A correction to my own pre-registration, recorded rather than quietly dropped.** §94's P6
> said the covariance is "not comparable across arms with different targets". **That is true of
> the MAGNITUDES and false of the GATE.** §70's amplification is a **ratio of ratios** — fold ÷
> volume-matched control, for both uncertainty and error — so the (m/s)² vs m² unit difference
> **cancels exactly**. The gate was runnable all along; P6 over-stated the obstacle and deferred
> a decidable question. *Check whether a unit mismatch survives the statistic before declaring a
> comparison impossible.*

**Replicates `d2_knn_covariance.py` exactly** — same folds, same `N_CONTROL = 3`, same
`SEED`, same volume-matched controls — at **α = 0.10**, §94's named hypothesis point, not
re-selected here. **Reproduction gate 10/10 PASS.**

### 95.1 The result — the uncomfortable outcome, and it was pre-registered

| fold | err ratio (pos) | cov ratio (pos) | **AMP pos** | err ratio (rate) | cov ratio (rate) | **AMP rate** |
|---|---|---|---|---|---|---|
| **D2_01** | 0.98 | 1.16 | **1.18** | 1.02 | **0.61** | ⛔ **0.59** |
| D2_02 | 0.97 | 1.23 | 1.28 | 0.96 | 1.58 | 1.65 |
| D2_03 | 1.19 | 1.43 | 1.21 | 1.22 | 2.16 | 1.77 |
| D2_04 | 0.87 | 2.63 | 3.04 | 0.93 | 3.21 | 3.46 |
| D2_05 | 1.15 | 5.31 | 4.61 | 1.03 | 5.77 | 5.58 |
| **minimum** | | | **1.18** | | | ⛔ **0.59** |

⚑ **The rate output FAILS the gate.** On D2_01 its predicted covariance *falls* to 0.61× the
control while its error *rises* to 1.02× — **the arm gets no worse and reports itself more
confident, on the one fold where it should be most cautious.** The position arm holds at 1.18
on the same fold and above 1 everywhere, reproducing §70 exactly.

**On the other four folds the rate channel is not merely adequate but better than position**
(1.65 / 1.77 / 3.46 / 5.58 against 1.28 / 1.21 / 3.04 / 4.61). **That is what makes this a
clean failure rather than a weak arm:** the gate is *"above 1 on EVERY fold"*, precisely because
a warning system is worth what it does in its worst case, not on average. **An arm that warns
beautifully four times in five and goes quiet on the fifth is the failure mode the gate exists
to catch.**

### 95.2 What it decides

⛔ **The α family is NOT adoptable on this evidence, and §94's frontier is a curve nobody should
walk yet.** This is the answer to the trade-off question posed in §94 and it does **not** come
from the placement cost — 18 points of on-face % was a price that could have been argued about.
**It comes from the property the whole estimator case now rests on.** A rate-integrated command
that is smoother, faster into contact, and *unable to tell when it is out of its depth on an
unfamiliar body* is not a better system for this task; §78's ordering puts competence awareness
above decimal places on accuracy, and this is that ordering biting.

**Three things it does not decide, stated so the door is not closed by overreach:**

1. **α = 0.10 only.** The frontier was not swept here. It is possible the failure is α-dependent
   — the pure-rate arm might behave differently, in either direction. **One point was scored
   because one point was named; scoring the sweep to find a passing α would be selecting the
   configuration on the gate it must pass.**
2. **D2_01 is the fold that has been anomalous throughout** — §92's lowest demonstration terminal
   velocity (+0.072 against the corpus's +0.160), and the fold that broke both §94's and this
   module's first reproduction gate. **The corpus cannot say whether the rate channel has a
   general blind spot or D2_01 has a specific one**, and at n = 5 it will not be able to.
   ⚑ **This is a falsifiable prediction for subject 6: if the rate output's amplification is
   below 1 on a new body too, the failure is general.**
3. **It says nothing about a rate output with a different uncertainty construction** — a GP or
   kernel-ridge arm with its own predictive variance is the standing cheap-insurance item in
   CLAUDE.md, and it is untouched by this.

**Method note.** ⚑ **The same gated-vs-ungated mismatch broke this module's first gate as broke
§94's** — `knn_covariance.json` scores the position arm **ungated**, and scoring it gated moves
D2_01 by 0.165 mm and nothing else. Both channels are gated in the **result** (§91's rule); the
ungated position error is carried **solely** to reproduce the reference. *Twice in two work
orders, the reference table stored a different configuration from the one under test. Check
which configuration a table holds before gating against it — it is now the most common way a
gate fails in this workspace for a reason that is not a real defect.*

---

## 96. W13 — CAN THE POSITION OUTPUT DELIVER TERMINAL VELOCITY? ⚑ Branch B, and the tension is STRUCTURAL

**Why this exists (Eric, 2026-08-19).** §94 tested **one** of two branches and §95's failure was
written as if it closed the question. It did not, and the push-back was right: terminal velocity
is a key component of the interaction, so the branch that keeps everything §95 protects had to
be tried before the question could be closed.

| | artifact | cost | status |
|---|---|---|---|
| **96.1** | `experiments/d2_terminal_fix.py` → `notes/d2/terminal_fix.json` | 35 fits, 8 arms × 5 folds | **NEW** |
| **96.2** | `experiments/d2_progress_covariance.py` → `notes/d2/progress_covariance.json` | 16 fits, 8 splits | **NEW** |

**The mechanism, stated properly.** The KMP commands position, so the commanded velocity is
never fitted — it is **v(t) = ∇p̂(s)·ṡ(t)**, the gradient of the learned position field along the
query path. Two families of fix: **(A) stop commanding position** (§94/§95 — works, costs 18 pts
of on-face, fails the covariance gate) and **(B) steepen the field**, which keeps the position
output and everything §95 protects. **Branch B had never been tried.**

⚑ **The number that makes it sharp:** `E[v|s]` = **+0.153 m/s** (§93.2) against
`∇E[p|s]·ṡ` = **+0.009** (§92). **The derivative of the regression is not the regression of the
derivative** — a ~17× gap on the same data. And it is **not KMP-specific**: `knn` stalls on
44.8 % of takes, `dist` on 65.2 %. Every conditional-mean estimator in the comparison shows it.

**Reproduction gate 4/4 PASS** — B0 reproduces the cached `kmp_gated` per take and §87's
placement family exactly. **The output FORM is unchanged on every arm, so `on-face %`,
`place_mm` and RMSE keep their meaning — §94.4's warning does not bite here**, which is the
methodological advantage of this branch.

### 96.1 The table

| arm | `v*` m/s | Δ`v*` vs B0, paired [95 % CI] | final-80 ms | back-off | stalled % | appr RMSE | **on-face %** | McNemar lost/gained | jerk ×demo |
|---|---|---|---|---|---|---|---|---|---|
| **B0 shipped** | +0.009 | — | 0.93 | 2.79 | 50.3 | **20.97** | **91.0** | — | 4.38 |
| B1 `kh`×2 | +0.004 | **−0.0072** [−0.0103, −0.0032] | 0.38 | 2.49 | 54.8 | 21.51 | 89.7 | 6/2 | 4.53 |
| B1 `kh`×4 | +0.001 | **−0.0111** [−0.0150, −0.0055] | 0.32 | 2.33 | 53.4 | 22.07 | 88.6 | 10/3 | 4.80 |
| B1 `kh`×8 | +0.003 | — | 0.26 | 2.46 | 52.4 | 22.19 | 85.5 | — | 5.38 |
| B1 `kh`×16 | −0.001 | — | −0.38 | 3.21 | 53.4 | 22.70 | 83.4 | — | 6.43 |
| **B2 local-linear** | **+0.038** | **+0.0155** [+0.0103, +0.0235] | 3.19 | **0.29** | **36.6** | 23.14 | ⛔ **74.8** | ⛔ **47/0** | 2.89 |
| B3 joint [p;v] | +0.014 | +0.0042 [+0.0007, +0.0068] | 1.43 | 1.95 | 46.9 | **20.86** | 89.7 | 8/4 | 3.83 |
| **B4 progress input** | **+0.027** | **+0.0133** [+0.0083, +0.0192] | 2.32 | 2.05 | 42.4 | 21.04 | **89.0** | 10/4 | 4.65 |
| *demonstration* | *+0.160* | — | *12.51* | *0.00* | *13.4* | — | ***93.4*** | — | *1.00* |

### 96.2 ⚑ P1 IS FALSIFIED, and it kills the most attractive hypothesis

**Narrowing the kernel does not raise terminal velocity — it LOWERS it**, monotonically
(+0.009 → +0.004 → +0.001 → −0.001), while costing 7.6 points of on-face %, 1.7 mm of RMSE and
making the command **47 % rougher**. **Over-smoothing is not the cause**, and the reason is
visible once stated: the reference points are themselves **GMR conditional means**, already
flattened in the terminal region, so tracking them harder buys variance, not gradient. ⚑ *The
bandwidth was the cheapest and most plausible explanation, and it is simply wrong.*

**P3 confirmed as a null, exactly as pre-registered.** The joint [p;v] output moves `v*` by
+0.0042 — the Gaussian block kernel is block-diagonal, so the extra rows couple to the position
rows only through the ridge term. **Stated in advance so that the null reads as confirmation of
the mechanism rather than as a failed arm.**

**P2 confirmed in direction and prohibitive in cost.** Local-linear is the textbook boundary-bias
fix and it works on the physics — back-off collapses **2.79 → 0.29 mm**, stalled 50.3 → 36.6 %,
jerk *improves* to 2.89× — but it loses **16.2 points of on-face %** on **47 takes lost against
0 gained.** That is not a trade-off, it is a different, worse operating point.

### 96.3 ⚑ P4's ANTECEDENT IS SATISFIED — and §93.2's conclusion was over-generalised

The causal progress channel (`1 − min-separation-so-far / initial`; monotone, zero-enrollment)
**raises `v*` by +0.0133 [CI excludes zero] AND reduces back-off (2.79 → 2.05 mm)** at a cost of
**2.1 points** of on-face — 10 takes lost, 4 gained.

**P4's frozen reading was: *if it raises `v*` AND reduces back-off, the fault was never the
output at all and §93/§94's framing needs amending.* It does, so it does.** ⚑ **§93.2 concluded
"the input is not the bottleneck" from the fact that `E[v|s]` already equals the demonstrated
value. That is true of the terminal-velocity MAGNITUDE and false of the PHASE** — the arm peaking
early is a trajectory-level property, and a progress variable is exactly what separates "early,
slow, holding" from "late, slow, arriving". **I over-generalised a correct result about one
quantity into a claim about the whole fault.**

**Efficiency, Δ`v*` per point of on-face surrendered:** B4 **0.0063**, α = 0.10 (§94) 0.0044,
B2 0.00096. **B4 is the most efficient lever found — and only 1.4× better than the α family it
was meant to beat.**

### 96.4 ⚑ B4 KEEPS THE COVARIANCE GATE — but the margin erodes

| fold | AMP position | AMP progress |
|---|---|---|
| **D2_01** | 1.18 | **1.02** |
| D2_02 | 1.29 | 1.15 |
| D2_03 | 1.21 | 1.24 |
| D2_04 | 3.06 | 2.39 |
| D2_05 | 4.65 | 3.41 |
| **minimum** | **1.18** | **1.02** |

**It passes** — unlike the α family's 0.59 — but **1.02 is not a comfortable pass**, and it is on
D2_01, the fold anomalous in every analysis since §92. There is no error bar on amplification at
n = 5. **Reproduction gate 10/10.**

⚑ **And there is a bill that is larger than the gate.** B4 changes the **input**, and
distance-to-support is a **pure function of the input frame** (§90.3). So **§89's entire
cross-user chain — support-distance quintiles, the identity-cliff test, the person curve, the
bodies-vs-takes result — is computed on the frozen input and would have to be re-run before B4
could be adopted.** That is the paper's spine. **A pass here is a licence to investigate, not to
switch.**

### 96.5 The verdict, read against the frozen stopping rule

The rule was: *if no branch-B arm moves `v*` beyond the noise floor while holding on-face within
~2 points of 91.0, the finding is structural.* **B4 moves `v*` beyond the noise floor (CI excludes
zero) and lands at 89.0 — 2.1 points below, marginally outside the bar.** ⚑ **That is neither a
clean pass nor a clean trigger, and it must not be rounded in either direction.** The honest
statement is the one the magnitudes force:

> **The best branch-B arm reaches 17 % of the demonstrated terminal velocity while holding
> placement. The best arm at any cost (local-linear) reaches 24 % and destroys placement.**

⚑ **THE STRUCTURAL FINDING, and it is the result of this work order.** Three mechanically
unrelated interventions — changing the **output form** (§94), changing the **local estimator**
(B2), and changing the **kernel bandwidth** (B1) — all move terminal velocity and contact
placement in **opposite directions**, and the third does not even buy velocity. **The tension is
not an artefact of one parameterisation.** It is a property of commanding the **conditional mean**
of a set of demonstrations that arrive at slightly different moments: averaging over arrival
jitter flattens the terminal gradient, and every estimator in this project's comparison set —
KMP, k-NN, `dist` — inherits it.

**What this licenses in the write-up.** Not "we fixed it", and not "it is a tuning failure". It
is a **characterised limitation with a measured frontier and a named mechanism**:
*a conditional-mean estimator commanded in position cannot deliver the demonstrated terminal
velocity without surrendering contact placement, and we show this across three independent
interventions.* That is a stronger and more general statement than any of the individual arms.

**⛔ The stopping rule binds and there is no sixth arm.** The obvious next move — **combine B4's
progress input with a small α** — is exactly the post-hoc arm-hunting the rule was frozen to
prevent. If it is taken up it is **W14, pre-registered from scratch**, and it must carry §89's
re-run in its cost estimate.

---

## 97. W13c — IS ARRIVAL JITTER THE MECHANISM? ⚑ YES, with a monotone dose–response — and it explains about HALF

**Why this exists.** §96.5 explained the terminal-velocity/placement tension by *averaging over
demonstrations that arrive at slightly different moments flattens the terminal gradient*. That
was an **assertion with circumstantial support**: §93.2's "61 % of terminal-velocity variance is
unexplained by the input" is *consistent* with arrival jitter but equally consistent with genuine
terminal deceleration the map is correctly reproducing, or with compression in the `n_ref = 120`
reference. **This isolates it.** It changes no recommendation — it decides whether the paper may
name a mechanism or must say *"we do not know why"*.

| | artifact | cost | status |
|---|---|---|---|
| **97.1** | `experiments/d2_jitter_mechanism.py` → `notes/d2/jitter_mechanism.json` | 100 fits (dose × control draws × folds) | **NEW** |

**Design — a dose–response, not a single comparison.** Per take, the arrival-phase scalar is
`c_ref` = ‖correction‖ at the first frame where `|sep| < 150 mm`; two takes at the same input
with different `c_ref` are at different points in their own approach, and that dispersion **is**
the jitter the conditional mean averages over. **`tight`** keeps the fraction `f` of each
subject's takes closest to that subject's own median `c_ref`; **`random`** keeps `f` at random,
**volume-matched by construction**. ⚑ **Stratified WITHIN subject**, so body composition is
identical in both arms and the §89 cross-user result cannot leak in.

### 97.1 The result — supported on every pre-registered criterion

| `f` | n train | `c_ref` sd (the dose) | `tight` `v*` | `random` `v*` [draw range] | **Δ`v*`** | Δ RMSE |
|---|---|---|---|---|---|---|
| 0.25 | 48 | **14.5 mm** | **+0.0552** | +0.0233 [+0.0118, +0.0338] | **+0.0319** | +2.25 |
| 0.50 | 94 | 18.0 mm | +0.0532 | +0.0283 [+0.0232, +0.0400] | **+0.0249** | +1.87 |
| 0.75 | 140 | 22.9 mm | +0.0408 | +0.0215 [+0.0186, +0.0260] | **+0.0193** | +0.95 |
| 1.00 | 188 | 30.2 mm | +0.0206 | +0.0206 [exact] | **0.0000** | 0.00 |

* **P1 CONFIRMED.** Δ`v*` is **monotone in the dose** (+0.0319 > +0.0249 > +0.0193), and `tight`
  lies **outside the control draw range at all three fractions**.
* **P4 CONFIRMED** — the `random` arm is flat in `f` (0.0233 / 0.0283 / 0.0215 / 0.0206), so the
  effect is **not** training-set size.
* **P3 CONFIRMED, and it matters for how this is read.** `tight` is **worse** on approach RMSE at
  every fraction (+2.25 / +1.87 / +0.95 mm). ⚑ **The `v*` gain is NOT "a better model"** — it is
  a targeted probe of one gradient, bought by training on a less diverse set. **Nobody should
  deploy a jitter-filtered training set.**
* **Consistency check PASSES exactly** (Δ = 0.00e+00 at `f = 1.00`).

**So §96.5's mechanism stands, and it is now measured rather than asserted:** *averaging over
demonstrations with different arrival phase flattens the terminal gradient of the learned
position field.*

### 97.2 ⚑ But it explains about HALF, and the honest bound says so

The dose–response is roughly linear at **0.0022 m/s per mm** of `c_ref` sd removed. Extrapolating
from the full corpus (dose 30.2 mm, `v*` +0.0206) to **zero** jitter gives ≈ **+0.087 m/s** —
about **54 %** of the demonstration's +0.160.

⚠️ **That is an extrapolation past the sampled range, and this project has already measured what
such extrapolations do:** §89.6 found that extrapolating the early rise of the person curve
**over-predicts**. So **treat 54 % as an UPPER BOUND on jitter's share.** Even perfect temporal
alignment of the demonstrations would leave roughly half the terminal-velocity deficit standing.

**The residue is not identified**, and the paper should say so. The live candidates — none tested
— are genuine within-take deceleration the map reproduces correctly, compression in the 120-point
GMR reference, and the §57 gate's effect near contact.

### 97.3 ⚑ THE METHOD FINDING — the first run said the opposite, and it was underpowered

**The first version of this test drew ONE random control per (fraction, fold) and returned
"MECHANISM NOT SUPPORTED".** The dose–response was non-monotone (+0.038 / +0.007 / +0.015) and
the frozen verdict would have **withdrawn a mechanism that is real**.

The cause is exactly the failure this workspace has catalogued fifteen times: **the control arm's
own draw-to-draw spread was as large as the effect.** With five draws it is now visible —
±0.011 at `f = 0.25` — and it is comparable to the Δ being measured. §51 and §89.1 both say a
volume-matched control needs **multiple draws**; **I used one, and would have published the
negative.**

⚑ **A second, separate defect surfaced through the `f = 1.00` consistency check, which is the
only reason it was caught.** At `f = 1.00` both arms hold the **same set of takes in a different
order**, and they disagreed by −1.7e-3. That is not a selection bug:
**`correspondence_gmr_reference` picks its reference inputs by `np.linspace` over the
CONCATENATED sample index, so the fit depends on the ORDER the demos are passed in.** Indices are
now sorted in both arms and the check passes exactly.

> **Two standing rules, both general:**
> 1. **A volume-matched control needs multiple draws, and the effect must be read against their
>    SPREAD, not their mean.** A single draw is a null with an unknown variance.
> 2. ⚑ **Put a degenerate cell in every comparison** — a setting where the two arms *must* agree
>    exactly. It costs one extra fit and it is the only thing that catches a nuisance variable
>    nobody thought to control. Here it exposed **order-dependence in the reference construction**
>    that has been present in every KMP fit in this project.

**Does the order-dependence invalidate anything?** No. Every frozen result loads takes in the
same deterministic order from the same loader, so it is a *constant*, not a variance — and §96's
reproduction gate reproduces the shipped arm to 4.1e-10 mm. **It is a latent hazard for any
future analysis that re-orders demos, and it is now recorded.**

---

## 98. ⚑ THE TERMINAL-VELOCITY TRADE-OFF IS AN OFFLINE TRADE-OFF — parked for the next corpus

**Why this exists (Eric, 2026-08-20).** §92–§97 priced the terminal-velocity/placement trade
across two families and four interventions and concluded that no arm is adoptable. That
conclusion is correct **as an offline conclusion**, and the distinction is load-bearing enough
to record as its own section rather than as a caveat inside §94: **every number in the trade is
fidelity to a July demonstration, and the object is a robot that meets a stranger's fist in a
way that works for them** (§78). The cost side of the trade — `on-face %` — is scored against a
*fixed* prop face with a *frozen* partner trajectory. **Neither of those is fixed live.**

### 98.1 What the trade actually costs, stated precisely

⚑ **The currency is NOT millimetres, and this is the first thing to get right.** Across the α
family the *placement* metrics barely move and the approach RMSE **improves**:

| arm | `v*` (frac of demo) | **on-face %** (Δ, ≈ takes) | approach RMSE | `place_mm` | jerk ÷ demo |
|---|---|---|---|---|---|
| **shipped (position)** | +0.009 (5 %) | **91.0** | 20.97 | 16.62 | 4.38 |
| B4 progress input | +0.027 (17 %) | 89.0 (−2.1, **6**) | 21.04 (+0.08) | 16.86 (**+0.24**) | 4.65 |
| α = 0.10 | +0.063 (39 %) | 78.6 (−12.4, **36**) | 20.84 (**−0.13**) | 18.90 (+2.28) | 1.15 |
| α = 0.00 (pure rate) | **+0.100 (63 %)** | 72.8 (−18.3, **53**) | **20.61 (−0.36)** | 20.99 (+4.37) | **1.81** |

**Pure rate is better on approach RMSE, 4× smoother, carries 63 % of the demonstrated terminal
velocity — and misses the prop on 53 more takes out of 290.** So the trade is not "millimetre
accuracy for velocity"; it is **discrete contact misses for velocity**, and it is only visible
at all because `on-face %` exists. §94.4's rule in its sharpest form: *the demoted metric
flatters the new arm, and reading `pos@contact` alone would have adopted a worse system.*

### 98.2 ⚑ Three routes could recover that cost, and this corpus can settle NONE of them

**The 18.3-point cost is measured under two assumptions that only hold offline: the partner
trajectory is frozen (§the arrival metric's coupled-counterfactual scope condition), and the
contact face is 50 × 86 mm.** Relax either and the cost changes. Three branches, and they are
**different mechanisms with different evidence requirements** — the paper should name all three
and commit to none:

1. **The human's own loop closes it.** The acceptance bar has been *"good enough that the
   human's own loop closes the residual"* since track A, and the human does **~71 %** of the
   accommodating (§72 finding 5). ⚠ **But this is weaker than it first sounds and the reason is
   §87:** `on-face %` is built **in-plane**, precisely so the closing axis cannot launder into
   it. So the residual the α arms add is **placement**, not §79's "aligned but short" 49 % —
   and those are absorbed differently. A shortfall is closed by a human who was *still closing
   anyway*; a vertical misplacement must be absorbed by re-aiming. **Do not transfer §79's
   result to this question.** *Live evidence required.*
2. **Positional tolerance is wider than the face.** Unmeasured, and it is the standing top
   blocker (`notes/POSITIONAL_TOLERANCE_PROTOCOL.md`). If a person accepts ±40 mm vertically,
   most of the α family's extra misses are inside tolerance and the trade nearly vanishes.
   *Capture-side, no robot, ~1 day.*
3. ⚑ **A taller contact face.** §81 measured that **every miss is vertical** (lateral 0.0–0.3 %)
   because the face is ±43 mm laterally but only **±25 mm vertically**, and concluded a taller
   prop face buys more than a better estimator. **If the α arms' *extra* misses are vertical
   too, a large part of the 18.3 points is a FIXTURE property, not a model property** — and it
   is bought back with hardware rather than with tolerance or with the human. *This is the only
   one of the three that is answerable offline, from the cached margins.*

### 98.3 What is parked, and what would settle it

⚑ **PARKED 2026-08-20 by explicit decision — more data is being collected and this belongs to
that corpus, not to a re-mine of D2.** The corpus-fatigue budget is spent twice over and §94's
frontier already sits past it; running the miss-direction check now would be a fifth exploratory
pass on the same 290 takes to sharpen a claim the paper is not making.

**For the next corpus, in cost order:**

* **(cheap, offline) Miss-direction decomposition of the α arms.** Are the *extra* misses
  vertical, and how many sit within a hypothetical taller face? Answerable from the cached
  per-take margins in `output_param.json`. **Pre-register it** — it is a new question on
  existing data and the standing rule binds.
* **(capture-side) Positional task tolerance**, unchanged and still the top blocker on any
  absolute reading. It is what converts branch 2 from a hope into a number.
* **(live) The terminal-velocity fork in `notes/LIVE_TRIAL_PROTOCOL.md`**, which already carries
  the four-step unprompted-first questioning order and records **at which step** a participant
  raises the stopped arrival. That is branch 1's instrument and it is already specified.
* **(live, and it is the real question) Does a faster meet READ better?** Nothing offline can
  answer it. §92 is a **disclosure** precisely because no evidence exists either way — and if a
  live trial finds that participants do not notice an arm arriving stopped, the entire trade
  becomes moot and the shipped configuration is simply correct.

### 98.4 The framing consequence for the write-up

**Write the limitation three-branched, not hedged.** *"We chose placement over velocity"* is
weaker and less true than *"the offline trade costs contact placement; three distinct routes
could recover it — the human's own loop, task tolerance wider than our fixture, or a taller
contact face — and we name what would decide each."* The second says **what experiment settles
it**, which is the difference between a limitation and a research direction. ⚑ **It is also the
honest form:** the project's own standing rule (§78) says the offline tables are outranked by
positional tolerance and a live trial the moment either exists, and §92–§97 are exactly the kind
of result that rule was written for.
