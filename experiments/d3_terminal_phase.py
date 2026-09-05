#!/usr/bin/env python3
"""B — is the terminal-velocity failure PHASE or MAGNITUDE?  (§127.19)

⚑ THE QUESTION.  The models are not slow: their ``v_peak`` EXCEEDS the
demonstration's (KMP 0.311 vs 0.242).  They arrive stopped anyway.  So the
defect is not "not enough speed" but "speed spent at the wrong time".  This
quantifies that per take, with the demonstration as the unfitted control.

**Primary statistic — SURVIVAL** = ``v_star / v_peak``: the fraction of an arm's
own peak closing speed still present at contact.  It is SELF-NORMALISED, so it
cannot be moved by an arm simply being faster or slower overall — which is
exactly what ``v_star`` alone cannot separate.  The demonstration contacts at
essentially its own maximum, so its survival is ~1.

**Secondary — LOCAL SLOPE** = ``v_shift - v_star`` at t* - 25 ms (SHIFT_S, the
D2-5 cross-stream ceiling).  Positive = still decelerating into contact.

⛔ CACHED RE-READ, NO REFIT.  Runs off ``contact_velocity_d3_recut.json``'s
per-take rows, joined to ``phase_input_recut.json`` for the per-take arrival
flag so every number can also be read on the ARRIVED subset (§127.18 showed
conditioning MATTERS and moves things the unhelpful way).

⚠ Survival is unreadable when ``v_peak`` is near zero, and it is SIGNED: a
negative ``v_star`` gives negative survival.  Both are reported, never hidden in
a median.  Windows 50/100/150 ms are all carried — a derivative-order statistic
must show its window (§115.1).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

CV = Path("notes/d3/contact_velocity_d3_recut.json")
PI = Path("notes/d3/phase_input_recut.json")
OUT = Path("notes/d3/terminal_phase.json")

QUOTE_W, SHIFT_S = "w100", 0.025
ARRIVAL_ARM = "P0 [sep,closing]"   # the shipped input spec

FROZEN = dict(
    primary="survival = v_star / v_peak, per take, median over takes",
    secondary="local slope = v_shift(t*-25ms) - v_star",
    prediction=(
        "PHASE fault  => survival << demo's while v_peak >= demo's.  "
        "MAGNITUDE fault => v_peak < demo's with survival comparable.  "
        "The two are distinguishable and the corpus can tell them apart."),
    control="the demonstration is unfitted; its survival is the bar",
    caveat=("survival is signed and blows up as v_peak -> 0; n_unreadable "
            "(|v_peak| < 0.02 m/s) is reported per arm and those takes are "
            "EXCLUDED from the median rather than clipped"),
    arrival_join=("arrival flag comes from phase_input_recut.json's "
                  f"'{ARRIVAL_ARM}' rows — ⚑ it is the SHIPPED arm's arrival, "
                  "used as one consistent partition across arms so the subsets "
                  "are comparable; it is NOT each arm's own arrival"),
)
VPEAK_MIN = 0.02


def main() -> int:
    cv = json.loads(CV.read_text())
    rows = cv["arms"]["shipped"]["rows"]
    arrived = {(r["subject"], r["segment_idx"]): (not r["never_arrives"])
               for r in json.loads(PI.read_text())["rows"][ARRIVAL_ARM]}

    out = {}
    for arm, rs in rows.items():
        blk = {}
        for w in ("w50", "w100", "w150"):
            vs = np.array([r[f"v_star_{w}"] for r in rs], float)
            vp = np.array([r[f"v_peak_{w}"] for r in rs], float)
            sh = np.array([r[f"v_shift_{w}"] for r in rs], float)
            ok = np.isfinite(vs) & np.isfinite(vp) & (np.abs(vp) >= VPEAK_MIN)
            arr = np.array([arrived.get((r["subject"], r["segment_idx"]), False)
                            for r in rs], bool)

            def stat(m):
                m = m & ok
                if m.sum() == 0:
                    return dict(n=0, survival=None, v_star=None, v_peak=None,
                                local_slope=None, decelerating_pct=None)
                sv = vs[m] / vp[m]
                return dict(
                    n=int(m.sum()),
                    survival=round(float(np.nanmedian(sv)), 3),
                    v_star=round(float(np.nanmedian(vs[m])), 4),
                    v_peak=round(float(np.nanmedian(vp[m])), 4),
                    local_slope=round(float(np.nanmedian(sh[m] - vs[m])), 4),
                    decelerating_pct=round(
                        100.0 * float(np.nanmean(sh[m] > vs[m])), 1))

            blk[w] = dict(all=stat(np.ones_like(ok)), arrived=stat(arr),
                          n_unreadable=int((~ok).sum()))
        out[arm] = blk

    demo_sv = out["demo"][QUOTE_W]["all"]["survival"]
    doc = dict(
        test="B — phase vs magnitude in the terminal velocity (§127.19)",
        status="cached re-read; no model fitted",
        frozen_before_running=FROZEN,
        sources=[str(CV), str(PI)],
        quoted_window=QUOTE_W, shift_s=SHIFT_S, vpeak_min_mps=VPEAK_MIN,
        arms=out,
        verdict=dict(
            demonstration_survival=demo_sv,
            note="survival ~1 means the demonstration contacts AT its own peak"),
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(doc, indent=1, default=str))

    print(f"window {QUOTE_W}   survival = v*/v_peak   (demo is the control)\n")
    print(f"{'arm':14s} {'n':>4} {'v_peak':>8} {'v*':>8} {'SURVIVAL':>9} "
          f"{'slope':>8} {'decel%':>7} | {'ARRIVED surv':>13} {'n':>4}")
    def _f(x, w, p=4):
        # ⚑ `hold` is stationary, so |v_peak| < VPEAK_MIN on every take and the
        # whole row is legitimately unreadable.  Print that, never a zero.
        return f"{x:{w}.{p}f}" if isinstance(x, (int, float)) else f"{'--':>{w}}"

    for a, b in out.items():
        d, ar = b[QUOTE_W]["all"], b[QUOTE_W]["arrived"]
        print(f"{a:14s} {d['n']:4d} {_f(d['v_peak'],8)} {_f(d['v_star'],8)} "
              f"{_f(d['survival'],9,3)} {_f(d['local_slope'],8)} "
              f"{_f(d['decelerating_pct'],7,1)} | {_f(ar['survival'],13,3)} "
              f"{ar['n']:4d}")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
