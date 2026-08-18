"""Does the take QC change the conclusions, or only make the test easier?

:mod:`experiments.d2_take_qc` rejects 33 of 290 takes.  The tempting next step —
re-run the headline table on the survivors and quote the better number — is the
§77 failure mode exactly: **a number that looks like a result until its
configuration is drawn from the right place.**  Filtering the test set removes
the takes every arm finds hardest, so *every* arm improves and the improvement
says nothing about any of them.

The 2 x 2 that separates the two effects
----------------------------------------
Training and scoring are independent choices, so run both::

                      score: ALL          score: ADMITTED
    train: ALL        the shipped table   the test got easier
    train: ADMITTED   the model improved  both at once

* **train ALL -> ADMITTED, scored on the SAME (all) takes** isolates *training
  hygiene*: did removing lunges and missed bumps from the fit produce a better
  map?  The test set is untouched, so the comparison is honest.
* **score ALL -> ADMITTED, from the SAME (all) fit** isolates *bar movement*:
  how much of any apparent gain is just an easier test?

The diagonal is what a naive "clean the corpus and re-run" would quote, and it
**confounds the two**.  Read the off-diagonals first.

The demonstration is scored in every cell, and it is the control
---------------------------------------------------------------
The demonstration is not a model — it cannot benefit from training hygiene.  So
**any change in the demonstration's row between the two score columns is pure
bar movement**, and it is the yardstick every model row must be read against.
A model that gains less than the demonstration did has not improved; it has been
carried by an easier test.

Exclusion is applied at the TAKE level, never within a take
-----------------------------------------------------------
A rejected take is dropped whole from the training pool.  Dropping frames inside
a take would be sample selection, which is the trap ``CLAUDE.md`` flags for the
parked-fist degeneracy: it leaves a biased remainder and changes the input
distribution without changing the protocol.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.d2_prop_face import (KNN_K, GATE_C, SUBJECTS, eval_instant,
                                      face_margin, landing, latch_reference,
                                      marker_in_prop)
from experiments.d1_arrival import to_base
from experiments.d1_kmp import _tgt, comparators
from experiments.d2_arrival import sc_index
from experiments.d2_deadband import apply_variant
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close
from experiments.d2_take_qc import score_takes
from experiments.dataset_d2 import load_d2
from experiments.features_d2 import featurize_take, subsample_hold
from kmp_core.reactive import fit_reactive_kmp
import eval.d1_arrival as A

OUT = Path("notes/d2/qc_effect.json")
ARMS = ["demo", "kmp gated", f"knn k={KNN_K}", "dist", "hold"]


def main() -> int:
    admit = {(r["subject"], r["segment_idx"]): r["admit"] for r in score_takes()}

    demos_tr, demos_sc, feats, meta_all, segs_sc, subj, ok = \
        [], [], [], [], [], [], []
    for s in SUBJECTS:
        segs, meta = load_d2(s)
        f = [featurize_take(sg, m) for sg, m in zip(segs, meta)]
        for k, (sg, m) in enumerate(zip(segs, meta)):
            demos_tr.append(demo16(f[k])[:, subsample_hold(f[k])[0]])
            demos_sc.append(demo16(f[k], m, contact_inclusive=True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k])
            meta_all.append(m)
            subj.append(s)
            ok.append(admit[(s, int(m["segment_idx"]))])
    subj, ok = np.array(subj), np.array(ok)
    latch = latch_reference()

    # rows[train_cfg][arm] -> list of per-take dicts carrying `admitted`, so the
    # two score columns are read off ONE pass rather than two fits.
    rows = {c: {a: [] for a in ARMS} for c in ("all", "admitted")}

    for s in SUBJECTS:
        te = np.where(subj == s)[0]
        r_ref = latch["ref"][s]
        for cfg in ("all", "admitted"):
            tr = np.where((subj != s) if cfg == "all"
                          else ((subj != s) & ok))[0]
            tr_demos = [demos_tr[i] for i in tr]
            kmp, _ = fit_reactive_kmp(tr_demos, in_sep_close, _tgt, **KMP_KW)
            X = np.hstack([in_sep_close(d) for d in tr_demos]).T
            Y = np.hstack([_tgt(d) for d in tr_demos]).T
            tree = cKDTree(X)

            for i in te:
                f, m, sc = feats[i], meta_all[i], segs_sc[i]
                idx = sc_index(len(sc["t"]))
                p_fist = np.asarray(sc["p_obs"], float)[idx]
                p_demo = np.asarray(sc["p_ctrl"], float)[idx]
                q_demo = np.asarray(sc["q_ctrl"], float)[idx]
                p0, R_base = f["p0"], f["R_base"]

                s_a = in_sep_close(demos_sc[i])[:, idx]
                pred = np.array([kmp.predict_mean(s_a[:, k])
                                 for k in range(s_a.shape[1])]).T
                close_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
                gated = apply_variant(pred, close_a, "gate", GATE_C)
                nb = tree.query(s_a.T, k=KNN_K)[1]
                knn = Y[nb].mean(axis=1).T
                cmp_a = comparators(tr_demos, demos_sc[i], len(idx), idx=idx)

                ee = {"demo": p_demo,
                      "kmp gated": to_base(gated, p0, R_base),
                      f"knn k={KNN_K}": to_base(knn, p0, R_base),
                      "dist": to_base(cmp_a["dist"], p0, R_base),
                      "hold": to_base(np.zeros((3, len(idx))), p0, R_base)}
                for a in ARMS:
                    r = marker_in_prop(p_fist, ee[a], q_demo)
                    xy, gap = landing(r, r_ref)
                    k_ev, _ = eval_instant(gap)
                    rows[cfg][a].append(dict(
                        subject=s, admitted=bool(ok[i]),
                        margin_mm=float(face_margin(xy[k_ev][None])[0])))

    def on_face(rr, only_admitted):
        v = [r for r in rr if r["admitted"] or not only_admitted]
        return round(100.0 * sum(r["margin_mm"] >= 0 for r in v)
                     / max(len(v), 1), 1), len(v)

    table, cells = {}, {}
    for cfg in ("all", "admitted"):
        for col, oa in (("score_all", False), ("score_admitted", True)):
            key = f"train_{cfg}/{col}"
            cells[key] = {a: on_face(rows[cfg][a], oa)[0] for a in ARMS}
            cells[key]["n"] = on_face(rows[cfg]["demo"], oa)[1]

    base = cells["train_all/score_all"]
    table = dict(
        shipped=base,
        bar_movement=dict(
            cell=cells["train_all/score_admitted"],
            delta={a: round(cells["train_all/score_admitted"][a] - base[a], 1)
                   for a in ARMS},
            reading=("same fit, easier test.  The DEMONSTRATION's delta is the "
                     "yardstick: a model gaining less than it did was carried "
                     "by the filter, not improved by it")),
        training_hygiene=dict(
            cell=cells["train_admitted/score_all"],
            delta={a: round(cells["train_admitted/score_all"][a] - base[a], 1)
                   for a in ARMS},
            reading=("same test, cleaner fit.  The demonstration CANNOT move "
                     "here — it is not fitted — so a non-zero demo delta would "
                     "mean the harness leaked")),
        both=dict(
            cell=cells["train_admitted/score_admitted"],
            delta={a: round(cells["train_admitted/score_admitted"][a] - base[a], 1)
                   for a in ARMS},
            reading="what a naive 'clean and re-run' would quote; confounded"),
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(dict(
        test="2x2 — does the take QC change conclusions or only the bar?",
        design=dict(rows="training pool", cols="scoring set",
                    control=("the demonstration is not fitted, so its movement "
                             "between score columns is PURE bar movement")),
        arms=ARMS, cells=cells, table=table,
        n_admitted=int(ok.sum()), n_total=int(ok.size)), indent=1, default=float))

    w = max(len(a) for a in ARMS)
    print(f"\non-face %, latch reference   ({int(ok.sum())}/{ok.size} admitted)\n")
    hdr = ["train_all/score_all", "train_all/score_admitted",
           "train_admitted/score_all", "train_admitted/score_admitted"]
    print(f"{'arm':{w}s} " + "".join(f"{h.replace('train_','tr=').replace('score_','sc='):>30s}"
                                     for h in hdr))
    for a in ARMS:
        print(f"{a:{w}s} " + "".join(f"{cells[h][a]:30.1f}" for h in hdr))
    print(f"\n{'n':{w}s} " + "".join(f"{cells[h]['n']:30d}" for h in hdr))
    print("\ndeltas vs shipped:")
    for k in ("bar_movement", "training_hygiene", "both"):
        print(f"  {k:18s} {table[k]['delta']}")
    print(f"\n-> {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
