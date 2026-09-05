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
    # -- preconditions: run BEFORE the batch, by design, never inside it
    "d3_order_floor_v2":      "§128.9 precondition: measures the floors the batch READS",
    # -- ⛔ NEEDS ITS OWN HARNESS: d3_recut_rerun patches <module>.load_d3 and
    #    <module>.OUT, but the lowdata family splits them across TWO modules --
    #    OUT lives in d3_lowdata_curve, load_d3 in d3_lowdata_cell.  The generic
    #    driver REFUSES it ("cannot re-cut it safely"), which is correct.
    #    ⚑ Precedent for the fix: d3_loso_recut.py.  Until that exists the family
    #    stays on the RETIRED cut and W_LOWDATA_WORK_ORDER.md is bannered
    #    UNQUOTABLE (§129.5).
    "d3_lowdata_curve":       "BLOCKED: needs a d3_lowdata_recut.py harness (OUT and load_d3 in different modules)",
    "d3_lowdata_cross":       "BLOCKED: same lowdata pipeline, same harness gap",
    "d3_lowdata_read":        "BLOCKED: same lowdata pipeline, same harness gap",
    "d3_lowdata_stage0":      "BLOCKED: same lowdata pipeline, same harness gap",
    "d3_lowdata_thin":        "BLOCKED: same lowdata pipeline, same harness gap",
    # -- superseded
    "d3_loso":                "superseded by d3_loso_recut (driver stage 2) on the n=8 pool",
    # -- reports / figures, regenerated in stage 3 or by hand
    "d3_results_table":       "report generator (.md), not an analysis artifact",
    "d3_take_index_map":      "report generator (.md), not an analysis artifact",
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
    undeclared = sorted(m for m in mods if m not in inb and m not in EXCLUDED)

    print("D3 re-run COVERAGE gate  (§129.5)\n")
    print(f"  modules writing a notes/d3 artifact : {len(mods)}")
    print(f"  IN BATCH                            : {len(in_batch)}")
    print(f"  EXCLUDED (declared, with reason)    : {len(excluded)}")
    print(f"  UNDECLARED                          : {len(undeclared)}")

    if "--list" in argv:
        print("\n-- in batch --");  [print("   ", m) for m in in_batch]
        print("\n-- excluded --")
        for m in excluded: print(f"    {m:<28} {EXCLUDED[m]}")

    if undeclared:
        print(f"\n  ⚠ UNDECLARED ({UNCLASSIFIED_NOTE}):")
        for m in undeclared:
            print(f"    {m:<28} -> {mods[m]}")
        print("\n  [FAIL] every artifact-writing module must be IN the batch or "
              "EXCLUDED with a reason.")
        print("         ⛔ Do not clear these by guessing — read the module first.")
        return 1

    print("\n  [PASS] coverage fully declared.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
