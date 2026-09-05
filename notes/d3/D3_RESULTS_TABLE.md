# D3 results — P1–P8, LOSO over 8 bodies

> # ⛔ STALE — EVERY NUMBER BELOW PREDATES THE 2026-09-04 RE-CUT
>
> **Two data-definition changes have landed since this table was generated (§127), and both
> move rows here.** (1) The shipped contact cut was landing **after** the bump — 34 % of
> admitted bumps carried > 200 ms of post-contact frames — and is replaced by the frozen
> `t = min(t_FT_onset, t_fist_deepest)`. (2) A **fourth admission gate**,
> `no_post_arrival_retreat`, removed five training takes that arrive and then withdraw
> 29–77 mm. Pool is now **309/352 admitted, train 288**.
> ⚑ **Where a `notes/d3/*_recut.json` exists, IT is the number — not the value below.**
> ⛔ **Do not regenerate this table until the arrival metric is settled** (see the banner's
> second half): `d3_results_table.py` reads `arr∧face`, and that metric is under audit.
>
> ⛔ **`arr∧face`, `arrives` and `never_arrives` ARE UNDER AUDIT (2026-09-05) AND MUST NOT BE
> QUOTED FROM THIS TABLE.** Scored on the re-cut, the **demonstration itself** fails arrival on
> **21 %** of takes (`arrives` 79.06, `arr∧face` 74.06) while `d3_contact_cut` gate G1 proves a
> real F/T impulse on **280/280** non-abort takes. `notes/d3/demo_arrival_audit_recut.json`
> localises it: the gap is a **1-D projection** onto the closing axis, but the fixture offset is
> **57–58 mm perpendicular** to that axis against 2–13 mm along it, so the bar depends on the
> orientation of a ~66 mm lever that D2 §84 established is **behavioural, not constant**. The
> failures are a threshold (median 6.5 mm short, no bimodality), not a miss.
> ⚑ **REFINED TWICE, same session — and the second refinement OVERTURNS the first.**
> `demo_arrival_probe_recut.json`, same gap function, only `s₀`'s reference changing:
> corpus-mean demo-derived (**ships**) **79.06 %**, `min_gap` median **−12.07 mm**; per-subject
> demo-derived **87.50 %**, **−13.81 mm**; **per-subject LATCH 50.62 %, `min_gap` median
> −0.22 mm, p90 +19.84**; per-take oracle (**circular**) 100 %.
> ⚑ **The LATCH reference is the ACCURATE one, and that is exactly why it scores 50 %.** Measured
> independently from calibration presses, it predicts bump contact geometry to **−0.22 mm** in the
> median — a **validation of the latch instrument**. Being unbiased, a zero-crossing test on it is
> a **coin flip**: the per-take spread is **±20 mm** (D2 §84's behavioural marker→contact vector),
> so the bar sits at the centre of a distribution 100× its own precision. ⛔ **The demo-derived
> reference only "works" because it is ~13 mm BIASED GENEROUS.**
> ⛔ **So the arrival family's defect is NOT a bad constant a better constant fixes — a RATE is the
> wrong functional form for a quantity measured to ±20 mm.** ⛔ *"Make the demonstration read
> 100 %"* is reachable only by biasing the bar or by the circular oracle, and **a positive control
> true by construction is not a control** (§23's tautology, D1 block E).
> ⚑ **What the measurement supports: report the RESIDUAL GAP against the latch reference**, floored
> by the demonstration's own spread — no threshold to misplace, and it is the residual the human's
> own loop must close (§78).
> ⚠ **A reference INCONSISTENCY sits inside `arr∧face` today:** `on-face` uses the per-subject
> LATCH reference while `arrival` uses a corpus-mean DEMO-DERIVED one. D2 §82 forbids swapping
> them; the conjunction uses **both at once**.
> ⚠ Also found: `crossing_time` tests `g <= 0.0` exactly and **44/320** takes sit at `g[-1] == 0`
> — **a boundary-exact float comparison is a silent censor**.
>
> ✅ **RESOLVED IN PRINCIPLE, same session — `notes/d3/contact_envelope_recut.json`.** The fix is
> to calibrate the acceptance region on the **ground truth's own contact distribution** (per
> person, from the force-verified contacts) and cross-validate it **on the ground truth**, before
> any model is scored. ⚑ **The static press does not predict the dynamic bump:** the demonstration
> centroid sits **(−11.1, −6.2) mm** from the latch reference, **negative vertically on all 8
> subjects** (between-subject sd 3.1 mm) — an ~11 mm systematic offset on a **±25 mm** axis.
> ⚑ **The stated bounds are CONSERVATIVE on 3 of the 4 scorable subjects** (narrower than those
> people's own realized bumps), so `accept %` 56.9 is largely the band's fault, not the
> interaction's. ⚑ **Scatter is within-person, not between-person** (within sd 9.8/8.5 vs
> between-centroid 3.1/7.1). ⚑ **Leave-one-take-out coverage** of `centroid ± k·sd`: 75.9 / 88.1 /
> 95.9 / 97.5 % at k = 1.5 / 2.0 / 2.5 / 3.0. ⚑ **AND THE ORDERING IS RESTORED AT EVERY k** —
> at k = 2.5: **demo 95.6**, kmp 78.4, knn 74.7, `dist` 53.4, `hold` 23.8, against `on-face`'s
> inverted demo 91.2 / **kmp 95.0**. The KMP is **17.2 pts BELOW the human**, which the old metric
> was hiding. ⛔ Declarations that must travel with it: the envelope is a **scoring covariate**
> from the test subject, never a model input or training signal; the demonstration is scored
> **leave-one-take-out** while models get the full envelope, so a demonstration lead is a **LOWER
> BOUND**; **report the curve over k** — no k chosen from a coverage target. ⛔ It shows a
> divergence **occurred**, not that it was **acceptable** — that stays the live trial's question.
>
> ✅ **PRECONDITIONS CLEARED 2026-09-05 — the re-evaluation is unblocked (§128.9).**
> **(a) Order floors MEASURED** for the whole reported set (`order_floor_v2_recut.json`, 8 folds ×
> 6 fits). ⛔ *"Models beat the human on on-face"* is **3.75 pts against a 5.00 max floor — never
> resolvable in either direction**, retiring it independently of the central-tendency mechanism.
> ⛔ **`jerk240` is unusable** (floor **1971/3077**). ⚠ **`apex_lead_ms`'s max floor 58.3 ms EQUALS
> §127.20's effect** — pooled only, never per fold. ✅ Robust: `survival`, `v_star`, `backoff_mm`,
> `along_mm`-vs-zero, and the **envelope gap 18.13 pts at the frozen k = 2**.
> ⚑ **`place_mm` / `along_mm` ARE usable against ground truth** (KMP 15.74 mm = 4.4× its floor;
> `dist` − KMP = +8.67 mm = 2.4×) — **only the KMP-vs-k-NN contrast fails**.
> **(b) The 10 stale constants are FIXED** — `experiments/d3_floors.py` is the single live source,
> resolving with provenance and **raising** on a missing floor rather than defaulting. ⚑ Values
> moved **both ways**: conjunction **3.59 → 8.33 (2.3× larger)**, `v_star` **0.0517 → 0.0967**,
> but **jerk 210.2 → 70.28 (3× SMALLER)** — the old jerk floor was suppressing real differences.
> ⛔ **Every affected verdict must be re-read; none may be assumed to stand.** ⚑ Count corrected
> 11 → 10: `DEMO_CEILING_MM` is measured on **aborts**, which `recut` returns unchanged.
> ⚑ `on-face %` is **unaffected** — it moved 90.0 → 91.25 across the cut, exactly as D2 §84
> predicted.


> **STATUS — SUPERSEDED 2026-09-04 (was 'CURRENT', 2026-08-28); retained for its scope notes,
> which all still bind. D3 is the reportable corpus.** These are the shipped-input
> (`P0 [sep, closing]`) LOSO numbers **at the retired cut**; ⛔ *'all offline work on D3 is closed'
> is NO LONGER TRUE* (two arms are queued in `W_TERMINAL_PHASE_WORK_ORDER.md`), and
> **nothing was adopted** from the phase-input investigation (§116–§117). ⛔ **Ethics approval
> covers D3; the D2 reference columns below are INTERNAL and do not go in the paper.**
> ⚑ For the full arm-by-arm comparison — including the gap arms and the matched k-NN — see
> [`D3_STATE_OF_PLAY.md`](D3_STATE_OF_PLAY.md) §2.
> ⚑ **VOLUME SCOPE (2026-09-01, §120–§121).** Every number here is trained on **~253 takes from
> seven bodies**. The estimator comparison has since been run **down to three demonstrations** —
> 36 cells, within- and cross-person, oracle `k` for the baseline — and **the KMP is not ahead at
> any volume**, so no row here should be read as volume-contingent in the KMP's favour.
> ⚑ Also measured: **14 bounds-selected takes reach `arr∧face` 87.5 against this table's
> full-corpus 89.1.** See [`D3_LOWDATA_REPORT.md`](D3_LOWDATA_REPORT.md).
> ⚑ **READ THE k-NN COLUMN AS A LOWER BOUND (2026-09-02, §122–§123).** Every `knn` row here is at
> **`k = 100`**, which is **not** the k-NN's operating point: swept over a 14-point grid it reaches
> **88.8 `arr∧face` at `k ≈ 21`** against 87.5 at `k = 100`. **The comparator in this table is
> ~1.3 pts below its own capability**, so no row may be read as a KMP margin over a *tuned* k-NN.
> ⚑ Parity is otherwise **complete**: the k-NN was given the distance metric, the weighting scheme,
> the velocity weight and every input channel the KMP received (`progress`, `elapsed`, `gap` across
> five scales), and **nothing beat the shipped `P0 [sep, closing]` raw** (§122, §123).

**Generated by `experiments/d3_results_table.py` from the frozen artifacts — regenerate, never hand-edit.**

⚑ **FULL CORPUS, n = 8 of 8.** Every D3 fold trains on **seven bodies**; D2's shipped LOSO trains on four and §89's person curve is **SILENT past four**, so ⛔ **no comparator here is like-for-like** and both D2 columns are labelled rather than treated as a baseline. Rendered from gated artifacts on the **invariant** reference arm (§113.3) — regenerate, never hand-edit.


> ⚑ **The `kmp gated` row IS the shipped input `[sep, closing]`, and it is still the shipped input
> as of 2026-08-28.** A closed-loop CA↔OA **gap/phase channel** was evaluated as a candidate
> replacement (`kmp_development.md` §116) and **closed out with nothing adopted** (§117): its gain
> is **volume-contingent**, a `knn k=100` already beats every KMP arm on arrival with or without
> it, and its **weight is not identified at n = 8**. ⛔ **Do not re-open it against this corpus** —
> the next step is pre-registration against the next one.

## 1. Headline — pooled over the eight folds

| arm | approach RMSE | `frac_err` | pos@contact | perp miss | along | shape r | **on-face %** |
|---|---|---|---|---|---|---|---|
| *demonstration* | — | — | — | — | — | — | **90.0** |
| **kmp gated** | 25.1 mm | 0.405 | 29.3 mm | 13.9 mm | -7.5 mm | 0.960 | **97.2** |
| knn k=100 | 25.5 mm | 0.410 | 28.3 mm | 16.0 mm | -3.9 mm | 0.885 | **95.9** |
| `dist` | 34.7 mm | 0.574 | 44.9 mm | 19.2 mm | -18.2 mm | 0.881 | **80.3** |
| `hold` | 65.4 mm | 1.000 | 94.9 mm | 41.0 mm | -68.2 mm | 0.000 | **58.1** |

**D2 reference columns** — two of them, and they answer different questions:

| | approach RMSE | `frac_err` | pos@contact | on-face % | demo on-face |
|---|---|---|---|---|---|
| **D3, kmp, 7 training bodies** | 25.1 mm | 0.405 | 29.3 mm | **97.2** | 90.0 |
| *D2 person curve, k = 4 — the curve's LAST point* | 21.43 mm | — | — | *91.7* | *93.4* |
| *D2 shipped LOSO, 4 training bodies* | 21.5 mm | 0.333 | 26.6 mm | *91.7* | *93.4* |

⚑ **At seven training bodies the D3 KMP sits at 25.1 mm / 97.2 % on-face against D2's four-body 21.5 mm / 91.7 %.** ⛔ **Neither comparator is like-for-like** — §89's curve is SILENT past four bodies, and D3's demonstration lands 3.4 pts lower than D2's, so the D3 test is harder independently of any model (§108, §111.2). ⛔ Do not read the RMSE gap as a corpus difference or the on-face gap as a model win: on-face measures the DEMONSTRATION's placement bias (§111.2).

## 2. Per fold — readable now, against the §105.2 control spread

⚑ At n = 3 this table was unreadable: the training-**order** floor alone exceeded every fold-level difference. On the **invariant** reference arm that term is **exactly zero** (§104, §113.3), so folds may now be compared — but ⛔ **against the §105.2 volume-matched control spread (3.45 mm / 7.5 pts)**, which has not gone away.

| fold | arm | approach RMSE | `frac_err` | pos@contact | never-arr. % | on-face % | cov median |
|---|---|---|---|---|---|---|---|
| **P1** | *demonstration* | — | — | — | — | **75.0** | — |
| | kmp_gated | 25.4 | 0.398 | 38.4 | 41.0 | **92.5** | 0.133 |
| | knn_k100 | 26.6 | 0.402 | 37.1 | 15.4 | **97.5** | 0.133 |
| | dist | 30.0 | 0.474 | 48.7 | 69.2 | **82.5** | 0.133 |
| | hold | 63.3 | 1.000 | 104.1 | 97.4 | **60.0** | 0.133 |
| **P2** | *demonstration* | — | — | — | — | **95.0** | — |
| | kmp_gated | 21.9 | 0.325 | 25.1 | 2.5 | **100.0** | 0.714 |
| | knn_k100 | 22.6 | 0.333 | 25.7 | 0.0 | **97.5** | 0.714 |
| | dist | 31.4 | 0.467 | 39.8 | 35.0 | **77.5** | 0.714 |
| | hold | 69.8 | 1.000 | 94.5 | 100.0 | **37.5** | 0.714 |
| **P3** | *demonstration* | — | — | — | — | **85.0** | — |
| | kmp_gated | 20.9 | 0.462 | 17.1 | 5.0 | **100.0** | 0.0398 |
| | knn_k100 | 22.6 | 0.501 | 18.7 | 2.5 | **100.0** | 0.0398 |
| | dist | 34.0 | 0.766 | 29.4 | 15.0 | **97.5** | 0.0398 |
| | hold | 46.0 | 1.000 | 71.7 | 97.5 | **87.5** | 0.0398 |
| **P4** | *demonstration* | — | — | — | — | **95.0** | — |
| | kmp_gated | 26.2 | 0.334 | 28.1 | 2.6 | **100.0** | 0.0524 |
| | knn_k100 | 25.8 | 0.334 | 29.0 | 0.0 | **97.5** | 0.0524 |
| | dist | 40.9 | 0.505 | 45.4 | 64.1 | **97.5** | 0.0524 |
| | hold | 81.5 | 1.000 | 100.4 | 94.9 | **82.5** | 0.0524 |
| **P5** | *demonstration* | — | — | — | — | **95.0** | — |
| | kmp_gated | 38.4 | 0.461 | 52.6 | 62.5 | **97.5** | 0.0687 |
| | knn_k100 | 35.3 | 0.396 | 32.9 | 15.0 | **97.5** | 0.0687 |
| | dist | 45.1 | 0.547 | 58.3 | 82.5 | **75.0** | 0.0687 |
| | hold | 85.6 | 1.000 | 110.5 | 100.0 | **62.5** | 0.0687 |
| **P6** | *demonstration* | — | — | — | — | **82.5** | — |
| | kmp_gated | 22.3 | 0.545 | 21.9 | 15.6 | **90.0** | 0.0348 |
| | knn_k100 | 24.2 | 0.624 | 25.1 | 12.5 | **90.0** | 0.0348 |
| | dist | 40.3 | 0.957 | 36.2 | 59.4 | **67.5** | 0.0348 |
| | hold | 45.4 | 1.000 | 54.7 | 62.5 | **70.0** | 0.0348 |
| **P7** | *demonstration* | — | — | — | — | **100.0** | — |
| | kmp_gated | 21.5 | 0.322 | 26.8 | 13.9 | **97.5** | 0.0538 |
| | knn_k100 | 24.0 | 0.344 | 30.5 | 11.1 | **90.0** | 0.0538 |
| | dist | 33.9 | 0.486 | 62.3 | 72.2 | **60.0** | 0.0538 |
| | hold | 73.2 | 1.000 | 119.7 | 97.2 | **20.0** | 0.0538 |
| **P8** | *demonstration* | — | — | — | — | **92.5** | — |
| | kmp_gated | 24.0 | 0.394 | 24.8 | 17.5 | **100.0** | 0.715 |
| | knn_k100 | 23.1 | 0.346 | 27.3 | 10.0 | **97.5** | 0.715 |
| | dist | 21.9 | 0.386 | 39.1 | 90.0 | **85.0** | 0.715 |
| | hold | 58.7 | 1.000 | 103.3 | 100.0 | **45.0** | 0.715 |

⛔ **Two floors bound every fold-level difference above.** Eight volume-matched control draws span **3.4 mm / 7.5 points**; permuting the *training order* alone spans up to **4.43 mm / 4.8 points**. `dist` beating the KMP on P3, and every fold-to-fold difference, sit inside them.

⚑ **The covariance is the exception** — model-internal, so it does not inherit test-set draw noise. It spans **30×** across folds and is highest on P1, the session worst on every other channel. ⛔ **Do not compare it to D2's (0.040–0.183)** — D2 folds train on 232 takes against D3's 88, so raw eq.26 magnitude is not comparable across training-set sizes.

## 3. ⚑ `pos@contact` decomposed (§87) — the one family D3's open reference CANNOT move

EE-vs-EE in the demonstrated prop frame, so the fixture offset cancels exactly (§82). **On this corpus that is not a technicality**: the latch and demo-derived references disagree by 15–19 mm and swap the per-subject ordering, and every arrival-family number above inherits that. These do not.

| arm | pos@contact | **`place_mm`** | \|vert\| | \|lat\| | `along_mm` | `along_ms` | short % | along ÷ pos@contact |
|---|---|---|---|---|---|---|---|---|
| **D3** kmp gated | 26.2 | **16.9** | 9.1 | 10.8 | -14.3 | 48 | 45.3 | 63.3 % |
| **D3** knn k=100 | 27.3 | **17.7** | 9.2 | 10.9 | -7.4 | 46 | 30.3 | 56.8 % |
| **D3** dist | 42.9 | **24.7** | 14.2 | 15.9 | -31.9 | 108 | 60.6 | 74.5 % |
| **D3** hold | 95.7 | **41.2** | 20.5 | 31.4 | -85.2 | 313 | 99.4 | 89.1 % |
| *D2* kmp gated | *26.7* | *16.6* | *11.7* | *7.6* | *-14.7* | *69* | *48.3* | *67.4 %* |
| *D2* knn k=100 | *25.2* | *16.3* | *10.7* | *8.6* | *-11.5* | *67* | *51.7* | *62.4 %* |
| *D2* dist | *37.6* | *24.4* | *18.1* | *11.9* | *-24.8* | *126* | *63.4* | *68.9 %* |
| *D2* hold | *103.7* | *61.6* | *48.9* | *33.8* | *-82.8* | *435* | *100.0* | *78.8 %* |

⚑ **§87 replicates on a fresh corpus, almost to the millimetre.** Placement is a **tie** between the KMP and the k-NN (16.9 vs 17.7 mm on D3; 16.6 vs 16.3 on D2) and the entire gap is on the **closing axis** (-14.3 vs -7.4 mm on D3; -14.7 vs -11.5 on D2). *As well-placed, slightly laggier* — the same sentence, on a corpus that shares no takes with the one it was written on.

⚠ **`along_ms` is an UPPER BOUND, not 'the lag'** (§87). The path-match ratio is 0.83 for the KMP and 0.85 for the k-NN against `hold`'s 0.00 positive control — the learned arms sit on a **different path**, so their closing-axis deficit is not purely temporal.

## 4. Cross-corpus transfer — matched take sets, aborts excluded

| | demo | **kmp gated** | knn k=100 | `dist` | `hold` | approach RMSE |
|---|---|---|---|---|---|---|
| **D3 own LOSO** (7 bodies, ~250 train) | 90.0 | **97.2** | 95.9 | 80.3 | 58.1 | 25.1 mm |
| **D2 → D3** (5 bodies, 171 matched) | 90.0 | **90.7** (±7.5) | 63.5 | 74.4 | 58.1 | 24.4 mm |
| **D3 → D2** (5 bodies, 171 matched) | 93.4 | **81.0** (±8.3) | 79.8 | 27.9 | 9.7 | 26.8 mm |
| *D2 own LOSO* (4 bodies, 232 train) | *93.4* | *91.7* | *92.1* | *72.8* | *9.7* | *21.5 mm* |

⚑ **Transfer is intact in BOTH directions** at matched volume (171 takes, 5 bodies each way, 4 draws): D2 → D3 lands **above** the D3 demonstration, D3 → D2 costs 12.4 points against D2's.

⛔ **§100.3's "+17 points over the k-NN" DOES NOT SURVIVE and is WITHDRAWN (§113.2).** It was a single fit. Across four draws the D3 → D2 separation is **+0.5 to +1.1 points inside a 5–8 point spread**, with per-draw values straddling zero (+4.1, +3.5, −3.8, +0.7). **Both reference arms agree.** ⛔ Do not write that the map separates from the k-NN under corpus shift.

⚑ **What IS robust: the margin over `dist` — +52 to +53 points in D3 → D2, on every draw, in both arms.** A capability gap, not a margin (§79's language). That is the strongest surviving cross-corpus statement.

## 5. Corpus health, for context on every number above

| | D3 | D2 |
|---|---|---|
| takes | 352 (8 subjects × 44) | 290 (5 × 58) |
| admission rejects (bump takes) | **12.8 %** | 11.4 % |
| demonstration on-face % | **90.0** | 93.4 |
| demonstration on-face @ 15 mm dilation | 100.0 | 100.0 |
| EE travel (median) | 71 / 91 / 100 mm | 95–117 mm |
| fist travel (median) | 581 / 650 / 612 mm | 594–657 mm |
| **`hold` on-face %** | **58.1** | **9.7** |
| **demonstration − `hold`** | **31.9 pts** | **83.7 pts** |

⚑ **The last row is the finding that matters for the contribution.** The margin the seam exists to fill has fallen from **83.7 points on D2 to 31.9 on D3** — ⚑ **and NOT because the model got worse: `hold` rose from 9.7 % to 58.1 %.** *Stay at commit* now lands on the prop face more than half the time, because D3's derived commit sits where people actually bump (§99.7: excess +24.8 mm against D2's +61.3, spread 4× tighter).

⚑ **This is a statement about the ARCHITECTURE, not the estimator.** The derived commit does most of the placement work and the learned segment adds **39.1 points** on top of it. ⛔ Never quote the shrinking margin without the `hold` row attached — alone it reads as a regression when it is the commit rule working (§112.3).

## 6. Hold-subsampling sweep — the ladder is FLAT (§111.1)

| policy | hold share | on-face % | approach RMSE |
|---|---|---|---|
| raw | 59.0 % | 98.75 | 24.87 mm |
| 40Hz | 21.0 % | 97.50 | 24.65 mm |
| 20Hz | 12.3 % | 97.19 | 25.03 mm |
| 10Hz **(shipped)** | 6.9 % | 97.19 | 25.06 mm |
| 5Hz | 3.9 % | 96.88 | 24.49 mm |
| 2.5Hz | 2.4 % | 96.56 | 24.52 mm |

⚑ **Across a 24× decimation range placement moves 0.57 mm and 2.19 points**, against floors of 4.43 mm and 4.8 pts (§104 order floor; §105.2 control spread). ⚑ **The hold-subsampling policy is NOT load-bearing for placement** — which retires D2-9 #2's *declare-it-with-every-number* caveat. **Keep 10 Hz**, now on evidence rather than inheritance.

⛔ **`never_arrives` is NOT read from this ladder and is RETIRED on D3 (§111.1).** Its training-**order** floor alone is **20.5 points** on one fold (0.00 on three others) against a 14.0 point effect — its noise exceeds anything this corpus can produce. Mirror of §91's `hold_drift_mm` retirement.
