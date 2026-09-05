"""M1/M2 on D3 — `pos@contact` split into PLACEMENT and LAG, LOSO across 3 bodies.

Sibling of ``d2_endpoint_decomp.py``; that file is **not modified** and every
frozen definition, helper and sign convention is **imported from it**, so the two
corpora are decomposed by identical code.  Only the corpus changes.

Why this is worth running on D3 specifically
---------------------------------------------
D3's contact **reference is unresolved** (`D3_MIDWAY_READ.md` §2.3): the latch and
demo-derived references disagree by 15–19 mm and swap the per-subject ordering,
because every latch in P1–P3 lands before the first take.  Every metric in the
arrival family — including §79's ``perp``/``along`` pair — moves when that choice
moves.

M1/M2 do not.  They compare **predicted EE to demonstrated EE** in the
**demonstrated prop frame**, so the fixture offset appears in both terms and
cancels exactly (§82).  ⚑ **On this corpus that is not a technicality — it is the
only placement number that is safe to read while the reference question is open.**

⛔ Inherited scope, unchanged: ``on-face %`` stays the primary contact headline,
``pos@contact`` stays DEMOTED, and ``along_ms`` is an **upper bound** on the
temporal component, never "the lag" (§87 — the learned arms sit on a *different*
path, so the path-match ratio qualifies it rather than accepting it).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R

import eval.d1_arrival as A
from experiments.d1_arrival import to_base
from experiments.d1_kmp import _tgt, comparators
from experiments.d2_arrival import sc_index
from experiments.d2_deadband import apply_variant
from experiments.d2_endpoint_decomp import (ADVANCE_EPS_MPS, FROZEN,
                                            _slope_along, path_match)
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close
from experiments.d2_prop_face import face_margin, landing, marker_in_prop
from experiments.d3_contact_offset import run as offset_run
from experiments.d3_loso import GATE_C, KNN_K
from experiments.dataset_d3 import load_d3, subjects
from experiments.features_d2 import featurize_take, subsample_hold
from kmp_core.reactive import fit_reactive_kmp
from experiments.d3_loso import _ref_builder  # noqa: E402  # §127.12 order-invariant reference builder

OUT = Path("notes/d3/endpoint_decomp_n8.json")
ARMS = ["kmp gated", f"knn k={KNN_K}", "dist", "hold"]

# D2's shipped values, for the reference column.  From notes/d2/endpoint_decomp.json
# (five-body LOSO).  ⚑ D3 folds train on TWO bodies — the level is not directly
# comparable and the D2 column is carried to compare STRUCTURE (what fraction of
# pos@contact is placement, and where the arms differ), not magnitude.
D2_REF = dict(source="notes/d2/endpoint_decomp.json (5 bodies)")


def run() -> dict:
    subs = subjects()
    demos_tr, demos_sc, feats, meta_all, segs_sc, subj = [], [], [], [], [], []
    for s in subs:
        segs, meta = load_d3(s, verbose=False)
        f = [featurize_take(sg, m) for sg, m in zip(segs, meta)]
        for k, (sg, m) in enumerate(zip(segs, meta)):
            demos_tr.append(demo16(f[k])[:, subsample_hold(f[k])[0]])
            demos_sc.append(demo16(f[k], m, contact_inclusive=True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k])
            meta_all.append(m)
            subj.append(s)
    subj = np.array(subj)
    refs = {s: np.asarray(v, float)
            for s, v in offset_run()["reference_mm"].items()}

    # ⛔ Aborts are pre-registered OUT of training AND out of scoring: cell A is
    # not a bump, and a placement metric on a take that was told to stop is
    # meaningless.  Declared in the plan before Phase 4 ran.
    is_bump = np.array([m["cell"] != "A" for m in meta_all])

    rows: dict[str, list] = {a: [] for a in ARMS}
    for s in subs:
        te = np.where((subj == s) & is_bump)[0]
        tr = np.where((subj != s) & is_bump)[0]
        tr_demos = [demos_tr[i] for i in tr]
        # millimetres, exactly as `d3_loso`/`d3_prop_face` pass it to
        # `landing()`.  It is used ONLY for the planar on-face overlay;
        # M1/M2 themselves never see a reference.
        r_ref = refs[s]

        kmp, _ = fit_reactive_kmp(tr_demos, in_sep_close, _tgt, **{**KMP_KW, "ref_builder": _ref_builder()})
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
            n = Rc.as_matrix()[:, 2]
            v_demo = _slope_along(sc["p_ctrl"], sc["t"], n)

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
                  f"knn k={KNN_K}": to_base(knn, p0, R_base),
                  "dist": to_base(cmp_a["dist"], p0, R_base),
                  "hold": to_base(np.zeros((3, len(idx))), p0, R_base)}

            for a in ARMS:
                P = np.asarray(ee[a], float)
                if P.shape[0] == 3 and P.shape[1] != 3:
                    P = P.T
                d = Rc.inv().apply(P[-1] - p_demo[-1]) * 1e3
                v_pred = _slope_along(P, t_idx, n)
                along = float(d[2])
                advancing = bool(v_pred > ADVANCE_EPS_MPS)
                along_ms = (float("nan") if not np.isfinite(v_demo)
                            or abs(v_demo) < 1e-4
                            else -along / (v_demo * 1e3) * 1e3)
                xy_shift = xy_star - np.array([d[0], d[1]])
                pm = path_match(P, sc["p_ctrl"], sc["t"], n, Rc,
                                float(np.hypot(d[0], d[1])))
                rows[a].append(dict(
                    subject=s, segment_idx=int(m["segment_idx"]),
                    endpoint_mm=float(np.linalg.norm(d)),
                    place_mm=float(np.hypot(d[0], d[1])),
                    place_vert_mm=float(d[0]), place_lat_mm=float(d[1]),
                    along_mm=along, along_ms=along_ms,
                    v_close_demo_mps=v_demo, v_pred_mps=v_pred,
                    klass=("reached" if along >= 0.0
                           else "lag" if advancing else "short"),
                    place_on_face=bool(face_margin(xy_shift[None])[0] >= 0.0),
                    **pm))

    def med(v):
        v = np.asarray([x for x in v if np.isfinite(x)], float)
        return float(np.median(v)) if v.size else float("nan")

    agg = {}
    for a in ARMS:
        r = rows[a]
        agg[a] = dict(
            n=len(r),
            endpoint_mm=med([x["endpoint_mm"] for x in r]),
            place_mm=med([x["place_mm"] for x in r]),
            place_vert_mm=med([x["place_vert_mm"] for x in r]),
            place_lat_mm=med([x["place_lat_mm"] for x in r]),
            place_abs_vert_mm=med([abs(x["place_vert_mm"]) for x in r]),
            place_abs_lat_mm=med([abs(x["place_lat_mm"]) for x in r]),
            along_mm=med([x["along_mm"] for x in r]),
            along_abs_mm=med([abs(x["along_mm"]) for x in r]),
            along_ms=med([x["along_ms"] for x in r]),
            # ⚑ same definition as D2's `along_frac_of_endpoint` (§87: "62-69 %
            # of pos@contact was never placement at all"), so the two corpora
            # are comparable on STRUCTURE.
            along_frac_of_endpoint=float(med([abs(x["along_mm"]) for x in r])
                                         / med([x["endpoint_mm"] for x in r])),
            short_pct=100.0 * np.mean([x["klass"] == "short" for x in r]),
            lag_pct=100.0 * np.mean([x["klass"] == "lag" for x in r]),
            reached_pct=100.0 * np.mean([x["klass"] == "reached" for x in r]),
            place_on_face_pct=100.0 * np.mean([x["place_on_face"] for x in r]),
            path_match_ratio=med([x["path_match_ratio"] for x in r]),
            per_subject={s: dict(
                place_mm=med([x["place_mm"] for x in r if x["subject"] == s]),
                place_vert_mm=med([x["place_vert_mm"] for x in r
                                   if x["subject"] == s]),
                along_mm=med([x["along_mm"] for x in r if x["subject"] == s]),
                short_pct=100.0 * np.mean([x["klass"] == "short" for x in r
                                           if x["subject"] == s]))
                         for s in subs})
    return dict(test="D3 M1/M2 — pos@contact decomposed, LOSO over 3 bodies",
                status="FULL CORPUS, n = 8, pre-registered",
                frozen=FROZEN, d2_reference=D2_REF,
                scope=("EE-vs-EE in the demonstrated prop frame: the contact "
                       "offset cancels (§82), so D3's UNRESOLVED reference "
                       "cannot move these numbers — unlike every arrival-family "
                       "metric on this corpus"),
                aborts="cell A excluded from training AND scoring (pre-registered)",
                arms=agg, rows=rows)


def main() -> int:
    res = run()
    print(f"{'arm':14s} {'pos@contact':>11s} {'place':>7s} {'vert':>6s} "
          f"{'lat':>6s} {'along':>7s} {'along ms':>9s} {'short%':>7s} "
          f"{'place%':>7s}")
    for a in ARMS:
        v = res["arms"][a]
        print(f"{a:14s} {v['endpoint_mm']:11.1f} {v['place_mm']:7.1f} "
              f"{v['place_abs_vert_mm']:6.1f} {v['place_abs_lat_mm']:6.1f} "
              f"{v['along_mm']:7.1f} {v['along_ms']:9.0f} "
              f"{v['short_pct']:7.1f} {v['place_on_face_pct']:7.1f}")
    print("\nalong fraction of pos@contact — 'never placement at all' "
          "(D2: 62-69 %):")
    for a in ARMS:
        print(f"  {a:14s} {100*res['arms'][a]['along_frac_of_endpoint']:5.1f} %"
              f"   path-match ratio {res['arms'][a]['path_match_ratio']:.2f}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1, default=float))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
