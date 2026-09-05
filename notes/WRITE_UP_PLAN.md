# The write-up — claims, evidence, and the caveats that must travel with each

**Written 2026-08-19, after W12 (`kmp_development.md` §95). All offline work is closed.**
This is the plan of record for the mid-September submission. It is organised **by claim**
rather than by section, because this project's recurring failure mode is not a wrong number —
it is a **correct number quoted without the scope that makes it true** (§77, now twenty-one
instances).

> # ⛔ RE-CUT AMENDMENT BANNER (2026-09-04/05) — READ THIS ONE FIRST
>
> **A data-definition change has landed since every banner below, and it moves numbers rather
> than wording (§127).** The shipped contact cut was landing **after** the bump (34 % of admitted
> bumps carried > 200 ms of post-contact frames, violating D2-9 #11); it is replaced by the frozen
> `t = min(t_FT_onset, t_fist_deepest)`, and a **fourth admission gate** removed five training
> takes that arrive then withdraw 29–77 mm. Pool **309/352 admitted, train 288**; everything
> re-fitted as `notes/d3/*_recut.json`, all 8 gates pass.
>
> **Three consequences for this plan, in order of how much they change what may be written.**
>
> 1. ⛔ **DO NOT WRITE AN RMSE IMPROVEMENT.** Approach RMSE falls 25.09 → 21.20 mm, but the
>    **null** `hold` gained **13.3 mm** against the KMP's 3.9 — the margin over doing nothing
>    **shrank 9.4 mm** — and `frac_err`, which is immune to hold dilution, moved the **wrong way**
>    (0.402 → 0.420). The fall is the **scoring window shortening**, not the model improving.
> 2. ⚑ **THE TERMINAL-VELOCITY CLAIM IS RE-WORDED, NOT WITHDRAWN.** The demonstration is
>    **exonerated** (it contacts at **97.9 %** of its own peak speed and retreats on **0.3 %** of
>    takes, against 27.8 % under the retired cut) and the models are indicted harder — but
>    *"arrives retreating"* was **overstated**. The honest physical description is **"peaks ~58 ms
>    early, eases back ~6 mm"** (§127.20); only ~2 % of takes finish > 250 ms early, the same rate
>    as the human. ⚑ **METRIC CHANGE: `apex_lead_ms` + `backoff_mm` are PRIMARY and are quoted
>    ONLY as a pair; `survival` is the mechanism statistic; `v_star` is DEMOTED to continuity with
>    §92.** ⚠ Neither new metric has a measured **order floor** yet — mandatory before either is
>    quoted (`W_TERMINAL_PHASE_WORK_ORDER.md` §1b).
> 3. ⛔ **THE ARRIVAL FAMILY IS UNDER AUDIT AND MUST NOT BE WRITTEN UP (2026-09-05).** Scored on
>    the re-cut, the **demonstration itself** fails arrival on **21 %** of takes while
>    `d3_contact_cut` gate G1 proves a real F/T impulse on **280/280** non-abort takes — the two
>    statements are incompatible. `notes/d3/demo_arrival_audit_recut.json` localises the defect:
>    the gap is a **1-D projection** onto the closing axis while the fixture offset is **57–58 mm
>    perpendicular** to it against 2–13 mm along, so the bar rides on the orientation of a ~66 mm
>    lever that D2 §84 established is **behavioural**. Failures are a threshold (median 6.5 mm
>    short, no bimodality), not a miss. **This suspends `arr∧face` — currently the PRIMARY metric
>    (§125) — and with it §121.4's "selection beats volume" figures and §125's person curve.**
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
>    ⚑ `on-face %` is **unaffected** (90.0 → 91.25 across the cut) and remains quotable, but ⛔ it
>    is **blind to arrival** (§90.6), which is why the models appear to beat the human on it.
>
> ⚑ **`never_arrives` 0.550 is a NEW REFERENCE — quote it, never difference it (§82).**
> ⚑ For the **six** sub-8-subject comparators a shipped→re-cut delta **confounds the cut with
> corpus growth** (the middle leg was declined, §127.14): **no sentence may say "the cut caused X"**
> about `kmp_w5`, `ref_construction`, `contact_annotation`, `cross_corpus`, `instrument_check` or
> `overshoot_closing`.
> ⛔ **"All offline work is closed" (first line of this plan) is NO LONGER TRUE** — two
> pre-registered arms are queued and unstarted, and **both are outranked by the hardware check**:
> every number here is **COMMANDED, not executed**.

> # ⚑ D3 AMENDMENT BANNER (2026-08-26) — READ BEFORE USING ANY ROW BELOW
>
> **This plan was written on D2 and has not been rewritten for D3.** An **8-subject D3 corpus**
> has since been captured and fully evaluated (**§99–§114**), and a gated deployment package
> shipped (**§115**). Most rows below survive; **three do not**, and one of them is section 3's
> central claim. ⛔ **A full re-plan against D3 is outstanding work and this banner is not a
> substitute for it.**
>
> ⚑ **W-LOWDATA AMENDMENT (2026-09-01) — the estimator claim is now BOUNDED, and this helps the
> plan rather than hurting it.** §120–§121 ran the KMP-vs-k-NN comparison from **253 demonstrations
> down to 3**, within-person and cross-person, with an **oracle `k`** for the baseline: **36 cells,
> the KMP never ahead beyond a floor.** ⛔ **So no row below may claim, or imply, that the
> estimator earns its place at low data** — the standing objection *"but it would win with less
> data"* is now measured and answered, in the negative. ✅ **What the plan GAINS is a scope
> statement that closes the range:** the contribution is the **framing** — commit-relative output,
> derived commit, zero enrollment — **at every training volume this corpus can reach**, which is
> stronger than the same claim made only at full volume. ⚑ **And a new, directly reportable
> capture-design result for the paper: 14 takes chosen at the design bounds (5.5 % of the corpus)
> reach `arr∧face` 87.5 against 89.1 for all 253, matching the human demonstration's own 86.9 —
> selection beats volume, and beats estimator choice ~2× at 3–5 takes.**
> **Standalone read: `notes/d3/D3_LOWDATA_REPORT.md`.**
>
> ⛔ **REPORTING SCOPE (2026-08-28) — ETHICS APPROVAL COVERS D3; D2 IS NOT REPORTABLE.**
> D2 may inform decisions inside the workspace and **must not appear in the paper** — not as a
> robustness column, a footnote, or a "we also checked". A **consent constraint**, not a
> strength-of-evidence judgement. ⚑ **This plan was written ON D2**, so every row below needs an
> audit for claims whose truth depends on a D2 number: rewrite D3-only, or drop. Two known
> exposures: **§113** (a D2↔D3 transfer study end to end) and **§117.7** (already marked NOT
> REPORTABLE). ⚑ Where a D3 result is *contrasted* with D2 — e.g. the §70 amplification gate —
> **the D3-internal diagnosis (§110) is the argument**, and "but it worked on D2" comes out.
>
> | | |
> |---|---|
> | ⛔ **§3 — "calibrated uncertainty, and ONLY that"** | **§70's amplification gate does NOT replicate on D3.** See the amendment inside §3 |
> | ⛔ **`never_arrives`** | **RETIRED on D3** (§111.1). Remove it wherever it appears |
> | ⚠ **§92 terminal velocity** | replicates on the median, but ⚑ **the advancing fraction went 8 % → ~50 %** (§112). ⚑ **Never quote the median without the advancing fraction** |
> | ⚑ **new: condition on stature** | §101.2's fourth leg is withdrawn (§114); **any accommodation analysis on D3 must condition on stature** |
> | ⚑ **new: the phase/gap input is CLOSED, nothing adopted** | §116–§117. `P0 [sep, closing]` remains the input. ⛔ **Do not write that a proximity input was adopted or that ×0.5 is an operating point** — the scale is **not identified at n = 8** (§117.5) |
> | ⛔ **`never_arrives` — apply §111.1's PER-FOLD order floor** | it is not simply "retired": its floor is **heterogeneous** (20.51 pts on P4, 0.00 on three folds). Quote only folds that clear their own floor, with the floor attached |
> | ⛔ **`arr ∧ face` has NO measured order floor** | it is a conjunction containing `never_arrives`. Either measure it or do not read per-fold deltas from it (§117.1) |
> | ⚑ **§70 amplification: say WHY it fails on D3** | §117.4 — **all three** uncertainty channels fail on overlapping bodies, while the same code passes **0/5 below 1 on D2**. It prices the **corpus**, not the estimator. The §3 amendment above should cite this rather than reading as an unexplained non-replication |
> | ⚑ **new: the order floor** | permuting the **training order alone** moves results **4.67 mm / 6.8 pts** (§100.2). **Measure it before reading any fold-level difference** |
> | ✅ **§98.3's taller-face route** | **run and answered** (§111.2): a taller face buys the **demonstration** +8.1 pts and the **model** +1.6 — ⚑ it helps the **human**, not the model |
> | ✅ **transfer** | **survives both ways** at matched volume (§113). ⛔ But §100.3's "+17 over the k-NN" **does not survive**; **+53 pts over `dist`** does, on every draw |

**How to use it.** For every claim: the sentence to write, the artifact it comes from, and the
**sentence that must not be written**. If a paragraph in the draft has no row here, it is
either unsupported or it is background.

---

## 0. The one-paragraph honest characterisation — write this first, then defend it

> **A method for producing physically plausible contact interactions with unseen people, with
> calibrated competence awareness — not a state-of-the-art trajectory predictor.**

Everything below either supports that sentence or is a limitation of it. **The claim ceiling is
a feasibility-plus-methodology result on five bodies**, and the paper is stronger for saying so
than for being caught at it: two parties converge and the human closes the residual through
their own loop, so being 1 mm closer to a July demonstration is worth little, while being
smooth and knowing when you are out of your depth is worth a lot (§76, §78).

---

## 1. HEADLINE CLAIM — the commit-relative framing is what enables cross-user transfer

**This is the paper's spine and it is now a measurement, not an assertion.**

| write | from | do NOT write |
|---|---|---|
| A 3×3 input × output frame ablation within one corpus shows the effect localises **almost entirely on the output side**: output-frame spread **40.6 mm**, input-frame spread **3.1 mm** — **14×** | §90, `frame_ablation.json`, 594 fits, F1 gate 20/20 per fold | "the input frame doesn't matter" — it matters 3.1 mm, which is not nothing |
| **Cancelling stance and normalising bodies are different properties, and only the commit frame does both** | §90.5 | — |
| Holding out an entire body costs **+0.52 mm** against a volume-matched control (per fold −0.85 → +3.78, control draw spread 0.50) | §89.1, `loso.json` | "no cost" — two folds beat the control, three don't |
| **No identity cliff**: per-subject residual span **7.97 mm** against within-subject scatter **10.18 mm**, after removing the support-distance trend | §89.3 | "body geometry doesn't matter" — it matters *through* distance-to-support |
| Error is smooth and **back-loaded** in distance-to-support: on-face 96.6 / 100.0 / 98.3 / 89.7 / **74.1 %** by quintile | §89.3 | — |

⚑ **Three caveats that must appear in the same subsection, not in a limitations section at the
end.** A reviewer finds all three in minutes:

1. **On D2 the frame and the derived commit are ONE mechanism and cannot be separated** (§90).
   The corpus has no arm where the commit is fixed and the frame varies. Say it.
2. **This is a result about the FRAMING, not about the KMP.** A k-NN at k=100 tracks the KMP at
   every point on the person curve (−0.5 → +1.7 pts; McNemar **p = 0.122**) (§89.5).
3. **The volume-matched control is what licenses the claim.** Without it, "an unseen body costs
   little" is a statement about training volume (§37, §89.1).

---

## 2. THE RECRUITMENT RESULT — bodies buy, takes do not

| write | from | do NOT write |
|---|---|---|
| At fixed 58 takes, going 1 → 4 bodies buys **+3.19 pts / −2.33 mm / cov −0.182**; going 58 → 232 takes at 4 bodies buys **+0.17 / −0.08 / −0.022**. **~19–31× in favour of people over repetitions** | §89.2, `ntrain_curve.json`, both arms | — |
| The curve is flat from **k = 2** | §89.2 | ⛔ **"performance saturates at two bodies, so recruitment is done."** |

⚑ **NEVER quote the saturation without D2_05 attached.** The curve is flat because **four of
five subjects sit at 93–100 % from a single training body and the fifth is never rescued**
(64.2 → 71.8 → 70.3 → **67.2**). The corpus jackknife prices it: dropping D2_05 puts the k = 3
plateau at **97.0 %** against 89.2–91.4 for every other drop, a **7.76-point** span (§89.6).
**The project's own standing rule binds verbatim: absence of a stressor plus failure on the one
real stressor is not a generalization result.**

**Recruit to BREAK the collinearity, not to span stature** (§89.3): at n = 5 head height, own α,
preferred bump height and commit-height residual are the **same ordering** (max |ρ| = 0.90,
exact permutation floor p = 0.017, best observed 0.083) — **not identified**. A tall subject
with a low preferred bump height is worth more than three more average bodies.

---

## 3. THE KMP-SPECIFIC CLAIM — ⛔ AMENDED 2026-08-26, and the D2 form must not be written

⚑ **This section changed twice in three days, then a third time on D3, and the D3 change is the
one that matters.** §75 restored the KMP's behavioural wins by scoring the **gated** KMP against
an **ungated** k-NN; §91 applied the gate to every arm and **withdrew them**, leaving calibrated
uncertainty as the only KMP-specific claim. **§110 then tested that claim on eight bodies and it
did not replicate.**

### ⛔ What §110 found, and it is a contribution-level change

| | |
|---|---|
| median amplification (uncertainty rise ÷ error rise) | **0.660**, below 1 on **5 of 8** folds |
| the failing fold | **P5 — the only genuinely hard body**, and ⚑ **its covariance went DOWN** (AMP 0.53, in **both** reference arms) |
| where the chain breaks | the **second** link: eq26 ↔ support **ρ = +0.93**; support ↔ error **ρ = +0.24** |

⚑ **eq.26 is a faithful DISTANCE-TO-SUPPORT METER. On D3, support no longer predicts error.**
⛔ **§70 was a property of a CORPUS, not of eq.26.**

### What may still be written, narrowly

| write | from |
|---|---|
| The predictive covariance **tracks distance to support faithfully across eight unseen bodies** (ρ = +0.93) — the model knows when a query is unlike anything it was trained on | §110 |
| Usable operating point on D2: **79.7 % detection at 10 % false alarms** — ⚑ **state the corpus** | §71 |
| *On an unfamiliar body the accuracy is matched by a simpler estimator; the self-knowledge is not* | §89.5 — ⚑ **D2 only**, and it must now travel with §110 |

### ⛔ What must NOT be written

* ⛔ **"the covariance rises where the error rises"** / any amplification-gate framing. **It does
  not, on D3, on 5 of 8 folds** — including the one body where it would have mattered.
* ⛔ **"calibrated competence awareness"** as an unqualified transferable property. The honest
  form is **competence awareness about SUPPORT, not about ERROR** — which is a real and useful
  property, and a **narrower** one than the D2 draft claims.
* ⛔ **The covariance as an abort detector.** 1.34×, above 1 on 59 % of takes (§109) — the retreat
  region is **thinly supported, not unsupported**.

⚑ **This is §77's shape at the level of a contribution, not a metric:** the number was right, the
**scope** was one corpus. It is also the strongest argument in the paper for why the D3 capture
was worth doing — *a claim that survives a second corpus is a different object from one that has
only ever been measured on the corpus that generated it.* **Write it that way rather than burying
it.**

**What must be withdrawn from any earlier draft:**

* ⛔ `hold_drift_mm` (creep) — **non-discriminating**. Gated, every arm is **0.00** (§91).
* ⛔ launch timing — gated, the **k-NN is better** (−25.0 vs −33.3 ms) (§91).
* ⛔ smoothness — **WITHDRAWN ON D3 (§129.2), not merely narrowed.** The D2 reading below is
  retained for provenance: on D2 it survived as a *direction* only (swept over the same `k`
  grid, `k=2000` is **11 % smoother for +0.08 mm** of RMSE, inside the 0.5 mm noise floor,
  §91). ⚑ **On D3 it does not survive at all.** Once `arr∧face`'s order floor is measured
  properly (3.59 → **8.33 pts**, §128.9), `knn k=6400` enters the pre-registered
  matched-accuracy set and is smoother than the KMP at **both** rates — **62.1 vs 139.8**
  @60 Hz and **1845.3 vs 5824.2** @240 Hz, two arms clearing it (k=3200, 6400).
  ⚑ **A LARGER floor is what withdrew the claim** — admitting more uncertainty about
  accuracy admitted a far smoother arm. ⚠ **Quote it with the on-face column attached:** the
  criterion excludes `on-face %`, where k=6400 is **80.9 vs 95.3**, 14.4 pts and ~2.9× its
  own floor — resolvably worse. "Matched accuracy" is criterion-dependent (§94, §90.6).
  ⛔ **Consequence: contribution 3 rests on §110's narrow support self-report ALONE.**
  The demonstration remains far smoother than every arm (24.2 / 828.9) — the honest framing
  is *both estimators are rough and one is less so*, never *the KMP is smooth*.
* ⛔ "the learned KMP beats non-learned alternatives" — it beats `dist`, and `dist` is
  **near-optimal for its class** (within 0.6 % of the irreducible 1-D bound, §68), so the margin
  measures *what a scalar-keyed lookup cannot do*, not what learning buys.

---

## 4. THE CONTACT RESULT — score against the prop face, and lead with the decomposition

| write | from | do NOT write |
|---|---|---|
| Contact is a **hit/miss against a physical 50 × 86 mm rectangle**, with a per-subject reference measured from 46 independent contact latches | §80, §81 | — |
| **on-face %: demonstration 93.4, KMP (gated) 91.7, k-NN 92.1, `dist` 72.8, `hold` 9.7** | §81, `prop_face.json` (latch reference) | — |
| `dist` misses the prop on **more than one bump in four, on every fold** — a capability gap, not a margin | §81 | "the KMP beats the k-NN" — 7 vs 8 discordant takes |
| **62–69 % of `pos@contact` was never placement**; decomposed, placement is a **tie** (16.6 vs 16.3 mm) and the KMP's deficit is entirely on the **closing axis** | §87 | quote `pos@contact` as a placement metric |
| ⚑ **Every miss is vertical** (lateral 0.0–0.3 %) — the face is ±43 mm laterally, ±25 mm vertically. **A taller prop face buys more than a better estimator** | §81 | — |

**Robustness to state:** the two independent references differ by 5–14 mm in-face yet the
demonstration's on-face rate is **93.4 % under both**. At 15 mm fist dilation the demonstration
is **100.0 %** — end-to-end validation of face geometry, reference and axis convention.

---

## 5. THE LIMITATION THAT MUST BE DISCLOSED, NOT BURIED — the arm arrives stopped

⚑ **Write this. A reviewer who watches a video will see it, and it is better owned than found.**

| write | from |
|---|---|
| At the meeting instant the commanded arm is **essentially stopped**: `v*` **+0.009 m/s** against the demonstration's **+0.160**, stalled on **50 %** of takes and retreating on **42 %** | §92, `contact_velocity.json` |
| It is a **phase** fault, not a weak map: the arm carries **1.32×** the demonstration's peak speed and spends it early, reaching maximum extension before contact and backing off (2.79 mm median, > 2 mm on 55 % of takes vs the demonstration's 11 %) | §92 |
| The robot supplies **44 %** of the demonstrated 0.368 m/s closing rate, so what is withdrawn is substantial | §92 |
| The demonstration itself does **not** stop — it advances **12.5 mm in its final 80 ms** and drives into contact on **95 %** of clean takes | §92.5, §93.1 |
| **A better estimator does not fix it — the k-NN is worse** (backs off 5.47 mm) | §92 |

**And the fix was tried and is not adoptable** — this is what makes the limitation publishable
rather than embarrassing:

* The **input spec is not the bottleneck**: conditional mean of terminal velocity on
  `[|sep|, closing]` is **+0.153 m/s**, the demonstrated value (§93.2).
* A rate-parameterised output buys **63 %** of the demonstrated terminal velocity, eliminates
  the back-off, and is **4× smoother** (jerk 4.38× → 1.15×) — at **18.2 points of on-face %**,
  and the whole family tops out at **83.1 %** against the shipped 91.0 % (§94).
* ⛔ **And it fails the covariance gate** — amplification **0.59** on D2_01, i.e. it reports
  itself *more confident* where it should be most cautious (§95). **So the trade-off is
  measured, the frontier is drawn, and the arm is not adoptable on this evidence.**

⚑ **And branch B was tried too, so the limitation is CHARACTERISED rather than merely
reported** (§96). Three mechanically unrelated interventions were run on the position output:

| intervention | terminal velocity | on-face % |
|---|---|---|
| **narrower kernel** (`kh`×2…×16) | ⛔ **falls** (+0.009 → −0.001) | 91.0 → 83.4 |
| **local-linear** position field | +0.038 (best at any cost) | ⛔ **74.8** (47 takes lost, 0 gained) |
| **causal progress input** | +0.027, back-off 2.79 → 2.05 mm | 89.0 (−2.1) |

**This is the sentence the paper should carry:** *a conditional-mean estimator commanded in
position cannot deliver the demonstrated terminal velocity without surrendering contact
placement — shown across three independent interventions, and inherited by every estimator in
the comparison (k-NN stalls on 44.8 % of takes, `dist` on 65.2 %).* **The best arm that holds
placement reaches 17 % of the demonstrated terminal velocity; the best at any cost reaches 24 %
and destroys placement.**

**The named mechanism, and it is MEASURED (§97), not asserted:** averaging over demonstrations
that arrive at slightly different moments flattens the terminal gradient. `E[v|s]` =
**+0.153 m/s** but `∇E[p|s]·ṡ` = **+0.009** — *the derivative of the regression is not the
regression of the derivative.* A dose–response on training-set arrival jitter confirms it:
cutting the spread 30.2 → 14.5 mm raises `v*` monotonically (+0.0319 / +0.0249 / +0.0193 against
volume-matched controls, outside their draw range at every level).

⚠️ **Quote the bound with it: jitter explains at most ~54 %.** Linear extrapolation to zero
jitter reaches +0.087 against the demonstration's +0.160, and §89.6 showed such extrapolations
over-predict. **The residue is not identified — say so.** And ⛔ **the jitter-filtered arm is
worse on approach RMSE at every level; it is a probe, never a configuration.**

**Frame it as the paper's own honest boundary:** *the system meets the person in the right place
and arrives without momentum; we measured what it would cost to fix that, across two families
and four interventions, and every route costs either contact placement or the calibrated
uncertainty we are claiming.* That is a contribution, not a defect.

### 5b. ⚑ AND WRITE THE TRADE THREE-BRANCHED, NOT HEDGED (§98)

**Two things must be said in the same breath as the trade-off, or the limitation reads as a
choice rather than as a research direction.**

**First, name the currency.** ⚑ **The cost is NOT millimetres.** Across the α family the
placement metrics barely move and approach RMSE **improves** (pure rate: 20.97 → **20.61 mm**,
4× smoother) — the cost is **18.3 points of `on-face %`, i.e. 53 discrete contact misses out of
290**. Write it that way. *Reading `pos@contact` alone would have adopted the worse system*, and
that is §94.4's rule in its sharpest available form.

**Second, name what would recover it.** The 18.3 points are measured with a **frozen partner**
and a **fixed 50 × 86 mm face**; neither holds live. Three distinct routes, named and committed
to none:

| route | why it is live | what settles it |
|---|---|---|
| **the human's own loop** — they do ~71 % of the accommodating (§72) | ⚠ but `on-face %` is built **in-plane** (§87), so this is *placement*, not §79's "aligned but short" 49 % — **do not transfer that result** | live trial (`LIVE_TRIAL_PROTOCOL.md`, terminal-velocity fork) |
| **tolerance wider than the face** | unmeasured; still the top blocker | `POSITIONAL_TOLERANCE_PROTOCOL.md`, ~1 day, no robot |
| ⚑ **a taller contact face** — §81: **every miss is vertical**, face is ±43 mm lateral but only **±25 mm vertical** | if the α arms' *extra* misses are vertical too, much of the cost is a **fixture** property, not a model one | cheap offline check on cached margins — **parked for the next corpus, pre-register it** |

**The sentence to write:** *the offline trade costs contact placement; three distinct routes
could recover it — the human's own loop, task tolerance wider than our fixture, or a taller
contact face — and we name what would decide each.* ⛔ **Do not write** *"we chose placement over
velocity"* — it is weaker and less true. **And do not write that a faster meet reads better;
nobody has measured it, which is exactly why §92 is a disclosure.**

---

## 6. WHAT THE CORPUS CANNOT SUPPORT — put these in scope conditions, in these words

* **Robustness to where the human starts.** Start location is still a tube; δ moved the *offer*,
  not the hand's origin (D2-7 #4).
* **Bearing separable from displacement.** Confounded **by design**, because the cued ±45°
  azimuth grid was built, run and **measured geometrically impossible** (L45 → −8.6°,
  R45 → −14.4°). Report the joint effect and say which two readings it admits.
* **Any deployment-tolerability claim.** Positional task tolerance is **still unmeasured**, so
  **every D2 gate is a margin over a baseline, never a millimetre bar.**
* **Timing tighter than ~25 ms.** The mocap↔robot offset is +26.6 ms, measured on **one**
  subject (D2-5).
* **The timing contribution at deployment sensing rates.** At a simulated 26 Hz the closing-speed
  arrival advantage goes **+13.7 → −0.9 points** (§62). Scoped by the decision to deploy on
  Vicon; **lead the seam's case with placement, not timing.**
* **Facing / yaw cancellation.** Untested on two corpora (open item 23).
* **Cross-subject anything at n = 5 with confidence.** Five is where LOSO becomes possible;
  eight to ten is where it becomes a claim.

---

## 7. ⚑ THE STATISTICAL-HYGIENE PARAGRAPH — write it, do not wait to be asked

The corpus is 290 takes and has now carried W1–W12 plus three agenda items and five queue items.
**§92, §93, §94 and §95 were added past a declared metric budget and are labelled exploratory in
their own artifacts.** State that. The mitigation is real and should be stated with it: **every
one of them was pre-registered with its thresholds and its uncomfortable outcome frozen in the
output JSON before the run**, and the pre-registration demonstrably did work — **four of six
W11 predictions were falsified**, as was §90's prediction 2, §91's comfortable outcome, and
§93's boundary-bias hypothesis. A reader can check every frozen block in `notes/d2/*.json`.

### ⚑ 7b. THE BASELINE-PARITY PARAGRAPH — a reviewer WILL ask "did you tune your baseline?"

**The k-NN is the paper's strongest comparator and, on several metrics, ahead of the KMP. So the
first thing a sceptical reader checks is whether it was given the same development effort.** Write
the answer explicitly rather than leaving it to be asked (§122, §123):

> The k-NN comparator received every input-side option the KMP received. We swept its neighbourhood
> size `k` over a 14-point grid and report the **best-of-grid** result **per fold** — an oracle in
> the *baseline's* favour. We tested its distance metric (raw versus standardised), its weighting
> (uniform versus inverse-distance), and every input channel developed for the KMP: the progress
> and elapsed-time channels, the closing-velocity weight across four settings, and the closed-loop
> proximity channel across five scales. **None improved on the shipped configuration**, which is
> the same input the KMP uses.

**Sentence to write:** *"the comparison is not an artifact of development effort."*
⛔ **Sentence NOT to write:** *"the k-NN cannot be improved."* Five channels and four metrics were
tested on one corpus; that is evidence of parity, not a proof of optimality.

**Two results from that work are worth a line each in the discussion**, because both are about how
to read an ablation rather than about this system:

* ⚑ **A handicapped control biases in the direction of the effect being tested** (§123.2). Scoring
  the comparator at a `k` that was not its optimum did not merely add noise — correcting it lifted
  the *control* by 1.3 pts and halved the apparent effect.
* ⚑ **Channel-weight sensitivity does not generalise across channels** (§123.3). The velocity
  channel's weight is inert above zero; the proximity channel's spans 19.7 points on the same
  estimator. **Measuring one channel's weight tells you nothing about the next one's.**

**Also state the method rules earned**, because they are a genuine contribution of the process:

1. A suppression rule applied to one arm must be applied to **every** arm before any column is
   read; if it improves every arm to the same value, the metric is non-discriminating (§91).
2. When a comparison has two axes, **both** must be swept over the same grid (§91).
3. A **ratio hides the axis it was normalised on** — report numerator and denominator (§92).
4. Before adopting a geometric model of a body, check **where its tracked point sits** relative
   to the surface being scored (§88).
5. **A metric set validated on one family of models is not thereby validated on another** —
   `pos@contact`, approach RMSE and `on-face %` split in *direction* the moment the output
   parameterisation changed (§94.4).
6. Check **which configuration** a reference table stores before gating against it — gated vs
   ungated broke two consecutive reproduction gates for no real defect (§95).
7. **A volume-matched control needs multiple draws, read against their spread** — §97's first
   run returned the opposite verdict on a single draw per cell.
8. **Put a degenerate cell in every comparison**, where the arms must agree exactly. It is the
   only thing that catches a nuisance variable nobody thought to control (§97).
9. ⚑ **A reproduction gate must assert its own COVERAGE.** A worst-|Δ| of zero over an unstated
   denominator is not a pass — one such gate here agreed perfectly on 14 % of the corpus because
   its join key was unique within a subject but not across them (§123.7).

---

## 8. Figures and tables — all render from gated artifacts, regenerate, never hand-edit

| asset | source | carries |
|---|---|---|
| `notes/d2/D2_cross_user_tables.png` / `.pdf` (T1–T4) | `d2_cross_user_tables.py` | the §89 sheet. **The k-NN column is deliberate** — without it T2 reads as a KMP-specific result, which §89.5 says it is not |
| `notes/d2/D2_cross_user.png` / `.pdf` | `d2_cross_user_figure.py` | person curve, support-distance degradation, cliff test. **No error bars on the curve** — the pooled spread would show fold identity while looking like sampling noise |
| `notes/d2/D2_metrics_headline.png` / `.pdf` | `d2_metrics_figure.py` | **deliberately does not bold a per-row winner** — on the accuracy block that would manufacture a claim McNemar p = 0.122 does not support |
| `notes/d2/metrics_table.csv` / `.md` | `d2_metrics_table.py` | metrics × arms × test conditions |
| **TO RENDER** | — | a §92/§94 figure: the terminal-velocity profile (demonstration advancing 12.5 mm in its final 80 ms against the model's 0.9) and the α frontier with the covariance gate marked as a **hard boundary** |

---

## 9. Reference sheet — the sections to quote, in order

**§72** is the consolidated table, as amended by §74–§95. **§55 is superseded.** Then: §89
(cross-user), §90 (frames), §91 (the fair k-NN), §80/§81 (contact), §87 (decomposition),
§92 (terminal velocity), §94/§95 (the trade-off and why it is not taken), **§96 (branch B — the tension is structural), §97 (the mechanism, measured)**.
`notes/d2/METRICS_INVENTORY.md` carries every metric's **status** — read that column first;
nine metrics have been demoted, retired or scoped since first quoted.
