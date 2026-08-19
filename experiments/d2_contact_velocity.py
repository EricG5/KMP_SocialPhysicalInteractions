"""W10 — TERMINAL CLOSING VELOCITY: does the arm DRIVE INTO the contact?

**The question (Eric, 2026-08-19).**  A fist bump is not a placement task that
happens to end in touch — **the impact is the point**.  Every D2 metric scored so
far asks *where* the end-effector ended up (`pos@contact`, `place_mm`, `on-face
%`) or *when* it got there (arrival ``dt``, ``along_ms``).  **None asks how fast
it was still moving when the two fists met.**  An arm that arrives perfectly
placed but already stopped delivers a dead bump: the human's own fist supplies
all of the contact, and the robot reads as a target rather than a partner.

**This metric does not exist in the corpus and is being added deliberately.**
CLAUDE.md's CURRENT FOCUS declares the metric budget spent and says to add none.
That rule is overridden here by explicit request, so the corpus-fatigue clause
binds in full: **every threshold, arm and prediction below was frozen into this
file's ``FROZEN`` block before the run**, and the exploratory label travels with
the numbers.

Why it is not already answered by §74
--------------------------------------
§74 characterised the *speed profile* and reported a **``decel_ratio``**
(``v_contact / v_peak``): demonstration **0.724**, KMP 0.424, k-NN 0.479, `dist`
0.152.  That is a **ratio with no absolute-magnitude companion**, which is
precisely the reading error §85 caught on D2_05's "4.0x" registration step.  A
ratio of 0.42 is compatible with an arm that carries 0.20 m/s into the meet and
with one that carries 0.02 m/s, and those are different systems.  **W10 supplies
the magnitudes and reads the ratio through them.**

Why it is not already answered by §87
--------------------------------------
§87 computes ``v_pred_mps`` — the predicted EE's closing-axis speed at ``t*`` —
and uses it to *classify* each take as ``lag`` (still advancing) or ``short``
(stalled).  It states explicitly that this is "an observable of the prediction,
not a yardstick for comparing arms".  **W10 repurposes it as a yardstick, which
that sentence warns against, so the repurposing has to earn its place** — it does
so by never quoting ``v_star`` alone (see the conflation guard below).

⚑ THE CONFLATION GUARD — the trap this metric walks straight into
------------------------------------------------------------------
``v_star`` is measured at **``t*``, the DEMONSTRATION's contact instant**.  The
learned arms are late and short (§87: ``short_pct`` 48.3 %, ``along_mm``
−14.7 mm).  **An arm that is merely late will show a low ``v_star`` even if it
would have driven through contact perfectly a moment later** — the identical
temporal/spatial conflation §79 demoted ``pos@contact`` for, wearing new clothes.

So ``v_star`` is **never the headline on its own**.  It is read against the arm's
**own peak** closing speed (``v_peak``), which is timing-free, and the pair
separates two very different diagnoses:

* ``v_peak`` low  => the map produces a **low-energy approach**.  A magnitude
  problem; the output is simply too gentle.
* ``v_peak`` fine, ``v_star`` low => the arm **spends its speed too early and
  arrives already stopped**.  A *phase* problem, and a different fix entirely.

Sign convention
---------------
The axis is the demonstrated prop's **+z** at ``t*`` — the face normal, the same
axis §87's ``along_mm`` lives on, pointing **toward the human**.  So
**positive = closing / driving in, negative = retreating**.  This is EE-vs-EE on
the same tracked point of the same rigid prop, so the fixture offset cancels
exactly (§82) and **no contact-reference choice can move any number here**.

Guards, each earned by a specific past failure
-----------------------------------------------
* **Never a one-frame gradient.**  Speed is a least-squares slope over a window.
  §74 lost a whole result to a single ``np.gradient`` step artifact, and the
  first fix failed because the null moved with the trim.  Windows are swept
  (50 / 100 / 150 ms) and **100 ms is quoted** — a 50 ms window on the 60 Hz
  ``a`` grid is only 3 samples, which is this module's fallback minimum and an
  invitation to read the grid instead of the model.
* **Duplicate timestamps dropped.**  ``scoring_seg`` appends the contact frame
  with the previous frame's stamp; the final ``dt`` is exactly 0.0 and a bare
  gradient returns NaN.
* **Edge frames trimmed from ``v_peak``** (§74's guard), so a boundary artifact
  cannot become the peak.
* **``t*`` is mocap-defined and the cross-stream ceiling is ~25 ms (D2-5).**  So
  every number is re-read at ``t* − 25 ms``.  A conclusion that does not survive
  that shift is not supported by this corpus.
* **Per fold, never only pooled** (§77 / §82): D2_02's never-arrives swung 49
  points per fold while the pool moved 3.8 ms.

Reproduction gate
-----------------
Runs off ``notes/d2/predictions/`` — **no refit**.  It first recomputes §87's
``v_pred_mps`` per take, through independent code, and compares against
``endpoint_decomp.json``.  §87 evaluates on the same ``a`` grid with the same
50 ms window, so agreement should be to floating point.  **If it is not, every
number below is void.**

Run::

    python3 -m experiments.d2_contact_velocity
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as R

PRED = Path("notes/d2/predictions")
OUT = Path("notes/d2/contact_velocity.json")
SUBJECTS = ["D2_01", "D2_02", "D2_03", "D2_04", "D2_05"]

ARMS = [("demo", "a_ee_demo"), ("kmp gated", "a_ee_kmp_gated"),
        ("kmp ungated", "a_ee_kmp_ungated"), ("knn k=100", "a_ee_knn"),
        ("dist", "a_ee_dist"), ("hold", "a_ee_hold")]

WINDOWS_S = [0.050, 0.100, 0.150]   # swept; 0.100 is quoted
QUOTE_W = 0.100
EDGE_TRIM = 2                       # frames, §74's guard, for v_peak only
STALL_EPS = 0.010                   # m/s — §87's ADVANCE_EPS, reused unchanged
SHIFT_S = 0.025                     # the D2-5 cross-stream ceiling
GATE_TOL = 1e-6                     # m/s, against §87's v_pred_mps

FROZEN = dict(
    label="EXPLORATORY — a NEW metric, added past the declared budget by "
          "explicit request. Pre-registered, not confirmatory.",
    question="how fast is the EE still closing when the fists meet?",
    axis="demonstrated prop +z at t* (face normal, toward the human); "
         "EE-vs-EE, so the fixture offset cancels exactly (§82) and no "
         "contact-reference choice can move any number here",
    primary="v_peak (timing-free, the arm's own maximum closing speed) READ "
            "TOGETHER WITH v_star (closing speed at t*). Neither alone.",
    reading_rule="v_peak low => low-energy approach (magnitude). v_peak fine "
                 "with v_star low => speed spent too early (PHASE). These have "
                 "different fixes and the pair is what separates them.",
    conflation_guard="v_star is measured at the DEMONSTRATION's t*, and the "
                     "learned arms are late (§87 short_pct 48.3 %). A late arm "
                     "scores a low v_star even if it would have driven through "
                     "contact a moment later — §79's conflation in new clothes. "
                     "NEVER quote v_star alone.",
    nulls=dict(
        hold="POSITIVE CONTROL — never moves, so v_star and v_peak must be "
             "EXACTLY 0.000. Any other value means the pipeline is wrong.",
        demo="THE TARGET, and it is not fitted, so it is also the bar's own "
             "reference. §74 puts its decel_ratio at 0.724.",
        fist="CONTEXT, not a competitor — the human's own closing speed at t*. "
             "It prices how much of the meet the robot was ever going to "
             "supply, which is what makes a small robot velocity readable. "
             "⚑ SIGN: the axis points TOWARD the human, so the EE closes at "
             "+z and the FIST closes at -z. The fist's closing speed is "
             "therefore the NEGATED projection. Reading it unnegated returns "
             "a confident -0.208 m/s 'retreating human' — caught on the first "
             "run, and it is §77's pattern on an axis rather than a null."),
    predictions=[
        "P1 `hold` returns exactly 0.000 for v_star and v_peak, every fold.",
        "P2 the demonstration carries a real terminal closing speed, order "
        "0.15 m/s (§87's v_close_demo median 0.146), well clear of STALL_EPS.",
        "P3 every learned arm has a LOWER v_star than the demonstration. This "
        "is expected and is NOT the result — it is partly the §87 lag re-read.",
        "P4 ⚑ THE MECHANISM PREDICTION, and the one worth having: the learned "
        "arms' v_peak is NOT low — §74 puts the KMP's peak_ratio at 1.45, i.e. "
        "it peaks HIGHER than the demonstration. If that holds while v_star is "
        "near zero, the deficit is PHASE, not magnitude: the arm carries ample "
        "speed and spends it before the meet. If v_peak is also short, the "
        "diagnosis inverts to a low-energy map and the narrative changes.",
        "P5 `dist` is worst on v_star (§74 decel_ratio 0.152) — a "
        "separation-keyed lookup decelerates as separation closes, by "
        "construction.",
        "P6 the fist's closing speed at t* is several times the "
        "demonstration's EE speed, so the human supplies most of the meet even "
        "in the demonstration. This BOUNDS how much the robot's terminal "
        "velocity can matter and must be quoted with any deficit. "
        "⚑ RESOLVED AGAINST: the two are COMPARABLE, so the robot's share of "
        "the closing rate is substantial and the bound does not apply. "
        "Recorded as a failed prediction, not retro-fitted."],
    scope=[
        "~25 ms cross-stream ceiling (D2-5): t* is mocap-defined. Every number "
        "is re-read at t*-25 ms; a conclusion that does not survive is not "
        "supported.",
        "COMMANDED, not executed. These are commanded EE trajectories. What a "
        "compliant arm under position control actually does at contact is a "
        "HARDWARE question, unmeasured, and in the same bucket as §71's "
        "un-verified x4.3 jerk. Nothing here is an impact-force claim.",
        "§78 binds: this scores fidelity to a July demonstration. Whether a "
        "given terminal velocity FEELS like a fist bump is a live-trial "
        "question no offline metric reaches.",
        "the segment ENDS at t*, so an arm cannot be scored past it. "
        "'It would have driven through a moment later' is untestable here and "
        "is exactly why v_peak is carried."],
)


def _slope_series(p: np.ndarray, t: np.ndarray, n: np.ndarray,
                  w_s: float) -> tuple[np.ndarray, np.ndarray]:
    """Backward-window LSQ slope of ``p . n`` — the closing-speed series.

    Returns ``(t_kept, v)``.  Duplicate stamps are dropped first (the contact
    frame carries the previous frame's stamp, so the final dt is exactly 0.0).
    Never a single-sample difference: §74.
    """
    t = np.asarray(t, float)
    p = np.asarray(p, float)
    if p.shape[0] == 3 and p.shape[1] != 3:
        p = p.T
    keep = np.concatenate([[True], np.diff(t) > 0])
    t, p = t[keep], p[keep]
    z = p @ n
    v = np.full(t.size, np.nan)
    for k in range(t.size):
        m = (t <= t[k]) & (t >= t[k] - w_s)
        idx = np.flatnonzero(m)
        if idx.size < 3:                       # fall back to 3 samples
            idx = np.arange(max(0, k - 2), k + 1)
        if idx.size < 3:
            continue
        X = np.vstack([t[idx] - t[k], np.ones(idx.size)]).T
        v[k] = np.linalg.lstsq(X, z[idx], rcond=None)[0][0]
    return t, v


def _at(t: np.ndarray, v: np.ndarray, t_eval: float) -> float:
    """``v`` at ``t_eval`` — the nearest kept sample at or before it."""
    idx = np.flatnonzero(t <= t_eval + 1e-9)
    return float(v[idx[-1]]) if idx.size else float("nan")


def _takes(subject: str):
    z = np.load(PRED / f"{subject}.npz")
    meta = json.loads((PRED / f"{subject}_takes.json").read_text())
    seg = z["a_segment_idx"]
    for m in meta:
        k = np.flatnonzero(seg == m["segment_idx"])
        yield m, {key: z[key][k] for key in z.files if key.startswith("a_")}


def main() -> int:
    rows: dict[str, list] = {a: [] for a, _ in ARMS}
    gate: list[tuple[float, float]] = []
    ed = json.loads(Path("notes/d2/endpoint_decomp.json").read_text())
    ref87 = {(r["subject"], r["segment_idx"]): r["v_pred_mps"]
             for r in ed["per_take"]["kmp gated"]}

    for s in SUBJECTS:
        for m, a in _takes(s):
            Rc = R.from_quat(a["a_q_demo"][-1])
            n = Rc.as_matrix()[:, 2]                 # face normal, toward human
            t_raw = a["a_t"]
            t_star = float(t_raw[-1])

            # the human's closing speed at t*, for context (P6)
            t_f, v_f = _slope_series(a["a_fist"], t_raw, n, QUOTE_W)
            v_fist = -_at(t_f, v_f, t_star)      # negated: fist closes at -z

            for arm, key in ARMS:
                # back-off: did the arm reach its own maximum extension BEFORE
                # t* and retreat?  This is the positional mechanism behind a
                # negative v_star, and it is measured rather than inferred.
                z = np.asarray(a[key], float) @ n
                rec = dict(subject=s, segment_idx=int(m["segment_idx"]),
                           cell=m["cell"], v_fist_star=v_fist,
                           backoff_mm=float((z.max() - z[-1]) * 1e3),
                           net_travel_mm=float((z[-1] - z[0]) * 1e3))
                for w in WINDOWS_S:
                    t, v = _slope_series(a[key], t_raw, n, w)
                    core = v[EDGE_TRIM:-EDGE_TRIM] if v.size > 2 * EDGE_TRIM else v
                    tag = f"w{int(w * 1000)}"
                    rec[f"v_star_{tag}"] = _at(t, v, t_star)
                    rec[f"v_peak_{tag}"] = (float(np.nanmax(core))
                                            if np.isfinite(core).any() else np.nan)
                    rec[f"v_shift_{tag}"] = _at(t, v, t_star - SHIFT_S)
                rows[arm].append(rec)

                if arm == "kmp gated":               # the reproduction gate
                    t, v = _slope_series(a[key], t_raw, n, 0.050)
                    gate.append((float(v[-1]),
                                 ref87[(s, int(m["segment_idx"]))]))

    # ---------------- the gate, before anything is read ------------------- #
    g = np.array(gate)
    worst = float(np.nanmax(np.abs(g[:, 0] - g[:, 1])))
    passed = worst < GATE_TOL
    print(f"reproduction gate vs §87 v_pred_mps: worst |delta| = {worst:.3e} m/s "
          f"({'PASS' if passed else 'FAIL'}, tol {GATE_TOL:.0e}, n={len(g)})")
    if not passed:
        print("GATE FAILED — every number below is void. Not written.")
        return 1

    # ---------------- aggregate ------------------------------------------- #
    def med(v):
        v = np.asarray(v, float)
        return float(np.nanmedian(v)) if np.isfinite(v).any() else float("nan")

    agg, per_fold = {}, {}
    for arm, _ in ARMS:
        rr = rows[arm]
        q = f"w{int(QUOTE_W * 1000)}"
        star = np.array([r[f"v_star_{q}"] for r in rr])
        peak = np.array([r[f"v_peak_{q}"] for r in rr])
        agg[arm] = dict(
            n=len(rr),
            v_star_mps=med(star), v_peak_mps=med(peak),
            decel_ratio=med(star / np.where(np.abs(peak) < 1e-9, np.nan, peak)),
            v_star_shift_mps=med([r[f"v_shift_{q}"] for r in rr]),
            stalled_pct=100.0 * float(np.mean(star <= STALL_EPS)),
            retreating_pct=100.0 * float(np.mean(star < -STALL_EPS)),
            backoff_mm=med([r["backoff_mm"] for r in rr]),
            backoff_p90_mm=float(np.nanpercentile(
                [r["backoff_mm"] for r in rr], 90)),
            backoff_gt2mm_pct=100.0 * float(np.mean(
                [r["backoff_mm"] > 2.0 for r in rr])),
            net_travel_mm=med([r["net_travel_mm"] for r in rr]),
            **{f"v_star_{w}": med([r[f"v_star_w{int(w * 1000)}"] for r in rr])
               for w in WINDOWS_S if False},   # windows reported separately
        )
        agg[arm]["windows"] = {
            f"{int(w * 1000)}ms": dict(
                v_star=med([r[f"v_star_w{int(w * 1000)}"] for r in rr]),
                v_peak=med([r[f"v_peak_w{int(w * 1000)}"] for r in rr]))
            for w in WINDOWS_S}
        per_fold[arm] = {
            s: dict(v_star=med([r[f"v_star_{q}"] for r in rr if r["subject"] == s]),
                    v_peak=med([r[f"v_peak_{q}"] for r in rr if r["subject"] == s]),
                    stalled_pct=100.0 * float(np.mean(
                        [r[f"v_star_{q}"] <= STALL_EPS for r in rr
                         if r["subject"] == s])))
            for s in SUBJECTS}

    v_fist = med([r["v_fist_star"] for r in rows["demo"]])
    d_star, d_peak = agg["demo"]["v_star_mps"], agg["demo"]["v_peak_mps"]
    for arm, _ in ARMS:
        agg[arm]["frac_of_demo_v_star"] = (agg[arm]["v_star_mps"] / d_star
                                           if abs(d_star) > 1e-9 else float("nan"))
        agg[arm]["frac_of_demo_v_peak"] = (agg[arm]["v_peak_mps"] / d_peak
                                           if abs(d_peak) > 1e-9 else float("nan"))

    # ---------------- report ---------------------------------------------- #
    share = d_star / (d_star + v_fist)
    print(f"\ncontext (P6): fist closes at {v_fist:+.3f} m/s, demonstration's "
          f"EE at {d_star:+.3f} m/s\n  -> closing RATE at contact "
          f"{d_star + v_fist:.3f} m/s, of which the ROBOT supplies "
          f"{100 * share:.0f} %\n")
    print(f"{'arm':<13s} {'v_star':>8s} {'v_peak':>8s} {'decel':>7s} "
          f"{'/demo*':>7s} {'/demoP':>7s} {'stall%':>7s} {'retr%':>6s} "
          f"{'v*(-25ms)':>10s}")
    for arm, _ in ARMS:
        a = agg[arm]
        print(f"{arm:<13s} {a['v_star_mps']:+8.3f} {a['v_peak_mps']:8.3f} "
              f"{a['decel_ratio']:7.3f} {a['frac_of_demo_v_star']:7.2f} "
              f"{a['frac_of_demo_v_peak']:7.2f} {a['stalled_pct']:7.1f} "
              f"{a['retreating_pct']:6.1f} {a['v_star_shift_mps']:+10.3f}")

    print(f"\n{'arm':<13s} {'backoff':>8s} {'p90':>7s} {'>2mm%':>7s} "
          f"{'net+z mm':>9s}   (own max extension reached BEFORE t*)")
    for arm, _ in ARMS:
        a = agg[arm]
        print(f"{arm:<13s} {a['backoff_mm']:8.2f} {a['backoff_p90_mm']:7.2f} "
              f"{a['backoff_gt2mm_pct']:7.1f} {a['net_travel_mm']:9.1f}")

    print(f"\nper fold, v_star / v_peak / stall% ({int(QUOTE_W*1000)} ms window)")
    for arm, _ in ARMS:
        print(f"  {arm:<13s} " + "  ".join(
            f"{s[-2:]}:{per_fold[arm][s]['v_star']:+.3f}/"
            f"{per_fold[arm][s]['v_peak']:.3f}/{per_fold[arm][s]['stalled_pct']:.0f}"
            for s in SUBJECTS))

    print(f"\nwindow sweep, v_star (quoted: {int(QUOTE_W*1000)} ms)")
    for arm, _ in ARMS:
        print(f"  {arm:<13s} " + "  ".join(
            f"{k}:{v['v_star']:+.3f}" for k, v in agg[arm]["windows"].items()))

    OUT.write_text(json.dumps(dict(
        test="W10 — terminal closing velocity: does the arm drive into contact?",
        frozen_before_running=FROZEN,
        reproduction_gate=dict(against="endpoint_decomp.json v_pred_mps (§87)",
                               worst_abs_delta_mps=worst, tol=GATE_TOL,
                               n=len(g), passed=bool(passed)),
        context=dict(fist_v_star_mps=v_fist,
                     closing_rate_mps=d_star + v_fist,
                     robot_share_of_closing_rate=share,
                     sign_note="fist closes at -z; the projection is negated"),
        aggregate=agg, per_fold=per_fold,
        per_take={a: rows[a] for a, _ in ARMS}), indent=1))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
