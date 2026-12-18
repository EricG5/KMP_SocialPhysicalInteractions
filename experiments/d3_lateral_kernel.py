#!/usr/bin/env python3
"""D3 — IS THE LATERAL COMPRESSION A KERNEL ARTEFACT?

PRE-REGISTERED 2026-09-07, before running.  ⛔ SCOPE: D3 ONLY.  Adopts nothing.

RESUME AMENDMENT (2026-09-07, before corrected results)
====================================================
The first sweep failed its null and is INVALID (lateral_kernel.json retained).
Relative regularization is opt-in across initializer, EM and GMR. A0 now means
original KERNEL with relative reference regularization, not the shipped model.
A separate legacy shipped reference row measures this upstream method change.
E must reproduce corrected A0, not legacy: changing regularization cannot
preserve the legacy reference in general. No runtime defaults are changed.
Whitening uses each LOTO training fold only. Gates compare raw predictions in
mm at 1e-9, reject nonfinite outputs, and run before other cells per subject.
Synthetic uniform AND anisotropic reference invariance is checked separately.
The demonstrator fist->correction slope 0.75 is a different regression from
model->demo fidelity (whose identity slope is 1); it is context, not a target.

THE OBSERVATION
===============
Within subject, at the contact frame, in the commit frame:
  fist lateral sd ~22 mm  ->  DEMONSTRATED lateral correction, r = +0.80, slope 0.75
  demonstrated lateral    ->  MODEL lateral correction,        r = +0.69, slope 0.41

So the lateral signal is present in the input AND tracked by the demonstrator,
and the model reproduces ~41 % of it.  ⛔ This is NOT a coverage problem: the
prescribed X-lat cell adds nothing resolvable (+1.65 mm, permutation p = 0.090),
but the natural take-to-take lateral variation is large and well-conditioned.

THE MECHANISM UNDER TEST
========================
`gaussian_block` is ISOTROPIC — one scalar h over the raw 4-D input
[sep_x, sep_y, sep_z, tau*closing] — and `kh_from_inputs` sets h from the MEDIAN
PAIRWISE SQUARED DISTANCE, which the reach axis dominates.  Measured on P1:

    sep_x (reach)  58.9 % of input variance
    sep_z (vert)   35.8 %
    tau*closing     4.6 %
    sep_y (LAT)     0.67 %   <-- the kernel is very nearly blind to it

H1  The compression is a KERNEL-GEOMETRY artefact: equalising the per-axis
    contribution recovers lateral slope toward the demonstrator's 0.75.
H0  It is not: lateral slope is flat across every kernel configuration, and the
    shortfall lives in the reference construction or the ridge shrinkage.

CONDITIONS
==========
  A0  shipped (isotropic, median heuristic, lamda 1)      — the control
  B   kh_scale in {0.25, 0.5, 2, 4, 8}                    — GLOBAL bandwidth
  C   WHITENED input: each axis scaled to unit training sd — the mechanism arm
  D   lamda in {0.1, 10}                                  — the other shrinkage
  E   DEGENERATE CELL (§97): uniform rescale of every axis by 4.

⚑ E MUST reproduce A0 EXACTLY.  Scaling all axes by c scales squared distances
by c^2 and the median-heuristic kh by 1/c^2, so exp(-h d^2) is invariant.  If E
moves, the harness is wrong and NO column below is readable.

READING RULES
=============
⚑ PRIMARY = lateral slope (model vs demo, within-subject, contact frame).  A
correlation alone cannot see compression — r is scale-free and the defect IS a
scale.  Report both, never r alone (§92: report numerator and denominator).
⚑ Read against the OTHER axes.  A condition that raises lateral slope by
flattening reach/vertical has traded, not fixed.  Reach and vertical slopes are
reported in every row.
⚑ 8 bodies are the replicates; a condition counts only if it moves the SAME
DIRECTION on most of them.  Per-subject rows are kept.
⚑ COMMANDED, not executed (§78, §115.2).
⛔ Adopting any winner requires re-running the cross-user chain (§90.3) — this
run is a mechanism test, not an adoption.
"""
from __future__ import annotations

import hashlib
import argparse
from functools import partial
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from experiments.d2_kmp import fit_reactive_kmp                      # noqa: E402
from experiments.d3_kmp import (ARMS, KMP_KW, _ref_builder,          # noqa: E402
                                demo16, featurize_take, subsample_hold)
from experiments.dataset_d3 import SUBJECTS, load_d3                 # noqa: E402

OUT = Path("notes/d3/lateral_kernel.json")
AXES = ("reach", "lateral", "vert")
BASE_FN = ARMS["kmp [sep,closing]"]


def _scaled(w):
    """input_fn scaled per axis. Isotropic kernel + scaled input = anisotropic."""
    return lambda d: BASE_FN(d) * np.asarray(w, float)[:, None]


def conditions(S_train):
    sd = S_train.std(axis=1)
    sd[sd <= 0] = 1.0
    whiten = 1.0 / sd
    return {
        "A0 relative reference": dict(w=np.ones(4), kh_scale=1.0, lamda=1.0),
        "B kh x0.25": dict(w=np.ones(4), kh_scale=0.25, lamda=1.0),
        "B kh x0.5": dict(w=np.ones(4), kh_scale=0.5, lamda=1.0),
        "B kh x2": dict(w=np.ones(4), kh_scale=2.0, lamda=1.0),
        "B kh x4": dict(w=np.ones(4), kh_scale=4.0, lamda=1.0),
        "B kh x8": dict(w=np.ones(4), kh_scale=8.0, lamda=1.0),
        "C whitened": dict(w=whiten, kh_scale=1.0, lamda=1.0),
        "C whitened kh x4": dict(w=whiten, kh_scale=4.0, lamda=1.0),
        "D lamda 0.1": dict(w=np.ones(4), kh_scale=1.0, lamda=0.1),
        "D lamda 10": dict(w=np.ones(4), kh_scale=1.0, lamda=10.0),
        "E degenerate x4": dict(w=np.full(4, 4.0), kh_scale=1.0, lamda=1.0),
    }


def checkpoint_signature(D, Ds, conds):
    """Reject cached predictions if code, training/query data or config changes."""
    digest = hashlib.sha256(np.__version__.encode())
    root = Path(__file__).resolve().parent.parent
    for folder in ("kmp_core", "experiments", "eval", "frames"):
        for source in sorted((root / folder).rglob("*.py")):
            digest.update(str(source.relative_to(root)).encode())
            digest.update(source.read_bytes())
    for array in D + Ds:
        array = np.ascontiguousarray(array)
        digest.update(str((array.shape, array.dtype.str)).encode())
        digest.update(array.tobytes())
    digest.update(json.dumps(conds, sort_keys=True,
                             default=lambda a: a.tolist()).encode())
    digest.update(json.dumps(KMP_KW, sort_keys=True,
                             default=lambda f: f"{f.__module__}.{f.__qualname__}").encode())
    return digest.hexdigest()


def save_checkpoint(path, signature, values):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(dict(signature=signature, predictions_m=values),
                               allow_nan=False))
    temp.replace(path)


def run_subject(subject: str, gate_only=False) -> dict:
    segs, meta = load_d3(subject)
    F = [featurize_take(s, m) for s, m in zip(segs, meta)]
    D = [demo16(f) for f in F]
    Ds = [d[:, subsample_hold(f)[0]] for f, d in zip(F, D)]
    n = len(D)
    S_all = np.hstack([BASE_FN(d) for d in Ds])
    conds = conditions(S_all)
    first = ("A0 relative reference", "E degenerate x4")
    conds = {k: conds[k] for k in first} | {k: v for k, v in conds.items() if k not in first}
    if gate_only:
        conds = {k: conds[k] for k in first}
    else:
        conds["legacy shipped reference"] = dict(w=np.ones(4), kh_scale=1., lamda=1.)
    signature = checkpoint_signature(D, Ds, conds)
    predictions = {}

    demo_end = np.array([D[i][0:3, -1] for i in range(n)]) * 1000.0
    out = {}
    for cell_index, (cname, cfg) in enumerate(conds.items()):
        checkpoint = OUT.parent / "lateral_kernel_checkpoints" / subject / f"{cell_index:02d}.json"
        completed = []
        if checkpoint.exists():
            cached = json.loads(checkpoint.read_text())
            if cached["signature"] != signature:
                raise RuntimeError(f"Checkpoint code/data/config mismatch: {checkpoint}")
            completed = cached["predictions_m"]
            if len(completed) > n or (completed and np.asarray(completed).shape != (len(completed), 3)):
                raise RuntimeError(f"Invalid checkpoint shape: {checkpoint}")
            print(f"{subject}: {cname}: resuming {len(completed)}/{n} fits", flush=True)
        fn = _scaled(cfg["w"])
        pred = np.empty((n, 3))
        if completed:
            pred[:len(completed)] = completed
        for i in range(len(completed), n):
            tr = [Ds[j] for j in range(n) if j != i]
            if cname.startswith("C "):
                fn = _scaled(conditions(np.hstack([BASE_FN(d) for d in tr]))[cname]["w"])
            kmp, _ = fit_reactive_kmp(
                tr, fn, lambda d: d[0:3],
                **{**KMP_KW, "lamda": cfg["lamda"], "lamda2": cfg["lamda"],
                   "kh_scale": cfg["kh_scale"], "ref_builder": partial(_ref_builder(), relative_regularization=cname != "legacy shipped reference")})
            pred[i] = kmp.predict_mean(fn(D[i])[:, -1])
            if not np.all(np.isfinite(pred[i])):
                raise RuntimeError(f"Nonfinite prediction: {subject} {cname} {i}")
            save_checkpoint(checkpoint, signature, pred[:i + 1].tolist())
        pred *= 1000.0
        if not np.all(np.isfinite(pred)):
            raise RuntimeError(f"Nonfinite predictions: {subject} {cname}")
        predictions[cname] = pred
        if cname == "E degenerate x4":
            delta = float(np.max(np.abs(pred - predictions["A0 relative reference"])))
            if delta >= 1e-9:
                raise RuntimeError(f"Degenerate gate failed: {subject}: {delta} mm")
        print(f"{subject}: {cname} complete", flush=True)
        row = {}
        for a, k in enumerate(AXES):
            m, d0 = pred[:, a] - pred[:, a].mean(), demo_end[:, a] - demo_end[:, a].mean()
            row[f"slope_{k}"] = round(float(np.polyfit(d0, m, 1)[0]), 4)
            row[f"r_{k}"] = round(float(np.corrcoef(m, d0)[0, 1]), 4)
            row[f"sd_model_{k}_mm"] = round(float(m.std()), 2)
        row["endpoint_rmse_mm"] = round(float(np.sqrt(((pred - demo_end) ** 2).sum(1).mean())), 2)
        out[cname] = row
    out["_gate_delta_mm"] = float(np.max(np.abs(predictions["E degenerate x4"] - predictions["A0 relative reference"])))
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--gate-only", action="store_true")
    args = parser.parse_args()
    per = {s: run_subject(s, args.gate_only) for s in SUBJECTS}
    gates = {s: per[s].pop("_gate_delta_mm") for s in per}
    names = list(next(iter(per.values())))
    summary = {}
    for c in names:
        summary[c] = {k: round(float(np.mean([per[s][c][k] for s in per])), 4)
                      for k in per[SUBJECTS[0]][c]}
        summary[c]["n_subjects_slope_lat_above_A0"] = int(sum(
            per[s][c]["slope_lateral"] > per[s]["A0 relative reference"]["slope_lateral"] for s in per))
    worst = max(gates.values())
    doc = dict(
        test="D3 — is the lateral compression a KERNEL artefact?",
        status="EXPLORATORY, PRE-REGISTERED. ⛔ Adopts nothing. Mechanism test only.",
        reference_policy="A0: relative regularization; legacy shipped row: absolute. No adoption.",
        frozen=dict(
            primary="lateral SLOPE (model vs demo, within-subject, contact frame) — r alone is scale-free and cannot see compression",
            reference="demonstrator's own fist->correction lateral slope = 0.75, r = +0.80",
            shipped_lateral_slope=0.41,
            read_against_other_axes="a condition that lifts lateral by flattening reach/vert has TRADED, not fixed",
            replicates="8 bodies; a condition counts only if it moves the same direction on most",
            degenerate_cell="E (uniform x4) MUST reproduce A0 exactly — median-heuristic kh is scale-invariant",
            commanded_not_executed="§78, §115.2",
            adoption="⛔ requires re-running the cross-user chain (§90.3); not done here",
        ),
        input_variance_share_P1=dict(reach=0.589, vert=0.358, closing=0.046, lateral=0.0067),
        degenerate_gate=dict(worst_abs_delta_mm=float(worst), per_subject_mm=gates,
                             tolerance=1e-9, passes=bool(worst < 1e-9)),
        summary=summary, per_subject=per)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    output = OUT.with_name("lateral_kernel_relative_gate.json" if args.gate_only else "lateral_kernel_relative.json")
    output.write_text(json.dumps(doc, indent=1))
    print(json.dumps({k: v for k, v in doc.items() if k != "per_subject"}, indent=1)[:400])


if __name__ == "__main__":
    main()
