#!/usr/bin/env python3
"""k-NN replay fixture — the streaming gate for the artifact actually being shipped.

Sibling of :mod:`experiments.d3_export_replay`, which is **not modified**: the
KMP fixture stays byte-reproducible and both arms' gates keep running.

⚑ **The take-selection rule is IMPORTED, not re-implemented.** ``pick_takes``
comes straight from the KMP fixture builder, so both arms replay the *same*
takes and the declaring rule has exactly one definition. Re-writing it here
would let the two fixtures drift and would quietly turn "which takes" into a
choice made twice.

⚑ **The expectation is computed with the CAUSAL featurizer**, not the offline
centred one. The node cannot be centred, so holding it to the centred answer
would fail it for being correct. The centred-vs-causal price is measured
separately and once (``notes/d2/causal_check.json``).

⚑ **Built from the LOSO fold store for each take's own subject**, so no take is
ever replayed against a store that contains it. A leaking fixture would make the
node look better than the system is.

⛔ BUMP takes only: cell A is an abort, in which the human turns away and the
take never reaches the prop.

Run::

    python3 -m experiments.d3_export_replay_knn
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from experiments.d2_kmp import demo16, in_sep_close                   # noqa: E402
from experiments.d3_export_replay import QC, pick_takes               # noqa: E402
from experiments.dataset_d3 import load_d3, subjects                  # noqa: E402
from experiments.features_d2 import featurize_take                    # noqa: E402
from kmp_runtime.features import (CausalClosingSpeed, CommitFrame,    # noqa: E402
                                  to_base)
from kmp_runtime.knn_model_io import load_knn_model                   # noqa: E402

ARTIFACTS = Path("exports/knn_runtime")
OUTDIR = ARTIFACTS / "replay_d3"


def build_subject(subject: str) -> dict:
    m_ = load_knn_model(ARTIFACTS / f"knn_d3_{subject}")
    if m_.meta.get("held_out_subject") != subject:
        raise SystemExit(f"{subject}: fold store does not hold this subject out "
                         f"— the fixture would LEAK")
    span = int(m_.meta.get("causal_span", 3))
    segs, meta = load_d3(subject)

    qc_by_seg = {}
    if QC.exists():
        for t in json.loads(QC.read_text())["per_take"]:
            if t["subject"] == subject:
                qc_by_seg[int(t["segment_idx"])] = float(t["margin_mm"])

    bump = [i for i in range(len(meta)) if meta[i].get("cell") != "A"]
    meta_b = [meta[i] for i in bump]
    picks = [bump[j] for j in pick_takes(meta_b, qc_by_seg)]

    cols = {k: [] for k in
            ("segment_idx", "t_native", "p_fist_base", "p_ee_demo",
             "expect_corr", "expect_ee", "expect_vclose", "expect_armed",
             "expect_valid", "expect_nn_dist")}
    index = []

    for i in picks:
        sg, m = segs[i], meta[i]
        f = featurize_take(sg, m)
        d = demo16(f)
        sep_cf = in_sep_close(d)[:3]
        t = np.asarray(f["t_native"], float)
        p0, R_base = f["p0"], f["R_base"]
        p_fist = np.asarray(sg["p_obs"], float)[:len(t)]
        p_ee = np.asarray(sg["p_ctrl"], float)[:len(t)]

        frame = CommitFrame(p0, m["p_fist_at_commit"], m["up_base"])
        assert np.abs(frame.R - R_base).max() < 1e-12, \
            "CommitFrame disagrees with the offline frame — the port is wrong"

        # ⚑ Validity is a SEPARATE mask, never a sentinel in `v`: a negative
        # closing speed is a real event (the fist RETREATING, §92) and a
        # sentinel would collide with it.
        est = CausalClosingSpeed(span=span)
        v = np.full(len(t), np.nan)
        valid = np.zeros(len(t), bool)
        for k in range(len(t)):
            v[k], valid[k] = est.update(float(t[k]), frame.separation(p_fist[k]))

        X = np.column_stack([sep_cf.T, m_.tau * np.nan_to_num(v)])
        # ⚑ BATCH here, frame-at-a-time in the gate. That difference IS the
        # gate: a batch and a streaming pipeline can agree on every intermediate
        # array and still differ, because only one of them carries state.
        pred = m_.knn.predict_batch(X)
        nn = np.array([m_.knn.predict(x)[1] for x in X])
        armed = np.cumsum(valid & (v > m_.gate_c)) > 0
        gated = np.where(armed[:, None], pred, 0.0)
        gated[~valid] = 0.0

        n = len(t)
        cols["segment_idx"].append(np.full(n, int(m["segment_idx"])))
        cols["t_native"].append(t)
        cols["p_fist_base"].append(p_fist)
        cols["p_ee_demo"].append(p_ee)
        cols["expect_corr"].append(gated)
        cols["expect_ee"].append(to_base(gated.T, p0, R_base))
        cols["expect_vclose"].append(v)
        cols["expect_armed"].append(armed)
        cols["expect_valid"].append(valid)
        cols["expect_nn_dist"].append(nn)
        index.append(dict(
            segment_idx=int(m["segment_idx"]), cell=m.get("cell"),
            d_realized_mm=m.get("d_realized_mm"),
            delta_vec_mm=list(np.asarray(m.get("delta_vec_mm", [0, 0, 0]), float)),
            speed_cue=m.get("speed_cue"), n_frames=n,
            p0=list(map(float, p0)), R_base=[list(map(float, r)) for r in R_base],
            up_base=list(map(float, np.asarray(m["up_base"], float))),
            p_fist_at_commit=list(map(float,
                                      np.asarray(m["p_fist_at_commit"], float))),
            qc_margin_mm=qc_by_seg.get(int(m["segment_idx"]))))

    arrays = {k: np.concatenate(v) for k, v in cols.items()}
    OUTDIR.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUTDIR / f"{subject}.npz", **arrays)
    (OUTDIR / f"{subject}.json").write_text(json.dumps(dict(
        subject=subject, artifact=f"knn_d3_{subject}",
        artifact_sha256=m_.sha256, causal_span=span, tau=m_.tau,
        gate_c=m_.gate_c, k=int(m_.meta["k"]), rate_hz=240.0,
        estimator="knn uniform, raw euclidean",
        clock="reconstructed CAPTURE clock (D2-5) — never arrival time",
        fold_note=("LOSO fold store for this subject: it excludes these takes "
                   "entirely. A leaking fixture would flatter the node."),
        selection_rule=("IMPORTED from experiments.d3_export_replay.pick_takes "
                        "— the same takes as the KMP fixture, one definition"),
        expectation=("computed with the CAUSAL featurizer (span above) in "
                     "BATCH; the gate re-runs it frame-at-a-time, and that "
                     "difference is what the gate tests"),
        takes=index), indent=2) + "\n")
    return dict(subject=subject, n_takes=len(picks),
                n_frames=int(len(arrays["t_native"])),
                segments=[t["segment_idx"] for t in index])


def main() -> int:
    print("k-NN REPLAY FIXTURE EXPORT" + " " * 18 + "no robot, no live mocap\n")
    tot, ntk = 0, 0
    for s in subjects():
        r = build_subject(s)
        tot += r["n_frames"]; ntk += r["n_takes"]
        print(f"  {s}  {r['n_takes']} takes  {r['n_frames']:>6d} frames  "
              f"segments {r['segments']}")
    print(f"\n  {ntk} takes / {tot} frames total -> {OUTDIR}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
