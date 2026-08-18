"""Deployment readiness — two properties every metric so far has been blind to.

Everything scored to date measures **fidelity to the demonstration**: RMSE,
`frac_err`, `shape_r`, arrival, creep, launch timing.  All of it answers *"how
closely does the model reproduce what the operator did?"*  The project's actual
goal is different — **produce a working fist bump with a person the model has
never met** — and two properties that bear directly on that have never been
measured on either corpus.

This is a **deployment-readiness check, not a new claim on the corpus.**  Nothing
here is an effect to be quoted; it either clears the arm for a live trial or
names what has to change first.

1. Command smoothness — is the output executable?
--------------------------------------------------
A trajectory can have excellent RMSE and still be **unusable**: a compliant arm
tracking a jittery command produces visible judder, and the whole justification
for this seam is **fluidity**, not accuracy (§32).  §69's k-NN arm is the acute
case — a neighbour average has no smoothness prior at all, and low ``k`` averages
fewer, more scattered targets.  RMSE cannot see this, exactly as it could not see
hold-phase creep (§57).

Measured against the **demonstration's own** smoothness, which is the only
meaningful reference: the operator backdrove a real arm, so the demonstrated
profile is executable by construction.  A model smoother than the demo is fine; a
model materially rougher is a deployment problem regardless of its error.

2. The covariance operating point — is the signal usable?
----------------------------------------------------------
§70 established the eq. 26 covariance as **the one property that stays
KMP-specific**: it always rises faster than the error when queried on an
unfamiliar body.  §70 also recommended *using* it at runtime.  But a signal is
only actionable if it has a **threshold with a known false-alarm rate**, and that
has never been computed.  Without it, "surface the covariance" is a slogan.

Scored as a detection problem: can a threshold on the predicted covariance
separate **off-support** queries from in-support ones, and at what cost in false
alarms?  Off-support is defined by **distance to training support**, not by
outcome, so the test is not circular.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from experiments.d1_kmp import SUB, _tgt
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close
from experiments.dataset_d2 import load_d2
from experiments.features_d2 import featurize_take, onsets, subsample_hold
from kmp_core.reactive import fit_reactive_kmp

OUT = "notes/d2/deployment_readiness.json"
SUBJECTS = ("D2_01", "D2_02", "D2_03", "D2_04", "D2_05")
KNN_K = (20, 100, 500)

FROZEN = dict(
    purpose="deployment-readiness check; not a claim about the corpus",
    smoothness=dict(
        metric="RMS jerk of the commanded EE correction over the approach window",
        reference=("the DEMONSTRATION's own jerk on the same take — the operator "
                   "backdrove a real arm, so the demo is executable by "
                   "construction"),
        flag_if="model jerk exceeds ~2x the demonstration's",
        why=("the seam is justified by FLUIDITY, not accuracy (section 32). "
             "RMSE is blind to judder, exactly as it was to hold creep")),
    covariance_operating_point=dict(
        off_support_definition=("per-frame distance to nearest training input "
                                "above the 90th percentile of the in-fold "
                                "distribution — defined by GEOMETRY, not by "
                                "outcome, so the test is not circular"),
        metric="detection rate at a threshold set for a 10% false-alarm rate",
        usable_if="detection rate materially above the 10% false-alarm rate"),
)


def jerk_rms(traj, t):
    """RMS jerk of a (3,T) trajectory. Third derivative on the capture clock."""
    if traj.shape[1] < 8:
        return float("nan")
    v = np.gradient(traj, t, axis=1)
    a = np.gradient(v, t, axis=1)
    j = np.gradient(a, t, axis=1)
    return float(np.sqrt(np.mean(np.sum(j ** 2, axis=0))))


def main() -> int:
    demos_tr, demos_ex, feats, subj = [], [], [], []
    for s in SUBJECTS:
        segs, meta = load_d2(s)
        for sg, m in zip(segs, meta):
            f = featurize_take(sg, m)
            demos_ex.append(demo16(f))
            demos_tr.append(demo16(f)[:, subsample_hold(f)[0]])
            feats.append(f)
            subj.append(s)
    subj = np.array(subj)

    jerk = {"demo": [], "kmp": []} | {f"knn k={k}": [] for k in KNN_K}
    cov_all, dsup_all = [], []

    for s in SUBJECTS:
        te = np.where(subj == s)[0]
        tr = np.where(subj != s)[0]
        tr_demos = [demos_tr[i] for i in tr]
        kmp, _ = fit_reactive_kmp(tr_demos, in_sep_close, _tgt, with_var=True,
                                  **KMP_KW)
        X = np.hstack([in_sep_close(d) for d in tr_demos]).T
        Y = np.hstack([_tgt(d) for d in tr_demos]).T
        tree = cKDTree(X)

        for i in te:
            f = feats[i]
            s_w = in_sep_close(demos_ex[i])[:, ::SUB]
            t_w = f["t_rel"][::SUB]
            j0 = onsets(f)["ca_launch_idx"] // SUB          # approach window
            sl = slice(j0, None)
            if (len(t_w) - j0) < 8:
                continue

            pv = [kmp.predict_mean_var(s_w[:, k]) for k in range(s_w.shape[1])]
            pred = np.array([p[0] for p in pv]).T
            cov = np.array([np.trace(p[1]) for p in pv])
            d1nn = tree.query(s_w.T, k=1)[0]

            jerk["demo"].append(jerk_rms(demos_ex[i][0:3, ::SUB][:, sl], t_w[sl]))
            jerk["kmp"].append(jerk_rms(pred[:, sl], t_w[sl]))
            for k in KNN_K:
                nb = tree.query(s_w.T, k=k)[1]
                pk = Y[nb].mean(axis=1).T
                jerk[f"knn k={k}"].append(jerk_rms(pk[:, sl], t_w[sl]))

            cov_all.append(cov)
            dsup_all.append(d1nn)

    cov_c = np.concatenate(cov_all)
    dsup_c = np.concatenate(dsup_all)
    off = dsup_c > np.percentile(dsup_c, 90)
    thr = np.percentile(cov_c[~off], 90)                    # 10 % false alarms
    detection = float(np.mean(cov_c[off] > thr))
    false_alarm = float(np.mean(cov_c[~off] > thr))

    jm = {k: float(np.median(v)) for k, v in jerk.items() if v}
    demo_j = jm["demo"]

    out = dict(
        test="Deployment readiness — command smoothness and covariance usability",
        frozen_before_running=FROZEN,
        smoothness=dict(
            median_rms_jerk_m_s3=jm,
            ratio_to_demo={k: (v / demo_j) for k, v in jm.items()},
            flagged=[k for k, v in jm.items()
                     if k != "demo" and v / demo_j > 2.0]),
        covariance_operating_point=dict(
            off_support_frac=float(off.mean()),
            threshold_trace=float(thr),
            detection_rate=detection,
            false_alarm_rate=false_alarm,
            lift=float(detection / max(false_alarm, 1e-9)),
            cov_median_in_support=float(np.median(cov_c[~off])),
            cov_median_off_support=float(np.median(cov_c[off])),
            usable=bool(detection > 0.30)),
        n_takes=len(jerk["demo"]),
    )
    Path(OUT).write_text(json.dumps(out, indent=1, default=float))
    print(f"wrote {OUT}\n")
    print("median RMS jerk over the approach window (m/s^3), and x demo:")
    for k, v in jm.items():
        print(f"  {k:12s} {v:10.2f}   x{v/demo_j:6.2f}"
              + ("   <-- FLAG" if k != "demo" and v / demo_j > 2.0 else ""))
    c = out["covariance_operating_point"]
    print(f"\ncovariance as an off-support detector:")
    print(f"  in-support median trace  {c['cov_median_in_support']:.3e}")
    print(f"  off-support median trace {c['cov_median_off_support']:.3e}")
    print(f"  detection {c['detection_rate']*100:.1f} % at "
          f"{c['false_alarm_rate']*100:.1f} % false alarms  "
          f"(lift x{c['lift']:.2f})   usable={c['usable']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
