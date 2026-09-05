"""D3 preflight CHECK 0 — drive the state machine against the D3 fixture.

Sibling of :mod:`experiments.d2_pipeline_gate`, which is **not modified**.
⚑ The streaming gate had only ever run against the D2 fold artifacts. The
pipeline CODE is unchanged, so the D2 run covers the logic — but nothing had
exercised the streaming path on the **D3 model the node will load**, and the
whole point of a streaming gate is that it tests STATE, which is carried by the
code AND primed by the model.

Original D2 docstring follows.
---
Q5 (offline half) — drive the deployment state machine against the fixture.

This is the end-to-end port gate.  :mod:`experiments.d3_export_model` proves the
*matrices*; :mod:`experiments.d2_causal_check` prices the *derivative*.  This
proves the **thing that actually runs**: commit latch -> causal closing speed ->
gate latch -> predict -> to_base, one frame at a time, exactly as the node will,
against ``exports/kmp_runtime/replay/``.

Why frame-at-a-time matters
----------------------------
Every offline script in this workspace computes whole-take arrays.  The node
cannot.  A batch pipeline and a streaming one can agree on every intermediate
array and still differ, because the streaming one carries **state** -- the gate
latch, the derivative buffer, the last command.  Nothing else in this workspace
exercises that state, so nothing else would catch a latch that resets on a
dropout or a buffer that differentiates across a gap.

⚑ **The fixture's expectation was computed by the same runtime**, so this gate
cannot catch a wrong *formula* -- ``d3_export_model``'s cache gate does that,
against numbers frozen before this code existed.  What this catches is the
**streaming/batch divergence**, which is the only thing left.  Both gates are
needed and neither substitutes for the other.

Run::

    python3 -m experiments.d2_pipeline_gate
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from kmp_runtime.model_io import load_model
from kmp_runtime.pipeline import KmpPipeline, State

REPLAY = Path("exports/kmp_runtime/replay_d3")
ARTIFACTS = Path("exports/kmp_runtime")
OUT = Path("notes/d3/pipeline_gate_d3.json")

TOL_M = 1e-12           # streaming vs batch: the SAME arithmetic, so exact
# The CLIK controller's clamp (kuka_control/config/controllers.yaml). Not
# enforced -- reported, so B2 is visible rather than silently clipped.
CLIK_MAX_LINEAR_MPS = 0.30


def run_take(pipe: KmpPipeline, take: dict, arrays: dict, sl) -> dict:
    pipe.latch_direct(np.asarray(take["p0"], float), None,
                      np.asarray(take["p_fist_at_commit"], float),
                      np.asarray(take["up_base"], float))
    t = arrays["t_native"][sl]
    fist = arrays["p_fist_base"][sl]
    want_corr = arrays["expect_corr"][sl]
    want_ee = arrays["expect_ee"][sl]
    want_armed = arrays["expect_armed"][sl]
    want_valid = arrays["expect_valid"][sl]

    got_corr = np.zeros_like(want_corr)
    got_ee = np.zeros_like(want_ee)
    got_armed = np.zeros(len(t), bool)
    got_valid = np.zeros(len(t), bool)
    n_invalid = 0
    speeds = []
    for k in range(len(t)):
        c = pipe.update(float(t[k]), fist[k])
        got_valid[k] = c.valid
        if not c.valid:
            n_invalid += 1
            # A node holds the commit pose here; the fixture records the same.
            got_corr[k] = 0.0
            got_ee[k] = pipe.frame.to_base(np.zeros(3))
            got_armed[k] = pipe.gate.armed
            continue
        got_corr[k] = c.correction
        got_ee[k] = c.position
        got_armed[k] = c.armed
        if np.isfinite(c.speed_mps):
            speeds.append(c.speed_mps)

    speeds = np.asarray(speeds) if speeds else np.array([np.nan])
    return dict(
        segment_idx=take["segment_idx"], n_frames=int(len(t)),
        n_invalid=n_invalid,
        valid_mismatches=int(np.sum(got_valid != want_valid)),
        d_corr_m=float(np.abs(got_corr[want_valid] - want_corr[want_valid]).max()),
        d_ee_m=float(np.abs(got_ee[want_valid] - want_ee[want_valid]).max()),
        armed_mismatches=int(np.sum(got_armed != want_armed)),
        cmd_speed_p99_mps=float(np.nanpercentile(speeds, 99)),
        cmd_speed_max_mps=float(np.nanmax(speeds)),
        cmd_over_clik_clamp_pct=float(
            100.0 * np.mean(speeds > CLIK_MAX_LINEAR_MPS)))


def main() -> int:
    rows = []
    for jf in sorted(REPLAY.glob("*.json")):
        idx = json.loads(jf.read_text())
        subject = idx["subject"]
        model = load_model(ARTIFACTS / idx["artifact"])
        if model.sha256 != idx["artifact_sha256"]:
            raise SystemExit(f"{subject}: fixture was built against a different "
                             f"artifact — re-run d3_export_replay")
        pipe = KmpPipeline(model, max_command_speed_mps=CLIK_MAX_LINEAR_MPS)
        with np.load(REPLAY / f"{subject}.npz") as z:
            arrays = {k: z[k] for k in z.files}
        seg = arrays["segment_idx"]
        for take in idx["takes"]:
            sl = np.where(seg == take["segment_idx"])[0]
            r = run_take(pipe, take, arrays, sl)
            r["subject"] = subject
            rows.append(r)

    passed = all(r["d_ee_m"] < TOL_M and r["d_corr_m"] < TOL_M
                 and r["armed_mismatches"] == 0 and r["valid_mismatches"] == 0
                 for r in rows)
    spd = np.array([r["cmd_speed_max_mps"] for r in rows])
    over = np.array([r["cmd_over_clik_clamp_pct"] for r in rows])

    res = dict(
        test="D3 preflight check 0 — streaming pipeline vs the D3 replay fixture",
        what_this_catches="streaming/batch divergence in the STATEFUL parts: the "
                          "gate latch, the derivative buffer, the last command. "
                          "It cannot catch a wrong formula — d3_export_model's "
                          "cache gate does that, against frozen numbers.",
        tol_m=TOL_M, n_takes=len(rows), passed=bool(passed),
        max_d_ee_m=float(max(r["d_ee_m"] for r in rows)),
        max_d_corr_m=float(max(r["d_corr_m"] for r in rows)),
        total_armed_mismatches=int(sum(r["armed_mismatches"] for r in rows)),
        total_valid_mismatches=int(sum(r["valid_mismatches"] for r in rows)),
        clik_clamp=dict(
            max_linear_velocity_mps=CLIK_MAX_LINEAR_MPS,
            source="lbr-stack kuka_control/config/controllers.yaml",
            takes_exceeding=int(np.sum(spd > CLIK_MAX_LINEAR_MPS)),
            worst_commanded_mps=float(np.nanmax(spd)),
            median_pct_frames_over=float(np.median(over)),
            note="the pipeline does NOT clamp. Silently clipping is exactly how "
                 "COMMANDED and EXECUTED drift apart (§71). It reports, and "
                 "HARDWARE_CHECKS_FIRST_HOUR check 1 measures what the arm does."),
        rows=rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=2) + "\n")

    print("Q5 (offline) — STREAMING PIPELINE vs REPLAY FIXTURE\n")
    print(f"  {len(rows)} takes, frame-at-a-time, stateful")
    print(f"  max |d correction| : {res['max_d_corr_m']:.3e} m")
    print(f"  max |d EE base|    : {res['max_d_ee_m']:.3e} m   (tol {TOL_M:.0e})")
    print(f"  gate-latch mismatches: {res['total_armed_mismatches']}")
    print(f"  validity mismatches  : {res['total_valid_mismatches']}")
    print("  " + ("PASS" if passed else "**FAIL**"))
    c = res["clik_clamp"]
    print(f"\n  ⚑ COMMANDED SPEED vs the CLIK clamp ({CLIK_MAX_LINEAR_MPS} m/s):")
    print(f"      {c['takes_exceeding']}/{len(rows)} takes command above it; "
          f"worst {c['worst_commanded_mps']:.3f} m/s")
    print(f"      The node does not clamp — it reports. This is blocker B2 in "
          f"notes/ROS2_PORT_INVESTIGATION.md;\n      "
          f"HARDWARE_CHECKS_FIRST_HOUR check 1 is what measures the executed side.")
    print(f"\n-> {OUT}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
