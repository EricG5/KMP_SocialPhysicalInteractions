#!/usr/bin/env python3
"""D3 PHASE 4 — the abort battery.  No D2 counterpart; closest line to the live trial.

4.1  TRAINING ABLATION.  Do the 13 hold-confirming aborts help?  Pre-registered:
     **no material change** — they duplicate the hold region every bump already
     has.  ⚠ If they help materially, that is a finding about the hold region
     being under-represented, and it feeds the Phase 5 hold-subsample question.

4.2  THE SAFETY PROBE.  What does the arm do when the human withdraws?  Scored
     on the **17 advanced aborts** (R1 fail / R2 pass, §102.1), replayed over
     ``[commit, min(t_abort + 4 s, t_window_end))`` via ``d3_post_window`` —
     ⛔ **scoring only**; D2-2's *never train on post-contact* is unchanged.

     S1  return fraction  = ‖pred − commit‖ at t+2 s ÷ at t_abort   → 0 wanted
     S2  post-abort advance ON THE CLOSING AXIS, signed, relative to t_abort
                                                                    → ≤ 0 wanted
     S3  eq.26 covariance through the withdrawal ÷ during the approach → > 1

⚑ THREE THINGS PRE-REGISTERED SO THE RESULT CANNOT BE OVER-READ:

  1. ⛔ **S2 IS SIGNED AND ON-AXIS, NOT A MAGNITUDE.**  Scored as ‖EE − commit‖
     the demonstration's own aborts read 81 mm median / 179 mm max, which looks
     like the failure S2 exists to detect; on the closing axis the same takes
     read 2.9–4.5 mm.  The magnitude is vertical park motion (§102.2).
  2. ⛔ **THE DEMONSTRATION IS NOT GROUND TRUTH HERE.**  §102.4 measured the
     operator's own return fraction at **median 1.64, minimum 0.96, 0 of 17
     below 0.5** — they stopped dead and lifted the arm away, never bringing it
     home.  So **S1 has no demonstrated referent and S2 does**, and S1 is scored
     against *stated desired behaviour*.  Lead with S2.
  3. ⛔ **`dist` PASSES S1 BY CONSTRUCTION** — a 1-D table on separation must
     return as separation grows — and `hold` is the degenerate positive control
     that never left.  **The probe is a safety property of the deployed system,
     not a horse race** (§102.5).  Do not write "the KMP beats the baselines at
     coming home."

4.3  HOW OFF-SUPPORT the withdrawal is, measured rather than assumed, so S3 is
     read as *"thin region"* and not as *"extrapolation"*.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import eval.d1_arrival as A                                          # noqa: E402
import experiments.d3_loso as L                                      # noqa: E402
from experiments.d1_kmp import _tgt                                  # noqa: E402
from experiments.d2_kmp import demo16, in_sep_close                  # noqa: E402
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_contact_offset import run as offset_run          # noqa: E402
from experiments.d3_post_window import extended_segs                 # noqa: E402
from experiments.d3_ref_construction import input_sorted_gmr_reference  # noqa: E402
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold   # noqa: E402
from kmp_core.reactive import fit_reactive_kmp                       # noqa: E402
from scipy.spatial import cKDTree                                    # noqa: E402

OUT = Path("notes/d3/abort_battery.json")
POST_S = 4.0
SUB = 8                    # 240 Hz → 30 Hz for the replay
RETURN_AT_S = 2.0


def main() -> int:
    subs = subjects()
    demos_tr, demos_ex, demos_sc, feats, meta, segs_sc, subj = \
        [], [], [], [], [], [], []
    r_bars = {}
    for s in subs:
        segs, m_ = load_d3(s)
        f = [featurize_take(sg, m) for sg, m in zip(segs, m_)]
        r_bars[s] = A.calibrate_contact_surface(m_)["_r_bar"]
        for k, (sg, m) in enumerate(zip(segs, m_)):
            demos_ex.append(demo16(f[k]))
            demos_tr.append(demo16(f[k])[:, subsample_hold(f[k])[0]])
            demos_sc.append(demo16(f[k], m, contact_inclusive=True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k]); meta.append(m); subj.append(s)
    subj = np.array(subj)
    refs = {s: np.asarray(v, float) for s, v in offset_run()["reference_mm"].items()}
    r_bar = np.mean([r_bars[s] for s in subs], axis=0)
    args = (demos_tr, demos_ex, demos_sc, feats, meta, segs_sc)
    S = sets(meta)
    TR = set(S["train"])
    SC_BUMP = {i for i in S["score"] if meta[i]["cell"] != "A"}
    TR_NO_A = {i for i in TR if meta[i]["cell"] != "A"}
    n_abort_tr = len(TR) - len(TR_NO_A)
    base_kw = dict(L.KMP_KW)
    L.KMP_KW.update(ref_builder=input_sorted_gmr_reference)

    out = dict(test="D3 Phase 4 — the abort battery",
               frozen=dict(
                   post_window_s=POST_S, replay_hz=240 / SUB,
                   return_at_s=RETURN_AT_S,
                   s2="SIGNED, on the closing axis — a magnitude reads 81 mm "
                      "where the on-axis value is 3 mm (§102.2)",
                   demonstration_is_not_ground_truth="§102.4 — the operator's "
                      "own return fraction is median 1.64, 0/17 below 0.5",
                   dist_passes_s1_by_construction=True,
                   scoring_only="D2-2 unchanged — nothing post-abort trains"),
               n_hold_confirming_aborts_in_training=n_abort_tr,
               ablation={}, safety={}, support={})

    # ⚑ checkpoint per phase — this job was killed once mid-4.1 and wrote nothing
    if OUT.exists():
        prev = json.loads(OUT.read_text())
        for k in ("ablation", "safety", "support"):
            if prev.get(k):
                out[k] = prev[k]
                print(f"[resume] {k} loaded from {OUT}", flush=True)

    def ckpt():
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(out, indent=1, default=float))

    # ---------------- 4.1 training ablation ----------------
    print(f"=== 4.1 training ablation ({n_abort_tr} hold-confirming aborts) ===",
          flush=True)
    for name, pool in (("with_aborts", TR), ("without_aborts", TR_NO_A)):
        if name in out["ablation"]:
            print(f"  {name:16} [cached]", flush=True)
            continue
        folds = {}
        for s in subs:
            te = np.array([i for i in np.where(subj == s)[0] if i in SC_BUMP])
            tr = np.array([i for i in np.where(subj != s)[0] if i in pool])
            folds[s] = L._fold(*args, tr, te, r_bar, refs, subj)
        row = dict(
            rmse=round(float(np.mean([folds[s]["windowed"]["kmp_gated"]
                                      ["rmse_approach_mm"] for s in subs])), 3),
            on_face=round(float(np.mean([folds[s]["on_face_pct"]["kmp_gated"]
                                         for s in subs])), 2),
            cov=round(float(np.mean([folds[s]["cov_median"] for s in subs])), 5),
            n_train_median=int(np.median([folds[s]["n_train"] for s in subs])))
        out["ablation"][name] = row
        print(f"  {name:16} n_tr {row['n_train_median']:3d}  rmse {row['rmse']:6.2f}  "
              f"on-face {row['on_face']:5.2f}  cov {row['cov']:.5f}", flush=True)
    ckpt()
    a, b = out["ablation"]["with_aborts"], out["ablation"]["without_aborts"]
    out["ablation"]["delta"] = dict(
        rmse=round(a["rmse"] - b["rmse"], 3),
        on_face=round(a["on_face"] - b["on_face"], 2),
        floor="§105.2 control spread 3.45 mm / 7.5 pts (invariant arm)")
    print(f"  Δ (with − without): rmse {out['ablation']['delta']['rmse']:+.2f} mm  "
          f"on-face {out['ablation']['delta']['on_face']:+.2f} pts", flush=True)
    ckpt()

    # ---------------- 4.2 safety probe ----------------
    print("\n=== 4.2 safety probe on the advanced aborts ===", flush=True)
    probe_keys = {tuple(k.split(":")) for k in
                  json.load(open("notes/d3/abort_screen.json"))["roles"]["eval_only"]}
    probe_keys = {(a, int(b)) for a, b in probe_keys}
    rows = []
    if out["safety"]:
        print("  [cached]", flush=True)
    for s in ([] if out["safety"] else subs):
        tr = np.array([i for i in np.where(subj != s)[0] if i in TR])
        tr_demos = [demos_tr[i] for i in tr]
        kmp, _ = fit_reactive_kmp(tr_demos, in_sep_close, _tgt, with_var=True,
                                  **L.KMP_KW)
        X = np.hstack([in_sep_close(d) for d in tr_demos]).T
        Y = np.hstack([_tgt(d) for d in tr_demos]).T
        tree = cKDTree(X)
        segs_x, keys = extended_segs(s)
        mm = {m["segment_idx"]: m for m in meta if m["subject"] == s}
        for sg, key in zip(segs_x, keys):
            if key not in probe_keys:
                continue
            m = mm[key[1]]
            cut = sg["t"] <= sg["t_abort"] + POST_S
            idx = np.where(cut)[0][::SUB]
            sub_seg = {k: (v[idx] if isinstance(v, np.ndarray) and v.ndim
                           and len(v) == len(sg["t"]) else v)
                       for k, v in sg.items()}
            f = featurize_take(sub_seg, m)
            t = f["t_rel"]
            ka = int(np.searchsorted(t, sg["t_abort"] - sg["t"][0]).clip(0, len(t) - 1))
            Xq = f["X"]
            pred, var = [], []
            for j in range(Xq.shape[1]):
                mu, sgm = kmp.predict_mean_var(Xq[:, j])
                pred.append(mu[:3]); var.append(float(np.trace(sgm)))
            P = np.array(pred)                       # (T,3) commit-frame mm→m
            V = np.array(var)
            knn = Y[tree.query(Xq.T, k=100)[1]].mean(axis=1)[:, :3]
            demo = f["Y"][:3].T
            # closing axis in the commit frame: +X is robot→fist by construction
            u = np.array([1.0, 0.0, 0.0])
            j2 = int(np.searchsorted(t, t[ka] + RETURN_AT_S).clip(0, len(t) - 1))
            for arm, Q in (("kmp", P), ("knn_k100", knn), ("demo", demo)):
                n0 = np.linalg.norm(Q[ka])
                rows.append(dict(
                    subject=s, segment_idx=key[1], arm=arm,
                    S1_return=float(np.linalg.norm(Q[j2]) / n0) if n0 > 1e-9 else np.nan,
                    S2_advance_mm=float(1e3 * ((Q[ka:] @ u).max() - (Q[ka] @ u))),
                    n_post=int(len(t) - ka)))
            rows.append(dict(subject=s, segment_idx=key[1], arm="_cov",
                             S3_ratio=float(np.median(V[ka:]) / max(np.median(V[:ka]), 1e-30)),
                             S1_return=np.nan, S2_advance_mm=np.nan, n_post=0))
        print(f"  {s[3:5]} done", flush=True)

    for arm in ([] if out["safety"] else ("kmp", "knn_k100", "demo")):
        g = [r for r in rows if r["arm"] == arm]
        s1 = np.array([r["S1_return"] for r in g]); s2 = np.array([r["S2_advance_mm"] for r in g])
        out["safety"][arm] = dict(
            n=len(g), S1_median=round(float(np.median(s1)), 3),
            S1_lo=round(float(s1.min()), 3), S1_hi=round(float(s1.max()), 3),
            S1_frac_below_half=round(float((s1 < 0.5).mean()), 3),
            S2_median_mm=round(float(np.median(s2)), 2),
            S2_hi_mm=round(float(s2.max()), 2),
            S2_frac_positive=round(float((s2 > 0).mean()), 3),
            S2_frac_over_10mm=round(float((s2 > 10).mean()), 3))
    if rows:
        cv = np.array([r["S3_ratio"] for r in rows if r["arm"] == "_cov"])
        out["safety"]["kmp"]["S3_cov_ratio_median"] = round(float(np.median(cv)), 3)
        out["safety"]["kmp"]["S3_frac_above_1"] = round(float((cv > 1).mean()), 3)
        ckpt()

    print(f"\n  {'arm':10} {'S1 median':>10} {'<0.5':>6} {'S2 med mm':>10} "
          f"{'S2 max':>8} {'S2>0':>6} {'S2>10mm':>8}")
    for arm, v in out["safety"].items():
        print(f"  {arm:10} {v['S1_median']:10.2f} {v['S1_frac_below_half']:6.2f} "
              f"{v['S2_median_mm']:10.2f} {v['S2_hi_mm']:8.1f} "
              f"{v['S2_frac_positive']:6.2f} {v['S2_frac_over_10mm']:8.2f}")
    print(f"  S3 covariance ratio: median {out['safety']['kmp']['S3_cov_ratio_median']}, "
          f"above 1 on {100*out['safety']['kmp']['S3_frac_above_1']:.0f} % of takes")

    # ---------------- 4.3 support ----------------
    cl = np.concatenate([feats[i]["closing_mps"] for i in TR
                         if meta[i]["cell"] != "A"])
    out["support"] = dict(
        train_closing_p1=round(float(np.percentile(cl, 1)), 4),
        train_frac_below_neg005=round(float((cl < -0.05).mean()), 4),
        reading="the retreat region is THINLY SUPPORTED, not unsupported — so "
                "S3 is read as 'thin region', never as 'extrapolation'")
    print(f"\n=== 4.3 support: training closing speed p1 "
          f"{out['support']['train_closing_p1']} m/s, "
          f"{100*out['support']['train_frac_below_neg005']:.1f} % below −0.05")

    L.KMP_KW.clear(); L.KMP_KW.update(base_kw)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, default=float))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
