"""The per-subject contact offset, measured from the `k`-press latches.

**Single source of truth for the fixture geometry.**  Everything that compares
the *fist* to the *EE* in absolute terms needs to know what offset to expect at
contact, and until 2026-08-17 every consumer estimated it from the very contacts
it was scoring (:func:`eval.d1_arrival.calibrate_contact_surface`).  The
contact-latch export removes that circularity.

Which metrics this affects, and which are structurally immune
-------------------------------------------------------------
**Immune — do NOT "correct" these.**  ``endpoint_mm`` (`pos@contact`),
``rmse_*``, ``frac_err_*``, ``shape_r``, hold creep, jerk and the eq.26
covariance all compare **predicted EE to demonstrated EE**, i.e. the *same
tracked point on the same rigid prop*.  The fixture offset appears in both terms
and cancels exactly.  `pos@contact`'s defect is the temporal/spatial
**conflation** §79 identified, not a missing offset — applying one would be a
second error on top of the first.

**Affected — these compare the FIST to the EE.**  The signed gap
``g(t) = (p_fist − p_EE)·û − s₀`` and everything derived from it: signed ``Δt``,
``never_arrives``, ``min_gap``, the residual-gap figure, and §79's
alignment/shortfall decomposition.  ``s₀ = (R_EE · r̄) · û``, so ``r̄`` sets the
contact plane directly.

Admission
---------
``usable_for_offset`` (the export's own flag: fist genuinely at the prop, and the
EE window reproduces the published quaternion) **and** ``corpus_role ==
'scoring_demos'`` (a subject's latches are not all from its released bag) **and**
a stillness bar on the in-window position sd.  The stillness bar is declared
*here* rather than in the export because the export deliberately leaves it a
judgement instead of a second hidden threshold.

Sign
----
The export stores ``d_ee_* = (EE contact face) − (body origin)`` in EE
coordinates.  Consumers here work in ``r = fist − EE``.  **They are negatives.**
Inverting it displaces the contact plane by twice the offset and leaves every
count, label and travel distance intact — the D2-3 failure mode exactly.
"""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

LATCH_CSV = Path("data/D2_contact_alignment_20260817/contact_alignment.csv")
SUBJECTS = ("D2_01", "D2_02", "D2_03", "D2_04", "D2_05")
STILL_MAX_MM = 20.0


def _rows() -> list[dict]:
    rows = [r for r in csv.DictReader(LATCH_CSV.open())
            if r["body"] == "Observed_Hand" and r["usable_for_offset"] == "True"]
    if not rows:
        raise RuntimeError(f"no usable Observed_Hand latches in {LATCH_CSV}")
    return rows


def _r_fist_minus_ee_mm(r: dict) -> np.ndarray:
    """``r = fist − EE`` in prop coordinates, mm.  Note the negation."""
    return -np.array([float(r["d_ee_x_mm"]), float(r["d_ee_y_mm"]),
                      float(r["d_ee_z_mm"])])


def _stillness_mm(r: dict) -> float:
    return max(float(r["ee_pos_sd_max_mm"]), float(r["body_pos_sd_max_mm"]))


def latch_reference(still_max_mm: float = STILL_MAX_MM) -> dict:
    """Per-subject ``r̄`` in EE/prop coordinates, in **metres**, plus provenance.

    Returned in metres because every consumer (`gap`, `score_arrival`,
    `calibrate_contact_surface`) works in metres; the export and this module's
    diagnostics are in mm.  Mixing the two is a 1000× error of exactly the kind
    D2-3 flags for ``delta_vec``.
    """
    rows = _rows()
    keep = [r for r in rows if _stillness_mm(r) <= still_max_mm]
    ref, detail = {}, {}
    for s in SUBJECTS:
        sc = [r for r in keep
              if r["subject"] == s and r["corpus_role"] == "scoring_demos"]
        allb = [r for r in keep if r["subject"] == s]
        if not sc:
            raise RuntimeError(f"{s}: no still scoring-bag latch survives the bar")
        V = np.array([_r_fist_minus_ee_mm(r) for r in sc])
        ref[s] = V.mean(axis=0) * 1e-3                      # -> metres
        detail[s] = dict(
            n_scoring_bag=len(sc), n_all_bags=len(allb),
            n_dropped_for_motion=int(sum(
                1 for r in rows if r["subject"] == s
                and _stillness_mm(r) > still_max_mm)),
            bags=sorted({r["bag"] for r in sc}),
            r_ref_mm=V.mean(axis=0).tolist(),
            within_bag_sd_mm=V.std(axis=0).tolist(),
            all_bags_mean_mm=np.array(
                [_r_fist_minus_ee_mm(r) for r in allb]).mean(axis=0).tolist())
    return dict(ref=ref, per_subject=detail, stillness_bar_mm=still_max_mm,
                n_usable_rows=len(rows), n_after_stillness=len(keep),
                source=str(LATCH_CSV),
                sign="r = fist - EE (export stores EE - body; negated here)")


def donning_reproducibility(still_max_mm: float = STILL_MAX_MM) -> dict:
    """Within- vs across-donning spread of the fixture offset (D2_01, 8 bags).

    This is the re-don repeat that has been open since D1 (open item 25),
    arriving as a by-product of the latch export.  **It is the floor on how well
    any per-subject reference can be known**, and it is why the demo-derived and
    latch-derived references differing by 5–14 mm is scatter rather than a
    systematic landing offset.
    """
    keep = [r for r in _rows() if _stillness_mm(r) <= still_max_mm
            and r["subject"] == "D2_01"]
    by_bag: dict[str, list] = {}
    for r in keep:
        by_bag.setdefault(r["bag"], []).append(_r_fist_minus_ee_mm(r))
    means = np.array([np.mean(v, axis=0) for v in by_bag.values()])
    within = np.mean([np.std(v, axis=0) for v in by_bag.values()], axis=0)
    return dict(subject="D2_01", n_donnings=len(by_bag), bags=sorted(by_bag),
                within_donning_sd_mm=within.tolist(),
                across_donning_sd_mm=means.std(axis=0).tolist())
