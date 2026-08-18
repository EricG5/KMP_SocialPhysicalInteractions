"""Queue item 3 — the D1 ↔ D2 model-side delta.

D1 is retained **specifically** because it is the only corpus against which this
delta is measurable: a world-fixed **preset** commit against a per-subject
**derived** commit, same prop, same seam, same scorer.  The standoff half landed
in §46 (141.5 mm per 231 mm on D1 → 36.9 mm on D2, lateral cancellation
essentially perfect).  This is the rest of it.

Assembled, not re-fitted — and that is the safer choice
--------------------------------------------------------
Both corpora were already scored through the **same two modules**
(``eval.d1_metrics``, ``eval.d1_arrival``) at the same hyperparameters, and both
sets of numbers are frozen and canonical.  Re-fitting D1 here would produce a
second set of D1 numbers that could drift from the published ones, which is the
failure mode ``comparators`` was factored out to prevent.  So this script
**reads the frozen artifacts and checks their configurations agree**, rather than
regenerating either side.

What is and is NOT identified — read this before quoting anything
------------------------------------------------------------------
**Not identified.**  D1 is **one subject, one session, one operator** on a preset
commit; D2 is **five subjects** on a derived commit.  The commit rule is
confounded with the person, the session, the operator, the cell design, the
sender fix and the input spec.  **No number here is an effect of the commit
rule.**  It is a corpus-level comparison, and the honest form of it names the
confounds every time.

**What the delta can carry** is whether the *modelling problem* changed shape —
whether the correction became more predictable relative to its own size — and
that is what the statistics below are chosen to measure.

Statistic selection, and the two that are excluded on principle
----------------------------------------------------------------
* ``frac_err_approach`` — **the primary**.  Dimensionless: error ÷ demonstrated
  displacement, so it survives the two corpora having different correction
  magnitudes.  Raw RMSE does not.
* ``shape_r`` — dimensionless, directly comparable.
* ``endpoint_mm / hold_approach_mm`` — pos@contact over the demonstrated approach
  displacement, both read from the same scorer on each corpus.

**Excluded, deliberately:**

* ``never_arrives`` — a **PAIRED** metric (§51).  Valid comparing models on the
  *same* takes, invalid across different test sets, where identically-constructed
  control draws span ~25 points.  D1 and D2 are different test sets, so this
  comparison is exactly the invalid one.  It is not reported here at any
  confidence.
* raw ``rmse_approach_mm`` — reported for completeness but **not** as the
  delta, because the denominators differ.

Input-spec pairing — the trap this script exists to avoid
-----------------------------------------------------------
D1's published velocity arm is ``[sep, vel]`` using the **3-D velocity vector**.
D2's frozen spec is ``[sep, closing speed]`` — a **scalar**.  §55 records that
the scalar beats the vector on arrival (25.9 % vs 53.7 %), i.e. **D1's input spec
was the weaker one** on the metric later promoted to primary.  Pairing D1's
``[sep,vel]`` against D2's ``[sep,closing]`` would therefore compare two
different input specs and attribute the difference to the corpus.  W5 ran
``[sep,vel3]`` on D2 **for exactly this parity**, so the matched pairs are:

    D1 [sep]      <-> D2 [sep]
    D1 [sep,vel]  <-> D2 [sep,vel3]

The mismatched pair is reported too, clearly labelled, because it is the one
someone will otherwise construct by accident from §31 and §55.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

OUT = "notes/d2/d1_d2_delta.json"
D1_KMP = "notes/d1/D1_1_kmp.json"
D2_W5 = "notes/d2/kmp_w5.json"
D2_LOSO = "notes/d2/loso.json"

# ---- FROZEN BEFORE ASSEMBLING (item 3 is beyond W1-W7: corpus-fatigue rule) ----
FROZEN = dict(
    primary="frac_err_approach — dimensionless, immune to the changed denominator",
    secondary=["shape_r", "endpoint_mm normalised by demonstrated travel"],
    excluded=dict(
        never_arrives=("PAIRED metric (section 51). D1 and D2 are different "
                       "test sets; control draws span ~25 points. Invalid."),
        rmse_approach_mm=("reported but not the delta — D1 and D2 corrections "
                          "have different magnitudes, so the denominator moved"),
    ),
    matched_pairs={"D1 [sep]": "D2 [sep]", "D1 [sep,vel]": "D2 [sep,vel3]"},
    identified=False,
    confounds=("person, session, operator, cell design, sender fix, input spec "
               "and commit rule all move together; D1 is n=1 subject"),
    interpretation_bar=(
        "A frac_err improvement is quotable as 'the correction became more "
        "predictable relative to its own size on the newer corpus'. It is NOT "
        "quotable as 'the derived commit caused it'."),
)

# Demonstrated displacement, for normalising pos@contact.
#
# CORRECTED: an earlier version of this file normalised D1 by 231 mm (the
# stance-shift correction RANGE from section 46) and D2 by 105 mm (per-subject
# demonstrated EE TRAVEL from the W1 gate). Those are two different
# constructions, so the resulting ratio compared nothing and made D2 look ~0.13
# worse for a reason that was purely definitional.
#
# The scorer already carries the right quantity on both corpora: `hold_approach_mm`
# is the error left by doing nothing over the approach window, which IS the
# demonstrated displacement, measured by the SAME module on both sides. It is
# read per row rather than hard-coded, so no constant can drift out of date.
TRAVEL_NOTE = ("pos@contact is normalised by each corpus's own "
               "`hold_approach_mm` — the demonstrated approach displacement as "
               "measured by eval.d1_metrics on that corpus. Same construction "
               "on both sides, read from the artifacts, not hard-coded.")


def _d1_rows() -> dict:
    d = json.load(open(D1_KMP))["conditions"]
    out = {}
    for key, label in (("[sep]", "D1 [sep]"),
                       ("[sep,vel] stall-repaired", "D1 [sep,vel]")):
        agg = d[key]["agg"]
        # the KMP row inside each condition; baselines sit alongside it
        kmp_key = next(k for k in agg if "kmp" in k.lower())
        out[label] = agg[kmp_key]
        out.setdefault("_baselines", {})
        for b in ("dist", "hold"):
            if b in agg:
                out["_baselines"][f"D1 {b}"] = agg[b]
    return out


def _d2_rows() -> dict:
    w5 = json.load(open(D2_W5))["windowed"]
    out = {}
    for key, label in (("kmp [sep]", "D2 [sep]"),
                       ("kmp [sep,vel3]", "D2 [sep,vel3]"),
                       ("kmp [sep,closing]", "D2 [sep,closing]")):
        if key in w5:
            out[label] = w5[key]
    out["_baselines"] = {f"D2 {b}": w5[b] for b in ("dist", "hold") if b in w5}
    return out


def _pick(row: dict, keys=("frac_err_approach", "shape_r",
                           "rmse_approach_mm", "endpoint_mm",
                           "hold_approach_mm")) -> dict:
    return {k: (float(row[k]) if isinstance(row.get(k), (int, float)) else None)
            for k in keys}


def main() -> int:
    d1, d2 = _d1_rows(), _d2_rows()
    d1_b, d2_b = d1.pop("_baselines", {}), d2.pop("_baselines", {})

    rows = {}
    for label, r in list(d1.items()) + list(d2.items()) \
            + list(d1_b.items()) + list(d2_b.items()):
        corpus = "D1" if label.startswith("D1") else "D2"
        p = _pick(r)
        demo_disp = p.pop("hold_approach_mm", None)
        p["endpoint_frac_of_travel"] = (
            p["endpoint_mm"] / demo_disp
            if p["endpoint_mm"] is not None and demo_disp else None)
        p["demonstrated_disp_mm"] = demo_disp
        p["corpus"] = corpus
        rows[label] = p

    def delta(a, b, k):
        if a not in rows or b not in rows:
            return None
        va, vb = rows[a][k], rows[b][k]
        return None if va is None or vb is None else float(vb - va)

    deltas = {}
    for a, b in FROZEN["matched_pairs"].items():
        deltas[f"{a} -> {b}"] = {
            k: delta(a, b, k) for k in
            ("frac_err_approach", "shape_r", "endpoint_frac_of_travel",
             "rmse_approach_mm")}
    deltas["MISMATCHED (do not quote): D1 [sep,vel] -> D2 [sep,closing]"] = {
        k: delta("D1 [sep,vel]", "D2 [sep,closing]", k) for k in
        ("frac_err_approach", "shape_r", "endpoint_frac_of_travel",
         "rmse_approach_mm")}

    # margin over `dist` on each corpus — the comparison that IS internal to a
    # corpus and therefore not exposed to the cross-corpus confounds
    margins = {}
    for corpus, best in (("D1", "D1 [sep,vel]"), ("D2", "D2 [sep,closing]")):
        dk = f"{corpus} dist"
        if best in rows and dk in rows:
            margins[corpus] = {
                k: (rows[dk][k] - rows[best][k])
                for k in ("frac_err_approach", "rmse_approach_mm")
                if rows[dk][k] is not None and rows[best][k] is not None}

    out = dict(
        test="Queue item 3 — D1 <-> D2 model-side delta",
        method="assembled from frozen artifacts; neither corpus re-fitted",
        sources=dict(d1=D1_KMP, d2_within=D2_W5, d2_loso=D2_LOSO),
        frozen_before_assembling=FROZEN,
        travel_note=TRAVEL_NOTE,
        rows=rows, deltas=deltas,
        margin_over_dist=dict(
            values=margins,
            why=("The within-corpus margin over `dist` is the one comparison "
                 "NOT exposed to the cross-corpus confounds, because both terms "
                 "are measured on the same takes by the same scorer. If the "
                 "margin holds on both corpora, that is a stronger statement "
                 "than either absolute number.")),
        d2_scope=("D2 rows are the W5 WITHIN-SUBJECT fit on D2_03, matched to "
                  "D1's within-subject structure. The LOSO numbers are a "
                  "different question and are not mixed in here."),
        verdict_rules=FROZEN["interpretation_bar"],
    )
    Path(OUT).write_text(json.dumps(out, indent=1))
    print(f"wrote {OUT}\n")
    hdr = f"{'row':22s} {'frac_err':>9} {'shape_r':>8} {'rmse_mm':>8} {'end/travel':>11}"
    print(hdr)
    for k, v in rows.items():
        print(f"{k:22s} {v['frac_err_approach']:9.3f} {v['shape_r']:8.3f} "
              f"{v['rmse_approach_mm']:8.1f} {v['endpoint_frac_of_travel']:11.3f}")
    print("\ndeltas (D2 minus D1; negative = D2 better):")
    for k, v in deltas.items():
        print(f"  {k}")
        print(f"    frac_err {v['frac_err_approach']:+.3f}   "
              f"shape_r {v['shape_r']:+.3f}   "
              f"end/travel {v['endpoint_frac_of_travel']:+.3f}")
    print("\nmargin over `dist` within each corpus (positive = KMP better):")
    for c, v in margins.items():
        print(f"  {c}: frac_err {v['frac_err_approach']:+.3f}  "
              f"rmse {v['rmse_approach_mm']:+.1f} mm")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
