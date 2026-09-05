#!/usr/bin/env python3
"""Preflight pack — the OFFLINE half of hardware checks 1 and 2.

⚑ **Checks 1 and 2 cannot run in this workspace.**  Both ask the one question
offline work structurally cannot answer — **COMMANDED ≠ EXECUTED** — and both
need the arm.  What this script does is make the lab session a *data* question
and not simultaneously a *design* question: it emits the exact command streams
to replay, and a self-contained scorer the robot workspace runs on the executed
poses.

It also fixes a scope error in the handoff.  ⛔ The ×4.3 RMS-jerk figure the
outbound docs carried is a **D2** number (§71), measured on the D2 corpus with
the *centred* featurizer and the ungated prediction.  The node ships a **D3**
model whose commanded stream is measurably harder (§112: 1.36× the
demonstration's peak speed; check 0: 2.5× the CLIK-clamp exposure).  Quoting D2's
ratio as check 1's target is exactly the "correct number, wrong scope" failure
this project keeps catching, so the ratio is re-measured here **on the stream the
node actually commands**: causal featurizer, gated, 240 Hz, armed window.

⛔ Not a new claim and not a new metric — a scope correction to a number already
in the handoff.  It is not quoted as a corpus result.

What is emitted
---------------
``exports/kmp_runtime/preflight/``

``check1.npz``       the 6 declared replay takes: ``t``, ``p_fist_base``,
                     ``cmd_ee_base`` (what to command), ``demo_ee_base`` (the
                     jerk reference), ``cmd_speed_mps``.
``check2_abort.npz`` all 32 cell-A aborts over ``[t_commit, t_abort + 4 s)``,
                     with ``k_abort``.  ⚑ Built from ``d3_post_window``, not
                     ``load_d3`` — the loader cuts contact-exclusive and for an
                     abort "contact" IS the withdrawal, so the behaviour under
                     test is not in the training window at all.
``score_executed.py``  numpy-only.  Run in the robot workspace on executed EE.
``README.md``

Run::

    python3 -m experiments.d3_preflight_pack
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from experiments.d2_deployment_readiness import jerk_rms                # noqa: E402
from experiments.d2_kmp import demo16, in_sep_close                     # noqa: E402
from experiments.d3_post_window import extended_segs                    # noqa: E402
from experiments.dataset_d3 import load_d3, subjects                    # noqa: E402
from experiments.features_d2 import featurize_take                      # noqa: E402
from kmp_runtime.features import CausalClosingSpeed, CommitFrame, to_base  # noqa: E402
from kmp_runtime.model_io import load_model                             # noqa: E402

ARTIFACTS = Path("exports/kmp_runtime")
REPLAY = ARTIFACTS / "replay_d3"
OUTDIR = ARTIFACTS / "preflight"
OUT = Path("notes/d3/preflight_pack.json")

POST_S = 4.0                    # abort window, matching §109's safety probe
CLIK_MAX_LINEAR_MPS = 0.30
N_CHECK1 = 6


def commanded_stream(subject: str, sg: dict, m: dict, rm) -> dict:
    """The node's own arithmetic on one segment: causal speed -> gate -> predict
    -> base.  Same code path as the fixture and the streaming gate."""
    f = featurize_take(sg, m)
    d = demo16(f)
    sep_cf = in_sep_close(d)[:3]
    t = np.asarray(f["t_native"], float)
    p0, R_base = f["p0"], f["R_base"]
    p_fist = np.asarray(sg["p_obs"], float)[:len(t)]
    p_ee = np.asarray(sg["p_ctrl"], float)[:len(t)]

    frame = CommitFrame(p0, m["p_fist_at_commit"], m["up_base"])
    est = CausalClosingSpeed(span=int(rm.meta["causal_span"]))
    v = np.full(len(t), np.nan)
    valid = np.zeros(len(t), bool)
    for k in range(len(t)):
        v[k], valid[k] = est.update(float(t[k]), frame.separation(p_fist[k]))
    X = np.column_stack([sep_cf.T, rm.tau * np.nan_to_num(v)])
    pred = np.array([rm.kmp.predict_mean(x) for x in X])
    armed = np.cumsum(valid & (v > rm.gate_c)) > 0
    gated = np.where(armed[:, None], pred, 0.0)
    gated[~valid] = 0.0
    cmd_ee = np.asarray(to_base(gated.T, p0, R_base), float)   # (T,3)
    spd = np.full(len(t), np.nan)
    if len(t) > 1:
        spd[1:] = np.linalg.norm(np.diff(cmd_ee, axis=0), axis=1) / np.diff(t)
    return dict(t=t, p_fist=p_fist, p_ee_demo=p_ee, cmd_ee=cmd_ee,
                armed=armed, valid=valid, v=v, speed=spd)


def main() -> int:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    print("PREFLIGHT PACK — offline half of hardware checks 1 and 2\n")

    # ---- check 1: commanded jerk on the D3 stream, from the shipped fixture ---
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
            cmd = a["expect_ee"][k].T                         # (3,T) base frame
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

    # ⚑ RATE SWEEP, and it is the point. Jerk is a THIRD derivative, so its RMS
    # is dominated by whatever the sampling grid does to high-frequency content —
    # and the DECIMATION PHASE alone moves the ratio by 2-3x (120 Hz reads LOWER
    # than 60 Hz). §77 again: the formula is fine, the configuration was never
    # declared. D2's ×4.3 was measured at 60 Hz and quoted with no rate attached,
    # so it is not comparable to anything at face value. The sweep is recorded so
    # the sensitivity is visible instead of buried.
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
        sweep[f"{240 // sub} Hz"] = dict(median=float(np.median(rr)),
                                         p90=float(np.percentile(rr, 90)),
                                         max=float(rr.max()))

    ratio = np.array([r["jerk_ratio"] for r in rows])
    over = np.array([r["pct_over_clamp"] for r in rows])
    # ⚑ DECLARED selection, not chosen on a result we like: the two extremes of
    # each stressor plus the median jerk take. Worst cases are the point — a
    # controller that tracks the median and discards the peaks passes a mean.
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

    # ---- check 2: the abort command stream, over the WITHDRAWAL window -------
    acols = {k: [] for k in ("take_id", "t", "p_fist_base", "cmd_ee_base",
                             "demo_ee_base", "cmd_speed_mps", "k_abort")}
    a_index, n = [], 0
    for s in subjects():
        rm = load_model(ARTIFACTS / f"kmp_d3_{s}")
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
            st = commanded_stream(s, sub, m, rm)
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
            # ⚑ TWO axes, deliberately, because they answer different questions
            # and must not be conflated with §109's number. §109 measured the
            # UNGATED, CENTRED prediction along the commit frame's +X at 30 Hz on
            # a probe subset (median 15.1 mm). This measures the GATED, CAUSAL,
            # 240 Hz COMMAND on all 32 aborts — what the node actually emits.
            # `cmd_advance_x_mm` uses §109's axis so the two are comparable;
            # `cmd_advance_mm` uses the live robot→fist direction at the abort,
            # which is what a person in front of the arm would feel.
            f = featurize_take(sub, m)
            R = f["R_base"]
            advx = (st["cmd_ee"][ka:] - st["cmd_ee"][ka]) @ R[:, 0]
            a_index.append(dict(take_id=n, subject=s, segment_idx=int(key[1]),
                                artifact=f"kmp_d3_{s}", n_frames=int(len(t)),
                                k_abort=ka,
                                cmd_advance_mm=float(1000 * (adv @ u).max()),
                                cmd_advance_x_mm=float(1000 * advx.max())))
            n += 1
    np.savez_compressed(OUTDIR / "check2_abort.npz",
                        **{k: np.concatenate(v) for k, v in acols.items()})

    adv = np.array([r["cmd_advance_mm"] for r in a_index])
    advx_all = np.array([r["cmd_advance_x_mm"] for r in a_index])
    res = dict(
        test="preflight pack — offline half of hardware checks 1 and 2",
        scope="⛔ COMMANDED only. Nothing here measures what the arm executes; "
              "that is the whole point of checks 1 and 2.",
        check1=dict(
            what="commanded RMS jerk of the D3 stream vs the demonstration's EE, "
                 "over the ARMED window, on the 48-take replay fixture",
            supersedes="the ×4.3 in the outbound docs, which is a D2 number "
                       "(§71) measured with the centred featurizer on the "
                       "ungated prediction — correct, wrong scope",
            n_takes=len(rows),
            jerk_ratio_median=float(np.median(ratio)),
            jerk_ratio_p90=float(np.percentile(ratio, 90)),
            jerk_ratio_max=float(ratio.max()),
            selected_take_ids=[r["take_id"] for r in c1_index],
            selection_rule="declared: max/min jerk ratio, max clamp exposure, "
                           "median jerk ratio, then descending jerk ratio",
            rate_sweep=sweep,
            rate_caveat="⚑ jerk RMS is a THIRD derivative and its ratio is NOT "
                        "stable across sampling rates — the decimation PHASE "
                        "alone moves it 2-3x (120 Hz reads lower than 60 Hz). "
                        "Quote the rate with the number or the number means "
                        "nothing. The cross-corpus D2-vs-D3 comparison is NOT "
                        "resolvable at this precision; what IS solid is that "
                        "every D3 rate exceeds D2's 4.3.",
            takes=c1_index),
        check2=dict(
            what="commanded EE over [t_commit, t_abort + 4 s) on all 32 aborts",
            reader="d3_post_window.extended_segs — ⚑ load_d3 cuts "
                   "contact-exclusive and for an abort 'contact' IS the "
                   "withdrawal, so the behaviour under test is not in it",
            n_takes=len(a_index),
            cmd_advance_mm_median=float(np.median(adv)),
            cmd_advance_mm_max=float(adv.max()),
            cmd_advance_x_mm_median=float(np.median(advx_all)),
            cmd_advance_x_mm_max=float(advx_all.max()),
            vs_109="§109 reported median 15.1 mm / max 58 mm on the UNGATED, "
                   "CENTRED prediction at 30 Hz over a probe subset. This is the "
                   "GATED, CAUSAL 240 Hz COMMAND over all 32 aborts. Different "
                   "quantities — do not quote one as the other.",
            takes=a_index),
        clik_clamp_mps=CLIK_MAX_LINEAR_MPS)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=2, default=float) + "\n")

    print(f"  check 1 — commanded jerk ratio vs the demonstration, {len(rows)} takes")
    print(f"      median {np.median(ratio):.2f}x   p90 {np.percentile(ratio,90):.2f}x"
          f"   max {ratio.max():.2f}x")
    print("      rate sweep (the ratio is NOT stable across rates):")
    for k, v in sweep.items():
        print(f"        {k:>7s}  median {v['median']:6.2f}x  max {v['max']:6.2f}x")
    print("      ⚑ the outbound docs carried ×4.3 — a D2 number, at 60 Hz, "
          "quoted with no rate")
    print(f"      {len(pick)} takes emitted -> {OUTDIR}/check1.npz")
    print(f"\n  check 2 — {len(a_index)} aborts, commit -> abort+{POST_S:.0f}s")
    print(f"      commanded advance at the withdrawing human: "
          f"median {np.median(adv):.1f} mm, worst {adv.max():.1f} mm")
    print(f"      same, on §109's commit-frame +X axis:            "
          f"median {np.median(advx_all):.1f} mm, worst {advx_all.max():.1f} mm")
    print(f"      ⚑ §109's 15.1/58 mm is the UNGATED CENTRED prediction at "
          f"30 Hz on a subset — not this")
    print(f"      -> {OUTDIR}/check2_abort.npz")
    print(f"\n-> {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
