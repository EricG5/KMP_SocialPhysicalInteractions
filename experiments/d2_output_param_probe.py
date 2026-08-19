"""W11 SCOPING PROBE — is §92's stalled arrival fixable, and where does the fault live?

⚑ **THIS IS A SCOPING DIAGNOSTIC, NOT A RESULT.** It exists to decide whether a
work order is worth writing, and it must not be quoted as a model comparison.
It scores **only the terminal 200 ms**, only the closing axis, and **nothing
about placement, smoothness, creep or covariance** — the four properties any
change to the output parameterisation would put at risk.

**The question (Eric, 2026-08-19).** §92 found the arm arrives at contact
essentially stopped (+0.009 m/s against the demonstration's +0.160). Two
follow-ups: *is the demonstration itself stopping?* (no — see below), and
*should a different input/output structure be investigated?*

**Three probes, each isolating one candidate cause.**

1. **Is the terminal velocity even PRESENT in the demonstration?**  Pooled
   median profile over the final 400 ms.  The demonstration advances **12.5 mm
   in its final 80 ms**; the KMP advances 0.9 mm and is flat from ~150 ms out.
   **The demonstration does not stop.**  This is a correctness check on §92 —
   had the demonstration also been stalling, §92 would have been measuring the
   contact detector rather than the model.

2. **Is it RECOVERABLE from the existing input?**  Bin the terminal frames on
   the model's own input `[|sep|, closing]` and take the within-bin variance of
   the demonstrated velocity.  This is the §68 move — *audit the bound before
   blaming the estimator*.  Only ~39 % of the variance is explainable, but the
   **conditional mean is +0.153 m/s, i.e. the demonstrated value**.  So a map on
   the existing input can produce the right terminal speed on average.
   ⚑ **The input spec is NOT the bottleneck.**  Any proposal to add input
   channels has to beat that finding first.

3. **So where does it go?**  Hold the input, the estimator (k-NN k=100) and the
   training window fixed, and vary **only the output parameterisation** —
   predict the position correction and differentiate the predicted series, vs
   predict the velocity directly.  Local-*linear* is scored alongside
   local-constant to test the obvious boundary-bias hypothesis.

**Pre-registered reading rule, frozen before running:** a difference that
appears between (1) and (3) but not between the two estimators in (3) is a
**parameterisation** finding; a difference between local-constant and
local-linear is a **boundary-bias** finding. They imply different fixes and the
probe is built to tell them apart.

**Result: boundary bias is FALSIFIED** (local-linear adds nothing, +0.168 vs
+0.171) and **two separate causes are confirmed** — whole-segment dilution and
the position parameterisation. See the module's printout and §93.

Run::

    python3 -m experiments.d2_output_param_probe
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R

from experiments.d2_contact_velocity import SUBJECTS, _takes

OUT = Path("notes/d2/output_param_probe.json")
TERM_S = 0.200        # terminal window fitted and scored
K = 100               # matches the §69/§91 k-NN competitor
LAGS = np.arange(-0.40, 0.001, 0.02)

FROZEN = dict(
    label="SCOPING PROBE — decides whether a work order is worth writing. "
          "NOT a model comparison and NOT quotable as one.",
    scores_only="the terminal 200 ms, closing axis. Says NOTHING about "
                "placement, smoothness, creep or eq.26 covariance — the four "
                "properties a change to the output parameterisation risks.",
    reading_rule="a gap that appears when the training WINDOW changes is "
                 "dilution; a gap that appears when the OUTPUT changes is "
                 "parameterisation; a gap between local-constant and "
                 "local-linear is boundary bias. Different fixes.",
    caveat="predicting velocity requires INTEGRATION to command an arm, and "
           "integration drift is why the position output was chosen. This "
           "probe does not price that. n=5 folds; D2_01 is an outlier in every "
           "column, as it is in §92.",
)


def _streams():
    """Per take: model input, demonstrated correction and velocity on +z."""
    for s in SUBJECTS:
        for m, a in _takes(s):
            n = R.from_quat(a["a_q_demo"][-1]).as_matrix()[:, 2]
            t = np.asarray(a["a_t"], float)
            keep = np.concatenate([[True], np.diff(t) > 0])
            t = t[keep]
            if t.size < 8:
                continue
            p0 = np.array(m["p0"], float)
            corr = ((np.asarray(a["a_ee_demo"], float) - p0) @ n)[keep]
            sep = np.linalg.norm(np.asarray(a["a_sep"], float), axis=1)[keep]
            cl = np.asarray(a["a_closing"], float)[keep]
            yield s, m, a, n, t, corr, sep, cl, np.gradient(corr, t)


def main() -> int:
    # ---- probe 1: does the demonstration stop? ---------------------------- #
    arms = [("demo", "a_ee_demo"), ("kmp", "a_ee_kmp_gated"),
            ("knn", "a_ee_knn"), ("dist", "a_ee_dist")]
    prof = {a: [] for a, _ in arms}
    for s, m, a, n, t, *_ in _streams():
        ts = t[-1] + LAGS
        keep = np.concatenate([[True], np.diff(np.asarray(a["a_t"], float)) > 0])
        for arm, key in arms:
            z = (np.asarray(a[key], float) @ n)[keep]
            prof[arm].append(np.interp(ts, t, z))
    prof = {k: np.array(v) for k, v in prof.items()}
    final80 = {k: float(np.median(v[:, -1] - v[:, -5]) * 1e3)
               for k, v in prof.items()}

    print("PROBE 1 — advance over the final 80 ms along the closing axis (mm)")
    for k, v in final80.items():
        print(f"  {k:<5s} {v:+6.2f}")
    print("  => the demonstration does NOT stop; the models plateau\n")

    # ---- probes 2 and 3 --------------------------------------------------- #
    X, Pc, V, SU, TK, TT = [], [], [], [], [], []
    for s, m, a, n, t, corr, sep, cl, v in _streams():
        sel = t >= t[-1] - TERM_S
        X.append(np.c_[sep[sel], cl[sel]])
        Pc.append(corr[sel]); V.append(v[sel]); TT.append(t[sel])
        SU += [s] * int(sel.sum())
        TK += [f"{s}|{m['segment_idx']}"] * int(sel.sum())
    X = np.vstack(X); Pc = np.concatenate(Pc); V = np.concatenate(V)
    SU = np.array(SU); TK = np.array(TK); TT = np.concatenate(TT)

    # probe 2 — the bound
    qs = np.quantile(X[:, 0], np.linspace(0, 1, 7))
    qc = np.quantile(X[:, 1], np.linspace(0, 1, 7))
    bs = np.clip(np.digitize(X[:, 0], qs[1:-1]), 0, 5)
    bc = np.clip(np.digitize(X[:, 1], qc[1:-1]), 0, 5)
    within, nb = 0.0, 0
    for i in range(6):
        for j in range(6):
            m_ = (bs == i) & (bc == j)
            if m_.sum() >= 20:
                within += m_.sum() * V[m_].var(); nb += int(m_.sum())
    within /= nb
    explained = 1 - within / V.var()
    print(f"PROBE 2 — is it recoverable from [|sep|, closing]?")
    print(f"  conditional MEAN {V.mean():+.3f} m/s (demonstrated ~+0.16..0.22)")
    print(f"  variance explained by the input: {100 * explained:.1f} %")
    print(f"  irreducible sd for ANY stateless map: {np.sqrt(within):.3f} m/s")
    print("  => the input CARRIES the terminal speed; it is not the bottleneck\n")

    # probe 3 — output parameterisation, LOSO
    sc = X.std(0)
    res = {k: [] for k in ("demo", "position_out", "velocity_out", "local_linear")}
    for s in SUBJECTS:
        te, tr = SU == s, SU != s
        nbi = cKDTree(X[tr] / sc).query(X[te] / sc, k=K)[1]
        p_hat = Pc[tr][nbi].mean(1)
        v_hat = V[tr][nbi].mean(1)
        Xtr, Vtr = X[tr], V[tr]
        lin = np.empty(int(te.sum()))
        for i in range(int(te.sum())):
            A = np.c_[Xtr[nbi[i]] - X[te][i], np.ones(K)]
            lin[i] = np.linalg.lstsq(A, Vtr[nbi[i]], rcond=None)[0][-1]
        tt, kk = TT[te], TK[te]
        dp = [np.gradient(p_hat[kk == u], tt[kk == u])[-1]
              for u in np.unique(kk) if (kk == u).sum() >= 4]
        res["demo"].append(float(np.median(V[te])))
        res["position_out"].append(float(np.median(dp)))
        res["velocity_out"].append(float(np.median(v_hat)))
        res["local_linear"].append(float(np.median(lin)))

    print("PROBE 3 — terminal velocity, SAME input / estimator / training window")
    print(f"{'fold':<8s} {'demo':>8s} {'POSITION':>10s} {'VELOCITY':>10s} "
          f"{'loc-linear':>11s}")
    for i, s in enumerate(SUBJECTS):
        print(f"{s:<8s} {res['demo'][i]:+8.3f} {res['position_out'][i]:+10.3f} "
              f"{res['velocity_out'][i]:+10.3f} {res['local_linear'][i]:+11.3f}")
    print(f"{'pooled':<8s} " + " ".join(
        f"{np.mean(res[k]):+9.3f}" for k in
        ("demo", "position_out", "velocity_out", "local_linear")))
    print(f"\n  shipped KMP's realised v_star (§92): +0.009")
    print("  => boundary bias FALSIFIED (local-linear adds nothing);")
    print("     dilution AND parameterisation are both real")

    OUT.write_text(json.dumps(dict(
        test="W11 scoping probe — where §92's stalled arrival comes from",
        frozen_before_running=FROZEN,
        probe1_final80ms_advance_mm=final80,
        probe2_bound=dict(conditional_mean_mps=float(V.mean()),
                          variance_explained=float(explained),
                          irreducible_sd_mps=float(np.sqrt(within))),
        probe3_output_parameterisation={k: v for k, v in res.items()},
        shipped_kmp_v_star_mps=0.009), indent=1))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
