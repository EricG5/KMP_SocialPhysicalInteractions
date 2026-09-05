# ROS2 port of the KMP — investigation plan

**Status: M0 and M1 BUILT AND GATED (2026-08-21). M2-M4 remain lab tasks.**
See **BUILT SO FAR** immediately below; the rest of the document is the plan those
milestones were built against, with Q2/Q3/Q5 now carrying results.

**Written 2026-08-21 in the offline workspace.**
Nothing here has been run against hardware; the recon below *was* run, against the two ROS2
trees on this machine (`~/Devel/lbr-stack/src`, `~/Devel/ros2_ws/src`) and against `kmp_core/`.

**Workspace boundary (CLAUDE.md).** The node is built in the **ROS2 workspace**. This document
is the outbound spec — the same role `HARDWARE_CHECKS_FIRST_HOUR.md` and
`LIVE_TRIAL_PROTOCOL.md` play. The flow stays one-directional: **fit here, ship a frozen model
artifact, the node only predicts.** No live topic subscription from analysis code, no symlink
back into the ROS2 tree.

---

## BUILT SO FAR (2026-08-21)

**M0 and M1 are done, offline, and gated. No robot was involved and none is needed for either.**

### In this workspace

| what | where | gate |
|---|---|---|
| **Deployment runtime** — predict-only KMP, live featurizer, gate latch, commit frame, state machine. numpy+scipy only; **no import from `experiments/`, `eval/`, `frames/` or `kmp_core/`** | `kmp_runtime/` | bit-equivalent to `kmp_core` (mean 8.9e-16, sigma 2.8e-14) and **112x faster** (1.43 ms -> 0.015 ms) |
| **Artifact exporter** — fits and freezes `.npz` + `.json` | `experiments/d2_export_model.py` | **cache gate: reproduces `notes/d2/predictions/*.npz` to 1e-12 m over 37 525 frames / 290 takes**, ungated and gated arms, on all five folds |
| **Causal-derivative check** | `experiments/d2_causal_check.py` | see Q2 below |
| **Replay fixture exporter** — 30 takes, native 240 Hz, spread across all five bodies by a declared rule | `experiments/d2_export_replay.py` | `CommitFrame` asserted against the offline frame to 1e-12 on every take |
| **Streaming pipeline gate** | `experiments/d2_pipeline_gate.py` | see Q5 below |
| **Vendor sync** | `experiments/vendor_sync.py` | `--check` reports drift; 27 files tracked |

Six artifacts exported: five LOSO folds (for gating) plus **`kmp_d2_deployment`** — all five
bodies, **QC-admitted takes only (257/290)**, because §86 says apply the gate to *training*.

### In `lbr-stack/src/kmp_handler/`

A new ament_python package: vendored runtime (sha-pinned), the ROS2 node, the artifacts, the
replay fixtures, launch, config, README, and 11 tests. **Builds under Humble; node verified
publishing 2871 commands over a replayed session**, states cycling `hold` -> `armed`, covariance
and command-speed streams live. `python3 -m pytest test -q` needs no ROS and no robot.

⚑ **The node is deliberately not remapped onto `/lbr/kuka_clik_controller/target_frame` in the
launch file.** Pointing a replay at a real arm should be a deliberate act.

### Three findings that came out of building it

1. **The §57 gate opens with a step.** When the latch fires, the commanded correction jumps from
   zero to the model's output in **one frame**: median **4.8 mm**, p90 14.4 mm, **max 35.6 mm**
   (= 8.5 m/s instantaneous). On **24 of 30 takes the step lands before the
   demonstration-defined approach window opens**, so §71's x4.3 RMS-jerk figure never scored it.
   Offline this is invisible — the gate is a multiply on an array. Live it is a discontinuity the
   arm must track.
   ⚑ **PRICED 2026-08-26 (§115.1): the step is real but it is NOT what drives the jerk.** The D3
   preflight measurement windows from the latch frame onward, so the step *is* inside it —
   dropping the first 3 frames moves the ratio from **×11.37 to ×11.36**. The roughness is spread
   through the approach, not concentrated at the latch. **The step still has to be tracked; it is
   just not the thing check 1 will fail on.**
2. **The CLIK clamp binds on the demonstration too, and that breaks the control.** Gate-arming to
   contact, over 30 takes: the KMP commands above 0.3 m/s on **13.3 %** of frames, the
   **demonstration on 5.4 %**. So `HARDWARE_CHECKS_FIRST_HOUR` check 1's plan to replay the
   demonstration as its control is **not clean at 0.3 m/s** — both arms get clipped. Raise the
   limit for both or report both as clipped; a clipped model against a clipped control measures
   the controller. ⚑ The method reconciles with a frozen number: on §92's 100 ms window the
   ratio is **1.28x** against §92's own **1.32x**.
3. **A sentinel value collided with real data, and the gate caught it.** The first replay-fixture
   build encoded "no closing-speed measurement" as `-1.0` and clamped negatives to zero — which
   silently corrupted every frame where the fist was genuinely **retreating**, i.e. 42 % of takes
   near contact (§92). It showed up as a 0.5 mm divergence against the streaming pipeline. **The
   pipeline was right and the fixture was wrong.** Validity is now a separate mask. This is §77's
   pattern in new costume: not a wrong formula, a wrong encoding.

### What M0/M1 did NOT settle

Q1 (capture clock) and Q4 (live registration + commit derivation) are untouched — both need the
lab. Q3 needs the arm. **The offline half is done; the blockers are exactly where the recon said
they were.**

---

## Verdict up front

**Yes — live-streamed input → KMP → robot command is feasible, and the KMP inference is the
easy part.** The three things that will actually cost time are *not* the model:

| # | Blocker | Why it bites |
|---|---|---|
| **B1** | **The live mocap bridge stamps ARRIVAL time, not the capture clock** | `vicon_bagger.py:407` uses `self.get_clock().now()`, and the frame-counter monitor at `:352–379` is commented out. D2-5 is explicit: *never compute velocity on the arrival clock* — it yields 70 m/s for a 2.6 m/s hand. **The closing-speed channel is the entire timing contribution.** The `/observed_skeleton` node that reconstructed the capture clock from the mod-256 frame counter is **not in either workspace on this machine.** |
| **B2** | **The CLIK controller will clip the KMP's commanded speed** | `controllers.yaml:198` sets `max_linear_velocity: 0.3` m/s. The gated KMP's commanded `v_peak` is **0.284 m/s pooled and 0.391 m/s on D2_01** (`notes/d2/contact_velocity.json`). The demonstration's own peak is 0.216 m/s — **the demo replays fine and the model does not.** On top of that, `filterTargetFrame()` integrates a clamped twist and `computeTargetConfiguration()` applies a joint-space IIR at `clik_filter_alpha: 0.5`. This is §71's trap made concrete: *a heavily filtered controller passes a jerk plot by discarding the command.* |
| **B3** | **The offline featurizer is non-causal in one place** | `closing_speed_d2` (`frames/commitrel.py:265`) differentiates with `np.gradient` — a **centred** difference over the whole take. Online you get a backward difference only. Small (half a sample ≈ 2.1 ms at 240 Hz) but it sits directly on the gate threshold and on the launch-timing number, which is where the claim lives. |

Everything else is either already built in the ROS2 tree or is ~200 lines of node.

---

## What the recon found

### The command path already exists, end to end

```
KMP node  ──PoseStamped──▶  /lbr/kuka_clik_controller/target_frame
                                   │  filterTargetFrame()   ← velocity clamp 0.3 m/s
                                   │  computeTargetConfiguration()  ← CLIK, dt 0.1, it_max 50
                                   │  joint IIR, alpha 0.5
                                   ▼
                            LBRJointPositionCommand  ──▶  FRI
```

Precedent: `learning_from_demo/src/eBIP_6D.cpp:38` publishes exactly this message to exactly this
topic. **Nothing new has to be written on the command side** — the KMP node is a drop-in producer
of the same `PoseStamped`.

### There is already a working template for "learned model as a ROS2 python node"

`intprim_handler/intprim_handler/eBIP_interface.py` (390 lines) is structurally the node we
need: loads a fitted model at startup, is armed by a `/keyboard` `Char`, steps a model at a timer,
publishes the inferred controlled pose. It currently drives the model from a **recorded CSV
played back on ROS time** rather than from live mocap — which is not a limitation, it is
**milestone M1 already built for a different model.** Copy the pattern; do not copy the file.

### Live mocap → ROS exists but in the wrong shape

`data-bridges/data_bridges/viconVr_bridge.py` deserialises the Vicon PC's UDP protobuf and
republishes as `/tf` (`TFMessage`) plus a `PosEulerStamped` observed-agent topic.
`vicon_bagger.py` writes `/vicon/<Body>` `TransformStamped` **straight into a bag**, not to a
topic. Neither reconstructs the capture clock (**B1**).

### The runtime surface of the KMP is tiny

Measured on this machine (`N=120` reference points, `D=6` output, `I=4` input — the shipped
config):

| operation | latency | headroom at 240 Hz |
|---|---|---|
| `fit` (offline, once) | 235 ms | n/a |
| `predict_mean` as written | 1.43 ms | **2.9×** |
| `predict_mean_var` as written | 1.77 ms | **2.3×** |
| `predict_mean`, vectorised + `KinvY` cached at fit time | **0.015 ms** | 280× |

**Latency is a non-issue even with zero optimisation.** The 100× available from vectorising
`_k_row` is there if wanted — because `gaussian_block` is `k(sa,sb)·I_D`, the eq.21 mean collapses
to a weighted sum of a cached `Kinv @ Y`. Note this only if profiling ever says so; it is not on
the critical path.

Dependencies are **numpy + scipy only**, and ROS Humble here is Python 3.10.12 — the same
interpreter this workspace runs. No packaging problem.

---

## The seam: fit offline, ship a frozen artifact

**What must move into the ROS2 workspace:**

| from | what | note |
|---|---|---|
| `kmp_core/kmp.py` | `predict_mean`, `predict_mean_var` | |
| `kmp_core/kernel.py` | `gaussian_block` | |
| `frames/commitrel.py:197` | `commit_frame_d2` | frame construction at commit |
| `frames/commitrel.py:265` | `closing_speed_d2` | **must be replaced by a causal variant — B3** |
| `experiments/features_d2.py:97` | the **input half only** of `featurize_take` | `sep = (p_fist − p0) @ R_base`; `X = [sep, TAU·v_close]`, `TAU = 0.1` |
| `experiments/d2_deadband.py:72` | the `"gate"` branch of `apply_variant` | `armed = cumsum(closing > 0.10) > 0` — **already causal, a pure latch** |
| `eval/d1_arrival.py:85` | `to_base` | commit-frame displacement → base position. **The rotation is not optional** — omitting it is the axis permutation that took D1 gate 3 from FAIL to PASS |

**What must NOT move:** `gmm_gmr.py`, `em_gmm`, `correspondence_gmr_reference`,
`subsample_hold`, all of `eval/`, all of `experiments/` scoring. None of it runs online.

**The artifact.** One `.npz` + one `.json`, produced by a new `experiments/d2_export_model.py`
in *this* workspace:

```
kmp_d2_<fold>_<date>.npz     ref_inputs (N,I)  ·  Kinv_Y (N*D,)  ·  Kinv2 (N*D,N*D)
                             ref_sigma (N,D,D) ·  kh  ·  D  ·  I
kmp_d2_<fold>_<date>.json    TAU 0.1 · GATE_C 0.10 · SETTLE_WINDOW "at_switch"
                             training subjects · git sha · fit-time hold policy
                             h_tool 0.378 (interaction prop, NOT 0.1865) · h_base · DH
```

⚑ **Carry `h_tool` in the artifact and assert it at node startup.** Crossing the registration
tool's 0.1865 with the demo path is a silent 191 mm offset (D2-9 #12) and it is exactly the class
of error this project keeps finding.

⚑ **The node must carry `predict_mean_var`, not just the mean.** After §91 the estimator's
*only* remaining unique claim is calibrated uncertainty. A node that ships the mean alone ships
the half of the KMP a k-NN matches.

---

## Node design

**One node, one state machine.** The KMP owns `commit → contact` and nothing else (§32).

```
IDLE
  └─ DMP reports commit reached ─▶ SETTLE (collect `at_switch` window)
       └─ LATCH  p0 = median achieved-FK EE position over the settle window
                 R_base = commit_frame_d2(p0, p_fist_at_commit, up_base)
                 R_commit = mean EE attitude over the same window
          ─▶ HOLD  (gate not armed: publish p0 unchanged — this is `hold`, the correct output)
               └─ closing speed > 0.10 m/s once ─▶ ARMED (latched, never disarms)
                    └─ PREDICT at mocap rate:
                         sep      = (p_fist − p0) @ R_base
                         v_close  = causal derivative on the CAPTURE clock
                         mu, Sig  = kmp.predict_mean_var([sep, TAU·v_close])
                         pose     = to_base(mu[0:3], p0, R_base),
                                    R_commit * from_rotvec(mu[3:6])
                         publish PoseStamped
                    └─ F/T contact ─▶ hand back to DMP retreat
WATCHDOG (any state): mocap stale > N ms ─▶ freeze at last command, log, do not extrapolate
```

Three design notes that are decisions, not details:

1. **Publish the commit pose during HOLD, not nothing.** The hold is *in* the training segment by
   design (D2-9 #2). Publishing `p0` is what the model was fitted to output there.
2. **The gate is a latch and reads the INPUT only.** That is what makes it a deployment state
   machine rather than an output filter, and it is why it cannot be fooled by the bias it
   suppresses (§57).
3. **The eq.26 covariance is a live competence monitor, not a logged number.** §71 gives a usable
   operating point — **79.7 % detection at 10 % false alarms**. Wiring it to a freeze/slow
   behaviour converts the paper's calibrated-uncertainty claim into a *demonstrated* one. This is
   the single highest-value thing the port can add that offline work cannot.

---

## The five questions the investigation has to answer

Each has a procedure and a gate. **Q1–Q3 are blocking; Q4–Q5 are the interesting ones.**

### Q1 — Can the live stream deliver a usable capture clock? *(blocker B1)*

**Procedure.** Find the node that produced `/observed_skeleton` for D2 (it is on the lab/Vicon
host, not on this machine). Establish whether it publishes live or only into a bag. Then, on a
5-minute idle recording with a hand moved through a normal approach: compute the `dt`
distribution on `header.stamp`, and compute the median `t_bag − header.stamp`.

**Gate.** ⚑ **If median latency reads ≈ 0, `header.stamp` IS arrival and the capture clock was
never reconstructed** (D2-5). That is unrecoverable after the fact and the two look identical
in-bag. Pass = `dt` median 4.167 ms with the same one-frame-above-20 ms cleanliness D2 has;
fail = fix the bridge before anything else, because the timing claim rides on this channel.

**If it cannot be fixed:** the fallback is a causal low-pass on the closing-speed channel priced
as an ablation — **and that re-opens §62**, whose whole finding is that the closing-speed
advantage collapses under degraded sensing. Do not adopt it silently.

### Q2 — Does the causal featurizer reproduce the offline one? *(blocker B3)*

**Procedure.** Replay 30 cached takes (`notes/d2/predictions/*.npz`, spread over all five
subjects and over `d_realized`/δ) through the *node's* featurizer, offline, no robot. Compare
per-frame against the cached offline `X`.

**Report:** max |Δsep| (should be exactly 0 — same arithmetic), max |Δv_close|, the shift in the
**gate arming frame**, and the shift in **launch time**.

**Gate.** Launch-time shift ≤ 5 ms and gate-arming shift ≤ 2 frames. ⚑ **State the ~25 ms
cross-stream ceiling (D2-5) beside any number this produces** — a 2 ms difference is below the
corpus's own resolution and must not be reported as if it were resolved.

**RESULT (2026-08-21): PASSES, and `span=3` is frozen into the artifact.**
Over all 290 takes at native 240 Hz, against the LOSO artifact for each take's own subject:

| span | gate arms within 1 frame | median arm shift | launch <= 4.2 ms | arm flips |
|---|---|---|---|---|
| 2 (plain backward diff) | 245/290 | +0.0 ms | 267/290 | 0 |
| **3 (matched span)** | **288/290** | **+4.2 ms** | **281/290** | **0** |
| 5 | 49/290 | +8.3 ms | 221/290 | 0 |

`span=3`'s median +4.2 ms is exactly the expected group delay of a 3-sample backward slope, and
it is **one frame — six times below the 25 ms ceiling**. Three takes show a ~330-360 ms *launch*
shift; ⚑ **those are the launch METRIC dithering, not the command.** On all three the commanded
path differs by <= 3.5 mm while the correction dwells 29-38 ms inside the 9-11 mm band around the
10 mm launch threshold, so a one-frame delay makes the metric pick the next sustained crossing.
**Carry this into the live trial: quote launch time with the dwell attached.**

**This is a port-equivalence check, not a corpus re-mine.** It compares node output against
cached offline output on the same takes; it makes no claim about the corpus, so it does not
spend the multiple-comparisons budget. Say so in the write-up.

### Q3 — What does the controller do to the command? *(blocker B2)*

**This is `HARDWARE_CHECKS_FIRST_HOUR.md` check 1, and the port is what makes it runnable.**
The replay node from Q2 is the instrument.

**Procedure.** Replay 10 cached *commanded* trajectories to `/lbr/kuka_clik_controller/target_frame`
against a stationary target, no human. Log commanded pose and executed pose (FK from measured
joint state) at full rate.

**Compute, in this order:**

| quantity | expected trouble |
|---|---|
| commanded `v_peak` vs `max_linear_velocity` **per take, per fold** | 0.284 m/s pooled, **0.391 m/s on D2_01**, against a 0.3 m/s clamp |
| executed RMS jerk ÷ commanded RMS jerk | ⚑ **the ×4.3 / 126 m/s³ here is D2 at 60 Hz.** The shipped D3 model commands **×11.4 the demonstration at 240 Hz** (worst ×41.6) — §115.1. The ratio is rate-dependent; carry the rate |
| executed-vs-commanded position error over the approach window | where the filter's cost shows up |
| the same three, for the **demonstration's** own trajectories | **the control** — but ⚑ **it is not a clean one**: measured 2026-08-21, the demonstration itself commands above 0.3 m/s on **5.4 %** of frames at 240 Hz (the 0.216 m/s in §92 is a 100 ms-windowed, axis-projected figure, not an instantaneous 3-D speed). Both arms get clipped. Raise the limit for both, or report both as clipped |

⚑ **Frozen reading rule — AMENDED 2026-08-26 by its own negative control (§115.2).** It read:
`clik_filter_alpha: 0.5` discards the command, *"which shows up as position error, not as jerk."*
Run against a deliberately over-filtered stream, `exports/kmp_runtime/preflight/score_executed.py`
returns **jerk ratio 0.02 with 0.7 mm of tracking error** — a low-pass strips the high-frequency
content while barely moving the **path**. ⛔ **Sub-millimetre position error does not exonerate a
controller; the RATIO is the finding.** Position error separates a *filter* from a *lag or a
saturation*, and only the second shows up in millimetres. **Read both, ratio first.**

⚑ **And run the demonstration as the control.** Without it, "the arm cannot execute this" and
"this controller cannot execute anything at this speed" are the same number. That is §77's
pattern and it will fire here if the control is skipped.

**If the clamp binds:** raising `max_linear_velocity` is a **safety-envelope change**, not a
tuning knob, and it is not this workspace's to make. Record the number, hand it to whoever owns
the envelope. Note the interaction with §92 — the arm already arrives stopped; a clamp that bites
at peak makes the phase fault *worse*, not better, and would show up live as an even flatter
terminal approach.

### Q4 — Is the commit frame constructible live, with the same numbers?

Everything `commit_frame_d2` needs is available before the arm moves — but each term has a live
provenance question:

| term | offline source | live source | risk |
|---|---|---|---|
| `p0` | achieved FK, median over `at_switch` | FK at mode switch, same window | settle-window length must match the artifact's `n_settle_samples` or the origin moves |
| `p_fist_at_commit` | mocap at commit | mocap at commit | needs Vicon→base registration **live** |
| `up_base` | `meta['up_base']` | static, base +X | trivial |

⚑ **Registration is the one that will be forgotten.** Track-D invariant 3: it is a direct
additive bias on the *output*, it dies on any bump to the arm or cameras, and there is no
automatic link. The node must **read the registration from a parameter/static TF, log which one
it used, and refuse to run if it is missing** — not silently assume identity.

**Check:** with the arm parked at a known commit and a marker at a known point, assert the node's
computed `sep` against a tape measure. This is the D2-3 lesson in live form — applied inverted,
the registration leaves fist and EE **1.47 m** apart *and every other check still passes*.

### Q5 — Does the whole loop reproduce a recorded take?

**The end-to-end equivalence test, and the real deliverable of the investigation.**

**Procedure.** Feed a recorded take's mocap stream into the node at true rate (a bag replay on
`/observed_skeleton` or equivalent), with the robot in simulation or the command captured but not
executed. Compare the node's published `PoseStamped` sequence against the cached offline
prediction for that take, frame by frame.

**RESULT (2026-08-21): the offline half PASSES at 2.8e-14 m** over 30 takes / 20 818 frames,
with **zero** gate-latch and validity mismatches (`experiments/d2_pipeline_gate.py`). The
remaining half — replaying through the *node* rather than the pipeline — is
`kmp_handler/test/test_replay_equivalence.py`, which passes at the same tolerance.

⚑ **Two gates, and neither substitutes for the other.** The fixture's expectation is computed by
the same runtime, so this one **cannot catch a wrong formula** — the export cache gate does that,
against numbers frozen before any of this code existed. What this one catches is
**streaming/batch divergence in the stateful parts**: the gate latch, the derivative buffer, the
last command. Nothing else in the workspace exercises those.

**Gate.** Max per-frame position difference **≤ 0.5 mm** on the approach window (the corpus's own
noise floor), with any residual attributable to Q2's derivative difference. Report `on-face %`
computed on the node's output against the cached value — **it must be identical, not close.**

**If it does not reproduce:** the difference is a port bug, not a modelling finding. Do not
re-tune anything.

---

## Milestones

| M | Deliverable | Proves | Needs |
|---|---|---|---|
| **M0** ✅ | `experiments/d2_export_model.py` → six gated artifacts; loader asserts sha, `h_tool`, `tau`, `gate_c`, covariance presence | the seam is clean and one-directional | **DONE 2026-08-21** |
| **M1** ✅ | `lbr-stack/src/kmp_handler` — node, vendored runtime, 30-take replay fixture, 11 tests, builds under Humble | Q2, Q5 | **DONE 2026-08-21** |
| **M2** | Node driven by **live mocap** instead of the file; commit latch + gate state machine; watchdog | Q1, Q4 | live Vicon; **Q1 may block** |
| **M3** | Command published to the CLIK controller, arm moving, **no participant** | Q3 | robot, safety envelope, `HARDWARE_CHECKS` check 1 |
| **M4** | Covariance wired to a freeze/slow behaviour; F/T contact detection ending the segment; DMP handoff both ways | the live competence-monitor claim | M3; F/T detector re-validated against a **rigid prop** (D2-8 — it was tuned on two compliant human fists) |

**M0 and M1 are entirely offline and unblocked.** They are also where the port's real risk lives
(does the node reproduce the cached numbers?), so they are worth doing before any lab time is
booked. M2–M4 are lab tasks.

---

## What NOT to do

- **Do not re-fit anything in the node.** The node predicts. Fitting stays here, versioned here,
  with the LOSO folds intact. A model fitted on the lab machine is not the model in the paper.
- **Do not re-tune hyperparameters to make the live system look better.** `n_ref` is 120, `kh` is
  the median heuristic, the gate is 0.10 m/s. Changing any of them makes every offline number in
  §45–§98 a different experiment.
- **Do not "fix" the terminal-velocity fault in the node.** §98 parked the three recovery routes
  for the next corpus, by explicit decision. A live tweak that makes the arm drive harder into
  contact is an unmeasured change to the thing the write-up is about. ⛔ **Never write that a
  faster meet reads better — nobody has measured it.**
- **Do not build a bag reader for D2 in the ROS2 workspace either.** The export is still the
  interface; the node's *input* is a live stream, its *model* is a frozen artifact.
- **Do not let the node smooth its own output to pass a jerk check.** Smoothing is a change to
  the output parameterisation, and §94.4 binds: *a metric set validated on one family of models is
  not thereby validated on another.* If the command is smoothed, `on-face %` is re-scored on the
  smoothed trajectory before anything is quoted.

---

## Open, and honestly out of scope here

- **The commit-derivation machinery** (`/commit_event`, `/commit_derivation`, the α rule, the
  reachability cap and remedy walk) is **not in either workspace on this machine.** The KMP node
  consumes its output; someone has to point at where it lives. If it only ever existed inside the
  capture node, deployment needs it factored out — that is a capture-side task and it is on the
  critical path for M2.
- **α's functional form is still falsified** (D2-6) and the re-freeze is a capture-side decision.
  The node inherits whatever rule the commit derivation implements; it must **log the rule and
  the α it ran with**, so a live session can be attributed later.
- **The safety envelope** is not this workspace's and is not the node's. The watchdog above is a
  liveness guard, not a safety case.
