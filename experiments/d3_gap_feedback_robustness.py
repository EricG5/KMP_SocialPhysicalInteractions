#!/usr/bin/env python3
"""D3 W-F — the FEEDBACK PATH, a risk only the 3-input arm carries.

PRE-REGISTERED (2026-08-31).  ⛔ SCOPE: D3 ONLY (§117).

THE DECISION THAT WAS NEVER MADE
=================================
⚑ Training and the §116 rollout both compute the gap from the arm's own
**previous COMMANDED EE**.  On hardware the **measured** pose is also available,
and hardware check 1 exists precisely because the two may differ.

* feed **commanded** -> matches training, but the loop is blind to what the arm
  actually did;
* feed **measured**  -> matches physics, but is off-distribution against every
  fit in the record.

⚑ **``P0`` has no such decision, because it has no feedback path.**  That
asymmetry is a deployment risk carried by the gap arms alone, and it has never
been named.

THE RUN
=======
Inject synthetic tracking error into the **feedback path only** and re-score:

* first-order lag, ``tau in {0, 10, 20, 50, 100} ms``
* fixed spatial offset, ``{0, 2, 5, 10} mm``, applied to the fed-back EE along
  the commit frame's **+X** (the closing axis — the axis the gap is sensitive
  to).  ⚑ Declared, not swept over directions: a direction sweep would be
  tuning the perturbation.

⛔ **``P0`` IS THE INVARIANCE CONTROL AND MUST BE EXACTLY UNAFFECTED.**  It is
routed through the *same* corrupted harness — the corrupted feedback pose is
computed for it and simply never enters its input vector — so if the injection
leaked into the separation channel or into the output, ``P0`` would move.  ⚑ A
control that cannot fail proves nothing; this one can.

THE READ, AND IT IS A HARDWARE REQUIREMENT
===========================================
The ``tau`` and offset at which the channel's ``arr^face`` **gain over P0**
falls inside the **3.59 pt** pooled floor (§105.2).  ⚑ **That number is a
hardware requirement, and it is the first one this project can state before
touching the arm.**

⛔ W-F NARROWS THE HARDWARE QUESTION; IT DOES NOT ANSWER IT (§78, §115.2).
Checks 1 and 2 still need the arm.

Run::

    experiments/run_guarded.sh experiments.d3_gap_feedback_robustness
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as R

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import eval.d1_arrival as A                                          # noqa: E402
import eval.d1_metrics as M                                          # noqa: E402
from experiments.d1_arrival import to_base                           # noqa: E402
from experiments.d1_kmp import SUB, _tgt                             # noqa: E402
from experiments.d2_arrival import sc_index                          # noqa: E402
from experiments.d2_deadband import apply_variant                    # noqa: E402
from experiments.d2_kmp import KMP_KW, demo16                        # noqa: E402
from experiments.d2_prop_face import (FACE_CENTRE, eval_instant,     # noqa: E402
                                      face_margin, landing,
                                      marker_in_prop)
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_contact_offset import run as offset_run          # noqa: E402
from experiments.d3_loso import GATE_C                               # noqa: E402
from experiments.d3_phase_eval import _in_gap, band_of, in_band      # noqa: E402
from experiments.d3_phase_input import extend, in_p0, terminal       # noqa: E402
from experiments.d3_ref_construction import (                        # noqa: E402
    input_sorted_gmr_reference,
)
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold   # noqa: E402
from kmp_core.reactive import fit_reactive_kmp                       # noqa: E402
from experiments.d3_floors import (floor as _floor,  # noqa: F401
                                   source as _fsrc,
                                   control as _control,
                                   control_source as _csrc)  # noqa: E402

OUT = Path("notes/d3/gap_feedback.json")

TAUS_MS = (0, 10, 20, 50, 100)
OFFSETS_MM = (0, 2, 5, 10)
CORNERS = ((50, 5), (50, 10), (100, 5), (100, 10))   # interaction check
# ⚑ READ LIVE (§128.6) — was 3.59, measured on the retired cut.
FLOOR_ARRFACE_PTS = _control("arr_face_pts")   # §130.4: order-invariant builder
GAP_SCALES = (0.5, 1.0)


def rollout_fb(kmp, S, closing, t, *, gap_scale, tau_s, offset_m):
    """Closed-loop rollout with the FEEDBACK PATH corrupted.

    ⚑ The corruption touches ONLY the pose that is fed back to form the gap
    channel.  The separation channel, the gate and the emitted command are
    untouched — that is what ``P0`` (``gap_scale=None``) exists to verify.

    ``tau_s = 0`` and ``offset_m = 0`` must reproduce
    ``d3_phase_input.rollout`` exactly.
    """
    n = S.shape[1]
    armed = np.cumsum(closing > GATE_C) > 0
    out = np.zeros((3, n))
    state = np.zeros(3)         # lag-filtered estimate of the commanded EE
    # ⚑ The offset is a READOUT BIAS, not a state injection. Adding it into the
    # filter state would let it accumulate to offset/a at steady state, i.e. a
    # 10 mm offset would act as ~240 mm at tau=100 ms — the perturbation would
    # be an order of magnitude larger than its label. +X of the commit frame is
    # the closing axis by construction (D2-4).
    bias = np.array([offset_m, 0.0, 0.0])
    for k in range(n):
        s = S[:, k].copy()
        if gap_scale is not None:
            s[4] = gap_scale * float(np.linalg.norm(S[:3, k] - (state + bias)))
        mu = np.asarray(kmp.predict_mean(s), float)[:3]
        corr = mu if armed[k] else np.zeros(3)
        out[:, k] = corr
        dt = float(t[k + 1] - t[k]) if k + 1 < n else 0.0
        a = 1.0 if tau_s <= 0 else dt / (tau_s + dt)
        state = state + a * (corr - state)
    return out


def main() -> int:
    subs = subjects()
    demos_tr, demos_ex, demos_sc, feats, meta, segs_sc, subj = \
        [], [], [], [], [], [], []
    r_bars = {}
    for s in subs:
        segs, m_ = load_d3(s)
        r_bars[s] = A.calibrate_contact_surface(m_)["_r_bar"]
        for sg, m in zip(segs, m_):
            f = featurize_take(sg, m)
            ex = extend(demo16(f), f, False)
            demos_ex.append(ex)
            demos_tr.append(ex[:, subsample_hold(f)[0]])
            demos_sc.append(extend(demo16(f, m, contact_inclusive=True), f, True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f); meta.append(m); subj.append(s)
    subj = np.array(subj)
    refs = {s: np.asarray(v, float) for s, v in offset_run()["reference_mm"].items()}
    bands = json.load(open("notes/d3/accept_band.json"))["bands"]
    r_bar = np.mean([r_bars[s] for s in subs], axis=0)
    S_ = sets(meta)
    TR = set(S_["train"])
    SC = {i for i in S_["score"] if meta[i]["cell"] != "A"}
    base_kw = dict(KMP_KW)
    KMP_KW.clear()
    KMP_KW.update({**base_kw, "ref_builder": input_sorted_gmr_reference})

    ARMS = [("P0 [sep,closing]", in_p0, None)] + \
           [(f"gap x{g:g}", _in_gap(g), g) for g in GAP_SCALES]
    COND = ([(t_, 0) for t_ in TAUS_MS] +
            [(0, o) for o in OFFSETS_MM if o != 0] + list(CORNERS))

    out = dict(
        test="D3 W-F — feedback-path robustness of the gap arms",
        status="EXPLORATORY, PRE-REGISTERED. ⛔ Adopts nothing.",
        frozen=dict(
            scope="D3 ONLY (§117)",
            never_decided="training and the §116 rollout feed back the arm's own "
                          "previous COMMANDED EE; on hardware the MEASURED pose "
                          "is also available and check 1 exists because they "
                          "may differ. P0 carries no such decision.",
            injection="feedback path ONLY — first-order lag on the fed-back "
                      "pose plus a fixed offset along the commit frame's +X "
                      "(the closing axis). The separation channel, the §57 gate "
                      "and the emitted command are untouched.",
            taus_ms=list(TAUS_MS), offsets_mm=list(OFFSETS_MM),
            corners=[list(c) for c in CORNERS],
            design="one-factor-at-a-time plus four corners for interaction — a "
                   "full 5x4 cross would be 20 conditions for no extra reading",
            invariance_control="⛔ P0 runs through the SAME corrupted harness "
                               "(the corrupted pose is computed and never used) "
                               "and MUST be exactly unaffected. A control that "
                               "cannot fail proves nothing; this one can.",
            zero_condition="tau=0, offset=0 must reproduce d3_phase_input."
                           "rollout exactly",
            read="the tau and offset at which the channel's arr^face GAIN over "
                 f"P0 falls inside the {FLOOR_ARRFACE_PTS} pt pooled floor "
                 "(§105.2) — ⚑ a HARDWARE REQUIREMENT",
            commanded_not_executed="§78, §115.2 — W-F narrows the hardware "
                                   "question, it does not answer it"),
        conditions={}, invariance={}, requirement={})

    # ⚑ The injection is TEST-TIME only, so no model depends on (tau, offset).
    # Fit once per fold per arm and reuse across every condition — refitting
    # inside the condition loop would cost 288 fits for 24 distinct models.
    print("fitting 8 folds x 3 arms ...", flush=True)
    FITS, TEST = {}, {}
    for s in subs:
        te = [i for i in np.where(subj == s)[0] if i in SC]
        tr = [i for i in np.where(subj != s)[0] if i in TR]
        tr_demos = [demos_tr[i] for i in tr]
        TEST[s] = (te, band_of(bands, s))
        for a, fn, gsc in ARMS:
            FITS[(s, a)], _ = fit_reactive_kmp(tr_demos, fn, _tgt,
                                               with_var=True, **KMP_KW)
        print(f"  {s[3:5]}: {len(tr)} train, {len(te)} test", flush=True)

    for tau_ms, off_mm in COND:
        key = f"tau={tau_ms}ms,offset={off_mm}mm"
        rows = {a: [] for a, _, _ in ARMS}
        for s in subs:
            te, bnd = TEST[s]
            for a, fn, gsc in ARMS:
                kmp = FITS[(s, a)]
                for i in te:
                    f, m, sc = feats[i], meta[i], segs_sc[i]
                    t_w = f["t_rel"][::SUB]
                    true_w = demos_ex[i][0:3, ::SUB]
                    close_w = f["closing_mps"][::SUB][:true_w.shape[1]]
                    idx = sc_index(len(sc["t"]))
                    t_a = np.asarray(sc["t"], float)[idx]
                    close_a = np.append(f["closing_mps"],
                                        f["closing_mps"][-1])[idx]
                    q_demo = np.asarray(sc["q_ctrl"], float)[idx]
                    p_demo = np.asarray(sc["p_ctrl"], float)[idx]
                    Rc = R.from_quat(q_demo[-1])
                    kw = dict(gap_scale=gsc, tau_s=tau_ms / 1e3,
                              offset_m=off_mm / 1e3)
                    d_w = apply_variant(
                        rollout_fb(kmp, fn(demos_ex[i])[:, ::SUB], close_w,
                                   t_w, **kw), close_w, "gate", GATE_C)
                    d_a = apply_variant(
                        rollout_fb(kmp, fn(demos_sc[i])[:, idx], close_a,
                                   t_a, **kw), close_a, "gate", GATE_C)
                    P = np.asarray(to_base(d_a, f["p0"], f["R_base"]), float)
                    if P.shape[0] == 3 and P.shape[1] != 3:
                        P = P.T
                    dd = Rc.inv().apply(P[-1] - p_demo[-1]) * 1e3
                    xy, gp = landing(marker_in_prop(
                        np.asarray(sc["p_obs"], float)[idx], P, q_demo), refs[s])
                    ke, _ = eval_instant(gp)
                    arr = A.score_arrival(P, t_a, sc, m, r_bar)
                    sw = M.score(d_w, true_w, t_w)
                    rows[a].append(dict(
                        subject=s, segment_idx=int(m["segment_idx"]),
                        rmse_approach_mm=sw["rmse_approach_mm"],
                        place_mm=float(np.hypot(dd[0], dd[1])),
                        along_mm=float(dd[2]),
                        on_face=bool(face_margin(xy[ke][None])[0] >= 0),
                        accept=in_band(xy[ke], bnd),
                        never_arrives=bool(arr["never_arrives"]),
                        **terminal(P, t_a, Rc.as_matrix()[:, 2], float(t_a[-1]))))

        def ag(r):
            acc = [x["accept"] for x in r if x["accept"] is not None]
            return dict(
                n=len(r),
                arrives_and_on_face_pct=round(100.0 * float(np.mean(
                    [(not x["never_arrives"]) and x["on_face"] for x in r])), 1),
                on_face_pct=round(100.0 * float(np.mean(
                    [x["on_face"] for x in r])), 1),
                accept_pct=(round(100.0 * float(np.mean(acc)), 1) if acc else None),
                never_arrives_rate=round(float(np.mean(
                    [x["never_arrives"] for x in r])), 4),
                place_mm=round(float(np.nanmedian(
                    [x["place_mm"] for x in r])), 2),
                along_mm=round(float(np.nanmedian(
                    [x["along_mm"] for x in r])), 2),
                rmse_approach_mm=round(float(np.nanmedian(
                    [x["rmse_approach_mm"] for x in r])), 2),
                v_star_mps=round(float(np.nanmedian(
                    [x["v_star"] for x in r])), 4))

        out["conditions"][key] = {a: ag(rows[a]) for a, _, _ in ARMS}
        c = out["conditions"][key]
        print(f"  {key:28} " + "  ".join(
            f"{a.split()[0]}:{c[a]['arrives_and_on_face_pct']:5.1f}"
            for a, _, _ in ARMS), flush=True)
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(out, indent=1, default=float))

    # ---------------- invariance control: P0 must not move at all ------------
    base = out["conditions"]["tau=0ms,offset=0mm"]["P0 [sep,closing]"]
    worst, where = 0.0, None
    for key, c in out["conditions"].items():
        for k, v in c["P0 [sep,closing]"].items():
            if v is None or base[k] is None:
                continue
            d = abs(float(v) - float(base[k]))
            if d > worst:
                worst, where = d, f"{key}:{k}"
    out["invariance"] = dict(
        what="P0 through the SAME corrupted harness, across every condition",
        worst_abs_delta=worst, worst_at=where, tolerance=0.0,
        passes=bool(worst == 0.0),
        meaning="⛔ if P0 moves, the injection is leaking outside the feedback "
                "path and NO gap column below is readable")

    # ---------------- the hardware requirement ------------------------------
    p0_af = base["arrives_and_on_face_pct"]
    req = {}
    for a, _, gsc in ARMS:
        if gsc is None:
            continue
        clean = out["conditions"]["tau=0ms,offset=0mm"][a][
            "arrives_and_on_face_pct"]
        rowsr = {}
        for key, c in out["conditions"].items():
            gain = c[a]["arrives_and_on_face_pct"] - p0_af
            rowsr[key] = dict(arr_face=c[a]["arrives_and_on_face_pct"],
                              gain_over_p0_pts=round(gain, 1),
                              inside_floor=bool(abs(gain) < FLOOR_ARRFACE_PTS))
        lost_tau = [int(k.split("tau=")[1].split("ms")[0])
                    for k, v in rowsr.items()
                    if v["inside_floor"] and "offset=0mm" in k]
        lost_off = [int(k.split("offset=")[1].split("mm")[0])
                    for k, v in rowsr.items()
                    if v["inside_floor"] and "tau=0ms" in k]
        req[a] = dict(
            clean_gain_over_p0_pts=round(clean - p0_af, 1),
            per_condition=rowsr,
            smallest_tau_ms_where_gain_lost=(min(lost_tau) if lost_tau else None),
            smallest_offset_mm_where_gain_lost=(min(lost_off) if lost_off else None),
            requirement="⚑ a HARDWARE REQUIREMENT: the feedback pose must be "
                        "delivered inside these bounds or the channel's gain "
                        f"falls inside the {FLOOR_ARRFACE_PTS} pt pooled floor")
    out["requirement"] = req
    out["consequence"] = (
        "⛔ the 3-input arm carries a DEPLOYMENT RISK P0 does not have, and it "
        "must be named in any pre-registration"
        if any(v["smallest_tau_ms_where_gain_lost"] is not None or
               v["smallest_offset_mm_where_gain_lost"] is not None
               for v in req.values())
        else "the channel's gain survives every injected tracking error tested "
             "— no feedback-path requirement is implied at these magnitudes")
    OUT.write_text(json.dumps(out, indent=1, default=float))

    inv = out["invariance"]
    print(f"\ninvariance control (P0, all conditions): worst |Δ| = "
          f"{inv['worst_abs_delta']:.3e}  "
          f"{'PASS' if inv['passes'] else 'FAIL at ' + str(inv['worst_at'])}")
    if not inv["passes"]:
        print("  " + inv["meaning"])

    print(f"\narr^face by condition (P0 baseline {p0_af:.1f})")
    print(f"{'condition':28} " + "".join(
        f"{a:>16}" for a, _, g in ARMS if g is not None))
    for key in out["conditions"]:
        print(f"{key:28} " + "".join(
            f"{out['conditions'][key][a]['arrives_and_on_face_pct']:10.1f}"
            f" ({req[a]['per_condition'][key]['gain_over_p0_pts']:+4.1f})"
            for a, _, g in ARMS if g is not None))
    print()
    for a, v in req.items():
        print(f"  {a}: clean gain {v['clean_gain_over_p0_pts']:+.1f} pts; gain "
              f"lost at tau >= "
              f"{v['smallest_tau_ms_where_gain_lost'] or '—'} ms, offset >= "
              f"{v['smallest_offset_mm_where_gain_lost'] or '—'} mm")
    print(f"\nCONSEQUENCE: {out['consequence']}")

    KMP_KW.clear(); KMP_KW.update(base_kw)
    print(f"\nwrote {OUT}")
    print("⛔ W-F narrows the hardware question; it does NOT answer it "
          "(§78, §115.2). Checks 1 and 2 still need the arm.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
