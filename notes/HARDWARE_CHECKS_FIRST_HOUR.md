# Hardware checks — first hour, NO participant in the room

**Status: SPEC, ready to execute. Not run — and it cannot be run from this workspace**
(offline: no robot, no live mocap, no live ROS2 node). **This is a ROS2-workspace / lab task.**
Written 2026-08-19 after W12.

> ⛔ **SUPERSEDED FOR CHECK 1 — 2026-09-05 (§132). RE-READ BEFORE THE LAB SESSION.**
> The ×N jerk targets below were computed from a **replay fixture built on the RETIRED contact
> cut** (`exports/*/replay_d3/`, 2026-09-04 09:41; the cut was frozen at 13:52 the same day).
> ⚑ `check1` does **not** roll out the model — it replays `expect_ee` straight from that
> fixture — so the target described a command stream that is **not the deployed one**.
> ✅ Fixture and both packs rebuilt on the frozen cut. **The re-cut roughly HALVES the
> commanded jerk ratio on both arms:**
>
> | arm | @240 Hz median | p90 | max |
> |---|---|---|---|
> | KMP | 11.37 → **7.60** | 12.83 | 41.55 → **16.23** |
> | **k-NN (DEPLOYED)** | 19.85 → **12.76** | 21.13 | 52.99 → **34.29** |
>
> ⛔ **Check 1's target is now ×12.76 median / ×34.29 max at 240 Hz on the DEPLOYED k-NN arm.**
> §115.1's ×11.4 and §126.7's ×19.85/×52.99 are superseded. ⚑ The ratio is **rate-dependent**,
> so it carries its rate or it means nothing — the amendment below still binds on that point.
> ⚑ The deployed arm is still the **rougher** of the two, so certifying the KMP would certify
> the easier arm. ⚠ **COMMANDED, not executed** — which is the entire point of the check.

> ⚑ **AMENDED 2026-08-26 (§115). Three changes, all load-bearing.**
> 1. **The numbers below were D2's; the system now ships a D3 model.** Check 1's target is
>    **×11.4 at 240 Hz**, not ×4.3 — see §115.1. ⚑ **The ratio is rate-dependent**, so it carries
>    its rate or it means nothing.
> 2. ⛔ **The frozen reading rule as written names a signature its own negative control does not
>    produce.** An over-filtered stream scores **jerk ratio 0.02 with 0.7 mm of tracking error** —
>    a low-pass barely moves the PATH. **Sub-millimetre position error does not exonerate a
>    controller.** Corrected table in check 1 below.
> 3. **The replay material now exists and is gated**: `exports/kmp_runtime/preflight/`
>    (`check1.npz`, `check2_abort.npz`, `score_executed.py`, `README.md`), built by
>    `experiments/d3_preflight_pack.py`, artifact `notes/d3/preflight_pack.json`. ⚑ **Use it
>    instead of hand-picking from `notes/d2/predictions/`** — the pack replays each take against
>    the LOSO fold that never saw it, and its expectation is computed with the **causal**
>    featurizer the node actually runs.
>
> ⚑ **Check 0 (streaming gate) PASSED on the D3 artifact**, 48 takes / 23,650 frames, max
> |Δ EE| 1.85e-14 m. `notes/d3/pipeline_gate_d3.json`.

**Both checks are the same question and it is the one question offline work structurally cannot
answer: COMMANDED ≠ EXECUTED.** Every trajectory number in `kmp_development.md` §45–§95 scores a
*commanded* end-effector path. What a compliant arm under position control actually does with
that command has never been measured. **Neither check needs a participant, and both must pass
before one is in the room.**

**Order matters: run check 1 first.** If the arm cannot execute the commanded jerk, check 2's
question is moot because the commanded back-off will not survive either.

---

## Check 1 — is the commanded jerk executable? (§71, open item 13)

**The number — ⚑ CORRECTED 2026-08-26 (§115.1).** The ×4.3 this file was written around is a
**D2** figure: D2 corpus, **60 Hz** decimation, *centred* featurizer, *ungated* prediction, and
quoted with **no rate attached**. On the stream the node actually commands — D3 model, causal,
gated, armed window, the 48-take replay fixture:

| rate | median | p90 | worst |
|---|---|---|---|
| **240 Hz (the node's own)** | **×11.4** | ×16.8 | **×41.6** |
| 120 Hz | ×7.8 | ×12.5 | ×18.2 |
| 60 Hz *(D2's rate)* | ×9.8 | ×17.3 | ×20.3 |
| 30 Hz | ×6.4 | ×12.9 | ×21.2 |

⚑ **Jerk RMS is a third derivative, so the ratio is not stable across sampling grids** — the
decimation *phase* alone moves it 2–3×, which is why 120 Hz reads *lower* than 60 Hz. ⛔ **Do not
write "D3 is 2.6× rougher than D2"** — that comparison is not resolvable at this precision. What
is solid: **every D3 rate exceeds 4.3**, consistent with §112's 1.36× peak speed, and it is still
better than any k-NN (D2: k=100 is ×14.7, k=20 is ×27.5). **Never proven executable.** Unknown
offline whether control-rate interpolation, the arm's own compliance, or the §57 gate absorbs it.

⚑ **Also record the CLIK clamp.** On the D3 model **48 of 48 takes command above 0.30 m/s**,
median **12.8 %** of frames, worst **15.75 m/s** — roughly **2.5×** the D2 exposure (30/30 takes,
5.1 %, 8.54 m/s). ⛔ Do not read D3's better `on-face %` as a gentler command stream.

⚑ **W11 changed the stakes here and the check should be run on both arms.** The
rate-parameterised output is **×1.15** — essentially the demonstration's own smoothness (§94).
It is **not adoptable** because it fails the covariance gate (§95), **but if the shipped ×4.3
turns out not to execute cleanly, the rate arm becomes the fallback worth re-opening** and the
trade-off in §94/§95 has to be re-argued rather than settled. So capture both.

**Procedure**

1. Robot in the deployment configuration: same prop (`h_tool 0.378` — **not** the registration
   tool's 0.1865, D2-9 #12), same `h_base`, same DH, same controller and control rate.
2. Replay `exports/kmp_runtime/preflight/check1.npz` — **6 takes, declared by rule** (both jerk
   extremes, worst clamp exposure, the median). ⚑ **Prefer this to hand-picking from
   `notes/d2/predictions/`**: it is D3, causal, gated, and each take is scored against the LOSO
   fold that never saw it. **Replay against a stationary target; no human, no live tracking.**
3. Log commanded pose **and** executed pose (FK from measured joint state) at full rate, then
   score with `python3 score_executed.py check1.npz executed_check1.npz`.
4. Repeat for the rate-arm commands if available; if not, note that and proceed.

**What to compute**

| quantity | why |
|---|---|
| **RMS jerk of the EXECUTED path ÷ RMS jerk of the COMMANDED path** | the number the whole check exists for |
| executed-vs-commanded position error, over the approach window | does tracking degrade where the command is roughest? |
| joint-space torque / effort peaks | whether the smoothing is being paid for in effort |
| audible / visible judder, recorded on video | **not a metric, and worth more than one** |

**Frozen reading rule — ⚑ AMENDED 2026-08-26 BY ITS OWN NEGATIVE CONTROL (§115.2).** The rule
read: *a heavily-filtered controller discards the command, "which shows up as position error, not
as jerk."* Run against a deliberately over-filtered stream, `score_executed.py` returns **jerk
ratio 0.02 with a tracking error of 0.7 mm** — a low-pass strips the high-frequency content while
barely moving the **path**. So the rule named a signature its own control does not produce.

⛔ **Sub-millimetre position error does NOT exonerate a controller.** Corrected:

| | |
|---|---|
| ratio ≈ 1, small error | the arm reproduces the command, jerk included |
| **ratio ≪ 1, small error** | the controller is **filtering** — position error cannot see it, **the ratio is the finding** |
| ratio ≈ 1, large error | a **lag or a saturation** — this is where the clamp shows up |
| ratio ≪ 1, large error | both |

⚑ **The pass condition is still NOT "executed jerk is low."** Read both, and read the ratio
first. §77 instance 21 — the formula was never wrong; the *expected signature* came from
intuition rather than from a control.

**If it fails:** do not tune the KMP. The candidate responses in order are (a) lower the
control-rate interpolation, (b) re-open the rate output from §94 and re-argue §95, (c) accept a
smoothed command and **re-score `on-face %` on the smoothed trajectory**, because smoothing is a
change to the output and §94.4's rule binds — *a metric set validated on one family of models is
not thereby validated on another.*

---

## Check 2 — does the commanded back-off at contact survive execution? (§92, §109, §115.3)

> ⚑ **D3 ADDS A SECOND BEHAVIOUR TO THIS CHECK, and it is the safety-relevant one.** §109 found
> the model **advances at a withdrawing human** on an abort, where the demonstration never
> exceeds 3.5 mm. Re-measured on the **gated, causal, 240 Hz COMMAND** over all 32 aborts
> (§115.3):
>
> | | median | worst |
> |---|---|---|
> | along the live robot→fist direction at the abort | **11.0 mm** | **45.8 mm** |
> | along §109's commit-frame **+X** (comparable axis) | **18.2 mm** | **63.4 mm** |
>
> ⚑ §109's **15.1 / 58 mm** is the *ungated, centred* prediction at 30 Hz on a probe subset —
> **a different quantity; do not quote one as the other.** On the comparable axis the **command
> is the worse of the two**: what reaches the arm is not milder than what the model predicts.
>
> **Fixture:** `exports/kmp_runtime/preflight/check2_abort.npz` — all 32 cell-A aborts over
> `[t_commit, t_abort + 4 s)`, with `k_abort`. ⚑ Built from `d3_post_window`, **not** `load_d3`:
> the loader cuts contact-exclusive and for an abort "contact" **is** the withdrawal, so the
> behaviour under test is not in the training window at all.

**The number.** §92 found the commanded arm reaches its own maximum extension **before** the
meeting instant and then withdraws — median **2.79 mm**, p90 **18.4 mm**, on **55 %** of takes,
against the demonstration's median 0.00 mm and 11 %. At the meeting instant the command is
stalled on 50 % of takes and **retreating on 42 %**.

**Why it is a hardware question.** A 2.79 mm commanded retreat on a compliant arm may be
**invisible** — absorbed by compliance, backlash and the controller's own lag — or it may be
**exactly visible**, as a small withdraw right at the moment of contact, which is the single
worst-feeling thing this system could do. **Offline cannot distinguish those two and the
difference decides whether §92 is a limitation to disclose or a defect to fix.**

**Procedure**

1. Same configuration as check 1.
2. Replay commanded trajectories **through to a physical contact** against a **fixed, compliant
   target** at the commit-relative position where a fist would be — a foam block on a stand at
   the measured contact height. **No human.**
3. Log commanded and executed EE pose, plus **F/T**. Note that F/T is a *contact detector* here,
   not a demo signal — the §D2-8 contamination caveat is about the operator's grip during
   kinesthetic capture and does not apply when nobody is holding the arm.
4. Select takes deliberately: **at least 5 with commanded back-off > 10 mm** (they exist — p90 is
   18.4 mm) and 5 with ≈ 0, so the comparison is within-session.

**What to compute**

| quantity | pass / fail |
|---|---|
| **executed back-off** (executed max extension → executed pose at F/T contact), mm | the headline |
| ratio executed ÷ commanded back-off | < ~0.3 ⇒ compliance absorbs it, §92 is a disclosure; > ~0.7 ⇒ it is real, and it is a defect |
| F/T peak force on high-back-off vs low-back-off takes | does the withdraw actually reduce contact force? |
| video at ≥ 120 fps of the contact instant | ⚑ the decisive evidence, and the one a reviewer will accept |
| **executed advance after `k_abort`**, vs the commanded 11.0 / 45.8 mm | ⚑ the D3 half. Compliance absorbs it ⇒ **disclosure**; the arm executes it ⇒ **defect**, and the live protocol needs a mitigation before anyone is in front of it |

**Frozen before running:** the comparison is **within-session, high-back-off vs low-back-off
takes**, not against any D2 number. Executed and commanded live in different frames and at
different rates, and comparing an executed number to a frozen commanded table is the
cross-configuration error that has now broken two reproduction gates (§94, §95).

---

## ⚑ Check 2b — ADDED 2026-08-28: price the gap arm's overshoot while the arm is already set up

> **Context, and it changes what "future work" means.** §117 closed the phase/gap input with
> **nothing adopted** — `P0 [sep, closing]` goes live. §117's own plan then said "pre-register the
> gap arm against the next corpus". ⛔ **There is no next corpus: no more data is being collected.**
> So the only remaining place the channel can be priced is **here**, and it costs one extra replay.

**Why it is worth the five minutes.** §117.6's decision came down to `accept %` and the selected
arm missed the bar **by 0.16 of a single take**. That bar is an **offline proxy**: it is scored
against a **frozen partner** and a **fixed 50 × 86 mm face** (§78, §98.2), and the thing it is
proxying for is *whether the arm commands through the contact point in a way a person minds*.
⚑ **Everything about overshoot in §116/§117 is COMMANDED, not executed** — the same distinction
Check 2 exists to test for `P0`.

**The ask — no participant, no new capture, same fixture as Check 2.** Replay **two** command
streams through the arm instead of one:

| arm | commanded overshoot > 10 mm | what execution decides |
|---|---|---|
| `P0` (shipped) | 11.9 % of takes, p90 11.6 mm | the Check 2 baseline |
| `gap ×1` (the selected but unshipped arm) | **27.8 %**, p90 **24.5 mm** | ↓ |

* **If the compliant arm absorbs the extra overshoot** (executed overshoot ≈ P0's), the tolerance
  objection that decided §117.6 is an **offline artifact**, and the channel is worth carrying into
  whatever corpus exists later. **Record it and say so.**
* **If the arm executes the commanded overshoot**, the objection **hardens into a physical one**
  and the channel is dead independent of any future data — which is a *cheaper* answer than
  another corpus would have bought.

⚑ **Read jerk and tracking error TOGETHER here too** (Check 1's frozen rule): a heavily filtered
controller passes an overshoot test by **discarding the command**, which would make the gap arm
look safe for the wrong reason.

⛔ **This does NOT put a second arm in front of a participant.** The live trial stays a
single-arm feasibility demonstration of `P0` (`LIVE_TRIAL_PROTOCOL.md` §1). This is a
no-participant bench measurement in the first hour, and its result changes a **write-up sentence**,
not the trial.

## What both checks feed

* **Check 1 → §71 / open item 13 closes**, and the §94 trade-off is either settled or re-opened.
* **Check 2 → §92 AND §109 become either disclosed limitations or live defects.** If executed back-off
  is real, the terminal-velocity question stops being a fidelity question and becomes a
  **safety-adjacent behaviour question**, and it must be raised with the participants explicitly
  (see `notes/LIVE_TRIAL_PROTOCOL.md`).
* **Neither check licenses a model change on its own.** A commanded-vs-executed gap is a
  controller and seam finding; re-fitting the KMP to compensate for a controller is the
  forbidden path in a new costume.
