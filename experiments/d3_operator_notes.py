#!/usr/bin/env python3
"""D3 — the operator's weak-take list, resolved and cross-checked.

⚑ IT IS NOT AN EXCLUSION LIST.  Eric, 2026-08-25: *"if the rejection metrics for
these demos don't deem them to be removed, then can keep them in — I just
highlighted these takes for further investigation."*  So the list is a
**verification input on the automatic gates**, not a third admission family:
nothing is dropped on its authority alone.  That is the stronger design — a
human filter correlates with ATTENTION as well as with data quality, and this
way the corpus carries no attention-shaped exclusion at all.

What it buys instead: an **independent check on where the automatic thresholds
sit**.  Six takes an operator felt were slightly wrong; the gates caught the two
that mattered and passed four; the operator is content with the four.

⚑ THE INDEX CONVENTION IS **1-BASED SESSION ORDER** — `segment_idx = n - 1` —
NOT `take_idx`, and it is CONFIRMED rather than inferred.  All three of P2's
non-abort notes land EXACTLY on entries in the export's own `DEFECTS.md`, and
the wording matches:

  (P2,  3) "early movement"              -> seg  2  defect `oa_launched_early`
  (P2, 24) "stood at nominal not near"   -> seg 23  defect `standoff_not_realized`
                                            ("commanded near, realized -30 mm")
  (P2, 34) "CA moved too much on abort"  -> seg 33  defect `abort_ran_as_full_approach`

Under `take_idx` those three resolve to segs 3, 35 and 4 — **zero defect
entries**.  Under `segment_idx` they resolve to segs 3, 24 and 34 — also zero.
Two further hits, on other subjects and other artifacts, agree:
  (P6, 32) -> seg 31, margin -14.0 mm, the ONLY automatic-gate failure among
      all eighteen candidate rows.
  (P8, 25) -> seg 24, `ca_wait_ms` 3037.5 = rank 1 of 352.

⚠ (P1, 25) is the ONLY note with no independent corroboration in any frozen
artifact.  That is not evidence against it — a glancing contact is §84's
behavioural marker->contact-point variation, and the tracked-point margin is
structurally blind to it.  It is labelled, not promoted, and under Eric's rule
it changes nothing either way.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

OUT = Path("notes/d3/operator_notes.json")

# (subject, operator index, reason).  Index is 1-BASED SESSION ORDER.
NOTES = [
    ("P1", 25, "bad contact"),
    ("P2", 3, "early movement"),
    ("P2", 24, "stood at nominal instead of near — does not count as a near demo"),
    ("P2", 34, "CA moved too much on abort"),
    ("P6", 32, "bad/misaligned contact"),
    ("P8", 25, "OA went early but then reset and completed a good interaction"),
]

# Latch notes — these do not name a take; they name a `k` press.
LATCH_NOTES = [
    ("P4", "first latch of the re-don: OA pulled away, use the others"),
    ("P7", "last latch bound for the right: OA moved, another regular latch was used"),
]

# Corroboration found for each, and the confidence it earns.  "strong" = a
# quantity in a frozen artifact matches the note's own words and does so ONLY
# under this index convention.
CORROB = {
    ("P2", 3): ("strong", "seg 2 carries DEFECTS.md `oa_launched_early` — the "
                          "export's own register, same words"),
    ("P2", 24): ("strong", "seg 23 carries DEFECTS.md `standoff_not_realized`: "
                           "commanded near, realized -30 mm. Already excluded "
                           "from the standoff comparison by that item's own logic"),
    ("P2", 34): ("strong", "seg 33 carries DEFECTS.md `abort_ran_as_full_approach`; "
                           "EE advance 87.7 mm, 3 s toward-gain 34.2 — independently "
                           "role=drop in abort_screen.json"),
    ("P6", 32): ("strong", "seg 31 margin -14.0 mm — the only admit=False row "
                           "among all candidates"),
    ("P8", 25): ("strong", "seg 24 ca_wait_ms 3037.5 — rank 1 of 352"),
    ("P1", 25): ("none", "no corroboration in any frozen artifact: seg 24 margin "
                         "21.4 mm is ABOVE the corpus median 13.4, it passes both "
                         "gates, no DEFECTS.md entry, F/T peak at the 33rd "
                         "percentile. A glancing contact the tracked-point margin "
                         "cannot see (§84) is consistent but is not shown"),
}


def main() -> int:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from dataset_d3 import _defects
    dfx = {(k[0][3:5], k[1]): v.get("defect") for k, v in _defects().items()}
    qc = {(r["subject"][3:5], r["segment_idx"]): r
          for r in json.load(open("notes/d3/take_qc.json"))["per_take"]}
    ab = {(r["subject"][3:5], r["segment_idx"]): r
          for r in json.load(open("notes/d3/abort_screen.json"))["takes"]}

    rows = []
    for sub, n, why in NOTES:
        seg = n - 1
        r = qc[(sub, seg)]
        conf, ev = CORROB[(sub, n)]
        a = ab.get((sub, seg))
        rows.append(dict(
            subject=f"D3_{sub}_Session", operator_index=n, segment_idx=seg,
            take_idx=r["take_idx"], cell=r["cell"], reason=why,
            confidence=conf, corroboration=ev,
            margin_mm=r["margin_mm"], ca_wait_ms=r["ca_wait_ms"],
            auto_admit=r["admit"], auto_fail=r["fail"],
            abort_role=(a or {}).get("role"),
            export_defect=dfx.get((sub, seg)),
            # ⚑ Eric's rule: the note alone never removes a take.  A take leaves
            # only if an AUTOMATIC family removes it.
            excluded_by_automatic=bool(
                not r["admit"] or (a or {}).get("role") in ("drop", "eval_only")),
            excluded_by_note_alone=False))

    n_new = sum(not r["excluded_by_automatic"] for r in rows)
    art = dict(
        index_convention="1-based session order (segment_idx = operator_index - 1)",
        convention_evidence="four of six notes resolve ONLY under this convention; "
                            "see module docstring",
        role="VERIFICATION on the automatic gates, not an exclusion list — a "
             "note alone never removes a take (Eric, 2026-08-25)",
        n_notes=len(rows), n_excluded_by_automatic=len(rows) - n_new,
        n_kept=n_new, n_excluded_by_note_alone=0,
        takes=rows, latch_notes=LATCH_NOTES)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(art, indent=1))

    print(f"{'note':10} {'seg':>4} {'take':>4} {'cell':6} {'margin':>7} {'wait':>8} "
          f"{'auto':>6} {'conf':>7} {'DEFECTS.md':26} reason")
    for r in rows:
        auto = "PASS" if r["auto_admit"] else f"FAIL{r['auto_fail']}"
        if r["abort_role"]:
            auto = f"{auto}/{r['abort_role']}"
        print(f"{r['subject'][3:5]}/{r['operator_index']:<7d} {r['segment_idx']:4d} "
              f"{r['take_idx']:4d} {r['cell']:6} {r['margin_mm']:7.1f} "
              f"{r['ca_wait_ms']:8.1f} {auto:>6} {r['confidence']:>7} "
              f"{str(r['export_defect'] or '-'):26} {r['reason'][:34]}")
    print(f"\n{len(rows)} notes: {len(rows)-n_new} removed by an AUTOMATIC family, "
          f"{n_new} KEPT (the note alone never removes a take)")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
