# Relative reference regularization — D3 adoption evaluation plan

2026-09-08. PLAN ONLY: no new evaluation launched and no runtime change authorized
by this document. Exploratory follow-up to §139, selected after seeing D3 results;
pre-registering this comparison does not make D3 an independent confirmation set.

## Objective and frozen comparison

Determine whether relative reference regularization improves take-to-take lateral
adaptation on unseen people while retaining acceptable placement, approach motion,
and useful uncertainty. The original ~21.17 mm approach RMSE and the mechanism
sweep's ~35 mm endpoint RMSE are different metrics on different protocols.

Compare exactly two arms:

- **A: current D3 reference** — input-sorted builder, absolute covariance
  regularization, original isotropic kernel and hyperparameters.
- **B: candidate** — identical, except `relative_regularization=True` in the
  input-sorted builder (standardized joint computation; output units restored).

The candidate is the exact §139 implementation. No whitening, bandwidth/ridge
sweep, changed reference count, smoothing, admission tuning or new input channel.
Both arms share the same training takes, query inputs, reference support selection,
random draws, seed, output frame, scorer and §57 runtime gate. Internal GMM
standardization must not change the geometry passed to KMP or support diagnostics.

## Stage 0 — freeze the protocol and build a resumable harness

1. Re-read CLAUDE.md's applicable D3/null rules and §128–§139. Resolve the exact
   reported artifact/configuration before fitting. Use the re-cut driver,
   `experiments/d3_recut_rerun.py`, including dependency redirects, loader
   reachability checks and atomic promotion of complete results. Do not copy
   the lateral sweep's original 44-take-per-subject population.
2. Materialize the eight-subject manifest: take identities, re-cut endpoints,
   admission decisions, training/scoring/abort sets, frame conventions, sampling,
   reference builder, parameters and seeds. Preserve the existing advanced-abort
   policy. Derive counts from the reproduced artifacts, never assume 352 scored.
3. Implement a dedicated paired driver, proposed
   `experiments/d3_relative_reference_eval.py`, with explicit configuration
   injection into all fit paths. Reuse the existing scorers; avoid global mutable
   overrides whose effects depend on import order. Register its actual loader
   location with the re-cut driver if needed.
4. Save after every fitted split: full mean predictions, predictive covariance,
   query/reference inputs, take IDs, model/configuration metadata and timings.
   Cache keys include code/dependency versions, data/admission/scorer hashes,
   ordered split IDs, reference policy and numerical settings. Separate model
   caches from scored results. Resume validates identities and skips only complete
   cells; incomplete/failing artifacts never receive final filenames.
5. Test interruption/restart, cache invalidation and equality to an uninterrupted
   tiny run before a long job. Launch every fit job serially through
   `experiments/run_guarded.sh` (one BLAS thread, exclusive lock, memory ceiling).
   Preserve existing result files and runtime exports.

Deliverable: `notes/d3/relative_reference_eval/protocol.json`, versioned split
manifest, resumable driver, validation log. Freeze the metric definitions and
rules below before reading B's new LOSO results.

## Stage 1 — reproduction and null gates first

Reuse `d3_loso_n8.py` / `d3_loso.py` for the reported configuration and
`d3_order_floor_v2.py` for the currently reported scorer/floor definitions.

- Reproduce A on all eight folds against the matching invariant arm of
  `loso_n8_recut.json`: per-fold approach RMSE and available saved metrics, not
  only the rounded pooled ~21.17 mm. For newer reported placement/motion metrics,
  reproduce their corresponding current re-cut artifacts too. A mismatch must
  be explained and fixed before B is interpreted.
- Duplicate A through the candidate harness with the option disabled. Compare
  raw means and covariance, support inputs and metrics, not only summaries.
- Repeat B's uniform x4 control in the new corpus/split protocol. Compare output
  means, reference output covariances and predictive covariances; support
  distances must be transformed back to original input units for this control.
  Retain the existing 1e-9 mm raw-mean tolerance. For covariance, freeze a
  scale-aware numerical tolerance from the existing synthetic equivariance
  checks before these corpus fits; do not mix covariance units with millimetres.
- On identical unscaled splits, A and B must have identical support inputs and
  distance-to-support. This is a particularly cheap and strong null: their
  externally visible input geometry has not changed.
- Repeat each arm's training-order checks with the existing shuffle schedule.
  Re-measure the relevant floors per arm; do not borrow A's floor to interpret B.
  Read a metric's effect against its own applicable floor, not against a floor
  belonging to a different metric or data cut.

Any failed gate stops downstream interpretation. Retain failed diagnostics.
Do not relax tolerances after observing a failure.

## Stage 2 — paired LOSO accuracy, adaptability and commanded motion

Fit A and B on each identical seven-person training fold; score the held-out
person with the original runtime gate. Reuse the full predictions for all metrics.

| Question | Report together |
|---|---|
| Lateral adaptability | Per-subject model-versus-demo endpoint slope, r, model/demo SD and signed bias; reach and vertical counterparts |
| Original accuracy headline | Approach RMSE, using the exact original approach window/aggregation; A's reproduction beside B |
| Contact placement | Current signed lateral/vertical placement residuals, their magnitudes/distributions, and the existing contact envelope at frozen k=2 |
| Closing-axis behavior | Along-axis residual with `short_pct`; keep the existing upper-bound interpretation, not a claim of measured lag |
| Motion | Commanded jerk at 60 and 240 Hz, onset, hold behavior, terminal velocity, apex lead and backoff |

Reuse `d3_order_floor_v2.py`, `d3_contact_envelope.py`, `d3_phase_eval.py` and
`d3_terminal_apex.py` scoring definitions as applicable; do not revive retired
arrival-rate or on-face rankings. Carry the demonstration row where it is
scorable. Hold drift can be non-discriminating once both arms are gated; label
it a parity check, not a win. Preserve abort/hold tests in their own eligible
population rather than treating abort endpoints as contacts.

Compute lateral slopes within each held-out person across scored takes; never
let pooled between-person offsets masquerade as take-to-take adaptability.
Identity fidelity is slope 1. Increasing slope beyond 1 is not automatically an
improvement: report distance to 1, intercept/bias and errors alongside the slope.
Use eight subjects as the replicates, paired effect tables, and descriptive
subject-level uncertainty intervals. Do not treat thousands of frames as
independent replicates. Name every worsening fold, including P5 and P7 already
highlighted by the mechanism sweep; do not exclude any based on its result.

**Early stop:** if the cross-user lateral benefit is absent/inconsistent, or a
clear accuracy/motion regression appears, document the trade and do not spend
the person-curve budget to support adoption. A failed benefit does not invalidate
mechanism findings already reproduced.

## Stage 3 — support, covariance and gate behavior

Reuse `d3_amplification.py` and `d3_cov_gate.py`; consult §111/§135 before choosing
claims. D3's existing uncertainty performance is not uniformly calibrated, and
there is no deployed covariance fallback to claim has been preserved.

- Repeat distance-to-support versus error/covariance, with A/B distance parity
  checked on every identical query/split. Geometry is fixed; its association with
  error and covariance can change.
- Repeat amplification using each arm's OWN eight volume-matched controls on
  each subject, sharing split draws across A/B. Preserve the existing seed and
  draw construction; read effects against draw spread. Report uncertainty rise
  and error rise separately as well as their ratio, with worst folds attached.
- Inspect the high-error/contact-failure tail, not just median covariance or
  amplification. Use the existing event/error definitions, subject to the
  Stage-0 audit of retired metrics.
- Evaluate discrimination at a **10% calibration false-alarm operating point**.
  Calibrate thresholds inside the outer training set, with held-out training
  people/takes as required; never tune on the outer test person. Report actual
  held-out false alarms, sensitivity, false negatives and coverage. If current
  scripts use test labels to set thresholds, keep that output descriptive and
  implement the nested calibration for the adoption decision.
- A raw covariance threshold cannot be assumed transferable after changing
  regularization. Any threshold/fallback is a separately specified intervention;
  this plan measures uncertainty and does not silently install a controller.

Relative performance below an already weak baseline cannot be called an absolute
safety pass. Unreliable uncertainty leaves adoption unresolved even if RMSE improves.

## Stage 4 — person curve, only if Stages 1–3 justify continuing

Reuse `d3_ntrain_curve_n8.py`'s frozen schedule: k = {1,2,3,4,7}, four draws,
natural and volume-matched training, seed 20260825, all eight held-out people.
Pair A/B on exactly the same training sets. This is up to **640 arm/split cells**
before deduplicating repeated k=7 or otherwise identical fits.

Report adaptability, approach/placement accuracy, support and covariance
separately, per body as well as aggregate. Update the scored metric set to the
current definitions; the historical script's on-face column is not an adoption
endpoint. Estimate saturation against within-fold composition variation, not
pooled variation across different test people. Keep the worst body beside any
plateau claim. Cache identical Stage-2/3 fits instead of recomputing them.

## Decision rules — conservative, not physical safety margins

No measured task-tolerance margin currently licenses a numerical loss in exchange
for adaptability. Therefore use a conservative screen rather than inventing a
clinical/physical noninferiority margin:

- **Benefit:** mean lateral slope moves closer to 1, with improvement on at least
  7/8 held-out subjects, clearing its measured numerical/order floor. This 7/8
  rule is a consistency screen, not a claim of statistical significance.
- **Accuracy guard:** no deterioration in the aggregate primary approach and
  placement/envelope metrics, and no per-subject deterioration larger than that
  metric's applicable floor. Report uncertainty; absence of a detected loss is
  not proof of equivalence.
- **Motion/uncertainty guard:** no resolved adverse motion change, no resolved
  loss in tail detection or increase in held-out false alarms, and no new worst-
  subject failure hidden by the mean. Numerical floors are resolution limits,
  not acceptable physical risk budgets.
- **Curve guard:** benefit persists under the frozen training-person schedule;
  any small-data regression must be named and leaves a general adoption claim
  unresolved.

Outcomes: (1) no supported benefit — retain A; (2) measurable trade or uncertain
reliability — retain A pending a separately justified trade decision; (3) all
screens pass — B is an **offline candidate for hardware validation**, not an
adopted runtime default. Report exploratory status in every case.

## Stage 5 — hardware and adoption boundary

If B survives offline evaluation, prepare a separately versioned candidate model,
configuration and rollback package; verify export/reload prediction parity.
Run the existing hardware protocol under its independent safety envelope:
commanded versus executed tracking, onset/hold transitions, terminal behavior,
and behavior in low-support/high-uncertainty cases. Apply any independently
specified fallback equally in the comparison. Offline jerk alone does not show
that the arm executes the trajectory.

Only after those results are reviewable make an explicit deployment decision.
This work order does not authorize changing runtime exports or deploying B.

## Scheduling and deliverables

1. Harness/manifest/checkpoint tests and Stage-1 gates.
2. Paired eight-fold LOSO with all reusable predictions and scorers.
3. Covariance/support controls and nested gate calibration.
4. Person curve if earlier evidence warrants it.
5. Consolidated report, then a separate hardware work order if warranted.

Time the first matched pooled A/B fold under the resource guard, record RSS and
fit/scoring times, and estimate remaining runtime from the actual manifest.
Do not reuse the small within-subject sweep's runtime estimate. Stage 3 needs
roughly 128 control fits plus outer folds before deduplication; Stage 4 has up
to 640 cells, and nested calibration adds fits. Budget in hours, with the actual
estimate issued after the pilot. Keep >=30 minutes of headroom beyond each
estimated job and support stop/restart at every completed fit.

Save under `notes/d3/relative_reference_eval/`: protocol and split manifest,
per-fit predictions/covariances, gate and floor results, paired LOSO report,
uncertainty report, person curve, timing log and final decision report. Append
findings to the D3 development record only after the relevant gates pass.

## Execution status — 2026-09-08

Started and completed the paired LOSO and own-arm numerical-control screen:
104 fits, all saved. Baseline reproduction and eight x4 nulls pass. Lateral
benefit passes the 7/8 consistency screen, but accuracy and commanded motion
regress beyond the measured order floors. **The Stage-2 early-stop applies.**
Stages 3–5 are not run; no adoption or deployment occurred. Full evidence and
per-subject costs: [relative_reference_eval/RESULTS.md](relative_reference_eval/RESULTS.md).
