"""Windowed scoring for the D1 post-commit segment (track D).

Why this exists as a module rather than inline in one experiment
----------------------------------------------------------------
§31.3 / §32.2 promote **approach-window** figures to the headline (22.9 mm
trajectory, 29.9 mm at contact, `frac_err` 0.32, 83 ms synchrony) and retire the
whole-segment 11.3 mm, because the segment is ~79-83 % pre-approach hold where
the true displacement is ~0 and predicting ~0 is nearly free.  The numbers that
established that split were produced by a script that is **not in the repo**
(`notes/d1/D1_1_kmp_windows.json` has no generator), so they are not currently
reproducible.  Both the stall-pricing (Tier 0.2) and frame-ablation (Tier 0.3)
work orders are scored on the same windows, so the definition lives here once.

FROZEN DEFINITIONS (fixed before any Tier-0 result was computed)
----------------------------------------------------------------
* **Approach onset** = the first frame at which the *true* EE displacement from
  commit exceeds ``APPROACH_TOL_M`` (10 mm).  This reuses the threshold
  ``d1_kmp.evaluate`` already uses to locate the launch on training takes, so
  the hold/approach split and the ``sched`` comparator's trigger share one
  definition rather than drifting apart.  Realized ``frac_hold`` on the 60-take
  corpus: median 0.828, range 0.224-0.950.
* **hold window** = frames before that onset; **approach window** = onset to the
  end of the (contact-exclusive) segment.
* **Synchrony** = |t90(pred) - t90(true)| where t90 is the first time the
  displacement magnitude reaches 90 % of its final size.  Computed on the WHOLE
  segment: it is a timing statistic about when the motion happens, so windowing
  it on a window defined by when the motion happens would be circular.
* **frac_err** = model RMSE / commit-and-hold RMSE, per window.  Immune to the
  hold dilution because the hold cancels from numerator and denominator.

Standing rule this module enforces by construction: *draw null controls from the
window the statistic lives in* (§32.5).  ``true_*`` is the commit-and-hold error
in the SAME window as the model error it is divided by.

All lengths in millimetres, all times in milliseconds.
"""

from __future__ import annotations

import numpy as np

APPROACH_TOL_M = 0.010     # true |displacement| defining approach onset
T90_FRAC = 0.90            # synchrony reference level


def approach_onset(true: np.ndarray) -> int:
    """First index where the true displacement leaves the commit pose."""
    n = np.linalg.norm(true, axis=0)
    i = np.where(n > APPROACH_TOL_M)[0]
    return int(i[0]) if i.size else len(n) - 1


def t90(y: np.ndarray) -> int:
    """Index at which a displacement profile first reaches 90 % of its final size."""
    n = np.linalg.norm(y, axis=0)
    if n[-1] < 1e-9:
        return len(n) - 1
    i = np.where(n >= T90_FRAC * n[-1])[0]
    return int(i[0]) if i.size else len(n) - 1


def _rmse_mm(a: np.ndarray, b: np.ndarray) -> float:
    if a.shape[1] == 0:
        return float("nan")
    return float(np.sqrt(np.mean(np.sum((a - b) ** 2, axis=0))) * 1e3)


def score(pred: np.ndarray, true: np.ndarray, t: np.ndarray) -> dict:
    """Windowed scores for one held-out take.

    ``pred``/``true`` are (3, T) displacements from the commit pose, ``t`` the
    matching timestamps in seconds.  The commit-and-hold null (predict zero) is
    evaluated in each window and reported alongside, never absorbed.
    """
    j = approach_onset(true)
    zero = np.zeros_like(true)
    out = {
        "n_frames": int(true.shape[1]),
        "approach_onset_idx": j,
        "frac_hold": float(j / max(true.shape[1], 1)),
        # model error, per window
        "rmse_all_mm": _rmse_mm(pred, true),
        "rmse_hold_mm": _rmse_mm(pred[:, :j], true[:, :j]),
        "rmse_approach_mm": _rmse_mm(pred[:, j:], true[:, j:]),
        # commit-and-hold null, SAME windows
        "hold_all_mm": _rmse_mm(zero, true),
        "hold_hold_mm": _rmse_mm(zero[:, :j], true[:, :j]),
        "hold_approach_mm": _rmse_mm(zero[:, j:], true[:, j:]),
        # endpoint and timing
        "endpoint_mm": float(np.linalg.norm(pred[:, -1] - true[:, -1]) * 1e3),
        "sync_ms": float(abs(t[t90(pred)] - t[t90(true)]) * 1e3),
    }
    a = np.linalg.norm(pred, axis=0)
    b = np.linalg.norm(true, axis=0)
    out["shape_r"] = (0.0 if a.std() < 1e-12 or b.std() < 1e-12
                      else float(np.corrcoef(a, b)[0, 1]))
    for w in ("all", "hold", "approach"):
        out[f"frac_err_{w}"] = (out[f"rmse_{w}_mm"]
                                / max(out[f"hold_{w}_mm"], 1e-9))
    return out


def aggregate(rows: list[dict]) -> dict:
    """Median over held-out takes of every numeric field."""
    keys = [k for k in rows[0] if isinstance(rows[0][k], (int, float))]
    return {k: float(np.median([r[k] for r in rows])) for k in keys}


def header() -> str:
    return (f"  {'condition':26s} {'sync ms':>8s} {'appr mm':>8s} "
            f"{'frac_err':>9s} {'pos@c mm':>9s} {'shape r':>8s} {'all mm':>7s}")


def fmt(name: str, agg: dict) -> str:
    return (f"  {name:26s} {agg['sync_ms']:8.0f} {agg['rmse_approach_mm']:8.1f} "
            f"{agg['frac_err_approach']:9.3f} {agg['endpoint_mm']:9.1f} "
            f"{agg['shape_r']:8.3f} {agg['rmse_all_mm']:7.1f}")
