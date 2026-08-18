"""Queue item 2 — the input ablation scored on the **H cell** specifically.

W5 scored ``[sep]`` vs ``[sep, closing]`` **pooled across all cells**.  The test
`CLAUDE.md` actually pre-registers for hesitations is two-part, and only the
second half has ever been run:

* **(a) in-training** — *can the map represent hold/go at all?*  Metric = EE
  speed during the hesitation ÷ EE speed at **matched separation** on
  non-hesitation takes.  **1.0 = no differentiation; pass at ≤ 0.5.**
* **(b) held-out** — *does the velocity channel generalize to interruptions it
  never saw?*  Fit with every H take removed, score on the H takes.

On D1 only (b) ran and it was **void, because (a) was never true**: the operator
never demonstrated the differentiation, so the EE sat at ~0.10 m/s through the
whole hold and hesitation and hold/go looked identical on the output.  A low
error there was insensitivity, not generalization.  D2's operator was instructed
to stop when the fist stops, so **this is the first corpus on which (a) is
answerable** — and it is the sharpest remaining pre-registered probe of whether
the map carries reactive content beyond the position/timing result.

Why the ratio is computed on the DEMONSTRATION first
-----------------------------------------------------
The pre-registered metric is a property of a *trajectory*, not of a model, so it
is computed identically for four rows:

* ``demo``              — the recorded EE.  **This is the D1-void half**: if the
  demonstration does not differentiate, nothing downstream can, and every model
  row below is uninterpretable in exactly the way D1's was.
* ``kmp [sep,closing]`` — the frozen D2 input spec.
* ``kmp [sep]``         — the ablation.  At a hesitation the separation is
  momentarily static while the correct output differs, so **position alone is
  multi-valued by construction** and this arm is predicted not to differentiate.
* ``dist``              — the 1-D lookup on separation.  Cannot differentiate at
  any resolution, by construction; carried as the floor the ablation should meet.

The post-launch restriction, and why it is not optional
-------------------------------------------------------
The ratio is **0/0 and meaningless while the CA is still holding at commit** —
the protocol has the robot sit still until the human is approaching, so a
hesitation that lands before ``ca_launch`` has a numerator and a matched
denominator that are both ~0.  Frames are therefore restricted to
``idx >= ca_launch_idx`` and the surviving take count is reported per cue point.
**A take with no post-launch hesitation frames is excluded and counted, never
imputed** — the same censoring discipline the arrival metric uses.

Matched separation
-------------------
For each surviving hesitation frame, the denominator is the mean EE speed over
frames of the **same subject's non-H takes** whose separation lies within
``SEP_TOL_MM`` of that frame's, themselves restricted to post-launch.  Matching
on separation is what makes the comparison about hold/go rather than about
distance: without it the numerator is drawn from a pause and the denominator
from wherever the other takes happened to be.

Thresholds are frozen in this file and copied into the output JSON.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from eval import d1_metrics as M
from experiments.d1_kmp import SUB, _tgt, comparators
from experiments.d2_baselines import demo12_d2
from experiments.d2_kmp import KMP_KW, demo16, in_sep, in_sep_close
from experiments.dataset_d2 import load_d2
from experiments.features_d2 import (HOLD_SPEED_MPS, featurize_take, onsets,
                                     subsample_hold)
from kmp_core.reactive import fit_reactive_kmp

OUT = "notes/d2/hesitation.json"
SUBJECTS = ("D2_01", "D2_02", "D2_03", "D2_04", "D2_05")

# ---- FROZEN BEFORE RUNNING (item 2 is pre-registered; the bar is CLAUDE.md's) ----
FROZEN = dict(
    pass_ratio=0.5,                 # pre-registered in CLAUDE.md HESITATIONS #5
    interpretation="1.0 = no differentiation; <= 0.5 passes",
    pause_speed_mps=HOLD_SPEED_MPS,  # fist counted as paused below this
    min_pause_ms=100.0,             # sustained, not a single-frame dip
    sep_tol_mm=25.0,                # matched-separation tolerance
    min_matched_frames=20,          # below this the denominator is not estimated
    post_launch_only=True,
    censoring="takes with no post-launch pause frames are EXCLUDED and counted",
)


def pause_episodes(f: dict, launch_idx: int) -> list[tuple[int, int]]:
    """Sustained post-launch fist-pause episodes as ``[(i0, i1), ...]``.

    The pause is an **input-side** event (the fist stops); ``closing_mps`` is the
    channel it lives on.  Sustained-ness is enforced in time rather than in
    samples so the 240 Hz capture rate is not baked into the definition.
    """
    slow = f["closing_mps"] <= FROZEN["pause_speed_mps"]
    if FROZEN["post_launch_only"]:
        slow = slow.copy()
        slow[:launch_idx] = False
    t = f["t_rel"]
    eps, i = [], 0
    while i < len(slow):
        if not slow[i]:
            i += 1
            continue
        j = i
        while j + 1 < len(slow) and slow[j + 1]:
            j += 1
        if (t[j] - t[i]) * 1e3 >= FROZEN["min_pause_ms"]:
            eps.append((i, j + 1))
        i = j + 1
    return eps


def pause_mask(f: dict, launch_idx: int) -> np.ndarray:
    """Boolean mask over the **single labelled hesitation episode**.

    A take carries one labelled ``hesitation_cue``, so the statistic is defined
    on one episode.  Taking the union of every sustained slow run instead pools
    disjoint episodes and makes the within-episode separation look 300 mm wide
    when each episode is nearly static — which destroys the matched-separation
    denominator.  The **longest** post-launch episode is the hesitation; ties do
    not occur at 240 Hz.
    """
    mask = np.zeros(f["closing_mps"].shape, dtype=bool)
    eps = pause_episodes(f, launch_idx)
    if not eps:
        return mask
    i0, i1 = max(eps, key=lambda e: e[1] - e[0])
    mask[i0:i1] = True
    return mask


def ee_speed(traj: np.ndarray, t: np.ndarray) -> np.ndarray:
    """Speed of a (3,T) correction trajectory on the capture clock."""
    return np.linalg.norm(np.gradient(traj, t, axis=1), axis=0)


def ratio_for(speed_h: np.ndarray, sep_h: np.ndarray,
              speed_n: np.ndarray, sep_n: np.ndarray) -> dict:
    """Pre-registered ratio: paused-frame EE speed ÷ matched-separation EE speed."""
    num, den, n_unmatched = [], [], 0
    for s, x in zip(speed_h, sep_h):
        m = np.abs(sep_n - x) <= FROZEN["sep_tol_mm"] * 1e-3
        if m.sum() < FROZEN["min_matched_frames"]:
            n_unmatched += 1
            continue
        num.append(s)
        den.append(float(speed_n[m].mean()))
    if not num:
        return dict(ratio=None, n_frames=0, n_unmatched=int(n_unmatched))
    num_a, den_a = np.asarray(num), np.asarray(den)
    return dict(
        ratio=float(num_a.mean() / den_a.mean()) if den_a.mean() > 0 else None,
        ratio_median_of_frames=float(np.median(num_a / np.maximum(den_a, 1e-9))),
        ee_speed_paused_mps=float(num_a.mean()),
        ee_speed_matched_mps=float(den_a.mean()),
        n_frames=int(len(num_a)), n_unmatched=int(n_unmatched))


def _null_ratio(feats, on, n_idx, sep_h, n_frames, ref_speed, ref_sep,
                seed: int = 0) -> dict:
    """The metric's null: same statistic, non-hesitation takes, matched window.

    Draws windows from the **approach** of non-H takes whose separation overlaps
    the hesitation's, of the same length.  Drawing from the whole take instead
    would sample the pre-launch hold, where the EE is stationary for protocol
    reasons and every candidate looks artificially still — the standing rule
    that a null must come from the window the statistic lives in.
    """
    rng = np.random.default_rng(seed)
    lo, hi = float(sep_h.min()), float(sep_h.max())
    ratios = []
    for j in n_idx:
        f = feats[j]
        k = on[j]["ca_launch_idx"]
        sep = f["sep_norm"]
        cand = np.where((np.arange(len(sep)) >= k)
                        & (sep >= lo) & (sep <= hi))[0]
        cand = cand[cand + n_frames <= len(sep)]
        if cand.size == 0:
            continue
        s = int(rng.choice(cand))
        sl = slice(s, s + n_frames)
        r = ratio_for(ee_speed(f["Y"][:3], f["t_native"])[sl], sep[sl],
                      ref_speed, ref_sep)
        if r["ratio"] is not None:
            ratios.append(r["ratio"])
    if not ratios:
        return dict(ratio=None, n_frames=0, n_draws=0)
    a = np.asarray(ratios)
    return dict(ratio=float(np.median(a)), ratio_p10=float(np.percentile(a, 10)),
                ratio_p90=float(np.percentile(a, 90)), n_draws=int(a.size),
                n_frames=int(n_frames))


def run_subject(subject: str) -> dict:
    segs, meta = load_d2(subject)
    feats = [featurize_take(sg, m) for sg, m in zip(segs, meta)]
    demos = [demo16(f) for f in feats]
    on = [onsets(f) for f in feats]

    is_h = np.array([bool(m.get("hesitation")) for m in meta])
    h_idx = np.where(is_h)[0]
    n_idx = np.where(~is_h)[0]

    # ---- the non-hesitation reference pool: post-launch frames only ----
    ref_speed, ref_sep = [], []
    for j in n_idx:
        f = feats[j]
        k = on[j]["ca_launch_idx"]
        ref_speed.append(ee_speed(f["Y"][:3], f["t_native"])[k:])
        ref_sep.append(f["sep_norm"][k:])
    ref_speed = np.concatenate(ref_speed)
    ref_sep = np.concatenate(ref_sep)

    # ---- fits: (a) in-training keeps H in; (b) held-out drops every H take ----
    def fit(train_idx, fn):
        tr = []
        for j in train_idx:
            idx, _ = subsample_hold(feats[j])
            tr.append(demos[j][:, idx])
        kmp, _ = fit_reactive_kmp(tr, fn, _tgt, **KMP_KW)
        return kmp

    arms = {"kmp [sep,closing]": in_sep_close, "kmp [sep]": in_sep}
    takes, excluded = [], []

    for i in h_idx:
        f, m = feats[i], meta[i]
        launch = on[i]["ca_launch_idx"]
        pm = pause_mask(f, launch)
        if not pm.any():
            excluded.append(dict(segment_idx=int(m["segment_idx"]),
                                 cue=m.get("hesitation_cue"),
                                 reason="no sustained post-launch pause frames",
                                 ca_launch_s=on[i]["ca_launch_s"]))
            continue

        sep_h = f["sep_norm"][pm]
        row = dict(segment_idx=int(m["segment_idx"]), cue=m.get("hesitation_cue"),
                   n_pause_frames=int(pm.sum()),
                   pause_dur_ms=float((f["t_rel"][pm][-1] - f["t_rel"][pm][0]) * 1e3),
                   pause_sep_mm=[float(sep_h.min() * 1e3), float(sep_h.max() * 1e3)],
                   ca_wait_ms=on[i]["ca_wait_ms"], rows={})

        # --- demo (the D1-void half) ---
        row["rows"]["demo"] = ratio_for(
            ee_speed(f["Y"][:3], f["t_native"])[pm], sep_h, ref_speed, ref_sep)

        # --- NULL CONTROL, drawn from the window the statistic lives in ---
        # The same ratio computed on NON-hesitation takes over a window matched
        # in separation range and duration.  Without it, 0.66 cannot be told
        # from "no differentiation": the metric's own centre is unknown.  A
        # calibrated metric returns ~1.0 here by construction, since numerator
        # and denominator are then drawn from the same pool.
        row["rows"]["null (non-H, matched window)"] = _null_ratio(
            feats, on, n_idx, sep_h, int(pm.sum()), ref_speed, ref_sep)

        # --- dist lookup, leave-one-out within the subject ---
        tr_sub = []
        for j in range(len(demos)):
            if j == i:
                continue
            idx, _ = subsample_hold(feats[j])
            tr_sub.append(demos[j][:, idx])
        # full-rate grid: the pause mask lives on the native frame index, so the
        # lookup must be evaluated there rather than on the published ::SUB grid.
        cmp_all = comparators(tr_sub, demos[i], demos[i].shape[1],
                              idx=np.arange(demos[i].shape[1]))
        row["rows"]["dist"] = ratio_for(
            ee_speed(cmp_all["dist"], f["t_native"])[pm], sep_h,
            ref_speed, ref_sep)

        # --- the two model arms, in both training regimes ---
        for name, fn in arms.items():
            for regime, train in (("in_training",
                                   [j for j in range(len(demos)) if j != i]),
                                  ("held_out",
                                   [j for j in n_idx])):
                kmp = fit(train, fn)
                s = fn(demos[i])
                pred = np.array([kmp.predict_mean(s[:, k])
                                 for k in range(s.shape[1])]).T
                row["rows"][f"{name} ({regime})"] = ratio_for(
                    ee_speed(pred, f["t_native"])[pm], sep_h, ref_speed, ref_sep)
                if regime == "held_out":
                    true = f["Y"][:3, ::SUB]
                    row.setdefault("held_out_metrics", {})[name] = M.score(
                        pred[:, ::SUB], true, f["t_rel"][::SUB])
        # --- differentiation ERROR against the demonstration ---
        # The raw ratio is DEGENERATE as a model comparator: any map that is a
        # pure function of separation emits ~0 output speed whenever separation
        # is frozen, so it scores ~0 without having detected anything.  `dist`
        # is the proof — a 1-D lookup with no timing input at all.  The
        # non-degenerate question is whether a model reproduces the
        # differentiation the operator actually demonstrated, so being *too*
        # still is penalised exactly as being not still enough.  The reaction
        # floor applies: the model can be no more responsive than the demo.
        rd = row["rows"]["demo"]["ratio"]
        if rd is not None:
            row["diff_err_vs_demo"] = {
                k: (abs(v["ratio"] - rd) if v.get("ratio") is not None else None)
                for k, v in row["rows"].items() if k != "demo"}
        takes.append(row)

    return dict(subject=subject, n_h_takes=int(is_h.sum()),
                n_scored=len(takes), n_excluded=len(excluded),
                excluded=excluded, takes=takes,
                ref_pool_frames=int(ref_speed.size))


def _by_duration(subs: list, split_ms: float = 250.0) -> dict:
    """**POST-HOC** stratification of the demo ratio by pause duration.

    Declared post-hoc: ``min_pause_ms`` was frozen at 100 before running, and
    this split at the pre-registered reaction floor (250–400 ms) was added after
    seeing the durations.  It is **hypothesis-generating, not confirmatory**, and
    n is tiny on the long side.

    It exists because the pooled median mixes two populations that mean opposite
    things: a brief dip in fist closing speed is part of one smooth *coupled*
    deceleration — the EE slows because the operator is tracking the fist, not
    because hold/go was demonstrated — whereas a sustained pause is a genuine
    deliberate hesitation.  If the sub-threshold ratios come from the short dips,
    the pooled number overstates how much hold/go is in the corpus.
    """
    rows = [(t["pause_dur_ms"], t["rows"]["demo"]["ratio"])
            for s in subs for t in s["takes"]
            if t["rows"]["demo"]["ratio"] is not None]
    short = [r for d_, r in rows if d_ < split_ms]
    long_ = [r for d_, r in rows if d_ >= split_ms]
    return dict(
        status="POST-HOC — hypothesis-generating, not confirmatory",
        split_ms=split_ms,
        rationale="split at the pre-registered operator reaction floor (250-400 ms)",
        short=dict(n=len(short),
                   demo_ratio_median=float(np.median(short)) if short else None),
        long=dict(n=len(long_),
                  demo_ratio_median=float(np.median(long_)) if long_ else None),
        reading=("The reaction floor predicts LONGER pauses are easier to "
                 "respond to. The data inverts that. Read with n on the long "
                 "side before drawing anything from it."))


def _agg(subs: list, key: str) -> dict:
    vals = [t["rows"][key]["ratio"] for s in subs for t in s["takes"]
            if t["rows"].get(key, {}).get("ratio") is not None]
    if not vals:
        return dict(ratio=None, n=0)
    a = np.asarray(vals)
    return dict(ratio_median=float(np.median(a)), ratio_mean=float(a.mean()),
                ratio_p10=float(np.percentile(a, 10)),
                ratio_p90=float(np.percentile(a, 90)), n=int(a.size),
                passes=bool(np.median(a) <= FROZEN["pass_ratio"]))


def main() -> int:
    subs = [run_subject(s) for s in SUBJECTS]
    keys = ["demo", "null (non-H, matched window)", "dist",
            "kmp [sep,closing] (in_training)", "kmp [sep] (in_training)",
            "kmp [sep,closing] (held_out)", "kmp [sep] (held_out)"]
    pooled = {k: _agg(subs, k) for k in keys}

    def _agg_err(k):
        v = [t["diff_err_vs_demo"][k] for s in subs for t in s["takes"]
             if t.get("diff_err_vs_demo", {}).get(k) is not None]
        return (dict(median=float(np.median(v)), n=len(v)) if v
                else dict(median=None, n=0))
    diff_err = {k: _agg_err(k) for k in keys if k != "demo"}

    held_out = {}
    for arm in ("kmp [sep,closing]", "kmp [sep]"):
        rows = [t["held_out_metrics"][arm] for s in subs for t in s["takes"]
                if arm in t.get("held_out_metrics", {})]
        if rows:
            held_out[arm] = {mk: float(np.median([r[mk] for r in rows]))
                             for mk in rows[0] if isinstance(rows[0][mk], (int, float))}
    per_cue = {}
    for cue in ("early", "mid", "late"):
        vals = {k: [t["rows"][k]["ratio"] for s in subs for t in s["takes"]
                    if t["cue"] == cue and t["rows"].get(k, {}).get("ratio")
                    is not None] for k in keys}
        per_cue[cue] = {k: (float(np.median(v)) if v else None)
                        for k, v in vals.items()}
        per_cue[cue]["n"] = len([t for s in subs for t in s["takes"]
                                 if t["cue"] == cue])

    out = dict(
        test=("Queue item 2 — input ablation on the H cell; the two-part "
              "pre-registered hesitation test"),
        frozen_before_running=FROZEN,
        pre_registered=("CLAUDE.md HESITATIONS #5 — threshold 0.5 was frozen "
                        "before D2 was recorded; no new freeze required"),
        pooled=pooled, per_cue=per_cue,
        by_pause_duration=_by_duration(subs),
        coverage=dict(
            n_h_takes_corpus=int(sum(s["n_h_takes"] for s in subs)),
            n_scored=int(sum(s["n_scored"] for s in subs)),
            n_excluded=int(sum(s["n_excluded"] for s in subs)),
            exclusion_reason="no sustained post-launch fist pause",
            why=("Under a CA-led protocol with a distance-keyed launch, a "
                 "hesitation that lands before the robot launches is absorbed "
                 "by the hold the robot is ALREADY performing — there is no "
                 "output-side event to differentiate. The H cell therefore has "
                 "an instrument on only the subset where the pause falls after "
                 "ca_launch."),
            subject_imbalance=("D2_01 contributes 6 of 11 scored takes; the "
                               "other four subjects contribute 1-2 each. Any "
                               "pooled median here is largely one subject."),
        ),
        diff_err_vs_demo=diff_err,
        held_out_metrics_on_H=held_out,
        metric_caveat=(
            "The raw pre-registered ratio is DEGENERATE as a model comparator: "
            "any map that is a pure function of separation emits ~0 output "
            "speed whenever separation is frozen, and so scores ~0 without "
            "detecting anything. `dist` (a 1-D lookup with no timing input) is "
            "the proof. The ratio remains VALID for the demonstration row, "
            "which is the pre-registered question; model rows must be read "
            "through diff_err_vs_demo."),
        per_subject={s["subject"]: dict(
            n_h_takes=s["n_h_takes"], n_scored=s["n_scored"],
            n_excluded=s["n_excluded"],
            ratios={k: (_agg([s], k)["ratio_median"]
                        if _agg([s], k)["n"] else None) for k in keys})
            for s in subs},
        detail=subs,
    )
    Path(OUT).write_text(json.dumps(out, indent=1))
    print(f"wrote {OUT}")
    for k in keys:
        p = pooled[k]
        if p["n"]:
            print(f"  {k:36s} median {p['ratio_median']:.3f}  n={p['n']}"
                  f"  {'PASS' if p['passes'] else 'fail'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
