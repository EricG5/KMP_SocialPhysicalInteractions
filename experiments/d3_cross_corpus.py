"""D3 Phase 4.3 — does a model trained on D2 work on D3, and vice versa?

**The sharpest test this midway check can run, and it costs two fits.**  D3
changed the commit rule (α·head_height → a corpus constant), the cell structure,
the start-posture factor and the marker set.  Every other item in this
investigation asks whether D3 *looks* like D2; this one asks the question
directly: **does a map fitted on D2's five bodies transfer to D3's three?**

The pre-registered prediction, and where it comes from
-------------------------------------------------------
§89 measured that **bodies buy and takes do not** (≈19–31× in favour of people
over repetitions) and that the person curve is near-flat past two bodies.  So:

⚑ **If the protocol change did not break transfer, a model trained on D2's FIVE
bodies should score on a D3 subject at least as well as D3's own two-body LOSO
fold does.**  It has more bodies and far more takes; the only thing working
against it is that its training corpus was recorded under a different commit rule
and a different cell structure.  **A large shortfall is therefore evidence about
the protocol change, which is exactly what this check is for.**

⛔ **Confounds, declared before running — none of them is removable here.**

* **Different commit rule.**  D2 is ``α · head_height`` (with D2_05 re-recorded
  at a constant); D3 is a corpus constant 1.1277 m.  The model frame is
  commit-relative, so a commit-*placement* difference is removed by construction
  — **but that is the architecture's central claim, not an assumption this test
  is entitled to make.**  If transfer fails, "the frame did not absorb the rule
  change" is one of the live readings.
* **`hand_start_cue` exists only in D3**, so D2's training set contains no
  deliberate start-posture variation and D3's test queries include start
  postures D2 never saw.  This is *not* symmetric and it should make D2→D3
  harder than D3→D2.
* **Different cells**: D2 has H (hesitation), D3 has A (aborts).  ⛔ Aborts are
  excluded from the test set — an abort is not a bump, and the standing
  pre-registration holds them out.
* **Different contact-annotation quality** (Phase 1 F1) and a demonstration
  on-face rate 10.8 points lower on D3 (Phase 2.3), so the D3 *test* is harder
  in a way that has nothing to do with the model.
* **Training volume is not matched** (290 vs 132 takes) and deliberately so —
  matching it would answer a different question.  The §89 result says volume is
  the weak axis anyway.

⚑ **Both corpora are scored by the same code**, through the same metric modules,
with the same frozen hyperparameters and the same gate.  ``r_bar`` and the
training set come from the **training** corpus; the on-face reference is the test
subject's own latch, which is a scoring reference and never a model input (C8).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

import eval.d1_arrival as A
from experiments.d2_kmp import KMP_KW, demo16
from experiments.d2_prop_face import latch_reference as d2_latch
from experiments.d3_contact_offset import run as d3_offset
from experiments.d3_loso import _fold
from experiments.dataset_d2 import SUBJECTS as D2_SUBJECTS, load_d2
from experiments.dataset_d3 import load_d3, subjects as d3_subjects
from experiments.features_d2 import featurize_take, subsample_hold

OUT = Path("notes/d3/cross_corpus.json")

# Within-corpus references, for reading the transfer against something.
D3_OWN_LOSO = dict(on_face_pct=90.9, rmse_approach_mm=23.8,
                   source="notes/d3/loso.json (2 training bodies)")
D2_OWN_LOSO = dict(on_face_pct=91.7, rmse_approach_mm=21.5,
                   source="notes/d2/prop_face.json / loso.json (4 training "
                          "bodies)")


def _corpus(which: str):
    """Load and featurize a whole corpus into the ``_fold`` argument shape."""
    loader, subs = ((load_d3, d3_subjects()) if which == "D3"
                    else (load_d2, list(D2_SUBJECTS)))
    demos_tr, demos_ex, demos_sc, feats, meta_all, segs_sc, subj = \
        [], [], [], [], [], [], []
    r_bars = {}
    for s in subs:
        segs, meta = loader(s)
        f = [featurize_take(sg, m) for sg, m in zip(segs, meta)]
        r_bars[s] = A.calibrate_contact_surface(meta)["_r_bar"]
        for k, (sg, m) in enumerate(zip(segs, meta)):
            demos_ex.append(demo16(f[k]))
            demos_tr.append(demo16(f[k])[:, subsample_hold(f[k])[0]])
            demos_sc.append(demo16(f[k], m, contact_inclusive=True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k])
            meta_all.append(m)
            subj.append(s)
    return dict(subs=subs, demos_tr=demos_tr, demos_ex=demos_ex,
                demos_sc=demos_sc, feats=feats, meta=meta_all,
                segs_sc=segs_sc, subj=np.array(subj), r_bars=r_bars,
                is_abort=np.array([m.get("cell") == "A" for m in meta_all]))


def _merge(a: dict, b: dict) -> tuple[tuple, np.ndarray, np.ndarray, np.ndarray]:
    """Concatenate two corpora; return the ``_fold`` args plus index blocks."""
    args = tuple([a[k] + b[k] for k in ("demos_tr", "demos_ex", "demos_sc",
                                        "feats", "meta", "segs_sc")])
    na = len(a["demos_ex"])
    subj = np.concatenate([a["subj"], b["subj"]])
    return (args, np.arange(na), np.arange(na, na + len(b["demos_ex"])), subj)


def run() -> dict:
    d2, d3 = _corpus("D2"), _corpus("D3")
    refs = {s: np.asarray(v, float)
            for s, v in d3_offset()["reference_mm"].items()}
    refs |= {s: v for s, v in d2_latch()["ref"].items()}

    args, i_d2, i_d3, subj = _merge(d2, d3)
    abort = np.concatenate([d2["is_abort"], d3["is_abort"]])

    out = dict(
        test="D3 Phase 4.3 — cross-corpus transfer, D2 <-> D3",
        status="INTERIM — 3 of 8 D3 subjects",
        frozen=dict(
            prediction="if the protocol change did not break transfer, a model "
                       "trained on D2's FIVE bodies should score on D3 at least "
                       "as well as D3's own TWO-body LOSO fold (§89: bodies buy, "
                       "takes do not)",
            confounds=["different commit rule (alpha vs corpus constant)",
                       "hand_start_cue exists only in D3 — asymmetric",
                       "different cells (H vs A)",
                       "D3's demonstration on-face is 10.8 pts lower, so the D3 "
                       "test is harder independently of the model",
                       "training volume deliberately unmatched (290 vs 132)"],
            aborts_excluded="cell A is held out of the test set — an abort is "
                            "not a bump",
            r_bar="from the TRAINING corpus; the on-face reference is the test "
                  "subject's own latch (a scoring reference, never a model input)",
            hyperparameters="unchanged; the §57 gate applied, as in every other "
                            "D3 arm"),
        within_corpus_reference=dict(D3=D3_OWN_LOSO, D2=D2_OWN_LOSO),
        directions={})

    for name, tr_idx, te_idx, tr_key in (
            ("D2_to_D3", i_d2, i_d3, "D2"), ("D3_to_D2", i_d3, i_d2, "D3")):
        src = d2 if tr_key == "D2" else d3
        r_bar = np.mean([src["r_bars"][s] for s in src["subs"]], axis=0)
        te = np.array([i for i in te_idx if not abort[i]])
        res = _fold(*args, tr_idx, te, r_bar, refs, subj)
        # Per test subject, because a pooled number hides which body failed.
        per = {}
        for s in sorted(set(subj[te])):
            sel = np.array([i for i in te if subj[i] == s])
            per[s] = _fold(*args, tr_idx, sel, r_bar, refs, subj)
        out["directions"][name] = dict(
            n_train=len(tr_idx), n_test=len(te),
            n_train_bodies=len(src["subs"]),
            pooled=dict(
                on_face_pct=res["on_face_pct"],
                rmse_approach_mm=round(
                    res["windowed"]["kmp_gated"]["rmse_approach_mm"], 2),
                frac_err=round(
                    res["windowed"]["kmp_gated"]["frac_err_approach"], 4),
                never_arrives_pct=round(
                    res["arrival"]["kmp_gated"]["never_arrives_rate"] * 100, 1),
                cov_median=res["cov_median"],
                support_dist_median=res["support_dist_median"]),
            per_test_subject={s: dict(
                on_face_pct=v["on_face_pct"],
                rmse_approach_mm=round(
                    v["windowed"]["kmp_gated"]["rmse_approach_mm"], 2),
                cov_median=v["cov_median"],
                support_dist_median=v["support_dist_median"])
                for s, v in per.items()},
            full=res)
        p = out["directions"][name]["pooled"]
        print(f"{name}: train {len(tr_idx)} takes / "
              f"{len(src['subs'])} bodies -> test {len(te)}   "
              f"on-face kmp {p['on_face_pct']['kmp_gated']:.1f} % "
              f"(demo {p['on_face_pct']['demo']:.1f}, dist "
              f"{p['on_face_pct']['dist']:.1f})   RMSE "
              f"{p['rmse_approach_mm']:.1f} mm   cov {p['cov_median']:.3g}",
              flush=True)
    return out


def main() -> int:
    # §127.12 — promote the order-INVARIANT reference builder at the ENTRY POINT.
    # The default correspondence_gmr_reference is order-dependent; under the
    # frozen combined cut its degenerate cell (where two arms MUST agree) came
    # out at 5.0 pts of on-face.  Done here, not in _fold, so callers that pick
    # a builder themselves are unaffected.
    from experiments.d3_loso import _ref_builder as _rb
    KMP_KW.clear(); KMP_KW.update({**dict(KMP_KW), "ref_builder": _rb()})
    res = run()
    print("\nper test subject:")
    for name, d in res["directions"].items():
        for s, v in d["per_test_subject"].items():
            print(f"  {name:10s} {s:16s} on-face "
                  f"{v['on_face_pct']['kmp_gated']:5.1f} % "
                  f"(demo {v['on_face_pct']['demo']:5.1f})  RMSE "
                  f"{v['rmse_approach_mm']:5.1f} mm  cov {v['cov_median']:.3g}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1, default=str))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
