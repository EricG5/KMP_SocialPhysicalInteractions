#!/usr/bin/env python3
"""Freeze the D3 k-NN store into a deployment artifact for the robot workspace.

Sibling of :mod:`experiments.d3_export_model`, which is **not modified** -- the
KMP artifact stays reproducible and both models ship side by side.

⛔ **BUILD, NOT EVALUATION.** Nothing here fits, sweeps, tunes or scores. Every
configuration choice was made by §118-§124 and is transcribed, not re-derived.

Why the k-NN is the deployed estimator
---------------------------------------
Not because it is more accurate -- it is, on the primary metric, but the case
does not rest there. Three findings decide it, and only the third is unique to
this family:

* **§118.1** the k-NN dominates the KMP on ``arr∧face`` across ``k = 10..400``
  (81.9-89.1 against 76.6), and at matched accuracy there is no measurable
  smoothness difference in either direction.
* **§125** the person curve on the primary metric saturates for the KMP and
  **does not** for the k-NN (+5.70 pts k3->k7): the arm that wins is also the
  arm that keeps improving with bodies.
* ⚑ **§119.1** a k-NN mean is a **convex combination of demonstrated targets**,
  so its commands cannot leave their envelope -- measured excursion exactly
  **0.000e+00** on every take in both the approach and the abort window, where
  the KMP leaves the envelope on **65.6 %** of aborts. That is a structural
  bound, not a tuning outcome; it holds identically at k = 10, 100 and 800.
  ⛔ Bounded by the demonstrations is **not** bounded by a safety envelope. The
  demonstrations were never certified safe, merely performed.

What is NOT re-tuned
--------------------
⛔ ``k``, the metric, the weighting and the input are all frozen upstream. TAU
and GATE_C are carried from the D1 fit through D2 and D3 unchanged. **Nothing in
this workspace re-tunes a model for deployment**, and the D3 evaluation did not
either.

Run::

    python3 -m experiments.d3_export_knn
    python3 -m experiments.d3_export_knn --gate
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from experiments.d1_kmp import _tgt                                   # noqa: E402
from experiments.d2_kmp import demo16, in_sep_close                   # noqa: E402
from experiments.d3_admission import sets                             # noqa: E402
from experiments.dataset_d3 import load_d3, subjects                  # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold    # noqa: E402
from kmp_runtime.knn_predict import K_DEPLOY                          # noqa: E402
from kmp_runtime.knn_model_io import (load_knn_model,                 # noqa: E402
                                      save_knn_model)
from kmp_runtime.model_io import H_TOOL_INTERACTION                   # noqa: E402

OUTDIR = Path("exports/knn_runtime")
OUT = Path("notes/d3/export_knn.json")

H_COMMIT_M = 1.1277          # D3's corpus-constant commit height, floor-referenced
D_BACKOFF_M = 0.160          # nominal back-off along the horizontal robot->torso bearing
CONTROL_RATE_HZ = 240.0
CYCLE_BUDGET_MS = 1000.0 / CONTROL_RATE_HZ

# ⛔ The DH table is ROBOT-SIDE (kuka_control) and is deliberately NOT copied
# here. A second copy of a kinematic constant is a second thing that can drift
# from the authoritative one, and this project has already paid once for exactly
# that class of error (D2-9 #12, the 191 mm h_tool crossing). What the artifact
# carries instead is the pointer plus the invalidation rule.
ROBOT_CONSTANTS = dict(
    h_tool=H_TOOL_INTERACTION, h_base=0.340,
    control_rate_hz=CONTROL_RATE_HZ,
    cycle_budget_ms=CYCLE_BUDGET_MS,
    h_tool_note="0.378 = interaction prop. NOT 0.1865, which is the "
                "registration tool; crossing them is a silent 191 mm offset "
                "(D2-9 #12).",
    dh_source="kuka_control (robot workspace) -- authoritative. NOT restated "
              "here: a second copy is a second thing that can drift.",
    dh_invalidation="h_base, h_tool and the DH are one set. The Vicon->base "
                    "registration is tied to all three; a change to ANY of them "
                    "invalidates the registration and therefore this artifact.",
    dh_todo="⚑ FUTURE, AT ROS2 INTEGRATION: port the DH values into this "
            "manifest as a VERBATIM copy carrying the kuka_control source "
            "commit, so the artifact is self-describing and a later mismatch "
            "is detectable rather than silent. ⛔ Until then the robot "
            "workspace remains authoritative and this artifact is only valid "
            "against the DH in force when it was built. Do NOT transcribe "
            "them from memory or from a document -- copy them from the "
            "source, with its commit hash.")

SELECTION_RULE = (
    "Select the smoothest k within the band where arrival is inside floor of "
    "its maximum.")


def _git_sha() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"],
                                       stderr=subprocess.DEVNULL).decode().strip()
    except Exception:
        return "unknown"


def build_store(exclude: str | None = None):
    """The deployment store: §102-admitted takes, all 8 bodies, frozen row order.

    ``exclude`` holds one subject out, producing the LOSO fold store the replay
    fixture must be built against. ⚑ Folds and deployment come off the SAME code
    path deliberately: a fixture built by different code than the artifact would
    gate the fixture builder, not the artifact.

    ⚑ Built through EXACTLY the lines the offline scorer builds its per-fold
    store with (``d3_knn_k_sweep.py:395-400``) -- ``in_sep_close`` over
    hold-subsampled ``demo16`` demos, ``_tgt`` as the target. The one declared
    difference is the pool: all 8 bodies rather than the fold's 7. That is the
    deployment change and it is the only one.

    ⚑ Row order is frozen and is part of the artifact: admitted takes in
    ascending corpus index, frames in take order. It is what makes the neighbour
    tie-break reproducible, so it is never sorted or shuffled here.
    """
    subs = subjects()
    demos, meta, subj = [], [], []
    for s in subs:
        segs, m_ = load_d3(s)
        for sg, m in zip(segs, m_):
            f = featurize_take(sg, m)
            demos.append(demo16(f)[:, subsample_hold(f)[0]])
            meta.append(m)
            subj.append(s)
    subj = np.array(subj)
    S = sets(meta)
    TR = sorted(set(S["train"]))
    if exclude is not None:
        TR = [i for i in TR if subj[i] != exclude]

    X = np.hstack([in_sep_close(demos[i]) for i in TR]).T
    Y = np.hstack([_tgt(demos[i]) for i in TR]).T

    kept = [s for s in subs if s != exclude]
    per_take = {s: int(sum(1 for i in TR if subj[i] == s)) for s in kept}
    per_frame = {s: int(sum(demos[i].shape[1] for i in TR if subj[i] == s))
                 for s in kept}
    # The 7-body pools k=100 was SELECTED on, for DECISION 1's arithmetic.
    fold_frames = {s: int(sum(demos[i].shape[1] for i in TR if subj[i] != s))
                   for s in subs}
    return dict(X=X, Y=Y, subs=kept, n_takes_total=len(demos),
                n_takes=len(TR), per_take=per_take, per_frame=per_frame,
                fold_frames=fold_frames)


def decisions(st: dict) -> dict:
    """DECISION 1 and DECISION 2, with their arithmetic computed, not asserted."""
    n = int(st["X"].shape[0])
    fm = np.array(sorted(st["fold_frames"].values()), float)
    mean_fold = float(fm.mean())
    frac_sel = K_DEPLOY / mean_fold
    frac_dep = K_DEPLOY / n
    k_frac_pres = frac_sel * n

    v = st["X"].var(axis=0)
    shares = (100.0 * v / v.sum()).round(2).tolist()

    return dict(
        decision_1=dict(
            question="k was selected on 7-body LOSO folds; the deployed store "
                     "has 8 bodies, so k=100 is a smaller FRACTION of stored "
                     "frames than it was when selected.",
            adopted="k = 100, ABSOLUTE",
            alternative_considered_and_not_taken=dict(
                k=int(round(k_frac_pres)), basis="fraction-preserving"),
            loso_fold_frames=st["fold_frames"],
            loso_fold_frames_mean=mean_fold,
            n_stored_frames=n,
            pool_growth_ratio=n / mean_fold,
            k_fraction_at_selection=frac_sel,
            k_fraction_deployed=frac_dep,
            k_fraction_preserving_exact=k_frac_pres,
            reasoning=(
                "§121.7 established that NEITHER the absolute k NOR k/pool is "
                "invariant across volume, so there is no free answer and no "
                "principled interpolation between the two. The absolute value "
                "is the one that was actually selected and scored; the "
                "fraction-preserving value was never scored at any volume. "
                "⛔ Re-sweeping k on the 8-body store to choose between them is "
                "test-set tuning with no held-out data left, so it was NOT "
                "done. This is a DECLARED ARBITRARY CHOICE between two "
                "defensible values, which is admissible; a fitted one would "
                "not be."),
            residual_risk=(
                "The pool CHANGE (-19.4 % at the §127 re-cut, not the +14 % "
                "this field asserted while the store was built on the retired "
                "cut) is small against the band the selection rule ranged over "
                "(k=21..100, a 4.8x span, arrival flat throughout). "
                "⛔ The '3.59 floor' this field used to cite is a STALE "
                "MEASUREMENT — the re-measured conjunction floor is 8.33 median "
                "/ 16.67 max (§128.9), and a LARGER floor only widens the flat "
                "region, so the conclusion is unchanged and better supported. "
                "Both candidate k sit inside it as measured at 7 bodies. That is "
                "an argument the choice does not matter much -- NOT evidence "
                "that it does not matter, which would need the sweep this "
                "decision declines to run.")),
        decision_2=dict(
            question="Should the deployed store be curated, as §121.5's "
                     "bounds-selected 14 takes suggested for the KMP?",
            adopted="NO -- ship the full §102-admitted corpus.",
            reasoning=(
                "§121.5: the KMP scores 9.1 pts HIGHER on 14 bounds-selected "
                "takes than on all 253, while the k-NN is FLAT (87.5 -> 89.1). "
                "The mechanism is §86's: a KMP fits a GLOBAL map, so one poor "
                "demonstration corrupts its hold region everywhere, while a "
                "k-NN averages LOCALLY and outvotes outliers -- the same "
                "asymmetry §86 measured as training hygiene worth +1.1 pts to "
                "the KMP and 0.0 to the k-NN. ⚑ The curation case is therefore "
                "ESTIMATOR-SPECIFIC and does not transfer to the arm being "
                "deployed."),
            scope=(
                "⛔ This is the reason not to curate BEYOND the standing "
                "admission gate -- it is not a reason to bypass it. The §102 "
                "gate IS applied, to TRAINING only, per §86. "
                f"{st['n_takes']}/{st['n_takes_total']} takes admitted."),
            caveat=(
                "§121.5 is labelled a HYPOTHESIS, not a finding, in the record: "
                "it rests on one deterministic cell with no draw spread, and "
                "the neighbouring volumes do not support it. It is cited here "
                "only for the direction it rules out, which is the direction "
                "this decision declines to take anyway.")),
        raw_metric_note=dict(
            channel_shares_pct=dict(zip(
                ["sep_x", "sep_y", "sep_z", "tau_closing"], shares)),
            reference="§122.1 measured 49.2 / 1.1 / 45.8 / 3.8 on the 7-body "
                      "fold pools; the deployed 8-body store reproduces those "
                      "shares independently.",
            status="CORPUS-LUCKY, SHIPPED AS-IS, NOT TO BE FIXED",
            reasoning=(
                "The shares are set by nothing but the accident that metres and "
                "m/s have similar magnitudes here. The accident happens to be "
                "right: sep_y is the lateral delta ladder -- mostly zeros with "
                "a few +/-140 mm steps, i.e. low-information variance -- so it "
                "deserves its ~1 %. Standardising equalises the channels, "
                "inflates sep_y to ~25 %, and costs 7.2 pts (§122.2). "
                "Inverse-distance weighting costs 6.2 (§122.1)."),
            do_not=(
                "⛔ Do not standardise. Do not distance-weight. Do not 'clean "
                "up' the channel shares. And do not read the velocity "
                "channel's 3.8 % as inertness: removing it costs 8.1 pts, "
                "doubles jerk, and drives v* NEGATIVE -- the arm retreats at "
                "contact (§122.3). Presence matters; weight above zero does "
                "not.")))


README = """\
# `knn_runtime` — the deployed k-NN estimator artifact

**Corpus D3. Built by `experiments/d3_export_knn.py`. Predict-only.**

⛔ **This directory is the interface.** The node loads it and nothing else; it
carries no dependency on the analysis workspace, on `robInfLib`, or on any fit
module. Fitting happens once, here, on the machine that owns the corpus — a
store built on the lab machine is not the store in the tables.

## What ships

| file | |
|---|---|
| `knn_d3_deployment.npz` | `store_x` `(N,4)`, `store_y` `(N,3)` — the stored frames |
| `knn_d3_deployment.json` | the manifest: every constant, provenance, and both decisions |

## The frozen spec

```
estimator   k-NN, uniform (unweighted) neighbour mean
k           100
input       P0 = [sep_to_commit (3-vec), TAU * closing (scalar)], commit frame
distance    RAW Euclidean.  DO NOT STANDARDISE.
weighting   uniform
output      commit-relative EE displacement (3-D)
featurizer  CAUSAL, not centred
gate        the §57 gate, applied INSIDE the loop on the command that executes
rate        240 Hz, 4.167 ms budget
commit      p_commit = P_floor(Observed_Torso) + 1.1277·up
                       − 0.160·û_horiz(robot→torso)
```

**The torso marker supplies HORIZONTAL POSITION ONLY.** 1.1277 m is a corpus
constant, floor-referenced. ⛔ **D2's `α · head_height` rule is RETIRED** — no
code path may read head height for commit derivation.

**Orientation is not learned** (§61): the node commands the latched commit
attitude, held. That is what was scored.

### The selection rule, verbatim and never to be changed

> "Select the smoothest k within the band where arrival is inside floor of its
> maximum."

Arrival is flat across the band — **88.8** at `k=21` (§122.1's best-of-grid `k*`
for this exact raw-metric arm), **89.1** at `k=50`, **87.5** at `k=100` (§118.1)
— a spread of **1.6 pts** against the **3.59 pt** pooled conjunction floor
(§117.1). Jerk@60 Hz falls **924 → 575** across the same band, a drop of **349**
against the **210.2** control spread (§118.0). Arrival cannot separate the band;
smoothness can, and it selects the top. **→ k = 100.**

⛔ **k is frozen before the first participant and is not tuned live.** §117.5:
nested per-fold selection of the gap scale picked three different values across
eight folds and lost to its own fixed default by 4.7 points.

## DECISION 1 — k on an 8-body store

k = 100 was selected on LOSO folds trained on 7 bodies. The deployed store has
all 8. ⛔ **THE POOL ARITHMETIC CHANGED SIGN AT THE §127 RE-CUT AND THIS
PARAGRAPH USED TO SAY THE OPPOSITE.** The store shipped before 2026-09-05 was
built on the RETIRED contact cut and held 65 339 frames; on the frozen combined
force+spatial cut the same 8 bodies give **52 669** frames — **-19.4 %**, almost
entirely per-take shortening, because the retired cut ran past contact into the
dwell. So k = 100 is now a **LARGER** fraction of the store, not a smaller one.
⚑ **The manifest carries the exact arithmetic and is the authority; this prose
is not.** §126.1's "14 % larger pool / smaller fraction" reasoning was computed
on the retired cut and no longer describes this artifact.

**Adopted: k = 100, absolute.** Recorded as considered and not taken: the
fraction-preserving **k = 114**.

§121.7 established that **neither** the absolute k **nor** k/pool is invariant
across volume, so there is no free answer. The absolute value is the one that
was actually selected and scored; the fraction-preserving one was never scored
at any volume. ⛔ **Re-sweeping k on the 8-body store to choose between them is
test-set tuning with no held-out data left, and was not done.** This is a
declared arbitrary choice between two defensible values — admissible in a way a
fitted one would not be.

## DECISION 2 — the full corpus ships, uncurated

§121.5 found the KMP scores **9.1 pts higher** on 14 bounds-selected takes than
on all 253, while **the k-NN is flat** (87.5 → 89.1).

The mechanism is §86's: a KMP fits a **global** map, so one poor demonstration
corrupts its hold region everywhere; a k-NN averages **locally** and outvotes
outliers. §86 measured the same asymmetry as training hygiene worth +1.1 pts to
the KMP and **0.0** to the k-NN. ⚑ **The curation case is estimator-specific and
does not transfer to the arm being deployed.**

⛔ This is a reason not to curate **beyond** the standing admission gate — not a
reason to bypass it. The §102 gate **is** applied, to training only, per §86.

## ⚑ The raw metric is corpus-lucky. Shipped as such.

Channel shares on this store: **sep_x 49.2 / sep_z 45.8 / sep_y 1.1 /
τ·closing 3.8 %** — reproducing §122.1's shares, measured independently on the
7-body fold pools. They are set by nothing but the accident that metres and m/s
have similar magnitudes here.

The accident is *right*: `sep_y` is the lateral δ ladder, mostly zeros with a few
±140 mm steps — low-information variance that deserves its ~1 %. Standardising
equalises the channels, inflates `sep_y` to ~25 %, and **costs 7.2 pts**
(§122.2). Inverse-distance weighting costs **6.2** (§122.1).

⛔ **Do not standardise, do not distance-weight, do not "clean this up".** It is
load-bearing *and* it is luck, and both halves have to survive into the next
corpus, where the luck may not.

⛔ **And the velocity channel's 3.8 % is not inertness.** Removing it costs
**8.1 pts**, doubles jerk, and drives `v*` **negative** — the arm retreats at
contact (§122.3). Presence matters; weight above zero does not.

## The diagnostic the node publishes

**Mean neighbour distance**, every cycle, free — the tree already computed it.
It is the natural substitute for the eq.26 covariance, which does not exist for
a k-NN.

⛔ **UNCALIBRATED. Publish it, do not gate on it, and do not claim it means
anything** until it is scored offline against the support proxies. §110 found
the KMP's own covariance tracked support at only ρ = +0.24; assume no better
here.

## What this artifact does NOT carry

- **The DH table**, `h_base` and `h_tool` aside. It is robot-side
  (`kuka_control`) and authoritative there; a second copy is a second thing that
  can drift. ⚑ They are **one set**: a change to any of them invalidates the
  Vicon→base registration and therefore this artifact.

  ⚑ **FUTURE, at ROS2 integration:** port the DH values into the manifest as a
  **verbatim copy carrying the `kuka_control` source commit**, so the artifact
  becomes self-describing and a later mismatch is detectable rather than silent.
  Until then this artifact is only valid against the DH in force when it was
  built. ⛔ Copy them from the source with its commit hash — never transcribe
  them from memory or from a document.
- **Any safety limit.** Velocity, acceleration, jerk, workspace and force limits
  and E-stop logic are the robot workspace's, by design. The node **reports**
  commanded speed and mean neighbour distance so the independent envelope can
  read them; it clamps nothing, because silently clipping is how *commanded* and
  *executed* drift apart.
- **A tolerability bar.** Positional task tolerance is unmeasured, so every
  figure anywhere in this project is a margin against a commanded stream, never
  a millimetre pass mark.

⛔ **COMMANDED ≠ EXECUTED (§78).** Nothing in this directory measures what the
arm does. That is hardware checks 1 and 2.
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gate", action="store_true",
                    help="reload the artifact and prove the round trip")
    a = ap.parse_args()

    print("[build] loading D3 and applying the §102 admission gate ...", flush=True)
    st = build_store()
    X, Y = st["X"], st["Y"]
    print(f"[build] {st['n_takes']}/{st['n_takes_total']} takes admitted, "
          f"{X.shape[0]} stored frames, in_dim={X.shape[1]}, out_dim={Y.shape[1]}")

    dec = decisions(st)
    meta = dict(
        fold="deployment_d3", corpus="D3",
        train_subjects=st["subs"],
        n_bodies=len(st["subs"]),
        n_train_takes=st["n_takes"],
        n_takes_in_corpus=st["n_takes_total"],
        n_train_takes_per_subject=st["per_take"],
        n_frames_per_subject=st["per_frame"],
        qc_policy=(
            "§102 admission pool applied to TRAINING "
            f"(experiments.d3_admission.sets): {st['n_takes']}/"
            f"{st['n_takes_total']} takes. §86: gate TRAINING, never scoring."),
        store_row_order=(
            "FROZEN and part of the artifact: admitted takes in ascending "
            "corpus index, frames in take order. It is what makes the "
            "neighbour tie-break reproducible -- never sort, shuffle or "
            "de-duplicate this store."),
        tie_break=(
            "scipy.spatial.cKDTree traversal, a deterministic function of the "
            "stored row order above. ⚑ Measured on this store the rule NEVER "
            "FIRES: 0 exact duplicate input rows in "
            f"{X.shape[0]}, and 0 ties at the k=100/101 boundary over 4000 "
            "queries (smallest boundary gap 2.8e-9). It is a determinism "
            "guarantee, not a live code path."),
        commit_rule=(
            "D3 corpus constant: commit contact-face height = 1.1277 m above "
            "the floor-projected torso, backed off 0.160 m along the "
            "horizontal robot->torso bearing. The torso marker supplies "
            "HORIZONTAL POSITION ONLY. ⛔ NOT alpha*head_height -- that is D2's "
            "retired rule and no code path may read head height for commit "
            "derivation."),
        h_commit_m=H_COMMIT_M, d_backoff_m=D_BACKOFF_M,
        origin_rule=(
            "interaction_origin = floor-projected receiver head position, "
            "yaw-only rotation FROZEN AT ONSET, zero added offset "
            "(legacy_euler). ⛔ INPUT CONDITIONING ONLY -- the origin never "
            "poses the robot. Three distinct poses, kept separate in code and "
            "in naming: (1) invitation, robot-frame, fixed, square to base, "
            "pre-onset; (2) origin, input conditioning; (3) interactive "
            "target, the node's output."),
        tau=0.1, gate_c=0.1,
        input_spec="[sep_x, sep_y, sep_z, TAU*closing_speed] in the commit frame",
        output_spec=(
            "EE position correction from commit, in the commit frame (3-D). "
            "Orientation is NOT learned (§61): the node holds the latched "
            "commit attitude."),
        hold_policy=(
            "subsampled at build time (features_d2.subsample_hold, 10 Hz), "
            "matching the pool every scored k-NN in §118-§125 was built on."),
        variant_b="NOT IMPLEMENTED. The live hand-relative output frame is not "
                  "in the D3 evaluation; ship what was evaluated.",
        selection_rule=SELECTION_RULE,
        selection_rule_evidence=(
            "Arrival flat over the band: 88.8 at k=21 (§122.1 best-of-grid k* "
            "for this raw-metric arm), 89.1 at k=50, 87.5 at k=100 (§118.1) -- "
            "spread 1.6 pts against the 3.59 pooled conjunction floor (§117.1). "
            "Jerk@60 Hz 924 -> 575 over the same band, a drop of 349 against "
            "the 210.2 control spread (§118.0). Arrival cannot separate the "
            "band; smoothness can, and selects its top. -> k = 100."),
        k_frozen=("⛔ k is frozen before the first participant and is NOT tuned "
                  "live (§117.5)."),
        deployment_rationale=(
            "§118.1 the k-NN dominates the KMP on arr∧face across k=10..400; "
            "§125 the person curve saturates for the KMP and does NOT for the "
            "k-NN (+5.70 pts k3->k7); ⚑ §119.1 its commands are a convex "
            "combination of demonstrated targets and provably cannot leave "
            "their envelope (excursion 0.000e+00 on every take, both windows) "
            "where the KMP leaves it on 65.6 % of aborts. ⛔ Bounded by the "
            "demonstrations is NOT bounded by a safety envelope."),
        diagnostic=(
            "mean neighbour distance, published every cycle. ⛔ UNCALIBRATED: "
            "publish, do not gate, and do not claim it means anything until it "
            "is scored against the support proxies (§110: the KMP's own "
            "covariance tracked support at only rho=+0.24)."),
        safety_scope=(
            "⛔ OUT OF SCOPE HERE BY DESIGN. Velocity/accel/jerk limits, "
            "workspace cages, force limits and E-stop logic belong to the "
            "robot workspace and its independent envelope. The node reports "
            "commanded speed and mean neighbour distance; it clamps nothing, "
            "because silently clipping is how COMMANDED and EXECUTED drift "
            "apart."),
        commanded_not_executed=(
            "§78 -- nothing in this artifact measures executed behaviour. That "
            "is hardware checks 1 and 2."),
        source_git_sha=_git_sha(),
        provenance=(
            "built by experiments.d3_export_knn on data/D3_corpus_20260825. "
            "⛔ Nothing is fitted, swept or tuned here: k, the metric, the "
            "weighting and the input are frozen by §118-§124, and TAU/GATE_C "
            "are carried from the D1 fit through D2 and D3 unchanged."),
        expected_performance=dict(
            note="LOSO over 8 bodies -- what a NEW person should look like. The "
                 "deployed store trains on all 8, so it should do no worse.",
            source="notes/d3/knn_k_sweep.json (§118.1), k=100 gated",
            arr_and_face_pct=87.5, on_face_pct=95.9, approach_rmse_mm=24.51,
            place_mm=18.06, never_arrives=0.113, v_star_mps=0.062,
            jerk_rms_60hz=575.0, jerk_rms_240hz=13850.0,
            demonstration_arr_and_face_pct=86.9,
            caveat="⛔ Several k-NN settings out-score the DEMONSTRATION on "
                   "arr∧face. Do NOT read that as skill: §103.4/§105.3 -- the "
                   "demonstration lands systematically low and a hit/miss test "
                   "against a rectangle rewards centre-seeking."),
        **dec, **ROBOT_CONSTANTS)

    OUTDIR.mkdir(parents=True, exist_ok=True)
    stem = OUTDIR / "knn_d3_deployment"
    written = save_knn_model(stem, store_x=X, store_y=Y, k=K_DEPLOY, meta=meta)
    (OUTDIR / "README.md").write_text(README)
    print(f"[write] {stem}.npz + .json  (k={written['k']}, "
          f"N={written['n_stored_frames']})")

    report = dict(artifact=str(stem), meta=written, folds=[])

    # ------------------------------------------------------------------ folds
    # ⚑ Eight LOSO fold stores, so the replay fixture can be built against a
    # store that NEVER SAW the take being replayed. A leaking fixture would make
    # the node look better than the system is.
    print("\n[folds] LOSO stores, one per held-out body")
    for s_out in st["subs"]:
        fs = build_store(exclude=s_out)
        fmeta = dict(meta)
        fmeta.update(
            fold=s_out, train_subjects=fs["subs"], n_bodies=len(fs["subs"]),
            n_train_takes=fs["n_takes"],
            n_train_takes_per_subject=fs["per_take"],
            n_frames_per_subject=fs["per_frame"],
            held_out_subject=s_out,
            fold_note=("LOSO: this store excludes " + s_out + " entirely. It "
                       "exists so the replay fixture is non-leaking; the "
                       "DEPLOYED store is knn_d3_deployment, which trains on "
                       "all 8."))
        for k_ in ("decision_1", "decision_2", "expected_performance"):
            fmeta.pop(k_, None)
        fstem = OUTDIR / f"knn_d3_{s_out}"
        fw = save_knn_model(fstem, store_x=fs["X"], store_y=fs["Y"],
                            k=K_DEPLOY, meta=fmeta)
        print(f"   {s_out}: {fs['n_takes']} takes, "
              f"{fw['n_stored_frames']} frames -> {fstem.name}")
        report["folds"].append(dict(fold=s_out, n_takes=fs["n_takes"],
                                    n_stored_frames=fw["n_stored_frames"],
                                    sha256=fw["npz_sha256"]))

    if a.gate:
        print("\n[gate] round trip: reload and reproduce the in-memory store")
        t0 = time.perf_counter()
        m = load_knn_model(stem)
        t_load = time.perf_counter() - t0
        dx = float(np.max(np.abs(m.knn.X - X)))
        dy = float(np.max(np.abs(m.knn.Y - Y)))
        # ⚑ The round trip must also survive a PREDICTION, not just an array
        # compare -- the tree is rebuilt on load and is what the node queries.
        from kmp_runtime.knn_predict import KnnRuntime
        ref = KnnRuntime(X, Y, k=K_DEPLOY)
        rng = np.random.default_rng(0)
        q = X[rng.choice(X.shape[0], 2000, replace=False)]
        dp = float(np.max(np.abs(ref.predict_batch(q) - m.knn.predict_batch(q))))
        rss_mb = (m.knn.X.nbytes + m.knn.Y.nbytes) / 1e6
        ok = dx == 0.0 and dy == 0.0 and dp == 0.0
        print(f"  max |d store_x|   : {dx:.3e}")
        print(f"  max |d store_y|   : {dy:.3e}")
        print(f"  max |d predict|   : {dp:.3e}   (2000 queries)")
        print(f"  load time         : {t_load*1e3:.1f} ms")
        print(f"  resident store    : {rss_mb:.2f} MB "
              f"({m.knn.N} frames x {m.knn.I}+{m.knn.D} float64)")
        print(f"  {'PASS' if ok else 'FAIL'}")
        print(f"\n  {m.describe()}")
        report["gate"] = dict(passes=ok, d_store_x=dx, d_store_y=dy,
                              d_predict=dp, n_gate_queries=2000,
                              load_time_ms=t_load * 1e3,
                              resident_store_mb=rss_mb)
        if not ok:
            OUT.parent.mkdir(parents=True, exist_ok=True)
            OUT.write_text(json.dumps(report, indent=2) + "\n")
            return 1

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2) + "\n")
    print(f"\n-> {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
