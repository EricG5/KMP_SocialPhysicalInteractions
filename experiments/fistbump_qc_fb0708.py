"""QC driver for the FB_2026_07_08 capture (first session recorded to the
NEXT_CAPTURE_SESSION.md protocol; participant pair per the 07-08 run sheet).

Reuses the pilot detectors from experiments.fistbump_qc unchanged, with the
two protocol-driven adaptations that session introduced:

1. Take 0 is the static contact-pose check (fists in contact throughout, no
   approach/retreat) — labeled ``static_check`` in the manifest and routed to
   a hold/sweep plot instead of the contact detectors (which cannot fire on
   it). Observed structure: hold 0-15 s, controlled-agent solo roll sweep
   ~15.5-19.5 s, observed-agent solo sweep ~20-24 s.
2. The pilot gate criterion (green in the first 0.5 s of the take) tests the
   wrong window under the new writer discipline (writer starts BEFORE the
   raise, hand still at rest). Replaced by: gate must reach a green dwell of
   >= 0.5 s somewhere between take start and approach onset (reject if never
   green before onset, warn if the dwell is shorter).

Manual override encoded here (2026-07-08 session log): take 13's Observed_Hand
plate lost a marker at/just after contact — post-contact angular steps up to
36 deg/frame, and d_min = 39 mm sits ~3 sigma below the pre-break cluster, so
the solve is suspect AT the contact frame; rejected even though the automated
detectors pass it (the breakdown starts just past the plateau-entry cut).

The ~23 s recording pause after take 13 (marker fix) is a session boundary:
takes 1-13 = subsession "pre", 14-22 = "post". Contact d_min steps +16 mm,
relative contact orientation +11.6 deg, launch distance +76 mm across it —
sigma_within must pool within subsessions only.

Run: python3 -m experiments.fistbump_qc_fb0708
Outputs: notes/fistbump_qc/FB_2026_07_08/ (manifest.csv/json, per-take plots,
take-0 static plot, take-13 forensics plot, console boundary/sigma report).
"""

from __future__ import annotations

import csv
import json
import os
from dataclasses import asdict

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from experiments.fistbump_qc import (
    read_bag, split_takes, analyze_take, plot_take, boxcar,
    quat_rel, quat_mean, quat_angle_deg,
    T_CTRL, T_OBS, T_GATE,
    C_BLUE, C_AQUA, C_RED, C_GRID,
)

BAG = "/home/eric/Devel/vicon_data/FB_2026_07_08"
SESSION = "FB3"                      # third bag overall (pilot = S1/S2)
OUT_DIR = "/home/eric/Devel/kmp/notes/fistbump_qc/FB_2026_07_08"
STATIC_TAKE = 0
MARKER_LOSS_TAKE = 13                # manual reject, see module docstring
BOUNDARY_AFTER_TAKE = 13             # marker-fix pause splits subsessions
GATE_DWELL_MIN_S = 0.5


def ang_speed_deg_s(q: np.ndarray, t: np.ndarray) -> np.ndarray:
    dots = np.abs(np.sum(q[1:] * q[:-1], axis=1)).clip(0, 1)
    return boxcar(np.degrees(2 * np.arccos(dots)) / np.diff(t), 121)


def gate_before_onset(gate_t, green, t_start, t_onset_abs):
    """(green_frac, longest_green_dwell_s) between take start and onset."""
    m = (gate_t >= t_start) & (gate_t <= t_onset_abs)
    if not m.any():
        return np.nan, 0.0
    g = green[m]
    best = run = 0
    for x in g:
        run = run + 1 if x else 0
        best = max(best, run)
    dt = float(np.median(np.diff(gate_t[m]))) if m.sum() > 1 else 0.0
    return float(g.mean()), best * dt


def fb3_rescore(qc, tk, gate_t, green):
    """Apply the FB_2026_07_08 session adaptations to a pilot-detector TakeQC
    in place: onset-anchored gate criterion (new writer discipline) and the
    take-13 manual marker-loss reject. Import this wherever FB3 takes are
    scored (loader, static-check analysis) so status logic lives once."""
    qc.reject_reasons = [r for r in qc.reject_reasons
                         if not r.startswith(("gate", "no gate"))]
    qc.warn_reasons = [r for r in qc.warn_reasons if not r.startswith("gate")]
    if np.isfinite(qc.onset_t):
        frac, dwell = gate_before_onset(
            gate_t, green, tk["t"][0], tk["t"][0] + qc.onset_t)
        qc.gate_green_frac = frac
        qc.gate_valid = dwell > 0
        if dwell == 0:
            qc.reject_reasons.append("gate never green before onset")
        elif dwell < GATE_DWELL_MIN_S:
            qc.warn_reasons.append(
                f"gate green dwell before onset only {dwell:.2f}s")
    if qc.take == MARKER_LOSS_TAKE:
        qc.reject_reasons.append(
            "MANUAL: marker fell off Observed_Hand plate at/just after "
            "contact (post-contact ang steps to 36deg/frame; d_min 39mm "
            "~3sigma below pre-break cluster => solve suspect at contact)")
    qc.status = ("reject" if qc.reject_reasons
                 else "warn" if qc.warn_reasons else "clean")
    qc.clean = qc.status == "clean"
    return qc


def plot_static(tk: dict, path: str):
    t = tk["t"] - tk["t"][0]
    qrel = np.array([quat_rel(qo, qc)
                     for qo, qc in zip(tk["q_obs"], tk["q_ctrl"])])
    qm = quat_mean(qrel[t < 5.0])
    dev = np.array([quat_angle_deg(q, qm) for q in qrel])
    fig, axes = plt.subplots(2, 1, figsize=(9, 5.4), sharex=True)
    axes[0].plot(t, dev, color=C_BLUE, lw=1.2)
    axes[0].set_ylabel("rel-orient dev vs hold mean (deg)")
    axes[1].plot(t[1:], ang_speed_deg_s(tk["q_ctrl"], t), color=C_RED,
                 lw=1.2, label="controlled")
    axes[1].plot(t[1:], ang_speed_deg_s(tk["q_obs"], t), color=C_AQUA,
                 lw=1.2, label="observed")
    axes[1].set_ylabel("body angular speed (deg/s)")
    axes[1].set_xlabel("take time (s)")
    axes[1].legend(frameon=False)
    for a in axes:
        a.grid(color=C_GRID, lw=0.7)
        a.set_axisbelow(True)
    fig.suptitle("FB_2026_07_08 take 0 — static contact-pose check",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def plot_forensics(tk: dict, contact_t: float, path: str):
    t = tk["t"] - tk["t"][0]
    d = np.linalg.norm(tk["p_ctrl"] - tk["p_obs"], axis=1)
    fig, axes = plt.subplots(3, 1, figsize=(9, 7), sharex=True)
    axes[0].plot(t, d * 1e3, color=C_BLUE, lw=1.4)
    axes[0].set_ylabel("inter-fist d (mm)")
    for name, p, c in (("ctrl", tk["p_ctrl"], C_RED),
                       ("obs", tk["p_obs"], C_AQUA)):
        axes[1].plot(t[1:], np.linalg.norm(np.diff(p, axis=0), axis=1) * 1e3,
                     color=c, lw=1.0, label=name)
    axes[1].set_ylabel("pos step (mm/frame)")
    axes[1].legend(frameon=False)
    for name, q, c in (("ctrl", tk["q_ctrl"], C_RED),
                       ("obs", tk["q_obs"], C_AQUA)):
        dots = np.abs(np.sum(q[1:] * q[:-1], axis=1)).clip(0, 1)
        axes[2].plot(t[1:], np.degrees(2 * np.arccos(dots)), color=c, lw=1.0)
    axes[2].set_ylabel("ang step (deg/frame)")
    axes[2].set_xlabel("take time (s)")
    for a in axes:
        a.grid(color=C_GRID, lw=0.7)
        a.set_axisbelow(True)
        a.axvline(contact_t, color=C_RED, lw=1.2, ls="--")
    fig.suptitle("take 13 forensics — steps per frame, contact dashed",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    data = read_bag(BAG)
    gate_t, gate_msgs = data[T_GATE]
    green = np.array([m.get("green", False) for m in gate_msgs])
    t_all = data[T_CTRL]["t"]
    sls = split_takes(t_all)

    def take_dict(sl):
        return dict(
            t=t_all[sl],
            p_ctrl=data[T_CTRL]["p"][sl], q_ctrl=data[T_CTRL]["q"][sl],
            p_obs=data[T_OBS]["p"][sl], q_obs=data[T_OBS]["q"][sl])

    rows, takes = [], []
    tk0 = take_dict(sls[STATIC_TAKE])
    plot_static(tk0, f"{OUT_DIR}/take_00_static.png")
    rows.append(dict(
        session=SESSION, take=STATIC_TAKE, label="static_check",
        t0=float(tk0["t"][0]),
        duration_s=float(tk0["t"][-1] - tk0["t"][0]),
        n_samples=len(tk0["t"]), status="static_check", clean=False,
        subsession="pre",
        notes=("hold 0-15s (rel dev <3.3deg); ctrl solo sweep ~15.5-19.5s "
               "(dev to 46deg); obs solo sweep ~20-24s (dev to 32deg); "
               "route to static contact-pose analysis, NOT auto-reject")))

    for i, sl in enumerate(sls):
        if i == STATIC_TAKE:
            continue
        tk = take_dict(sl)
        qc = analyze_take(SESSION, i, tk, gate_t, gate_msgs)
        fb3_rescore(qc, tk, gate_t, green)
        if i == MARKER_LOSS_TAKE:
            plot_forensics(tk, qc.contact_t, f"{OUT_DIR}/take_13_forensics.png")
        takes.append(qc)
        plot_take(qc, tk, f"{OUT_DIR}/take_{i:02d}.png")

        d = {k: v for k, v in asdict(qc).items()
             if k not in {"q_ctrl_contact", "q_rel_contact",
                          "p_ctrl_start", "p_ctrl_contact"}}
        d["label"] = "dynamic"
        d["subsession"] = "pre" if i <= BOUNDARY_AFTER_TAKE else "post"
        d["reject_reasons"] = "; ".join(qc.reject_reasons)
        d["warn_reasons"] = "; ".join(qc.warn_reasons)
        d["dropout_times"] = str(qc.dropout_times)
        rows.append(d)

        notes = "; ".join(qc.reject_reasons + qc.warn_reasons)
        print(f"  t{i:02d} {qc.status.upper():6s} dur={qc.duration_s:5.1f}s "
              f"dmin={qc.d_min_mm:5.1f}mm contact@{qc.contact_t:5.2f}s "
              f"onset@{qc.onset_t:5.2f}s peak={qc.peak_closure_mps:4.2f}m/s "
              f"launch_d={qc.launch_dist_m:5.3f}m"
              + (f"  <- {notes}" if notes else ""))

    # ---------------- subsession boundary check (marker-fix pause)
    pre = [q for q in takes if q.take <= BOUNDARY_AFTER_TAKE
           and q.q_rel_contact is not None and q.take != MARKER_LOSS_TAKE]
    post = [q for q in takes if q.take > BOUNDARY_AFTER_TAKE
            and q.q_rel_contact is not None]
    print("\n=== boundary check: pre (takes 1-12) vs post (14-22) ===")
    for label, attr in [("ctrl contact quat (world)", "q_ctrl_contact"),
                        ("rel contact quat (obs frame)", "q_rel_contact")]:
        m1 = quat_mean(np.array([getattr(q, attr) for q in pre]))
        m2 = quat_mean(np.array([getattr(q, attr) for q in post]))
        print(f"  {label:30s} offset {quat_angle_deg(m1, m2):5.2f}°")
    dm1 = [q.d_min_mm for q in pre]
    dm2 = [q.d_min_mm for q in post]
    print(f"  d_min pre {np.mean(dm1):.1f}±{np.std(dm1):.1f} mm  "
          f"post {np.mean(dm2):.1f}±{np.std(dm2):.1f} mm")

    print("\n=== sigma_within (usable takes, pooled per subsession) ===")
    for lbl, g in (("pre", pre), ("post", post)):
        qs = np.array([q.q_rel_contact for q in g if q.status != "reject"])
        if len(qs) >= 3:
            qm = quat_mean(qs)
            a = [quat_angle_deg(q, qm) for q in qs]
            print(f"  {lbl:4s}: n={len(qs)}  mean {np.mean(a):.2f}°  "
                  f"std {np.std(a):.2f}°  max {np.max(a):.2f}°")

    counts = {s: sum(r["status"] == s for r in rows)
              for s in ("clean", "warn", "reject", "static_check")}
    print(f"\n=== totals === {counts}")

    with open(f"{OUT_DIR}/manifest.json", "w") as f:
        json.dump(rows, f, indent=1, default=str)
    keys = sorted({k for r in rows for k in r},
                  key=lambda k: (k != "session", k != "take"))
    with open(f"{OUT_DIR}/manifest.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    print(f"  outputs -> {OUT_DIR}/")


if __name__ == "__main__":
    main()
