"""D1 interaction-corpus reader (track D) — demo bag → commit-relative demos.

Sibling of :mod:`experiments.dataset_fistbump` and
:mod:`experiments.dataset_fistbump_commitrel`; **neither is modified**, so every
prior track-C number stays reproducible.

What this bag is (CLAUDE.md, TRACK D — D1 INTERACTION CORPUS, as recorded):

* **Controlled-agent-led.** The robot reaches the commit pose under the DMP;
  the operator kinesthetically demonstrates **commit→contact only**.  Every take
  therefore *starts* at commit — the rest→commit traverse is not in the bag at
  all, so no filtering is needed to keep the DMP's segment out of the KMP's
  training set.
* **62 takes**, gap-split on ``/observed_skeleton`` writer stop/starts, 1:1 with
  ``/block_label`` (blocks A–F) and ``/commit_event``.  Block labels are read
  from the bag — block membership is never re-derived from the trajectories.
* Per-take metadata beyond the block letter (tempo, standoff level, exclusions)
  is **not in the bag**; it comes from ``notes/d1/d1_1_take_manifest.json``.

Frames — the one thing that is easy to get silently wrong
---------------------------------------------------------
The input side is Vicon and the output side is robot FK, and they are *different
coordinate systems*: raw, the fist and the EE never come within 580 mm of each
other.  They are joined by the AX=ZB registration
(``notes/d1/registration_1785276260_result.txt``, translation RMS 1.378 mm),
anchored on the ``robot_top`` marker body.

Everything here is expressed in the **robot base frame** ``lbr_link_0``, because
``/t_ee`` and ``/commit_event`` are already native there — so the 1 kHz FK is
never resampled *through* a transform, and only the mocap side is moved.
``robot_top`` is static to 0.3 mm across both D1 bags, so the Vicon→base
transform is a single static one taken from its mean pose.

Track-D invariant 3 stands regardless: the registration residual is an additive
output-side bias with no track-C analogue, and it is reported alongside model
error, never absorbed into it.

Handling rules inherited unchanged
----------------------------------
* Quaternions are **scalar-last** ``(x,y,z,w)`` throughout (track-C invariant 1).
* The near-π ``rotvec_canonical`` branch fix is mandatory on any Vicon
  orientation stream — applied via :func:`frames.commitrel.assemble12`.
* **Smooth the mocap channel only, never the FK** (track-B invariant): FK is
  analytic and sub-mm.  This reader does not smooth at all; it nearest-neighbour
  samples the 1 kHz EE onto the 240 Hz mocap clock (worst-case 0.5 ms).
* Training segment is **contact-EXCLUSIVE** (track-C invariant 3).
"""

from __future__ import annotations

import json
import sqlite3
import struct
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as R

from experiments.dataset_calibration import BODIES, _parse_mocap_objects

DEMO_BAG = "data/D1_1_Demos/D1_1_Demos_0.db3"
MANIFEST = "notes/d1/d1_1_take_manifest.json"
REGISTRATION = "notes/d1/registration_1785276260_result.txt"

GAP_THRESH_S = 0.3

# X = T_robot_top_lbr_link_0 — maps lbr_link_0 points into robot_top.
# Transcribed from REGISTRATION; a re-run of that calibration supersedes these.
REG_X_T = np.array([-0.201001, 0.126081, 0.060056])
REG_X_Q = np.array([-0.021219, -0.004231, 0.002890, 0.999762])   # xyzw
REG_RESIDUAL_MM = 1.378          # refined in-sample translation RMS
REG_RESIDUAL_DEG = 0.861

# Contact detection (track-C invariant 4: closest approach AND approach-velocity
# sign change, evaluated over a WINDOW — never a single sample).
CONTACT_WIN_S = 0.05
# The fist marker body's origin is not the skin surface, and the prop's contact
# face is not the flange, so closest approach bottoms out at a positive value.
# Measured on this session: 29–71 mm, median 52 mm.  A zero-crossing detector
# would never fire; this is the floor it is replaced by.
CONTACT_FLOOR_MAX_M = 0.12


# --------------------------------------------------------------------------- #
# bag reading                                                                  #
# --------------------------------------------------------------------------- #
def _rows(db, topic):
    con = sqlite3.connect(db)
    try:
        tid = con.execute("SELECT id FROM topics WHERE name=?", (topic,)).fetchone()[0]
        return con.execute(
            "SELECT timestamp,data FROM messages WHERE topic_id=? ORDER BY timestamp",
            (tid,)).fetchall()
    finally:
        con.close()


def _align(n, o):
    m = (o - 4) % n
    return o + (n - m if m else 0)


def _parse_string_msg(b: bytes) -> str:
    o = 4
    L = struct.unpack_from("<I", b, o)[0]
    return b[o + 4:o + 4 + L - 1].decode()


def _parse_stamped(b: bytes, n_strings: int) -> np.ndarray:
    """PoseStamped / TransformStamped → ``(7,)`` ``[xyz, qxyzw]``."""
    o = 4 + 8                                        # encapsulation + stamp
    for _ in range(n_strings):
        o = _align(4, o)
        L = struct.unpack_from("<I", b, o)[0]
        o += 4 + L
    o = _align(8, o)
    return np.array(struct.unpack_from("<7d", b, o))


# --------------------------------------------------------------------------- #
# registration                                                                 #
# --------------------------------------------------------------------------- #
def base_from_vicon(robot_top_pos: np.ndarray, robot_top_quat: np.ndarray):
    """Static Vicon→``lbr_link_0`` transform from the ``robot_top`` mean pose.

    ``p_vicon = T_vicon_rt · X · p_base`` (X from the AX=ZB calibration), so the
    inverse we want is ``(T_vicon_rt · X)^-1``.
    """
    R_rt = R.from_quat(robot_top_quat)
    R_vb = R_rt * R.from_quat(REG_X_Q)
    t_vb = robot_top_pos + R_rt.apply(REG_X_T)
    return R_vb.inv(), -R_vb.inv().apply(t_vb)       # (R_bv, t_bv)


# --------------------------------------------------------------------------- #
# contact cut                                                                  #
# --------------------------------------------------------------------------- #
def find_contact(sep_norm: np.ndarray, t: np.ndarray) -> tuple[int, dict]:
    """Contact index = closest approach, confirmed by an approach-velocity sign
    change over a window (never a single sample — impact ringing lives there).

    Returns ``(index, diagnostics)``.  ``index`` is the contact frame itself; the
    training cut is contact-EXCLUSIVE, so callers slice ``[:index]``.
    """
    k = int(np.argmin(sep_norm))
    dt = float(np.median(np.diff(t)))
    w = max(int(round(CONTACT_WIN_S / dt)), 2)
    pre = sep_norm[max(k - w, 0):k]
    post = sep_norm[k + 1:k + 1 + w]
    v_pre = float(np.mean(np.diff(pre))) / dt if pre.size > 1 else np.nan
    v_post = float(np.mean(np.diff(post))) / dt if post.size > 1 else np.nan
    diag = dict(
        min_sep_m=float(sep_norm[k]),
        t_contact_s=float(t[k] - t[0]),
        frac_of_take=float(k / max(len(sep_norm) - 1, 1)),
        approach_speed_mps=v_pre, separate_speed_mps=v_post,
        sign_change=bool(np.isfinite(v_pre) and np.isfinite(v_post)
                         and v_pre < 0 < v_post),
        floor_ok=bool(sep_norm[k] <= CONTACT_FLOOR_MAX_M),
    )
    return k, diag


# --------------------------------------------------------------------------- #
# loader                                                                       #
# --------------------------------------------------------------------------- #
def load_d1(db_path: str = DEMO_BAG, manifest_path: str = MANIFEST,
            apply_exclusions: bool = True, verbose: bool = False):
    """Load the D1 demo bag → ``(segs, meta)``.

    ``segs[i]`` carries the commit→contact (contact-exclusive) streams in the
    robot base frame: ``p_ctrl, q_ctrl`` (EE from FK) and ``p_obs, q_obs``
    (observed fist, registered), plus ``t``.  ``meta[i]`` carries the in-bag
    block label, the manifest fields, the commit pose, and the contact
    diagnostics.
    """
    sk = _rows(db_path, "/observed_skeleton")
    t_sk = np.array([r[0] for r in sk]) / 1e9
    ee = _rows(db_path, "/t_ee")
    t_ee = np.array([r[0] for r in ee]) / 1e9
    P_ee = np.array([_parse_stamped(bytes(r[1]), 2) for r in ee])
    labels = [_parse_string_msg(bytes(r[1])) for r in _rows(db_path, "/block_label")]
    commits = np.array([_parse_stamped(bytes(r[1]), 1)
                        for r in _rows(db_path, "/commit_event")])

    frames = [_parse_mocap_objects(bytes(r[1]))[1] for r in sk]

    # static registration from the whole-bag mean robot_top pose
    rt_p = np.array([f["robot_top"][0] for f in frames])
    rt_q = np.array([f["robot_top"][1] for f in frames])
    R_bv, t_bv = base_from_vicon(rt_p.mean(axis=0), R.from_quat(rt_q).mean().as_quat())
    rt_drift_mm = float(np.linalg.norm(rt_p.max(0) - rt_p.min(0)) * 1e3)

    # Gravity-up expressed in the BASE frame.  ADDITIVE (2026-08-04, Tier 1.2).
    # Vicon +Z is up; under this registration it lands on base +X (measured:
    # a head-above-hand offset of +0.78 m in Vicon appears as +0.77 m in base X).
    # Anything that says "horizontal" — the arrival metric's closing axis, the
    # commit back-off direction — needs this vector explicitly rather than
    # assuming +Z, which is the trap the COMMIT POSE note flags.
    up_base = R_bv.apply(np.array([0.0, 0.0, 1.0]))

    man = json.loads(Path(manifest_path).read_text()) if Path(manifest_path).exists() else None
    man_takes = {t["take_index"]: t for t in man["takes"]} if man else {}

    gaps = np.where(np.diff(t_sk) > GAP_THRESH_S)[0]
    bounds = [0, *(int(g) + 1 for g in gaps), len(t_sk)]

    segs, meta = [], []
    for i in range(len(bounds) - 1):
        a, b = bounds[i], bounds[i + 1]
        t = t_sk[a:b]
        mt = man_takes.get(i, {})
        if apply_exclusions and mt.get("exclude"):
            continue

        # observed fist → base frame; labelled fraction over the take
        lab = np.array([("Observed_Hand" in f) for f in frames[a:b]])
        p_obs_v = np.array([f["Observed_Hand"][0] if "Observed_Hand" in f
                            else (np.nan,) * 3 for f in frames[a:b]])
        q_obs_v = np.array([f["Observed_Hand"][1] if "Observed_Hand" in f
                            else (np.nan,) * 4 for f in frames[a:b]])
        p_obs = R_bv.apply(p_obs_v) + t_bv
        q_obs = (R_bv * R.from_quat(q_obs_v)).as_quat()

        # head + torso, same registration — ADDITIVE (2026-08-04, Tier 0.3).
        # These are in the bag but were never surfaced, which is what blocked the
        # torso-anchored arm of the owed 3-way input-frame test.  `demos12` and
        # every existing consumer are untouched: this only adds keys to `segs`.
        #
        # Both frames are kept deliberately.  ``interaction_origin`` is defined
        # as a floor-projected, yaw-only-about-global-+Z frame, and that is only
        # meaningful where +Z is up — which is the VICON frame.  In this bag's
        # base frame (``lbr_link_0``) the vertical is +X (Vicon +Z maps to base
        # +X under the registration), so building a "floor-projected, yaw about
        # +Z" origin from base-frame coordinates would silently produce a frame
        # about a horizontal axis.  Hence ``p_vicon_*``: origin construction runs
        # in Vicon, everything else stays in base.
        body_streams = {}
        for body in ("Hat_Observed", "Observed_Torso"):
            pv = np.array([f[body][0] if body in f else (np.nan,) * 3
                           for f in frames[a:b]])
            qv = np.array([f[body][1] if body in f else (np.nan,) * 4
                           for f in frames[a:b]])
            body_streams[f"p_{body}"] = R_bv.apply(pv) + t_bv
            body_streams[f"q_{body}"] = (R_bv * R.from_quat(qv)).as_quat()
            body_streams[f"p_vicon_{body}"] = pv
            body_streams[f"q_vicon_{body}"] = qv
        body_streams["p_vicon_Observed_Hand"] = p_obs_v
        body_streams["q_vicon_Observed_Hand"] = q_obs_v

        # 1 kHz FK → mocap clock, nearest sample (<=0.5 ms), never smoothed
        j = np.searchsorted(t_ee, t).clip(1, len(t_ee) - 1)
        j = np.where(np.abs(t_ee[j] - t) < np.abs(t_ee[j - 1] - t), j, j - 1)
        p_ctrl, q_ctrl = P_ee[j, :3], P_ee[j, 3:]

        sep = np.linalg.norm(p_obs - p_ctrl, axis=1)
        k, cdiag = find_contact(sep, t)
        if k < 5:                                    # degenerate: no approach
            cdiag["degenerate"] = True
            k = len(t) - 1

        per_body = {}
        for body in BODIES:
            per_body[body] = float(np.mean([body in f for f in frames[a:a + k]]))

        segs.append(dict(t=t[:k], p_ctrl=p_ctrl[:k], q_ctrl=q_ctrl[:k],
                         p_obs=p_obs[:k], q_obs=q_obs[:k],
                         **{key: v[:k] for key, v in body_streams.items()}))
        meta.append(dict(
            take_index=i, block=labels[i] if i < len(labels) else None,
            index_in_block=mt.get("index_in_block"),
            tempo=mt.get("tempo"), standoff_level=mt.get("standoff_level"),
            commit_pos=commits[i][:3], commit_quat=commits[i][3:],
            commit_offset_mm=mt.get("commit_offset_mm"),
            n_frames=int(k), duration_s=float(t[k - 1] - t[0]),
            contact=cdiag, labelled_frac=per_body,
            min_labelled_frac=float(min(per_body.values())),
            # ADDITIVE (2026-08-04, Tier 1.2).  The training segment is cut
            # contact-EXCLUSIVE at ``k``, so the contact frame itself is not in
            # ``segs`` — but the contact-surface calibration needs exactly that
            # frame (the ``Observed_Hand`` origin expressed in EE coordinates at
            # contact).  Surfacing it here keeps the cut, ``demos12`` and every
            # existing consumer untouched: this only adds a key to ``meta``.
            contact_state=dict(
                idx=int(k),
                t=float(t[k]) if k < len(t) else float(t[-1]),
                p_obs=p_obs[min(k, len(t) - 1)].copy(),
                p_ctrl=p_ctrl[min(k, len(t) - 1)].copy(),
                q_ctrl=q_ctrl[min(k, len(t) - 1)].copy(),
                q_obs=q_obs[min(k, len(t) - 1)].copy()),
            up_base=up_base.copy(),
            subject="D1_1"))

    if verbose:
        print(f"D1: {len(segs)} takes (robot_top drift {rt_drift_mm:.2f} mm, "
              f"registration residual {REG_RESIDUAL_MM} mm)")
    return segs, meta


def commit_frames(meta):
    """``(p0, R_base)`` per take — the commit pose *as commanded*.

    Unlike the track-C re-analysis, where the commit pose had to be reconstructed
    from a world-pinned CA reference, D1 records the commit pose the DMP was sent
    to, and the EE is measured to start each take within 1–2 mm of it.  Frame
    orientation is taken from that same commanded pose (constant across all 62
    takes), never from the observed fist's own orientation — the hand fixture
    carries donning and roll noise, and a frame built on it would propagate that
    into every output sample.
    """
    return [(m["commit_pos"], R.from_quat(m["commit_quat"]).as_matrix()) for m in meta]


def demos12(segs, meta):
    """``(12,T)`` commit-relative demos, layout
    ``[ctrl_pos | ctrl_rotvec | obs_pos | obs_rotvec]`` — identical to the
    track-C commit-relative export, so the scorers and the gate battery run
    unchanged."""
    from frames.commitrel import assemble12
    return [assemble12(s, p0, Rb) for s, (p0, Rb) in zip(segs, commit_frames(meta))]


def main() -> int:
    segs, meta = load_d1(verbose=True, apply_exclusions=False)
    by_block: dict[str, list] = {}
    for m in meta:
        by_block.setdefault(m["block"], []).append(m)
    print(f"\n{'blk':4s} {'n':>3s} {'dur_s':>7s} {'t_contact':>10s} "
          f"{'min_sep_mm':>11s} {'signchg':>8s} {'minlabel':>9s}")
    for b in sorted(by_block):
        ms = by_block[b]
        print(f"{b:4s} {len(ms):3d} "
              f"{np.median([m['duration_s'] for m in ms]):7.2f} "
              f"{np.median([m['contact']['t_contact_s'] for m in ms]):10.2f} "
              f"{np.median([m['contact']['min_sep_m'] for m in ms]) * 1e3:11.1f} "
              f"{sum(m['contact']['sign_change'] for m in ms):4d}/{len(ms):<3d} "
              f"{min(m['min_labelled_frac'] for m in ms):9.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
