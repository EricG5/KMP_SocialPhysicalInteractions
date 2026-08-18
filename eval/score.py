"""Stage 1 scorer — fixed error definitions, swappable model (CLAUDE.md Invariant 2).

The eBIP ``evaluate_6d_metrics`` is phase/filter-coupled and cannot be called on a
KMP, so we reuse its error *definitions* (not the function) so KMP numbers are
comparable to the eBIP BH1 LOO ≈ 21.9 mm yardstick.

Two channels, scored and reported SEPARATELY:

* **Position (verdict-grade):** euclidean error on the Baton position DOFs
  (dims 0:3). ``pos_rmse_mm`` reproduces eBIP's exact definition
  ``sqrt(mean((pred-true)**2))`` over all step×axis elements, ×1000 → mm.
  ``per_step_pos_err_mm`` is the per-step euclidean norm (for curves).

* **Orientation (DIAGNOSTIC ONLY on BH1/BH2 — Invariant 1):** baton *body-z axis
  direction* error in degrees on S² (Invariant 6), NOT full-SO(3) geodesic and
  NOT the eBIP rotvec-component RMSE. Roll about body-z is a free DoF and is left
  free. End-flip can optionally be quotiented (``quotient_flip``) if the baton
  ends are treated as indistinguishable — off by default; the symmetry group is
  still unconfirmed (run_log 2026-06-24).

Data layout (matches ``build_trajectories``): a demo / prediction is ``(12, T)``
= ``[Baton pos(0:3)+rotvec(3:6) | Receiver_Hand pos(6:9)+rotvec(9:12)]``, in
metres / angle-axis radians.
"""

from __future__ import annotations

import numpy as np
from scipy.spatial.transform import Rotation as R

# Body-axis index for the baton long/symmetry axis (Eric, confirmed: body-z).
BATON_LONG_AXIS = 2


def baton_axis(rotvec: np.ndarray, axis: int = BATON_LONG_AXIS) -> np.ndarray:
    """Baton body-axis unit vector(s) in the reference frame from rotvec(s).

    ``rotvec`` is ``(3,)`` or ``(T, 3)`` angle-axis; returns ``(3,)`` or ``(T, 3)``.
    """
    rotvec = np.asarray(rotvec, dtype=float)
    single = rotvec.ndim == 1
    M = R.from_rotvec(np.atleast_2d(rotvec)).as_matrix()  # (T, 3, 3)
    ax = M[:, :, axis]                                    # body-axis column → ref frame
    return ax[0] if single else ax


def axis_direction_error_deg(pred_rotvec: np.ndarray, true_rotvec: np.ndarray,
                             *, quotient_flip: bool = False) -> np.ndarray:
    """Per-step angle (degrees) between predicted and true baton body-z axes (S²).

    Roll about the long axis does not affect this metric (that is the point). With
    ``quotient_flip=True`` the ±axis ambiguity is removed (end-symmetric baton).
    """
    a = baton_axis(np.atleast_2d(pred_rotvec))
    b = baton_axis(np.atleast_2d(true_rotvec))
    a = a / np.linalg.norm(a, axis=1, keepdims=True)
    b = b / np.linalg.norm(b, axis=1, keepdims=True)
    dot = np.sum(a * b, axis=1)
    if quotient_flip:
        dot = np.abs(dot)
    return np.degrees(np.arccos(np.clip(dot, -1.0, 1.0)))


def score_prediction_6d(pred: np.ndarray, true: np.ndarray, *,
                        quotient_flip: bool = False) -> dict:
    """Score a predicted ``(6, T)`` EE pose against ground truth (HR dataset).

    Layout is ``[pos(0:3) | rotvec(3:6)]`` (metres / angle-axis radians), the
    output of the HR reactive KMP. Returns the **same key set** as
    :func:`score_prediction` so ``eval.loo._aggregate`` consumes it unchanged.

    Position is the gate (pre-registered ≈ 25 mm sanity bound); orientation is the
    EE body-z axis-direction error on S² (roll free), **report-only** on this
    dataset (2026-07-02 decision — EE FK is clean but we keep position as the sole
    pass/fail). ``quotient_flip`` removes the ±axis ambiguity if desired.
    """
    pred = np.asarray(pred, dtype=float)
    true = np.asarray(true, dtype=float)
    if pred.shape[0] != 6 or true.shape[0] != 6:
        raise ValueError(f"expected (6, T) EE pose; got {pred.shape} / {true.shape}")
    if pred.shape[1] != true.shape[1]:
        raise ValueError(f"length mismatch: pred T={pred.shape[1]} vs true T={true.shape[1]}")

    dpos = pred[0:3] - true[0:3]                              # (3, T), metres
    per_step_pos_err_mm = np.linalg.norm(dpos, axis=0) * 1000.0
    pos_rmse_mm = float(np.sqrt(np.mean(dpos ** 2)) * 1000.0)  # eBIP definition

    orient_deg = axis_direction_error_deg(pred[3:6].T, true[3:6].T,
                                          quotient_flip=quotient_flip)

    return {
        "pos_rmse_mm": pos_rmse_mm,
        "per_step_pos_err_mm": per_step_pos_err_mm,
        "pos_endpoint_err_mm": float(per_step_pos_err_mm[-1]),
        "orient_deg_mean": float(np.mean(orient_deg)),
        "orient_deg_per_step": orient_deg,
        "orient_deg_grasp": float(orient_deg[-1]),   # at handover endpoint
        "T": int(pred.shape[1]),
    }


def geodesic_error_deg(pred_rotvec: np.ndarray, true_rotvec: np.ndarray) -> np.ndarray:
    """Per-step full-SO(3) geodesic angle (degrees) between rotvec tracks ``(T, 3)``.

    For task-DEFINED orientation (fist bump: square-to-user is a full contact
    orientation — track-C invariant 6). The roll-free axis metric above is a
    baton property and must NOT be used there.
    """
    dq = R.from_rotvec(np.atleast_2d(pred_rotvec)) * \
        R.from_rotvec(np.atleast_2d(true_rotvec)).inv()
    return np.degrees(dq.magnitude())


def score_prediction_fullrot(pred: np.ndarray, true: np.ndarray, *,
                             quotient_flip: bool = False) -> dict:
    """Score a ``(12, T)`` prediction with FULL-rotation orientation error.

    Same layout and key set as :func:`score_prediction` (so ``eval.loo``
    aggregates it unchanged), but ``orient_deg_*`` is the full SO(3) geodesic
    on the output body (dims 3:6), not the roll-free axis metric — for
    interactions whose orientation is task-defined (fist bump).
    ``orient_deg_grasp`` = error at the LAST frame = just before contact.
    ``quotient_flip`` is accepted for signature compatibility and ignored
    (no symmetry to quotient).
    """
    pred, true = _as_12xT(pred), _as_12xT(true)
    if pred.shape[1] != true.shape[1]:
        raise ValueError(f"length mismatch: pred T={pred.shape[1]} vs true T={true.shape[1]}")

    dpos = pred[0:3] - true[0:3]                              # (3, T), metres
    per_step_pos_err_mm = np.linalg.norm(dpos, axis=0) * 1000.0
    pos_rmse_mm = float(np.sqrt(np.mean(dpos ** 2)) * 1000.0)  # eBIP definition

    orient_deg = geodesic_error_deg(pred[3:6].T, true[3:6].T)

    return {
        "pos_rmse_mm": pos_rmse_mm,
        "per_step_pos_err_mm": per_step_pos_err_mm,
        "pos_endpoint_err_mm": float(per_step_pos_err_mm[-1]),
        "orient_deg_mean": float(np.mean(orient_deg)),
        "orient_deg_per_step": orient_deg,
        "orient_deg_grasp": float(orient_deg[-1]),   # at contact (segment end)
        "T": int(pred.shape[1]),
    }


def score_correction(pred: np.ndarray, true: np.ndarray, *,
                     quotient_flip: bool = False) -> dict:
    """Score a ``(12, T)`` prediction in CORRECTION space (commit-relative arms).

    Additive sibling of :func:`score_prediction_fullrot` — same key set, so
    ``eval.loo._aggregate`` consumes it unchanged and the frozen §19/§22
    thresholds still apply. Frozen spec: ``notes/COMMIT_RELATIVE_PLAN.md``.

    The demo must already be expressed in a commit-relative frame, where the
    origin IS the controlled agent's offer — so the output channel (dims 0:6) is
    literally the correction away from that offer, and no extra bookkeeping is
    needed to recover it.

    Position RMSE and the geodesic orientation error are invariant under a rigid
    reframe, so they are byte-for-byte the fullrot values; what this adds is the
    context that makes them readable as a *correction* result:

    * ``corr_mag_true_mm`` / ``corr_mag_pred_mm`` — correction magnitude at the
      segment end (contact), true vs predicted;
    * ``corr_dir_err_deg`` — angle between the predicted and true correction
      vectors at contact (direction, scored separately from magnitude);
    * ``corr_frac_err`` — contact position error as a fraction of the true
      correction magnitude. **This is the read that matters**: a model that
      predicts "no correction" scores ``corr_frac_err = 1``, so anything at or
      above 1 is doing no better than holding the offer.
    """
    pred, true = _as_12xT(pred), _as_12xT(true)
    out = score_prediction_fullrot(pred, true, quotient_flip=quotient_flip)

    c_true, c_pred = true[0:3, -1], pred[0:3, -1]     # origin = the offer
    m_true = float(np.linalg.norm(c_true))
    m_pred = float(np.linalg.norm(c_pred))
    if m_true > 1e-9 and m_pred > 1e-9:
        cos = float(np.dot(c_true, c_pred) / (m_true * m_pred))
        d_ang = float(np.degrees(np.arccos(np.clip(cos, -1.0, 1.0))))
    else:
        d_ang = float("nan")

    out.update({
        "corr_mag_true_mm": m_true * 1000.0,
        "corr_mag_pred_mm": m_pred * 1000.0,
        "corr_dir_err_deg": d_ang,
        "corr_frac_err": (out["pos_endpoint_err_mm"] / (m_true * 1000.0)
                          if m_true > 1e-9 else float("nan")),
    })
    return out


def _as_12xT(arr: np.ndarray) -> np.ndarray:
    arr = np.asarray(arr, dtype=float)
    if arr.ndim != 2 or arr.shape[0] != 12:
        raise ValueError(f"expected (12, T) demo/prediction; got {arr.shape}")
    return arr


def score_prediction(pred: np.ndarray, true: np.ndarray, *,
                     quotient_flip: bool = False) -> dict:
    """Score one predicted ``(12, T)`` baton trajectory against ground truth.

    Position is verdict-grade; orientation is a diagnostic (Invariant 1). The
    grasp-point values use the final frame (the handover endpoint), matching the
    pre-registered threshold's "at the grasp point" rule.
    """
    pred, true = _as_12xT(pred), _as_12xT(true)
    if pred.shape[1] != true.shape[1]:
        raise ValueError(f"length mismatch: pred T={pred.shape[1]} vs true T={true.shape[1]}")

    # --- position (eBIP-comparable) ------------------------------------------
    dpos = pred[0:3] - true[0:3]                              # (3, T), metres
    per_step_pos_err_mm = np.linalg.norm(dpos, axis=0) * 1000.0
    pos_rmse_mm = float(np.sqrt(np.mean(dpos ** 2)) * 1000.0)  # eBIP definition

    # --- orientation (diagnostic, axis direction on S²) ----------------------
    orient_deg = axis_direction_error_deg(pred[3:6].T, true[3:6].T,
                                          quotient_flip=quotient_flip)

    return {
        "pos_rmse_mm": pos_rmse_mm,
        "per_step_pos_err_mm": per_step_pos_err_mm,
        "pos_endpoint_err_mm": float(per_step_pos_err_mm[-1]),
        "orient_deg_mean": float(np.mean(orient_deg)),
        "orient_deg_per_step": orient_deg,
        "orient_deg_grasp": float(orient_deg[-1]),   # at handover endpoint
        "T": int(pred.shape[1]),
    }
