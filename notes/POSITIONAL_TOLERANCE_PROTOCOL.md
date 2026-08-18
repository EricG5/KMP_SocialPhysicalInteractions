# Positional task tolerance — capture protocol

**Status: SPEC, ready to schedule. Not run.** Written 2026-08-13 after D2 W1–W7.
**This is a ROS2-workspace / lab task, not an offline-workspace one** — this
workspace consumes the result.

---

## Why this is now the top blocker, stated precisely

Every D2 number is a **margin over a baseline**, never an absolute pass/fail,
because nobody has measured how much positional error a person will absorb in a
fist bump before it feels wrong. W1–W7 sharpened exactly what this study would
buy, because the residual the human's own loop must close is now **measured**:

| condition | residual left for the human at contact |
|---|---|
| `hold` (robot stays at commit) | **70.8 mm** |
| `dist` (1-D lookup) | 34.2 mm |
| **KMP, unseen person** | **25.6 mm** |
| fixture floor (prop face ↔ wrist marker) | ~60 mm by construction |
| metric noise floor (contact-surface dispersion) | 11.6–17.5 mm |

The acceptance bar since track A has been *"good enough that the human's own loop
closes the residual."* **This study is the only thing that turns 25.6 mm into
"good enough" or "not yet",** and it decides three things that are currently
undecidable:

1. whether the KMP's ~26 mm is comfortably inside tolerance (in which case the
   remaining modelling work is about *fluidity*, not accuracy);
2. whether `dist`'s 34 mm is **also** inside tolerance — which would mean the
   learned map's spatial margin buys nothing perceptible and **the entire case
   for the KMP rests on timing**;
3. whether `hold`'s 71 mm is outside it — the sanity check that the seam is
   needed at all.

**Outcome 2 is the one to design for.** It is a real possible result, it would
substantially re-scope the contribution, and the study must be powered to
distinguish 26 mm from 34 mm rather than merely "small from large".

---

## Design

**No robot. No KMP. No mocap required.** ~1 day, ≥8 participants.

### Apparatus

A **static prop on an adjustable stand** — the *same* fist-bump prop used in D1
and D2 (`h_tool 0.378`). This is not optional: the prop defines the contact face,
and a different contact surface re-defines the thing being measured. The stand
needs repeatable, readable placement to ±2 mm in three axes.

A fixed floor marker sets the participant's stance, matching the D2 nominal
standoff (~1.40 m measured robot→torso).

### Per participant

**Step 1 — measure their own preferred contact point.** Mirrors D2 calibration
step 2 and is what makes the offsets *relative to the person* rather than to a
lab constant. The participant bumps the prop with the operator adjusting it until
they report it "natural". Record the position; repeat 3× and take the median.
**Report the spread** — it is this study's own noise floor and bounds the
smallest offset worth testing.

**Step 2 — graded offsets from that point.** Offsets of **0 / 20 / 40 / 60 /
80 mm** applied **laterally** and **vertically**, plus 0 as the control.

> **Include 30 mm in both axes.** The 0/20/40/60/80 grid from the original spec
> was written before the residuals were known; the decision boundary that matters
> now sits between **26 mm (KMP)** and **34 mm (`dist`)**, and a 20 mm grid step
> cannot resolve it. Adding 30 mm makes the 20/30/40 region — where the answer
> lives — dense enough to be informative.

That gives 2 axes × 5 non-zero offsets + control = **11 conditions**, presented
in **randomized order** with the participant blind to the offset, **3 repeats
each = 33 bumps**, ~15 minutes per participant.

- **Randomize the order.** Blocked offsets let the participant adapt to a
  standing bias, which is exactly what the study must not measure.
- **Re-zero between conditions** — return to the participant's own preferred
  point so each offset is measured from the same origin rather than accumulating.
- **Sign matters.** Test left/right and up/down separately, not |offset|:
  vertical tolerance is very unlikely to be symmetric (reaching up and reaching
  down are different actions), and D2 already shows the vertical axis behaving
  differently from the lateral one.

### Per bump, record

| measure | form |
|---|---|
| success | did contact occur on the first attempt, yes/no |
| awkwardness | 1–7 Likert, participant-reported, **immediately** |
| adjustment | did the participant visibly move their feet or torso, yes/no |
| operator note | free text |

**Awkwardness is the primary outcome, not success.** Success saturates — people
will reach 80 mm off and still make contact — so a success-only design would
report "everything is fine" and answer nothing. The question is where the bump
stops feeling like a bump.

---

## Analysis, frozen before running

* **Primary:** awkwardness vs offset, per axis, mixed model with a **per-participant
  random intercept** (people differ in baseline rating and the offsets are
  within-participant).
* **Tolerance threshold:** the offset at which mean awkwardness first exceeds the
  0 mm control by a **pre-registered margin of 1 Likert point**. Freeze this
  before looking. Report the threshold **with a confidence interval** — the
  interval is the deliverable, since a point estimate at n = 8 will be soft.
* **The three decisions above are read off directly:** is 26 mm below threshold,
  is 34 mm below threshold, is 71 mm above it.
* **Report the per-participant preferred-point spread** (step 1) beside the
  threshold. If that spread is comparable to the threshold, the study is
  underpowered and must say so rather than quoting a number.
* **Do not pool the axes** unless they test equal.

## Scope conditions to state in the write-up

* **Static prop, not a moving robot.** A stationary offset target is not the same
  as a moving arm arriving with a timing error; this measures the **spatial**
  tolerance only, which is precisely the quantity missing. It does not license any
  claim about timing tolerance — that would need its own study.
* **No co-adaptation.** The prop cannot adapt, so this is the human absorbing the
  whole residual — a **conservative** bound, and the right direction to err.
* **n = 8 gives a threshold with a wide interval**, not a precise constant.
* Same prop, same stance, same instructions as D2, or the numbers do not transfer.

## What it unblocks

Every D2 gate becomes statable in absolute units instead of as a margin
(`kmp_development.md` §53, §55); the D2 threshold freeze; and the answer to
whether the KMP's contribution is spatial, temporal, or both.
