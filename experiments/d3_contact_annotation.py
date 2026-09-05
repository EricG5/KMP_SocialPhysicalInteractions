"""D3 Phase 1/2.5 — is the export's CONTACT ANNOTATION trustworthy, and does
D3_P1 drift?

Two questions, one script, because they turned out to be about the same field
family and reading either alone would have mis-attributed the other.

**Q1 — annotation reproduction.**  ``contact.sep_mm`` is an export annotation, not
a stream.  The loader gate already checks its *median* reproduction; this scores
it **per take** and reports the disagreement distribution.  It matters because
``sep_mm`` and ``dz_mm`` are the fields every arrival-family metric reads, and
because the D2 sessions reproduce to **0.25–0.46 mm** — so a D3 session at 2 mm
is a change, not noise.

**Q2 — the documented D3_P1 drift** (``DEFECTS.md`` §4), re-measured here rather
than inherited.  The export reports **+12.4° of hand-vs-EE relative orientation
at contact over 44 takes** and **+14 mm of ``contact_dz_mm``**, with P2 and P3
flat in every channel.

⚑ **Frozen before running** (this is a corpus with a fresh multiple-comparisons
budget and it starts being spent now):

* the reproduction statistic is ``export sep_mm − ‖p_obs − p_ctrl‖`` at the **last
  pre-contact frame**, signed, per take.  A one-frame offset at the measured
  terminal closing rate (~0.2 mm/frame) predicts ~0.2 mm, so anything above
  ~1 mm is **not** the frame offset and needs another explanation.
* the D2 reference is the median reproduction in the shipped D2 manifests:
  0.25 / 0.34 / 0.40 / 0.41 / 0.46 mm.
* the drift statistic is ``linregress(realized_order_idx, y)`` with ``y`` =
  relative orientation at contact (geodesic, degrees) and ``y`` =
  ``contact.dz_mm``; quartile medians are reported alongside so a slope driven by
  one tail is visible.  **P2 and P3 are the controls** — the export says they are
  flat, so if they are not, the effect is not P1's.

⛔ **Neither question is scored against a pass/fail bar.**  Positional task
tolerance is still unmeasured and no absolute millimetre bar can be
pre-registered honestly; these are magnitudes reported against the D2 reference,
which is the honest form.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy import stats
from scipy.spatial.transform import Rotation as R

from experiments.dataset_d3 import load_d3, subjects

OUT = Path("notes/d3/contact_annotation.json")

# Shipped D2 manifests, `verification.contact_sep_reproduced_mm` (median |diff|).
D2_REPRO_MM = {"D2_01": 0.41, "D2_02": 0.40, "D2_03": 0.34, "D2_04": 0.46,
               "D2_05": 0.25}
BIG_DISAGREEMENT_MM = 3.0      # frozen: ~15x the one-frame prediction


def _rel_orient_deg(m: dict) -> float:
    """Geodesic angle between the fist and the EE at the contact frame.

    Full SO(3), not an axis: the prop is bolted and the fist is not a cylinder,
    so roll is not free here (track-C invariant 6).
    """
    cs = m["contact_state"]
    rel = R.from_quat(cs["q_ctrl"]).inv() * R.from_quat(cs["q_obs"])
    return float(np.degrees(rel.magnitude()))


def _trend(order: np.ndarray, y: np.ndarray) -> dict:
    sl, ic, r, p, se = stats.linregress(order, y)
    k = np.argsort(order)
    n = len(order)
    q = [float(np.median(y[k][i * n // 4:(i + 1) * n // 4])) for i in range(4)]
    return dict(slope_per_take=round(float(sl), 4),
                over_session=round(float(sl) * (order.max() - order.min()), 2),
                t=round(float(sl / se), 2), p=round(float(p), 4),
                quartile_medians=[round(x, 1) for x in q],
                monotone_quartiles=bool(all(np.diff(q) > 0)
                                        or all(np.diff(q) < 0)))


def run() -> dict:
    out = {}
    for s in subjects():
        segs, meta = load_d3(s)
        order = np.array([m["realized_order_idx"] for m in meta])
        diff, term = [], []
        for sg, m in zip(segs, meta):
            sep = np.linalg.norm(sg["p_obs"] - sg["p_ctrl"], axis=1) * 1e3
            diff.append(m["contact"]["sep_mm"] - sep[-1])
            term.append((sep[-3] - sep[-1]) / 2.0)       # mm per frame
        diff, term = np.array(diff), np.array(term)
        big = [dict(segment_idx=int(m["segment_idx"]), cell=m["cell"],
                    realized_order_idx=int(m["realized_order_idx"]),
                    diff_mm=round(float(d), 2))
               for m, d in zip(meta, diff) if abs(d) > BIG_DISAGREEMENT_MM]

        rel = np.array([_rel_orient_deg(m) for m in meta])
        dz = np.array([m["contact"]["dz_mm"] for m in meta])

        out[s] = dict(
            n_takes=len(meta),
            reproduction=dict(
                median_signed_mm=round(float(np.median(diff)), 2),
                median_abs_mm=round(float(np.median(np.abs(diff))), 2),
                p90_abs_mm=round(float(np.percentile(np.abs(diff), 90)), 2),
                max_abs_mm=round(float(np.max(np.abs(diff))), 2),
                n_above_3mm=len(big),
                takes_above_3mm=big,
                terminal_closing_mm_per_frame=round(float(np.median(term)), 3),
                one_frame_prediction_mm=round(float(np.median(term)), 3),
            ),
            drift=dict(
                rel_orient_deg=_trend(order, rel),
                contact_dz_mm=_trend(order, dz),
            ),
        )
    return out


def main() -> int:
    res = run()
    print(f"{'subject':16s} {'repro_med':>10s} {'repro_max':>10s} {'>3mm':>5s} "
          f"{'relorient_t':>12s} {'over_sess':>10s} {'dz_t':>6s} {'dz_over':>8s}")
    for s, r in res.items():
        rp, ro, dz = r["reproduction"], r["drift"]["rel_orient_deg"], \
            r["drift"]["contact_dz_mm"]
        print(f"{s:16s} {rp['median_abs_mm']:10.2f} {rp['max_abs_mm']:10.2f} "
              f"{rp['n_above_3mm']:5d} {ro['t']:12.2f} {ro['over_session']:9.1f}° "
              f"{dz['t']:6.2f} {dz['over_session']:7.1f}mm")

    doc = dict(
        test="D3 contact-annotation reproduction + the documented D3_P1 drift",
        status="INTERIM — 3 of 8 subjects; magnitudes, not pass/fail",
        frozen_before_running=dict(
            reproduction_statistic="export contact.sep_mm minus the loaded "
                                   "‖p_obs − p_ctrl‖ at the LAST PRE-CONTACT "
                                   "frame, signed, per take",
            one_frame_null="the terminal closing rate (~0.2 mm/frame) predicts "
                           "~0.2 mm; anything above ~1 mm is not the frame offset",
            big_disagreement_mm=BIG_DISAGREEMENT_MM,
            d2_reference_median_mm=D2_REPRO_MM,
            drift_statistic="linregress(realized_order_idx, y) with quartile "
                            "medians alongside; P2/P3 are the controls",
            export_claim="DEFECTS.md §4: +12.4° relative orientation and +14 mm "
                         "contact_dz_mm on P1 over 44 takes, P2/P3 flat (|t|<0.7)",
            no_pass_fail="positional task tolerance is unmeasured, so no absolute "
                         "millimetre bar can be pre-registered honestly",
        ),
        sessions=res,
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(doc, indent=1))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
