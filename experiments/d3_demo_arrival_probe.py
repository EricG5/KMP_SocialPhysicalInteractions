#!/usr/bin/env python3
"""Can the arrival predicate be made to PASS THE GROUND TRUTH? (Eric, 2026-09-05)

⚑ THE DEFECT THIS TESTS.  ``arr and face`` is a conjunction of two predicates scored
against **two different contact references**:

* ``on-face``  uses ``d3_contact_offset.offset_run()['reference_mm']`` — the
  **per-subject LATCH** reference, measured in a separate calibration block from
  deliberate square presses, and therefore independent of the takes scored.
* ``arrival``  uses ``eval.d1_arrival.calibrate_contact_surface()['_r_bar']`` — the
  **DEMO-DERIVED** reference, built from the scored takes' own ``contact_state``
  and then (in ``d3_person_arrival``) averaged again to ONE CORPUS CONSTANT.

⛔ D2 §82 is explicit that these two answer different questions and must not be
silently swapped.  Here they are not swapped — they are used **simultaneously,
inside one conjunction**.

ARMS (same gap function, same takes, same cut; only ``s0``'s reference changes):

 A corpus_mean_demo     what ships today
 B per_subject_demo     the demo-derived reference, kept per subject
 C per_subject_latch    ⚑ the LATCH reference — the same one ``on-face`` uses
 D per_subject_latch_qc as C, but ``s0`` resolved with the EE orientation at the
                        CONTACT frame rather than at approach onset
 E per_take_oracle      CIRCULAR — an upper bound on what any constant can buy

⛔ NOTHING IS ADOPTED HERE.  A predicate that passes the demonstration is a
NECESSARY condition, not a sufficient one — and arm E shows a predicate can be
made to pass by construction, which is why E is reported and refused.
"""
import sys, json
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as R
sys.path.insert(0, str(Path('/home/eric/Devel/kmp')))
import eval.d1_arrival as A, eval.d1_metrics as M
from experiments.d3_admission import sets
from experiments.d3_contact_offset import run as offset_run
from experiments.dataset_d3 import load_d3, subjects

OUT = "notes/d3/demo_arrival_probe.json"
ARMS = ("corpus_mean_demo", "per_subject_demo", "per_subject_latch",
        "per_subject_latch_qc", "per_take_oracle")


def main():
    subs = subjects(); meta = []; segs = []; rb_s = {}
    for s in subs:
        sg_, m_ = load_d3(s)
        rb_s[s] = A.calibrate_contact_surface(m_)["_r_bar"]
        for sg, m in zip(sg_, m_):
            segs.append(A.scoring_seg(sg, m)); meta.append(m)
    rb_mean = np.mean([rb_s[s] for s in subs], axis=0)
    latch = {k: np.asarray(v, float) / 1e3            # mm -> m, same convention
             for k, v in offset_run()["reference_mm"].items()}

    S = sets(meta); SC = [i for i in S["score"] if meta[i]["cell"] != "A"]
    res = {k: [] for k in ARMS}
    mins = {k: [] for k in ARMS}
    per_subj = {s: {k: [] for k in ARMS} for s in subs}

    for i in SC:
        sc, m = segs[i], meta[i]
        t = np.asarray(sc["t"], float)
        p_obs = np.asarray(sc["p_obs"], float)
        p_true = np.asarray(sc["p_ctrl"], float)
        j = M.approach_onset((p_true - m["commit_pos"]).T)
        u = A.closing_axis(sc, m, j)
        Rj = R.from_quat(sc["q_ctrl"][j])
        Rc = R.from_quat(sc["q_ctrl"][-1])
        s0s = {
            "corpus_mean_demo":     float(np.dot(Rj.apply(rb_mean), u)),
            "per_subject_demo":     float(np.dot(Rj.apply(rb_s[m["subject"]]), u)),
            "per_subject_latch":    float(np.dot(Rj.apply(latch[m["subject"]]), u)),
            "per_subject_latch_qc": float(np.dot(Rc.apply(latch[m["subject"]]), u)),
            "per_take_oracle":      float(np.dot(p_obs[-1] - p_true[-1], u)),
        }
        for k, s0 in s0s.items():
            g = A.gap(p_obs, p_true, u, s0)
            # ⚠ tolerance, not `<= 0`: 44/320 takes sit at g[-1] == 0 to 9 dp and a
            # boundary-exact float test silently censors them (found 2026-09-05).
            ok = bool(np.any(g[j:] <= 1e-9))
            res[k].append(ok); mins[k].append(float(g[j:].min() * 1e3))
            per_subj[m["subject"]][k].append(ok)

    def pct(v): return round(100.0 * float(np.mean(v)), 2)
    doc = dict(
        test="Can the arrival predicate pass the GROUND TRUTH? (Eric, 2026-09-05)",
        n_takes=len(SC),
        demo_arrives_pct={k: pct(res[k]) for k in ARMS},
        min_gap_mm_median={k: round(float(np.median(mins[k])), 3) for k in ARMS},
        min_gap_mm_p90={k: round(float(np.percentile(mins[k], 90)), 3) for k in ARMS},
        per_subject={s: {k: pct(v) for k, v in d.items()}
                     for s, d in per_subj.items()},
        reference_inconsistency=(
            "on-face uses the per-subject LATCH reference; arrival uses a "
            "corpus-mean DEMO-DERIVED reference. D2 §82 forbids swapping them; "
            "arr^face uses BOTH AT ONCE."),
        refusal=("per_take_oracle passes 100% BY CONSTRUCTION and is therefore "
                 "NOT a control -- it is reported to bound what any constant can "
                 "buy and is refused as a metric."),
        status="DIAGNOSTIC -- nothing adopted, no threshold proposed")
    Path(OUT).write_text(json.dumps(doc, indent=1))
    print(json.dumps({k: doc[k] for k in
                      ("demo_arrives_pct", "min_gap_mm_median", "per_subject")},
                     indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
