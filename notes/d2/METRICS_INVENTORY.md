# D2 metric inventory — everything scored, what it means, and what it is worth

> **STATUS — D2 INVENTORY; still the metric reference, but READ THE D3 AMENDMENTS.** Written for
> D2; several statuses changed on D3 and the corpus itself is now **internal-only** for reporting
> (ethics approval covers D3). ⚑ **D3 changes:** `never_arrives` needs §111.1's **per-fold** order
> floor (20.51 pts on P4, 0.00 on three folds) rather than a blanket retirement; **`arr∧face` now
> has a measured floor** (per-fold max 19.05, **pooled 3.59** — `notes/d3/conj_floor.json`); every
> contact metric is read through a **~90 mm fist lever** (no marker on the D3 prop, ±12–17 mm); and
> §70's amplification gate **does not discriminate on D3** (§110, §117.4, §117.8).
> ⚑ Current metric status for D3: [`../d3/D3_STATE_OF_PLAY.md`](../d3/D3_STATE_OF_PLAY.md) §3.
>
> ⛔ **AMENDED 2026-09-04/05 — TWO STATUS CHANGES THAT OVERRIDE THE TABLES BELOW.**
> **(a) `v_star` is DEMOTED to continuity (§127.20).** It is a speed sampled at the
> *demonstration's* `t*`, and it cannot distinguish an arm that peaks 30 ms early and eases 1 mm
> from one that parks 500 ms early and withdraws 40 mm. ⚑ **PRIMARY is now `apex_lead_ms` +
> `backoff_mm`, quoted ONLY as a pair** (a large lead with a sub-millimetre back-off is a plateau,
> not a retreat); **`survival` = `v_star`/`v_peak` is the mechanism statistic** (self-normalised,
> demonstration **0.979**). `v_star` keeps §92's own rule — never without `v_peak`.
> ⚠ **Neither new metric has a measured order floor**; mandatory before quoting
> (`W_TERMINAL_PHASE_WORK_ORDER.md` §1b). ⚑ Under the corrected D3 contact cut the demonstration's
> `v_star` is **+0.234 m/s** and it retreats on **0.3 %** of takes — the D2 row below (+0.160,
> 10.7 %) was scored at a cut that landed **after** the bump.
> **(b) ⛔ THE WHOLE ARRIVAL FAMILY IS UNDER AUDIT — `never_arrives`, `arrives_pct`, `arr∧face`.**
> On D3's re-cut the **demonstration** fails arrival on **21 %** of takes while an F/T impulse is
> proven on **280/280** non-abort takes. `notes/d3/demo_arrival_audit_recut.json`: the gap
> `g = (p_obs − p_EE)·û − s₀` is a **1-D projection**, but the fixture offset is **57–58 mm
> PERPENDICULAR** to `û` against only **2–13 mm along** it, so `s₀` corrects a fraction of a ~66 mm
> lever whose orientation D2 §84 established is **behavioural, not a fixture constant**. Failures
> are a **threshold** (median 6.5 mm short, no bimodality), not a miss. ⚑ **This is D2 §84's
> warning replicated on D3:** across the cut `on-face %` moves 90.0 → 91.25 while arrival swings
> **95.62 → 79.06**. ⛔ **Do not quote any arrival-family number until this is settled** — and note
> `arr∧face` is currently the PRIMARY metric (§125), so the suspension reaches §121.4 and §125.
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
> ⚑ **`on-face %` is unaffected and stays quotable — but it is BLIND TO ARRIVAL (§90.6)**, which
> is why models score above the human demonstration on it (KMP 95.0 on-face while never arriving
> on 55 % of takes). **Only the conjunction is honest, and the conjunction inherits the broken bar.**

*Assembled 2026-08-17, amended 2026-08-19 (§90–§92) from the frozen artifacts in `notes/d2/`. Numbers are LOSO,
5 folds, 290 takes unless stated. **This is a reference, not a results table** — where a
metric is superseded or conflated, that is recorded here rather than fixed silently.*

**Read the status column first.** Nine of these metrics have been demoted, retired or scoped
since they were first quoted — most recently `hold_drift_mm` and `launch_err_ms`, which §91
withdrew as KMP wins once the gate was applied to every arm, and the reason is almost never a wrong formula — it is a null,
a scope or a reference drawn from the wrong place (`kmp_development.md` §77).

---

## 0. How to read the arms

| arm | what it is |
|---|---|
| **demonstration** | the operator's kinesthetic demo — the target, and the reference bar |
| **kmp gated** | `[sep, closing]` KMP + §57 closing-speed gate — **the deployment configuration** |
| `knn k=100` | k-NN regressor on the same input — the estimator that matches it |
| `dist` | 1-D lookup keyed on separation — no learning; audited near-optimal for its class (§68) |
| `hold` | stay at commit — the zero-correction null |

---

## 1. Trajectory accuracy — EE vs EE

**Structurally immune to the fixture offset** (§82): predicted EE compared to demonstrated
EE, same tracked point on the same rigid prop, so the offset cancels exactly. **Do not apply
a contact-offset correction to anything in this block.**

| metric | what it measures | kmp | knn k=100 | `dist` | `hold` | status |
|---|---|---|---|---|---|---|
| `rmse_approach_mm` | RMS position error over the **approach window** | **20.6** | 21.8 | 29.3 | 63.7 | ✅ primary accuracy metric |
| `frac_err_approach` | error ÷ demonstrated displacement — immune to hold dilution | **0.325** | 0.339 | 0.452 | 1.000 | ✅ mandatory companion to RMSE |
| `shape_r` | correlation of predicted vs demonstrated displacement profile | 0.968 | 0.971 | 0.941 | 0.0 | ✅ but saturated — ~0.97 for every learned arm |
| `rmse_all_mm` | whole-segment RMSE | — | — | — | — | ⛔ **never quote** — segment is 69–80 % hold; dominated by predicting ≈0 |
| `endpoint_mm` (`pos@contact`) | 3-D error at the **demonstration's** contact frame | 25.6 | 24.8 | 37.5 | 103.5 | ⚠️ **DEMOTED (§79)** — *conflated*: charges temporal lag as spatial error. Kept for continuity with §55/§72 and D1 comparability only |

### M1 / M2 — the decomposition that replaces `pos@contact`'s job ⚑ NEW (§87)

`experiments/d2_endpoint_decomp.py` → `notes/d2/endpoint_decomp.json`. Resolves
`p_pred − p_demo` at `t*` in the **demonstrated prop frame**. **Reference-free** — EE-vs-EE, so
the fixture offset cancels exactly (§82) and no reference choice can move these, unlike §79's
fist-vs-EE perp/along pair.

| metric | what it measures | kmp | knn k=100 | `dist` | `hold` | status |
|---|---|---|---|---|---|---|
| **`place_mm`** (M1) | in-plane placement error, magnitude | **16.6** | 16.3 | 24.4 | 61.6 | ✅ **PRIMARY** — the spatial half, cleanly |

**M1 broken out by axis — the pair, not the magnitude, is what to read.** The plane is the
**demonstrated prop face** (`R_demo(t*)`), so `vert` is gravity-up and `lat` is sideways.
Tolerance is asymmetric: **±25 mm vertical, ±43 mm lateral**.

| M1 axis detail | kmp | knn k=100 | `dist` | `hold` |
|---|---|---|---|---|
| **vertical**, signed median (− = **below** the demo contact point) | **−10.8** | −9.2 | −17.2 | −48.9 |
| vertical, \|median\| | 11.7 | 10.7 | 18.1 | 48.9 |
| vertical, \|p90\| | 28.3 | 30.8 | 50.1 | 79.7 |
| vertical, **signed p10 → p90** | **−28.1 → +4.6** | −29.1 → +6.4 | −47.9 → +4.6 | — |
| % beyond ±25 mm vertical — ⚠️ **centred-landing PROXY** | 15.5 | 15.5 | 33.8 | 92.1 |
| **lateral**, signed median | **−3.5** | −3.9 | −7.4 | −33.8 |
| lateral, \|median\| | 7.6 | 8.6 | 11.9 | 33.8 |
| lateral, \|p90\| | 23.6 | 24.2 | 35.3 | 57.9 |
| lateral, **signed p10 → p90** | **−20.8 → +12.0** | −20.7 → +13.3 | −31.7 → +12.4 | — |
| % beyond ±43 mm lateral — ⚠️ **centred-landing PROXY** | 1.4 | 2.4 | 4.8 | 31.0 |
| **`place_on_face_pct`** — planar error applied to the **actual** landing | **91.0** | 90.3 | 67.9 | — |
| `place_on_face` **given the demonstration landed** (n = 256) | **93.8** | 92.6 | 71.5 | — |

**`p90` = the 90th percentile — 90 % of takes fall below it.** Quoted on the **absolute**
error, so it is a tail statistic: the median describes a typical take, `|p90|` describes how bad
the worst tenth gets. It earns its row because on the vertical axis the median (11.7 mm) sits
comfortably inside the ±25 mm half-extent while `|p90|` (28.3 mm) is **past** it — the failures
live in the tail and the median cannot see them.

⚑ **The vertical tail is ONE-SIDED, which `|p90|` conceals.** Signed, the KMP runs
**−28.1 → +4.6 mm**: essentially the entire tail is *too low*, and `|p90|` is just `|p10|` wearing
a different name. Lateral is near-symmetric (−20.8 → +12.0). **So "vertical placement error" is
not scatter to be tightened — it is a downward bias with a tail, and the fix is where the commit
sits, not how precise the estimator is.**

⚠️ **THE ±25 / ±43 BREACH RATES ARE A PROXY, AND THEY RUN ~7 POINTS PESSIMISTIC.** The tracked
point `/t_ee` sits on the face's **top edge**, with the 50 mm face running in **−x** from it, so
`FACE_CENTRE` is **25 mm below** the tracked point. Asking whether `|place_vert| > 25` implicitly
assumes the demonstration landed at the face *centre*, which discards the per-take headroom — a
downward model error from a demo that landed high still stays on the face. **Quote
`place_on_face_pct` (91.0 %), which shifts the actual landing**, not the 15.5 % proxy.

⚑ **But this does NOT explain the vertical bias, and cannot.** M1 and M2 are differences of the
**same tracked point on the same rigid prop**, so any constant fixture offset — the −25 mm to the
face centre included — appears in both terms and **cancels exactly**. The only route by which it
could leak is the prop *attitude* differing between predicted and demonstrated pose, which is
2.7–4.2° (§61) over a 25 mm lever ≈ **1.3 mm**. The −10.8 mm downward median is real.

**Where the demonstrations actually land** (latch reference, relative to face centre): vertical
median **−2.5 mm**, p10–p90 −18.5 → +12.8; lateral median −3.7. So the bumps sit near the face
**centre**, i.e. ~27.5 mm *below* the tracked point, leaving **27.5 mm of upward and 22.5 mm of
downward headroom** — near-symmetric, which is why the proxy is only mildly wrong rather than
badly wrong.

⚑ **The two axes are not interchangeable and the magnitude hides it.** Vertical error is
~1.5× lateral in absolute terms, but against its own tolerance it breaches **11× more often**
(15.5 % vs 1.4 %). Both signed medians are **negative** — the models land **low and slightly
inboard** of the demonstrated contact point, a systematic bias, not scatter. This is the same
conclusion §80 reached from the miss counts, now visible in the error itself.

| **`along_mm`** (M2) | closing-axis displacement (− = behind) | **−14.7** | −11.5 | −24.8 | −82.8 | ✅ the half that was never placement |
| `along_ms` | M2 as time (+ = late) | +69 | +67 | +126 | +435 | ⚠️ **UPPER BOUND only** — the deficit is not a pure delay |
| `along_frac_of_endpoint` | M2 ÷ `pos@contact` | 0.67 | 0.62 | 0.69 | 0.79 | ⚑ **62–69 % of `pos@contact` was never placement** |
| `short_pct` | EE stalled/retreating at `t*` | 48.3 | 51.7 | 63.4 | 100.0 | ✅ EE-vs-EE companion to `never_arrives` |
| `path_match_ratio` | in-plane residual after matching the closing axis ÷ `place_mm` | 0.77 | 0.84 | **0.52** | **0.00** | ⚠️ **post-hoc** — `hold` = 0.00 is the positive control |

⚑ **The KMP's `pos@contact` deficit against the k-NN is entirely on the closing axis** —
placement is a tie (16.6 vs 16.3), the gap is lag (14.7 vs 11.5 mm). Still not separation
(§78 binds).

⚠️ **The frozen validation gate is VOID, not failed** (§87.2). Arrival `Δt` takes four values —
0/4.17/8.33/12.50 ms — on 97.7 % of takes, in **identical proportions for every arm including
`hold`**, so it is frame quantisation carrying no model signal. **New standing check: before
correlating against a reference, count its distinct values and check it differs between a real
model and a null.**

---

## 2. Arrival — fist vs EE

**Reference-dependent.** These compare the *fist* to the *EE*, so the fixture offset sets the
contact plane directly (§82). **`never_arrives` is a paired, single-reference statistic —
state the reference, never compare across them.** Two artifacts exist and answer different
questions: `arrival.json` (demo-derived — where the *detector fires*) and `arrival_latch.json`
(latch — where contact *is*). Their difference is the §81 per-subject detector bias.

| metric | what it measures | kmp | knn k=100 | `dist` | `hold` | status |
|---|---|---|---|---|---|---|
| `never_arrives_pct` | % of takes the predicted EE never reaches the contact plane | 50.4 | 43.8 | 84.5 | 100.0 | ⛔ **RETIRED ON D3 (§111.1)** — was ⚠️ paired-only on D2 (draw noise ~25 pts; 49 pts per fold on a reference swap). On D3 at n = 8 the **training-ORDER floor alone is 20.5 pts on one fold** (0.00 on three others) against a 14.0 pt effect, so its noise exceeds anything the corpus can produce. **Mirror of §91's `hold_drift_mm` retirement: retired explicitly, not quietly dropped.** `min_gap_mm` remains its mandatory companion |
| `dt_median_ms` | signed arrival error (+ = robot late) | +5.1 | +12.2 | −8.3 | n/a | ⚠️ **floored at ~25 ms** by the mocap↔robot ceiling (D2-5) — never claim tighter |
| `perp_median_mm` | perpendicular miss at the meeting event | 14.6 | 15.6 | 20.9 | 60.7 | ✅ the residual the human's own loop must close |
| `min_gap_mm` | closest approach when arrival never happens | 4.1 | 1.7 | 17.1 | 71.1 | ✅ mandatory companion to `never_arrives` |
| `sync_ms` (90 %-of-own-final) | legacy D1 synchrony | — | — | — | — | ⛔ **RETIRED** — self-referential; *improved* off-support while everything else degraded |

---

## 3. Contact placement — physical hit/miss ⚑ the current headline

Scored against the **50 × 86 mm prop face** (§80), latch reference (§81). This replaced §79's
statistical bar (the demonstration's own p90) with a physical one.

| metric | what it measures | demo | kmp | knn k=100 | `dist` | `hold` |
|---|---|---|---|---|---|---|
| **`on-face %`** | **did the bump land on the prop?** | **93.4** | **91.7** | 92.1 | **72.8** | 9.7 |
| `miss_vertical %` | misses on the ±25 mm axis | 6.6 | 7.9 | 7.9 | 25.5 | 89.0 |
| `miss_lateral %` | misses on the ±43 mm axis | **0.0** | 0.3 | 0.0 | 3.8 | 24.5 |
| `reach %` | did it also close the gap? | 75.9 | 37.9 | 41.0 | 20.3 | 0.0 |

* ✅ **Quote `on-face %`.** It is robust to the reference (demonstration is 93.4 % under
  *both*), because it asks whether face and fist *met* — independent of which part of the
  fist landed, which §84 showed is a **behavioural variable**.
* ⚠️ **Do NOT quote `reach %` as a headline.** The landing test is immune to the reference's
  normal component; the gap crossing is not.
* ⚑ **Every miss is vertical.** The face is ±43 mm laterally but only **±25 mm** vertically,
  so **vertical commit placement — the axis the α finding lives on — is worth more than any
  further lateral accuracy**, and a taller prop face buys more than a better estimator.
* At **15 mm** fist dilation the demonstration is **100.0 %** on-face — end-to-end validation
  of face geometry + reference + axis convention. **The worst demonstration margin corpus-wide is
  −14.4 mm**, so the 6.6 % "misses" are landings inside one fist-radius of an edge, scored by a
  *point* model — not failed bumps.
* ⛔ **REJECTED VARIANT — the ball model (§88, 2026-08-18).** Modelling the fist as a ball about
  the marker, to make the test direction-independent and the extent per-subject, **does not
  work**: at contact the marker sits **54 mm above the face's top edge**, so a marker-centred ball
  is tangent to the plane outside the rectangle and becomes an *arrival* test (demonstration falls
  to 69.7 %; takes that reached pass **less** often than takes that did not). Centring the ball on
  the fist reintroduces the offset direction and collapses to this point model plus a dilation
  (0–7 discordant takes of 290). **The fist-extent dilation stays global; the per-subject
  *centre* from the latches already carries the body difference.**

### §79 decomposition (retained, subordinate to `on-face %`)

| metric | demo | kmp | reading |
|---|---|---|---|
| perpendicular alignment (mm) | 12.5 | 15.2 | *latch reference; gap +2.7 mm* |
| along-axis shortfall (mm) | 0.0 | 4.1 | recoverable by a human still closing |
| `aligned %` / `temporal %` / `spatial %` | 90.0 / 22.4 / 10.0 | 89.3 / 49.0 / 10.7 | **49 % of KMP takes are *aligned but short*** |

---

## 4. Behaviour and deployment quality ⚑ AMENDED BY §91 — most of this block is now a TIE

**Invisible to every accuracy metric above, and found only because they were looked for**
(§70, §71, §75). Per §76's value ordering these are rank 3 — the only place the *estimator*
earns its keep, as opposed to the approach.

⚑ **§91 (W9) rescored this block with the §57 gate applied to EVERY arm, and the KMP's
behavioural wins are WITHDRAWN.** The gate reads only the **input** closing speed, so it wraps
a k-NN, a lookup or a GP identically; scoring the gated KMP against an ungated k-NN was §75's
own rule applied in one direction only. **All values below are the GATED configuration for
every arm — the deployment configuration, scored fairly.**

| metric | what it measures | demo | kmp gated | knn k=100 **gated** | `dist` **gated** | status |
|---|---|---|---|---|---|---|
| `hold_drift_mm` (creep) | EE drift during the hold | 2.18 | **0.00** | **0.00** | **0.00** | ⛔ **NON-DISCRIMINATING (§91)** — the gate takes *every* arm to exactly 0. Retire it from the comparison; it prices the **gate**, not the estimator |
| `launch_err_ms` | signed launch timing error | 0 | −33.3 | **−25.0** | −66.7 | ⛔ **WITHDRAWN as a KMP win (§91)** — gated, the k-NN is *better*. Read the ~25 ms ceiling (D2-5): this is one frame |
| `launch_late_pct` | % launching late — the worse direction | — | 34.1 | 35.2 | 27.9 | ⚠️ stated cost of the gate; no separation |
| **RMS jerk ratio** | command roughness ÷ demonstration | 1.0 | **4.3** | 13.5 | — | ⚠️ **NARROWED (§91)** — true at k=100, but jerk is **monotone in k**. See the Pareto row. ⚑ **D2-ONLY, and at 60 Hz (§115.1):** the shipped **D3** command stream is **×11.4 at 240 Hz**, and the ratio is a third derivative that is **not stable across rates** — carry the rate |
| **jerk/accuracy Pareto** | both axes swept over the same `k` grid | — | 4.3 × / 20.86 mm | `k=2000`: **3.64 ×** / 20.94 mm | — | ⚑ **KMP is NOT strictly dominated but is NOT separated.** `k=2000` is **11 % smoother** for **+0.08 mm** RMSE — inside the 0.5 mm control-draw floor |
| `speed_r` (profile shaping) | within-approach velocity-profile fidelity | — | −0.05 | +0.19 | — | ⛔ **r ≈ 0 for EVERY arm (§74)** — nothing reproduces it; a constant ramp fits best |

**What survives this block:** smoothness as a *direction* (every k-NN setting that matches the
KMP's accuracy is rougher or barely smoother), and nothing else. **The estimator's case now
rests on calibrated uncertainty alone** (§5 below), which is §91's own conclusion.

---

## 4b. Terminal closing velocity ⚑ NEW (§92, W10) — the arm arrives ALREADY STOPPED

**A fist bump's contact is the point.** Nothing above asks how fast the EE was still moving
when the fists met. Axis = demonstrated prop **+z** at `t*` (toward the human), EE-vs-EE, so
the fixture offset cancels exactly (§82) and **no contact reference can move these numbers**.
100 ms LSQ window; `hold` is the positive control at exactly 0.

| metric | what it measures | demo | kmp gated | knn k=100 | `dist` | status |
|---|---|---|---|---|---|---|
| **`v_star`** | closing speed at `t*` — *the meeting instant* | **+0.160** | **+0.009** | +0.025 | −0.002 | ⚠️ **never quote alone** — measured at the *demonstration's* `t*`, so a merely late arm scores low (§79's conflation) |
| **`v_peak`** | the arm's own maximum closing speed — **timing-free** | 0.216 | **0.284** (1.32 ×) | 0.349 (1.62 ×) | 0.240 | ✅ **the guard that makes `v_star` readable.** The arms are *not* short of speed |
| `stalled_pct` | % of takes with `v_star` ≤ 0.01 m/s | 13.4 | **50.3** | 44.8 | 65.2 | ✅ half of all takes arrive dead |
| `retreating_pct` | % with `v_star` < −0.01 m/s | 10.7 | **42.1** | 37.2 | 43.4 | ✅ the commanded arm is *reversing* at the meet |
| `backoff_mm` | own max extension reached **before** `t*`, then withdrawn | **0.00** | 2.79 (p90 18.4) | 5.47 | 3.26 | ✅ the **positional mechanism**; > 2 mm on **55 %** of takes vs the demo's 11 % |
| *context* | fist closes at **0.208 m/s**; closing **rate** 0.368 m/s | — | — | — | — | ✅ **the robot supplies 44 %** of the demonstrated closing rate — so what is withdrawn is substantial |

⚑ **The diagnosis is PHASE, not magnitude:** the arms carry 1.3–1.6× the demonstration's peak
speed and spend it before the meet. **A better estimator does not fix this — the k-NN is no
better** (§78 binds; this is not a separation). Robust to the 50/100/150 ms window sweep and to
the ±25 ms cross-stream ceiling. **D2_05 is the only fold that drives in** (`v_star` +0.218,
7 % stalled) and it is the fold on the different commit rule — **confounded, not attributable.**
⛔ **COMMANDED, not executed.** Nothing here is an impact-force claim; what a compliant arm does
at contact is hardware, unmeasured, and sits beside §71's unverified ×4.3 jerk.

### ⚑ Can it be fixed? Two families, four interventions, and a structural answer (§94–§96)

**Every route to terminal velocity costs either contact placement or calibrated uncertainty.**
`v*` in m/s, `on-face %` against the §81 latch reference; all LOSO, all gated.

| intervention | family | `v*` | **on-face %** | verdict |
|---|---|---|---|---|
| **shipped (position output)** | — | +0.009 | **91.0** | the reference |
| rate output, α = 0.00 (§94) | A: change the command | **+0.100** | 72.8 | ⛔ fails the covariance gate (§95, amplification **0.59**) |
| rate output, α = 0.10 (§94) | A | +0.063 | 78.6 | ⛔ same gate; jerk 4.38 → **1.15** |
| narrower kernel `kh`×4 (§96) | B: steepen the field | ⛔ **+0.001** | 88.6 | ⛔ over-smoothing is **not** the cause |
| local-linear field (§96) | B | +0.038 | ⛔ **74.8** | ⛔ 47 takes lost, 0 gained |
| joint [p; v] output (§96) | B | +0.014 | 89.7 | pre-registered **null** — block-diagonal kernel |
| **causal progress input (§96)** | C: change the input | **+0.027** | **89.0** | ✅ keeps the covariance gate at **1.02** (vs 1.18) — but needs §89 re-run |
| *demonstration* | — | *+0.160* | *93.4* | *the target* |

⚑ **The structural finding:** three mechanically unrelated interventions move terminal velocity
and placement in **opposite directions**, and every conditional-mean estimator in the comparison
inherits the pathology (k-NN stalls 44.8 %, `dist` 65.2 %). **The best arm that holds placement
reaches 17 % of the demonstrated terminal velocity; the best at any cost reaches 24 % and
destroys placement.** Mechanism: `E[v|s]` = +0.153 m/s but `∇E[p|s]·ṡ` = +0.009 — *the derivative
of the regression is not the regression of the derivative.*

⚑ **The mechanism is MEASURED, not asserted (§97).** Reducing within-subject arrival jitter in
the training set raises terminal velocity with a **monotone dose–response** (Δ`v*` +0.0319 /
+0.0249 / +0.0193 as the `c_ref` spread is cut 30.2 → 22.9 → 18.0 → 14.5 mm), outside the
volume-matched control draw range at every level. **But it explains ~54 % at most** — a linear
extrapolation to zero jitter reaches +0.087 against the demonstration's +0.160, and §89.6's own
lesson says such extrapolations over-predict. **The residue is not identified.**
⛔ **Not a deployment option:** the jitter-filtered arm is *worse* on approach RMSE at every
level (+2.25 / +1.87 / +0.95 mm). It is a probe, not a configuration.

### ⚑ THE COST IS NOT MILLIMETRES — read this before quoting the trade (§98)

**Across the α family the placement metrics barely move and approach RMSE *improves*.** The cost
is **discrete contact misses**, and it is visible only because `on-face %` exists:

| arm | `v*` (frac of demo) | **on-face %** (Δ, ≈ takes of 290) | approach RMSE | `place_mm` | jerk ÷ demo |
|---|---|---|---|---|---|
| **shipped (position)** | +0.009 (5 %) | **91.0** | 20.97 | 16.62 | 4.38 |
| progress input | +0.027 (17 %) | 89.0 (−2.1, **6**) | 21.04 (+0.08) | 16.86 (**+0.24**) | 4.65 |
| α = 0.10 | +0.063 (39 %) | 78.6 (−12.4, **36**) | 20.84 (**−0.13**) | 18.90 (+2.28) | 1.15 |
| α = 0.00 | **+0.100 (63 %)** | 72.8 (−18.3, **53**) | **20.61 (−0.36)** | 20.99 (+4.37) | **1.81** |

⚑ **Reading `pos@contact` or approach RMSE alone would have adopted the WORSE system** — §94.4's
metric-validity rule in its sharpest form.

### ⚑ AND THE COST IS AN *OFFLINE* COST — three routes could recover it (§98)

The 18.3 points are scored with a **frozen partner trajectory** and a **fixed 50 × 86 mm face**.
Neither holds live. **Name all three routes; commit to none:**

1. **The human's own loop** (they do ~71 % of the accommodating, §72). ⚠ **Weaker than it
   sounds:** `on-face %` is built **in-plane** (§87), so this residue is *placement*, not §79's
   recoverable "aligned but short" 49 %. **Do not transfer §79's result here.** → live trial.
2. **Positional tolerance wider than the face.** Unmeasured; still the top blocker. → 1 day, no
   robot.
3. ⚑ **A taller contact face.** §81: **every miss is vertical**; the face is ±43 mm lateral but
   only **±25 mm vertical**. If the α arms' *extra* misses are vertical too, much of the cost is
   a **fixture** property. → cheap offline check on cached margins, **PARKED for the next
   corpus (2026-08-20), pre-register it.**

⛔ **Do not write that a faster meet reads better** — nobody has measured it, which is why §92 is
a disclosure and not a defect.

---

## 5. Calibrated uncertainty ⚑ the KMP's other unique claim

| metric | what it measures | kmp eq.26 | knn dist-k | knn var | status |
|---|---|---|---|---|---|
| **amplification** | uncertainty rise ÷ error rise, per fold | **1.18 / 1.29 / 1.21 / 3.06 / 4.65** | 0.82–1.90 | 0.69–1.20 | ⚑ **eq.26 never drops below 1; both k-NN proxies do** (§70). ⛔ **DOES NOT REPLICATE ON D3 (§110):** median **0.660**, below 1 on **5 of 8** folds, and the failure is the one genuinely hard body. **eq.26 is a faithful distance-to-support meter (ρ = +0.93); on D3 support no longer predicts error (ρ = +0.24). §70 was a property of a CORPUS.** |
| detection rate @ 10 % FA | flags off-support queries | **79.7 %** | — | — | ✅ usable operating point (§71) |
| `uncertainty_rho` | correlation of predicted σ with realized error | 0.126 (p = 0.032) | 0.080 (p = 0.17) | — | ✅ only the KMP's is significant |

---

## 6. Mechanism results — not model scores

| metric | value | status |
|---|---|---|
| **accommodation split** (robot share) | **0.288**, CI [0.206, 0.415] — the human does ~71 % | ✅ but **must be conditioned on `commit_height_residual`** (D2-6); vertical axis is confounded and **not interpretable** |
| split vs displacement | **+0.144 per 100 mm** of \|δ\| | ✅ the split is **not a constant** |
| **standoff cancellation** | **36.9 mm** per 231 mm (D1: 141.5) — **3.8× reduction**; lateral **0.2 mm** | ✅ the derived commit's central claim, confirmed. Residual confined to the frozen `reach_offset` axis |
| **orientation** (SO(3) geodesic) | demo correction only **2.7–4.2°**; KMP 2.20° vs `dist` 2.38°, `hold` 3.45° | ⛔ **NEGATIVE (§61)** — stereotyped profile; a no-input time profile lands within **0.15°** |
| **hesitation ratio** (H cell) | demo **0.592** vs calibrated null 1.060; bar was ≤ 0.5 | ⛔ **FAILS (§63)**; genuine sustained pauses show *none*. Metric is **degenerate as a model comparator** — `dist` "passes" at 0.033 |
| **rate ablation** @ 26 Hz | closing-speed arrival advantage **+13.7 → −0.9** pts | ⛔ **COLLAPSES (§62)**. Scoped by the §67 decision to deploy on Vicon |

---

## 7. Take admission QC ⚑ NEW (§86) — the gate that never existed

`experiments/d2_take_qc.py` → `notes/d2/take_qc.json`. **33/290 rejected (11.4 %).**

| metric | rule | anchor | fails |
|---|---|---|---|
| `margin_mm` → `demo_on_face` | ≥ 0 mm | the 50 × 86 mm face, latch reference | 19 (6.6 %) |
| `ca_wait_ms` → `no_lunge` | > 0 | CA-led: hold *then* launch | 15 (5.2 %) |
| `sep_at_ca_launch_mm` → `not_too_late` | ≥ 100 mm | one fixture-offset | 1 (0.3 %) |

⚑ **Contact and coordination failures are largely DISJOINT** — contact-only 12, coordination-only
9, both 5. `on-face %` is a *landing* test and is blind to how the landing was reached.

**Effect** (`d2_qc_effect.py`): training hygiene **KMP +1.1, k-NN 0.0**; bar movement
**demonstration +6.6** vs models +0.9/+0.5. **Apply to training; never quote the filtered test
set.**

---

## 8. Instrument / corpus health — recorded, does not bind on D2

| metric | value | note |
|---|---|---|
| `min_labelled_frac` | **1.000** on all 290 takes | D1 gate 10 bar; passes everywhere |
| `n_stall` | **1 take** corpus-wide, `dt_max` 33.3 ms | D2-9 #9 — sender defect fixed at source; **the repair is NOT applied** |
| `reg_dev_mm` | p90 6.73 mm (D2_02, worst); ≤ 8.0 mm corpus-wide | ⚠️ **read any `reg_dev_mm` as ~2.5× the geometric effect** (§85) — it is the *translation component*, which is origin-dependent |
| contact offset | −48.0 → −54.0 mm per subject | fixture constant; verified on load, never re-derived |
| fixture reproducibility | within-donning **[3.1, 4.1, 3.2] mm**, across **[4.1, 10.4, 5.3] mm** | 8 donnings, D2_01 — **the floor on any per-subject reference** |

---

## 8b. Cross-user — generalization metrics ⚑ NEW (§89)

Scored **leave-one-subject-out** throughout. None of these is a model score against a baseline;
they measure how performance depends on **which bodies are in training**, so they read as shapes
and magnitudes, not pass/fail.

| metric | what it measures | headline | status |
|---|---|---|---|
| **`identity_cost_mm`** | approach RMSE on a LOSO fold **minus** a volume-matched random holdout of the same size | **mean +0.52 mm**; per fold −0.85 → +3.78 (control draw spread 0.50 mm) | **primary cross-user metric.** Meaningless without the volume-matched control — otherwise it is just "less training data" |
| **`cov_ratio`** / **`support_dist_ratio`** | eq.26 covariance and distance-to-support, ÷ the control | 1.16 / 1.23 / 1.43 / **2.63** / **5.31**; both peak on the **two stature extremes** | primary. This is calibrated competence measured across *bodies* |
| **person curve** (`ntrain_curve.json`, `natural`) | on-face %, RMSE, covariance vs number of training bodies *k* | on-face 88.4 → **91.7** → 91.5 → 91.7; **saturates at k = 2** | primary for recruitment. ⚑ **k ≤ 4 by construction — SILENT past four bodies** |
| **person curve** (`volume_matched`) | same, with **take count fixed at 58** | 88.4 → 90.5 → 91.3 → 91.6 | **mandatory companion.** Without it a rising curve is training volume, not bodies |
| **bodies-vs-takes** | the two arms differenced at k = 4 | **bodies +3.19 pts / −2.33 mm; 4× takes +0.17 pts / −0.08 mm** | the recruitment answer: **~19–30× in favour of people over repetitions** |
| **support-distance quintiles** | error and contact by distance-to-support quintile | on-face 96.6 / 100.0 / 98.3 / 89.7 / **74.1 %** | primary shape test. **Smooth and back-loaded** — the whole cost is in the top fifth |
| **identity-cliff residual span** | per-subject mean residual after removing the support-distance trend, vs within-subject scatter | **7.97 mm span < 10.18 mm scatter → NO CLIFF** | primary. *A body costs no more than its queries being off-support* |
| **corpus jackknife** (`ntrain_curve_jackknife.json`) | rebuild the whole curve with each body dropped | **shape robust** (4/5 flatten by k = 2); **level spans 7.76 pts**; dropping D2_05 → **97.0 %** | primary robustness check on the curve. ⚠ **Bounds composition-dependence DOWNWARD only** — every sub-corpus is smaller than the real one |
| per-subject covariate ρ | body geometry → fold performance | best **ρ = ±0.90, exact p = 0.083** | ⛔ **NOT IDENTIFIED at n = 5** — covariates are rank-collinear (max \|ρ\| = 0.90). Report as a hypothesis for subjects 6–10, never a finding |

**⚑ CITE FROM THE SHEET, NOT FROM MEMORY: `notes/d2/D2_cross_user_tables.png` / `.pdf`** (T1
unseen-body cost, T2 person curve **with the k-NN column**, T3 bodies-vs-takes, T4 mechanism +
cliff test), plus the three-panel figure `notes/d2/D2_cross_user.png` / `.pdf`. Both render from
the gated artifacts — regenerate, never hand-edit.

**⚑ THE ACCURACY ROWS IN THIS FAMILY ARE A FRAMING RESULT, NOT A KMP RESULT (§89.5).** A k-NN at
k = 100 tracks the KMP at every point on the person curve (−0.5 → +1.7 pts, McNemar p = 0.122).
**The KMP-specific cross-user metric is `cov_ratio`** — eq.26 rises 2.63× / 5.31× on the stature
extremes and never drops below amplification 1 on any fold, while both k-NN proxies do (§70).

**Five rules specific to this family:**

1. ⚑ **Draw the saturation null WITHIN fold.** The pooled spread across draws at k = 3 is
   **10.9 points** and is dominated by *which body is being tested* (D2_05 sits ~25 points below
   the rest at every k), not by which bodies train. The within-fold spread is **0.95**. Using the
   pooled one makes every step look saturated trivially. §77's pattern.
2. ⚑ **At n = 5 use an EXACT permutation test (120 orderings, floor p = 0.017) plus a
   jackknife** — an asymptotic p reports confident nonsense, and one body can carry an entire
   ordering.
3. ⚑ **The demonstration is the control.** It is not fitted, so a covariate that orders it is
   ordering the **corpus**, not the estimator. Head height orders the model at ρ = −0.90 but the
   de-tautologised target (model minus demonstration) only at −0.40, fragile.
4. ⚑ **Never quote the saturation without D2_05 attached — and this is now MEASURED, not argued
   (§89.6).** The curve is flat because four of five subjects are at 93–100 % from a *single*
   training body and the fifth is never rescued (64.2 → 71.8 → 70.3 → 67.2). The corpus jackknife
   prices it: the k = 3 plateau **spans 7.76 points**, and **dropping D2_05 puts it at 97.0 %**
   against 89.2–91.4 for every other drop. *Absence of a stressor plus failure on the one real
   stressor is not a generalization result.*
5. ⚑ **Do not extrapolate the early rise.** On the full curve, continuing the *mean* step
   over-predicts k = 4 by 1.29 pts (outside the 0.95 within-fold spread); continuing the *last*
   step lands inside it. Optimism about what more bodies buy is the error this curve punishes.

---

## 9. The rules that travel with these numbers

1. **§78 — offline numbers are a proxy.** Every metric here scores *fidelity to a July
   demonstration*. The object is a robot that meets a stranger's fist in a way that works for
   them. **When numbers are comparable, do not decide on decimal places** — decide on
   smoothness, predictability, competence awareness, failure behaviour.
2. **No absolute pass/fail exists yet.** Positional task tolerance is unmeasured, so **D2
   gates are margins over baselines, not millimetre bars.** It remains the top blocker.
3. **Every headline is on the approach window**, with `frac_err` as companion.
4. **The KMP and the k-NN are not separated by any accuracy metric** (McNemar p = 0.122,
   263/290 agree). The separation is smoothness, creep and calibrated uncertainty.
5. **`dist` is separated decisively** — misses the prop on **27.2 %** of bumps, on **every
   fold**. That is a capability gap, not a margin.
