# D3 results — the CURRENT numbers, on the FROZEN RE-CUT

> **Generated 2026-09-05** by `experiments/d3_results_recut.py`.
> ⛑ **Every number here is read from a `*_recut.json` artifact.** The generator REFUSES a shipped fallback rather than silently mixing cuts (§127.17 / §129.7 / §130.2).
> ⚑ **Regenerate, never hand-edit.**
> ⛔ **COMMANDED, not executed** — every model number is a command to a compliant arm. The hardware check outranks this whole table (§71, §78).

## Pool of record

**309/352 admitted (12.2 % rejected)**, four admission gates (`demo_on_face`, `no_lunge`, `not_too_late`, `no_post_arrival_retreat`).

## The frozen reported set (§128.8) — LOSO, n = 8 bodies

| arm | RMSE mm | `place_mm` | `along_mm` | on-face % | arr∧face % | jerk@60 | jerk@240 |
|---|---|---|---|---|---|---|---|
| *demonstration* | 0.00 | 0.00 | 0.00 | 91.2 | 74.1 | 24.2 | 828.9 |
| **KMP P0 (gated)** | 20.67 | 16.18 | -17.97 | 95.3 | 39.4 | 139.8 | 5824.2 |
| `knn k=100` | 22.23 | 16.46 | -17.58 | 93.1 | 38.4 | 374.4 | 11054.8 |

### Null baselines — MANDATORY beside every KMP number (the zero-correction hazard)

⛔ **Different scorer from the table above — do not compare digit-for-digit.** RMSE / on-face from `loso_n8_recut`; `place_mm` / `along_mm` from `endpoint_decomp_n8_recut` (§87's M1/M2, the metric's defining artifact, where the same KMP scores `place_mm` 15.74 against 16.18 above).

| arm | RMSE mm | on-face % | `place_mm` | `along_mm` |
|---|---|---|---|---|
| **KMP P0 (gated)** | 21.20 | 95.0 | 15.74 | -20.56 |
| `knn k=100` | 22.22 | 93.1 | 16.20 | -20.84 |
| **`dist`** | 28.76 | 83.1 | 24.41 | -31.81 |
| **`hold`** | 52.11 | 58.4 | 43.85 | -78.74 |
| *demonstration* | — | 91.2 | — | — |

⚑ **`hold` is the arm that never moves.** Its `along_mm` −78.74 mm is the residual the human's own loop would have to close, and it is the scale every other number is read against.


**Control-draw floors (LOSO volume, order-invariant builder):** `jerk_rms_60hz` 47.8 · `jerk_rms_240hz` 1306.3 · `v_star_mps` 0.0551 · `arrives_and_on_face_pct` 17.5 · `place_mm` 4.34 · `rmse_approach_mm` 3.39 · `on_face_pct` 12.5

⛔ `along_mm` is an **UPPER BOUND on lag**, never "the lag" (§87). ⛔ `on-face %` is a landing test and is **blind to arrival** — it never travels without `arr∧face` (§90.6).

## Terminal velocity — the PAIR (§127.20). `v_star` is DEMOTED

| arm | `apex_lead_ms` | p90 | `backoff_mm` | % > 5 mm |
|---|---|---|---|---|
| *demonstration* | 0.0 | 0.0 | 0.0 | 1.6 |
| `kmp gated` | 58.3 | 120.8 | 5.91 | 55.9 |
| `knn k=100` | 66.7 | 162.5 | 10.58 | 68.1 |
| `dist` | 129.2 | 216.7 | 7.88 | 67.2 |
| `hold` | 1604.2 | 2231.0 | 0.0 | 0.0 |

⚑ **0 = deepest AT contact, which is what the human does.** A large lead with a small back-off is a different fault from a large lead with a large one — read them together.

## Contact ENVELOPE (§128) — the only metric the DEMONSTRATION can be scored on

| k | demo | kmp_gated | knn_k100 | dist | hold |
|---|---|---|---|---|---|
| 1.0 | 49.06 | 29.38 | 27.81 | 14.06 | 4.69 |
| 1.5 | 75.31 | 49.69 | 50.0 | 24.69 | 12.19 |
| 2.0 | 86.88 | 68.75 | 64.38 | 38.75 | 17.5 |
| 2.5 | 95.62 | 78.44 | 74.69 | 53.44 | 23.75 |
| 3.0 | 97.19 | 86.56 | 82.81 | 62.81 | 30.31 |

Pooled centroid **(-11.12, -6.24) mm**; within-subject sd 9.82/8.54, between-subject 3.14/7.06.
⚑ **The ordering is human-above-model at every k** — which is what `on-face %` could not deliver (§128.3, central tendency).

## Within-participant LOTO vs LOSO (§130) — KMP P0, paired on all 320 takes

| metric | LOTO | LOSO | Δ | control floor | Δ÷floor | |
|---|---|---|---|---|---|---|
| `rmse_approach_mm` | 16.16 | 20.67 | -4.510 | 0.54 | 8.4× | ✅ |
| `place_mm` | 13.5 | 16.18 | -2.680 | 0.43 | 6.2× | ✅ |
| `along_mm` | -15.28 | -17.97 | +2.690 | 1.09 | 2.5× | ✅ |
| `on_face_pct` | 96.2 | 95.3 | +0.900 | 1.6 | 0.6× | ⛔ |
| `arrives_and_on_face_pct` | 41.9 | 39.4 | +2.500 | 2.2 | 1.1× | ⚠ |
| `v_star_mps` | 0.0417 | -0.0171 | +0.059 | 0.005 | 11.8× | ✅ |
| `apex_lead_ms` | 20.83 | 47.92 | -27.090 | 4.17 | 6.5× | ✅ |
| `backoff_mm` | 1.77 | 5.49 | -3.720 | 0.41 | 9.1× | ✅ |
| `jerk_rms_60hz` | 128.6 | 139.8 | -11.200 | 5.8 | 1.9× | ⚠ |

⚑ **The terminal-phase result CLEARS and as a PAIR** — `v*`, `apex_lead_ms` and `backoff_mm` all ≥ 6.5×. ⛔ **The contact-rate gains do NOT** — `on-face` is inside the floor. So *"LOTO arrives with velocity"* is claimable; *"LOTO lands better"* is not.
⛔ **LOTO is the CEILING a per-person model could reach, never a deployment number** — deployment is a stranger, so LOSO is the operating condition. Not licence for per-user enrollment (D2-9 #7).

## Provenance

| artifact | file |
|---|---|
| contact_envelope | `notes/d3/contact_envelope_recut.json` |
| endpoint_decomp_n8 | `notes/d3/endpoint_decomp_n8_recut.json` |
| knn_k_sweep | `notes/d3/knn_k_sweep_recut.json` |
| loso_n8 | `notes/d3/loso_n8_recut.json` |
| loto | `notes/d3/loto_recut.json` |
| loto_control | `notes/d3/loto_control_recut.json` |
| take_qc | `notes/d3/take_qc_recut.json` |
| terminal_apex | `notes/d3/terminal_apex_recut.json` |

Floor sources: `arr_face_pts` ← knn_k_sweep_recut.json, `place_mm` ← knn_k_sweep_recut.json (§130.4 — control spread, NOT the order floor, because these fits use the order-invariant builder).
