# D1 capture plan — OA-led kinesthetic fist bump, commit-relative KMP

**Written 2026-07-30.** Track-D session 1. Supersedes `notes/NEXT_CAPTURE_SESSION.md` (which is
track-C, human–human, CA-leading) for everything from here. Grounded in `kmp_development.md`
§22–§26; every design constant below is a **measured** number with a section reference, not an
intuition.

Naming: all session-1 artifacts carry the `D1_pilot_` prefix (§26.1). The word "pilot" alone still
means the *track-C subject* — never use it bare for a track-D session.

---

## 0. Before the session — the offline items (BOTH RAN 2026-07-30)

### 0.1 Sensing-realism velocity ablation

`[separation, closing speed]` was priced on 240 Hz Vicon derivatives (§25.3). The deployment tracker
runs ~20–26 Hz with latency and dropout, and velocity now carries the *timing* signal, so this was
load-bearing rather than a check. Closing speed is recomputed **from the degraded position stream**
(ZOH at rate, latency shift, one 300–700 ms held dropout), not by decimating a clean derivative —
that is what a deployed estimator actually faces.

**RESULT (`experiments/velocity_sensing_ablation.py` → `notes/fistbump_loso/velocity_sensing_ablation.json`).
Thresholds frozen first: T1 timing increment ≥ 0.05; T2 degraded K+v must not regress > 5 mm vs
position-only K *at the same degradation*. The first cut of T2 compared against a CLEAN K and was
withdrawn — that conflates "adding velocity" with "degrading position" and would blame velocity for a
cost the position channel pays.**

**KEEP `[separation, closing speed]`. The fragile channel is POSITION, not velocity.**

| condition | timing increment | sensing cost (pos-only vs clean) | velocity Δ at matched sensing |
|---|---|---|---|
| 26 Hz + 50 ms | +0.088 | +5.7 mm | **−0.3 mm** |
| 20 Hz + 100 ms | +0.037 | +8.2 mm | **+2.3 mm** |
| 20 Hz + 150 ms + dropout | −0.405 | **+29.2 mm** | +20.9 mm |

Four consequences, all binding on the capture and the deployment stack:

1. **Velocity earns its place down to 20 Hz / 100 ms** (−0.3 and +2.3 mm at matched sensing, both
   inside T2). The derivative itself is robust: with separation clean it holds +0.102 even at
   20 Hz/150 ms/dropout.
2. **Derive both channels from the SAME stream.** Mixing a clean separation with a degraded derivative
   costs **+8.8 mm — worse than degrading both** — because the kernel cannot reconcile inconsistent
   channels. Never feed a filtered position and an unfiltered velocity.
3. **Dropout is the killer, and it is a TRACKER requirement, not an input-spec problem.** At
   20 Hz/150 ms/dropout the position channel alone already costs **+29.2 mm** before any velocity is
   added. A 300–700 ms dropout inside a ~670 ms commit→contact segment removes 45–100 % of it.
   *Requirement:* dropout-free tracking through the commit→contact window, enforced at deployment by a
   track-quality gate that holds or aborts rather than extrapolating. **Caveat:** the dropout model may
   be over-harsh here — track-B's 300–700 ms gaps were seen in a *longer* reach. Read this as a
   requirement on the tracker and on segment length, not as a measured failure rate.
4. **Latency budget ≤ 100 ms.** Note this sits below the 150 ms operator-lag gate in §5 — the two
   budgets are independent and both must hold.

*Design option raised, not taken:* a larger `d` lengthens the segment and makes it more dropout-
survivable, at the cost of moving work from the DMP to the KMP. Left at {130, 160, 200} mm; revisit if
the D1 tracker shows real dropouts.

### 0.2 D1 gate battery built and calibrated

`experiments/d1_protocol_check.py`, run as a **negative control on the track-C corpus**
(`--negative-control`) so the pilot bag is a data question and not simultaneously a code question.
All three adjustment gates **FAIL** on track C, which is the known-negative corpus — the battery
discriminates. Calibration output: `notes/d1/trackC_negative_control_protocol_check.json`.

Everything else that could be asked of the track-C corpus has been asked. **Corpus fatigue is real
and the multiple-comparisons budget is spent** — no further exploratory analysis on it.

---

## 1. What is being captured, and why each choice

| Element | Choice | Grounded in |
|---|---|---|
| Lead | **OA leads**: presents a fist, *then* adjusts. CA (robot) reacts. | §23 — CA-leading produced zero reactive content |
| CA modality | **Kinesthetic teaching** of the LBR, prop bolted to the EE | §26.3 — removes the 82 %-between-person donning variance §23 measured, and makes `d` FK-measurable |
| OA reference body | **`Observed_Torso`** replaces `Hat_Observed` as the OA anchor | §25.7 — head yaw spans 7.7°/21.7° and injects 63–177 mm through the lever arm |
| `Hat_Observed` | **still recorded**, no longer the model frame | head-height covariate + track-C parity; costs nothing |
| Model frame | **commit-relative** (offer origin, gravity + robot→fist bearing) | §25.4 — the effect is output-side and large |
| Standoff | **fixed**, commit frame aligned to the live user | §26.2 — cancels commit-relative by construction |
| `d` (back-off) | **stratified {130, 160, 200} mm** | §25.2 — measured correction 155 mm, p10–p90 128–198 |
| Adjustment | **cued two-point**: present at cue 1, adjust to cue 2 | §25.2 — track-C envelope is only 11° × 19°; must be widened deliberately, and cueing beats instructing magnitudes |

### Marker set

`Observed_Torso`, `Observed_UA`, `Observed_LA`, `Observed_Hand`, `Hat_Observed`, `robot_top`.
Unchanged from the calibration bag (§24), which validated all six at 100 % labelled, 244 Hz, zero
dropout.

---

## 2. Per-subject sequence

**2.1 Calibration** — the frozen six-step sequence (§24), recorded as `D1_pilot_<subject>_calib`.
**Plus the re-don repeat** (track-D open item 3): doff and re-don the hand fixture and chest strap,
repeat steps 1, 2 and 6, and report the shift in fist orientation and functional reach. This converts
donning from an assumption into a measured error bar. Run `dataset_calibration.py` → `calibration_fit.py`
and check the frozen gates **before** the interaction block — a failed torso or shoulder fit means the
covariates are unusable and the session should stop.

**2.2 Static contact-pose check** — 15 s hold, OA fist against the EE prop in the natural bump pose.
Still needed: the CA side is now rigid, but the OA hand fixture is still re-donned per person, and this
check is what made the track-C orientation verdict identifiable. Recorded as the first segment.

**2.3 Registration bag** — separate short robot-motion recording, EE through ≥10 well-spread poses,
FK-predicted vs Vicon-observed on `robot_top`. **ROS2-workspace task**; this workspace consumes it and
reports translation/rotation RMS residual. Required per session (track-D invariant 3). No interaction
number is comparable to anything until this exists. Re-verify after any bump to the arm or cameras.

**2.4 Interaction cells** — below.

---

## 3. Cell structure for D1 (single subject, protocol validation)

**D1's job is to prove the protocol produces the data we want, not to train a final model.** Cell
counts are deliberately modest; the multi-subject design is sized after the §5 analysis gate.

Commit pose is set **the way deployment will**: back off `d` from the observed fist along the
horizontal robot→fist line, `d` drawn per take from the stratification set. This gives coverage *and*
makes the rig rehearse the deployment rule, so live commit-trigger error is something the demos span.

| Block | Content | Takes |
|---|---|---|
| **A — no adjustment** | present and hold; `d` ∈ {130, 160, 200} × 2 reps | 6 |
| **B — adjustment grid** | 6 directions (in, out, left, right, up, down) × 2 magnitudes (≈40, ≈90 mm) × 2 reps, at `d` = 160 | 24 |
| **C — `d` stratification** | `d` ∈ {130, 200} × 3 directions × 2 reps | 12 |
| **D — tempo** | slow / natural / fast × 2 reps, nominal cell | 6 |
| **E — stance probe** | 2 standoffs + 2 facings, nominal cell | 6 |
| | **total** | **≈54** |

Target **45–55 usable per subject**; reduced fallback cuts **D** first, then halves **C**. **Never cut
A.** Prefer **more subjects (8–10) over more takes per subject** — the person curve flattened at
k = 2–3 and reps of an identical motion do not buy generalization. **Interleave cells, do not block
them** (track C's FB6 ran tempo as natural→slow→fast, confounding tempo with drift).

**Sensing (2026-07-30): the OA is captured by Vicon at 240 Hz; the camera route is retired.** The
operating point is therefore the *clean* row of §0.1, not the degraded ones — those remain a
documented bound in case the OA sensor ever changes. Dropout should be a non-issue; **verify it**
(gate 10).

**Block A is mandatory, not filler.** Without no-adjustment demos the map acquires a standing
correction bias (CLAUDE.md). It is also the zero-correction reference the §5 gate scores against.

### Protocol rules

- **Cue both endpoints physically.** Two marked positions per take; OA presents at cue 1, holds
  briefly, then moves to cue 2. The correction is the displacement between them — **measured by
  construction**, not prescribed as a distance the participant must estimate. This is the Qian
  capture lesson (stratified subregions with deliberate repeats) applied to adjustment space.
- **Present-then-adjust, always in that order.** The hold at cue 1 is what makes the commit trigger
  meaningful and gives a clean pre-adjustment baseline.
- **Writer discipline:** one gap-split segment per take, and an **`interaction_manifest.json` written
  at record time** carrying subject, donning id, take index, block, `d`, cue pair, tempo, standoff,
  and free-text notes. Track C lost its tempo labels because they were never recorded — do not repeat
  that. This also closes track-D open item 2 for the interaction bags.
- **Operator practice before recording.** Backdrive lag and hunting are operator skill; budget a
  warm-up block that is explicitly discarded.
- **Exclude hunting *within* the correction** (operator revisiting the same displacement target by
  different paths), not the deliberate presented-then-adjusted motion — velocity in the input guards
  the deliberate multi-valuedness.

---

## 4. KMP structure

| | |
|---|---|
| **Segment** | commit → contact, contact-EXCLUSIVE. **Never train on the rest→commit traverse** — the DMP owns it, the KMP never sees it live, and it is the one-to-many region that motivated the seam. |
| **Input** | commit-frame separation vector (3) + closing speed (1). Torso-anchored input retained as a recorded alternative for the §5 re-test. |
| **Output** | correction (position + orientation) relative to the commit pose, in the commit frame. Square-to-user stays task-defined; roll tolerance stays large. |
| **Front-end** | `correspondence_gmr_reference`, as track C. |
| **Hyperparameters** | seed from track-C (`N_STATES`, `N_REF`, `KH_SCALE`, `LAMDA` in `variant_ab_fistbump`), re-tune by nested CV — do not inherit blind, the input dimensionality changed. |
| **Comparator** | **DMP-alone = commit-and-hold**, already implemented (`loso_commitrel_ablation.make_hold_fn`). Naive-mean and endpoint-follower are obsolete — the endpoint-follower is now *inside* the system. |
| **Code** | siblings of `frames/commitrel.py` + `experiments/dataset_fistbump_commitrel.py`; the frame, scorer and ablation harness already exist and are validated (8/8 gates, arm-A parity 0.0). |

**Commit pose is defined at the prop's contact face, not the flange** (§26.3) — otherwise `d` carries
a silent prop-length offset into every geometry number. Log the flange→contact-face transform as a
session constant and re-verify after any refit.

---

## 5. Analysis gate after the FIRST recording — before any more subjects are booked

**This is the step that decides whether the protocol works.** Thresholds frozen into the output JSON
*before* looking, as everywhere. Asymmetric: it can cheaply **kill or repair** the protocol; it cannot
confirm the architecture. New script: `experiments/d1_protocol_check.py` →
`notes/d1/D1_pilot_protocol_check.json`.

### Gates on whether the data contains what we want

| # | Gate | Threshold | Kills / repairs |
|---|---|---|---|
| 1 | **Correction VARIATION is real** | within-block RMS variation of the correction about the block median ≥ **70 mm** in B/C; ≤ **35 mm** in Block A | **Defined on variation, not magnitude — the §23 lesson.** Raw correction size is dominated by the stereotyped closing traverse (≈ `d`) and would pass on track C's 155 mm traverse while telling you nothing. Track C scores **28.8 mm** here and correctly FAILS |
| 2 | **Input varies after commit** | separation change after the presentation hold ≥ **40 mm** median in B/C | The residual "input does not vary after commitment" degeneracy, measured directly. **Read only together with the presentation-hold fraction** — if the hold is ~0 the OA never presented and the statistic degenerates to the closing traverse (track C: hold 0.12, g2 548 mm, meaningless there) |
| 3 | **Correction tracks the cue** | within-subject R² of realized correction on cued displacement ≥ **0.5**, direction error ≤ **25°** | If low, the participant is not doing what the cue asks — re-cue or re-instruct |
| 4 | **Adjustment envelope is wider than track C** | azimuth span ≥ **60°**, elevation span ≥ **40°** | The whole point of cueing; if not met the grid is too timid. Track C scores **10.1° / 14.3°** and correctly FAILS |
| 5 | **Operator lag** | cross-correlation lag, OA fist velocity vs EE velocity, ≤ **150 ms** | **Gate on the timing claim specifically** (§ARCHITECTURE UPDATE) — lag hits hold/go directly and does not decay with speed. Above threshold: more operator practice, or the timing claim is scoped out |
| 6 | **Hunting exclusion rate** | ≤ **20 %** of takes | Above: slow the protocol or re-train the operator |
| 7 | **Registration residual** | reported, translation RMS ≤ **10 mm** target | Reported **alongside** every model number, never absorbed into it |
| 8 | **Occlusion** | all six OA bodies ≥ **99 %** labelled through the commit→contact window with the operator standing at the robot | The still-open track-D question; only this recording can answer it |
| 9 | **Contact detection** | mocap cut and F/T event agree within **±3 frames** on ≥ 90 % of takes | Rigid prop changes the impact signature; track-C's detector does not transfer unchecked |
| 10 | **Signal quality** | per body per block: labelled fraction, gap count/max, rate, static noise floor vs §24's 3–7 mm | Standard QC |

### Analyses to run once the gates pass

- **Re-freeze the orientation thresholds** from D1 training folds. **Do not inherit track C's**
  (§26.3) — they pool a *human* CA's donning spread and will be far too loose now that the CA contact
  surface is rigid.
- **Re-run the 3-way input test** (torso-anchored vs commit-relative vs commit+velocity) with the
  output held commit-relative. §25.7's commit-input win came from a corpus where the commit pose was
  world-pinned; under a fist-derived commit the separation input changes character and the result does
  **not** extrapolate. Machinery already exists in `loso_commitrel_ablation.py`.
- **Correction-space scoring** (`eval.score.score_correction`): `corr_frac_err` must be well below 1 —
  at 1 the model is doing no better than commit-and-hold.
- **Commit-trigger misfire rate** — measured and reported, **never tuned away**. The seam count went
  from one to two; that is a cost the architecture must carry openly.

---

## 6. Evaluation once multi-subject data exists

- **LOSO, framed per §26.4:** a coverage diagnostic *and* the deployment condition — not a pass/fail
  verdict. For an off-support fold the gate is **covariance honesty and smooth degradation**
  (`corr(dist,err)`, `corr(dist,pred_var)`), with error reported as a magnitude, not a verdict.
  Keep the "no in-family fold regressing > 5 mm" clause when extreme-geometry subjects are recruited.
- **Primary metrics:** pos@contact; `corr_frac_err` vs commit-and-hold; contact-timing error (ms);
  hold/go classification against the frozen speed threshold.
- **Report alongside, never inside:** registration residual, operator lag, commit-trigger misfire rate.
- **Recruitment is the lever for reach profile, not the frame** — §25.7 showed `fb0710` flat across
  three input frames. Recruit deliberately across arm length; the calibration artifact
  (`functional_reach_mean`, sd 2.5 mm, §24) is the axis to span, and its precision is now known to be
  small against the spread it must explain.
- **Cross-person LOSO is a contribution, not a handicap** — the closest comparable work evaluates
  leave-one-*trajectory*-out and assumes equal reach across people, which this corpus falsifies at
  ×1.29 / ×0.68. Present it that way (§26.4).

---

## 7. Open items carried into D1

1. ~~Sensing-realism velocity ablation~~ — **DONE 2026-07-30 (§0.1)**; ~~gate battery~~ — **DONE (§0.2)**.
   Remaining items are all capture-side or ROS2-side.
2. Registration bag recorded ROS2-side, residual analysed here (track-D invariant 3).
3. `interaction_manifest.json` at record time (closes open item 2 for interaction bags).
4. Re-don repeat added to the calibration sequence (open item 3).
5. Flange→contact-face prop transform measured and logged as a session constant.
6. Compliance tuning for a rigid prop against a human fist — separate work item, downstream.
