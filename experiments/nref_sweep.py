"""Agenda item 2 — should `n_ref` be re-provisioned, and does doing so
invalidate the D1 comparator?

The situation
--------------
`n_ref` (the number of reference points the GMR front-end compresses the training
demos onto) is **frozen at 120**, chosen for D1: 62 takes from **one** subject.
D2 LOSO trains on **232 takes across four bodies** against the same 120 points.
§51 measured the cost at ~7 points of never-arrives across `n_ref` 120 → 600 on a
single control fold.

Why this is a METHOD change, not a tuning knob
-----------------------------------------------
Every D1↔D2 comparison in the record assumes the two corpora were scored through
the same pipeline. Raising `n_ref` for D2 alone would turn a corpus difference
into a pipeline difference — the exact confound the "reuse `d1_kmp.comparators`
unmodified" discipline was adopted to avoid.

So the question is two-part and both halves are run here:

1. **Does D2 improve with more reference points, and where does it saturate?**
   (LOSO, all five folds — not the single control fold §51 used.)
2. **Does D1 move?** If D1 is insensitive, re-provisioning is safe and costs only
   a documented note. If D1 also improves, **the published D1 canonical numbers
   would have to be re-issued**, which is a much larger commitment and should be
   decided deliberately rather than discovered later.

D1 is scored through its own canonical input (`in_posvel_repaired` — the stall
repair is **mandatory** there and must not be dropped for symmetry with D2, whose
stream is clean). The point is not to make the two pipelines identical; it is to
find out whether the *published* D1 numbers depend on `n_ref`.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from eval import d1_arrival as A
from eval import d1_metrics as M
from experiments.d1_arrival import to_base
from experiments.d1_kmp import SUB, _tgt, in_posvel_repaired
from experiments.d2_arrival import sc_index
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close
from experiments.dataset_d2 import SUBJECTS, load_d2
from experiments.features_d2 import featurize_take, subsample_hold
from kmp_core.reactive import correspondence_gmr_reference, fit_reactive_kmp

OUT = "notes/d2/nref_sweep.json"
N_REFS = (120, 240, 480, 960)
N_REFS_D1 = (120, 240, 480)


def sweep_d2() -> dict:
    demos_tr, demos_ex, demos_sc, feats, meta_all, segs_sc, subj = \
        [], [], [], [], [], [], []
    rb = []
    for s in SUBJECTS:
        segs, meta = load_d2(s)
        f = [featurize_take(sg, m) for sg, m in zip(segs, meta)]
        rb.append(A.calibrate_contact_surface(meta)["_r_bar"])
        for k, (sg, m) in enumerate(zip(segs, meta)):
            demos_ex.append(demo16(f[k]))
            demos_tr.append(demo16(f[k])[:, subsample_hold(f[k])[0]])
            demos_sc.append(demo16(f[k], m, contact_inclusive=True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k])
            meta_all.append(m)
            subj.append(s)
    subj = np.array(subj)
    r_bar = np.mean(rb, axis=0)

    out = {}
    for n_ref in N_REFS:
        kw = dict(KMP_KW)
        kw["n_ref"] = n_ref
        rows_m, rows_a = [], []
        for s in SUBJECTS:
            te = np.where(subj == s)[0]
            tr = np.where(subj != s)[0]
            kmp, _ = fit_reactive_kmp([demos_tr[i] for i in tr], in_sep_close,
                                      _tgt, with_var=False, **kw)
            for i in te:
                s_in = in_sep_close(demos_ex[i])[:, ::SUB]
                pred = np.array([kmp.predict_mean(s_in[:, k])
                                 for k in range(s_in.shape[1])]).T
                rows_m.append(M.score(pred, demos_ex[i][0:3, ::SUB],
                                      feats[i]["t_rel"][::SUB]))
                sc = segs_sc[i]
                idx = sc_index(len(sc["t"]))
                s_a = in_sep_close(demos_sc[i])[:, idx]
                pa = np.array([kmp.predict_mean(s_a[:, k])
                               for k in range(s_a.shape[1])]).T
                rows_a.append(A.score_arrival(
                    to_base(pa, feats[i]["p0"], feats[i]["R_base"]),
                    np.asarray(sc["t"], float)[idx], sc, meta_all[i], r_bar))
        am, aa = M.aggregate(rows_m), A.aggregate_arrival(rows_a)
        out[str(n_ref)] = dict(appr_mm=am["rmse_approach_mm"],
                               frac_err=am["frac_err_approach"],
                               pos_contact_mm=am["endpoint_mm"],
                               never_rate=aa["never_arrives_rate"],
                               min_g_mm=aa["min_g_pred_median_mm"])
        print(f"  D2 n_ref={n_ref:4d}: appr {am['rmse_approach_mm']:5.1f}  "
              f"pos@c {am['endpoint_mm']:5.1f}  never "
              f"{aa['never_arrives_rate'] * 100:5.1f}%  min_g "
              f"{aa['min_g_pred_median_mm']:5.1f}", flush=True)
    return out


def sweep_d1() -> dict:
    from experiments.d1_kmp import augment_repaired
    from experiments.dataset_d1 import demos12, load_d1

    segs, meta = load_d1(apply_exclusions=True)
    times = [s["t"] for s in segs]
    demos = augment_repaired(demos12(segs, meta), times)

    out = {}
    for n_ref in N_REFS_D1:
        rows = []
        for i in range(len(demos)):
            tr = [demos[j] for j in range(len(demos)) if j != i]
            kmp, _ = fit_reactive_kmp(
                tr, in_posvel_repaired, _tgt, n_states=8, n_ref=n_ref,
                lamda=1.0, lamda2=1.0,
                ref_builder=correspondence_gmr_reference)
            s_in = in_posvel_repaired(demos[i])[:, ::SUB]
            pred = np.array([kmp.predict_mean(s_in[:, k])
                             for k in range(s_in.shape[1])]).T
            rows.append(M.score(pred, _tgt(demos[i])[:, ::SUB],
                                times[i][::SUB]))
        am = M.aggregate(rows)
        out[str(n_ref)] = dict(appr_mm=am["rmse_approach_mm"],
                               frac_err=am["frac_err_approach"],
                               pos_contact_mm=am["endpoint_mm"],
                               sync_ms=am["sync_ms"], shape_r=am["shape_r"])
        print(f"  D1 n_ref={n_ref:4d}: appr {am['rmse_approach_mm']:5.1f}  "
              f"pos@c {am['endpoint_mm']:5.1f}  sync {am['sync_ms']:5.0f} ms  "
              f"frac_err {am['frac_err_approach']:.3f}", flush=True)
    return out


def main() -> int:
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    res = {"frozen": dict(
        question=("does D2 improve with more reference points, and does D1 "
                  "move? If D1 moves, its published canonical numbers must be "
                  "re-issued — a deliberate commitment, not a side effect."),
        d1_canonical="appr 23.0 mm, pos@c 27.2 mm, sync 67 ms, frac_err 0.311",
        d1_input="in_posvel_repaired (the stall repair is mandatory on D1)",
        d2_input="[sep, closing speed]")}
    if which in ("both", "d2"):
        print("D2 LOSO n_ref sweep:")
        res["d2_loso"] = sweep_d2()
    if which in ("both", "d1"):
        print("D1 leave-one-take-out n_ref sweep:")
        res["d1_loo"] = sweep_d1()
    Path("notes/d2").mkdir(parents=True, exist_ok=True)
    p = Path(OUT)
    if p.exists():
        old = json.loads(p.read_text())
        old.update(res)
        res = old
    p.write_text(json.dumps(res, indent=1, default=float))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
