#!/usr/bin/env python3
"""D3 W-A — the abort battery ON THE GAP ARMS.  ⚑ The hole that matters most.

PRE-REGISTERED (2026-08-31).  Prediction and gates below, written BEFORE the run.

⛔ SCOPE: D3 ONLY (§117's ethics banner).

WHY THIS RUN EXISTS
===================
⚑ **§109 and §115.3 measured the abort advance on ``P0`` ONLY** — median
11.0 mm, worst 45.8 mm, against a demonstration that never exceeds 3.5 mm.
**The gap arms were never scored on it.**

This is simultaneously:

* the one place the phase channel has an obvious **mechanistic reason to help**
  — a withdrawing fist opens the gap, which a feedback law can see and a static
  field structurally cannot; and
* the place where a law that commands **through** the contact point is most
  dangerous.

⛔ **It could go either way, it is unmeasured, and it needs no participant.  It
should be closed before any arm goes in front of a person.**

PREDICTION, RECORDED BEFORE RUNNING
====================================
The channel makes the abort **better on latency** and **worse or unchanged on
peak advance** — ``gap x1`` carries more terminal momentum to shed.
⛔ **If BOTH improve, suspect the axis convention before believing it**
(§77 instance 19: a magnitude quoted without its axis).

CONSEQUENCE TABLE (§0 of the work order) — filled by this run
==============================================================
* gap arm's advance **WORSE** than ``P0``'s -> ⛔ the channel is **not
  pre-registerable for the next corpus without a safety bar attached**; §116.5's
  recommendation is amended.
* gap arm's advance **BETTER** -> ⚑ the channel's case broadens from phase to
  **failure behaviour** — a distinct argument, and the first one that is not an
  accuracy claim.

CONFIGURATION — §115.3's, so the numbers are comparable to the one on record
=============================================================================
**Gated, causal, 240 Hz command**, over all 32 cell-A aborts on
``[t_commit, min(t_abort + 4 s, t_window_end))``, read with
``d3_post_window.extended_segs`` and ⛔ **NOT** ``load_d3`` — the loader cuts
contact-exclusive and **for an abort the withdrawal IS the contact** (§115.4),
so the behaviour under test is not in the training window at all.

⚑ **ONE stream function serves every arm** (§91: a change applied to one arm is
applied to every arm).  It is *gated* against ``preflight_pack.json``: run with
the ``P0`` input it must reproduce the shipped commanded advance **per take**.
⛔ Without that, the gap columns are not readable.

⛔ **SCORING ONLY.**  D2-2's *never train on post-contact* is unchanged and
absolute.  Nothing here enters a training pool; the models are the ordinary LOSO
fold fits on the §102 admission pool.

TWO AXES, DELIBERATELY, AND THEY ARE NOT THE SAME QUANTITY
===========================================================
``advance_mm``    along the **live robot->fist direction at the abort** — what a
                  person in front of the arm would feel.  PRIMARY (§115.3).
``advance_x_mm``  along the **commit frame's +X** — §109's axis, carried for
                  comparability only.
⛔ **Never quote one as the other.**

Run::

    experiments/run_guarded.sh experiments.d3_abort_frontier
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import eval.d1_arrival as A                                          # noqa: E402
from experiments.d1_kmp import _tgt                                  # noqa: E402
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close          # noqa: E402
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_loso import GATE_C, KNN_K                        # noqa: E402
from experiments.d3_phase_eval import _in_gap                        # noqa: E402
from experiments.d3_phase_input import extend, in_p0                 # noqa: E402
from experiments.d3_post_window import extended_segs                 # noqa: E402
from experiments.d3_ref_construction import (                        # noqa: E402
    input_sorted_gmr_reference,
)
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold   # noqa: E402
from kmp_core.reactive import fit_reactive_kmp                       # noqa: E402
from kmp_runtime.features import (CausalClosingSpeed,           # noqa: E402
                                  CommitFrame, to_base)
from kmp_runtime.model_io import load_model                     # noqa: E402

OUT = Path("notes/d3/abort_frontier.json")

POST_S = 4.0            # §115.3 / §109 abort window
DEMO_CEILING_MM = 3.5   # the demonstration's own worst on-axis advance (§115.3)
GAP_SCALES = (0.5, 1.0)
ARTIFACTS = Path("exports/kmp_runtime")

# ⚑ tau / gate_c / causal_span are READ FROM THE SHIPPED ARTIFACT, never
# hardcoded here.  They are the constants the reproduction gate is asserted
# against, and a silent drift between this module and the node is exactly the
# "correct number, wrong scope" failure this project keeps catching.
_rm = load_model(ARTIFACTS / "kmp_d3_D3_P1_Session")
TAU = float(_rm.tau)
GATE_C_RT = float(_rm.gate_c)
CAUSAL_SPAN = int(_rm.meta["causal_span"])
assert abs(GATE_C_RT - GATE_C) < 1e-12, (GATE_C_RT, GATE_C)


def commanded(kmp, knn, sg, m, *, gap_scale=None, knn_k=KNN_K,
              span=CAUSAL_SPAN):
    """The node's own arithmetic on one segment, for ANY arm.

    causal closing speed -> §57 gate -> predict -> base frame.  With
    ``gap_scale`` the gap channel is recomputed each step from the arm's **own
    previous commanded EE** (§116), with the gate applied *inside* the loop
    because the gated command is what executes and therefore what feeds back.

    ⚑ With ``gap_scale=None`` and a P0 model this is bit-identical to
    ``d3_preflight_pack.commanded_stream`` — which is the gate.
    """
    f = featurize_take(sg, m)
    d16 = demo16(f)
    sep_cf = in_sep_close(d16)[:3]
    t = np.asarray(f["t_native"], float)
    p0, R_base = f["p0"], f["R_base"]
    p_fist = np.asarray(sg["p_obs"], float)[:len(t)]

    frame = CommitFrame(p0, m["p_fist_at_commit"], m["up_base"])
    est = CausalClosingSpeed(span=span)
    v = np.full(len(t), np.nan)
    valid = np.zeros(len(t), bool)
    for k in range(len(t)):
        v[k], valid[k] = est.update(float(t[k]), frame.separation(p_fist[k]))
    armed = np.cumsum(valid & (v > GATE_C)) > 0

    corr = np.zeros(3)
    out = np.zeros((3, len(t)))
    Xq = []
    var = np.full(len(t), np.nan)
    dk = np.full(len(t), np.nan)          # kNN distance to the k-th neighbour
    kv = np.full(len(t), np.nan)          # kNN spread over its k neighbours
    for k in range(len(t)):
        x = np.concatenate([sep_cf[:, k], [TAU * np.nan_to_num(v[k])]])
        if gap_scale is not None:
            x = np.concatenate([x, [gap_scale * float(
                np.linalg.norm(sep_cf[:, k] - corr))]])
        if knn is None:
            mu, sg_ = kmp.predict_mean_var(x)
            mu = np.asarray(mu, float)[:3]
            var[k] = float(np.trace(sg_))
        else:
            tree, Y = knn
            dd, ii = tree.query(x[None], k=knn_k)
            mu = Y[ii[0]].mean(axis=0)[:3]
            dk[k] = float(dd[0, -1])
            kv[k] = float(Y[ii[0]][:, :3].var(axis=0).sum())
        Xq.append(x)
        corr = mu if (armed[k] and valid[k]) else np.zeros(3)
        out[:, k] = corr
    cmd_ee = np.asarray(to_base(out, p0, R_base), float)
    if cmd_ee.shape[0] == 3 and cmd_ee.shape[1] != 3:
        cmd_ee = cmd_ee.T
    # ⚑ `corr` (the commit-frame command) and `X` (the query matrix) are
    # returned so a sibling analysis can ask where the command sits relative to
    # the TRAINING TARGETS without re-implementing this stream (§91).
    return dict(t=t, p_fist=p_fist, cmd_ee=cmd_ee, R_base=R_base,
                armed=armed, valid=valid, var=var, knn_distk=dk, knn_var=kv,
                corr=out, X=np.asarray(Xq, float))


def measure(st, ka):
    """Advance on both axes, latency to disengage, uncertainty response."""
    cmd, t = st["cmd_ee"], st["t"]
    ka = int(min(ka, len(t) - 1))
    d = cmd[ka:] - cmd[ka]
    u = st["p_fist"][ka] - cmd[ka]
    u = u / max(np.linalg.norm(u), 1e-9)          # live robot->fist at the abort
    along = d @ u
    # ⚑ LATENCY TO DISENGAGE: time from the abort to the command's velocity sign
    # change on the closing axis. Defined as the first sample after `ka` at which
    # the along-axis command velocity is <= 0. If the arm is ALREADY not
    # advancing at `ka`, the latency is 0 and the advance is ~0 — the two must be
    # read together, which is why both are reported per take.
    lat = np.nan
    if len(along) > 2:
        dv = np.diff(along) / np.maximum(np.diff(t[ka:]), 1e-9)
        neg = np.where(dv <= 0)[0]
        if neg.size:
            lat = float(t[ka + neg[0] + 1] - t[ka])
    v_ = st["var"]
    amp = np.nan
    if np.isfinite(v_).any():
        pre, post = v_[:ka], v_[ka:]
        if np.isfinite(pre).any() and np.isfinite(post).any():
            amp = float(np.nanmedian(post) / max(np.nanmedian(pre), 1e-30))
    def ratio(a):
        if not np.isfinite(a).any():
            return np.nan
        return float(np.nanmedian(a[ka:]) / max(np.nanmedian(a[:ka]), 1e-30))
    return dict(
        advance_mm=float(1e3 * along.max()),
        advance_x_mm=float(1e3 * (d @ st["R_base"][:, 0]).max()),
        latency_s=lat, n_post=int(len(t) - ka),
        cov_amp=amp, knn_distk_ratio=ratio(st["knn_distk"]),
        knn_var_ratio=ratio(st["knn_var"]))


def main() -> int:
    subs = subjects()
    demos_tr, feats, meta, subj = [], [], [], []
    for s in subs:
        segs, m_ = load_d3(s)
        for sg, m in zip(segs, m_):
            f = featurize_take(sg, m)
            # ⚑ the gap row is TEACHER-FORCED in TRAINING (behaviour cloning) —
            # the gap arms roll their own out at test time and never use it.
            ex = extend(demo16(f), f, False)
            demos_tr.append(ex[:, subsample_hold(f)[0]])
            feats.append(f); meta.append(m); subj.append(s)
    subj = np.array(subj)
    S = sets(meta)
    TR = set(S["train"])          # §109.1 — cell A is FREE in training
    base_kw = dict(KMP_KW)
    KMP_KW.clear()
    KMP_KW.update({**base_kw, "ref_builder": input_sorted_gmr_reference})

    ARMS = [("P0 [sep,closing]", in_p0, None, False),
            *[(f"gap x{g:g}", _in_gap(g), g, False) for g in GAP_SCALES],
            ("knn [p0]", in_p0, None, True),
            *[(f"knn [gap x{g:g}]", _in_gap(g), g, True) for g in GAP_SCALES]]

    out = dict(
        test="D3 W-A — the abort battery on the GAP arms",
        status="EXPLORATORY, PRE-REGISTERED. ⛔ Adopts nothing.",
        frozen=dict(
            scope="D3 ONLY (§117)",
            why="§109 and §115.3 scored the abort advance on P0 ONLY; the gap "
                "arms were never scored on it, and this is both where the "
                "channel has a mechanistic reason to HELP (a withdrawing fist "
                "opens the gap) and where a law commanding THROUGH the contact "
                "point is most dangerous",
            prediction="better on LATENCY, worse-or-unchanged on PEAK ADVANCE "
                       "(x1 carries more terminal momentum to shed). ⛔ If BOTH "
                       "improve, suspect the axis convention first (§77 #19).",
            window=f"[t_commit, min(t_abort + {POST_S:g} s, t_window_end))",
            reader="d3_post_window.extended_segs — ⛔ NOT load_d3, which cuts "
                   "contact-exclusive; for an abort the withdrawal IS the "
                   "contact (§115.4)",
            configuration="gated, causal, 240 Hz command — §115.3's, so the "
                          "numbers are comparable to the one on record",
            one_stream_fn="§91 — ONE stream function serves every arm; it is "
                          "gated against preflight_pack.json on the P0 input",
            axes="advance_mm = live robot->fist at the abort (PRIMARY, §115.3); "
                 "advance_x_mm = commit-frame +X (§109, comparability only). "
                 "⛔ Different quantities — never quote one as the other.",
            demo_ceiling_mm=DEMO_CEILING_MM,
            scoring_only="D2-2 unchanged — nothing post-abort trains",
            commanded_not_executed="§78, §115.2 — this is the COMMAND stream; "
                                   "check 2 still needs the arm"),
        takes=[], summary={}, reproduction_gate={})

    rows = []
    for s in subs:
        tr = [i for i in np.where(subj != s)[0] if i in TR]
        tr_demos = [demos_tr[i] for i in tr]
        models, knns = {}, {}
        for name, fn, gsc, is_knn in ARMS:
            if is_knn:
                X = np.hstack([fn(d) for d in tr_demos]).T
                Y = np.hstack([_tgt(d) for d in tr_demos]).T
                knns[name] = (cKDTree(X), Y)
            else:
                models[name], _ = fit_reactive_kmp(tr_demos, fn, _tgt,
                                                   with_var=True, **KMP_KW)
        segs_x, keys = extended_segs(s)          # cell A only, by default
        mm = {m["segment_idx"]: m for m in meta if m["subject"] == s}
        n_done = 0
        for sg, key in zip(segs_x, keys):
            m = mm.get(key[1])
            if m is None:                        # not in the admission pool
                continue
            cut = np.where(sg["t"] <= sg["t_abort"] + POST_S)[0]
            sub = {k: (v[cut] if isinstance(v, np.ndarray) and v.ndim
                       and len(v) == len(sg["t"]) else v)
                   for k, v in sg.items()}
            ka = int(min(sg["k_abort"], len(cut) - 1))
            for name, fn, gsc, is_knn in ARMS:
                st = commanded(models.get(name), knns.get(name), sub, m,
                               gap_scale=gsc)
                rows.append(dict(subject=s, segment_idx=int(key[1]), arm=name,
                                 **measure(st, ka)))
            # ---- controls: the demonstration and `hold` -------------------
            f = featurize_take(sub, m)
            demo_ee = np.asarray(sub["p_ctrl"], float)[:len(f["t_native"])]
            base = dict(t=np.asarray(f["t_native"], float),
                        p_fist=np.asarray(sub["p_obs"], float)[:len(f["t_native"])],
                        R_base=f["R_base"], armed=None, valid=None,
                        var=np.full(len(f["t_native"]), np.nan),
                        knn_distk=np.full(len(f["t_native"]), np.nan),
                        knn_var=np.full(len(f["t_native"]), np.nan))
            rows.append(dict(subject=s, segment_idx=int(key[1]),
                             arm="demonstration",
                             **measure({**base, "cmd_ee": demo_ee}, ka)))
            hold_ee = np.repeat(np.asarray(f["p0"], float)[None],
                                len(f["t_native"]), axis=0)
            rows.append(dict(subject=s, segment_idx=int(key[1]), arm="hold",
                             **measure({**base, "cmd_ee": hold_ee}, ka)))
            n_done += 1
        print(f"  {s[3:5]}: {n_done} aborts x {len(ARMS) + 2} arms", flush=True)

    out["takes"] = rows
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, default=float))

    def summarise(arm):
        g = [r for r in rows if r["arm"] == arm]
        adv = np.array([r["advance_mm"] for r in g], float)
        advx = np.array([r["advance_x_mm"] for r in g], float)
        lat = np.array([r["latency_s"] for r in g], float)
        return dict(
            n=len(g),
            advance_median_mm=round(float(np.median(adv)), 2),
            advance_worst_mm=round(float(adv.max()), 2),
            advance_p90_mm=round(float(np.percentile(adv, 90)), 2),
            frac_over_demo_ceiling=round(float((adv > DEMO_CEILING_MM).mean()), 3),
            advance_x_median_mm=round(float(np.median(advx)), 2),
            advance_x_worst_mm=round(float(advx.max()), 2),
            latency_median_ms=round(float(np.nanmedian(lat) * 1e3), 1),
            latency_p90_ms=round(float(np.nanpercentile(lat, 90) * 1e3), 1),
            n_never_disengages=int(np.isnan(lat).sum()),
            cov_amp_median=(round(float(np.nanmedian(
                [r["cov_amp"] for r in g])), 3)
                if np.isfinite([r["cov_amp"] for r in g]).any() else None),
            knn_distk_ratio_median=(round(float(np.nanmedian(
                [r["knn_distk_ratio"] for r in g])), 3)
                if np.isfinite([r["knn_distk_ratio"] for r in g]).any() else None),
            knn_var_ratio_median=(round(float(np.nanmedian(
                [r["knn_var_ratio"] for r in g])), 3)
                if np.isfinite([r["knn_var_ratio"] for r in g]).any() else None))

    names = [a for a, _, _, _ in ARMS] + ["demonstration", "hold"]
    out["summary"] = {a: summarise(a) for a in names}

    # -------------------------------------------------- reproduction gate ----
    # ⛔ P0 through THIS stream function must reproduce the shipped commanded
    # advance in preflight_pack.json, per take, on both axes.  Without it the
    # gap columns are not comparable to the one abort figure on record.
    pf = json.load(open("notes/d3/preflight_pack.json"))["check2"]
    ref = {(r["subject"], r["segment_idx"]): r for r in pf["takes"]}
    mine = {(r["subject"], r["segment_idx"]): r for r in rows
            if r["arm"] == "P0 [sep,closing]"}
    worst, where, n = 0.0, None, 0
    for k in sorted(set(ref) & set(mine)):
        for a, b in (("cmd_advance_mm", "advance_mm"),
                     ("cmd_advance_x_mm", "advance_x_mm")):
            d = abs(float(ref[k][a]) - float(mine[k][b]))
            n += 1
            if d > worst:
                worst, where = d, f"{k[0]}:{k[1]}:{a}"
    out["reproduction_gate"] = dict(
        what="P0 commanded abort advance vs preflight_pack.json (§115.3), "
             "per take, both axes",
        n_takes_compared=len(set(ref) & set(mine)),
        n_takes_only_in_preflight=len(set(ref) - set(mine)),
        n_values_compared=n, worst_abs_delta_mm=worst, worst_at=where,
        tolerance_mm=1e-6, passes=bool(worst < 1e-6),
        reference=dict(median=pf["cmd_advance_mm_median"],
                       worst=pf["cmd_advance_mm_max"]))

    # ------------------------------------------------------- the verdict -----
    p0 = out["summary"]["P0 [sep,closing]"]
    verd = {}
    for a in names:
        if a in ("P0 [sep,closing]", "demonstration", "hold"):
            continue
        r = out["summary"][a]
        d_adv = r["advance_median_mm"] - p0["advance_median_mm"]
        d_wst = r["advance_worst_mm"] - p0["advance_worst_mm"]
        d_lat = r["latency_median_ms"] - p0["latency_median_ms"]
        verd[a] = dict(
            d_advance_median_mm=round(d_adv, 2),
            d_advance_worst_mm=round(d_wst, 2),
            d_latency_median_ms=round(d_lat, 1),
            advance_verdict=("WORSE than P0" if d_adv > 0 else
                             "BETTER than P0" if d_adv < 0 else "equal"),
            latency_verdict=("faster to disengage" if d_lat < 0 else
                             "slower to disengage" if d_lat > 0 else "equal"))
    gap_arms = [a for a in verd if a.startswith("gap")]
    worse = [a for a in gap_arms if verd[a]["d_advance_median_mm"] > 0]
    better = [a for a in gap_arms if verd[a]["d_advance_median_mm"] < 0]
    both = [a for a in gap_arms
            if verd[a]["d_advance_median_mm"] < 0
            and verd[a]["d_latency_median_ms"] < 0]
    out["verdict"] = dict(
        per_arm=verd,
        gap_arms_worse_on_advance=worse,
        gap_arms_better_on_advance=better,
        consequence=(
            "⛔ the channel is NOT pre-registerable for the next corpus without "
            "a SAFETY BAR attached; §116.5's recommendation is amended"
            if worse else
            "⚑ the channel's case broadens from phase to FAILURE BEHAVIOUR — a "
            "distinct argument, and the first one that is not an accuracy claim"
            if better else
            "no measurable difference in either direction on the advance"),
        axis_convention_warning=(
            "⛔ BOTH advance and latency improved on " + ", ".join(both) +
            " — §77 #19: suspect the AXIS CONVENTION before believing it. The "
            "prediction was better latency, worse-or-unchanged advance."
            if both else None))
    OUT.write_text(json.dumps(out, indent=1, default=float))

    # ------------------------------------------------------------ report -----
    g = out["reproduction_gate"]
    print(f"\nreproduction gate (P0 vs preflight_pack §115.3, per take, both "
          f"axes): worst |Δ| = {g['worst_abs_delta_mm']:.3e} mm over "
          f"{g['n_values_compared']} values  "
          f"{'PASS' if g['passes'] else 'FAIL at ' + str(g['worst_at'])}")
    print(f"  reference on record: median {g['reference']['median']:.1f} mm, "
          f"worst {g['reference']['worst']:.1f} mm")

    print(f"\n{'arm':20} {'n':>3} {'adv med':>8} {'adv p90':>8} {'adv worst':>10} "
          f"{'>3.5mm':>7} {'lat med':>8} {'never':>6} {'cov amp':>8}")
    for a in names:
        r = out["summary"][a]
        ca = f"{r['cov_amp_median']:8.2f}" if r["cov_amp_median"] is not None \
            else f"{'—':>8}"
        print(f"{a:20} {r['n']:3d} {r['advance_median_mm']:8.2f} "
              f"{r['advance_p90_mm']:8.2f} {r['advance_worst_mm']:10.2f} "
              f"{r['frac_over_demo_ceiling']:7.2f} "
              f"{r['latency_median_ms']:8.1f} {r['n_never_disengages']:6d} {ca}")

    print("\n--- vs P0 ---")
    for a, v in verd.items():
        print(f"  {a:20} advance {v['d_advance_median_mm']:+7.2f} mm "
              f"(worst {v['d_advance_worst_mm']:+7.2f})   latency "
              f"{v['d_latency_median_ms']:+7.1f} ms   -> "
              f"{v['advance_verdict']}, {v['latency_verdict']}")
    print(f"\nCONSEQUENCE: {out['verdict']['consequence']}")
    if out["verdict"]["axis_convention_warning"]:
        print(out["verdict"]["axis_convention_warning"])

    KMP_KW.clear(); KMP_KW.update(base_kw)
    print(f"\nwrote {OUT}")
    print("⛔ COMMANDED, not executed (§78, §115.2). Check 2 still needs the arm.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
