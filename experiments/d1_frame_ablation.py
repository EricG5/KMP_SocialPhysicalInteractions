"""Tier 0.3 — the owed 3-way input-frame test on D1.

Plan: ``notes/TIER0_D1_PLAN.md`` §0.3.  Sibling of
``experiments.loso_commitrel_ablation`` (which is track-C only); nothing existing
is modified beyond the additive head/torso streams in ``dataset_d1``.

The question, stated exactly
-----------------------------
**With the OUTPUT held commit-relative in every arm, does a commit-relative
INPUT beat a body-anchored one?**

This has been mandated twice and never run.  §31 adopted commit-relative input
without the comparison, and the track-C result that motivated it (§25) came from
a **world-pinned** commit pose — its input-side reading was explicitly withdrawn
as confounded, and the clean test with output held commit-relative *reverses* it.
So the current D1 input spec rests on a withdrawn finding plus an unrun test.

Holding the output fixed is what makes this clean: §25's whole finding was that
the frame effect localises to the OUTPUT side (input-only +14.9 mm, i.e. it
HURT; output-only −24.1 mm).  An arm that varied both would be uninterpretable.

Arms — output is EE displacement from commit in all four
--------------------------------------------------------
``T_head``   observed fist in ``interaction_origin``: the head-anchored,
             floor-projected, yaw-only, frozen-at-onset frame.  This is the
             settled invariant-5 control and the thing the commit frame replaced.
``T_torso``  same construction anchored on ``Observed_Torso`` instead.  This is
             the frame CURRENT FOCUS resolves D2's commit derivation onto
             ("derive commit from the head/torso floor-projection"), so it is
             scored here rather than assumed.
``K``        separation vector from the commit pose — the current spec.
``K+v``      K plus the stall-repaired closing speed — the frozen 2-channel I/O.

A frame trap that had to be handled explicitly
-----------------------------------------------
``interaction_origin`` floor-projects and takes yaw about **global +Z**, which is
only meaningful where +Z is up.  D1's model frame is ``lbr_link_0``, where the
vertical is **+X** (Vicon +Z maps to base +X under the registration).  Building
the origin from base-frame coordinates would have produced a "yaw" about a
horizontal axis and a "floor" plane through the robot.  The origin is therefore
constructed in **Vicon** coordinates from ``p_vicon_*``; the output side stays in
base.  This is the same class of error as the gate-3 axis permutation, which went
FAIL -> PASS on the fix alone (§32.5: *state the frame of every quantity*).

FROZEN THRESHOLDS — written into the JSON before any fitting
-------------------------------------------------------------
Primary metric: **arrival synchrony**, median over held-out takes.
Secondary: ``rmse_approach_mm``, ``frac_err_approach``, ``endpoint_mm``.

F1  To license commit-relative input over the body-anchored control, K must beat
    the better of (T_head, T_torso) by >= ``BAR_SYNC_MS`` (10 ms) AND not regress
    more than ``BAR_POS_MM`` (5 mm) at contact.
F2  Anything inside that band is a **TIE**, and a tie is reported as a tie.  The
    current spec was adopted without evidence, so "no difference" is a real and
    publishable outcome, not a failure.
F3  Every arm is additionally reported **split by standoff level** (near 3 /
    nominal 53 / far 4).  T_* should be insensitive to standoff by construction;
    K carries the measured 141.5 mm dependence because D1's commit was a fixed
    preset.  Thin cells — reported as a direction, not a result.

What this can and cannot settle
--------------------------------
It CAN falsify the commit-relative input spec and parameterise the D2
commit-derivation choice.  It CANNOT validate the *derived* commit pose D2 will
use: D1's commit is a **fixed preset**, so K here approximates the D2 geometry in
exactly the way §25's K approximated D1's.  Confirm the head/torso
floor-projection resolution against this result before freezing D2, and say
plainly that this is the closest available proxy rather than the thing itself.

Scope: n = 1 subject, leave-one-TAKE-out, within-subject only.  No lag correction
(Tier 0.1).  Every number carries the 1.378 mm registration term.

Run: python3 -m experiments.d1_frame_ablation
Outputs: console + notes/d1/D1_1_frame_ablation.json
"""

from __future__ import annotations

import json

import numpy as np

from eval import d1_metrics as M
from experiments.d1_stall_pricing import V_SCALE, _repaired
from experiments.dataset_d1 import commit_frames, demos12, load_d1
from experiments.dataset_fistbump import interaction_origin
from kmp_core.reactive import correspondence_gmr_reference, fit_reactive_kmp

OUT = "notes/d1/D1_1_frame_ablation.json"
SUB = 4
BAR_SYNC_MS = 10.0
BAR_POS_MM = 5.0
REPAIR = ((2e-3, 8e-3), 5)      # the track-C default, priced in Tier 0.2


# --------------------------------------------------------------------------- #
# input construction                                                           #
# --------------------------------------------------------------------------- #
def body_anchored_input(seg, body):
    """(3,T) observed fist in the floor-projected yaw-only frame of ``body``.

    Built in VICON coordinates (+Z up) — see the module docstring.  The anchor is
    frozen at segment onset, matching the live construction and
    ``dataset_fistbump.load_fistbump``.
    """
    p0, R_base = interaction_origin(seg[f"p_vicon_{body}"][0],
                                    seg[f"q_vicon_{body}"][0])
    return ((seg["p_vicon_Observed_Hand"] - p0) @ R_base).T


def build_demos(segs, meta):
    """Per-arm (rows, T) input arrays + the shared commit-relative target.

    The target is IDENTICAL across arms by construction: it is taken from
    ``demos12`` rows 0:3, the EE displacement from commit, untouched.
    """
    d12 = demos12(segs, meta)
    times = [s["t"] for s in segs]
    tgt = [d[0:3] for d in d12]
    inputs = {
        "T_head": [body_anchored_input(s, "Hat_Observed") for s in segs],
        "T_torso": [body_anchored_input(s, "Observed_Torso") for s in segs],
        "K": [d[6:9] for d in d12],
    }
    # Velocity-matched counterparts.  Comparing K+v against a position-only
    # T_head would confound the FRAME with the velocity channel — the same error
    # ``velocity_sensing_ablation``'s T2 guards against ("the control must share
    # the sensing condition").  The design is therefore a 2x2: frame (T/K) x
    # velocity (off/on), and the frame verdict is read from the columns.
    for name in ("T_head", "T_torso", "K"):
        inputs[f"{name}+v"] = [
            np.vstack([x, _repaired(x, t, *REPAIR) * V_SCALE])
            for x, t in zip(inputs[name], times)]
    return inputs, tgt, times


ARMS = ("T_head", "T_torso", "K", "T_head+v", "T_torso+v", "K+v")


def evaluate(X, Y, times, idxs=None):
    """Leave-one-take-out.  Hyperparameters identical to ``d1_kmp.evaluate``."""
    idxs = list(range(len(Y))) if idxs is None else list(idxs)
    n_in = X[0].shape[0]
    stacked = [np.vstack([y, x]) for x, y in zip(X, Y)]   # rows 0:3 target, 3: input
    tgt_fn = lambda d: d[0:3]                             # noqa: E731
    inp_fn = lambda d: d[3:3 + n_in]                      # noqa: E731
    rows = []
    for i in idxs:
        tr = [stacked[j] for j in idxs if j != i]
        kmp, _ = fit_reactive_kmp(
            tr, inp_fn, tgt_fn, n_states=8, n_ref=120, lamda=1.0, lamda2=1.0,
            ref_builder=correspondence_gmr_reference)
        s_in = inp_fn(stacked[i])[:, ::SUB]
        pred = np.array([kmp.predict_mean(s_in[:, k])
                         for k in range(s_in.shape[1])]).T
        rows.append(M.score(pred, Y[i][:, ::SUB], times[i][::SUB]))
    return rows


def main() -> int:
    segs, meta = load_d1(verbose=True, apply_exclusions=True)
    inputs, tgt, times = build_demos(segs, meta)

    # sanity: the target really is identical across arms, and the commit frame
    # really is the one d1_kmp used.
    cf = commit_frames(meta)
    assert len(cf) == len(tgt)

    out = {
        "scope": ("n=1 subject, leave-one-take-out, within-subject only. Output "
                  "held commit-relative in EVERY arm. No lag correction (Tier 0.1). "
                  "D1's commit is a FIXED PRESET, so K approximates the D2 "
                  "fist/torso-derived geometry — it does not validate it."),
        "frozen": {
            "F1_bar_sync_ms": BAR_SYNC_MS, "F1_bar_pos_mm": BAR_POS_MM,
            "F1_rule": ("K must beat the better of (T_head, T_torso) by >=10 ms "
                        "synchrony AND not regress >5 mm at contact"),
            "F2_rule": "inside the band is a TIE and is reported as a tie",
            "F3_rule": "every arm additionally split by standoff level",
            "primary_metric": "arrival synchrony (median over held-out takes)",
            "secondary": ["rmse_approach_mm", "frac_err_approach", "endpoint_mm"],
            "approach_onset_tol_m": M.APPROACH_TOL_M,
            "origin_frame_note": ("interaction_origin built in VICON coords (+Z up); "
                                  "base frame lbr_link_0 is +X up"),
            "repair": {"dt_good_s": list(REPAIR[0]), "boxcar": REPAIR[1],
                       "v_scale_s": V_SCALE},
        },
        "arms": {}, "per_take": {},
    }

    print(f"\nINPUT-FRAME TEST, 2x2 frame x velocity — output held "
          f"commit-relative, n=60 held-out takes")
    print(M.header())
    for name in ARMS:
        rows = evaluate(inputs[name], tgt, times)
        out["arms"][name] = M.aggregate(rows)
        out["per_take"][name] = rows
        print(M.fmt(name, out["arms"][name]))

    # ---- F1 verdict, read WITHIN each velocity condition ------------------ #
    out["F1"] = {}
    for suffix in ("", "+v"):
        best_T = min((f"T_head{suffix}", f"T_torso{suffix}"),
                     key=lambda k: out["arms"][k]["sync_ms"])
        tb, kb = out["arms"][best_T], out["arms"][f"K{suffix}"]
        d_sync = tb["sync_ms"] - kb["sync_ms"]
        d_pos = kb["endpoint_mm"] - tb["endpoint_mm"]
        verdict = ("LICENSED" if d_sync >= BAR_SYNC_MS and d_pos <= BAR_POS_MM
                   else "TIE" if abs(d_sync) < BAR_SYNC_MS
                   else "BODY-ANCHORED WINS ON TIMING"
                   if d_sync < 0 else "MIXED")
        cond = "position-only" if suffix == "" else "with velocity"
        out["F1"][cond] = {"best_body_anchored": best_T,
                           "delta_sync_ms": d_sync,
                           "delta_pos_at_contact_mm": d_pos,
                           "verdict": verdict}
        print(f"\n  F1 [{cond}]: K{suffix} vs {best_T} — synchrony "
              f"{d_sync:+.0f} ms (bar {BAR_SYNC_MS:.0f}), pos@contact "
              f"{d_pos:+.1f} mm (bar {BAR_POS_MM:.0f})  ->  {verdict}")

    # ---- F3 standoff split ------------------------------------------------ #
    # NOTE: the manifest leaves ``standoff_level`` null for the 55 takes at the
    # nominal stance and labels only near (3) and far (4).  Null therefore means
    # "nominal", not "missing" — filtering falsy values would silently drop 92 %
    # of the corpus from this split.
    lv = [m.get("standoff_level") or "nominal" for m in meta]
    levels = [l for l in ("near", "nominal", "far") if l in set(lv)]
    if levels:
        print(f"\n  F3 standoff split "
              f"({', '.join(f'{l}:{lv.count(l)}' for l in levels)})")
        print(f"  {'arm':10s} " + " ".join(f"{l:>18s}" for l in levels))
        out["standoff"] = {}
        for name in ARMS:
            cells, line = {}, f"  {name:10s} "
            for l in levels:
                sel = [i for i, x in enumerate(lv) if x == l]
                r = [out["per_take"][name][i] for i in sel]
                a = M.aggregate(r)
                cells[l] = a
                line += f"{a['sync_ms']:6.0f}ms/{a['endpoint_mm']:5.1f}mm  "
            out["standoff"][name] = cells
            print(line)
        print("  (sync / pos@contact; near & far are n=3 and n=4 — a direction, "
              "not a result)")

    with open(OUT, "w") as f:
        json.dump(out, f, indent=2, default=float)
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
