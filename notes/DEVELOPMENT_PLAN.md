# KMP Falsification — Short-Term Development Plan

Derived from `CLAUDE.md` (the governing short-term plan) + the eBIP
`KNOWLEDGE_TRANSFER.md` in `intprim_py3/dev/Handover/`. This file turns that into a
runnable, staged sequence with concrete symbols/files. **Days, not months. Offline only.**

The one question: **does a reactive, receiver-hand-relative KMP close the cross-user
ORIENTATION gap on the unseen participant (BH2)?** The decision number is **delta B−A on the
orientation metric** (CLAUDE.md invariant #3).

---

## Confirmed reuse surface (don't rebuild these)

| Need | Reuse | Location |
|---|---|---|
| Reframed 12D demos (input frame = `interaction_origin`) | `build_trajectories(["BH1_2026_06_12"])` / `["BH2_2026_06_12"]` → list of `(12,T)` arrays `[Baton pos+rotvec \| Receiver_Hand pos+rotvec]` | `intprim_py3/dev/Handover/vicon_handover_loo.py:142` |
| Rotation reduction (rotvec, single reach, no π wrap) | `rotation_dim_reduction_continuous` | `intprim_py3/dev/util/pose_helper.py` |
| Metric definitions / comparability target | error defs inside `evaluate_6d_metrics`; eBIP BH1 LOO ≈ 21.9 mm pos | `intprim_py3/dev/util/visualize.py:451` |
| KMP algorithm spec to port | `kmp_estimateMatrix_mean.m`, `kmp_pred_mean.m`, `*_mean_var.m`, GMM/GMR | `robInfLib-matlab/fcts/` |
| Port-validation oracle (letter-G) | `demo_KMP01.m`; runnable via octave-jupyter notebook | `robInfLib-matlab/` |

Data is read by `build_trajectories` relative to its own location in `intprim_py3`; nothing is
duplicated here. `data/` holds only pointers/symlinks.

---

## Stage 0 — Port & validate the KMP core (trust before use)

Goal: a Python KMP core whose output matches Huang's reference, so later numbers are the
method's, not a port bug.

1. `kmp/kernel.py` — Gaussian kernel `k(s_i, s_j) = exp(-kh·||s_i−s_j||²)` over a **generic
   input `s`** (NOT time, NOT the velocity-derivative `kernel_extend`). Output-dim block =
   `k · I_O`.
2. `kmp/gmm_gmr.py` — port `init_GMM_timeBased`, `EM_GMM`, `GMR` to produce the reference
   distribution `{(s_n, μ_n, Σ_n)}` the KMP conditions on. (For Stage 0 the input is time, to
   match the demo; the front-end is input-agnostic.)
3. `kmp/kmp.py` — eq.21 mean (`Kinv = inv(K + λΣ)`, `μ = k·Kinv·Y`) and eq.26 covariance.
   Port `kmp_insertPoint` for via-points (not needed for the experiment, but cheap parity).
4. **Validation gate:** reproduce `demo_KMP01.m`'s letter-G mean trajectory in Python; overlay
   vs the MATLAB/octave output. Record max per-point deviation in `notes/run_log.md`. Do not
   proceed to Stage 2 until this matches.

Deliverable: `experiments/validate_letter_g.py` + a saved overlay plot.

---

## Stage 0.5 — Grasp-invariant gate (NEW; run BEFORE building anything heavy)

Added 2026-06-24 after a data pre-check + the eBIP cross-person handoff note. The relative-frame
encoding (Variant B's whole premise) currently does the **opposite** of what's intended: it
scatters the two people's grasp (35° relative vs 12° absolute) because the receiver **wrist
orientation varies 30–45° across people — more than the baton (12°)**. The pose-dependence
(35.6° between onset and grasp) rules out a constant marker-convention bug; the variation is
genuine. See `run_log.md` 2026-06-24.

**RESOLVED 2026-06-24 (see run_log):** the gate questions were answered and the orientation
verdict is **UNIDENTIFIABLE on BH1/BH2** — `Receiver_Hand` is a dorsal-wrist marker with
inconsistent cross-user placement (wrong frame), and `compute_cutoff` ends on baton↔hand
*distance* settle, not a seated grasp. With n=2 users and no calibration pose, genuine grasp
difference cannot be separated from marker placement. → Variant B is **NOT falsified, just
untestable here.** The orientation verdict moves to the re-record (below).

**Therefore BH1/BH2 are now scoped to:** validate the KMP port + eval mechanics, confirm
position / reactive-framing behavior, and inform the re-record protocol. Do NOT lock the
orientation threshold on this data. (Still screen BH2's 58 unscreened demos before using it for
any position number — long tail T=810 suggests stalls.)

## Re-record protocol (the orientation verdict depends on this, not on KMP)

The thesis-critical experiment needs an observed-hand signal that actually represents the grasp
frame, consistently, across users. Specify before the next capture:

1. **Marker on the grasp frame, not the wrist.** Rigid cluster on the **dorsal metacarpals
   (back of hand)**, distal to the wrist joint, so it tracks the hand/grasp surface and excludes
   wrist flex/deviation noise. (Pronation is fine — the grasp surface pronates with the hand.)
2. **Cross-user frame consistency** — the observed hand orientation must mean the same
   anatomical thing across people. Achieve via EITHER (preferred) **hardware**: a repeatable-
   donning back-of-hand fixture (rigid plate / glove-mounted) so placement is consistent by
   design; OR **software**: a per-user calibration pose (flat hand palm-down on table, fingers on
   a marked line → `C_user = R_marker⁻¹∘R_anat`, applied to all frames). Pick one, not both.
   NOTE: this is NOT optional-because-KMP-is-adaptive. KMP adaptivity buys POSITION robustness
   (human closes the loop) but a per-user orientation-frame offset is off-support → kernel smooths
   but does not correct → the verdict metric (orientation) is corrupted. **Decide empirically:**
   with the new marker, capture static held-grasp from 2–3 people WITHOUT calibration; if
   cross-user relative-grasp spread is within grasp tolerance (~≤10–15°), skip calibration; if
   not, add it.
3. **Static grasp-calibration capture** per user: hold the baton in the nominal grasp, record a
   few seconds. Directly measures the baton-in-hand relative pose per person → lets you test the
   person-invariance premise *directly* before any movement model, and sets a clean σ_within.
4. **Seating-aware cutoff:** end the interactive segment when the **baton↔hand relative pose
   stabilizes** (orientation + distance), not on distance alone. Record enough post-contact
   frames to capture the seated hold.
5. **≥3 users** if at all possible — combining/generalization claims and a real σ_within need
   more than the two (role-swapped) people. Two is interpolation, not generalization.

**Capture sequence (Eric, 2026-06-24) — step 2 is a go/no-go gate:**
1. Remake `Receiver_Hand` as a back-of-hand (metacarpal) constellation, distal to the wrist,
   repeatable donning; 1-person signal-quality sanity check before multi-person capture.
2. **Static grasp, ≥3 people, WITHOUT calibration first** + a deliberate roll-about-body-z sweep.
   Score cross-user spread as body-z axis direction (S²). GATE: axis collapses across people →
   premise validated, proceed; doesn't collapse → cheap profound result, rethink before (3).
   (Also decides whether software calibration is needed vs the fixture alone.)
3. Re-record handovers, same users, seating-aware cutoff (relative pose stabilizes, not distance
   only), enough post-contact frames, `interaction_origin` parity preserved.
KMP port + eval (Stage 0–2) runs in PARALLEL — data-independent — so the verdict is one run away
when good data lands.

## Stage 1 — Eval adapter (fixed scorer, swappable model)

`eval/score.py` — score a KMP prediction with the **same error definitions** as
`evaluate_6d_metrics`, because that function itself is eBIP/phase-coupled and cannot be called
on a KMP. Specifically:

- Per-step **position error** = euclidean norm of `pred_pos − true_pos` (mm). Must reproduce the
  eBIP definition so 21.9 mm is a fair yardstick.
- **Orientation verdict metric (the decision):** because the baton is a **cylinder**, score the
  **axis-direction error in degrees** (angle between predicted and true baton long-axis), NOT the
  full-SO(3) geodesic — roll about the long axis is a free DoF, and end-flip too if ends are
  indistinguishable (see run_log 2026-06-24). Report **separately** (invariant #1, #5). The
  learning TARGET should likewise be axis-direction (2 DoF), with roll left free for the robot/IK.
  (Identify the long axis from the baton rigid-body/CAD first.)
- `eval/loo.py` — leave-one-demo-out driver: train KMP on N−1 reframed demos, predict the held
  out one reactively (query = that demo's observed hand pose per timestep), score. Mirrors the
  eBIP LOO so cross-method comparison is apples-to-apples.

Deliverable: LOO runs that emit `{pos_rmse_mm, orient_deg_mean, orient_deg_abs_cluster}`.

---

## Stage 2 — Frames

`frames/handrel.py`:
- `interaction_origin` input frame: **already applied** by `build_trajectories`. Reuse as-is.
- **Variant A output:** baton pose absolute in origin frame = dims `0:6` of the reframed demo.
  No transform.
- **Variant B output:** live receiver-hand frame `H(t)`, **re-anchored every timestep**
  (invariant #4 — NOT frozen at onset). Build `H(t)` from obs dims `6:12` (pos +
  rotvec→rotation). Encode target as `rel(t) = H(t)⁻¹ ∘ baton(t)`. At prediction,
  reconstruct `baton_cmd(t) = H(t) ∘ rel_pred(t)`.
- Variant B input adds hand **orientation** to the query (invariant: KMP handles high-D input;
  let grasp react to wrist rotation, not just be carried by it).

---

## Stage 3 — The two experiments (the actual verdict)

Single-purpose scripts, named for the question (CLAUDE.md layout):

- `experiments/variant_a_baseline.py` — bare reactive KMP, output = baton **absolute**
  (origin). Train BH1, test held-out BH1 (LOO) **and** unseen BH2. Expectation: position
  transfers, orientation does **not**.
- `experiments/variant_b_handrel.py` — same input frame + hand orientation in input, output =
  baton in **live receiver-hand frame**. Same train/test splits.
- **Decision:** `delta B−A` on the orientation-degrees metric for **BH2**. Pass/fail judged
  against the threshold pre-registered in `notes/threshold_before_results.md` — which MUST be
  filled in **before** looking at any Variant output.

---

## Stage 4 — Combine readout (near-free second result)

`experiments/combine_bh1_bh2.py` — only meaningful **if Variant B works** (relative frame
collapses both people's grasp onto one cluster). Compare combined-LOO vs per-session LOO:
combined ≈ single-session ⇒ modes collapsed; combined worse ⇒ they didn't. Combining ≠
generalizing (still interpolation between two known arm lengths). If a plain combined KMP
blurs, fall back to per-person reference DBs combined at query time (KMP superposition) — only
if the data demands it.

---

## Do regardless of pass/fail

- **Rotation-reframe parity bug (~25°).** It lives in the shared reframe inside
  `build_trajectories`, masked by the main system's first-frame calibration. It confounds
  Variant B's orientation numbers, so fix/quantify it before trusting Stage 3. Treat the main
  repo's pipeline carefully — quantify first (compare reframed-then-unreframed vs original),
  then fix at the source so both methods benefit.

## Explicitly NOT in scope here

- No hierarchical KMP (Qian) — reach is near person-invariant (y-extent ratio ≈ 1.07);
  `interaction_origin` already does the subregion job; H-KMP is position-only.
- No quaternion orientation-KMP until the cheap rotvec test passes.
- No scoring on position alone (invariant #1). No ROS2 / robot / live-mocap.

### Scope clarifications from eBIP cross-person handoff (2026-06-24)
- **KMP replaces the INTERACTIVE segment only.** Keep the DMP approach/retreat, orchestration,
  IK, FRI. Don't scope KMP to the whole motion.
- **Bet on the FRAMING, not the kernel.** eBIP's BH2 failure is off-support (BH2 sweeps more y
  from further back to the *same* endpoint — a reach-SHAPE/start-offset divergence, not endpoint
  error). Kernels extrapolate smoothly, not correctly, off-support — same trap as eBIP. The
  lever is dropping phase inference + reactive input→output so the human re-shapes onto support.
- **Hierarchical KMP ≠ TP-KMP.** Do not assume the TP-GMM multi-frame formulation; use the
  specific paper Eric supplies if/when hierarchy is ever revisited (it is out of scope here).
- Position closed-loop on the baton fixes the END (already within 3–4 cm), not the SHAPE — so a
  position pass alone is not evidence the orientation problem is solved.

---

## Suggested order of execution

Stage 0 (validate port) → Stage 1 (scorer) → Stage 2 (frames) → rotation-parity quantify →
Variant A → Variant B → delta + decision → combine readout → `notes/decision_writeup.md`.
