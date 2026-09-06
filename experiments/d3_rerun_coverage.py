#!/usr/bin/env python3
"""D3 — COVERAGE gate for the re-run driver.

⛑ WHY THIS EXISTS (§129.5).  ``d3_rerun_all.sh``'s ``SCRIPTS`` list is
hand-maintained and had no completeness check.  Two consequences went unnoticed
through a full re-run:

  * ``d3_lowdata_curve`` / ``d3_lowdata_cell`` were never re-run at all, so
    ``W_LOWDATA_WORK_ORDER.md`` still rests on the RETIRED contact cut.
  * ``d3_terminal_apex`` — which §127.20 promoted to PRIMARY — was likewise
    absent and carries hard-coded floors.

⛔ A script absent from the list fails SILENTLY and looks identical to a script
that ran and did not change.  That is §123.7's rule ("a reproduction gate must
assert its own coverage") earned a second time, for batch drivers.

WHAT IT ASSERTS.  Every ``experiments/d3_*.py`` that writes an artifact under
``notes/d3/`` must be in exactly one of three buckets:

  IN_BATCH      -- present in the driver's SCRIPTS list
  EXCLUDED      -- declared here WITH A REASON
  (anything else) -> UNDECLARED -> the gate FAILS

⚑ The point is not that everything belongs in the batch — most of these are
one-off audits, instrument builds or exports that correctly sit outside it.  The
point is that **absence must be a decision someone wrote down**, not an
oversight that looks like a pass.

⚠ UNCLASSIFIED entries below are DEBT, deliberately left failing rather than
given invented justifications.  Classify one only after reading what it does.

    python3 experiments/d3_rerun_coverage.py          # report + exit code
    python3 experiments/d3_rerun_coverage.py --list   # just the buckets
"""
from __future__ import annotations
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DRIVER = ROOT / "experiments" / "d3_rerun_all.sh"

# ---------------------------------------------------------------- EXCLUSIONS --
# Declared, with the reason.  Adding a line here is a DECISION; it is reviewed
# like any other. ⛔ Never add one merely to silence the gate.
EXCLUDED: dict[str, str] = {
    # -- one-off diagnostics written for a single § and not part of any pipeline
    "d3_demo_arrival_audit":  "§128.1 one-off: no fit, reproduces the demo arrival rate",
    "d3_demo_arrival_probe":  "§128.2 one-off: five-reference probe, superseded by the envelope",
    "d3_eval_instant_audit":  "§128.4 one-off: tested and FALSIFIED the eval_instant hypothesis",
    "d3_jerk_filter":         "§128.10 one-off: matched low-pass, verdict was DO NOT FILTER",
    "d3_nref_sweep":          "§133 one-off: n_ref audit under the REPORTED builder; produced ON the re-cut via the harness (LOAD_IN -> d3_loso_n8) and gated fold-for-fold against loso_n8's invariant arm. Outside the standing batch because it varies a hyperparameter the batch holds FIXED — but if the cut is ever re-frozen it must be re-run like everything else",
    # -- preconditions: run BEFORE the batch, by design, never inside it
    "d3_order_floor_v2":      "§128.9 precondition: measures the floors the batch READS",
    # -- FLOORS (§132). Measurements, not results: they bound effects the batch
    #    reports, so like d3_order_floor_v2 they sit OUTSIDE the batch that reads
    #    them.  ⚑ Both were built because §132.5/§132.6 were reported without a
    #    null; both then WITHDREW the claim that prompted them.
    "d3_abort_control":       "§132.5 floor: volume-matched control for the abort advance; a precondition, not a batch member",
    "d3_amp_floor":           "§132.6 floor: derives the amplification null from d3_amplification's OWN control draws; no fit",
    # -- ✅ UNBLOCKED 2026-09-05.  The harness gap is CLOSED: `d3_recut_rerun`
    #    now carries a declared LOAD_IN table, so a module whose loader lives in
    #    a sibling (here: all five front-ends load through `d3_lowdata_cell`) is
    #    re-cut correctly, and the reachability gate still verifies it by
    #    COUNTING real loader calls.  ⚑ Chosen over a standalone
    #    `d3_lowdata_recut.py` because that would have re-implemented -- and so
    #    re-lost -- the from-disk redirect map (§131.1), the reachability
    #    counter (§130) and temp-then-rename (§131.5).
    #    ⛔ These stay OUT of the automatic batch by DECISION, not by blockage:
    #    `lowdata_curve` alone is ~47 min and the family is a work-order arm
    #    (W-LOWDATA), not part of the standing re-evaluation.  They are run
    #    explicitly when that work order is worked.
    "d3_lowdata_curve":       "W-LOWDATA arm, run explicitly (~47 min); re-cut via LOAD_IN, not blocked",
    "d3_lowdata_cross":       "W-LOWDATA arm, run explicitly; re-cut via LOAD_IN",
    "d3_lowdata_stage0":      "W-LOWDATA arm, run explicitly; re-cut via LOAD_IN",
    "d3_lowdata_thin":        "W-LOWDATA arm, run explicitly; re-cut via LOAD_IN",
    "d3_lowdata_read":        "reader over lowdata_thin, no fit; run after the thin arm",
    # -- INSTRUMENTS AND CALIBRATION: cut-independent by construction.  These
    #    are built from the CONTACT LATCHES and calibration presses, which the
    #    contact cut never touches (the same reason `accept_band.json` is in the
    #    driver's EXEMPT_READS).  Re-cutting them would change nothing.
    "d3_contact_offset":      "latch instrument: per-subject fixture offset from calibration presses, cut-independent",
    "d3_contact_point":       "latch instrument: reconstructs the contact point from latches, cut-independent",
    "d3_face_plane":          "latch instrument: fits the prop plane from pressed latches, cut-independent",
    "d3_face_centring":       "latch-referenced geometry (where on the face the demo lands), cut-independent",
    "d3_latch_lever":         "latch instrument: tilted-plate vs rotating-fist discriminator, cut-independent",
    "d3_accept_band":         "acceptance bounds from /contact_bounds calibration presses, cut-independent",
    # -- THE CUT ITSELF.  ⛔ Re-cutting the instrument that DEFINES the cut is
    #    circular; `recut` is imported FROM here by everything else.
    "d3_contact_cut":         "IS the frozen cut instrument (§127) — re-cutting it would be circular",
    "d3_abort_screen":        "scores the 32 cell-A aborts, which carry no F/T impulse (0/28) so `recut` returns them UNCHANGED",
    # -- W-FT INSTRUMENT DEVELOPMENT: the runs that BUILT and validated the cut,
    #    superseded by freezing it.  Re-running them under the cut they produced
    #    is circular in the same way.
    "d3_ft_contact":          "§127 instrument build: derived the F/T cut, superseded by freezing it",
    "d3_ft_cut_sensitivity":  "§127 instrument validation: sized the cut's effect BEFORE adoption",
    "d3_ft_cut_oa_check":     "§127 instrument validation: OA-side check before adoption",
    # -- one-off § audits, written for a single question and answered
    "d3_terminal_conditioned":"§127.18 one-off: v_star conditioned on arrival, question answered",
    "d3_terminal_phase":      "§127.19 one-off: phase-vs-magnitude discriminator, question answered",
    "d3_dose_frame":          "§-one-off: commit-height dose frame check; compares calibration heights, cut-independent",
    # -- reports / readers / viz: derive from artifacts, produce no new fit
    "d3_results_recut":       "report generator (.md) — reads *_recut.json only, by construction",
    "d3_knn_gap_read":        "reader: renders W-KNN-GAP artifacts, no fit",
    "d3_operator_notes":      "provenance: the operator weak-take list, not an admission family and not fitted",
    "d3_qc_families":         "Phase 1.2 admission-family overlap; consumes take_qc (itself redirected), no fit",
    "d3_commit_frame_interactive": "visualisation (.html), not an analysis artifact",
    # -- ADMISSION: runs as stage 0 of the driver, BEFORE the batch it defines
    "d3_admission":           "stage-0 pool definition: the batch READS it, so it cannot also be a batch member",
    # -- superseded
    "d3_loso":                "superseded by d3_loso_recut (driver stage 2) on the n=8 pool",
    # -- reports / figures, regenerated in stage 3 or by hand
    "d3_results_table":       "report generator (.md), not an analysis artifact",
    "d3_take_index_map":      "report generator (.md), not an analysis artifact",
}

# ------------------------------------------------------------------- OPEN --
# ⚑ READ, NOT YET DECIDED (2026-09-05).  Every module below HAS been read; what
# is missing is a decision that is Eric's, not the reader's.  ⛔ The gate still
# FAILS on these -- they are not cleared -- but recording the QUESTION is
# strictly better than leaving them indistinguishable from modules nobody has
# opened.  "Undeclared" conflated two very different states; this separates
# them.
# ⛔ Moving a line from here to EXCLUDED/IN_BATCH requires the ANSWER, not a
# re-reading.
OPEN: dict[str, str] = {
    # -- CUT-DEPENDENT AND CURRENTLY STALE.  All fit, all pre-date the §127 cut
    #    (artifacts 08-26 .. 08-31), none has a `_recut` sibling.  This is the
    #    lowdata failure mode exactly: cut-dependent analyses that were never
    #    re-run.  ⚑ `d3_amplification` is the sharpest -- §91 left CALIBRATED
    #    UNCERTAINTY as the estimator's ONE surviving claim, and this is the
    #    gate that tests it, still on the retired cut.
    "d3_amplification":       "STALE on the retired cut: §70/§111 amplification gate — batch, or explicit re-run?",
    "d3_phase_covariance":    "STALE: same gate on the closed-loop gap arm — batch, or explicit?",
    "d3_amp_bodycount":       "STALE: §117.4 mechanism follow-up (estimator vs corpus vs body count) — standing, or one-off?",
    "d3_control_cost":        "§119.2 control-cycle COST in ms/cycle — is this cut-SENSITIVE at all? (pool size moves, timing may not)",
    "d3_cross_corpus_n8":     "Phase 6.1 D2<->D3 transfer — D2 does not move under a D3 re-cut; does the D3 half make it batch?",
    "d3_knn_input":           "W-KNN-INPUT scoping run (k-NN distance-metric scaling) — declared scoping, not confirmatory",
    # -- ABORT FAMILY: the TEST population is cut-invariant (aborts carry no F/T,
    #    0/28, so `recut` returns them unchanged) BUT the models scored on them
    #    are TRAINED on admitted takes, which DO move under the cut.  ⛔ So these
    #    are neither cleanly exempt like `abort_screen` (no fit) nor cleanly
    #    cut-dependent.  The question is whether a training-side shift changes
    #    the abort-safety conclusion (§118.3, §119.1).
    "d3_abort_envelope":      "test takes cut-invariant, TRAINING pool is not — does the abort-safety result need a re-cut?",
    "d3_abort_frontier":      "same: abort battery on the gap arms, cut-invariant tests but re-cut training",
    # -- ⛔ DEPLOYMENT ARTIFACTS, AND THIS IS THE CONSEQUENTIAL ONE.  All three
    #    were run BARE (no `cut` stamp) at 09:40-09:57 on 2026-09-04 -- BEFORE
    #    `d3_contact_cut` was frozen at 13:52 the same day.  They call `load_d3`
    #    and store/replay TAKE SEGMENTS, which end at the contact cut, so the
    #    shipped store and both preflight command streams are built on the
    #    RETIRED cut -- the one §127 showed lands AFTER the bump, leaving
    #    >200 ms of post-contact dwell inside 34 % of admitted takes.
    #    ⚑ For the k-NN this is not a scoring detail: the store IS the model, so
    #    those post-contact frames are literally deployed.
    #    ⛔ NOT re-run here: rebuilding changes `exports/knn_runtime/`, an
    #    outward-facing artifact the robot workspace and HANDOFF.md are written
    #    against.  That is Eric's call, not a re-evaluation side effect.
    "d3_export_knn":          "⛔ shipped k-NN STORE built pre-freeze on the RETIRED cut — rebuild? changes exports/knn_runtime/",
    "d3_preflight_pack":      "⛔ hardware-check command streams built pre-freeze on the RETIRED cut — rebuild?",
    "d3_preflight_pack_knn":  "⛔ same, k-NN arm — and this is the arm actually being deployed (§126)",
    # -- DEPLOYMENT GATES: exercise the streaming state machine against the
    #    model artifact.  Cut-relevant only through the artifact they load, so
    #    they follow whatever is decided for the export above.
    "d3_pipeline_gate":       "streaming gate over the KMP artifact — follows the export decision",
    "d3_knn_pipeline_gate":   "streaming gate over the k-NN artifact — follows the export decision",
    # -- CACHE-FED RE-SCORE: no fit and no `load_d3` -- it re-scores the cached
    #    phase-arm predictions against the measured acceptance band.  Its inputs
    #    (`phase_input.json`, `gap_scale.json`) BOTH have `_recut` siblings and
    #    are redirected, so it is cut-dependent THROUGH them.
    #    ⚑ PRECEDENT: `d3_terminal_apex` is exactly this shape and sits IN the
    #    batch via a `CACHE_ONLY` declaration in the driver.  Following it means
    #    a driver edit (SCRIPTS + CACHE_ONLY), which is why it is proposed here
    #    rather than done silently.
    "d3_accept_phase":        "cache-fed re-score vs the acceptance band — batch + CACHE_ONLY, per the d3_terminal_apex precedent?",
    # -- W-LOTO (§130), born re-cut, currently cited in the record.  Same shape
    #    as the lowdata call: work-order arm run explicitly, or standing batch
    #    member so a future re-cut cannot leave it stale?
    "d3_loto":                "W-LOTO §130.3 — work-order arm run explicitly, or standing batch member?",
    "d3_loto_control":        "W-LOTO §130.7 volume-matched floor — same question",
    "d3_loto_floor":          "W-LOTO order floor — same question",
}

# ⚠ DEBT.  Present in neither bucket on purpose: each needs someone to read it
# and decide.  The gate FAILS while this is non-empty, which is the intent —
# ⛔ do NOT empty it by guessing.
UNCLASSIFIED_NOTE = (
    "each needs a read-and-decide; the gate fails while any remain, by design")


def modules_writing_artifacts() -> dict[str, str]:
    pat = re.compile(r'^OUT\s*=\s*(?:Path\()?["\']([^"\']+)["\']', re.M)
    out = {}
    for p in sorted((ROOT / "experiments").glob("d3_*.py")):
        m = pat.search(p.read_text())
        if m and "notes/d3" in m.group(1):
            out[p.stem] = m.group(1)
    return out


def batch_scripts() -> set[str]:
    txt = DRIVER.read_text()
    body = txt.split('SCRIPTS="', 1)[1].split('"', 1)[0]
    names = set(re.findall(r"d3_\w+", body))
    # stage 2 and stage 0 are named outside the SCRIPTS block
    names |= {"d3_take_qc", "d3_loso_recut", "d3_loso_n8"}
    # stage 2b, declared in its own loop rather than in SCRIPTS
    if "stage 2b" in txt:
        blk = txt.split("stage 2b", 1)[1].split("stage 3", 1)[0]
        names |= set(re.findall(r"d3_\w+", blk))
    return names


def main(argv: list[str]) -> int:
    mods = modules_writing_artifacts()
    inb = batch_scripts()
    in_batch  = sorted(m for m in mods if m in inb)
    excluded  = sorted(m for m in mods if m not in inb and m in EXCLUDED)
    open_q    = sorted(m for m in mods if m not in inb and m not in EXCLUDED
                       and m in OPEN)
    undeclared = sorted(m for m in mods if m not in inb and m not in EXCLUDED
                        and m not in OPEN)

    print("D3 re-run COVERAGE gate  (§129.5)\n")
    print(f"  modules writing a notes/d3 artifact : {len(mods)}")
    print(f"  IN BATCH                            : {len(in_batch)}")
    print(f"  EXCLUDED (declared, with reason)    : {len(excluded)}")
    print(f"  OPEN (read, awaiting a decision)    : {len(open_q)}")
    print(f"  UNDECLARED (nobody has read these)  : {len(undeclared)}")

    if "--list" in argv:
        print("\n-- in batch --");  [print("   ", m) for m in in_batch]
        print("\n-- excluded --")
        for m in excluded: print(f"    {m:<28} {EXCLUDED[m]}")

    if open_q:
        print("\n  ⚑ OPEN — read, but the decision is not the reader's:")
        for m in open_q:
            print(f"    {m:<28} {OPEN[m]}")

    if undeclared:
        print(f"\n  ⚠ UNDECLARED ({UNCLASSIFIED_NOTE}):")
        for m in undeclared:
            print(f"    {m:<28} -> {mods[m]}")
        print("\n  [FAIL] every artifact-writing module must be IN the batch or "
              "EXCLUDED with a reason.")
        print("         ⛔ Do not clear these by guessing — read the module first.")
        return 1

    if open_q:
        print(f"\n  [FAIL] {len(open_q)} module(s) READ but awaiting a decision "
              f"(see OPEN above).")
        print("         ⛔ These are not cleared. Each needs an ANSWER, not a "
              "re-reading.")
        return 1

    print("\n  [PASS] coverage fully declared.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
