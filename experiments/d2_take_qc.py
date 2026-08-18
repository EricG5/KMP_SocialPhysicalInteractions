"""Per-take admission QC for the D2 demonstrations — **the gate that never existed**.

Every D2 result to date was fitted and scored on **all 290 segments**, with no
take-level admission criterion at all.  The loader
(:mod:`experiments.dataset_d2`) computes per-take quality *fields* — ``n_stall``,
``labelled_frac``, ``hold_frac``, travel distances, the reproduced contact
separation — and asserts corpus-level counts, but **nothing downstream ever
consumed them as a filter**.  Track C had `fistbump_qc.py`; D1 had
`d1_protocol_check.py` scoring gates 1–10; D2 has had neither, because the
export arrived with the contact cut already applied and that was mistaken for
the take being vetted.  Cutting the segment is not the same as judging it.

What forced the question
------------------------
§80–§81 scored the **demonstration itself** at **93.4 % on-face**: on ~1 bump in
15 the operator's own contact would have missed the 50 × 86 mm prop face.  A
corpus is not required to be perfect, but a **reference bar** is required to be
*chosen*.  Quoting 93.4 % as "the demonstration" while every model is trained on
the same takes silently folds the bad demonstrations into both sides.

The two failure families this scores
------------------------------------
**1. Contact** — did the demonstrated bump actually land on the prop face?
Physical hit/miss against the rectangle (§80), latch reference (§81).

**2. Coordination** — did the two agents move *together*?  The protocol is
CA-led: the robot holds its offer, the human approaches, the robot launches to
meet them.  Two ways that degenerates, and they are opposite:

* **CA leads** — the arm launches *before* the fist starts closing.  That is the
  lunge, demonstrated.  A map trained on it learns to move at a stationary human.
* **CA trails** — the arm launches so late that the fist is already at the prop.
  The human did all of the closing; the take carries no demonstrated meeting.

Thresholds — FROZEN BEFORE RUNNING, and anchored physically
-----------------------------------------------------------
The corpus-fatigue rule binds (``CLAUDE.md``): this is beyond W1–W7, so the bars
are frozen into the output JSON before the first score.  Every one is anchored on
protocol or fixture geometry rather than on the realized distribution — a bar
read off the data it filters is the §77 failure mode wearing a QC costume.

============================  ==========================================
``demo_on_face``              margin ≥ 0 mm against the 50 × 86 mm face.
                              **Physical**: the prop was hit or it was not.
``ca_wait_ms > 0``            The arm did not launch before the fist began
                              closing.  **Protocol**: CA-led means hold, then
                              launch.
``sep_at_ca_launch ≥ 100 mm`` The fist had not already arrived.  **Fixture**:
                              the marker sits 47–55 mm above the hand and the
                              face is 50 mm tall, so below ~100 mm of
                              separation the fist is already within one
                              fixture-offset of the face.
============================  ==========================================

Stream integrity is **not** gated because it does not bind: labelled fraction is
1.000 on all 290 takes and exactly one take contains a single stall (D2-9 #9).
The bars are recorded anyway, so "we checked" is distinguishable from "we
assumed".

Reported, NOT gated
-------------------
Segment duration and EE travel are flagged and characterised.  A long segment is
usually the operator waiting, not a bad bump, and a small EE travel is *correct*
on the Z (δ = 0) cell — gating either would delete a designed condition and call
it cleaning.

⚠ WHAT EXCLUSION COSTS — read before applying this
---------------------------------------------------
1. **It moves the reference bar too.**  Drop every take whose demonstration
   missed the face and the demonstration scores 100 % *by construction*.  The
   model is then measured against a standard that was defined by removing the
   cases it was also excused from.  A filtered comparison must be **re-run on
   both sides**, and the honest headline is the pair.
2. **It is not free of the design.**  Levels are balanced within subject
   (D2-7); dropping takes can break level-completeness on a fold.  This module
   reports the per-cell and per-fold damage so the cost is visible.
3. **Post-hoc selection on a fatigued corpus.**  Whether these takes are
   *removed* is Eric's call, not this module's.  It scores and reports; it does
   not rewrite the corpus.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as R

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.d2_prop_face import (FACE_CENTRE, SUBJECTS, eval_instant,
                                      face_margin, landing, latch_reference,
                                      marker_in_prop, sc_index)
from experiments.dataset_d2 import load_d2
from experiments.features_d2 import featurize_take, onsets
import eval.d1_arrival as A

OUT = Path("notes/d2/take_qc.json")

# --------------------------------------------------------------------------- #
# FROZEN BEFORE RUNNING — physical / protocol anchors, not distribution reads  #
# --------------------------------------------------------------------------- #
FROZEN = dict(
    gates=dict(
        demo_on_face=dict(
            rule="face_margin_mm >= 0",
            anchor=("the 50 x 86 mm prop face (§80) under the latch reference "
                    "(§81) — the bump landed on the prop or it did not"),
            family="contact"),
        no_lunge=dict(
            rule="ca_wait_ms > 0",
            anchor=("CA-led protocol: the arm holds its offer until the human "
                    "is approaching, so launching before OA onset is a "
                    "demonstrated lunge"),
            family="coordination"),
        not_too_late=dict(
            rule="sep_at_ca_launch_mm >= 100",
            anchor=("fixture geometry: marker 47-55 mm above the hand, face "
                    "50 mm tall, so below ~100 mm the fist is already within "
                    "one fixture-offset of the face and the human has closed "
                    "everything"),
            family="coordination"),
    ),
    recorded_not_gated=dict(
        min_labelled_frac=0.99, max_stall_frames=0, dt_max_ms=20.0,
        note=("D2-9 #9 / D1 gate 10 bars.  Recorded so 'checked' is "
              "distinguishable from 'assumed'; they do not bind on D2")),
    flagged_not_gated=["duration_s", "ee_travel_mm"],
    reference="latch (§81)",
    hazard=("excluding takes moves the DEMONSTRATION's bar as well as the "
            "models'; the filtered comparison must be re-run on both sides"),
)


def _demo_landing(sc: dict, r_ref: np.ndarray) -> dict:
    """Where the demonstrated bump landed on the prop face."""
    idx = sc_index(len(sc["t"]))
    p_fist = np.asarray(sc["p_obs"], float)[idx]
    p_demo = np.asarray(sc["p_ctrl"], float)[idx]
    q_demo = np.asarray(sc["q_ctrl"], float)[idx]
    r = marker_in_prop(p_fist, p_demo, q_demo)
    xy, gap = landing(r, r_ref)
    k, reached = eval_instant(gap)
    return dict(margin_mm=float(face_margin(xy[k][None])[0]),
                vert_mm=float(xy[k, 0] - FACE_CENTRE[0]),
                lat_mm=float(xy[k, 1] - FACE_CENTRE[1]),
                gap_mm=float(gap[k]), reached=bool(reached))


def score_takes() -> list[dict]:
    latch = latch_reference()
    out = []
    for s in SUBJECTS:
        segs, meta = load_d2(s)
        r_ref = latch["ref"][s]
        for sg, m in zip(segs, meta):
            f = featurize_take(sg, m)
            o = onsets(f)
            L = _demo_landing(A.scoring_seg(sg, m), r_ref)
            g = dict(
                demo_on_face=bool(L["margin_mm"] >= 0.0),
                no_lunge=bool(o["ca_wait_ms"] > 0.0),
                not_too_late=bool(o["sep_at_ca_launch_mm"] >= 100.0),
            )
            out.append(dict(
                subject=s, segment_idx=int(m["segment_idx"]),
                take_idx=int(m["take_idx"]), cell=m.get("cell"),
                speed_cue=m.get("speed_cue"),
                realized_order_idx=m.get("realized_order_idx"),
                margin_mm=L["margin_mm"], vert_mm=L["vert_mm"],
                lat_mm=L["lat_mm"], demo_reached=L["reached"],
                ca_wait_ms=o["ca_wait_ms"],
                sep_at_ca_launch_mm=o["sep_at_ca_launch_mm"],
                frac_hold_ca=o["frac_hold_ca"],
                duration_s=m["duration_s"], ee_travel_mm=m["ee_travel_mm"],
                fist_travel_mm=m["fist_travel_mm"],
                min_labelled_frac=m["min_labelled_frac"],
                n_stall=m["n_stall"], dt_max_ms=m["dt_max_ms"],
                gates=g, admit=bool(all(g.values())),
                fail=[k for k, v in g.items() if not v]))
    return out


def summarise(rows: list[dict]) -> dict:
    gates = list(FROZEN["gates"])
    n = len(rows)

    def pct(c):
        return round(100.0 * c / n, 1)

    per_gate = {k: dict(n_fail=sum(1 for r in rows if not r["gates"][k]),
                        pct_fail=pct(sum(1 for r in rows if not r["gates"][k])))
                for k in gates}

    # How much do the two families overlap?  If contact failure and coordination
    # failure are the same takes, one gate is enough; if disjoint, both earn a
    # place.  This is the check that says whether the QC has two ideas or one.
    fc = {r["segment_idx"] for r in rows if not r["gates"]["demo_on_face"]}
    fk = {r["segment_idx"] for r in rows
          if not (r["gates"]["no_lunge"] and r["gates"]["not_too_late"])}
    overlap = dict(contact_only=len(fc - fk), coordination_only=len(fk - fc),
                   both=len(fc & fk),
                   note=("disjoint failures mean the two families are "
                         "measuring different defects and both gates earn "
                         "their place"))

    rej = [r for r in rows if not r["admit"]]
    by_subject, by_cell = {}, {}
    for s in SUBJECTS:
        sub = [r for r in rows if r["subject"] == s]
        bad = [r for r in sub if not r["admit"]]
        by_subject[s] = dict(
            n=len(sub), n_rejected=len(bad),
            pct_rejected=round(100.0 * len(bad) / len(sub), 1),
            by_gate={k: sum(1 for r in sub if not r["gates"][k])
                     for k in gates})
    cells = sorted({r["cell"] for r in rows if r["cell"]})
    for c in cells:
        sub = [r for r in rows if r["cell"] == c]
        bad = [r for r in sub if not r["admit"]]
        by_cell[c] = dict(n=len(sub), n_rejected=len(bad),
                          pct_rejected=round(100.0 * len(bad) / len(sub), 1))

    # ---- what exclusion costs the design -----------------------------------
    # Levels are balanced WITHIN subject (D2-7).  A gate that empties a level on
    # one fold breaks that, and the breakage is invisible in a pooled count.
    damage = {}
    for s in SUBJECTS:
        sub = [r for r in rows if r["subject"] == s]
        kept = [r for r in sub if r["admit"]]
        before = Counter(r["cell"] for r in sub)
        after = Counter(r["cell"] for r in kept)
        damage[s] = {c: [before[c], after[c]] for c in sorted(before)
                     if after[c] != before[c]}

    # ---- the reference bar moves ------------------------------------------
    kept = [r for r in rows if r["admit"]]
    bar = dict(
        demo_on_face_pct_all=round(
            100.0 * sum(r["gates"]["demo_on_face"] for r in rows) / n, 1),
        demo_on_face_pct_admitted=round(
            100.0 * sum(r["gates"]["demo_on_face"] for r in kept)
            / max(len(kept), 1), 1),
        note=("the second figure is 100.0 BY CONSTRUCTION — the contact gate "
              "defines it.  It is printed to make the circularity explicit, "
              "not as a result"))

    q = lambda k: np.array([r[k] for r in rows], float)
    dist = {k: dict(min=round(float(np.min(q(k))), 2),
                    p05=round(float(np.percentile(q(k), 5)), 2),
                    median=round(float(np.median(q(k))), 2),
                    p95=round(float(np.percentile(q(k), 95)), 2),
                    max=round(float(np.max(q(k))), 2))
            for k in ("margin_mm", "ca_wait_ms", "sep_at_ca_launch_mm",
                      "duration_s", "ee_travel_mm")}

    integrity = dict(
        min_labelled_frac=round(float(np.min(q("min_labelled_frac"))), 4),
        n_takes_with_stall=int(sum(1 for r in rows if r["n_stall"] > 0)),
        dt_max_ms=round(float(np.max(q("dt_max_ms"))), 2),
        verdict=("does not bind — the stream is clean, so the QC that matters "
                 "is behavioural, not instrumental"))

    return dict(n_takes=n, n_admitted=len(kept), n_rejected=len(rej),
                pct_rejected=pct(len(rej)),
                per_gate=per_gate, family_overlap=overlap,
                by_subject=by_subject, by_cell=by_cell,
                level_damage_per_fold=damage,
                reference_bar_moves=bar, distributions=dist,
                stream_integrity=integrity,
                rejected=[dict(subject=r["subject"],
                               segment_idx=r["segment_idx"], cell=r["cell"],
                               fail=r["fail"], margin_mm=round(r["margin_mm"], 1),
                               ca_wait_ms=round(r["ca_wait_ms"], 1),
                               sep_at_ca_launch_mm=round(
                                   r["sep_at_ca_launch_mm"], 1))
                          for r in rej])


def main() -> int:
    rows = score_takes()
    s = summarise(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(
        dict(test="D2 per-take admission QC (contact + coordination)",
             frozen_before_running=FROZEN, summary=s, takes=rows),
        indent=1, default=float))

    print(f"\n{s['n_takes']} takes  ->  admitted {s['n_admitted']}  "
          f"rejected {s['n_rejected']} ({s['pct_rejected']} %)\n")
    print("per gate (failures):")
    for k, v in s["per_gate"].items():
        print(f"  {k:16s} {v['n_fail']:4d}  {v['pct_fail']:5.1f} %")
    o = s["family_overlap"]
    print(f"\nfamily overlap: contact-only {o['contact_only']}, "
          f"coordination-only {o['coordination_only']}, both {o['both']}")
    print("\nper subject:")
    for k, v in s["by_subject"].items():
        print(f"  {k}  {v['n_rejected']:3d}/{v['n']:3d}  "
              f"{v['pct_rejected']:5.1f} %   {v['by_gate']}")
    print("\nper cell:")
    for k, v in s["by_cell"].items():
        print(f"  {k:9s} {v['n_rejected']:3d}/{v['n']:3d}  {v['pct_rejected']:5.1f} %")
    print(f"\nlevel damage per fold: {s['level_damage_per_fold']}")
    print(f"stream integrity: {s['stream_integrity']}")
    print(f"\n-> {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
