"""Freeze the fist-bump orientation metric + 2·sigma_within thresholds
(track-C invariant 6) — run and committed BEFORE any held-out LOSO scoring.

Metric (task-defined orientation, roll NOT quotiented out): full geodesic
angle on the relative contact orientation — controlled fist expressed in the
observed-fist frame at first touch (``quat_rel(q_obs, q_ctrl)`` = the
Variant-B target quantity) — i.e. the ``eval.score.score_prediction_fullrot``
angle applied at the contact pose.

sigma_within definition: within each pooling unit, compute each usable
take's geodesic deviation from the unit's hemisphere-aligned quaternion
mean; sigma_within = RMS of those deviations pooled across the TRAINING
fold's units. Threshold = 2·sigma_within. Cross-person spread never enters
(invariant 6); rejects never enter.

Pooling unit (updated 2026-07-10 for the 5-subject freeze): subsession ×
TEMPO CELL where tempo labels exist — the FB6 finding: fb0710's contact
orientation is tempo-/time-dependent (between-cell roll offsets 12–27°,
pooled 12.6° vs per-cell 4.7–6.7°), so pooling FB6 across cells would
inflate sigma_within with a systematic between-condition offset that is not
take-to-take spread. Sessions without tempo labels keep the subsession
unit (pilot bags are whole sessions, FB_2026_07_08 splits at the marker-fix
boundary).

Folds (LOSO over observed agents, invariant 9): derived from the registry —
training = all units of the four non-held-out subjects.

Context recorded alongside (NOT thresholds): the static-check roll-tolerance
datum — participants' subjective successful-bump roll limits (±21–47°) —
which upper-bounds how strict an orientation criterion the TASK itself needs.

Run: python3 -m experiments.freeze_thresholds_fistbump
Output: notes/fistbump_qc/frozen_thresholds_loso_5subj.json (committed
before any held-out number is looked at; the 2- and 3-subject freeze is
preserved untouched in frozen_thresholds_loso.json).
"""

from __future__ import annotations

import json
import os
from datetime import date

import numpy as np

from experiments.fistbump_qc import quat_mean, quat_angle_deg
from experiments.dataset_fistbump import iter_takes, SUBJECT

OUT_JSON = ("/home/eric/Devel/kmp/notes/fistbump_qc/"
            "frozen_thresholds_loso_5subj.json")
STATIC_CHECK_JSON = ("/home/eric/Devel/kmp/notes/fistbump_qc/FB_2026_07_08/"
                     "static_check.json")


def main():
    # usable contact rel-quats grouped by pooling unit
    # (subsession × tempo cell where tempo labels exist — see docstring)
    units: dict[str, list] = {}
    takes_used: dict[str, list] = {}
    for item in iter_takes():
        qc = item["qc"]
        if qc.status == "reject" or qc.q_rel_contact is None:
            continue
        unit = item["subsession"] + (f"@{item['tempo']}" if item["tempo"]
                                     else "")
        units.setdefault(unit, []).append(qc.q_rel_contact)
        takes_used.setdefault(unit, []).append(
            f"{item['session']}:t{item['take']:02d}")

    subject_of_unit = {u: SUBJECT[u.split("-")[0].split("@")[0]]
                       for u in units}
    subjects = sorted(set(subject_of_unit.values()))

    # per-unit deviations from the unit mean; units too small to carry a
    # within-spread (FB5-d1 n=2, FB5-d5 n=1 — donning segments cut short by
    # the plate falls) are excluded from sigma pooling: an n=1 unit deviates
    # 0 from its own mean and would bias sigma down.
    MIN_UNIT_N = 3
    unit_devs = {}
    for u, qs in units.items():
        if len(qs) < MIN_UNIT_N:
            print(f"  (unit {u} n={len(qs)} < {MIN_UNIT_N} — "
                  f"excluded from sigma pooling)")
            continue
        qm = quat_mean(np.array(qs))
        unit_devs[u] = [quat_angle_deg(q, qm) for q in qs]

    folds = {}
    print("=== frozen 2*sigma_within thresholds (LOSO training folds) ===")
    for held_out in subjects:
        train_units = [u for u in unit_devs if subject_of_unit[u] != held_out]
        pooled = np.concatenate([unit_devs[u] for u in train_units])
        sigma = float(np.sqrt(np.mean(pooled ** 2)))
        folds[f"test={held_out}"] = dict(
            training_units={u: dict(n=len(unit_devs[u]),
                                    rms_deg=round(float(np.sqrt(np.mean(
                                        np.array(unit_devs[u]) ** 2))), 3),
                                    takes=takes_used[u])
                            for u in train_units},
            n_pooled=int(len(pooled)),
            sigma_within_deg=round(sigma, 3),
            threshold_2sigma_deg=round(2 * sigma, 3),
        )
        print(f"  test={held_out:7s} train units {train_units} "
              f"n={len(pooled)}  sigma_within={sigma:.2f}°  "
              f"threshold={2 * sigma:.2f}°")

    context = {}
    static_jsons = {
        "fb0708": STATIC_CHECK_JSON,
        "pilot": ("/home/eric/Devel/kmp/notes/fistbump_qc/"
                  "FB_2026_07_07_Recapture/static_check.json"),
        "fb0709": ("/home/eric/Devel/kmp/notes/fistbump_qc/"
                   "FB_2026_07_09/static_check.json"),
        "fb0710": ("/home/eric/Devel/kmp/notes/fistbump_qc/"
                   "FB_2026_07_10/static_check.json"),
        "fb0710b": ("/home/eric/Devel/kmp/notes/fistbump_qc/"
                    "FB2_2026_07_10/static_check.json"),
    }
    for subj, path in static_jsons.items():
        if os.path.exists(path):
            with open(path) as f:
                sc = json.load(f)
            context[f"static_check_roll_tolerance_deg[{subj}]"] = \
                sc["roll_range_deg"]
            context[f"static_check_hold_vs_dynamic_deg[{subj}]"] = \
                sc["hold_vs_dynamic_contact_deg"]

    out = dict(
        frozen_on=str(date.today()),
        metric=("full geodesic angle (deg) on rel contact orientation "
                "quat_rel(q_obs, q_ctrl) at first touch; roll included "
                "(task-defined, invariant 6); scorer: "
                "eval.score.score_prediction_fullrot"),
        sigma_definition=("RMS geodesic deviation from the per-unit "
                          "hemisphere-aligned quaternion mean, pooled across "
                          "the training fold's units; unit = subsession x "
                          "tempo cell where tempo labels exist (FB6 finding: "
                          "between-cell offsets are systematic, not "
                          "take-to-take spread), else subsession; usable "
                          "(clean+warn) takes only"),
        folds=folds,
        context=context,
        note=("Frozen before any held-out 5-subject LOSO scoring. "
              "Cross-person spread excluded by construction. FB3 pre/post "
              "pooled as separate units (marker-fix boundary); FB6/FB7 pool "
              "per tempo cell."),
    )
    with open(OUT_JSON, "w") as f:
        json.dump(out, f, indent=1)
    print(f"\n  frozen -> {OUT_JSON}")


if __name__ == "__main__":
    main()
