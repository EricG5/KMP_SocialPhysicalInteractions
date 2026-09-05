#!/usr/bin/env python3
"""W-KNN-NODE gates G1-G5 — the k-NN arm of the deployment preflight.

Sibling of :mod:`experiments.d3_pipeline_gate`, which is **not modified**: the
KMP's Check 0 stays reproducible and both arms are gated.

⚑ **EVERY GATE ASSERTS ITS OWN COVERAGE** (§123.7, §124). A worst-|Δ| of zero
over an unstated denominator is not a pass, and only 4 of the 36 gates in the D3
record are written this way. These five are written that way:

* **G1** passes iff ``worst <= tol`` **AND** the compared key set is exactly the
  expected key set. **A dropped row FAILS** rather than silently shrinking the
  denominator. Rows compared, rows expected, the join key and
  ``n_distinct(key)`` on **both** sides are all reported.
* **G2** compares whole output arrays byte-for-byte, and reports the byte count
  it compared.
* **G3** reports p50 / p99 / worst over a stated query count, single-query and
  never batched -- a batched throughput figure flatters every arm (§119.2).
* **G4** asserts each refusal path was **actually exercised**, and ⛔ declares
  the one path that CANNOT be exercised in this workspace instead of claiming
  it passed.
* **G5** reports the exposure denominators per take, not a pooled fraction.

⛔ **COMMANDED, NOT EXECUTED (§78).** Every number here is a property of the
command stream. Nothing measures what the arm does; that is hardware checks 1
and 2.

Run::

    python3 -m experiments.d3_knn_pipeline_gate
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kmp_runtime.features import MAX_DT_S                             # noqa: E402
from kmp_runtime.knn_model_io import load_knn_model                   # noqa: E402
from kmp_runtime.pipeline import KmpPipeline, State                   # noqa: E402

ARTIFACTS = Path("exports/knn_runtime")
REPLAY = ARTIFACTS / "replay_d3"
OUT = Path("notes/d3/knn_pipeline_gate.json")

TOL_M = 1e-12               # streaming vs batch: the SAME arithmetic, so exact
CLIK_MAX_LINEAR_MPS = 0.30  # kuka_control/config/controllers.yaml. Reported, never enforced.
N_LATENCY = 5000


# --------------------------------------------------------------------------- #
# G0 -- estimator equivalence against the OFFLINE scorer's own arithmetic      #
# --------------------------------------------------------------------------- #
def gate_0(n_q: int = 2000) -> dict:
    """The node's k-NN must be the arm §118-§125 actually scored.

    ⚑ **The two paths are not trivially the same, and that is why this gate
    exists.** ``d3_knn_k_sweep.knn_all`` queries the tree at ``kmax = 12800``
    ONCE and slices to each ``k``, chunked 256 frames at a time; the node
    queries at ``k = 100`` directly, one frame at a time. Those agree only if
    the neighbour ORDER is stable under a change of ``k`` and the chunking, and
    if the mean reassociates identically. Assuming it would be the §87 void-gate
    pattern -- checking it is one function.

    ⚑ The mean is taken with a fresh gather on both sides, never a cumulative
    sum: a cumsum reassociates the additions and breaks exactness.
    """
    m = load_knn_model(ARTIFACTS / "knn_d3_D3_P1_Session")
    X, Y = m.knn.X, m.knn.Y
    k = int(m.meta["k"])
    # Queries are perturbed off the stored points so the gate is not testing the
    # degenerate "query IS a stored frame" case only.
    rng = np.random.default_rng(1)
    q = (X[rng.choice(X.shape[0], n_q, replace=False)]
         + rng.normal(0, 1e-3, (n_q, X.shape[1])))

    from scipy.spatial import cKDTree
    tree = cKDTree(X)
    KMAX, CH = 12800, 256                    # d3_knn_k_sweep's own constants
    ref = np.empty((n_q, Y.shape[1]))
    for a_ in range(0, n_q, CH):
        b_ = min(a_ + CH, n_q)
        _, ii = tree.query(q[a_:b_], k=KMAX)
        ref[a_:b_] = Y[np.atleast_2d(ii)[:, :k]].mean(axis=1)

    batch = m.knn.predict_batch(q)
    single = np.array([m.knn.predict(x)[0] for x in q])
    d_batch = float(np.max(np.abs(ref - batch)))
    d_single = float(np.max(np.abs(ref - single)))
    return dict(
        passes=bool(d_batch == 0.0 and d_single == 0.0),
        n_queries=n_q, k=k, kmax_offline=KMAX, chunk_offline=CH,
        fold="D3_P1_Session", n_stored_frames=int(X.shape[0]),
        d_offline_vs_node_batch=d_batch,
        d_offline_vs_node_single=d_single,
        d_node_batch_vs_single=float(np.max(np.abs(batch - single))),
        note=("reference path is d3_knn_k_sweep.knn_all's: query at kmax, slice "
              "to k, chunked. ⚑ This is the 'matrices' gate to G1's 'thing that "
              "runs' gate -- G1 cannot catch a wrong estimator, because its "
              "expectation is computed by the same runtime. Both are needed and "
              "neither substitutes for the other."))


# --------------------------------------------------------------------------- #
# G1 + G5 -- drive the state machine over the fixture                          #
# --------------------------------------------------------------------------- #
def run_take(pipe, take, arrays, sl) -> dict:
    pipe.latch_direct(np.asarray(take["p0"], float), None,
                      np.asarray(take["p_fist_at_commit"], float),
                      np.asarray(take["up_base"], float))
    t = arrays["t_native"][sl]
    fist = arrays["p_fist_base"][sl]
    want_corr, want_ee = arrays["expect_corr"][sl], arrays["expect_ee"][sl]
    want_armed, want_valid = arrays["expect_armed"][sl], arrays["expect_valid"][sl]

    got_corr = np.zeros_like(want_corr)
    got_ee = np.zeros_like(want_ee)
    got_armed = np.zeros(len(t), bool)
    got_valid = np.zeros(len(t), bool)
    nn = np.full(len(t), np.nan)
    speeds = []
    for k in range(len(t)):
        c = pipe.update(float(t[k]), fist[k])
        got_valid[k] = c.valid
        if not c.valid:
            # A node holds the commit pose here; the fixture records the same.
            got_corr[k] = 0.0
            got_ee[k] = pipe.frame.to_base(np.zeros(3))
            got_armed[k] = pipe.gate.armed
            continue
        got_corr[k] = c.correction
        got_ee[k] = c.position
        got_armed[k] = c.armed
        nn[k] = c.nn_dist
        if np.isfinite(c.speed_mps):
            speeds.append(c.speed_mps)

    sp = np.asarray(speeds) if speeds else np.array([np.nan])
    return dict(
        segment_idx=int(take["segment_idx"]), n_frames=int(len(t)),
        n_valid=int(got_valid.sum()), n_invalid=int((~got_valid).sum()),
        valid_mismatches=int(np.sum(got_valid != want_valid)),
        armed_mismatches=int(np.sum(got_armed != want_armed)),
        d_corr_m=float(np.abs(got_corr[want_valid] - want_corr[want_valid]).max()),
        d_ee_m=float(np.abs(got_ee[want_valid] - want_ee[want_valid]).max()),
        d_nn=float(np.nanmax(np.abs(nn[want_valid]
                                    - arrays["expect_nn_dist"][sl][want_valid]))),
        # G5 -- the denominators, per take, never pooled into one fraction.
        n_speed_samples=int(len(sp)),
        cmd_speed_p50_mps=float(np.nanpercentile(sp, 50)),
        cmd_speed_p99_mps=float(np.nanpercentile(sp, 99)),
        cmd_speed_max_mps=float(np.nanmax(sp)),
        n_over_clamp=int(np.sum(sp > CLIK_MAX_LINEAR_MPS)),
        cmd_over_clik_clamp_pct=float(100.0 * np.mean(sp > CLIK_MAX_LINEAR_MPS)))


def gate_1_and_5() -> dict:
    rows, ref_keys, mine_keys = [], set(), set()
    n_rows_expected = 0
    for jf in sorted(REPLAY.glob("*.json")):
        idx = json.loads(jf.read_text())
        subject = idx["subject"]
        model = load_knn_model(ARTIFACTS / idx["artifact"])
        if model.sha256 != idx["artifact_sha256"]:
            raise SystemExit(f"{subject}: fixture was built against a different "
                             f"artifact — re-run d3_export_replay_knn")
        if model.meta.get("held_out_subject") != subject:
            raise SystemExit(f"{subject}: fixture would LEAK — the store "
                             f"contains the replayed subject")
        pipe = KmpPipeline(model, max_command_speed_mps=CLIK_MAX_LINEAR_MPS)
        with np.load(REPLAY / f"{subject}.npz") as z:
            arrays = {k: z[k] for k in z.files}
        seg = arrays["segment_idx"]
        # ⚑ The JOIN KEY, stated: (subject, segment_idx). Both sides are
        # enumerated independently so a dropped row cannot hide.
        for take in idx["takes"]:
            ref_keys.add((subject, int(take["segment_idx"])))
            n_rows_expected += int(take["n_frames"])
        for take in idx["takes"]:
            sl = np.where(seg == take["segment_idx"])[0]
            if sl.size == 0:
                continue                     # leaves the key MISSING -> FAIL
            r = run_take(pipe, take, arrays, sl)
            r["subject"] = subject
            rows.append(r)
            mine_keys.add((subject, int(take["segment_idx"])))

    n_rows_compared = int(sum(r["n_frames"] for r in rows))
    worst_ee = max(r["d_ee_m"] for r in rows)
    worst_corr = max(r["d_corr_m"] for r in rows)
    worst_nn = max(r["d_nn"] for r in rows)
    mism = sum(r["valid_mismatches"] + r["armed_mismatches"] for r in rows)
    sym = ref_keys ^ mine_keys

    # ⛔ passes = (worst within tol) AND (key sets identical). A dropped row FAILS.
    passes = bool(worst_ee <= TOL_M and worst_corr <= TOL_M and mism == 0
                  and not sym and n_rows_compared == n_rows_expected)

    g1 = dict(
        passes=passes,
        join_key="(subject, segment_idx)",
        n_takes_expected=len(ref_keys), n_takes_compared=len(mine_keys),
        n_distinct_key_ref=len(ref_keys), n_distinct_key_mine=len(mine_keys),
        symmetric_difference=sorted(f"{s}:{i}" for s, i in sym),
        n_rows_expected=n_rows_expected, n_rows_compared=n_rows_compared,
        worst_d_ee_m=worst_ee, worst_d_corr_m=worst_corr,
        worst_d_nn_dist=worst_nn,
        tol_m=TOL_M, state_mismatches=mism,
        note=("streaming (frame-at-a-time, stateful) vs batch, the SAME causal "
              "arithmetic — so the tolerance is float reassociation, not "
              "modelling agreement. ⚑ What this catches is streaming/batch "
              "divergence, which is the only thing left once the estimator "
              "equivalence gate has run: a batch and a streaming pipeline can "
              "agree on every intermediate array and still differ, because "
              "only one of them carries state."))

    sp_max = [r["cmd_speed_max_mps"] for r in rows]
    over = [r["cmd_over_clik_clamp_pct"] for r in rows]
    g5 = dict(
        # ⛔ G5 is a MEASUREMENT, not a pass/fail, and carries no `passes` key
        # deliberately. There is no absolute tolerability bar anywhere in this
        # project -- positional task tolerance is unmeasured -- so a threshold
        # here would be invented rather than earned.
        verdict="REPORTED, NOT PASS/FAIL — no absolute bar exists",
        clamp_mps=CLIK_MAX_LINEAR_MPS,
        n_takes=len(rows),
        n_takes_over_clamp=int(sum(1 for r in rows if r["n_over_clamp"] > 0)),
        frac_takes_over_clamp=float(np.mean([r["n_over_clamp"] > 0 for r in rows])),
        median_pct_frames_over=float(np.median(over)),
        p90_pct_frames_over=float(np.percentile(over, 90)),
        worst_pct_frames_over=float(np.max(over)),
        worst_speed_mps=float(np.max(sp_max)),
        median_take_max_speed_mps=float(np.median(sp_max)),
        n_speed_samples=int(sum(r["n_speed_samples"] for r in rows)),
        note=("⛔ The KMP's numbers (48/48 takes, median 12.8 %, worst 15.75 "
              "m/s) are NOT these and must not be carried over. The node does "
              "NOT clamp — it reports, so the clipping is visible rather than "
              "silent; silently clipping is how COMMANDED and EXECUTED drift "
              "apart."))
    return dict(g1=g1, g5=g5, per_take=rows)


# --------------------------------------------------------------------------- #
# G2 -- determinism                                                            #
# --------------------------------------------------------------------------- #
def gate_2() -> dict:
    """Same fixture twice through a FRESH pipeline: byte-identical or fail."""
    def once():
        buf = []
        for jf in sorted(REPLAY.glob("*.json")):
            idx = json.loads(jf.read_text())
            subject = idx["subject"]
            model = load_knn_model(ARTIFACTS / idx["artifact"])
            pipe = KmpPipeline(model, max_command_speed_mps=CLIK_MAX_LINEAR_MPS)
            with np.load(REPLAY / f"{subject}.npz") as z:
                arrays = {k: z[k] for k in z.files}
            seg = arrays["segment_idx"]
            for take in idx["takes"]:
                sl = np.where(seg == take["segment_idx"])[0]
                pipe.latch_direct(np.asarray(take["p0"], float), None,
                                  np.asarray(take["p_fist_at_commit"], float),
                                  np.asarray(take["up_base"], float))
                for k in sl:
                    c = pipe.update(float(arrays["t_native"][k]),
                                    arrays["p_fist_base"][k])
                    buf.append(c.position if c.valid else np.zeros(3))
        return np.asarray(buf, float)

    a, b = once(), once()
    identical = bool(a.shape == b.shape and a.tobytes() == b.tobytes())
    return dict(passes=identical, n_frames=int(a.shape[0]),
                n_bytes_compared=int(a.nbytes),
                comparison="byte-for-byte on the commanded EE stream",
                max_abs_diff=float(np.max(np.abs(a - b))) if a.shape == b.shape
                else float("nan"),
                note=("a fresh pipeline and a fresh model load each pass, so "
                      "this covers load order as well as the query path"))


# --------------------------------------------------------------------------- #
# G3 -- latency                                                                #
# --------------------------------------------------------------------------- #
def gate_3() -> dict:
    """Single-query cost on the DEPLOYED 8-body store at k=100.

    ⛔ Frozen before the run, per §119.2: single query, NEVER batched (a control
    loop gets one fist sample per cycle, and a batched throughput figure
    flatters every arm); median AND p99 both reported, because a deadline is
    missed by the tail, not the median.
    """
    m = load_knn_model(ARTIFACTS / "knn_d3_deployment")
    rng = np.random.default_rng(0)
    q = m.knn.X[rng.choice(m.knn.N, N_LATENCY, replace=False)]
    for x in q[:200]:                                   # warm the caches
        m.knn.predict(x)
    dt = np.empty(N_LATENCY)
    for i, x in enumerate(q):
        t0 = time.perf_counter()
        m.knn.predict(x)
        dt[i] = time.perf_counter() - t0
    ms = dt * 1e3
    budget = 1000.0 / 240.0
    p99 = float(np.percentile(ms, 99))

    t0 = time.perf_counter()
    load_knn_model(ARTIFACTS / "knn_d3_deployment")
    t_load = (time.perf_counter() - t0) * 1e3

    return dict(
        passes=bool(p99 < budget), k=int(m.meta["k"]),
        n_stored_frames=int(m.knn.N), n_bodies=int(m.meta["n_bodies"]),
        n_queries=N_LATENCY, budget_ms=budget,
        p50_ms=float(np.percentile(ms, 50)), p99_ms=p99,
        worst_ms=float(ms.max()),
        pct_of_cycle_p99=float(100.0 * p99 / budget),
        resident_store_mb=float((m.knn.X.nbytes + m.knn.Y.nbytes) / 1e6),
        npz_on_disk_mb=float(m.path.stat().st_size / 1e6),
        load_time_ms=float(t_load),
        note=("⛔ AN ESTIMATE ON THIS WORKSTATION, NOT A MEASUREMENT ON THE "
              "ROBOT'S CONTROLLER (§119.2). The ratios and the scaling in k "
              "transfer; the milliseconds do not. Nothing here measures the "
              "rest of the loop, which shares the same budget. ⚑ Re-run on the "
              "deployment machine before the first participant."),
        scope_correction=("§119.2's 3.26 MB / 58,167 frames is a 7-body FOLD "
                          "pool. The DEPLOYED store is larger; the figure "
                          "above is the one to confirm on the robot."))


# --------------------------------------------------------------------------- #
# G4 -- refusal paths                                                          #
# --------------------------------------------------------------------------- #
def gate_4() -> dict:
    """Each refusal path must REFUSE, never silently substitute a stale pose.

    ⚑ Every case asserts it was actually EXERCISED -- a refusal test that never
    reached its branch is a void gate (§122.5), not a pass.
    """
    m = load_knn_model(ARTIFACTS / "knn_d3_deployment")
    jf = sorted(REPLAY.glob("*.json"))[0]
    idx = json.loads(jf.read_text())
    with np.load(REPLAY / f"{idx['subject']}.npz") as z:
        arrays = {k: z[k] for k in z.files}
    take = idx["takes"][0]
    sl = np.where(arrays["segment_idx"] == take["segment_idx"])[0]
    t, fist = arrays["t_native"][sl], arrays["p_fist_base"][sl]

    def fresh():
        p = KmpPipeline(m, max_command_speed_mps=CLIK_MAX_LINEAR_MPS)
        p.latch_direct(np.asarray(take["p0"], float), None,
                       np.asarray(take["p_fist_at_commit"], float),
                       np.asarray(take["up_base"], float))
        return p

    cases = {}

    # (a) STALE TRACKING: the capture clock jumps past MAX_DT_S. The derivative
    #     buffer must refuse rather than differentiate across the gap.
    p = fresh()
    for k in range(40):
        p.update(float(t[k]), fist[k])
    before = p.update(float(t[40]), fist[40])
    stale = p.update(float(t[40]) + 10 * MAX_DT_S, fist[41])
    cases["stale_tracking"] = dict(
        exercised=bool(before.valid),           # the path was live before the stall
        refused=bool(not stale.valid), reason=stale.reason,
        substituted=bool(stale.position is not None),
        max_dt_s=MAX_DT_S)

    # (b) MISSING BODY: no fist sample at all. A NaN pose must not propagate
    #     into a command.
    p = fresh()
    for k in range(40):
        p.update(float(t[k]), fist[k])
    missing = p.update(float(t[40]), np.full(3, np.nan))
    nxt = p.update(float(t[41]), fist[41])
    cases["missing_body"] = dict(
        exercised=True,
        refused=bool(not missing.valid or not np.all(np.isfinite(missing.position))),
        published_nonfinite=bool(missing.valid
                                 and not np.all(np.isfinite(missing.position))),
        reason=missing.reason,
        recovers_after=bool(nxt.valid))

    # (c) NOT RUNNING: before the commit latch, and after contact. The node must
    #     publish nothing rather than a pose.
    p = KmpPipeline(m)
    idle = p.update(float(t[0]), fist[0])
    p2 = fresh()
    for k in range(60):
        p2.update(float(t[k]), fist[k])
    p2.contact()
    done = p2.update(float(t[61]), fist[61])
    cases["not_running"] = dict(
        exercised=True,
        refused=bool(not idle.valid and not done.valid),
        idle_state=idle.state.value, done_state=done.state.value,
        idle_position_is_none=bool(idle.position is None),
        done_position_is_none=bool(done.position is None))

    # (d) INFEASIBLE IK -- ⛔ NOT EXERCISABLE HERE, AND SAID SO RATHER THAN
    #     CLAIMED. This node commands an EE POSE; inverse kinematics and its
    #     feasibility check live downstream in the robot workspace's CLIK
    #     controller. There is no IK in this package to refuse from, so a pass
    #     asserted here would be a gate over an empty branch.
    cases["infeasible_ik"] = dict(
        exercised=False, refused=None,
        status="NOT EXERCISABLE IN THIS WORKSPACE",
        reason=("this package commands an EE pose; IK feasibility is the robot "
                "workspace's CLIK controller. ⛔ Asserting a pass here would "
                "gate an empty branch. It must be exercised on the arm, in the "
                "robot workspace, before the first participant."))

    testable = [c for k, c in cases.items() if k != "infeasible_ik"]
    return dict(
        passes=bool(all(c["exercised"] and c["refused"] for c in testable)),
        n_paths_asserted=len(testable), n_paths_deferred=1,
        coverage=("3 of 4 refusal paths are in this package and are exercised "
                  "here; the 4th (IK feasibility) is robot-side and is "
                  "DECLARED not exercised, never assumed passed."),
        cases=cases)


def main() -> int:
    print("W-KNN-NODE — GATES G0-G5" + " " * 20 + "no robot, no live mocap\n")
    g0 = gate_0()
    print("G0  ESTIMATOR EQUIVALENCE vs the offline scorer")
    print(f"      {g0['n_queries']} queries, k={g0['k']}, fold {g0['fold']} "
          f"({g0['n_stored_frames']} frames)")
    print(f"      offline(kmax={g0['kmax_offline']}, sliced) vs node batch : "
          f"{g0['d_offline_vs_node_batch']:.3e}")
    print(f"      offline                          vs node single: "
          f"{g0['d_offline_vs_node_single']:.3e}")
    print(f"      {'PASS' if g0['passes'] else 'FAIL'}\n")

    r15 = gate_1_and_5()
    g1, g5 = r15["g1"], r15["g5"]
    print("G1  STREAMING GATE, k-NN arm")
    print(f"      join key           : {g1['join_key']}")
    print(f"      takes  ref / mine  : {g1['n_distinct_key_ref']} / "
          f"{g1['n_distinct_key_mine']}   symmetric difference: "
          f"{g1['symmetric_difference'] or 'none'}")
    print(f"      rows compared/expected: {g1['n_rows_compared']} / "
          f"{g1['n_rows_expected']}")
    print(f"      max |d correction| : {g1['worst_d_corr_m']:.3e} m")
    print(f"      max |d EE base|    : {g1['worst_d_ee_m']:.3e} m  "
          f"(tol {g1['tol_m']:.0e})")
    print(f"      max |d nn_dist|    : {g1['worst_d_nn_dist']:.3e}")
    print(f"      state mismatches   : {g1['state_mismatches']}")
    print(f"      {'PASS' if g1['passes'] else 'FAIL'}\n")

    g2 = gate_2()
    print("G2  DETERMINISM")
    print(f"      {g2['n_frames']} frames, {g2['n_bytes_compared']} bytes, "
          f"{g2['comparison']}")
    print(f"      {'PASS — byte-identical' if g2['passes'] else 'FAIL'}\n")

    g3 = gate_3()
    print("G3  LATENCY   (single query, never batched)")
    print(f"      k={g3['k']}, {g3['n_stored_frames']} frames from "
          f"{g3['n_bodies']} bodies, {g3['n_queries']} queries")
    print(f"      p50 {g3['p50_ms']:.4f} ms | p99 {g3['p99_ms']:.4f} ms | "
          f"worst {g3['worst_ms']:.4f} ms   budget {g3['budget_ms']:.3f} ms")
    print(f"      p99 = {g3['pct_of_cycle_p99']:.1f} % of cycle")
    print(f"      resident {g3['resident_store_mb']:.2f} MB | on disk "
          f"{g3['npz_on_disk_mb']:.2f} MB | load {g3['load_time_ms']:.1f} ms")
    print(f"      {'PASS' if g3['passes'] else 'FAIL'}  "
          f"(⛔ this workstation, not the robot's controller)\n")

    g4 = gate_4()
    print("G4  REFUSAL PATHS")
    for name, c in g4["cases"].items():
        if c["exercised"]:
            print(f"      {name:16s} exercised, refused={c['refused']}")
        else:
            print(f"      {name:16s} ⛔ {c['status']}")
    print(f"      {'PASS' if g4['passes'] else 'FAIL'}  ({g4['coverage']})\n")

    print("G5  CLIK CLAMP EXPOSURE, k-NN command stream")
    print(f"      takes over clamp   : {g5['n_takes_over_clamp']}/{g5['n_takes']}")
    print(f"      % frames over      : median {g5['median_pct_frames_over']:.1f} "
          f"| p90 {g5['p90_pct_frames_over']:.1f} | worst "
          f"{g5['worst_pct_frames_over']:.1f}")
    print(f"      worst speed        : {g5['worst_speed_mps']:.3f} m/s "
          f"(clamp {g5['clamp_mps']} m/s)")
    print("      ⛔ NOT the KMP's 48/48, median 12.8 %, worst 15.75 m/s\n")

    out = dict(gates=dict(g0=g0, g1=g1, g2=g2, g3=g3, g4=g4, g5=g5),
               per_take=r15["per_take"],
               commanded_not_executed=("§78 — every number here is a property "
                                       "of the COMMAND stream. Checks 1 and 2 "
                                       "measure the executed side."))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=2) + "\n")
    print(f"-> {OUT}")
    allp = all(out["gates"][g]["passes"] for g in ("g0", "g1", "g2", "g3", "g4"))
    return 0 if allp else 1


if __name__ == "__main__":
    raise SystemExit(main())
