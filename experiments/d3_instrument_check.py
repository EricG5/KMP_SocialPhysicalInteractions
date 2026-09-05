"""D3 Phase 3 — is each design axis still an INSTRUMENT?

The half of the midway check that can only pay off now.  Each item is a
**pre-registered question with a D2 reference and a named capture-side remedy**,
because a factor that has stopped moving the query is a recruitment/protocol
problem for P4–P8, not an analysis problem for October.

⚑ **The two frames are not interchangeable and every item below states which it
uses** (D2-4).  The **derivation frame** has +X = robot→**torso** bearing and is
where ``delta_vec`` lives; the **model commit frame** has +X = robot→**fist**
bearing and is what the model actually sees.  They differ by the fist's lateral
offset — measured at ~9–10° on D2 — and a consumer that assumes one throughout
mis-attributes the entire lateral ladder.

The seven questions
-------------------
============ ======================================= ==========================
item         question                                D2 / export reference
============ ======================================= ==========================
3.1 ``d``    does the back-off still move the query? dX/dd = 1.00 (D2);
                                                     +0.95, R² 0.80 (export)
3.2 δ        does the displacement ladder span?      230 / 221 / 256 mm
3.3 cue      is ``hand_start_cue`` 3 levels or 2?    export: gaps 86–153 mm
3.4 stance   does standoff cancel?                   **an identity: 0.0 mm**
3.5 height   is the constant-height rule right?      26 mm over 161 mm stature
3.6 fixture  does the fixture offset reach contact?  slope ≈ 0.75
3.7 cell A   what is an abort?                       early 1–4 %, late 18–56 %
============ ======================================= ==========================

⚑ **Frozen readings.**

* 3.3 is scored as **separation ÷ within-level scatter**, not as a raw
  millimetre gap.  A factor is an instrument if its levels are far apart
  *relative to how much the query moves within a level*; a raw gap cannot say
  that, and D2 has no ``hand_start_cue`` column to compare a raw gap against.
  ⚑ Bar declared before running: **d′ ≥ 1.0** for a level pair to count as
  separated.
* 3.4 is the only item with a **point prediction**, because it is an identity
  rather than an effect: ``R_derivation`` is built from the robot→torso bearing,
  so a person who steps and turns to face the robot moves **0.0 mm** in the
  commit frame.  It is scored against the **within-level scatter of the Z
  cell**, which is the corpus's own zero reference.
* ⛔ **Nothing here is attributable at n = 3.**  3.5 and 3.6 are three points on
  covariates that are rank-collinear by construction; they are reported as
  magnitudes with the confound named, never as coefficients.
* The defective takes named in ``DEFECTS.md`` are excluded **per item, by that
  item's own logic** (P2/seg23 from the standoff comparison, P2/seg33 from cell
  A) — never globally, which would silently change every denominator.
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from experiments.d3_contact_offset import run as offset_run
from experiments.dataset_d3 import ROOT, load_d3, subjects
from experiments.features_d2 import featurize_take

OUT = Path("notes/d3/instrument_check.json")

D2_DXDD = 1.00
EXPORT_DXDD = 0.95
EXPORT_DELTA_SPAN_MM = {"D3_P1_Session": 230, "D3_P2_Session": 221,
                        "D3_P3_Session": 256}
DPRIME_BAR = 1.0
EXPORT_FIXTURE_SLOPE = 0.75


def _deriv_frame(m: dict) -> np.ndarray:
    """Rows = the derivation frame's axes in base coordinates.

    +X = the robot→**torso** bearing (``u_horiz_base``), +Z = gravity-up, +Y =
    Z × X = the person's right.  ⚑ This is **not** the model commit frame, whose
    +X is the robot→**fist** bearing; on D2 they differ by ~9–10° and a consumer
    that assumes one throughout mis-attributes the entire lateral ladder (D2-4).
    """
    x = np.asarray(m["u_horiz_base"], float)
    z = np.asarray(m["up_base"], float)
    x = x - np.dot(x, z) * z
    x /= np.linalg.norm(x)
    z = z / np.linalg.norm(z)
    y = np.cross(z, x)
    return np.vstack([x, y, z])


def _fit(X: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, float]:
    """OLS with an intercept → (coefficients, R²)."""
    A = np.column_stack([np.ones(len(y)), X])
    beta, *_ = np.linalg.lstsq(A, y, rcond=None)
    resid = y - A @ beta
    ss_tot = float(((y - y.mean()) ** 2).sum())
    return beta, float(1.0 - (resid ** 2).sum() / ss_tot) if ss_tot > 0 else np.nan


def gather() -> tuple[list, list]:
    """One record per take: the model-frame query at commit + the design row."""
    rows = []
    for s in subjects():
        segs, meta = load_d3(s)
        for sg, m in zip(segs, meta):
            f = featurize_take(sg, m)
            rows.append(dict(
                subject=s, segment_idx=m["segment_idx"], cell=m["cell"],
                realized_order_idx=m["realized_order_idx"],
                d_realized_mm=m["d_realized_mm"],
                delta_mm=np.asarray(m["delta_vec_mm"], float),
                hand_start_cue=m["hand_start_cue"],
                speed_cue=m["speed_cue"], standoff_level=m["standoff_level"],
                standoff_m=m["standoff_m"],
                abort_cue_point=m["abort_cue_point"],
                defect=m["defect"],
                head_height=m["head_height"], h_commit=m["h_commit"],
                # The query the model actually sees at t = commit, in the MODEL
                # commit frame (+X = robot->fist bearing).
                q_commit_mm=f["X"][:3, 0] * 1e3,
                # The same query in the DERIVATION frame (+X = robot->torso
                # bearing, +Z = up, +Y = the person's right).  This is the frame
                # delta_vec lives in and the frame the export's coverage figures
                # are quoted in; the model frame absorbs lateral displacement
                # into its own rotation, so the two cannot be compared.
                q_commit_deriv_mm=_deriv_frame(m) @ (
                    np.asarray(m["p_fist_at_commit"], float)
                    - np.asarray(m["commit_pos"], float)) * 1e3,
                sep0_mm=float(f["sep_norm"][0] * 1e3),
                sep_min_mm=float(f["sep_norm"].min() * 1e3),
                ee_travel_mm=m["ee_travel_mm"],
                contact_sep_mm=m["contact"]["sep_mm"],
            ))
    return rows, subjects()


# --------------------------------------------------------------------------- #
def item_31(rows) -> dict:
    """3.1 — does ``d`` still move the query?  Pooled, cue as a covariate."""
    cues = sorted({r["hand_start_cue"] for r in rows})
    X, y = [], []
    for r in rows:
        dummies = [1.0 if r["hand_start_cue"] == c else 0.0 for c in cues[1:]]
        X.append([r["d_realized_mm"]] + dummies)
        y.append(r["q_commit_mm"][0])
    beta, r2 = _fit(np.asarray(X), np.asarray(y))
    # Within cell N alone, which is what a naive per-cell fit would do.
    n_rows = [r for r in rows if r["cell"] == "N"]
    bn, r2n = _fit(np.array([[r["d_realized_mm"]] for r in n_rows]),
                   np.array([r["q_commit_mm"][0] for r in n_rows]))
    return dict(
        frame="model commit frame (+X = robot->fist bearing)",
        pooled_slope_dX_dd=round(float(beta[1]), 3), pooled_r2=round(r2, 3),
        n=len(rows),
        cell_N_only_slope=round(float(bn[1]), 3), cell_N_only_r2=round(r2n, 3),
        cell_N_note=("per-cell fits are contaminated by the hand-start crossing "
                     "inside an 8-take cell — fit pooled with the cue as a "
                     "covariate"),
        d2_reference=D2_DXDD, export_reference=EXPORT_DXDD,
        verdict=("instrument working" if abs(beta[1] - EXPORT_DXDD) < 0.15
                 else "DISAGREES with the export"))


def item_32(rows) -> dict:
    """3.2 — does the δ ladder still span?

    Two quantities, and they are **not** the same number:

    * the **commanded ladder** in the derivation frame (``delta_vec_realized``),
      which is a design constant and identical for every subject by construction;
    * the **realized left↔right separation of the query**, which is what the
      export reports (230 / 221 / 256 mm) and what actually matters — it is the
      distance the model's input moves between a left-δ and a right-δ take.

    Quoting the first against the export's second would compare a design
    constant to a measurement and call the agreement a result.

    ⚑ **And the query's lateral spread in the MODEL frame is ~1 mm by
    construction, not by failure.**  ``commit_frame_d2`` builds +X along the
    robot→fist bearing, so the fist at commit lies in the X–Z plane with Y ≈ 0
    on every take.  A lateral δ therefore enters the model as a **rotation of the
    frame**, not as a lateral coordinate — which is the mechanical form of the
    confound ``CELLS.md`` §2.3 names: *bearing and displacement cannot be told
    apart on this corpus*.  The export's "sd ≈ 85 X / 73 Y / 37 Z" is the
    **derivation** frame; both are reported here so the pair cannot be misread.
    """
    per = {}
    for s in sorted({r["subject"] for r in rows}):
        sub = [r for r in rows if r["subject"] == s]
        d = np.array([r["delta_mm"] for r in sub])
        lat = d[:, 1]
        left = [r for r in sub if r["delta_mm"][1] < -1e-6]
        right = [r for r in sub if r["delta_mm"][1] > 1e-6]
        # Realized separation of the QUERY between the two signs of lateral δ,
        # measured in the model frame where the model actually sees it.
        qx = lambda g, k: np.mean([r[k] for r in g], axis=0)
        realized = (float(np.linalg.norm(qx(left, "q_commit_mm")
                                         - qx(right, "q_commit_mm")))
                    if left and right else None)
        # The export-comparable figure: lateral separation in the DERIVATION
        # frame, which is where delta_vec lives and where a lateral ladder shows
        # up as a lateral coordinate rather than as a frame rotation.
        realized_deriv = (
            float(abs(qx(left, "q_commit_deriv_mm")[1]
                      - qx(right, "q_commit_deriv_mm")[1]))
            if left and right else None)
        per[s] = dict(
            commanded_lateral_ladder_mm=round(float(lat.max() - lat.min()), 1),
            realized_query_separation_deriv_frame_mm=(
                round(realized_deriv, 1) if realized_deriv else None),
            realized_query_separation_model_frame_mm=(
                round(realized, 1) if realized else None),
            export_reference_mm=EXPORT_DELTA_SPAN_MM.get(s),
            n_left=len(left), n_right=len(right),
            vertical_ladder_mm=round(float(d[:, 2].max() - d[:, 2].min()), 1),
            n_nonzero=int((np.linalg.norm(d, axis=1) > 1e-6).sum()),
            levels=sorted({round(float(v), 1) for v in lat}))

    per_subject_spread, deriv_spread = {}, {}
    for s in sorted({r["subject"] for r in rows}):
        sub = [r for r in rows if r["subject"] == s]
        qq = np.array([r["q_commit_mm"] for r in sub])
        per_subject_spread[s] = qq.std(axis=0).round(1).tolist()
        dd = np.array([r["delta_mm"] for r in sub])
        deriv_spread[s] = dd.std(axis=0).round(1).tolist()

    return dict(
        frames=dict(
            delta="derivation frame (+Y = the person's RIGHT)",
            query="model commit frame (+X = robot->fist bearing, so Y ~ 0 BY "
                  "CONSTRUCTION)"),
        per_subject=per,
        query_spread_per_subject_sd_mm=per_subject_spread,
        delta_spread_per_subject_sd_mm=deriv_spread,
        lateral_enters_as="frame rotation, not a lateral coordinate — the "
                          "mechanical form of the bearing/displacement confound",
        export_reference_spread="sd ~85 X / 73 Y / 37 Z in the DERIVATION frame")


def item_33(rows) -> dict:
    """3.3 — is ``hand_start_cue`` three levels or two?  d′, not a raw gap."""
    out = {}
    for s in sorted({r["subject"] for r in rows}) + ["pooled"]:
        sub = rows if s == "pooled" else [r for r in rows if r["subject"] == s]
        # Z is excluded by design: a zero reference with a varying start posture
        # is not a reference, so the factor is only crossed over non-Z takes.
        sub = [r for r in sub if r["cell"] != "Z"]
        by = defaultdict(list)
        for r in sub:
            by[r["hand_start_cue"]].append(r["q_commit_mm"][0])
        lev = {k: dict(n=len(v), mean_mm=round(float(np.mean(v)), 1),
                       sd_mm=round(float(np.std(v)), 1)) for k, v in by.items()}
        pairs = {}
        keys = sorted(by)
        for i, a in enumerate(keys):
            for b in keys[i + 1:]:
                pooled_sd = np.sqrt((np.var(by[a]) + np.var(by[b])) / 2)
                gap = abs(np.mean(by[a]) - np.mean(by[b]))
                pairs[f"{a}|{b}"] = dict(
                    gap_mm=round(float(gap), 1),
                    d_prime=round(float(gap / pooled_sd), 2)
                    if pooled_sd > 0 else None,
                    separated=bool(gap / pooled_sd >= DPRIME_BAR)
                    if pooled_sd > 0 else None)
        out[s] = dict(levels=lev, pairs=pairs,
                      n_separated=sum(1 for p in pairs.values()
                                      if p["separated"]),
                      n_pairs=len(pairs))
    return dict(frame="model commit frame, X at commit", bar_d_prime=DPRIME_BAR,
                excluded="cell Z (the factor is crossed over non-Z takes only)",
                per_subject=out)


def item_34(rows) -> dict:
    """3.4 — does standoff cancel?  An IDENTITY, read against the cue and ``d``.

    ⚑ **The naive form of this test is confounded and it fired here first.**
    Comparing P-cell takes against the Z cell reads the *cue*, not the stance:
    the P cell **crosses ``hand_start_cue``** (P1's four P takes are
    ``forty_five`` / ``at_side`` / ``hip_front`` / ``forty_five``) and on P3 it
    also crosses ``d`` (180 / 190 mm, where the reachability cap engaged), while
    every Z take is ``at_side`` at ``d`` = 160.  §3.3 measures the cue at
    86–166 mm of commit-frame X, so a raw P-vs-Z comparison charges the cue to
    the stance and P1 appears to move 207 mm.  The formula was never wrong; the
    comparison set was drawn from the wrong place — §77's signature.

    The corrected test **residualises ``hand_start_cue`` and ``d`` first**: per
    subject, each query component is regressed on ``[d_realized, cue dummies]``
    over the **non-P** takes, and the P takes are then scored as residuals from
    that fit.  The stance effect is what is left, and it is read against the Z
    cell's own residual scatter — the corpus's zero reference.
    """
    out = {}
    for s in sorted({r["subject"] for r in rows}):
        sub = [r for r in rows if r["subject"] == s]
        cues = sorted({r["hand_start_cue"] for r in sub})

        def design(rs):
            return np.array([[r["d_realized_mm"]]
                             + [1.0 if r["hand_start_cue"] == c else 0.0
                                for c in cues[1:]] for r in rs], float)

        train = [r for r in sub if r["cell"] != "P"]
        Xtr, Ytr = design(train), np.array([r["q_commit_mm"] for r in train])
        A = np.column_stack([np.ones(len(Xtr)), Xtr])
        beta, *_ = np.linalg.lstsq(A, Ytr, rcond=None)

        def resid(rs):
            X = design(rs)
            return (np.array([r["q_commit_mm"] for r in rs])
                    - np.column_stack([np.ones(len(X)), X]) @ beta)

        z = [r for r in sub if r["cell"] == "Z"]
        z_scatter = float(np.median(np.linalg.norm(resid(z), axis=1)))
        # DEFECTS.md §2: P2/seg23 commanded `near` and did not realize it.
        P = [r for r in sub if r["cell"] == "P"
             and r["defect"] != "standoff_not_realized"]
        moved = [r for r in P if r["standoff_level"] != "nominal"]
        z_stand = float(np.mean([r["standoff_m"] for r in z]))
        rr = np.linalg.norm(resid(moved), axis=1) if moved else np.array([])

        out[s] = dict(
            n_P_used=len(P), n_moved=len(moved),
            P_cell_cues=[r["hand_start_cue"] for r in P],
            P_cell_d_mm=[r["d_realized_mm"] for r in P],
            stance_movement_mm=[round((r["standoff_m"] - z_stand) * 1e3, 1)
                                for r in moved],
            residual_query_shift_mm=[round(float(v), 1) for v in rr],
            median_residual_shift_mm=(round(float(np.median(rr)), 1)
                                      if rr.size else None),
            Z_residual_scatter_mm=round(z_scatter, 1),
            cancels=bool(np.median(rr) <= 2 * z_scatter) if rr.size else None)
    return dict(
        prediction="0.0 mm — an identity, not an effect: R_derivation is built "
                   "from the robot->torso bearing, so a person who steps and "
                   "turns to face the robot moves 0 mm in the commit frame",
        method="per subject, the query is regressed on [d_realized, cue dummies] "
               "over NON-P takes; P takes are scored as residuals from that fit",
        confound_found=("the raw P-vs-Z form is confounded — the P cell crosses "
                        "hand_start_cue (and d on P3) while Z does not"),
        scored_against="the Z cell's own residual scatter",
        excluded="DEFECTS.md §2 — P2/seg23 commanded `near`, realized -30 mm",
        per_subject=out)


def item_35(rows, step2_path: Path) -> dict:
    """3.5 — is the constant-height rule right for these bodies?"""
    rec = json.loads(step2_path.read_text())
    heads = {s: float(np.median([r["head_height"] for r in rows
                                 if r["subject"] == s]))
             for s in sorted({r["subject"] for r in rows})}
    h_commit = sorted({round(r["h_commit"], 4) for r in rows})
    return dict(
        h_commit_m=h_commit,
        head_heights_m={s: round(v, 4) for s, v in heads.items()},
        head_height_span_mm=round((max(heads.values()) - min(heads.values()))
                                  * 1e3, 1),
        step2_recovered=rec if isinstance(rec, dict) else None,
        note=("the preferred-height figures come from the export's own recovery "
              "(step2_recovered.json); the `h` press was missed in all three "
              "sessions, so gate R1 has no in-bag scoring set"),
        confound=("n = 3 and the covariates are rank-collinear; this reproduces "
                  "D2's falsification of alpha in DIRECTION, and is not a "
                  "coefficient"))


def item_36(rows, offsets: dict) -> dict:
    """3.6 — does the fixture offset reach contact?  n = 3: a magnitude."""
    per = {}
    for s in sorted({r["subject"] for r in rows}):
        per[s] = dict(
            fixture_offset_mm=round(float(np.linalg.norm(
                np.asarray(offsets[s], float))), 2),
            median_contact_sep_mm=round(float(np.median(
                [r["contact_sep_mm"] for r in rows if r["subject"] == s])), 2))
    xs = np.array([v["fixture_offset_mm"] for v in per.values()])
    ys = np.array([v["median_contact_sep_mm"] for v in per.values()])
    beta, r2 = _fit(xs[:, None], ys)
    pairs = {}
    keys = list(per)
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            pairs[f"{a[3:5]}-{b[3:5]}"] = dict(
                d_fixture_mm=round(per[a]["fixture_offset_mm"]
                                   - per[b]["fixture_offset_mm"], 1),
                d_contact_sep_mm=round(per[a]["median_contact_sep_mm"]
                                       - per[b]["median_contact_sep_mm"], 1))
    return dict(
        per_subject=per, pairwise=pairs,
        slope=round(float(beta[1]), 3), r2=round(r2, 3), n_points=3,
        export_reference_slope=EXPORT_FIXTURE_SLOPE,
        threat=("`Observed_Hand` IS the model input, so this is a per-subject "
                "constant inside the model's own input space with NO deployment "
                "counterpart"),
        confound=("3 points, and a slope through 3 points with no replication "
                  "is a magnitude, not a coefficient. NOT IDENTIFIED at n = 3"))


def item_37(rows) -> dict:
    """3.7 — what is an abort?  Condition on the cue point FIRST."""
    normal = [r for r in rows if r["cell"] != "A"]
    ref_ee = float(np.median([r["ee_travel_mm"] for r in normal]))
    out = {}
    for cue in ("early", "late"):
        sub = [r for r in rows if r["cell"] == "A"
               and r["abort_cue_point"] == cue]
        flagged = [r for r in sub if r["defect"] == "abort_ran_as_full_approach"]
        clean = [r for r in sub if r not in flagged]
        out[cue] = dict(
            n=len(sub), n_flagged=len(flagged),
            ee_travel_pct_of_normal=[round(100.0 * r["ee_travel_mm"] / ref_ee, 1)
                                     for r in clean],
            fist_min_sep_mm=[round(r["sep_min_mm"], 1) for r in clean],
            flagged_takes=[dict(subject=r["subject"],
                                segment_idx=r["segment_idx"],
                                ee_travel_pct=round(
                                    100.0 * r["ee_travel_mm"] / ref_ee, 1),
                                fist_min_sep_mm=round(r["sep_min_mm"], 1))
                           for r in flagged])
    return dict(
        reference_ee_travel_mm=round(ref_ee, 1),
        export_reference="early 1-4 % EE travel, fist stops at 186-319 mm; "
                         "late 18-56 %, fist reaches 90-120 mm",
        excluded="DEFECTS.md §3 — P2/seg33, an early-cue abort that ran at 83 %",
        by_cue_point=out,
        pre_registered=("aborts are held OUT of training and scored as a "
                        "separate safety probe: a map trained on both learns to "
                        "stop"))


def main() -> int:
    rows, subs = gather()
    offsets = offset_run()["reference_mm"]
    res = dict(
        status="INTERIM — 3 of 8 subjects; pre-registered magnitudes against D2 "
               "references, never coefficients",
        item_3_1_d=item_31(rows),
        item_3_2_delta=item_32(rows),
        item_3_3_hand_start_cue=item_33(rows),
        item_3_4_standoff=item_34(rows),
        item_3_5_commit_height=item_35(
            rows, ROOT / "step2_recovered.json"),
        item_3_6_fixture_offset=item_36(rows, offsets),
        item_3_7_cell_A=item_37(rows),
    )

    a = res["item_3_1_d"]
    print(f"3.1  d:  dX/dd = {a['pooled_slope_dX_dd']:+.3f} (R² {a['pooled_r2']}) "
          f"pooled, cue controlled  |  export {EXPORT_DXDD}, D2 {D2_DXDD}  "
          f"|  cell-N-only {a['cell_N_only_slope']:+.3f}")

    print("3.2  δ:  commanded ladder (design constant) vs REALIZED query "
          "separation")
    for s, v in res["item_3_2_delta"]["per_subject"].items():
        print(f"       {s:16s} ladder {v['commanded_lateral_ladder_mm']:5.0f} mm "
              f"-> realized {v['realized_query_separation_deriv_frame_mm']:6.1f} mm "
              f"(deriv frame; export {v['export_reference_mm']})   "
              f"model frame {v['realized_query_separation_model_frame_mm']:5.1f} mm")

    print(f"3.3  hand_start_cue:  d′ per level pair (bar {DPRIME_BAR})")
    for s, v in res["item_3_3_hand_start_cue"]["per_subject"].items():
        pr = "  ".join(f"{k} {p['gap_mm']:.0f}mm d′{p['d_prime']}"
                       for k, p in v["pairs"].items())
        print(f"       {s:16s} {v['n_separated']}/{v['n_pairs']} separated   {pr}")

    print("3.4  standoff (prediction: 0.0 mm; cue and d residualised out):")
    for s, v in res["item_3_4_standoff"]["per_subject"].items():
        print(f"       {s:16s} stance moved {v['stance_movement_mm']} mm  ->  "
              f"residual query shift {v['residual_query_shift_mm']} mm  "
              f"(Z residual scatter {v['Z_residual_scatter_mm']} mm)  "
              f"cancels={v['cancels']}")
        print(f"       {'':16s}   P-cell cues {v['P_cell_cues']}")

    h = res["item_3_5_commit_height"]
    print(f"3.5  commit height: {h['h_commit_m']} m constant; head heights "
          f"span {h['head_height_span_mm']} mm")

    f6 = res["item_3_6_fixture_offset"]
    print(f"3.6  fixture offset -> contact sep: slope {f6['slope']:+.2f} "
          f"(R² {f6['r2']}, n=3; export {EXPORT_FIXTURE_SLOPE}) — NOT IDENTIFIED")
    for k, v in f6["pairwise"].items():
        print(f"       {k}  Δfixture {v['d_fixture_mm']:+6.1f} mm  ->  "
              f"Δcontact sep {v['d_contact_sep_mm']:+6.1f} mm")

    c = res["item_3_7_cell_A"]["by_cue_point"]
    for cue, v in c.items():
        print(f"3.7  abort {cue:5s}: EE travel {v['ee_travel_pct_of_normal']} % "
              f"of normal, fist reaches {v['fist_min_sep_mm']} mm"
              + (f"  [{v['n_flagged']} flagged]" if v["n_flagged"] else ""))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1, default=str))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
