# Development plan — Reactive KMP on the HR deployment dataset (2026-07-02)

Scope: train a reactive KMP on the 10 QC-passed demos in `data/02_07_2026/` and
evaluate it. This is the deployment-domain robot–human dataset (CLAUDE.md
"Reactive-KMP dataset (2026-07-02)"), **distinct from BH1/BH2** — different
invariants, different frame, different quaternion order.

## Confirmed decisions (2026-07-02)

- **Session identity:** `HR_Handover_2` and `HR_Handover_3` are the **same
  receiver**, two capture batches. → Pool all 10 demos for LOO. A
  train-on-one-batch / test-on-other split is a **data-robustness** check only,
  **not** a cross-user read.
- **Orientation gate:** **report-only.** Position is the sole pass/fail. EE
  orientation (axis-direction, roll free) is reported as a diagnostic even though
  FK output is clean.
- **Position sanity bound (pre-registered, before looking):** **≈ 25 mm**
  (eBIP-class). A LOO RMSE materially above this falsifies for this data.

## Dataset facts (from CSV + JSON manifest)

- 10 demos = 2 files × 5 (`demo_id` 0–4 each). Long-format, segment on `demo_id`.
- **Frame = `lbr_link_0` (robot base).** Both hand and EE poses are in base
  frame. **Resolves CLAUDE.md §7.8:** the export is raw base-frame, NOT
  head-anchored → `interaction_origin` is not constructible here (no head
  stream). We train in base frame; kmp_development §6's `interaction_origin`
  input frame does not apply to this dataset.
- **Quaternions scalar-last (qx,qy,qz,qw).** Must convert before any reuse of
  eBIP/BH helpers (parity trap).
- Async 1 kHz-EE / ~20–26 Hz-hand already **joined** by the export tool → each
  demo is a per-demo, time-ordered set of correspondences. Already onset-trimmed
  and hand-smoothed; EE untouched.
- **First model is position-input by design:** input = hand **position** (3D);
  hand orientation held OUT (noise-dominated channel). Output = EE **full 6-DoF**.

## Architecture (Variant A only)

- **Input** `s(t)` = hand position (3D) in base frame.
- **Output** = EE pose (3D pos + 3D rotvec) in base frame, **absolute**.
- Reactive KMP conditions on the live hand position; Gaussian kernel = smoothness
  only (Invariant 7). Per-demo phase is used ONLY to build a clean GMR reference
  (KMP never sees phase).
- **Variant B deferred:** the live hand-relative output frame needs hand
  orientation to build `H(t)`, which is exactly the noise-dominated channel on
  this data. Not abandoning the relative-frame candidate — wrong dataset for it.

## Reuse (do not rebuild)

| Need | Reuse |
|---|---|
| KMP core (eq.21/26), Gaussian kernel | `kmp_core/kmp.py`, `kmp_core/kernel.py` |
| Reactive fit/predict (GMR ref → KMP over input) | `kmp_core/reactive.py` |
| LOO / cross-session drivers (model-agnostic) | `eval/loo.py` |
| Metric definitions (pos RMSE mm; axis-direction deg, roll free) | `eval/score.py` |

## Build (new, small)

1. **`experiments/dataset_hr.py`** — CSV loader. Read a file, split by `demo_id`,
   convert scalar-last quat → rotvec (hemisphere-continuous), return each demo as
   a `(9, T)` array with documented layout
   `[hand_pos(0:3) | ee_pos(3:6) | ee_rotvec(6:9)]`. `load_hr()` pools both files
   → list of 10 demos; keep per-file grouping available for the batch-split check.
2. **Variant-A adapters** — `input_fn(demo) = demo[0:3]` (hand pos),
   `target_fn(demo) = demo[3:9]` (EE pos+rotvec). Live in a small
   `experiments/variant_a_hr.py` alongside the runner.
3. **6-row score wrapper** — `eval/score.py` hard-codes the 12-D baton layout.
   Add `score_prediction_6d(pred_out, true_out)` (or generalize with a dims
   config) scoring EE pos (0:3) and reusing `axis_direction_error_deg` on EE
   rotvec (3:6). Reuse the existing metric functions verbatim.
4. **`experiments/variant_a_hr.py`** — `predict_fn` wrapping
   `fit_reactive_kmp` + `predict_demo` on the 9-row demos; drives `run_loo` over
   the pooled 10.

## Evaluation

1. **Pooled 10-demo LOO** (primary). Position RMSE (mm) vs the 25 mm bound;
   EE-axis orientation (deg) reported.
2. **Batch-split robustness** — train `HR_2`(5) / test `HR_3`(5) and vice-versa
   via `run_cross_session`. **Same receiver → robustness check, not transfer.**
3. **Position-predictability shape test (§7.2 probe)** — parameterize each
   held-out query's per-step position error by distance-to-nearest-training hand
   position; check for a **smooth distance curve vs a discontinuous cliff**.
   `info["ref_inputs"]` gives the support manifold. Fit `with_var=True` and report
   predicted covariance as the off-support flag.

## Pre-registered criteria (set before looking)

- **Position:** LOO RMSE ≈ 25 mm sanity bound; materially above → falsifies.
- **Shape:** held-out position error is a smooth function of distance-to-support,
  no identity/dropout cliff.
- **Orientation:** reported only (EE axis-direction, roll free); no threshold.

## Not building (here / yet)

- Variant B live hand-relative frame; hand orientation in the input.
- `interaction_origin` reframe (no head stream; base frame is the frame).
- Any BH `build_trajectories` / phase-seed / distance-cutoff routing.
- The ~9 held-back sparser demos (train on the 10 first, then decide).
- No ROS2 / robot / live-mocap work.

## Watch items

- **Quaternion parity:** every quat read is scalar-last — convert before any BH
  helper. Audit `rotvec` continuity across the mid-reach dropout (do NOT slerp
  orientation across a gap; here it only affects the reported EE-orient diagnostic
  since EE is clean, but keep the hand channel out of the input regardless).
- **Rotvec hemisphere continuity** in the loader (reuse the BH continuity idea,
  not the BH helper directly).
