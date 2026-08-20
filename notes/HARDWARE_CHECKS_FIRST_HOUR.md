# Hardware checks — first hour, NO participant in the room

**Status: SPEC, ready to execute. Not run — and it cannot be run from this workspace**
(offline: no robot, no live mocap, no live ROS2 node). **This is a ROS2-workspace / lab task.**
Written 2026-08-19 after W12.

**Both checks are the same question and it is the one question offline work structurally cannot
answer: COMMANDED ≠ EXECUTED.** Every trajectory number in `kmp_development.md` §45–§95 scores a
*commanded* end-effector path. What a compliant arm under position control actually does with
that command has never been measured. **Neither check needs a participant, and both must pass
before one is in the room.**

**Order matters: run check 1 first.** If the arm cannot execute the commanded jerk, check 2's
question is moot because the commanded back-off will not survive either.

---

## Check 1 — is the commanded jerk executable? (§71, open item 13)

**The number.** The gated KMP's commanded correction carries **×4.3 the demonstration's RMS
jerk** — the best of every arm tested (k-NN k=100 is ×14.7, k=20 is ×27.5), but **never proven
executable**. Unknown offline whether control-rate interpolation, the arm's own compliance, or
the §57 gate absorbs it.

⚑ **W11 changed the stakes here and the check should be run on both arms.** The
rate-parameterised output is **×1.15** — essentially the demonstration's own smoothness (§94).
It is **not adoptable** because it fails the covariance gate (§95), **but if the shipped ×4.3
turns out not to execute cleanly, the rate arm becomes the fallback worth re-opening** and the
trade-off in §94/§95 has to be re-argued rather than settled. So capture both.

**Procedure**

1. Robot in the deployment configuration: same prop (`h_tool 0.378` — **not** the registration
   tool's 0.1865, D2-9 #12), same `h_base`, same DH, same controller and control rate.
2. Replay **10 recorded commanded trajectories** from `notes/d2/predictions/` — pick a spread of
   `d_realized` and δ, including at least one from D2_04 (manipulability low-water mark 0.0286).
   **Replay against a stationary target; no human, no live tracking.**
3. Log commanded pose **and** executed pose (FK from measured joint state) at full rate.
4. Repeat for the rate-arm commands if available; if not, note that and proceed.

**What to compute**

| quantity | why |
|---|---|
| **RMS jerk of the EXECUTED path ÷ RMS jerk of the COMMANDED path** | the number the whole check exists for |
| executed-vs-commanded position error, over the approach window | does tracking degrade where the command is roughest? |
| joint-space torque / effort peaks | whether the smoothing is being paid for in effort |
| audible / visible judder, recorded on video | **not a metric, and worth more than one** |

**Frozen reading rule, before looking.** ⚑ **The pass condition is NOT "executed jerk is low."**
A heavily-filtered controller will produce a beautifully smooth executed path *by discarding the
command*, which shows up as position error, not as jerk. **Read the jerk ratio and the tracking
error together** — the failure mode is either judder (jerk passes through) **or** a smooth path
that is not the commanded one. Both are findings; only one looks like a problem on a jerk plot.

**If it fails:** do not tune the KMP. The candidate responses in order are (a) lower the
control-rate interpolation, (b) re-open the rate output from §94 and re-argue §95, (c) accept a
smoothed command and **re-score `on-face %` on the smoothed trajectory**, because smoothing is a
change to the output and §94.4's rule binds — *a metric set validated on one family of models is
not thereby validated on another.*

---

## Check 2 — does the commanded back-off at contact survive execution? (§92)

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

**Frozen before running:** the comparison is **within-session, high-back-off vs low-back-off
takes**, not against any D2 number. Executed and commanded live in different frames and at
different rates, and comparing an executed number to a frozen commanded table is the
cross-configuration error that has now broken two reproduction gates (§94, §95).

---

## What both checks feed

* **Check 1 → §71 / open item 13 closes**, and the §94 trade-off is either settled or re-opened.
* **Check 2 → §92 becomes either a disclosed limitation or a live defect.** If executed back-off
  is real, the terminal-velocity question stops being a fidelity question and becomes a
  **safety-adjacent behaviour question**, and it must be raised with the participants explicitly
  (see `notes/LIVE_TRIAL_PROTOCOL.md`).
* **Neither check licenses a model change on its own.** A commanded-vs-executed gap is a
  controller and seam finding; re-fitting the KMP to compensate for a controller is the
  forbidden path in a new costume.
