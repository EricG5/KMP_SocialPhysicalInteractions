"""M1/M2 — decompose `pos@contact` into PLACEMENT and LAG.  (§87, plan-frozen)

Implements `notes/d2/ENDPOINT_DECOMP_PLAN.md` exactly.  Definitions and
thresholds were frozen in that file **before** this was written; they are
restated in :data:`FROZEN` and copied into the output JSON.

The problem
-----------
``endpoint_mm`` (`pos@contact`) is the full 3-D distance between predicted and
demonstrated EE at the demonstration's contact frame.  §79 demoted it as
*conflated*: an output that is perfectly aligned but **lagging** is charged the
same as one that is **misaligned**, and those are different failures.  A lagging
robot still makes contact, later; a misaligned one misses.

Resolving that difference in the **demonstrated prop frame** splits it cleanly,
because the frame is already verified (§80, 3.4-3.9 deg from ideal)::

    prop +x -> base +X   gravity UP      face half-extent +/-25 mm
    prop +y -> base -Z   LATERAL         face half-extent +/-43 mm
    prop +z -> base +Y   toward the user = FACE NORMAL = the closing axis

Why this is NOT a duplicate of §79's perp/along
-----------------------------------------------
``eval.d1_arrival.score_arrival`` already returns ``perp_mm`` / ``along_mm``, and
the resemblance is close enough to be worth stating.  They are different metrics:

===============  ==========================  ==========================
                 §79 perp/along               M1/M2 here
===============  ==========================  ==========================
compares         **fist** to EE               **predicted EE** to demo EE
event            ``t_star`` (gap crossing)    ``t*`` (demo contact frame)
axis             ``closing_axis()`` bearing   the **prop's own** attitude
reference        depends on ``r_bar``         **none — cancels** (§82)
===============  ==========================  ==========================

So M1/M2 decompose the metric family §82 proved is **immune** to the contact
offset, and no reference choice can move them.  That is the point: the §79 pair
moves when the reference is swapped, and these cannot.

Sign conventions — get these wrong and the gate inverts
-------------------------------------------------------
* ``along_mm``  = ``d_z``, the raw projection.  **Negative = the prediction sits
  BEHIND the demonstrated contact point**, i.e. short of the user.
* ``along_ms``  = ``-along_mm / v_close_demo``.  The negation is deliberate, so
  that **positive = the robot is LATE**, matching the sign convention of the
  arrival ``dt_ms`` it is validated against.  Correlating a "+ = late" quantity
  against a "- = late" one would fail a gate that should pass, which is exactly
  the class of error this project keeps finding.

The trap the plan names, and how it is resolved here
----------------------------------------------------
A displacement along the closing axis is only a *delay* if the arm would
eventually get there.  The plan phrased the observable as "the trajectory crosses
the plane later in the segment" — but the scoring segment **ends** at ``t*``
(``scoring_seg`` appends the contact frame as the last sample), so there is no
"later" to look at.  **Deviation from the plan, recorded rather than silently
substituted:** the observable used is the predicted EE's **velocity along +z at
``t*``**.  Still advancing => the shortfall is a lag; stalled or retreating =>
it is a genuine shortfall.  This is an observable of the prediction, not a
yardstick for comparing arms, so it does not reintroduce the self-referential
defect that retired ``sync_ms``.

``v_close_demo`` and the duplicated timestamp
---------------------------------------------
``scoring_seg`` appends the contact state, whose stamp **equals the previous
frame's** — the last ``dt`` is exactly ``0.0``.  A bare ``np.gradient`` divides by
it and returns ``NaN``, which is what the probe hit.  Duplicate stamps are
dropped and the speed is a least-squares slope over a **50 ms window**, never a
single sample (§74 lost a whole result to a one-frame gradient artifact).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.d2_prop_face import (FACE_CENTRE, GATE_C, KNN_K, SUBJECTS,
                                      face_margin, landing, latch_reference,
                                      marker_in_prop)
from experiments.d1_arrival import to_base
from experiments.d1_kmp import _tgt, comparators
from experiments.d2_arrival import sc_index
from experiments.d2_deadband import apply_variant
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close
from experiments.dataset_d2 import load_d2
from experiments.features_d2 import featurize_take, subsample_hold
from kmp_core.reactive import fit_reactive_kmp
import eval.d1_arrival as A

OUT = Path("notes/d2/endpoint_decomp.json")

# --------------------------------------------------------------------------- #
# FROZEN in notes/d2/ENDPOINT_DECOMP_PLAN.md, before implementation            #
# --------------------------------------------------------------------------- #
SPEED_WINDOW_S = 0.050        # window for v_close_demo — never a single sample
ADVANCE_EPS_MPS = 0.010       # "still moving toward the plane" at t*
RHO_GATE = 0.5                # Spearman bar for the temporal interpretation
PATH_MATCH_BAR = 0.5          # post-hoc replacement bar (see FROZEN.validation)

FROZEN = dict(
    plan="notes/d2/ENDPOINT_DECOMP_PLAN.md",
    m1=dict(
        place_mm="hypot(d_x, d_y), prop frame, at the demo contact frame t*",
        place_vert_mm="d_x — signed, the +/-25 mm axis (every real miss is here)",
        place_lat_mm="d_y — signed, the +/-43 mm axis",
        note="reported as a signed pair AND a magnitude; the face tolerance is "
             "asymmetric, so a scalar hides the axis that binds"),
    m2=dict(
        along_mm="d_z — signed; NEGATIVE = prediction behind the demo contact point",
        along_ms="-along_mm / v_close_demo — POSITIVE = robot LATE, matching "
                 "the arrival dt_ms convention it is validated against",
        v_close_demo=f"demonstrated EE speed along prop +z, least-squares slope "
                     f"over a {SPEED_WINDOW_S*1e3:.0f} ms window, duplicate "
                     f"timestamps dropped",
        split="advancing = predicted EE velocity along +z at t* > "
              f"{ADVANCE_EPS_MPS} m/s -> lag (recoverable); else short "
              "(irrecoverable)",
        deviation_from_plan="the plan said 'crosses the plane later in the "
                            "segment', but the scoring segment ENDS at t*; the "
                            "observable used is the velocity at t*"),
    validation=dict(
        gate=f"Spearman rho(along_ms, arrival dt_ms) >= {RHO_GATE}, per arm",
        on_failure="the temporal interpretation is WITHDRAWN and M2 is reported "
                   "as a signed displacement with no time reading",
        OUTCOME="VOID, not failed — see `validation_gate.verdict`. Arrival dt "
                "turned out to be frame-quantised (4 values, 0/4.17/8.33/12.5 "
                "ms) in IDENTICAL proportions for every arm including `hold`, "
                "so it carries no model signal to correlate against. Replaced "
                "by the POST-HOC path-match test below, which is weaker than a "
                "pre-registered gate and is labelled as such.",
        replacement_post_hoc=dict(
            name="path-match test",
            rationale="if the closing-axis deficit is a DELAY, the prediction "
                      "at t* should lie on the demonstration's OWN earlier "
                      "path — so matching on the normal axis alone should also "
                      "collapse the in-plane residual. If the planar residual "
                      "survives the match, the arm is on a DIFFERENT path and "
                      "the deficit is not purely temporal.",
            tau_ms="time back along the demo path at which its +z coordinate "
                   "equals the prediction's at t*",
            path_match_ratio="in-plane residual at the matched time / place_mm; "
                             "LOW = the deficit is a delay",
            bar=f"ratio <= {PATH_MATCH_BAR} read as 'behaves like a delay'",
            reference_free="uses only the two EE trajectories — no contact "
                           "offset, no fist, no gap plane"),
        scope=["~25 ms cross-stream ceiling (D2-5) — never claim tighter",
               "arrival dt is fist-vs-EE and reference-DEPENDENT; along_ms is "
               "EE-vs-EE and reference-FREE. They are correlated, not equated"]),
    reference=dict(
        decomposition="NONE — M1/M2 are EE-vs-EE, the offset cancels exactly (§82)",
        overlay="latch (§81), used ONLY for place_on_face_pct"),
    not_a_replacement=("on-face % stays the primary contact headline; "
                       "pos@contact stays in the tables with DEMOTED status "
                       "for §55/§72 and D1 comparability"),
)


def _slope_along(p: np.ndarray, t: np.ndarray, n: np.ndarray,
                 w_s: float = SPEED_WINDOW_S) -> float:
    """Speed along ``n`` at the END of a trajectory, m/s.

    Duplicate timestamps are dropped first — ``scoring_seg`` appends the contact
    frame with the previous frame's stamp, so the final ``dt`` is exactly zero.
    """
    t = np.asarray(t, float)
    p = np.asarray(p, float)
    if p.shape[0] == 3 and p.shape[1] != 3:
        p = p.T
    keep = np.concatenate([[True], np.diff(t) > 0])
    t, p = t[keep], p[keep]
    if t.size < 3:
        return float("nan")
    z = p @ n
    m = t >= t[-1] - w_s
    if m.sum() < 3:                      # short segment: fall back to 3 samples
        m = np.zeros_like(t, bool)
        m[-3:] = True
    X = np.vstack([t[m] - t[-1], np.ones(int(m.sum()))]).T
    return float(np.linalg.lstsq(X, z[m], rcond=None)[0][0])


def path_match(P_pred: np.ndarray, p_demo_full: np.ndarray, t_full: np.ndarray,
               n: np.ndarray, Rc, place_mm: float) -> dict:
    """How far back along the DEMONSTRATION's own path does the prediction sit?

    The replacement for the void frozen gate.  If the closing-axis deficit is a
    **delay**, then ``p_pred(t*)`` should coincide with ``p_demo(t* - tau)`` in
    *all three* axes — so matching on the normal axis alone ought to collapse the
    in-plane residual too.  If the planar residual survives the match, the arm is
    tracking a **different path**, and calling its deficit "temporal" would be
    the mirror of the conflation this whole module exists to remove.

    Reference-free: two EE trajectories, nothing else.
    """
    t = np.asarray(t_full, float)
    p = np.asarray(p_demo_full, float)
    keep = np.concatenate([[True], np.diff(t) > 0])
    t, p = t[keep], p[keep]
    z = p @ n
    z_star = float(np.asarray(P_pred, float)[-1] @ n)

    # last index at which the demo was still at or behind the prediction's z
    below = np.flatnonzero(z <= z_star)
    if below.size == 0 or below[-1] >= len(z) - 1:
        # prediction is behind the whole demo path, or already past its end
        return dict(tau_ms=float("nan"), planar_resid_mm=float("nan"),
                    path_match_ratio=float("nan"), matched=False)
    k = int(below[-1])
    dz = z[k + 1] - z[k]
    w = 0.0 if abs(dz) < 1e-12 else (z_star - z[k]) / dz
    t_m = t[k] + w * (t[k + 1] - t[k])
    p_m = p[k] + w * (p[k + 1] - p[k])

    e = Rc.inv().apply(np.asarray(P_pred, float)[-1] - p_m) * 1e3
    resid = float(np.hypot(e[0], e[1]))
    return dict(tau_ms=float((t[-1] - t_m) * 1e3), planar_resid_mm=resid,
                path_match_ratio=(float("nan") if place_mm < 1e-6
                                  else resid / place_mm), matched=True)


def main() -> int:
    demos_tr, demos_sc, feats, meta_all, segs_sc, subj = [], [], [], [], [], []
    for s in SUBJECTS:
        segs, meta = load_d2(s, verbose=False)
        f = [featurize_take(sg, m) for sg, m in zip(segs, meta)]
        for k, (sg, m) in enumerate(zip(segs, meta)):
            demos_tr.append(demo16(f[k])[:, subsample_hold(f[k])[0]])
            demos_sc.append(demo16(f[k], m, contact_inclusive=True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k])
            meta_all.append(m)
            subj.append(s)
    subj = np.array(subj)
    latch = latch_reference()

    ARMS = ["kmp gated", "kmp ungated", f"knn k={KNN_K}", "dist", "hold"]
    rows: dict[str, list] = {a: [] for a in ARMS}

    for s in SUBJECTS:
        te = np.where(subj == s)[0]
        tr = np.where(subj != s)[0]
        tr_demos = [demos_tr[i] for i in tr]
        r_ref = latch["ref"][s]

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

            Rc = R.from_quat(q_demo[-1])          # demo prop attitude at t*
            n = Rc.as_matrix()[:, 2]              # prop +z in base = face normal

            # v_close_demo from the FULL segment (dupe stamps dropped inside)
            v_demo = _slope_along(sc["p_ctrl"], sc["t"], n)

            # the demonstrated landing point on the face, for the overlay
            r_demo = marker_in_prop(p_fist, p_demo, q_demo)
            xy_demo, _ = landing(r_demo, r_ref)
            xy_star = xy_demo[-1]

            s_a = in_sep_close(demos_sc[i])[:, idx]
            pred = np.array([kmp.predict_mean(s_a[:, k])
                             for k in range(s_a.shape[1])]).T
            close_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
            gated = apply_variant(pred, close_a, "gate", GATE_C)
            nb = tree.query(s_a.T, k=KNN_K)[1]
            knn = Y[nb].mean(axis=1).T
            cmp_a = comparators(tr_demos, demos_sc[i], len(idx), idx=idx)

            ee = {"kmp gated": to_base(gated, p0, R_base),
                  "kmp ungated": to_base(pred, p0, R_base),
                  f"knn k={KNN_K}": to_base(knn, p0, R_base),
                  "dist": to_base(cmp_a["dist"], p0, R_base),
                  "hold": to_base(np.zeros((3, len(idx))), p0, R_base)}

            for a in ARMS:
                P = np.asarray(ee[a], float)
                if P.shape[0] == 3 and P.shape[1] != 3:
                    P = P.T
                d = Rc.inv().apply(P[-1] - p_demo[-1]) * 1e3      # prop frame mm

                v_pred = _slope_along(P, t_idx, n)
                along = float(d[2])
                reached = along >= 0.0
                advancing = bool(v_pred > ADVANCE_EPS_MPS)
                along_ms = (float("nan") if not np.isfinite(v_demo)
                            or abs(v_demo) < 1e-4 else -along / (v_demo * 1e3) * 1e3)

                # planar-only on-face overlay: shift the demonstrated landing
                # point by the planar error and re-test the rectangle
                # The tracked point sits on the face's TOP edge and the 50 mm
                # face runs in -x from it, so FACE_CENTRE is 25 mm below t_ee.
                # That offset is already inside `landing()`; it cannot touch M1
                # or M2, which are differences of the SAME tracked point on the
                # SAME prop and are therefore exactly invariant to it.  Where it
                # DOES matter is here: the error budget is measured from where
                # the demonstration actually landed, not from the face centre.
                xy_shift = xy_star - np.array([d[0], d[1]])
                place_margin = float(face_margin(xy_shift[None])[0])
                demo_margin = float(face_margin(xy_star[None])[0])

                arr = A.score_arrival(P, t_idx, sc, m, r_ref)
                pm = path_match(P, sc["p_ctrl"], sc["t"], n, Rc,
                                float(np.hypot(d[0], d[1])))

                rows[a].append(dict(
                    subject=s, segment_idx=int(m["segment_idx"]),
                    endpoint_mm=float(np.linalg.norm(d)),
                    place_mm=float(np.hypot(d[0], d[1])),
                    place_vert_mm=float(d[0]), place_lat_mm=float(d[1]),
                    along_mm=along, along_ms=along_ms,
                    v_close_demo_mps=v_demo, v_pred_mps=v_pred,
                    reached=bool(reached), advancing=advancing,
                    klass=("reached" if reached
                           else "lag" if advancing else "short"),
                    place_margin_mm=place_margin,
                    place_on_face=bool(place_margin >= 0.0),
                    demo_margin_mm=demo_margin,
                    demo_on_face=bool(demo_margin >= 0.0),
                    arrival_dt_ms=float(arr["dt_ms"]), **pm))

    # ---- aggregate + the validation gate ---------------------------------- #
    def med(v):
        v = np.asarray(v, float)
        v = v[np.isfinite(v)]
        return float(np.median(v)) if v.size else float("nan")

    agg, gate = {}, {}
    for a in ARMS:
        rr = rows[a]
        n_all = len(rr)
        am = np.array([r["along_ms"] for r in rr], float)
        dt = np.array([r["arrival_dt_ms"] for r in rr], float)
        ok = np.isfinite(am) & np.isfinite(dt)
        rho, p = (spearmanr(am[ok], dt[ok]) if ok.sum() >= 10
                  else (float("nan"), float("nan")))
        # Is the reference quantity itself degenerate?  If arrival dt collapses
        # onto a handful of frame-period multiples, it carries no model signal
        # and the gate is VOID rather than failed (§58's indeterminate bucket).
        q = np.round(dt[ok], 2)
        u, c = np.unique(q, return_counts=True)
        top_frac = float(np.sort(c)[::-1][:4].sum() / max(q.size, 1))
        gate[a] = dict(
            rho=float(rho), p=float(p), n=int(ok.sum()),
            passes=bool(np.isfinite(rho) and rho >= RHO_GATE),
            dt_sd_ms=float(np.std(dt[ok])) if ok.sum() else float("nan"),
            dt_n_distinct=int(u.size),
            dt_frac_in_top4_values=top_frac,
            verdict=("VOID — the reference is frame-quantised, not model "
                     "signal" if top_frac > 0.9 else
                     "PASS" if np.isfinite(rho) and rho >= RHO_GATE else "FAIL"))
        agg[a] = dict(
            n=n_all,
            endpoint_mm=med([r["endpoint_mm"] for r in rr]),
            place_mm=med([r["place_mm"] for r in rr]),
            place_vert_mm=med([r["place_vert_mm"] for r in rr]),
            place_lat_mm=med([r["place_lat_mm"] for r in rr]),
            place_abs_vert_mm=med([abs(r["place_vert_mm"]) for r in rr]),
            place_abs_lat_mm=med([abs(r["place_lat_mm"]) for r in rr]),
            # share of takes past each face half-extent.  Reported because the
            # tolerance is ASYMMETRIC: 25 mm of vertical error is off the face,
            # 25 mm of lateral error is comfortably on it, so the two |medians|
            # are not comparable to each other without this.
            # ⚠ PROXY ONLY — assumes the demonstration landed at the face
            # CENTRE, so it ignores the per-take headroom.  Measured demo
            # landings sit at a median -2.5 mm from centre with a p10-p90 of
            # -18.5 to +12.8, so the assumption is decent on average and wrong
            # per take: a downward model error from a demo that landed high
            # still stays on the face.  It runs ~7 points PESSIMISTIC against
            # `place_on_face_pct`, which shifts the ACTUAL landing and is the
            # statistic to quote.
            place_vert_beyond_pct=100.0 * float(np.mean(
                [abs(r["place_vert_mm"]) > 25.0 for r in rr])),
            place_lat_beyond_pct=100.0 * float(np.mean(
                [abs(r["place_lat_mm"]) > 43.0 for r in rr])),
            # the model's OWN contribution: of the bumps the demonstration
            # landed, how many does the planar error push off the face?
            place_on_face_given_demo_landed_pct=100.0 * float(np.mean(
                [r["place_on_face"] for r in rr if r["demo_on_face"]])),
            n_demo_on_face=int(sum(r["demo_on_face"] for r in rr)),
            place_vert_p90_mm=float(np.percentile(
                [abs(r["place_vert_mm"]) for r in rr], 90)),
            place_lat_p90_mm=float(np.percentile(
                [abs(r["place_lat_mm"]) for r in rr], 90)),
            along_mm=med([r["along_mm"] for r in rr]),
            along_abs_mm=med([abs(r["along_mm"]) for r in rr]),
            along_ms=med([r["along_ms"] for r in rr]),
            along_frac_of_endpoint=med(
                [abs(r["along_mm"]) / max(r["endpoint_mm"], 1e-9) for r in rr]),
            reached_pct=100.0 * sum(r["klass"] == "reached" for r in rr) / n_all,
            lag_pct=100.0 * sum(r["klass"] == "lag" for r in rr) / n_all,
            short_pct=100.0 * sum(r["klass"] == "short" for r in rr) / n_all,
            lag_ms=med([r["along_ms"] for r in rr if r["klass"] == "lag"]),
            short_mm=med([abs(r["along_mm"]) for r in rr if r["klass"] == "short"]),
            place_on_face_pct=100.0 * sum(r["place_on_face"] for r in rr) / n_all,
            # post-hoc replacement validation
            tau_ms=med([r["tau_ms"] for r in rr]),
            planar_resid_mm=med([r["planar_resid_mm"] for r in rr]),
            path_match_ratio=med([r["path_match_ratio"] for r in rr]),
            path_matched_pct=100.0 * sum(r["matched"] for r in rr) / n_all,
            behaves_like_delay=bool(
                med([r["path_match_ratio"] for r in rr]) <= PATH_MATCH_BAR),
        )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(dict(
        test="M1/M2 — pos@contact decomposed into placement (in-plane) and "
             "lag (closing axis), EE-vs-EE, prop frame",
        frozen_before_running=FROZEN,
        validation_gate=gate,
        aggregate=agg,
        per_take={a: rows[a] for a in ARMS}), indent=1, default=float))

    w = max(len(a) for a in ARMS)
    print(f"\nFROZEN GATE  rho(along_ms, arrival dt) >= {RHO_GATE}\n")
    for a in ARMS:
        g = gate[a]
        print(f"  {a:{w}s}  rho {g['rho']:+.3f}  n {g['n']:4d}  "
              f"dt sd {g['dt_sd_ms']:5.1f} ms  "
              f"{g['dt_frac_in_top4_values']*100:4.1f} % in 4 values"
              f"   -> {g['verdict']}")
    print("\nPOST-HOC path-match test   ratio <= "
          f"{PATH_MATCH_BAR} reads as 'behaves like a delay'\n")
    for a in ARMS:
        v = agg[a]
        print(f"  {a:{w}s}  tau {v['tau_ms']:6.0f} ms   planar resid "
              f"{v['planar_resid_mm']:5.1f} mm   ratio {v['path_match_ratio']:.2f}"
              f"   matched {v['path_matched_pct']:5.1f} %"
              f"   {'DELAY' if v['behaves_like_delay'] else 'DIFFERENT PATH'}")
    print(f"\n{'arm':{w}s} {'endpt':>7s} {'PLACE':>7s} {'|vert|':>7s} "
          f"{'|lat|':>7s} {'along':>7s} {'|along|':>8s} {'a/endpt':>8s} "
          f"{'reach%':>7s} {'lag%':>6s} {'short%':>7s} {'onface%':>8s}")
    for a in ARMS:
        v = agg[a]
        print(f"{a:{w}s} {v['endpoint_mm']:7.1f} {v['place_mm']:7.1f} "
              f"{v['place_abs_vert_mm']:7.1f} {v['place_abs_lat_mm']:7.1f} "
              f"{v['along_mm']:7.1f} {v['along_abs_mm']:8.1f} "
              f"{v['along_frac_of_endpoint']:8.2f} {v['reached_pct']:7.1f} "
              f"{v['lag_pct']:6.1f} {v['short_pct']:7.1f} "
              f"{v['place_on_face_pct']:8.1f}")
    print(f"\n-> {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
