"""Calibration bag reader + signal-quality report (track D, stage C0).

Loads the observed-agent per-subject calibration capture (first bag:
``data/D1_pilot_Initial_Calibration/``, recorded 2026-07-29, n=1), splits it into the
six calibration steps by the writer stop/start gaps, and emits a per-step
per-body signal-quality report.  Sibling of ``experiments.dataset_fistbump`` —
same handling rules (scalar-last quats, gap-split segments), new schema.

Transport
---------
The bag is a rosbag2 *sqlite3* store (``*.db3``), NOT the mcap the track-C
readers consume, and the ``/observed_skeleton`` topic carries a **custom**
``hri_interfaces/msg/MocapObjects`` message whose Python package is not
installed on this offline machine.  So this reader talks to sqlite3 directly
and parses the CDR by hand (layout verified against
``ros2_ws/src/hri-interfaces/msg/MocapObjects.msg`` 2026-07-29)::

    std_msgs/Header      header      # int32 sec, uint32 nanosec, string frame_id
    string               system      # "vicon"
    int32                count
    int64                frame
    string[]             obj_names
    geometry_msgs/Pose[] obj_poses   # position xyz + quaternion (x,y,z,w) f64

Keeping the parse self-contained is deliberate: track-D invariants require a
result reproducible from the copied bag alone, months later, with no ROS
workspace built.  The robot streams (``/q_pos``, ``/t_ee``) were recorded
incidentally (stationary robot, full-capture code) and are ignored here.

Segmentation
------------
One continuous stream, writer stopped/started between steps → the six
calibration steps are isolated by time gaps (invariant 1: steps are keyed by
**index-in-order**, never by the estimated durations).  The gap-split is the
segmentation.
"""

from __future__ import annotations

import json
import sqlite3
import struct
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

# Observed-agent marker set (track-D dataset identity).  ``robot_top`` is the
# Vicon->robot-base registration anchor; carried through QC but not a body
# covariate.
BODIES = [
    "Hat_Observed", "Observed_Hand", "Observed_Torso",
    "Observed_UA", "Observed_LA", "robot_top",
]

# The six steps, in recorded order (invariant 1 — order IS the step metadata).
STEP_NAMES = [
    "static_hands_at_side",     # 1 · neutral reference + static noise floor
    "flat_fist_bump_height",    # 2 · self-selected fist covariate
    "shoulder_circumduction",   # 3 · functional shoulder centre
    "elbow_flexion_3planes",    # 4 · functional elbow centre + axis
    "pronation_supination",     # 5 · forearm long axis + roll coupling
    "reach_extension_3x",       # 6 · functional reach at plateau
]

GAP_THRESH_S = 0.3     # inter-message gap that marks a writer stop/start
SKELETON_TOPIC = "/observed_skeleton"


# --------------------------------------------------------------------------- #
# CDR parse                                                                    #
# --------------------------------------------------------------------------- #
def _parse_mocap_objects(b: bytes):
    """Parse one ``MocapObjects`` CDR blob → ``(t, {body: (pos3, quat4)})``.

    Little-endian CDR (encapsulation ``00 01 00 00``); alignment is relative to
    the start of the body (offset 4).  Quaternions are scalar-last ``(x,y,z,w)``
    exactly as stored — no conversion, scipy-native.
    """
    o = 4                                        # skip 4-byte encapsulation header

    def align(n, o):
        m = (o - 4) % n
        return o + (n - m if m else 0)

    sec = struct.unpack_from("<i", b, o)[0]; o += 4
    nsec = struct.unpack_from("<I", b, o)[0]; o += 4
    o = align(4, o); L = struct.unpack_from("<I", b, o)[0]; o += 4 + L   # frame_id
    o = align(4, o); L = struct.unpack_from("<I", b, o)[0]; o += 4 + L   # system
    o = align(4, o); o += 4                                              # count (unused)
    o = align(8, o); o += 8                                              # frame (unused)
    o = align(4, o); n = struct.unpack_from("<I", b, o)[0]; o += 4       # obj_names[]
    names = []
    for _ in range(n):
        o = align(4, o); L = struct.unpack_from("<I", b, o)[0]; o += 4
        names.append(b[o:o + L - 1].decode()); o += L
    o = align(4, o); m = struct.unpack_from("<I", b, o)[0]; o += 4       # obj_poses[]
    o = align(8, o)
    flat = struct.unpack_from("<%dd" % (7 * m), b, o)
    poses = {names[i]: (np.array(flat[i * 7:i * 7 + 3]),
                        np.array(flat[i * 7 + 3:i * 7 + 7])) for i in range(m)}
    return sec + nsec * 1e-9, poses


def _read_skeleton(db_path: str):
    """All ``/observed_skeleton`` messages → ``(t (N,), list[{body:(pos,quat)}])``."""
    con = sqlite3.connect(db_path)
    try:
        tid = con.execute(
            "SELECT id FROM topics WHERE name=?", (SKELETON_TOPIC,)).fetchone()[0]
        rows = con.execute(
            "SELECT data FROM messages WHERE topic_id=? ORDER BY timestamp", (tid,)
        ).fetchall()
    finally:
        con.close()
    ts, frames = [], []
    for (blob,) in rows:
        t, poses = _parse_mocap_objects(bytes(blob))
        ts.append(t)
        frames.append(poses)
    return np.asarray(ts), frames


# --------------------------------------------------------------------------- #
# Per-step container                                                          #
# --------------------------------------------------------------------------- #
@dataclass
class Step:
    """One calibration step: per-body pose streams on a shared clock.

    ``pos[body]`` is ``(T,3)`` with ``nan`` rows where the body was unlabelled;
    ``quat[body]`` is ``(T,4)`` scalar-last, ``nan`` where unlabelled.  Keeping
    the full-length nan-padded arrays (rather than dropping frames) preserves
    the shared time base across bodies for the fits.
    """
    index: int
    name: str
    t: np.ndarray                                    # (T,)
    pos: dict = field(default_factory=dict)          # body -> (T,3)
    quat: dict = field(default_factory=dict)         # body -> (T,4) xyzw

    @property
    def duration(self) -> float:
        return float(self.t[-1] - self.t[0])

    def labelled(self, body: str) -> np.ndarray:
        """Boolean ``(T,)`` — frames where ``body`` was tracked."""
        return ~np.isnan(self.pos[body][:, 0])

    def clean(self, body: str):
        """``(pos, quat)`` for the labelled frames of ``body`` only."""
        m = self.labelled(body)
        return self.pos[body][m], self.quat[body][m]


def load_calibration(db_path: str, gap_thresh: float = GAP_THRESH_S) -> list[Step]:
    """Read the bag and split into gap-delimited :class:`Step` s (in order)."""
    ts, frames = _read_skeleton(db_path)
    gaps = np.where(np.diff(ts) > gap_thresh)[0]
    bounds = [0, *(int(g) + 1 for g in gaps), len(ts)]
    steps = []
    for idx in range(len(bounds) - 1):
        a, b = bounds[idx], bounds[idx + 1]
        name = STEP_NAMES[idx] if idx < len(STEP_NAMES) else f"segment_{idx}"
        step = Step(index=idx, name=name, t=ts[a:b])
        T = b - a
        for body in BODIES:
            pos = np.full((T, 3), np.nan)
            quat = np.full((T, 4), np.nan)
            for j, fr in enumerate(frames[a:b]):
                if body in fr:
                    pos[j], quat[j] = fr[body]
            step.pos[body] = pos
            step.quat[body] = quat
        steps.append(step)
    return steps


# --------------------------------------------------------------------------- #
# Signal-quality report (stage C0 deliverable)                                #
# --------------------------------------------------------------------------- #
def _static_noise_floor(step: Step) -> dict:
    """Per-body pose jitter at rest (step 1): position sd (mm) and orientation
    sd (deg).  MocapObjects already carries Vicon's solved rigid-body pose (no
    per-marker residuals), so this is the pose-level noise floor every later
    residual is judged against."""
    from scipy.spatial.transform import Rotation as R
    out = {}
    for body in BODIES:
        pos, quat = step.clean(body)
        if len(pos) < 2:
            out[body] = None
            continue
        pos_sd_mm = float(np.linalg.norm(pos.std(axis=0)) * 1e3)
        rots = R.from_quat(quat)
        mean_rot = rots.mean()
        ang = np.degrees(np.linalg.norm((mean_rot.inv() * rots).as_rotvec(), axis=1))
        out[body] = {"pos_sd_mm": round(pos_sd_mm, 3),
                     "orient_sd_deg": round(float(ang.std()), 3)}
    return out


def qc_report(steps: list[Step]) -> dict:
    """Per-step per-body signal quality (labelled fraction, gaps, rate)."""
    rep = {"n_steps": len(steps), "steps": []}
    for step in steps:
        dt = np.diff(step.t)
        bodies = {}
        for body in BODIES:
            lab = step.labelled(body)
            # gaps *within* labelled coverage
            miss = ~lab
            n_gap = int(np.sum(np.diff(miss.astype(int)) == 1))
            max_gap = 0.0
            if miss.any():
                # longest contiguous missing run, in seconds
                idx = np.where(miss)[0]
                runs = np.split(idx, np.where(np.diff(idx) > 1)[0] + 1)
                max_gap = float(max(step.t[r[-1]] - step.t[r[0]] for r in runs))
            bodies[body] = {
                "labelled_frac": round(float(lab.mean()), 4),
                "n_dropout_gaps": n_gap,
                "max_gap_s": round(max_gap, 4),
            }
        rep["steps"].append({
            "index": step.index,
            "name": step.name,
            "n_frames": len(step.t),
            "duration_s": round(step.duration, 3),
            "rate_hz": round(float(1.0 / np.median(dt)), 1) if len(dt) else None,
            "bodies": bodies,
        })
    rep["static_noise_floor"] = _static_noise_floor(steps[0])
    return rep


def main(db_path: str, subject: str, out_dir: str = "notes/calibration"):
    steps = load_calibration(db_path)
    rep = qc_report(steps)
    rep["subject"] = subject
    rep["db_path"] = db_path
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    out = Path(out_dir) / f"{subject}_qc.json"
    out.write_text(json.dumps(rep, indent=2))
    print(f"wrote {out}")
    for s in rep["steps"]:
        worst = min(b["labelled_frac"] for b in s["bodies"].values())
        print(f"  [{s['index']}] {s['name']:24s} {s['duration_s']:5.1f}s "
              f"{s['rate_hz']:5.0f}Hz  min labelled={worst:.3f}")
    return rep


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="data/D1_pilot_Initial_Calibration/capture_1785342688_0.db3")
    ap.add_argument("--subject", default="D1_pilot_calib")
    args = ap.parse_args()
    main(args.db, args.subject)
