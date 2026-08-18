"""Arrival scored against the OBSERVED FIST — Tier 1.2 (track D).

Plan: ``notes/TIER1_D1_PLAN.md`` §1.2.  **Sibling of ``eval.d1_metrics``; nothing
there is modified**, so the legacy 90 %-of-own-final-value synchrony stays
reproducible for the side-by-side column.

Why the legacy synchrony had to be replaced
--------------------------------------------
Every timing number in the record compares the predicted EE to the
**demonstrated** EE, at the time each crosses 90 % of **its own** final
displacement.  That referent is wrong twice:

1. **Self-referential.**  A badly scaled prediction still crosses 90 % of its own
   final value at roughly the right moment, which is why Tier 0.4 saw synchrony
   *improve* on held-out blocks (50 ms on C, 33 ms on F, vs a 67 ms in-support
   reference) while every other metric degraded.  A metric that gets better where
   the model gets worse cannot be primary.
2. **The referent is 242 ms late by construction.**  The demonstrated EE was
   dragged by an operator backdriving a compliant arm (§30.7).

This module scores arrival against an **external event the model cannot define
its way into matching**: the moment the recorded fist reaches the robot's contact
surface.

FROZEN CONSTRUCTION (fixed before any re-scoring)
--------------------------------------------------
All quantities are in the robot base frame ``lbr_link_0``.  The input side is
Vicon registered into base (1.378 mm residual), the output side is FK.  The
commit frame is **not** used — it is rotated from base, and mixing the two is
exactly where the gate-3 axis permutation happened.

* **Contact-surface offset** ``r̄``: the ``Observed_Hand`` origin expressed in **EE
  coordinates** at each detected contact frame, averaged over the corpus.  Its
  dispersion about that mean is the metric's **noise floor** and is quoted beside
  every number the metric produces (:func:`calibrate_contact_surface`).
* **Closing axis** ``û``: the horizontal robot→fist unit vector, **frozen at the
  approach-onset frame** (``d1_metrics.approach_onset``), not re-derived per
  sample — a per-sample axis rotates with the fist's own jitter and would inject
  input noise into a timing statistic.  "Horizontal" means perpendicular to
  gravity-up **expressed in base**, which is ``meta['up_base']`` ≈ base +X here,
  *not* +Z.  Assuming +Z is the trap the COMMIT POSE note flags.
* **Signed gap** ``g(t) = (p_hand(t) − p_EE(t)) · û − s₀``, with
  ``s₀ = (R_EE(j) · r̄) · û``.  ``g > 0`` approaching, ``g = 0`` contact, ``g < 0``
  the fist has moved past where the robot was.  The **positive floor is
  mandatory, not a tuning choice**: the registration cross-check proved a
  zero-crossing detector on raw separation never fires (minimum EE↔hand
  separation is 52 mm median on all 62 takes).
* **Temporal** ``Δt = t̂ − t*``, both by linear interpolation on the **first
  downward crossing** of ``g``.  ``t*`` uses the demonstrated EE, ``t̂`` the
  predicted EE, both against the **actual recorded fist**.  **Signed:** positive
  = the robot is late, the fist arrives at a robot that is not there yet.
* **Spatial** at ``t*``: the component of (predicted EE − demonstrated EE)
  **perpendicular to û** — the lateral/vertical miss the human has to absorb.
  Along-axis error is timing and is already counted in ``Δt``; keeping them
  separate stops one from laundering the other.
* **Censoring — do not impute.**  If the predicted EE never reaches ``g = 0``,
  ``t̂`` is undefined: report ``min g`` and a **never-arrives flag**, and quote the
  flag rate alongside the median ``Δt``.  Substituting the time of minimum gap
  turns a qualitative failure into a small number.  When two conditions have
  different flag rates, also compare on the subset arriving under **both** — a
  median over survivors alone is biased when the survivors differ
  (:func:`aggregate_arrival`, ``common``).

Scoring grid is **contact-INCLUSIVE**
--------------------------------------
The training cut is contact-exclusive and is **unchanged**.  For scoring only,
the contact frame is appended, because ``t*`` is the moment the two parties meet
and that moment is the contact frame by construction of the detector.  On the
contact-exclusive grid the true EE fails to reach ``g = 0`` on 11/60 takes; with
the contact frame included it is 7/60, and six of those seven miss by 1.2–5.8 mm,
inside the dispersion floor.  Those seven are **excluded from Δt and the rate
reported** — the excluded set depends only on ground truth, so it is *the same
set for every comparator and every sensing condition*, which is what keeps the
comparison fair.

Scope conditions that travel with every number
-----------------------------------------------
* **The counterfactual is coupled.**  The recorded fist is partly a *response* to
  the demonstrated EE (accommodation ~50/50 at r ≈ 0.9), so replaying it against
  a *predicted* EE assumes the human would not have re-adapted — they would have.
  This is an **upper bound on the residual under a frozen partner**, not a
  simulation of the interaction.
* **It does not price the operator lag.**  Contact is defined by the two parties
  meeting, and they did meet, so ``t*`` is not corrupted by the lag and a model
  that perfectly reproduces a lagged demonstration scores ``Δt ≈ 0``.  The lag's
  cost is visible in the accommodation split (Tier 1.4), not here.
* **n = 1 subject**, leave-one-take-out, plus the 1.378 mm registration term.

All lengths in millimetres, all times in milliseconds.
"""

from __future__ import annotations

import numpy as np
from scipy.spatial.transform import Rotation as R

from eval import d1_metrics as M


def calibrate_contact_surface(meta: list[dict]) -> dict:
    """Contact-surface offset as a VECTOR in EE coordinates, plus its dispersion.

    The plan mandates the vector form rather than the scalar separation, and the
    difference is large: the raw contact separation ranges 29-71 mm across takes,
    but expressed as a vector in EE coordinates the dispersion about the mean is
    9.7 mm median / 24.9 mm max.  **Most of the scalar spread is direction, not
    magnitude** — i.e. it is where on the fist the prop lands, which the vector
    form captures and the scalar form throws into the error budget.

    Returns ``r_bar`` (3,) in EE coordinates and the dispersion statistics that
    floor every number this module produces.
    """
    r = np.array([
        R.from_quat(m["contact_state"]["q_ctrl"]).inv().apply(
            m["contact_state"]["p_obs"] - m["contact_state"]["p_ctrl"])
        for m in meta])
    r_bar = r.mean(axis=0)
    d = np.linalg.norm(r - r_bar, axis=1) * 1e3
    return {
        "r_bar_ee_mm": (r_bar * 1e3).tolist(),
        "n_takes": int(len(r)),
        "per_axis_sd_mm": (r.std(axis=0) * 1e3).tolist(),
        "norm_median_mm": float(np.median(np.linalg.norm(r, axis=1)) * 1e3),
        "norm_range_mm": [float(np.linalg.norm(r, axis=1).min() * 1e3),
                          float(np.linalg.norm(r, axis=1).max() * 1e3)],
        "dispersion_median_mm": float(np.median(d)),
        "dispersion_p90_mm": float(np.percentile(d, 90)),
        "dispersion_max_mm": float(d.max()),
        "_r_bar": r_bar,
        "note": ("dispersion about the mean vector is the metric's NOISE FLOOR "
                 "and must be quoted beside every Δt and perpendicular miss it "
                 "produces; part of it is genuine variation in where on the fist "
                 "the prop lands, part is contact-detection timing error"),
    }


def scoring_seg(seg: dict, m: dict) -> dict:
    """Contact-INCLUSIVE copy of a take's streams, for scoring only.

    The training cut stays contact-exclusive everywhere else; this appends the
    single contact frame so ``t*`` — the moment the two parties actually meet —
    is inside the scored window.  See the module docstring for why (11/60 -> 7/60
    undefined ``t*``).
    """
    cs = m["contact_state"]
    out = dict(seg)
    for k, v in (("t", cs["t"]), ("p_ctrl", cs["p_ctrl"]), ("q_ctrl", cs["q_ctrl"]),
                 ("p_obs", cs["p_obs"]), ("q_obs", cs["q_obs"])):
        out[k] = (np.append(seg[k], v) if seg[k].ndim == 1
                  else np.vstack([seg[k], v]))
    return out


def closing_axis(seg: dict, m: dict, j: int) -> np.ndarray:
    """Horizontal robot→fist unit vector, FROZEN at the approach-onset frame ``j``.

    ``m['up_base']`` is gravity-up expressed in base (≈ base +X under this
    registration, *not* +Z).  Projecting it out is what makes "horizontal" mean
    horizontal rather than "drop the third coordinate".
    """
    up = np.asarray(m["up_base"], float)
    up = up / np.linalg.norm(up)
    d = seg["p_obs"][j] - seg["p_ctrl"][j]
    u = d - np.dot(d, up) * up
    n = np.linalg.norm(u)
    return u / n if n > 1e-9 else d / max(np.linalg.norm(d), 1e-9)


def standoff(seg: dict, j: int, u: np.ndarray, r_bar: np.ndarray) -> float:
    """``s₀`` — the calibrated contact-surface offset resolved along ``û`` (metres).

    Small on this corpus (median -5.1 mm, range -11.9 to +2.6): the prop offset is
    mostly *perpendicular* to the closing direction, so projecting onto ``û``
    already removes most of the 52 mm fixture separation geometrically and ``s₀``
    is a correction rather than the whole term.  That is a property of this
    fixture, not a general one — recompute it per session.
    """
    return float(np.dot(R.from_quat(seg["q_ctrl"][j]).apply(r_bar), u))


def gap(p_obs: np.ndarray, p_ee: np.ndarray, u: np.ndarray, s0: float) -> np.ndarray:
    """``g(t) = (p_hand − p_EE) · û − s₀`` for (N,3) position streams, in metres."""
    return (np.asarray(p_obs) - np.asarray(p_ee)) @ u - s0


def crossing_time(g: np.ndarray, t: np.ndarray, j: int = 0) -> float:
    """Time of the FIRST downward zero-crossing of ``g`` at or after index ``j``.

    Linear interpolation between the bracketing samples.  Returns ``nan`` when
    ``g`` never reaches zero — the caller must treat that as censored and must
    not substitute the time of minimum gap.
    """
    g, t = np.asarray(g, float), np.asarray(t, float)
    k = np.where(g[j:] <= 0.0)[0]
    if k.size == 0:
        return float("nan")
    i = int(k[0]) + j
    if i == 0 or g[i - 1] <= 0.0:
        return float(t[i])
    w = g[i - 1] / (g[i - 1] - g[i])                 # in (0, 1]
    return float(t[i - 1] + w * (t[i] - t[i - 1]))


def _interp_pos(P: np.ndarray, t: np.ndarray, ts: float) -> np.ndarray:
    return np.array([np.interp(ts, t, P[:, k]) for k in range(3)])


def score_arrival(pred_ee: np.ndarray, t_pred: np.ndarray, seg_sc: dict,
                  m: dict, r_bar: np.ndarray) -> dict:
    """Arrival score for one take.

    ``pred_ee`` is (N,3) **absolute EE position in the base frame** on the
    explicit grid ``t_pred``; ``seg_sc`` is the contact-inclusive scoring segment
    from :func:`scoring_seg`.  Truth is ``seg_sc['p_ctrl']`` and the fist is
    ``seg_sc['p_obs']`` — the **actual recorded** fist in both the ``t*`` and
    ``t̂`` solves, which is the whole point of the metric.

    ``t_pred`` is required rather than inferred.  If the prediction grid stops
    before the contact frame while truth includes it, the never-arrives rate is
    inflated by the grid rather than by the model — so callers pass a grid whose
    last sample **is** the contact frame (see ``experiments.d1_arrival.SC_IDX``).
    """
    pred_ee = np.asarray(pred_ee, float)
    t = np.asarray(seg_sc["t"], float)
    tp = np.asarray(t_pred, float)
    p_obs, p_true = seg_sc["p_obs"], seg_sc["p_ctrl"]

    # approach onset from the TRUE displacement, same definition as d1_metrics
    j = M.approach_onset((p_true - m["commit_pos"]).T)
    u = closing_axis(seg_sc, m, j)
    s0 = standoff(seg_sc, j, u, r_bar)

    g_true = gap(p_obs, p_true, u, s0)
    t_star = crossing_time(g_true, t, j)

    # the prediction lives on its own (subsampled) grid; the fist is resampled
    # onto it rather than the reverse, so the RECORDED fist stays the referent
    p_obs_p = np.array([np.interp(tp, t, p_obs[:, k]) for k in range(3)]).T
    g_pred = gap(p_obs_p, pred_ee, u, s0)
    jp = int(np.searchsorted(tp, t[j]))
    t_hat = crossing_time(g_pred, tp, min(jp, len(tp) - 1))

    out = {
        "t_star_defined": bool(np.isfinite(t_star)),
        "never_arrives": bool(not np.isfinite(t_hat)),
        "min_g_pred_mm": float(g_pred[min(jp, len(tp) - 1):].min() * 1e3),
        "min_g_true_mm": float(g_true[j:].min() * 1e3),
        "s0_mm": float(s0 * 1e3),
        "dt_ms": float("nan"),
        "perp_mm": float("nan"),
        "along_mm": float("nan"),
    }
    if np.isfinite(t_star):
        e = _interp_pos(pred_ee, tp, t_star) - _interp_pos(p_true, t, t_star)
        out["perp_mm"] = float(np.linalg.norm(e - np.dot(e, u) * u) * 1e3)
        out["along_mm"] = float(np.dot(e, u) * 1e3)
        if np.isfinite(t_hat):
            out["dt_ms"] = float((t_hat - t_star) * 1e3)
    return out


def aggregate_arrival(rows: list[dict], common: list[bool] | None = None) -> dict:
    """Median over takes, with the censoring made explicit rather than absorbed.

    ``common`` optionally restricts the ``*_common`` fields to a caller-supplied
    subset (the takes that arrive under **every** condition being compared), so
    two conditions with different flag rates can be compared without the
    survivorship bias a plain median carries.
    """
    scorable = [r for r in rows if r["t_star_defined"]]
    arrived = [r for r in scorable if not r["never_arrives"]]

    def med(rs, k):
        v = [r[k] for r in rs if np.isfinite(r[k])]
        return float(np.median(v)) if v else float("nan")

    out = {
        "n_takes": len(rows),
        "n_scorable": len(scorable),
        "n_arrived": len(arrived),
        "never_arrives_rate": (float(1.0 - len(arrived) / len(scorable))
                               if scorable else float("nan")),
        "dt_median_ms": med(arrived, "dt_ms"),
        "abs_dt_median_ms": float(np.median([abs(r["dt_ms"]) for r in arrived]))
                            if arrived else float("nan"),
        "dt_p10_ms": (float(np.percentile([r["dt_ms"] for r in arrived], 10))
                      if arrived else float("nan")),
        "dt_p90_ms": (float(np.percentile([r["dt_ms"] for r in arrived], 90))
                      if arrived else float("nan")),
        "perp_median_mm": med(scorable, "perp_mm"),
        "perp_p90_mm": (float(np.percentile(
            [r["perp_mm"] for r in scorable if np.isfinite(r["perp_mm"])], 90))
            if scorable else float("nan")),
        "along_median_mm": med(scorable, "along_mm"),
        "min_g_pred_median_mm": med(rows, "min_g_pred_mm"),
        "min_g_pred_p90_mm": float(np.percentile(
            [r["min_g_pred_mm"] for r in rows], 90)),
    }
    if common is not None:
        sub = [r for r, c in zip(rows, common) if c and r["t_star_defined"]]
        out["n_common"] = len(sub)
        out["dt_median_ms_common"] = med(sub, "dt_ms")
        out["abs_dt_median_ms_common"] = (
            float(np.median([abs(r["dt_ms"]) for r in sub
                             if np.isfinite(r["dt_ms"])])) if sub else float("nan"))
        out["perp_median_mm_common"] = med(sub, "perp_mm")
    return out


def header() -> str:
    """Column order encodes the reading rule found on D1 (see ``READING``).

    ``min g`` and ``perp`` come FIRST because they are defined on every take;
    ``Δt`` comes last because it is defined only where the model actually closes
    the gap, and on D1 that is 6-42 % of takes depending on the model.
    """
    return (f"  {'condition':28s} {'min g mm':>9s} {'perp mm':>8s} "
            f"{'never%':>7s} {'dt ms':>7s} {'n dt':>5s}")


def fmt(name: str, a: dict) -> str:
    dt = (f"{a['dt_median_ms']:+7.0f}" if np.isfinite(a["dt_median_ms"])
          else f"{'--':>7s}")
    return (f"  {name:28s} {a['min_g_pred_median_mm']:9.1f} "
            f"{a['perp_median_mm']:8.1f} {a['never_arrives_rate'] * 100:7.1f} "
            f"{dt} {a['n_arrived']:5d}")


READING = (
    "READING RULE, established by the D1 run and NOT anticipated by the plan.\n"
    "  * `min g` (the closest the predicted EE brings the gap to the contact "
    "surface) and\n"
    "    `perp` (the lateral/vertical miss at t*) are defined on EVERY scorable "
    "take, and\n"
    "    together they ARE the residual the human's own loop has to close, "
    "decomposed along\n"
    "    and across the closing axis.  These are the primary arrival numbers.\n"
    "  * `dt` is defined only when the prediction actually reaches the surface "
    "inside the\n"
    "    recorded window.  Because t* sits at the very end of the take, any "
    "model that\n"
    "    under-reaches is censored — so the never-arrives rate runs 58-94 % on "
    "D1 and the\n"
    "    surviving medians are drawn from DIFFERENT subsets per model.  **Do not "
    "compare dt\n"
    "    medians across models with different censoring rates.**  Quote dt only "
    "with its n.\n"
    "  * dt is SIGNED: positive = the robot is LATE, the fist arrives at a robot "
    "that is\n"
    "    not there yet.")
