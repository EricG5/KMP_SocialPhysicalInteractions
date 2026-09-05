#!/usr/bin/env python3
"""D3 cell A — the abort taxonomy and the operator-issue screen.

Two independent rules, both anchored physically at **10 mm** (~1/10 of a bump's
95 mm EE travel, ~4x the demonstration's own hold creep), NOT on the realized
distribution:

  R1  TRAINING ADMISSION.  An abort is *hold-confirming* -- and therefore
      trainable -- iff the EE advanced <= 10 mm from commit by the abort
      instant.  This is the behaviour we want the map to learn (fist far and
      leaving => stay put).  A late abort legitimately advances 14-62 mm: the
      human came in and the operator correctly followed, then the human left.
      That is not a hold demonstration, so it is evaluation-only.

  R2  OPERATOR-ISSUE SCREEN (Eric, 2026-08-25).  An abort whose operator drove
      the arm > 10 mm TOWARD the departing human after the abort is an operator
      error, not a demonstration of anything -- drop it from training AND
      evaluation.

⚑ TWO TRAPS, BOTH FIRED IN DEVELOPMENT AND BOTH ARE s77's PATTERN:

  1. SIGN, NOT MAGNITUDE.  |EE - commit| post-abort has a median of 81 mm and a
     max of 179 mm, which reads as "the operator ploughed on at a departing
     human on nearly every take".  Decomposed on the closing axis it is almost
     all VERTICAL park/retreat motion.  Toward-gain median is 2.9-4.5 mm.  Same
     error as s92's `decel_ratio` and s88's ball model: a magnitude quoted
     without the axis it lives on.

  2. WINDOW.  Over the FULL export window (~10 s past closest approach) 12 of
     32 aborts exceed the 10 mm bar; over the first **3 s** only **2** do, and
     the curve is flat from 0.5 s to 3 s.  Inter-take spacing is 12-15 s, so the
     tail of the window is the operator RESETTING the arm for the next commit,
     not reacting to the abort.  The statistic is drawn from the window the
     behaviour lives in.  Reading the full window would have discarded a third
     of the abort cell for a reset.

⚑ The 2 takes R2 drops are the same 2 the labels already got wrong: both are
labelled `early` and both ran as near-full approaches (EE advance 76.4 / 85.8 mm
against an early median of 2.5).  One (D3_P2 seg 33) is DEFECTS.md §3.  R2 and
the label disagree on nothing else, which is what makes it a screen rather than
a relabelling.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dataset_d3 import ROOT, subjects, _npz, _registration     # noqa: E402

OUT = Path("notes/d3/abort_screen.json")

BAR_MM = 10.0          # frozen, physical: ~1/10 of a bump, ~4x hold creep
REACT_S = 3.0          # the window the abort REACTION lives in
WINS = (0.5, 1.0, 2.0, 3.0, 5.0, None)      # None = full export window


def _take_rows(sub: str):
    sdir = Path(ROOT) / sub
    rec = json.loads((sdir / "takes.json").read_text())
    mo, ee = _npz(sdir / "mocap.npz"), _npz(sdir / "robot_ee.npz")
    m_body, m_seg, m_ta = mo["body"], mo["segment_idx"], mo["t_aligned"]
    m_P = np.stack([mo["x"], mo["y"], mo["z"]], 1)
    e_seg, e_ta = ee["segment_idx"], ee["t_aligned"]
    e_P = np.stack([ee["x"], ee["y"], ee["z"]], 1)

    for take in rec["takes"]:
        lab = take["label"]
        si = int(take["segment_idx"])
        t0, tc = float(take["t_commit"]), float(take["contact"]["t"])
        # `t_window_end` is null on the last take of a session (no next
        # commit to bound it) — fall back to the stream's own end.
        tw = take.get("t_window_end")
        tw = float(tw) if tw is not None else float("inf")
        R_bm, t_bm = _registration(take)
        c = np.asarray(take["achieved_commit"]["at_switch"]["xyz_base"], float)

        w = (e_seg == si) & (e_ta >= t0) & (e_ta < tw)
        te, pe = e_ta[w], e_P[w]
        o = np.argsort(te)
        te, pe = te[o], pe[o]

        h = (m_seg == si) & (m_body == "Observed_Hand")
        th = m_ta[h]
        ph = R_bm.apply(m_P[h]) + t_bm
        o = np.argsort(th)
        th, ph = th[o], ph[o]

        # --- advance from commit at the abort instant (R1) ---
        k = int(np.searchsorted(te, tc).clip(0, te.size - 1))
        adv = 1e3 * float(np.linalg.norm(pe[k] - c))

        # --- signed motion on the CLOSING axis after the abort (R2) ---
        f0 = ph[int(np.searchsorted(th, tc).clip(0, th.size - 1))]
        u = f0 - c
        u[0] = 0.0                      # base +X is UP; closing is horizontal
        u /= np.linalg.norm(u)
        post = te >= tc
        d = (pe[post] - c) @ u * 1e3    # + = toward where the human was
        tp = te[post] - tc

        gains = {}
        for W in WINS:
            m = np.ones_like(tp, bool) if W is None else (tp <= W)
            key = "full" if W is None else f"{W:g}s"
            gains[key] = float(d[m].max() - d[0]) if m.any() else 0.0

        yield dict(subject=sub, segment_idx=si, take_idx=int(lab["take_idx"]),
                   cell=lab["cell"], cue=lab.get("abort_cue_point", "none"),
                   ee_advance_mm=adv, toward_gain_mm=gains,
                   post_window_s=float(tw - tc))


def main() -> int:
    rows = [r for s in subjects() for r in _take_rows(s)]
    A = [r for r in rows if r["cell"] == "A"]
    B = [r for r in rows if r["cell"] != "A"]
    bump_adv = np.array([r["ee_advance_mm"] for r in B])

    key = f"{REACT_S:g}s"
    for r in A:
        r["operator_issue"] = bool(r["toward_gain_mm"][key] > BAR_MM)
        r["hold_confirming"] = bool(r["ee_advance_mm"] <= BAR_MM)
        r["role"] = ("drop" if r["operator_issue"] else
                     "train" if r["hold_confirming"] else "eval_only")

    # window sensitivity — the trap, kept in the artifact so it cannot be lost
    sens = {}
    for W in WINS:
        k = "full" if W is None else f"{W:g}s"
        v = np.array([r["toward_gain_mm"][k] for r in A])
        sens[k] = dict(median=float(np.median(v)), p90=float(np.percentile(v, 90)),
                       max=float(v.max()), n_over_bar=int((v > BAR_MM).sum()))

    roles = {k: [f"{r['subject']}:{r['segment_idx']}" for r in A if r["role"] == k]
             for k in ("train", "eval_only", "drop")}
    art = dict(
        bar_mm=BAR_MM, reaction_window_s=REACT_S,
        bar_basis="physical: ~1/10 of the 95 mm median bump EE travel, ~4x the "
                  "demonstration's own hold creep — NOT the realized distribution",
        n_aborts=len(A), n_bump=len(B),
        bump_ee_advance_mm=dict(median=float(np.median(bump_adv)),
                                p10=float(np.percentile(bump_adv, 10))),
        advance_by_cue={c: dict(
            n=int(sum(r["cue"] == c for r in A)),
            median=float(np.median([r["ee_advance_mm"] for r in A if r["cue"] == c])),
            lo=float(min(r["ee_advance_mm"] for r in A if r["cue"] == c)),
            hi=float(max(r["ee_advance_mm"] for r in A if r["cue"] == c)))
            for c in ("early", "late")},
        window_sensitivity=sens, counts={k: len(v) for k, v in roles.items()},
        roles=roles, takes=A)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(art, indent=1))

    print(f"bump takes n={len(B)}  EE advance median "
          f"{np.median(bump_adv):.1f} mm (p10 {np.percentile(bump_adv, 10):.1f})\n")
    print("window sensitivity — toward-gain on the closing axis, all 32 aborts")
    print(f"  {'window':>7} {'median':>8} {'p90':>8} {'max':>8} {'n>bar':>6}")
    for k, v in sens.items():
        print(f"  {k:>7} {v['median']:8.1f} {v['p90']:8.1f} {v['max']:8.1f} "
              f"{v['n_over_bar']:6d}")
    print(f"\nrole at the {REACT_S:g} s window / {BAR_MM:g} mm bar:")
    for k, v in roles.items():
        print(f"  {k:>9}  n={len(v):2d}  {v if k == 'drop' else ''}")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
