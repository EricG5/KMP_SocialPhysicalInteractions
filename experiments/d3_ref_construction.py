#!/usr/bin/env python3
"""Is §103.5's resolution floor caused by the REFERENCE CONSTRUCTION? Two tests.

§100.2/§103.5 measured a training-ORDER effect that did NOT shrink when the
training set tripled (approach-RMSE spread 4.67 -> 4.43 mm).  §97 named a
candidate mechanism; this module tests it before Phase 2 reads any comparison.

THE MECHANISM, located to one line.  ``correspondence_gmr_reference``
(``kmp_core/reactive.py``) selects its reference inputs as::

    idx = np.linspace(0, Data.shape[1] - 1, n_ref).round().astype(int)

i.e. by POSITION in the concatenated sample array.  Permuting the demo order
permutes that array, so a different 120 of the ~54 000 training samples become
the reference.  ⚑ Nothing else in the builder is order-sensitive: the GMM init
bins on ``order``, which is a per-demo 0->1 progression and therefore a function
of each sample's VALUE, not its index.  So this one line should account for the
whole effect.

⚑ PRE-REGISTERED, FROZEN BEFORE RUNNING:

  TEST A — ``n_ref`` sweep {60, 120, 240, 480} at fixed everything else.
      If the mechanism is index-based selection, the order spread is a sampling
      effect over WHICH samples get picked, so it must **fall monotonically as
      n_ref rises** (at n_ref -> Ntot every ordering picks the same set and the
      spread is exactly 0).  ⛔ A FLAT sweep FALSIFIES the mechanism and the
      input-space fix would be unmotivated.

  TEST B — an order-INVARIANT builder at the shipped n_ref = 120.
      Identical to the shipped builder except that the reference samples are
      chosen by a linspace over the samples SORTED BY THEIR INPUT VALUES
      (lexicographic), which is a function of the data and not of the order it
      arrived in.  Prediction: spread **exactly 0**.
      ⚑ Test B also reports the metric LEVELS, because "the spread vanished" is
      only half the question -- if the levels move, the fix is not free.

⛔ NOTHING IS ADOPTED HERE.  ``kmp_core/reactive.py``, ``d2_kmp.KMP_KW`` and
``d3_loso.py`` are untouched; the sweep overrides ``KMP_KW`` locally and restores
it.  Every D2 number was produced under the shipped construction, so changing it
is a METHOD CHANGE for a separate, explicit decision.

FOLD CHOICE, and it is deliberate.  P6 (RMSE spread 4.43, the max) and P8
(covariance spread 2.329, the 8x swing) -- the two folds the effect is worst on.
⛔ A fold whose spread is already ~0 cannot discriminate between the hypotheses,
so testing on the worst two is the powered choice, not a flattering one.  It
also means these numbers are an UPPER bound on the corpus and must not be quoted
as the typical case.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import eval.d1_arrival as A                                        # noqa: E402
import experiments.d3_loso as L                                    # noqa: E402
from experiments.d2_kmp import demo16                              # noqa: E402
from experiments.d3_admission import sets                          # noqa: E402
from experiments.d3_contact_offset import run as offset_run        # noqa: E402
from experiments.dataset_d3 import load_d3, subjects               # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold  # noqa: E402
from kmp_core.reactive import _init_gmm_ordered, em_gmm, gmr       # noqa: E402

OUT = Path("notes/d3/ref_construction.json")
N_REFS = (60, 120, 240, 480)
N_SHUFFLE = 3                     # + the loader order = 4 orderings per cell
SEED = 20260825
FOLDS = ("D3_P6_Session", "D3_P8_Session")
KEYS = ("rmse_approach_mm", "on_face_pct", "cov_median")


def input_sorted_gmr_reference(train_demos, input_fn, target_fn, *,
                               n_states=8, n_ref=100, relative_regularization=False):
    """``correspondence_gmr_reference`` with an ORDER-INVARIANT reference pick.

    By default, the only change is which columns become reference inputs: a linspace over
    the samples sorted lexicographically by their INPUT values, rather than over
    their position in the concatenated array.  ⚠ The choice of sort key is
    itself a design decision — this tests whether order-invariance removes the
    spread, not that lexicographic order is the best selector.

    ``relative_regularization`` is an experimental opt-in: train and condition
    in training-standardized joint coordinates, then restore output units.
    This makes all covariance regularizers fractions of training variance.
    """
    I = input_fn(train_demos[0]).shape[0]
    O = target_fn(train_demos[0]).shape[0]
    ins, outs, order = [], [], []
    for d in train_demos:
        ins.append(input_fn(d))
        outs.append(target_fn(d))
        order.append(np.linspace(0.0, 1.0, d.shape[1]))
    Xin, Xout = np.hstack(ins), np.hstack(outs)
    order = np.hstack(order)
    Data = np.vstack([Xin, Xout])

    from kmp_core.gmm_gmr import training_variance
    sd = np.sqrt(training_variance(Data)) if relative_regularization else np.ones(I + O)
    if relative_regularization:
        Data = Data / sd[:, None]
    scale = np.ones(I + O) if relative_regularization else None
    model = em_gmm(Data, _init_gmm_ordered(
        Data, order, n_states, diag_reg=1e-8 if scale is None else 1e-8 * scale),
        variance_scale=scale)

    # ---- the one changed line ----
    rank = np.lexsort(tuple(Xin[i] for i in range(I - 1, -1, -1)))
    idx = rank[np.linspace(0, rank.size - 1, n_ref).round().astype(int)]

    ref_in = Xin[:, idx]
    out_mean, out_cov = gmr(model, ref_in / sd[:I, None], in_idx=list(range(I)),
                            out_idx=list(range(I, I + O)))
    out_mean *= sd[I:, None]
    out_cov *= sd[I:, None, None] * sd[None, I:, None]
    ref = [dict(s=ref_in[:, n].copy(), mu=out_mean[:, n].copy(),
                sigma=out_cov[:, :, n].copy()) for n in range(n_ref)]
    return ref, dict(I=I, O=O, ref_inputs=ref_in, n_states=n_states, n_ref=n_ref)


def _pull(f, key):
    if key == "on_face_pct":
        return f["on_face_pct"]["kmp_gated"]
    if key == "cov_median":
        return f["cov_median"]
    return f["windowed"]["kmp_gated"][key]


def run() -> dict:
    refs = {s: np.asarray(v, float) for s, v in offset_run()["reference_mm"].items()}
    subs = subjects()
    demos_tr, demos_ex, demos_sc, feats, meta_all, segs_sc, subj = [], [], [], [], [], [], []
    r_bars = {}
    for s in subs:
        segs, meta = load_d3(s)
        f = [featurize_take(sg, m) for sg, m in zip(segs, meta)]
        r_bars[s] = A.calibrate_contact_surface(meta)["_r_bar"]
        for k, (sg, m) in enumerate(zip(segs, meta)):
            demos_ex.append(demo16(f[k]))
            demos_tr.append(demo16(f[k])[:, subsample_hold(f[k])[0]])
            demos_sc.append(demo16(f[k], m, contact_inclusive=True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k]); meta_all.append(m); subj.append(s)
    subj = np.array(subj)
    r_bar = np.mean([r_bars[s] for s in subs], axis=0)
    args = (demos_tr, demos_ex, demos_sc, feats, meta_all, segs_sc)
    S = sets(meta_all)
    TR, TE = set(S["train"]), set(S["score"])
    base_kw = dict(L.KMP_KW)

    def cell(fold, **over):
        te = np.array([i for i in np.where(subj == fold)[0] if i in TE])
        tr = np.array([i for i in np.where(subj != fold)[0] if i in TR])
        L.KMP_KW.clear(); L.KMP_KW.update({**base_kw, **over})
        try:
            runs = [L._fold(*args, tr, te, r_bar, refs, subj)] + [
                L._fold(*args, tr, te, r_bar, refs, subj, shuffle_seed=SEED + i)
                for i in range(N_SHUFFLE)]
        finally:
            L.KMP_KW.clear(); L.KMP_KW.update(base_kw)
        return {k: dict(values=[round(float(_pull(f, k)), 4) for f in runs],
                        mean=round(float(np.mean([_pull(f, k) for f in runs])), 4),
                        spread=round(float(np.ptp([_pull(f, k) for f in runs])), 4))
                for k in KEYS}

    out = dict(
        test="does the reference construction cause §103.5's order floor?",
        frozen=dict(
            mechanism="correspondence_gmr_reference picks reference inputs by "
                      "POSITION in the concatenated sample array (reactive.py "
                      "line 134), so permuting demos picks different samples",
            test_A="n_ref sweep; prediction: spread FALLS MONOTONICALLY with "
                   "n_ref. A flat sweep FALSIFIES the mechanism.",
            test_B="order-invariant builder at n_ref=120; prediction: spread "
                   "EXACTLY 0. Levels reported too — a fix that moves the "
                   "levels is not free.",
            folds=list(FOLDS),
            fold_choice="the two WORST folds of §103.5 — a fold at ~0 spread "
                        "cannot discriminate. These are an UPPER bound, not the "
                        "typical case.",
            n_orderings=N_SHUFFLE + 1, adopted="NOTHING — this is a measurement"),
        test_A={}, test_B={})

    for fold in FOLDS:
        out["test_A"][fold] = {}
        for nr in N_REFS:
            r = cell(fold, n_ref=nr)
            out["test_A"][fold][str(nr)] = r
            print(f"A  {fold[3:5]}  n_ref={nr:4d}  " + "  ".join(
                f"{k}: spread {r[k]['spread']:7.3f} mean {r[k]['mean']:8.3f}"
                for k in KEYS), flush=True)
        r = cell(fold, ref_builder=input_sorted_gmr_reference)
        out["test_B"][fold] = r
        print(f"B  {fold[3:5]}  input-sorted  " + "  ".join(
            f"{k}: spread {r[k]['spread']:7.3f} mean {r[k]['mean']:8.3f}"
            for k in KEYS), flush=True)
    return out


def main() -> int:
    res = run()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
