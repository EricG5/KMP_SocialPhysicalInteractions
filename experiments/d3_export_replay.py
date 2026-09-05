"""D3 replay fixture — the streaming gate for the artifact actually being shipped.

Sibling of :mod:`experiments.d2_export_replay`, which is **not modified**.
⚑ Built because the streaming gate had only ever run against the D2 fold
artifacts: the pipeline CODE is unchanged and the code is what carries the
state, so the D2 gate covers the logic — but nothing had exercised the streaming
path on the **D3 model the node will load**. That is a gap worth one script.

⛔ BUMP takes only: D3 adds an abort cell (A) in which the human turns away and
the take never reaches the prop.

Original D2 docstring follows.
---
M1 — export a REPLAY FIXTURE so the ROS2 node can be tested with no robot.

The node's first milestone is not "does it move the arm", it is **does it
reproduce the numbers**.  That needs a stream to replay and an expectation to
check against, both readable without this workspace.

What a fixture take contains
-----------------------------
Everything the node consumes, at the **native 240 Hz capture rate**, plus what it
should produce:

``t_native``     the reconstructed CAPTURE clock (D2-5).  Never arrival time.
``p_fist_base``  observed fist in the robot base frame -- the live input.
``p_ee_demo``    the demonstrated EE, for eyeballing only, never an input.
``p0``/``R_base``/``up_base``/``p_fist_at_commit``
                 the commit latch, so the node can rebuild the frame itself
                 rather than being handed the answer.
``expect_corr``  the gated commit-frame correction the node must produce, and
``expect_ee``    the same thing in base coordinates.

⚑ **The expectation is computed with the CAUSAL featurizer** (``causal_span``
from the artifact), not the offline centred one.  That is deliberate: the node
cannot be centred, so holding it to the centred answer would fail it for being
correct.  The centred-vs-causal difference is priced separately and once, by
:mod:`experiments.d2_causal_check`.

⚑ **The fixture is built from the LOSO artifact for each take's own subject**, so
no take is ever replayed against a model that trained on it.  A fixture that
leaked would make the node look better than the system is.

Take selection is DECLARED, not chosen on results
--------------------------------------------------
Six takes per subject, picked by a fixed rule: the widest spread of
``d_realized`` and ``|delta_vec|`` available within each subject, plus the take
with the lowest QC margin.  ``notes/ROS2_PORT_INVESTIGATION.md`` Q2 asks for ~30
takes across all five bodies; this is 30, and it includes at least one from
D2_04 (the manipulability low-water mark) by construction.

Run::

    python3 -m experiments.d2_export_replay
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from experiments.d2_kmp import demo16, in_sep_close
from experiments.dataset_d3 import load_d3, subjects
from experiments.features_d2 import featurize_take
from kmp_runtime.features import CausalClosingSpeed, CommitFrame, to_base
from kmp_runtime.model_io import load_model

ARTIFACTS = Path("exports/kmp_runtime")
OUTDIR = ARTIFACTS / "replay_d3"
PER_SUBJECT = 6
QC = Path("notes/d3/take_qc.json")


def pick_takes(meta, qc_by_seg) -> list:
    """Declared selection rule -- spread on `d_realized` and |delta|, plus the
    lowest-QC-margin take.  Deterministic; no result is consulted."""
    idx = list(range(len(meta)))
    d = np.array([float(m.get("d_realized_mm", np.nan)) for m in meta])
    dv = np.array([np.linalg.norm(np.asarray(m.get("delta_vec_mm", [0, 0, 0]),
                                             float)) for m in meta])
    chosen = []
    for arr in (d, dv):
        good = [i for i in idx if np.isfinite(arr[i])]
        if good:
            chosen += [min(good, key=lambda i: arr[i]),
                       max(good, key=lambda i: arr[i])]
    margins = {i: qc_by_seg.get(int(meta[i]["segment_idx"]), np.inf) for i in idx}
    chosen.append(min(idx, key=lambda i: margins[i]))
    # fill deterministically, evenly spaced, until PER_SUBJECT distinct takes
    out = list(dict.fromkeys(chosen))
    for i in np.linspace(0, len(idx) - 1, PER_SUBJECT * 2).round().astype(int):
        if len(out) >= PER_SUBJECT:
            break
        if int(i) not in out:
            out.append(int(i))
    return sorted(out[:PER_SUBJECT])


def build_subject(subject: str) -> dict:
    rm = load_model(ARTIFACTS / f"kmp_d3_{subject}")
    span = int(rm.meta["causal_span"])
    segs, meta = load_d3(subject)

    qc_by_seg = {}
    if QC.exists():
        for t in json.loads(QC.read_text())["per_take"]:
            if t["subject"] == subject:
                qc_by_seg[int(t["segment_idx"])] = float(t["margin_mm"])

    # ⛔ BUMP takes only. Cell A is an abort — the human turns away and the
    # take never reaches the prop, so replaying one asks the node to reproduce a
    # trajectory the scoring population excludes (D3_PARSING_CONTRACT §1).
    bump = [i for i in range(len(meta)) if meta[i].get("cell") != "A"]
    meta_b = [meta[i] for i in bump]
    picks = [bump[j] for j in pick_takes(meta_b, qc_by_seg)]
    cols, index = {k: [] for k in
                   ("segment_idx", "t_native", "p_fist_base", "p_ee_demo",
                    "expect_corr", "expect_ee", "expect_vclose", "expect_armed",
                    "expect_valid")}, []

    for i in picks:
        sg, m = segs[i], meta[i]
        f = featurize_take(sg, m)
        d = demo16(f)
        sep_cf = in_sep_close(d)[:3]                     # (3,T) commit frame
        t = np.asarray(f["t_native"], float)
        p0, R_base = f["p0"], f["R_base"]
        p_fist = np.asarray(sg["p_obs"], float)[:len(t)]  # base frame
        p_ee = np.asarray(sg["p_ctrl"], float)[:len(t)]

        # The node's own arithmetic, run here so the fixture carries the answer.
        frame = CommitFrame(p0, m["p_fist_at_commit"], m["up_base"])
        assert np.abs(frame.R - R_base).max() < 1e-12, \
            "CommitFrame disagrees with the offline frame — the port is wrong"
        # ⚑ Validity is a SEPARATE mask, never a sentinel value in `v`.
        # Encoding "no measurement" as a negative number silently collides with
        # a genuine negative closing speed -- the fist RETREATING, which happens
        # on 42% of takes near contact (§92). The first version of this file used
        # -1.0 as the sentinel and clamped negatives to zero, which corrupted
        # every retreating frame and showed up as a 0.5 mm divergence against the
        # streaming pipeline. The pipeline was right; the fixture was wrong.
        est = CausalClosingSpeed(span=span)
        v = np.full(len(t), np.nan)
        valid = np.zeros(len(t), bool)
        for k in range(len(t)):
            v[k], valid[k] = est.update(float(t[k]), frame.separation(p_fist[k]))
        X = np.column_stack([sep_cf.T, rm.tau * np.nan_to_num(v)])
        pred = np.array([rm.kmp.predict_mean(x) for x in X])
        armed = np.cumsum(valid & (v > rm.gate_c)) > 0
        gated = np.where(armed[:, None], pred, 0.0)
        # An invalid frame produces no command at all: the node holds. At the
        # head of a segment "hold" is the commit pose, i.e. zero correction.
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
        subject=subject, artifact=f"kmp_d3_{subject}",
        artifact_sha256=rm.sha256, causal_span=span, tau=rm.tau,
        gate_c=rm.gate_c, rate_hz=240.0,
        clock="reconstructed CAPTURE clock (D2-5) — never arrival time",
        fold_note="LOSO artifact for this subject: the model never saw these "
                  "takes. A leaking fixture would flatter the node.",
        expectation="computed with the CAUSAL featurizer (span above), because "
                    "the node cannot be centred; the centred-vs-causal price is "
                    "measured once in notes/d2/causal_check.json",
        takes=index), indent=2) + "\n")
    return dict(subject=subject, n_takes=len(picks),
                n_frames=int(len(arrays["t_native"])),
                segments=[t["segment_idx"] for t in index])


def main() -> int:
    print("M1 — REPLAY FIXTURE EXPORT" + " " * 22 + "no robot, no live mocap\n")
    tot = 0
    for s in subjects():
        r = build_subject(s)
        tot += r["n_frames"]
        print(f"  {s}  {r['n_takes']} takes  {r['n_frames']:>6d} frames  "
              f"segments {r['segments']}")
    print(f"\n  {tot} frames total -> {OUTDIR}/")
    print("  Replay these through the node and compare against expect_ee.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
