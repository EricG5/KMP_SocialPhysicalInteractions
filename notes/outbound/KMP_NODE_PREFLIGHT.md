# KMP node — preflight, first hour, NO participant in the room

**OUTBOUND. Both checks ask the same question, and it is the one offline work structurally
cannot answer: ⚑ COMMANDED ≠ EXECUTED.** Every number in the evaluation describes a *command
stream*. Whether the arm reproduces it is a hardware fact.

⛔ **Do not run a participant session before both checks pass.** Check 2 in particular decides
whether a known behaviour is a **disclosure** or a **defect**.

---

## Check 0 ✅ **DONE 2026-08-26 — streaming gate PASSES on the D3 artifact**

| | |
|---|---|
| fixture | `exports/kmp_runtime/replay_d3/` — **48 takes, 8 bodies, 23,650 frames** |
| leakage | each take replayed against the **LOSO fold artifact that never saw it** |
| population | ⛔ bump takes only — cell A is an abort and never reaches the prop |
| max \|Δ correction\| | **1.82e-14 m** |
| max \|Δ EE, base\| | **1.85e-14 m** (tol 1e-12) |
| gate-latch mismatches | **0** |
| validity mismatches | **0** |

Artifact: `notes/d3/pipeline_gate_d3.json`. Reproduce with
`python3 -m experiments.d3_pipeline_gate`.

⚑ **It found one thing that changes check 1.** See the clamp row below.

⚑ **What it catches that nothing else does:** a gate latch that resets on a dropout, a derivative
buffer that differentiates across a gap, a last-command that goes stale. Every other script in
the offline workspace computes whole-take arrays; a batch and a streaming pipeline can agree on
every intermediate array and still differ, because only one of them carries state.

---

## Check 1 — is the commanded jerk executable?

⚑ **The target changed. The ×4.3 this document carried is a D2 number** (§71), measured at
**60 Hz** with the *centred* featurizer on the *ungated* prediction, and quoted with no rate
attached. The node ships a **D3** model. Re-measured on the stream the node actually commands —
causal, gated, 240 Hz, armed window, 48 replay takes:

| rate | median | p90 | worst |
|---|---|---|---|
| **240 Hz (the node's own)** | **×11.4** | ×16.8 | **×41.6** |
| 120 Hz | ×7.8 | ×12.5 | ×18.2 |
| 60 Hz *(D2's rate)* | ×9.8 | ×17.3 | ×20.3 |
| 30 Hz | ×6.4 | ×12.9 | ×21.2 |

⚑ **Jerk is a third derivative and its ratio is NOT stable across sampling rates** — the
decimation *phase* alone moves it 2–3×, which is why 120 Hz reads lower than 60 Hz.
**Quote the rate with the number or the number means nothing.** ⛔ The cross-corpus D2-vs-D3
comparison is not resolvable at this precision; what *is* solid is that **every D3 rate exceeds
D2's 4.3**, consistent with §112's 1.36× peak speed.

**Setup:** no participant. Replay `exports/kmp_runtime/preflight/check1.npz` — 6 takes, declared
by rule (both jerk extremes, worst clamp exposure, the median) — through the node; command the
arm; log the executed EE.

**Score:** `python3 score_executed.py check1.npz executed_check1.npz`.

### ⚑ FROZEN READING RULE — AMENDED 2026-08-26 by its own negative control

The rule read *"a clean jerk trace beside a large tracking error is a failed check."* Run against
a deliberately over-filtered stream, the scorer returns **jerk ratio 0.02 with 0.7 mm of tracking
error** — a low-pass strips the high-frequency content while barely moving the **path**.

⛔ **Sub-millimetre position error does not exonerate a controller.** Corrected signatures:

| | |
|---|---|
| ratio ≈ 1, small error | the arm reproduces the command, jerk included |
| **ratio ≪ 1, small error** | the controller is **filtering** — position error cannot see it, **the ratio is the finding** |
| ratio ≈ 1, large error | a lag or a **saturation** — check the clamp column and the time alignment first |
| ratio ≪ 1, large error | both |

**Also record:** the **0.3 m/s CLIK clamp**. ⚑ **On the D3 model this is worse than the D2 figures
this document first carried: worst commanded 15.75 m/s (was 8.54), 48 of 48 takes exceed the
clamp, median 12.8 % of frames (was 5.1 %) — roughly 2.5× more exposure.** ⛔ Do not read the
better on-face numbers as a gentler command stream.
⚑ `KmpPipeline(max_command_speed_mps=None)` reports rather than clamps — **keep it that way for
this check**, so you measure the real command, then decide.

**Outcome:** if the arm cannot execute the command, the fix is capture-side or controller-side.
⛔ It is **not** a reason to re-tune the model — nothing in this project re-tunes for deployment.

---

## Check 2 — does the commanded back-off at contact survive a compliant arm?

**Setup:** no participant. Drive the arm to contact against a fixed surface at the commit pose,
then replay `exports/kmp_runtime/preflight/check2_abort.npz` — **all 32 cell-A aborts**, over
`[t_commit, t_abort + 4 s)`.

⚑ Built from `d3_post_window`, **not** the loader: `load_d3` cuts contact-exclusive and for an
abort "contact" **is** the withdrawal, so the behaviour under test is not in the training window
at all.

**Measure:** the executed motion through the last ~100 ms before contact, and the executed motion
after `k_abort`.

**Two commanded behaviours to check against execution:**

| | commanded | question |
|---|---|---|
| **terminal velocity** | arrives at **0.02 m/s** against a demonstrated 0.145, with **3.7 mm** of back-off before contact | does a compliant arm still back off, or does compliance absorb it? |
| **abort advance** | keeps closing **11.0 mm median, 45.8 mm worst** toward the withdrawing fist (on §109's commit-frame +X axis: **18.2 / 63.4 mm**), where the demonstration never exceeds 3.5 mm | does the arm execute that advance? |

⚑ **The advance figures above are the GATED, CAUSAL, 240 Hz COMMAND over all 32 aborts.** §109's
15.1 / 58 mm is the **ungated, centred** prediction at 30 Hz over a probe subset. Different
quantities — and the command is the slightly worse of the two. ⛔ Do not quote one as the other.

⚑ **This check decides how the terminal-velocity finding is written.** If compliance absorbs the
back-off, it is a **disclosure** — a property of the command stream that does not reach the
person. If the arm executes it, it is a **defect** and the live protocol needs a mitigation
before anyone is in front of it.

⚑ **The abort advance is the safety-relevant half.** It is small in absolute terms and the human
is moving away, so the gap is opening — but the *direction* is wrong and it must be measured
rather than argued.

---

## What the offline work already settled, so you do not re-check it

| | |
|---|---|
| hold-phase creep | **0.00 mm** in the gated configuration — the gate fixed it at zero cost |
| return-to-commit on abort | **82 %** of aborts within 2 s — falls out of the hold region |
| smoothness vs a k-NN | **3–6× better** commanded RMS jerk |
| hold-subsampling policy | **not load-bearing** — 24× decimation moves placement 0.57 mm |
| the covariance | a **distance-to-support meter** (ρ = +0.93), ⛔ **not** an error predictor and ⛔ **not** an abort detector |

---

## ⛔ Out of scope for preflight, and for this node

- **Any absolute tolerability claim.** Positional task tolerance is still unmeasured, so every
  D3 gate is a **margin over a baseline**, never a millimetre bar.
- **Re-tuning anything.** Hyperparameters are frozen from D1 and carried through D2 and D3
  unchanged.
- **A per-subject calibration in the model path.** The body reaches the model through exactly one
  channel — the observed fist trajectory in the commit frame. A calibration file is not licence;
  that is the forbidden enrollment path wearing a new name.
- **Changing the prop.** It re-defines the contact face and invalidates every measured contact
  offset. ⚑ Use the same prop through development and deployment.
