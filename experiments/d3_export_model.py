#!/usr/bin/env python3
"""Freeze the D3-fitted KMP into a deployment artifact for the robot workspace.

Sibling of :mod:`experiments.d2_export_model`, which is **not modified** — every
D2 artifact stays reproducible and the two models ship side by side.

Why a D3 model replaces the D2 one for deployment
--------------------------------------------------
⚑ **The D2 deployment artifact was fitted under a commit rule the robot no
longer uses.** D2's commit was ``α · head_height``; D3's is a **corpus constant
(1.1277 m)**, which is what the capture side adopted after D2-6 falsified α's
functional form. A model fitted under the old rule is queried off its own
training distribution by a robot running the new one.

Three further reasons, all measured:

* **Eight bodies instead of five** (289 admitted takes vs 257). §108.2: accuracy
  is flat past three bodies but **covariance keeps improving with bodies** (42.7×
  for bodies against 1.34× for takes), and covariance is what the node's
  competence monitor reads.
* ⚑ **The order-invariant reference builder** (§113.3, decided 2026-08-26). The
  shipped builder moves **4.4 pts on-face / 0.276 mm RMSE from a reordered
  training list alone**; the invariant selection removes that term exactly. A
  deployment artifact must not depend on the order its training takes were
  loaded in.
* **The §102 admission pool**, which includes the 13 hold-confirming aborts
  (free in training, §109.1) and excludes the QC rejects. §86: apply the gate to
  TRAINING, never to scoring — worth +1.1 pts to a KMP and 0.0 to a k-NN,
  because a global map lets one lunge corrupt its hold region everywhere.

⛔ **What is NOT re-tuned:** every hyperparameter is frozen from the D1 fit and
carried through D2 unchanged — ``n_states=8``, ``n_ref=120``, ``lamda=lamda2=1``,
``TAU=0.1``, ``GATE_C=0.1``. **Nothing in this workspace re-tunes a model for
deployment**, and the D3 evaluation did not either.

⛔ **The fit happens HERE, once.** Fitting on the lab machine is not an option —
a model fitted there is not the model in the tables. What crosses the boundary is
a frozen ``.npz`` + ``.json`` the node can only predict from.

Gates
-----
**export** — reload the artifact and reproduce the in-memory fit, proving the
matrices survived the round trip. ⛔ There is no prediction cache for a
deployment model (nothing holds out its training set), so the cache gate that
covers the LOSO folds cannot apply here; the streaming gate in
:mod:`experiments.d3_pipeline_gate` is what covers the thing that actually runs.

Run::

    python3 experiments/d3_export_model.py
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np

from experiments.d1_kmp import _tgt
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close
from experiments.d3_admission import sets
from experiments.d3_ref_construction import input_sorted_gmr_reference
from experiments.dataset_d3 import load_d3, subjects
from experiments.features_d2 import TAU, featurize_take, subsample_hold
from kmp_core.reactive import fit_reactive_kmp
# ⚑ tolerances IMPORTED from the D2 exporter, never re-invented here. A
# threshold chosen to fit the number in front of you is not a gate — the
# first run of this script used an ad-hoc 1e-9 and 'failed' at 7.2e-08,
# which is BETTER than every D2 fold (1.4e-07 .. 4.5e-07, all passing).
from experiments.d2_export_model import TOL_M, TOL_VAR_REL
from kmp_runtime.features import GATE_C
from kmp_runtime.model_io import H_TOOL_INTERACTION, load_model, save_model

OUTDIR = Path("exports/kmp_runtime")
H_COMMIT_M = 1.1277          # D3's corpus-constant commit height
ROBOT_CONSTANTS = dict(
    h_tool=H_TOOL_INTERACTION, h_base=0.340,
    h_tool_note="0.378 = interaction prop. NOT 0.1865, which is the "
                "registration tool; crossing them is a silent 191 mm offset "
                "(D2-9 #12).")


def _git_sha() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"],
                                       stderr=subprocess.DEVNULL).decode().strip()
    except Exception:
        return "unknown"


def _load_all():
    subs = subjects()
    demos, keys, meta_all = [], [], []
    for s in subs:
        segs, m_ = load_d3(s)
        for sg, m in zip(segs, m_):
            f = featurize_take(sg, m)
            demos.append(demo16(f)[:, subsample_hold(f)[0]])
            keys.append((s, int(m["segment_idx"])))
            meta_all.append(m)
    return subs, demos, keys, meta_all


def _fit_export(tr_demos, *, fold, train_subjects, qc_policy, per_subject,
                outdir, extra=None):
    """Fit, pull the matrices out, write + gate the artifact."""
    kw = {**KMP_KW, "ref_builder": input_sorted_gmr_reference}
    kmp, info = fit_reactive_kmp(tr_demos, in_sep_close, _tgt, with_var=True, **kw)
    N, D = len(kmp.ref), kmp.D
    meta = dict(
        fold=fold, corpus="D3", train_subjects=list(train_subjects),
        n_train_takes=len(tr_demos),
        n_train_takes_per_subject=dict(sorted(per_subject.items())),
        qc_policy=qc_policy,
        reference_builder="input_sorted_gmr_reference",
        reference_builder_reason=(
            "§113.3, decided 2026-08-26. The shipped correspondence_gmr_reference "
            "moves 4.4 pts on-face / 0.276 mm RMSE from a REORDERED TRAINING LIST "
            "alone; the invariant selection removes that term exactly."),
        commit_rule=("D3 corpus constant: commit contact-face height = "
                     f"{H_COMMIT_M} m above the floor-projected torso, back off "
                     "d along the horizontal robot->person bearing. ⛔ NOT "
                     "alpha*head_height — that is D2's rule."),
        h_commit_m=H_COMMIT_M, tau=TAU, gate_c=GATE_C,
        lamda=float(kw["lamda"]), lamda2=float(kw["lamda2"]),
        n_states=int(kw["n_states"]),
        settle_window="at_switch", settle_n_samples=1, causal_span=3,
        causal_span_evidence="notes/d2/causal_check.json",
        input_spec="[sep_x, sep_y, sep_z, TAU*closing_speed] in the commit frame",
        output_spec=("EE position correction from commit, in the commit frame "
                     "(3-D). Orientation is NOT learned (§61)."),
        hold_policy="subsampled at fit time (features_d2.subsample_hold, 10 Hz)",
        source_git_sha=_git_sha(),
        provenance=("fitted by experiments.d3_export_model on "
                    "data/D3_corpus_20260825; hyperparameters frozen from the D1 "
                    "fit and carried through D2 unchanged — NOT re-tuned"),
        export_gate=dict(tol_m=TOL_M, tol_var_rel=TOL_VAR_REL,
                         note="tolerances imported from the D2 exporter"),
        **(extra or {}), **ROBOT_CONSTANTS)
    stem = outdir / f"kmp_d3_{fold}"
    meta = save_model(stem,
                      ref_inputs=np.asarray([q["s"] for q in kmp.ref], float),
                      kinv_y=(kmp._Kinv @ kmp._Y).reshape(N, D), kh=info["kh"],
                      meta=meta, kinv2_4d=kmp._Kinv2.reshape(N, D, N, D))
    rm = load_model(stem, expect_h_tool=H_TOOL_INTERACTION)
    dm = dv = 0.0
    for i in range(rm.kmp.S.shape[0]):
        x = rm.kmp.S[i]
        dm = max(dm, float(np.max(np.abs(rm.kmp.predict_mean(x)
                                         - kmp.predict_mean(x)))))
        b_ = float(np.trace(kmp.predict_mean_var(x)[1]))
        dv = max(dv, abs(rm.kmp.predict_var_trace(x) - b_) / max(abs(b_), 1e-30))
    ok = dm < TOL_M and dv < TOL_VAR_REL
    print(f"  {fold:<16s} N={meta['n_ref']} takes={len(tr_demos):<4d} "
          f"kh={meta['kh']:<9.5g} gate mean {dm:.2e} var {dv:.2e} "
          f"{'PASS' if ok else '**FAIL**'}", flush=True)
    return ok


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--outdir", default=str(OUTDIR))
    ap.add_argument("--folds", action="store_true",
                    help="also export the 8 LOSO fold artifacts (needed by the "
                         "replay fixture — a fixture must never be built from a "
                         "model that trained on the takes it replays)")
    a = ap.parse_args()
    outdir = Path(a.outdir); outdir.mkdir(parents=True, exist_ok=True)

    subs = subjects()
    demos, keys, meta_all = [], [], []
    per_subject = {}
    for s in subs:
        segs, m_ = load_d3(s)
        for sg, m in zip(segs, m_):
            f = featurize_take(sg, m)
            demos.append(demo16(f)[:, subsample_hold(f)[0]])
            keys.append((s, int(m["segment_idx"])))
            meta_all.append(m)
    S = sets(meta_all)
    train = set(S["train"])
    sel = [i for i in range(len(demos)) if i in train]
    for i in sel:
        per_subject[keys[i][0]] = per_subject.get(keys[i][0], 0) + 1
    tr_demos = [demos[i] for i in sel]
    print(f"training on {len(tr_demos)} admitted takes over {len(subs)} bodies")
    print("  per subject:", {k[3:5]: v for k, v in sorted(per_subject.items())})

    allok = True
    if a.folds:
        print("\nfitting LOSO fold artifacts (for the replay fixture) ...")
        for held in subs:
            fsel = [i for i in sel if keys[i][0] != held]
            fps = {}
            for i in fsel:
                fps[keys[i][0]] = fps.get(keys[i][0], 0) + 1
            allok &= _fit_export(
                [demos[i] for i in fsel], fold=held,
                train_subjects=[x for x in subs if x != held],
                qc_policy=("§102 admission pool, LOSO: trains on the other 7 "
                           "bodies. ⚑ A VALIDATION instrument, not a deployment "
                           "model — it exists so the replay fixture never "
                           "replays a take against a model that saw it."),
                per_subject=fps, outdir=outdir,
                extra=dict(held_out_subject=held))
        print()

    kw = {**KMP_KW, "ref_builder": input_sorted_gmr_reference}
    kmp, info = fit_reactive_kmp(tr_demos, in_sep_close, _tgt, with_var=True, **kw)
    N, D = len(kmp.ref), kmp.D
    ref_inputs = np.asarray([p["s"] for p in kmp.ref], float)
    kinv_y = (kmp._Kinv @ kmp._Y).reshape(N, D)
    kinv2_4d = kmp._Kinv2.reshape(N, D, N, D)

    meta = dict(
        fold="deployment_d3",
        corpus="D3",
        train_subjects=list(subs),
        n_train_takes=len(tr_demos),
        n_train_takes_per_subject={k: v for k, v in sorted(per_subject.items())},
        qc_policy=("§102 admission pool applied to TRAINING (experiments."
                   "d3_admission.sets): 289/352 takes, INCLUDING the 13 "
                   "hold-confirming aborts (§109.1: free in training) and "
                   "EXCLUDING the QC rejects. §86: gate TRAINING, never scoring."),
        reference_builder="input_sorted_gmr_reference",
        reference_builder_reason=(
            "§113.3, decided 2026-08-26. The shipped correspondence_gmr_reference "
            "moves 4.4 pts on-face / 0.276 mm RMSE from a REORDERED TRAINING LIST "
            "alone; the invariant selection removes that term exactly. A "
            "deployment artifact must not depend on load order."),
        commit_rule=("D3 corpus constant: commit contact-face height = "
                     f"{H_COMMIT_M} m above the floor-projected torso, back off "
                     "d along the horizontal robot->person bearing. ⛔ NOT "
                     "alpha*head_height — that is D2's rule and this model is "
                     "not fitted for it."),
        h_commit_m=H_COMMIT_M,
        tau=TAU, gate_c=GATE_C,
        lamda=float(kw["lamda"]), lamda2=float(kw["lamda2"]),
        n_states=int(kw["n_states"]),
        settle_window="at_switch", settle_n_samples=1,
        causal_span=3,
        causal_span_evidence="notes/d2/causal_check.json",
        input_spec="[sep_x, sep_y, sep_z, TAU*closing_speed] in the commit frame",
        output_spec=("EE position correction from commit, in the commit frame "
                     "(3-D). Orientation is NOT learned (§61): the node holds "
                     "the latched commit attitude."),
        hold_policy=("subsampled at fit time (features_d2.subsample_hold, 10 Hz). "
                     "⚑ §111.1 measured this NOT load-bearing — 24x decimation "
                     "moves placement 0.57 mm / 2.19 pts, inside the floor."),
        source_git_sha=_git_sha(),
        provenance=("fitted by experiments.d3_export_model on "
                    "data/D3_corpus_20260825; hyperparameters frozen from the D1 "
                    "fit and carried through D2 unchanged — NOT re-tuned"),
        export_gate=dict(tol_m=TOL_M, tol_var_rel=TOL_VAR_REL,
                         note='tolerances imported from the D2 exporter, not re-chosen'),
        expected_performance=dict(
            note="LOSO over 8 bodies, invariant arm — what a NEW person should "
                 "look like. The deployment model trains on all 8, so it should "
                 "do no worse.",
            on_face_pct=97.2, approach_rmse_mm=25.1, frac_err=0.405,
            demonstration_on_face_pct=90.0,
            hold_on_face_pct=58.1,
            source="notes/d3/loso_n8.json"),
        **ROBOT_CONSTANTS)

    stem = outdir / "kmp_d3_deployment"
    meta = save_model(stem, ref_inputs=ref_inputs, kinv_y=kinv_y,
                      kh=info["kh"], meta=meta, kinv2_4d=kinv2_4d)

    # ---- gate: reload and reproduce the in-memory fit ----
    rm = load_model(stem, expect_h_tool=H_TOOL_INTERACTION)
    Sm = rm.kmp.S
    dm = dv = 0.0
    for i in range(Sm.shape[0]):
        s = Sm[i]
        dm = max(dm, float(np.max(np.abs(rm.kmp.predict_mean(s)
                                         - kmp.predict_mean(s)))))
        a_ = rm.kmp.predict_var_trace(s)
        _, sg = kmp.predict_mean_var(s)
        b_ = float(np.trace(sg))
        dv = max(dv, abs(a_ - b_) / max(abs(b_), 1e-30))
    passed = dm < TOL_M and dv < TOL_VAR_REL
    print(f"\nexport gate: mean {dm:.2e} m (tol {TOL_M:.0e})   "
          f"var {dv:.2e} rel (tol {TOL_VAR_REL:.0e})   "
          f"({'PASS' if passed else '**FAIL**'})")
    print(f"N={meta['n_ref']} I={meta['in_dim']} D={meta['out_dim']} "
          f"kh={meta['kh']:.5g}")
    print(f"\nartifact -> {stem}.npz + .json")
    if not passed:
        print("**GATE FAILED — do not ship this artifact**")
    return 0 if (passed and allok) else 1


if __name__ == "__main__":
    raise SystemExit(main())
