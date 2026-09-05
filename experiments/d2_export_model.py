"""M0 — freeze the fitted D2 KMP into a deployment artifact, and gate it.

Sibling of :mod:`experiments.d2_predictions` and :mod:`experiments.d2_loso`;
**neither is modified**, so every frozen number stays reproducible.

Why this exists
---------------
The ROS2 node must not import this workspace.  The boundary rule is
one-directional (CLAUDE.md, WORKSPACE BOUNDARY): *a result must be reproducible
from the copied export alone, months later, with the robot switched off.*  The
same discipline applies to the model itself -- so the fit happens **here**, once,
on the LOSO folds, and what crosses the boundary is a frozen ``.npz`` + ``.json``
that the node can only predict from.

**Fitting on the lab machine is not an option.**  A model fitted there is not the
model in the paper.

Two kinds of artifact, and they are trained differently ON PURPOSE
------------------------------------------------------------------
* ``fold=<SUBJECT>`` -- the LOSO fold, trained on the other four bodies with
  **no take-level QC**, exactly as :mod:`experiments.d2_predictions` fitted it.
  These exist so the port can be **gated against the frozen prediction cache**.
  They are validation instruments, not deployment models.
* ``fold=deployment`` -- trained on **all five bodies, QC-ADMITTED takes only**
  (257 of 290).  §86: apply the gate to TRAINING, not to scoring.  Training
  hygiene is worth +1.1 pts to the KMP and 0.0 to a k-NN, because the KMP fits a
  **global** map and one lunge corrupts its hold region everywhere.  This is the
  artifact the node runs.

⚑ The deployment artifact cannot be gated against a cache -- no cache exists for
it, and manufacturing one would be a fifth exploratory pass over the same 290
takes.  It gets the **export gate** only (below), which is the part that can
actually go wrong.

THE TWO GATES
-------------
1. **Export gate (every artifact).**  Reload the written ``.npz`` through
   :class:`kmp_runtime.predict.KMPRuntime` and reproduce the in-memory
   ``kmp_core`` fit on its own reference inputs.  This proves the *matrix
   extraction* -- that ``Kinv @ Y`` and the reshaped ``Kinv2`` were pulled out
   correctly -- which is the only thing the export itself can break.
2. **Cache gate (LOSO folds only).**  Replay ``notes/d2/predictions/<S>.npz``
   through the artifact: build ``[sep, TAU*closing]`` from the cached input
   columns, predict, and compare against the cached ``w_corr_kmp_ungated``,
   ``w_corr_kmp_gated`` and ``w_var``.  **No refit, no corpus read.**  This is
   the end-to-end check -- it exercises the artifact, the vectorised predictor,
   the TAU convention and the gate latch together, against numbers that were
   frozen before any of this code existed.

This is D2-3's registration lesson in its general form: *a loader gate needs one
check that exercises the transform end to end against an independently-computed
quantity.*  Applied inverted, the registration left fist and EE **1.47 m** apart
and every other check still passed.

Run::

    python3 -m experiments.d2_export_model            # export everything + gate
    python3 -m experiments.d2_export_model --gate     # gate only, no refit
    python3 -m experiments.d2_export_model --fold D2_03
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np

from experiments.d1_kmp import _tgt
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close
from experiments.dataset_d2 import SUBJECTS, load_d2
from experiments.features_d2 import TAU, featurize_take, subsample_hold
from kmp_core.reactive import fit_reactive_kmp
from kmp_runtime.features import GATE_C, apply_gate_batch
from kmp_runtime.model_io import H_TOOL_INTERACTION, load_model, save_model

OUTDIR = Path("exports/kmp_runtime")
CACHE = Path("notes/d2/predictions")
QC = Path("notes/d2/take_qc.json")

# Float reassociation floor for the same arithmetic in a different order.  A real
# disagreement is orders of magnitude larger than this.
TOL_M = 1e-9              # 1e-6 mm, matching d2_predictions.TOL_MM.  Realized 1e-12.

# ⚑ The COVARIANCE tolerance is looser than the mean's, and the reason is
# measured rather than assumed.  eq.26 is
# ``Sigma = N/lamda2 * (k0 - k @ Kinv2 @ k.T)`` -- a difference of nearly-equal
# quantities.  On the shipped model ``trace(quad) = 2.99989`` against
# ``trace(I - quad) = 1.13e-4``: a **cancellation ratio of 2.7e4**, so ~4.4
# decimal digits are gone before any summation order is chosen.
#
# Checked against a longdouble reference on real inputs: this runtime sits
# **6.4e-8** from the truth and ``kmp_core`` (which produced the cache) sits
# **2.1e-7** -- i.e. the vectorised path is ~3x MORE accurate, and the gap
# between them is entirely kmp_core's summation order.  1e-6 is therefore the
# honest floor, not a loosened threshold.
#
# It does not threaten anything load-bearing: the covariance ratios the
# cross-user claim rests on are **2.63x and 5.31x** (§89), six orders of
# magnitude above this noise.  It is recorded because ``trace(Sigma)`` is the
# LIVE competence-monitor signal, and a monitor's noise floor should be known.
TOL_VAR_REL = 1e-6
VAR_CONDITIONING_NOTE = (
    "eq.26 cancellation ratio ~2.7e4 on this model; runtime 6.4e-8 from a "
    "longdouble reference vs kmp_core's 2.1e-7. trace(Sigma) carries ~1e-7 "
    "relative float noise -- irrelevant beside the 2.63x/5.31x §89 ratios.")

# Frozen alongside the model so a live session can be attributed later.  h_base
# and the DH are the other half of the h_tool assertion (D2-9 #12).
ROBOT_CONSTANTS = dict(h_tool=H_TOOL_INTERACTION, h_base=0.340,
                       h_tool_note="0.378 = interaction prop. NOT 0.1865, which "
                                   "is the registration tool; crossing them is a "
                                   "silent 191 mm offset (D2-9 #12).")


def _git_sha() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"],
                                       stderr=subprocess.DEVNULL).decode().strip()
    except Exception:
        return "unknown"


def admitted_set() -> set:
    """``{(subject, segment_idx)}`` passing the §86 admission gate."""
    if not QC.exists():
        raise FileNotFoundError(
            f"{QC} not found -- run experiments.d2_take_qc first. The deployment "
            f"artifact trains on admitted takes only (§86); exporting without it "
            f"would silently ship the train=all arm.")
    takes = json.loads(QC.read_text())["takes"]
    return {(t["subject"], int(t["segment_idx"])) for t in takes if t["admit"]}


# --------------------------------------------------------------------------- #
# fit                                                                         #
# --------------------------------------------------------------------------- #
def load_demos(subjects):
    """``(demos, keys)`` -- hold-subsampled training demos and their identity."""
    demos, keys = [], []
    for s in subjects:
        segs, meta = load_d2(s)
        for sg, m in zip(segs, meta):
            f = featurize_take(sg, m)
            demos.append(demo16(f)[:, subsample_hold(f)[0]])
            keys.append((s, int(m["segment_idx"])))
    return demos, keys


def fit_and_export(demos, keys, *, fold: str, train_subjects, qc_policy: str,
                   outdir: Path = OUTDIR):
    """Fit, pull the matrices out, write the artifact.  Returns ``(meta, kmp)``."""
    kmp, info = fit_reactive_kmp(demos, in_sep_close, _tgt, with_var=True,
                                 **KMP_KW)
    N, D = len(kmp.ref), kmp.D

    ref_inputs = np.asarray([p["s"] for p in kmp.ref], float)      # (N, I)
    kinv_y = (kmp._Kinv @ kmp._Y).reshape(N, D)                    # (N, D)
    kinv2_4d = kmp._Kinv2.reshape(N, D, N, D)

    meta = dict(
        fold=fold,
        train_subjects=list(train_subjects),
        n_train_takes=len(demos),
        qc_policy=qc_policy,
        tau=TAU,
        gate_c=GATE_C,
        lamda=float(KMP_KW["lamda"]),
        lamda2=float(KMP_KW["lamda2"]),
        n_states=int(KMP_KW["n_states"]),
        settle_window="at_switch",
        settle_n_samples=1,
        # ⚑ The causal derivative the node must use in place of the offline
        # centred np.gradient. span=3 covers the same TIME SPAN as the centred
        # difference, so the two see the same amount of signal. Measured by
        # experiments.d2_causal_check over all 290 takes at 240 Hz: the gate
        # arms within ONE frame on 288/290 (median +4.2 ms, the expected group
        # delay) and launch shifts <= 4.2 ms on 281/290. span=2 and span=5 are
        # both worse on the gate. The decision lives HERE, not in the node.
        causal_span=3,
        causal_span_evidence="notes/d2/causal_check.json",
        input_spec="[sep_x, sep_y, sep_z, TAU*closing_speed] in the commit frame",
        output_spec="EE position correction from commit, in the commit frame "
                    "(3-D). Orientation is NOT learned: §61 found the channel a "
                    "stereotyped profile (~0.3° added on a 3.4° correction), so "
                    "the node holds the latched commit attitude.",
        hold_policy="subsampled at fit time (features_d2.subsample_hold); the "
                    "hold is IN the training segment by design (D2-9 #2)",
        source_git_sha=_git_sha(),
        provenance=("fitted by experiments.d2_export_model on "
                    "exports/D2_corpus_20260812; hyperparameters frozen from the "
                    "D1 fit and NOT re-tuned"),
        **ROBOT_CONSTANTS)
    stem = outdir / f"kmp_d2_{fold}"
    meta = save_model(stem, ref_inputs=ref_inputs, kinv_y=kinv_y,
                      kh=info["kh"], meta=meta, kinv2_4d=kinv2_4d)
    return meta, kmp, stem


# --------------------------------------------------------------------------- #
# gate 1 — the export itself                                                  #
# --------------------------------------------------------------------------- #
def export_gate(stem: Path, kmp) -> dict:
    """Reload the artifact and reproduce the in-memory fit.  Proves the matrices."""
    rm = load_model(stem, expect_h_tool=H_TOOL_INTERACTION)
    S = rm.kmp.S
    dm = dv = 0.0
    for i in range(S.shape[0]):
        s = S[i]
        m0 = kmp.predict_mean(s)
        m1 = rm.kmp.predict_mean(s)
        dm = max(dm, float(np.abs(m0 - m1).max()))
        v0 = float(np.trace(kmp.predict_mean_var(s)[1]))
        v1 = rm.kmp.predict_var_trace(s)
        dv = max(dv, abs(v0 - v1) / max(abs(v0), 1e-12))
    return dict(name="export", n=int(S.shape[0]), max_abs_mean_m=dm,
                max_rel_var=dv, tol_m=TOL_M, tol_var_rel=TOL_VAR_REL,
                passed=bool(dm < TOL_M and dv < TOL_VAR_REL))


# --------------------------------------------------------------------------- #
# gate 2 — the frozen prediction cache                                        #
# --------------------------------------------------------------------------- #
def cache_gate(stem: Path, subject: str) -> dict:
    """Replay the cached inputs through the artifact.  No refit, no corpus read."""
    npz = CACHE / f"{subject}.npz"
    if not npz.exists():
        return dict(name="cache", subject=subject, skipped=f"{npz} not found")
    rm = load_model(stem, expect_h_tool=H_TOOL_INTERACTION)
    with np.load(npz) as z:
        seg = z["w_segment_idx"]
        sep = z["w_sep"]                       # (T, 3) commit-frame separation
        close = z["w_closing"]                 # (T,)   closing speed, m/s
        want_un = z["w_corr_kmp_ungated"]      # (T, 3)
        want_g = z["w_corr_kmp_gated"]         # (T, 3)
        want_v = z["w_var"]                    # (T,)   trace(Sigma)

    X = np.column_stack([sep, rm.tau * close])          # the TAU convention
    got_un = np.array([rm.kmp.predict_mean(X[k]) for k in range(len(X))])
    got_v = np.array([rm.kmp.predict_var_trace(X[k]) for k in range(len(X))])

    # ⚑ The gate latch is PER TAKE. The cache is long-format concatenated over
    # segments, so a single cumsum over the whole column would arm every take
    # from the first one that ever closed. That is a real bug this split exists
    # to prevent, not defensive coding.
    got_g = np.empty_like(got_un)
    for s in np.unique(seg):
        i = seg == s
        got_g[i] = apply_gate_batch(got_un[i].T, close[i], rm.gate_c).T

    d_un = float(np.abs(got_un - want_un).max())
    d_g = float(np.abs(got_g - want_g).max())
    d_v = float(np.max(np.abs(got_v - want_v) / np.maximum(np.abs(want_v), 1e-12)))

    # Report the conditioning that sets the covariance tolerance, so the looser
    # bar travels with its justification instead of looking like a fudge.
    w0 = rm.kmp.weights(X[0])
    quad0 = np.einsum("i,j,iajb->ab", w0, w0, rm.kmp.K2, optimize=True)
    cancel = float(abs(np.trace(quad0))
                   / max(abs(np.trace(np.eye(rm.kmp.D) - quad0)), 1e-30))

    return dict(name="cache", subject=subject, n_frames=int(len(X)),
                n_takes=int(len(np.unique(seg))),
                max_abs_ungated_m=d_un, max_abs_gated_m=d_g, max_rel_var=d_v,
                var_cancellation_ratio=cancel, var_note=VAR_CONDITIONING_NOTE,
                tol_m=TOL_M, tol_var_rel=TOL_VAR_REL,
                passed=bool(d_un < TOL_M and d_g < TOL_M and d_v < TOL_VAR_REL))


# --------------------------------------------------------------------------- #
# drivers                                                                     #
# --------------------------------------------------------------------------- #
def export_fold(subject: str, outdir: Path = OUTDIR) -> dict:
    """LOSO fold artifact -- train on the other four, NO QC (matches the cache)."""
    train = [s for s in SUBJECTS if s != subject]
    demos, keys = load_demos(train)
    meta, kmp, stem = fit_and_export(
        demos, keys, fold=subject, train_subjects=train,
        qc_policy="none (train=all, matching notes/d2/predictions)", outdir=outdir)
    return dict(meta=meta, gates=[export_gate(stem, kmp), cache_gate(stem, subject)],
                stem=str(stem))


def export_deployment(outdir: Path = OUTDIR) -> dict:
    """THE artifact the node runs -- all five bodies, QC-admitted takes only."""
    ok = admitted_set()
    demos, keys = load_demos(SUBJECTS)
    keep = [i for i, k in enumerate(keys) if k in ok]
    meta, kmp, stem = fit_and_export(
        [demos[i] for i in keep], [keys[i] for i in keep],
        fold="deployment", train_subjects=SUBJECTS,
        qc_policy=f"§86 admission gate applied to TRAINING: "
                  f"{len(keep)}/{len(demos)} takes admitted",
        outdir=outdir)
    return dict(meta=meta, gates=[export_gate(stem, kmp)], stem=str(stem))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--fold", default=None,
                    help="export one LOSO fold (a subject id) instead of all")
    ap.add_argument("--gate", action="store_true",
                    help="gate existing artifacts only; do not refit")
    ap.add_argument("--outdir", default=str(OUTDIR))
    a = ap.parse_args()
    outdir = Path(a.outdir)

    results = []
    if a.gate:
        for s in ([a.fold] if a.fold else SUBJECTS):
            stem = outdir / f"kmp_d2_{s}"
            if not stem.with_suffix(".npz").exists():
                print(f"  {s}: no artifact at {stem}.npz -- skipped")
                continue
            results.append(dict(meta=load_model(stem).meta,
                                gates=[cache_gate(stem, s)], stem=str(stem)))
    elif a.fold:
        results.append(export_fold(a.fold, outdir))
    else:
        for s in SUBJECTS:
            print(f"fitting LOSO fold {s} ...", flush=True)
            results.append(export_fold(s, outdir))
        print("fitting deployment model (all 5, QC-admitted) ...", flush=True)
        results.append(export_deployment(outdir))

    print("\nM0 — RUNTIME ARTIFACT EXPORT" + " " * 26 + "GATED AGAINST THE CACHE\n")
    allok = True
    for r in results:
        m = r["meta"]
        print(f"{m['fold']:<12s} N={m['n_ref']:<4d} I={m['in_dim']} D={m['out_dim']} "
              f"kh={m['kh']:<9.5g} takes={m.get('n_train_takes','?'):<4} "
              f"{m['qc_policy']}")
        for g in r["gates"]:
            if g.get("skipped"):
                print(f"    {g['name']:<7s} SKIPPED  {g['skipped']}")
                continue
            allok &= g["passed"]
            tag = "PASS" if g["passed"] else "**FAIL**"
            if g["name"] == "export":
                print(f"    export  {tag}  mean {g['max_abs_mean_m']:.2e} m  "
                      f"var {g['max_rel_var']:.2e} rel  (n={g['n']})")
            else:
                print(f"    cache   {tag}  ungated {g['max_abs_ungated_m']:.2e} m  "
                      f"gated {g['max_abs_gated_m']:.2e} m  "
                      f"var {g['max_rel_var']:.2e} rel  "
                      f"({g['n_frames']} frames / {g['n_takes']} takes)")
    (outdir / "export_report.json").write_text(json.dumps(results, indent=2) + "\n")
    print(f"\nartifacts + report -> {outdir}/")
    print("ALL GATES PASS" if allok else "**A GATE FAILED — do not ship this artifact**")
    return 0 if allok else 1


if __name__ == "__main__":
    raise SystemExit(main())
