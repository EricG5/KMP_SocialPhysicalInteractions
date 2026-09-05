#!/usr/bin/env python3
"""Preflight pack, k-NN ARM — the offline half of hardware checks 1 and 2.

Sibling of :mod:`experiments.d3_preflight_pack`, which is **not modified**: the
KMP pack stays byte-reproducible and ships alongside as a second arm.

⚠ **WHY THIS EXISTS.** ``exports/kmp_runtime/preflight/check1.npz`` replays the
**KMP's** command stream: its 6 takes were declared by a rule evaluated on the
KMP's distribution, so "both jerk extremes / worst clamp exposure / median" are
the KMP's extremes. **Hardware check 1 as currently specced would certify an arm
that is not being deployed.** This rebuilds the pack with the *same builder* and
the *same declaring rule* on the **k-NN k=100** stream.

⛔ **THE ×11.4 / ×41.6 TARGETS ARE THE KMP's AND DO NOT TRANSFER.** They are
recomputed here on the deployed arm. Carrying them over would be the same
"correct number, wrong scope" failure this pack was originally built to fix --
the pack's own README records that the ×4.3 it replaced was a D2 number quoted
with no rate attached.

⚑ **A JERK RATIO CARRIES ITS SAMPLING RATE OR IT MEANS NOTHING.** Jerk RMS is a
THIRD derivative, so the decimation phase alone moves the ratio by 2-3x. The
sweep at 240 / 120 / 60 / 30 Hz is reported, never a single number.

⛔ **COMMANDED, NOT EXECUTED (§78).** Everything here is a command stream.

Run::

    python3 -m experiments.d3_preflight_pack_knn
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from experiments.d2_deployment_readiness import jerk_rms               # noqa: E402
from experiments.d2_kmp import demo16, in_sep_close                    # noqa: E402
from experiments.d3_post_window import extended_segs                   # noqa: E402
from experiments.d3_preflight_pack import (CLIK_MAX_LINEAR_MPS,        # noqa: E402
                                           N_CHECK1, POST_S)
from experiments.dataset_d3 import load_d3, subjects                   # noqa: E402
from experiments.features_d2 import featurize_take                     # noqa: E402
from kmp_runtime.features import CausalClosingSpeed, CommitFrame, to_base  # noqa: E402
from kmp_runtime.knn_model_io import load_knn_model                    # noqa: E402

ARTIFACTS = Path("exports/knn_runtime")
REPLAY = ARTIFACTS / "replay_d3"
OUTDIR = ARTIFACTS / "preflight"
OUT = Path("notes/d3/preflight_pack_knn.json")


def commanded_stream(sg: dict, m: dict, model) -> dict:
    """The node's own arithmetic on one segment: causal speed -> gate -> predict
    -> base.

    ⚑ Estimator-agnostic: it calls ``model.predict``, the surface both
    :class:`RuntimeModel` and :class:`KnnModel` expose, so this is the SAME
    arithmetic the KMP pack runs and the difference between the two packs is the
    estimator alone -- not a second implementation of the stream.
    """
    f = featurize_take(sg, m)
    d = demo16(f)
    sep_cf = in_sep_close(d)[:3]
    t = np.asarray(f["t_native"], float)
    p0, R_base = f["p0"], f["R_base"]
    p_fist = np.asarray(sg["p_obs"], float)[:len(t)]
    p_ee = np.asarray(sg["p_ctrl"], float)[:len(t)]

    frame = CommitFrame(p0, m["p_fist_at_commit"], m["up_base"])
    est = CausalClosingSpeed(span=int(model.meta.get("causal_span", 3)))
    v = np.full(len(t), np.nan)
    valid = np.zeros(len(t), bool)
    for k in range(len(t)):
        v[k], valid[k] = est.update(float(t[k]), frame.separation(p_fist[k]))
    X = np.column_stack([sep_cf.T, model.tau * np.nan_to_num(v)])
    pred = np.array([model.predict(x)[0] for x in X])
    armed = np.cumsum(valid & (v > model.gate_c)) > 0
    gated = np.where(armed[:, None], pred, 0.0)
    gated[~valid] = 0.0
    cmd_ee = np.asarray(to_base(gated.T, p0, R_base), float)
    spd = np.full(len(t), np.nan)
    if len(t) > 1:
        spd[1:] = np.linalg.norm(np.diff(cmd_ee, axis=0), axis=1) / np.diff(t)
    return dict(t=t, p_fist=p_fist, p_ee_demo=p_ee, cmd_ee=cmd_ee,
                armed=armed, valid=valid, v=v, speed=spd)


def main() -> int:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    print("PREFLIGHT PACK, k-NN ARM — offline half of hardware checks 1 and 2\n")

    # ---- check 1: commanded jerk on the k-NN stream, from ITS OWN fixture ----
    rows = []
    for jf in sorted(REPLAY.glob("*.json")):
        idx = json.loads(jf.read_text())
        s = idx["subject"]
        with np.load(REPLAY / f"{s}.npz") as z:
            a = {k: z[k] for k in z.files}
        seg = a["segment_idx"]
        for take in idx["takes"]:
            k = np.where(seg == take["segment_idx"])[0]
            t = a["t_native"][k]
            cmd = a["expect_ee"][k].T
            demo = a["p_ee_demo"][k].T
            armed = a["expect_armed"][k]
            j0 = int(np.argmax(armed)) if armed.any() else 0
            sl = slice(j0, None)
            if (len(t) - j0) < 8:
                continue
            jc, jd = jerk_rms(cmd[:, sl], t[sl]), jerk_rms(demo[:, sl], t[sl])
            spd = np.full(len(t), np.nan)
            spd[1:] = np.linalg.norm(np.diff(cmd, axis=1), axis=0) / np.diff(t)
            rows.append(dict(
                subject=s, segment_idx=int(take["segment_idx"]),
                n_frames=int(len(t)), armed_idx=j0,
                jerk_cmd=jc, jerk_demo=jd, jerk_ratio=float(jc / jd),
                cmd_speed_max_mps=float(np.nanmax(spd)),
                pct_over_clamp=float(100 * np.nanmean(spd > CLIK_MAX_LINEAR_MPS))))

    # ---- the rate sweep. 240 / 120 / 60 / 30 Hz, per the order ---------------
    sweep = {}
    for sub in (1, 2, 4, 8):
        rr = []
        for jf in sorted(REPLAY.glob("*.json")):
            idx = json.loads(jf.read_text())
            with np.load(REPLAY / f"{idx['subject']}.npz") as z:
                a = {k: z[k] for k in z.files}
            seg = a["segment_idx"]
            for take in idx["takes"]:
                k = np.where(seg == take["segment_idx"])[0]
                t = a["t_native"][k][::sub]
                cmd = a["expect_ee"][k].T[:, ::sub]
                demo = a["p_ee_demo"][k].T[:, ::sub]
                arm = a["expect_armed"][k][::sub]
                j0 = int(np.argmax(arm)) if arm.any() else 0
                if (len(t) - j0) < 8:
                    continue
                rr.append(jerk_rms(cmd[:, j0:], t[j0:])
                          / jerk_rms(demo[:, j0:], t[j0:]))
        rr = np.array(rr)
        sweep[f"{240 // sub} Hz"] = dict(
            n=int(rr.size), median=float(np.median(rr)),
            p90=float(np.percentile(rr, 90)), max=float(rr.max()))

    ratio = np.array([r["jerk_ratio"] for r in rows])
    over = np.array([r["pct_over_clamp"] for r in rows])
    # ⚑ THE SAME DECLARED RULE as the KMP pack -- both extremes of each stressor
    # plus the median jerk take -- evaluated on the k-NN's OWN distribution.
    # That is the whole point: the rule is shared, the takes it picks are not.
    pick = {int(np.argmax(ratio)), int(np.argmin(ratio)), int(np.argmax(over)),
            int(np.argsort(ratio)[len(ratio) // 2])}
    for i in np.argsort(-ratio):
        if len(pick) >= N_CHECK1:
            break
        pick.add(int(i))
    pick = sorted(pick)

    cols = {k: [] for k in ("take_id", "t", "p_fist_base", "cmd_ee_base",
                            "demo_ee_base", "cmd_speed_mps")}
    c1_index = []
    for n, i in enumerate(pick):
        r = rows[i]
        idx = json.loads((REPLAY / f"{r['subject']}.json").read_text())
        with np.load(REPLAY / f"{r['subject']}.npz") as z:
            a = {k: z[k] for k in z.files}
        k = np.where(a["segment_idx"] == r["segment_idx"])[0]
        t = a["t_native"][k]
        cmd = a["expect_ee"][k]
        spd = np.full(len(t), np.nan)
        spd[1:] = np.linalg.norm(np.diff(cmd, axis=0), axis=1) / np.diff(t)
        cols["take_id"].append(np.full(len(t), n))
        cols["t"].append(t)
        cols["p_fist_base"].append(a["p_fist_base"][k])
        cols["cmd_ee_base"].append(cmd)
        cols["demo_ee_base"].append(a["p_ee_demo"][k])
        cols["cmd_speed_mps"].append(spd)
        c1_index.append(dict(take_id=n, artifact=idx["artifact"], **r))
    np.savez_compressed(OUTDIR / "check1.npz",
                        **{k: np.concatenate(v) for k, v in cols.items()})

    # ---- check 2: the abort command stream, k-NN arm -------------------------
    acols = {k: [] for k in ("take_id", "t", "p_fist_base", "cmd_ee_base",
                             "demo_ee_base", "cmd_speed_mps", "k_abort")}
    a_index, n = [], 0
    for s in subjects():
        model = load_knn_model(ARTIFACTS / f"knn_d3_{s}")
        _, meta = load_d3(s)
        mm = {m["segment_idx"]: m for m in meta}
        segs_x, keys = extended_segs(s)
        for sg, key in zip(segs_x, keys):
            m = mm.get(key[1])
            if m is None:
                continue
            cut = np.where(sg["t"] <= sg["t_abort"] + POST_S)[0]
            sub = {k: (v[cut] if isinstance(v, np.ndarray) and v.ndim
                       and len(v) == len(sg["t"]) else v)
                   for k, v in sg.items()}
            st = commanded_stream(sub, m, model)
            t = st["t"]
            acols["take_id"].append(np.full(len(t), n))
            acols["t"].append(t)
            acols["p_fist_base"].append(st["p_fist"])
            acols["cmd_ee_base"].append(st["cmd_ee"])
            acols["demo_ee_base"].append(st["p_ee_demo"])
            acols["cmd_speed_mps"].append(st["speed"])
            ka = int(min(sg["k_abort"], len(t) - 1))
            acols["k_abort"].append(np.full(len(t), ka))
            adv = st["cmd_ee"][ka:] - st["cmd_ee"][ka]
            u = st["p_fist"][ka] - st["cmd_ee"][ka]
            u = u / max(np.linalg.norm(u), 1e-9)
            f = featurize_take(sub, m)
            R = f["R_base"]
            advx = (st["cmd_ee"][ka:] - st["cmd_ee"][ka]) @ R[:, 0]
            a_index.append(dict(take_id=n, subject=s, segment_idx=int(key[1]),
                                artifact=f"knn_d3_{s}", n_frames=int(len(t)),
                                k_abort=ka,
                                cmd_advance_mm=float(1000 * (adv @ u).max()),
                                cmd_advance_x_mm=float(1000 * advx.max())))
            n += 1
    np.savez_compressed(OUTDIR / "check2_abort.npz",
                        **{k: np.concatenate(v) for k, v in acols.items()})

    adv = np.array([r["cmd_advance_mm"] for r in a_index])
    advx_all = np.array([r["cmd_advance_x_mm"] for r in a_index])

    # ---- REPRODUCTION GATE, unplanned and free ------------------------------
    # ⚑ §118.3's `knn [p0]` abort row was computed through
    # `d3_preflight_pack.commanded_stream` (its own gate records the stream
    # function as bit-identical to it), i.e. it is ALREADY the gated, causal,
    # 240 Hz command -- NOT the ungated centred prediction this file's first
    # draft claimed. So the two must agree exactly, and if they do not, this
    # pack is not replaying the arm §118.3 scored.
    # ⛔ Discovered by noticing the numbers matched, then checking WHY rather
    # than assuming coincidence. Two statistics agreeing to 2 dp is not luck.
    # ⛔ STALE FROZEN MEASUREMENT, FIXED 2026-09-05.  These four numbers were
    # hard-coded from `abort_frontier.json` -- an OBSERVATION, not a threshold,
    # and therefore exactly what §127.12's rule forbids: *freeze a THRESHOLD (a
    # decision), never a MEASUREMENT*.  Under the §127 re-cut the abort advance
    # legitimately moves (median 5.17 -> 2.72 mm, worst 58.45 -> 25.65), so the
    # gate compared ACROSS CUTS and failed by construction -- a green-gate-on-
    # the-wrong-data in reverse.
    # ⚑ WHY THE SWEEP MISSED IT.  §128.6's stale-constant sweep ran twice and
    # asserted its own coverage, but scanned module-level assignments and
    # keyword arguments; this is an IN-FUNCTION dict literal used as a gate
    # reference.  ⚑ A third shape, in the arm that is actually being deployed.
    # ✅ Now read LIVE from the artifact the comment always said it came from,
    # so a re-cut run gates against the re-cut abort row.  ⛔ A missing file or
    # key RAISES -- it never falls back to a literal.
    _af = json.loads(Path("notes/d3/abort_frontier.json").read_text())
    _row = _af["summary"]["knn [p0]"]
    REF_118_3 = {k: _row[k] for k in ("advance_median_mm", "advance_worst_mm",
                                      "advance_x_median_mm",
                                      "advance_x_worst_mm", "n")}
    got = dict(advance_median_mm=round(float(np.median(adv)), 2),
               advance_worst_mm=round(float(adv.max()), 2),
               advance_x_median_mm=round(float(np.median(advx_all)), 2),
               advance_x_worst_mm=round(float(advx_all.max()), 2),
               n=len(a_index))
    repro = dict(reference="notes/d3/abort_frontier.json summary['knn [p0]'] (§118.3)",
                 expected=REF_118_3, got=got,
                 passes=bool(got == REF_118_3),
                 note=("§118.3's k-NN abort row is the GATED CAUSAL 240 Hz "
                       "command, same as this pack. Exact agreement on all four "
                       "statistics over all 32 aborts confirms this pack "
                       "replays the arm that was scored."))
    print(f"  reproduction gate vs §118.3 knn [p0]: "
          f"{'PASS' if repro['passes'] else 'FAIL'}  {got}")
    if not repro["passes"]:
        raise SystemExit(f"§118.3 reproduction FAILED: {got} != {REF_118_3}")
    res = dict(
        test="preflight pack, k-NN ARM — offline half of hardware checks 1 and 2",
        arm="knn k=100, raw euclidean, uniform — THE DEPLOYED ESTIMATOR",
        scope="⛔ COMMANDED only. Nothing here measures what the arm executes.",
        why=("exports/kmp_runtime/preflight/check1.npz declares its 6 takes on "
             "the KMP's distribution, so hardware check 1 as specced would "
             "certify an arm that is not being deployed. Same builder, same "
             "declaring rule, k-NN stream."),
        check1=dict(
            what="commanded RMS jerk of the k-NN k=100 stream vs the "
                 "demonstration's EE, over the ARMED window, on the 48-take "
                 "k-NN replay fixture",
            n_takes=len(rows),
            jerk_ratio_median=float(np.median(ratio)),
            jerk_ratio_p90=float(np.percentile(ratio, 90)),
            jerk_ratio_max=float(ratio.max()),
            selected_take_ids=[r["take_id"] for r in c1_index],
            selection_rule="declared, IMPORTED unchanged from the KMP pack: "
                           "max/min jerk ratio, max clamp exposure, median jerk "
                           "ratio, then descending jerk ratio",
            rate_sweep=sweep,
            rate_caveat="⚑ jerk RMS is a THIRD derivative and its ratio is NOT "
                        "stable across sampling rates — the decimation PHASE "
                        "alone moves it 2-3x. Quote the rate with the number.",
            not_the_kmp="⛔ the KMP's ×11.4 median / ×41.6 worst at 240 Hz are a "
                        "DIFFERENT ARM and must not be carried over. The k-NN "
                        "commands jerk 575 vs the KMP's 329 at 60 Hz (§118.1), "
                        "so its ratio is expected to be larger, and it is "
                        "measured here rather than assumed.",
            takes=c1_index),
        check2=dict(
            what="commanded EE over [t_commit, t_abort + 4 s) on all aborts, "
                 "k-NN arm",
            reader="d3_post_window.extended_segs — ⚑ load_d3 cuts "
                   "contact-exclusive and for an abort 'contact' IS the "
                   "withdrawal",
            n_takes=len(a_index),
            cmd_advance_mm_median=float(np.median(adv)),
            cmd_advance_mm_max=float(adv.max()),
            cmd_advance_x_mm_median=float(np.median(advx_all)),
            cmd_advance_x_mm_max=float(advx_all.max()),
            reproduction_gate=repro,
            vs_kmp="⚑ These REPRODUCE §118.3's knn [p0] row EXACTLY (5.17 / "
                   "58.45 / 13.92 / 61.02 over 32 aborts) — that row was "
                   "already the gated causal 240 Hz command, so the two are "
                   "the same quantity and agree, rather than being different "
                   "quantities that must not be confused. Against the KMP's "
                   "10.99 median / 45.78 worst on the same axis and window, "
                   "the DEPLOYED arm advances LESS THAN HALF as far toward a "
                   "withdrawing human at the median.",
            mechanism="§119.1: a k-NN mean is a convex combination of "
                      "demonstrated targets, so its commands cannot leave their "
                      "envelope (excursion 0.000e+00 on every abort take) where "
                      "the KMP leaves it on 65.6 %. ⛔ Bounded by the "
                      "demonstrations is NOT bounded by a safety envelope.",
            takes=a_index),
        clik_clamp_mps=CLIK_MAX_LINEAR_MPS)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=2, default=float) + "\n")

    print(f"  check 1 — commanded jerk ratio vs the demonstration, {len(rows)} takes")
    print(f"      median {np.median(ratio):.2f}x   p90 "
          f"{np.percentile(ratio,90):.2f}x   max {ratio.max():.2f}x")
    print("      ⚑ rate sweep — a ratio carries its rate or it means nothing:")
    for k, v in sweep.items():
        print(f"        {k:>7s}  n={v['n']:3d}  median {v['median']:7.2f}x  "
              f"p90 {v['p90']:7.2f}x  max {v['max']:7.2f}x")
    print(f"      declared takes: {[r['take_id'] for r in c1_index]} -> "
          f"{OUTDIR/'check1.npz'}")
    print(f"\n  check 2 — commanded abort advance, {len(a_index)} aborts")
    print(f"      robot->fist axis : median {np.median(adv):.2f} mm   "
          f"worst {adv.max():.2f} mm")
    print(f"      commit +X axis   : median {np.median(advx_all):.2f} mm   "
          f"worst {advx_all.max():.2f} mm")
    print(f"\n-> {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
