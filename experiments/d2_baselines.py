"""W3 — the D2 baseline table, within-subject, BEFORE any KMP is fitted.

**Why this runs before the model.** On this corpus the fist travels ~620 mm while
the EE travels ~105 mm, so **"stay at commit" is a strong baseline by
construction** — right for the majority of frames and approximately right for
many takes.  A model number without this table underneath it is uninterpretable.
The question W5 has to answer is not "is the error small" but "does the output
vary with the input in a way ``hold`` and ``dist`` cannot reproduce".

Comparators — reused verbatim, not reimplemented
------------------------------------------------
``hold``   predict zero correction: stay where the DMP put you.  **Mandatory in
           every table** (zero-correction hazard, rule 1).  A margin over
           naive-mean measures nothing here; a margin over ``hold`` is the
           minimum meaningful claim.
``const``  the mean training correction — output range with no input dependence.
``sched``  DMP-alone: trigger at a separation threshold learned from training,
           then run the mean displacement profile over a fixed absolute
           duration.  Timing is predefined, which is the property under test.
``dist``   1-D lookup of mean displacement keyed on **separation**.  No timing
           knowledge, and on D1 the strongest non-learned baseline (33.8 mm
           approach, shape r 0.965).  This is the real competitor.

``const`` / ``sched`` / ``dist`` come from :func:`experiments.d1_kmp.comparators`
and the scoring from :mod:`eval.d1_metrics`, both **unmodified**.  That is
deliberate: it makes the D2 baseline definitions bit-identical to the D1 ones, so
the D1↔D2 delta is a corpus difference and not a scorer difference.  The D2
featurizer emits the same 12-row layout those helpers expect (rows 0:3 the
correction, 6:9 the separation), which is what makes the reuse free.

**No comparator may see the test take's contact time.** That rule was earned on
D1, where a schedule indexed on the test episode's own duration produced an
unbeatable 33 ms synchrony — oracle leakage, not a baseline.

The hold-subsampling policy is declared, and BOTH arms are reported
-------------------------------------------------------------------
The hold is a dense stationary cluster at ~650 mm separation.  Left raw it
dominates the ``dist`` table's high-separation bins and deflates every pooled
number; and because hold fraction runs **0.33–0.63 across subjects**, an
unweighted pooled figure is silently subject-weighted by how long each person
stood still.

The rule is that the policy is declared and **held fixed across every
comparator**.  It is held fixed *within* each arm here, and both arms are run —
so the size of the choice is visible rather than buried in a methods line:

* ``raw``       — every training frame.
* ``subsampled``— the stationary hold thinned to ~10 Hz, approach untouched.

**Scoring is on the full held-out take** (uniform ``::SUB``, 240→60 Hz) in both
arms.  The hold is scored, never skipped — the scorer splits the hold and
approach windows itself, and the headline is the approach window with
``frac_err`` as its companion.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from eval import d1_metrics as M
from experiments.d1_kmp import SUB, comparators
from experiments.dataset_d2 import SUBJECTS, load_d2
from experiments.features_d2 import featurize_take, subsample_hold

OUT = "notes/d2/baselines.json"


def demo12_d2(f: dict) -> np.ndarray:
    """D2 features → the shared ``(12, T)`` layout.

    ``[correction_pos | correction_rotvec | separation | obs_rotvec]`` — the same
    layout ``frames.commitrel.assemble12`` produces and that ``d1_kmp._sep`` /
    ``_tgt`` and ``eval.d1_metrics`` consume, so both run unchanged.
    """
    T = f["X"].shape[1]
    return np.vstack([f["Y"][:3], f["Y"][3:], f["X"][:3], np.zeros((3, T))])


def run(subjects=SUBJECTS) -> dict:
    out = {"arms": {}, "frozen": dict(
        scoring_grid=f"uniform ::{SUB} (240 Hz -> 60 Hz), full held-out take",
        headline="approach-window RMSE + frac_err; whole-segment reported but "
                 "NOT the headline",
        comparators=["hold", "const", "sched", "dist"],
        reuse="experiments.d1_kmp.comparators + eval.d1_metrics, both unmodified",
        leakage_rule="no comparator sees the test take's contact time",
        fold="within-subject leave-one-take-out")}

    # Two artifacts found while running this, verified rather than suspected.
    # They travel with the numbers because both are exactly the failure the
    # standing rule warns about: a trivial baseline that wins one metric and
    # loses the rest is a suspect baseline, not a good one.
    out["caveats"] = dict(
        hold_sync_is_degenerate=(
            "`hold` predicts all zeros, and the scorer's t90 falls back to the "
            "LAST index when the profile is flat. The true t90 also lands near "
            "the segment end (measured 141 of 147 on D2_01 take 0), so the two "
            "coincide by construction and `hold` posts the best sync_ms in the "
            "table while losing every other column. It has NO timing content. "
            "Do not read its sync number as timing performance."),
        sched_is_not_policy_invariant=(
            "`sched` derives its run duration as a FRACTION OF FRAMES, so "
            "thinning the hold inflates it: measured 0.196 (raw) -> 0.445 "
            "(subsampled) on D2_01. The subsampled arm's `sched` row is "
            "therefore an artifact of the policy x baseline interaction, not a "
            "property of the baseline. **Read `sched` from the raw arm only.** "
            "`dist` and `hold` are stable across arms, so the comparison that "
            "matters is unaffected. Fixing this would mean editing "
            "d1_kmp.comparators, which would break the D1 parity that makes "
            "these definitions bit-identical across corpora - not worth it for "
            "a baseline that loses anyway."))

    for arm in ("raw", "subsampled"):
        per_subject, policy_rec = {}, None
        for s in subjects:
            segs, meta = load_d2(s)
            feats = [featurize_take(sg, m) for sg, m in zip(segs, meta)]
            demos_full = [demo12_d2(f) for f in feats]

            if arm == "raw":
                demos_tr = demos_full
            else:
                demos_tr = []
                for f, d in zip(feats, demos_full):
                    idx, pol = subsample_hold(f)
                    demos_tr.append(d[:, idx])
                    policy_rec = pol | {"note": "applied to TRAINING frames only"}

            rows = {c: [] for c in ("hold", "const", "sched", "dist")}
            for i in range(len(demos_full)):
                tr = [demos_tr[j] for j in range(len(demos_tr)) if j != i]
                te = demos_full[i]
                true = te[0:3, ::SUB]
                t = feats[i]["t_rel"][::SUB]
                n = true.shape[1]

                cmp_ = comparators(tr, te, n)
                cmp_["hold"] = np.zeros_like(true)
                for name, pred in cmp_.items():
                    rows[name].append(M.score(pred, true, t))

            per_subject[s] = {c: M.aggregate(r) for c, r in rows.items()}

        # Pooled = median over subjects of the per-subject medians.  Deliberately
        # NOT a pooled median over takes: that would weight subjects by their
        # hold fraction, which is exactly the dilution this table exists to
        # expose.
        pooled = {}
        for c in ("hold", "const", "sched", "dist"):
            keys = per_subject[subjects[0]][c].keys()
            pooled[c] = {k: float(np.median([per_subject[s][c][k]
                                             for s in subjects])) for k in keys}
        out["arms"][arm] = dict(pooled=pooled, per_subject=per_subject,
                                hold_policy=policy_rec)
    return out


def main() -> int:
    res = run()
    Path("notes/d2").mkdir(parents=True, exist_ok=True)
    Path(OUT).write_text(json.dumps(res, indent=1, default=float))

    for arm, a in res["arms"].items():
        print(f"\n=== W3 baselines, within-subject LOO — training frames: {arm}")
        if a["hold_policy"]:
            p = a["hold_policy"]
            print(f"    hold policy: thin hold to {p['keep_hz']:.0f} Hz "
                  f"(<{p['speed_mps']} m/s); hold frac "
                  f"{p['hold_frac_in']:.2f} -> {p['hold_frac_out']:.2f}")
        print(M.header())
        for c in ("hold", "const", "sched", "dist"):
            flag = ""
            if c == "hold":
                flag = "   <- sync is DEGENERATE (no timing content)"
            if c == "sched" and arm == "subsampled":
                flag = "   <- artifact: sched duration is frame-fraction based"
            print(M.fmt(c, a["pooled"][c]) + flag)

    print("\n=== per-subject approach-window RMSE (mm), subsampled arm")
    a = res["arms"]["subsampled"]["per_subject"]
    print(f"  {'subject':9s} " + " ".join(f"{c:>8s}" for c in
                                          ("hold", "const", "sched", "dist"))
          + f" {'frac_hold':>10s}")
    for s, v in a.items():
        print(f"  {s:9s} " + " ".join(
            f"{v[c]['rmse_approach_mm']:8.1f}" for c in
            ("hold", "const", "sched", "dist"))
            + f" {v['hold']['frac_hold']:10.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
