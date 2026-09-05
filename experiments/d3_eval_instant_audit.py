#!/usr/bin/env python3
"""Is `on-face %` scored under a rule that FAVOURS THE MODELS? (Eric, 2026-09-05)

⚑ THE CHALLENGE.  The models score ABOVE the human demonstration on `on-face %`
(KMP 95.0 vs demo 91.2) while never arriving on 55 % of takes.  Eric's objection is
that a metric which systematically ranks the model above its own ground truth is
more likely mis-specified than it is reporting a real win.

⚑ THE SUSPECT.  `d2_prop_face.eval_instant` is a TWO-BRANCH rule:

    crossing exists  -> score at the FIRST CROSSING
    no crossing      -> score at the MINIMUM GAP  (argmin of the arm's own path)

The demonstration crosses on essentially every take, so it is scored at **real
contact**.  A model that never arrives is scored at its **closest approach — its
single most flattering instant, selected post-hoc from its own trajectory**.
⛔ The generous branch is taken exactly where the arm is WORSE.

THE TEST, and it needs NO FIT — the demonstration is scored against itself:

  R1 mixed     the shipped rule (crossing else argmin)
  R2 strict    crossing only; a non-crosser is a MISS
  R3 generous  argmin ALWAYS, for every arm including the demonstration

If the demonstration GAINS under R3, then the shipped comparison scores the demo
under a stricter rule than the models, and the ranking is an artifact of the rule.

⛔ NOTHING ADOPTED.  This measures the rule, it does not replace it.
"""
import sys, json
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path('/home/eric/Devel/kmp')))
import eval.d1_arrival as A
from experiments.d2_prop_face import landing, marker_in_prop, face_margin
from experiments.d3_admission import sets
from experiments.d3_contact_offset import run as offset_run
from experiments.dataset_d3 import load_d3, subjects

OUT = "notes/d3/eval_instant_audit.json"


def main():
    subs = subjects(); meta = []; segs = []
    for s in subs:
        sg_, m_ = load_d3(s)
        for sg, m in zip(sg_, m_):
            segs.append(A.scoring_seg(sg, m)); meta.append(m)
    refs = {s: np.asarray(v, float) for s, v in offset_run()["reference_mm"].items()}
    S = sets(meta); SC = [i for i in S["score"] if meta[i]["cell"] != "A"]

    rows = []
    for i in SC:
        sc, m = segs[i], meta[i]
        p_obs = np.asarray(sc["p_obs"], float)
        p_true = np.asarray(sc["p_ctrl"], float)
        q_true = np.asarray(sc["q_ctrl"], float)
        xy, gap = landing(marker_in_prop(p_obs, p_true, q_true), refs[m["subject"]])
        cross = np.where(gap <= 0)[0]
        k_cross = int(cross[0]) if cross.size else None
        k_argmin = int(np.argmin(gap))
        mar = face_margin(xy)
        rows.append(dict(
            subject=m["subject"], segment_idx=int(m["segment_idx"]),
            reached=bool(k_cross is not None),
            margin_mixed=float(mar[k_cross if k_cross is not None else k_argmin]),
            margin_argmin=float(mar[k_argmin]),
            margin_cross=float(mar[k_cross]) if k_cross is not None else None,
            min_gap_mm=float(gap.min()),
            instant_shift_frames=(0 if k_cross is None else k_argmin - k_cross)))

    reached = np.array([r["reached"] for r in rows], bool)
    mix = np.array([r["margin_mixed"] for r in rows], float)
    arg = np.array([r["margin_argmin"] for r in rows], float)

    def pct(v): return round(100.0 * float(np.mean(v)), 2)
    out = dict(
        test="does eval_instant's two-branch rule favour the models? (Eric, 2026-09-05)",
        n_takes=len(rows),
        demonstration=dict(
            reached_face_plane_pct=pct(reached),
            R1_mixed_on_face_pct=pct(mix >= 0),
            R2_strict_on_face_pct=pct(reached & (mix >= 0)),
            R3_generous_on_face_pct=pct(arg >= 0),
            gain_R1_to_R3_pts=round(pct(arg >= 0) - pct(mix >= 0), 2),
            n_takes_rule_differs=int((np.array(
                [r["instant_shift_frames"] for r in rows]) != 0).sum()),
            margin_gain_mm_median=round(float(np.median(arg - mix)), 3),
            margin_gain_mm_max=round(float((arg - mix).max()), 3)),
        model_context=dict(
            note=("the KMP never arrives on 55.0 % of takes (loso_n8_recut), so on "
                  "that majority its on-face score is taken at the argmin branch, "
                  "i.e. at the most flattering instant of its own trajectory, while "
                  "the demonstration is scored at a real crossing"),
            kmp_never_arrives_rate=0.5496, knn_never_arrives_rate=0.5527),
        reading=("If the demonstration GAINS under R3, the shipped on-face comparison "
                 "scores the demonstration under a STRICTER branch than the models, "
                 "and the model-above-human ranking is partly an artifact of the rule."),
        status="DIAGNOSTIC -- nothing adopted")
    Path(OUT).write_text(json.dumps(
        dict(out, per_take=rows), indent=1))
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
