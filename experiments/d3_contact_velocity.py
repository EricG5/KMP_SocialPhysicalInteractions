#!/usr/bin/env python3
"""D3 Phase 5.3 — does the arm still arrive STOPPED?  §92 on eight new bodies.

§92 measured the D2 arm arriving at **v_star +0.009 m/s** against the
demonstration's **+0.160**, stalled on 50 % of takes and *retreating* on 42 %,
and diagnosed it as a **PHASE fault, not a weak map**: the arms carry 1.32–1.62×
the demonstration's peak speed and spend it early, reaching maximum extension
before ``t*`` and backing off.  §96 then found the tension **structural** for a
position output, §97 measured arrival jitter as ~54 % of the mechanism, and §98
parked three recovery routes **for the next corpus**.

**This is that corpus.**  Every helper, window and sign convention is IMPORTED
from ``d2_contact_velocity.py``, which is not modified — so the two corpora are
measured by identical code and only the corpus changes.

⚑ PREDICTION, RECORDED BEFORE THE MEASUREMENT (§99.7).  D3's commit sits much
closer to where people actually bump — excess **+24.8 mm** against D2's
**+61.3 mm**, with the spread **4× tighter**.  §97 makes arrival jitter roughly
half the mechanism, and a tighter commit should mean less jitter.  **So the
phase fault should be SMALLER on D3.**  Recorded here so it can fail.

⛔ READING RULES INHERITED FROM §92, ALL BINDING
------------------------------------------------
* **NEVER quote ``v_star`` alone.**  It is measured at the DEMONSTRATION's
  ``t*``, and the learned arms are late, so a late arm scores a low ``v_star``
  even if it would have driven through contact a moment later — §79's
  conflation in new clothes.  ``v_peak`` travels with it, always.
* **``v_peak`` low ⇒ low-energy approach (a MAGNITUDE fault).  ``v_peak`` fine
  with ``v_star`` low ⇒ speed spent too early (a PHASE fault).**  Different
  faults, different fixes; the pair is what separates them.
* ``hold`` is the POSITIVE CONTROL — it never moves, so both must be ~0.
* ⚑ **COMMANDED, not executed.**  §92's whole finding is a property of the
  command stream; whether a compliant arm reproduces it is hardware check 2.
* The axis is the demonstrated prop **+z at t\\*** and the comparison is
  **EE-vs-EE**, so the fixture offset cancels exactly (§82) and ⚑ **no
  contact-reference choice can move any number here** — which matters on D3,
  where the reference question is open (§107).

⚑ REPRODUCTION GATE (§88's pattern): the 50 ms terminal slope of the ``kmp
gated`` arm must reproduce ``endpoint_decomp_n8.json``'s ``v_pred_mps`` per take.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import eval.d1_arrival as A                                          # noqa: E402
from experiments.d1_kmp import _tgt, comparators                     # noqa: E402
from experiments.d2_arrival import sc_index                          # noqa: E402
from experiments.d2_contact_velocity import (                        # noqa: E402
    EDGE_TRIM, QUOTE_W, SHIFT_S, STALL_EPS, WINDOWS_S, _at, _slope_series,
)
from experiments.d2_kmp import demo16, in_sep_close                  # noqa: E402
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_loso import GATE_C, KMP_KW, KNN_K, apply_variant, to_base
from experiments.d3_ref_construction import (                        # noqa: E402
    input_sorted_gmr_reference,
)
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold   # noqa: E402
from kmp_core.reactive import (                                      # noqa: E402
    correspondence_gmr_reference,
    fit_reactive_kmp,
)

OUT = Path("notes/d3/contact_velocity_d3.json")
ARMS = ("demo", "kmp gated", f"knn k={KNN_K}", "dist", "hold")
GATE_TOL = 1e-6

# ⚑ BOTH reference arms, as `loso_n8` does — and the GATE RUNS ON `shipped`,
# because `endpoint_decomp_n8.json` was produced WITHOUT a ref_builder override
# and therefore on the shipped builder.  Gating the invariant arm against it
# compares two different fits and fails by construction (it did, at 0.53 m/s,
# on the first run of this script).  ⚑ A reproduction gate must be run under the
# SAME configuration as the artifact it reproduces — otherwise a mis-specified
# gate reads exactly like a broken measurement.
BUILDERS = dict(shipped=correspondence_gmr_reference,
                invariant=input_sorted_gmr_reference)

D2 = dict(v_star_demo=0.160, v_star_kmp=0.009, stalled_pct=50.0,
          retreating_pct=42.0, backoff_mm=2.79, peak_ratio="1.32–1.62×",
          source="§92 / notes/d2/contact_velocity.json")


def _measure(subs, subj, demos_tr, demos_sc, feats, meta_all, segs_sc, TR, SC,
             ref) -> tuple[dict, float]:
    """One reference-builder arm: per-take v_star / v_peak plus the gate pairs."""
    rows = {a: [] for a in ARMS}
    gate = []
    for s in subs:
        te = np.array([i for i in np.where(subj == s)[0] if i in SC])
        tr = np.array([i for i in np.where(subj != s)[0] if i in TR])
        tr_demos = [demos_tr[i] for i in tr]
        kmp, _ = fit_reactive_kmp(tr_demos, in_sep_close, _tgt, **KMP_KW)
        X = np.hstack([in_sep_close(d) for d in tr_demos]).T
        Y = np.hstack([_tgt(d) for d in tr_demos]).T
        tree = cKDTree(X)

        for i in te:
            f, m, sc = feats[i], meta_all[i], segs_sc[i]
            idx = sc_index(len(sc["t"]))
            t_idx = np.asarray(sc["t"], float)[idx]
            p_fist = np.asarray(sc["p_obs"], float)[idx]
            p_demo = np.asarray(sc["p_ctrl"], float)[idx]
            q_demo = np.asarray(sc["q_ctrl"], float)[idx]
            p0, R_base = f["p0"], f["R_base"]

            Rc = R.from_quat(q_demo[-1])
            n = Rc.as_matrix()[:, 2]          # face normal, toward the human
            t_star = float(t_idx[-1])

            tf, vf = _slope_series(p_fist, t_idx, n, QUOTE_W)
            v_fist = -_at(tf, vf, t_star)     # the fist closes along -n

            s_a = in_sep_close(demos_sc[i])[:, idx]
            pred = np.array([kmp.predict_mean(s_a[:, k])
                             for k in range(s_a.shape[1])]).T
            close_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
            gated = apply_variant(pred, close_a, "gate", GATE_C)
            knn = Y[tree.query(s_a.T, k=KNN_K)[1]].mean(axis=1).T
            cmp_a = comparators(tr_demos, demos_sc[i], len(idx), idx=idx)

            ee = {"demo": p_demo,
                  "kmp gated": to_base(gated, p0, R_base),
                  f"knn k={KNN_K}": to_base(knn, p0, R_base),
                  "dist": to_base(cmp_a["dist"], p0, R_base),
                  "hold": to_base(np.zeros((3, len(idx))), p0, R_base)}

            for a in ARMS:
                P = np.asarray(ee[a], float)
                if P.shape[0] == 3 and P.shape[1] != 3:
                    P = P.T
                z = P @ n
                rec = dict(subject=s, segment_idx=int(m["segment_idx"]),
                           cell=m["cell"], v_fist_star=v_fist,
                           backoff_mm=float((z.max() - z[-1]) * 1e3),
                           net_travel_mm=float((z[-1] - z[0]) * 1e3))
                for w in WINDOWS_S:
                    t, v = _slope_series(P, t_idx, n, w)
                    core = (v[EDGE_TRIM:-EDGE_TRIM]
                            if v.size > 2 * EDGE_TRIM else v)
                    tag = f"w{int(w * 1000)}"
                    rec[f"v_star_{tag}"] = _at(t, v, t_star)
                    rec[f"v_peak_{tag}"] = (float(np.nanmax(core))
                                            if np.isfinite(core).any() else np.nan)
                    rec[f"v_shift_{tag}"] = _at(t, v, t_star - SHIFT_S)
                rows[a].append(rec)
            # fit-independent gate: the DEMONSTRATION's own terminal slope, on
            # the FULL arrays, against `endpoint_decomp_n8.v_close_demo_mps`
            tfull = np.asarray(sc["t"], float)
            pfull = np.asarray(sc["p_ctrl"], float)
            gate.append((_at(*_slope_series(pfull, tfull, n, 0.050),
                             float(tfull[-1])),
                         ref[(s, int(m["segment_idx"]))]))
        print(f"  {s[3:5]} done ({len(te)} takes)", flush=True)

    g = np.array(gate)
    return rows, float(np.nanmax(np.abs(g[:, 0] - g[:, 1])))


def _aggregate(rows: dict) -> dict:
    tag = f"w{int(QUOTE_W * 1000)}"
    arms = {}
    for a in ARMS:
        r = rows[a]
        vs = np.array([x[f"v_star_{tag}"] for x in r], float)
        vp = np.array([x[f"v_peak_{tag}"] for x in r], float)
        bo = np.array([x["backoff_mm"] for x in r], float)
        arms[a] = dict(
            n=len(r),
            v_star_mps=round(float(np.nanmedian(vs)), 4),
            v_peak_mps=round(float(np.nanmedian(vp)), 4),
            stalled_pct=round(100.0 * float(np.mean(np.abs(vs) < STALL_EPS)), 1),
            retreating_pct=round(100.0 * float(np.mean(vs < -STALL_EPS)), 1),
            backoff_median_mm=round(float(np.nanmedian(bo)), 2),
            backoff_over_2mm_pct=round(100.0 * float(np.mean(bo > 2.0)), 1),
            net_travel_mm=round(float(np.nanmedian(
                [x["net_travel_mm"] for x in r])), 2))
    dv = arms["demo"]["v_star_mps"]
    dp = max(arms["demo"]["v_peak_mps"], 1e-9)
    for a in ARMS:
        arms[a]["frac_of_demo_v_star"] = (round(arms[a]["v_star_mps"] / dv, 3)
                                          if abs(dv) > 1e-9 else None)
        arms[a]["peak_ratio_vs_demo"] = round(arms[a]["v_peak_mps"] / dp, 3)
    return arms


def main() -> int:
    subs = subjects()
    demos_tr, demos_sc, feats, meta_all, segs_sc, subj = [], [], [], [], [], []
    for s in subs:
        segs, meta = load_d3(s)
        f = [featurize_take(sg, m) for sg, m in zip(segs, meta)]
        for k, (sg, m) in enumerate(zip(segs, meta)):
            demos_tr.append(demo16(f[k])[:, subsample_hold(f[k])[0]])
            demos_sc.append(demo16(f[k], m, contact_inclusive=True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k]); meta_all.append(m); subj.append(s)
    subj = np.array(subj)
    S = sets(meta_all)
    TR = set(S["train"])
    SC = {i for i in S["score"] if meta_all[i]["cell"] != "A"}
    # ⚑ THE GATE IS FIT-INDEPENDENT, and it took three wrong guesses to get here.
    # `v_pred_mps` CANNOT gate this script: `d3_endpoint_decomp` trains on ALL
    # bump takes (`is_bump`) while this trains on the §102 admission pool, which
    # includes the 13 hold-confirming aborts and excludes the QC rejects — so the
    # two fit different models and no fit-dependent quantity can agree.  The
    # DEMONSTRATION's terminal slope depends on no fit at all, so it gates the
    # geometry, the axis, the window and the duplicate-stamp handling — which is
    # everything this script could plausibly get wrong.
    # ⛔ It is computed on the FULL `sc` arrays, NOT the `sc_index` subsample —
    # that difference alone is 1.1e-2 m/s.
    ref = {(r["subject"], r["segment_idx"]): r["v_close_demo_mps"]
           for r in json.load(open("notes/d3/endpoint_decomp_n8.json"))
           ["rows"]["kmp gated"]}
    base_kw = dict(KMP_KW)

    out = dict(
        test="D3 Phase 5.3 — terminal closing velocity on EIGHT bodies (§92)",
        status="FULL CORPUS — 8 folds, each training on 7 bodies, BOTH arms",
        frozen=dict(
            quote_window_s=QUOTE_W, windows_swept_s=WINDOWS_S,
            stall_eps_mps=STALL_EPS,
            primary="v_peak READ TOGETHER WITH v_star — never v_star alone (§92)",
            axis="demonstrated prop +z at t*; EE-vs-EE, so the fixture offset "
                 "cancels (§82) and NO contact-reference choice moves it",
            commanded="COMMANDED, not executed — hardware check 2",
            prediction="the phase fault should be SMALLER than D2's (§99.7: "
                       "commit excess +24.8 mm vs +61.3, 4x tighter spread). "
                       "Recorded before measuring.",
            gate="FIT-INDEPENDENT: the demonstration's own terminal slope vs "
                 "endpoint_decomp_n8.v_close_demo_mps, on the FULL sc arrays. "
                 "v_pred_mps cannot gate this script — d3_endpoint_decomp "
                 "trains on all bump takes, this trains on the §102 admission "
                 "pool, so the fits differ by construction. Both arms are "
                 "gated, and both must pass.",
            score_population="BUMP takes only"),
        d2_comparator=D2, arms={})

    for name, builder in BUILDERS.items():
        KMP_KW.clear(); KMP_KW.update({**base_kw, "ref_builder": builder})
        print(f"\n=== arm: {name} ({builder.__name__}) ===", flush=True)
        rows, worst = _measure(subs, subj, demos_tr, demos_sc, feats, meta_all,
                               segs_sc, TR, SC, ref)
        passed = worst < GATE_TOL
        print(f"  reproduction gate (FIT-INDEPENDENT) vs "
              f"endpoint_decomp_n8.v_close_demo_mps: "
              f"worst |d| = {worst:.3e} m/s "
              f"({'PASS' if passed else 'FAIL'})")
        out["arms"][name] = dict(
            reference_builder=builder.__name__,
            reproduction_gate=dict(worst_abs_delta_mps=worst,
                                   passes=bool(passed), applicable=True),
            summary=_aggregate(rows), rows=rows)

    KMP_KW.clear(); KMP_KW.update(base_kw)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, default=float))

    for name in out["arms"]:
        print(f"\n--- {name} ---")
        print(f"{'arm':12} {'v_star':>8} {'v_peak':>8} {'peak/demo':>10} "
              f"{'stalled':>8} {'retreat':>8} {'backoff':>8}")
        for a in ARMS:
            r = out["arms"][name]["summary"][a]
            print(f"  {a:12} {r['v_star_mps']:8.4f} {r['v_peak_mps']:8.4f} "
                  f"{r['peak_ratio_vs_demo']:10.2f} {r['stalled_pct']:7.1f}% "
                  f"{r['retreating_pct']:7.1f}% {r['backoff_median_mm']:7.2f}")
    print(f"\nD2 (§92): demo v_star {D2['v_star_demo']}, kmp {D2['v_star_kmp']}, "
          f"stalled {D2['stalled_pct']} %, retreating {D2['retreating_pct']} %")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
