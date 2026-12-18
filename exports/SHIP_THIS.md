# What to copy to the robot workspace — 2026-09-06

⛑ **Two trees ship. Everything else in `exports/` is quarantined and must not travel.**

| ship | tree | why |
|---|---|---|
| ✅ **YES** | **`knn_runtime/`** | **the DEPLOYED estimator** (k-NN, k = 100). Certified by `experiments/d3_knn_pipeline_gate.py`, which targets this path — G0–G5 all PASS, re-run 2026-09-06 on this exact tree |
| ✅ **YES** | **`kmp_runtime/`** | **NOT deployed.** Ships so hardware check 1 can run on **both** arms and the two open forks (§2a `k`, §132.11 family) are decidable at the bench |
| ⛔ **NO** | `_backup_retired_cut/` | retired-cut artifacts, each with a `DO_NOT_SHIP.md` |

## ⚑ Two hazards removed today — read this before copying from an older checkout

1. ⛔ **`exports/knn_ros2/` is GONE — it was the retired-cut store** (65 339 frames vs the correct
   52 669; the one with the **5.276 ms** query against a 4.167 ms budget). It was the most
   dangerous tree in here because it carried the ROS2 node code beside the store and so looked the
   most drop-in-ready, and **no script built or maintained it.** ✅ **The node code now lives at
   `knn_runtime/node/`** — one tree, the one the gate certifies.
2. ⛔ **`kmp_runtime/` held D2 PILOT stores** (`kmp_d2_*`, 2026-08-21) beside the D3 ones. A loader
   globbing `*.npz` matched both corpora, and `kmp_d2_deployment.npz` sorts BEFORE
   `kmp_d3_deployment.npz`. Quarantined.

## Inside each tree

```
HANDOFF.md          read first
README.md           (knn only) the node contract
node/               (knn only) predict-only ROS2 code — features, predict, pipeline, model_io
<arm>_d3_deployment.{json,npz}    THE MODEL — trains on all 8 bodies
<arm>_d3_D3_P<n>_Session.{json,npz}   8 LOSO fold stores — replay/preflight ONLY, never deployment
replay_d3/          streaming + determinism fixtures, carry `expect_ee`
preflight/check1.npz        hardware check 1 — commanded jerk vs tracking error
preflight/check2_abort.npz  hardware check 2 — 32 aborts
docs/               the protocols, the brief, and the results table
```

⛔ **`replay_d3/` and `preflight/` are NOT interchangeable between the two trees.** `expect_ee` is
computed AT the arm's hyperparameters, so a cross-copy certifies a different estimator than the one
running. This exact failure produced two packs reporting identical jerk on 2026-09-05.

## First hour, no participant

`docs/HARDWARE_CHECKS_FIRST_HOUR.md` — **read its banner first, the check-1 target changed.**

* **Check 1** — is the commanded jerk executable? Target on the **DEPLOYED k-NN**: **×12.76 median
  / ×34.29 max at 240 Hz.** ⚑ The ratio is rate-dependent — quote the rate or it means nothing.
  ⚑ **Frozen reading rule: a heavily filtered controller passes a jerk plot by DISCARDING the
  command — read jerk and tracking error together.** ⛔ Certify the k-NN, not the KMP: the deployed
  arm is the rougher one, so certifying the KMP certifies the easier arm.
  ⚑ **Check 1 decides TWO forks** — whether the estimator family changes, and whether `k` goes
  100 → 800. Record tracking error, not just the jerk verdict.
* **Check 2** — does the commanded abort behaviour survive a compliant arm? Commanded median
  **2.72 mm**, worst **25.65 mm** over 32 aborts.
* **Check 0** — streaming/state gate against the artifact the node actually loads.

⛔ **Until checks 1 and 2 pass, every number in `docs/D3_RESULTS_RECUT.md` is a COMMAND, not a
motion** (§78, §115.2).

## Gate status on the tree you are shipping (re-run 2026-09-06)

| gate | result |
|---|---|
| G0 estimator equivalence vs the offline scorer | **PASS** |
| G1 streaming | **PASS** |
| G2 determinism | **PASS — byte-identical** |
| G3 latency | **PASS** — p99 0.0845 ms = 2.0 % of cycle, worst **0.1165 ms** (⛔ this workstation, not the robot controller) |
| G4 refusal paths | **PASS** — 3 of 4; ⛔ IK feasibility is robot-side, DECLARED not exercised, never assumed passed |
| G5 CLIK clamp exposure | **reported, not pass/fail** — 48/48 takes cross the 0.3 m/s clamp, median 9.8 % of frames, worst speed 4.801 m/s. **Less exposure, not none.** |
