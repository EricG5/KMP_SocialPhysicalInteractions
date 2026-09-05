# D3 initial investigation plan — P1–P3 midway check

**Written 2026-08-22, against `data/D3_corpus_20260822/` (132 takes, 3 of 8 planned subjects).**

> **STATUS: EXECUTED 2026-08-23** — all five phases ran. Verdict, evidence and the capture-side
> asks are in `D3_MIDWAY_READ.md`; the outbound write-up is `kmp_development.md` §99–§101.
> ⚑ **The commit-height covariate items below (3.5, 3.6 and the recruitment ask in 5.2) are
> SUPERSEDED by §101.2**, which demotes that whole thread. Re-run this plan at n = 8.

**Purpose, and it bounds everything below.** This is a **midway check on a live data
collection**, not the D3 analysis. Its job is to answer two questions while five more
sessions can still be changed:

1. **Is the D3 protocol producing a corpus that will support the claims D2 supports?**
   — i.e. is each design axis still a working instrument, and does the KMP behave on
   three D3 bodies the way it behaved on five D2 bodies?
2. **What must change in the capture for P4–P8?** — every finding that implies a
   protocol change is worth more today than a complete analysis is worth in October.

⛔ **This is not the full analysis and must not be written up as one.** Nothing here
is a result at n = 3; the D3 headline runs on 8 subjects. Everything below is scoped
as *indicative, pre-registered, and re-runnable when the corpus is complete*.

⚑ **Pre-registration is mandatory, not optional.** The corpus-fatigue rule
(`CLAUDE.md`) binds D3 from take one: the threshold, the null and the arm set for
every item below are frozen into the output JSON **before** it runs. A number found
by looking is hypothesis-generating and is labelled as such.

---

## 0. What is already established, before any work order

Verified directly from the export while writing this plan (throwaway probe, not a
shipped artifact — Phase 1 re-does it behind a gate):

| | P1 | P2 | P3 | D2 reference |
|---|---|---|---|---|
| takes / refusals | 44 / 0 | 44 / 0 | 44 / 0 | 58 / 0–9 per subject |
| fist travel (median) | 581 mm | 650 mm | 612 mm | 594–657 mm |
| **EE travel (median)** | **100 mm** | **91 mm** | **71 mm** | **95–117 mm** |
| EE ÷ fist | 0.172 | 0.140 | **0.116** | 0.16–0.19 |
| commit→contact duration | 1.98 s | 1.86 s | 2.02 s | — |
| hold *phase* fraction | 0.61 | 0.49 | 0.64 | 0.33–0.63 (speed-defined) |
| `contact.sep_mm` reproduced from the loaded streams | 2.12 mm med (max 9.60) | 0.89 (3.35) | 0.50 (1.62) | < 5 mm bar |
| mocap `dt` max / stalls > 20 ms | 62.5 ms / **1** | 4.2 ms / 0 | 4.4 ms / 0 | 1 stall corpus-wide |

**Three things this already says.**

- ⚑ **The export is readable with the D2 contract and the registration is right.**
  Reproducing the export's independently-annotated `contact.sep_mm` from the loaded
  mocap→base transform is the one check that exercises the transform end-to-end
  (`CLAUDE.md` D2-3); it passes on all three sessions. **P1's 9.6 mm worst take needs
  a name in Phase 1** — it is inside the bar but it is 4× the other sessions' worst.
- ⚑ **`Observed_LA` is not mounted, so `dataset_d2.load_d2` raises on D3 as written.**
  A sibling loader is required — which is the rule anyway.
- ⚠ **The EE travels LESS in D3 than in D2, and P3 is a clear low (71 mm).** The
  zero-correction hazard is therefore *worse* here, not better: `hold` (stay at commit)
  is a stronger baseline on this corpus than on D2. Whether that is the derived commit
  working better (good — placement moved to geometry) or the KMP having less to do
  (bad — the seam earns less) is **Phase 4's first question**, and it is the single
  most consequential thing this check can settle early.

### What changed D2 → D3, as recorded

| axis | D2 | D3 | consequence for this check |
|---|---|---|---|
| commit height | `α · head_height`, α = 0.7128 (D2_05 re-recorded at a constant) | **corpus constant 1.1277 m, all 132 takes** | the α functional-form fix landed. `commit_height_residual` is no longer a per-subject covariate in the same sense — the dose is `commit − own preferred height` and is **recovered, not measured** (§3 below) |
| takes / subject | 58 | **44** | 8 subjects → 352 takes vs D2's 290. Per-cell power is *lower per subject*, higher per corpus |
| cells | S/X/N/H/P/Z | Z 6 · X-lat 8 · X-vert 4 · X-obl 4 · N 8 · S 6 · P 4 · **A 4** | **H (hesitation) retired** (it failed its bar, §63); **A (aborts) is new and has no D2 counterpart**; L (start grid) cut before recording |
| start posture | not varied (a tube) | **`hand_start_cue` crossed over all 38 non-Z takes** | the D2 limitation *"no instrument on where the human starts"* is **partly** addressed — but the levels are compressed to ~2 (README/`CELLS.md` §2.1) |
| δ ladder | 6 signed lateral levels | ±90, ±140 (4 levels) × 2 | thinner ladder; check it still spans |
| latch reference | separate 2026-08-17 export | **in the corpus** (`contact_ref_windows.npz`, 6 latches/session, full pose) | §81's per-subject reference is computable in-workspace with no side export — a genuine improvement |
| acceptance band | none | `/contact_bounds`, 6 latches/session | a **new scoring covariate**, currently unreliable (`CALIBRATION.md` §6) |
| lower-arm cluster | `Observed_LA` mounted | **retired** | elbow step is dead; `functional_reach_mean` (shoulder fit) survives |

---

## Phase 1 — loader and gate (do this first; nothing else is admissible before it)

**W1-equivalent. `experiments/dataset_d3.py`, a SIBLING of `dataset_d2.py` — do not
edit `dataset_d2.py`, or every D2 number stops being reproducible.**

Build to the same `(segs, meta)` contract, so `features_d2`, `eval/d1_arrival`,
`eval/d1_metrics`, `d1_kmp.comparators` and `kmp_core` all run unmodified. What
changes and why:

- `ROOT = data/D3_corpus_20260822`, `SUBJECTS = [D3_P1_Session, D3_P2_Session,
  D3_P3_Session]`. **Take the subject list from `corpus_index.json`**, not a literal,
  or P4–P8 require an edit.
- `BODIES` drops `Observed_LA`.
- `EXPECTED` per subject, from the export's own declared values and the probe above:
  `dz_mm` −46.5 / −52.3 / −48.5; fist 581 / 650 / 612; EE 100 / 91 / 71; head height
  1.673 / 1.520 / 1.514.
- `n_conditions == n_segments == 44`, `repeated_take_idx == []`,
  `missing_take_idx == []` — **assert against `takes.json`, do not hard-code**. D2's
  `range(1, 59)` literal must not survive the copy.
- Carry the new label fields into `meta`: `hand_start_cue`, `abort_flag`,
  `abort_cue_point`, `start_location_id`, `floor_mark`, plus the `defect` column
  joined from `design_matrix.csv` on `(subject, segment_idx)`.
- ⛔ Read `derivation.L3.h_commit_m`; **never** `session.h_bump_measured`
  (`DEFECTS.md` §5 — it is the commanded constant wearing a measurement's name).
- ⛔ `donning_id` is the session counter, not the donning. Fold key stays `subject`.

**Gate — the loader is wrong, not the corpus, if any of these fail:**

| check | bar |
|---|---|
| counts vs `takes.json` | exact, per session |
| `segment_idx` unique | exact |
| contact `dz_mm` per subject | ±1.0 mm of the table above |
| fist / EE travel per subject | ±25 mm |
| EE ÷ fist | < 0.3 |
| **`contact.sep_mm` reproduced end-to-end** | median < 5 mm per session |
| δ units | `delta_*_mm` are millimetres; assert a 140 mm δ has ‖vec‖ ≈ 140 |
| `d_realized` ≠ `d_commanded` | exactly 3 takes, all P3 |
| L2 registration direction | carries `L2.p_robot_mocap` to the base origin < 10 µm |

**Deliverables:** `experiments/dataset_d3.py`, `notes/d3/<subject>_manifest.json`,
`notes/d3/loader_gate.json`.

**Two items to name rather than pass over:** P1's 9.6 mm `sep` reproduction outlier and
P1's single 62.5 ms mocap gap — identify the take, say whether they are the same take,
and record the answer. D2-9 #9 stands: **check the `dt` distribution, record what you
found, do not apply the stall repair** to a stream this clean.

---

## Phase 2 — corpus health and admission QC (before any fit)

**2.1 Port the §86 admission gate → `experiments/d3_take_qc.py`** (sibling of
`d2_take_qc.py`). Same three physically-anchored gates, thresholds **unchanged** so
the D2↔D3 admission rates are comparable: `demo_on_face` (margin ≥ 0 on the
50 × 86 mm face), `no_lunge` (`ca_wait_ms > 0`), `not_too_late`
(`sep_at_ca_launch ≥ 100 mm`). D2 rejected **33/290 = 11.4 %**.
⚑ **Pre-register the D3 expectation at ~11 %** and treat a large deviation either way
as a protocol signal, not a scoring convenience.

**2.2 The per-subject latch reference, from D3's own latches** →
`experiments/d3_contact_offset.py`. D3 ships the latch windows with full EE and body
poses (`contact_ref_windows.npz`, 3 latches × 2 passes). Reproduce §81:
- ⛔ **Use pass-2 latches only** — every take ran under donning 2 (`CALIBRATION.md` §1).
  Map latch reps to passes by timestamp against `calibration_steps`; do not assume
  reps 1–3 = pass 1.
- ⛔ **Per-latch pose, never a running mean** (`CALIBRATION.md` §5 — the node's latch
  accumulates with no reset).
- Report within-donning noise (3 reps) and the between-donning shift, and check them
  against D2's 2.3–4.5 mm / 5.9–11.8 mm.

**2.3 `on-face %` (§80/§81) → `experiments/d3_prop_face.py`.** Same face geometry
(50 × 86 mm; `h_tool_realized` is 0.378 on all 132 takes, so the prop is unchanged and
the geometry carries). **The demonstration's own on-face rate is the primary read at
this stage** — D2's is **93.4 %**. A D3 demonstration rate materially below that is a
capture finding, not a model finding, and it is exactly what a midway check exists to
surface.
⚑ **Only the latch reference is primary.** Do not carry the demo-derived reference as
a second column here — at n = 3 it invites the §82 trap of comparing across references.

**2.4 Defect handling, as `DEFECTS.md` specifies and no further.** Exclude
P2/seg2,10,17 from hold-region and operator-lag statistics; drop P2/seg23 from any
standoff comparison; exclude P2/seg33 from cell A **without re-filing it**.
⛔ Do not apply `r(hold, lead)` as a correction — it is −0.071, a tail effect.

**2.5 P1's within-session drift (`DEFECTS.md` §4).** Re-measure the +12.4° relative
orientation drift and +14 mm `contact_dz_mm` with the loader's own numbers, and run the
same statistic on P2/P3 as the control. ⛔ **P1's `on-face %` is not a session constant**
— report early/late halves, or condition on `realized_order_idx`. Confirm the export's
claim that `contact_sep_mm` is flat on P1 (t = −0.21): **if the drift really does not
reach the `[sep, closing]` channel, the training signal is clean and this is a scoring
caveat only.** That confirmation is load-bearing and cheap.

**Deliverables:** `notes/d3/take_qc.json`, `notes/d3/contact_offset.json`,
`notes/d3/prop_face.json`, `notes/d3/drift_check.json`.

---

## Phase 3 — is each design axis still an instrument?

This is the half of the check that can only pay off *now*. Each item is a
**pre-registered pass/fail against a D2 reference**, and each failure has a named
capture-side remedy for P4–P8.

| # | Question | Test | D2 reference / bar | If it fails |
|---|---|---|---|---|
| **3.1** | Does `d` still move the query? | pooled `dX/dd` with `hand_start_cue` as a covariate, on `d_realized` | 1.00 (D2); export reports **+0.95, R² 0.80** — **confirm, don't re-derive** | — |
| **3.2** | Does the δ ladder still span? | realized lateral separation and commit-frame spread per subject | 230 / 221 / 256 mm; sd ≈ 85 X / 73 Y / 37 Z | widen δ for P4–P8 |
| **3.3** | ⚠ **Is `hand_start_cue` 3 levels or 2?** | pairwise separation of the three levels in commit-frame X, per subject | export: 88 / 86 / 153 mm gaps vs D2's 319 mm corpus mean | ⚑ **re-cue the levels for P4–P8** — this is the highest-value capture-side finding available, because the D2 limitation it was added to fix (*start location is a tube*) is only half fixed |
| **3.4** | Does standoff cancel? | commit-frame fist position on the 6 P-cell takes (minus the defective one) vs Z | ⚑ **an identity, expected 0.0 mm** (`CELLS.md` §4.1) | a non-zero result means the derivation is not doing what it claims — a **P0 bug**, not a factor |
| **3.5** | Is the constant-height rule right for these bodies? | recovered step-2 heights vs the 1.1277 m constant | 26 mm of preference over 161 mm of stature — **reproduces D2's α falsification on 3 fresh bodies** | — (this is already a positive) |
| **3.6** | ⚠ **Does the fixture offset reach the model?** | per-subject fixture offset (Phase 2.2) vs median `contact_sep_mm`; and vs the LOSO identity cost in Phase 4 | export: 21 mm spread, slope ≈ 0.75 to contact | ⚑ **a per-subject constant in the model's own input channel with NO deployment counterpart.** At n = 3 this is **not identified** — report the magnitude, state the confound, and re-test at n = 8 |
| **3.7** | What is cell A for? | condition on `abort_cue_point` first (`CELLS.md` §2.5) | early 1–4 % EE travel, late 18–56 % | ⛔ **pre-register aborts OUT of training** — an abort is not a bump, and a map trained on both learns to stop. Score them as a **held-out safety probe**, separately |

⚑ **Two D2 standing traps bind hard here.** (a) A ratio metric hides its axis — report
numerator and denominator (§92). (b) At n = 3 the body covariates are **rank-collinear
by construction**; nothing in 3.6 or 3.5 is attributable. Use exact permutation over the
3! = 6 orderings if a p-value is quoted at all, and expect it to be uninformative — which
is itself the finding: **recruit P4–P8 to break the collinearity** (§89 consequence (b)).

**Deliverable:** `notes/d3/instrument_check.json` — one row per axis, with the D2
reference, the realized value, the verdict, and the named capture-side remedy.

---

## Phase 4 — the KMP, and the D2 comparison

**Frozen from D2, not re-tuned.** Input `[sep, closing speed]`, commit-relative frame
from achieved FK, the §57 closing-speed gate at 0.05–0.10 m/s, `n_ref = 120`,
hyperparameters unchanged. ⛔ **Re-tuning here turns a cross-corpus comparison into a
tuning result.** Arms: `hold`, `dist`, `knn k=100`, `kmp (gated)`, demonstration.

**4.1 Within-subject first** (`experiments/d3_kmp.py`). One subject, against the
baselines, on the approach window with `frac_err` alongside. Purpose is a sanity read
that the machinery lands on D3 at all — not a result.

**4.2 LOSO at n = 3** (`experiments/d3_loso.py`, sibling of `d2_loso.py`).
⚑ **Read this against §89's person curve, NOT against D2's five-fold LOSO.** A D3 fold
trains on **two bodies**; the honest D2 comparator is the **k = 2 point of
`ntrain_curve.json` (on-face 91.7 %, approach RMSE 22.01 mm)**, not the five-body
91.7 % / 20.6–24.7 mm. Comparing a 2-body fit to a 4-body fit and calling the
difference a corpus effect is the §89.5 mis-citation with the corpora swapped.
- **Volume-matched controls with MULTIPLE draws**, read against their spread, not their
  mean (§97 — a single draw returned the opposite verdict there).
- **Include a degenerate cell** — a setting where two arms must agree exactly (§97).
- Report **eq.26 covariance** per fold. §89.5: the KMP-specific cross-user claim is the
  **covariance**, not the accuracy; the accuracy half is matched by a k-NN. Carry the
  k-NN column deliberately, for the same reason T2 does.

**4.3 The cross-corpus arm — the sharpest midway test available.**
Train on **D2's five bodies**, test on **D3's three**, and the reverse. Both corpora are
commit-relative, both ran the same prop, and the commit rule difference is a
**commit-placement** offset which the frame removes by construction. Pre-register the
confounds in the JSON before running: different commit rule, `hand_start_cue` present
only in D3, 240 Hz on both, `Observed_LA` absent from D3 (irrelevant to the model path).
⚑ **This is the only test that asks whether the protocol change broke transfer**, and it
costs one fit per direction.
⛔ **`never_arrives` is a paired, single-reference statistic — it does NOT compare across
corpora** (§82, and the D1↔D2 delta excluded it for exactly this reason). Compare on
`on-face %` (robust under both references) and approach RMSE; `pos@contact` travels only
as a demoted continuity column (§87).

**4.4 The hold-subsampling sweep — the export asks for this explicitly.**
`README.md` §3 poses it as an open question and it is a **fit-time decision that must be
declared with every number it touches** (D2-9 #2). Sweep 1× / 2× / 4× / 8× / 16× against
held-out performance on the D3 folds, and re-run the chosen ratio on D2 so the two
corpora are scored under one policy.
⚑ **Pre-register the reading rule:** the metric that decides this is **arrival / on-face**,
not pooled RMSE — pooled RMSE is *dominated by the hold*, so it will prefer whatever
keeps the most hold frames, which is the question being asked in a circle.
⛔ Do not cut to zero (the lunge), do not keep capture density.

**Deliverables:** `notes/d3/kmp_w5.json`, `notes/d3/loso.json`,
`notes/d3/cross_corpus.json`, `notes/d3/hold_subsample_sweep.json`.

---

## Phase 5 — the midway verdict and the capture-side asks

**5.1 One page, `notes/d3/D3_MIDWAY_READ.md`** — per axis: D2 reference, D3 realized,
verdict, and the action. Written to be read by the person running P4, not by a reviewer.

**5.2 The capture-side asks, split by cost.** Several are already known from the export's
own documentation and should go out **before P4 is recorded** rather than waiting for
this plan to finish:

| ask | why | cost |
|---|---|---|
| ⚑ **Press `h` in step 1 of both passes** | `step2_measurements` is empty in all three sessions; **gate R1 has no scoring set** and the covariate is recovered rather than measured (`CALIBRATION.md` §3) | zero |
| ⚑ **Re-cue `hand_start_cue` so `forty_five` separates** | it collapses onto a neighbour and which one varies by subject — the factor is real, the *spacing* is not (`CELLS.md` §2.1) | zero |
| ⚑ **Stiffen the arm during pass 2** | pass 2 is the authoritative donning and its acceptance band is the corrupted one — EE range 3–27 mm vs 0.5–7.8 mm in pass 1 (`CALIBRATION.md` §6) | zero |
| **Keep the closing `k` latch** (added from P4) | every latch in P1–P3 lands before the first take, so nothing brackets the take phase and P1's 12° drift is **not attributable** (`DEFECTS.md` §4) | already done |
| **Tap harder than 30 N at both ends** | P1 and P2 each lost a tap group, so only P3 could measure the −40 ms/hour within-session drift (`CALIBRATION.md` §7) | zero |
| **Recruit to break the collinearity** | §89's consequence (b): a tall subject with a low preferred bump height. Three bodies at 1.673 / 1.520 / 1.514 m are already short-heavy | recruitment |
| **Fix `marker_notes` / `h_bump_measured` naming** | cosmetic and already renamed in the node; noted so it is not re-discovered | zero |

**5.3 Write-up.** New sections append to `kmp_development.md` **from §99** — the
numbering is global across the live and archive files and never restarts. Label the
whole block **interim, n = 3, pre-registered**, and carry the D2 comparison as a
*reference column*, never as a merged corpus.

---

## Kill criteria — what would stop P4 rather than annotate it

Named in advance so the decision is not made under the pressure of a booked session:

1. **Standoff does not cancel in the commit frame** (3.4). This is an identity; a
   non-zero result means the derivation is broken and every take since is affected.
2. **The demonstration's own `on-face %` is materially below D2's 93.4 %** (2.3).
   The people are missing the prop; no model can be scored above the demonstration.
3. **Admission rejects run far above D2's 11.4 %** (2.1), concentrated in one gate.
4. **The commit-frame input spread has collapsed** (3.2) — if δ and `d` no longer move
   the query, D3 has fewer instruments than D2 with more subjects.
5. **The KMP's LOSO margin over `hold` disappears** (4.2) while EE travel keeps falling.
   ⚑ This is the reading the low EE travel (71–100 mm) puts on the table: if the derived
   commit now does *all* the placement, the seam has nothing left to earn and that is a
   **contribution-level** finding, not a tuning problem — and it is far better known at
   three subjects than at eight.

---

## Not this

- ⛔ **Do not edit `dataset_d2.py`, `features_d2.py`, or any `d2_*.py`.** Siblings only,
  or every D2 number in §45–§98 stops being reproducible.
- ⛔ **Do not pool D2 and D3 into one corpus.** Different commit rule, different cells,
  different take count. They are compared, never merged.
- ⛔ **Do not re-score or re-open D2.** Its numbers are frozen and its
  multiple-comparisons budget is spent. D3 is a new corpus with a new budget — and that
  budget starts being spent today.
- ⛔ **Do not trim the hold at load time.** Subsample at fit time, declared, swept.
- ⛔ **Do not read raw D3 bags here.** The export is the interface; a missing field is a
  re-export request.
- ⛔ **Do not treat any n = 3 covariate result as identified.** Head height, fixture
  offset, preferred height and own α are one ordering at three points.
- ⛔ **Do not quote a filtered test set as a result** (§86) — apply admission to training,
  score on all.
