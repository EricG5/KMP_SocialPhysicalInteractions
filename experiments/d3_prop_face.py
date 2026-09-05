"""D3 Phase 2.3 — contact scored against the PROP FACE, demonstration only.

§80/§81's metric applied to D3.  **The face geometry and every helper are
imported from :mod:`experiments.d2_prop_face`, not copied** — same 50 × 86 mm
rectangle, same tracked-point convention, same landing and margin functions —
because ``h_tool_realized`` is 0.378 on all 132 takes, i.e. **the same prop**.
Re-typing the geometry would be the one way to make a D2↔D3 comparison
incomparable.

Why the demonstration alone, at this stage
-------------------------------------------
This is Phase 2 and no model has been fitted yet, deliberately: §86's lesson is
that admission QC comes **before** the fit, and the demonstration is the control
that makes the QC readable — *it is not fitted*, so its rate is pure corpus
quality.  **The primary read here is the demonstration's own ``on-face %``
against D2's 93.4 %.**  A corpus whose participants miss the prop cannot be
rescued by any estimator, and no model number scored on it would mean anything.

Model arms arrive in Phase 4, through this same module's helpers.

⚑ **FROZEN BEFORE RUNNING**

* **primary reference** = the **pass-2 latch** offset from
  :mod:`experiments.d3_contact_offset`, independent of the takes being scored.
* **robustness arm** = the **leave-one-out mean of the OTHER subjects' own
  demonstrated contacts** — what the metric first shipped with on D2 (§80),
  retained there because §81 found the demonstration's rate **93.4 % under both**.
  ⚑ It is a *robustness check on one metric*, **not a second scoring column**:
  the two references answer different questions (the latch says where contact
  *is*; the demo-derived says where the bumps *landed*) and a number must never
  be compared across them (§82).  It is carried here precisely because D3's
  answer turns out **not** to be robust, which is itself the finding.
* criterion = landing at the face-plane crossing, else at minimum gap; **contact
  iff the landing is inside the rectangle**.
* fist extent = declared sensitivity, not a fitted parameter: dilations
  0 / 15 / 30 mm, **0 mm primary**.
* D2 references: demonstration **93.4 %** on-face (both references), `reach %`
  75.9 %, and ⚑ **every miss vertical** — the face is ±43 mm laterally but only
  ±25 mm vertically.
* **axis convention is VERIFIED on all 132 takes, never assumed.**  D2 verified
  prop +x → base +X (up), +y → base −Z (lateral), +z → base +Y (the face
  normal); D3 is a different set of sessions and a different registration, and
  if that convention did not hold here, "every miss is vertical" would be a
  statement about the wrong axis.  §77's fourth instance is exactly this class.
* ⛔ **P1 is reported in halves as well as pooled.**  Its hand-vs-EE relative
  orientation at contact drifts +10.4° across the session (`DEFECTS.md` §4,
  re-measured in ``notes/d3/contact_annotation.json``), and that drift reaches
  contact scoring even though it does not reach the model's input channel.
  Scoring P1's rate as a session constant would average over a real trend.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as R

from eval import d1_arrival as A
from experiments.d2_arrival import sc_index
from experiments.d2_prop_face import (DILATIONS_MM, FACE_CENTRE, FACE_X, FACE_Y,
                                      eval_instant, face_margin, landing,
                                      marker_in_prop)
from experiments.d3_contact_offset import run as offset_run
from experiments.dataset_d3 import load_d3, subjects

OUT = Path("notes/d3/prop_face.json")

D2_DEMO_ON_FACE_PCT = 93.4
D2_DEMO_REACH_PCT = 75.9
# §81: the demo-minus-latch deltas on D2 were 5–14 mm in-face and read as
# scatter rather than a systematic landing offset.  That is the comparison that
# decides whether a reference can be trusted, and it is why it is quoted here.
D2_DEMO_MINUS_LATCH_IN_FACE_MM = (5.0, 14.0)
# Verified on all 290 D2 takes; re-verified here on all 132 D3 takes.
AXIS_EXPECTED = {"x": [1, 0, 0], "y": [0, 0, -1], "z": [0, 1, 0]}
AXIS_TOL_DEG = 10.0


def score(subject: str, r_ref: np.ndarray, segs=None, meta=None) -> list[dict]:
    """Per-take landing of the DEMONSTRATED contact against the prop face."""
    if segs is None:
        segs, meta = load_d3(subject)
    rows = []
    for sg, m in zip(segs, meta):
        sc = A.scoring_seg(sg, m)
        idx = sc_index(len(sc["t"]))
        p_fist = np.asarray(sc["p_obs"], float)[idx]
        p_ee = np.asarray(sc["p_ctrl"], float)[idx]
        q_ee = np.asarray(sc["q_ctrl"], float)[idx]

        r = marker_in_prop(p_fist, p_ee, q_ee)
        xy, gap = landing(r, r_ref)
        k, reached = eval_instant(gap)
        rows.append(dict(
            subject=subject, segment_idx=int(m["segment_idx"]),
            cell=m["cell"], realized_order_idx=int(m["realized_order_idx"]),
            hand_start_cue=m["hand_start_cue"], defect=m["defect"],
            reached=bool(reached), gap_mm=float(gap[k]),
            vert_mm=float(xy[k, 0] - FACE_CENTRE[0]),
            lat_mm=float(xy[k, 1] - FACE_CENTRE[1]),
            margin_mm=float(face_margin(xy[k][None])[0]),
        ))
    return rows


def _summary(rows: list[dict], dil: float = 0.0) -> dict:
    """⛔ Call with BUMP takes only — see the note on `demo_r` in :func:`run`.
    An abort never reached the prop, so scoring it against a landing test asks
    whether a take that was told to stop stopped."""
    marg = np.array([r["margin_mm"] for r in rows])
    hit = marg >= -dil
    vert = np.array([r["vert_mm"] for r in rows])
    lat = np.array([r["lat_mm"] for r in rows])
    miss = ~hit
    # Which axis a miss is on: outside the half-extent on that axis.
    half_v = (FACE_X[1] - FACE_X[0]) / 2 + dil
    half_l = (FACE_Y[1] - FACE_Y[0]) / 2 + dil
    return dict(
        n=len(rows),
        on_face_pct=round(100.0 * hit.mean(), 1),
        reach_pct=round(100.0 * np.mean([r["reached"] for r in rows]), 1),
        margin_median_mm=round(float(np.median(marg)), 1),
        vert_abs_median_mm=round(float(np.median(np.abs(vert))), 1),
        lat_abs_median_mm=round(float(np.median(np.abs(lat))), 1),
        vert_signed_median_mm=round(float(np.median(vert)), 1),
        miss_vertical_pct=round(100.0 * np.mean(np.abs(vert[miss]) > half_v), 1)
        if miss.any() else 0.0,
        miss_lateral_pct=round(100.0 * np.mean(np.abs(lat[miss]) > half_l), 1)
        if miss.any() else 0.0,
        n_miss=int(miss.sum()),
    )


def run() -> dict:
    off = offset_run()
    refs = {s: np.asarray(v, float) for s, v in off["reference_mm"].items()}

    subs = subjects()
    # Demo-derived offsets first: the robustness arm needs every subject's own
    # contact median before any subject can be scored leave-one-out.
    loaded, demo_r = {}, {}
    for s in subs:
        segs, meta = load_d3(s)
        loaded[s] = (segs, meta)
        # ⛔ BUMP TAKES ONLY.  A cell-A take is an abort: the fist stops short
        # and withdraws, so its `contact` is a closest approach and NOT a contact
        # (export README §0).  Pooling aborts into the contact median inflates the
        # vertical-offset spread from ~10 mm to ~35 mm — the export documents this
        # and it is what was happening here until 2026-08-25.
        demo_r[s] = np.median([
            R.from_quat(np.asarray(m["contact_state"]["q_ctrl"], float)).inv()
            .apply(np.asarray(m["contact_state"]["p_obs"], float)
                   - np.asarray(m["contact_state"]["p_ctrl"], float)) * 1e3
            for m in meta if m["cell"] != "A"], axis=0)

    # ---- axis convention, verified rather than assumed ----
    axis_acc = {k: [] for k in "xyz"}
    for s in subs:
        for m in loaded[s][1]:
            Rc = R.from_quat(np.asarray(m["contact_state"]["q_ctrl"],
                                        float)).as_matrix()
            for a, k in enumerate("xyz"):
                axis_acc[k].append(Rc[:, a])
    axes = {}
    for k, wnt in AXIS_EXPECTED.items():
        v = np.mean(axis_acc[k], axis=0)
        v = v / np.linalg.norm(v)
        deg = float(np.degrees(np.arccos(
            np.clip(float(v @ np.asarray(wnt, float)), -1, 1))))
        axes[k] = dict(mean_in_base=v.round(4).tolist(), expected=wnt,
                       deg_from_expected=round(deg, 2),
                       pass_=bool(deg <= AXIS_TOL_DEG))
    if not all(a["pass_"] for a in axes.values()):
        raise ValueError(f"prop axis convention does not hold on D3: {axes} — "
                         f"the vertical/lateral split would be measured on the "
                         f"wrong axis")

    all_rows, per_subject = [], {}
    rob_rows = []
    for s in subs:
        segs, meta = loaded[s]
        # ⛔ Aborts are screened out of every landing statistic (see `demo_r`).
        # They are counted and reported, never scored.
        rows_all = score(s, refs[s], segs, meta)
        rows = [r for r in rows_all if r["cell"] != "A"]
        n_abort = len(rows_all) - len(rows)
        all_rows += rows
        # Robustness arm: leave-one-out mean of the OTHER subjects' contacts.
        r_loo = np.mean([demo_r[o] for o in subs if o != s], axis=0)
        rob_rows += [r for r in score(s, r_loo, segs, meta) if r["cell"] != "A"]
        per_subject[s] = {f"dilation_{int(d)}mm": _summary(rows, d)
                          for d in DILATIONS_MM}
        per_subject[s]["n_bump"] = len(rows)
        per_subject[s]["n_abort_excluded"] = n_abort

        # P1's drift makes a session constant misleading; report halves for all
        # three so the comparison is symmetric rather than special-cased.
        o = np.array([r["realized_order_idx"] for r in rows])
        half = np.median(o)
        per_subject[s]["halves"] = dict(
            early=_summary([r for r, k in zip(rows, o) if k < half]),
            late=_summary([r for r, k in zip(rows, o) if k >= half]))

    ref_cmp = {s: dict(
        latch_mm=refs[s].tolist(), demo_contact_mm=demo_r[s].tolist(),
        delta_mm=(demo_r[s] - refs[s]).tolist(),
        delta_norm_mm=round(float(np.linalg.norm(demo_r[s] - refs[s])), 1),
        delta_in_face_mm=round(float(np.linalg.norm(
            demo_r[s][:2] - refs[s][:2])), 1)) for s in refs}

    pooled = {f"dilation_{int(d)}mm": _summary(all_rows, d) for d in DILATIONS_MM}

    # The robustness read, per subject and pooled.  If the two references
    # disagree, the metric is measuring the reference and the choice has to be
    # resolved rather than assumed — which is not what D2 found (§81).
    robustness = dict(
        pooled_latch=pooled["dilation_0mm"]["on_face_pct"],
        pooled_demo_loo=_summary(rob_rows)["on_face_pct"],
        per_subject={s: dict(
            latch=per_subject[s]["dilation_0mm"]["on_face_pct"],
            demo_loo=_summary([r for r in rob_rows
                               if r["subject"] == s])["on_face_pct"])
            for s in subs},
        d2_reference="93.4 % under BOTH references (§81) — the D3 answer is not "
                     "robust in the same way",
        reading=("the latch reference sits systematically ABOVE where the bumps "
                 "land; against a ±25 mm vertical half-extent that offset "
                 "converts directly into missed takes"))

    return dict(axis_verification=axes, per_subject=per_subject, pooled=pooled,
                reference_comparison=ref_cmp, robustness=robustness,
                per_take=all_rows)


def main() -> int:
    res = run()
    print("prop axis convention (verified on all 132 takes, D2's expectation):")
    for k, a in res["axis_verification"].items():
        print(f"  prop +{k} -> base {a['mean_in_base']}  "
              f"{a['deg_from_expected']}° from expected")
    print()
    print(f"{'subject':16s} {'n':>4s} {'on-face%':>9s} {'reach%':>7s} "
          f"{'margin':>7s} {'|vert|':>7s} {'|lat|':>6s} {'miss':>5s} "
          f"{'earlyfmt':>9s} {'late':>6s}")
    for s, d in res["per_subject"].items():
        p = d["dilation_0mm"]
        print(f"{s:16s} {p['n']:4d} {p['on_face_pct']:9.1f} {p['reach_pct']:7.1f} "
              f"{p['margin_median_mm']:7.1f} {p['vert_abs_median_mm']:7.1f} "
              f"{p['lat_abs_median_mm']:6.1f} {p['n_miss']:5d} "
              f"{d['halves']['early']['on_face_pct']:9.1f} "
              f"{d['halves']['late']['on_face_pct']:6.1f}")
    p = res["pooled"]["dilation_0mm"]
    print(f"\npooled demonstration on-face {p['on_face_pct']} % "
          f"(D2: {D2_DEMO_ON_FACE_PCT} %), reach {p['reach_pct']} % "
          f"(D2: {D2_DEMO_REACH_PCT} %), misses vertical "
          f"{p['miss_vertical_pct']} % / lateral {p['miss_lateral_pct']} %")
    for d in DILATIONS_MM[1:]:
        print(f"  dilated {int(d)} mm: "
              f"{res['pooled'][f'dilation_{int(d)}mm']['on_face_pct']} %")
    rb = res["robustness"]
    print(f"\nreference robustness (on-face %):  latch {rb['pooled_latch']} "
          f"vs demo-LOO {rb['pooled_demo_loo']}   (D2: 93.4 under both)")
    for s, v in rb["per_subject"].items():
        print(f"  {s:16s} latch {v['latch']:5.1f}   demo-LOO {v['demo_loo']:5.1f}")
    print("\ndemo minus latch, in-face (D2: 5-14 mm, read as scatter):")
    for s, v in res["reference_comparison"].items():
        print(f"  {s:16s} {v['delta_in_face_mm']:5.1f} mm   "
              f"vertical component {v['delta_mm'][0]:+6.1f} mm")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(dict(
        test="D3 contact scored against the PROP FACE — demonstration only",
        status="INTERIM — 3 of 8 subjects; Phase 2, before any fit",
        frozen_before_running=dict(
            face_mm=dict(x=list(FACE_X), y=list(FACE_Y),
                         size_mm=[FACE_X[1] - FACE_X[0], FACE_Y[1] - FACE_Y[0]]),
            geometry_source="imported from experiments.d2_prop_face — same prop "
                            "(h_tool_realized 0.378 on all 132 takes)",
            reference="pass-2 latch offset (experiments.d3_contact_offset); ONE "
                      "reference only — the demo-derived offset is a diagnostic",
            criterion="landing at the face-plane crossing, else at minimum gap; "
                      "contact iff inside the rectangle",
            dilations_mm=list(DILATIONS_MM),
            d2_reference=dict(demo_on_face_pct=D2_DEMO_ON_FACE_PCT,
                              demo_reach_pct=D2_DEMO_REACH_PCT,
                              every_miss_vertical=True,
                              demo_minus_latch_in_face_mm=list(
                                  D2_DEMO_MINUS_LATCH_IN_FACE_MM)),
            halves="reported for every subject, because P1 drifts +10.4° across "
                   "the session and a session constant would average over it",
        ),
        **res), indent=1))
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
