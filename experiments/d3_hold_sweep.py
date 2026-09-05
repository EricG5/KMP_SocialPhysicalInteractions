"""D3 Phase 4.4 — how much of the hold should the fit keep?

The D3 export poses this as an open question and asks for it to be **swept, not
picked** (`README.md` §3): the hold is ~50–64 % of the commit→contact frames,
the fist travels a median 10.6 mm through it against ~636 mm through the
approach, and a kernel fitted at capture density puts its mass on near-duplicate
stationary samples.

⚑ **But the premise needs one correction before the sweep is worth running.**
The export's illustrative ladder (1× / 2× / 4× / 8× / 16× decimation → 50.2 % /
33.5 % / 20.1 % / 11.2 % / 5.9 % hold share) is written as though nothing had
been cut yet.  **The shipped D2 fit-time policy already cuts harder than the
bottom of that ladder**: ``features_d2.subsample_hold`` keeps hold frames at
**10 Hz** against a 240 Hz stream — a ~24× decimation — which on D3 takes the
hold from **62.7 % of frames to 7.8 %**, and the whole corpus from 78 027 frames
to 28 537.  So the question is not *"should the hold be cut"* but *"is the cut
D2 froze still right on D3"*, which is a sweep **around** the frozen value.

⚑ **Frozen reading rule, declared before running.**  The metric that decides this
is **arrival / on-face**, not pooled RMSE.  Pooled RMSE is *dominated by the
hold*, so it prefers whatever keeps the most hold frames — it answers the
question by assuming it.  ``on_face_pct`` is primary, ``never_arrives`` is read
**within a fold only** (paired, single-reference), and approach RMSE is reported
as a companion.

⛔ **Neither end of the sweep is free.**  Cutting to zero removes *fist far and
stationary ⇒ hold position* from the training set, which is the off-support
failure that produces the lunge at deployment; keeping capture density
under-resolves the closing phase that sets contact placement.  The sweep is
scored LOSO across all three folds, because a single fold would confound the
policy with which body is held out — §89's warning, which cost a re-drawn null
there.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from experiments.d3_floors import (floor as _floor,  # noqa: F401
                                   source as _fsrc,
                                   control as _control,
                                   control_source as _csrc)  # noqa: E402

import eval.d1_arrival as A
from experiments.d2_kmp import demo16
from experiments.d3_contact_offset import run as offset_run
import experiments.d3_loso as L
from experiments.d3_admission import sets
from experiments.d3_loso import _fold
from experiments.d3_ref_construction import input_sorted_gmr_reference
from experiments.dataset_d3 import load_d3, subjects
from experiments.features_d2 import featurize_take, subsample_hold

OUT = Path("notes/d3/hold_sweep_n8.json")

# `None` = raw, every frame kept (the export's 1x row).  10 Hz is the frozen D2
# policy.  The ladder brackets it on both sides.
KEEP_HZ = [None, 40.0, 20.0, 10.0, 5.0, 2.5]
FROZEN_KEEP_HZ = 10.0
MOCAP_HZ = 240.0

EXPORT_LADDER = {"1x": 50.2, "2x": 33.5, "4x": 20.1, "8x": 11.2, "16x": 5.9}


def run() -> dict:
    refs = {s: np.asarray(v, float)
            for s, v in offset_run()["reference_mm"].items()}
    subs = subjects()

    demos_ex, demos_sc, feats, meta_all, segs_sc, subj = [], [], [], [], [], []
    r_bars = {}
    for s in subs:
        segs, meta = load_d3(s)
        f = [featurize_take(sg, m) for sg, m in zip(segs, meta)]
        r_bars[s] = A.calibrate_contact_surface(meta)["_r_bar"]
        for k, (sg, m) in enumerate(zip(segs, meta)):
            demos_ex.append(demo16(f[k]))
            demos_sc.append(demo16(f[k], m, contact_inclusive=True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k])
            meta_all.append(m)
            subj.append(s)
    subj = np.array(subj)
    r_bar = np.mean([r_bars[s] for s in subs], axis=0)
    S = sets(meta_all)
    TR = set(S["train"])
    SC = {i for i in S["score"] if meta_all[i]["cell"] != "A"}
    base_kw = dict(L.KMP_KW)
    L.KMP_KW.update(ref_builder=input_sorted_gmr_reference)

    out = dict(
        test="D3 Phase 5.1 — hold-subsampling sweep, LOSO across EIGHT bodies",
        status="FULL CORPUS — 8 folds, each training on 7 bodies",
        frozen=dict(
            reading_rule="on_face_pct is primary; pooled RMSE is DOMINATED by "
                         "the hold and would answer the question by assuming it",
            never_arrives="within-fold only — paired, single-reference",
            scored="LOSO across all three folds, so the policy is not confounded "
                   "with which body is held out",
            shipped_policy_hz=FROZEN_KEEP_HZ,
            take_sets="experiments/d3_admission.sets",
            score_population="BUMP takes only — cell A never reaches the prop",
            reference_builder="input_sorted_gmr_reference (§104) — the effect "
                              "being measured is SMALLER than the shipped "
                              "builder's order floor, so it cannot be read "
                              "through it",
            floor="§104 order floor at n=8: 4.43 mm RMSE / 4.8 pts on-face; "
                  "§105.2 control spread 3.45 mm / 7.5 pts. A ladder that spans "
                  "less than these has NOT resolved the question (§100.5)",
            export_ladder_hold_share_pct=EXPORT_LADDER,
            correction="the shipped D2 policy already decimates hold frames ~24x "
                       "(10 Hz against 240 Hz), i.e. BEYOND the bottom of the "
                       "export's illustrative ladder"),
        arms={})

    if OUT.exists():                      # resume — long jobs get killed here
        prev = json.loads(OUT.read_text())
        out["arms"] = prev.get("arms", {})

    def ckpt():
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(out, indent=1, default=str))

    for hz in KEEP_HZ:
        name = "raw" if hz is None else f"{hz:g}Hz"
        if name in out["arms"]:
            print(f"{name:7s} [cached]", flush=True)
            continue
        if hz is None:
            demos_tr = list(demos_ex)
            pol = dict(policy="raw", keep_hz=None)
        else:
            demos_tr, keeps = [], []
            for f, d in zip(feats, demos_ex):
                idx, p = subsample_hold(f, keep_hz=hz)
                demos_tr.append(d[:, idx])
                keeps.append(p)
            pol = dict(policy="subsample_hold", keep_hz=hz,
                       decimation_x=round(MOCAP_HZ / hz, 1),
                       frames_kept_pct=round(
                           100.0 * sum(k["n_out"] for k in keeps)
                           / sum(k["n_in"] for k in keeps), 1),
                       hold_share_of_retained_pct=round(
                           100.0 * float(np.mean([k["hold_frac_out"]
                                                  for k in keeps])), 1))
        if hz is None:
            n_in = sum(d.shape[1] for d in demos_ex)
            pol.update(frames_kept_pct=100.0,
                       hold_share_of_retained_pct=round(
                           100.0 * float(np.mean(
                               [np.mean(f["closing_mps"] <= 0.05)
                                for f in feats])), 1),
                       decimation_x=1.0, n_frames=n_in)

        args = (demos_tr, demos_ex, demos_sc, feats, meta_all, segs_sc)
        folds = {}
        for s in subs:
            te = np.array([i for i in np.where(subj == s)[0] if i in SC])
            tr = np.array([i for i in np.where(subj != s)[0] if i in TR])
            folds[s] = _fold(*args, tr, te, r_bar, refs, subj)
        out["arms"][name] = dict(
            policy=pol, folds=folds,
            pooled=dict(
                on_face_pct=round(float(np.mean(
                    [f["on_face_pct"]["kmp_gated"] for f in folds.values()])), 2),
                rmse_approach_mm=round(float(np.mean(
                    [f["windowed"]["kmp_gated"]["rmse_approach_mm"]
                     for f in folds.values()])), 2),
                frac_err=round(float(np.mean(
                    [f["windowed"]["kmp_gated"]["frac_err_approach"]
                     for f in folds.values()])), 4),
                never_arrives_pct=round(float(np.mean(
                    [f["arrival"]["kmp_gated"]["never_arrives_rate"]
                     for f in folds.values()])) * 100, 1),
                cov_median=float(np.mean([f["cov_median"]
                                          for f in folds.values()]))))
        p = out["arms"][name]["pooled"]
        print(f"{name:7s} hold {pol['hold_share_of_retained_pct']:5.1f} % of "
              f"retained ({pol['frames_kept_pct']:5.1f} % frames kept)  ->  "
              f"on-face {p['on_face_pct']:6.2f}  RMSE {p['rmse_approach_mm']:6.2f}"
              f"  frac {p['frac_err']:.3f}  never {p['never_arrives_pct']:5.1f}",
              flush=True)
        ckpt()

    # ---- span vs floor: the reading rule, computed rather than eyeballed ----
    of = [out["arms"][k]["pooled"]["on_face_pct"] for k in out["arms"]]
    rm = [out["arms"][k]["pooled"]["rmse_approach_mm"] for k in out["arms"]]
    out["span"] = dict(
        on_face_pct=round(max(of) - min(of), 2),
        rmse_mm=round(max(rm) - min(rm), 2),
        floor_on_face_pct=_control("on_face_pct"),      # §130.4
        floor_rmse_mm=_control("rmse_approach_mm"),     # §130.4
        floor_source={k: _fsrc(k) for k in ("on_face_pct", "rmse_approach_mm")},
        resolved=bool((max(of) - min(of)) > 4.8 or (max(rm) - min(rm)) > 4.43),
        reading="if `resolved` is false the ladder is INSIDE the order floor and "
                "the honest answer is 'still unresolved, keep 10 Hz' (§100.5)")
    print(f"\nspan: on-face {out['span']['on_face_pct']} pts (floor 4.8), "
          f"RMSE {out['span']['rmse_mm']} mm (floor 4.43)  -> "
          f"{'RESOLVED' if out['span']['resolved'] else 'INSIDE THE FLOOR'}")
    L.KMP_KW.clear(); L.KMP_KW.update(base_kw)
    ckpt()
    return out


def main() -> int:
    res = run()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1, default=str))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
