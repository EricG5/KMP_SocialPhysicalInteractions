W-KNN-NODE — build the deployable k-NN ROS2 node and its export artifact.
BUILD + GATE. No new evaluation, no re-tuning, nothing adopted beyond what §118–§124
already decided.

PURPOSE
Produce (a) a self-contained k-NN estimator node that runs in ROS2, (b) the exported
data artifact it consumes, (c) a reproduction gate proving the node's online output
matches the offline scorer. Testable end-to-end INSIDE this workspace against replayed
bags; then shipped to the ROS2 robot workspace as a directory with no dependency on
this workspace's code.

⛔ SAFETY CHECKS ARE OUT OF SCOPE. The robot workspace already carries node-level
checks and the independent envelope is being built there. Do NOT implement velocity/
accel/jerk limits, workspace cages, force limits or E-stop logic here. DO expose the
signals that envelope will need (see Deliverable 1, §5).

---
FROZEN SPEC — copy verbatim into the node's header, do not re-derive

  estimator     k-NN, uniform (unweighted) neighbour mean
  k             100  [see DECISION 1]
  input         P0 = [sep_to_commit (3-vec), closing (scalar)]
  distance      RAW Euclidean on the input vector. ⛔ DO NOT STANDARDISE.
                §122: standardising costs 7.2 pts. Channel shares are set by unit
                accident (sep_x 49.2 / sep_z 45.8 / sep_y 1.1 / closing 3.8) and the
                raw metric happens to down-weight sep_y correctly on this corpus.
                ⚑ This is corpus-lucky, not principled — record it as such, ship it
                anyway, and do not "fix" it.
  weighting     uniform. Distance-weighted was tested and does not beat raw (§122).
  output        commit-relative EE displacement
  featurizer    CAUSAL, not centred. The node runs causal; the centred variant exists
                only in offline scoring and must not be shipped.
  gate          §57 gate applied INSIDE the loop, on the command that executes
  rate          240 Hz, 4.167 ms budget

  commit        p_commit = P_floor(Observed_Torso) + 1.1277·up
                            − 0.160·û_horiz(robot→torso)
                Torso marker supplies HORIZONTAL POSITION ONLY. 1.1277 m is a corpus
                constant, floor-referenced. ⛔ D2's α·head_height rule is RETIRED —
                if any code path reads head height for commit derivation, delete it.
  origin        interaction_origin = floor-projected receiver head position,
                yaw-only rotation FROZEN AT ONSET, zero added offset (legacy_euler).
                ⛔ INPUT CONDITIONING ONLY. The origin never poses the robot.
                Three distinct poses, keep them separate in code and in naming:
                (1) invitation — robot-frame, fixed, square to base, pre-onset
                (2) origin — input conditioning
                (3) interactive target — the node's output
  ⛔ SHIP WHAT WAS EVALUATED. The live hand-relative output frame (Variant B) is NOT
     in the D3 evaluation. Do not implement it here.

SELECTION RULE, to be written into the node docstring and never changed:
  "Select the smoothest k within the band where arrival is inside floor of its
   maximum." Arrival is flat k=21→100 (88.8 / 89.1 / 87.5, spread 1.6 vs the 3.59
   floor); jerk falls 924→575, clearing the 210.2 floor. → k = 100.
  ⛔ k IS FROZEN BEFORE THE FIRST PARTICIPANT AND IS NOT TUNED LIVE. §117.5 precedent:
     nested per-fold selection of the gap scale picked three different values across
     eight folds and lost to its own fixed default by 4.7 points.

---
⚑ DECISION 1 — k ON AN 8-BODY STORE. RECORD THE ANSWER, DO NOT DECIDE IT SILENTLY.

k = 100 was selected on LOSO folds trained on 7 bodies (~253 takes). The deployed
store trains on ALL 8 bodies — a pool roughly 14 % larger — so k = 100 is a smaller
FRACTION of stored frames than it was when selected. §121.7 established that neither
k nor k/pool is invariant across volume, so there is no free answer.

Default: KEEP k = 100 ABSOLUTE. Record the fraction shift explicitly, and record
k = 114 (fraction-preserving) as the alternative considered and not taken.
⛔ Do NOT re-sweep k on the 8-body store to choose between them — that is test-set
tuning with no held-out data left. If the choice feels unresolvable, say so and ship
the absolute value; a declared arbitrary choice is admissible, a fitted one is not.

⚑ DECISION 2 — FULL-CORPUS STORE IS SAFE FOR THIS ESTIMATOR, AND SAY WHY.
§121.5 found the KMP scores 9.1 pts HIGHER on 14 bounds-selected takes than on all
253, while the k-NN is flat (87.5 → 89.1). A local average is not corrupted by a poor
demonstration the way a global map is. So ship the full corpus. Record this reasoning
in the export README — it is the justification for not curating the deployed store,
and it is estimator-specific.

---
DELIVERABLE 1 — THE NODE

1. Loads the export artifact at startup. No fitting at runtime, no training code
   shipped, no dependency on robInfLib or on this workspace's fit modules.
2. Subscribes: Vicon rigid bodies (Hat_Observed, Observed_Torso, robot_top) and the
   live observed hand pose. Publishes: commanded EE pose.
3. Implements the DMP↔KMP handoff contract unchanged: the handoff pose is obtained by
   QUERYING THE ESTIMATOR WITH THE CURRENTLY OBSERVED HAND POSE, guaranteeing
   continuity at handoff. The robot does not need to start at a demonstrated pose.
4. DETERMINISTIC. No random tie-breaking in neighbour selection — specify and
   document the tie-break rule so replay is bit-reproducible.
5. ⚑ PUBLISHES MEAN NEIGHBOUR DISTANCE as a diagnostic topic, every cycle.
   Rationale: the KMP's eq.26 covariance was the only off-support signal and it does
   not exist for a k-NN. Mean neighbour distance is the natural substitute, is free to
   compute, and the robot workspace's envelope may want it.
   ⛔ It is UNCALIBRATED. Publish it, do not gate on it, and do not claim it means
      anything until it is scored offline against the support proxies (§110 found the
      KMP's covariance tracked support at only ρ = +0.24 — assume no better here).
6. Refuses on stale tracking / missing bodies / infeasible IK, matching the existing
   node's behaviour. ⛔ It must REFUSE, never silently substitute a stale pose.

DELIVERABLE 2 — THE EXPORT ARTIFACT

Self-contained directory, versioned, with a manifest. Contents:
  - the stored frames: input vectors [sep_to_commit, closing] and their commit-relative
    output displacements, all 8 bodies, all 320 takes
  - the commit derivation constants (1.1277, 0.160) and the frames convention
  - k, the distance metric, the weighting scheme, the featurizer variant
  - h_tool = 0.378 (the DEPLOYMENT prop, not the registration tool's 0.1865 — D2-9 #12)
  - h_base, DH, control rate
  - a manifest recording: corpus (D3), n bodies, n takes, n stored frames, build
    commit hash, and the frozen selection rule verbatim
  - README carrying DECISION 1, DECISION 2 and the raw-metric note above

⚑ REPORT RESIDENT SET AND LOAD TIME. §119.2 measured 3.26 MB for the in-memory store
and every arm inside the 4.167 ms p99 budget (k=12800 at 48.4 %). Confirm on the
deployment machine, do not assume it transfers.

DELIVERABLE 3 — GATES. Each MUST ASSERT ITS OWN COVERAGE (§123.7, §124).

  G1  STREAMING GATE, k-NN arm. Replay bags through the node; compare the node's
      per-frame commanded EE against the offline scorer's prediction for the same
      take. Target: max |Δ EE| at the same order as the KMP's Check 0 (1.85e-14 m
      over 48 takes / 23,650 frames).
      ⛔ REPORT rows compared / rows expected, the join key, and n_distinct(key) on
         BOTH sides. A worst-|Δ| of zero over an unstated denominator is not a pass.
      ⛔ passes = (worst == 0.0 within tolerance) AND (set(ref) ^ set(mine) == ∅).
         A dropped row must FAIL. Only 4 of 36 gates in the D3 record are written this
         way — write this one that way.
  G2  DETERMINISM. Same bag twice, byte-identical output.
  G3  LATENCY. p99 per-cycle inside 4.167 ms on the deployment machine, k = 100,
      8-body store. Report p50 / p99 / worst.
  G4  REFUSAL PATHS. Stale tracking, missing body, infeasible IK each trigger a
      refusal and not a substitution. Assert each path is actually exercised.
  G5  CLIK CLAMP EXPOSURE on the k-NN command stream: fraction of takes commanding
      above 0.30 m/s, median % of frames, worst speed. ⚑ The KMP's numbers (48/48
      takes, median 12.8 %, worst 15.75 m/s) are NOT the k-NN's and must not be
      carried over — the k-NN commands jerk 575 vs 329.

DELIVERABLE 4 — REGENERATE THE PREFLIGHT PACK FOR THE k-NN ARM

⚠ `exports/kmp_runtime/preflight/check1.npz` replays the KMP's command stream: 6 takes
declared by rule, where "both jerk extremes / worst clamp exposure / median" were
computed on the KMP's distribution. Hardware Check 1 as currently specced would
certify an arm that is not being deployed.

Rebuild with the same builder and the same declaring rule, on the k-NN k=100 stream.
Keep the KMP stream as a second arm if it is free. Recompute the commanded jerk ratio
table (median / p90 / worst) at 240 / 120 / 60 / 30 Hz for the k-NN arm — ⛔ the
×11.4 / ×41.6 targets are the KMP's and do not transfer. ⚑ A jerk ratio carries its
sampling rate or it means nothing.

---
⛔ TRAPS
  - Do not standardise the distance metric. Do not distance-weight. Do not re-sweep k.
  - Do not implement Variant B, the gap channel, the progress channel, or any input
    beyond P0. All were evaluated and none was adopted.
  - Do not delete or "clean up" the raw-metric channel-share accident. It is load-
    bearing and it is documented as luck.
  - Do not re-fit anything to compensate for a controller. That decision belongs to
    Check 1's outcome, and the response to a Check 1 failure is a controller/seam
    change, never a model change.
  - COMMANDED ≠ EXECUTED (§78) still binds on everything in this order. Nothing here
    measures executed behaviour; that is Check 1 and Check 2.

OUTPUT
A new numbered section in kmp_development.md: what was built, the two decisions with
their recorded reasoning, all five gates with denominators, the k-NN jerk-ratio table,
and the export manifest. Plus the shippable directory.

⛔ SCOPE: D3 only, D2 not reportable.