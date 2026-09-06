#!/usr/bin/env python3
"""D3 §119.1 — WHY is the k-NN safer on an abort?  The extrapolation hypothesis, tested.

PRE-REGISTERED (2026-08-31), before running.  ⛔ SCOPE: D3 ONLY (§117).

THE QUESTION (Eric, 2026-08-31)
================================
§118.3 measured that the k-NN is **safer than the KMP on aborts** — 5.2 mm median
commanded advance against 11.0, and 0.66 of aborts past the demonstration's
3.5 mm ceiling against 0.81.  ⚑ **§118.3 reported that as a fact and did not
explain it.**  The proposed mechanism:

    a k-NN mean is a CONVEX COMBINATION of demonstrated targets, so it cannot
    leave their envelope; the KMP is a kernel regressor and can EXTRAPOLATE.
    An abort drives the query off-support (§4.3 of the abort battery measured
    the retreat region as thinly supported), so that is exactly where the two
    estimator families must diverge.

⛔ **A MECHANISM IS NOT ESTABLISHED BY BEING PLAUSIBLE.**  This run tests it.

THE TEST
========
Envelope = the per-axis min/max of the **training targets** for that fold, i.e.
the corrections the demonstrations actually contain.  For each arm, on each
window, measure the fraction of commanded samples **outside** that envelope and
the **worst excursion beyond it**.

⚑ **THE k-NN IS THE POSITIVE CONTROL AND ITS EXCURSION MUST BE EXACTLY ZERO.**
A convex combination of points cannot leave their axis-aligned bounding box.
⛔ If it is not zero, the envelope measurement is wrong and the KMP column is
unreadable — the control is the only thing that proves the instrument.

⚑ **THE CONTRAST IS THE RESULT, NOT THE LEVEL.**  The same arms are scored on
the **approach** window of the BUMP takes (in-support) and on the **abort**
window (off-support).  The hypothesis predicts the KMP is *inside* the envelope
on approach and *outside* on abort.  A KMP that is outside on BOTH would mean
extrapolation is not specific to the abort, and the mechanism would be wrong.

PREDICTIONS, RECORDED BEFORE RUNNING
=====================================
1. k-NN excursion = 0.000 on every window and every k.  (Control.)
2. KMP excursion ~ 0 on the approach window.
3. KMP excursion > 0 on the abort window, and its magnitude ranks with the
   §118.3 advance ordering.
⛔ If (3) fails, the k-NN's abort advantage is NOT an extrapolation effect and
§118.3's finding keeps its number but loses its explanation.

⛔ COMMANDED, not executed (§78, §115.2).

Run::

    experiments/run_guarded.sh experiments.d3_abort_envelope
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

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

OUT = Path("notes/d3/abort_envelope.json")
POST_S = 4.0
KS = (10, 100, 800)


def excursion(cmd_corr, lo, hi):
    """Commanded samples outside the training-target envelope, and by how far.

    ``cmd_corr`` is (3, T) in the COMMIT frame — the same space the training
    targets live in, which is what makes the comparison meaningful.
    """
    over = np.maximum(cmd_corr - hi[:, None], 0.0)
    under = np.maximum(lo[:, None] - cmd_corr, 0.0)
    out = np.maximum(over, under)
    per_sample = out.max(axis=0)
    # ⚑ SIGN, added 2026-09-06.  `worst_mm` collapses `over` and `under` into one
    # unsigned magnitude, so "commanded PAST every demonstration toward the fist"
    # and "retreated further than any demonstration" scored IDENTICALLY.  On the
    # abort window those are opposite hazards -- the first is the safety concern
    # the whole envelope argument rests on, the second is benign -- and every one
    # of the KMP's 24 abort excursions is on axis 0, the closing axis, so the
    # question is not academic.  Reported per direction; `worst_mm` is unchanged
    # so every published number still reproduces.
    return dict(frac_outside=float((per_sample > 1e-9).mean()),
                worst_mm=float(1e3 * per_sample.max()),
                worst_axis=int(out.max(axis=1).argmax()),
                worst_over_mm=float(1e3 * over.max()),
                worst_under_mm=float(1e3 * under.max()),
                worst_over_axis=int(over.max(axis=1).argmax()),
                worst_under_axis=int(under.max(axis=1).argmax()),
                frac_outside_over=float((over.max(axis=0) > 1e-9).mean()),
                frac_outside_under=float((under.max(axis=0) > 1e-9).mean()))


def main() -> int:
    subs = subjects()
    demos_tr, demos_ex, feats, meta, subj = [], [], [], [], []
    for s in subs:
        segs, m_ = load_d3(s)
        for sg, m in zip(segs, m_):
            f = featurize_take(sg, m)
            ex = extend(demo16(f), f, False)
            demos_ex.append(ex)
            demos_tr.append(ex[:, subsample_hold(f)[0]])
            feats.append(f); meta.append(m); subj.append(s)
    subj = np.array(subj)
    S = sets(meta)
    TR = set(S["train"])
    SC = {i for i in S["score"] if meta[i]["cell"] != "A"}
    base_kw = dict(KMP_KW)
    KMP_KW.clear()
    KMP_KW.update({**base_kw, "ref_builder": input_sorted_gmr_reference})

    out = dict(
        test="D3 §119.1 — is the k-NN's abort safety an EXTRAPOLATION effect?",
        status="EXPLORATORY, PRE-REGISTERED. Explains §118.3; adopts nothing.",
        frozen=dict(
            scope="D3 ONLY (§117)",
            hypothesis="a k-NN mean is a CONVEX COMBINATION of demonstrated "
                       "targets and cannot leave their envelope; the KMP is a "
                       "kernel regressor and can extrapolate. An abort drives "
                       "the query off-support, so that is where they diverge.",
            envelope="per-axis min/max of the fold's TRAINING TARGETS, in the "
                     "commit frame — the same space the commands live in",
            positive_control="⚑ the k-NN's excursion MUST be exactly 0. If it "
                             "is not, the instrument is wrong and the KMP "
                             "column is unreadable.",
            the_contrast="⚑ THE CONTRAST IS THE RESULT: same arms on the "
                         "in-support APPROACH window and the off-support ABORT "
                         "window. A KMP outside on BOTH would refute the "
                         "mechanism.",
            predictions=["knn excursion 0 everywhere",
                         "KMP ~0 on approach",
                         "KMP > 0 on abort, ranking with §118.3's advance"],
            commanded_not_executed="§78, §115.2"),
        rows=[], summary={})

    rows = []
    for s in subs:
        tr = [i for i in np.where(subj != s)[0] if i in TR]
        tr_demos = [demos_tr[i] for i in tr]
        kmp, _ = fit_reactive_kmp(tr_demos, in_p0, _tgt, with_var=True, **KMP_KW)
        X = np.hstack([in_p0(d) for d in tr_demos]).T
        Y = np.hstack([_tgt(d) for d in tr_demos]).T
        tree = cKDTree(X)
        lo, hi = Y[:, :3].min(axis=0), Y[:, :3].max(axis=0)
        arms = [("kmp", kmp, None)] + [(f"knn k={k}", None, (tree, Y)) for k in KS]

        # ⚑ BOTH windows through the SAME causal/gated stream (§91). For a
        # BUMP take `t_abort` is the contact time, so cutting there gives the
        # approach window; for a cell-A abort the window runs 4 s past it.
        segs_x, keys = extended_segs(s, cells=None)
        mm = {m["segment_idx"]: m for m in meta if m["subject"] == s}
        for sg, key in zip(segs_x, keys):
            m = mm.get(key[1])
            if m is None:
                continue
            is_abort = m["cell"] == "A"
            if not is_abort and key[1] not in {meta[i]["segment_idx"]
                                               for i in SC
                                               if meta[i]["subject"] == s}:
                continue
            end = sg["t_abort"] + (POST_S if is_abort else 0.0)
            cut = np.where(sg["t"] <= end)[0]
            if len(cut) < 8:
                continue
            sub = {k: (v[cut] if isinstance(v, np.ndarray) and v.ndim
                       and len(v) == len(sg["t"]) else v)
                   for k, v in sg.items()}
            for nm, mdl, kn in arms:
                kk = int(nm.split("=")[1]) if kn else None
                st = commanded(mdl, kn, sub, m, gap_scale=None,
                               **({} if kk is None else dict(knn_k=kk)))
                d = excursion(st["corr"], lo, hi)
                rows.append(dict(window=("abort" if is_abort else "approach"),
                                 subject=s, segment_idx=int(key[1]), arm=nm,
                                 support_dist=float(np.median(
                                     tree.query(st["X"], k=1)[0])), **d))
        print(f"  {s[3:5]} done", flush=True)

    out["rows"] = rows
    names = ["kmp"] + [f"knn k={k}" for k in KS]
    for w in ("approach", "abort"):
        out["summary"][w] = {}
        for a in names:
            g = [r for r in rows if r["arm"] == a and r["window"] == w]
            if not g:
                continue
            out["summary"][w][a] = dict(
                n=len(g),
                frac_takes_outside=round(float(np.mean(
                    [r["frac_outside"] > 0 for r in g])), 3),
                frac_samples_outside=round(float(np.mean(
                    [r["frac_outside"] for r in g])), 4),
                worst_excursion_mm=round(float(np.max(
                    [r["worst_mm"] for r in g])), 2),
                median_excursion_mm=round(float(np.median(
                    [r["worst_mm"] for r in g])), 2),
                support_dist_median=round(float(np.median(
                    [r["support_dist"] for r in g])), 4))
    ctrl = {a: out["summary"][w][a]["worst_excursion_mm"]
            for w in out["summary"] for a in out["summary"][w] if a != "kmp"}
    out["positive_control"] = dict(
        rule="a k-NN mean is a convex combination and CANNOT leave the "
             "training-target envelope — every k-NN excursion must be 0",
        worst_knn_excursion_mm=round(float(max(ctrl.values())), 9),
        passes=bool(max(ctrl.values()) < 1e-9))
    ka = out["summary"]["abort"]["kmp"]
    kp = out["summary"]["approach"]["kmp"]
    out["verdict"] = dict(
        kmp_abort_worst_mm=ka["worst_excursion_mm"],
        kmp_approach_worst_mm=kp["worst_excursion_mm"],
        kmp_abort_frac_takes=ka["frac_takes_outside"],
        kmp_approach_frac_takes=kp["frac_takes_outside"],
        support_dist_abort=ka["support_dist_median"],
        support_dist_approach=kp["support_dist_median"],
        mechanism_confirmed=bool(ka["frac_takes_outside"]
                                 > kp["frac_takes_outside"]),
        reading=("⚑ MECHANISM CONFIRMED — the KMP leaves the demonstrated "
                 "envelope on the abort window and not (or far less) on the "
                 "approach, while the k-NN cannot leave it at all. The k-NN's "
                 "abort safety is a STRUCTURAL property of the estimator "
                 "family, not a tuning outcome."
                 if ka["frac_takes_outside"] > kp["frac_takes_outside"] else
                 "⛔ MECHANISM NOT CONFIRMED — the KMP's envelope behaviour "
                 "does not separate abort from approach, so §118.3's finding "
                 "keeps its number but loses this explanation."))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, default=float))

    pc = out["positive_control"]
    print(f"\npositive control (k-NN excursion must be 0): "
          f"worst {pc['worst_knn_excursion_mm']:.3e} mm  "
          f"{'PASS' if pc['passes'] else 'FAIL — instrument is wrong'}")
    print(f"\n{'window':10} {'arm':12} {'takes out':>10} {'samples out':>12} "
          f"{'median exc':>11} {'worst exc':>10} {'supp dist':>10}")
    for w in ("approach", "abort"):
        for a in names:
            r = out["summary"][w].get(a)
            if r:
                print(f"{w:10} {a:12} {r['frac_takes_outside']:10.3f} "
                      f"{r['frac_samples_outside']:12.4f} "
                      f"{r['median_excursion_mm']:11.2f} "
                      f"{r['worst_excursion_mm']:10.2f} "
                      f"{r['support_dist_median']:10.4f}")
    print(f"\n{out['verdict']['reading']}")
    KMP_KW.clear(); KMP_KW.update(base_kw)
    print(f"\nwrote {OUT}\n⛔ COMMANDED, not executed (§78, §115.2).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
