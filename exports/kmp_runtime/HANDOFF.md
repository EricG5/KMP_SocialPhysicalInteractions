# KMP estimator — handoff to the ROS2 robot workspace

**Corpus D3 · store rebuilt 2026-09-05 on the FROZEN contact cut · analysis workspace → robot
workspace, one-directional.** Predict-only: no fitting code crosses the boundary and the
artifact cannot be rebuilt on the robot.

> ⛔ **THIS IS NOT THE DEPLOYED ESTIMATOR.** The deployed arm is the **k-NN, k = 100**
> (`exports/knn_runtime/`, §126/§132.11). This tree ships so that hardware check 1 can be run on
> **both** arms and so the §2a `k` fork and the §132.11 family fork are decidable at the bench
> rather than by argument. ⚑ **Certify the k-NN — it is the ROUGHER arm** (×12.76 vs ×7.60
> commanded jerk @240 Hz); certifying the KMP certifies the easier one.

---

## 1. What to copy

Copy the whole `exports/kmp_runtime/` directory. It contains:

| item | what it is |
|---|---|
| `kmp_d3_deployment.{json,npz}` | **the deployment model** — fitted on all 288 admitted training takes, 8 bodies |
| `kmp_d3_D3_P<n>_Session.{json,npz}` | the 8 **LOSO fold** stores — each holds one body out. For replay//preflight only, never for deployment |
| `replay_d3/` | replay fixtures carrying `expect_ee` — the streaming/determinism gate |
| `preflight/check1.npz` | the commanded stream for **hardware check 1** (jerk vs tracking error) |
| `preflight/check2_abort.npz` | 32 aborts for **hardware check 2** |
| `docs/` | the hardware-check protocol, the setup brief, the live-trial protocol, the results table |

⛔ **`replay_d3/` and `preflight/` are NOT interchangeable with the k-NN's.** Each arm has its own
builder and its own `expect_ee`; `expect_ee` is computed AT the arm's hyperparameters. Copying one
over the other certifies a different estimator than the one running.

## 2. The configuration this store encodes

| | |
|---|---|
| input | `[sep_x, sep_y, sep_z, TAU*closing_speed] in the commit frame` |
| output | `EE position correction from commit, in the commit frame (3-D). Orientation is NOT learned (§61): the…` |
| `tau` / `gate_c` | 0.1 / 0.1 |
| `n_ref` | **120** — audited under the reported builder and NULL across an 8× range (§133) |
| reference builder | `input_sorted_gmr_reference` — the **order-invariant** one (§113.3) |
| `h_commit` | 1.1277 m above the floor-projected torso |
| `h_tool` / `h_base` | **0.378** / 0.34 |
| git sha | `ed6158b2b4fd` |

⛔ **`h_tool` = 0.378 is the INTERACTION PROP, never 0.1865 (the registration tool).
Crossing them is a silent 191 mm offset** (D2-9 #12).

## 3. ⚑ The §57 gate is the ONLY fallback, and it LATCHES

    corr = mu if (armed and valid) else 0

`armed` is latched with a cumsum: **once the approach arms it, it never disarms.** eq.26 covariance
is computed every step and **discarded** — ⛔ **there is no covariance fallback to the commit pose**,
contrary to a natural reading of the architecture (§135). On an abort the gate is still armed, the
query goes off-support, and the arm follows the kernel — §134 measures that as a **retreat**, up to
33 mm past the training hull.

⚑ §135 measured a candidate fix post-hoc: gating on eq.26 at the **p90** of armed-approach variance
drops the worst commanded abort advance **17.59 → 9.81 mm at zero approach cost**. ⛔ **Not
implemented here, and not validated** — the amplification failed to replicate on D3 and the
threshold is `n_ref`-conditional (§132.6, §133.3). **A hypothesis for the bench, not a shipped
feature.**

## 4. Before you trust any number here

⛔ **Everything in `docs/D3_RESULTS_RECUT.md` is COMMANDED, not executed** (§78, §115.2). Offline
work structurally cannot say what the arm does. **Hardware checks 1 and 2 outrank the whole table.**
