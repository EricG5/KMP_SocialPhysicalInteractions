# KMP node — key values, one page

**Artifact: `exports/kmp_runtime/kmp_d3_deployment.npz` + `.json`.**
⛔ Every value below is IN the `.json` — read it at load time, never hard-code it in the node.
The `.json` is the contract; this page is the human-readable copy.

Generated from the artifact on 2026-08-26. `npz_sha256` `7db3b7c2939c5d57…`

## Model

| key | value | note |
|---|---|---|
| `fold` | `deployment_d3` | |
| corpus | **D3**, 8 bodies | 289 admitted takes |
| `n_ref` | **120** | reference points |
| `in_dim` / `out_dim` | **4 / 3** | 3-D correction, position only |
| `kh` | 12.41404 | kernel bandwidth, from the fit |
| `has_var` | True | eq.26 covariance available |
| `n_states` | 8 | GMM front-end |
| `lamda` / `lamda2` | 1.0 / 1.0 | ⛔ frozen from D1, never re-tuned |

## Runtime constants — the ones the node acts on

| key | value | why it is that value |
|---|---|---|
| **`tau`** | **0.1** | input scaling: the 4th feature is `TAU × closing_speed` |
| **`gate_c`** | **0.1 m/s** | ⚑ LATCHING arm threshold on **input** closing speed. Takes hold creep 1–11 mm → **0.00** at zero cost to any other metric |
| **`causal_span`** | **3** | ⚑ the causal derivative replacing the offline centred `np.gradient`. Covers the same TIME SPAN, so both see the same signal. Measured over 290 takes: gate arms within ONE frame on 288/290. ⛔ span 2 and 5 are both worse |
| **`settle_n_samples`** | **1** | `at_switch` window |
| **`h_tool`** | **0.378** | ⛔ interaction prop. **NOT 0.1865** (registration tool) — crossing them is a silent **191 mm** offset. Checked on load |
| **`h_base`** | 0.34 | |
| **`h_commit_m`** | **1.1277** | ⚑ D3 corpus-constant commit height. ⛔ NOT `α·head_height` |

## Input / output spec

- **input** — `[sep_x, sep_y, sep_z, TAU*closing_speed] in the commit frame`
- **output** — EE position correction from commit, in the commit frame (3-D). Orientation is NOT learned (§61): the node holds the latched commit attitude.

## Expected performance — LOSO over 8 bodies, i.e. what an UNSEEN person should look like

| | KMP | demonstration | `hold` (no model) |
|---|---|---|---|
| **on-face %** | **97.2** | 90.0 | 58.1 |
| approach RMSE | 25.1 mm | — | 65.4 mm |
| `frac_err` | 0.405 | — | 1.000 |

⚑ The deployment artifact trains on **all 8** bodies, so it should do **no worse** than this.
⚑ **The KMP lands on the face more often than the demonstrations it learned from** — because the
demonstrations land 11.2 mm low. ⛔ Do not read that as the model beating a human; `on-face %`
is measuring the operator's placement bias.

## Terminal contact velocity — expect these, they are not faults

| | KMP | demonstration |
|---|---|---|
| closing speed at contact `v_star` | **0.020 m/s** | 0.145 m/s |
| peak closing speed `v_peak` | **0.330 m/s** | 0.242 m/s (**1.36×**) |
| still advancing at contact | **54 %** | 69 % |
| back-off before contact | 3.7 mm | 0.00 mm |

⚑ **A phase fault, not a weak map**: the arm carries *more* speed than the demonstration and
spends it early. ⛔ **Never quote `v_star` without `v_peak`**, and never the median without the
advancing fraction — `dist` has the same median with 23 % stalled.

## Hard limits and warnings

| | |
|---|---|
| CLIK clamp | **0.3 m/s** — ⚑ worst commanded **15.75 m/s**, **48/48** takes exceed it on a median **12.8 %** of frames (D3 streaming gate, 2026-08-26). ⛔ ~2.5× more exposure than the D2 model |
| commanded RMS jerk | **×11.4** the demonstration at the node's 240 Hz (worst take ×41.6) — ⚑ the ×4.3 in earlier drafts is a **D2** number at 60 Hz; the ratio is rate-dependent, so quote the rate. **Not proven executable** |
| quaternions | **xyzw** (scalar-last) everywhere |
| registration | **FORWARD**: `p_base = R·p_mocap + t` |
| clock | mocap **capture** clock only, never arrival |
| cross-stream timing | ⛔ no claim tighter than **±25 ms** is supported |

## Provenance

- fitted by experiments.d3_export_model on data/D3_corpus_20260825; hyperparameters frozen from the D1 fit and carried through D2 unchanged — NOT re-tuned
- reference builder: **`input_sorted_gmr_reference`**
- QC: §102 admission pool applied to TRAINING (experiments.d3_admission.sets): 289/352 takes, INCLUDING the 13 hold-confirming aborts (§109.1: free in training) and EXCLUDING the QC rejects. §86: gate TRAINING, never scoring.
- git `0b9d152d787a`

