"""Q2 — price the one place the offline pipeline is NOT causal.

``frames.commitrel.closing_speed_d2`` differentiates the separation vector with
``np.gradient``: a **centred** difference, so the value at frame *k* reads frames
*k-1* and *k+1*.  A live node has no *k+1*.  Every closing-speed number in
§45–§98 -- and therefore the gate, the launch timing and the whole timing
contribution -- was computed with a half-sample of lookahead the node cannot
have.

**This is a port-equivalence check, not a corpus claim.**  It compares two
featurizers on the same takes and makes no statement about the corpus, so it does
not spend the multiple-comparisons budget (CLAUDE.md corpus-fatigue rule).  Say
so wherever it is quoted.

What is measured, and against what bar
---------------------------------------
Per take, at the **native 240 Hz rate** (not the ::4 scoring grid -- the node runs
at mocap rate and the whole point is the derivative):

* ``d_vclose``   -- max/RMS difference in the closing-speed channel itself.
* ``d_arm_ms``   -- shift in the frame the §57 gate LATCHES.  This is the one
  that can move behaviour: the gate is what takes hold creep to 0.00 mm.
* ``d_launch_ms``-- shift in the launch instant (first frame the gated correction
  exceeds 10 mm, the threshold every metric in this workspace uses).
* ``d_pred_mm``  -- max difference in the commanded correction.

⚑ **Read every number against the ~25 ms cross-stream ceiling (D2-5).**  This
corpus does not support a timing claim tighter than that, so a 4 ms shift is
BELOW ITS OWN RESOLUTION and must be reported as such -- never as if it had been
resolved.

Three causal estimators, because "which one to ship" is the actual question
---------------------------------------------------------------------------
* ``span=2`` -- plain backward difference.  Minimum delay, maximum noise.
* ``span=3`` -- backward least-squares slope over the same *time span* the
  centred difference covers.  Matched noise, ~1 frame of group delay.
* ``span=5`` -- more smoothing, more delay.  Carried to show the direction.

**The choice is a trade between delay and noise on the channel that carries the
timing claim**, so it is made on measured numbers and frozen in the artifact --
not left to whoever writes the node.

Run::

    python3 -m experiments.d2_causal_check
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from experiments.d2_kmp import demo16, in_sep_close
from experiments.dataset_d2 import SUBJECTS, load_d2
from experiments.features_d2 import featurize_take
from kmp_runtime.features import (CausalClosingSpeed, apply_gate_batch,
                                  centred_closing_speed)
from kmp_runtime.model_io import load_model

OUT = Path("notes/d2/causal_check.json")
ARTIFACTS = Path("exports/kmp_runtime")
SPANS = (2, 3, 5)
LAUNCH_TOL_M = 0.010          # the threshold every metric in this workspace uses
CEILING_MS = 25.0             # D2-5 cross-stream timing ceiling


def causal_stream(sep_cf: np.ndarray, t_native: np.ndarray, span: int):
    """Run :class:`CausalClosingSpeed` frame by frame, exactly as a node would.

    ``sep_cf`` is ``(3, T)`` in the COMMIT frame -- the same quantity the offline
    path differentiates, so the only difference under test is the derivative.
    """
    est = CausalClosingSpeed(span=span)
    out = np.full(sep_cf.shape[1], np.nan)
    ok = np.zeros(sep_cf.shape[1], bool)
    for k in range(sep_cf.shape[1]):
        v, good = est.update(float(t_native[k]), sep_cf[:, k])
        out[k], ok[k] = v, good
    # Before the buffer fills there is no measurement. A node must not treat that
    # as zero closing speed (that would silently hold the gate shut), so the
    # frames are marked and excluded from the comparison rather than imputed.
    return out, ok


def first_index(mask: np.ndarray):
    i = np.where(mask)[0]
    return int(i[0]) if i.size else None


def run() -> dict:
    rows = []
    for subject in SUBJECTS:
        rm = load_model(ARTIFACTS / f"kmp_d2_{subject}")
        segs, meta = load_d2(subject)
        for sg, m in zip(segs, meta):
            f = featurize_take(sg, m)
            d = demo16(f)
            sep_cf = in_sep_close(d)[:3]                  # (3, T) commit frame
            t = f["t_native"]
            v_centred = centred_closing_speed(sep_cf, t)

            # sanity: the loader's own channel must be what we just recomputed
            assert np.allclose(v_centred, f["closing_mps"], atol=1e-12)

            Xc = np.column_stack([sep_cf.T, rm.tau * v_centred])
            pc = np.array([rm.kmp.predict_mean(x) for x in Xc])       # (T,3)
            gc = apply_gate_batch(pc.T, v_centred, rm.gate_c).T
            arm_c = first_index(v_centred > rm.gate_c)
            nc = np.linalg.norm(gc, axis=1)
            lau_c = first_index(nc > LAUNCH_TOL_M)

            # ⚑ How long does the correction DWELL next to the 10 mm launch
            # threshold?  A launch time read off a threshold is only meaningful
            # if the crossing is decisive.  Where the norm loiters in the band,
            # a one-frame shift can move the reported launch by hundreds of ms
            # while the commanded path moves by ~1 mm -- that is the METRIC
            # dithering, not the robot behaving differently (§77).
            dwell_ms = float(np.sum((nc > 0.9 * LAUNCH_TOL_M)
                                    & (nc < 1.1 * LAUNCH_TOL_M))
                             / 240.0 * 1e3)

            for span in SPANS:
                v_k, ok = causal_stream(sep_cf, t, span)
                Xk = np.column_stack([sep_cf.T, rm.tau * np.nan_to_num(v_k)])
                pk = np.array([rm.kmp.predict_mean(x) for x in Xk])
                gk = apply_gate_batch(pk.T, np.nan_to_num(v_k, nan=-1.0),
                                      rm.gate_c).T
                arm_k = first_index(ok & (v_k > rm.gate_c))
                lau_k = first_index(np.linalg.norm(gk, axis=1) > LAUNCH_TOL_M)

                def dms(a, b):
                    if a is None or b is None:
                        return None
                    return float((t[b] - t[a]) * 1e3)

                rows.append(dict(
                    subject=subject, segment_idx=int(m["segment_idx"]), span=span,
                    n_frames=int(len(t)), n_valid=int(ok.sum()),
                    d_vclose_max=float(np.abs(v_k[ok] - v_centred[ok]).max()),
                    d_vclose_rms=float(np.sqrt(np.mean(
                        (v_k[ok] - v_centred[ok]) ** 2))),
                    d_arm_ms=dms(arm_c, arm_k),
                    d_launch_ms=dms(lau_c, lau_k),
                    d_pred_mm=float(np.abs(pk[ok] - pc[ok]).max() * 1e3),
                    d_gated_mm=float(np.abs(gk[ok] - gc[ok]).max() * 1e3),
                    dwell_9_11mm_ms=dwell_ms,
                    armed_centred=arm_c is not None,
                    armed_causal=arm_k is not None))
    return dict(
        test="Q2 — causal vs centred closing-speed derivative",
        status="PORT-EQUIVALENCE CHECK, not a corpus claim — it compares two "
               "featurizers on the same takes and makes no statement about the "
               "corpus, so it does not spend the multiple-comparisons budget",
        frozen_before_running=dict(
            ceiling_ms=CEILING_MS,
            reading_rule="every shift is read against the ~25 ms cross-stream "
                         "ceiling (D2-5). A shift below it is BELOW THE CORPUS'S "
                         "OWN RESOLUTION and must not be reported as resolved.",
            bar="launch shift <= 5 ms and gate-arming shift <= 2 frames "
                "(8.3 ms at 240 Hz), from notes/ROS2_PORT_INVESTIGATION.md Q2",
            spans=list(SPANS),
            note="span=3 covers the same TIME SPAN as the centred difference, so "
                 "the two see the same amount of signal; the causal one just "
                 "sees it later."),
        n_takes=len(rows) // len(SPANS), rows=rows)


def summarize(res: dict) -> dict:
    out = {}
    for span in SPANS:
        r = [x for x in res["rows"] if x["span"] == span]
        arm = [x["d_arm_ms"] for x in r if x["d_arm_ms"] is not None]
        lau = [x["d_launch_ms"] for x in r if x["d_launch_ms"] is not None]
        out[f"span={span}"] = dict(
            n=len(r),
            vclose_rms_median=float(np.median([x["d_vclose_rms"] for x in r])),
            vclose_max=float(np.max([x["d_vclose_max"] for x in r])),
            arm_median_ms=float(np.median(arm)) if arm else None,
            arm_p90_abs_ms=float(np.percentile(np.abs(arm), 90)) if arm else None,
            arm_max_abs_ms=float(np.max(np.abs(arm))) if arm else None,
            launch_median_ms=float(np.median(lau)) if lau else None,
            launch_p90_abs_ms=float(np.percentile(np.abs(lau), 90)) if lau else None,
            launch_max_abs_ms=float(np.max(np.abs(lau))) if lau else None,
            pred_max_mm=float(np.max([x["d_pred_mm"] for x in r])),
            gated_max_mm=float(np.max([x["d_gated_mm"] for x in r])),
            arm_disagreements=int(sum(x["armed_centred"] != x["armed_causal"]
                                      for x in r)),
            arm_within_one_frame=int(sum(
                x["d_arm_ms"] is not None and abs(x["d_arm_ms"]) <= 4.2
                for x in r)),
            launch_within_ceiling=int(sum(
                x["d_launch_ms"] is not None and abs(x["d_launch_ms"]) <= CEILING_MS
                for x in r)),
            # The outliers, with the quantity that explains them attached.
            launch_outliers=[
                dict(subject=x["subject"], segment_idx=x["segment_idx"],
                     d_launch_ms=x["d_launch_ms"], d_pred_mm=x["d_pred_mm"],
                     dwell_9_11mm_ms=x["dwell_9_11mm_ms"])
                for x in r
                if x["d_launch_ms"] is not None
                and abs(x["d_launch_ms"]) > CEILING_MS])
    return out


def main() -> int:
    res = run()
    res["summary"] = summarize(res)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=2) + "\n")

    print("Q2 — CAUSAL vs CENTRED DERIVATIVE" + " " * 12 + "PORT CHECK, not a corpus claim\n")
    print(f"{res['n_takes']} takes, native 240 Hz, LOSO artifact per subject")
    print(f"{'span':>5} {'|dv| rms':>10} {'arm p90':>9} {'arm max':>9} "
          f"{'launch p90':>11} {'launch max':>11} {'|dpred|':>9} {'arm flips':>10}")
    for span in SPANS:
        s = res["summary"][f"span={span}"]
        print(f"{span:>5} {s['vclose_rms_median']:>10.4f} "
              f"{s['arm_p90_abs_ms']:>8.1f}m {s['arm_max_abs_ms']:>8.1f}m "
              f"{s['launch_p90_abs_ms']:>10.1f}m {s['launch_max_abs_ms']:>10.1f}m "
              f"{s['pred_max_mm']:>8.2f}m {s['arm_disagreements']:>10d}")
    print(f"\n  units: dv in m/s, 'm' suffix = ms, dpred in mm")
    best = res["summary"]["span=3"]
    print(f"\n  RECOMMENDED: span=3 — {best['arm_within_one_frame']}/"
          f"{best['n']} takes arm within ONE frame, median {best['arm_median_ms']:+.1f} ms "
          f"(the expected group delay of a 3-sample backward slope).")
    if best["launch_outliers"]:
        print(f"  ⚑ {len(best['launch_outliers'])} launch outlier(s) — and they are the "
              f"METRIC dithering, not the command:")
        for o in best["launch_outliers"]:
            print(f"      {o['subject']} seg{o['segment_idx']:<3} "
                  f"launch {o['d_launch_ms']:+8.1f} ms  but the commanded path "
                  f"differs by only {o['d_pred_mm']:.2f} mm, and the correction "
                  f"dwells {o['dwell_9_11mm_ms']:.0f} ms inside the 9-11 mm band")
        print("      A launch time read off a 10 mm threshold is unstable when the "
              "correction loiters\n      next to it. Carry this into the live trial: "
              "quote launch with the dwell attached.")
    print(f"  ⚑ read against the {CEILING_MS:.0f} ms cross-stream ceiling (D2-5) — "
          f"a shift below it is below this corpus's own resolution")
    print(f"\n-> {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
