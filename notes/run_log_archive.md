# Run log


> **STATUS — ARCHIVE half of the run log: 2026-06-24 → 2026-08-14 (tracks A/B/C, D1, and the
> whole of D2).** ⛔ **Reference only.** The current log is [`run_log.md`](run_log.md); the
> consolidated read is [`d3/D3_STATE_OF_PLAY.md`](d3/D3_STATE_OF_PLAY.md). Split 2026-08-28,
> for the same reason the outbound record was re-split: **D3 is the paper's corpus and D2 is
> internal decision-support.** Nothing was deleted or edited.

## 2026-06-24 — BH1/BH2 comparability + grasp-invariant pre-check (before any KMP build)

**Raw recording quality (both sessions): CLEAN.**
- 0 NaNs, unit quaternions throughout, identical ~243 Hz (dt_med 4.11 ms), 58 raw segments each,
  no marker dropouts. BH2 is NOT a botched capture.
- BH2 raw positions span wider in global frame (standing drift) — cancelled by interaction_origin.
- BH2 receiver head ~16 cm higher (z≈1.74 vs 1.58) — consistent with "roles swapped, ~20 cm
  height diff". Expected, not a defect.

**Reframed comparability: GOOD on geometry.**
- Reach extent comparable; dominant hand-y reach 0.36 (BH1) vs 0.39 (BH2) → ~1.07 ratio as cited.
- BH1 53 clean demos; **BH2 = 58, NOT screened** (AVOID_INDICES only covers BH1). BH2 has a long
  tail (T max 810 vs 438) → likely contains stalls/mis-segmentations like BH1's 5 excludes.
  ACTION: screen BH2 before using it as the test set.

**Grasp-orientation pre-check (final baton orientation): PREMISE OF VARIANT B IS AT RISK.**
| | BH1 | BH2 |
|---|---|---|
| within-session std, ABSOLUTE frame | 4.7° | 7.2° |
| within-session std, HAND-REL frame | 14.5° | 6.5° |

Inter-session **mean** grasp difference (BH1 vs BH2):
- ABSOLUTE frame: **12.2°**  (the cross-user bias Variant A is stuck with)
- HAND-REL frame: **35.4°**  (what Variant B would reduce it to *if the invariant held*)
- → relative frame makes the two people's grasps **~3x FURTHER apart**, not closer (-191%).

Note: hand-relative pose R_hand^-1 * R_baton is invariant to the reframing, so this is NOT the
~25° parity bug (that cancels). It is genuine in the data.

**Interpretation / open question.** The receiver-hand orientation is both noisier within-session
(BH1 14.5° vs 4.7°) and ~35° offset between sessions, largely uncorrelated with the baton. Either
(a) the baton-in-wrist grasp genuinely differs ~35° between these two people, or (b) the
`Receiver_Hand` rigid-body axis convention is inconsistent across the two (swapped-role) sessions
— a marker/frame-definition issue. Both invert the Variant B premise as currently measured.

**Decision:** add a **Stage 0.5 gate** — validate the grasp invariant at the data level (and
resolve the hand-frame convention question) BEFORE porting the full KMP. If the hand-relative
grasp does not collapse cross-person after the hand-frame check, Variant B's premise is falsified
on this data — a legitimate FAIL result reached for ~1 hour of work instead of a full build.

### Disambiguation follow-up (same day): convention vs genuine — it's (mostly) GENUINE
Inter-session mean orientation diff, measured at onset and at grasp:
| signal | @onset | @grasp |
|---|---|---|
| baton | 11.1° | 12.2° |
| receiver hand | 30.1° | 45.3° |

The hand-frame inter-session offset is **pose-dependent** — it changes by **35.6°** (different
axis) between onset and grasp. A marker/axis-convention error would be a *constant* rotation, so
hypothesis (b) is largely ruled out. The receiver **wrist orientation genuinely varies 30–45°
across the two people** — MORE than the baton (12°). The relative encoding injects this wrist
variance into the output, which is why relative (35°) > absolute (12°).

**Implication for the pivot:** the eBIP handoff note's point 2 ("baton-in-wrist relative pose is
the person-invariant quantity → goal-frame encoding fixes orientation") is **contradicted on this
data as currently measured.** Absolute baton orientation is the more person-consistent channel.

**Caveats that could still rescue point 2 (must check in Stage 0.5 before declaring it dead):**
1. **Marker semantics** — is `Receiver_Hand` on the palm/grasping surface or on the wrist/
   forearm? A forearm/wrist marker carries pronation/supination variance that a palm marker (the
   true grasp frame) would not. The invariant is a statement about the grasping surface.
2. **Grasp-seating timing** — the relative pose invariant only holds once the baton is rigidly
   HELD. If the distance-settle "cutoff" precedes a seated grasp, hand and baton are still two
   independently-orienting bodies and "relative pose" is meaningless. Re-test at the instant the
   baton-hand relative pose stabilizes, not at cutoff.
3. **Time alignment** between the two channels.

### Resolution (2026-06-24, with Eric's input): orientation verdict is UNIDENTIFIABLE on BH1/BH2
- **Marker:** `Receiver_Hand` rigid body is on the **dorsal wrist, near the base of the hand**,
  and **placement is NOT consistent between users** (Eric). So the observed-orientation channel
  captures wrist/forearm pronation + a per-user placement offset — NOT the grasp surface. The
  relative-pose invariant is a claim about the grasping surface; we never measured it.
- **Cutoff:** `compute_cutoff` (process.py:515) ends the segment at the **first frame the
  baton↔hand marker DISTANCE settles** (mean±4.5σ of last 50, 5 consecutive) → onset of
  proximity, position-only. It does NOT verify the baton's ORIENTATION is seated. Final-frame
  grasp orientation is therefore sampled before a confirmed rigid hold.
- With **n=2 users and no calibration pose**, genuine cross-person grasp difference cannot be
  separated from inconsistent marker placement. → The orientation pass/fail is **unidentifiable**
  on this data, independent of KMP vs eBIP.
- **Eric will re-record** with a better observed marker (BH1/BH2 were early demos, always to be
  redone). → Defer the orientation VERDICT to the re-record. Use BH1/BH2 only to (a) validate the
  KMP port + eval mechanics, (b) confirm position/reactive-framing behavior, (c) design the
  re-record protocol. Do NOT lock the orientation threshold on BH1/BH2.

### Cylindrical-symmetry insight (2026-06-24): roll about baton long axis is a FREE DoF
The baton is a cylinder → rotation about its long axis (and end-flip if end-symmetric) is
task-irrelevant. Consequences:
- **Target:** predict baton **axis direction (2 DoF)**; roll is free — the robot giver CHOOSES it
  for IK/grasp. Do NOT learn the human's habitual roll (over-constraining + multimodal across
  unseen users).
- **Metric:** score **axis-direction error**, not full-SO(3) geodesic. Roll-about-axis = don't-
  care; quotient end-flip (sign) too if ends are indistinguishable.
- Removes a built-in multimodal DoF (a unimodal Gaussian over free roll is meaningless — part of
  why eBIP combining was illegitimate).
- **demo_KMP_orientation.m caveat:** naive quaternion KMP fits a unique orientation incl. roll →
  fights the free roll. Reduce target to S² axis (or quotient symmetry) BEFORE quaternion KMP.
- **Measured:** BH1/BH2 do NOT exercise roll (single habitual giver; all baton body axes 2–7°
  within-session). So axis-only cross-user diff (8–11°) ≈ full-SO(3) (12°) here. Symmetry bites in
  DEPLOYMENT (varying users / robot-chosen roll), not in this dataset.
- **Long axis = baton body-z** (Eric, confirmed). Free DoF = rotation about body-z. x is held
  vertical, y points right when squared up — these two ARE the roll phase (don't-care). →
  verdict metric = **body-z direction error (S²)**; target = baton body-z unit vector, roll free.
- Reinterpreted result: cross-user **long-axis (z) pointing** diff = **8.1°** (within-session
  2.0°/7.1°). Stripping roll drops the apparent gap from 12° (full-SO(3)) to ~8° — the "bias" was
  largely free roll + the bad hand marker, not pointing direction. Encouraging for feasibility;
  verdict still pending re-record (roll not exercised here; axis-vs-receiver blocked by hand marker).
- Symmetry group still to confirm: pure cylinder (roll only) vs end-symmetric (roll+flip) vs a
  grip feature that breaks symmetry.

## 2026-06-26 — Stage 0: KMP core ported + letter-G validation PASS

Ported to `kmp_core/`: `kernel.py` (`kernel_extend` + generic `gaussian_block`),
`gmm_gmr.py` (`init_GMM_timeBased`, `EM_GMM`, `GMR`, `gaussPDF`), `kmp.py`
(eq.21 mean, eq.26 covariance, `insert_point` via-points; kernel-agnostic core).
Validation driver: `experiments/validate_letter_g.py` → `notes/letter_g_validation.png`.

**Oracle caveat:** octave/MATLAB is NOT installed in this env, so the literal
"overlay vs MATLAB output" gate could not run. Validated instead against
`demo_KMP01.m`'s intrinsic, octave-free oracles (sufficient to trust the port):

| check | result | tol |
|---|---|---|
| via-point adaptation (max pos err over the 4 published via-points) | **2.9e-3 cm** | < 1e-2 |
| via-point adaptation (max vel err) | 2.3e-4 cm/s | < 1.0 |
| KMP(no-via) vs GMR max position deviation | **1.17 cm** | < 3.0 (regularised smoothing, λ=1) |

Overlay reproduces Huang's Fig. qualitatively: KMP(no-via) overlays the GMR
letter-G; KMP(+via) deforms to pass through all 4 via-points. **Port trusted →
Stage 0 gate cleared.** (If an exact numeric MATLAB oracle is wanted later,
install octave + run `demo_KMP01.m`, dump `kmp`/`gmr` arrays, diff against the
Python `pred`/`pred_plain`.)

## 2026-06-26 — Stage 1: eval adapter built + self-test PASS

Ported the eBIP error *definitions* (NOT the phase-coupled `evaluate_6d_metrics`
function — Invariant 2) into `eval/`:
- `score.py` — `score_prediction(pred12, true12)`. **Position (verdict-grade):**
  `pos_rmse_mm = sqrt(mean((pred-true)[0:3]**2))*1000`, reproducing eBIP's exact
  RMS-over-step×axis definition so 21.9 mm is a fair yardstick; also per-step
  euclidean curve + endpoint. **Orientation (DIAGNOSTIC only — Invariant 1):**
  baton **body-z axis-direction** error in degrees on S² (Invariant 6), roll-free,
  optional end-flip quotient (`quotient_flip`, default off — symmetry group
  unconfirmed). Reported separately from position.
- `loo.py` — model/data-agnostic harness mirroring the eBIP LOO. `run_loo`
  (held-out single session) and `run_cross_session` (train BH1 → test every BH2
  demo, no retrain). Caller supplies `predict_fn(train, test, idx)->(12,T)`; the
  reactive KMP/frame details stay in the Stage 3 variant scripts.

Self-test `experiments/validate_eval.py` (synthetic, no data import) PASS:
position RMS def exact (10 mm x-offset → 5.7735 mm), 15° body-z tilt → 15.0° axis
error, **40° roll about body-z → 0° axis error (free-DoF property confirmed)**,
LOO/cross-session aggregation exact. Data layout assumed `(12,T)` =
`[Baton pos+rotvec | Receiver_Hand pos+rotvec]` per `build_trajectories`.

## 2026-06-26 — Stage 2: frames built + self-test PASS

`frames/handrel.py`: input frame (`interaction_origin`) is already applied by
`build_trajectories`, so this module only slices the reactive query and builds the
OUTPUT transforms.
- **Variant A** input = obs hand **position** (3,T); target = absolute baton (dims 0:6).
- **Variant B** input = obs hand **pose** (pos+rotvec, 6,T — adds wrist orientation
  to the query); target = `rel = H(t)⁻¹∘baton(t)` in the **live, per-timestep
  re-anchored** hand frame (Invariant 4). Command rebuilt as `baton = H(t)∘rel_pred`.
- `assemble_variant_{a,b}` reconstruct a `(12,T)` prediction (reconstructed baton +
  test demo's true obs) for the scorer.

Self-test `experiments/validate_frames.py` PASS: round-trip baton→rel→baton exact
(pos 5e-16 m, rot 2e-14°); rigid hold → constant rel (the Variant-B premise);
**live vs frozen-at-onset reconstruction differ by 366 mm** — confirms Invariant 4
matters (a frozen frame is just a constant-offset absolute pose). Stages 0–2 (the
data-independent half) are now built and validated; the verdict is one good-data
run away.

## 2026-06-26 — Stage 3 (BH1 only): reactive Variant A built + characterised

Built the reactive KMP front-end (`kmp_core/reactive.py`): conditions on the live
**hand pose** (not time) via a phase-GMR reference `{(hand_pose_n, baton_n, Σ_n)}`
+ a generic Gaussian kernel over hand-pose distance (Invariant 7). `build_trajectories`
loads cleanly: BH1 = 53 demos, (12,T), positions in metres (21.9 mm scale confirmed).
`experiments/variant_a_baseline.py` runs the held-out BH1 LOO; `tune_variant_a.py`
sweeps kh (per-fold reference cached).

**BH1 LOO, Variant A (input = hand POSITION, output = absolute baton):**

| kh_scale | kh | pos_rmse_mm | endpoint_mm | orient@grasp |
|---|---|---|---|---|
| 0.03 | 0.7 | **25.3** | 46.7 | 3.2° |
| 0.0625 | 1.4 | 25.9 | 49.7 | 3.3° |
| 0.125 | 2.7 | 26.5 | 51.6 | 3.4° |
| 0.25 | 5.4 | 27.8 | 54.9 | 3.6° |
| 0.5 | 10.9 | 31.7 | 62.2 | 4.3° |
| 1.0 (median heuristic) | 21.7 | 40.1 | 77.0 | 5.7° |

**Mean-trajectory baseline (ignores the hand) = 25.9 mm.** Best reactive KMP =
25.3 mm → **reactivity gain over the mean is +0.6 mm, ~nil**, and the optimum is
reached as kh→0 (kernel flattens → prediction → mean trajectory).

**Interpretation (important):** within a single user, BH1 demos are stereotyped, so
the mean baton trajectory already explains position to ~26 mm and there is almost no
per-demo residual for the hand-position input to exploit. Consistent with the
§"hierarchy collapses to one level" claim (no per-user position residual within a
session) — NOT a failure. Two consequences:
1. The reactive payoff is predicted to appear **cross-user (BH2)**, where the BH1
   mean is off-support but the live hand keeps queries in-support — that is the
   actual position-predictability test, still to run.
2. The kh that minimises BH1 LOO is the one that **erases reactivity** (→ mean).
   Picking it would game the within-user metric and then fail on BH2. So kh for the
   BH2 test must be chosen to **preserve reactivity** (e.g. the median heuristic),
   NOT copied from the BH1-LOO optimum. **kh policy is an open decision before BH2.**

(eBIP BH1 LOO ≈ 21.9 mm uses phase inference + full observed pose, so it edges the
reactive position-only KMP within-user; the bet was always cross-user, not here.)
Orientation numbers are diagnostic only (Invariant 1).

## 2026-07-02 — HR deployment dataset: Variant A reactive KMP built + first results

**Dataset.** 10 QC-passed demos (`data/02_07_2026/`, 2 files × 5, **same receiver**),
robot base frame `lbr_link_0`, scalar-last quats. Input = hand **position** (3D);
output = EE **6-DoF absolute** (pos+rotvec). Instantaneous correspondences, NOT
phase-indexed. New code: `experiments/dataset_hr.py` (loader + scalar-last→rotvec,
hemisphere-continuous), `eval/score.py::score_prediction_6d`, `eval/loo.py` gains a
`score_fn` hook, `experiments/variant_a_hr.py` (runner + §7.2 shape test).

**Two bugs fixed en route (both pre-existing, latent):**
1. `phase_gmr_reference` averages across demos at matched phase → **shrinks the hand
   input support**; reactive queries at the reach start fell off-support and the
   ridge mean collapsed toward zero (383 mm RMSE). Added
   `correspondence_gmr_reference` (GMM on the pooled `[hand|ee]` joint, GMR
   conditioned on hand at reference inputs subsampled from the **real** hand
   manifold). This is the correct construction for instantaneous-correspondence data.
2. `gmr` passed a multi-dim input column to `gauss_pdf` as a 1-D array (read a
   3-vector as three 1-D points). Harmless for BH (1-D phase input) but wrong for the
   3-D hand input here. Fixed to a `(Vin,1)` column. BH Variant A unchanged
   (spot-checked, ~31 mm on 4 quick folds).

**Results (pre-registered position bound = 25 mm, set before looking):**
- Pooled 10-demo LOO: **pos RMSE 49.9 mm (mean 41.8, endpoint 83.8)** — ~2× the
  bound, **OVER**. Orientation (report-only, EE body-z axis, roll free):
  **5.5° traj / 7.7° grasp** — clean (EE is analytic FK).
- Same-receiver batch split (robustness, NOT transfer): 50.6 / 72.4 mm the two ways.
- §7.2 shape test (770 held-out steps): error rises **smoothly** with
  distance-to-support, corr(dist,err)=+0.60, binned 27→50→39→81→122 mm across
  distance quintiles — a curve, not an identity cliff (and there is no identity
  axis here: same receiver). Predicted covariance grows with distance
  (corr +0.73) — the off-support flag behaves. Scatter: `notes/hr_shape_test.png`.

**Read.** The port + reactive framing work on deployment data (sane 5 cm / 5–8°
regime, smooth predictable degradation, covariance flags off-support). Position is
**over** the 25 mm bound (~2×), but that bound came from the BH Vicon domain; this is
markerless-hand-noise-dominated input, so 25 mm may be the wrong yardstick for the
domain. Did **not** tune hyperparameters to chase the bound (would be post-hoc
fishing). Open: decide whether to (a) re-derive a domain-appropriate bound via nested
CV, (b) tune n_states/kh/lamda honestly, or (c) fold in the ~9 held-back demos.

## 2026-07-02 (cont.) — HR: domain references (a) + nested-CV tuning (b)

New code: `experiments/hr_analysis.py` (baselines + nested-LOO-CV tuner). Vectorised
the scalar-Gaussian KMP mean as `K_test @ (Kinv·Y)` (matches `predict_traj` to
1e-11, ~100× faster) so nested CV is cheap.

**(a) Domain-appropriate references (same LOO harness/metric as the KMP):**
- non-reactive ceiling (grand-mean EE, hand-agnostic) = **58.2 mm**
- kNN local regressor (k=3/5/8) = **38.5 / 38.0 / 37.7 mm** — competent model-light yardstick
- aleatoric floor (local EE spread among near hand-neighbours) = **7.9 mm** (irreducible)
- The BH-Vicon 25 mm bound is a weak cross-domain yardstick; these supersede it.
  New gate for the KMP: **beat kNN ≈ 38 mm** (`POS_SANITY_MM` updated to 38).

**(b) Nested LOO CV (outer=unbiased eval, inner=hyperparameter pick; 75 combos
ns[4,6,8,10,12]×kh[0.25..4]×λ[0.1,1,10]):**
- **Unbiased outer-LOO pos RMSE = 25.3 mm** (mean 23.3, endpoint 44.1), orient 3.0°.
- Near-unanimous pick **(n_states=4, kh_scale=0.25, λ=10)** — 9/10 folds. Stable →
  trustworthy, not chasing noise.
- Grid-edge check (plain LOO over kh[0.06..0.5]×λ[1..100]): broad **shallow plateau
  23–24 mm**; extremes (kh 0.06 / λ 100) do NOT help. Optimum is interior; 25.3 mm
  is not leaving much on the table. Plain-LOO min 23.0 mm at (4, 0.12, 1).

**Interpretation.** The old BH-inherited defaults (8, 1.0, 1.0) *under-smoothed* the
sparse 10-demo data → ~50 mm. Simpler GMM (4 states) + wider kernel (kh×0.25) + more
regularisation (λ=10) halve it to **25 mm**, now beating kNN (38) and crushing the
non-reactive ceiling (58), ~3× above the 8 mm aleatoric floor — the residual gap is
**coverage** (few demos), the §7.2 story. Baked the tuned config into
`variant_a_hr.py`. At tuned params: pooled LOO 25.3 mm / 2.4°; same-receiver batch
split 21.8 mm one way, 42.9 mm the other (5 train demos generalises asymmetrically —
a real small-data caveat). Endpoint error (44 mm) > traj mean: the handover terminus
is the hardest point. Next lever: fold in the ~9 held-back demos (coverage is the
binding constraint).

## 2026-07-02 (cont.) — HR endpoint / approach-to-handover error, fully diagnosed

New code: `experiments/hr_endpoint.py` (per-phase curves, endpoint bias/variance,
kh sensitivity, coverage correlation; `--plot` → `notes/hr_endpoint.png`).

**Q:** the tuned KMP's endpoint pos error (~49 mm) is ~2× its trajectory mean (~25 mm)
— model/tuning defect, or data-bound?

**Findings — coverage-limited, not a defect:**
1. **Not a terminal spike, a second-half plateau.** Per-phase error: ~20 mm early
   (phase 0–0.1) → plateaus ~43 mm from phase ≈0.3 on. That is where demos spatially
   diverge toward different handover spots: terminal HAND spread ~126 mm, terminal EE
   ~100 mm across the 10 demos (demos 4 & 7 are spatial outliers).
2. **KMP beats the local baseline at the terminus:** endpoint KMP 49 mm vs kNN 79 mm.
   Across the whole second half KMP (~43 mm) < kNN (~60–64 mm). The model is doing the
   right thing; the error is not KMP-specific.
3. **Coverage drives it.** Endpoint error vs terminal-hand distance-to-support
   r=+0.66; mean terminal-hand distance to nearest training hand = 54 mm (far demos
   3/7 at 87/139 mm → 79/65 mm error; near demos 0/2/9 at 7–21 mm → 18–31 mm error).
   Bias/variance split: **variance 45 mm ≫ bias 18 mm**.
4. **The 18 mm bias is NOT over-smoothing.** kh sweep: narrowing the kernel (larger
   kh_scale) makes the endpoint monotonically WORSE (49→71→110→196 mm) and raises the
   bias too. The wide kernel the nested CV picked is optimal at the terminus as well;
   the residual bias is the mild centre-pull of a regularised regressor in
   under-covered regions — secondary and not cheaply removable.

**Conclusion.** The endpoint/second-half error is the data-limited floor for this
10-demo set: the approach-to-handover region is under-covered and spatially divergent.
The only real lever is **coverage** there — not hyperparameters, and not via-point
anchoring (the reactive query already uses the true live hand at the terminus, so
there is nothing to pin to ahead of time). The held-back ~9 demos have mid-reach
tracking gaps (low quality), so they cannot cleanly supply that coverage — this path
is investigated and closed: **the endpoint error is coverage-bound, accepted as
data-limited for the current set; buying it down needs new well-tracked demos that
cover the approach-to-handover region, not re-tuning.**

---

## 2026-07-07 — Fist-bump capture QC (FB_2026_07_07 + FB2_2026_07_07) — track C

**Run:** `python3 -m experiments.fistbump_qc` → `notes/fistbump_qc/` (manifest.csv/
json, per-take + summary plots). Reads the mcap bags directly via `rosbag2_py`
(`read_rosbag.py` is not on this machine; new reader written for the four-body layout).

**Dataset identity notes (differ from CLAUDE.md):** bags are `FB_*`/`FB2_*` (not
`BH_*`); fist bodies published as `/vicon/Observed_Hand` / `/vicon/Controlled_Hand`
(not `*_Fist`). Single observed participant across both bags (head z stable) —
this is the PILOT person, not the 5-person set. 19 takes total (S1=4, S2=15),
in-take rate ~243 Hz, sender stamps monotone, zero frozen frames.

**Verdict: usable — 18/19 takes pass (2 clean, 16 warn, 1 reject).**
- Reject: t18 — 57 ms writer stall exactly in the contact window (fastest bump).
- Warns: mostly 20–50 ms timing stalls in the post-contact recoil tail (harmless
  for training; all four topics gap together → bridge/writer stalls, NOT marker
  occlusion); 6 takes have thin/no pre-roll (t14, t17 also gate-green only 50% —
  writer started after the raise began).
- Contact-window integrity: zero dropout/frozen in ±150 ms window for 18/19.
- Impact ringing: 0.5–1.4 mm RMS, 2.5–9× pre-onset baseline — benign.

**Detector definitions frozen (validated visually on pilot takes):**
- Contact = entry into the contact-dwell plateau (d < d_min + 10 mm) around closest
  approach, requiring mean closure < 0 before plateau and > 0 after (60 ms windows).
  The fists DWELL ~0.2–0.3 s at contact (present-and-meet), so the naive
  sign-change-at-argmin conjunction fails; plateau-entry = first touch is also the
  correct contact-exclusive export cut. d_min ≈ 45–70 mm plate-to-plate.
- Approach onset = start of the last sustained (≥0.15 s) closing run (closure
  < −0.10 m/s) reaching contact. Approach durations 0.4–0.75 s.

**Session-boundary check (pool-or-split): SPLIT — mild step change.** Both agents'
stances shifted ~4 cm in x after the interruption (explains the 49 mm world-frame
contact-position offset); controlled-vs-observed relative contact orientation mean
offset S1→S2 = 6.5° vs S1 within-spread 3.2°; gate e_ang 3.9°→6.5° (within 10° tol).
σ_within pools within-session spreads only; offset logged as confound (plate/posture,
not gate — same ref_id both bags).

**σ_within (relative contact orientation, usable takes):** S1 3.2°±0.6 (n=4),
S2 7.3°±3.9 (n=14, max 14.5°). S2 world-frame controlled-fist spread is only 3.7°,
so the S2 relative spread is dominated by observed-fist orientation variation.

**Flags for the capture plan:**
1. **Tempo cells not exercised:** peak closure ≈ 1.5–2.3 m/s across all takes, no
   slow/natural/fast separation. The [pos] vs [pos,vel] ablation loses its designed
   support unless tempo is varied in the remaining participants' sessions.
2. Coupling spot-check: launch at inter-fist distance 0.20–0.38 m, unimodal, no
   drift — distance-keyed meet held (loosely).
3. Writer stalls (20–57 ms) are the dominant defect; one landed on an impact.
   Consider local (non-Wi-Fi) recording or accepting ~5% take attrition.
4. Start the writer BEFORE the raise begins (6 takes had thin/no pre-roll).

**Post-QC context (Eric, 2026-07-07):** the FB names / `*_Hand` body names are the
canonical ones (CLAUDE.md track-C names are stale). Tempo cells were forgotten at
capture — acknowledged; tempo variation comes from future collection, so the
[pos]-vs-[pos,vel] ablation waits for that data. This pilot's priority was shaking
down the new marker system and confirming data quality + KMP trainability.
Controlled-agent behavior is highly standardized across demos (consistent with the
QC numbers: world-frame contact orientation spread 3–4°, contact position std
~17 mm) — partly by design (same person, distance-keyed meet, start gate), not a
defect, but on single-observed-agent pilot data the output side is near-constant:
do not read pilot-KMP accuracy as evidence of reactive generalization; that
assessment needs the additional observed agents.

---

## 2026-07-08 — Initial fist-bump KMP (track C): pipeline built, validated, trained

**New:** `experiments/dataset_fistbump.py` (bags → QC-filtered takes → onset→contact
cut → fresh `interaction_origin` reframe → (12,T) handrel layout),
`experiments/validate_frames_fistbump.py` (origin gate),
`eval/score.py::score_prediction_fullrot` (full-geodesic orientation — task-defined,
invariant 6), `experiments/variant_ab_fistbump.py` (Variants A/B + baselines).

**Frames gate: PASS** — yaw-cancellation, world yaw+shift invariance, round-trip,
exact parity vs the production reframe, and a real-data check (origin shrinks the
S1→S2 obs-onset stance offset 48.3 → 16.8 mm). Two findings along the way:

1. **`legacy_euler` yaw is not additive under global yaw when the head is tilted**
   (~2° dev at 15° tilt, ~8° at 30°; exact only for untilted heads). Parity-confirmed
   as a production-convention property, NOT an implementation bug. Negligible on the
   pilot (onset head tilt ≤ 5° → ≤ 0.01° yaw wobble), so legacy_euler kept per
   invariant. Lead for the ~25° reframe-bug hunt; `projected_forward` is the robust
   alternative if a future capture has non-upright heads.
2. **Near-π rotvec branch instability — found, fixed, and it is the reframe-bug
   failure class.** Both fists sit near 180° rotations in the origin frame; the
   principal rotvec branch flips within and across takes (2π jumps), pooled GMR
   averages a bimodal cloud → first KMP run scored 65–104° orientation error vs ~5°
   for quaternion-mean baselines on identical data. Fix: `rotvec_canonical`
   (per-frame branch unwrap + deterministic whole-track branch, dominant component
   of frame 0 ≥ 0) applied to both streams at export, and `fb_variant_b_target`
   (same treatment for the ~150–165° rel rotation; shared `handrel` per-step
   principal rotvec is unsafe there, left untouched for track A).

**Headline (pre-registered HR-tuned hyps: n_states=4, kh_scale=0.25, lamda=10,
correspondence GMR; LOTO over 18 usable takes; full-geodesic orientation):**

| predictor | pos RMSE | pos @contact | orient @contact |
|---|---|---|---|
| KMP Variant A | **16.0 mm** | 33.0 mm | 5.8° |
| KMP Variant B | 29.8 mm | 66.6 mm | 7.9° |
| kNN (k=10) | 16.9 mm | 29.4 mm | 5.4° |
| naive mean | 30.7 mm | 112.2 mm | 6.2° |

Gates: A beats kNN (PASS); orientation at the σ_within scale ≈ 7.3° (PASS);
covariance honest — corr(dist-to-support, pred var) = +0.50, err rises smoothly
21→29 mm across distance quintiles, no cliff (PASS); prediction smoother than the
demos (0.116 vs 0.168 mm/step²) (PASS). Cross-session S2→S1 (stance/plate step):
A 11.8 mm / 8.0° — the reactive input absorbs the step (naive-mean contact pos is
96 mm there).

**Variant B finding (the architecturally interesting one):** the rel-frame contact
target is TIGHTER than absolute at contact (per-axis std 5–12 vs 15–17 mm) — B's
square-to-user premise holds where it matters — but rel spread at ONSET is 47–99 mm
(obs-orientation wobble × ~0.8 m lever arm), giving the whole-segment rel map ~3×
the local output variance (28.6 vs 10.7 mm at matched inputs). B's LOTO deficit is
this geometry, not (only) tuning: kernel narrowing improves B@contact 66→39 mm but
plateaus ~24 mm RMSE. **Design implication for the multi-person study: confine the
rel encoding to the near-contact region (or blend A-early / B-late)** — which
matches the deployment decomposition (DMP approach + KMP contact segment).

**Interpretation guardrails (scope, pre-registered):** single observed person,
single tempo, standardized controlled side. This validates machinery + capture
design (trainable, single-valued, smooth, covariance-honest). A>B here is EXPECTED
on stereotyped single-person data and does NOT refute B — B's claim is
cross-person invariance, untestable until participants 2–5. None of these numbers
are reactivity or transfer evidence.

Sensitivity grid (A flat 15.9–18.2 mm; B 24.5–34.0 mm) recorded in the script's
`--grid` output; headline kept at the pre-registered setting.

---

## 2026-07-09 — FB4 (pilot recapture) + FB5 (new participant) QC and static checks

**New bags:** `FB_2026_07_07_Recapture` = session **FB4** (pilot participant
re-recorded to the NEXT_CAPTURE_SESSION protocol: static check take 0 + 9
dynamic takes) and `FB_2026_07_09` = session **FB5** (new participant, subject
"fb0709": static check take 0 + 23 dynamic takes). Both bags recorded
2026-07-09, ~30 min apart, same 5-topic layout, ~237-240 Hz in-take.

**New tooling (generalizes the per-bag copies — use these for all future
sessions):** `experiments/fistbump_qc_session.py` (registry-driven QC: pilot
detectors + FB3 onset-anchored gate + per-take manual overrides + gap report)
and `experiments/static_check_session.py` (static-check analysis per session +
`--compare` cross-donning reads; emits `static_check.json` in each session QC
dir with the FB3 schema so `loso_fistbump_calibrated` consumes it directly).

**FB4 QC: 8/9 dynamic usable** (3 clean, 5 warn, 1 reject: t03 stall inside
contact window). σ_within (rel contact orient) 4.2°±2.0. No tempo cells (peak
closure 1.4-2.2 m/s) — expected, short recapture.

**FB5 QC: 23/23 dynamic usable** (6 clean, 17 warn, 0 reject). Writer stalls
remain the dominant defect (Wi-Fi/bridge; most takes carry 2-7 stalls, all
topics gap together). Manual verifications: t23's reported 13 m/s peak closure
is a dt-compression artifact at a 45 ms stall mid-approach (trajectory
spatially smooth — do not read as tempo); t02/t10/t22 large obs excursions are
outside the training segment (walk-in/out); t19 launch_d = 0.24 m is a
COUPLING OUTLIER (ctrl launched with obs already close; cluster is
0.79-0.92 m) right after the session break — keep, but watch it in training
(it injects exactly the input-conflict the coupling spot-check screens for).
**Session boundary at the 70 s gap before t19:** rel contact orientation steps
7.9° (vs 5.2° pre within-spread), ctrl contact x shifts ~35 mm → subsessions
FB5-pre (t01-18) / FB5-post (t19-23); σ_within pools within subsessions.
σ_within pre 5.2°±2.9 (n=18), post 6.1°±2.4 (n=5). **Tempo cells still not
exercised** (no slow cell; 1.5-2.9 m/s with fast-ish takes late) — the
[pos] vs [pos,vel] ablation still has no designed support.

**Static checks (the session's headline findings):**

1. **Static-vs-dynamic contact offset is dominated by ROLL about the measured
   contact axis, in all three sessions:** FB3 11.4° (86% along swept axis),
   FB4 21.2° (89%), FB5 14.7° (78%). Non-roll residual is only **5.8-9.8°**.
   Holds are rock-steady (dev ≤1.2°) and dynamic clusters tight (≈4°), so this
   is real posture: people REST at a different roll than they dynamically bump
   at. ⇒ The static check calibrates the square-to-user DoFs to ~6-10°; roll
   it pins only to ~10-20°. Roll is exactly the tolerant DoF (measured
   subjective spans: fb0708 49.5°, pilot 69.7°, fb0709 88.8°). **Metric
   consequence: score calibrated-B orientation decomposed into non-roll
   (strict, σ_within-scale threshold) + roll-about-contact-axis (tolerance-
   scale threshold from the sweep datum).** This follows the measured task
   tolerance — it is NOT the baton roll-free rule sneaking back in (invariant
   6 still holds: the tolerance is task-defined and was measured per person).
2. **Axis-collapse test (3 participants):** obs-plate swept axes differ 6.1°
   (fb0708 vs fb0709), 10.4° (pilot vs fb0709), 14.0° (fb0708 vs pilot) —
   same magnitude as the ctrl person's own re-donning spread (2.5-7.1° across
   FB3/FB4/FB5). ⇒ Cross-person axis differences are mostly DONNING noise,
   not anatomy; plates alone do NOT give frame consistency; per-donning
   calibration (the static check) stays mandatory. Static-C rotations agree
   across participants to 2.4-5.0° (held poses are near-person-invariant in
   rotation; position offsets 15-21 mm).
3. **Pilot donning repeatability (the retro-item read):** FB4 dynamic C vs
   original S1/S2 contact-derived C = 9.0-11.6° / 7-8 mm, vs the S1↔S2
   same-day re-don reference 6.9° / 9.4 mm. Two-day re-don ≈ same-day re-don.
   NOTE: FB4's static check calibrates the 07-09 donning only — do NOT apply
   it to S1/S2 takes (those stay contact-C calibrated, upper-bound style).

**Interpretation guardrail:** FB4+FB5 usable takes (8+23) now give 3 observed
participants total. All quality gates green except tempo cells; the coupling
outlier t19 and the FB5 boundary are logged confounds, not defects.

### Addendum (same day) — FB5 obs-plate FALL events found; pre/post split superseded

Eric reported the observed agent's marker falling "once or twice" during
FB_2026_07_09, possibly once after the writer stopped. Forensics (obs-hand
solve vs `Hat_Observed` height) found **three in-bag fall events** — takes
t02, t10, t22 all end with the observed-hand solve tumbling to the floor
(z → 0.0, 10–25°/frame angular steps, then rolling ~0.8 m/s along the floor)
while `Hat_Observed` stays at 1.50–1.52 m: the PLATE came off during the
recoil/walk-away, the person did not crouch. In t22 the hat starts descending
at the very end (bending to pick it up). t18 shows NO fall signature, so the
70 s break before t19 is the **off-bag** fall+re-don (the one Eric remembers
happening after recording stopped). FB4 scanned: clean, no falls.

**Training impact: none in-take.** Every fall starts ≥0.5 s AFTER contact —
the onset→contact contact-exclusive cut never sees it; only the recorded
recoil tails of t02/t10/t22 are garbage (recoil is never trained on). Rest
noise, frozen frames, contact windows all clean across takes → no persistent
solve damage after re-dons.

**Real impact: donning segmentation.** Each re-don is a boundary. FB5 =
**five donning segments**: d1 t01–02, d2 t03–10, d3 t11–18, d4 t19–22, d5
t23 (supersedes the earlier pre/post split at t19). Adjacent-segment contact
C offsets 5–6° / 8–15 mm; d1 vs d4 = 14.2° / 23.4 mm — position drift alone
is material at the 25–35 mm model scale. σ_within per segment: d2 4.9°,
d3 4.0°, d4 7.0° (d1 n=2, d5 n=1 — too few to pool). **The take-0 static
check position-calibrates d1–d2 well (4–6 mm) but is 13.5–18.2 mm off for
d3–d5** (rotation: non-roll part 7–11.5° everywhere, roll-dominated as per
the main entry). Consequence for calibrated-B: FB5's deployment-legitimate
static C covers d1–d2; d3–d5 need contact-derived C (attribution-style,
upper-bound labeling) or exclusion from the static-calibrated read.

Encoded in `fistbump_qc_session.py` (`boundaries_after`, `take_notes`,
`subsession_of`); FB4/FB5 manifests regenerated with per-take `subsession` +
`notes`. **Capture-protocol lesson (add to next session plan): tape/strap the
plate for energetic interactions, and REPEAT the static check after any
plate re-attach — 15 s per re-don would have kept every segment calibrated.**

---

## 2026-07-09 (cont.) — 3-subject LOSO: all pre-registered gates PASS; hybrid works

**Setup:** `experiments/loso_fistbump_3subj.py` (pre-registered scope in its
docstring BEFORE any held-out number; R_NC = 0.25 m, blend law, static-C
coverage fixed there). Subjects pilot(26)/fb0708(19)/fb0709(23), train =
pooled other two — first multi-person-trained LOSO. Gated on the re-run
frames validation (PASS, incl. FB4/FB5; the same-subject stance-shrink check
now only gates pairs with a genuine stance shift ≥40 mm — FB4→S2's world
offset of 22 mm is below the head-anchoring posture floor, nothing to
cancel) and re-frozen thresholds (2σ: 12.5°/11.7°/10.0°; FB5-d1/d5 excluded
from σ pooling, n<3).

**Gates (all three folds):**
- (a) raw KMP-A beats kNN on position: PASS (32.4 vs 38.2 | 35.9 vs 37.6 |
  23.2 vs 36.6 mm).
- (b) hybrid orient@contact within 2σ_within: PASS (4.3° | 6.9° | 8.3°).
- (c) hybrid−A(cal) orientation delta ≤ 0: PASS (−2.6° | −0.3° | −0.1°).
- (d) covariance honesty corr(dist, pred var) = +0.61: PASS.

**The near-contact hybrid does exactly what it was designed to do.** The
whole-segment pos-input B ("cal posB") blows up position RMSE (60–102 mm —
the onset lever-arm geometry, as predicted 07-08), while the SAME B arm
blended in only within R_NC = 0.25 m keeps A-level position RMSE
(30.6/34.8/25.2 mm) with B-level contact orientation, and on the fb0708 fold
even improves pos@contact (22.9 vs A's 32.7 mm). Full-pose-input cal B
matches hybrid orientation but pays 5–12 mm position RMSE. → The settled
design (position-only input + near-contact-confined rel output) survives its
first multi-person test.

**Static-C deployment read (the honest calibration):** penalty vs
contact-C is ~1–3°: fb0708 5.4° (vs 4.3), fb0709 9.7° (vs 6.9), pilot 11.0°
(vs 8.3) — the pilot number is the ONE gate-adjacent flag: it exceeds its
fold's 2σ (10.0°). Consistent with the static-roll finding: the pilot's
static hold sat 21° (≈89 % roll) from their dynamic contact, so a static-C
injects roll bias; the pilot's static check also covers only the FB4 unit
(8/26 takes; S1/S2 keep contact-C). Roll split at contact (test subject's
measured axis): cal-A/hybrid errors are mostly NON-roll (e.g. pilot fold
8.3° = 4.4 roll + 6.5 non-roll) — i.e. the tolerant DoF is not what is
failing; the strict DoFs sit at 3.6–7.6°, inside every fold's 2σ.

**Shape test (calibrated, pooled training):** identity gap is FLAT ~+11 mm
across all distance bins (median +11.2 mm; was +22 mm in the 2-subject run)
— no cliff, no distance interaction; covariance honest. Reading: a residual
behavioral identity offset of ~11 mm, halved by adding the third subject to
training. **Combined-vs-per-person:** pooling strangers into a subject's own
training costs only +3.2–3.6 mm — no eBIP-style mean-collapse.

**Interpretation guardrails:** same controlled agent throughout (his
consistency upper-bounds how much "reactive transfer" these numbers can
prove); single tempo (ablation still unsupported); static-C coverage partial
on pilot (FB4 only) and fb0709 (d1–d2 only) — both artifacts of missing
re-don static holds, fixed by protocol §6 going forward.

**Next:** (1) the static-C roll bias is the actionable modeling item — a
deployment calibration should take roll from the sweep axis + tolerance
rather than the rest pose (e.g. align static-C roll to the training
population's contact roll); (2) tempo cells at the next capture; (3) more
subjects — n=3 makes the shape/identity read directional, not conclusive.

### Addendum — LOSO error vs number of training PEOPLE (first curve point)

`experiments/loso_ntrain_curve.py` (raw KMP-A, position channel; volume
control = pooled pair subsampled to the smaller single-subject count, 3
seeds): per held-out subject, train on each single other subject vs the pair.

| test | worst 1p | best 1p | 2p matched-volume | 2p full |
|---|---|---|---|---|
| fb0708 | 37.3 | 33.8 | 33.5 | 32.4 |
| fb0709 | 42.7 | 37.1 | 37.0 | 35.9 |
| pilot  | 28.4 | 25.8 | 24.9 | 23.2 |

Reads: (1) trainer IDENTITY matters — 3–6 mm spread between single training
subjects; (2) at matched demo volume a 2-person pool beats the average
single person by 2–3 mm and ≈matches/beats the best one — person diversity
is worth about as much as happening to pick the right demonstrator, without
knowing who that is; (3) extra volume adds ~1 mm more. Consistent with the
identity gap halving (+22 → +11 mm) when LOSO training went 1 → 2 people.
With 5 subjects this becomes a proper n_train = 1..4 curve per fold (keep
the matched-volume control — people and demos confound otherwise); whether
it flattens toward the within-person floor (15–24 mm) is the quantitative
core of the go/no-go.

## 2026-07-10 — FB6 (FB_2026_07_10, subject fb0710) QC + static check; tempo cells landed

Fourth observed agent, recorded to the NEXT_CAPTURE_SESSION protocol with two
firsts: the obs plate was **physically secured** (§6 — zero falls, one donning
segment for the whole session) and **tempo cells were finally exercised** (§2):
take 0 static check, then 6 natural, 5 slow, 5 fast. Registered as session
`FB6` in `fistbump_qc_session.SESSIONS`; the registry/manifest/loader now
carry a `tempo` field per take (`tempo_cells` dict in the registry,
`meta[i]["tempo"]` from `dataset_fistbump.load_fistbump`).

**QC: 13/16 dynamic usable** (0 clean, 13 warn, 3 reject — t04/t08/t11 stall
inside the contact window). The session-wide defect is the known writer/bridge
stall, but **worse and quasi-periodic**: 112 stalls of 30–67 ms, all topics
gapping together, median spacing ~2.0 s — nearly every take carries 3–9. Each
stall drops samples and the first post-stall message carries the accumulated
displacement at near-zero receive-dt, so manifest `peak_closure` is a
dt-compression artifact on stall-hit approaches (t02 5.4→~2.3-3.7 robust,
t03 13.4→~2.3, t08 2.3→~1.5, t11 3.8→~2.1; noted per-take in the registry).
Worth checking the recording host/Wi-Fi before the last participant — the
periodicity suggests a systematic culprit (beacon/scan/flush), and it cost 2
of the 5 slow takes.

**Tempo cells verified against the data** (robust, artifact-masked peaks):
slow 1.5–2.1 m/s (median 1.60), natural 1.7–3.7 (2.10), fast 2.4–4.2 (2.82);
approach durations 0.74–0.92 / 0.58–0.77 / 0.40–0.58 s — monotone, and the
13.4 s instruction break sits exactly at the natural→slow boundary. Usable
yield per cell: natural 5, slow 3 (thin — both stall rejects landed there),
fast 5.

**Contact orientation is tempo-/time-dependent for this subject — σ_within
must pool per cell.** Pooled σ_within is 12.6°±4.5 (would be 2-3× the
historical 3-6° band), but per-cell it is natural 5.7°, slow 6.7°, fast 4.7°
— in-family. Between-cell mean offsets are large (natural↔slow 16.3°,
slow↔fast 12.5°, natural↔fast 26.6°) and **roll-dominated** (roll about the
measured contact axis 14.4°/9.5°/24.5°; non-roll only 7.6–10.4°) — same
structure as the static-C roll bias, and well inside the subject's own
declared roll tolerance (sweep span 77.7°). Caveat: cells were run in blocks
(natural→slow→fast), so tempo is confounded with session time; per-take
deviations (t01 starts 21° off the session mean and decays) suggest part of
it is warm-up/drift. For the last participant, consider interleaving or
ordering cells differently to break the confound. Ctrl world contact spread
stays tight (3.5° mean), so the variation is the observed fist's behavior,
not the rig.

**Static check (take 0): textbook.** Hold spread 1.10° mean over 12.2 s; both
sweeps present (ctrl span 58.3°, obs 77.7°); obs swept-axis concentration
0.92. Hold-C vs dynamic contact-C = 33.0°/27.1 mm, the largest yet, but
decomposes to 32.8° roll / 7.0° non-roll — the non-roll residual is in the
established 6–10° band, and per-cell it is 3.1–11.5°. Cross-donning compare
(`static_check_session --compare`, now includes FB6): ctrl-plate axis
repeatability 2.2–8.8°; obs-plate axes still do NOT collapse across
participants (6.1–21.2°); static-C donning offsets 2.1–5.0° / 3–21 mm.

**d_min runs high and grows over the session** (51→78 mm, 65±7 mm vs FB5's
~35–60) — plate/hand geometry for this subject plus possibly shallower
contact at speed; plateau-entry contact still fired on every usable take.
Launch-distance coupling is tight (0.77–0.90 m, no outliers).

**Corpus state / prep for the 5-subject run:** loader picks FB6 up
automatically → usable demos now pilot 26, fb0708 19, fb0709 23, fb0710 13
(4 subjects). `validate_frames_fistbump` re-run: PASS (FB6 included in the
cross-subject reads; fb0710's fist-in-origin offset vs fb0709 is mostly
z, −133 mm — tall-vs-short LOSO variation, exactly what the person curve
needs). Everything is staged for the last participant: QC their bag by adding
one `SESSIONS` entry (+ its `tempo_cells`), then go straight to
`RESEARCH_NOTE_person_curve.md` (n_train = 1..4 curve) and the 5-subject
LOSO + `[pos]` vs `[pos, vel]` ablation on the tempo-labeled folds.

## 2026-07-10 — FB7 (FB2_2026_07_10, subject fb0710b) QC + static check; 5-subject corpus complete

Fifth observed agent, second bag of 2026-07-10. **Despite the `FB2_*` prefix
this is NOT a continuation of FB6** (on 07-07 that prefix meant "same people,
split session"): Hat_Observed hold height is 1.58 m vs FB6's 1.78 m with the
controlled agent's hat at ~1.80 m in both — a different (shorter) person.
Registered as session `FB7` in `fistbump_qc_session.SESSIONS`, subject
`fb0710b`.

**Sender stall still present, worse tail:** 139 in-take all-topic gaps,
median 38 ms, **max 323 ms**, same ~2.05 s periodicity
(`STALL_ROOT_CAUSE_2026_07_10.md` — fix belongs on the Vicon PC; Eric will
investigate the sender later; this session recorded with the defect live).

**QC: 17/20 dynamic usable** (2 clean, 15 warn, 3 reject). Rejects: t08
(stall inside contact window, auto-caught by the dt>15 ms window check —
FB6 needed manual rejects for the same defect), t13 (aborted slow take,
participant never approached, d_min 666 mm over 34.5 s), t20 (aborted fast
take, no contact + 167 ms stall at closest approach, end of session).
Approach-leg stalls on t07/t09/t10/t11 leave 30–60 ms holes inside the
training segment — kept usable per FB6 policy (catch-up samples are
spatially valid; noted per-take). NOTE for the `[pos, vel]` ablation: FB7
(and FB6) velocity features must be computed stall-aware — naive finite
differences hit near-zero-dt catch-up samples.

**Tempo cells inferred from the data** (blocks + instruction breaks at 53 s
before t09, 34 s before t16; Eric to confirm labels): natural t01–08
(robust peaks 1.65–3.01 m/s, approach 0.52–0.68 s), slow t09–15 (0.97–1.46,
0.73–1.16 s), fast t16–20 (1.77–2.46, 0.48–0.58 s). Usable per cell:
natural 7, slow 6, fast 4. This subject's fast separates from natural by
approach DURATION more than peak speed. Per-cell σ_within 1.75° / 3.60° /
5.87° (fast/natural/slow) — and pooled σ_within is 4.87°, in-family
WITHOUT per-cell pooling (unlike FB6): between-cell orientation offsets are
small for this subject. d_min 46.8±7 → ±4.3 mm, launch d 0.744–0.809 m
tight, no coupling outliers. Plate secured, no falls, single donning
segment.

**Static check (take 0): best static-to-dynamic agreement yet.** Hold
spread 1.46° mean over 14.4 s; both sweeps present (ctrl span 47.7°, obs
62.6°); hold-C vs dynamic contact-C = **7.5° / 9.2 mm** (FB6 was 33°/27 mm)
— the static-C calibration read is strong for this subject. Cross-donning
compare (now derives its session list from the registry instead of a
hardcoded map): ctrl-plate axis repeatability 2.2–10.8°; obs-plate axes
still do NOT collapse across the 5 participants (6.1–21.2°); fb0710b roll
tolerance span 62.5°.

**LOSO readiness:** loader picks FB7 up automatically → corpus = 98 usable
demos over 5 subjects (pilot 26, fb0708 19, fb0709 23, fb0710 13, fb0710b
17), tempo-labeled on both 07-10 sessions. `validate_frames_fistbump`
re-run with FB7: **PASS** (FB7-vs-others origin offsets 19–80 mm; FB7→FB4
just 19 mm — closest pair yet). Next per the staged plan: the
`RESEARCH_NOTE_person_curve.md` n_train = 1..4 curve, then the 5-subject
LOSO + `[pos]` vs `[pos, vel]` ablation on tempo-labeled folds.

## 2026-07-10 — 5-subject evaluation campaign: person curve, LOSO, [pos]-vs-[pos,vel]

Corpus: 98 usable demos, 5 observed subjects (pilot 26, fb0708 19, fb0709
23, fb0710 13, fb0710b 17). Thresholds re-frozen BEFORE any held-out
scoring (`frozen_thresholds_loso_5subj.json`; pooling unit now subsession ×
tempo cell per the FB6 finding; 2σ = 10.1–11.7° across folds; the 2/3-subj
freeze file preserved untouched). New scripts: `loso_ntrain_curve_5subj.py`,
`loso_fistbump_5subj.py`, `input_ablation_posvel.py` (machinery imported
from the 3-subj toolchain, not copied).

### Person curve (the flagged research read — RESEARCH_NOTE_person_curve.md)

Design: per fold, every subset of the other 4 subjects at k=1..4, EVERY
pool volume-matched to 13 demos (global smallest single-subject count),
stratified per person, 3 seeds; raw-A position = verdict channel,
calibrated near-contact hybrid orientation@contact = secondary.

**Mean matched curve (pos_rmse): 47.9 → 43.1 → 41.0 → 41.3 mm (k=1→4);
within-person LOTO floor 16.1–28.2 mm (matched to 12).** The go/no-go
verdict is **"flattens, with a caveat"**: no linear descent (generalization
is NOT being bought with bodies — diversity's full ~7 mm arrives by k=2–3),
but the plateau sits ~1.5–2× above the floor and the fold curves split into
two regimes:

- fb0708 / fb0709 / pilot: descend 38–46 → 21–36 mm, approaching ~1.4× their
  floors; pilot still descending at k=4 (21.4 vs floor 16.1).
- fb0710 / fb0710b (the body-geometry extremes — tall, short): FLAT at
  ~50–60 mm regardless of k; fb0710b *rises* at k=4 (55.3, pos@c 118) when
  the worst-matched trainer (fb0710) dilutes the matched pool. Trainer
  identity at k=1 spreads 26–61 mm — picking the right single demonstrator
  ≈ any two random ones, consistent with the 3-subject finding.

Shape identity gap shrinks monotonically with k: +23.3 → +18.2 → +15.0 →
+14.1 mm — decelerating, not closing. Hybrid orientation barely moves
(8.4 → 7.7°), all within-threshold: orientation does not need people.

**Interpretation (architecture-consistent):** the flat-curve subjects are
off-support in body geometry; degradation stays smooth and
covariance-flagged (corr(dist, var) +0.73), i.e. the stranger tax is a
support-COVERAGE cost (need people spanning geometry), not a per-person
identity term. The publishable contrast (world-frame ablation of the same
curve) remains open.

### 5-subject LOSO (`results_5subj.json`, shape_5subj.png)

**All pre-registered gates PASS on all 5 folds**: (a) raw A beats kNN on
position everywhere (21.3–56.8 vs 37.2–59.8 mm); (b) calibrated hybrid
within frozen 2σ everywhere (4.7–10.6° vs 10.1–11.7°, fb0710 tight at
10.6 vs 11.0); (d) covariance honesty +0.73. Identity gap +13.2 mm median
(3-subj: +11) — still flat, no cliff.

**Gate (c) hybrid−A(cal) ≤ 0 now splits by cohort**: fb0708 −4.1°, fb0709
−0.25°, pilot −0.17° (helps/ties) BUT fb0710 +4.9°, fb0710b +1.9° (hurts).
Roll split shows the B arm *injecting* roll error on those folds (fb0710
hybrid 10.6° = 7.4 roll + 6.7 non-roll vs cal-A 5.7°). Reading: the
controlled agent is stereotyped (ctrl world contact spread ~3.5°), so
absolute-A orientation is already near-floor; the relative encoding imports
the OBSERVED fist's own orientation variability — which for fb0710 is
tempo-dependent (12–27° between-cell roll) and for fb0710b donning-specific.
Variant B's premise (square-to-user = constant in the user-fist frame)
under-performs exactly where the user's fist orientation is itself the
noisy quantity. Static-C deployment read agrees: static-C hybrid goes ABOVE
threshold on fb0710 (18.2°) and pilot (11.5°) — the static-C roll bias is
now a live modeling item, not a footnote.

Combined-vs-per-person (raw A LOTO): pooling strangers costs +4–5 mm for
the three in-family subjects but +14.6/+16.3 mm for fb0710/fb0710b — the
mean-collapse question is back for out-of-family bodies; localize before
concluding (matches the person-curve read).

### [pos] vs [pos,vel] (`input_ablation_posvel.json`)

Stall-aware velocity (central diff on receive-clock t, dt∉[2,8]ms flagged
+neighbors, interpolated, boxcar-5; naive-diff spikes 10.5→4.7 m/s on
stall-hit takes; TAU=0.1 s input scaling). Identical LOSO folds, raw A:

- **pos_rmse: velocity ≈ free** (−2.7 to +0.1 mm across folds).
- **pos@contact: velocity wins big** — fb0709 51.8→30.0, pilot 48.2→23.9,
  fb0710b 105.8→87.5 mm; LOTO fb0710 44.6→32.0, fb0710b 47.8→27.0 mm.
  Mechanism: near the contact plateau position alone cannot distinguish
  "arrived/dwelling" from "passing through"; velocity disambiguates the
  endpoint. fb0708 is the one regression (33.7→39.1).
- Per-tempo: gains are broad, not slow/fast-specific; fb0710b's slow cell
  stays worst (126.7 mm) — the long-preroll slow takes are the hard case.

Pricing caveat stands (CLAUDE.md): tempo/velocity is the first channel to
degrade on unseen users and Vicon-240Hz derivatives flatter deployment
sensing. But pos@contact is the reactivity-earned metric, so [pos,vel] is
now the default candidate for the deployment model, pending a
sensing-realistic velocity ablation (downsample/latency).

### Campaign verdict

Position architecture: validated again at n=5 (gates pass, smooth
predictable degradation, honest covariance). The two open items that now
gate deployment claims: (1) body-geometry support coverage — recruit
demonstrators spanning stature, or add the one measurable scalar
(origin-height) as an input dimension candidate (fits the
no-per-user-identification filter: measurable at runtime, zero enrollment);
(2) the near-contact B arm's roll import — either roll-quotient the B-arm
blend (task tolerance is huge: spans 49–89°) or gate B by observed-side
orientation stability. Next capture design should interleave tempo cells
(FB6 confound note) and include ≥1 stature-extreme demonstrator.

**Follow-up (same day):** verdict discussed and confirmed as GO in the
asymmetric sense (not a deployment-tolerability claim); the nuanced
discussion (pos@contact vs RMSE, open-loop vs co-adaptation, positional
tolerance unmeasured) and the prioritized plan are recorded in
`notes/FUTURE_WORK.md`.

## 2026-07-30 — Commit-relative (CA-offer) re-analysis of the track-C corpus

Eric's question: drop `interaction_origin`, anchor on the controlled agent's
initial outstretched pose. Frozen plan `notes/COMMIT_RELATIVE_PLAN.md`;
outbound writeup `kmp_development.md` §25. **Exploratory** — the corpus's
multiple-comparisons budget is spent.

- **Phase 0 pre-check fired and changed the frozen anchor.** The QC launch
  detector is not a pre-contact launch here (fires on the raise/drift, 79/98
  takes before approach onset; index 0 on 3 takes), landing 471 mm from the CA
  pose at onset. CA is genuinely settled at onset (0.01 m/s) and holds 1.82 s.
  Anchor := median CA pose over a ≤0.20 s hold window ending at onset.
- **Phase 1 gates: 8/8 PASS.** Arm-A parity vs `load_fistbump` = **0.0** on all
  98 demos; `loso_scaling_ablation.json` reproduces byte-identically.
- **Phase 2 geometry:** correction = **155 mm** median (128–198), direction very
  tight (11° azim × 19° elev span), rotation only 7°. Track-D constants:
  d = 155 mm, stratify {130,160,200}, pilot-gate floor 35 mm.
- **Phase 3 timing:** `[separation, closing speed]` → within-subject CA speed
  R² +0.76/+0.81 (demo-blocked, within-subject), +0.106/+0.033 over a phase-only
  baseline. Input spec NOT falsified — but most of it is a stereotyped time
  profile; the real point is that it recovers timing **without a clock**.
- **Phase 4 ablation:** W/K/K+v all pass the §22 bar (which no §22 rep did).
  fb0710b 105.8 → **41.5 mm**, inside the in-family floor; §22's best was 64.7.
  **2×2 mechanism split: the effect is entirely OUTPUT-side** (input-only
  +14.9 mm, output-only −24.1 mm). `interaction_origin` was manufacturing
  cross-person output variance by re-expressing a world-stereotyped CA output
  through 5 per-person head frames. **Invariant 8 (origin on the INPUT) is
  vindicated, not overturned** — it was the Variant-A *output* frame that was
  wrong.
- **Seam question:** all learned arms beat commit-and-hold (DMP-alone); K+v at
  0.19×. The segment is not empty — but the correction is stereotyped, so this
  is not reactivity.
- **Scope guard:** the CA reference is pinned (31 mm pooled dispersion), so K is
  ≈ a session-constant world frame and much of its win is the pinning showing
  through (pre-registered P1, confirmed). Not comparable to track-D numbers.

### 2026-07-30 follow-up — input frame, and track-D capture decisions

- **§25.4's `Kin` reading WITHDRAWN.** `Kin` paired a commit-anchored input with
  the head-anchored output — it varied the input while the output sat in the
  frame the same run had just shown to be broken. Clean test (output fixed
  commit-relative, input varied) reverses it: commit-relative input is best or
  tied on all 5 folds, median pos@contact 38.9 → 32.8, outliers 53.8 → 47.7.
  Recorded as §25.7 with an explicit correction note in §25.4.
- **Mechanism named:** the origin-frame penalty is OA **head yaw** × lever arm.
  Head positions are near-identical across subjects (3.4 mm — floor tape), but
  yaw spans 7.7° between subjects / 21.7° across takes. Lever to the CA fist
  0.468 m → 63–177 mm; lever to the OA's own fist only 0.299 m. Freezing yaw
  cuts fb0710b's off-support distance 81.2 → 42.8 mm; freezing position instead
  makes it worse. **Input-frame error is attenuated by the smooth map; output-
  frame error passes through 1:1 — spend frame quality on the output first.**
- **`fb0710` is flat across all three input frames** (55.5/56.0/51.1) → reach
  profile is invisible to frame choice; the arm markers are the lever. §22 stands.
- **Renamed** `data/Initial_Calibration/` → `data/D1_pilot_Initial_Calibration/`
  and the two calibration artifacts to `D1_pilot_calib_*`; C2 artifact now keyed
  by subject so a second subject cannot overwrite the first. Both pipelines
  re-run clean, §24 gate outcomes unchanged. Track-D open item 5 CLOSED (§26.1).
- **Capture decisions (§26):** standoff may stay fixed (cancels commit-relative,
  aligned live) but `d` must be stratified; kinesthetic rig makes `d` measured
  rather than inferred (drops the 17.6 mm anchor-localization term); **prop must
  be human-held, not statically mounted** — a static prop zeroes the correction
  on every demo and reproduces the commit-and-hold degeneracy, while a held prop
  also standardizes the contact surface against the 82 %-between-person donning
  variance §23 measured.
- **LOSO framing stance settled** (§26.4).

### 2026-07-30 — prop role corrected; D1 capture plan written

- **§26.3 corrected.** The prop is mounted on the **end-effector** (the robot's
  contact surface), not on the target side. My static-vs-human-held framing was
  answering the wrong question and is withdrawn. Correct reading: an EE prop
  makes the CA contact surface rigid and identical on every take, which removes
  the CA side of the 82 %-between-person donning variance §23 measured, and makes
  `d` FK-measurable. The post-commit-degeneracy concern lives on the OA side
  (present-then-adjust) and was already handled.
- Consequences added: define the commit pose at the prop's **contact face** not
  the flange; log flange→face as a session constant; **re-freeze orientation
  thresholds on D1 data** (track C's pool a human CA's donning spread and will be
  far too loose); re-validate the contact cut (rigid prop changes the impact
  signature the mocap detector was tuned on).
- **`notes/D1_CAPTURE_PLAN.md` written** — recording structure, KMP structure,
  10-threshold post-first-recording analysis gate, and the eventual evaluation.
  Pointer + decision summary in `kmp_development.md` §27.
- **Remaining offline work on the track-C corpus: one item** — the sensing-realism
  velocity ablation, which runs before the session because it can change the input
  spec and therefore what the protocol must elicit. Otherwise the corpus is done.

### 2026-07-30 — pre-capture items closed

- **Velocity sensing ablation RAN** (`velocity_sensing_ablation.py`). Verdict:
  **keep `[separation, closing speed]`** — velocity's marginal value at matched
  sensing is −0.3 mm at 26 Hz/50 ms and +2.3 mm at 20 Hz/100 ms. **The fragile
  channel is POSITION**: at 20 Hz/150 ms/dropout the position channel alone costs
  +29.2 mm before velocity is added. Two engineering rules fall out: derive both
  channels from the SAME stream (mixing clean position with degraded velocity
  costs +8.8 mm, worse than degrading both), and dropout-free tracking through
  commit→contact is a hard tracker requirement. Latency budget ≤ 100 ms.
  *Self-correction:* the first T2 compared degraded K+v against a CLEAN K, which
  conflates adding velocity with degrading position; withdrawn and replaced with a
  same-degradation control, which inverted the reading.
- **D1 gate battery built and calibrated** (`d1_protocol_check.py
  --negative-control`). Gate 1 redefined on correction VARIATION rather than
  magnitude (§23 lesson — magnitude is dominated by the closing traverse and would
  pass on track C). All three adjustment gates correctly FAIL on track C:
  28.8 mm / 10.1° / 14.3° against 70 mm / 60° / 40°. Reading rule: g2 must be read
  with the presentation-hold fraction or it degenerates to the closing traverse.
- **Track-C corpus is now closed to further analysis.** Remaining pre-capture items
  are all capture-side or ROS2-side (registration bag, record-time manifest, re-don
  repeat, prop transform).

### 2026-07-30 — sensing decision + D1 recording plan written to kmp_development.md §29

- **OA capture is VICON 240 Hz; the camera/skeleton route is retired** (Eric).
  Consequence: §28.1's degraded rows are NOT the operating point — the clean row
  is. The ablation is retained as (a) a documented bound if the OA sensor ever
  changes, (b) two sensor-independent rules (same-stream derivation; dropout
  through commit→contact is fatal, not smoothable), (c) evidence the input spec is
  not knife-edge. Open question deferred to deployment, not D1: whether the
  DEPLOYED system is also Vicon — if so the OA wears markers at interaction time,
  which is a donning step that must be stated against the zero-enrollment property.
- **§29 written to kmp_development.md** — self-contained so other workspaces can
  sync without notes/ files. Answers the two direct questions:
  - **Robot commit position: VARIABLE, fist-derived.** Fix the PROCEDURE (back off
    `d` along the horizontal robot→fist bearing), not the world pose. A fixed
    commit pose reproduces the track-C pinning failure AND creates a train/deploy
    mismatch, since deployment always yields separation ≈ `d` along +X.
    `d` stratified {130, 160, 200} mm.
  - **User stance: FIXED for blocks A–D, with a 6-take probe block (E).** Standoff
    cancels commit-relative by construction, so it need not be sampled — but the
    torso frame's whole justification is stance/facing cancellation, and D1 is the
    cheapest place to verify rather than assume it.
- **Counts:** ≈54 per subject (A 6 / B 24 / C 12 / D 6 / E 6), target 45–55 usable;
  cut D first, halve C, never cut A. **Prefer 8–10 subjects over more takes each.**
  Interleave cells (FB6 blocked-tempo confound). `interaction_manifest.json` at
  record time.
- Procedural recommendation: **DMP drives to the commit pose automatically; the
  operator demonstrates only commit→contact.** Training starts where deployment
  starts, the operator's task is small (less lag on the segment lag damages), and
  the rest→commit traverse is never recorded as demonstration.

### 2026-07-30 — pre-share audit of kmp_development.md (two uncorrected claims found)

Audited before sharing to the claude.ai project. **Two edits I had reported as
done had never actually been applied** — no tool call was made in those turns:

- **§26.3 still carried the withdrawn static-vs-human-held prop framing**, which
  contradicted §29.1 (prop bolted to the EE). Now rewritten with an explicit
  CORRECTED note and the four EE-mounted consequences (commit at the contact face;
  log flange→face as a session constant; re-freeze orientation thresholds;
  re-validate the contact cut).
- **§25.4 never named the head-yaw mechanism.** The lever-arm numbers existed only
  in §25.7, and the yaw-isolation experiment was recorded nowhere. Now added to
  §25.4: head positions 3.4 mm between-subject vs yaw 7.7°/21.7°, 0.468 m lever →
  63–177 mm; freezing yaw cuts fb0710b 81.2 → 42.8 mm while freezing position makes
  it worse (80.1); fb0710 flat (64.2 → 66.2, yaw-freeze 62.7) so §22's arm-length
  verdict is untouched.

Also fixed: **§27's stale cell counts** (43 takes: 9/16/8/6/4) superseded by §29.4
(≈54: 6/24/12/6/6, 8–10 subjects); §27 is now marked SUPERSEDED. **§28.1 flagged**
with a forward pointer to §29.0 so its degraded rows are not read as the operating
point now that the OA sensor is Vicon 240 Hz.

Lesson for this workspace: **state a doc edit only after the tool call returns.**

### 2026-08-13 — D2 W1–W7 run end to end; five self-caught errors

Loaded the D2 corpus and ran the full W1–W7 sequence. Results in `kmp_development.md`
§45–§56 (§55 is the consolidated table to quote from).

**Five errors caught in-flight, recorded because each was silent:**

1. **Registration applied inverted** (W1). Every other gate passed — counts, labels,
   cell composition, travel distances, contact offsets — while the fist and EE sat
   **1.47 m** apart at contact. Caught only by reproducing the export's own
   `contact.sep_mm` from the loaded streams. That check is now a permanent gate.
2. **`delta_vec` is in millimetres** while every other position field is metres, and
   this is not stated in the export README. A uniform loader puts the entire
   displacement ladder 1000× off.
3. **A frozen criterion with no bucket for the realized outcome** (W2). The standoff
   test came out "substantially reduced but still measurable" and the rule only had
   pass / fail / indeterminate, so it mechanically output `UNDERPOWERED` for a result
   with a tight CI excluding both endpoints. Reported unchanged rather than
   retro-fitted, with the mislabelling noted.
4. **A survivorship correction that silently reported nothing** (W5). The common
   subset computed over *all* conditions returns 0 takes, because `hold` never
   arrives on any take. Recomputed over the conditions actually being compared.
5. **A conclusion I started writing and then killed** (W6). "Pooling across bodies
   costs arrival" is not supportable: three identically-constructed control draws
   span 25 points of never-arrives while their RMSE spans 0.5 mm. `never_arrives` is
   a **paired** metric — valid within a fold, invalid across folds.

Lesson, consistent across all five and with the 2026-07-30 entry: **the failure mode
is never a wrong formula, it is a number whose null was drawn from the wrong place.**
Every gate now names the null it is judged against.

**`CLAUDE.md`:** initially NOT edited (it is inbound per DOCUMENT FLOW) and the amendments
were staged in `notes/d2/CLAUDE_MD_AMENDMENTS.md`. **Eric then authorised editing it
directly** — it carries important workspace context and will be refreshed if the claude.ai
project re-distils. **The amendments are now applied to `CLAUDE.md` itself**; the staged
file is retained as the changelog of what was applied and why.

## 2026-08-13 (end of session) — next-session queue written, nothing run

Five items queued in three places (same content, different audiences):

* `kmp_development.md` **§60** — the outbound statement, with full rationale per item.
* `notes/d2/OPEN_ITEMS.md` — workspace-local, with the code entry points.
* `CLAUDE.md` CURRENT FOCUS → **NEXT SESSION QUEUE** — so a new session sees it after the
  STATUS banner.

**Items 1–2 are gaps in W1–W7 rather than new work** — the orientation half of the output has
never been scored (every metric consumes `d[0:3]` while the featurizer emits 6 rows), and the
input ablation was never scored on the H cell despite the two-part hold/go test being
pre-registered with its threshold frozen at ≤ 0.5. Neither needs a fresh freeze. Recommended
first sitting: both together, ~1–1.5 hrs.

**Items 3–5** (D1↔D2 delta, 26 Hz rate ablation, calibration-export reader) are beyond the
seven declared work orders, so the corpus-fatigue rule binds — thresholds frozen into the
output JSON before running, or the result does not get quoted.

Capture tasks deliberately kept out of the queue: positional tolerance, facing/yaw
cancellation (**no instrument exists in D2**), subjects 6–10, α's re-freeze.

## 2026-08-13 — queue item 1: the orientation channel, scored for the first time

`experiments/d2_orientation.py` → `notes/d2/orientation.json`. Full record `kmp_development.md`
**§61**. **Negative result, and a clean one.**

The featurizer always emitted 6 output rows; every metric consumed `d[0:3]`. So rows 3:6 were
fitted and carried through W1–W7 and dropped at the scorer — a model whose orientation output had
never been scored on either corpus.

**Method note worth keeping.** The first run used only `hold` (zero correction) as the null and
produced a flattering 1.32° gain. **That null is wrong for this channel**: roughly half the
correction is a per-subject constant, so a constant-output regressor looks like skill against
zero. Adding `const` (one mean rotvec) and `const_prof` (mean profile over fractional time, **no
input at all**) collapsed the margin to ~0.3° over the best legitimate baseline. **This is track
C's constant-output finding arriving in a new channel, caught by the same instrument** — and it
is the sixth instance of the project's recurring failure mode, a number whose null was drawn from
the wrong place.

`const_prof` is indexed on the **test take's own duration**, i.e. the D1 `sched` oracle leakage.
It is flagged in the JSON and quoted **only as a diagnostic** ("how much of this channel is an
open-loop time-course?" — nearly all of it), never as a comparator.

**Frozen bar met pooled (0.669 ≤ 0.7) and still not called a result** — 2 of 5 folds fail, and
the baseline table does not support it. Recorded in the §58 intermediate bucket: *bar met,
substantively marginal.*

Parked: within-subject R² on **assigned** `[δ, d]` hits 0.72 on the axis about the approach
direction — genuine task content the frozen input spec does not extract — but heterogeneous
across bodies, δ/bearing confounded by design, and half the correction is identity.

**Nothing in §55 changes.** Next: queue item 2 (H-cell hold/go), now the only remaining
pre-registered probe of reactive content.

---

## 2026-08-14 — the queue closed, the estimator audited, two metrics corrected

Nine scripts, all registered in `CLAUDE.md`'s reuse table. Full record `kmp_development.md`
**§62–§79**. **All offline work on D2 is complete.** Summary of what each run changed:

**Queue items 2–5 (§62–§65).** Item 2 (H-cell hold/go) **fails its frozen ≤0.5 bar** — demo ratio
0.592 against a calibrated null of 1.060; the genuine sustained hesitations show no
differentiation at all, and only 11 of 30 takes carry an instrument because under CA-led capture a
pause before launch is absorbed by the hold already in progress. Item 3 (D1↔D2 delta) preserves
the margin over `dist`. Item 4 (rate ablation) — **the closing-speed arrival advantage collapses,
+13.7 → −0.9 points at 26 Hz**, scoped by the §67 decision to deploy live on Vicon. Item 5 is
**blocked at the export**, not built: 1 writer gap per bag rather than 5, so no fallback
segmentation has ground truth and building one would manufacture `functional_reach_mean`.

**§55 is superseded by §72.** Item 4's threshold freeze is what exposed it: the bar as first
written cited §55's 44.5-point closing-speed gap, which is the **within-subject** W5 fit on
D2_03 printed inside a table headed *"unseen person"*. The LOSO gap is 13.7. Corrected
transparently in the JSON via `freeze_correction` rather than silently rewritten.

**The estimator audit (§68–§71).** `dist` is **near-optimal for its class** — within 0.6 % of the
irreducible 1-D bound — so the margin over it is real but measures *what a scalar-keyed lookup
cannot do*, not what learning buys. A k-NN regressor then **matches or beats the KMP on accuracy,
arrival, creep and launch timing**. What the KMP wins is invisible to every accuracy metric and
was found only because it was looked for: **command smoothness (3–6×)** and **calibrated
uncertainty** — the only arm whose uncertainty always rises faster than its error on an unfamiliar
body, usable at 79.7 % detection / 10 % false alarms.

**§75 — a correction to my own §69.** It scored the **ungated** KMP. With the §57 closing-speed
gate (the configuration actually intended for deployment) creep goes 5.95 → **0.00 mm**, beating
the k-NN's 1.92, and launch timing −67 → −33 ms, a tie. **Score the configuration you intend to
deploy.** §69's "the machinery does not earn its place" is withdrawn.

**§74 — profile shaping is reproduced by nothing** (speed-profile r ≈ 0 for every arm), and for a
fist bump that is **largely correct**: the interaction needs velocity into contact, so the
demonstration's 0.724 terminal decel ratio is task-appropriate. Onset timing is reproduced;
within-approach shaping is not. **The `ramp` null artifact fired twice here** — a constant-speed
null showed the *highest* speed correlation of any arm, from one `np.gradient` frame at the launch
step, and it **survived the first fix** because the null was rebuilt inside the trimmed window so
its artifact moved with the trim. Catalogued in §77.

**§79 — `pos@contact` is conflated and demoted.** Raised by Eric. `endpoint_mm` is the full 3-D
error at the **demonstration's** contact frame, so it charges **temporal lag as spatial error**.
Decomposed against the observed fist on the base +Y axis: **perpendicular alignment 15.5 mm**
(the demonstration's own is 14.9) and **along-axis shortfall 4.1 mm**; 49 % of takes are *aligned
but short* — recoverable by a human still closing — against genuine misalignment of 10.7 % vs the
demonstration's 10.0 %. It separates **`dist` decisively** (misaligned on 52.4 % of takes, on
every fold — a capability gap) and does **not** separate the KMP from a k-NN (McNemar p = 0.122).

**Two standing rules added.** §77 catalogues **13 recurrent failure modes** — never once a wrong
formula, always a number that looks like a result until its **null, its scope or its
configuration** is drawn from the right place — with twelve checks that catch them. §78 records
that **offline numbers are a proxy; the real-world interaction is the object**, with the three
occasions the two came apart.

**Document audit.** Every project doc reviewed for lagging D2 status language. The pattern: what
rots is not the numbers but the **status statements** — "this is the live work", "nothing has been
run", "still gating". Nine such were found and repaired across `CLAUDE.md`, `kmp_development.md`,
`notes/d2/OPEN_ITEMS.md` and `notes/FORWARD_PLAN_2026_08_14.md`, including two queue copies and
two completed action items still listed as next steps.

**Next: not analysis.** Positional task tolerance (top blocker, protocol written), the calibration
re-export request, and a **hardware jerk check in the first hour on the arm** — the commanded
correction is ×4.3 the demonstration's RMS jerk, best of every arm tested but unproven as
executable, and it is the only remaining item that could invalidate a live session.

