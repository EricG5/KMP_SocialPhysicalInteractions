#!/usr/bin/env python3
"""D3 §136 — IS THERE ENOUGH CONTACT SPREAD TO NEED A MODEL, OR IS IT A MEAN?

PRE-REGISTERED 2026-09-06, before running.  ⛔ SCOPE: D3 ONLY.

THE QUESTION (Eric, 2026-09-06)
================================
⚑ **D3's null set does not contain a mean-output arm.**  `loso_n8_recut` carries
`hold` (stay at commit = ZERO correction) and `dist` (a 1-D lookup on
separation, which DOES vary with its input).  Neither is the constant-output
regressor, so *"the model has collapsed to the mean correction"* has never been
tested on this corpus.  ⛔ D1 carried `const`; D3 dropped it.

This is track C's failure mode (`kmp_development_archive`, §23: within-subject
relative-pose R² ~= -0.03 -- *a constant-output regressor in costume*) and
CLAUDE.md's ZERO-CORRECTION HAZARD, which predicts D3 is EXPOSED to it: the EE
travels ~92 mm against the fist's ~628 mm, so the correction is small and a
constant is nearly right.

THE TEST — two halves, and the FIRST one decides whether the second means anything
==================================================================================
⚑ **HALF 1: IS THERE ANYTHING TO EXPLAIN?**  Dispersion of the DEMONSTRATED
correction endpoint across takes, per axis, pooled and WITHIN SUBJECT.  ⛔ If the
demonstrated endpoints barely move, then "the model predicts the mean" is a
statement about the TASK, not a defect in the model, and no skill score is
readable.  Report dispersion beside every skill number (§23's rule).

**HALF 2: DOES THE MODEL BEAT THE MEAN?**  The null is the constant-output arm:
ignore the input, command the mean of the fold's TRAINING targets.  ⚑ It keeps
the §57 gate, so it holds then launches -- this isolates *does the output vary
with the input* from *does the arm time its launch*, which `hold` conflates.

    skill = 1 - MSE(model endpoint) / MSE(mean-arm endpoint)

skill <= 0  =>  COLLAPSED: the model is no better than driving to the mean.

⛔ **BOTH §23 GUARDS ARE MANDATORY AND BOTH ARE APPLIED.**
 (a) WITHIN-SUBJECT blocking -- a pooled score mostly measures per-person means,
     since a fold's neighbours are largely same-subject.  Reported separately.
 (b) The tautology is NAMED rather than removed: the demonstrated endpoint is
     approximately *where the fist was at contact*, because the two met.  So a
     high score is NOT evidence of anticipation -- it is evidence the output
     TRACKS THE INPUT, which is exactly and only what this test asks.
     ⛔ Do not re-read it as reactive content (§23's error).

⛔ COMMANDED, not executed (§78, §115.2).

Run::

    experiments/run_guarded.sh python3 experiments/d3_mean_collapse.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.d1_kmp import _tgt                                  # noqa: E402
from experiments.d2_kmp import KMP_KW, demo16                        # noqa: E402
from experiments.d3_abort_frontier import commanded                  # noqa: E402
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_phase_input import extend, in_p0                 # noqa: E402
from experiments.d3_post_window import extended_segs                 # noqa: E402
from experiments.d3_ref_construction import (                        # noqa: E402
    input_sorted_gmr_reference,
)
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold   # noqa: E402
from kmp_core.reactive import fit_reactive_kmp                       # noqa: E402
from scipy.spatial import cKDTree                                    # noqa: E402

OUT = Path("notes/d3/mean_collapse.json")
AX = ("x_toward_fist", "y_lateral", "z_up")


def _skill(pred, truth, null):
    mse_m = float(np.mean(np.sum((pred - truth) ** 2, axis=1)))
    mse_0 = float(np.mean(np.sum((null - truth) ** 2, axis=1)))
    return dict(rmse_model_mm=1e3 * mse_m ** .5, rmse_mean_arm_mm=1e3 * mse_0 ** .5,
                skill=float(1.0 - mse_m / mse_0) if mse_0 > 0 else None)


def main() -> int:
    subs = subjects()
    demos_tr, meta, subj, dtgt = [], [], [], []
    for s in subs:
        segs, m_ = load_d3(s)
        for sg, m in zip(segs, m_):
            f = featurize_take(sg, m)
            ex = extend(demo16(f), f, False)
            demos_tr.append(ex[:, subsample_hold(f)[0]])
            dtgt.append(np.asarray(_tgt(ex), float)[:3, -1].copy())  # demo endpoint
            meta.append(m); subj.append(s)
    subj = np.array(subj); dtgt = np.asarray(dtgt)
    S = sets(meta)
    TR = set(S["train"])
    SC = {i for i in S["score"] if meta[i]["cell"] != "A"}
    base_kw = dict(KMP_KW)
    KMP_KW.clear(); KMP_KW.update({**base_kw, "ref_builder": input_sorted_gmr_reference})

    rows = []
    for s in subs:
        tr = [i for i in np.where(subj != s)[0] if i in TR]
        tr_d = [demos_tr[i] for i in tr]
        kmp, _ = fit_reactive_kmp(tr_d, in_p0, _tgt, with_var=True, **KMP_KW)
        Y = np.hstack([_tgt(d) for d in tr_d]).T[:, :3]
        y_mean = Y.mean(axis=0)                     # the constant-output arm
        segs_x, keys = extended_segs(s, cells=None)
        mm = {m["segment_idx"]: m for m in meta if m["subject"] == s}
        want = {meta[i]["segment_idx"] for i in SC if meta[i]["subject"] == s}
        idx = {meta[i]["segment_idx"]: i for i in range(len(meta))
               if meta[i]["subject"] == s}
        for sg, key in zip(segs_x, keys):
            m = mm.get(key[1])
            if m is None or m["cell"] == "A" or key[1] not in want:
                continue
            cut = np.where(sg["t"] <= sg["t_abort"])[0]
            if len(cut) < 8:
                continue
            sub = {k: (v[cut] if isinstance(v, np.ndarray) and v.ndim
                       and len(v) == len(sg["t"]) else v) for k, v in sg.items()}
            st = commanded(kmp, None, sub, m, gap_scale=None)
            rows.append(dict(subject=s, segment_idx=int(key[1]),
                             model=st["corr"][:, -1].tolist(),
                             demo=dtgt[idx[key[1]]].tolist(),
                             mean_arm=y_mean.tolist()))
        print(f"  {s[3:5]} done", flush=True)

    P = np.array([r["model"] for r in rows])
    T = np.array([r["demo"] for r in rows])
    M = np.array([r["mean_arm"] for r in rows])
    sb = np.array([r["subject"] for r in rows])

    # ---- HALF 1: is there anything to explain? ---------------------------
    within = []
    for s in subs:
        k = sb == s
        if k.sum() > 2:
            within.append(T[k].std(axis=0, ddof=1))
    half1 = dict(
        n_takes=int(len(rows)),
        demo_endpoint_sd_pooled_mm={a: float(1e3 * v) for a, v in zip(AX, T.std(axis=0, ddof=1))},
        demo_endpoint_sd_within_subject_mm={a: float(1e3 * v) for a, v in
                                            zip(AX, np.mean(within, axis=0))},
        demo_endpoint_range_mm={a: float(1e3 * (T[:, i].max() - T[:, i].min()))
                                for i, a in enumerate(AX)},
        model_endpoint_sd_pooled_mm={a: float(1e3 * v) for a, v in zip(AX, P.std(axis=0, ddof=1))},
        sd_ratio_model_over_demo={a: float(P[:, i].std(ddof=1) / T[:, i].std(ddof=1))
                                  for i, a in enumerate(AX)})

    # ---- HALF 2: does the model beat the mean? ---------------------------
    pooled = _skill(P, T, M)
    per_subj, wskill = {}, []
    for s in subs:
        k = sb == s
        if k.sum() < 3:
            continue
        # within-subject null: that subject's OWN mean demonstrated endpoint
        null_w = np.repeat(T[k].mean(axis=0)[None], k.sum(), axis=0)
        d = _skill(P[k], T[k], null_w)
        per_subj[s[3:5]] = d
        if d["skill"] is not None:
            wskill.append(d["skill"])

    corr = {a: float(np.corrcoef(P[:, i], T[:, i])[0, 1]) for i, a in enumerate(AX)}

    out = dict(
        test="D3 §136 — contact-endpoint spread, and does the model beat a mean-output arm?",
        status="EXPLORATORY, PRE-REGISTERED. D3's null set had NO mean arm.",
        frozen=dict(
            half1="dispersion FIRST — if the demonstrated endpoints barely move, "
                  "'predicts the mean' describes the TASK, not a defect",
            null_arm="constant output = mean of the fold's TRAINING targets, §57 gate kept "
                     "so it holds then launches (which `hold` conflates)",
            skill="1 - MSE(model)/MSE(mean arm); <= 0 means COLLAPSED",
            guard_a="within-subject blocking, against the pooled score measuring "
                    "per-person means (§23)",
            guard_b="TAUTOLOGY NAMED, not removed: the demonstrated endpoint is ~where "
                    "the fist was at contact because they met. A high score shows the "
                    "output TRACKS THE INPUT — it is NOT evidence of anticipation (§23).",
            commanded_not_executed="§78, §115.2"),
        half1_dispersion=half1,
        half2_skill=dict(pooled=pooled, within_subject_mean_skill=(
            float(np.mean(wskill)) if wskill else None), per_subject=per_subj),
        endpoint_correlation_pooled=corr,
        rows=rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1))
    print(f"\nwrote {OUT}")
    print("HALF 1 demo endpoint sd (within-subject, mm):",
          {k: round(v, 1) for k, v in half1["demo_endpoint_sd_within_subject_mm"].items()})
    print("HALF 2 pooled skill %.3f   within-subject mean skill %s"
          % (pooled["skill"], out["half2_skill"]["within_subject_mean_skill"]))
    print("⛔ COMMANDED, not executed (§78, §115.2).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
