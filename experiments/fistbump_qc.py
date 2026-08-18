"""Recording-quality analysis for the 2026-07-07 fist-bump Vicon capture
(FB_2026_07_07 + FB2_2026_07_07, rosbag2/mcap via the vicon bridge).

Implements the QC checklist of FISTBUMP_CAPTURE.md plus the track-C additions
in CLAUDE.md: take segmentation, rate/dropout audit, contact-window integrity,
export-time contact cut (windowed distance + closure-rate sign-change
conjunction), approach-onset definition, start-gate provenance, coupling
spot-check (launch-trigger distance), impact-ringing characterization,
session-boundary (pool-or-split) check, and within-session contact-orientation
spread (sigma_within input).

Quaternions from the bags are ROS scalar-last (x,y,z,w) and stay scalar-last
throughout this module. Nothing here touches the eBIP pipeline.

All decision thresholds are fixed below, before any output is inspected
(track-A invariant 5 discipline). The contact/onset detectors are PROVISIONAL
until validated against visual inspection of the per-take plots (the mandated
pilot step); the plots this script emits are that validation surface.

Run: python3 -m experiments.fistbump_qc
Outputs: notes/fistbump_qc/ (manifest.csv, manifest.json, summary + per-take
plots).
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field, asdict

import numpy as np

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import rosbag2_py
from rclpy.serialization import deserialize_message
from geometry_msgs.msg import TransformStamped
from std_msgs.msg import String

# ---------------------------------------------------------------- constants
BAGS = {
    "S1": "/home/eric/Devel/vicon_data/FB_2026_07_07",
    "S2": "/home/eric/Devel/vicon_data/FB2_2026_07_07",
}
# actual bridge topic names (bodies are *_Hand in this capture, roles per
# FISTBUMP_CAPTURE.md A1: Controlled_Hand = output fist, Observed_Hand = input
# fist, Hat_* per name)
T_CTRL = "/vicon/Controlled_Hand"
T_OBS = "/vicon/Observed_Hand"
T_HATC = "/vicon/Hat_Controlled"
T_HATO = "/vicon/Hat_Observed"
T_GATE = "/start_gate/status"

OUT_DIR = "/home/eric/Devel/kmp/notes/fistbump_qc"

# ---- thresholds (fixed before inspecting output; provisional pending the
# ---- pilot visual validation the plots provide)
GAP_SPLIT_S = 0.5          # recv-clock gap that separates takes
DT_NOMINAL_S = 1.0 / 240.0
DROPOUT_DT_S = 0.015       # >3 lost frames counts as a timing dropout
CONTACT_WIN_S = 0.15       # +/- window around contact for the integrity check
CONTACT_D_MAX = 0.20       # m; plate-to-plate closest approach must be below
PLATEAU_MARGIN_M = 0.010   # d < d_min + margin defines the contact dwell
CLOSURE_SMOOTH_S = 0.045   # boxcar for the closure-rate signal
SIGN_WIN_S = 0.06          # window each side of the plateau for the sign check
ONSET_V_CLOSE = -0.10      # m/s sustained closure defines approach onset
ONSET_SUSTAIN_S = 0.15
LAUNCH_DISP_M = 0.05       # controlled-fist displacement from start = launch
GATE_PREROLL_S = 0.5       # window at take start scored for gate green
PREROLL_MIN_S = 0.2        # approach onset earlier than this = no pre-roll
TAIL_MIN_S = 1.0           # required recording past contact
RING_WIN_S = 0.30          # post-contact window for ringing characterization
FROZEN_MIN_RUN = 2         # consecutive exactly-identical positions = frozen

# dataviz reference palette (light surface)
C_BLUE, C_AQUA, C_YELLOW, C_RED = "#2a78d6", "#1baf7a", "#eda100", "#e34948"
C_GRID, C_TEXT, C_MUTED = "#e8e8e4", "#1a1a19", "#6f6e66"


# ---------------------------------------------------------------- bag reading
def read_bag(path: str) -> dict:
    """Return {topic: dict(t, stamp, p, q)} for pose topics and
    {T_GATE: (t, [dict])}. Times are seconds; q is scalar-last (x,y,z,w)."""
    reader = rosbag2_py.SequentialReader()
    reader.open(rosbag2_py.StorageOptions(uri=path, storage_id="mcap"),
                rosbag2_py.ConverterOptions("", ""))
    rows: dict[str, list] = {}
    while reader.has_next():
        topic, raw, t_recv = reader.read_next()
        if topic == T_GATE:
            msg = deserialize_message(raw, String)
            rows.setdefault(topic, []).append((t_recv * 1e-9, json.loads(msg.data)))
        else:
            m = deserialize_message(raw, TransformStamped)
            tr, q = m.transform.translation, m.transform.rotation
            rows.setdefault(topic, []).append((
                t_recv * 1e-9,
                m.header.stamp.sec + m.header.stamp.nanosec * 1e-9,
                tr.x, tr.y, tr.z, q.x, q.y, q.z, q.w))
    out = {}
    for topic, lst in rows.items():
        if topic == T_GATE:
            out[topic] = (np.array([r[0] for r in lst]), [r[1] for r in lst])
        else:
            a = np.array(lst)
            out[topic] = dict(t=a[:, 0], stamp=a[:, 1], p=a[:, 2:5], q=a[:, 5:9])
    return out


def split_takes(t: np.ndarray) -> list[slice]:
    cuts = np.where(np.diff(t) > GAP_SPLIT_S)[0] + 1
    edges = [0, *cuts, len(t)]
    return [slice(a, b) for a, b in zip(edges[:-1], edges[1:])]


# ---------------------------------------------------------------- helpers
def boxcar(x: np.ndarray, n: int) -> np.ndarray:
    n = max(1, n | 1)
    k = np.ones(n) / n
    return np.convolve(x, k, mode="same")


def quat_angle_deg(q1: np.ndarray, q2: np.ndarray) -> float:
    """Geodesic angle between two scalar-last quaternions, degrees."""
    d = abs(float(np.dot(q1, q2)))
    return float(np.degrees(2.0 * np.arccos(min(1.0, d))))


def quat_rel(q_ref: np.ndarray, q: np.ndarray) -> np.ndarray:
    """q expressed relative to q_ref (both scalar-last): q_ref^-1 * q."""
    x1, y1, z1, w1 = -q_ref[0], -q_ref[1], -q_ref[2], q_ref[3]
    x2, y2, z2, w2 = q
    return np.array([
        w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
        w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
        w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2,
        w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
    ])


def quat_mean(qs: np.ndarray) -> np.ndarray:
    """Hemisphere-aligned eigenvector mean of scalar-last quaternions."""
    qs = qs.copy()
    for i in range(1, len(qs)):
        if np.dot(qs[i], qs[0]) < 0:
            qs[i] = -qs[i]
    w, v = np.linalg.eigh(qs.T @ qs)
    m = v[:, -1]
    return m / np.linalg.norm(m)


def frozen_runs(p: np.ndarray) -> int:
    """Samples inside runs of >=FROZEN_MIN_RUN exactly-identical positions
    (the bridge's repeat-last-pose occlusion signature)."""
    same = np.all(p[1:] == p[:-1], axis=1)
    count, run = 0, 0
    for s in same:
        run = run + 1 if s else 0
        if run >= FROZEN_MIN_RUN - 1:
            count += 1
    return count


# ---------------------------------------------------------------- per-take QC
@dataclass
class TakeQC:
    session: str
    take: int            # global index across both bags, in recording order
    t0: float            # bag-relative start (s, receive clock)
    duration_s: float
    n_samples: int
    dt_median_ms: float
    dt_max_ms: float
    dropouts: int        # dt > DROPOUT_DT_S anywhere in take
    frozen_ctrl: int     # frozen-position samples (whole take)
    frozen_obs: int
    dropout_times: list = field(default_factory=list)  # take-relative s
    dropouts_in_segment: int = 0   # inside onset -> contact-window end
    contact_found: bool = False
    contact_t: float = np.nan      # take-relative s, FIRST touch (plateau entry)
    dwell_s: float = np.nan        # contact-plateau duration
    d_min_mm: float = np.nan
    contact_window_ok: bool = False
    contact_window_issue: str = ""
    tail_after_contact_s: float = np.nan
    onset_t: float = np.nan        # approach onset, take-relative s
    approach_dur_s: float = np.nan
    peak_closure_mps: float = np.nan
    launch_dist_m: float = np.nan  # inter-fist distance at controlled launch
    gate_valid: bool = False
    gate_green_frac: float = np.nan
    gate_e_pos_mm: float = np.nan
    gate_e_ang_deg: float = np.nan
    ring_rms_mm: float = np.nan    # post-contact high-freq residual, ctrl fist
    ring_ratio: float = np.nan     # vs pre-onset baseline
    status: str = "clean"          # clean | warn | reject
    clean: bool = False
    reject_reasons: list = field(default_factory=list)
    warn_reasons: list = field(default_factory=list)
    # non-manifest extras used by summary stages
    q_ctrl_contact: np.ndarray | None = None
    q_rel_contact: np.ndarray | None = None
    p_ctrl_start: np.ndarray | None = None
    p_ctrl_contact: np.ndarray | None = None


def analyze_take(session: str, idx: int, tk: dict, gate_t, gate_msgs) -> TakeQC:
    t = tk["t"] - tk["t"][0]
    pc, po = tk["p_ctrl"], tk["p_obs"]
    dt = np.diff(t)
    qc = TakeQC(
        session=session, take=idx, t0=float(tk["t"][0]),
        duration_s=float(t[-1]), n_samples=len(t),
        dt_median_ms=float(np.median(dt) * 1e3),
        dt_max_ms=float(dt.max() * 1e3),
        dropouts=int(np.sum(dt > DROPOUT_DT_S)),
        frozen_ctrl=frozen_runs(pc), frozen_obs=frozen_runs(po),
    )

    # inter-fist distance + smoothed closure rate
    d = np.linalg.norm(pc - po, axis=1)
    fs = 1.0 / np.median(dt)
    v = boxcar(np.gradient(d, t), int(CLOSURE_SMOOTH_S * fs))
    qc.dropout_times = [round(float(t[k]), 2)
                        for k in np.where(dt > DROPOUT_DT_S)[0]]

    # ---- contact = FIRST touch: entry into the contact-dwell plateau around
    # ---- the closest approach, with approach-before / retreat-after checked
    # ---- around the PLATEAU (the fists dwell at contact, so closure rate is
    # ---- ~0 on both sides of the argmin itself)
    i_min = int(np.argmin(d))
    in_plateau = d < d[i_min] + PLATEAU_MARGIN_M
    i0 = i_min
    while i0 > 0 and in_plateau[i0 - 1]:
        i0 -= 1
    i1 = i_min
    while i1 < len(d) - 1 and in_plateau[i1 + 1]:
        i1 += 1
    w = int(SIGN_WIN_S * fs)
    pre = v[max(0, i0 - w):i0]
    post = v[i1 + 1:i1 + 1 + w]
    sign_ok = len(pre) > 0 and len(post) > 0 and np.mean(pre) < 0 < np.mean(post)
    qc.d_min_mm = float(d[i_min] * 1e3)
    qc.contact_found = bool(sign_ok and d[i_min] < CONTACT_D_MAX)
    if not qc.contact_found:
        qc.reject_reasons.append(
            f"no contact (d_min={qc.d_min_mm:.0f}mm, sign_ok={sign_ok})")
    else:
        i_c = i0  # contact index = plateau entry (first touch)
        qc.contact_t = float(t[i_c])
        qc.dwell_s = float(t[i1] - t[i0])
        qc.tail_after_contact_s = float(t[-1] - t[i_c])
        if qc.tail_after_contact_s < TAIL_MIN_S:
            qc.reject_reasons.append(
                f"tail {qc.tail_after_contact_s:.2f}s < {TAIL_MIN_S}s")

        # contact-window integrity: timing + frozen frames on both fists
        m = (t >= t[i_c] - CONTACT_WIN_S) & (t <= t[i_c] + CONTACT_WIN_S)
        issues = []
        if np.any(np.diff(t[m]) > DROPOUT_DT_S):
            issues.append(f"dt>{DROPOUT_DT_S*1e3:.0f}ms in window")
        for name, p in (("ctrl", pc[m]), ("obs", po[m])):
            fr = frozen_runs(p)
            if fr:
                issues.append(f"{fr} frozen {name} samples in window")
        qc.contact_window_ok = not issues
        qc.contact_window_issue = "; ".join(issues)
        if issues:
            qc.reject_reasons.append("contact-window: " + qc.contact_window_issue)

        # ---- approach onset: start of the last sustained-closing run that
        # ---- reaches contact (approach stage, not the raise)
        ns = int(ONSET_SUSTAIN_S * fs)
        closing = v < ONSET_V_CLOSE
        i_on = None
        run_end = None
        for j in range(i_c, -1, -1):
            if closing[j]:
                run_end = j
                break
        if run_end is not None:
            j = run_end
            while j > 0 and closing[j - 1]:
                j -= 1
            if run_end - j + 1 >= ns:
                i_on = j
        if i_on is not None:
            qc.onset_t = float(t[i_on])
            qc.approach_dur_s = float(t[i_c] - t[i_on])
            qc.peak_closure_mps = float(-v[i_on:i_c + 1].min())
            if qc.onset_t < PREROLL_MIN_S:
                qc.warn_reasons.append(
                    f"no pre-roll (onset at {qc.onset_t:.2f}s)")
            qc.dropouts_in_segment = int(sum(
                qc.onset_t <= td <= qc.contact_t + CONTACT_WIN_S
                for td in qc.dropout_times))
        else:
            qc.reject_reasons.append("no sustained approach onset found")

        # ---- coupling: controlled launch vs observed distance
        disp = np.linalg.norm(pc - pc[:int(0.2 * fs)].mean(axis=0), axis=1)
        lau = np.where(disp > LAUNCH_DISP_M)[0]
        lau = lau[lau <= i_c]
        if len(lau):
            qc.launch_dist_m = float(d[lau[0]])

        # ---- impact ringing on the controlled fist (characterize only);
        # ---- center + trim filter-length edges to avoid convolution artifacts
        nf = int(0.08 * fs) | 1
        mr = (t >= t[i_c]) & (t <= t[i_c] + RING_WIN_S)
        mb = t <= (qc.onset_t if np.isfinite(qc.onset_t) else t[i_c] - 1.0)

        def hp_rms(seg: np.ndarray) -> float:
            res = np.column_stack(
                [seg[:, k] - seg[:, k].mean() -
                 boxcar(seg[:, k] - seg[:, k].mean(), nf) for k in range(3)])
            res = res[nf // 2:-(nf // 2)]
            return float(np.sqrt((np.linalg.norm(res, axis=1) ** 2).mean()) * 1e3)

        if mr.sum() > 2 * nf and mb.sum() > 2 * nf:
            qc.ring_rms_mm = hp_rms(pc[mr])
            base = hp_rms(pc[mb])
            qc.ring_ratio = qc.ring_rms_mm / base if base > 0 else np.nan

        # poses for boundary / sigma_within stages (at first touch)
        qc.p_ctrl_start = pc[:int(0.2 * fs)].mean(axis=0)
        qc.p_ctrl_contact = pc[i_c]
        qc.q_ctrl_contact = tk["q_ctrl"][i_c]
        qc.q_rel_contact = quat_rel(tk["q_obs"][i_c], tk["q_ctrl"][i_c])

    # ---- start gate during pre-roll
    mg = (gate_t >= tk["t"][0]) & (gate_t <= tk["t"][0] + GATE_PREROLL_S)
    msgs = [gate_msgs[k] for k in np.where(mg)[0]]
    if msgs:
        qc.gate_valid = bool(all(m.get("valid", False) for m in msgs))
        qc.gate_green_frac = float(np.mean([m.get("green", False) for m in msgs]))
        qc.gate_e_pos_mm = float(np.median([m["e_pos"] for m in msgs]) * 1e3)
        qc.gate_e_ang_deg = float(np.median([m["e_ang_deg"] for m in msgs]))
        if qc.gate_green_frac < 0.5:
            qc.reject_reasons.append(
                f"gate not green at start ({qc.gate_green_frac:.0%})")
    else:
        qc.reject_reasons.append("no gate messages in pre-roll")

    # dropouts outside the contact window are a warn, not a reject — the
    # checklist hard bar is the contact window (contact_window_ok covers it)
    if qc.dropouts:
        qc.warn_reasons.append(
            f"{qc.dropouts} timing dropout(s) at t={qc.dropout_times}"
            + (f", {qc.dropouts_in_segment} inside training segment"
               if qc.dropouts_in_segment else ""))
    if 0.5 <= qc.gate_green_frac < 1.0:
        qc.warn_reasons.append(f"gate green only {qc.gate_green_frac:.0%}")

    qc.status = ("reject" if qc.reject_reasons
                 else "warn" if qc.warn_reasons else "clean")
    qc.clean = qc.status == "clean"
    return qc


# ---------------------------------------------------------------- plotting
def plot_take(qc: TakeQC, tk: dict, path: str):
    t = tk["t"] - tk["t"][0]
    pc, po = tk["p_ctrl"], tk["p_obs"]
    d = np.linalg.norm(pc - po, axis=1)
    fs = 1.0 / np.median(np.diff(t))
    v = boxcar(np.gradient(d, t), int(CLOSURE_SMOOTH_S * fs))

    fig, axes = plt.subplots(2, 1, figsize=(9, 5.4), sharex=True)
    fig.patch.set_facecolor("white")
    ax = axes[0]
    ax.plot(t, d * 1e3, color=C_BLUE, lw=1.6)
    ax.set_ylabel("inter-fist distance (mm)", color=C_TEXT)
    ax2 = axes[1]
    ax2.plot(t, v, color=C_AQUA, lw=1.6)
    ax2.axhline(0, color=C_MUTED, lw=0.8)
    ax2.axhline(ONSET_V_CLOSE, color=C_MUTED, lw=0.8, ls=":")
    ax2.set_ylabel("closure rate (m/s)", color=C_TEXT)
    ax2.set_xlabel("take time (s)", color=C_TEXT)
    for a in axes:
        a.grid(color=C_GRID, lw=0.7)
        a.set_axisbelow(True)
        for s in ("top", "right"):
            a.spines[s].set_visible(False)
        if np.isfinite(qc.contact_t):
            a.axvline(qc.contact_t, color=C_RED, lw=1.4)
        if np.isfinite(qc.onset_t):
            a.axvline(qc.onset_t, color=C_YELLOW, lw=1.4)
    if np.isfinite(qc.contact_t):
        axes[0].annotate("contact", (qc.contact_t, axes[0].get_ylim()[1]),
                         color=C_RED, fontsize=9, ha="left", va="top",
                         xytext=(3, -2), textcoords="offset points")
    if np.isfinite(qc.onset_t):
        axes[0].annotate("onset", (qc.onset_t, axes[0].get_ylim()[1]),
                         color="#a97400", fontsize=9, ha="right", va="top",
                         xytext=(-3, -2), textcoords="offset points")
    status = qc.status.upper()
    if qc.reject_reasons or qc.warn_reasons:
        status += ": " + "; ".join(qc.reject_reasons + qc.warn_reasons)
    fig.suptitle(f"{qc.session} take {qc.take}  —  {status}",
                 fontsize=10, color=C_TEXT)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def plot_summary(takes: list[TakeQC], path: str):
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.5))
    fig.patch.set_facecolor("white")
    col = {"S1": C_BLUE, "S2": C_AQUA}

    ax = axes[0, 0]  # coupling spot-check
    for s in ("S1", "S2"):
        xs = [q.take for q in takes if q.session == s and np.isfinite(q.launch_dist_m)]
        ys = [q.launch_dist_m for q in takes if q.session == s and np.isfinite(q.launch_dist_m)]
        ax.scatter(xs, ys, s=42, color=col[s], label=f"{s}")
    ax.set_title("coupling: inter-fist distance at controlled launch", fontsize=10)
    ax.set_xlabel("take"); ax.set_ylabel("distance (m)")

    ax = axes[0, 1]  # gate residuals at take start
    for s in ("S1", "S2"):
        xs = [q.take for q in takes if q.session == s and np.isfinite(q.gate_e_pos_mm)]
        ys = [q.gate_e_pos_mm for q in takes if q.session == s and np.isfinite(q.gate_e_pos_mm)]
        ax.scatter(xs, ys, s=42, color=col[s])
    ax.set_title("start-gate position residual at take start", fontsize=10)
    ax.set_xlabel("take"); ax.set_ylabel("e_pos (mm)")

    ax = axes[1, 0]  # tempo proxy
    for s in ("S1", "S2"):
        xs = [q.take for q in takes if q.session == s and np.isfinite(q.peak_closure_mps)]
        ys = [q.peak_closure_mps for q in takes if q.session == s and np.isfinite(q.peak_closure_mps)]
        ax.scatter(xs, ys, s=42, color=col[s])
    ax.set_title("tempo proxy: peak closure speed", fontsize=10)
    ax.set_xlabel("take"); ax.set_ylabel("peak closure (m/s)")

    ax = axes[1, 1]  # contact orientation spread vs pooled mean
    qs = [q for q in takes if q.q_rel_contact is not None]
    if qs:
        qm = quat_mean(np.array([q.q_rel_contact for q in qs]))
        for s in ("S1", "S2"):
            xs = [q.take for q in qs if q.session == s]
            ys = [quat_angle_deg(q.q_rel_contact, qm) for q in qs if q.session == s]
            ax.scatter(xs, ys, s=42, color=col[s])
    ax.set_title("contact rel-orientation vs pooled mean", fontsize=10)
    ax.set_xlabel("take"); ax.set_ylabel("angle (deg)")

    for a in axes.flat:
        a.grid(color=C_GRID, lw=0.7); a.set_axisbelow(True)
        for sp in ("top", "right"):
            a.spines[sp].set_visible(False)
    axes[0, 0].legend(frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


# ---------------------------------------------------------------- main
def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    takes: list[TakeQC] = []
    idx = 0
    for session, path in BAGS.items():
        data = read_bag(path)
        gate_t, gate_msgs = data[T_GATE]
        for sl in split_takes(data[T_CTRL]["t"]):
            tk = dict(
                t=data[T_CTRL]["t"][sl],
                p_ctrl=data[T_CTRL]["p"][sl], q_ctrl=data[T_CTRL]["q"][sl],
                p_obs=data[T_OBS]["p"][sl], q_obs=data[T_OBS]["q"][sl],
            )
            qc = analyze_take(session, idx, tk, gate_t, gate_msgs)
            takes.append(qc)
            plot_take(qc, tk, f"{OUT_DIR}/take_{idx:02d}_{session}.png")
            idx += 1

    # ---------------- session-boundary check (pool-or-split)
    def stats(vals):
        v = np.array([x for x in vals if np.isfinite(x)])
        return (v.mean(), v.std(), len(v)) if len(v) else (np.nan, np.nan, 0)

    print("\n=== per-take manifest ===")
    for q in takes:
        notes = "; ".join(q.reject_reasons + q.warn_reasons)
        print(f"  {q.session} t{q.take:02d} {q.status.upper():6s} "
              f"dur={q.duration_s:5.1f}s dtmax={q.dt_max_ms:5.1f}ms "
              f"dmin={q.d_min_mm:6.1f}mm contact@{q.contact_t:5.2f}s "
              f"dwell={q.dwell_s:4.2f}s onset@{q.onset_t:5.2f}s "
              f"peak={q.peak_closure_mps:4.2f}m/s "
              f"launch_d={q.launch_dist_m:5.3f}m gate={q.gate_green_frac:4.0%} "
              f"e_pos={q.gate_e_pos_mm:4.1f}mm ring={q.ring_rms_mm:5.2f}mm "
              f"(x{q.ring_ratio:4.1f})"
              + (f"  <- {notes}" if notes else ""))

    print("\n=== session-boundary check (S1 vs S2) ===")
    for name, get in [
        ("gate e_pos (mm)", lambda q: q.gate_e_pos_mm),
        ("gate e_ang (deg)", lambda q: q.gate_e_ang_deg),
        ("launch distance (m)", lambda q: q.launch_dist_m),
    ]:
        m1, s1, n1 = stats([get(q) for q in takes if q.session == "S1"])
        m2, s2, n2 = stats([get(q) for q in takes if q.session == "S2"])
        sep = abs(m2 - m1) / max(1e-9, np.sqrt((s1 ** 2 + s2 ** 2) / 2))
        print(f"  {name:22s} S1 {m1:7.2f}±{s1:5.2f} (n={n1})   "
              f"S2 {m2:7.2f}±{s2:5.2f} (n={n2})   step={sep:.2f}σ")

    qs1 = [q for q in takes if q.session == "S1" and q.q_ctrl_contact is not None]
    qs2 = [q for q in takes if q.session == "S2" and q.q_ctrl_contact is not None]
    if qs1 and qs2:
        for label, attr in [("ctrl contact quat (world)", "q_ctrl_contact"),
                            ("rel contact quat (obs frame)", "q_rel_contact")]:
            m1 = quat_mean(np.array([getattr(q, attr) for q in qs1]))
            m2 = quat_mean(np.array([getattr(q, attr) for q in qs2]))
            d1 = [quat_angle_deg(getattr(q, attr), m1) for q in qs1]
            d2 = [quat_angle_deg(getattr(q, attr), m2) for q in qs2]
            print(f"  {label:28s} S1 spread {np.mean(d1):.2f}° (n={len(d1)})  "
                  f"S2 spread {np.mean(d2):.2f}° (n={len(d2)})  "
                  f"S1→S2 mean offset {quat_angle_deg(m1, m2):.2f}°")
        p1 = np.array([q.p_ctrl_contact for q in qs1])
        p2 = np.array([q.p_ctrl_contact for q in qs2])
        print(f"  ctrl contact position       S1→S2 mean offset "
              f"{np.linalg.norm(p1.mean(0) - p2.mean(0)) * 1e3:.1f} mm "
              f"(S1 std {p1.std(0).max() * 1e3:.1f}, S2 std {p2.std(0).max() * 1e3:.1f})")

    # ---------------- sigma_within (per session, usable = clean + warn takes)
    print("\n=== contact-orientation spread (sigma_within input, usable takes) ===")
    for s in ("S1", "S2"):
        qs = np.array([q.q_rel_contact for q in takes
                       if q.session == s and q.status != "reject"
                       and q.q_rel_contact is not None])
        if len(qs) >= 3:
            qm = quat_mean(qs)
            angs = [quat_angle_deg(q, qm) for q in qs]
            print(f"  {s}: n={len(qs)}  mean dev {np.mean(angs):.2f}°  "
                  f"std {np.std(angs):.2f}°  max {np.max(angs):.2f}°  "
                  f"2*(mean+std) ~ {2 * (np.mean(angs) + np.std(angs)):.1f}°")

    counts = {s: sum(q.status == s for q in takes)
              for s in ("clean", "warn", "reject")}
    print(f"\n=== verdict inputs ===\n  takes: {len(takes)}  {counts}")

    plot_summary(takes, f"{OUT_DIR}/summary.png")

    # manifest files
    drop = {"q_ctrl_contact", "q_rel_contact", "p_ctrl_start", "p_ctrl_contact"}
    rows = []
    for q in takes:
        d = {k: v for k, v in asdict(q).items() if k not in drop}
        d["reject_reasons"] = "; ".join(q.reject_reasons)
        d["warn_reasons"] = "; ".join(q.warn_reasons)
        d["dropout_times"] = str(q.dropout_times)
        rows.append(d)
    with open(f"{OUT_DIR}/manifest.json", "w") as f:
        json.dump(rows, f, indent=1, default=str)
    import csv
    with open(f"{OUT_DIR}/manifest.csv", "w", newline="") as f:
        wcsv = csv.DictWriter(f, fieldnames=rows[0].keys())
        wcsv.writeheader()
        wcsv.writerows(rows)
    print(f"  outputs -> {OUT_DIR}/")


if __name__ == "__main__":
    main()
