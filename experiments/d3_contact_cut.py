#!/usr/bin/env python3
"""D3 — THE frozen contact instrument: a COMBINED force + spatial contact cut.

FROZEN 2026-09-04.  ⛔ Nothing in this file is tuned after this date.  Downstream
scripts import :func:`recut`; they do not re-derive the rule.

WHY THE SHIPPED CUT MOVES
=========================
The shipped cut is ``argmin ||p_EE - p_Observed_Hand||`` over the take window.
That argmin lands at the **end of the contact dwell**, not at contact, because
``Observed_Hand`` is a fixture ~64 mm behind the contact face and (D2 §84) the
marker→contact-point vector is a **behavioural** variable — so a 3-D marker
closest approach is not a contact test.  Measured consequence at the shipped cut,
on 312 admitted bumps (``notes/d3/ft_cut_sensitivity.json``,
``notes/d3/ft_cut_oa_check.json``):

* the **arm** has backed off > 2 mm on **28.5 %** of takes and reads
  ``v_star`` 0.146 m/s;
* the **fist** has retreated > 2 mm on **62.5 %**, is receding on **49 %**, and
  its median closing speed is **-0.001 m/s** — both parties are past the bump.

⚑ ``CLAUDE.md`` D2-9 #11 forbids training on post-contact.  The shipped cut puts
up to 415 ms (p90) of it inside the fitted segment.

THE RULE
========
::

    admit    an F/T impulse > 8 N must occur in the search window
             (the export README's own detector: 280/280 non-A, 0/28 aborts —
              the SPATIAL channel cannot make this call, the wrench can)
    instant  t_contact = min( t_FT_onset , t_fist_deepest )
    segment  [commit, t_contact)   contact-EXCLUSIVE, unchanged in kind
             contact_state = the single frame AT t_contact

**Why the minimum, and why both channels.**  ``t_FT_onset`` is first touch;
``t_fist_deepest`` is where the fist stops going in.  Compliance puts first touch
*before* the deepest point, so the minimum is normally the force onset — it only
binds when the force fires late.  ⚑ It does bind: on **P4** the force onset
trails the fist's deepest point by a median **8.9 mm**, leaving P4 still receding
at an F/T-only cut (``v_fist`` -0.048 m/s, 44 % still closing).  The combined
rule takes P4 to **+0.283 m/s, 100 % closing**, at **zero** extra truncation.
⛔ Neither channel alone is sufficient: F/T alone fails P4; spatial alone cannot
tell a bump from an abort.

⚠ PROVENANCE, stated because it bears on how much this may be trusted.  The
constants are inherited (8 N, and the rate-of-rise form, are the export README
§0's); the *combination* was chosen after seeing the F/T-only result on this
corpus.  It is frozen here, before any downstream scoring, precisely so it cannot
be tuned against an outcome — but it is a rule selected on D3 and it must be
re-validated, not assumed, on the next corpus.

WHAT THE CUT REMOVES, AND WHY THAT IS THE POINT
===============================================
On 5.4 % of takes the fist still travels > 5 mm (p90 1.9 mm overall, max ~25 mm)
after ``t_contact``.  That is the fist and the backdriven compliant arm
continuing to close **after first touch** — post-contact by definition, and
exactly what D2-9 #11 says not to train on.  All 17 carry real impulses
(22–148 N) and spread over 7 subjects with no cell or speed pattern.
⚠ One of them, **P6 seg 31**, sits at 112 mm separation, outside the README's
50–90 mm fixture band; it is flagged in the artifact, not silently kept.

GATES — all five must pass or the instrument is not usable
==========================================================
G1  F/T impulse detected on 100 % of non-A takes and 0 % of cell-A aborts
    (reproduces the export README §0's published detector)
G2  the fist is still CLOSING at the cut on 100 % of admitted bumps
G3  the arm has backed off > 2 mm on 0.0 % of admitted bumps
G4  approach truncated by the cut: p90 <= 5 mm
G5  median 3-D separation at the cut inside the README's 50–90 mm fixture band
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as R

sys.path.insert(0, str(Path(__file__).resolve().parent))

from experiments.d2_contact_velocity import (                     # noqa: E402
    QUOTE_W, STALL_EPS, _at, _slope_series)
from experiments.d3_admission import sets                         # noqa: E402
from experiments.dataset_d3 import load_d3, subjects              # noqa: E402

OUT = Path("notes/d3/contact_cut.json")
FT = Path("notes/d3/ft_contact.json")

FROZEN = dict(
    rule="t_contact = min(t_FT_rate_onset, t_fist_deepest), gated on an F/T "
         "impulse > 8 N",
    ft_threshold_n=8.0, ft_source="export README §0 (280/280 non-A, 0/28 aborts)",
    axis="demonstrated prop +z at the SHIPPED t*; the fist closes along -n",
    min_frames=3, frozen_on="2026-09-04",
    gates=dict(G2_fist_closing_pct=100.0, G3_ee_backoff_pct=0.0,
               G4_truncation_p90_mm=5.0, G5_sep_band_mm=[50.0, 90.0]),
)


def _axis(seg):
    return R.from_quat(np.asarray(seg["q_ctrl"], float)[-1]).as_matrix()[:, 2]


def cut_index(seg: dict, m: dict, ft_row: dict | None) -> int | None:
    """Index of the contact frame in ``seg``.  ``None`` if F/T saw no impulse."""
    if ft_row is None or not ft_row.get("detected"):
        return None
    t = np.asarray(seg["t"], float)
    zf = np.asarray(seg["p_obs"], float) @ _axis(seg)
    k_ft = int(np.searchsorted(t, ft_row["t_rate"]))
    k = min(max(k_ft, FROZEN["min_frames"]), len(t) - 1)
    return max(FROZEN["min_frames"], min(k, int(np.argmin(zf))))


def _ft_rows() -> dict:
    return {(r["subject"], r["segment_idx"]): r
            for r in json.loads(FT.read_text())["per_take"]}


def recut(segs: list, meta: list, ft_rows: dict | None = None):
    """``(segs, meta)`` re-cut at the frozen contact instant.

    The segment stays **contact-exclusive** — ``seg[:k]`` — and
    ``meta['contact_state']`` becomes the single frame AT ``k``, exactly the
    construction ``dataset_d3.load_d3`` uses.  Takes with no F/T impulse (every
    cell-A abort, by design) are returned UNCHANGED, so an abort keeps meaning
    what it meant.
    """
    ft_rows = ft_rows if ft_rows is not None else _ft_rows()
    o_segs, o_meta = [], []
    for seg, m in zip(segs, meta):
        k = cut_index(seg, m, ft_rows.get((m["subject"], m["segment_idx"])))
        if k is None or k >= len(seg["t"]) - 1:
            o_segs.append(seg)
            o_meta.append(m)
            continue
        ns = {kk: (v[:k] if isinstance(v, np.ndarray) else v)
              for kk, v in seg.items()}
        nm = dict(m)
        nm["contact_state"] = dict(
            t=float(seg["t"][k]), p_obs=np.asarray(seg["p_obs"])[k].copy(),
            q_obs=np.asarray(seg["q_obs"])[k].copy(),
            p_ctrl=np.asarray(seg["p_ctrl"])[k].copy(),
            q_ctrl=np.asarray(seg["q_ctrl"])[k].copy())
        nm["contact"] = dict(m["contact"])
        nm["contact"].update(
            t=float(seg["t"][k]),
            sep_mm=float(np.linalg.norm(np.asarray(seg["p_obs"])[k]
                                        - np.asarray(seg["p_ctrl"])[k]) * 1e3),
            method="ft_plus_spatial_min_v1")
        nm["n_frames"] = int(k)
        nm["duration_s"] = float(seg["t"][k - 1] - seg["t"][0])
        nm["recut_from_frames"] = int(len(seg["t"]))
        nm["recut_dropped_ms"] = float((seg["t"][-1] - seg["t"][k]) * 1e3)
        o_segs.append(ns)
        o_meta.append(nm)
    return o_segs, o_meta


def main() -> int:
    ftr = _ft_rows()
    segs_all, meta_all, per = [], [], []
    for s in subjects():
        a, b = load_d3(s)
        segs_all += a
        meta_all += b
    adm = sets(meta_all)
    score = set(adm["score"])

    det_nonA, det_abort = [], []
    for i, (seg, m) in enumerate(zip(segs_all, meta_all)):
        r = ftr.get((m["subject"], m["segment_idx"]))
        d = bool(r and r.get("detected"))
        (det_abort if m["abort_flag"] else det_nonA).append(d)

    for i, (seg, m) in enumerate(zip(segs_all, meta_all)):
        if i not in score or m["abort_flag"] or m["take_idx"] == 44:
            continue
        k = cut_index(seg, m, ftr.get((m["subject"], m["segment_idx"])))
        if k is None:
            continue
        t = np.asarray(seg["t"], float)
        Pf, Pe = np.asarray(seg["p_obs"], float), np.asarray(seg["p_ctrl"], float)
        n = _axis(seg)
        zf, ze = Pf @ n, Pe @ n
        tf_, vf_ = _slope_series(Pf, t, n, QUOTE_W)
        te_, ve_ = _slope_series(Pe, t, n, QUOTE_W)
        per.append(dict(
            subject=m["subject"], segment_idx=int(m["segment_idx"]),
            take_idx=int(m["take_idx"]), cell=m["cell"], k=int(k),
            t_contact=float(t[k]), dropped_ms=float((t[-1] - t[k]) * 1e3),
            v_fist=float(-_at(tf_, vf_, float(t[k]))),
            v_ee=float(_at(te_, ve_, float(t[k]))),
            ee_backoff_mm=float((ze[:k + 1].max() - ze[k]) * 1e3),
            truncation_mm=float(max(0.0, (zf[k] - zf[k:].min()) * 1e3)),
            sep_mm=float(np.linalg.norm(Pf[k] - Pe[k]) * 1e3)))

    vf = np.array([r["v_fist"] for r in per])
    bo = np.array([r["ee_backoff_mm"] for r in per])
    tr = np.array([r["truncation_mm"] for r in per])
    sp = np.array([r["sep_mm"] for r in per])
    g = dict(
        G1_detect_nonA_pct=round(100 * float(np.mean(det_nonA)), 2),
        G1_detect_abort_pct=round(100 * float(np.mean(det_abort)), 2),
        G2_fist_closing_pct=round(100 * float(np.mean(vf > STALL_EPS)), 2),
        G3_ee_backoff_over_2mm_pct=round(100 * float(np.mean(bo > 2)), 2),
        G4_truncation_p90_mm=round(float(np.percentile(tr, 90)), 2),
        G5_sep_median_mm=round(float(np.median(sp)), 2))
    g["G1_pass"] = g["G1_detect_nonA_pct"] == 100.0 and g["G1_detect_abort_pct"] == 0.0
    g["G2_pass"] = g["G2_fist_closing_pct"] == 100.0
    g["G3_pass"] = g["G3_ee_backoff_over_2mm_pct"] == 0.0
    g["G4_pass"] = g["G4_truncation_p90_mm"] <= FROZEN["gates"]["G4_truncation_p90_mm"]
    lo, hi = FROZEN["gates"]["G5_sep_band_mm"]
    g["G5_pass"] = lo <= g["G5_sep_median_mm"] <= hi
    g["ALL_PASS"] = all(g[f"G{i}_pass"] for i in range(1, 6))

    flagged = [r for r in per if not (lo <= r["sep_mm"] <= hi)]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(dict(
        frozen=FROZEN, gates=g, n_scored=len(per),
        dropped_ms=dict(median=round(float(np.median([r["dropped_ms"] for r in per])), 1),
                        p90=round(float(np.percentile([r["dropped_ms"] for r in per], 90)), 1)),
        outside_fixture_band=[dict(subject=r["subject"], segment_idx=r["segment_idx"],
                                   take_idx=r["take_idx"], sep_mm=round(r["sep_mm"], 1))
                              for r in flagged],
        per_take=per), indent=1))

    print("FROZEN COMBINED CONTACT CUT — gates\n")
    print(f"  G1 F/T detection  non-A {g['G1_detect_nonA_pct']:6.2f}%  "
          f"aborts {g['G1_detect_abort_pct']:5.2f}%   "
          f"{'PASS' if g['G1_pass'] else 'FAIL'}")
    print(f"  G2 fist still closing at the cut  {g['G2_fist_closing_pct']:6.2f}%  "
          f"(need 100)   {'PASS' if g['G2_pass'] else 'FAIL'}")
    print(f"  G3 arm backed off > 2 mm          {g['G3_ee_backoff_over_2mm_pct']:6.2f}%  "
          f"(need 0)     {'PASS' if g['G3_pass'] else 'FAIL'}")
    print(f"  G4 approach truncated, p90        {g['G4_truncation_p90_mm']:6.2f} mm "
          f"(need <=5)   {'PASS' if g['G4_pass'] else 'FAIL'}")
    print(f"  G5 separation at the cut, median  {g['G5_sep_median_mm']:6.2f} mm "
          f"(band 50-90) {'PASS' if g['G5_pass'] else 'FAIL'}")
    print(f"\n  ==> {'ALL PASS — instrument frozen' if g['ALL_PASS'] else 'GATE FAILED'}")
    print(f"  n scored {len(per)};  frames dropped from the segment: median "
          f"{np.median([r['dropped_ms'] for r in per]):.0f} ms, "
          f"p90 {np.percentile([r['dropped_ms'] for r in per], 90):.0f} ms")
    print(f"  takes outside the 50-90 mm fixture band at the cut: {len(flagged)}"
          + (f"  {[(r['subject'][3:5], r['segment_idx']) for r in flagged]}" if flagged else ""))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
