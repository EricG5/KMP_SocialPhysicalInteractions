"""D1 reactive KMP — does the learned map beat a fixed schedule? (track D)

The question this answers is NOT "is RMSE low". It is the one §30.8 pre-registered:
the endpoint is expected to TIE against a geometric/scheduled policy, and the
learned component has to earn its place on **arrival synchrony and trajectory
shape**. Those are scored explicitly and separately here so the prediction can
fail.

Setup
-----
* Input  : the observed fist expressed **relative to the commit pose** (the
  separation vector), optionally plus its velocity. Rows 6:9 / derivative of the
  commit-relative export, so this is exactly the frozen model I/O spec.
* Output : the EE displacement from commit — the "correction" the KMP owns.
  Orientation is NOT modelled: on D1 the bolted prop leaves 1.5 deg of
  orientation sd at contact and 3.7 deg of rotation over the whole segment, so
  predicting the constant is already at the noise floor (§30, item 5).
* Reference: ``correspondence_gmr_reference`` — instantaneous input->output
  correspondences, no phase indexing (track-B/C lesson; there is no phase here).
* Evaluation: leave-one-TAKE-out over 60 takes. **This is within-subject
  generalization only** (n=1 subject); it says nothing about cross-user transfer,
  which needs D2.

Comparators, in increasing order of what they know
--------------------------------------------------
``hold``    park at commit (predict zero displacement) — the floor.
``const``   the training-mean displacement, ignoring the input entirely.
``sched``   a fixed time schedule: mean displacement vs normalized time in the
            take. This is the DMP-alone comparator — it reproduces the motion
            but the timing is PREDEFINED rather than driven by the partner.
``geom``    alpha * (fist - commit) with alpha fitted on the training takes: the
            "just go half way" policy, reactive but with one constant.

Run: python3 -m experiments.d1_kmp
"""

from __future__ import annotations

import json

import numpy as np

from eval import d1_folds as F
from eval import d1_metrics as M
from experiments.dataset_d1 import demos12, load_d1
from kmp_core.reactive import correspondence_gmr_reference, fit_reactive_kmp

OUT = "notes/d1/D1_1_kmp.json"
SUB = 4                      # evaluate every 4th frame (240 Hz -> 60 Hz)
LAG_S = 0.242                # measured instrumental tracking lag (§30.7)


def _sep(d):                 # (3,T) fist relative to commit
    return d[6:9]


def _tgt(d):                 # (3,T) EE displacement from commit
    return d[0:3]


def in_pos(d):
    return _sep(d)


def in_posvel(d, t=None):
    """As-published: an unnormalised per-sample delta, x50.

    Kept verbatim so §31.3's numbers stay reproducible. NOTE this is *not* the
    stall repair — despite the import below, the published model never called it
    (Tier 0.2, §34.1). ``in_posvel_repaired`` is the priced alternative.
    """
    v = np.gradient(_sep(d), axis=1)
    return np.vstack([_sep(d), v * 50.0])


def in_posvel_repaired(d, t=None):
    """Stall-repaired closing speed — priced in §34.3 and strictly better.

    Requires the per-take timestamps, which ``evaluate`` supplies by stashing
    them on the demo (rows 12:15) rather than threading a second argument
    through the input-fn signature the KMP machinery expects.
    """
    return np.vstack([_sep(d), d[12:15]])


def augment_repaired(demos, times):
    """(12,T) -> (15,T); rows 12:15 = the stall-repaired, scaled closing speed."""
    from experiments.d1_stall_pricing import V_SCALE, _repaired
    return [np.vstack([d, _repaired(_sep(d), t, (2e-3, 8e-3), 5) * V_SCALE])
            for d, t in zip(demos, times)]        # scaled to comparable units


def shift_target(d, t, lag_s=LAG_S, mode="pad"):
    """Advance the EE stream by the measured instrumental lag.

    §30.7: 242 ms of the operator lag is tempo-invariant and therefore a
    backdrive artifact, not the behavioural trigger delay. Removing it asks what
    the map looks like without the capture modality's transport delay. The
    behavioural component (the CA waiting until the hand is raised) is NOT
    touched — it is the phenomenon.

    WHAT THIS ACTUALLY DOES — declared (Tier 0.1, §36)
    ---------------------------------------------------
    The shift is applied to the TARGET rows, and training, prediction and truth
    all use the shifted stream. So the lag-corrected evaluation is internally
    consistent — it is **a different dataset, not a different scorer**. Its
    absolute millimetres are therefore NOT comparable with the uncorrected rows
    (commit-and-hold rises 34.3 -> 49.4 mm because the retimed target genuinely
    carries more displacement inside the segment). ``frac_err``, ``shape_r`` and
    the window fractions are the quantities that do compare.

    ``mode="pad"`` is the as-published behaviour and has a defect: it clamps the
    final ``k`` samples to the last EE pose, manufacturing a **242 ms constant
    plateau** at the end of every take — and the original EE moves a median
    **53.8 mm** over exactly that window. Endpoint error and synchrony are both
    measured there, so the published 29.9 -> 24.0 mm and 83 -> 70 ms improvements
    are substantially artefacts of a flattened target rather than better
    tracking.

    ``mode="truncate"`` drops the last ``k`` frames from every stream instead, so
    no synthetic plateau exists. It costs 5.3 % of each take and is the honest
    variant. Both are reported; neither is quietly preferred.
    """
    dt = float(np.median(np.diff(t)))
    k = int(round(lag_s / dt))
    if k <= 0:
        return d, t
    if mode == "truncate":
        out = d[:, :-k].copy()
        out[0:3] = d[0:3, k:]
        return out, t[:-k]
    out = d.copy()
    out[0:3, :-k] = d[0:3, k:]
    out[0:3, -k:] = d[0:3, -1:]
    return out, t


def _t90(y):
    """Index at which a displacement profile first reaches 90 % of its final size."""
    n = np.linalg.norm(y, axis=0)
    if n[-1] < 1e-9:
        return len(n) - 1
    i = np.where(n >= 0.9 * n[-1])[0]
    return int(i[0]) if i.size else len(n) - 1


def comparators(tr, te, n, idx=None):
    """The non-learned comparator set for one held-out take.

    Factored out of ``evaluate`` (2026-08-04, Tier 1.1) so the degraded-sensing
    table scores **the same** comparators rather than a second copy that can
    drift.  Behaviour is unchanged and the parity re-run in the Tier-1 plan is
    what licenses the edit: ``notes/d1/D1_1_kmp.json`` regenerates bit-identical.

    ``tr`` are the training demos, ``te`` the held-out demo, ``n`` the number of
    frames being scored, and ``idx`` the sample selection on ``te`` (default
    ``::SUB``, the published grid).  ``idx`` exists so the Tier-1.2 arrival metric
    can score on a **contact-inclusive** grid without a second copy of these
    baselines; the default path is untouched and the parity re-run confirms it.
    Everything is derived from ``tr`` and from ``te``'s **separation stream
    only** — so passing degraded demos degrades the comparators honestly, keying
    the lookup table on the degraded axis it is queried with rather than on a
    clean one.

    NONE of these may see the test take's contact time.  An earlier version
    interpolated the mean profile onto the test take's own duration, which hands
    the schedule the answer and produced an unbeatable 33 ms synchrony; that is
    oracle leakage, not a baseline.
    """
    allc = np.hstack([_tgt(d) for d in tr])
    const = np.repeat(allc.mean(axis=1)[:, None], n, axis=1)

    # DMP-alone, fair: trigger at a separation threshold learned from the
    # training takes, then run the mean displacement profile over a FIXED
    # absolute duration, also learned from training. Timing is predefined —
    # which is exactly the property under test.
    thr, dur = [], []
    for d in tr:
        nn = np.linalg.norm(_tgt(d), axis=0)
        j = np.where(nn > 0.010)[0]
        j = int(j[0]) if j.size else d.shape[1] - 1
        thr.append(np.linalg.norm(_sep(d)[:, j]))
        dur.append((d.shape[1] - j) / d.shape[1])
    thr, dur = float(np.median(thr)), float(np.median(dur))
    grid = np.linspace(0, 1, 50)
    prof = np.mean([np.array([np.interp(grid, np.linspace(0, 1, d.shape[1]),
                                        _tgt(d)[k]) for k in range(3)])
                    for d in tr], axis=0)
    sel = slice(None, None, SUB) if idx is None else idx
    sep_te = np.linalg.norm(_sep(te)[:, sel], axis=0)
    fire = np.where(sep_te <= thr)[0]
    f0 = int(fire[0]) if fire.size else n - 1
    nsteps = max(int(dur * n), 1)
    sched = np.repeat(prof[:, :1], n, axis=1)
    for k in range(3):
        ramp = np.interp(np.linspace(0, 1, nsteps), grid, prof[k])
        seg = ramp[:max(n - f0, 0)]
        sched[k, f0:f0 + len(seg)] = seg
        if f0 + len(seg) < n:
            sched[k, f0 + len(seg):] = ramp[-1]

    # distance-keyed lookup: mean displacement as a function of SEPARATION.
    # No timing knowledge at all, and the strongest non-learned baseline —
    # comparing the KMP against THIS isolates what the kernel and the
    # velocity channel add beyond a 1-D table on separation.
    xs = np.concatenate([np.linalg.norm(_sep(d), axis=0) for d in tr])
    ys = np.hstack([_tgt(d) for d in tr])
    order = np.argsort(xs)
    bins = np.linspace(xs.min(), xs.max(), 40)
    idx = np.clip(np.digitize(xs[order], bins) - 1, 0, len(bins) - 2)
    table = np.array([[ys[k, order][idx == b].mean() if (idx == b).any() else np.nan
                       for b in range(len(bins) - 1)] for k in range(3)])
    ctr = 0.5 * (bins[:-1] + bins[1:])
    good = ~np.isnan(table[0])
    dist = np.array([np.interp(sep_te, ctr[good], table[k][good]) for k in range(3)])
    return {"const": const, "sched": sched, "dist": dist}


def evaluate(demos, times, input_fn, subjects=None):
    rows = []
    for i in range(len(demos)):
        tr = [demos[j] for j in range(len(demos)) if j != i]
        te, tt = demos[i], times[i]
        kmp, info = fit_reactive_kmp(
            tr, input_fn, _tgt, n_states=8, n_ref=120, lamda=1.0, lamda2=1.0,
            ref_builder=correspondence_gmr_reference)
        s_in = input_fn(te)[:, ::SUB]
        pred = np.array([kmp.predict_mean(s_in[:, k]) for k in range(s_in.shape[1])]).T
        true = _tgt(te)[:, ::SUB]
        t = tt[::SUB]

        cmp_ = comparators(tr, te, true.shape[1])
        const, sched, dist = cmp_["const"], cmp_["sched"], cmp_["dist"]

        # Every model is scored through the SHARED windowed scorer (eval.d1_metrics),
        # so the hold/approach split is one frozen definition rather than an
        # unversioned side computation. This is what makes the approach-window
        # figures reproducible (Tier 0.1).
        per = {nm: M.score(p, true, t) for nm, p in
               (("kmp", pred), ("const", const), ("sched", sched), ("dist", dist))}
        rows.append({"take": i, "subject": subjects[i] if subjects else "D1_1",
                     **{f"{nm}::{k}": v for nm, s in per.items()
                        for k, v in s.items()}})
    return rows


def summarize(rows, title, subjects=None):
    """Canonical table. Aggregation is subject-balanced (median within subject,
    then across subjects), which is a no-op at n=1 and the correct reduction once
    D2 is multi-subject — see ``eval.d1_folds.aggregate_by_subject``."""
    subs = subjects or [r["subject"] for r in rows]
    print(f"\n{title}   (n={len(rows)} held-out takes, "
          f"{len(set(subs))} subject(s))")
    print(f"  {'model':8s} {'sync ms':>8s} {'appr mm':>8s} {'frac_err':>9s} "
          f"{'pos@c mm':>9s} {'shape r':>8s} {'all mm':>7s} {'hold mm':>8s}")
    print("  " + "-" * 70)
    agg = {}
    for nm in ("const", "sched", "dist", "kmp"):
        sub = [{k.split("::")[1]: v for k, v in r.items()
                if k.startswith(f"{nm}::")} for r in rows]
        a = F.aggregate_by_subject(sub, subs)
        agg[nm] = a
        print(f"  {nm:8s} {a['sync_ms']:8.0f} {a['rmse_approach_mm']:8.1f} "
              f"{a['frac_err_approach']:9.3f} {a['endpoint_mm']:9.1f} "
              f"{a['shape_r']:8.3f} {a['rmse_all_mm']:7.1f} "
              f"{a['rmse_hold_mm']:8.1f}")
    h = agg["kmp"]
    print(f"  {'(hold)':8s} {'--':>8s} {h['hold_approach_mm']:8.1f} "
          f"{'1.000':>9s} {'--':>9s} {'--':>8s} {h['hold_all_mm']:7.1f} "
          f"{h['hold_hold_mm']:8.1f}   <- commit-and-hold null, per window")
    print(f"  frac_hold {h['frac_hold']:.3f} — the segment is mostly pre-approach "
          f"hold; quote the approach column, not 'all mm'")
    return agg


def main() -> int:
    segs, meta = load_d1(verbose=True, apply_exclusions=True)
    demos = demos12(segs, meta)
    times = [s["t"] for s in segs]
    blocks = [m["block"] for m in meta]

    subjects = F.subjects_of(meta)
    d15 = augment_repaired(demos, times)

    out = {"lag_correction_semantics": (
        "shift_target advances the TARGET rows; training, prediction and truth "
        "all use the shifted stream, so a lag-corrected row is A DIFFERENT "
        "DATASET, not a different scorer. Absolute mm do NOT compare across the "
        "lag conditions (commit-and-hold itself moves 34.3 -> 49.4 mm); "
        "frac_err, shape_r and the window fractions do. mode='pad' additionally "
        "clamps the final 242 ms to a constant, over which the true EE moves a "
        "median 53.8 mm — endpoint and synchrony are measured inside that "
        "synthetic plateau, so mode='truncate' is the honest variant."),
        "canonical_quotable": ["sync_ms", "rmse_approach_mm",
                               "frac_err_approach", "endpoint_mm"],
        "windows": {"approach_onset_tol_m": M.APPROACH_TOL_M},
        "conditions": {}}

    # ---- uncorrected: the canonical condition ----------------------------- #
    for nm, dm, fn in (("[sep]", demos, in_pos),
                       ("[sep,vel] as-published", demos, in_posvel),
                       ("[sep,vel] stall-repaired", d15, in_posvel_repaired)):
        rows = evaluate(dm, times, fn, subjects)
        out["conditions"][nm] = {"agg": summarize(rows, f"INPUT {nm}", subjects),
                                 "per_take": rows}

    # ---- lag-corrected, BOTH modes, reported separately -------------------- #
    for mode in ("pad", "truncate"):
        sh = [shift_target(d, t, mode=mode) for d, t in zip(demos, times)]
        sd, st = [x[0] for x in sh], [x[1] for x in sh]
        rows = evaluate(sd, st, in_posvel, subjects)
        nm = f"[sep,vel] lag-corrected ({mode})"
        out["conditions"][nm] = {"agg": summarize(
            rows, f"INPUT {nm} — SEPARATE EVALUATION, absolute mm not "
                  f"comparable with the rows above", subjects),
            "per_take": rows}

    # block-E holdout: train without hesitations, test on them
    tr_idx, te_idx = F.holdout(blocks, "E")
    if te_idx:
        kmp, _ = fit_reactive_kmp([demos[i] for i in tr_idx], in_posvel, _tgt,
                                  n_states=8, n_ref=120,
                                  ref_builder=correspondence_gmr_reference)
        rows = []
        for i in te_idx:
            s_in = in_posvel(demos[i])[:, ::SUB]
            p = np.array([kmp.predict_mean(s_in[:, k])
                          for k in range(s_in.shape[1])]).T
            rows.append(M.score(p, _tgt(demos[i])[:, ::SUB], times[i][::SUB]))
        a = M.aggregate(rows)
        ref = out["conditions"]["[sep,vel] as-published"]["agg"]["kmp"]
        print(f"\nBLOCK-E HOLDOUT (trained on A,B,C,D,F — hesitations never seen)")
        print(f"  approach {a['rmse_approach_mm']:.1f} mm, frac_err "
              f"{a['frac_err_approach']:.3f}, pos@contact {a['endpoint_mm']:.1f} mm, "
              f"sync {a['sync_ms']:.0f} ms")
        print(f"  reference (pooled LOO)   approach {ref['rmse_approach_mm']:.1f} mm, "
              f"frac_err {ref['frac_err_approach']:.3f}, pos@contact "
              f"{ref['endpoint_mm']:.1f} mm, sync {ref['sync_ms']:.0f} ms")
        print("  NOT a generalization result — the EE never differentiates hold "
              "from go (§34/CURRENT FOCUS item 4); this is a PASSED NEGATIVE "
              "CONTROL showing safe extrapolation at [sep~350mm, speed~0].")
        out["blockE_holdout"] = {"agg": a, "per_take": rows,
                                 "reading": "passed negative control, not a capability"}

    with open(OUT, "w") as f:
        json.dump(out, f, indent=2, default=float)
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
