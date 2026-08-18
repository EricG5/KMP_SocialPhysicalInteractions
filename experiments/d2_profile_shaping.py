"""Does the model reproduce the SPEED PROFILE, or just the endpoint?

Every metric in the record is position-based — RMSE, `frac_err`, pos@contact,
arrival.  The three that touch time are **launch timing** (when motion starts),
**`shape_r`** (path shape, ~0.94–0.97 for *everything* including `dist`, so it
discriminates nothing), and **jerk** (roughness, not correctness).  **Nobody has
checked whether the predicted EE accelerates and decelerates in the right
places.**  A model that ramps linearly to the correct endpoint and one that
reproduces the demonstrated profile score nearly identically on every existing
number.

This characterises the output profile.  It is a **model-behaviour
characterisation, not a new effect mined from the corpus**, and it deliberately
stops short of any claim that better profile timing *feels* better — that needs
the live trial.

The null hierarchy is the whole design
---------------------------------------
Getting this wrong makes the answer meaningless, so the nulls are ordered by how
much profile they already contain:

* ``ramp`` — constant speed from commit to the demonstrated endpoint over the
  demonstrated approach duration.  **Oracle-leaked by construction** (it is given
  both the endpoint and the timing), and declared as such.  It contains **zero**
  profile.  It is the weakest null and the easiest to beat.
* ``fist_mirror`` — the *human's own* speed profile, scaled to the demonstrated
  EE peak.  **Also oracle-scaled**, declared.  This is "the robot simply mirrors
  the person's dynamics".
* ``dist`` — the 1-D lookup.  **This is the sharp null.**  Because it is a
  function of separation, its speed is ``d(table)/d(sep) × d(sep)/dt`` — so it
  **inherits a profile from the human's approach automatically**, without
  learning anything about timing.  The demonstrated EE profile is itself partly
  *caused* by the human's (the operator was tracking the fist), so a high
  correlation here is **expected**, and the real question is whether the KMP adds
  shaping *beyond* what falls out of a spatial map.
* ``knn k=100`` — the §69 competitor.

**Beating `ramp` proves almost nothing.  Beating `dist` is the result.**

Raw and smoothed, to separate two different failures
-----------------------------------------------------
§71 measured the k-NN at 3–14× the demonstration's jerk.  A noisy profile and a
*wrong* profile both depress correlation, and they mean opposite things: the
first is fixable with a filter, the second is not.  So every metric is computed
**twice** — on the raw derivative and on a lightly smoothed one — and the gap
between them is itself the diagnostic.

No smoothing is applied to the demonstration in either arm; it is the reference.

Two guards, both added after a first run produced a wrong answer
-----------------------------------------------------------------
The first run reported ``ramp`` with the **highest** speed correlation of every
arm (0.354 raw / 0.539 smoothed) — which is impossible, since it is constant by
construction.  Diagnosis: ``np.gradient`` at the launch step produced **one**
artifactual frame at the window boundary (``v[0]`` exactly half the constant, and
``std = 0.000000`` over every subsequent frame), and that single frame carried the
entire correlation.

1. **``EDGE`` frames are trimmed from the start of the window for every arm
   uniformly**, so no arm is advantaged by a differentiation artifact.
2. **Near-constant predictions are reported as DEGENERATE, not as a number.**  A
   profile with no variance has an undefined correlation; emitting a value there
   is how the artifact became a headline.  This is the standing pattern — *a
   number that looks like a result until its null is drawn from the right place*.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.spatial import cKDTree

from experiments.d1_kmp import SUB, _sep, _tgt, comparators
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close
from experiments.dataset_d2 import load_d2
from experiments.features_d2 import featurize_take, onsets, subsample_hold
from kmp_core.reactive import fit_reactive_kmp

OUT = "notes/d2/profile_shaping.json"
SUBJECTS = ("D2_01", "D2_02", "D2_03", "D2_04", "D2_05")
KNN_K = 100
SMOOTH_N = 5                       # ~83 ms at the 60 Hz scoring grid
EDGE = 2                           # frames trimmed at the window start
FLAT_CV = 1e-3                     # below this CV a profile is constant

FROZEN = dict(
    purpose=("characterise the OUTPUT speed profile; not a claim that better "
             "profile timing feels better — that needs the live trial"),
    primary="Pearson r between predicted and demonstrated EE speed, approach window",
    secondary=["peak-speed timing error (ms)",
               "terminal deceleration ratio v_contact / v_peak",
               "peak-speed magnitude ratio"],
    nulls=dict(
        ramp="constant speed to the demonstrated endpoint — ORACLE-LEAKED, zero profile",
        fist_mirror="the human's own speed profile, ORACLE-scaled to the demo peak",
        dist="THE SHARP NULL — inherits a profile from the human via d(sep)/dt",
        knn="the section 69 competitor"),
    reading_rule=("beating `ramp` proves almost nothing; beating `dist` is the "
                  "result, because `dist` already inherits the human's profile "
                  "without learning any timing"),
    smoothing=dict(n=SMOOTH_N,
                   why=("a NOISY profile and a WRONG profile both depress "
                        "correlation and mean opposite things; the raw-vs-"
                        "smoothed gap separates them"),
                   demo="never smoothed — it is the reference"),
    caveat=("the demonstrated EE profile is partly CAUSED by the human's, since "
            "the operator was tracking the fist; correlation with the fist is "
            "therefore expected and is why `fist_mirror` is carried"),
    guards=dict(
        edge_frames_trimmed=2,
        why=("a first run reported `ramp` with the HIGHEST correlation, driven "
             "entirely by ONE np.gradient artifact at the launch step (std was "
             "0.000000 over every later frame). Boundary frames are now trimmed "
             "uniformly for every arm."),
        degenerate_rule=("a prediction whose speed CV is below 1e-3 is constant; "
                         "its correlation is UNDEFINED and is reported as "
                         "degenerate rather than as a number")),
)


def speed(traj, t):
    return np.linalg.norm(np.gradient(traj, t, axis=1), axis=0)


def profile_metrics(v_pred, v_true, t):
    """Profile agreement on one take's approach window.

    Returns ``degenerate=True`` when the prediction has no speed variation: a
    constant profile has an UNDEFINED correlation, and emitting a number there is
    what made the first run's `ramp` row look like a result.
    """
    if len(t) < 6 or v_true.max() <= 0:
        return None
    sd_p, sd_t = v_pred.std(), v_true.std()
    cv = sd_p / max(abs(v_pred.mean()), 1e-12)
    if cv < FLAT_CV or sd_t <= 1e-12:
        return dict(degenerate=True, speed_r=float("nan"),
                    peak_dt_ms=float("nan"), peak_ratio=float("nan"),
                    decel_ratio_pred=float(v_pred[-1] / max(v_pred.max(), 1e-12)),
                    decel_ratio_true=float(v_true[-1] / max(v_true.max(), 1e-12)),
                    norm_rmse=float(np.sqrt(np.mean(
                        (v_pred / max(v_true.max(), 1e-12)
                         - v_true / v_true.max()) ** 2))),
                    dur_s=float(t[-1] - t[0]))
    r = float(np.corrcoef(v_pred, v_true)[0, 1])
    ip, it = int(np.argmax(v_pred)), int(np.argmax(v_true))
    dur = t[-1] - t[0]
    return dict(
        degenerate=False,
        speed_r=r,
        peak_dt_ms=float((t[ip] - t[it]) * 1e3),
        peak_ratio=float(v_pred.max() / v_true.max()),
        # terminal deceleration: 1.0 = still at peak speed on contact (a ramp);
        # low = decelerating into the meet, which is what shaping looks like
        decel_ratio_pred=float(v_pred[-1] / max(v_pred.max(), 1e-12)),
        decel_ratio_true=float(v_true[-1] / max(v_true.max(), 1e-12)),
        norm_rmse=float(np.sqrt(np.mean((v_pred / max(v_true.max(), 1e-12)
                                         - v_true / v_true.max()) ** 2)),),
        dur_s=float(dur))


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

    arms = ["kmp [sep,closing]", f"knn k={KNN_K}", "dist", "fist_mirror", "ramp"]
    acc = {a: {"raw": [], "smooth": []} for a in arms}
    demo_decel = []

    for s in SUBJECTS:
        te = np.where(subj == s)[0]
        tr = np.where(subj != s)[0]
        tr_demos = [demos_tr[i] for i in tr]
        kmp, _ = fit_reactive_kmp(tr_demos, in_sep_close, _tgt, **KMP_KW)
        X = np.hstack([in_sep_close(d) for d in tr_demos]).T
        Y = np.hstack([_tgt(d) for d in tr_demos]).T
        tree = cKDTree(X)

        for i in te:
            f = feats[i]
            d = demos_ex[i]
            t_w = f["t_rel"][::SUB]
            j0 = onsets(f)["ca_launch_idx"] // SUB
            if (len(t_w) - j0) < 6:
                continue
            # EDGE frames trimmed uniformly for every arm: np.gradient produces
            # an artifact at the launch step, and it is large enough to carry a
            # whole correlation on a constant profile.
            sl = slice(j0 + EDGE, None)
            t = t_w[sl]
            true = _tgt(d)[:, ::SUB]
            v_true = speed(true, t_w)[sl]

            s_w = in_sep_close(d)[:, ::SUB]
            preds = {}
            preds["kmp [sep,closing]"] = np.array(
                [kmp.predict_mean(s_w[:, k]) for k in range(s_w.shape[1])]).T
            nb = tree.query(s_w.T, k=KNN_K)[1]
            preds[f"knn k={KNN_K}"] = Y[nb].mean(axis=1).T
            preds["dist"] = comparators(tr_demos, d, true.shape[1])["dist"]

            # --- oracle nulls, declared ---
            # ramp: constant speed to the demonstrated endpoint over the
            # demonstrated approach duration. Given both; contains no profile.
            # Built from the TRUE launch j0, not from the trimmed window start,
            # so its step discontinuity falls OUTSIDE the analysis window. Built
            # inside it (the first attempt) the artifact simply moved with the
            # trim and the ramp kept its spurious correlation.
            end = true[:, -1]
            ramp = np.zeros_like(true)
            ramp[:, j0:] = np.outer(end, np.linspace(0, 1, len(t_w) - j0))
            preds["ramp"] = ramp
            # fist_mirror: the human's own speed profile, scaled to the demo peak
            v_fist = speed(_sep(d)[:, ::SUB], t_w)[sl]
            preds["fist_mirror"] = None       # handled below on the speed axis

            for a in arms:
                if a == "fist_mirror":
                    vp = v_fist * (v_true.max() / max(v_fist.max(), 1e-12))
                else:
                    vp = speed(preds[a], t_w)[sl]
                m_raw = profile_metrics(vp, v_true, t)
                m_sm = profile_metrics(
                    uniform_filter1d(vp, SMOOTH_N, mode="nearest"), v_true, t)
                if m_raw:
                    acc[a]["raw"].append(m_raw)
                if m_sm:
                    acc[a]["smooth"].append(m_sm)
            demo_decel.append(float(v_true[-1] / max(v_true.max(), 1e-12)))

    def agg(rows, keys=("speed_r", "peak_dt_ms", "peak_ratio",
                        "decel_ratio_pred", "norm_rmse")):
        ok = [r for r in rows if not r.get("degenerate")]
        n_deg = len(rows) - len(ok)
        if not ok:
            return dict(degenerate_frac=1.0, n=len(rows),
                        note="constant profile — correlation UNDEFINED",
                        norm_rmse=float(np.median([r["norm_rmse"] for r in rows])),
                        decel_ratio_pred=float(np.median(
                            [r["decel_ratio_pred"] for r in rows])))
        return ({k: float(np.median([r[k] for r in ok])) for k in keys}
                | {"speed_r_p10": float(np.percentile(
                       [r["speed_r"] for r in ok], 10)),
                   "n": len(ok), "degenerate_frac": n_deg / max(len(rows), 1)})

    out = dict(
        test="Profile shaping — does the model reproduce the SPEED profile?",
        frozen_before_running=FROZEN,
        demonstration=dict(
            decel_ratio_median=float(np.median(demo_decel)),
            interpretation=("v_contact / v_peak for the DEMONSTRATION. Well "
                            "below 1 means the operator decelerated into the "
                            "meet; near 1 would mean they arrived at full "
                            "speed and there is no shaping to reproduce.")),
        raw={a: agg(acc[a]["raw"]) for a in arms if acc[a]["raw"]},
        smoothed={a: agg(acc[a]["smooth"]) for a in arms if acc[a]["smooth"]},
    )
    Path(OUT).write_text(json.dumps(out, indent=1, default=float))
    print(f"wrote {OUT}\n")
    print(f"demonstration terminal decel ratio (v_contact/v_peak): "
          f"{out['demonstration']['decel_ratio_median']:.3f}\n")
    for tag in ("raw", "smoothed"):
        print(f"--- {tag} ---")
        print(f"{'arm':20s} {'speed_r':>8} {'r_p10':>7} {'peak_dt':>9} "
              f"{'peak_x':>7} {'decel':>7} {'nRMSE':>7}")
        for a, v in out[tag].items():
            if v.get("degenerate_frac", 0) == 1.0:
                print(f"{a:20s} {'DEGEN':>8} {'—':>7} {'—':>9} {'—':>7} "
                      f"{v['decel_ratio_pred']:7.3f} {v['norm_rmse']:7.3f}"
                      "   (constant profile: r UNDEFINED)")
                continue
            print(f"{a:20s} {v['speed_r']:8.3f} {v['speed_r_p10']:7.3f} "
                  f"{v['peak_dt_ms']:+9.0f} {v['peak_ratio']:7.2f} "
                  f"{v['decel_ratio_pred']:7.3f} {v['norm_rmse']:7.3f}")
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
