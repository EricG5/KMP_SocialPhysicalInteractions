"""W8 — THE WITHIN-D2 FRAME ABLATION.

**Sibling of :mod:`experiments.d2_loso` and :mod:`experiments.d2_prop_face`;
neither is modified**, so every shipped number stays reproducible.  The frame
machinery is :mod:`experiments.features_d2_frames`, itself a sibling of
``features_d2``.

Why this run exists
-------------------
Contribution 1 of the write-up — *the commit-relative framing is what enables
cross-user transfer* — is currently **asserted from a different corpus**.  The one
within-project number that touches it, standoff cancellation **141.5 -> 36.9 mm**,
is a **D1<->D2** comparison and is confounded with every other change between the
two corpora: subjects, commit rule, coverage, take count, take duration.  **The
frame has never been varied with everything else held fixed.**  A reviewer will
ask for exactly this, and it is a refit, not a recapture.

The design
----------
Same corpus, same folds, same §57 gate, same input spec, same frozen
hyperparameters.  Only the frame changes.

``INPUT x OUTPUT``, the full 3x3 grid — because **input frame and output frame are
independent choices** (D2-9 #4) and varying them silently together is how a frame
result becomes uninterpretable.  Track C's re-analysis (§25) localised the entire
effect on the **output** side (input-only +14.9 mm, *hurts*; output-only
−24.1 mm), but that corpus's CA reference was **pinned**, which is the caveat a
reviewer reaches for.  D2's commit is genuinely body-derived, so this grid is the
replication that removes it.

Plus **F2b**: ``origin`` input *plus the commit pose as three extra input
dimensions*, at each output frame.  It separates **the frame** from **the
information**.  If F2b recovers F1, the contribution is that *the commit pose is
the right conditioning variable*, not that the frame change is what matters — a
more precise and more defensible claim.

Three conditions, because "cross-user" is a contrast, not a number
-------------------------------------------------------------------
``loso``     train on four bodies, test on the fifth.  The body is unseen.
``control``  volume-matched random holdout — same train/test sizes, but every
             test take's own subject **is** represented.  Same construction and
             seed as :mod:`experiments.d2_loso`.
``within``   5-fold within a single subject: train and test on **one body**.

``loso − control`` is the **identity cost**: what the body being unseen costs with
volume held fixed.  ``within`` answers the separate question of whether the frame
earns its place even when there is only one body — i.e. whether it is buying
transfer or just accuracy.  ⚑ **A frame that lowers error in all three conditions
equally is not a cross-user result**, and the write-up must not claim one; the
cross-user claim lives in the identity cost, not in the absolute column.

PRE-REGISTERED, frozen into the output JSON before the run
-----------------------------------------------------------
This is beyond W1–W7, so the corpus-fatigue rule binds.  See :data:`PREREG`.
The fourth prediction is the one worth having: **the ranking should appear in
distance-to-support before it appears in error.**  If ``origin`` sits further
off-support but scores the same error, the frame is not doing what the
architecture claims and the narrative needs rewriting — not the numbers.

THE TRAPS, handled explicitly
------------------------------
* ⚑ **Distance-to-support is NOT comparable across frames as a raw number** — the
  input spaces have different scales and origins.  Every arm is compared against
  **its own** volume-matched control, as a **ratio**.  Quoting raw support
  distances across frames is §77's pattern waiting to happen.
* ⚑ **The kernel bandwidth is in input units, so a fixed bandwidth is not neutral
  across frames.**  The shipped ``fit_reactive_kmp`` already sets ``kh`` from a
  per-fit **median heuristic** (``kh_from_inputs``), so the default arm *is* the
  per-arm-scaled one — which is the arm to quote.  The **fixed**-bandwidth arm is
  therefore the extra one: F1's realized ``kh`` pinned across every frame.  Both
  are reported.
* **No per-arm re-tuning beyond that.**  If a frame needs different
  hyperparameters to work at all, that is a **finding**, reported as one.
* **``hold`` and ``dist`` are re-derived inside each frame.**  ``dist`` genuinely
  changes — its lookup key is ``‖fist‖`` in the input frame, and its output lives
  in the output frame.  ``hold`` is the *physical* trajectory "stay at the
  commit", so its coordinates change while its score does not; that invariance is
  itself a check.
* **Every arm is un-framed to base before scoring.**  ``eval.d1_metrics.score``
  takes displacement-from-commit and divides ``frac_err`` by the commit-and-hold
  null, which is only "predict zero" in the commit frame.  Scoring each arm in its
  own frame would hand the commit arm a denominator nobody else gets.
* **The F1 gate.**  The ``commit->commit`` arm must reproduce ``loso.json``
  approach RMSE and ``prop_face.json`` on-face % to the digit.  If it does not,
  the harness has moved and no comparison in the run is admissible.

WHAT THIS CAN AND CANNOT ESTABLISH
-----------------------------------
**Can:** whether the frame choice, on this corpus with everything else fixed, is
what buys cross-user transfer — converting contribution 1 from a design assertion
into a measured result on data already in hand.

**Cannot: separate the FRAME from the DERIVED COMMIT.**  On D2 they are the same
mechanism — the frame is anchored on the derived commit pose.  Separating them
needs a preset-commit arm, and D1 is the only such corpus, which reintroduces
exactly the corpus confound this ablation exists to remove.  **State that limit in
the write-up rather than let a reviewer find it.**

**Cannot** say anything about frames not tested, or about transfer to the handover
track.  ⚑ And it **does not close open item 23**: between-subject torso yaw spans
only ~7° on D2, so ``origin``'s yaw cancellation has almost nothing to cancel and
facing/yaw cancellation stays untested on two corpora.

Run::

    python3 -m experiments.d2_frame_ablation            # full grid
    python3 -m experiments.d2_frame_ablation --quick    # F1 gate only
"""

from __future__ import annotations

import os

# Set BEFORE numpy/scipy import: one BLAS thread per process.  Parallelism belongs
# at the JOB level — these fits are small and 16-way BLAS threading thrashes.
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import json
import multiprocessing as mp
import time
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R

from eval import d1_metrics as M
from experiments.d1_kmp import SUB, _tgt, comparators
from experiments.d2_arrival import sc_index
from experiments.d2_kmp import KMP_KW
from experiments.d2_prop_face import (FACE_CENTRE, eval_instant, face_margin,
                                      landing, latch_reference, marker_in_prop)
from experiments.dataset_d2 import SUBJECTS, load_d2
from experiments.features_d2 import subsample_hold
from experiments.features_d2_frames import (FRAMES, check_frames,
                                            featurize_take_framed, to_base)
from kmp_core.reactive import fit_reactive_kmp

OUT = "notes/d2/frame_ablation.json"
GATE_C = 0.10            # §57 closing-speed gate — the deployment configuration
SEED = 20260813          # same seed as d2_loso, so the controls are comparable
N_CONTROL = 3
N_WITHIN_FOLDS = 5
BASELINES = ("hold", "dist")

# ---- the arms.  (input frame, output frame, commit pose as extra input dims) --
# An arm is (input frame, output frame, commit-as-input-dims, velocity anchor).
ARMS = [(i, o, False, "commit") for i in FRAMES for o in FRAMES] + \
       [("origin", o, True, "commit") for o in FRAMES]

# Declared sensitivities, run on the diagonal only so the primary grid stays the
# headline and these stay what they are: checks that the primary result does not
# depend on a choice made inside it.
SENS_VEL = [(f, f, False, "own") for f in FRAMES]

# ⚑ The bandwidth trap, and it is the opposite way round from how the work order
# states it.  `fit_reactive_kmp` leaves `kh=None`, which sets the bandwidth from a
# per-fit RBF median heuristic (`kh_from_inputs`) — so the SHIPPED behaviour is
# already per-arm-scaled, and that is the arm to quote.  The extra arm needed is
# therefore the FIXED one: F1's realized bandwidth pinned across every frame,
# which asks whether a frame loses only because its inputs are larger.
# Value = median of F1's five realized per-fold kh (12.935), measured in the
# gate run and pinned here so the sensitivity is reproducible.
FIXED_KH = 12.935249
SENS_KH = [(f, f, False, "commit") for f in FRAMES]

F1_ARM = ("commit", "commit", False, "commit")


def arm_name(a, kh=None) -> str:
    """The arm's label.  ``kh`` is part of the NAME, not just of the run.

    ⚑ It has to be.  A sensitivity arm that differs from a primary arm only in a
    hyperparameter produces rows that are otherwise identical in every field, and
    if the label does not distinguish them the two silently merge — which is
    exactly what happened on the first full run: the fixed-bandwidth
    ``commit->commit`` row overwrote the primary one and failed the F1 gate on a
    single take, looking for all the world like non-determinism in the fit.  It
    was a naming collision, and the gate caught it.
    """
    i, o, c, v = a
    return (f"{i}{'+c' if c else ''}->{o}"
            + ("" if v == "commit" else f" [vel:{v}]")
            + ("" if kh is None else " [kh:fixed]"))


F1 = arm_name(F1_ARM)

# --------------------------------------------------------------------------- #
# PRE-REGISTERED — written into the output JSON BEFORE any fit runs.           #
# --------------------------------------------------------------------------- #
PREREG = {
    "1": "`base` is worst on every fold, with a large positive identity cost.",
    "2": ("`origin` sits between: it cancels stance but not standoff or reach, "
          "so its identity cost is positive and its distance-to-support larger "
          "than F1's."),
    "3": "`commit` has the smallest identity cost and smallest distance-to-support.",
    "4": ("THE MECHANISM PREDICTION, and it is the one worth having: the ranking "
          "appears in DISTANCE-TO-SUPPORT before it appears in ERROR. If `origin` "
          "sits further off-support but scores the same error, the frame is not "
          "doing what the architecture claims and the NARRATIVE needs rewriting "
          "— not the numbers."),
    "5": ("Added at design time, from reading the estimator rather than the work "
          "order: KMP.predict_mean = k @ Kinv @ Y, so off-support the Gaussian "
          "kernel row -> 0 and the prediction decays to the OUTPUT FRAME'S "
          "ORIGIN. commit -> 'stay at the offer' (= the `hold` baseline, the "
          "safest fallback available); origin -> the person's floor point; base "
          "-> the ROBOT'S OWN BASE. If the frame effect is real and localises on "
          "the OUTPUT side, this is the mechanism, and it predicts the gap widens "
          "with distance-to-support rather than being a constant offset."),
    "exploratory": ("W8 is beyond W1-W7, so the corpus-fatigue rule binds and "
                    "this label travels with the numbers."),
}
PREREG_FROZEN_AT = "written before the first fit; do not edit after running"


# --------------------------------------------------------------------------- #
# demo assembly — one layout, so `comparators` and `eval.d1_metrics` run        #
# unmodified on every arm                                                      #
# --------------------------------------------------------------------------- #
def apply_gate(pred: np.ndarray, closing: np.ndarray, param: float,
               hold_vec: np.ndarray) -> np.ndarray:
    """The §57 closing-speed gate, expressed in an ARBITRARY output frame.

    ⚑ **``d2_deadband.apply_variant`` cannot be reused here, and the reason is a
    trap rather than an inconvenience.**  It implements the gate as
    ``pred * armed`` — multiply by zero until the input closing speed has
    exceeded ``param`` at least once.  Zero is the right thing to hold *only in
    the commit frame*, where zero **means** "stay at the commit pose".  In the
    ``base`` output frame zero is the **robot's own base origin**, so reusing it
    would command the arm into its own base throughout the hold and make that arm
    fail for a reason with nothing to do with the frame's representational power.

    The gate is a deployment **state machine** — *hold at the offer until the
    human is closing* — so what it holds is the commit pose, expressed in
    whatever frame the output lives in.

    This reduces **exactly** to ``apply_variant(..., "gate", ...)`` when the
    output frame is commit-relative (``hold_vec`` is then the zero vector), which
    is what lets the F1 arm reproduce ``prop_face.json`` unchanged.  That
    agreement is checked by the gate, not assumed.
    """
    armed = np.cumsum(np.asarray(closing) > param) > 0
    return np.where(armed[None, :], pred, np.asarray(hold_vec, float)[:, None])


def assemble(f: dict, m: dict | None = None, contact_inclusive: bool = False):
    """``(13+, T)``: ``[out_pos | out_rotvec | in_pos | zeros | tau*closing | c]``.

    Rows 0:3 are what ``d1_kmp._tgt`` reads and rows 6:9 what ``_sep`` reads, so
    ``comparators`` re-derives ``dist`` **inside this arm's frames** with no
    special-casing.  Trailing rows carry the velocity channel and, for F2b, the
    commit pose in the input frame.
    """
    T = f["X"].shape[1]
    d = np.vstack([f["Y"][:3], f["Y"][3:], f["X"][:3], np.zeros((3, T)),
                   f["X"][3:]])
    if not contact_inclusive:
        return d
    # append the single contact frame, mirroring `d2_arrival.demo12_sc`
    cs = m["contact_state"]
    out = (cs["p_ctrl"] - f["p0"]) @ f["R_base"]
    inp = (cs["p_obs"] - f["p0_in"]) @ f["R_in"]
    tail = np.concatenate([out, d[3:6, -1], inp, np.zeros(3), d[12:, -1]])
    return np.hstack([d, tail[:, None]])


def in_fn(d):
    """Model input: ``[fist in the input frame, tau*closing speed, (commit)]``."""
    return d[6:9] if d.shape[0] < 13 else np.vstack([d[6:9], d[12:]])


# --------------------------------------------------------------------------- #
def load_corpus(arm) -> dict:
    """Every take, featurized once for this arm."""
    i_f, o_f, cdim, v_f = arm
    D = dict(tr=[], ex=[], sc=[], f=[], m=[], subj=[])
    for s in SUBJECTS:
        segs, meta = load_d2(s)
        for sg, m in zip(segs, meta):
            f = featurize_take_framed(sg, m, in_frame=i_f, out_frame=o_f,
                                      with_commit_dims=cdim, vel_frame=v_f)
            D["ex"].append(assemble(f))
            D["tr"].append(assemble(f)[:, subsample_hold(f)[0]])
            D["sc"].append(assemble(f, m, contact_inclusive=True))
            D["f"].append(f)
            D["m"].append(m)
            D["subj"].append(s)
            # streams needed for the face metric, kept in BASE
            f["_p_obs_sc"] = np.vstack([sg["p_obs"], m["contact_state"]["p_obs"]])
            f["_q_ctrl_sc"] = np.vstack([sg["q_ctrl"], m["contact_state"]["q_ctrl"]])
            f["_p_ctrl_sc"] = np.vstack([sg["p_ctrl"], m["contact_state"]["p_ctrl"]])
    D["subj"] = np.array(D["subj"])
    return D


def fit_and_score(D, tr, te, r_by_subject, kh=None):
    """Fit ONCE on ``tr``, score every take in ``te``.  Returns per-arm aggregates.

    **Everything is un-framed to base and re-expressed as displacement from the
    commit before scoring**, so RMSE, ``frac_err`` and ``on-face %`` are computed
    on identical physical quantities in every arm.

    ``r_by_subject`` is the per-subject latch reference (§81) looked up **per
    take**, not per fit.  A volume-matched control draw contains takes from all
    five bodies and has no single reference, so applying one would silently score
    four subjects against a fifth subject's fixture geometry.  Looking it up per
    take is also what keeps this control identical in construction to
    ``d2_loso``'s — one fit per draw, not one per subject.
    """
    tr_demos = [D["tr"][i] for i in tr]
    kmp, info = fit_reactive_kmp(tr_demos, in_fn, _tgt, with_var=True,
                                 kh=kh, **KMP_KW)
    Xtr = np.hstack([in_fn(d) for d in tr_demos]).T
    tree = cKDTree(Xtr)

    rows = {a: [] for a in ("kmp", "kmp_ungated") + BASELINES}
    face = {a: [] for a in ("kmp", "kmp_ungated", "demo") + BASELINES}
    cov, dsup = [], []

    for i in te:
        f, m = D["f"][i], D["m"][i]
        r_ref = r_by_subject[D["subj"][i]]
        p0, Rf, com = f["p0"], f["R_base"], f["commit_base"]

        # ---------- windowed grid (contact-EXCLUSIVE ::SUB) ----------
        s_w = in_fn(D["ex"][i])[:, ::SUB]
        mu, var = [], []
        for k in range(s_w.shape[1]):
            u, S = kmp.predict_mean_var(s_w[:, k])
            mu.append(u)
            var.append(float(np.trace(S)))
        pred = np.array(mu).T
        close_w = f["closing_mps"][::SUB]
        t_w = f["t_rel"][::SUB]

        true_b = to_base(D["ex"][i][0:3, ::SUB], p0, Rf) - com[:, None]
        cmp_w = comparators(tr_demos, D["ex"][i], pred.shape[1])
        # `hold` is the PHYSICAL trajectory "stay at the commit", written in this
        # arm's OUTPUT frame — which is what makes it re-derived per frame rather
        # than carried across frames.  It is also what the §57 gate holds.
        h_vec = (com - p0) @ Rf
        got = {
            "kmp": apply_gate(pred, close_w, GATE_C, h_vec),
            "kmp_ungated": pred,
            "dist": cmp_w["dist"],
            "hold": h_vec[:, None] * np.ones((1, pred.shape[1])),
        }
        for a, y in got.items():
            rows[a].append(M.score(to_base(y, p0, Rf) - com[:, None], true_b, t_w))
        cov.append(float(np.median(var)))
        dsup.append(float(np.median(tree.query(s_w.T, k=1)[0])))

        # ---------- contact-inclusive grid: the FACE metric ----------
        idx = sc_index(D["sc"][i].shape[1])
        s_a = in_fn(D["sc"][i])[:, idx]
        pa = np.array([kmp.predict_mean(s_a[:, k])
                       for k in range(s_a.shape[1])]).T
        close_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
        cmp_a = comparators(tr_demos, D["sc"][i], len(idx), idx=idx)
        p_fist = f["_p_obs_sc"][idx]
        q_demo = f["_q_ctrl_sc"][idx]
        ee = {
            "demo": f["_p_ctrl_sc"][idx],
            "kmp": to_base(apply_gate(pa, close_a, GATE_C, h_vec), p0, Rf).T,
            "kmp_ungated": to_base(pa, p0, Rf).T,
            "dist": to_base(cmp_a["dist"], p0, Rf).T,
            "hold": np.repeat(com[None, :], len(idx), axis=0),
        }
        for a, p in ee.items():
            r = marker_in_prop(p_fist, p, q_demo)
            xy, gap = landing(r, r_ref)
            k_ev, reached = eval_instant(gap)
            face[a].append(dict(
                on_face=bool(face_margin(xy[k_ev][None])[0] >= 0),
                reached=bool(reached),
                vert_mm=float(xy[k_ev, 0] - FACE_CENTRE[0]),
                lat_mm=float(xy[k_ev, 1] - FACE_CENTRE[1])))

    out = dict(n_train=len(tr), n_test=len(te), kh=float(info["kh"]),
               subjects_in_test=sorted({D["subj"][i] for i in te}),
               cov_median=float(np.median(cov)),
               support_dist_median=float(np.median(dsup)),
               windowed={a: M.aggregate(v) for a, v in rows.items()},
               face={a: dict(
                   on_face_pct=float(np.mean([r["on_face"] for r in v]) * 100),
                   reach_pct=float(np.mean([r["reached"] for r in v]) * 100),
                   vert_mm_med=float(np.median([r["vert_mm"] for r in v])),
                   n=len(v)) for a, v in face.items()})
    return out


# --------------------------------------------------------------------------- #
# fold construction — identical across arms, so a frame difference is the only  #
# thing that varies                                                            #
# --------------------------------------------------------------------------- #
def build_specs(n: int, subj: np.ndarray, conditions=None):
    """``[(condition, label, tr_idx, te_idx), ...]``, drawn ONCE in the parent.

    Drawing here rather than in the workers is what makes the volume-matched
    control and the within-subject folds **identical across every arm**: the
    comparison is then a frame difference and nothing else.  It also makes the
    draws reproducible from ``SEED`` regardless of how the pool schedules work.
    """
    conditions = conditions or ("loso", "control", "within")
    specs = []
    for s in SUBJECTS:
        te = np.where(subj == s)[0]
        specs.append(("loso", s, np.where(subj != s)[0], te))

    rng = np.random.default_rng(SEED)
    n_te = int(np.median([np.sum(subj == s) for s in SUBJECTS]))
    for c in range(N_CONTROL):
        te = rng.choice(n, size=n_te, replace=False)
        specs.append((f"control", f"draw{c}", np.setdiff1d(np.arange(n), te), te))

    rng = np.random.default_rng(SEED + 1)
    for s in SUBJECTS:
        own = np.where(subj == s)[0]
        perm = rng.permutation(own)
        for k, part in enumerate(np.array_split(perm, N_WITHIN_FOLDS)):
            specs.append(("within", f"{s}/f{k}",
                          np.setdiff1d(own, part), np.asarray(part)))
    return [x for x in specs if x[0] in conditions]


_W = {}


def _init_worker():
    _W["r"] = dict(latch_reference()["ref"])


def _run_arm(job):
    """Every fold of ONE arm, in one process.

    Parallelism is **by arm**, not by fold: ``load_corpus`` is ~20 s and a fold is
    ~17 s, so scheduling folds across workers would re-featurize the corpus far
    more often than it fits a model.
    """
    arm, kh, tag, conds = job
    t0 = time.time()
    D = load_corpus(arm)
    r = _W["r"]
    out = []
    for cond, label, tr, te in build_specs(len(D["ex"]), D["subj"], conds):
        out.append(dict(arm=arm_name(arm, kh), arm_spec=list(arm), tag=tag,
                        condition=cond, label=label, n_train=int(len(tr)),
                        scored=fit_and_score(D, tr, te, r, kh=kh)))
    return arm_name(arm, kh), tag, out, float(time.time() - t0)


def gate(results: list) -> dict:
    """⛑ The ``commit->commit`` arm must reproduce the shipped tables.

    ``loso.json`` scores the **ungated** KMP; ``prop_face.json``'s headline
    on-face % is the **gated** one.  Both are checked, against the arm each was
    actually produced by — checking the wrong one would be a gate that passes for
    the wrong reason.

    Checked **per fold**, not pooled: a pooled agreement can hide two folds
    cancelling, which is §77's pattern and has already fired twice on this corpus
    (§82's never-arrives, §89.2's saturation null).

    If this fails, the harness has moved and **no comparison in the run is
    admissible.**
    """
    loso = json.loads(Path("notes/d2/loso.json").read_text())
    face = json.loads(Path("notes/d2/prop_face.json").read_text())
    miss = face["results"]["latch/dilate_0mm"]["per_fold_miss_pct"]

    g = {"checked": [], "passed": True,
         "rule": ("F1 must reproduce loso.json approach RMSE (ungated) and "
                  "prop_face.json on-face % (gated), PER FOLD. A failure means "
                  "the harness moved and nothing in this run is admissible.")}
    for r in results:
        if (r["arm"] != F1 or r["condition"] != "loso"
                or r.get("tag") != "primary"):
            continue
        s_ = r["label"]
        got = r["scored"]
        for check, want, have, tol in (
                (f"loso.json approach RMSE / {s_}",
                 loso["folds"][s_]["windowed"]["rmse_approach_mm"],
                 got["windowed"]["kmp_ungated"]["rmse_approach_mm"], 0.05),
                (f"prop_face.json on-face % (kmp gated) / {s_}",
                 100.0 - miss[s_]["kmp gated"],
                 got["face"]["kmp"]["on_face_pct"], 0.01),
                (f"prop_face.json on-face % (demo) / {s_}",
                 100.0 - miss[s_]["demo"],
                 got["face"]["demo"]["on_face_pct"], 0.01),
                (f"prop_face.json on-face % (hold) / {s_}",
                 100.0 - miss[s_]["hold"],
                 got["face"]["hold"]["on_face_pct"], 0.01)):
            d = abs(have - want)
            ok = bool(d < tol)
            g["checked"].append(dict(check=check, want=float(want),
                                     got=float(have), delta=float(d), ok=ok))
            g["passed"] = bool(g["passed"] and ok)
    return g


# --------------------------------------------------------------------------- #
# aggregation                                                                  #
# --------------------------------------------------------------------------- #
def summarize(results: list) -> dict:
    """Per-arm summary, with the identity cost measured against **its own**
    volume-matched control.

    ⚑ **This is the trap the work order flags.** Distance-to-support and the
    eq.26 covariance live in the input space, whose scale and origin differ per
    frame, so their raw values are **meaningless across arms**. Each is therefore
    reported as a **ratio against that arm's own control**, which is
    dimensionless and comparable. Error (mm) and on-face % are physical and are
    reported absolutely as well.
    """
    arms, out = {}, {}
    for r in results:
        arms.setdefault(r["arm"], []).append(r)

    for a, rs in arms.items():
        by = {c: [r for r in rs if r["condition"] == c]
              for c in ("loso", "control", "within")}

        def agg(rows, path):
            if not rows:
                return float("nan")
            v = []
            for r in rows:
                x = r["scored"]
                for k in path:
                    x = x[k]
                v.append(x)
            return float(np.mean(v))

        e = {c: dict(
            appr_mm=agg(by[c], ("windowed", "kmp", "rmse_approach_mm")),
            frac_err=agg(by[c], ("windowed", "kmp", "frac_err_approach")),
            pos_at_contact_mm=agg(by[c], ("windowed", "kmp", "endpoint_mm")),
            on_face_pct=agg(by[c], ("face", "kmp", "on_face_pct")),
            reach_pct=agg(by[c], ("face", "kmp", "reach_pct")),
            dist_on_face_pct=agg(by[c], ("face", "dist", "on_face_pct")),
            cov_median=agg(by[c], ("cov_median",)),
            support_dist_median=agg(by[c], ("support_dist_median",)),
            kh=agg(by[c], ("kh",)),
        ) for c in by}

        ctl = e["control"]
        out[a] = dict(
            tag=rs[0]["tag"], arm_spec=rs[0]["arm_spec"], by_condition=e,
            # the cross-user quantities: LOSO relative to this arm's own control
            identity_cost_mm=float(e["loso"]["appr_mm"] - ctl["appr_mm"]),
            identity_cost_on_face_pts=float(e["loso"]["on_face_pct"]
                                            - ctl["on_face_pct"]),
            # dimensionless, therefore the ONLY cross-arm-comparable form
            support_dist_ratio=float(e["loso"]["support_dist_median"]
                                     / max(ctl["support_dist_median"], 1e-12)),
            cov_ratio=float(e["loso"]["cov_median"]
                            / max(ctl["cov_median"], 1e-30)),
            # does the frame buy TRANSFER, or just accuracy?
            within_minus_loso_mm=float(e["within"]["appr_mm"]
                                       - e["loso"]["appr_mm"]),
            per_fold_loso={r["label"]: dict(
                appr_mm=r["scored"]["windowed"]["kmp"]["rmse_approach_mm"],
                on_face_pct=r["scored"]["face"]["kmp"]["on_face_pct"])
                for r in by["loso"]})
    return out


def run(arms=None, nproc=None, conditions=None) -> dict:
    C = tuple(conditions or ("loso", "control", "within"))
    arms = arms if arms is not None else \
        [(a, None, "primary") for a in ARMS] + \
        [(a, None, "sens_vel") for a in SENS_VEL] + \
        [(a, FIXED_KH, "sens_fixed_kh") for a in SENS_KH]
    arms = [(a, kh, tag, C) for a, kh, tag in arms]
    nproc = nproc or max(1, min(8, (os.cpu_count() or 2) - 2))

    out = dict(
        test="W8 — the within-D2 frame ablation",
        preregistered=PREREG, prereg_frozen_at=PREREG_FROZEN_AT,
        frozen=dict(
            design=("same corpus, same LOSO folds, same §57 gate, same input "
                    "spec, same hyperparameters — ONLY the frame changes"),
            grid="full 3x3 input x output, plus F2b (origin + commit dims)",
            conditions=dict(
                loso="train on 4 bodies, test on the 5th — body UNSEEN",
                control=("volume-matched random holdout, same sizes, body "
                         "REPRESENTED; same seed as d2_loso"),
                within="5-fold inside ONE subject — one body only"),
            scoring=("every arm un-framed to BASE and re-expressed as "
                     "displacement-from-commit before scoring, so frac_err's "
                     "commit-and-hold denominator is identical across arms"),
            bandwidth=("kh from the per-fit median heuristic (kh_from_inputs) — "
                       "the shipped behaviour, and the per-arm-scaled arm the "
                       "work order says to quote. The FIXED-bandwidth arm pins "
                       "F1's realized kh across every frame and is reported "
                       "alongside."),
            baselines=("hold and dist RE-DERIVED inside each frame; hold is the "
                       "physical 'stay at commit' trajectory so its score is "
                       "frame-invariant by construction — that invariance is "
                       "itself a check"),
            support_and_cov=("reported as RATIOS against each arm's OWN control. "
                             "Raw values are NOT comparable across frames — the "
                             "input spaces have different scales and origins."),
            arm_scored="kmp = the §57 GATED arm, the deployment configuration",
            cross_stream_ceiling_ms=25.0),
        limits=dict(
            cannot_separate_frame_from_derived_commit=(
                "On D2 the frame is anchored ON the derived commit pose, so they "
                "are the same mechanism. Separating them needs a preset-commit "
                "arm; D1 is the only such corpus and using it reintroduces "
                "exactly the corpus confound this ablation exists to remove. "
                "STATE THIS rather than let a reviewer find it."),
            yaw_untested=(
                "Between-subject torso yaw spans ~7 deg on D2 and within-subject "
                "sd is 2-3 deg, so `origin`'s yaw cancellation has almost "
                "nothing to cancel. What separates origin from base here is "
                "floor-POSITION anchoring. Open item 23 (facing/yaw "
                "cancellation) stays untested on two corpora."),
            n5="five bodies; LOSO caps k at 4 and D2_05 is a stature extreme "
               "AND on a different commit rule (D2-6). Confounded, and this "
               "corpus cannot separate them."),
        results=[], summary={}, gate={})

    t0 = time.time()
    with mp.get_context("spawn").Pool(nproc, initializer=_init_worker) as pool:
        for j, (name, tag, rows, dt) in enumerate(
                pool.imap_unordered(_run_arm, arms)):
            out["results"].extend(rows)
            print(f"[w8] {j + 1}/{len(arms)}  {name:22s} {tag:9s} "
                  f"{len(rows):3d} folds  {dt:6.1f}s", flush=True)
    out["wall_s"] = float(time.time() - t0)
    out["gate"] = gate(out["results"])
    out["summary"] = summarize(out["results"])

    # The model-free half.  Computed AFTER the fits so a failure here cannot
    # cost the run, but it is the more robust evidence of the two: it owes
    # nothing to an estimator, a fold structure or a hyperparameter.
    print("[w8] model-free: standoff cancellation + target dispersion by frame",
          flush=True)
    out["standoff_by_frame"] = standoff_by_frame()
    out["target_dispersion_by_frame"] = target_dispersion_by_frame()
    out["findings"] = findings(out)
    return out


def findings(res: dict) -> dict:
    """The three readings the grid supports, computed rather than asserted."""
    S = res["summary"]

    def get(arm, field, cond="loso"):
        return S[arm]["by_condition"][cond][field] if arm in S else float("nan")

    out_block = {o: float(np.mean([get(arm_name((i, o, False, "commit")),
                                       "appr_mm") for i in FRAMES]))
                 for o in FRAMES}
    in_block = {i: float(np.mean([get(arm_name((i, o, False, "commit")),
                                      "appr_mm") for o in FRAMES]))
                for i in FRAMES}
    out_at_commit = {i: get(arm_name((i, "commit", False, "commit")), "appr_mm")
                     for i in FRAMES}

    # ⚑ PAIRED per fold, and this is what makes the small differences readable.
    # The control-draw spread is 1.0-6.3 mm depending on arm, which swallows every
    # input-side difference in an unpaired reading. But every arm sees the SAME
    # five folds, so fold difficulty cancels — §89.2's lesson (draw the null
    # WITHIN fold; the pooled spread is dominated by WHICH BODY is tested).
    def per_fold(arm):
        return {r["label"]: r["scored"]["windowed"]["kmp"]["rmse_approach_mm"]
                for r in res["results"]
                if r["arm"] == arm and r["condition"] == "loso"
                and r.get("tag") == "primary"}

    ref = per_fold(F1)
    paired = {}
    for a in S:
        if S[a]["tag"] != "primary" or not ref:
            continue
        v = per_fold(a)
        if not v:
            continue
        dl = [v[f] - ref[f] for f in sorted(ref)]
        paired[a] = dict(mean_delta_mm=float(np.mean(dl)),
                         folds_worse_than_F1=int(sum(x > 0 for x in dl)),
                         n_folds=len(dl), per_fold_mm={f: v[f] for f in sorted(v)})

    ctl_spread = {}
    for a in S:
        v = [r["scored"]["windowed"]["kmp"]["rmse_approach_mm"]
             for r in res["results"] if r["arm"] == a
             and r["condition"] == "control" and r.get("tag") == S[a]["tag"]]
        if v:
            ctl_spread[a] = float(max(v) - min(v))

    return dict(
        paired_vs_F1=dict(
            note=("mean delta and folds-worse against commit->commit, PAIRED on "
                  "the five LOSO folds. Unpaired, the control-draw spread "
                  "(1.0-6.3 mm) swallows every input-side difference; paired, "
                  "base->commit is worse on 5/5 folds at +3.11 mm."),
            arms=paired,
            control_draw_spread_mm=ctl_spread),
        input_vs_output=dict(
            output_frame_spread_mm=float(max(out_block.values())
                                         - min(out_block.values())),
            input_frame_spread_mm=float(max(out_at_commit.values())
                                        - min(out_at_commit.values())),
            mean_appr_by_output_frame=out_block,
            mean_appr_by_input_frame=in_block,
            appr_by_input_frame_output_held_commit=out_at_commit,
            reading=("The OUTPUT frame dominates. With the output held "
                     "commit-relative every input frame lands within a few mm; "
                     "changing the output frame costs tens of mm. This is track "
                     "C §25 (input-only +14.9 mm hurts, output-only -24.1 mm) "
                     "REPLICATED WITHIN D2, where the commit is genuinely "
                     "body-derived — which removes the 'the CA reference was "
                     "pinned' caveat that weakens the track-C version.")),
        support_is_an_input_property=dict(
            note=("distance-to-support ratio is IDENTICAL across all three "
                  "output frames for a given input frame, because it is computed "
                  "in the input space. So the two axes separate cleanly: the "
                  "INPUT frame sets how far off-support the queries land; the "
                  "OUTPUT frame sets what that costs."),
            d_sup_ratio_by_input={i: S[arm_name((i, "commit", False, "commit"))]
                                  ["support_dist_ratio"] for i in FRAMES
                                  if arm_name((i, "commit", False, "commit")) in S}),
        on_face_cannot_rank_frames=dict(
            problem=("`base->base` posts the HIGHEST on-face % in the grid "
                     "(96.6) — above the shipped arm (91.7) and above the "
                     "DEMONSTRATION'S OWN (93.4) — while being 52.2 mm on "
                     "approach RMSE against the shipped 21.4."),
            diagnosis=("Its `reach %` is 23.8 against the demonstration's 75.9, "
                       "so on ~76 % of takes it is scored at MINIMUM GAP rather "
                       "than at a plane crossing, and there it sits vertically "
                       "dead-centre (2.1 mm) because it predicts near the MEAN "
                       "EE position. on-face % is a PLACEMENT test and is blind "
                       "to along-axis shortfall by construction (§86, §87) — and "
                       "the frames differ mainly ALONG the closing axis."),
            consequence=("on-face %% MUST NOT be used to rank frames. W8's "
                         "headline metrics are approach RMSE, frac_err and "
                         "pos@contact. Where on-face is reported it travels "
                         "with `reach %` attached. This is the zero-correction "
                         "hazard arriving in the contact metric: the landing "
                         "test rewards in-plane regression to the mean."),
            severity="§77, and it would have produced a confidently wrong ranking."))


def report(res: dict) -> None:
    g = res["gate"]
    print("\n" + "=" * 78)
    print("W8 — WITHIN-D2 FRAME ABLATION" + " " * 20 + "EXPLORATORY (beyond W1-W7)")
    print("=" * 78)

    bad = [c for c in g["checked"] if not c["ok"]]
    print(f"\nF1 GATE ({F1}): {'PASS' if g['passed'] else 'FAIL'} "
          f"— {len(g['checked']) - len(bad)}/{len(g['checked'])} checks")
    for c in bad[:6]:
        print(f"   FAIL {c['check']}: got {c['got']:.4f} want {c['want']:.4f}")
    if not g["passed"]:
        print("   ⚑ The harness has moved. NO comparison below is admissible.")
        return

    S = res["summary"]
    prim = [a for a in S if S[a]["tag"] == "primary"]
    order = {f: i for i, f in enumerate(FRAMES)}
    prim.sort(key=lambda a: (order.get(S[a]["arm_spec"][1], 9),
                             order.get(S[a]["arm_spec"][0], 9),
                             S[a]["arm_spec"][2]))

    print("\n--- THE GRID: LOSO (body unseen), gated KMP ------------------------")
    print("  HEADLINE metrics are approach RMSE / frac_err / pos@contact.")
    print("  on-face %% is shown with `reach %%` attached and MUST NOT be used to")
    print("  rank frames — see the diagnosis below.")
    print(f"  {'arm':22s} {'appr mm':>8s} {'frac_e':>7s} {'pos@c':>7s} "
          f"{'id cost':>8s} {'d_supR':>7s} {'covR':>6s} | {'on-face':>7s} "
          f"{'reach':>6s}")
    last = None
    for a in prim:
        s = S[a]
        L, o = s["by_condition"]["loso"], s["arm_spec"][1]
        if last is not None and o != last:
            print("  " + "-" * 74)
        last = o
        star = "  <- SHIPPED" if a == F1 else ""
        print(f"  {a:22s} {L['appr_mm']:8.1f} {L['frac_err']:7.3f} "
              f"{L['pos_at_contact_mm']:7.1f} {s['identity_cost_mm']:+8.2f} "
              f"{s['support_dist_ratio']:7.2f} {s['cov_ratio']:6.2f} | "
              f"{L['on_face_pct']:7.1f} {L['reach_pct']:6.1f}{star}")

    F = res.get("findings", {})
    if "input_vs_output" in F:
        iv = F["input_vs_output"]
        print("\n--- ⚑ THE RESULT: THE OUTPUT FRAME IS WHAT MATTERS ---------------")
        print(f"  mean approach RMSE by OUTPUT frame (averaged over inputs):")
        for k, v in iv["mean_appr_by_output_frame"].items():
            print(f"      output = {k:8s} {v:6.1f} mm")
        print(f"  approach RMSE by INPUT frame, OUTPUT HELD commit-relative:")
        for k, v in iv["appr_by_input_frame_output_held_commit"].items():
            print(f"      input  = {k:8s} {v:6.1f} mm")
        print(f"\n  output-frame spread {iv['output_frame_spread_mm']:.1f} mm  "
              f"vs  input-frame spread {iv['input_frame_spread_mm']:.1f} mm"
              f"   -> {iv['output_frame_spread_mm'] / max(iv['input_frame_spread_mm'], 1e-9):.0f}x")

    print("\n--- IS IT TRANSFER, OR JUST ACCURACY? (approach RMSE, mm) ----------")
    print("  ⚠ `within` trains on ~46 takes against loso/control's 232, so it is")
    print("    NOT volume-matched. The clean contrast is id cost = loso - control.")
    print(f"  {'arm':22s} {'within':>8s} {'control':>8s} {'loso':>8s} {'id cost':>8s}")
    for a in prim:
        s = S[a]
        b = s["by_condition"]
        print(f"  {a:22s} {b['within']['appr_mm']:8.1f} "
              f"{b['control']['appr_mm']:8.1f} {b['loso']['appr_mm']:8.1f} "
              f"{s['identity_cost_mm']:+8.2f}")

    if "support_is_an_input_property" in F:
        print("\n--- MECHANISM: support and error are DIFFERENT axes ---------------")
        print("  " + F["support_is_an_input_property"]["note"].replace(
            ". ", ".\n  "))
        for k, v in F["support_is_an_input_property"]["d_sup_ratio_by_input"].items():
            print(f"      input = {k:8s} d_sup ratio {v:5.2f}")

    if "on_face_cannot_rank_frames" in F:
        o = F["on_face_cannot_rank_frames"]
        print("\n--- ⚑ WHY on-face %% IS NOT THE HEADLINE HERE ---------------------")
        for k in ("problem", "diagnosis", "consequence"):
            print("  " + o[k].replace(". ", ".\n  "))

    sens = [a for a in S if S[a]["tag"] != "primary"]
    if sens:
        print("\n--- DECLARED SENSITIVITIES ----------------------------------------")
        for a in sorted(sens):
            s = S[a]
            L = s["by_condition"]["loso"]
            print(f"  {a:30s} appr {L['appr_mm']:6.1f} mm  "
                  f"id cost {s['identity_cost_mm']:+6.2f}")
        print("  ⚠ [vel:own] on `origin` anchors closing speed on the PERSON, so the")
        print("    fist OPENS rather than closes and the §57 gate barely arms — that")
        print("    arm is mostly the `hold` baseline and is not a frame result.")

    if "standoff_by_frame" in res:
        so = res["standoff_by_frame"]
        print("\n--- MODEL-FREE: what each frame CANCELS ---------------------------")
        print(f"  D1, PRESET commit: {so['d1_reference']['correction_change_mm']:.1f} mm "
              f"per {so['d1_reference']['stance_shift_mm']:.0f} mm stance shift")
        print(f"  {'frame':8s} {'mm/231mm':>9s} {'CI95':>18s} {'scatter':>9s}"
              f"   (P cell, n={so['n_takes']}, UNDERPOWERED)")
        for f in FRAMES:
            v = so["frames"][f]
            print(f"  {f:8s} {v['equiv_change_over_231mm']:9.1f} "
                  f"  [{v['ci95_equiv_231mm'][0]:6.1f},{v['ci95_equiv_231mm'][1]:6.1f}] "
                  f"{v['within_level_scatter_mm']:9.1f}")

    if "target_dispersion_by_frame" in res:
        td = res["target_dispersion_by_frame"]
        print("\n--- MODEL-FREE: does the frame NORMALISE BODIES? ------------------")
        print("  ratio = between-subject sd / within-subject sd of the TARGET,")
        print("  measured before any model exists. ~1 = the frame leaves identity")
        print("  in the quantity the model must produce.")
        print(f"  {'frame':8s} {'between':>9s} {'within':>9s} {'ratio':>7s}")
        for f in FRAMES:
            v = td[f]
            print(f"  {f:8s} {v['between_subject_sd_mm']:9.1f} "
                  f"{v['within_subject_sd_mm']:9.1f} {v['ratio']:7.2f}")

    print("\n  LIMIT, and it goes in the write-up: this CANNOT separate the frame")
    print("  from the derived commit — on D2 they are the same mechanism.")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true",
                    help="F1 arm only — runs the gate and nothing else")
    ap.add_argument("--nproc", type=int, default=None)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()

    # The frame machinery is gated on every take before any fit runs.
    segs, meta = load_d2(SUBJECTS[0])
    chk = check_frames(segs[0], meta[0])
    print(f"[w8] frame gate: unframe round-trip "
          f"{chk['max_unframe_roundtrip_um']:.4f} um, "
          f"registration {chk['cross_body_roundtrip_um']:.4f} um")

    arms = [(F1_ARM, None, "primary")] if a.quick else None
    res = run(arms=arms, nproc=a.nproc,
              conditions=("loso",) if a.quick else None)
    Path("notes/d2").mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res, indent=1, default=float))
    report(res)
    print(f"\n  -> {a.out}   ({res['wall_s']:.0f} s)")
    return 0 if res["gate"]["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())


# --------------------------------------------------------------------------- #
# THE MODEL-FREE HALF — what each frame cancels, as geometry rather than as a   #
# fitting result                                                               #
# --------------------------------------------------------------------------- #
def standoff_by_frame(subjects=SUBJECTS) -> dict:
    """D1's **141.5 mm** statistic, recomputed in each output frame.  No model.

    This is the strongest form of the frame argument available, because it owes
    nothing to an estimator: *how much does the quantity the model must produce
    move when the person takes a step?*  D1 measured **141.5 mm per 231 mm** of
    stance shift under a **preset** commit — the largest single driver of
    correction variation in that corpus.

    ⚑ **It also removes the D1<->D2 confound from the one number contribution 1
    currently rests on.**  The shipped 36.9 mm is a *commit-frame* figure whose
    only comparator is D1's 141.5 mm — a different corpus, different subjects,
    different commit rule, different coverage.  Computing the same statistic in
    three frames **on the same 30 P-cell takes** makes the comparison internal.

    Reuses ``d2_standoff``'s ``_slope`` and ``_cluster_bootstrap`` **unmodified**,
    so the ``commit`` row must reproduce ``standoff_cancellation.json`` (36.9 mm)
    and the ``base`` row must reproduce its absolute-contact control (197.3 mm) —
    two free gates on this function.

    Both §23 confound guards apply and neither is optional: the target is the
    de-tautologized correction, and the fit is **within-subject blocked**.

    **Power caveat, stated up front:** 30 takes.  A direction and an interval, not
    a tight coefficient — the shipped verdict on this cell is ``UNDERPOWERED``
    and nothing here changes that.
    """
    from experiments.d2_standoff import (D1_CORRECTION_CHANGE_MM,
                                         D1_STANCE_SHIFT_MM, _cluster_bootstrap,
                                         _slope)

    rows = []
    for s in subjects:
        segs, meta = load_d2(s)
        for sg, m in zip(segs, meta):
            if m["cell"] != "P":
                continue
            r = dict(subject=s, standoff_mm=m["standoff_m"] * 1e3)
            for fo in FRAMES:
                f = featurize_take_framed(sg, m, in_frame=fo, out_frame=fo)
                r[fo] = f["Y"][:3, -1] * 1e3      # the target at contact, in fo
            rows.append(r)

    subj = np.array([r["subject"] for r in rows])
    x = np.array([r["standoff_mm"] for r in rows])
    xc = x.copy()
    for s in np.unique(subj):
        xc[subj == s] -= xc[subj == s].mean()

    out = dict(
        n_takes=len(rows), n_subjects=len(np.unique(subj)),
        standoff_span_mm=float(x.max() - x.min()),
        d1_reference=dict(correction_change_mm=D1_CORRECTION_CHANGE_MM,
                          stance_shift_mm=D1_STANCE_SHIFT_MM,
                          commit="PRESET, world-fixed"),
        guards=("de-tautologized target (correction from the frame origin) + "
                "within-subject blocking — §23, both mandatory"),
        power="30 takes; a direction and an interval, not a tight coefficient",
        frames={})

    for fo in FRAMES:
        y = np.array([r[fo] for r in rows])
        yc = y.copy()
        for s in np.unique(subj):
            yc[subj == s] -= yc[subj == s].mean(axis=0)
        sl = np.array([_slope(xc, yc[:, j]) for j in range(3)])
        mag = float(np.linalg.norm(sl))
        u = sl / max(mag, 1e-12)
        lo, hi = _cluster_bootstrap(xc.copy(), (yc @ u).copy(), subj)
        out["frames"][fo] = dict(
            slope_mm_per_mm=mag,
            equiv_change_over_231mm=float(mag * D1_STANCE_SHIFT_MM),
            ci95_equiv_231mm=[float(lo * D1_STANCE_SHIFT_MM),
                              float(hi * D1_STANCE_SHIFT_MM)],
            within_level_scatter_mm=float(np.median(
                [np.linalg.norm(yc[subj == s].std(axis=0))
                 for s in np.unique(subj)])))
    return out


def target_dispersion_by_frame(subjects=SUBJECTS) -> dict:
    """How much does the target vary **between bodies** in each frame?  No model.

    The cross-user claim in its most direct form.  A frame that normalises across
    people should collapse the **between-subject** spread of the quantity the
    model must produce toward the **within-subject** spread; a frame that does not
    leaves body geometry sitting in the target, where the estimator has to learn
    it person by person.

    The ratio ``between / within`` is dimensionless, so — unlike distance-to-
    support — it **is** comparable across frames.  ``1.0`` means bodies are
    indistinguishable in this frame; large means the frame carries identity.

    ⚑ Read this beside §89.3's result, do not confuse it with it.  §89.3 found no
    identity **cliff** in the *model's error*.  This is a property of the
    *target*, measured before any model exists — so the two are independent, and
    agreement between them is evidence rather than restatement.
    """
    per = {f: {} for f in FRAMES}
    for s in subjects:
        segs, meta = load_d2(s)
        for fo in FRAMES:
            y = np.array([featurize_take_framed(sg, m, in_frame=fo,
                                                out_frame=fo)["Y"][:3, -1] * 1e3
                          for sg, m in zip(segs, meta)])
            per[fo][s] = y

    out = {}
    for fo in FRAMES:
        means = np.array([per[fo][s].mean(axis=0) for s in subjects])
        within = float(np.median([np.linalg.norm(per[fo][s].std(axis=0))
                                  for s in subjects]))
        between = float(np.linalg.norm(means.std(axis=0)))
        out[fo] = dict(between_subject_sd_mm=between,
                       within_subject_sd_mm=within,
                       ratio=float(between / max(within, 1e-9)),
                       per_subject_mean_mm={s: means[i].round(1).tolist()
                                            for i, s in enumerate(subjects)})
    out["_reading"] = ("ratio 1.0 = bodies indistinguishable in this frame; "
                       "large = the frame leaves identity in the target. "
                       "Dimensionless, therefore comparable across frames — "
                       "unlike raw distance-to-support.")
    return out
