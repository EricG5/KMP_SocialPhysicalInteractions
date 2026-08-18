"""D2 featurizer (W2) — commit-relative model I/O.

Sibling of :mod:`experiments.dataset_d2`; the reframing, derivative and
subsampling decisions live **here**, in this workspace, versioned here and
revisitable here.  The export is deliberately thin and makes none of them
(D2-9 #10).

Model I/O, as frozen in ``CLAUDE.md`` (ARCHITECTURE UPDATE, "Model I/O under the
new seam")::

    input   [ separation vector , closing speed ]      (4, T)
    output  [ position correction | orientation correction ]   (6, T)

both expressed in the **commit-relative frame** (D2-4): origin at the achieved-FK
commit pose at the prop contact face, vertical from ``up_base``, +X the
horizontal robot→fist bearing.

Separation is measured to the **frozen commit**, not to the live EE
--------------------------------------------------------------------
``sep(t) = p_fist(t) − p_commit``, so in the commit frame the fist's position
*is* the separation.  Two reasons, and they are not stylistic:

* It matches D1's ``_sep`` exactly (``d1_kmp._sep`` = "fist relative to commit"),
  which is what keeps the **D1↔D2 delta** meaningful — the whole reason D1 is
  retained.
* Separation from the *live* EE makes the map a feedback law and couples the
  input to the output during training.  That is a legitimate but **different**
  question; it is not what D1 scored, so scoring it here would compare two things
  at once.

The alternative is available via ``sep_to="live_ee"`` and must be declared
wherever it is used.

The hold is IN, and subsampling is a fit-time decision
------------------------------------------------------
The training segment is ``commit → contact`` and **includes the hold** (D2-9 #2).
Trimming it is the most dangerous available mistake on this corpus: at deployment
the model is queried the instant the arm arrives, with the human stationary
~650 mm away, and without the hold that query is off-support and the output
unconstrained (the *lunge*).

But the hold is also a dense stationary cluster that will dominate any unweighted
fit and deflate any pooled RMSE — and it is **not evenly distributed**: measured
hold fraction runs 0.33 (D2_02) to 0.63 (D2_01), so an unweighted pooled RMSE is
silently subject-weighted by how long each person stood still.  That is the
zero-correction hazard arriving through the back door.

:func:`subsample_hold` therefore exists, is **never called at load time**, and
returns its policy alongside the indices so the policy can be reported with every
number it touches.
"""

from __future__ import annotations

import numpy as np
from scipy.spatial.transform import Rotation as R

from experiments.dataset_fistbump import rotvec_canonical
from frames.commitrel import (bearing_delta_deg, closing_speed_d2,
                              commit_frame_d2)

# Scales m/s into "metres of 100 ms lookahead" so one kernel width serves both
# input blocks — the existing `input_ablation_posvel` / `commitrel` convention.
TAU = 0.1

# Hold subsampling defaults (fit-time; never applied at load).
HOLD_SPEED_MPS = 0.05
HOLD_KEEP_HZ = 10.0

# The settle window the commit origin is taken over.  Both contested windows are
# carried by the export with neither privileged: `at_switch` measures arrival,
# `w0_500ms` measures hold drift.  `at_switch` is the default because the frame's
# origin should be where the arm actually IS when the segment starts.
# **Changing this is a scoring change and must be applied to D1 identically.**
SETTLE_WINDOW = "at_switch"


def d2_frame(m: dict, window: str = SETTLE_WINDOW):
    """``(p0, R_base, info)`` — the commit-relative model frame for one take.

    ``info`` carries the two-bearing reconciliation (D2-4): the model frame's +X
    is the robot→**fist** bearing while ``delta_vec`` lives in the derivation
    frame, whose +X is the robot→**torso** bearing.  The separation is asserted,
    not assumed.
    """
    p0 = np.asarray(m["achieved_commit"][window]["xyz_base"], float)
    R_base = commit_frame_d2(p0, m["p_fist_at_commit"], m["up_base"])[1]
    return p0, R_base, dict(
        settle_window=window,
        n_settle_samples=int(m["achieved_commit"][window]["n_samples"]),
        bearing_delta_deg=bearing_delta_deg(
            m["p_fist_at_commit"], m["u_horiz_base"], m["up_base"]),
        commit_err_vs_commanded_mm=float(np.linalg.norm(
            p0 - m["commanded_commit_xyz"]) * 1e3))


def featurize_take(seg: dict, m: dict, *, window: str = SETTLE_WINDOW,
                   tau: float = TAU, sep_to: str = "commit"):
    """One take → ``dict(X=(4,T), Y=(6,T), ...)`` in the commit frame.

    ``Y`` is the **correction**: rows 0:3 are the EE's displacement from the
    commit origin expressed in the commit frame (so ``Y[:, 0] ≈ 0`` by
    construction — the segment starts at commit), rows 3:6 the orientation
    correction as a canonical rotation vector.

    The orientation correction is the **body-frame delta from the achieved commit
    attitude**, ``R_commit⁻¹ · R_ee(t)``, not a re-expression through the
    constructed frame.  The constructed frame's axes come from gravity and a
    bearing; the EE's attitude at commit is a measured quantity, and "how far has
    the wrist turned since it arrived" is the question the output is meant to
    answer.  A bolted prop leaves very little here (1.51° at contact on D1), so
    this channel is reported, not gated.
    """
    p0, R_base, info = d2_frame(m, window)

    # ---- output: correction relative to commit ----
    p_corr = (np.asarray(seg["p_ctrl"], float) - p0) @ R_base      # (T,3)
    R_ee = R.from_quat(seg["q_ctrl"])
    n_set = min(info["n_settle_samples"], len(seg["q_ctrl"]))
    R_commit = R_ee[:max(n_set, 1)].mean()
    r_corr = rotvec_canonical(R_commit.inv() * R_ee)               # (T,3)

    # ---- input: separation + closing speed ----
    if sep_to == "commit":
        sep = (np.asarray(seg["p_obs"], float) - p0) @ R_base      # (T,3)
    elif sep_to == "live_ee":
        sep = (np.asarray(seg["p_obs"], float)
               - np.asarray(seg["p_ctrl"], float)) @ R_base
    else:
        raise ValueError(f"sep_to must be 'commit' or 'live_ee', got {sep_to!r}")

    # Raw derivative on the CAPTURE clock — no stall repair (D2-9 #9); the dt
    # check that licenses it is recorded per take by the loader (`n_stall`).
    v_close = closing_speed_d2(sep.T, seg["t_native"])             # (T,)

    return dict(
        X=np.vstack([sep.T, tau * v_close[None, :]]),              # (4, T)
        Y=np.vstack([p_corr.T, r_corr.T]),                         # (6, T)
        t_rel=np.asarray(seg["t_rel"], float),
        t_native=np.asarray(seg["t_native"], float),
        sep_norm=np.linalg.norm(sep, axis=1),
        closing_mps=v_close,
        p0=p0, R_base=R_base, frame=info)


def featurize(segs: list, meta: list, **kw) -> list:
    """Featurize a whole corpus/subject.  Returns one dict per take, aligned with
    ``meta`` — ``meta[i]['subject']`` remains the LOSO fold key."""
    return [featurize_take(s, m, **kw) for s, m in zip(segs, meta)]


# --------------------------------------------------------------------------- #
# fit-time policies — declared, never applied at load                          #
# --------------------------------------------------------------------------- #
def onsets(f: dict, ee_tol_m: float = 0.010,
           oa_speed_mps: float = HOLD_SPEED_MPS) -> dict:
    """The two onsets in a D2 take, and the interval between them.

    **These are different events and conflating them has already produced three
    incompatible "hold fractions" in this workspace.**  The protocol is CA-led:
    the robot derives an offer, traverses to it, and **holds stationary until the
    human is approaching**.  So a take contains, in order:

    ``t_commit`` → *(CA holds, OA at rest)* → **OA onset** → *(CA still holding,
    by design)* → **CA launch** → contact.

    * ``oa_onset``  — the fist starts closing (``closing_mps > oa_speed_mps``).
    * ``ca_launch`` — the EE leaves commit (true displacement > ``ee_tol_m``).
      This is ``eval.d1_metrics.approach_onset`` and is the definition the
      scoring windows use.
    * ``ca_wait_ms`` — the interval between them.

    **The CA hold is PROTOCOL, not dilution.**  The robot is *supposed* to sit
    still for most of the segment, so a high ``frac_hold`` is the system behaving
    correctly, and ``hold`` being a strong baseline is a design consequence
    rather than a defect in the corpus.  Two things follow, and they set what W5
    actually has to demonstrate:

    1. The **CA-motion definition (``ca_launch``) is the correct one for scoring
       the output**, because the output is the CA's motion.  The OA-motion
       definition describes the *input* and must not be substituted for it.
    2. The model's job is not merely to be accurate during the approach — it is
       to **hold, then launch at the right moment**.  A model that launches early
       lunges; one that launches late is not there when the fist arrives.  That
       is a timing claim about an external event, which is exactly what the W4
       arrival metric measures and what RMSE cannot see.

    ``ca_wait_ms`` is **not** a pure operator-lag estimate: it mixes the
    instrumental backdrive lag (240–270 ms, measured on D1) with the deliberate
    behavioural wait. Report it as the interval it is, and carry the ~25 ms
    cross-stream ceiling on any cross-stream reading of it.
    """
    disp = np.linalg.norm(f["Y"][:3], axis=0)
    i = np.where(disp > ee_tol_m)[0]
    ca = int(i[0]) if i.size else len(disp) - 1
    j = np.where(f["closing_mps"] > oa_speed_mps)[0]
    oa = int(j[0]) if j.size else ca
    t = f["t_rel"]
    return dict(
        oa_onset_idx=oa, ca_launch_idx=ca,
        oa_onset_s=float(t[oa]), ca_launch_s=float(t[ca]),
        ca_wait_ms=float((t[ca] - t[oa]) * 1e3),
        frac_hold_ca=float(ca / max(len(disp), 1)),
        frac_hold_oa=float(oa / max(len(disp), 1)),
        sep_at_ca_launch_mm=float(f["sep_norm"][ca] * 1e3),
        definition=("frac_hold_ca is the SCORING definition (CA stationary, "
                    "which is protocol); frac_hold_oa describes the input"))


def approach_window(f: dict, speed_mps: float = HOLD_SPEED_MPS) -> np.ndarray:
    """Boolean mask for the **approach window** — the frames from the first
    sustained closing motion to contact.

    Every headline number is reported on this window, with ``frac_err`` as the
    companion (the zero-correction hazard, rule 2).  On D1 the whole-segment
    11.3 mm and the approach-window 23.0 mm were the *same model*, and quoting
    the first was the error the whole Tier-0 exercise had to correct.  It is
    worse here, because the correction is smaller.
    """
    moving = f["closing_mps"] > speed_mps
    if not moving.any():
        return np.ones(f["X"].shape[1], dtype=bool)
    mask = np.zeros_like(moving)
    mask[int(np.argmax(moving)):] = True
    return mask


def subsample_hold(f: dict, *, speed_mps: float = HOLD_SPEED_MPS,
                   keep_hz: float = HOLD_KEEP_HZ, seed: int = 0):
    """``(idx, policy)`` — thin the stationary hold, keep the approach intact.

    **A fit-time decision.**  Fitting on raw frames and fitting on a capped hold
    are different experiments; ``policy`` is returned so it can be reported
    alongside every number it touches, and it must be held **fixed across every
    comparator** (the zero-correction hazard, rule 3).
    """
    hold = f["closing_mps"] <= speed_mps
    t = f["t_rel"]
    keep = ~hold
    if hold.any():
        # keep every ~1/keep_hz seconds of hold, deterministically
        th = t[hold]
        bins = np.floor((th - th[0]) * keep_hz).astype(int)
        first = np.concatenate([[True], np.diff(bins) != 0])
        idx_hold = np.where(hold)[0][first]
        keep[idx_hold] = True
    idx = np.where(keep)[0]
    return idx, dict(policy="subsample_hold", speed_mps=speed_mps,
                     keep_hz=keep_hz, seed=seed,
                     n_in=int(hold.size), n_out=int(idx.size),
                     hold_frac_in=float(hold.mean()),
                     hold_frac_out=float(np.mean(
                         f["closing_mps"][idx] <= speed_mps)))


def main() -> int:
    from experiments.dataset_d2 import SUBJECTS, load_d2
    print(f"{'subj':7s} {'n':>4s} {'bearingΔ°':>10s} {'commit_err':>11s} "
          f"{'|corr|_mm':>10s} {'rot°':>6s} {'sep0_mm':>8s} {'peak_mps':>9s} "
          f"{'hold→':>7s} {'appr_n':>7s}")
    for s in SUBJECTS:
        segs, meta = load_d2(s)
        fs = featurize(segs, meta)
        corr = [np.linalg.norm(f["Y"][:3, -1]) * 1e3 for f in fs]
        rot = [np.degrees(np.linalg.norm(f["Y"][3:, -1])) for f in fs]
        sub = [subsample_hold(f)[1] for f in fs]
        ap = [approach_window(f).mean() for f in fs]
        print(f"{s:7s} {len(fs):4d} "
              f"{np.median([f['frame']['bearing_delta_deg'] for f in fs]):10.2f} "
              f"{np.median([f['frame']['commit_err_vs_commanded_mm'] for f in fs]):11.2f} "
              f"{np.median(corr):10.1f} {np.median(rot):6.2f} "
              f"{np.median([f['sep_norm'][0] for f in fs]) * 1e3:8.0f} "
              f"{np.median([f['closing_mps'].max() for f in fs]):9.2f} "
              f"{np.median([p['hold_frac_in'] for p in sub]):.2f}→"
              f"{np.median([p['hold_frac_out'] for p in sub]):.2f} "
              f"{np.median(ap):7.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
