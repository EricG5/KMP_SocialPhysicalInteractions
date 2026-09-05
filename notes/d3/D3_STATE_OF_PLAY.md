# D3 — state of play, 2026-09-04 (evening)

> ⚑ **SUPERSEDING BANNER, 2026-09-04. THE OFFLINE RECORD BELOW WAS RE-FITTED. Read
> `notes/d3/SESSION_HANDOVER_20260904.md` and `kmp_development_D3.md` §127 FIRST.**
>
> **Two data-definition changes invalidated part of what follows and every number below the
> banner predates them:**
> 1. **The shipped contact cut was landing AFTER the bump** — 34 % of admitted bumps carried
>    >200 ms of post-contact frames (violates D2-9 #11). Frozen replacement
>    `experiments/d3_contact_cut.py`: `t = min(t_FT_onset, t_fist_deepest)`, F/T impulse > 8 N.
> 2. **A FOURTH admission gate**, `no_post_arrival_retreat` (§127.13) — five cell-Z `take_idx 44`
>    takes that arrive and then withdraw 29–77 mm, all previously in TRAINING.
>
> **The definitive re-run is DONE** (2026-09-04, all 8 gates pass): pool **309/352 admitted,
> train 288**; every artifact re-fitted on it as `notes/d3/*_recut.json`.
> ⛔ **Where a `*_recut.json` exists, IT is the number — not the value quoted below.**
>
> ⚑ **What changed in substance.** Nothing improved: the RMSE fall is the scoring window
> shortening, not the model (`hold` gained 13.3 mm to the KMP's 3.9, so the margin over the null
> **shrank**; `frac_err` worsened). The demonstration was **exonerated** and the models
> **indicted** — then the charge was re-worded: it is a **PHASE** fault (§127.19; every model's
> `v_peak` exceeds the human's while survival is negative, the human contacting at **97.9 %** of
> its own peak), and physically it is **"peaks ~58 ms early, eases back ~6 mm"** (§127.20), not
> "arrives retreating".
> ⚑ **METRIC CHANGE: `apex_lead_ms` + `backoff_mm` are PRIMARY; `survival` is the mechanism
> statistic; `v_star` is DEMOTED to continuity with §92.**
> ⚠ **`apex_lead_ms` and `survival` have no measured order floor yet** — mandatory before either
> is quoted (`W_TERMINAL_PHASE_WORK_ORDER.md` §1b).
>
> ⛔ **AMENDED 2026-09-05 — THE ARRIVAL FAMILY IS UNDER AUDIT. Raised by Eric.**
> The re-cut scores the **demonstration** at `arrives` **79.06 %** / `arr∧face` **74.06 %** — the
> metric says the human's own bump never happened on **one take in five** — while
> `d3_contact_cut`'s gate G1 proves a real F/T impulse > 8 N on **280/280** non-abort takes.
> **Both cannot be true.** `experiments/d3_demo_arrival_audit.py` →
> `notes/d3/demo_arrival_audit_recut.json` (no fit; reproduces 79.06 exactly) localises it:
> * **The failures are a THRESHOLD, not a miss** — 67 takes, `min_g_true` median **6.48 mm**
>   (30 under 5 mm, 46 under 10, 62 under 20), distribution **continuous** −29.2 → +23.9 mm,
>   **no bimodality**.
> * **MECHANISM: the gap discards the axis the offset lives on.** `g = (p_obs − p_EE)·û − s₀` is a
>   **1-D projection**; the fixture offset is **57–58 mm perpendicular** to `û` against **2–13 mm
>   along** it, and the 3-D marker↔EE separation at force-verified contact is **median 66.0 mm**.
>   So the bar rides on the **orientation of a ~66 mm lever** that D2 §84 established is
>   **BEHAVIOURAL, not a fixture constant**.
> * ⚑ **D2 §84 replicated on D3:** across the cut `on-face %` moves **90.0 → 91.25** while arrival
>   swings **95.62 → 79.06**.
> * ⚑ **The re-cut did not break arrival — it removed the post-contact frames that were CONCEALING
>   the defect.** The old cut crossed zero during the dwell; failing takes need a median 6.5 mm
>   more closing and the cut's own G4 truncates by p90 ≤ 5 mm — the same order.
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
> ⛔ **Do not quote `never_arrives`, `arrives` or `arr∧face` from any `*_recut.json` until this is
> settled.** `arr∧face` is the PRIMARY metric (§125), so the suspension reaches §121.4 and §125.
> ⚑ **It also explains the "models beat the human" reading:** `on-face %` is evaluated at an
> instant **regardless of arrival** (§90.6), so the KMP scores 95.0 while never arriving on 55 %
> of takes. **Only the conjunction is honest — and it inherits the broken bar.**
>
> ⛔ **"ALL OFFLINE WORK IS CLOSED" (below) IS NO LONGER TRUE.** Two pre-registered arms are
> queued and unstarted: **C** phase-aligned reference construction, **D** terminal-region-only
> local-linear. ⚑ **Both are outranked by the hardware check** — everything here is COMMANDED,
> not executed, and if a compliant arm does not perform a 6 mm commanded ease-off this is a
> disclosure, not a defect.

# D3 — state of play, 2026-09-01 (superseded; retained below)

> **⚑ ALL OFFLINE WORK ON D3 IS CLOSED. Everything remaining is live or hardware.**
> This page is the single consolidated read: what ships, what was rejected and why, every arm on
> one table, what is still open, and what next week has to carry. Full evidence:
> `kmp_development.md` **§99–§119** (re-split by corpus 2026-08-28: the live file is D3 plus nine
> corpus-independent D2 sections, and it shares one §-INDEX with `kmp_development_archive.md`,
> so any `§NN` resolves from either).

> ⚑ **ADDED 2026-09-01 (second session) — §120 and §121, W-LOWDATA. Nothing adopted.**
> **The estimator question is now CLOSED ACROSS THE WHOLE RANGE THIS CORPUS CAN REACH.** Every
> KMP-vs-k-NN comparison in the record until now ran at **full corpus volume** — the regime most
> favourable to a local averager and least favourable to a global map, and not the regime pHRI LfD
> deploys in. W-LOWDATA ran the comparison down to **three demonstrations**: **36 cells, 3 → 253
> demonstrations, within-person and cross-person, with an ORACLE `k` for the baseline — the KMP is
> never ahead beyond a floor, in any cell.** That is stronger than the previous position because it
> **closes the range** and removes the standing objection *"but it would win with less data"*.
> ⚑ **And the capture result: 14 takes chosen at the design bounds — 5.5 % of the corpus — reach
> `arr∧face` 87.5 against 89.1 for all 253, matching the human demonstration's own 86.9.**
> **Selection beats volume, and beats estimator choice ~2× at 3–5 takes.**
> **→ Full standalone read: `notes/d3/D3_LOWDATA_REPORT.md`** (15 KB, self-contained; record in
> `kmp_development.md` §120–§121, pre-registration in `W_LOWDATA_WORK_ORDER.md`).
> ⛔ **One lead is deliberately NOT a finding** — curated 14 takes beat all 253 *for the KMP*
> (+9.1, two worst folds rescued), but it is **one cell with no draw spread and its neighbours do
> not replicate it.** It needs its own pre-registration; see section 4.

> ⚑ **ADDED 2026-09-01 — §118 (W-FINAL) and §119 (its two follow-ups). Nothing adopted; `P0
> [sep, closing]` still ships.** Four things bind on numbers already quoted here: **two new
> measurement floors** (jerk, `v*` — §118.0, section 3 below); **at matched accuracy there is NO
> measurable smoothness difference** between the KMP and a k-NN (§118.1), so §117.3's 1.7× must be
> restated; **the gap arms are WORSE under abort on both advance and latency** and a safety bar is
> now required (§118.3); and **the k-NN's abort advantage is a STRUCTURAL convex-hull bound**, not a
> tuned `k` (§119.1). ⛔ Control-cycle cost does **not** discriminate — every arm fits the budget
> (§119.2) — and §118.1's frontier is **three-way, not two-way** (§119.3).

---

## ⛔ 0. REPORTING SCOPE — read before using any number

**Ethics approval for the forthcoming paper covers D3.** D2 may inform decisions inside the
workspace and **must not appear in the paper** — not as a robustness column, a footnote, or a "we
also checked". **A consent constraint, not a strength-of-evidence judgement.**

Every number in section 2 below is **D3-only and reportable**. Where the record contrasts D3 with
D2, the **D3-internal result is the argument**:

| contrast | ⛔ do not write | ✅ write |
|---|---|---|
| the §70 covariance gate | "it passed on D2 and fails on D3" | **§110**: on D3 the gate does not discriminate; eq.26 tracks distance-to-support at **ρ = +0.93** while support tracks error at only **ρ = +0.24** |
| the phase/gap input | "it fails to transfer to a second corpus" | **§117**: it helps only at full training volume, only at a weight this corpus cannot identify, and never overtakes a k-NN that needs no such channel |

⚠ **Two sections carry D2 exposure and need auditing before use: §113** (a D2↔D3 transfer study end
to end) and **§117.7** (already marked NOT REPORTABLE).

**Why D2 is not substitutable anyway** — record once, do not re-litigate: different **commit rule**
(α·head-height ratio vs D3's corpus-constant height), different **trial/cell structure**, **no
take-level admission QC** in its shipped tables (§86), narrower **stature span** (256 vs 378 mm),
different **arrival regime** (never-arrives 0.590 vs 0.234).

---

## 1. The decision

⚑ **`P0 [sep, closing speed]` is the shipped input.** A closed-loop CA↔OA proximity ("gap") channel
was proposed, characterised (§116) and closed out (§117) with **nothing adopted**.

**"Nothing adopted" is over-determined on D3 alone — three independent legs:**

1. **The gain is VOLUME-CONTINGENT** (§117.2). +6.56 pts of arrives-and-on-face at ~250 training
   takes; **−2.42** at 30 takes drawn from other bodies. The control **excludes** the full-volume
   gain at **3.7 SE**, so it is a real negative, not a failure to detect.
2. **A k-NN already beats every KMP arm on arrival** (§117.3), channel or not — and giving the k-NN
   the same channel adds only **+0.6**.
3. **The gap weight is NOT IDENTIFIED at n = 8** (§117.5). Nested selection picks ×1 / ×0.5 / ×0.25
   across folds, and **per-fold selection is 4.7 pts worse than simply fixing ×1**.

⚑ **The decision does not rest on the `accept %` bar**, which the selected arm missed by **0.16 of a
single take** — a criterion resolving below its own quantisation has not discriminated (§117.6).

---

## 2. ⚑ EVERY ARM ON ONE TABLE — D3 LOSO, 8 bodies, `invariant` reference builder

**Assembled from gated artifacts** (`phase_eval.json`, `phase_within_loso.json`,
`phase_within.json`). `P0` reproduces `loso_n8.json` per fold at **0.000e+00**.

| arm | RMSE | on-face | accept | **arr∧face** | never | place | along | >10 mm | v\* | jerk | status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| *demonstration (human)* | — | 90.0 % | 56.2 % | — | — | — | — | — | 0.1450 | **35** | the target |
| **`P0 [sep,closing]`** | 24.75 | **97.2 %** | 75.0 % | 76.6 % | 0.234 | 17.87 | −12.64 | 11.9 % | 0.0204 | **329** | ⚑ **SHIPPED** |
| `gap ×0.5` | 23.95 | 96.9 % | 75.0 % | 83.1 % | 0.166 | 17.29 | −6.38 | 18.8 % | 0.0604 | 315 | not adopted |
| `gap ×1` | 24.23 | 94.1 % | 71.9 % | 85.0 % | 0.109 | 17.34 | +0.05 | 27.8 % | 0.1045 | 324 | not adopted |
| `knn k=100` | 24.82 | 95.9 % | 78.1 % | **87.5 %** | 0.113 | 18.06 | −7.33 | 18.4 % | 0.0617 | 575 | comparator |
| `knn [p0,gated]` | 24.51 | 95.9 % | 78.1 % | **87.5 %** | 0.113 | 18.06 | −7.33 | 18.4 % | 0.0617 | 575 | matched, §117.3 |
| `knn [gap ×0.5]` | 23.44 | 95.6 % | **78.8 %** | **88.1 %** | 0.094 | 18.27 | −5.29 | 22.5 % | 0.0872 | 526 | matched, §117.3 |
| `knn [gap ×1]` | 23.93 | 93.1 % | 76.2 % | 86.6 % | 0.094 | 18.10 | −3.02 | 23.4 % | 0.0966 | 477 | matched, §117.3 |
| `dist` | 34.81 | 80.3 % | 46.9 % | 33.8 % | 0.619 | 24.95 | −32.40 | 0.9 % | 0.0003 | 130 | baseline |
| `hold` | 62.95 | 58.1 % | 29.4 % | 5.0 % | 0.947 | 41.19 | −85.23 | 0.6 % | −0.0000 | 0 | baseline |

**How to read it, in one line each:**

* ⚑ **The KMP's case is placement + smoothness, not arrival.** It leads `on-face` (97.2 vs 95.9)
  and is **~1.7× smoother** than any k-NN (329 vs 575) — but the k-NN wins `arr∧face` and `accept`,
  before and after the channel. **Never write that a gap arm beats the k-NN.**
* ⛔ **Two metrics score the MODEL above the HUMAN** (`on-face` 97.2 vs 90.0; `accept` 75.0 vs 56.2)
  and neither is a quality ordering: `on-face` is read at closest approach so it is **blind to an
  arm that never reaches the plane**, and `accept` rewards central tendency (§116.3).
* **The demonstration's `v*` is 0.1450** and every KMP arm is far below it — the §92/§96 phase fault
  is narrowed by the channel and **not solved** (`gap ×1` reaches 0.1045 and costs tolerance).
* **`jerk` 35 for the human vs 329 for the model** is the standing gap and is **COMMANDED, not
  executed** — hardware check 1.

### 2b. Within-subject vs LOSO — the comparison that separates the two mechanisms

| arr∧face % | `P0` | `gap ×0.5` | `gap ×1` |
|---|---|---|---|
| **within-subject** (~30 train takes) | 79.1 | 79.7 (+0.6) | 80.0 (+0.9) |
| **LOSO** (~250 train takes) | 76.6 | 83.1 (**+6.5**) | 85.0 (**+8.4**) |

⛔ **This is NOT evidence of a transfer mechanism** — that reading was formed and **withdrawn** the
same day (§117.2). The two modes are **not volume-matched**, and the volume-matched control shows
volume doing the work. ⚑ **D3 structurally cannot separate "needs volume" from "needs cross-body
volume": the high-volume/same-body cell does not exist** (no subject has ~250 takes). A **recording**
limit, not a compute limit.

---

## 3. ⚑ MEASUREMENT FLOORS — apply these before reading any fold-level difference

**Permuting the training ORDER alone**, with nothing else changed, moves results by:

| metric | floor | how to use it |
|---|---|---|
| approach RMSE | max **4.43 mm** | pooled |
| `on-face %` | max **4.8 pts** | pooled |
| `cov_median` | max **2.33** | pooled |
| **`never_arrives`** | **per fold: 20.51 (P4), 17.95 (P1), 12.50 (P5), 7.50, 5.56, 0.00 ×3** | ⚑ **PER FOLD, never pooled** |
| **`arr∧face`** | **per fold: max 19.05, median 4.82** — **pooled 3.59** | ⚑ **PER FOLD for a fold; POOLED for the headline** |

⚑ **AND TWO FLOORS ADDED 2026-08-31 (§118.0) THAT DID NOT PREVIOUSLY EXIST.** There was **no
measured control spread on jerk or on `v*` anywhere in the record**, so neither channel was readable
at all — and both have been quoted repeatedly. Measured on the `P0` arm with the §97/§105.2 design
(8 volume-matched draws, `d3_loso_n8`'s seed and construction):

| metric | floor (peak-to-peak, 8 draws) | how to use it |
|---|---|---|
| **RMS jerk @ 60 Hz** | **210.2** | ⚑ **64 % of `P0`'s own value (329.4)** |
| **RMS jerk @ 240 Hz** | **2269.5** | the node's own rate |
| **`v*`** | **0.0517 m/s** | the demonstration's `v*` is 0.145 |

⛔ **Quote a jerk or `v*` floor with every jerk or `v*` difference from here on** — most such
differences already in this record are *smaller than these floors*. ⚑ **The immediate casualty is
the smoothness claim:** at matched accuracy the KMP–k-NN jerk difference is inside the floor **in
both directions** (§118.1), and §115.1's rule still binds on top — **a derivative-order metric
carries its sampling rate or it carries nothing.**

⚑ **A per-fold floor and a pooled floor are different quantities and neither substitutes for the
other.** §89 warned against reading a *pooled* spread as sampling noise when fold identity dominates
it; this is the same lesson from the other side. Consequence for §117: the **pooled** +6.5/+8.4
clear the 3.59 pooled floor, but **only 5/8 folds (×0.5) and 3/8 (×1) resolve individually.**

⛔ **Contact metrics are read through a ~90 mm fist lever.** D3 has **no marker on the prop**, so the
face reference is inferred through a human fist that reorients 8–13° between presses. **Quote no D3
contact number with implied accuracy better than ~12–17 mm.** `place_mm`/`along_mm` are immune
(EE-vs-EE, the fixture transform cancels) — a second reason they lead on D3.

---

## 4. What is settled, and what is open

**Settled on D3:**

* The shipped input, the gate, the reference builder (`input_sorted_gmr_reference`, order floor
  0.000) and the deployment package (§115).
* ⛔ **§70's amplification gate does not replicate on D3** (§110), and §117.8 eliminated the one
  mechanical candidate: **training body count is not the cause** — D3 re-run at 4 training bodies
  gives median 0.894 / 12-of-20 below 1, statistically indistinguishable from its own k = 7 result.
* The phase input, closed with nothing adopted (§116–§117).
* ⚑ **The ESTIMATOR question, closed across the full volume range (§120–§121).** 36 cells from
  **3 to 253 demonstrations**, within-person and cross-person, k-NN on an **oracle best-of-grid
  `k`** (so every gap is a *lower* bound on its advantage): **the KMP is never ahead beyond a
  floor.** The contribution is the **framing** — commit-relative output, derived commit, zero
  enrollment — which a k-NN inherits free, **at every training volume.**
* ⚑ **Bodies buy, takes do not — now WITH the comparator (§120.4).** At fixed 29 takes, going
  1 → 7 bodies buys the k-NN **+12.6 pts** of `arr∧face` and the KMP **+2.9**; the KMP's diversity
  gain lands on **placement** instead (`place_mm` −2.66 mm, RMSE −2.99 mm, both beyond floor).
* ⚑ **The k-NN is NOT under-developed (§122) — parity checked and established.** It had never had
  a P0-vs-P1-style input study, its metric had never been scaled, its neighbour mean never
  weighted. **Nothing beats the shipped configuration:** standardising **−7.2 pts**, P1's
  `progress` −7.2, P4's `elapsed` −14.7, inverse-distance −6.2. ⚑ Standardising hurts because it
  *equalises* channels, inflating the sparse lateral channel from 1.1 % to 25 % of the metric —
  **the raw metric down-weights the right one.** ⚑ **But velocity is load-bearing: removing it
  costs 8.1 pts and `v*` goes NEGATIVE (−0.047 m/s, the arm retreats).** ⛔ `gap` deferred, so
  §117.3's "+0.6" was not re-tested — **now closed by W-KNN-GAP (§123)**.
* ⚑ **k-NN INPUT PARITY IS COMPLETE (§123).** The gap channel, given the k-NN with its **own `k`**
  (5 scales × 14 `k` × 8 folds, 26 880 predictions, 9.4 min, all four gates 0.000e+00 on 320/320
  takes): best gap **+0.30 pts** against a 3.59 floor, **positive on 2 of 8 folds**, pairing spread
  10.0 — **noise with a sign.** Under the *more generous* per-fold oracle the control widens its
  lead (92.2 vs 91.6). **Nothing beats `P0 [sep, closing]` raw.**
* ⚑ **§117.3 was right for a partly wrong reason (§123.2).** Tuning `k` lifts the **CONTROL** by
  1.3 pts and halves the gain: +0.6 at `k = 100` → **+0.3** at each arm's own `k*`.
  **A handicapped control biases the answer; it does not merely add noise.**
* ⚑ **DO NOT generalise §122's "weight is nothing" (§123.3).** Gap scale spans **19.7 pts**, so
  §116.2's *"the weight matters more than the idea"* extends to the k-NN intact. The contrast is
  **channel-driven (velocity vs gap), not estimator-driven** — it was measured on one channel and
  the very next one tested behaves the opposite way.
* ⚑ **`k*` RISES with gap scale, 21 → 89 (§123.4)** — `gap` is a function of the arm's own output,
  so amplifying it makes the query self-driven and `k` becomes a **loop-gain damper**, not a
  bias/variance knob. Scale and `k` are therefore **not separable**, which is why §117.3's
  fixed-`k` sweep could not answer the question.
* ⚑ **Selection beats volume at low volume (§121.4).** `bounds` over `random` is +3.71/+4.21 pts
  pooled and **+8.8/+10.5 at five takes** — larger than any estimator gap in the same table.
  ⚠ Not a universal ordering: at 21 takes `bounds` is not best.

**Open, and each is named rather than answered:**

0. ⚑ **NEW, and the strongest lead in the record: does CURATING a small training set beat a large
   one, for the KMP?** §121.5 — 14 bounds-selected takes score **85.6 against 76.6 on all 253**
   (same folds, same 320 test takes; +9.1 pooled, 5/8 folds up, the two worst folds rescued by
   +32.5 / +35.0, both beyond the 19.05 per-fold floor). Mechanism already in the record — **§86:
   a global map is corrupted everywhere by one bad take, a k-NN outvotes locally** — and the k-NN
   correctly shows no such effect. ⛔ **NOT a finding: one cell, `bounds` is deterministic so there
   is no draw spread, and the neighbours do not replicate it (m=1 78.1, m=3 75.3 vs 76.6).**
   **Needs its own pre-registration — stochastic near-bounds draws at several volumes so the cell
   has a null. ~1 h of compute; the cheapest open item here.**
1. **Why did distance-to-support stop predicting error on D3?** §110 localised the break to the
   second link; §117.8 removed body count as the explanation. **Still open.**
2. **Is body diversity required for the gap channel at all?** Needs a corpus with high volume
   **per body** — a capture decision, not an analysis one.
3. **COMMANDED ≠ EXECUTED.** Every jerk and overshoot number in the record is a *command*, scored
   against a **frozen partner**. Only hardware answers it.

---

## 5. Next week — the live/hardware list

⚑ **No pre-registered evaluation remains.** Everything frozen in every work order has run
(W-LOWDATA closed 2026-09-01). Section 4's item 0 is *new* work needing its own pre-registration;
items 2–4 need a new corpus, hardware, or have no analysis plan. **The priorities below are the
work.**

| # | item | why it is the priority |
|---|---|---|
| 1 | **Check 1 — is the commanded jerk executable?** | ⚑ Frozen reading rule: *a heavily filtered controller passes a jerk plot by DISCARDING the command* — **read jerk and tracking error together** |
| 2 | **Check 2 — does the commanded back-off at contact survive a compliant arm?** | decides whether §92's stalled arrival is a **disclosure** or a **defect**. D3 adds the abort case: the model **advances at a withdrawing human** (median 11.0 mm, worst 45.8) |
| 3 | **⚑ Check 2b (NEW)** — replay `gap ×1` alongside `P0` | the only remaining way to price the one bar offline could not resolve. `accept %` missed by **0.16 of a take** and is a proxy scored against a frozen partner. **No participant, one extra replay** |
| 4 | **Live feasibility trial, single-arm `P0`** | explicitly **not a user study**; objective measures only, no Likert at n ≈ 8. Carries the terminal-velocity fork with the unprompted-first questioning order |

⛔ **Check 2b puts no second arm in front of a participant.** The trial stays single-arm.

---

## 6. Files to upload, and what each is for

> ⚑ **RE-SPLIT 2026-08-28 — upload the first eight; the two archives are optional.** The outbound
> record was re-split **by corpus** (it was split by status on 2026-08-20): the live file is now
> **D3 plus the nine corpus-independent D2 sections that still bind**, and every D2 *result* moved
> to the archive. Since **D2 is not reportable**, the archive is reference you can fetch when a
> `§NN` needs resolving — it does not need to sit in the project context. Same for the run log.
> **Nothing was deleted or renumbered**; all 117 sections are byte-identical and the §-INDEX
> resolves from either file.

**Upload these nine — ~395 KB:**

| file | what it is | status |
|---|---|---|
| `notes/d3/D3_STATE_OF_PLAY.md` | **this file — start here.** Decision, all-arms table, floors | current |
| `kmp_development.md` | **the outbound record: §99–§117 (all D3)** + §32, §57, §76, §77, §78, §80, §82, §86, §87 — the D2 sections that are corpus-independent and still bind | LIVE |
| `notes/d3/CLAUDE_MD_AMENDMENTS.md` | what must change in the inbound `CLAUDE.md`, incl. **§F5 reporting scope** | staged |
| `notes/d3/D3_RESULTS_TABLE.md` | the headline LOSO table, generated from artifacts | current |
| ⚑ `notes/d3/D3_LOWDATA_REPORT.md` | **NEW — data efficiency and the estimator, standalone.** The range closed 3 → 253 demos; selection beats volume; the one hypothesis left open; ten method findings. Readable without `kmp_development.md` | current |
| `notes/d3/D3_PARSING_CONTRACT.md` | the corpus contract the loader is written against | complete |
| `notes/WRITE_UP_PLAN.md` | claim-by-claim plan; **written on D2**, carries a D3 banner + the scope rule | ⚠ needs re-plan |
| `notes/HARDWARE_CHECKS_FIRST_HOUR.md` | checks 1, 2 and **2b** — the first hour on the arm | spec, ready |
| `notes/LIVE_TRIAL_PROTOCOL.md` | the feasibility trial | spec, gated on ethics + safety envelope |
| `notes/run_log.md` | the D3 hand-off and closeout sessions, with every gate | current |

**Optional — reference, fetch on demand rather than uploading:**

| file | what it is |
|---|---|
| `kmp_development_archive.md` | tracks A/B/C, D1, Tier 0/1, W1–W13 and **every D2 result**; banners intact; shares the §-INDEX |
| `notes/run_log_archive.md` | the run log 2026-06-24 → 2026-08-14 |
| `notes/d2/METRICS_INVENTORY.md` | the metric reference — **a D2 document**; its header lists what D3 changed. There is **no D3 metrics inventory**, which is a real gap |
