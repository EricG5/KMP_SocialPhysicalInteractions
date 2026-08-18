# Cross-user scaling & representation study — testing plan

*Created 2026-07-21. Executes the CLAUDE.md **CURRENT FOCUS** on the existing
5-subject / 98-demo corpus. Companion to `kmp_development.md` §20–§21 and
`RESEARCH_NOTE_person_curve.md`. All work is offline on data already in hand.*

## 0. The question this plan answers

The binding failure (`kmp_development.md` §20 #1): the two stature outliers
(**fb0710** tall, **fb0710b** short) sit at the edge of the pooled training
support, their person-curve is flat in `k`, and their **pos@contact is
84–154 mm** — a miss for a fist-sized target. The hypothesis is that this is a
**body-geometry footprint** (arm length + reach profile) that the head-anchored
`interaction_origin` cancels *stance* but not *where the fist sits relative to
the body*.

This plan asks, on current data: **is that footprint an OFFSET or a SCALE, and
does normalizing it (scaling / relational reframing) move the outliers
on-support?** It is explicitly a *diagnosis-first* plan — Tests 1–2 are a cheap
decision procedure that tells us which of three verdicts we are heading for
*before* investing in the ablation (Tests 3–4).

**Claim ceiling (do not exceed in the writeup).** On this corpus this is a
feasibility + methodology result: "the offset/scale footprint is *type X*; a
representation of *type Y* measurably moves the stressor folds on-support (or:
does not, and here is the missing measurement)." It is **not** "reactive KMP
generalizes cross-user" — the corpus is near-uniform (standoff clamped,
near-delta per-person trajectories) and only two bodies carry real geometry
variance. See CLAUDE.md "Honest re-characterization."

## 1. Pre-registered decisions (fixed BEFORE any held-out number — workspace norm)

- **Primary metric = `pos_endpoint_err_mm` (pos@contact)**, not `pos_rmse_mm`.
  The RMSE hides the failure that matters; the miss is at contact. Report both,
  gate on pos@contact.
- **Watched folds = the two stature outliers (fb0710, fb0710b), reported
  individually.** A representation that only improves the pooled mean while the
  outliers stay flat is a FAIL for this study's purpose. In-family folds
  (pilot, fb0708, fb0709) are the "must-not-regress" control.
- **Orientation stays gated at the frozen 2·σ_within** per fold
  (`frozen_thresholds_loso_5subj.json`). Any winning representation must keep
  orientation within tolerance; it may not buy position by spending orientation.
- **Position sanity floor:** raw KMP-A must still beat kNN per fold (the §20
  gate). A representation that breaks this is rejected regardless of pos@contact.
- **Reference values to beat (from `results_5subj.json` / `ntrain_curve_5subj.json`,
  raw KMP-A, k=4 volume-matched pos@contact):** in-family ≈ 41–53 mm; outliers
  **fb0710 ≈ 89 mm, fb0710b ≈ 118 mm**; within-person LOTO floor pos@contact
  33–48 mm. Target for a "win": pull an outlier fold's pos@contact **down by
  ≥ 15 mm** with **no in-family fold regressing by > 5 mm** and orientation still
  within 2·σ_within.

## 2. Test 1 — Offset vs scale decomposition (the gate; run FIRST)

**Object of the decomposition = the OBSERVED fist trajectory** (the KMP *input*,
`demo[6:9]`, position in `interaction_origin`, onset→contact). The controlled
side is the same person in every session, so all cross-user geometry variance
lives in the observed channel; that is exactly the channel that decides whether a
held-out query is on-support.

**Procedure (new script `experiments/offset_scale_decomp.py`):**
1. Resample every demo's observed-fist origin-frame trajectory to `P = 50` phase
   samples (onset=0 → contact=1) so trajectories of differing `T` are
   comparable. Per-subject mean trajectory `μ_s` (P×3).
2. **Training mean** `μ_train` = mean over the training-subject means (LOSO: all
   but the held-out subject).
3. Per held-out subject, align `μ_test` to `μ_train`:
   - **translation-only:** `t* = mean(μ_train − μ_test)`; residual
     `R_t = rms(μ_test + t* − μ_train)`.
   - **translation + isotropic scale:** fit `(s, t)` minimizing
     `rms(s·(μ_test − c_test) + c_train + t − μ_train)` about centroids;
     residual `R_ts`.
   - report **per-axis extent ratios** `extent(μ_test)/extent(μ_train)` (x,y,z),
     benchmarked against the handover y-extent ratio ≈ 1.07 (near person-invariant).
4. Also report per-subject **start** and **contact** positions in origin (the two
   points the outliers are hypothesized to displace).

**Pre-registered decision rule:**
- **Offset-dominated** if `R_t` is already ≤ 1.25 × `R_ts` (scale reduces residual
  by < 25 %) AND extent ratios are within ±15 % of 1.0 → the footprint is a
  translation → **relational / inter-fist encoding is the indicated fix, testable
  NOW** (Test 3, arm B). Strong September result reachable on existing data.
- **Scale / geometry-dominated** if scale reduces residual by ≥ 25 % AND ≥ 1 axis
  extent ratio deviates > 15 % → the footprint is a stretch → **head-height
  normalization is the indicated partial fix** (Test 3, arm C), pending Test 2.
- **Both** → carry both arms into Test 3.

*Do not inherit the handover answer* (it was offset-dominated, so scale was the
wrong model that amplified de-normalization error, §7.2). Fist bump has both
agents moving and standoff clamped — measure it fresh.

## 3. Test 2 — Head-height correlation (is the one body scalar we have enough?)

The only anthropometric quantity in the corpus is **head height** = `Hat_Observed`
z at onset (stature proxy). Arm length is **not** tracked. Test 2 decides whether
head-height even *can* capture the footprint before we build the normalized
representation.

**Procedure (extend `offset_scale_decomp.py`):**
1. Expose head height per demo — small loader augmentation: add
   `head_height_m = tk["p_hat"][i_on][2]` (raw onset head-z, pre-floor-projection)
   to `load_fistbump` meta. (Currently `p_hat` is read into `tk` in `iter_takes`
   but dropped from `meta`.)
2. Per subject, take the offset (and scale) residual from Test 1.
3. Regress residual on head-height, **partialling out distance-to-support**
   (`shape_points` distance is the confound — a subject far off-support has large
   error for coverage reasons, not stature). Report partial correlation.

**Honest power caveat, pre-stated:** there are 98 demos but only **5 distinct
head heights** (clustered by subject), so this is effectively an n=5 subject-level
regression — **directional evidence, not significance.** Report it as such.

**Pre-registered decision rule:**
- Partial corr(residual, head-height | distance) **strong and same-signed for
  both outliers** → head-height normalization is viable → Test 3 arm C is
  expected to help → heading for **Verdict 2**.
- Weak / inconsistent, i.e. a residual **orthogonal to head-height** remains →
  the footprint is arm-length-like and head-height cannot reach it → heading for
  **Verdict 3** (arm-length marker justified by evidence).

## 4. Test 3 — Representation ablation, LOSO, outliers watched (the ablation)

New harness `experiments/loso_scaling_ablation.py`, cloning the structure of
`loso_fistbump_5subj.py` (reuse `run_cross_session`, `score_prediction_fullrot`,
`make_cached_kmp_fn`, `calibrate_set`, `shape_points`, frozen thresholds). Three
**input representations**, identical LOSO folds:

| Arm | Representation | New code | Runtime-admissible? |
|---|---|---|---|
| **A — baseline (control, keep)** | observed fist position in `interaction_origin` (`variant_a_input`) | none | yes (settled invariant 5) |
| **B — relational / inter-fist** | observed fist expressed **relative to the controlled fist** (separation vector, closing speed, bearing); pins contact = zero separation person-invariantly | new `relational_input` builder in `frames/handrel.py` | yes (observed from tracker, controlled from robot FK) — **note: makes the map a feedback law**, appropriate for reactive control, adopt deliberately |
| **C — head-height-normalized** | observed fist position scaled by `h_ref / h_person` about the origin before the KMP; `h_ref` = training-mean head height | new `scale_normalize_demo`; `h_person` from Test 2 meta | yes (one scalar, measured at onset, **zero enrollment**) |

**Rules:**
- Do **not** drop arm A — it is the control that makes any win interpretable.
- **Primary readout = pos@contact per fold, outliers printed individually.** The
  win criterion is §1's (≥ 15 mm on an outlier, no > 5 mm in-family regression,
  orientation within 2·σ_within).
- **Runtime admissibility filter (hard):** a dense-skeleton input is *forbidden*
  as a deployment feature even if it wins offline (it would win offline and hurt
  live). Only arms B and C are deployment candidates; anything richer is a
  diagnostic only. See CLAUDE.md "Runtime admissibility filter."
- If arm B or C wins, invariant 5's input frame is updated **with flagging**.

## 5. Test 4 — Distance-to-support shape per representation

For each representation, rerun the `shape_points` distance-to-support curve
(parameterize held-out query error by distance to nearest training query) and the
covariance-honesty check `corr(dist, pred_var) > 0`.

**Read:** a representation that *dissolves* the profile turns the outlier folds
into a **smooth curve** (the profile became a task parameter — the architecture's
claim); one that merely shifts the mean leaves a **cliff / flat-in-distance**
outlier (the profile is still an identity term). This distinguishes "fixed" from
"papered over."

## 6. Verdict tree (this study's deliverable — the third branch is itself a result)

Tests 1–2 point at the branch; Tests 3–4 confirm it.

1. **Relational encoding (B) flattens the outliers, shape is smooth** →
   *profile accounted for by REFRAMING; no further markers needed.* Strong
   September result on existing data.
2. **Head-height normalization (C) is what works** → *profile accounted for by
   one zero-enrollment scalar already in hand; no further markers needed*
   (validates origin-height as a scalar input, §21 #7).
3. **Neither moves the outliers and the residual is orthogonal to head-height**
   → *not accountable on current data; arm-length (shoulder/upper-arm marker) is
   the identified missing measurement* → the definitive-set body-tracking spec
   (§21 #2, #4) is justified **by evidence, not assumption.** This is a
   publishable mechanism-first diagnosis in the group's usual style.

"Account for a profile" **must mean DISSOLVE it via a person-invariant
representation, never IDENTIFY the person and correct per-user** (the forbidden
enrollment path). Both B and C dissolve; neither identifies.

## 7. Execution order & new artifacts

1. `experiments/offset_scale_decomp.py` → `notes/fistbump_loso/offset_scale.json`
   (+ per-axis extent-ratio plot). **Tests 1 & 2. Run first — cheap, decides the
   branch.**
2. Loader augmentation: add `head_height_m` to `load_fistbump` meta (one line in
   `dataset_fistbump.py`; re-validate nothing else changes — raw demos identical).
3. `frames/handrel.py`: `relational_input` (arm B). Add a round-trip / validate
   check alongside the existing `validate_frames_fistbump` gate before trusting
   any B number.
4. `experiments/loso_scaling_ablation.py` → `notes/fistbump_loso/scaling_ablation.json`
   + shape plot. **Tests 3 & 4.**
5. Update `kmp_development.md` §20–§21 and the CLAUDE.md CURRENT FOCUS with the
   verdict; register the new scripts in the CLAUDE.md reuse table.

## 8. Risk / timeline (honest, per CLAUDE.md)

- **If Test 1 returns "offset":** arm B likely does most of the work → strong
  result on current data (best case for September).
- **If Test 1 returns "scale/geometry" and Test 2 finds head-height captures it:**
  arm C gives a partial, real fix → decent result (Verdict 2).
- **If Test 1 returns "scale" and Test 2 finds an orthogonal residual:** current
  data can only *diagnose* → Verdict 3, a thinner but still publishable
  diagnosis + definitive-set spec. Tests 1–2 run first precisely so we know which
  September we are writing before committing effort to the ablation.

## Test 1 & 2 — RESULTS (run 2026-07-21, `offset_scale.json` / `.png`)

`experiments/offset_scale_decomp.py`, observed-fist onset→contact in origin,
LOSO means, P=50 phase samples. Head heights: fb0708 1.65, fb0709 1.51,
**fb0710 1.78 (tall)**, **fb0710b 1.58 (median!)**, pilot 1.57 m.

**Headline: the two failing subjects fail by DIFFERENT mechanisms.** The frozen
§2 rule (isotropic scale + extent) returns **BOTH → carry both arms**; the
per-outlier mechanistic read (same pre-registered quantities: offset_mm, R_t,
per-axis extent, anisotropic residual) sharpens it:

| held-out | offset (mm) | shape resid R_t (mm) | offset-dom | anisotropic-scale gain | reach-extent dev (x/y/z) | height-z | reading |
|---|---|---|---|---|---|---|---|
| **fb0710 (tall)** | **75.0** | 9.5 | **0.89** | +40 % | **1.29**/1.09/0.99 | **+1.74** | **OFFSET-dominated** + a reach stretch that **tracks** its tall stature |
| **fb0710b** | 28.4 | **24.7** | **0.53** | +25 % | **0.68**/0.83/0.99 | **−0.41** | **SHAPE/reach-scale**, big reach compression at **near-median height → ORTHOGONAL to stature** |
| fb0709 | 69.7 | 21.6 | 0.76 | +68 % | 1.03/1.05/1.14 | −1.18 | offset + anisotropic |
| pilot | 41.7 | 13.3 | 0.76 | +28 % | 1.07/1.06/0.99 | −0.53 | offset (matches handover ≈1.07) |
| fb0708 | 32.0 | 15.5 | 0.67 | +45 % | 1.03/0.97/0.89 | +0.38 | mixed |

**Interpretation (the actual deliverable of Tests 1–2):**
- **fb0710's miss is largely an OFFSET** — its whole observed-fist trajectory is
  translated 75 mm from the training mean while its *shape* matches to ~9.5 mm.
  The residual reach stretch (x-extent 1.29) **tracks its tall stature**. →
  fixable on current data: a **relational / inter-fist encoding removes the
  offset** and **head-height normalization can address the stretch** (arms B + C
  both predicted to help this fold).
- **fb0710b's miss is a SHAPE / reach-scale anomaly ORTHOGONAL to head-height.**
  Its offset is small (28 mm) but its reach *shape* differs (x-extent 0.68 — 32 %
  short) at a **near-median head height (z = −0.41)**. Head-height normalization
  **cannot reach this** — it is direct evidence that **arm length (a shoulder /
  upper-arm marker) is the missing measurement.** This is the **Verdict 3**
  signal, earned by data.
- **Isotropic vs anisotropic:** isotropic scale barely helps (cut 1–3 % on the
  outliers) but **per-axis (reach-axis, x) scale cuts the residual 25–40 %** — the
  body-geometry effect is **anisotropic along the approach axis**, the arm-length
  signature, not a uniform zoom.
- **Test 2 statistics are underpowered (n=5):** the partial correlations
  (offset|dsup = −0.72, scale|dsup = +0.97) are unstable at 5 subjects and are
  **not** load-bearing. The robust evidence is the per-subject geometry above:
  stature tracks reach for fb0710 but **not** fb0710b.

**Consequence for Test 3 (updates the arm predictions):**
- Arm B (relational) **pins contact = zero separation person-invariantly**, so it
  targets **pos@contact for both outliers by construction** (endpoint), whether
  their mechanism is offset (fb0710) or shape (fb0710b) — the strongest single
  lever, testable now.
- Arm C (head-height) is predicted to help **fb0710 only**; the residual left on
  **fb0710b after B + C is the arm-length gap** → quantifies the definitive-set
  body-tracking spec.
- Branch: **MIXED — run both arms**, and read fb0710 / fb0710b **separately**
  (they are different problems). September paper = diagnosis (this) + best-available
  representation (B, + C where stature-tracked) + evidence-justified arm-length
  spec (fb0710b).

## Test 3 — RESULTS + FULL ANALYSIS (run 2026-07-21, `scaling_ablation.json` / `.png`)

`experiments/loso_scaling_ablation.py`. Three input reps, identical folds, same
absolute-ctrl output target + scorer. pos@contact is primary; outliers **bold**.
All folds: A beats kNN (position sanity PASS), all reps within frozen 2σ_within.

| fold | A pos_rmse | B pos_rmse | A pos@c | B pos@c (ΔB) | C pos@c (ΔC) |
|---|---|---|---|---|---|
| fb0708 | 32.4 | 24.6 | 33.7 | 51.3 (**+17.6**) | 32.8 (−0.9) |
| fb0709 | 34.6 | 26.3 | 51.8 | 56.5 (+4.7) | 52.8 (+1.0) |
| **fb0710** (tall) | 56.8 | 36.1 | 84.4 | 88.7 (+4.3) | 78.2 (−6.2) |
| **fb0710b** | 49.7 | 32.0 | 105.8 | **64.7 (−41.1)** | 106.1 (+0.3) |
| pilot | 21.3 | 19.4 | 48.2 | 38.0 (−10.2) | 51.0 (+2.8) |

**Pre-registered §1 verdict: NEITHER rep wins cleanly.** B relational regresses an
in-family fold (fb0708) by +17.6 mm at contact (> 5 mm bar); C head-norm never
helps an outlier by ≥ 15 mm. Honest headline = *no clean win on current data; the
diagnosis + the scoped mechanism below are the deliverable.*

**Finding 1 — head-height scaling (C) does essentially nothing.** Flat within
±6 mm on every fold; **zero** movement on the stature-orthogonal outlier fb0710b
(105.8 → 106.1). This **confirms Test 1/2**: stature is not the right scalar; the
reach residual is orthogonal to head height. The one anthropometric quantity in
the corpus does not close the gap.

**Finding 2 — relational (B) is a genuine but DOUBLE-EDGED result, and the edge
is the standoff clamp.** B removes the whole-trajectory offset by construction, so
it cuts **pos_rmse on every fold** (outliers −20/−18 mm) — the approach path
aligns. But at **contact** it splits: big win on fb0710b (**−41 mm**) and pilot
(−10 mm), yet neutral-to-harmful on fb0708/fb0709/fb0710 (+18/+5/+4 mm). Mechanism,
and it is **Eric's clamped-standoff point exactly**: because interpersonal distance
is fixed, the contact ENDPOINT location is partly body-determined (a taller partner
raises/displaces the meeting point). The relational encoding **discards absolute
location** — at contact the separation → ~0 for everyone, so it predicts the
*mean* contact pose. That is right where the meeting point is person-invariant
(fb0710b, pilot) and **wrong where the body displaces it** (fb0710 tall,
fb0708/fb0709). So B trades "offset-robustness on the path" for "loss of
body-displaced endpoint placement" — a **direct artifact of the standoff clamp**,
not a general property of relational encoding. In an un-clamped set the
separation-at-contact would carry the standoff and this trade would change.
- *Caveat on B's RMSE win:* the relational input is a feedback law using the
  simultaneous controlled pose, so the along-path RMSE is mildly optimistic vs a
  causal deployment; the **pos@contact reads are the trustworthy ones** (at contact
  separation ≈ 0 regardless, no leakage).

**Finding 3 — the arm-length gap is confirmed and quantified.** fb0710b
pos@contact: A 105.8 → **B 64.7** → C 106.1. The best rep still leaves ~65 mm,
well above the in-family floor (~33–48 mm), and head-height touches none of it.
**The reach-shape residual that is orthogonal to stature is not closable with the
scalars in this corpus** → arm length (a shoulder / upper-arm marker) is the
evidence-justified missing measurement (Verdict 3).

**Shape reads (all covariance-honest, corr(dist,var) > 0):** A +0.76, B +0.69,
C +0.78. B's corr(dist,err) ≈ −0.09 (vs A +0.30) — with the offset removed,
error no longer grows with distance-to-support because the encoding compresses
bodies onto shared support. Degradation stays smooth (no identity cliff) for all
reps — the architecture's self-reporting property holds.

### What this means (scoped — informs the next capture, NOT a generalization claim)

This is a small-scope probe (n=5, 2 real geometry outliers, standoff clamped,
controlled side standardized). Within that scope:
1. **Scaling by the available scalar (stature) does not fix cross-user reach
   differences.** The failure is arm-length/reach-shape, orthogonal to head height.
2. **A relational reframe fixes the approach path and the person-invariant-endpoint
   folds, but the clamped standoff caps its contact benefit** by making part of the
   endpoint body-determined — which the offset-cancelling encoding cannot place.
3. **Direct capture implications (raise priority, all already in §21):**
   **(a) un-clamp standoff** — needed both to stress cross-user transfer AND to let
   the relational encoding carry the endpoint; **(b) add shoulder/upper-arm markers**
   — the only way to reach the stature-orthogonal reach residual (arm-length
   normalization); **(c) recruit arm-length/stature diversity** deliberately.
4. **Do NOT over-read:** no rep passed the win bar; the relational win on fb0710b is
   one outlier fold and is entangled with the standoff clamp. The contribution is a
   *mechanism-first diagnosis that specifies the next dataset*, not a solved
   cross-user method.

## 9. Guardrails (do not violate)

- Thresholds and win criteria in §1 are frozen before results (§ this file).
- Data pipeline is unchanged — this study questions only the input
  **representation**, never the track-C data-handling invariants (origin
  construction, contact cut, LOSO-by-subject, scalar-last quats, `rotvec_canonical`).
- No runtime hierarchy, no per-user enrollment, no dense-skeleton deployment
  feature. Offline exploration is licensed; the runtime *commitment* is gated.
