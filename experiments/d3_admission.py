#!/usr/bin/env python3
"""D3 — THE single source of truth for who trains and who is scored.

Every D3 evaluation module calls this, so that a floor measured in Phase 1 is a
floor for the numbers produced in Phase 2.  ⛔ A resolution floor measured on a
different take set than the comparison it bounds is §77's error in its purest
form — a null drawn from the wrong place.

FOUR admission inputs, and they are NOT the same kind of thing:

  1. §86 GATE (automatic, exhaustive) — `demo_on_face`, `no_lunge`,
     `not_too_late`, thresholds frozen from D2 and NOT re-tuned.
  2. §102 ABORT SCREEN (automatic, cell A only) — R1 splits hold-confirming
     from advanced, R2 drops operator errors.
  3. `DEFECTS.md` (automatic, CAPTURE-side, exhaustive) — ⚑ admissible as a
     real family because the export states it is *"a uniform criterion computed
     on all 352 takes, not an operator's recollection"*.  It catches the ONLY
     coordination fault nothing here sees: `oa_launched_early` is `hold_s`
     (commit -> FIST onset) while `no_lunge` is `ca_wait_ms` (commit -> ARM
     launch).  **The §86 family scores the ROBOT's timing; the OA-side fault has
     no gate.**  Registered as a Phase-1 finding, pre-registered here before any
     fit, and NOT patched into the gate thresholds (which stay frozen).
  4. OPERATOR NOTES — ⛔ **NOT an admission input.**  Eric, 2026-08-25: a note
     alone never removes a take.  Carried for verification only (§102.7).

⚑ TRAINING and SCORING are independent choices (§86's 2x2).  The default is
`train_admitted / score_all`: filtering the TEST set asks an easier question and
is never a headline.
"""
import json
from pathlib import Path

OUT = Path("notes/d3/admission.json")

# capture-side defects that disqualify a take from TRAINING.  `standoff_not_
# realized` is a DESIGN-MATRIX defect, not a quality one — it is handled per
# item by the analysis that uses standoff, never by removing the take.
TRAIN_DISQUALIFYING_DEFECTS = {"oa_launched_early", "abort_ran_as_full_approach"}


def sets(meta) -> dict:
    """``meta`` = the loader's meta list (any order).  Returns index arrays."""
    qc = {(r["subject"], r["segment_idx"]): r
          for r in json.load(open("notes/d3/take_qc.json"))["per_take"]}
    ab = {(r["subject"], r["segment_idx"]): r
          for r in json.load(open("notes/d3/abort_screen.json"))["takes"]}

    train, score, probe, dropped = [], [], [], []
    why = {}
    for i, m in enumerate(meta):
        k = (m["subject"], m["segment_idx"])
        q, a = qc[k], ab.get(k)
        defect = m.get("defect")
        r = []
        if a is not None:                       # cell A
            if a["role"] == "drop":
                r.append("abort_operator_issue")
            elif a["role"] == "eval_only":
                r.append("abort_advanced")
        if defect in TRAIN_DISQUALIFYING_DEFECTS:
            r.append(f"capture:{defect}")
        if not q["admit"]:
            r.append("gate:" + ",".join(q["fail"]))

        if a is not None and a["role"] == "drop":
            dropped.append(i)
        elif a is not None and a["role"] == "eval_only":
            probe.append(i)                     # safety probe only
        else:
            score.append(i)                     # every bump + hold-confirming abort
            if not r:
                train.append(i)
        why[f"{k[0]}:{k[1]}"] = r or None

    return dict(train=train, score=score, safety_probe=probe, dropped=dropped,
                reasons=why)


def main() -> int:
    from dataset_d3 import load_corpus
    _, meta = load_corpus(verbose=False)
    s = sets(meta)
    n = len(meta)
    print(f"{n} takes -> train {len(s['train'])}  score {len(s['score'])}  "
          f"safety-probe {len(s['safety_probe'])}  dropped {len(s['dropped'])}")
    from collections import Counter
    c = Counter(r for v in s["reasons"].values() if v for r in v)
    for k, v in c.most_common():
        print(f"  {k:34} {v}")
    per = {}
    for i in s["train"]:
        per[meta[i]["subject"]] = per.get(meta[i]["subject"], 0) + 1
    print("\ntraining takes per subject (a LOSO fold trains on all but one):")
    for k, v in sorted(per.items()):
        print(f"  {k[3:5]}  {v:3d}   fold-out trains on {len(s['train'])-v}")
    OUT.write_text(json.dumps(dict(
        n_takes=n, n_train=len(s["train"]), n_score=len(s["score"]),
        n_safety_probe=len(s["safety_probe"]), n_dropped=len(s["dropped"]),
        per_subject_train=per, reasons=s["reasons"],
        train_disqualifying_defects=sorted(TRAIN_DISQUALIFYING_DEFECTS)), indent=1))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    raise SystemExit(main())
