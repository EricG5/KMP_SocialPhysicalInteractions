# D3 results — the CURRENT numbers, on the FROZEN RE-CUT

> **Generated 2026-09-06** by `experiments/d3_results_recut.py`.
> ⛑ **Every number here is read from a `*_recut.json` artifact.** The generator REFUSES a shipped fallback rather than silently mixing cuts (§127.17 / §129.7 / §130.2).
> ⚑ **Regenerate, never hand-edit.**
> ⛔ **COMMANDED, not executed** — every model number is a command to a compliant arm. The hardware check outranks this whole table (§71, §78).

> ## ⛔ INCOMPLETE
>
> * notes/d3/frame_curve_recut.json missing — REFUSING to fall back to notes/d3/frame_curve.json. Re-run that module through experiments/d3_recut_rerun.py.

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

## Calibrated uncertainty — §70's LAST surviving estimator claim

| channel | amplification median | folds < 1 | **control null spread** |
|---|---|---|---|
| `kmp_eq26` | 0.959 | 4/8 | 0.6657 |
| `knn_distk` | 1.14 | 3/8 | 0.3968 |
| `knn_var` | 0.953 | 5/8 | 0.606 |

⛔ **NOT RESOLVABLE.** KMP − k-NN median gap **-0.181** against a **0.666** floor = **0.27×** — inside it. ⛔ *"The k-NN is better calibrated"* is **withdrawn as a claim**; so is *"the KMP's amplification is below 1"* (0.959 against a null mean of 1.0218 ± 0.6657).
✅ The floor's own positive control passes: a control draw holds out no body and amplifies at ~1.02, as it must.
⚑ **What survives is weaker and is the honest form:** the KMP's eq.26 amplification **does not demonstrably exceed 1 on D3, and does not demonstrably differ from the k-NN's proxy.** Against D2 §70 — where eq.26 stayed above 1 on *every* fold while both k-NN proxies dropped below — that is a **failure to replicate, not a reversal.**

## Abort safety — commanded advance at a WITHDRAWING human

| arm | advance median mm | advance worst mm |
|---|---|---|
| `P0 [sep,closing]` | 1.46 | 19.75 |
| `knn [p0]` | 2.72 | 25.65 |

**Volume-matched control floor** (8 draws, training composition varied at fixed volume, LOSO preserved): the paired KMP−k-NN difference moves **1.37 mm (median)** and **15.31 mm (worst)** across draws.
⚑ **The decisive statistic is the ORDERING, not the spread:** the KMP comes out safer on **6/8** draws by median and **5/8** by worst case.

## Does the KMP earn its place when demonstrations are SCARCE? (W-LOWDATA)

* **Arm A (person curve)** — endpoints k = 1 → 7 move 2.1–7.0 pts against a **k=1 within-fold draw spread of 58.4 / 41.6 pts**: **8–20× inside the floor.** The frozen STOP RULE fires — a NULL.
* **Arm C1 (within-person scarcity)** — pre-registered prediction `FIRES: false`; every gap negative (max -0.91), and gaps WIDEN as m rises.
* **Arm C2 (cross-person, 7/14/21 takes total)** — KMP behind in **12/12** cells (-17.81 … -10.23 pts), **all inside their own paired within-fold spread**.

⛔ **No cell in any arm clears its own floor in the KMP's favour.** Scarcity is not a regime where the KMP overtakes the k-NN on D3.

## Is it the STRUCTURE? The frame ablation (W-FRAME, §138)

⛑ **Gates: `check_frames` 352/352** (un-framing returns the EE to 2.7e-09 µm across all nine (in,out) pairs) and **F1 reproduces `loso_n8_recut` at |dev| = 6.6e-11 mm on 8/8 folds** — the reported fit, not a lookalike.

| structure | LOSO | control µ | within | id cost | own ctrl sd | id ÷ own floor |
|---|---|---|---|---|---|---|
| `commit->commit` | 21.17 | 21.09 | 17.13 | +0.08 | 3.28 | **+0.02×** |
| `origin->origin` | 98.40 | 87.20 | 44.41 | +11.21 | 49.77 | **+0.23×** |
| `base->base` | 47.63 | 47.03 | 39.83 | +0.60 | 5.78 | **+0.10×** |
| `origin->commit` | 25.84 | 26.05 | 19.22 | -0.21 | 8.08 | **-0.03×** |
| `commit->origin` | 297.73 | 296.44 | 94.96 | +1.29 | 222.28 | **+0.01×** |

⛔ **THE IDENTITY COST IS A NULL ON EVERY ARM** (0.01–0.23× its OWN floor — never a borrowed one, §130.4/§130.5). Bad frames swing violently with training composition, so the control mean is unstable: ⛑ **going from 5 to 8 control draws moved `commit->origin`'s id cost from +142.83 to +1.29.** A statistic that moves 110× on the number of null draws is measuring the null. **The cross-user PENALTY is NOT resolvable on D3 and must not carry the claim.**

**What DOES resolve — paired per-fold vs `commit->commit`, same 8 bodies (§90's own fix):**

| arm vs F1 | mean Δ | median Δ | folds worse | sd of Δ |
|---|---|---|---|---|
| `origin->origin` | **+77.23** | +50.31 | **8/8** | 66.04 |
| `base->base` | **+26.46** | +26.24 | **8/8** | 8.89 |
| `origin->commit` | **+4.67** | +3.54 | **7/8** | 5.26 |
| `commit->origin` | **+276.56** | +169.43 | **8/8** | 234.46 |

**8/8 is a sign test at p = 0.0078.** ⚑ **The OUTPUT frame carries it — output-only +276.56 mm against input-only +4.67, ~59×** — replicating §25/§90 on citable data.

⚑ **Beyond D2: the torso frame is WORSE THAN NO NORMALISATION AT ALL** (98.40 vs 47.63; paired +50.77, **6/8** folds, driven by **P6 +150.8** and **P8 +129.9** — named, not averaged, §89). On D2 the two were level. It is not failing to cancel body geometry; it is **manufacturing** cross-person variance (§25's yaw-through-a-lever).

⚠ **SCOPE: the alternatives are worse WITHIN one body too**, so this is about **absolute LOSO level**, not specifically cross-user transfer. The mechanism signal is **LOSO ÷ within** — commit **1.24**, base **1.20**, `origin->origin` **2.22**, `commit->origin` **3.14** — but `within` trains on ~32 takes against ~250 and is **NOT volume-matched**, so it is **a direction, not a measurement**.

⛔ `on-face %` again cannot rank frames (§90.6): `base->base` scores **90.3 %** while being 2.25× worse on approach RMSE.
⛔ Frame and derived commit remain ONE mechanism — **claim the STRUCTURE.** The derivation is separately justified as live per-person **placement**, which is an argument, not a measurement.

⚠ frame_curve artifact absent — stage 2b not yet run.

## Provenance

| artifact | file |
|---|---|
| abort_control | `notes/d3/abort_control_recut.json` |
| abort_frontier | `notes/d3/abort_frontier_recut.json` |
| amp_floor | `notes/d3/amp_floor_recut.json` |
| amplification | `notes/d3/amplification_recut.json` |
| contact_envelope | `notes/d3/contact_envelope_recut.json` |
| endpoint_decomp_n8 | `notes/d3/endpoint_decomp_n8_recut.json` |
| frame_ablation | `notes/d3/frame_ablation_recut.json` |
| knn_k_sweep | `notes/d3/knn_k_sweep_recut.json` |
| loso_n8 | `notes/d3/loso_n8_recut.json` |
| loto | `notes/d3/loto_recut.json` |
| loto_control | `notes/d3/loto_control_recut.json` |
| lowdata_cross | `notes/d3/lowdata_cross_recut.json` |
| lowdata_curve | `notes/d3/lowdata_curve_recut.json` |
| lowdata_read | `notes/d3/lowdata_read_recut.json` |
| take_qc | `notes/d3/take_qc_recut.json` |
| terminal_apex | `notes/d3/terminal_apex_recut.json` |

Floor sources: `arr_face_pts` ← knn_k_sweep_recut.json, `place_mm` ← knn_k_sweep_recut.json (§130.4 — control spread, NOT the order floor, because these fits use the order-invariant builder).
