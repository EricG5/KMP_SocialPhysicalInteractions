#!/usr/bin/env python3
"""W-FRAME stage 2b — the LOSO CURVE OVER TRAINING BODIES, **PER FRAME**.

PRE-REGISTERED 2026-09-06.  ⛔ SCOPE: D3 ONLY.  ⛔ Sibling — `d3_frame_ablation`,
`d3_loso` and `d2_frame_ablation` are all untouched.

THE QUESTION (Eric)
===================
Contribution 1 says performance holds as training bodies are added.  ⚑ **Shown for
the shipped structure alone that is not a result about the STRUCTURE** — it could
be a property of the task.  This runs the same curve for all three structures, so
the claim is *this structure's* curve against the alternatives'.

⛔ AND IT MUST CARRY ITS FLOOR — §132.7 / §1.3 OF THE WORK ORDER
=================================================================
§132.7 measured D3's person curve and returned a **NULL**: endpoints k = 1 -> 7
moved 2.1-7.0 pts against a **k = 1 within-fold draw spread of 58.4 / 41.6 pts**,
i.e. **8-20x inside the floor**.  ⚑ **So a FLAT curve is the expected outcome for
EVERY frame and proves nothing on its own.**

⚑ **THE READABLE STATISTIC IS THE SEPARATION BETWEEN CURVES AT MATCHED `k`,
against the draw spread at that same `k`** — never the flatness of any one curve.
⛔ If the three curves are indistinguishable at every `k`, the honest report is
*"no resolvable frame effect in the low-body regime"* and §138.3's paired result
carries the claim alone.

DESIGN
======
For each test body `s` (8 of them) the training pool is the other 7.  For each
`k` in :data:`KS`, draw `N_DRAW` random `k`-body subsets of that pool (⚑ `k = 7`
has exactly one subset, so its draw count is 1 and its spread is `None` — recorded
as ABSENT, never fabricated, §132.7's own handling).

**PAIRED BY CONSTRUCTION:** the same (test body, k, draw index) uses the **same
body subset** for every frame, so a frame difference at a cell is not a difference
in which bodies were drawn.  ⚑ That is what makes §138.3's pairing available here
too, and it is why the RNG is seeded per cell rather than per run.

⛔ PRIMARY METRIC IS APPROACH RMSE.  `on-face %` is recorded and **cannot rank
frames** (§90.6): on D3 `base->base` scores 90.3 % while being 2.25x worse on RMSE.

⛔ RE-CUT ONLY — run through ``d3_recut_rerun.py``.
⛔ COMMANDED, not executed (§78, §115.2).
"""
from __future__ import annotations

import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json                                                          # noqa: E402
import sys                                                           # noqa: E402
from itertools import combinations                                   # noqa: E402
from pathlib import Path                                             # noqa: E402

import numpy as np                                                   # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import experiments.d3_loso as L                                      # noqa: E402
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_contact_offset import run as offset_run          # noqa: E402
from experiments.d3_frame_ablation import _fold_framed, _load        # noqa: E402
from experiments.d3_ref_construction import (                        # noqa: E402
    input_sorted_gmr_reference,
)
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402

OUT = Path("notes/d3/frame_curve.json")
KS = (1, 2, 3, 4, 5, 7)
N_DRAW = 3
SEED = 20260906
FRAMES = (("commit", "commit"), ("origin", "origin"), ("base", "base"))


def _subsets(pool, k, n_draw, seed):
    """The SAME subsets for every frame — paired by construction."""
    pool = sorted(pool)
    all_c = list(combinations(pool, k))
    if len(all_c) <= n_draw:
        return [list(c) for c in all_c]
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(all_c), size=n_draw, replace=False)
    return [list(all_c[i]) for i in idx]


def main() -> int:
    base_kw = dict(L.KMP_KW)
    L.KMP_KW.clear()
    L.KMP_KW.update({**base_kw, "ref_builder": input_sorted_gmr_reference})

    curves = {}
    for in_f, out_f in FRAMES:
        key = f"{in_f}->{out_f}"
        print(f"\n=== {key} ===", flush=True)
        subs, subj, r_bars, args, meta = _load(in_f, out_f)
        refs = {s: np.asarray(v, float)
                for s, v in offset_run()["reference_mm"].items()}
        r_bar = np.mean([r_bars[s] for s in subs], axis=0)
        S = sets(meta)
        TR = set(S["train"])
        SC = {i for i in S["score"] if meta[i]["cell"] != "A"}

        cells = {}
        for k in KS:
            per_draw = []
            for si, s in enumerate(subs):
                te = np.array([i for i in np.where(subj == s)[0] if i in SC])
                pool = [o for o in subs if o != s]
                # seed depends on (test body, k) ONLY — never on the frame
                for di, bodies in enumerate(_subsets(pool, k, N_DRAW,
                                                     SEED + 1000 * si + k)):
                    tr = np.array([i for i in range(len(meta))
                                   if subj[i] in bodies and i in TR])
                    f = _fold_framed(*args, tr, te, r_bar, refs, subj)
                    per_draw.append(dict(
                        subject=s, k=k, draw=di, bodies=bodies,
                        n_train=int(len(tr)),
                        appr_mm=float(f["windowed"]["kmp_gated"]["rmse_approach_mm"]),
                        on_face_pct=float(f["on_face_pct"]["kmp_gated"]),
                        knn_appr_mm=float(f["windowed"]["knn_k100"]["rmse_approach_mm"])))
            v = np.array([r["appr_mm"] for r in per_draw])
            # ⚑ WITHIN-FOLD spread — §89.2: the POOLED spread is dominated by
            # which body is tested, not by sampling, so it is the wrong null.
            wf = []
            for s in subs:
                x = [r["appr_mm"] for r in per_draw if r["subject"] == s]
                if len(x) > 1:
                    wf.append(float(np.std(x, ddof=1)))
            cells[k] = dict(
                mean_appr_mm=float(v.mean()), median_appr_mm=float(np.median(v)),
                pooled_sd_mm=float(np.std(v, ddof=1)) if len(v) > 1 else None,
                within_fold_sd_mm=(float(np.mean(wf)) if wf else None),
                mean_on_face_pct=float(np.mean([r["on_face_pct"] for r in per_draw])),
                mean_knn_appr_mm=float(np.mean([r["knn_appr_mm"] for r in per_draw])),
                n_cells=len(per_draw), draws=per_draw)
            print(f"  k={k}  appr {cells[k]['mean_appr_mm']:7.2f}  "
                  f"within-fold sd {cells[k]['within_fold_sd_mm'] or float('nan'):6.2f}  "
                  f"(n={len(per_draw)})", flush=True)
        curves[key] = cells

    # ---- separation between frames at matched k, against the draw spread ----
    sep = {}
    ref = curves.get("commit->commit")
    if ref:
        for key, cells in curves.items():
            if key == "commit->commit":
                continue
            rows = {}
            for k in KS:
                d = cells[k]["mean_appr_mm"] - ref[k]["mean_appr_mm"]
                fl = max(x for x in (cells[k]["within_fold_sd_mm"],
                                     ref[k]["within_fold_sd_mm"]) if x is not None) \
                    if (cells[k]["within_fold_sd_mm"] or ref[k]["within_fold_sd_mm"]) else None
                # paired over (subject, draw) cells
                a = {(r["subject"], r["draw"]): r["appr_mm"] for r in cells[k]["draws"]}
                b = {(r["subject"], r["draw"]): r["appr_mm"] for r in ref[k]["draws"]}
                common = sorted(set(a) & set(b))
                pd = np.array([a[c] - b[c] for c in common])
                rows[k] = dict(
                    delta_mm=float(d),
                    floor_within_fold_sd_mm=fl,
                    delta_over_floor=(float(d / fl) if fl else None),
                    paired_mean_delta_mm=float(pd.mean()) if len(pd) else None,
                    paired_cells_worse=int((pd > 0).sum()), paired_n=len(pd))
            sep[key] = rows

    out = dict(
        test="W-FRAME stage 2b — LOSO curve over training bodies, PER FRAME",
        status="PRE-REGISTERED. RE-CUT ONLY.",
        frozen=dict(
            question="is the curve's flatness a property of THIS STRUCTURE or of "
                     "the task? Shown for one frame it cannot tell them apart.",
            floor="§132.7 returned a NULL on D3's person curve — endpoints moved "
                  "2.1-7.0 pts against a k=1 within-fold spread of 58.4/41.6 pts, "
                  "8-20x inside. ⚑ A FLAT curve is EXPECTED for every frame and "
                  "proves nothing alone.",
            readable="SEPARATION BETWEEN CURVES at matched k, against the draw "
                     "spread at that k — never the flatness of one curve.",
            null_source="WITHIN-FOLD spread (§89.2): the pooled spread is "
                        "dominated by WHICH BODY is tested, not by sampling.",
            pairing="the same (test body, k, draw) uses the SAME body subset for "
                    "every frame — seeded per cell, never per frame — so a frame "
                    "difference is not a difference in which bodies were drawn",
            k7="C(7,7)=1, so k=7 has one draw and NO spread — recorded as absent, "
               "never fabricated (§132.7)",
            metric="PRIMARY approach RMSE. ⛔ on-face % CANNOT rank frames (§90.6).",
            commanded_not_executed="§78, §115.2"),
        ks=list(KS), n_draw=N_DRAW, seed=SEED,
        curves=curves, separation_vs_commit=sep)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, default=float))
    print(f"\nwrote {OUT}")
    print("⛔ COMMANDED, not executed (§78, §115.2).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
