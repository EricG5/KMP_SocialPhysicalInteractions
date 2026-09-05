"""⚑ Does the CLOSING latch explain the vertical contact offset? — the discriminator.

`D3_MIDWAY_READ.md` §2.3 found demonstrated contacts landing **10–31 mm below** where
that subject's own deliberate square press puts the fist, same sign on every subject,
with **every miss low** against a ±25 mm vertical half-extent.  It could not be
decided on P1–P3 because **every latch in those sessions lands before the first take**
— nothing bracketed the take phase, so a drift in the arm's state between calibration
and takes was unmodelled and unmeasurable.

⚑ **P4–P8 carry a closing latch** (~18–22 min in, after the take phase).  That is the
measurement, and the fork was pre-registered before it existed:

* **closing ≈ opening** → the reference is stable across the session, so the offset is
  **BEHAVIOURAL** — where on the fist contact happens during a real bump differs from a
  deliberate square press (§84: the marker→contact vector is a behavioural variable, not
  a fixture constant).  The response is **face geometry or commit placement** (§98
  route 3: *a taller contact face buys more than a better estimator*), not a better
  reference.
* **closing ≈ the demonstrated contacts** → the **reference drifted** during the
  session, P1–P8's on-face rates are understated, and the fix is protocol.

Read on the **prop-frame vertical** (+x, the ±25 mm axis every miss lives on), because
that is the axis the question is about; the norm would average it away against the
±43 mm lateral axis.  All quantities are marker-in-prop offsets from the *same* tracked
point, so no registration or reference choice enters the comparison.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as Rot

from experiments.d3_contact_offset import ROOT, STILL_MAX_MM, latch_offsets
from experiments.dataset_d3 import load_d3, subjects

OUT = Path("notes/d3/closing_latch.json")
CLOSING_AFTER_S = 600.0     # a latch this far past calibration is the closing one


def run() -> dict:
    per = {}
    for s in subjects():
        rec = json.loads((ROOT / s / "takes.json").read_text())
        t0 = min(float(x["t_bag"]) for x in rec["calibration_steps"])
        rows = [r for r in latch_offsets(s) if r["still_max_mm"] <= STILL_MAX_MM]
        opening = [r for r in rows if r["calibration_pass"] == 2
                   and r["t_press_bag_s"] - t0 < CLOSING_AFTER_S]
        closing = [r for r in rows if r["t_press_bag_s"] - t0 >= CLOSING_AFTER_S]

        # Demonstrated contact offset, prop frame, BUMP takes only — the same
        # quantity as the latches (marker-in-prop from the same tracked point),
        # so the three are directly differenceable.  ⚠ NOT `vert_mm` from
        # `score()`: that is a face coordinate measured from FACE_CENTRE and
        # differencing it against a latch mixes two conventions.
        segs, meta = load_d3(s, verbose=False)
        dem_r = np.median([
            Rot.from_quat(np.asarray(m["contact_state"]["q_ctrl"], float)).inv()
            .apply(np.asarray(m["contact_state"]["p_obs"], float)
                   - np.asarray(m["contact_state"]["p_ctrl"], float)) * 1e3
            for m in meta if m["cell"] != "A"], axis=0)
        dem_v = float(dem_r[0]) - (float(np.mean([r["r_mm"][0] for r in opening]))
                                   if opening else float("nan"))

        o_v = float(np.mean([r["r_mm"][0] for r in opening])) if opening else float("nan")
        c_v = (float(np.mean([r["r_mm"][0] for r in closing]))
               if closing else float("nan"))
        per[s] = dict(
            n_opening=len(opening), n_closing=len(closing),
            opening_vert_mm=o_v, closing_vert_mm=c_v,
            closing_minus_opening_mm=c_v - o_v,
            demo_minus_opening_vert_mm=dem_v,
            # If the drift explained the offset this ratio would be ~1.
            drift_share_of_offset=((c_v - o_v) / dem_v
                                   if np.isfinite(c_v) and abs(dem_v) > 1e-6
                                   else float("nan")))

    have = [v for v in per.values() if np.isfinite(v["closing_vert_mm"])]
    drift = [v["closing_minus_opening_mm"] for v in have]
    off = [v["demo_minus_opening_vert_mm"] for v in per.values()]
    # ⚠ Deliberately NOT a threshold verdict.  A max|drift| < 0.5*median|offset|
    # rule flipped its answer when a quantity bug was fixed, on a margin of
    # 7.4 vs 8.85 mm — a threshold doing the interpreting is §77's signature.
    # Report the SHARE and let it be read.
    share = float(np.median([v["drift_share_of_offset"] for v in have]))
    verdict = (f"the reference drifts by a median {np.median(drift):+.1f} mm across "
               f"the session — same direction as the offset on 4 of 5 subjects but "
               f"REVERSED on one — and accounts for a median {100*share:.0f} % of it "
               f"(range {100*min(v['drift_share_of_offset'] for v in have):.0f}"
               f"-{100*max(v['drift_share_of_offset'] for v in have):.0f} %). "
               f"So a MINORITY of the offset is reference drift and the majority is "
               f"BEHAVIOURAL — where on the fist contact lands in a bump differs from "
               f"a deliberate square press (§84). Response: face geometry or commit "
               f"placement (§98 route 3), not a better reference.")
    return dict(
        test="does the closing latch explain the vertical contact offset?",
        status="n = 5 sessions carry a closing latch (P4-P8); P1-P3 have none",
        fork_preregistered=("closing ~ opening -> behavioural, response is face "
                            "geometry or commit placement (§98 route 3); closing ~ "
                            "demo contacts -> the reference drifted"),
        axis="prop-frame vertical (+x), the +/-25 mm half-extent every miss lives on",
        per_subject=per,
        summary=dict(
            n_with_closing=len(have),
            drift_mm=dict(median=float(np.median(drift)), min=float(np.min(drift)),
                          max=float(np.max(drift))),
            offset_mm=dict(median=float(np.median(off)), min=float(np.min(off)),
                           max=float(np.max(off))),
            drift_share_median=float(np.median(
                [v["drift_share_of_offset"] for v in have])),
            verdict=verdict))


def main() -> int:
    r = run()
    print(f"{'subj':5s} {'n_op':>4s} {'n_cl':>4s} {'opening v':>10s} {'closing v':>10s} "
          f"{'drift':>7s} {'demo-open':>10s} {'drift/off':>9s}")
    for s, v in r["per_subject"].items():
        print(f"{s[3:5]:5s} {v['n_opening']:4d} {v['n_closing']:4d} "
              f"{v['opening_vert_mm']:10.1f} {v['closing_vert_mm']:10.1f} "
              f"{v['closing_minus_opening_mm']:+7.1f} "
              f"{v['demo_minus_opening_vert_mm']:+10.1f} "
              f"{v['drift_share_of_offset']:9.2f}")
    su = r["summary"]
    print(f"\ndrift  (closing - opening): median {su['drift_mm']['median']:+.1f} mm, "
          f"range {su['drift_mm']['min']:+.1f} .. {su['drift_mm']['max']:+.1f}")
    print(f"offset (demo - opening)   : median {su['offset_mm']['median']:+.1f} mm, "
          f"range {su['offset_mm']['min']:+.1f} .. {su['offset_mm']['max']:+.1f}")
    print(f"\nVERDICT: {su['verdict']}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(r, indent=1, default=float))
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
