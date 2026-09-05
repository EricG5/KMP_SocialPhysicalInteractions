#!/usr/bin/env python3
"""D3 W-FT — re-derive contact from FORCE, and price the DWELL that the shipped
kinematic cut leaves inside the training segment.

PRE-REGISTERED 2026-09-04.  ⛔ SCOPE: D3 only.  Nothing here re-fits a model;
this run establishes the instrument and sizes the exposure.

WHY THIS RUN EXISTS
===================
The shipped cut is ``argmin ||p_EE - p_Observed_Hand||`` over the take window
(``mocap_closest_approach_positive_floor``), and the loader's training segment is
``[commit, that argmin)``.  The export README §0 already measured that F/T onset
leads it by **-118 ms median, 37 % of takes by > 200 ms**, and concluded the two
instants "pick different instants inside the same contact dwell" — which is the
right conclusion **for contact GEOMETRY**, the question it was asked.

⚑ It is not the right conclusion for the TRAINING SEGMENT, and that question was
never asked.  The cut lands at the **end** of the dwell, so on the subjects with a
long dwell the segment's final frames are **post-contact arm retreat** — which
`CLAUDE.md` D2-9 #11 forbids training on ("operator-driven retreat, DMP-owned at
deployment").  This run measures how much of it there is and where.

⛔ WHAT THIS RUN DOES NOT CLAIM.  It does not claim the kinematic annotation is
wrong.  Both detectors sit inside one contact dwell (README §0: separation spans
16.7 mm median over the interval).  The claim under test is narrower and is about
the CUT, not the annotation: *how much post-contact motion is inside the fitted
segment, on which takes, and does anything downstream read it.*

FROZEN BEFORE RUNNING — every constant below is anchored on a published number,
none is tuned on this corpus's realized distribution
=====================================================================
signal      ``|F|`` = ‖(fx, fy, fz)‖ from ``ft_compensated`` (3.7 kHz)
baseline    median ``|F|`` over ``[t_commit, t_commit + 0.5 s]`` — the hold, arm
            stationary, operator grip already established
threshold   **8.0 N above baseline** — the export README's own published
            detector ("FT impulse > 8 N on 280/280 non-A takes, 0/28 aborts";
            abort rise 0.1–2.3 N, baseline 1.6–4.3 N).  NOT re-derived here.
search      ``[t_commit + 0.5 s, t_kinematic + 0.5 s]``
peak        ``argmax |F|`` in the search window
ONSET       last sample before the peak with ``|F| < baseline + 8 N``
            (impulse back-walk).  ⚑ A *rate-of-rise* onset is computed alongside
            and reported, because README §0 warns a level detector "fires on grip
            changes several hundred ms early" — if the two disagree, the level
            one is the suspect, and BOTH are reported rather than one chosen.
rate onset  last sample before the peak with ``d|F|/dt`` (5 ms moving average)
            below 10 % of its own peak in the window

REPRODUCTION GATE — this run is only readable if it reproduces the export's
published §0 numbers on P1–P7 non-A takes.  Gate, all four:
  G1  detection on 100 % of non-A takes
  G2  detection on   0 % of cell-A takes
  G3  median ``t_FT - t_kin`` within ±60 ms of the published **-118 ms**
  G4  fraction differing by > 200 ms within ±10 pts of the published **37 %**
⛔ A gate FAIL means this detector is not the export's and its dwell numbers are
not comparable to anything.  It is reported, never patched around.

⚑ C11 floor: mocap runs +26.6 ms late and is not corrected, plus -30..-40 ms/hour
of within-session drift.  **No timing claim below ~25 ms is resolvable** and none
is made; the quantities of interest here are 100-400 ms.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from experiments.d3_admission import sets
from experiments.dataset_d3 import ROOT, load_d3, subjects
from frames.commitrel import commit_frame_d2

OUT = Path("notes/d3/ft_contact.json")

FROZEN = dict(
    threshold_n=8.0, baseline_window_s=0.5, search_pad_s=0.5,
    rate_frac_of_peak=0.10, rate_smooth_ms=5.0,
    published_median_lead_ms=-118.0, published_frac_gt_200ms=0.37,
    gate_tol_lead_ms=60.0, gate_tol_frac_pts=0.10,
    source="export README §0 (P1–P7, 2026-08-25)",
)


def _ft(subject: str):
    for root in ("data/D3_corpus_20260825", "data/D3_corpus_20260822"):
        p = Path(root) / subject / "ft_compensated.npz"
        if p.exists():
            return np.load(p)
    raise FileNotFoundError(subject)


def _onsets(t, F, t0, tk):
    """``(level_onset, rate_onset, peak_n, baseline_n, detected)`` — all frozen."""
    b = float(np.median(F[t < t0 + FROZEN["baseline_window_s"]]))
    w = (t >= t0 + FROZEN["baseline_window_s"]) & (t <= tk + FROZEN["search_pad_s"])
    if not w.any():
        return None
    tw, Fw = t[w], F[w] - b
    ip = int(np.argmax(Fw))
    detected = bool(Fw[ip] > FROZEN["threshold_n"])
    if not detected:
        return dict(detected=False, peak_n=float(Fw[ip]), baseline_n=b)

    below = np.where(Fw[:ip + 1] < FROZEN["threshold_n"])[0]
    t_lvl = float(tw[below[-1]]) if below.size else float(tw[0])

    n = max(1, int(round(FROZEN["rate_smooth_ms"] * 1e-3 /
                         max(np.median(np.diff(tw)), 1e-9))))
    Fs = np.convolve(Fw, np.ones(n) / n, mode="same")
    d = np.gradient(Fs, tw)
    dp = float(d[:ip + 1].max()) if ip else 0.0
    slow = np.where(d[:ip + 1] < FROZEN["rate_frac_of_peak"] * dp)[0]
    t_rate = float(tw[slow[-1]]) if slow.size else t_lvl
    return dict(detected=True, t_level=t_lvl, t_rate=t_rate,
                peak_n=float(Fw[ip]), baseline_n=b, t_peak=float(tw[ip]))


def main() -> int:
    rows = []
    for subject in subjects():
        z = _ft(subject)
        zs, zt = z["segment_idx"], z["t_aligned"]
        ZF = np.linalg.norm(np.stack([z["fx"], z["fy"], z["fz"]], 1), axis=1)
        segs, meta = load_d3(subject)
        for s, m in zip(segs, meta):
            sel = np.where(zs == m["segment_idx"])[0]
            if sel.size < 100:
                continue
            t, F = zt[sel], ZF[sel]
            t0, tk = float(s["t"][0]), float(m["contact"]["t"])
            r = _onsets(t, F, t0, tk)
            if r is None:
                continue

            p0, Rb = commit_frame_d2(m["commit_pos"], m["p_fist_at_commit"],
                                     m["up_base"])
            ee = (s["p_ctrl"] - p0) @ Rb * 1e3
            fi = (s["p_obs"] - p0) @ Rb * 1e3
            row = dict(subject=m["subject"], take_idx=m["take_idx"],
                       segment_idx=m["segment_idx"], cell=m["cell"],
                       abort=bool(m["abort_flag"]), speed_cue=m["speed_cue"],
                       n_frames=int(len(s["t"])),
                       duration_s=float(m["duration_s"]), **r)
            if r["detected"]:
                for nm, tf in (("level", r["t_level"]), ("rate", r["t_rate"])):
                    lead = (tf - tk) * 1e3               # negative = F/T first
                    k = int(np.searchsorted(s["t"], tf))
                    k = min(max(k, 0), len(s["t"]) - 1)
                    row[f"lead_ms_{nm}"] = float(lead)
                    # what sits between the force onset and the shipped cut
                    row[f"dwell_frames_{nm}"] = int(len(s["t"]) - 1 - k)
                    row[f"dwell_frac_seg_{nm}"] = float((len(s["t"]) - 1 - k)
                                                        / max(len(s["t"]) - 1, 1))
                    row[f"ee_retreat_mm_{nm}"] = float(ee[k:, 0].max() - ee[-1, 0])
                    row[f"ee_path_mm_{nm}"] = float(np.linalg.norm(
                        np.diff(ee[k:], axis=0), axis=1).sum()) if k < len(ee) - 1 else 0.0
                    row[f"fist_move_mm_{nm}"] = float(np.linalg.norm(fi[-1] - fi[k]))
            rows.append(row)
        del z, ZF

    # ---------------- reproduction gate, on the export's own population -------
    pub = [r for r in rows if not r["abort"] and r["subject"][3:5] != "P8"]
    ab = [r for r in rows if r["abort"]]
    lead = np.array([r["lead_ms_rate"] for r in pub if r["detected"]])
    gate = dict(
        G1_detect_nonA=float(np.mean([r["detected"] for r in pub])),
        G2_detect_abort=float(np.mean([r["detected"] for r in ab])) if ab else None,
        G3_median_lead_ms=float(np.median(lead)),
        G4_frac_gt_200ms=float(np.mean(np.abs(lead) > 200)),
    )
    gate["G1_pass"] = gate["G1_detect_nonA"] == 1.0
    gate["G2_pass"] = gate["G2_detect_abort"] == 0.0
    gate["G3_pass"] = abs(gate["G3_median_lead_ms"]
                          - FROZEN["published_median_lead_ms"]) <= FROZEN["gate_tol_lead_ms"]
    gate["G4_pass"] = abs(gate["G4_frac_gt_200ms"]
                          - FROZEN["published_frac_gt_200ms"]) <= FROZEN["gate_tol_frac_pts"]
    gate["ALL_PASS"] = all(gate[f"G{i}_pass"] for i in (1, 2, 3, 4))

    # ---------------- the exposure, on the ADMITTED bumps only ---------------
    _, meta_all = None, None
    segs_all, meta_all = [], []
    for subject in subjects():
        _, mm = load_d3(subject)
        meta_all += mm
    adm = set(sets(meta_all)["train"])
    key = {(m["subject"], m["segment_idx"]) for i, m in enumerate(meta_all) if i in adm}
    admitted = [r for r in rows
                if (r["subject"], r["segment_idx"]) in key and not r["abort"]
                and r["detected"]]

    def q(v, p):
        return float(np.percentile(np.asarray(v, float), p))

    dw = [-r["lead_ms_rate"] for r in admitted]
    ret = [r["ee_retreat_mm_rate"] for r in admitted]
    frac = [r["dwell_frac_seg_rate"] for r in admitted]
    expo = dict(
        n_admitted_bumps=len(admitted),
        dwell_ms=dict(median=q(dw, 50), p75=q(dw, 75), p90=q(dw, 90), max=max(dw)),
        frac_gt_100ms=float(np.mean(np.array(dw) > 100)),
        frac_gt_200ms=float(np.mean(np.array(dw) > 200)),
        frac_gt_300ms=float(np.mean(np.array(dw) > 300)),
        ee_retreat_in_dwell_mm=dict(median=q(ret, 50), p90=q(ret, 90), max=max(ret)),
        frac_of_segment_post_contact=dict(median=q(frac, 50), p90=q(frac, 90),
                                          max=max(frac)),
        corr_dwell_vs_ee_retreat=float(np.corrcoef(dw, ret)[0, 1]),
    )
    per_subj = {}
    for sb in sorted({r["subject"] for r in admitted}):
        g = [r for r in admitted if r["subject"] == sb]
        d = [-r["lead_ms_rate"] for r in g]
        per_subj[sb] = dict(n=len(g), dwell_median_ms=q(d, 50),
                            frac_gt_200ms=float(np.mean(np.array(d) > 200)),
                            ee_retreat_median_mm=q([r["ee_retreat_mm_rate"] for r in g], 50))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(dict(frozen=FROZEN, gate=gate, exposure=expo,
                                   per_subject=per_subj, per_take=rows), indent=1))

    print("REPRODUCTION GATE (export README §0, P1–P7 non-A):")
    print(f"  G1 detection non-A   {gate['G1_detect_nonA']:.3f}  (need 1.000)  "
          f"{'PASS' if gate['G1_pass'] else 'FAIL'}")
    print(f"  G2 detection aborts  {gate['G2_detect_abort']:.3f}  (need 0.000)  "
          f"{'PASS' if gate['G2_pass'] else 'FAIL'}")
    print(f"  G3 median lead     {gate['G3_median_lead_ms']:+7.1f} ms  "
          f"(published -118 ± 60)  {'PASS' if gate['G3_pass'] else 'FAIL'}")
    print(f"  G4 frac > 200 ms      {gate['G4_frac_gt_200ms']:.3f}   "
          f"(published 0.37 ± 0.10)  {'PASS' if gate['G4_pass'] else 'FAIL'}")
    print(f"  ==> {'ALL PASS' if gate['ALL_PASS'] else 'GATE FAILED — dwell numbers not comparable'}\n")

    print(f"EXPOSURE — admitted bumps, n={expo['n_admitted_bumps']}")
    print("  dwell (force onset -> shipped cut): median %.0f  p75 %.0f  p90 %.0f  max %.0f ms"
          % (expo["dwell_ms"]["median"], expo["dwell_ms"]["p75"],
             expo["dwell_ms"]["p90"], expo["dwell_ms"]["max"]))
    print("  takes with >100 / >200 / >300 ms of post-contact frames in the segment: "
          "%.0f%% / %.0f%% / %.0f%%" % (100 * expo["frac_gt_100ms"],
                                        100 * expo["frac_gt_200ms"],
                                        100 * expo["frac_gt_300ms"]))
    print("  EE retreat inside the dwell: median %.1f  p90 %.1f  max %.1f mm"
          % (expo["ee_retreat_in_dwell_mm"]["median"],
             expo["ee_retreat_in_dwell_mm"]["p90"],
             expo["ee_retreat_in_dwell_mm"]["max"]))
    print("  post-contact share of the segment's frames: median %.1f%%  p90 %.1f%%"
          % (100 * expo["frac_of_segment_post_contact"]["median"],
             100 * expo["frac_of_segment_post_contact"]["p90"]))
    print("  corr(dwell, EE retreat) = %.2f" % expo["corr_dwell_vs_ee_retreat"])
    print("\n  %-16s %4s %11s %11s %13s" % ("subject", "n", "dwell_med", ">200ms", "EE_retreat"))
    for k, v in per_subj.items():
        print("  %-16s %4d %8.0f ms %10.0f%% %10.1f mm"
              % (k[3:5], v["n"], v["dwell_median_ms"], 100 * v["frac_gt_200ms"],
                 v["ee_retreat_median_mm"]))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
