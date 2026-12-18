# k-NN estimator — handoff to the ROS2 robot workspace

**Corpus D3 · REBUILT 2026-09-05 on the FROZEN CONTACT RE-CUT · `kmp` analysis workspace →
robot workspace, one-directional.**

> ⛔ **IF YOU COPIED THIS ARTIFACT BEFORE 2026-09-05, RE-COPY IT.** The store shipped on
> 2026-09-04 was built **before the contact cut was frozen** (export ran 09:40; the instrument
> was frozen 13:52 the same day) and therefore on the **RETIRED** cut, which ran past contact
> into the dwell. ⚑ **For a k-NN this is not a scoring detail — the store IS the model**, so
> those post-contact frames were being served at run time.
>
> | | retired cut (old) | **frozen re-cut (this artifact)** |
> |---|---|---|
> | training takes | 289 | **288** |
> | **stored frames** | 65 339 | **52 669  (−19.4 %)** |
>
> ⚑ The take set barely moves; the frames fall 19.4 % — almost entirely **per-take
> shortening**. Those removed frames are the ones that taught the arm to keep advancing into a
> fist that is no longer there.
> ✅ **Measured consequence:** the commanded advance at a *withdrawing* human falls from
> **5.17 → 2.72 mm** median (worst **58.45 → 25.65**) for this k-NN arm. That is a
> within-arm, across-cut comparison and it is the safety-relevant one.

This is the **deployed** estimator. It replaces the KMP for the commit→contact segment.
Everything here is *predict-only*: no fitting code crosses the boundary, and the artifact
cannot be rebuilt on the robot.

---

## 1. What to copy

| copy | from → to | size | why |
|---|---|---|---|
| **`kmp_runtime/`** (`*.py` only) | repo root → vendor into the ROS2 package | 72 KB | the only code that runs online |
| **`knn_d3_deployment.npz` + `.json`** | `exports/knn_runtime/` | 3.4 MB | the store the node loads |
| **`README.md`** | `exports/knn_runtime/` | 6 KB | the two decisions + the raw-metric note. Read before changing anything |
| **`preflight/`** | `exports/knn_runtime/` | 3.0 MB | hardware checks 1 and 2 — needed for the lab session |
| *`replay_d3/`* | `exports/knn_runtime/` | 1.9 MB | *optional* — a realistic input stream for smoke-testing, latency and determinism. ⛔ **NOT a gate for the deployed artifact** — see below |

⛔ **Do NOT copy `knn_d3_D3_P*_Session.*`** (24 MB). Those are LOSO fold stores; they exist only
so the replay fixture is non-leaking. Shipping one by mistake deploys a model trained on 7 bodies.

⛔ **Do not copy `__pycache__/`.**

⛔ **`replay_d3/` cannot verify the deployment artifact, and must not be used as if it could.**
Its `expect_*` columns were computed with the **7-body LOSO fold store** for each subject, so
that no take is scored against a model that trained on it. The deployed store trains on all 8,
so replaying the fixture through it differs by **up to 17.3 mm — correctly**, because the
deployed model has seen those people. Use the fixture for `p_fist_base` as a realistic input
stream (smoke test, latency, determinism); the streaming gate itself lives in the analysis
workspace, where the fold stores are, and it has already passed at **2.22e-16 m** over 48/48
takes and 23 650/23 650 rows.

**Dependencies: `numpy` and `scipy` only** (`scipy.spatial.cKDTree`). No `robInfLib`, no analysis
stack, no imports from `experiments/`, `eval/`, `frames/` or `kmp_core/`.

⚑ **Vendor with a checksum.** The KMP package is checked by `sha256` in the ROS2 package's test
so a silent divergence between the two trees fails a test instead of producing plausible numbers.
Do the same here.

---

## 2. What it does

```
DMP  rest → commit          (robot workspace owns this)
k-NN commit → contact       ← this package
DMP  contact → retreat      (robot workspace owns this)
```

**Estimator:** uniform k-NN, **k = 100**, raw Euclidean distance, over **52 669** stored
demonstration frames from **288** admitted takes across 8 bodies.
⚠ **`k = 100` is a DECLARED ARBITRARY absolute choice** (README, Decision 1) and the re-cut
shrank the pool, so it is now a **larger fraction** of the store than when it was selected —
the opposite of what the pre-re-cut note said. ⛔ **It was NOT re-swept**: re-sweeping on the
8-body store is test-set tuning with no held-out data left. The manifest carries the exact
arithmetic and is the authority over any prose.
**Input:** `[sep_x, sep_y, sep_z, τ·closing]` in the commit frame, causal.
**Output:** commit-relative EE displacement. **Orientation is not learned** — the node commands
the latched commit attitude, held.

⚑ **The package's import name is whatever you name the directory** — the modules use relative
imports and `__init__.py` ships, so it is a package wherever it lands. Below it is vendored as
`knn_ros2`; substitute your own name.

```python
from knn_ros2 import load_knn_model, KmpPipeline   # = the directory name you vendored

model = load_knn_model("<pkg_share>/knn_d3_deployment")   # asserts h_tool, k, metric, τ, gate
pipe  = KmpPipeline(model, max_command_speed_mps=0.30)    # reports, never clamps

pipe.begin_settle()                       # DMP reports commit reached
while not pipe.push_settle(p_ee, q_ee):   # achieved FK, not the commanded pose
    ...
pipe.latch(p_fist_at_commit, up_base)     # freeze the commit frame

cmd = pipe.update(t_capture, p_fist)      # one mocap frame in, one command out
if cmd.valid:
    publish(cmd.position, cmd.orientation)
    diagnostics(cmd.nn_dist, cmd.speed_mps)
pipe.contact()                            # F/T fired — hand back to the DMP
```

⚑ **`t_capture` must be the reconstructed capture clock.** Bag or arrival time yields 70 m/s for
a 2.6 m/s hand.

⚑ **The DMP↔k-NN handoff is continuous by construction:** query the estimator with the currently
observed hand pose and command what it returns. The arm does not need to start at a demonstrated
pose.

**`cmd.valid == False` means do not publish.** The node refuses — never substitutes a stale pose —
on a filling derivative buffer, a stalled capture clock, a non-finite fist pose, and outside the
armed segment.

### Commit derivation (robot-side, must match the artifact)

```
p_commit = P_floor(Observed_Torso) + 1.1277·up − 0.160·û_horiz(robot→torso)
```

The torso marker supplies **horizontal position only**. ⛔ **D2's `α·head_height` rule is
retired** — no code path may read head height for commit derivation.

Three poses, kept separate in code and in naming: **invitation** (robot-frame, fixed, pre-onset),
**origin** (`interaction_origin`, input conditioning only — it never poses the robot), and the
**interactive target** (this node's output).

---

## 3. Performance

Six gates, all passing, each asserting its own coverage.

| gate | result |
|---|---|
| **G0** estimator equivalence vs the offline scorer | **0.000e+00** over 2 000 queries |
| **G1** streaming vs batch | **2.22e-16 m**, 48/48 takes, 23 650/23 650 rows, no missing keys |
| **G2** determinism | **byte-identical**, 567 600 bytes |
| **G3** latency | p50 **0.057** / p99 **0.093** / worst **0.151 ms** vs the 4.167 ms budget |
| **G4** refusal paths | 3 of 4 exercised; IK deferred to the robot workspace |
| **G5** CLIK clamp exposure | reported, not pass/fail |

**Footprint:** 3.66 MB resident, 3.46 MB on disk, ~28 ms to load. Fits the 240 Hz cycle with
**2.2 %** used at p99.

**Expected accuracy** (LOSO over 8 bodies — what a *new* person should look like; the deployed
store trains on all 8, so it should do no worse): `arr∧face` **87.5 %**, on-face **95.9 %**,
approach RMSE **24.5 mm**, placement **18.1 mm**, never-arrives **11.3 %**.

### ⚠ Two properties to plan around

**It commands rougher motion than the KMP.** Commanded jerk vs the demonstration is **×19.85
median / ×52.99 worst at 240 Hz** — roughly 1.7× the KMP's ratio. This is a disclosed cost of
choosing the more accurate, structurally-bounded arm, not a defect. ⚑ **A jerk ratio carries its
sampling rate or it means nothing**: 12.17× at 120 Hz, 15.38× at 60 Hz, 9.41× at 30 Hz.
⛔ §115.1's ×11.4 / ×41.6 are the KMP's and do not apply.

**Clamp exposure and peak speed move in opposite directions.** Against the CLIK clamp
(0.30 m/s): **48/48 takes exceed it, median 16.2 % of frames** — more often than the KMP's
12.8 % — but the **worst command is 7.11 m/s against the KMP's 15.75 m/s**, less than half. Both
follow from the estimator being bounded by the convex hull of the demonstrations. Treat clamp
exposure as two numbers, never one.

### The diagnostic topic

The node publishes **mean neighbour distance** every cycle, free. It is the natural stand-in for
the KMP's covariance, which does not exist for a k-NN.

⛔ **It is UNCALIBRATED. Publish it, do not gate on it, and do not claim it means anything** until
it is scored against the support proxies. The KMP's own covariance tracked support at only
ρ = +0.24, so assume no better.

---

## 4. ⛔ Out of scope here, by design

**No safety logic ships in this package** — no velocity, acceleration or jerk limits, no
workspace cage, no force limits, no E-stop. Those belong to the robot workspace and its
independent envelope. This node **reports** commanded speed and mean neighbour distance so that
envelope can read them, and clamps nothing: silently clipping is how *commanded* and *executed*
drift apart.

⚑ **The estimator's commands are bounded by the convex hull of the demonstrations** — measured
excursion exactly 0 on every take, including aborts, where the KMP leaves the envelope on 65.6 %.
⛔ **Bounded by the demonstrations is NOT bounded by a safety envelope.** The demonstrations were
never certified safe; they were performed. The independent bar is still required.

⛔ **Nothing measured offline is executed behaviour.** Every figure above is a *command* stream.
That is exactly what hardware checks 1 and 2 exist to resolve.

---

## 5. Future work

| # | item | owner | blocking? |
|---|---|---|---|
| 1 | **Port the DH values into the manifest** | robot ws | no, but do it early |
| 2 | **Re-run G3 on the target controller** | robot ws | **before first participant** |
| 3 | **Exercise the IK-refusal path on the arm** | robot ws | **before first participant** |
| 4 | Hardware checks 1 and 2 | lab | **before first participant** |
| 5 | Calibrate the neighbour-distance diagnostic | analysis ws | no |
| 6 | Re-select `k` on the next corpus | analysis ws | no |

**1 — DH.** The artifact carries `h_tool = 0.378` (the interaction prop, **not** the registration
tool's 0.1865 — crossing them is a silent 191 mm offset), `h_base = 0.340` and the control rate,
but **not the DH table**: it is authoritative in `kuka_control` and a second copy is a second
thing that can drift. ⚑ At integration, port it in as a **verbatim copy carrying the
`kuka_control` source commit**, so the artifact becomes self-describing and a later mismatch is
detectable rather than silent. ⛔ Copy from source; never transcribe from memory or a document.
⚑ **`h_base`, `h_tool` and the DH are one set** — a change to any of them invalidates the
Vicon→base registration and therefore this artifact.

**2 — Latency on the target.** G3's numbers are from a development workstation and measure only
the estimator, not the rest of the loop, which shares the same budget. The ratios and the scaling
in `k` transfer; the milliseconds do not.

**3 — IK refusal.** This package commands an EE pose and has no IK, so its feasibility refusal
could not be exercised here and is **declared untested rather than assumed passing**.

**5 — The diagnostic.** Until mean neighbour distance is scored offline against the support
proxies, it is a number on a topic and nothing more.

**6 — `k`.** Frozen at 100 before the first participant and **not tuned live**. It was selected
on 7-body folds; the deployed 8-body store is 14 % larger, so it is a smaller *fraction* of the
pool than at selection. The fraction-preserving `k = 114` was considered and declined — see
`README.md`, DECISION 1. ⛔ Re-sweeping on the deployed store is test-set tuning; the place to
revisit `k` is the **next corpus**, pre-registered.

⚑ **And if a hardware check fails, the response is a controller or seam change — never a model
change.** Re-fitting to compensate for a controller makes the model a record of that controller's
defect.

---

## 6. Provenance

Built by `experiments/d3_export_knn.py` from `data/D3_corpus_20260825`. Full record:
`kmp_development_D3.md` **§126**; configuration decided by §118–§125. Gates:
`notes/d3/knn_pipeline_gate.json`, `notes/d3/export_knn.json`,
`notes/d3/preflight_pack_knn.json`.

⚑ **The boundary is one-directional.** Fitting happens once, in the analysis workspace, on the
machine that owns the corpus. A model fitted on the lab machine is not the model in the tables.
