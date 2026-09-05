"""D3 Phase 4.1 — first KMP fit on D3, within-subject.

**Subject: D3_P2, declared before running and not chosen on results.** It is the
session with the fewest problems on every channel Phase 1–3 measured: admission
rejects 6.8 % (against 31.8 % and 22.7 %), no within-session drift (|t| < 0.6 on
both channels), latch windows still to 2.6–4.2 mm, contact annotation
reproducing to 0.89 mm, and a demonstration on-face rate of 93.2 % — the one D3
session in D2's family. Same rationale D2 used to pick D2_03: **the subject least
likely to confound a *first* fit with a corpus defect.**

⚑ **This is a sanity read, not a result.**  Its job is to show the machinery
lands on D3 at all, on one clean subject, before LOSO is asked to mean anything.
The claims live in Phase 4.2.

Everything frozen from D2, nothing re-tuned
--------------------------------------------
Input ``[sep, closing speed]``; hyperparameters unchanged from the D1 fit
(``KMP_KW`` imported from :mod:`experiments.d2_kmp`); hold **subsampled** at fit
time under the frozen policy; no stall repair (D3's ``dt`` is 4.167 ms median
with one frame above 20 ms in the whole corpus, and the loader records it).
⛔ **Re-tuning on D3 would make every D2↔D3 comparison a tuning result.**

The bar is the same as W5's, and it is not "is the error small"
----------------------------------------------------------------
On this corpus the EE moves 71–100 mm against the fist's 581–650 mm, so absolute
error is small for every arm by construction — and **it is smaller on D3 than on
D2** (EE ÷ fist 0.116–0.172 against D2's 0.16–0.19), which makes ``hold`` a
*stronger* baseline here, not a weaker one. The question is whether the map beats
``dist`` on the approach window **and** on the never-arrives rate, which is the
part a 1-D lookup structurally cannot do.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

import eval.d1_arrival as A
import eval.d1_metrics as M
from experiments.d1_arrival import to_base
from experiments.d1_kmp import SUB, _tgt, comparators
from experiments.d2_arrival import sc_index
from experiments.d2_kmp import KMP_KW, demo16, in_sep, in_sep_close
from experiments.dataset_d3 import load_d3
from experiments.features_d2 import featurize_take, subsample_hold
from kmp_core.reactive import fit_reactive_kmp
from experiments.d3_loso import _ref_builder  # noqa: E402  # §127.12 order-invariant reference builder

OUT = Path("notes/d3/kmp_w5.json")
SUBJECT = "D3_P2_Session"
BASELINES = ("hold", "dist")
ARMS = {"kmp [sep]": in_sep, "kmp [sep,closing]": in_sep_close}

# D2's W5 figures on its own chosen subject, for scale only.  ⛔ NOT a bar: a
# different corpus, a different subject and a different commit rule.
D2_W5_REFERENCE = dict(subject="D2_03", note="scale reference only, not a bar")


def run(subject: str = SUBJECT) -> dict:
    segs, meta = load_d3(subject)
    feats = [featurize_take(sg, m) for sg, m in zip(segs, meta)]
    demos_ex = [demo16(f) for f in feats]
    demos_sc = [demo16(f, m, contact_inclusive=True)
                for f, m in zip(feats, meta)]
    segs_sc = [A.scoring_seg(sg, m) for sg, m in zip(segs, meta)]
    demos_sub = [d[:, subsample_hold(f)[0]] for f, d in zip(feats, demos_ex)]

    cal = A.calibrate_contact_surface(meta)
    r_bar = cal["_r_bar"]

    names = list(ARMS) + list(BASELINES)
    rows_m = {n: [] for n in names}
    rows_a = {n: [] for n in names}
    n_takes = len(demos_ex)

    for i in range(n_takes):
        tr = [demos_sub[j] for j in range(n_takes) if j != i]

        true = demos_ex[i][0:3, ::SUB]
        t_w = feats[i]["t_rel"][::SUB]
        cmp_w = comparators(tr, demos_ex[i], true.shape[1])
        cmp_w["hold"] = np.zeros_like(true)

        sc = segs_sc[i]
        idx = sc_index(len(sc["t"]))
        t_pred = np.asarray(sc["t"], float)[idx]
        p0, R_base = feats[i]["p0"], feats[i]["R_base"]
        cmp_a = comparators(tr, demos_sc[i], len(idx), idx=idx)
        cmp_a["hold"] = np.zeros((3, len(idx)))

        for b in BASELINES:
            rows_m[b].append(M.score(cmp_w[b], true, t_w))
            rows_a[b].append(A.score_arrival(to_base(cmp_a[b], p0, R_base),
                                             t_pred, sc, meta[i], r_bar))

        for name, fn in ARMS.items():
            kmp, _ = fit_reactive_kmp(tr, fn, _tgt, **{**KMP_KW, "ref_builder": _ref_builder()})
            s_w = fn(demos_ex[i])[:, ::SUB]
            pred_w = np.array([kmp.predict_mean(s_w[:, k])
                               for k in range(s_w.shape[1])]).T
            rows_m[name].append(M.score(pred_w, true, t_w))
            s_a = fn(demos_sc[i])[:, idx]
            pred_a = np.array([kmp.predict_mean(s_a[:, k])
                               for k in range(s_a.shape[1])]).T
            rows_a[name].append(A.score_arrival(to_base(pred_a, p0, R_base),
                                                t_pred, sc, meta[i], r_bar))

    # The common subset is taken over the arms actually being COMPARED.
    # Including `hold` makes it degenerate — it never arrives by construction,
    # so the intersection empties and the survivorship correction reports
    # nothing.
    compare = list(ARMS) + ["dist"]
    common = [all(not rows_a[n][k]["never_arrives"] for n in compare)
              for k in range(n_takes)]

    return dict(
        test="D3 Phase 4.1 — first KMP fit on D3, within-subject",
        status="SANITY READ, not a result — 3 of 8 subjects, one clean session",
        subject=subject, n_takes=n_takes,
        subject_choice=("declared before running: the session with the fewest "
                        "problems on every Phase 1-3 channel — 6.8 % admission "
                        "rejects, no drift, still latches, 93.2 % demo on-face"),
        frozen=dict(
            input="[sep, closing speed]",
            hyperparameters="unchanged from the D1/D2 fit; NOT tuned here",
            hold_policy="subsampled at fit time (frozen D2 policy)",
            stall_repair="not applied; dt verified clean by the loader",
            gate="beat `dist` on approach RMSE / frac_err AND on never-arrives; "
                 "`hold` is the floor, not the target",
            cross_stream_ceiling_ms=25.0),
        d2_reference=D2_W5_REFERENCE,
        contact_surface={k: v for k, v in cal.items() if not k.startswith("_")},
        windowed={n: M.aggregate(rows_m[n]) for n in names},
        arrival={n: A.aggregate_arrival(rows_a[n], common) for n in names},
        n_common=int(sum(common)), common_over=compare)


def main() -> int:
    res = run()
    print(f"{res['subject']} — {res['n_takes']} takes, LOTO within subject "
          f"(common arrival subset: {res['n_common']})\n")
    print(f"{'arm':22s} {'appr RMSE':>10s} {'frac_err':>9s} {'pos@contact':>12s} "
          f"{'never%':>8s} {'dt ms':>8s}")
    for n in list(ARMS) + list(BASELINES):
        w, a = res["windowed"][n], res["arrival"][n]
        print(f"{n:22s} {w['rmse_approach_mm']:10.1f} "
              f"{w.get('frac_err_approach', float('nan')):9.3f} "
              f"{w.get('endpoint_mm', float('nan')):12.1f} "
              f"{a['never_arrives_rate'] * 100:8.1f} "
              f"{a.get('dt_median_ms', float('nan')):8.1f}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1, default=str))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
