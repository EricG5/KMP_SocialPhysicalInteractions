"""Tier 0.2 — price the stall repair on the D1 velocity channel.  ⚠ DECISION GATE

Plan: ``notes/TIER0_D1_PLAN.md`` §0.2.  Sibling of ``experiments.d1_kmp``;
**nothing existing is modified**, so every prior number stays reproducible.

Why this is the highest-stakes item
------------------------------------
The 83 ms arrival synchrony is the KMP's *only* defensible margin over the
unlearned distance-keyed lookup (`dist` reaches 15.3 mm and shape r 0.965 with
no learning at all, §31.3).  Synchrony comes entirely from the velocity channel.
On this corpus **every one of the 60 takes stalls**: max intra-take ``dt`` is
84.5 ms (~10 % of a 0.88 s approach), 0.512 % of frames exceed 20 ms, and 34/60
takes give naive derivatives above a physically impossible 5 m/s (max 235 m/s).
Labelled fraction 1.0 is not dropout-free.

D1 also sits in exactly the condition the standing sensing rule forbids —
*derive separation and closing speed from the same stream* — because separation
survives a stall and its derivative does not.  So the sensing ablation is LIVE,
not retired, and the 83 ms is the number most exposed to it.

A correction to the plan, found while building this
----------------------------------------------------
``d1_kmp`` **imports** ``stall_aware_velocity`` and never calls it: its
``in_posvel`` uses ``np.gradient(sep, axis=1) * 50``, an unnormalised *per-sample
delta*.  So the published 83 ms was produced with the UNREPAIRED derivative.
(The "repair is mandatory" rule in the record is about the §30.7 *lag estimate*,
which it did fix — not about this model.)  That inverts the question from "does
the repair prop up the number" to "is the number an artefact of an unrepaired
channel, and does it survive repair" — a sharper test, and the arms below span
both directions.

``TAU`` is also *not* a repair parameter — it is the input scale in
``input_ablation_posvel``.  The repair's real settings are the dt-acceptance
window ``DT_GOOD`` and the smoothing width, and those are what is swept here.
Velocity scale is held FIXED at ``V_SCALE`` across every arm so the sweep
isolates the estimator; scale sensitivity is a separate, secondary axis.

Arms
----
(a) estimator sweep, full corpus:
    ``[sep]``            no velocity at all — the control the gate is defined against
    ``asrun``            per-sample delta x50, exactly as ``d1_kmp`` runs it
    ``naive``            dt-normalised m/s, no repair — the honest unrepaired derivative
    ``repair-strict``    DT_GOOD = (3, 6) ms
    ``repair-default``   DT_GOOD = (2, 8) ms, boxcar 5 — the track-C setting
    ``repair-loose``     DT_GOOD = (1, 20) ms
    ``repair-nosmooth``  DT_GOOD = (2, 8) ms, boxcar 1
    ``repair-smooth11``  DT_GOOD = (2, 8) ms, boxcar 11
(b) mild-stall subset: cleanest tertile by max intra-take dt, repaired vs naive
    vs ``[sep]`` WITHIN it.  The only condition where the naive derivative is
    admissible, so the cleanest read on whether the repair *creates* the signal.
(c) 26 Hz / 50 ms degraded bound, honest simulation: separation AND velocity are
    both re-derived from the degraded stream (never by decimating a clean
    derivative).  A documented bound only — D1's operating point is 240 Hz Vicon.

FROZEN THRESHOLDS — written into the JSON before any fitting
-------------------------------------------------------------
G1 (THE GATE)  The ``[sep]`` -> ``[sep,vel]`` synchrony gain must remain
    >= ``GATE_MIN_GAIN_MS`` (60 ms, half the published 199 -> 83 = 116 ms gain)
    for every repair setting in (a) and in the mild-stall subset (b), with the
    ``[sep]`` control held at the SAME sensing condition as the velocity arm.
G2  Degradation across (c) is reported as a magnitude, not a pass/fail.

If G1 fails: the KMP's unique justification narrows to the **endpoint**, since
``dist`` already reaches 15.3 mm and shape 0.965 unlearned.  State the smaller
claim; do not defend the larger one.  §32.2 item 3 and the ARCHITECTURE UPDATE's
velocity paragraph get corrected in the outbound record.

Scope: n = 1 subject, leave-one-TAKE-out, within-subject generalisation only.
Every number carries the 1.378 mm registration term and the 242 ms instrumental
lag (no lag correction is applied here — that ambiguity is Tier 0.1's business,
and synchrony/approach metrics do not depend on its resolution).

Run: python3 -m experiments.d1_stall_pricing
Outputs: console + notes/d1/D1_1_stall_pricing.json
"""

from __future__ import annotations

import json

import numpy as np

from eval import d1_metrics as M
from experiments.dataset_d1 import demos12, load_d1
from experiments.fistbump_qc import boxcar
from experiments.input_ablation_posvel import stall_aware_velocity
from kmp_core.reactive import correspondence_gmr_reference, fit_reactive_kmp

OUT = "notes/d1/D1_1_stall_pricing.json"
SUB = 4                     # evaluate every 4th frame (240 Hz -> 60 Hz)
V_SCALE = 50.0 / 240.0      # 0.2083 s — reproduces the as-run magnitude at
                            # uniform dt, held fixed across every arm
DEG_HZ, DEG_LAT_S = 26.0, 0.050    # (c) deployment-tracker bound

GATE_MIN_GAIN_MS = 60.0     # G1
MILD_TERTILE = 1.0 / 3.0


# --------------------------------------------------------------------------- #
# velocity estimators                                                          #
# --------------------------------------------------------------------------- #
def _repaired(p, t, dt_good, box):
    """Parameterised re-implementation of ``stall_aware_velocity``.

    Reduces EXACTLY to the original at ``dt_good=(2e-3, 8e-3), box=5`` — asserted
    in :func:`_verify_repair_parity` before anything is fitted.  Written here
    rather than by editing ``input_ablation_posvel`` so every track-C number that
    depends on that module stays reproducible.
    """
    T = p.shape[1]
    if T < 3:
        return np.zeros_like(p)
    v = np.empty_like(p)
    v[:, 1:-1] = (p[:, 2:] - p[:, :-2]) / (t[2:] - t[:-2])
    v[:, 0], v[:, -1] = v[:, 1], v[:, -2]
    dt = np.diff(t)
    bad_dt = (dt < dt_good[0]) | (dt > dt_good[1])
    bad = np.zeros(T, dtype=bool)
    bad[:-1] |= bad_dt
    bad[1:] |= bad_dt
    bad = np.convolve(bad, np.ones(3), mode="same") > 0
    idx = np.arange(T)
    if not bad.all():
        for k in range(3):
            v[k] = np.interp(idx, idx[~bad], v[k][~bad])
    if box > 1:
        v = np.vstack([boxcar(v[k], box) for k in range(3)])
    return v


def _verify_repair_parity(demos, times):
    for d, t in zip(demos[:5], times[:5]):
        a = _repaired(d[6:9], t, (2e-3, 8e-3), 5)
        b = stall_aware_velocity(d[6:9], t)
        assert np.allclose(a, b, atol=1e-12), "repair re-implementation diverged"


def v_asrun(d, t):
    """Exactly ``d1_kmp.in_posvel``: unnormalised per-sample delta, x50."""
    return np.gradient(d[6:9], axis=1) * 50.0


def v_naive(d, t):
    return np.gradient(d[6:9], t, axis=1) * V_SCALE


def make_v_repair(dt_good, box):
    def v(d, t):
        return _repaired(d[6:9], t, dt_good, box) * V_SCALE
    return v


# name -> velocity estimator, or None for the no-velocity control
ESTIMATORS = {
    "[sep] (no velocity)": None,
    "asrun (per-sample d, x50)": v_asrun,
    "naive (m/s, unrepaired)": v_naive,
    "repair-strict (3,6)ms": make_v_repair((3e-3, 6e-3), 5),
    "repair-default (2,8)ms": make_v_repair((2e-3, 8e-3), 5),
    "repair-loose (1,20)ms": make_v_repair((1e-3, 20e-3), 5),
    "repair-nosmooth box1": make_v_repair((2e-3, 8e-3), 1),
    "repair-smooth11 box11": make_v_repair((2e-3, 8e-3), 11),
}


def augment(demos, times, vfn):
    """(12,T) -> (15,T); rows 12:15 = the estimator's velocity, or zeros.

    Same pattern as ``input_ablation_posvel.augment``: rows 0:12 untouched, so
    the target fn and every scorer keep working on the augmented arrays.  The
    input fn then just slices rows, which is what ``fit_reactive_kmp`` needs (it
    calls ``.shape[1]`` on each demo, so the demos must stay plain arrays).
    """
    return [np.vstack([d, np.zeros((3, d.shape[1])) if vfn is None else vfn(d, t)])
            for d, t in zip(demos, times)]


def in_sep(d):
    return d[6:9]


def in_sepvel(d):
    return np.vstack([d[6:9], d[12:15]])


# --------------------------------------------------------------------------- #
# (c) honest sensing degradation                                               #
# --------------------------------------------------------------------------- #
def degrade(d, t, hz=DEG_HZ, lat=DEG_LAT_S):
    """Zero-order-hold resample of the observed-fist channel + transport delay.

    Applied to the commit-relative separation rows directly, which is exactly
    equivalent to degrading the base-frame fist stream: the commit frame is a
    STATIC rigid transform per take, and ZOH sampling and a pure delay both
    commute with a static rigid transform.  The EE side is analytic FK and is
    left untouched (track-B invariant: smooth/degrade the mocap channel only).
    """
    out = d.copy()
    grid = np.arange(t[0], t[-1], 1.0 / hz)
    src = np.clip(np.searchsorted(grid, t - lat, side="right") - 1, 0, len(grid) - 1)
    held = np.clip(np.searchsorted(t, grid, side="right") - 1, 0, len(t) - 1)
    out[6:9] = d[6:9][:, held][:, src]
    return out


# --------------------------------------------------------------------------- #
# evaluation                                                                   #
# --------------------------------------------------------------------------- #
def _tgt(d):
    return d[0:3]


def evaluate(demos, times, vfn, idxs=None):
    """Leave-one-take-out over ``idxs`` (default: all takes).

    Hyperparameters are held identical to ``d1_kmp.evaluate`` — n_states=8,
    n_ref=120, lamda=lamda2=1.0, ``correspondence_gmr_reference`` — so the only
    thing varying across arms is the velocity estimator.
    """
    idxs = list(range(len(demos))) if idxs is None else list(idxs)
    d15 = augment(demos, times, vfn)
    inp = in_sep if vfn is None else in_sepvel
    rows = []
    for i in idxs:
        tr = [d15[j] for j in idxs if j != i]
        kmp, _ = fit_reactive_kmp(
            tr, inp, _tgt, n_states=8, n_ref=120, lamda=1.0, lamda2=1.0,
            ref_builder=correspondence_gmr_reference)
        s_in = inp(d15[i])[:, ::SUB]
        pred = np.array([kmp.predict_mean(s_in[:, k])
                         for k in range(s_in.shape[1])]).T
        rows.append(M.score(pred, _tgt(demos[i])[:, ::SUB], times[i][::SUB]))
    return rows


def stall_stats(times, demos):
    mx, frac, nv = [], [], []
    for t, d in zip(times, demos):
        dt = np.diff(t)
        mx.append(float(dt.max() * 1e3))
        frac.append(float((dt > 0.020).mean()))
        v = np.gradient(d[6:9], t, axis=1)
        nv.append(float(np.linalg.norm(v, axis=0).max()))
    mx, nv = np.array(mx), np.array(nv)
    return dict(
        max_dt_ms_over_takes=float(mx.max()),
        median_max_dt_ms=float(np.median(mx)),
        takes_with_stall=int((mx > 20).sum()), n_takes=len(mx),
        frac_frames_over_20ms=float(np.mean(frac)),
        takes_naive_over_5mps=int((nv > 5).sum()),
        max_naive_speed_mps=float(nv.max()),
        per_take_max_dt_ms=mx.tolist())


def main() -> int:
    segs, meta = load_d1(verbose=True, apply_exclusions=True)
    demos = demos12(segs, meta)
    times = [s["t"] for s in segs]
    _verify_repair_parity(demos, times)

    out = {
        "scope": ("n=1 subject, leave-one-take-out, within-subject only. "
                  "No lag correction applied (Tier 0.1). Every number carries "
                  "the 1.378 mm registration term and the 242 ms instrumental lag."),
        "frozen": {
            "G1_gate_min_sync_gain_ms": GATE_MIN_GAIN_MS,
            "G1_rule": ("[sep]->[sep,vel] synchrony gain >= 60 ms for every "
                        "repair setting in (a) and in the mild-stall subset (b), "
                        "control held at the same sensing condition"),
            "G2_rule": "degraded condition (c) reported as a magnitude, not pass/fail",
            "primary_metric": "arrival synchrony (median over held-out takes)",
            "secondary": ["rmse_approach_mm", "frac_err_approach", "endpoint_mm"],
            "approach_onset_tol_m": M.APPROACH_TOL_M,
            "v_scale_s": V_SCALE,
            "degraded_hz": DEG_HZ, "degraded_latency_s": DEG_LAT_S,
            "mild_subset": "cleanest tertile by max intra-take dt",
        },
        "stall_stats": stall_stats(times, demos),
    }
    ss = out["stall_stats"]
    print(f"\nSTALL STATS  max dt {ss['max_dt_ms_over_takes']:.1f} ms, "
          f"{ss['takes_with_stall']}/{ss['n_takes']} takes stall, "
          f"{ss['frac_frames_over_20ms'] * 100:.3f} % frames > 20 ms, "
          f"{ss['takes_naive_over_5mps']}/{ss['n_takes']} takes naive |v| > 5 m/s "
          f"(max {ss['max_naive_speed_mps']:.0f})")

    # ---- (a) estimator sweep, full corpus --------------------------------- #
    print(f"\n(a) ESTIMATOR SWEEP — full corpus, n=60 held-out takes")
    print(M.header())
    out["a_full"] = {}
    for name, est in ESTIMATORS.items():
        agg = M.aggregate(evaluate(demos, times, est))
        out["a_full"][name] = agg
        print(M.fmt(name, agg))
    base = out["a_full"]["[sep] (no velocity)"]["sync_ms"]
    out["a_gain_ms"] = {k: base - v["sync_ms"] for k, v in out["a_full"].items()}
    print(f"\n  synchrony GAIN vs [sep] ({base:.0f} ms), gate = {GATE_MIN_GAIN_MS:.0f} ms")
    for k, g in out["a_gain_ms"].items():
        if k.startswith("[sep]"):
            continue
        print(f"    {k:26s} {g:+7.0f} ms   {'PASS' if g >= GATE_MIN_GAIN_MS else 'FAIL'}")

    # ---- (b) mild-stall subset -------------------------------------------- #
    mx = np.array(out["stall_stats"]["per_take_max_dt_ms"])
    keep = list(np.argsort(mx)[:int(len(mx) * MILD_TERTILE)])
    print(f"\n(b) MILD-STALL SUBSET — cleanest tertile, n={len(keep)} takes "
          f"(max dt {mx[keep].min():.1f}-{mx[keep].max():.1f} ms vs "
          f"{mx.max():.1f} ms worst)")
    print(M.header())
    out["b_mild"] = {"n_takes": len(keep),
                     "max_dt_range_ms": [float(mx[keep].min()), float(mx[keep].max())]}
    for name in ("[sep] (no velocity)", "naive (m/s, unrepaired)",
                 "repair-default (2,8)ms", "asrun (per-sample d, x50)"):
        agg = M.aggregate(evaluate(demos, times, ESTIMATORS[name], idxs=keep))
        out["b_mild"][name] = agg
        print(M.fmt(name, agg))
    mb = out["b_mild"]["[sep] (no velocity)"]["sync_ms"]
    out["b_gain_ms"] = {k: mb - out["b_mild"][k]["sync_ms"]
                        for k in out["b_mild"]
                        if isinstance(out["b_mild"][k], dict) and not k.startswith("[sep]")}
    print(f"\n  synchrony GAIN vs [sep] ({mb:.0f} ms) on the mild subset")
    for k, g in out["b_gain_ms"].items():
        print(f"    {k:26s} {g:+7.0f} ms   {'PASS' if g >= GATE_MIN_GAIN_MS else 'FAIL'}")

    # ---- (c) degraded sensing bound --------------------------------------- #
    print(f"\n(c) DEGRADED BOUND — {DEG_HZ:.0f} Hz + {DEG_LAT_S * 1e3:.0f} ms, "
          f"BOTH channels from the degraded stream (documented bound, not D1)")
    print(M.header())
    dg = [degrade(d, t) for d, t in zip(demos, times)]
    out["c_degraded"] = {}
    for name in ("[sep] (no velocity)", "repair-default (2,8)ms"):
        agg = M.aggregate(evaluate(dg, times, ESTIMATORS[name]))
        out["c_degraded"][name] = agg
        print(M.fmt(name, agg))
    cb = out["c_degraded"]["[sep] (no velocity)"]["sync_ms"]
    cg = cb - out["c_degraded"]["repair-default (2,8)ms"]["sync_ms"]
    out["c_gain_ms"] = float(cg)
    print(f"\n  synchrony gain under degradation: {cg:+.0f} ms "
          f"(clean reference {out['a_gain_ms']['repair-default (2,8)ms']:+.0f} ms)")

    with open(OUT, "w") as f:
        json.dump(out, f, indent=2, default=float)
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
