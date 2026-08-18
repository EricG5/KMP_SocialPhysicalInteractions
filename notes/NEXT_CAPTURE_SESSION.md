# NEXT_CAPTURE_SESSION.md — required inputs for the next fist-bump recording-session plan

Read this alongside `FISTBUMP_CAPTURE.md` when planning the next session. It
carries the corrections and gaps found in the 2026-07-07 pilot QC
(`notes/fistbump_qc/`, run-log entry of 2026-07-07). Canonical names: bags
`FB*`, bodies `/vicon/{Observed,Controlled}_Hand`, `/vicon/Hat_{Observed,Controlled}`.

## 1. Static contact-pose check (per person, BEFORE their dynamic takes)

Renamed from the protocol's "static-grasp gate" — there is no object and no
grasp; it is a **static contact-pose check**. It was NOT recorded in the pilot
session and is the main protocol gap.

**Why:** the back-of-hand plates are re-donned per participant. If a plate sits
on different anatomy across people, the same physical bump pose reads as
different relative orientations — a measurement artifact indistinguishable from
real cross-person variation (the exact failure that made the BH1/BH2 orientation
verdict unidentifiable). This check decides whether the plates alone give frame
consistency or a calibration pose must be added, and it must be known before
investing the remaining participants' dynamic takes.

**Procedure (Eric's placement decision + working roll-sweep definition,
2026-07-08):** recorded as the FIRST section of each participant's bag — no
separate bag needed; gap-split segmentation will isolate it as the first take.

1. ~15 s static hold: fists together in the natural bump contact pose, held
   at natural bump height with a bump-like arm/wrist posture ("freeze at the
   moment of contact and hold") — global position is irrelevant to the
   calibration (it uses only the relative pose), but wrist/forearm posture
   leaks slightly into the plate-vs-knuckle geometry (2026-07-08: static-vs-
   dynamic contact calibration differed 15 mm / 8°), so match the task
   posture rather than resting arms somewhere comfortable.
2. Roll sweep, one person at a time: observed agent slowly rolls their fist
   about the forearm/contact axis (~10 s) while the controlled agent holds
   still; then swap roles. **Instruction to participants: "roll to the limits
   you would still consider a successful bump."** That single cue serves both
   purposes: (a) the subjective limits ARE the task-tolerance datum — the roll
   slack a successful contact tolerates, feeding the orientation-metric/
   threshold choice; (b) any range past ~±20° is ample to estimate the rotation
   axis, and the swept axis expressed in each person's plate frame is the
   measured contact axis — comparing it across participants is the collapse
   test. The relative orientation is MEANT to change during the sweep.
3. Optional 5 s: both roll together rigidly (relative pose constant by
   construction) — sanity check only, that the relative encoding cancels shared
   global rotation. Low information; skip if time-pressed.

Complementary, not a substitute: document the NOMINAL plate mounting on the
hand (photo + stated axes, e.g. "plate x along the knuckles"). It gives the
expected axis to compare the swept/measured one against — a measured axis well
off nominal for one participant implicates donning, not behavior. It cannot
replace the sweep, because the collapse test needs the per-donning deviation
from nominal, which is exactly what documentation of intent can't supply.

**Analysis/export consequence:** the first gap-split segment per participant
must be labeled `static_check` in the QC manifest and routed to the static
analysis — the contact detector will not fire on it (fists in contact
throughout, no approach/retreat), and it must not be auto-rejected as
"no contact".

**Retro item:** record one static check for the PILOT person too, so the
pilot's plate reading has a cross-person reference.

## 2. Tempo cells — forgotten in the pilot, must be explicit in the next plan

Pilot peak closure was 1.5–2.3 m/s with no slow/natural/fast structure. The
`[pos]` vs `[pos, vel]` ablation has no support until tempo cells are actually
run (protocol A5.3: 3 cells × 5–6 reps per person). Put the cell schedule in
the session run sheet, not in memory.

## 3. Writer / recording discipline

- Start the bag writer BEFORE the raise begins: 6/19 pilot takes had thin/no
  pre-roll; two of those diluted the start-gate green check to 50%.
- 20–57 ms recording stalls (all topics gap together — bridge/Wi-Fi/writer,
  not occlusion) were the dominant pilot defect; one landed on an impact and
  cost the take. Prefer wired/local recording if cheap; otherwise budget ~5%
  attrition and keep take counts at the ≥15-clean floor.

## 4. Session-boundary lesson

Any mid-session break (plate re-don, stance reset) produces a measurable step
(pilot: ~4 cm stance shifts, 6.5° relative-orientation offset across the
interruption). Breaks are fine but must be logged; σ_within pools
within-session only. Re-marking floor tape and recapturing the gate reference
after a break are logged events, not silent ones.

## 5. Unchanged invariants worth restating in the plan

- Same controlled agent for every participant.
- Observed-agent starts stay unconstrained (their variation is the LOSO
  variation).
- Record through recoil (~1–2 s past); training cut stays onset→contact,
  contact-exclusive, using the plateau-entry contact definition frozen in the
  pilot QC.

## 6. Plate retention + re-don discipline (lesson from FB_2026_07_09)

The observed agent's hand plate came off THREE times in-bag during
recoil/walk-away (t02, t10, t22) plus once off-bag (the 70 s break), cutting
the session into five donning segments and stranding the take-0 static check
(it position-calibrates only the first two segments; 13–18 mm off after the
later re-dons). For the next session:

- Physically secure the plate for energetic interactions (strap/tape over
  the mount); verify retention with a couple of hard practice bumps BEFORE
  the static check.
- **If a plate comes off mid-session: log it, re-don, and REPEAT the 15 s
  static hold** (sweeps optional) before resuming takes. One short hold per
  re-don keeps every donning segment deployment-calibrated.
- Falls are visible in-bag (solve tumbles to floor while the hat stays at
  height) — the QC detects them, but only after the fact.

## 7. Post-capture analysis pointer (2026-07-10 session)

After QC of the two new participants, FIRST circle back to
`notes/RESEARCH_NOTE_person_curve.md` — the LOSO-error-vs-number-of-people
curve (n_train = 1..4, volume-matched) is the go/no-go quantitative core and
Eric's flagged research thread.
