# D3 session handover — 2026-09-04 (evening; supersedes the afternoon version)

> ⛔ **AMENDED 2026-09-05 — §4's "what is open" is now WRONG in one important way.**
> It says nothing offline is blocked. **The arrival family is blocked**: scored on the re-cut the
> **demonstration** fails arrival on **21 %** of takes (`arrives` 79.06, `arr∧face` 74.06) while
> gate G1 proves an F/T impulse on **280/280** non-abort takes. The gap metric is a **1-D
> projection** onto the closing axis while the fixture offset is **57–58 mm perpendicular** to it
> — so the bar rides on a ~66 mm **behavioural** lever (D2 §84). Failures are a **threshold**
> (median 6.5 mm short, no bimodality), not a miss. Evidence:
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
> `notes/d3/demo_arrival_audit_recut.json`. ⛔ **`arr∧face` is the PRIMARY metric (§125) and is
> suspended until this is settled** — which reaches §121.4 and §125. ⚑ `on-face %` is unaffected
> (90.0 → 91.25) but is **blind to arrival** (§90.6), which is what makes the models appear to
> beat the human.

**Read this, then `kmp_development_D3.md` §127 (the durable record).**
Nothing here is a result; results live in §127 and in `notes/d3/*_recut.json`.

---

## 1. Status in one line

⚑ **THE DEFINITIVE RE-RUN IS DONE. All 8 gates pass. Nothing is running. No offline work is
blocked.** The strict pool is built, everything is re-fitted on it, and the terminal-velocity
defect has been characterised down to a physical description.

---

## 2. What ran, and what it cost

`experiments/d3_rerun_all.sh --slots 14`, **19:27 → 20:37 (1 h 10 m)**, on a dedicated laptop.

* Stage 0 pool **309/352 admitted (12.2 %), train 288** — the strict FOUR-gate pool.
* 29 stage-1 artifacts, LOSO re-fit 692 s, figures, gates. **ALL 8 GATES PASS.**
* Peak worker RSS **738 MB** against a 4 GB per-job ceiling; nothing OOM-killed. 14 slots was
  the right number — ~8.4 GB of 11 GB, two cores spare.
* Then five follow-ups (§127.17–§127.20), all cheap, all gated.

⚠ **`admission_recut.json` is STALE and deliberately not regenerated** — `d3_admission` has no
module-level `load_d3`, so `d3_recut_rerun.py` refused to patch it (same as `d3_lowdata_cell`).
⛔ **Nothing reads it**; every consumer goes through `d3_admission.sets()`, which opened the live
pool. No fit or score used a stale split. It needs its own harness.

---

## 3. THE RESULT — the models were indicted, then the charge was re-worded

**Your pre-registered prediction failed.** Removing the five "arrive-then-reverse" takes from
training did **not** fix terminal velocity. Two independent cleanings have now failed, so the
retreat is **intrinsic to the map, not taught by those takes**.

Both stop-and-look controls came back clean — `hold` RMSE **52.11 → 52.11** and the
demonstration's on-face **91.2 → 91.2** — so the gate did what it claimed and nothing more.

⛔ **The RMSE fall is the WINDOW shortening, not the model improving:** the null gained 13.3 mm
against the KMP's 3.9, so the margin over doing nothing **shrank 9.4 mm**, and `frac_err` went
the wrong way.

**Then four follow-ups changed what the defect IS:**

| § | finding |
|---|---|
| §127.18 | Conditioning `v*` on ARRIVAL makes it **worse** on every arm — the retreat is real and concentrated in takes that arrive. The lag-artifact hypothesis is **falsified** |
| §127.19 | It is a **PHASE** fault: every model's `v_peak` **exceeds** the human's while survival (`v*`/`v_peak`) is **negative**. The human contacts at **97.9 %** of its own peak |
| §127.20 | ⚑ But "arrives retreating" was **overstated**. Physically it is **"peaks ~58 ms early, eases back ~6 mm"**. Only ~2 % of takes finish >250 ms early — the same rate as the demonstration |
| §127.17 | `phase_eval.json` cross-cut contamination in `d3_knn_k_sweep`; fixed, gate now 0.0 |

⚑ **METRIC CHANGE, and it is the main carry-forward:** **`apex_lead_ms` + `backoff_mm` are now
PRIMARY**; `survival` is the mechanism statistic; **`v_star` is DEMOTED to continuity with §92**.
It is not wrong, it is **unreadable alone** — the same status `pos@contact` earned in §79/§87.

⚑ **Free validation of the contact cut, from a channel the cut does not use:** the
demonstration's apex lead has a **p90 of 0.0 ms** (was **258.7** under the old cut). The cut keys
on F/T and the FIST; this is measured on the **EE**. The old cut was landing after the bump, now
confirmed a second independent way.

---

## 4. What is open

### Blocking anything further offline
⚠ **`apex_lead_ms` and `survival` have NO measured order floor.** The conjunction's floor is
**8.33 median / 16.67 max pts**, so this is not a formality. §1b of
`W_TERMINAL_PHASE_WORK_ORDER.md` makes the training-order permutation mandatory **before either
new metric is quoted at all**.

### Queued, pre-registered, NOT started
`W_TERMINAL_PHASE_WORK_ORDER.md` — **Arm C** phase-aligned reference construction (attacks the
phase-misaligned-averaging mechanism at source) and **Arm D** terminal-region-only local-linear
(the boundary-bias control §96 never ran *at the boundary*). Frozen hypotheses, gates, controls
and kill criteria. ⚑ **C's admissibility rests on one distinction that must be stated in the
write-up: a phase-aligned REFERENCE is a training-time choice; the deployed query stays
instantaneous `[sep, closing]`.** No phase enters the input, so §32 and zero-enrollment hold.

### ⚑ OUTRANKS BOTH ARMS
**The hardware check** — `notes/HARDWARE_CHECKS_FIRST_HOUR.md` (b). Every number here is
**COMMANDED, not executed**. If a compliant arm does not perform a 6 mm commanded ease-off, this
is a **disclosure, not a defect**, and C/D would be optimising something the robot never does.
**One lab hour beats two modelling runs. Spend it first.**

### Known limits that do not go away
* The **middle leg** was declined (§127.14). For the **6** sub-8-subject comparators
  (`kmp_w5`, `ref_construction`, `contact_annotation`, `cross_corpus`, `instrument_check`,
  `overshoot_closing`) a shipped→re-cut delta confounds the cut with corpus growth — **no
  sentence may say "the cut caused X" about them.** The other 23 are 8-subject and safe.
* `never_arrives` **0.550** is a NEW REFERENCE — quote it, never difference it (§82).
* The batch still has a **dependency-ordering hazard** (§127.17): scripts that read another
  script's artifact ran concurrently with it. Needs a stage, not just a redirect.

---

## 5. Method rules earned tonight (worth more than any single number)

1. ⚑ **A code change verified on one call site is not verified on the others.** §127.12's
   builder promotion was validated through `d3_loso`'s two-arm gate — which is exactly why the
   unvalidated sibling (`d3_cross_corpus`, `NameError: KMP_KW`) went unnoticed. An AST sweep for
   unbound names across the batch found it and nothing else; run that after any cross-module
   promotion.
2. ⚑ **A gate is worth most against the mistake its author was already warned about.** The apex
   script was first launched **directly** instead of through `d3_recut_rerun.py`, silently using
   the un-recut loader and the old three-gate pool — §127.11's trap, entered an hour after being
   written down. It produced plausible wrong numbers. **The reproduction gate caught it at
   8.7e+01; nothing else would have.**
3. ⚑ **Compare each field at the precision it is STORED at.** A `round(x, 3)` field fails an
   exact gate by 5e-4; a blanket tolerance would let a real trajectory difference hide behind it.
   Gates are now per-field.
4. ⚑ **Grep the string, then confirm it is a real `open()`.** Three apparent consumers of
   `phase_eval.json` were one.
5. ⚑ **Arrival and terminal velocity are TRADED, not co-purchased.** The gap input most improves
   arrival and is worst on terminal velocity among takes that arrive. "The gap helps" and "the
   gap hurts" are both true; neither is quotable without naming the metric.
