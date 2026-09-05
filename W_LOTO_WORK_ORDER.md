# W-LOTO — within-participant leave-one-trajectory-out, on the frozen reported set

**Written 2026-09-05, BEFORE the arm is run (Eric's request).** Thresholds, gates, controls
and kill criteria are frozen here. Nothing below may be edited after a result lands;
corrections go in `kmp_development_D3.md` as a new §.

---

## 0. THE FROZEN REPORTED SET (Eric, 2026-09-05) — this is what every D3 table carries

| # | metric | form it is quoted in | why it is admissible |
|---|---|---|---|
| 1 | `rmse_approach_mm` | approach window only | EE-vs-EE |
| 2 | `place_mm` | **signed vert/lat pair**, not the magnitude (§87) | EE-vs-EE in the prop frame — **no reference can move it** |
| 3 | `along_mm` | **an UPPER BOUND on lag**, with `short_pct` attached (§87) | EE-vs-EE; ⛔ never "the lag" |
| 4 | `on-face %` **and** `arr∧face %` | **both**, never one alone (§90.6) | on-face is a landing test blind to arrival |
| 5 | jerk | **60 AND 240 Hz** (§115.1) | ⛔ COMMANDED, not executed (§71, §78) |
| 6 | terminal velocity | **`apex_lead_ms` + `backoff_mm` as a PAIR** (§127.20) | `v_star` is DEMOTED to continuity |

⚑ **Every one of these except the envelope is scored EE-vs-EE**, which is the property
§128 was fought for. ⛔ **`v_star` may appear for continuity but is never a headline**, and
it is never quoted without `v_peak` (§92 — a ratio hides the axis it was normalised on).

---

## 1. What already exists, so this order does not rebuild it

| script | LOTO | subjects | gap |
|---|---|---|---|
| `d3_phase_within.py` | ⛔ **NO — K=5 cell-stratified folds, not leave-one-out** | 8/8 | trains on ~32 takes, LOTO on ~39; scoped to the phase-input frontier; jerk **60 Hz only**; **no `apex_lead_ms`** |
| `d3_kmp.py` (W5) | yes | **1** (P2) | one-subject probe |
| `d3_gap_input.py` | yes | 3, one at a time | declared EXPLORATORY, one subject |

⛔ **No within-participant LOTO exists on D3 AT ALL** — the nearest thing is K-fold, which is
a different estimator of a different quantity. That is this order.

⚑ **BUILT 2026-09-05: `experiments/d3_loto.py`**, a HARNESS over `d3_phase_within` rather than a
new script — it patches exactly three module globals (`cell_folds` → true LOTO, `terminal` →
adds `apex_lead_ms`, `agg` → surfaces the pair) and reuses that script's already-gated arm
machinery, including the closed-loop `gap` arms. ⛔ **KNOWN GAP, declared not discovered:
`d3_phase_within` builds only the 60 Hz window, so jerk in this artifact is 60 Hz ONLY.**
§115.1 requires both rates; the 240 Hz grid is a follow-up. **Never quote its jerk without
"@60 Hz" attached** — the field is renamed `jerk_rms_60hz` and `jerk_rms_240hz` is written as
`null` so no reader can mistake one for the pair.

---

## 2. The arm

**Per participant, leave-one-trajectory-out over that participant's own admitted takes.**
Train on the participant's remaining takes, predict the held-out one, score the frozen set.
Arms: `demonstration` (unfitted control), `kmp P0 [sep,closing]` gated, `knn k=100`,
`dist`, `hold`. Pool of record `notes/d3/take_qc_recut.json`; the frozen contact cut.

⚑ **ARM SET EXTENDED (Eric, 2026-09-05): add the CLOSED-LOOP GAP input as its own arm**
— `gap x1` and `gap x0.5`, the CA↔OA proximity term, scored on the identical folds and the
identical frozen set. It rides along on fits that are already running.

⚑ **THIS IS A FALSIFICATION TEST, NOT AN EXPANSION, and the prediction is frozen here.**
`notes/d3/phase_volume_recut.json` already shows the channel's `arr∧face` gain is
**VOLUME-DEPENDENT**: **+3.4 pts at full volume, +0.08 pts at reduced volume** against a
within-fold draw spread of **8.85 pts**, with two bodies going negative (**P7 −5.00,
P8 −3.75**). **LOTO trains on ~39 takes from ONE participant — squarely the low-volume
regime — so the PRE-REGISTERED PREDICTION IS THAT THE GAP CHANNEL BUYS NOTHING HERE.**

* **If it buys nothing** → confirms the volume reading and CLOSES the channel as a
  transfer mechanism. A clean negative.
* ⚑ **If it DOES help under LOTO** → `phase_volume`'s volume explanation is **WRONG**, and
  the gain is participant-specific structure rather than volume. That is a real finding and
  it would re-open §122.
⚠ **The two volume axes are NOT the same** — `phase_volume` varies takes-per-body across 8
bodies; LOTO varies takes within ONE body. **The prediction is DIRECTIONAL, not calibrated**,
and must be written that way.

⛔ **The gap input is a FEEDBACK LAW** — the output depends on the current EE — so it is not
a like-for-like input swap. ⚠ **And its delivery envelope is currently UNKNOWN:** §129.3
dissolved the `gap_feedback` "hardware requirement" bounds (the gain now falls inside the
corrected 8.33-pt floor at 23 of 24 (τ, offset) cells). **Do not present the closed-loop arm
as deployable on the strength of those bounds — they no longer resolve.**

**Report per participant AND pooled.** ⛔ **Never pooled alone** — §89's D2_05 lesson: four
easy bodies plus one hard one average to a number describing nobody.

**Read it against the LOSO table as a paired contrast per participant** — the same held-out
takes are scored under both, so the difference is the identity cost.

---

## 3. Gates — all mandatory

1. ⚑ **Its own ORDER FLOOR.** `d3_order_floor_v2.py`'s design, re-run in the **LOTO**
   configuration. ⛔ The LOSO floors do **not** transfer: fold size changes from ~250 to
   ~39, and the floor is a function of training-set size. **An arm that moves a metric by
   less than its own floor has not moved it.**
2. ⚑ **Degenerate cell (§97):** one participant, LOTO with the held-out take **returned to**
   the training set, must reproduce the in-sample fit to **0**. Costs one fit; the only
   check that catches a nuisance variable nobody thought of.
3. **Reproduction:** the `demonstration` row must equal the LOSO table's `demonstration`
   row exactly — it is unfitted, so **any movement is a scoring bug, not a result**.
4. ⚑ **COVERAGE assertion (§123.7, and §129.5's driver defect):** the artifact must assert
   **8 participants present** and **n takes per participant** against the pool, and fail
   loudly on a mismatch. ⛔ **A silently-absent participant is indistinguishable from one
   that ran and did not move.**

---

## 4. The pre-registered readings — frozen BEFORE running

Written now so the result cannot be read into whichever direction it lands.

* **If the within-participant arm beats LOSO beyond the floor** → that difference **is the
  identity cost**, measured directly for the first time on D3. ⛔ It is **NOT** evidence the
  model generalises; it is evidence of how much is lost when it must.
* **If it does not** → the model is not exploiting participant-specific structure, which
  **strengthens** the cross-user claim and makes the LOSO tables the honest headline.
* ⚑ **THE SPECIFIC PREDICTION TO TEST, from `phase_within_recut.json`:** within
  participant, `v*` goes **POSITIVE** (+0.047 vs LOSO's −0.017) — *the arm stops arriving
  retreating.* If that replicates on the frozen set **with `apex_lead_ms` and `backoff_mm`
  moving in the same direction**, it is direct support for §97's phase-misaligned-averaging
  mechanism and it belongs in W-TERMINAL-PHASE's §2 (arm C), which exists to fix exactly
  that. ⛔ **`v_star` alone cannot carry it** — the pair is primary (§127.20).

**Kill criterion.** ⛔ Abandon any claim from this order if gate 1's floor is not measured,
or if gate 3's `demonstration` row moves at all.

---

## 5. What may NOT be claimed, whatever lands

⛔ **A within-participant result is not a deployment result.** Deployment is a stranger —
LOSO is the operating condition; LOTO is the *upper bound* a per-person model could reach.
⛔ **It is not licence for per-user enrollment** (D2-9 #7): the body reaches the model
through one channel, the observed fist trajectory in the commit frame. This measures a
ceiling; it does not authorise fitting to it.
⛔ **THE RETREAT IS NOT FIXABLE BY A SAFETY OR COVARIANCE CHECK, and the order must not be
read as assuming it is (raised 2026-09-05).** A safety layer bounds force and velocity — it
**cannot add closing velocity the map does not produce**. A covariance gate **suppresses**
output when uncertain, which makes the arm **MORE** likely to stop short, not less; §95 is
the precedent, where the entire α rate family looked like an accuracy win and was killed on
exactly that gate. ⚑ **A gate is a refusal mechanism; a PHASE fault needs the map to produce
different motion** (which is what W-TERMINAL-PHASE arm C exists to test).
⚑ **What IS defensible is the MAGNITUDE:** §127.20's honest description is **"peaks ~58 ms
early, eases back ~5.91 mm"** — 6 mm on an axis with ±25 mm of tolerance, with the human
closing the residual. ⛔ **But this is UNMEASURED IN BOTH DIRECTIONS.** The standing rule
forbids writing that a faster meet reads better because nobody has measured it; symmetrically
**nobody has measured that a 6 mm ease-back reads badly.** ⚑ **It is a LIVE-TRIAL question,
not an offline one, and not one a gate resolves.**

⛔ **No live claim.** §78 stands: the trial outranks these tables.
⛔ **COMMANDED, not executed** — the jerk and terminal-phase numbers are commands to a
compliant arm, and the hardware check outranks them.
