"""Generalized QC driver for NEXT_CAPTURE_SESSION-protocol fist-bump bags.

Session registry + one QC pass, replacing per-bag copies of
``fistbump_qc_fb0708`` for every new capture. Covers (2026-07-09):

- ``FB4`` = FB_2026_07_07_Recapture — the pilot participant re-recorded to
  the new protocol: take 0 is the pilot's static contact-pose check (the
  NEXT_CAPTURE_SESSION retro item), then a few dynamic takes under the SAME
  donning as that check. NOTE: this calibrates the 2026-07-09 donning, not
  the original 07-07 pilot sessions' donning — the recapture-vs-S1/S2
  contact-pose offset is the donning-repeatability datum, computed by
  ``static_check_session``.
- ``FB5`` = FB_2026_07_09 — new participant (subject "fb0709"), full session.
- ``FB6`` = FB_2026_07_10 — new participant (subject "fb0710"), first session
  with the plate physically secured (NEXT_CAPTURE_SESSION §6) AND the first
  with explicit tempo cells (§2): natural takes first, then 5 slow, then 5
  fast. Tempo labels live in the registry (``tempo_cells``, take → cell) and
  are baked into the manifest for the ``[pos]`` vs ``[pos, vel]`` ablation.

Reuses the frozen pilot detectors (``fistbump_qc.analyze_take``) and the
FB3 onset-anchored gate criterion (writer starts before the raise, so gate
green is required between take start and approach onset, not in the first
0.5 s). Manual per-take overrides live in the registry, like FB3's take 13.

Run: python3 -m experiments.fistbump_qc_session FB4 FB5
Outputs: notes/fistbump_qc/<bag-name>/ (manifest.csv/json, per-take plots,
static-check plot, console session report).
"""

from __future__ import annotations

import csv
import json
import os
import sys
from dataclasses import asdict

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from experiments.fistbump_qc import (
    read_bag, split_takes, analyze_take, plot_take,
    quat_rel, quat_mean, quat_angle_deg,
    T_CTRL, T_OBS, T_HATO,
    C_BLUE, C_AQUA, C_RED, C_GRID,
)
from experiments.fistbump_qc_fb0708 import (
    gate_before_onset, ang_speed_deg_s, GATE_DWELL_MIN_S,
)

QC_ROOT = "/home/eric/Devel/kmp/notes/fistbump_qc"

# subject = observed agent (LOSO unit); controlled agent identical everywhere
# boundaries_after: take indices after which the obs-plate donning changed →
#   subsession = donning segment (sigma_within pooling + calibration unit).
# FB5: the obs plate FELL OFF during the recoil/walk-away of t02, t10, t22
#   (solve tracks it tumbling to the floor, Hat_Observed stays at height —
#   verified 2026-07-09) and once off-bag during the 70 s break after t18.
#   All falls are >=0.5 s AFTER contact: the onset->contact training cut is
#   unaffected; only the recorded recoil tail of those takes is garbage.
#   Segment contact-C offsets: adjacent 5-6 deg / 8-15 mm, D1 vs D4 14 deg /
#   23 mm; the take-0 static check position-calibrates D1-D2 well (4-6 mm)
#   but is 14-18 mm off for D3-D5.
SESSIONS = {
    "FB4": dict(
        bag="/home/eric/Devel/vicon_data/FB_2026_07_07_Recapture",
        subject="pilot", static_take=0, manual_rejects={},
        boundaries_after=(), take_notes={}),
    "FB5": dict(
        bag="/home/eric/Devel/vicon_data/FB_2026_07_09",
        subject="fb0709", static_take=0, manual_rejects={},
        boundaries_after=(2, 10, 18, 22),
        take_notes={
            2: "obs plate fell off ~0.8s post-contact (recoil); tail garbage,"
               " training cut unaffected",
            10: "obs plate fell off ~0.8s post-contact (recoil); tail garbage,"
                " training cut unaffected",
            18: "70s break after this take = off-bag plate fall + re-don"
                " (no in-bag fall signature in t18 itself)",
            19: "coupling outlier: launch at d=0.24m (cluster 0.79-0.92m),"
                " first take after re-don break",
            22: "obs plate fell off ~0.5s post-contact (recoil); tail garbage,"
                " training cut unaffected",
            23: "peak_closure 13 m/s is a dt-compression artifact at a 45ms"
                " stall mid-approach, trajectory spatially smooth",
        }),
    # FB6 tempo cells (Eric's recorded order: natural first, then 5 slow,
    # 5 fast) verified against the data 2026-07-10: robust peak-closure
    # medians 2.10 / 1.60 / 2.82 m/s and approach durations 0.58-0.77 /
    # 0.74-0.92 / 0.40-0.58 s for natural/slow/fast; 13.4 s instruction
    # break before t07 marks the natural->slow boundary. Plate secured
    # (NEXT_CAPTURE_SESSION 6): no falls, single donning segment.
    # Session-wide defect: ~2 s-periodic 30-67 ms recording stalls (all
    # topics gap together; 112 stalls session-wide) with FB5-t23-style
    # catch-up samples after each stall -> manifest peak_closure is a dt
    # artifact on stall-hit approaches (see take_notes).
    "FB6": dict(
        bag="/home/eric/Devel/vicon_data/FB_2026_07_10",
        subject="fb0710", static_take=0, manual_rejects={},
        boundaries_after=(),
        tempo_cells={**{i: "natural" for i in range(1, 7)},
                     **{i: "slow" for i in range(7, 12)},
                     **{i: "fast" for i in range(12, 17)}},
        take_notes={
            2: "peak_closure 5.4 m/s is a stall catch-up artifact"
               " (robust peak ~2.3-3.7 m/s)",
            3: "peak_closure 13.4 m/s is a stall catch-up artifact"
               " (robust peak ~2.3 m/s)",
            4: "reject: 67ms stall inside contact window",
            8: "reject: stall inside contact window; peak 2.3 m/s is a"
               " catch-up artifact (robust ~1.5 m/s)",
            11: "reject: stall inside contact window; peak 3.8 m/s is a"
                " catch-up artifact (robust ~2.1 m/s)",
            16: "hardest bump of the session (robust peak ~3.3-4.2 m/s),"
                " genuine fast-cell take",
        }),
    # FB7 = FB2_2026_07_10, the FIFTH observed agent ("fb0710b"), second bag
    # of 2026-07-10. NOT a continuation of FB6 despite the FB2_* prefix:
    # Hat_Observed hold height 1.58 m vs FB6's 1.78 m (same controlled agent,
    # Hat_Controlled ~1.80 m in both) — different person. Sender-side stall
    # STILL PRESENT (root cause on the Vicon PC, see
    # notes/STALL_ROOT_CAUSE_2026_07_10.md): 139 in-take all-topic gaps,
    # median 38 ms, max 323 ms, ~2.05 s periodic. Tempo cells inferred from
    # the data (blocks + instruction breaks at 53 s before t09 and 34 s
    # before t16): natural t01-08 (robust peaks 1.65-3.01 m/s, approach
    # 0.52-0.68 s), slow t09-15 (0.97-1.46, 0.73-1.16 s), fast t16-20
    # (1.77-2.46, 0.48-0.58 s). This subject's fast cell separates from
    # natural mainly by approach DURATION, not peak speed. Plate secured, no
    # falls, single donning segment (launch d 0.744-0.809 m, no coupling
    # outliers).
    "FB7": dict(
        bag="/home/eric/Devel/vicon_data/FB2_2026_07_10",
        subject="fb0710b", static_take=0, manual_rejects={},
        boundaries_after=(),
        tempo_cells={**{i: "natural" for i in range(1, 9)},
                     **{i: "slow" for i in range(9, 16)},
                     **{i: "fast" for i in range(16, 21)}},
        take_notes={
            1: "warm-up take, 23s pre-roll before the bump; peak_closure"
               " 4.49 m/s is a stall catch-up artifact (robust ~1.65)",
            7: "hardest natural take (robust ~3.0 m/s); 40ms stall"
               " mid-approach -> hole inside the training segment",
            8: "auto-reject: stall inside contact window (robust peak ~2.05)",
            9: "stall mid-approach (training-segment hole); robust ~0.97",
            10: "stall mid-approach (training-segment hole); robust ~1.46",
            11: "stall mid-approach (training-segment hole); peak_closure"
                " 4.17 m/s is a catch-up artifact (robust ~1.31)",
            13: "aborted slow take: participant never approached (d_min"
                " 666mm over 34.5s, writer left running); auto-reject",
            14: "20s pre-roll before the bump (first take after the t13"
                " abort + 14s break)",
            15: "47s pre-roll before the bump; training cut unaffected",
            20: "aborted fast take, no contact (d_min 255mm) + 167ms stall"
                " at closest approach; end of session; auto-reject",
        }),
}


def subsession_of(label: str, take: int) -> str:
    """Donning-segment label, e.g. FB5-d3 (single-segment sessions → label)."""
    bounds = SESSIONS[label].get("boundaries_after", ())
    if not bounds:
        return label
    return f"{label}-d{1 + sum(take > b for b in bounds)}"


def rescore_session(qc, tk, gate_t, green, manual_rejects):
    """Onset-anchored gate criterion (new writer discipline) + registry
    manual overrides. Same logic as fb3_rescore minus the FB3-specific
    take-13 clause."""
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
    if qc.take in manual_rejects:
        qc.reject_reasons.append(f"MANUAL: {manual_rejects[qc.take]}")
    qc.status = ("reject" if qc.reject_reasons
                 else "warn" if qc.warn_reasons else "clean")
    qc.clean = qc.status == "clean"
    return qc


def plot_static(tk: dict, title: str, path: str):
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
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def run_session(label: str):
    cfg = SESSIONS[label]
    out_dir = f"{QC_ROOT}/{os.path.basename(cfg['bag'])}"
    os.makedirs(out_dir, exist_ok=True)
    data = read_bag(cfg["bag"])
    gate_t, gate_msgs = data["/start_gate/status"]
    green = np.array([m.get("green", False) for m in gate_msgs])
    t_all = data[T_CTRL]["t"]
    sls = split_takes(t_all)
    print(f"\n######## {label}  {cfg['bag']}  ({len(sls)} takes)")

    def take_dict(sl):
        return dict(
            t=t_all[sl],
            p_ctrl=data[T_CTRL]["p"][sl], q_ctrl=data[T_CTRL]["q"][sl],
            p_obs=data[T_OBS]["p"][sl], q_obs=data[T_OBS]["q"][sl])

    rows, takes = [], []
    prev_end = None
    for i, sl in enumerate(sls):
        tk = take_dict(sl)
        gap_s = float(tk["t"][0] - prev_end) if prev_end is not None else 0.0
        prev_end = float(tk["t"][-1])
        if i == cfg["static_take"]:
            plot_static(tk, f"{label} take {i} — static contact-pose check",
                        f"{out_dir}/take_{i:02d}_static.png")
            rows.append(dict(
                session=label, take=i, label="static_check",
                subsession=subsession_of(label, i),
                t0=float(tk["t"][0]),
                duration_s=float(tk["t"][-1] - tk["t"][0]),
                n_samples=len(tk["t"]), status="static_check", clean=False,
                gap_before_s=round(gap_s, 1),
                notes="route to static contact-pose analysis, NOT auto-reject"))
            print(f"  t{i:02d} STATIC dur={tk['t'][-1]-tk['t'][0]:5.1f}s "
                  f"(contact-pose check)")
            continue
        qc = analyze_take(label, i, tk, gate_t, gate_msgs)
        rescore_session(qc, tk, gate_t, green, cfg["manual_rejects"])
        takes.append(qc)
        plot_take(qc, tk, f"{out_dir}/take_{i:02d}.png")

        d = {k: v for k, v in asdict(qc).items()
             if k not in {"q_ctrl_contact", "q_rel_contact",
                          "p_ctrl_start", "p_ctrl_contact"}}
        d["label"] = "dynamic"
        d["subsession"] = subsession_of(label, i)
        d["tempo"] = cfg.get("tempo_cells", {}).get(i, "")
        d["gap_before_s"] = round(gap_s, 1)
        d["reject_reasons"] = "; ".join(qc.reject_reasons)
        d["warn_reasons"] = "; ".join(qc.warn_reasons)
        d["dropout_times"] = str(qc.dropout_times)
        d["notes"] = cfg.get("take_notes", {}).get(i, "")
        rows.append(d)

        notes = "; ".join(qc.reject_reasons + qc.warn_reasons)
        tempo = cfg.get("tempo_cells", {}).get(i, "")
        print(f"  t{i:02d} {qc.status.upper():6s} {tempo:8s}"
              f"dur={qc.duration_s:5.1f}s "
              f"gap={gap_s:5.1f}s dmin={qc.d_min_mm:5.1f}mm "
              f"contact@{qc.contact_t:5.2f}s onset@{qc.onset_t:5.2f}s "
              f"peak={qc.peak_closure_mps:4.2f}m/s "
              f"launch_d={qc.launch_dist_m:5.3f}m"
              + (f"  <- {notes}" if notes else ""))

    usable = [q for q in takes if q.status != "reject"
              and q.q_rel_contact is not None]
    print(f"\n=== {label} session stats (usable dynamic takes n={len(usable)}) ===")
    by_ss: dict[str, list] = {}
    for q in usable:
        by_ss.setdefault(subsession_of(label, q.take), []).append(q)
    for ss, grp in by_ss.items():
        if len(grp) < 3:
            print(f"  sigma_within [{ss}]: n={len(grp)} (too few to pool)")
            continue
        qs = np.array([q.q_rel_contact for q in grp])
        qm = quat_mean(qs)
        a = [quat_angle_deg(q, qm) for q in qs]
        print(f"  sigma_within [{ss}] (rel contact orient): n={len(grp)}  "
              f"mean {np.mean(a):.2f}°  std {np.std(a):.2f}°  max {np.max(a):.2f}°")
    if len(usable) >= 3:
        qs_w = np.array([q.q_ctrl_contact for q in usable])
        qm_w = quat_mean(qs_w)
        aw = [quat_angle_deg(q, qm_w) for q in qs_w]
        print(f"  ctrl world contact orient spread: mean {np.mean(aw):.2f}°  "
              f"max {np.max(aw):.2f}°")
        dm = [q.d_min_mm for q in usable]
        pk = [q.peak_closure_mps for q in usable]
        ld = [q.launch_dist_m for q in usable]
        print(f"  d_min {np.mean(dm):.1f}±{np.std(dm):.1f} mm   "
              f"peak closure {np.min(pk):.2f}-{np.max(pk):.2f} m/s "
              f"(median {np.median(pk):.2f})   "
              f"launch d {np.min(ld):.3f}-{np.max(ld):.3f} m")
    tempo_map = cfg.get("tempo_cells", {})
    if tempo_map:
        by_tempo: dict[str, list] = {}
        for q in usable:
            by_tempo.setdefault(tempo_map.get(q.take, "?"), []).append(q)
        for cell, grp in sorted(by_tempo.items()):
            pk = [q.peak_closure_mps for q in grp]
            ad = [q.approach_dur_s for q in grp]
            line = (f"  tempo [{cell}]: n={len(grp)}  "
                    f"peak closure {np.min(pk):.2f}-{np.max(pk):.2f} m/s "
                    f"(median {np.median(pk):.2f})  "
                    f"approach {np.median(ad):.2f}s median")
            if len(grp) >= 3:
                qs = np.array([q.q_rel_contact for q in grp])
                a = [quat_angle_deg(q, quat_mean(qs)) for q in qs]
                line += (f"  sigma_within {np.mean(a):.2f}deg"
                         f" (max {np.max(a):.2f})")
            print(line)

    counts = {s: sum(r["status"] == s for r in rows)
              for s in ("clean", "warn", "reject", "static_check")}
    print(f"=== totals === {counts}")

    with open(f"{out_dir}/manifest.json", "w") as f:
        json.dump(rows, f, indent=1, default=str)
    keys = sorted({k for r in rows for k in r},
                  key=lambda k: (k != "session", k != "take"))
    with open(f"{out_dir}/manifest.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    print(f"  outputs -> {out_dir}/")
    return takes


if __name__ == "__main__":
    for lbl in (sys.argv[1:] or list(SESSIONS)):
        run_session(lbl)
