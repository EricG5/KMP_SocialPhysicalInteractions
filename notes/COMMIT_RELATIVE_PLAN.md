# Commit-relative (CA-initial-frame) re-analysis of the 98-demo track-C corpus

**Frozen 2026-07-30, before any fitting.** Companion to `notes/CROSS_USER_SCALING_PLAN.md`
(§22) and `experiments/reactive_content.py` (§23). Outbound write-up goes to
`kmp_development.md` §25, labelled **exploratory**.

**RESULTS: RAN 2026-07-30 — write-up in `kmp_development.md` §25 (and §25.7 follow-up); capture-design consequences in §26.** This file stays as frozen; do not retrofit it.

Status of each section: **§0–§2 frozen before results.** Any change after a result exists must be
logged here with a date and a reason, not silently edited.

---

## 0. Question and scope

Replace `interaction_origin` (observed-agent head-anchored, yaw-only, frozen at onset) with a frame
anchored on the **controlled agent's initial outstretched pose** — the "offer". Premise (Eric,
2026-07-30): the CA's offer already tells the OA roughly where contact will happen, so what remains
to model is the spatial-temporal detail of the meet, with the OA moving toward the offer and the CA
meeting it partway.

This is the `CLAUDE.md` ARCHITECTURE UPDATE's **commit-relative** frame realised on existing data
with back-off `d = 0`: the pinned CA start pose is the corpus's crude, fixed-in-advance stand-in for
a commit pose. The study is track-C open items 7–11; it feeds the track-D protocol constants.

**Asymmetric, as always: it can falsify and it can parameterize. It cannot confirm.**

### The honesty guard this study is built around

§23 established that the CA is stereotyped **in the world frame** — it raised to a pinned reference
every take. Measured here (§1 pre-check): the CA pose at approach onset disperses by only
**31 mm pooled** across all 5 sessions, barely worse than the 15–31 mm *within* a session. So on
this corpus the CA-initial frame is approximately a **globally constant world frame**.

> **A large accuracy win for the CA-initial frame is the corpus's pinning showing through, not
> evidence the frame generalizes.** Deployment has no pinned CA — the commit pose is derived from
> the *observed* fist at trigger time and moves take to take.

Consequence: the **world-frame control arm (W) is mandatory**, and the headline deliverables are the
correction geometry (§3) and the timing answer (§4), not an RMSE number.

---

## 1. Pre-check (RAN 2026-07-30, before freezing) — the anchor definition changed

The plan's original anchor was the median CA pose over `[take start, i_launch)`, using the frozen QC
launch detector (`fistbump_qc.py:303-306`). **The pre-check falsified that definition and it was
revised before freezing.** Recorded here because the discipline is the point.

What the pre-check found, over all 98 QC-passing takes:

| Observation | Value | Consequence |
|---|---|---|
| Frozen QC `i_launch` fires **before** the OA approach onset | 79 / 98 takes | It is detecting the CA **raise / postural drift**, not a pre-contact launch |
| `i_launch == 0` (take starts mid-raise) | 3 takes (FB4 t04/t08, FB6 t06) | Plateau window degenerates; anchor off by up to 556 mm |
| Plateau anchor vs CA pose at approach onset | **471 mm** median apart | The plateau window sits in a different phase entirely |
| CA speed over 0.3 s before approach onset | **0.01 m/s** median, 0.03 m/s p95 | The CA **is** genuinely settled at approach onset |
| CA hold duration before approach onset | 1.82 s median (p10 0.29 s) | There is a real, holdable offer window |

**There is no separate raise-then-launch structure to key on.** The CA holds the offer, the OA
approach onset happens, and the CA moves to the meet during the approach itself (0.67 s median).

### FROZEN anchor definition (revised)

```
hold start  j  = largest j <= i_on such that ||p_ctrl[k] - p_ctrl[i_on]|| < 20 mm for all k in [j, i_on]
window      W  = [ max(j, i_on - 0.20 s), i_on ]
anchor      a  = median( p_ctrl[t] ), t in W            # settled "offer" position
fallback       = p_ctrl[i_on]   if |W| < 2 samples
```

`i_on` is the frozen approach-onset index already used by `dataset_fistbump.load_fistbump`
(`np.searchsorted(t_rel, qc.onset_t)`) — unchanged, not re-derived. Realized window length and
fallback rate are reported in every output JSON.

---

## 2. Frozen definitions

### 2.1 Frame

```
+Z = [0, 0, 1]                                        (gravity)
+X = unit( horiz( p_obs[i_on] - a ) )                 (CA -> OA horizontal bearing at anchor time)
+Y = Z x X
origin = a
```

Frozen per demo for the whole segment. **No floor projection** — z is height relative to the offered
fist, which is the intended compression.

**The CA fist's own quaternion is deliberately NOT used.** It carries donning and the static-C roll
bias (§20 limitation 3), and §23 measured relative-orientation variance as 82 % between-person; a
frame built on it injects that noise into every input sample. The fist's facing stays in the
**output**, where it is scored honestly. (Logged sensitivity arm, not the primary: fist-pose-derived
frame.)

### 2.2 Arms — identical folds, identical truth, identical scorer

| Arm | Input | Output | Question |
|---|---|---|---|
| **A** control | obs position in `interaction_origin` | CA pose, origin | settled invariant-5 baseline; do not drop |
| **W** control | obs position, world frame | CA pose, world | isolates *dropping the head anchor* from *anchoring on the CA* |
| **K** candidate | obs position in CA-initial frame (= separation from the offer) | CA pose in CA-initial frame (= correction) | the proposal |
| **K+v** | K plus closing speed | as K | velocity is structurally required for hold/go under the new seam |

**W is what makes a K result interpretable.** Because the CA reference is pinned, K sits close to a
session-constant world frame; without W a K win cannot be attributed to per-take re-anchoring rather
than to simply abandoning the OA head. **A−W** and **W−K** are the two informative deltas, and on
this corpus A−W is expected to be the larger one.

### 2.3 Metric invariance

Position RMSE and geodesic orientation error are invariant under a rigid reframe. All arms are
therefore scored against the same truth in one common frame, and the frozen §19/§22 thresholds apply
unchanged. **What the reframe changes is what the KMP must learn, not the ruler.** Asserted in the
Phase-1 validation gate.

### 2.4 Win bar — reused verbatim from §22, not re-invented

A rep "wins" a fold if pos@contact drops **≥ 15 mm** vs baseline A, with **no in-family fold
regressing > 5 mm**, orientation within the frozen 2σ_within
(`notes/fistbump_qc/frozen_thresholds_loso_5subj.json`), and baseline A still beating kNN per fold.
Outliers `fb0710` / `fb0710b` are reported **individually**, never inside a mean.

### 2.5 Pre-registered predictions

- **P1** — CA output dispersion in the CA-initial frame collapses across *all* subjects, not just
  within subject. **Near-tautological given the pinning; NOT a generalization result.** Already
  partly measured in §1: pooled CA-at-onset dispersion 31 mm, pooled CA contact dispersion 33 mm.
- **P2 (REVISED at freeze time — see §1)** — the plan predicted the correction magnitude would be
  near-floor. The pre-check shows otherwise: the CA moves **156 mm median (p10 130, p90 200,
  max 253)** from offer to contact. The *magnitude* is substantial and the segment is real. What
  remains near-floor is the **OA-driven variation** of that correction (§23: within-subject
  R² ≈ −0.03), which is a protocol consequence and not an architecture result.
- **P3** — timing coupling is positive but weak, per §23's launch-distance R² +0.20 prior.

---

## 3. Outcome 2 — correction-space geometry (`experiments/commit_geometry.py`)

Descriptive, no fitting. Anchor dispersion within/across sessions; distribution of
`contact − anchor` in magnitude and direction, per subject and pooled; separation and closing speed
at the anchor instant, in the new frame. Deliverables, measured rather than intuited:

- back-off distance **`d`** and its stratification range for track D,
- the **adjustment-cell grid** (direction × magnitude) present-then-adjust must span,
- a **quantitative noise floor** for "materially above the noise floor" in the track-D pilot gate.

First read already available from §1: **`d ≈ 150 mm`, stratification range ≈ 120–250 mm.**

## 4. Outcome 1 — timing coupling (`experiments/timing_coupling.py`)

Does `[separation, closing speed]` predict CA motion state (speed / hold-vs-go), **within subject,
timestep-wise**? Prices the proposed model input before a capture is designed around it.
Both §23 confound guards are **mandatory**:

- **de-tautologized target** — CA speed largely dodges the touch-geometry tautology that hit
  *position*, but it can still covary with time-to-contact, which *is* touch-geometry-determined.
  Check explicitly and report the shared variance, as the +0.92 / 89 % endpoint decomposition did.
- **within-subject blocking** — a pooled fit's neighbours are mostly same-subject, so a pooled R²
  measures per-person means. OLS **and** kNN, so a null is not a hidden nonlinearity.

R² per subject and pooled-with-blocking, always **alongside output dispersion**, so "R² ≈ 0" reads
as *nothing to explain* rather than *the fit failed*.

**Falsification:** within-subject R² ≈ 0 *while CA speed dispersion is genuine* kills the 2-channel
input spec. Named fallbacks: a richer input (observed acceleration; early-approach features via
hindsight relabeling), or an explicit statement that the timing claim is not reachable this way.

---

## 5. What this study CANNOT establish (carry verbatim into §25)

- **Cannot establish correction / placement content.** Both ends were pinned (CA to a fixed
  reference, OA converging on a pre-declared point, standoff clamped), so the OA-driven *variation*
  of the correction is near-floor **by construction**. A null is predicted by the protocol —
  evidence about the corpus, not about the architecture. Do **not** report it as "the KMP has no job".
- **The commit pose here is world-pinned, not fist-derived.** The reframe is an **approximation** of
  the new geometry. Numbers carry that mismatch: good enough to parameterize, **not comparable to any
  track-D number** (which additionally carries an unquantified Vicon→robot-base registration term).
- **A positive timing result does not substitute for the track-D pilot gate.** Any coupling found
  here belongs to a **human** CA under a **pre-declared** meeting point. Operator lag hits the
  hold/go decision directly and does not decay with speed.
- **Cannot price the registration residual or operator lag** — both robot-side, unrecorded here.
- **Corpus fatigue; the multiple-comparisons budget is spent.** This corpus has already been mined by
  the 5-subject LOSO, the person-curve ablation, the `[pos]` vs `[pos,vel]` ablation, the §22
  offset/scale decomposition and the §23 reactive-content audit. Anything found here is
  **hypothesis-generating, not confirmatory**.
- **Does not reopen the GO verdict, §22, or §23.** This is a re-scoring of the same corpus under a
  different seam, not a correction to them.

## 6. Build discipline

`experiments/dataset_fistbump.py` and `eval/score.py::score_prediction_fullrot` are **not modified**
— every prior track-C number must stay reproducible. New code is siblings only:
`frames/commitrel.py`, `experiments/dataset_fistbump_commitrel.py`,
`experiments/validate_frames_commitrel.py`, `experiments/commit_geometry.py`,
`experiments/timing_coupling.py`, `experiments/loso_commitrel_ablation.py`, plus an **additive**
`eval/score.py::score_correction`. Regression check: re-running
`experiments/loso_scaling_ablation.py` must reproduce `notes/fistbump_loso/scaling_ablation.json`.
