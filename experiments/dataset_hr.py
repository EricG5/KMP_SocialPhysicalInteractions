"""Loader for the HR deployment dataset (``data/02_07_2026/``).

This is the deployment-domain robot–human dataset (CLAUDE.md "Reactive-KMP
dataset (2026-07-02)"), **distinct from BH1/BH2**. Do NOT route it through the
eBIP ``build_trajectories`` / ``interaction_origin`` path.

Key differences handled here:

* **Frame** is ``lbr_link_0`` (robot base). Both hand and EE poses are already in
  base frame; there is no head stream, so ``interaction_origin`` is not
  constructible. We train in base frame.
* **Quaternions are scalar-last** ``(qx,qy,qz,qw)`` (ROS). We convert to
  angle-axis (rotvec) via SciPy (which is natively scalar-last) with hemisphere
  continuity, matching the rotvec convention the scorer expects.
* Rows are already async-joined, onset-trimmed and hand-smoothed by the export
  tool; each ``demo_id`` is one time-ordered set of correspondences.

**First model is position-input** (CLAUDE.md invariant): the hand *orientation*
channel is noise-dominated and is dropped here — it is neither an input nor a
target. Each returned demo is::

    (9, T) = [ hand_pos(0:3) | ee_pos(3:6) | ee_rotvec(6:9) ]

in metres / angle-axis radians, all in ``lbr_link_0``.
"""

from __future__ import annotations

import os

import numpy as np
from scipy.spatial.transform import Rotation as R

DATA_DIR = "/home/eric/Devel/kmp/data/02_07_2026"
DEFAULT_FILES = ["HR_Handover_2_demos", "HR_Handover_3_demos"]

# fixed CSV column indices (header:
# demo_id,source_segment,t,timestamp_ns,hand_x..hand_qw,ee_x..ee_qw)
_C_DEMO = 0
_C_HAND_POS = slice(4, 7)      # hand_x, hand_y, hand_z
_C_EE_POS = slice(11, 14)      # ee_x, ee_y, ee_z
_C_EE_QUAT = slice(14, 18)     # ee_qx, ee_qy, ee_qz, ee_qw  (scalar-last)


def _quat_to_rotvec_continuous(quat_xyzw: np.ndarray) -> np.ndarray:
    """Scalar-last quaternion track ``(T, 4)`` → hemisphere-continuous rotvec ``(T, 3)``.

    Flip each quaternion into the same hemisphere as its predecessor (kill the
    double-cover sign flips the tracker/FK can emit) BEFORE converting, so the
    resulting angle-axis track is continuous. (EE orientation is clean analytic
    FK, so this only guards the double cover, not tracker noise.)
    """
    q = np.asarray(quat_xyzw, dtype=float).copy()
    for t in range(1, len(q)):
        if np.dot(q[t], q[t - 1]) < 0.0:
            q[t] = -q[t]
    return R.from_quat(q).as_rotvec()


def _load_file(path: str) -> list[np.ndarray]:
    """One CSV → list of ``(9, T)`` demos, split on ``demo_id``, preserving order."""
    raw = np.loadtxt(path, delimiter=",", skiprows=1)
    demos = []
    for did in np.unique(raw[:, _C_DEMO]):
        rows = raw[raw[:, _C_DEMO] == did]                 # already time-ordered
        hand_pos = rows[:, _C_HAND_POS]                    # (T, 3)
        ee_pos = rows[:, _C_EE_POS]                        # (T, 3)
        ee_rotvec = _quat_to_rotvec_continuous(rows[:, _C_EE_QUAT])  # (T, 3)
        demo = np.vstack([hand_pos.T, ee_pos.T, ee_rotvec.T])       # (9, T)
        demos.append(demo)
    return demos


def load_hr(files: list[str] | None = None, *, data_dir: str = DATA_DIR,
            verbose: bool = False) -> list[np.ndarray]:
    """Pool the HR demos across files → flat list of ``(9, T)`` demos.

    Same receiver across both capture batches (confirmed 2026-07-02), so pooling
    is appropriate for LOO. Use :func:`load_hr_grouped` for the per-batch split.
    """
    files = DEFAULT_FILES if files is None else files
    demos = []
    for name in files:
        demos.extend(_load_file(os.path.join(data_dir, name + ".csv")))
    if verbose:
        Ts = [d.shape[1] for d in demos]
        print(f"HR: {len(demos)} demos (T median {int(np.median(Ts))}, "
              f"range {min(Ts)}–{max(Ts)})")
    return demos


def load_hr_grouped(files: list[str] | None = None, *, data_dir: str = DATA_DIR
                    ) -> dict[str, list[np.ndarray]]:
    """``{file_name: [demos]}`` — for the same-receiver batch-split robustness check."""
    files = DEFAULT_FILES if files is None else files
    return {name: _load_file(os.path.join(data_dir, name + ".csv")) for name in files}
