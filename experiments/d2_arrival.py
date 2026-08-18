"""W4 — arrival scored against the OBSERVED FIST, on D2.

Carried forward verbatim from Tier 1.2 as work order W4, and **now implementable
for the first time**: the contact-surface offset is *measured per subject* on
this corpus (−48.0 to −54.0 mm) rather than inferred from a single pooled figure.

The metric machinery is :mod:`eval.d1_arrival`, **unmodified**.  D2 supplies the
two keys it needs (``meta['contact_state']``, ``meta['commit_pos']``) and a ``t``
alias on the segment; everything else runs as written.  That is deliberate — it
makes the D2 arrival numbers directly comparable to D1's rather than
approximately so.

What this measures, and why it replaced synchrony
--------------------------------------------------
Legacy synchrony compares the predicted EE to the **demonstrated** EE at the
moment each crosses 90 % of **its own** final displacement — self-referential,
and on D1 it *improved* off-support while every other metric degraded.  This
scores against an **external event the model cannot define its way into
matching**: the moment the recorded fist reaches the robot's contact surface.

* **Δt** (signed, positive = robot LATE — the fist arrives at a robot that is not
  there yet).
* **perpendicular miss** at ``t*`` — the lateral/vertical residual the human's
  own loop has to close.  Along-axis error is timing and is counted in Δt;
  keeping them apart stops one laundering the other.
* **never-arrives rate** — censored, never imputed.  Substituting the time of
  minimum gap turns a qualitative failure into a small number.

Why this metric matters *more* on D2 than it did on D1
-------------------------------------------------------
The protocol is **CA-led and the robot holds stationary until the human is
approaching** — measured here at **346–594 ms** after OA onset, launching at a
fist separation of **279–415 mm**.  So a high hold fraction is the system
behaving *correctly*, and ``hold`` being a strong RMSE baseline is a design
consequence, not a corpus defect.

The consequence for evaluation is the point of this work order: **the model's job
is not to be accurate during the approach, it is to hold and then launch at the
right moment.**  Launch early and it lunges; launch late and it is not there when
the fist arrives.  RMSE cannot see either failure — a model that holds forever
scores well on a segment that is 69–80 % hold.  Arrival can see both.

Scope conditions, stated up front rather than discovered
---------------------------------------------------------
1. **The counterfactual is coupled.**  The recorded fist is partly a *response*
   to the demonstrated EE (accommodation is roughly mutual at r ≈ 0.9 on D1), so
   replaying it against a *predicted* EE assumes the human would not have
   re-adapted, which they would have.  This is an **upper bound on the residual
   under a frozen partner**, not a simulation.
2. **~25 ms cross-stream ceiling (D2-5).**  The mocap↔robot offset is +26.6 ms
   (mocap late), measured on **D2_05 only**; D2_01–D2_04 rest on an affine fit to
   the bag's own timestamps with nothing observed confirming it.  **No Δt
   difference smaller than ~25 ms is supported by this corpus**, and the offset
   is *not* corrected for here — it is not a pure clock term (it carries mocap
   pipeline latency and the physical lag of the wrist marker decelerating through
   hand compliance), so "correcting" it would manufacture precision.
3. **The contact-surface dispersion is the metric's noise floor** and is quoted
   beside every number it produces.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from eval import d1_arrival as A
from experiments.d1_arrival import to_base
from experiments.d1_kmp import SUB, comparators
from experiments.d2_baselines import demo12_d2
from experiments.d2_contact_offset import latch_reference
from experiments.dataset_d2 import SUBJECTS, load_d2
from experiments.features_d2 import featurize_take, onsets

OUT = "notes/d2/arrival.json"
MODELS = ("hold", "const", "sched", "dist")
CROSS_STREAM_CEILING_MS = 25.0


def sc_index(T_sc: int) -> np.ndarray:
    """``::SUB`` with the contact frame forced in as the last sample.

    Without it, truth is scored on a grid containing the meeting moment while the
    prediction stops short, and the never-arrives rate measures the grid rather
    than the model.
    """
    idx = list(range(0, T_sc - 1, SUB))
    if idx[-1] != T_sc - 1:
        idx.append(T_sc - 1)
    return np.array(idx, dtype=int)


def demo12_sc(f: dict, m: dict) -> np.ndarray:
    """Contact-INCLUSIVE ``(12, T+1)`` demo, in the same commit frame.

    The training cut is contact-exclusive everywhere else; the comparators are
    queried on the contact-inclusive grid, so they need a matching separation
    stream.  Appending the single contact frame here keeps the training demos
    untouched — ``d2_baselines`` still trains on the exclusive cut, exactly as
    W3 reported.
    """
    d = demo12_d2(f)
    p0, R_base = f["p0"], f["R_base"]
    cs = m["contact_state"]
    corr = (cs["p_ctrl"] - p0) @ R_base
    sep = (cs["p_obs"] - p0) @ R_base
    tail = np.concatenate([corr, d[3:6, -1], sep, np.zeros(3)])[:, None]
    return np.hstack([d, tail])


def run(subjects=SUBJECTS, offset_source: str = "demo") -> dict:
    """``offset_source``: ``"demo"`` (the contacts being scored — what W4 shipped)
    or ``"latch"`` (the independent k-press measurement, §81)."""
    assert offset_source in ("demo", "latch"), offset_source
    _latch = latch_reference() if offset_source == "latch" else None
    out = dict(
        test="W4 — arrival against the observed fist (D2)",
        offset_source=offset_source,
        frozen=dict(
            metric="eval.d1_arrival, unmodified",
            dt_sign="positive = robot LATE",
            censoring="never-arrives flagged, never imputed",
            cross_stream_ceiling_ms=CROSS_STREAM_CEILING_MS,
            ceiling_note=("+26.6 ms mocap-late measured on D2_05 ONLY; not "
                          "corrected for anywhere. No Δt difference below "
                          "~25 ms is supported by this corpus."),
            counterfactual=("coupled — the recorded fist partly responds to the "
                            "demonstrated EE, so this is an UPPER BOUND under a "
                            "frozen partner, not a simulation")),
        per_subject={}, calibration={}, protocol={})

    pooled_rows = {m: [] for m in MODELS}
    for s in subjects:
        segs, meta = load_d2(s)
        feats = [featurize_take(sg, m) for sg, m in zip(segs, meta)]
        demos = [demo12_d2(f) for f in feats]          # training: exclusive
        demos_sc = [demo12_sc(f, m) for f, m in zip(feats, meta)]   # scoring

        # Contact-surface calibration is PER SUBJECT here.  On D1 it was one
        # pooled figure; D2 measures −48.0 to −54.0 mm across five subjects, and
        # the dispersion about the mean vector is the noise floor for that
        # subject's numbers.
        cal = A.calibrate_contact_surface(meta)
        out["calibration"][s] = {k: v for k, v in cal.items()
                                 if not k.startswith("_")}
        r_bar = cal["_r_bar"]
        if offset_source == "latch":
            # The k-press latches measure this offset WITHOUT touching the
            # contacts being scored (§81).  The demo-derived estimate above is
            # retained in `calibration` so the two stay comparable.
            r_bar = _latch["ref"][s]
            out["calibration"][s]["latch_r_bar_ee_mm"] = list(
                map(float, r_bar * 1e3))
            out["calibration"][s]["latch_minus_demo_mm"] = list(
                map(float, (r_bar - cal["_r_bar"]) * 1e3))

        segs_sc = [A.scoring_seg(sg, m) for sg, m in zip(segs, meta)]
        on = [onsets(f) for f in feats]
        out["protocol"][s] = dict(
            ca_wait_ms=float(np.median([o["ca_wait_ms"] for o in on])),
            sep_at_ca_launch_mm=float(np.median(
                [o["sep_at_ca_launch_mm"] for o in on])),
            frac_hold_ca=float(np.median([o["frac_hold_ca"] for o in on])),
            note=("the CA holds by design; frac_hold_ca is protocol, not "
                  "dilution"))

        rows = {m: [] for m in MODELS}
        for i in range(len(demos)):
            tr = [demos[j] for j in range(len(demos)) if j != i]
            sc = segs_sc[i]
            idx = sc_index(len(sc["t"]))
            t_pred = np.asarray(sc["t"], float)[idx]
            n = len(idx)

            cmp_ = comparators(tr, demos_sc[i], n, idx=idx)
            cmp_["hold"] = np.zeros((3, n))
            p0, R_base = feats[i]["p0"], feats[i]["R_base"]
            for name in MODELS:
                pred_ee = to_base(cmp_[name], p0, R_base)
                r = A.score_arrival(pred_ee, t_pred, sc, meta[i], r_bar)
                rows[name].append(r)
                pooled_rows[name].append(r)

        # Compare on the takes that arrive under EVERY model, so conditions with
        # different flag rates are not compared under survivorship bias.
        common = [all(not rows[m][k]["never_arrives"] for m in MODELS)
                  for k in range(len(demos))]
        out["per_subject"][s] = {m: A.aggregate_arrival(rows[m], common)
                                 for m in MODELS}

    out["pooled"] = {m: A.aggregate_arrival(pooled_rows[m]) for m in MODELS}
    return out


def main() -> int:
    src = sys.argv[1] if len(sys.argv) > 1 else "demo"
    res = run(offset_source=src)
    Path("notes/d2").mkdir(parents=True, exist_ok=True)
    dest = OUT if src == "demo" else OUT.replace(".json", "_latch.json")
    Path(dest).write_text(json.dumps(res, indent=1, default=float))
    print(f"[offset_source={src}] -> {dest}\n")

    print("W4 — arrival against the observed fist (pooled over 290 takes)\n")
    print(A.header())
    for m in MODELS:
        print(A.fmt(m, res["pooled"][m]))

    print("\n  contact-surface calibration (the metric's NOISE FLOOR):")
    print(f"    {'subj':7s} {'|r| mm':>8s} {'disp med':>9s} {'disp p90':>9s}")
    for s, c in res["calibration"].items():
        print(f"    {s:7s} {c['norm_median_mm']:8.1f} "
              f"{c['dispersion_median_mm']:9.1f} {c['dispersion_p90_mm']:9.1f}")

    print("\n  protocol — the CA holds by design (frac_hold is NOT dilution):")
    print(f"    {'subj':7s} {'CA wait ms':>11s} {'sep@launch mm':>14s} "
          f"{'frac_hold_ca':>13s}")
    for s, p in res["protocol"].items():
        print(f"    {s:7s} {p['ca_wait_ms']:11.0f} "
              f"{p['sep_at_ca_launch_mm']:14.0f} {p['frac_hold_ca']:13.2f}")

    print(f"\n  Every Δt above carries the ~{CROSS_STREAM_CEILING_MS:.0f} ms "
          f"cross-stream ceiling (D2-5): differences below it are unsupported.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
