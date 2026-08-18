"""Queue item 4 — the 26 Hz / 50 ms rate ablation on D2, LOSO.

Carried forward from Tier 1.1 and **still decision-gating**.  On D1 the velocity
advantage *inverted* under degradation (−27 ms against +133 ms clean) and **the
lookup was never scored at the degraded rate at all**, so the head-to-head that
decides what the contribution IS has never been run on either corpus.

**D2 is a Vicon corpus.**  This is therefore a **simulated bound, not a
measurement** — it says what happens if the deployment tracker resembles the
simulated one, and nothing about any particular tracker.  Say so wherever the
number appears.

What the ablation is actually deciding
---------------------------------------
§55's case for the seam rests on two legs.  Placement (20.6 mm approach, 25.6 mm
at contact against `dist`'s 28.3/34.2) and **arrival** — the closing-speed
channel taking never-arrives from 70.4 % to 25.9 %, which is the thing RMSE
cannot see and the thing a 1-D lookup cannot represent at any resolution.

If the closing-speed channel collapses at deployment rate, **the arrival result
is a Vicon-only claim** and the contribution has to be argued on placement and
covariance honesty instead.  Both are real claims; only one is currently
written.

Degradation, and the rule that governs it
------------------------------------------
``d1_stall_pricing.degrade`` — zero-order hold at 26 Hz plus a 50 ms transport
delay, applied to the **separation rows only**.  The EE side is analytic FK and
is left untouched (track-B invariant: degrade the mocap channel only).

**Both input channels are re-derived from the degraded stream.**  Decimating a
clean derivative would hand the velocity channel a quality it would not have at
deployment; mixing a clean separation with a degraded derivative cost **+8.8 mm**
on track C.  So ``closing`` and ``vel3`` are recomputed from the ZOH'd, delayed
separation, and the ``dist`` lookup is keyed on the same degraded axis — which is
what makes the comparison honest rather than a handicap match.

Known confound, carried rather than discovered
-----------------------------------------------
A 50 ms input delay **partially compensates** the 240–270 ms operator lag, which
is why ``[sep]``-alone can *improve* under degradation.  Read any improvement as
a direction, not a calibrated estimate.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from eval import d1_arrival as A
from eval import d1_metrics as M
from frames.commitrel import closing_speed_d2
from experiments.d1_arrival import to_base
from experiments.d1_kmp import SUB, _tgt, comparators
from experiments.d1_stall_pricing import degrade
from experiments.d2_arrival import demo12_sc, sc_index
from experiments.d2_kmp import KMP_KW, demo16, in_sep, in_sep_close
from experiments.dataset_d2 import load_d2
from experiments.features_d2 import TAU, featurize_take, subsample_hold
from kmp_core.reactive import fit_reactive_kmp

OUT = "notes/d2/rate_ablation.json"
SUBJECTS = ("D2_01", "D2_02", "D2_03", "D2_04", "D2_05")
BASELINES = ("hold", "dist")

DEG_HZ, DEG_LAT_S = 26.0, 0.050

# ---- FROZEN BEFORE RUNNING (queue item 4 is beyond W1-W7: corpus-fatigue rule) ----
FROZEN = dict(
    rate_hz=DEG_HZ, latency_s=DEG_LAT_S,
    primary=("Does the closing-speed channel's ARRIVAL advantage survive "
             "degradation? Measured against the CLEAN arm of this same run, "
             "in the same folds, on the same takes."),
    survives_if=("the degraded gap is >= half the clean gap measured in this "
                 "run, with the sign preserved"),
    freeze_correction=(
        "The bar was first written as '>= 22.2 points, half of a 44.5-point "
        "clean gap'. That 44.5 figure (70.4 % -> 25.9 %) is the W5 "
        "WITHIN-SUBJECT number on D2_03, and section 55 quotes it inside a "
        "table headed 'unseen person'. The LOSO clean gap is 13.7 points. The "
        "verdict logic always computed the bar from the clean arm measured in "
        "THIS run, so the verdict is unaffected; the mis-quoted constant is "
        "corrected here rather than silently dropped. Parity check: this run's "
        "clean LOSO reproduces notes/d2/loso.json — [sep,closing] 50.4 % vs "
        "published per-fold ~51 %, dist 84.5 % vs ~85 %."),
    qualifies_section_55=(
        "The closing-speed arrival advantage is 44.5 points WITHIN subject and "
        "13.7 points ACROSS subjects — a ~3x shrinkage that section 55 does "
        "not state."),
    collapses_if="the degraded gap is <= 0 points (sign inverted, as on D1)",
    intermediate=("0 < gap < 22.2 points — the channel is degraded but still "
                  "measurable; report as a magnitude, NOT as pass/fail "
                  "(the bucket forced-choice error from section 58)"),
    secondary=("Does `dist` overtake the KMP at degraded rate? This is the D1 "
               "Tier 1.1 question that was never run."),
    never_arrives_validity=("PAIRED comparison only. Clean vs degraded is "
                            "scored on the SAME takes in the SAME folds, which "
                            "is the valid use. Cross-test-set reads are not."),
    scope="SIMULATED BOUND on a Vicon corpus, not a measurement of any tracker",
)

ARMS = {"kmp [sep]": in_sep, "kmp [sep,closing]": in_sep_close}


def degrade16(d: np.ndarray, t: np.ndarray) -> np.ndarray:
    """Degrade the separation rows of a (16,T) demo and **re-derive** both
    velocity channels from the degraded stream.

    ``degrade`` touches rows 6:9 only; rows 12:15 (τ·velocity vector) and row 15
    (τ·closing speed) are stale afterwards and must be recomputed, not carried
    over.  Carrying them is precisely the "decimate a clean derivative" error.
    """
    out = degrade(d, t, hz=DEG_HZ, lat=DEG_LAT_S)
    sep = out[6:9]
    # The contact-inclusive grid FORCES the contact frame in, which can duplicate
    # the final timestamp. `demo16` handles that by padding the last derivative
    # column rather than differentiating across a zero dt; mirror it exactly, so
    # the two conditions differ only in the stream.
    pad = len(t) > 1 and t[-1] == t[-2]
    tt, ss = (t[:-1], sep[:, :-1]) if pad else (t, sep)
    v3 = np.gradient(ss, tt, axis=1) * TAU
    cs = closing_speed_d2(ss, tt) * TAU
    if pad:
        v3 = np.hstack([v3, v3[:, -1:]])
        cs = np.hstack([cs, cs[-1:]])
    out[12:15] = v3
    # Re-derived through the SAME function the clean arm uses, so the only
    # difference between the two conditions is the stream, never the estimator.
    out[15] = cs
    return out


def run() -> dict:
    demos_tr, demos_ex, demos_sc, feats, meta_all, segs_sc, subj = \
        [], [], [], [], [], [], []
    r_bars = {}
    for s in SUBJECTS:
        segs, meta = load_d2(s)
        f = [featurize_take(sg, m) for sg, m in zip(segs, meta)]
        r_bars[s] = A.calibrate_contact_surface(meta)["_r_bar"]
        for k, (sg, m) in enumerate(zip(segs, meta)):
            demos_ex.append(demo16(f[k]))
            demos_tr.append(demo16(f[k])[:, subsample_hold(f[k])[0]])
            demos_sc.append(demo16(f[k], m, contact_inclusive=True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k])
            meta_all.append(m)
            subj.append(s)
    subj = np.array(subj)
    n = len(demos_ex)
    r_bar_pooled = np.mean([r_bars[s] for s in SUBJECTS], axis=0)

    # ---- degraded copies, built once ----
    t_ex = [f["t_native"] for f in feats]
    t_sc = [np.asarray(sc["t"], float) for sc in segs_sc]
    deg_ex = [degrade16(d, t) for d, t in zip(demos_ex, t_ex)]
    deg_sc = [degrade16(d, t) for d, t in zip(demos_sc, t_sc)]
    deg_tr = [d[:, subsample_hold(f)[0]] for d, f in zip(deg_ex, feats)]

    conds = {"clean 240 Hz": (demos_tr, demos_ex, demos_sc),
             f"degraded {DEG_HZ:.0f} Hz / {DEG_LAT_S*1e3:.0f} ms":
                 (deg_tr, deg_ex, deg_sc)}

    results = {}
    for cname, (d_tr, d_ex, d_sc) in conds.items():
        rows_m = {k: [] for k in list(ARMS) + list(BASELINES)}
        rows_a = {k: [] for k in list(ARMS) + list(BASELINES)}
        per_fold = {}

        for s in SUBJECTS:
            te_idx = np.where(subj == s)[0]
            tr_idx = np.where(subj != s)[0]
            tr_demos = [d_tr[i] for i in tr_idx]
            fold_a = {k: [] for k in list(ARMS) + list(BASELINES)}

            fits = {name: fit_reactive_kmp(tr_demos, fn, _tgt, **KMP_KW)[0]
                    for name, fn in ARMS.items()}

            for i in te_idx:
                true = d_ex[i][0:3, ::SUB]
                t_w = feats[i]["t_rel"][::SUB]
                cmp_w = comparators(tr_demos, d_ex[i], true.shape[1])
                cmp_w["hold"] = np.zeros_like(true)

                sc = segs_sc[i]
                idx = sc_index(len(sc["t"]))
                t_pred = t_sc[i][idx]
                p0, R_base = feats[i]["p0"], feats[i]["R_base"]
                cmp_a = comparators(tr_demos, d_sc[i], len(idx), idx=idx)
                cmp_a["hold"] = np.zeros((3, len(idx)))

                for b in BASELINES:
                    rows_m[b].append(M.score(cmp_w[b], true, t_w))
                    r = A.score_arrival(to_base(cmp_a[b], p0, R_base), t_pred,
                                        sc, meta_all[i], r_bar_pooled)
                    rows_a[b].append(r)
                    fold_a[b].append(r)

                for name, fn in ARMS.items():
                    kmp = fits[name]
                    s_w = fn(d_ex[i])[:, ::SUB]
                    pred = np.array([kmp.predict_mean(s_w[:, k])
                                     for k in range(s_w.shape[1])]).T
                    rows_m[name].append(M.score(pred, true, t_w))

                    s_a = fn(d_sc[i])[:, idx]
                    pa = np.array([kmp.predict_mean(s_a[:, k])
                                   for k in range(s_a.shape[1])]).T
                    r = A.score_arrival(to_base(pa, p0, R_base), t_pred, sc,
                                        meta_all[i], r_bar_pooled)
                    rows_a[name].append(r)
                    fold_a[name].append(r)

            per_fold[s] = {k: A.aggregate_arrival(v)["never_arrives_rate"]
                           for k, v in fold_a.items()}

        results[cname] = dict(
            windowed={k: M.aggregate(v) for k, v in rows_m.items()},
            arrival={k: A.aggregate_arrival(v) for k, v in rows_a.items()},
            never_arrives_per_fold=per_fold)

    # ---- the frozen verdict ----
    cn, dn = list(conds)
    def na(c, k):
        return results[c]["arrival"][k]["never_arrives_rate"] * 100.0
    gap_clean = na(cn, "kmp [sep]") - na(cn, "kmp [sep,closing]")
    gap_deg = na(dn, "kmp [sep]") - na(dn, "kmp [sep,closing]")
    if gap_deg >= 0.5 * gap_clean:
        verdict = "SURVIVES"
    elif gap_deg <= 0:
        verdict = "COLLAPSES"
    else:
        verdict = "DEGRADED BUT MEASURABLE"

    return dict(
        test="Queue item 4 — 26 Hz / 50 ms rate ablation on D2, LOSO",
        frozen_before_running=FROZEN,
        n_takes=n, n_folds=len(SUBJECTS),
        results=results,
        verdict=dict(
            closing_speed_arrival_gap_clean_pts=float(gap_clean),
            closing_speed_arrival_gap_degraded_pts=float(gap_deg),
            survives_bar_pts=float(0.5 * gap_clean),
            verdict=verdict,
            dist_overtakes_kmp=bool(
                results[dn]["arrival"]["dist"]["never_arrives_rate"]
                < results[dn]["arrival"]["kmp [sep,closing]"]["never_arrives_rate"]),
            scope=FROZEN["scope"]),
    )


def main() -> int:
    out = run()
    Path(OUT).write_text(json.dumps(out, indent=1))
    print(f"wrote {OUT}")
    for cname, r in out["results"].items():
        print(f"\n{cname}")
        print(f"  {'arm':22s} {'approach':>9} {'pos@contact':>12} {'never-arr':>10}")
        for k in r["arrival"]:
            w = r["windowed"][k]
            print(f"  {k:22s} {w['rmse_approach_mm']:9.1f} "
                  f"{w['endpoint_mm']:12.1f} "
                  f"{r['arrival'][k]['never_arrives_rate']*100:9.1f}%")
    v = out["verdict"]
    print(f"\nclosing-speed arrival gap: clean {v['closing_speed_arrival_gap_clean_pts']:.1f} pts"
          f" -> degraded {v['closing_speed_arrival_gap_degraded_pts']:.1f} pts")
    print(f"VERDICT: {v['verdict']}   (bar {v['survives_bar_pts']:.1f} pts)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
