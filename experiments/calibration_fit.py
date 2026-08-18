"""Functional joint-centre / segment fits for the OA calibration (track D, C1)
and the per-subject artifact (C2).

Runs in **dependency order** so a failure localizes (track-D C1 spec):

  1. torso frame validation (invariant 2)      -> gates the shoulder fit
  2. elbow hinge (UA->LA, torso-INDEPENDENT)   -> the code validator
  3. shoulder sphere (UA in torso frame)       -> conditional on (1)
  4. forearm long axis + fist-roll coupling
  5. segment lengths + functional reach
  6. task covariates (head height, fist pose)

Everything here is **offline covariate extraction, NOT enrollment**
(track-D invariant 4): the outputs drive recruitment spanning / standoff
sizing and serve as the cross-user analysis axis — none is ever a runtime
model input.  Reads the bag through :mod:`experiments.dataset_calibration`;
reuses ``interaction_origin`` from :mod:`experiments.dataset_fistbump` for the
step-2 fist covariate.

Acceptance gates (frozen BEFORE scoring — track-D "Acceptance gates"):
  * torso is 6-DoF with stable orientation across step 3        (pass/fail)
  * elbow hinge residual <= 5 mm ; axis agreement <= 5 deg
  * shoulder split-half centre disagreement <= 10 mm
  * functional reach sd over 3 reps <= 10 mm (and <= 10% of recruit span)
  * static noise floor consistent with track C ; no step dropout
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy.signal import find_peaks
from scipy.spatial.transform import Rotation as R

from experiments.dataset_calibration import BODIES, load_calibration, qc_report
from experiments.dataset_fistbump import interaction_origin

# Frozen acceptance thresholds (track-D "Acceptance gates").
GATE = dict(
    elbow_residual_mm=5.0,
    elbow_axis_agree_deg=5.0,
    shoulder_splithalf_mm=10.0,
    reach_sd_mm=10.0,
    torso_static_orient_sd_deg=2.0,   # "stable orientation" operationalized
)
MARKER_SET_VERSION = "OA-v1-2026-07-29"   # torso + UA + LA + hand + head + robot_top


# --------------------------------------------------------------------------- #
# small geometry helpers                                                      #
# --------------------------------------------------------------------------- #
def _mats(quat):
    """(T,4) scalar-last -> (T,3,3)."""
    return R.from_quat(quat).as_matrix()


def _rotation_axis(rots: R, min_disp_deg: float = 30.0) -> tuple[np.ndarray, float, float]:
    """Dominant rotation axis of a single-DoF motion (hinge / roll).

    Returns ``(axis unit(3), dispersion_deg, rom_deg)`` where dispersion is the
    magnitude-weighted rms angular spread about the fitted axis (small => a
    clean single-axis motion) and rom is the peak angular displacement.

    Robust construction: for a fixed-axis motion ``rel(t) = Rot(axis, phi(t)) o
    R0``, the displacement from the least-rotated (reference) frame is
    ``rel(t) o rel(ref)^-1 = Rot(axis, phi(t)-phi_ref)``, whose rotation vector
    is **parallel to axis** for every frame.  So PCA those displacement
    rotvecs, not the frame-to-frame increments: at 240 Hz the per-frame
    increment (~0.2 deg) sits below the ~0.3 deg orientation noise floor and
    gives a noise-dominated axis, whereas the accumulated displacement reaches
    tens of degrees and is noise-robust.  Low-displacement frames (direction
    ill-defined) are dropped by ``min_disp_deg`` and the PCA is weighted by
    displacement magnitude.
    """
    ref = rots[int(np.argmin(rots.magnitude()))].inv()
    dv = (rots * ref).as_rotvec()                          # ~ phi(t)*axis
    phi = np.linalg.norm(dv, axis=1)
    keep = np.degrees(phi) > min_disp_deg
    if keep.sum() < 5:                                     # thin motion: relax
        keep = np.degrees(phi) > max(5.0, np.degrees(phi.max()) * 0.5)
    if keep.sum() < 3:
        return np.array([0, 0, 1.0]), float("nan"), float(np.degrees(phi.max()))
    v, w = dv[keep], phi[keep]
    vn = v / np.linalg.norm(v, axis=1, keepdims=True)
    refv = vn[np.argmax(w)]
    vn[vn @ refv < 0] *= -1                                # fold to a hemisphere
    axis = np.linalg.eigh((vn * w[:, None]).T @ vn)[1][:, -1]
    if axis @ refv < 0:
        axis = -axis
    off = np.degrees(np.arccos(np.clip(np.abs(vn @ axis), -1, 1)))
    disp = float(np.sqrt(np.average(off ** 2, weights=w)))
    return axis, disp, float(np.degrees(phi.max()))


def _score_joint(Rp, tp, Rd, td):
    """SCoRE functional joint centre: a point fixed in both proximal (p) and
    distal (d) segments.  Solve ``[Rp | -Rd][cp; cd] = td - tp`` (LSQ).

    Returns ``(centre_world (T,3), cp(3), cd(3), residual_mm)`` where residual
    is the rms disagreement between the two segments' reconstruction of the
    shared point.
    """
    T = len(Rp)
    A = np.zeros((3 * T, 6))
    b = np.zeros(3 * T)
    A[:, :3] = Rp.reshape(-1, 3)
    A[:, 3:] = -Rd.reshape(-1, 3)
    b[:] = (td - tp).reshape(-1)
    x, *_ = np.linalg.lstsq(A, b, rcond=None)
    cp, cd = x[:3], x[3:]
    wp = np.einsum("tij,j->ti", Rp, cp) + tp
    wd = np.einsum("tij,j->ti", Rd, cd) + td
    resid_mm = float(np.sqrt(np.mean(np.sum((wp - wd) ** 2, axis=1))) * 1e3)
    return 0.5 * (wp + wd), cp, cd, resid_mm


def _sphere_fit(pts):
    """Algebraic sphere fit. Returns ``(centre(3), radius, residual_mm, cone_deg)``."""
    x, y, z = pts.T
    A = np.c_[2 * x, 2 * y, 2 * z, np.ones(len(x))]
    f = x ** 2 + y ** 2 + z ** 2
    c0, c1, c2, d = np.linalg.lstsq(A, f, rcond=None)[0]
    centre = np.array([c0, c1, c2])
    radius = float(np.sqrt(d + centre @ centre))
    r_i = np.linalg.norm(pts - centre, axis=1)
    resid_mm = float(np.std(r_i - radius) * 1e3)
    dirs = (pts - centre) / r_i[:, None]
    mean_dir = dirs.mean(0); mean_dir /= np.linalg.norm(mean_dir)
    cone_deg = float(np.degrees(np.arccos(np.clip(dirs @ mean_dir, -1, 1))).max())
    return centre, radius, resid_mm, cone_deg


# --------------------------------------------------------------------------- #
# 1. torso frame validation (invariant 2)                                     #
# --------------------------------------------------------------------------- #
def fit_torso(steps) -> dict:
    static, sweep = steps[0], steps[2]
    _, q_s = static.clean("Observed_Torso")
    rs = R.from_quat(q_s)
    static_sd = float(np.degrees((rs.mean().inv() * rs).magnitude().std()))

    p_w, q_w = sweep.clean("Observed_Torso")
    rw = R.from_quat(q_w)
    # trunk orientation excursion during the shoulder sweep (should stay small)
    orient_range = float(np.degrees((rw.mean().inv() * rw).magnitude().max()))
    pos_range_mm = float(np.linalg.norm(p_w.max(0) - p_w.min(0)) * 1e3)
    # Hat yaw range as an independent upper bound on trunk rotation
    _, qh = sweep.clean("Hat_Observed")
    yaw = R.from_quat(qh).as_euler("zyx")[:, 0]
    yaw_range = float(np.degrees(np.ptp(np.unwrap(yaw))))

    is_6dof = static_sd <= GATE["torso_static_orient_sd_deg"]
    return dict(
        is_6dof=bool(is_6dof),
        static_orient_sd_deg=round(static_sd, 3),
        orient_range_during_sweep_deg=round(orient_range, 2),
        trunk_pos_excursion_mm=round(pos_range_mm, 1),
        hat_yaw_range_deg=round(yaw_range, 2),
        gate_pass=bool(is_6dof),
    )


# --------------------------------------------------------------------------- #
# 2. elbow hinge (UA -> LA) — torso-independent code validator                #
# --------------------------------------------------------------------------- #
def fit_elbow(steps) -> dict:
    step = steps[3]
    p_ua, q_ua = step.clean("Observed_UA")
    p_la, q_la = step.clean("Observed_LA")
    Rua, Rla = _mats(q_ua), _mats(q_la)
    centre_w, cp, cd, resid = _score_joint(Rua, p_ua, Rla, p_la)

    # hinge axis from the UA->LA relative rotation, in the UA frame
    rel = R.from_matrix(np.einsum("tji,tjk->tik", Rua, Rla))
    axis_full, disp, rom = _rotation_axis(rel)

    # axis agreement across the flexion cycles (the "3 planes"): segment at the
    # extension troughs, fit each cycle, and compare only the CLEAN single-axis
    # cycles (per-cycle dispersion small) so the number reflects real
    # plane-to-plane axis wander, not a mis-split segment.  A large clean-cycle
    # spread is upper-arm-cluster soft-tissue artifact, not fit noise.
    cyc_fits = [(_rotation_axis(rel[a:b])) for a, b in _flexion_cycles(rel)]
    clean = [ax for ax, d, rr in cyc_fits if d < 8.0]
    agree = _max_pairwise_angle(clean)

    return dict(
        centre_world_mean=[round(v, 4) for v in centre_w.mean(0)],
        hinge_axis_ua=[round(v, 4) for v in axis_full],
        fit_residual_mm=round(resid, 3),
        axis_dispersion_deg=round(disp, 2),
        flexion_rom_deg=round(rom, 1),
        axis_agreement_across_planes_deg=round(agree, 2),
        n_cycles_found=len(cyc_fits),
        n_clean_cycles=len(clean),
        per_cycle=[dict(rom_deg=round(rr, 1), disp_deg=round(d, 2),
                        axis=[round(v, 3) for v in ax]) for ax, d, rr in cyc_fits],
        gate_pass=bool(resid <= GATE["elbow_residual_mm"]
                       and agree <= GATE["elbow_axis_agree_deg"]),
        _centre_w=centre_w,           # kept for segment lengths
    )


# --------------------------------------------------------------------------- #
# 3. shoulder sphere (UA in torso frame) — conditional on torso 6-DoF         #
# --------------------------------------------------------------------------- #
def fit_shoulder(steps) -> dict:
    step = steps[2]
    p_ua, _ = step.clean("Observed_UA")
    p_to, q_to = step.clean("Observed_Torso")
    Rto = _mats(q_to)
    # UA cluster origin expressed in the (moving) torso frame
    ua_in_torso = np.einsum("tji,tj->ti", Rto, p_ua - p_to)

    centre, radius, resid, cone = _sphere_fit(ua_in_torso)
    # split-half refit stability (primary gate) — more telling than residual
    h = len(ua_in_torso) // 2
    c1 = _sphere_fit(ua_in_torso[:h])[0]
    c2 = _sphere_fit(ua_in_torso[h:])[0]
    splithalf_mm = float(np.linalg.norm(c1 - c2) * 1e3)

    # centre back in world per-frame (fixed offset in torso coords)
    centre_w = np.einsum("tij,j->ti", Rto, centre) + p_to
    return dict(
        centre_in_torso=[round(v, 4) for v in centre],
        radius_m=round(radius, 4),
        sphere_fit_residual_mm=round(resid, 3),
        swept_cone_deg=round(cone, 1),
        split_half_disagreement_mm=round(splithalf_mm, 2),
        gate_pass=bool(splithalf_mm <= GATE["shoulder_splithalf_mm"]),
        _centre_w=centre_w,
    )


# --------------------------------------------------------------------------- #
# 4. forearm long axis + fist-roll coupling                                   #
# --------------------------------------------------------------------------- #
def fit_forearm(steps) -> dict:
    step = steps[4]
    _, q_ua = step.clean("Observed_UA")
    _, q_la = step.clean("Observed_LA")
    _, q_hd = step.clean("Observed_Hand")
    Rua = _mats(q_ua)
    rel_la = R.from_matrix(np.einsum("tji,tjk->tik", Rua, _mats(q_la)))
    long_axis, disp, swept = _rotation_axis(rel_la)

    # fist-roll-per-forearm-roll: cumulative roll of hand vs forearm about the
    # forearm long axis, in the UA frame.  slope ~1 => hand follows the forearm.
    rel_hd = R.from_matrix(np.einsum("tji,tjk->tik", Rua, _mats(q_hd)))
    fa_roll = _cum_roll(rel_la, long_axis)
    hd_roll = _cum_roll(rel_hd, long_axis)
    if np.ptp(fa_roll) > np.deg2rad(5):
        slope = float(np.polyfit(fa_roll, hd_roll, 1)[0])
    else:
        slope = float("nan")
    return dict(
        long_axis_ua=[round(v, 4) for v in long_axis],
        axis_dispersion_deg=round(disp, 2),
        swept_roll_deg=round(swept, 1),
        fist_roll_coupling=round(slope, 3),
    )


# --------------------------------------------------------------------------- #
# 5. segment lengths + functional reach                                       #
# --------------------------------------------------------------------------- #
def fit_segments(steps, shoulder, elbow) -> dict:
    # upper arm / forearm from the elbow-flexion step (both centres available)
    step = steps[3]
    p_hand, _ = step.clean("Observed_Hand")
    p_to, q_to = step.clean("Observed_Torso")
    Rto = _mats(q_to)
    sh_w = np.einsum("tij,j->ti", Rto, np.array(shoulder["centre_in_torso"])) + p_to
    el_w = elbow["_centre_w"]
    upper = float(np.mean(np.linalg.norm(sh_w - el_w, axis=1)))
    fore = float(np.mean(np.linalg.norm(el_w - p_hand, axis=1)))

    # functional reach at the 3 extension plateaus (step 6)
    ext = steps[5]
    p_hand6, _ = ext.clean("Observed_Hand")
    p_to6, q_to6 = ext.clean("Observed_Torso")
    sh6 = np.einsum("tij,j->ti", _mats(q_to6),
                    np.array(shoulder["centre_in_torso"])) + p_to6
    reach_sig = np.linalg.norm(sh6 - p_hand6, axis=1)
    plats = _plateaus(reach_sig, n=3)
    reach_vals = [float(reach_sig[a:b].max()) for a, b in plats]
    return dict(
        upper_arm_len_m=round(upper, 4),
        forearm_len_m=round(fore, 4),
        functional_reach_per_rep_m=[round(v, 4) for v in reach_vals],
        functional_reach_mean_m=round(float(np.mean(reach_vals)), 4),
        functional_reach_sd_mm=round(float(np.std(reach_vals) * 1e3), 2),
        n_reps_found=len(reach_vals),
        gate_pass=bool(np.std(reach_vals) * 1e3 <= GATE["reach_sd_mm"]),
    )


# --------------------------------------------------------------------------- #
# 6. task covariates (steps 1, 2)                                             #
# --------------------------------------------------------------------------- #
def fit_covariates(steps) -> dict:
    static = steps[0]
    p_head, _ = static.clean("Hat_Observed")
    head_h = float(np.median(p_head[:, 2]))         # parity: head_height_m

    fist = steps[1]
    p_hd, q_hd = fist.clean("Observed_Hand")
    p_ho, q_ho = fist.clean("Hat_Observed")
    fist_h = float(np.median(p_hd[:, 2]))
    # fist pose in interaction_origin (frozen from the head at step-2 onset)
    p0, Rb = interaction_origin(p_ho[0], q_ho[0])
    fist_pos_origin = (np.median(p_hd, axis=0) - p0) @ Rb
    fist_quat_origin = (R.from_matrix(Rb).inv()
                        * R.from_quat(np.median(q_hd, axis=0)
                                      / np.linalg.norm(np.median(q_hd, axis=0)))).as_quat()
    return dict(
        head_height_m=round(head_h, 4),
        fist_bump_height_m=round(fist_h, 4),
        fist_pos_in_origin_m=[round(v, 4) for v in fist_pos_origin],
        fist_quat_in_origin_xyzw=[round(v, 4) for v in fist_quat_origin],
    )


# --------------------------------------------------------------------------- #
# signal segmentation helpers                                                 #
# --------------------------------------------------------------------------- #
def _flexion_cycles(rel: R, min_rom_deg: float = 30.0):
    """Segment a hinge motion into individual flexion cycles.

    Splits the displacement-from-most-extended-frame angle at its extension
    troughs and returns the ``(a, b)`` spans whose ROM exceeds ``min_rom_deg``
    (partial reps / holds are dropped).  Each returned span is a single-plane
    flex/extend, so per-span axis fits expose plane-to-plane disagreement.
    """
    ref = rel[int(np.argmin(rel.magnitude()))].inv()
    phi = np.degrees((rel * ref).magnitude())
    troughs, _ = find_peaks(-phi, distance=max(15, len(phi) // 16),
                            prominence=0.25 * np.ptp(phi))
    bounds = [0, *troughs.tolist(), len(phi)]
    spans = [(bounds[i], bounds[i + 1]) for i in range(len(bounds) - 1)]
    return [(a, b) for a, b in spans if b - a > 10 and np.ptp(phi[a:b]) > min_rom_deg]


def _split_cycles(sig, n):
    """Segment a flexion/roll magnitude signal into ~n cycles by its peaks."""
    sig = np.asarray(sig)
    if len(sig) < 6:
        return [(0, len(sig))]
    pk, _ = find_peaks(sig, distance=max(3, len(sig) // (n * 3)),
                       prominence=0.2 * np.ptp(sig))
    if len(pk) < 2:
        # fall back to even thirds
        e = np.linspace(0, len(sig), n + 1).astype(int)
        return [(e[i], e[i + 1]) for i in range(n)]
    bounds = [0, *((pk[:-1] + pk[1:]) // 2), len(sig)]
    return [(bounds[i], bounds[i + 1]) for i in range(len(bounds) - 1)]


def _plateaus(sig, n):
    """Find the n extension plateaus (local maxima) of a distance signal."""
    sig = np.asarray(sig)
    pk, _ = find_peaks(sig, distance=max(3, len(sig) // (n * 3)),
                       prominence=0.3 * np.ptp(sig))
    if len(pk) < n:
        pk = np.argsort(sig)[-n:]
    pk = np.sort(pk)[:n] if len(pk) >= n else pk
    w = max(2, len(sig) // 40)
    return [(max(0, p - w), min(len(sig), p + w)) for p in pk]


def _cum_roll(rots: R, axis):
    """Cumulative signed rotation about ``axis`` (rad), unwrapped."""
    dr = (rots[:-1].inv() * rots[1:]).as_rotvec() @ axis
    return np.concatenate([[0], np.cumsum(dr)])


def _max_pairwise_angle(axes):
    if len(axes) < 2:
        return float("nan")
    m = 0.0
    for i in range(len(axes)):
        for j in range(i + 1, len(axes)):
            a = np.degrees(np.arccos(np.clip(abs(axes[i] @ axes[j]), -1, 1)))
            m = max(m, a)
    return m


# --------------------------------------------------------------------------- #
# driver -> C2 artifact                                                       #
# --------------------------------------------------------------------------- #
def _instrumented_arm(steps) -> dict:
    """Which arm carries the UA/LA/hand clusters — LEFT or RIGHT.

    Not cosmetic.  The pilot bag and the D1_1 bag turned out to instrument
    *opposite* arms, and nothing in the artifact said so: the sign flips that
    produced (``shoulder_centre_in_torso`` y, ``fist_pos_in_origin`` x) read as
    a frame bug until the arm side is known.  Recorded so a future comparison
    across sessions cannot silently mirror one of them.

    Side is read from the upper-arm cluster's lateral offset from the torso
    origin at rest, expressed in the torso frame, with the torso's lateral axis
    resolved against world up and the subject's own facing (the fist held out
    at bump height, step 2) — so it does not assume a torso axis convention.
    """
    s1, s2 = steps[0], steps[1]
    tp, tq = s1.clean("Observed_Torso")
    T, TR = tp.mean(axis=0), R.from_quat(tq).mean()
    fwd = TR.inv().apply(s2.clean("Observed_Hand")[0].mean(axis=0) - T)   # forward-ish
    up = TR.inv().apply(np.array([0.0, 0.0, 1.0]))                        # world up in torso fr
    fwd = fwd - up * float(fwd @ up)
    left = np.cross(up, fwd)                                              # subject's left
    left /= np.linalg.norm(left)
    ua = TR.inv().apply(s1.clean("Observed_UA")[0].mean(axis=0) - T)
    lat = float(ua @ left)
    return {"side": "left" if lat > 0 else "right",
            "ua_lateral_offset_mm": round(lat * 1e3, 1),
            "basis": "UA-at-rest lateral offset vs subject-left from torso up x facing"}


def run(db_path: str, subject: str, session: str | None = None,
        donning_id: str = "d1", out_dir: str = "notes/calibration") -> dict:
    steps = load_calibration(db_path)
    qc = qc_report(steps)

    torso = fit_torso(steps)
    elbow = fit_elbow(steps)
    shoulder = fit_shoulder(steps)
    forearm = fit_forearm(steps)
    segments = fit_segments(steps, shoulder, elbow)
    cov = fit_covariates(steps)

    for d in (elbow, shoulder):                       # strip non-serializable
        d.pop("_centre_w", None)

    # Identity is READ FROM THE BAG, never defaulted: the pilot run hardcoded
    # session/date, so the D1_1 artifact silently claimed to be the pilot's.
    session = session or Path(db_path).parent.name
    date = datetime.fromtimestamp(float(steps[0].t[0]), timezone.utc).date().isoformat()

    art = dict(
        subject_id=subject, session=session, donning_id=donning_id,
        date=date, instrumented_arm=_instrumented_arm(steps),
        marker_set_version=MARKER_SET_VERSION,
        torso_frame=torso, elbow=elbow, shoulder=shoulder, forearm=forearm,
        segments=segments, task_covariates=cov,
        qc=dict(static_noise_floor=qc["static_noise_floor"],
                per_step={s["name"]: {"duration_s": s["duration_s"],
                                      "rate_hz": s["rate_hz"],
                                      "min_labelled": min(b["labelled_frac"]
                                                          for b in s["bodies"].values())}
                          for s in qc["steps"]}),
        gates=GATE,
    )
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    out = Path(out_dir) / f"{subject}_subject_calibration.json"
    out.write_text(json.dumps(art, indent=2))
    _print_summary(art, out)
    return art


def _print_summary(a, out):
    g = lambda ok: "PASS" if ok else "FAIL"
    print(f"\nwrote {out}\n")
    t = a["torso_frame"]
    print(f"torso 6-DoF        : {g(t['gate_pass'])}  "
          f"static_sd={t['static_orient_sd_deg']}deg  "
          f"sweep_range={t['orient_range_during_sweep_deg']}deg")
    e = a["elbow"]
    print(f"elbow hinge        : {g(e['gate_pass'])}  "
          f"resid={e['fit_residual_mm']}mm  "
          f"axis_agree={e['axis_agreement_across_planes_deg']}deg  "
          f"disp={e['axis_dispersion_deg']}deg  rom={e['flexion_rom_deg']}deg  "
          f"cycles={e['n_cycles_found']}")
    s = a["shoulder"]
    print(f"shoulder centre    : {g(s['gate_pass'])}  "
          f"split_half={s['split_half_disagreement_mm']}mm  "
          f"resid={s['sphere_fit_residual_mm']}mm  cone={s['swept_cone_deg']}deg")
    se = a["segments"]
    print(f"functional reach   : {g(se['gate_pass'])}  "
          f"mean={se['functional_reach_mean_m']}m  "
          f"sd={se['functional_reach_sd_mm']}mm  "
          f"reps={se['functional_reach_per_rep_m']}")
    print(f"segments           : upper_arm={se['upper_arm_len_m']}m  "
          f"forearm={se['forearm_len_m']}m")
    f = a["forearm"]
    print(f"forearm/roll       : long_axis_disp={f['axis_dispersion_deg']}deg  "
          f"fist_roll_coupling={f['fist_roll_coupling']}")
    c = a["task_covariates"]
    print(f"covariates         : head_h={c['head_height_m']}m  "
          f"fist_h={c['fist_bump_height_m']}m")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="data/D1_pilot_Initial_Calibration/capture_1785342688_0.db3")
    ap.add_argument("--subject", default="D1_pilot_calib")
    ap.add_argument("--session", default=None)
    ap.add_argument("--donning", default="d1")
    args = ap.parse_args()
    run(args.db, args.subject, session=args.session, donning_id=args.donning)
