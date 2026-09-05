# KMP node — implementation handoff to the robot ROS2 workspace

**Written 2026-08-26 in the offline evaluation workspace. OUTBOUND: copy this, `kmp_runtime/`
and the model artifact into the robot workspace. Nothing here reads back.**

Companions: `KMP_NODE_KEY_VALUES.md` (the numbers, one page) and
`KMP_NODE_PREFLIGHT.md` (what to check in the first hour, no participant).

---

## 1. What you transplant, and what you write

### ⚑ Transplant as-is — `kmp_runtime/` (4 files, ~100 KB, pure numpy)

| file | what it is |
|---|---|
| `kmp_runtime/model_io.py` | load/save the frozen artifact; **verifies `h_tool` on load** |
| `kmp_runtime/predict.py` | the KMP evaluation — `predict_mean`, `predict_var_trace` |
| `kmp_runtime/features.py` | commit frame, causal closing speed, gate latch, settle window |
| `kmp_runtime/pipeline.py` | **the whole decision state machine** |
| `exports/kmp_runtime/replay_d3/` | 48-take streaming fixture — **no robot needed** |
| `exports/kmp_runtime/preflight/` | the command streams and scorer for hardware checks 1 and 2 |

⚑ **It has no `rclpy`, no topics and no clock of its own — every time-like quantity is passed
in.** That is deliberate: it is what let the entire decision logic be gated offline against a
replay fixture, so **the node you write has nothing left to verify**.

**Dependencies: `numpy` and `scipy` only.** No sklearn, no torch, no this workspace.

### What you write — a thin wrapper, and it should stay thin

```python
from kmp_runtime.model_io import load_model
from kmp_runtime.pipeline import KmpPipeline

model = load_model("<share>/kmp_d3_deployment")          # .npz + .json
pipe  = KmpPipeline(model, max_command_speed_mps=None)   # see §6 on the clamp

# --- DMP reports the arm has arrived at commit ---------------------------
pipe.begin_settle()
# ... for each FK sample during the settle window:
full = pipe.push_settle(p_ee, q_ee)     # returns True when the window is full
pipe.latch(p_fist_at_commit, up_base)   # freezes the commit frame

# --- every mocap frame from then until contact ---------------------------
cmd = pipe.update(t_native, p_fist)     # -> Command
#   cmd.p_base   (3,) commanded EE position, BASE frame
#   cmd.q_base   (4,) commanded attitude — the LATCHED commit attitude, xyzw
#   cmd.state    IDLE | SETTLE | HOLD | ARMED | DONE
#   cmd.valid    False on a stale/invalid input — HOLD THE LAST COMMAND
#   cmd.var_trace  eq.26 predictive variance (competence monitor, §5)

# --- F/T reports contact -------------------------------------------------
pipe.contact()                          # -> DONE; hand back to the DMP
```

---

## 2. The state machine — and three behaviours that are decisions, not details

```
IDLE ──DMP reports commit reached──▶ SETTLE  (collect the at_switch window)
                                        │ window full
                                        ▼
                                      HOLD    gate closed: command = commit pose
                                        │ closing speed > GATE_C, ONCE (latching)
                                        ▼
                                      ARMED   command = commit + KMP correction
                                        │ F/T contact
                                        ▼
                                      DONE    hand back to the DMP
```

1. ⚑ **HOLD commands the commit pose — not "nothing".** The hold is *inside* the training
   segment by design, so commanding `p0` is what the model was fitted to output there.
   Publishing nothing leaves the previous command latched, which is a different system.
2. ⚑ **A stale or invalid input never arms the gate and never moves the arm** — it holds the
   last command. ⛔ Treating a dropout as *"closing speed 0"* silently holds the gate shut;
   treating it as a fresh sample differentiates across the gap and can fire it spuriously.
3. ⚑ **Orientation is NOT learned.** The output is a 3-D **position correction only**. §61 found
   the orientation channel to be a stereotyped profile (~0.3° added on a 3.4° correction), so the
   node **holds the latched commit attitude**. ⛔ Inventing an orientation output here is a model
   none of the tables cover.

⚑ **The gate is LATCHING — once armed, it stays armed for the take.** It reads *input* closing
speed, so it is a state machine on a causal signal, not an output filter, and cannot be fooled by
the bias it suppresses. It takes hold-phase creep from 1–11 mm to **0.00**.

---

## 3. What the node must supply, and in which frame

| input | source | frame / units | notes |
|---|---|---|---|
| `p_fist` | mocap → base | **base frame, metres** | ⚑ apply registration **FORWARD**: `p_base = R·p_mocap + t`. Inverted, it leaves fist and EE 1.47 m apart and *every other check still passes*. |
| `t_native` | mocap **capture** clock | seconds | ⛔ **never** the arrival/receive clock — sub-ms arrival intervals give 70 m/s for a 2.6 m/s hand. |
| `p_ee`, `q_ee` | robot FK | base frame, **xyzw** | during the settle window only |
| `p_fist_at_commit` | mocap → base | base frame | the fist pose at the moment of latch |
| `up_base` | constant | unit vector | base **+X is up**; mocap +Z is up |
| contact | F/T | — | call `pipe.contact()` |

⛔ **Quaternions are scalar-last `xyzw` everywhere on the ROS side.** Any `intprim_py3` heritage
code is scalar-first `wxyz` — convert before reuse.

⛔ **`/t_ee` is the prop CONTACT FACE, not the flange.** `h_tool = 0.378` (interaction prop).
**Not `0.1865`** — that is the registration tool, and crossing them is a **silent 191 mm offset**.
`load_model()` checks this on load and will refuse a mismatch.

---

## 4. The commit pose — the node does not compute it, but it must match

The KMP owns **commit → contact** only. The DMP delivers the arm to commit and owns the retreat.
⚑ **The model is fitted relative to a specific commit rule and is queried off its own training
distribution if the rule differs.** D3's rule, which this artifact is fitted for:

```
commit_contact_face = P_floor(observed torso)          # stance, mocap coords
                    + 1.1277 m · up                     # ⚑ CORPUS CONSTANT height
                    − d · û_horiz(robot → person)       # back-off along the bearing
```

⛔ **NOT `α · head_height`.** That is D2's rule; D2-6 falsified its functional form (preferred
bump height is essentially uncorrelated with stature — a constant fits **2.4× better**), and the
constant-height rule more than halved the placement error and cut its spread **4×**.

⚑ **The commit height is a train/deploy symmetry requirement, not a claim about bodies.**
Deployment has no calibration gesture, so a per-subject height would put every deployment query
off-support — and fitting a parameter per subject is forbidden outright (zero enrollment).

⚑ **This rule is why the system works**, and it is the main result to protect: *stay at commit*
with no model at all lands on the prop face **58 %** of the time under this rule, against **9.7 %**
under D2's. The commit frame is doing the placement.

---

## 5. The competence monitor — what the covariance is, and what it is not

`cmd.var_trace` is the eq.26 predictive variance.

✅ **It is a distance-to-support meter**, and a good one: it tracks distance to the training set at
ρ = **+0.93**. Use it to **slow down or refuse** when a query is unlike anything trained on. A
usable operating point from D2: **79.7 % detection at 10 % false alarms**.

⛔ **It is NOT an error predictor.** §110 measured it on eight bodies: it rises *slower* than error
on five of eight folds, and on the single genuinely hard body it went **down** while error rose
65 %. **Do not gate safety on it.**

⛔ **It is NOT an abort detector.** Across a real abort it rises only **1.34×**, and on 41 % of
aborts not at all — because the retreat region is *thinly supported, not unsupported*. ⚑ **If you
want abort detection, use the sign of the closing speed** — it is already in the input.

---

## 6. ⛔ The one thing that will bite you on hardware: COMMANDED ≠ EXECUTED

The offline pipeline **does not clamp, and reports instead**:

| | **D3 (ship this)** | D2 (for reference) |
|---|---|---|
| worst commanded linear speed | **15.75 m/s** | 8.54 m/s |
| controller CLIK clamp (`kuka_control/config/controllers.yaml`) | **0.3 m/s** | 0.3 m/s |
| takes exceeding the clamp | **48 of 48** | 30 of 30 |
| median % of frames over | **12.8 %** | 5.1 % |

⚑ **The D3 model commands ABOVE the clamp roughly 2.5× more often than the D2 one, and its worst
excursion is nearly double.** That is consistent with §112's terminal-velocity picture — the D3
arm carries **1.36×** the demonstration's peak speed — and it makes preflight check 1 **more**
load-bearing, not less. ⛔ Do not read the better on-face numbers as a gentler command stream.

⚑ **Silently clipping is exactly how commanded and executed drift apart.** `KmpPipeline` takes
`max_command_speed_mps` — **leave it `None` (report only) until preflight check 1 has run**, then
set it deliberately if you choose to clamp, and **record that you did**.

⚑ Related, and measured on the stream the node commands: the D3 model's RMS jerk is **×11.4 the demonstration's at 240 Hz** (worst take ×41.6). ⛔ The **×4.3** carried in earlier drafts is a **D2** number measured at 60 Hz on the ungated, centred prediction — correct, wrong scope. The ratio is a third derivative and is **not stable across rates**, so it is meaningless without one. It is still the best of any arm tested, and it is **not proven executable**: ⚑ **a heavily filtered controller passes a jerk plot by DISCARDING the command — and its own negative control shows that costs only 0.7 mm of position error, so read the JERK RATIO, not the millimetres.**

---

## 7. Behaviours to expect, so they are not read as faults

1. ⚑ **The arm arrives essentially stopped.** Closing speed at contact is **0.02 m/s** against the
   demonstration's **0.145**. ⚑ It is a **phase fault, not a weak map** — peak speed is **1.36×**
   the demonstration's, spent early, with ~3.7 mm of back-off before contact. On D3 the arm is
   still advancing at contact on **~50 %** of takes (D2: 8 %), so this improved with the better
   commit rule but is not solved. **A better estimator does not fix it — the k-NN is worse.**
2. ⚑ **On an abort, the arm keeps closing** where the demonstration stops dead (never above
   3.5 mm). Measured on the **gated, causal, 240 Hz command** over all 32 aborts: **11.0 mm
   median, 45.8 mm worst** toward the withdrawing fist; on §109's commit-frame +X axis **18.2 /
   63.4 mm**. ⚑ §109's *15.1 / 58 mm* is the **ungated, centred** prediction at 30 Hz on a
   subset — a different quantity, and on the comparable axis **the command is the worse of the
   two**. ⛔ **COMMANDED** — whether a compliant arm executes it is **preflight check 2**, and
   that check decides whether this is a disclosure or a defect.
3. ✅ **The arm returns toward commit when the human withdraws** — 82 % of aborts within 2 s. This
   falls out of the hold region for free; it is a property of the commit-relative structure, not
   of the estimator.
4. ✅ **Zero hold-phase creep** in the gated configuration.

---

## 8. What is gated, and what is not — read before you trust anything

| gate | covers | status |
|---|---|---|
| **export** | the artifact round-trips to the in-memory fit | ✅ mean 4.2e-13 m, var 7.2e-08 rel |
| **cache** | the ported KMP reproduces frozen offline predictions | ✅ on the D2 fold artifacts |
| **streaming** (`d3_pipeline_gate`) | the **stateful** parts — gate latch, derivative buffer, last command — frame at a time | ✅ **1.85e-14 m over 48 D3 takes / 23,650 frames**, 0 latch mismatches, 0 validity mismatches |

⚑ **The streaming gate covers the CODE, which is unchanged, and the code is what carries the
state.** ✅ **It HAS now been re-run against the D3 artifact** (2026-08-26): 8 LOSO fold artifacts
exported, a 48-take / 23,650-frame D3 fixture built, and every take replayed against the fold that
never saw it. ⚑ It also found the clamp exposure that the D2 figures understated by half.

⚑ **Both gates are needed and neither substitutes for the other:** the cache gate catches a wrong
*formula* against numbers frozen before the runtime existed; the streaming gate catches
*batch/streaming divergence*, which nothing else in the offline workspace exercises.
