# CLAUDE.md — fist-bump demonstration recording node

Drop this file as `CLAUDE.md` into the recording-node workspace (the ROS2 side
that runs the Vicon bridge, the start gate, and the rosbag2 writer). It
specifies the **current recording paradigm (2026-07-08)** for fist-bump
demonstration capture, superseding the pilot-era behavior. Companion docs live
in the KMP workspace: `FISTBUMP_CAPTURE.md` (original protocol),
`notes/NEXT_CAPTURE_SESSION.md` (pilot corrections this file encodes), and the
KMP `CLAUDE.md` track-C section (analysis-side invariants).

## What this node records

- **Human–human fist bumps, Vicon rigid bodies, written as rosbag2 (mcap).**
- Topics: `/vicon/Observed_Hand` (input stream), `/vicon/Controlled_Hand`
  (output stream), `/vicon/Hat_Observed` (feeds `interaction_origin` only),
  `/vicon/Hat_Controlled` (QC only — never a model input), and
  `/start_gate/status`.
- **Bag naming: `FB*` prefix** (e.g. `FB_<date>`, `FB2_<date>` for a
  post-interruption continuation). Never `BH*` — that prefix is the 2026-06-12
  handover CSV family.
- One bag per participant × tempo cell is the target granularity; takes within
  a bag are separated by stopping/starting the writer (downstream segmentation
  is gap-split — no in-band take markers required, but generous gaps between
  takes keep the split unambiguous).

## THE PROTOCOL CHANGE — start gate is a QC signal, NOT a writer precondition

**Old behavior (pilot, now deprecated):** the node refused to start recording
unless the controlled hand was inside the start-gate reference pose (gate
green). This is the behavior to remove.

**New behavior (required):**

1. **The writer starts on operator command, unconditionally.** The controlled
   agent's pose at writer-start is irrelevant — recording must begin BEFORE
   the controlled agent settles at the reference and before the raise begins.
   Rationale: 6/19 pilot takes had thin/no pre-roll because recording started
   too late, and two of those diluted the start-gate green check to 50%.
   Capturing the controlled hand *arriving at* the reference is part of the
   data, not a violation.
2. **`/start_gate/status` keeps publishing throughout and is always recorded.**
   The gate's job moves entirely to post-hoc QC: per dynamic take, the QC
   manifest checks that the controlled hand passed through / settled at the
   reference before the raise (gate residual ~20 mm class). Gate-red at any
   moment is never a reason to reject or stop a recording at capture time.
3. **The gate reference pose itself is unchanged** and stays shared across
   sessions of one capture day. Re-capturing the reference (e.g. after a
   plate re-don) is allowed but is a **logged event**, never silent.
4. The controlled agent still, by protocol, returns to the reference and
   settles there before each dynamic take's raise — the discipline is
   behavioral, enforced by the run sheet and post-hoc QC, not by the node.

## First section of every participant's bag: static contact-pose check

Recorded as the FIRST take in each participant's bag (gap-split isolates it —
no separate bag). **The gate will never go green during this section and the
fists are in contact throughout; the node must not reject, warn-block, or
auto-stop on either condition.** Sequence:

1. **~15 s seated static hold** — fists together in the natural bump contact
   pose.
2. **Roll sweep, one person at a time (~10 s each, then swap):** the sweeping
   agent slowly rolls their fist about the forearm/contact axis while the
   other holds still. Participant instruction, verbatim: *"roll to the limits
   you would still consider a successful bump."* The relative orientation is
   MEANT to change here — it measures both the task roll-tolerance and the
   per-donning contact axis in each plate frame.
3. **Optional ~5 s:** both roll together rigidly (sanity check; skip if
   time-pressed).

Downstream, this first segment is labeled `static_check` in the QC manifest
and routed to the static analysis (the contact detector cannot fire on it —
no approach/retreat — and it must not be auto-rejected as "no contact"). If
the node supports take annotation, tagging this section `static_check` at
capture time is helpful but not required.

Complementary (not a substitute): photograph and note the nominal plate
mounting per donning (e.g. "plate x along the knuckles").

## Writer / recording discipline

- **Start the writer before the raise begins** (see the protocol change
  above) and keep recording **through the recoil, ~1–2 s past contact**. The
  training cut (onset → contact, contact-exclusive) is applied at export, not
  at capture — never stop the writer at the bump.
- **Recording stalls are the dominant defect** (pilot: 20–57 ms stalls, all
  topics gapping together — bridge/Wi-Fi/writer, not occlusion; one stall on
  an impact cost the take). Prefer wired/local recording if cheap; otherwise
  budget ~5% attrition and keep per-participant counts at the **≥15-clean
  floor**.
- **Tempo cells are explicit:** 3 cells (slow / natural / fast) × 5–6 reps per
  participant, scheduled on the session run sheet. The pilot forgot these; the
  `[pos]` vs `[pos, vel]` ablation is blocked until they exist.
- **Breaks are fine but logged.** Any plate re-don, stance reset, floor-tape
  re-mark, or gate-reference recapture produces a measurable step (pilot:
  ~4 cm stance, 6.5° relative orientation) and must be a logged event so the
  analysis can split sessions for σ_within.

## Unchanged invariants (restate, do not relitigate)

- **Same controlled agent for every participant.**
- **Observed-agent starts are unconstrained** — their variation IS the
  cross-subject variation the model must handle. No gate, tape, or coaching
  on the observed side's start pose.
- **Standoff is clamped by floor tape, both agents, world frame** (a logged
  scope condition, not something the node checks).
- Quaternions on these topics are **scalar-last `(x,y,z,w)`** (ROS
  convention) — flag any consumer that assumes scalar-first.
- `Hat_Controlled` exists for QC (start gate, session-boundary checks) only;
  it must never feed reframing, model inputs, or output frames downstream.

## Node-update checklist (what to change, concretely)

1. Remove the gate-green precondition on recording start; writer start is
   unconditional on operator command.
2. Ensure `/start_gate/status` is published and recorded continuously,
   including while red and during the static check.
3. Remove any auto-stop/reject tied to gate state or to "fists already in
   contact at start."
4. (Optional) Add a `static_check` annotation mechanism for the first take
   per participant.
5. (Optional) Surface writer-stall detection (inter-message gap monitor
   across all topics) as an operator warning, since stalls are the top
   take-killer.
