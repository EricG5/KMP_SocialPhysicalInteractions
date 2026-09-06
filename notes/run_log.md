# Run log

> **STATUS — CURRENT, chronological. Most recent entry: 2026-08-28 (afternoon), where OFFLINE WORK
> ON D3 CLOSES.** Read the last two entries for the phase-input closeout, its four reproduction
> gates and the three self-caught errors. Consolidated read:
> [`d3/D3_STATE_OF_PLAY.md`](d3/D3_STATE_OF_PLAY.md).
>
> ⚑ **SPLIT 2026-08-28** — entries from 2026-06-24 to 2026-08-14 (tracks A/B/C, D1 and all of D2)
> moved to [`run_log_archive.md`](run_log_archive.md), unedited. This file starts at the D3
> deployment hand-off.

## 2026-08-26 — the deployment hand-off, and two wrong-scope numbers caught by building it

**Not analysis.** The D3 evaluation closed at §114; this session shipped the package the ROS2
node loads and the instruments the first hour on the arm needs. **§115.**

**What was built.** Eight LOSO fold artifacts plus a D3 deployment model, all export-gated
(mean ≤ 5.0e-13 m, var ≤ 1.1e-07 rel). A **48-take / 23,650-frame replay fixture**, each take
replayed against the fold artifact that never saw it, **bump takes only** — cell A is an abort and
never reaches the prop. **Check 0, the streaming gate, PASSES on the D3 artifact**: max
|Δ correction| **1.82e-14 m**, max |Δ EE base| **1.85e-14 m**, **0** gate-latch mismatches, **0**
validity mismatches. Then the **preflight pack** — the offline half of hardware checks 1 and 2:
the exact command streams to replay and a numpy-only scorer to run on executed poses, so the lab
session is a data question and not simultaneously a design question.

**Check 0 earned its place immediately.** The D3 model's CLIK-clamp exposure is materially worse
than the D2 figures the first draft of the hand-off carried: **worst commanded 15.75 m/s** (was
8.54), **48 of 48** takes exceed the 0.3 m/s clamp (was 30/30), **median 12.8 %** of frames (was
5.1 %) — roughly **2.5× more exposure**, consistent with §112's 1.36× peak speed. Without the
gate the node would have shipped understating hardware exposure by half. ⛔ **The better on-face
numbers are not a gentler command stream.**

**Two wrong-scope numbers, both already in the hand-off, both corrected (§115.1, §115.3).**
The **×4.3 RMS jerk** is a **D2** figure — 60 Hz decimation, centred featurizer, ungated
prediction, and quoted with **no rate attached**. On the stream the node actually commands the D3
model is **×11.4 median / ×41.6 worst at 240 Hz**. ⚑ **The ratio is a third derivative and is not
stable across sampling grids** — the decimation *phase* alone moves it 2–3×, which is why 120 Hz
reads *lower* than 60 Hz — so ⛔ **"D3 is 2.6× rougher than D2" is not resolvable** and is not
written. What is solid: every D3 rate exceeds 4.3. Same shape for §109's abort advance: measured
on the **gated, causal, 240 Hz command** over all 32 aborts it is **11.0 / 45.8 mm** toward the
withdrawing fist (**18.2 / 63.4 mm** on §109's axis), against §109's *ungated, centred* 15.1 / 58
at 30 Hz on a subset — different quantities, and **the command is the worse of the two**.

**⚑ The frozen reading rule was amended by its own negative control (§115.2), and this is the
finding worth carrying.** The rule read: *a heavily filtered controller discards the command,
which shows up as position error, not as jerk.* Run against a deliberately over-filtered stream
the scorer returns **jerk ratio 0.02 with 0.7 mm of tracking error** — a low-pass strips the
high-frequency content while barely moving the **path**. ⛔ **Sub-millimetre position error does
not exonerate a controller; the RATIO is the finding**, and position error separates a *filter*
from a *lag or a saturation*. **§77 instance 21, and the same shape as the other twenty:** the
formula was never wrong, the *expected signature* was drawn from intuition rather than from a
control. **A reading rule needs a negative control as much as a metric does** — this one cost four
lines to write and would otherwise have passed a controller that was ignoring the command.

Also priced while there: the §57 gate's latch step is **real but not what drives the jerk** —
dropping the first three frames moves the ratio ×11.37 → ×11.36, so the roughness is spread
through the approach, not concentrated at the latch.

**Documents updated.** `notes/HARDWARE_CHECKS_FIRST_HOUR.md` (both checks re-pointed at the pack,
reading rule amended, D3 abort advance added), `notes/ROS2_PORT_INVESTIGATION.md`,
`notes/d3/D3_EVALUATION_PLAN.md`, the three `notes/outbound/KMP_NODE_*.md`, and a new
`notes/d3/CLAUDE_MD_AMENDMENTS.md` — ⚑ the local `CLAUDE.md` is **one corpus era behind** (its
CURRENT FOCUS is dated 2026-08-20 and calls D2 the live track), so the amendments are **staged for
copy-in, not applied**, per DOCUMENT FLOW.

**Next: still not analysis.** Hardware checks 1 and 2 on the arm, the live feasibility trial,
re-measuring P1–P3's step-2 covariate by the in-bag method (§114.4), and a taller-face capture.

---

## 2026-08-28 — phase-input CLOSEOUT (W-P0…W-P4). Nothing adopted; `P0` remains the shipped input

Plan `notes/d3/PHASE_INPUT_CLOSEOUT_PLAN.md`; results `kmp_development.md` **§117**.
**Decision rule frozen BEFORE the runs** (`notes/d3/phase_decision_rule.json`), carrying a
**blindness declaration** naming what was already visible.

| run | script → artifact | outcome |
|---|---|---|
| **W-P1** within-subject, K=5 cell-stratified | `d3_phase_within.py` → `phase_within.json` | 3 gates at 0.000e+00. Within +0.6/+0.9 pts vs LOSO +6.5/+8.4 |
| **W-P1b** volume-matched control, 4 draws | `d3_phase_volume.py` → `phase_volume.json` | ⚑ **−2.42 pts at 30 takes → the "transfer mechanism" reading is WITHDRAWN** |
| **W-P2** matched comparators under LOSO | `d3_phase_within.py --loso-arms all` → `phase_within_loso.json` | k-NN given the channel: 88.1 vs 87.5. §91 finally applied |
| **W-P3** nested scale selection, 304 fits | `d3_gap_scale_nested.py` → `gap_scale_nested.json` | ⚑ **NOT IDENTIFIED at n=8**; per-fold selection 4.7 pts WORSE than fixed ×1 |
| **W-P4** amplification scope (read-only) | → `phase_amplification_scope.json` | gate does NOT discriminate on D3; prices the corpus |

**Two self-caught errors, both recorded rather than quietly fixed.**
1. ⚑ **W-P2 was nearly answered in the wrong mode.** The first run restricted LOSO to `P0` to save
   compute, which would have left the matched-comparator question answered **within-subject only**
   — where it is not the question. Re-ran that half.
2. ⚑ **§117's first draft quoted a `never_arrives` sign test at p = 0.016 over all eight folds,
   which §111.1 forbids.** Its training-order floor is heterogeneous (**20.51 pts on P4**, 17.95 on
   P1, 0.00 on three). Only **5 of 8** folds clear their own floor — all five improve,
   **p = 0.062**. ⛔ **And `arr ∧ face` inherits an UNMEASURED floor** because it is a conjunction
   containing `never_arrives`.

**Machine event.** The W-P3 run died at 11:08 in outer fold 5 of 8; the box came back at 11:09
with **no clean shutdown record**, and the journal shows **no OOM, no thermal event, no MCE** — it
simply stops mid-message. ⚠ **Second heavy run to coincide with a machine failure** (see
`RUN_HYGIENE.md`); causation is **not established** either time, and the guards were active this
time and did not prevent it. Response was procedural, not diagnostic: `--resume` added to
`d3_gap_scale_nested.py`, which checkpoints after every outer fold, so a repeat now costs one fold.

**Documents updated:** `kmp_development.md` (§117 + §-INDEX + §77 instance 24 + **§116 supersession
banner**), `notes/d3/PHASE_INPUT_CLOSEOUT_PLAN.md`, `notes/d3/D3_EVALUATION_PLAN.md`,
`notes/d3/D3_RESULTS_TABLE.md`, `notes/WRITE_UP_PLAN.md`.

**Next: evaluation is NOT complete.** See the closeout plan's amended tail — W-P5 (D2 cross-corpus,
now the highest-value item), W-P6 (pre-registration), the `arr ∧ face` order floor, and the
undiagnosed D2/D3 amplification difference.

### 2026-08-28 (afternoon) — the last four offline items. OFFLINE WORK IS NOW CLOSED

| run | script → artifact | outcome |
|---|---|---|
| `arr ∧ face` order floor | `d3_conj_floor.py` → `conj_floor.json` | gate **0.000e+00**. Per-fold **max 19.05 / median 4.82 pts**; **pooled 3.59 pts** |
| **W-P5** D2 cross-corpus | `d2_phase_crosscorpus.py` → `phase_crosscorpus.json` | ⚑ **NON-REPLICATION: −5.84 / −5.52 vs D3's +6.56.** Gate: P0 reproduces `prop_face.json` per fold to 0.05 pts |
| amplification vs body count | `d3_amp_bodycount.py` → `amp_bodycount.json` | **body count is NOT the mechanism** — D3 at k=4 gives 0.894 median, 12/20 below 1, vs D2's 1.287, 0/5 |
| Check 2b (spec only) | `HARDWARE_CHECKS_FIRST_HOUR.md` | prices the gap arm's overshoot on the bench, no participant |

**Three self-caught errors this afternoon, all recorded in place rather than quietly fixed.**
1. ⚑ **§117 quoted a `never_arrives` sign test at p = 0.016 over all eight folds**, which §111.1
   forbids — its floor is heterogeneous (**20.51 pts on P4**). Restricted to the 5 readable folds:
   all five improve, **p = 0.062**.
2. ⚑ **§117's primary metric had no measured floor.** `arr ∧ face` is a conjunction containing
   `never_arrives`; measuring it showed **most per-fold deltas are unreadable** while the **pooled**
   headline survives. New standing rule: *a per-fold floor and a pooled floor are different
   quantities.*
3. ⚑ **§117.4 said "why D3 differs is not established" — §110 had already diagnosed it** (the chain
   breaks at the second link: eq.26 tracks support at ρ = +0.93, support tracks error at ρ = +0.24).
   Corrected to cite it; §117.8 then eliminated the one candidate §110 left open.

**W-P5's own design failed, and that is on the record too:** the three pre-registered branches all
assumed the D2 arm would *discriminate* volume from bodies. A total non-replication cannot, because
D2/D3 differ on four axes at once and the arrival regimes were never comparable (never-arrives
**0.590** vs **0.234**). ⛔ It licenses no "bodies beat volume" inference.

**Net effect on the decision: `P0 [sep, closing]` ships, and "nothing adopted" is now
OVER-DETERMINED** — single-corpus, volume-contingent, scale not identified, and a k-NN ahead on
arrival — rather than resting on an `accept %` bar that missed by 0.16 of a take.

**Documents updated for the claude.ai project:** `kmp_development.md` §117.1–§117.8 (+ §-INDEX,
§77 instance 24, §116 supersession banner), `notes/d3/CLAUDE_MD_AMENDMENTS.md` **section F**,
`notes/WRITE_UP_PLAN.md`, `notes/d3/D3_EVALUATION_PLAN.md`, `notes/d3/D3_RESULTS_TABLE.md`,
`notes/d3/PHASE_INPUT_CLOSEOUT_PLAN.md`, `notes/HARDWARE_CHECKS_FIRST_HOUR.md`.

**⚑ OFFLINE WORK ON D3 IS CLOSED. Everything remaining is live or hardware.**

## 2026-08-28 (late) — the outbound record RE-SPLIT by corpus, so the project context is uploadable

**Not analysis. Nothing was deleted, edited or renumbered** — verified in code: all **117 sections
are byte-identical** to the pre-split files and each appears **exactly once**; the run log's split
is a pure permutation of its own lines.

**Why.** The 2026-08-20 split was by **status**. The reporting-scope decision made that boundary
wrong: **D2 is closed *and* unreportable**, so D2 results no longer belong in the file that governs
current work.

**What moved.** `kmp_development.md` now holds **§99–§117 (all D3)** plus the nine D2 sections that
are **corpus-independent and still bind** — §32 (settled scope), §57 (the deployment configuration),
§76, §77, §78 (the standing rules), §80 / §82 / §87 (the contact-face geometry and metric audit D3
inherits) and §86 (the admission-gate method `d3_admission` descends from). Every D2 *result* moved
to the archive.

**Also.** The §-INDEX's thirteen longest rows had grown into abstracts (§117's row alone was 3.6 KB)
— compressed back into index entries, with the full text still in the sections. `notes/run_log.md`
split at 2026-08-14 into `notes/run_log_archive.md`.

| file | before | after |
|---|---|---|
| `kmp_development.md` | 486 KB | **292 KB** |
| `kmp_development_archive.md` | 298 KB | 483 KB *(not uploaded — reference)* |
| `notes/run_log.md` | 87 KB | **11 KB** *(+ 77 KB archive)* |
| **project-context upload set** | ~1.0 MB | **~380 KB** |

⚑ **Numbering rule unchanged and restated in both preambles: global, permanent, new work appends to
the live file from §118.**

---

## 2026-09-01 — W-LOWDATA amended and frozen; **stage 0 gates all PASS at 0.000e+00**

**Work order amended before freezing (`W_LOWDATA_WORK_ORDER.md` §8, A1–A5).** Five conflicts with
what the code and the corpus actually do, each found by reading `d3_admission.sets()`,
`d3_loso._fold`, `d3_knn_k_sweep.py` and the realized take counts:
**A1** A-cell takes ARE in the shipped training set (hold-confirming aborts, 13 of 289) — the order's
"excluded from training" would have failed G1 for a reason unrelated to thinning;
**A2** `m = 40` is unreachable for six of eight bodies (per-body training takes 29–42) — grid is now
`{4, 6, 8, 12, 20, 27}` with `m = all` as the G1 degenerate cell;
**A3** the k-NN grid is five `k/pool` fractions chosen as **landmarks on the full-corpus sweep's own
curve** (the `arr∧face` peak, the `place_mm` peak, both ends, the collapsed regime), not seven round
numbers; **A3b** at full volume `k/pool = 0.0017` **is** `k = 100`, which turns the mis-parameterised
reference arm into an **identity gate (G6)**; **A3c** at low `m` the two lowest fractions floor at
`k ≤ 6` and merge;
**A4** fork `d3_knn_k_sweep.py`, not `d3_ntrain_curve_n8.py` — the latter scores via `d3_loso._fold`,
which has **neither primary metric** and hardcodes `KNN_K = 100`;
**A5** G2's endpoint agreement is a *consistency* check, not an identity (natural `k=1` trains on 36
takes, volume_matched on 29).

**Built:** `experiments/d3_lowdata_cell.py` (shared cell runner — verbatim fork of the sweep's fold
loop, parameterised on a training-index selector, fraction→`k` per cell),
`experiments/d3_lowdata_stage0.py` → `notes/d3/lowdata_stage0.json`. Neither original is modified.

**Stage 0, fold D3_P1_Session, 78 s of fits. G1 / G3 / G4 / G6 / G7 all PASS at 0.000e+00.**
G1 reproduces `knn_k_sweep.json` per take per metric on four arms (440 values each). G6 held as an
**exact** identity — this fold's pool of 58 695 frames realizes 0.0017 at k = 100 on the nose. The
positive control behaves (global mean: `arr∧face` 0.0, jerk 0.0).

⚑ **THE §1 CONFOUND IS NOW MEASURED, ON THE GATE RUN, BEFORE ANY RESULT CELL.** At `m = 4`/body the
**absolute** `k = 100` arm collapses `arr∧face` 82.5 → **32.5** while the **fraction-matched** arm
holds 82.5 → **80.0**. The KMP moves 57.5 → 52.5. So a low-volume comparison run at fixed `k = 100`
would have shown the KMP "winning" 52.5 vs 32.5 — ⛔ **entirely a bandwidth artifact**, exactly as the
order pre-registered. **This is why the fraction sweep exists.**

⚠ **One fold, one draw, no draw spread — a GATE, not a result cell.** On this fold the
fraction-swept k-NN still leads the KMP at low volume (80.0 vs 52.5 `arr∧face`; 22.76 vs 26.54 mm
`place`), i.e. **no sign of P1 yet**. Stage 1/2 (Arm A endpoints, 4 draws, 8 folds) is the decisive
test and is not pre-empted by this.

**Cost, now measured not projected:** full-volume fold 46.5 s, `m = 4` fold 31.4 s → stage 1/2
≈ 45 min, stage 3 ≈ **5.0 h lower bound / ~7 h worst case** (576 fold-fits), checkpointed.

## 2026-09-01 (cont.) — W-LOWDATA **Arm A complete**; §120 written

`experiments/d3_lowdata_curve.py` → `notes/d3/lowdata_curve.json`. 80 fits, 47 min, checkpointed.
Endpoints only (`k ∈ {1, 7}`, both arms, 4 draws, 8 folds), per the frozen run order.

**Headline: the k=1 cells are UNDERPOWERED, not tied.** Paired gap (KMP − k-NN, within each fit)
is −0.4 / −3.4 pts at one body against a **paired within-fold spread of 20.6–29.1 pts**, and the
sign flips fold to fold (KMP wins 11/32 and 8/32 fits). At seven bodies the gap is −12.5 / −13.1
with **0/8** and **1/8** folds favouring the KMP. ⚑ **Which BODY you train on moves `arr∧face` by
~20–30 pts — an order of magnitude more than which estimator you use.** P1 is neither confirmed
nor falsified at k=1.

**What is established:** at fixed 29 takes, 1→7 bodies buys the **k-NN +12.6 pts** of `arr∧face`
and the **KMP +2.9** — the KMP's diversity gain lands on placement instead (`place_mm` −2.66 mm,
RMSE −2.99 mm, both beyond floor). Placement is a **tie at every volume** (all four gaps inside
the 3.45 mm floor), so P4 does not fire. Smoothness does not survive matched accuracy at either
volume — §118.1/§119.3 replicate.

⚠ **CORRECTION to two interim reads earlier today.** I reported "complete parity at one body" off
the cell means. That was §77's shape: the null was drawn per-arm, not on the **pairing**. Corrected
in §120.3 — the cell cannot resolve a difference of that size at four draws.

**Method notes (§120.9):** a paired comparison needs a *paired* null; report the fraction of fits
favouring each arm beside the mean gap; `np.ptp` raises where `np.mean` returns a readable `nan`;
checkpoint the fits before the derived summary.

**Still open:** Arm B (within-person thinning) — a different question, never run on either corpus,
and P1's remaining chance.

## 2026-09-01 (cont.) — W-LOWDATA **Arms C1 + C2 complete**; §121 written; the range is CLOSED

Arm C pre-registered in `W_LOWDATA_WORK_ORDER.md` §9 after §120 returned, at Eric's direction:
**§120's "low data" was 29 takes, which is a LOT for an interaction this stereotyped** and exists
only because D3 was over-collected. C1 = within-person `m ∈ {3,5,8,12,18}` (529–4 760 frames);
C2 = cross-person `m ∈ {1,2,3}` per body = **7/14/21 takes TOTAL**, LOSO.

**32 new cells, ALL negative**, with the k-NN on an **oracle best-of-grid `k`** (a lower bound on
its advantage). With §120's 4 cells that is **36 cells from 3 to 253 demonstrations, within- and
cross-person, and the KMP is never ahead beyond a floor.** Gates G8 (fixed test set) and G9
(degenerate rule cell) both **PASS at 0.000e+00**. This is §9.6's pre-registered null and it is
**stronger than §120 alone — the bottom of the range is no longer open.**

⚑ **THE RESULT THAT ANSWERS THE CAPTURE QUESTION: 14 takes chosen at the design bounds — two per
body, 5.5 % of the corpus — reach `arr∧face` 87.5 against 89.1 for all 253 takes**, and match the
human demonstration's own 86.9 on the same 320 test takes. **Selection beats volume and it beats
estimator choice**: within-person, `bounds` over `random` is +3.71/+4.21 pts pooled and +8.8/+10.5
at m=5, larger than any estimator gap in that table.

⚠ **Flagged as HYPOTHESIS, not finding (§121.5):** for the KMP specifically, 14 curated takes score
**85.6 vs 76.6 on all 253** (same folds, same test takes; +9.1, 5/8 folds up, the two worst folds
rescued by +32.5/+35.0). Mechanism already in the record (§86: a global map is corrupted everywhere
by one bad take; a k-NN outvotes locally). ⛔ **One cell, no draw spread, and m=1/m=3 do not
replicate it (78.1 / 75.3 vs 76.6).** Needs its own pre-registered test.

**Other pre-registered outcomes:** C4 **fires its falsifier** — `n_ref` moves the gap 5.9–6.1 pts
against a ~5.0 gap, so any low-volume KMP number must state its `n_ref`; the direction is
conservative (the primary `n_ref=120` is the KMP's best). C3 does not fire. The coverage hypothesis
I raised mid-run is **dead** — tested once on the complete grid, pooled r = −0.03, per-m r flips
sign, and the pooled r is mechanically confounded with volume anyway.

⚑ **§121.7 corrects the work order's own §1:** the optimal `k` is invariant in NEITHER
parameterisation (median `k` = 2,2,2,1,1 across m=3→18 but **50** at full corpus; `k/pool` falls
12× then rises). **Fixing `k` or `k/pool` across volumes is confounded — best-of-grid is the only
safe choice.** The §1 confound was nonetheless real and measured at stage 0 (fixed `k=100` at 28
takes: 82.5 → 32.5).

**Two process failures, both logged as method notes (§121.9):** a chained monitor never launched C2
because `pgrep -f d3_lowdata_thin` **matched the watcher's own command line** (~90 min idle, caught
only when Eric asked whether anything was running); and C2 was priced at C1's 8 s/fit when it runs
at 34 s/fit, because C1 scores a 9–13-take split and C2 the full 40-take held-out subject.

## 2026-09-01 (cont.) — W-LOWDATA closed out; standalone report written; pointers propagated

**No pre-registered evaluation remains in any work order.** Written:

* ⚑ `notes/d3/D3_LOWDATA_REPORT.md` (15 KB) — **standalone, readable without
  `kmp_development.md`** (now 344 KB, which is why this is a separate file). Nine sections: the
  empty cell it fills, what was run + the gates, the closed range, the data-efficiency result, the
  one hypothesis deliberately not promoted, ten method findings, **an explicit not-writable list**,
  what is open, provenance. **Added to the upload set (now nine files, ~395 KB).**
* `notes/d3/D3_STATE_OF_PLAY.md` — dated forward, new header banner, §120–§121 added to *settled*,
  the §121.5 hypothesis added to *open* as **item 0 (the cheapest and strongest lead, ~1 h)**, and
  §5 now states that no pre-registered evaluation remains so the hardware list IS the work.
* `notes/WRITE_UP_PLAN.md` — amendment banner: ⛔ no row may claim a low-data estimator advantage;
  ✅ the framing claim gains *"at every training volume this corpus can reach"*; ⚑ the 14-take
  selection result is new and directly reportable.
* `notes/d3/D3_RESULTS_TABLE.md` — volume-scope note, so the headline table is not read as
  volume-contingent in the KMP's favour.
* `notes/d3/CLAUDE_MD_AMENDMENTS.md` — four rows in section C: the closed range, the selection
  result, ⚑ **fix neither `k` nor `k/pool` across volumes**, and ⚠ **state `n_ref` on any
  low-volume KMP number**.

## 2026-09-02 — W-KNN-INPUT: the k-NN's own P0-vs-P1. **Parity established; nothing beats the shipped metric** (§122)

Raised by Eric: the k-NN is a candidate for adoption, so is it under-evaluated relative to the KMP?
**Three asymmetries found in the record before the order was written:** every scored k-NN uses
**raw Euclidean over mixed units, never scaled** (metric shares sep_x 49.2 / sep_z 45.8 / sep_y 1.1
/ **closing 3.8 %**); `d3_phase_input.py` contains **no k-NN at all** so the P0/P1/P2/P4 study was
KMP-only; and every k-NN prediction is an **unweighted** mean.

**Result — nothing beats the shipped configuration** (best-of-grid `k`, LOSO n=8): S0 raw **88.8**;
raw ×2 88.8; raw ×4 87.8; inverse-distance 82.5 (**−6.2**); standardised 81.6 (**−7.2**);
+`progress` 81.6 (−7.2); **spatial-only 80.6 (−8.1)**; +`elapsed` 74.1 (−14.7). ⚑ **Parity
established: §91–§121 stand as run.**

⚑ **Standardising HURTS because it equalises channels** — inflating `sep_y` (the sparse lateral δ
ladder) from 1.1 % to 25 %. The raw metric accidentally down-weights the right channel.
**A small metric share is not a defect until it is tested.**
⚑ **Velocity IS load-bearing:** removing it costs 8.1 pts and **`v*` goes negative (−0.047 m/s —
the arm retreats at contact)**. Weight *above* zero is inert (`v*` 0.095–0.121 across w ∈ {0.5…8},
inside its 0.0517 floor). **N2 falsified above zero, confirmed at zero.**

**Three process/method failures, all logged (§122.5):** the first velocity sweep ran entirely in the
**standardised** family, so every cell confounded the weight change with a rescaling that costs 7.2
pts — **the decisive cell (raw, spatial-only) was missing from the first design** and was added;
**G1 came back VOID** because the order's k-grid shares no value with the shipped sweep's grid
(repaired at k=100, PASS 0.000e+00 on 3 520 values); and a launch was **killed by a
process-group SIGTERM** when the launching shell timed out, after which `pgrep -f` reported it
healthy **by matching the watcher's own command line**. **Launch with `setsid`, verify by captured
PID.**

## 2026-09-02 — W-KNN-GAP: the last channel. **k-NN input parity COMPLETE; nothing adopted** (§123)

Raised by Eric: close the `gap` deferral so the two estimators have parity on every input channel.
Pre-registered in `W_KNN_GAP_WORK_ORDER.md` **before the run**, with the cost **measured rather
than estimated** (closed-loop k-NN rollout **0.006 s/take**, 0.04 ms/frame, flat in `k` — scoring
dominates at 22 ms/prediction). Predicted 20–30 min; **ran in 9.4 min**, 26 880 predictions.

`experiments/d3_knn_gap.py` → `notes/d3/knn_gap.json`; `d3_knn_gap_read.py` → `knn_gap_read.json`.
6 arms × 14 `k` × 8 LOSO folds. **All four gates 0.000e+00**, G1/G2 on **320/320 takes**.
⚑ The rollout and scorer are **imported** from `d3_phase_within`, not copied, so §117.3's loop body
cannot drift — its three `k=100` rows come back at **87.5 / 88.1 / 86.6**, the published values.

**Result — N1 held: the channel does nothing for the k-NN even tuned.** Best gap **+0.30 pts**
against a 3.59 floor, **positive on 2 of 8 folds**, pairing spread 10.0 — noise with a sign. Under
the *more generous* per-fold oracle the control **widens** its lead (92.2 vs 91.6).
⚑ **§117.3 was right for a partly wrong reason:** it scored at `k = 100`, not the k-NN's operating
point; tuning lifts the **CONTROL** 1.3 pts and halves the gain (+0.6 → +0.3).
**A handicapped control biases the answer in the direction of the effect being tested.**
⚑ **N3 falsified — §122's "weight is nothing" is a property of the VELOCITY CHANNEL, not the k-NN.**
Gap scale spans **19.7 pts**, so §116.2 extends intact; the contrast is **channel-driven**.
⚑ **N2 falsified informatively — `k*` RISES with gap scale (21 → 89)**: `gap` is a function of the
arm's own output, so `k` becomes a **loop-gain damper** and scale/`k` are not separable.

**Two self-caught failures (§123.7).** ⚑ **A reproduction gate passed at 0.000e+00 on 44 of 320
takes and reported PASS** — it joined on `segment_idx`, unique *within* a subject but not across
it (320 takes, **44 distinct values**), collapsing the join **7:1**. Conclusion never moved, but the
gate was nearly decorative. **A reproduction gate must assert its own COVERAGE** — §77 instance 27.
⚑ **`k = 1` was a latent crash in the shipped predictor** (`query(...)[1][0]` returns a scalar at
`k=1`); §117.3 only ever ran `k=100`. Fixed in the sibling, **gated as G0** against the imported
one at every `k ≥ 2`.

⛔ **Nothing adopted; `P0 [sep, closing]` ships.** ⛔ §118.3's abort failure on the gap arms is
**not re-tested here.** ⛔ COMMANDED not executed, frozen partner (§78).

**Documents updated:** `kmp_development.md` (§123 + §-INDEX rows for §120–§123, which were missing
+ §77 instance 27 + status banner refreshed from §119 to §123), `notes/d3/D3_STATE_OF_PLAY.md`,
`notes/d3/D3_LOWDATA_REPORT.md` (§7c), `W_KNN_GAP_WORK_ORDER.md`.

## 2026-09-02 — W-GATE-AUDIT (verification only, no run)

Reflexive application of §123.7's coverage rule to every reproduction gate in §99–§123.
**Census:** 81 artifacts under `notes/d3/` walked → 50 gate-shaped objects in 23 files, of which
**36 are verification gates**; all 36 opened. All 66 `experiments/d3_*.py` grepped for
`segment_idx` / `take_idx` / `fold` joins; six sites read in full.

**Result: every gate reconciles. No result moves, nothing re-run, nothing adopted.**
- §120.1's G1 = **40 takes (the fold's full complement) × 11 metrics = 440**, matched 40/40 both
  sides — reconciles exactly to the pre-registered expectation. Defect was an unstated denominator.
- **G1 was re-pointed:** the work order's Arm-B G1 never ran (Arm B superseded by Arm C;
  `d3_lowdata_thin.py` was rewritten as the C1 driver). Work order NOT retro-edited.
- 4 ASSERTED / 31 RECONCILED / **1 AT RISK** (§121.1's G9 — numeric half covers 2 of 4 rules over an
  unrecorded field count; protects a control nothing depends on).
- `segment_idx` alone appears in three joins, all **subject-scoped** and therefore safe.

Written up as **§124**. Prose repairs to §120.1 and §121.1; §-INDEX row and status banner updated.

## 2026-09-03/04 — W-FT-CUT: the contact cut was landing AFTER the bump. Re-cut, fourth admission gate, full re-run (§127)

⚑ **Two data-definition changes, and they compound.** Logged late — this entry covers two days
that were recorded in `kmp_development_D3.md` §127 and `notes/d3/SESSION_HANDOVER_20260904.md`
at the time but never reached the run log.

**(1) The contact cut.** The shipped cut was `argmin ||p_EE − p_Observed_Hand||`, a 3-D closest
approach on a marker ~64 mm behind the contact face (D2 §84) — so it landed at the **end of the
contact dwell**, not at contact. **34 % of admitted bumps carried > 200 ms of post-contact
frames**, violating D2-9 #11 (*never train on post-contact*). Frozen replacement
`experiments/d3_contact_cut.py`: `t = min(t_FT_onset, t_fist_deepest)`, admitted on an F/T
impulse > 8 N. **5/5 gates.** ⛔ **Neither channel alone works** — F/T alone leaves P4 receding
(its force onset trails the fist's deepest point by a median 8.9 mm); spatial alone cannot
separate a bump from an abort.

**(2) A FOURTH admission gate — `no_post_arrival_retreat`** (§127.13), the "poor CA movement"
leak. Five takes arrive at contact and then **withdraw 29–77 mm**, teaching the map *"arrive,
then reverse"*; **all five were in the TRAINING pool** and none failed any existing gate.
Threshold anchored on the **fixture** (`ee_retreat_mm < 25` — the prop face's half-height), not
the distribution; the distribution is the corroboration, not the derivation (median 0.0, p90
0.0, then `77.3, 76.7, 74.8, 32.1, 29.2, 0, 0…` — a 13× cliff, so a **defect class**, not a
trimmed tail). ⚑ Two measurement lessons: **the eye is keyed on the ENDPOINT, not the path**
(inspection found the two takes ending behind the commit plane and missed the three *largest*
retreats), and **a single-axis test is blind by construction** (the first pass measured
`max_x − end_x`).

⚑ **`take_idx 44` gated on BEHAVIOUR, not on the label** (§127.14) — all eight subjects carry a
session-final take 44; six cut, **P7/P8 kept** because they pass every gate on every measured
axis. Excluding them would drop clean data on the strength of a *label*. `duration_s`
independently partitions the corpus at the same place (3× gap between the longest admitted and
shortest rejected take) and did **not** need to become a fifth gate.

**THE DEFINITIVE RE-RUN.** `experiments/d3_rerun_all.sh --slots 14`, 19:27 → 20:37 (**1 h 10 m**).
Pool **309/352 admitted, train 288**; 29 stage-1 artifacts; LOSO re-fit 692 s; **ALL 8 GATES
PASS**. Peak worker RSS 738 MB of a 4 GB ceiling.

⚑ **THE PRE-REGISTERED PREDICTION FAILED A SECOND TIME, AND THAT IS THE RESULT.** Removing the
five arrive-then-reverse takes from training did **not** lift terminal velocity: `v_star` demo
**+0.234** vs KMP **−0.039** / k-NN **−0.045**, retreating **0.3 %** vs **62 % / 58 %**. Two
independent cleanings have now failed ⇒ **the retreat is INTRINSIC to the map, not taught by
those takes.** Both stop-and-look controls came back clean (`hold` RMSE 52.11 → 52.11; demo
on-face 91.2 → 91.2), so the gate did what it claimed and nothing more.
⛔ **The RMSE fall is the WINDOW shortening, not the model improving** — the null gained 13.3 mm
to the KMP's 3.9, so the **margin over doing nothing shrank 9.4 mm**, and `frac_err` moved the
**wrong way** (0.402 → 0.420). ⛔ `never_arrives` 0.550 is a **NEW REFERENCE, never a delta** (§82).

**Four follow-ups changed what the defect IS** (§127.17–§127.20): conditioning `v*` on **arrival**
makes it **worse** (the lag-artifact hypothesis is falsified); it is a **PHASE** fault (every
model's `v_peak` exceeds the human's while survival is negative — the human contacts at **97.9 %**
of its own peak); and, raised by Eric, **"arrives retreating" was OVERSTATED** — physically it is
**"peaks ~58 ms early, eases back ~6 mm"**, with only ~2 % of takes finishing > 250 ms early
against the demonstration's own 1.6 %.
⚑ **METRIC CHANGE: `apex_lead_ms` + `backoff_mm` are PRIMARY (quoted only as a pair); `survival`
is the mechanism statistic; `v_star` is DEMOTED to continuity with §92** — not wrong, **unreadable
alone**, the status `pos@contact` earned in §79/§87.
⚑ **Free validation of the cut from a channel it does not use:** the demonstration's apex lead
p90 is **0.0 ms** (was **258.7** under the old cut), measured on the **EE** while the cut keys on
F/T and the **fist**.

**Method rules earned.** ⚑ A code change verified on one call site is **not** verified on the
others (`d3_cross_corpus`, `NameError: KMP_KW`, found by an AST sweep). ⚑ **A gate is worth most
against the mistake its author was already warned about** — the apex script was first launched
directly rather than through `d3_recut_rerun.py`, silently using the old pool, and produced
*plausible* wrong numbers; the reproduction gate caught it at 8.7e+01 and nothing else would have.
⚑ **Compare each field at the precision it is STORED at** — gates are now per-field.

⚠ **Known limits carried forward:** `admission_recut.json` is stale and deliberately not
regenerated (nothing reads it; every consumer goes through `d3_admission.sets()`); the batch
retains a **dependency-ordering hazard** (§127.17) — scripts reading another script's artifact ran
concurrently with it, which needs a **stage**, not just a redirect; and for the **six**
sub-8-subject comparators a shipped→re-cut delta **confounds the cut with corpus growth** (the
middle leg was declined, §127.14), so no sentence may say *"the cut caused X"* about them.

**Documents updated:** `kmp_development_D3.md` (§127 and its §-INDEX row),
`notes/d3/D3_STATE_OF_PLAY.md` (superseding banner), `notes/d3/SESSION_HANDOVER_20260904.md`,
`notes/d3/RERUN_PLAN.md`, `W_TERMINAL_PHASE_WORK_ORDER.md` (written, **not started**).

## 2026-09-05 — DEMO-ARRIVAL AUDIT: the arrival metric fails on the GROUND TRUTH (diagnostic, nothing adopted)

⚑ **RAISED BY ERIC, and it is the correct challenge.** Under the re-cut the **demonstration**
scores `arrives` **79.06 %** and `arr∧face` **74.06 %** — i.e. the metric says the human's own
fist bump never happened on **one take in five**. But `d3_contact_cut`'s **gate G1 proves a real
F/T impulse > 8 N on 280/280 non-abort takes**. ⛔ **Both cannot be true.**

`experiments/d3_demo_arrival_audit.py` → `notes/d3/demo_arrival_audit_recut.json`, run through
`d3_recut_rerun.py` (§127.11). **It fits NOTHING** — the "prediction" is the demonstrated EE
itself, so `never_arrives` reduces to *"the demonstration's own gap function never reaches zero"*.
Reproduces `person_arrival_recut.json`'s **79.06** exactly.

**The failures are a THRESHOLD, not a miss.** Of 67 failing takes, `min_g_true` is **min 0.016 mm,
median 6.48, p90 18.4, max 23.9** — **30 under 5 mm, 46 under 10 mm, 62 under 20 mm**, and the
pooled distribution runs **continuously** from −29.2 to +23.9 mm with **no bimodality**. There is
no "genuine miss" population: the bar sits in the middle of a continuous distribution.

⚑ **THE MECHANISM — the gap metric discards the axis the offset lives on.** `g(t) = (p_obs −
p_EE)·û − s₀` is a **1-D projection** onto the closing axis. Measured per subject, the fixture
offset `r_bar` splits **57–58 mm PERPENDICULAR** to `û` against only **2.0–13.2 mm along** it — so
`s₀` corrects 2–13 mm of a ~58 mm real offset and the remaining ~58 mm is simply **not in the
metric**. At the force-verified contact instant the 3-D marker↔EE separation is **51.7–77.9 mm
(median 66.0)**. Whether `g` crosses zero therefore depends on the **orientation of that ~66 mm
lever**, which D2 §84 established is a **BEHAVIOURAL variable, not a fixture constant**.
⚑ **This is D2 §84's warning arriving on D3, verbatim:** `on-face %` is robust (**90.0 → 91.25**
across the cut) while arrival **swings 16.6 pts** (**95.62 → 79.06**) — *"a threshold on a specific
plane"*.

⚑ **AND IT RE-READS THE RE-CUT.** The old cut scored the demonstration at 95.62 % **only because
it was allowed to look at post-contact frames**: the fist keeps pressing in after first touch, so
`g` crossed zero **during the dwell the new cut correctly removes**. The failing takes need a
median **6.5 mm** more closing, and the cut's own **G4 truncates the approach by p90 ≤ 5 mm** —
the same order. ⛔ **So the re-cut did not break arrival; it removed the post-contact data that was
concealing a pre-existing metric defect.**

⛔ **CONSEQUENCE, pending discussion: `never_arrives`, `arrives_pct` and `arr∧face` in EVERY
`*_recut.json` are not measuring the model.** `arr∧face` is currently the PRIMARY metric
(§125), and it is built on a bar the ground truth fails 21 % of the time.
⚑ **It also explains the "models beat the human" reading** the record has carried since §125:
`on-face %` is evaluated at an instant **regardless of arrival** (§90.6 — *a landing test is blind
to an arm that never reaches the plane*), so the KMP scores **95.0** on-face while never arriving
on **55 %** of takes. On-face and arrival are measuring different things and only their
conjunction is honest — but the conjunction inherits the broken bar.

**Nothing adopted, no threshold proposed, no result re-quoted.** Diagnosis only; the fix is the
open question.

**FOLLOW-UP the same session — the metric SHAPE is sound; the CONSTANT is wrong.**
`experiments/d3_demo_arrival_probe.py` → `notes/d3/demo_arrival_probe_recut.json`. Same gap
function, same takes, three choices of contact-surface reference:

| reference for `s₀` | demo `arrives` % |
|---|---|
| **corpus-mean `r_bar` (what ships)** | **79.06** |
| per-subject `r_bar` | **87.50** |
| per-take oracle (**circular** — upper bound only) | **100.00** |

⚑ **A per-take offset recovers the ground truth completely, and a per-subject constant recovers
half the deficit.** So the 1-D projection is **not** structurally incapable of expressing
arrival — the failure is that `s₀` is a **corpus-mean constant standing in for a per-take
behavioural quantity** (D2 §84). ⛔ **The oracle is CIRCULAR and is not a candidate metric**; it
bounds what any constant can buy, nothing more.
⚠ **A real float-tie bug surfaced here and is worth fixing regardless:** `crossing_time` tests
`g <= 0.0` exactly, and **44 of 320 takes** sit at `g[-1] == 0` to within 0 mm at 9 dp — the
oracle read 86.25 % until a 1e-9 tolerance was applied, then 100.00 %. **A boundary-exact
comparison on a float is a silent censor**; it cost 13.75 pts on this arm and the first version
of this probe reported the wrong number. ⚑ It also independently confirms the shape: with the
oracle, `min(g)` after approach onset is `<= 0` on **320/320** takes — the closest along-axis
approach really is at the contact frame.

**SECOND FOLLOW-UP — the LATCH reference, and why "make the demo read 100 %" is the WRONG TARGET.**
Eric's proposal: use the F/T-verified bump contacts and the start-of-session **contact latches** to
measure the OA↔CA offset at aligned contact, and build the geometric predicate the model needs
(the model has no F/T). ⚑ **The instrument already exists** — `d3_contact_offset.run()` returns a
per-subject latch reference for **all 8 subjects** (within-donning sd 1.8–4.1 mm), and
`d3_contact_point.py` already reconstructs the contact point from it.

⚑ **FIRST, A REFERENCE INCONSISTENCY INSIDE ONE METRIC.** `arr∧face` is a conjunction of two
predicates scored against **two different contact references**: `on-face` uses the **per-subject
LATCH** reference (`offset_run()['reference_mm']`), while `arrival` uses
`calibrate_contact_surface()['_r_bar']` — the **DEMO-DERIVED** reference, built from the scored
takes' own `contact_state` and then averaged in `d3_person_arrival` to **one corpus constant**.
⛔ D2 §82 says these two answer different questions and must not be silently swapped; here they
are not swapped — **they are used simultaneously, inside one conjunction.**

`experiments/d3_demo_arrival_probe.py` → `notes/d3/demo_arrival_probe_recut.json`. Same gap
function, same takes, same cut; only `s₀`'s reference changes:

| reference for `s₀` | demo `arrives` % | `min_gap` median | `min_gap` p90 |
|---|---|---|---|
| corpus-mean, demo-derived (**ships**) | 79.06 | **−12.07 mm** | +6.86 |
| per-subject, demo-derived | 87.50 | **−13.81 mm** | +2.87 |
| **per-subject LATCH** | **50.62** | **−0.22 mm** | +19.84 |
| per-subject latch, contact-frame `R_ee` | 52.19 | −0.58 | +18.34 |
| per-take oracle (**circular**) | 100.00 | 0.00 | 0.00 |

⚑ **THE LATCH REFERENCE IS THE ACCURATE ONE, AND THAT IS WHY IT SCORES 50 %.** Measured
independently from deliberate calibration presses, it predicts the bump contact geometry with a
median residual of **−0.22 mm** — a strong **validation of the latch instrument**, not a failure
of it. Because it is **unbiased**, a zero-crossing test on it is a **coin flip**: the per-take
spread is p90 **±20 mm** (D2 §84's behavioural marker→contact vector), so the bar sits at the
centre of a distribution whose own width is 100× the bar's precision.
⛔ **The demo-derived reference only "works" because it is ~13 mm BIASED GENEROUS** — it declares
arrival early. Its 79–88 % is bought with bias, not accuracy.

⛔ **THEREFORE: "make the metric read 100 % on the demonstration" is NOT the right target.** It is
reachable only by (a) biasing the reference until the ground truth passes — tuning the bar to
manufacture a pass — or (b) the per-take oracle, which passes **by construction** and is therefore
**not a control at all**. ⚑ *A positive control that is true by construction is not a control* —
the same trap as §23's fists-touch tautology and D1 block E's passed negative control.

⚑ **WHAT THE MEASUREMENT SUPPORTS INSTEAD: report the RESIDUAL GAP, not an arrival rate.** Under
the latch reference the demonstration's `min_gap` distribution is centred on zero with a
measured width — that width **is** the instrument's noise floor, and a model whose `min_gap`
distribution is displaced from the demonstration's by more than it is **genuinely short**. That is
a paired, floor-aware comparison with no threshold to misplace, and it is the quantity the
acceptance band (`d3_accept_band`) is denominated in anyway. ⚑ It also matches what the metric is
*for*: the residual the **human's own loop** has to close (§78).

**Nothing adopted. No threshold proposed. No result re-quoted.** ⚠ Consequence to carry: the
arrival family's problem is **not** a bad constant that a better constant fixes — it is that a
**rate** is the wrong functional form for a quantity measured to ±20 mm.

**THIRD FOLLOW-UP — the acceptance-band latches, and WHY the models outscore the ground truth.**
Two challenges from Eric: (a) the per-person **contact-bound latches** were recorded to give the
distribution of an *aligned* fist contact — have they been used? (b) the models scoring **above**
ground truth suggests the metrics are tuned for the models rather than for the demonstration.

**(a) The bounds exist and are already scored, and they show the SAME pattern.**
`/contact_bounds` (`CALIBRATION.md` §6): each participant posed their fist at the furthest
up/down/left/right position they would still call a good bump — **a per-subject measured
positional task tolerance**, the quantity carried as this project's top blocker since D1.
`d3_accept_band.py` → `accept_band.json`. ⚠ **Only 4 of 8 subjects have a complete band**
(hold-spread admission at 25 mm; ⛔ P1–P3's pass 2 was recorded with a **slack arm**). Pooled over
the four scorable: **`on-face` 88.8 % vs `accept` 56.9 %** — *the demonstration's own bumps fall
inside the participant's own stated acceptance band only 57 % of the time.*
⚠ **And the band extents are themselves marker-derived**, so they inherit the **65–82 mm fist
lever** that `d3_contact_point.py` exists to remove — they are not yet usable as a predicate
without that correction.

**(b) MY FIRST HYPOTHESIS WAS WRONG, AND THE AUDIT IS WORTH MORE THAN THE HYPOTHESIS.**
`experiments/d3_eval_instant_audit.py` → `notes/d3/eval_instant_audit_recut.json` (no fit).
Suspected: `d2_prop_face.eval_instant` is a **two-branch rule** — score at the first plane
crossing, *else* at the **argmin of the arm's own gap** — so a model that never arrives (55 % of
takes) would be scored at its most flattering instant while the demonstration is scored at a real
crossing. ⛔ **FALSIFIED.** Scoring the demonstration under the generous branch *always* moves it
**−0.31 pts** (91.25 → 90.94). The rule is not asymmetric in effect.

⚑ **BUT THE AUDIT FOUND SOMETHING LARGER: the DEMONSTRATION crosses the face plane on only
55.94 % of takes** (latch reference), and strict on-face — crossing **and** inside the rectangle —
is **53.75 %**. So the shipped **91.25 %** is **53.75 % real landings + ~37.5 % argmin rescues**.
⛔ **For nearly half of all takes `on-face %` is measuring "how close did the projection get",
not "did it land" — and that is true of the ground truth too.** It is the same coin flip as
arrival (50.62 %): both are thresholds on the same plane-crossing quantity, whose per-take spread
is **±20 mm**.

⚑ **THE ACTUAL MECHANISM FOR "MODELS BEAT THE HUMAN": `on-face %` REWARDS CENTRAL TENDENCY.**
Face margin, pooled over the 8 LOSO folds:

| arm | on-face % | margin median | **margin sd** | p10 |
|---|---|---|---|---|
| **demonstration** | 91.25 | 13.84 | **8.57** | 1.06 |
| **kmp gated** | **95.00** | **17.74** | **7.34** | 5.65 |
| knn k=100 | 93.12 | 16.66 | 8.44 | 2.92 |
| `dist` | 83.12 | 14.38 | 12.25 | −5.95 |
| `hold` | 58.44 | 4.82 | 18.71 | −23.13 |

The KMP has a **larger median margin AND a smaller spread** than the demonstration it was fitted
to. ⚑ **That is arithmetic, not skill: a fitted map is an average of the demonstrations, averages
sit nearer the centre of the distribution they came from, and any "is it inside the region" test
rewards sitting nearer the centre.** The human's margin sd of 8.57 mm is **the task's own
variation** — people bump slightly off-centre on purpose and it still works — **not error**.
⛔ **So `on-face %` structurally cannot rank a model against its own ground truth.** Eric's
objection is upheld: the number is not a win, and reporting it as one inverts the interpretation.
⚑ This is the recorded *"`accept %` rewards central tendency"* trap, now **measured** and shown to
apply to `on-face %` as well.

**Nothing adopted.** ⚑ Standing rule proposed: **a metric on which a fitted model outscores the
demonstrations it was fitted to is measuring central tendency, not capability — check the spread
before quoting the rate.**

## 2026-09-05 (cont.) — THE PER-PERSON CONTACT ENVELOPE: a metric that PASSES THE GROUND TRUTH and ranks the human first

⚑ **ERIC'S PUSH-BACK, and it was correct:** *a metric that does not capture the ground truth is
being accepted because it fits the models, and a reviewer will catch that.* Every region rate in
the record (`on-face`, `accept`, `arrives`, `arr∧face`) is a threshold on a ±20 mm quantity, and
all four score the fitted models **above the demonstrations they were fitted to**. His proposal:
now that the cut is force-verified and post-arrival retreats are gated, use the **spread of contact
offsets across each person's demonstrations**, alongside their **contact latch**, to measure
central contact and acceptable divergence — with the hypothesis that **the stated bounds are
conservative** because people fine-tuned them statically rather than in the dynamic interaction.

`experiments/d3_contact_envelope.py` → `notes/d3/contact_envelope_recut.json`. No fit. Frozen
before running: face coordinates (the latch reference sits at **(0,0)** by construction of
`landing`), the demonstration's **own F/T-verified contact frame** as the instant (⛔ *not* the
`eval_instant` two-branch rule, which is what is under suspicion), admitted non-abort takes.

**⚑ Q2 — THE STATIC PRESS DOES NOT PREDICT THE DYNAMIC BUMP, AND THE BIAS IS SYSTEMATIC.**
Pooled centroid **(−11.12, −6.24) mm** from the latch reference. **All 8 subjects are negative
vertically** (−8.4 → −17.2) with a between-subject sd of only **3.14 mm**. ⛔ **People bump ~11 mm
BELOW where they statically press** — and the face is only **±25 mm** vertically, so the offset
consumes **44 % of the tolerance on the axis where every miss in this corpus lives** (D2 §81).
That is a large part of why a latch-referenced threshold reads as a coin flip.

**⚑ Q3 — ERIC'S CONSERVATISM HYPOTHESIS IS SUPPORTED, 3 of the 4 scorable subjects.** P1, P3 and
P7 have stated bands **NARROWER than their own realized bumps**; only P2 does not. ⛔ So
`accept %` **56.9** is substantially **the band's** fault, not the interaction's — the static
bounds understate what people accept when actually bumping. ⚠ 4 of 8 subjects only, and the band
extents still inherit the 65–82 mm marker lever (`d3_contact_point.py`).

**⚑ Q1 — the scatter is WITHIN-person, not between-person.** Within-subject sd **9.82 / 8.54 mm**
(vert/lat) against a between-subject centroid sd of **3.14 / 7.06**. So contact scatter is
overwhelmingly trial-to-trial, not identity — the envelope is a **task** property with a modest
per-person lateral offset, which is the §89 "no identity cliff" result appearing in the contact
channel.

**⚑ Q4 — the envelope is CROSS-VALIDATED, not fitted to itself.** Leave-one-take-out coverage of
`centroid ± k·sd` over held-out demonstration takes: **k=1.5 → 75.9 %, k=2.0 → 88.1 %,
k=2.5 → 95.9 %, k=3.0 → 97.5 %.** The take being judged never contributes to the envelope judging
it. ⛔ **No k is chosen from a coverage target** — the curve is the output.

**⚑ Q5 — THE HEADLINE: THE ORDERING IS RESTORED AT EVERY k.**

| k | **demo** | kmp gated | knn k=100 | `dist` | `hold` |
|---|---|---|---|---|---|
| 1.5 | **75.31** | 49.69 | 50.00 | 24.69 | 12.19 |
| 2.0 | **86.88** | 68.75 | 64.38 | 38.75 | 17.50 |
| **2.5** | **95.62** | **78.44** | 74.69 | 53.44 | 23.75 |
| 3.0 | **97.19** | 86.56 | 82.81 | 62.81 | 30.31 |

*(for comparison, `on-face %`: demo 91.25, **kmp 95.00**, knn 93.12 — inverted)*

⚑ **The demonstration is above every model at every k, the model ordering is preserved, and the
ground truth passes at ~96 % — cross-validated, not by construction.** The KMP sits **17.2 pts
below the human** at k=2.5, which is an honest number the previous metric was hiding.

**TWO DECLARATIONS THAT MUST TRAVEL WITH THE TABLE.** (1) The envelope is a **scoring covariate**
derived from the test subject's own demonstrations — **never a model input, never in training**,
the same rule `CALIBRATION.md` §6 places on the acceptance band. (2) The demonstration is scored
**leave-one-take-out** while the models are scored against the full envelope, so **the
demonstration is handicapped and a demonstration lead is a LOWER BOUND**, never an artifact of the
rule.

⛔ **WHAT THIS STILL CANNOT DO:** it says a divergence **occurred in a real, force-verified bump**,
not that the person found it **acceptable**. Acceptability remains the live trial's question (§78).
⚠ And `k` is a convention: **report the curve**, and if one number is ever needed, fix `k` by a
stated prior convention rather than by the coverage it yields.

⚑ **STANDING RULE EARNED:** *a metric on which a fitted model outscores the demonstrations it was
fitted to is measuring central tendency, not capability. Calibrate the acceptance region on the
ground truth's own distribution, cross-validate it on the ground truth, and only then score
models.*

**Q6 — DOES THE ENVELOPE STRENGTHEN *ARRIVAL* TOO? PARTIALLY, AND MUCH LESS THAN PLACEMENT.**
Arrival lives on the along-**normal** axis, which the in-plane envelope does not touch — but the
same calibration is available, because at the F/T-verified contact the demonstration's own gap has
a distribution. Measured (`arrival_axis` in `contact_envelope_recut.json`; ⛔ this is `landing()`'s
prop-frame normal component, **not** `d1_arrival.gap`'s closing-axis projection — different
quantities, not conflated):

**pooled median −1.13 mm, sd 13.14, p5–p95 [−13.75, +35.16], fraction ≤ 0 = 54.37 %.**
Per subject the medians run −7.56 → +2.48 mm and the sds **6.87 → 24.01**.

⚑ **THE TWO AXES FAIL FOR DIFFERENT REASONS, AND ONLY ONE IS FIXABLE BY RECENTRING.**
* **In-plane:** a **systematic** offset (−11.1 mm vertical, same sign on **all 8** subjects,
  between-subject sd 3.1) **plus** spread. The envelope removes the offset and calibrates the
  spread ⇒ **decisive fix**, ordering restored at every `k`.
* **Along-normal:** **no systematic offset to remove** — the latch reference is already centred
  (median −1.13 mm, agreeing with the closing-axis probe's −0.22 mm). What remains is **pure
  dispersion**, sd 13 mm with a long positive tail to **+35 mm** — the behavioural lever again
  (the fist contacts with a part that is not the marker).

⛔ **So the envelope does NOT rescue an arrival RATE; it explains why no rate can work on that
axis.** Recentring buys nothing where the centre is already right. ⚑ **The defensible move is
therefore asymmetric: the envelope REPLACES the placement metrics, and RETIRES the arrival rate**
in favour of the residual-gap distribution read against the demonstration's own spread — which is
the same conclusion the reference probe reached from the other direction, now with a mechanism.
⚠ Per-subject calibration would help a little on this axis (P5's median is −7.6 mm) but the
dispersion dominates and no constant addresses it.

**A LIVE DEFECT FOUND WHILE CHECKING THE FLOORS — §127.12's fix was ONE INSTANCE, NOT THE CLASS.**
§127.12 removed `d3_phase_volume`'s hard-coded `reference_full_volume_delta_pts=6.56` on the rule
*"a frozen constant that encodes a MEASUREMENT is a stale comparator waiting to happen — freeze
thresholds, never measurements."* ⛔ **The sweep that followed it was incomplete.** Still
hard-coded, all measured under the **RETIRED cut** and all carried unchanged into `*_recut.json`:

| site | constant |
|---|---|
| `d3_person_arrival.py:97` | `FLOORS = arr_face 3.59 / 19.05, place_mm 3.45, v_star 0.0517` |
| `d3_knn_gap.py:120` | `FLOORS = arr_face_pts 3.59, per_fold 19.05` |
| `d3_lowdata_curve.py:58` | `FLOORS` via `LD.FLOOR_ARRFACE_PTS` (3.59) |
| `d3_phase_volume.py:245` | `reference_within_subject_delta_pts=0.62` — **in the very script §127.12 repaired** |

⚑ `d3_knn_k_sweep.py:511-513` does it **correctly** — `JERK60_FLOOR` / `JERK240_FLOOR` /
`VSTAR_FLOOR` are read live from `out["controls"]["spread"]`. That is the pattern to propagate.
⛔ **Consequence: every "inside the floor" verdict in the re-cut artifacts is judged against a
floor measured on the retired cut.** ⚑ This is §127.16's lesson recurring — *a fix verified on one
call site is not verified on the others* — and it is the second time the same sweep has come up
short. **Run the sweep as an AST/grep pass over all 44 scripts, not by fixing the site that
failed.**

**THE FULL STALE-CONSTANT SWEEP (2026-09-05) — 11 sites, not the 4 first spotted.**
AST pass over all 44 `experiments/d3_*.py`, run **twice** because the first pass covered only
module-level assignments — ⚑ *a sweep must assert its own coverage* (§123.7), and the second pass
(keyword arguments and in-function assignments) found **5 more**, including the one §127.12 missed
in the script it was repairing.

**CUT-DEPENDENT MEASUREMENTS — stale, must be read live:**

| site | constant |
|---|---|
| `d3_person_arrival.py:97,102` | `FLOORS` (3.59 / 19.05 / 3.45 / 0.0517) + `PRIOR` (2.9 / 12.6) |
| `d3_knn_gap.py:120` | `FLOORS` (3.59 / 19.05 / 3.45 / 210.2 / 0.0517) |
| `d3_lowdata_curve.py:58` | `FLOORS` (19.05 / 4.43 / 4.8 / 2.33 / 210.2 / 0.0517) |
| `d3_lowdata_cell.py:72,73` | `FLOOR_ARRFACE_PTS` 3.59, `FLOOR_PLACE_MM` 3.45 |
| `d3_knn_k_sweep.py:137,138` | same two |
| `d3_gap_feedback_robustness.py:89` | `FLOOR_ARRFACE_PTS` 3.59 |
| `d3_gap_scale_nested.py:101` | `FLOOR_PTS` 6.8 |
| `d3_hold_sweep.py:186` | `floor_on_face_pct` 4.8, `floor_rmse_mm` 4.43 |
| `d3_phase_volume.py:237` | `reference_within_subject_delta_pts` 0.62 — ⚑ **in the script §127.12 repaired** |
| `d3_abort_frontier.py:102` | `DEMO_CEILING_MM` 3.5 — *the demonstration's own worst on-axis advance*, so cut-dependent |

**LEGITIMATELY FROZEN — cross-corpus D2 references (D2 does not move under a D3 re-cut); label,
do not "fix":** `d3_loso.py:78` `D2_K2` incl. `demo_pooled_on_face_pct` 93.45;
`d3_prop_face.py:70,71` `D2_DEMO_ON_FACE_PCT` / `_REACH_PCT`; `d3_contact_annotation.py:54`
`D2_REPRO_MM`. **Cut-independent calibration:** `d3_latch_lever.py:45` `FIXTURE_OFFSET_MM`.
**True thresholds, correctly frozen:** `BIG_DISAGREEMENT_MM`, `DIVERGE_MM`, `OVERSHOOT_MM`,
`PARK_MM`, `baseline_window_s`.

⚑ **The distinction that makes the rule operable:** *freeze a THRESHOLD (a decision), never a
MEASUREMENT (an observation)* — and **a cross-corpus measurement from a FROZEN corpus is a
threshold in practice**, which is why the D2 references are admissible and the D3 ones are not.

## 2026-09-05 (cont.) — THE ORDER FLOOR FOR THE §128.8 SET (§128.9). The precondition is cleared, and it re-reads four claims

`experiments/d3_order_floor_v2.py` → `notes/d3/order_floor_v2_recut.json`, 8 folds × 6 fits
(loader order + 5 shuffles), **18 min**, run through `d3_recut_rerun.py`. Default reference builder
**asserted** (running it on `invariant` would zero the floor by construction); `k = 2` frozen by
**2σ convention**; scope declared as **training order only**.

| metric | median | max | | metric | median | max |
|---|---|---|---|---|---|---|
| `rmse_approach_mm` | 1.603 | 8.287 | | `apex_lead_ms` | **14.573** | **58.333** |
| `place_vert_mm` | 1.548 | 4.359 | | `backoff_mm` | 2.654 | 3.836 |
| `place_lat_mm` | 1.472 | 4.235 | | `survival` | 0.147 | 0.267 |
| `place_mm` | 1.687 | 3.599 | | `v_star` | 0.039 | 0.097 |
| `along_mm` | **5.033** | **13.822** | | `on_face_pct` | 2.500 | 5.000 |
| `jerk60` | 36.742 | 70.281 | | `envelope_pct` | **7.500** | **17.500** |
| ⛔ `jerk240` | **1970.6** | **3076.7** | | | | |

⚑ **1. THE CLAIM THAT STARTED THIS THREAD WAS NEVER RESOLVABLE EITHER WAY.** *"Models beat the
human on `on-face`"* = **3.75 pts against a 5.00 max floor.** ⛔ It could not have supported "better"
**or** "worse". The central-tendency mechanism (§128.3) explains **why it leans**; the floor shows
**it could never have carried a claim.** Two independent grounds to retire it.
⚑ **2. `jerk240` IS UNUSABLE** — floor **1971 / 3077**. Re-ordering the training set alone moves it
~2000. **Qualifies §115.1's "report both rates":** state the rate, but the 240 Hz arm **cannot
resolve an effect on this corpus**. `jerk60` is the usable one — and even there the demo-to-P0 gap
(~115) is only **1.6× the max fold spread**, so pooled only.
⚠ **3. `apex_lead_ms`'s max floor is 58.3 ms — EXACTLY §127.20's 58.3 ms effect**, and it comes
from **P7**, the same fold with the 13.8 mm `along_mm` spread. **§127.20 survives pooled and must
NEVER be read per fold.** *This is the risk that made the floor a precondition, and it fired.*
`backoff_mm` (5.91 vs 3.84 max) is comfortable — **the PAIR is safer than either half**, which is
the form §127.20 already mandates.
⚑ **4. THE STALE FLOORS WERE OVER-CONSERVATIVE — verdicts move BOTH ways.** `place_mm`'s retired
floor was **3.45**; measured it is **1.687 / 3.599**. Anything dismissed as "inside 3.45 mm"
between 1.7 and 3.4 **must be re-read**. Conversely `along_mm`'s floor (**5.03**) is far larger
than it was being treated as, and **confirms §127's kill of §117's closing-axis distinction** — the
0.44 mm KMP↔k-NN gap is an order of magnitude inside it.

✅ **Robust (clears the MAX fold spread):** `survival`, `v_star`, `backoff_mm`, `along_mm`-vs-zero,
and **the envelope's human-over-model gap, 18.13 pts at the frozen k = 2**.
⛔ **No KMP-vs-k-NN placement or closing-axis claim clears any floor.**

**Written up as §128.9**; §-INDEX row extended in all four files (verified byte-identical).
**NEXT:** fix the 11 stale constants to read live, then the full re-run.

**AMENDMENT, same session — `place_mm` / `along_mm` ARE usable; the earlier summary compressed
"no KMP-vs-k-NN separation" into something much stronger and wrong.** Scored against the **max**
fold floor: the KMP's `place_mm` **15.74** is **4.4×** its 3.60 floor and `along_mm` **−20.56** is
**1.5×** its 13.82 floor — **both RESOLVED against ground truth**. `dist` − KMP is **+8.67 mm**
placement (**2.4×** the floor); `hold` far outside. ⛔ **Only the between-model contrast fails**
(KMP vs k-NN: 0.46 mm placement, 0.28 mm along) — the §78 position with a floor behind it instead
of a p-value. ⚠ `along_mm`'s 1.5× is thin — pooled only. §128.9 amended in place.

**JERK — SHOULD THE DEMONSTRATION BE SMOOTHED? (Eric, 2026-09-05) — analysed, NOT run.**
⚑ **The premise needs correcting first: backdriven is not the same as NOISY.** The CA is the robot
and its EE comes from **analytic FK**, whose step noise is sub-millimetre (track-B invariant:
*smooth the HAND only, never the EE*). The jerk in the demonstration is therefore **real motion** —
the operator's tremor physically moved the arm — not sensor noise. **Smoothing it removes signal,
not noise.**
⚑ **And the bias runs the OPPOSITE way to intuition.** Demo `jerk60` ≈ **24.2**, P0 arm **139.8**.
Smoothing the demonstration **lowers** its jerk, so the model/demo ratio **RISES** and the model
looks **worse**. Smoothing the reference is therefore a *conservative* move, not a flattering one —
which makes it defensible, but it does not help the arm's case.
⛔ **THREE RULES THAT BIND ANY SUCH CHANGE.**
1. ⚑ **§91: a suppression rule applied to one arm must be applied to EVERY arm before any column is
   read.** Smoothing the demonstration alone **manufactures** the gap.
2. ⛔ **Smoothing the MODEL's output is simulating the controller** — precisely what the hardware
   check must **measure**, not assume (§71: *a heavily filtered controller passes a jerk plot by
   DISCARDING the command*). ⚑ The comparison is already **executed** (demo, FK) vs **COMMANDED**
   (model), and that asymmetry is more fundamental than any filter.
3. ⚠ §115.1: the two arms' effective bandwidths must match or the filter is partly comparing
   sampling rather than smoothness.
⚑ **THE VALUABLE VERSION IS A DECOMPOSITION, NOT A SMOOTHING** — and §128.9 already supplies half
of it. **`jerk240`'s order floor is 1971 / 3077**: the 240 Hz band moves by ~2000 when only the
training ORDER changes, so that band is **fit-dependent content, not task motion, for the model**.
The well-posed experiment is a **matched low-pass applied identically to every arm**, cutoff
pre-registered from the arm's own bandwidth (never from what makes the number look good), then
**re-measure the order floor at both rates**. It is decisive either way: if the floor collapses,
`jerk240` becomes usable and the 240 Hz gap is real; if it does not, jerk is a **60 Hz-only**
statistic and §115.1's *report both rates* narrows to *state the rate, report one*.
**Nothing changed; nothing smoothed.**

**THE 10 STALE CONSTANTS ARE FIXED (2026-09-05), and the count corrected from 11 to 10.**
New module `experiments/d3_floors.py` — **the single live source of measurement floors**, resolving
in order `order_floor_v2_recut` → `order_floor_v2` → `conj_floor_recut` → `conj_floor` →
`order_dependence_n8_recut` → `order_dependence_n8`, with **the source file recorded for every
floor** so an artifact can always say which cut its floors belong to. ⛔ **A missing floor RAISES**
— it never falls back to a literal and never returns a default, because a silent default is the
defect the module exists to remove.

⚑ **A SILENT SUBSTITUTION CAUGHT IN THE MODULE'S OWN FIRST DRAFT.** The alias table mapped
`arr_face_pts` → `envelope_pct`, which would have handed the **retired conjunction's** callers the
**envelope's** floor. They are different metrics with different floors (**8.33/16.67** vs
**7.50/17.50**) and the swap would have been invisible in every output. Aliases are now **spelling
only** — the same quantity under a different name in a different harness — with that rule stated in
the module.

⚑ **AND THE STALE VALUES WERE UNDERSTATED BY 2.3×.** The hard-coded conjunction floor was **3.59**;
the re-cut measurement in `conj_floor_recut.json` is **8.33 median / 16.67 max**. ⛔ Anything
previously declared "outside the 3.59 floor" between **3.6 and 16.7 pts was never resolvable** —
this is §128.9's *"verdicts move in both directions"* landing on the harshest side.

**Sites patched (9 files, 10 constants):** `d3_person_arrival` (FLOORS), `d3_knn_gap` (FLOORS),
`d3_lowdata_curve` (FLOORS), `d3_lowdata_cell` (×2), `d3_knn_k_sweep` (×2),
`d3_gap_feedback_robustness`, `d3_gap_scale_nested`, `d3_hold_sweep` (×2), `d3_phase_volume`.
**All nine import cleanly; AST parse clean across all 44 `d3_*.py`.**
⚠ One self-inflicted defect found and repaired: the import injector placed the new import **inside a
multi-line import statement** in `d3_knn_gap.py`. Caught by the import test, which is why the test
was run per-module rather than once at the end.

⚑ **COUNT CORRECTED 11 → 10.** `d3_abort_frontier.py:102 DEMO_CEILING_MM = 3.5` is measured on
**cell-A abort takes**, and aborts carry **no F/T impulse (0/28)** so `recut` returns them
**unchanged** — the same reason `abort_screen.json` is deliberately not redirected. It is a
measurement of a population **this cut does not touch**. ⚑ *The general lesson: "is it a
measurement?" is not the whole test — "does the change in force move the population it was measured
on?" is.* ⚠ Still a frozen measurement, still fragile to the next data-definition change; flagged.

**THE FLOORS THAT ARE NOW IN FORCE — verified by import, not by inspection.**

| constant | was (retired cut) | is (live) | Δ |
|---|---|---|---|
| `arr_face` pooled | 3.59 | **8.33** | **2.3× LARGER** |
| `arr_face` per fold | 19.05 | 16.67 | 0.9× |
| `place_mm` | 3.45 | 3.599 | 1.04× |
| `v_star` | 0.0517 | **0.0967** | **1.9× larger** |
| `jerk` (60 Hz) | 210.2 | **70.28** | **3.0× SMALLER** |
| `gap_scale_nested.FLOOR_PTS` | 6.8 | **16.67** | **2.5× larger** |

⚑ **Both directions, as §128.9 warned.** The conjunction and `v_star` floors were **understated**,
so claims previously called resolvable may not be. **`jerk`'s floor was OVERSTATED 3×**, so jerk
claims become **more** resolvable — the old 210.2 was suppressing real differences.
⛔ **Every affected verdict must be re-read on the re-run; none may be assumed to stand.**

## 2026-09-05 (cont.) — MATCHED LOW-PASS: REFUSED, and it corrects an over-call in §128.9 (§128.10)

`experiments/d3_jerk_filter.py` → `notes/d3/jerk_filter_recut.json`, 13 min, 48 fits, five cutoffs
in **one pass** (the fit does not change with the filter). Zero-phase Butterworth, applied
**identically to every arm including the demonstration** (§91); cutoffs pre-registered to bracket
physiological tremor (8–12 Hz).

| cutoff | demo `j60` | kmp `j60` | gap÷floor | demo `j240` | kmp `j240` | gap÷floor | kmp/demo |
|---|---|---|---|---|---|---|---|
| **none** | **24.3** | 133.2 | **1.55** | **821.5** | 5129.4 | **1.40** | 5.49 |
| 20 Hz | 17.5 | 110.3 | 1.51 | 83.5 | 384.2 | 1.52 | 6.29 |
| 12 Hz | 12.7 | 79.5 | 1.03 | 36.6 | 132.7 | 1.08 | 6.28 |
| 8 Hz | **21.8** | 52.7 | 0.57 | 62.9 | 74.5 | 0.16 | 2.42 |
| 5 Hz | **25.8** | 39.0 | 0.57 | 40.7 | 46.6 | 0.23 | 1.52 |

⚑ **THE DECISIVE RESULT IS THE DEMONSTRATION'S OWN COLUMN — a self-diagnosing control.** The demo
is **unfitted**, so under a genuine low-pass its jerk must fall **monotonically**. It does not:
**24.3 → 17.5 → 12.7 → 21.8 → 25.8** — it falls to 12 Hz then **RISES above where it started**.
⛔ **Below ~12 Hz the filter ADDS jerk** (Butterworth ringing + `filtfilt` edge transients, which a
third derivative amplifies). At 8 and 5 Hz the statistic measures **the filter**.
⚑ *This is exactly why §91 required filtering the demonstration too: had only the model been
smoothed, the 8 Hz row would read as a dramatic improvement (5.49 → 2.42) that is pure artifact.*

⛔ **CORRECTION TO §128.9 — I CALLED `jerk240` "UNUSABLE" AND THAT WAS WRONG.** The claim was made
from **the size of the floor alone, without ever computing the effect it had to bound** — §77's
shape, committed inside the section that catalogues §77. Measured: the demo-to-KMP `jerk240` gap is
**4307.9 against a 3076.7 max floor — it CLEARS at 1.40×**; `j60` clears at **1.55×**.
⚑ **A floor is not a verdict; it is one side of a comparison.** Corrected in §128.9 and in the
§-INDEX row of all four files.

**VERDICT: do not filter.** Best gap/floor under any cutoff (1.52 @ 20 Hz) ≈ unfiltered
(1.40/1.55), so filtering buys **nothing** while adding a parameter and, below 12 Hz, an artifact.
✅ **Report jerk unfiltered, at BOTH rates, pooled only** — §115.1 stands unqualified.
⚑ And smoothing would not have flattered the model: at every valid cutoff the ratio **rises**
(5.49 → 6.29), i.e. the model looks worse. ⛔ Scope unchanged and larger than all of it: these are
**COMMANDED** and the demonstration is **EXECUTED** — only the hardware check closes that.

## 2026-09-05 — THE FULL RE-EVALUATION (§129)

`experiments/d3_rerun_all.sh --slots 14`. 29 stage-1 artifacts + LOSO re-fit + figures
+ 8 gates. ~1 h 20 m wall. Every job `rc=0`, zero skips, **ALL 8 GATES PASS**.
Pre-run commit `179b597` is the recoverable point.

**Not one fit moved.** Exactly 7 JSON artifacts changed; everything else — including
`loso_n8_recut.json`'s per-take predictions and `contact_envelope_recut.json` in full —
is byte-identical to the commit. Pool 309/352, train 288, builder unchanged. So the
run's entire effect is the FLOOR CONSTANTS, and no verdict change is confounded with a
re-fit.

**Verdict flips (all three from the corrected floors, none from new data):**
* `knn_k_sweep` — smoothness claim **WITHDRAWN on D3**. `arr∧face` floor 3.59 → 8.33
  pulls `knn k=6400` into the matched set, where it beats the KMP at both jerk rates
  (62.1 vs 139.8 @60 Hz; 1845.3 vs 5824.2 @240 Hz). A LARGER floor withdrew it.
  ⚠ Criterion excludes `on-face %`, where k=6400 is 14.4 pts worse (~2.9× its floor).
* `gap_feedback` — the "HARDWARE REQUIREMENT" bounds largely dissolve (gain now inside
  the floor at nearly every cell).
* `gap_scale_nested` — null (floor 6.8 → 16.67; all inner spreads inside).

**Gaps found, not fixed:**
* ⛔ `d3_lowdata_curve` / `d3_lowdata_cell` are **absent from the driver's SCRIPTS list**
  and were never re-run — artifacts still dated 1 Sept, on the retired cut AND stale
  floors. `W_LOWDATA_WORK_ORDER.md` is unquotable until they run.
* ⚠ `phase_volume_recut` resolves its floor to `conj_floor.json`, not the `_recut`
  sibling — implies `conj_floor_recut.json` lacks the key.
* ⚠ `d3_contact_envelope.py` hard-codes `loso_n8_recut.json`, so run bare it mixes
  shipped-cut demos with re-cut predictions (§127.17 class).

**Three self-referential checks failed in-session (§129.6), all §77's shape** — a stale
`DONE` matched from a previous run, an exit audit that swept both runs and blamed this
one for an old failure, and a `pgrep` liveness check that matched its own command line
and could never exit. STANDING RULE: an append-only log is HISTORY, not STATE.

## 2026-09-05 (cont.) — W-LOTO (§130)

Built `d3_loto.py` (harness over `d3_phase_within`), `d3_loto_floor.py`, and added a
REACHABILITY GATE to `d3_recut_rerun.py`.

* ⛔ `d3_phase_within` is K=5 folds, NOT leave-one-out. No LOTO existed on D3.
* ⚑ Smoke test caught `for kf in range(K_FOLDS)` capping the loop at 5 — would have
  silently dropped 35 of ~40 takes per subject with the artifact looking complete.
* ⛔ First LOTO run was on the SHIPPED cut (loads *through* another module, so the
  harness patched a name nothing read). All gates PASSED because G1 compares to
  `loso_n8.json`, also shipped-cut. Fixed: the harness now counts loader calls and
  REFUSES + DELETES at zero. Correct run = 48 calls, LOSO row reproduces exactly.
* RESULT: within participant `v*` +0.0417 vs LOSO −0.0171; `apex_lead_ms` 20.83 vs
  58.3; `backoff_mm` 1.77 vs 5.91; RMSE 16.16 vs 20.67; jerk@60 128.6 vs 139.8.
  The §127.20 pair agrees with `v*`, which is §97's predicted direction.
* ⚑ ORDER FLOOR = 0.0000 on all 11 metrics — CORRECT: `d3_phase_within` uses
  `input_sorted_gmr_reference` (order-invariant). A passing positive control.
* ⛔ Which indicts §128.9's application: `d3_order_floor_v2` asserts the
  order-DEPENDENT builder, but knn_k_sweep / gap_scale_nested / gap_feedback /
  hold_sweep all use the order-INVARIANT one. §129 read floors from a different
  estimator. §129.2's verdict re-tested and ROBUST (withdrawn under both).
* ⛔ NEXT AND BLOCKING: a volume-matched control draw spread AT LOTO FOLD SIZE.
  Until it exists §130.3 is a direction, not a measurement.

## 2026-09-05 (cont.) — LOTO volume-matched control (§130.7)

`d3_loto_control.py`: 8 draws, K=10 random within-subject folds (train ~36 = LOTO
volume), order-invariant builder ASSERTED in code, 64 loader calls. 16 min.

Floor (peak-to-peak): rmse 0.54 | place 0.43 | along 1.09 | on_face 1.6 |
arr^face 2.2 | accept 2.5 | never 0.0188 | v* 0.005 | apex 4.17 | backoff 0.41 |
jerk60 5.8.

READ (Δ = LOTO − LOSO, paired on all 320 takes):
  CLEARS  v* 11.8x | backoff 9.1x | rmse 8.4x | apex 6.5x | place 6.2x | along 2.5x
  MARGINAL jerk60 1.9x | arr^face 1.1x
  INSIDE  on_face 0.6x

=> The TERMINAL-PHASE result survives and as a PAIR (§127.20). The CONTACT-RATE
   gains do not: "LOTO lands better" is NOT claimable, "LOTO arrives with
   velocity" is.

Deliberately NOT using knn_k_sweep's LOSO control column: it varies the TEST set,
but this contrast is paired on all 320 takes, so test-draw noise is absent. The
LOTO control varies training composition only. Residual caveat: the LOSO arm's
own training-composition noise is unpriced in a paired-compatible form, so the
ratios are optimistic.

§129.3's two flips robust BY DIRECTION: the correct floor (17.5) is larger than
the imported one (8.33/16.67) and both verdicts were toward null.

## 2026-09-05 (cont.) — the reading fix + D3_RESULTS_RECUT.md (§131)

* Redirect table was hand-maintained (3 files); audit found 33 scripts reading a
  shipped artifact with a _recut sibling. Now BUILT FROM DISK, 32 armed, 2 exempt
  (abort_screen, accept_band) with reasons. Every redirect prints.
* d3_floors gained control(metric, volume). Four order-invariant scripts switched
  off the order floor. ⚑ My prediction that this moves verdicts toward null was
  WRONG for half the metrics: rmse 8.29->3.39, jerk60 70.28->47.8,
  v_star 0.0967->0.0551 all make effects MORE resolvable. All four re-run.
* VERDICTS: nothing reversed. knn_k_sweep matched 8->10 arms, still WITHDRAWN.
  gap_scale_nested still null. gap_feedback 23/24 -> 24/24 inside floor (the
  hardware-requirement bounds fully dissolve). hold_sweep unmoved despite its
  RMSE bar halving.
* NEW: notes/d3/D3_RESULTS_RECUT.md (experiments/d3_results_recut.py), reads
  *_recut.json only, raises on a missing sibling. D3_RESULTS_TABLE.md keeps its
  stale banner and now points here.
* ⛔ OPEN: harness should write temp-then-rename — a killed run left a partial
  artifact with a fresh mtime and no verdict key that read as complete.
* ⛔ OPEN (untouched tonight): d3_lowdata_recut.py harness; 240 Hz jerk grid for
  LOTO; the 37 undeclared modules in the coverage gate.

## 2026-09-05 (cont.) — THE FOUR OPEN ITEMS, AND FIVE CUT-LEAKAGE DEFECTS THE WORK EXPOSED

Continuation of §131. All four items from the §131 hand-off were taken up. ⚑ **Three of
them were cheap; the fourth (the coverage read-and-decide) turned into the session's most
consequential finding, because reading the 37 undeclared modules is what surfaced that the
DEPLOYED artifacts were built on the RETIRED cut.**

### 1. Harness: temp-then-rename (§131.5's open item) — DONE and verified BOTH ways

`d3_recut_rerun.py` now points the target module's `OUT` at `<artifact>.partial` and
promotes it with an atomic `os.replace` only after the run returns **and** the reachability
gate passes. ⛔ Not hypothetical: **21 of the D3 modules checkpoint `OUT` mid-run**, so a kill
at any point left a well-formed partial under the artifact's real name.

Verified in both directions rather than by inspection:
* **promotion** — `d3_terminal_apex` re-run: artifact byte-identical to the pre-change file,
  gate `0.000e+00`, **no leftover `.partial`**.
* **the kill path** — same module killed at 25 s: the artifact kept its **original mtime**
  and was untouched. Under the old code this is precisely where a fresh-mtime partial
  appeared.
⚑ The temp name is DETERMINISTIC and seeded from a completed artifact, so `--resume`
(`gap_scale_nested`, `lowdata_curve`, `lowdata_cross`) still finds its checkpoint. A leftover
`.partial` is now **evidence a run died**, which is what §131.5 wanted.

### 2. The lowdata harness — DONE, and NOT as a standalone script

⛔ The obvious route was a `d3_lowdata_recut.py` on the `d3_loso_recut.py` precedent. **That
precedent predates all three of this driver's safeguards** — the from-disk redirect map
(§131.1), the reachability counter (§130) and temp-then-rename — so a new standalone harness
would have re-implemented, and so re-lost, every one of them.
✅ Instead the driver gained a declared `LOAD_IN` table: a module whose loader lives in a
sibling is patched there. **One mechanism covers all five lowdata front-ends**, which share
`d3_lowdata_cell`. The reachability gate still verifies it by COUNTING loader calls, so a
wrong entry fails loudly instead of producing a shipped-cut artifact.

### ⛔ 3. FIVE CUT-LEAKAGE DEFECTS, all found by RUNNING rather than by reading

**(a) `Path.read_text()` BYPASSES the §131.1 redirect map entirely.** The shim patches
`builtins.open`; `pathlib` calls `io.open` directly and never consults it. So the "32 armed
redirects" only ever covered call sites written as bare `open()`.
⚑ **Found because `d3_lowdata_stage0`'s G1 gate failed with the DEMONSTRATION among the
failing rows.** The demonstration is unfitted — it can only differ across a CUT. Reproduced
in three lines, then fixed by wrapping `Path.read_text/read_bytes/open` (writes never
redirected). ✅ **G1 then passed at `0.000e+00`.**
✅ **Blast radius CHECKED, not assumed: NO published verdict is affected.** Of the 9 scripts
reading a redirectable artifact through `Path.*`, 6 are self-reads of their own (already
patched) `OUT`, 1 is `d3_loso_recut`'s deliberate shipped comparator, and the two genuine
leaks — `d3_lowdata_stage0`, `d3_export_replay` — had never been run under the driver.

**(b) The redirect map was a STARTUP SNAPSHOT — a parallelism race.** `d3_phase_covariance`
gates against `amplification.json`; run alongside `d3_amplification`, it armed its redirects
at 17:33 while `amplification_recut.json` appeared at **17:38:15**, so its gate compared
ACROSS CUTS and failed by construction. ✅ Resolution is now **lazy, at read time**.
⚑ **Running jobs in parallel is not free when one reads another's output.**

**(c) An 11th STALE CONSTANT, in the arm being deployed.** `d3_preflight_pack_knn`'s
`REF_118_3` hard-codes §118.3's abort row (5.17 / 58.45 / 13.92 / 61.02) — an OBSERVATION,
which §127.12's rule forbids freezing. ⛔ **§128.6's sweep ran TWICE and asserted its own
coverage and still missed it**, because it scanned module-level assignments and keyword
arguments and this is an **in-function dict literal used as a gate reference** — a third
shape. ✅ Now read live from `abort_frontier.json` (redirected), raising if absent.

**(d) ⛔ THE REACHABILITY GATE HAS A BLIND SPOT — it proves the LOADER was reached, not that
the REPORTED NUMBERS came through it.** `d3_preflight_pack` re-ran with `rc=0` and
"reachability OK: 8 re-cut loader calls" and produced an artifact **byte-identical** to the
shipped one, because it `load_model()`s the KMP from `exports/kmp_runtime/` — a FROZEN
EXPORT — and replays `.npz` streams. The loader calls were real; the model was not re-cut.
⚑ §130's gate catches *"never called the loader"*; this is *"called the loader, but the
numbers come from a frozen export"*. **The tell was the k-NN arm moving (5.17 → 2.72 mm)
while the KMP arm did not move at all.**

**(e) The COVERAGE GATE cannot see `exports/`.** It scans only modules writing `notes/d3/*`,
so `d3_export_model` — which writes the deployed KMP store — is invisible to it. A second
blind spot of §129.5's shape. Driver gained a declared `NO_OUT` bucket to run it.

### ⛔ 4. THE DEPLOYED ARTIFACTS WERE ON THE RETIRED CUT (Eric: rebuild)

Found by the read-and-decide, from timestamps: `d3_export_knn` ran **09:40** and the
preflight packs **09:57** on 2026-09-04 — while `d3_contact_cut` was frozen at **13:52** the
same day — and none carried the driver's `cut` stamp, i.e. all were run BARE.
⚑ **For the k-NN this is not a scoring detail: the store IS the model.** It stores take
frames, and a take ends at the cut.

| | shipped (retired cut) | re-cut | Δ |
|---|---|---|---|
| training takes | 289 | 288 | −1 |
| **stored frames** | **65 339** | **52 669** | **−12 670 (−19.4 %)** |

⚑ **The take set barely moves; the frames fall 19.4 %** — so the reduction is almost
entirely **per-take shortening**, i.e. post-contact dwell stripped from nearly every take.
Those are exactly the frames §127.3/§127.4 identified as teaching the arm to retreat, and in
a k-NN they were **literally deployed**.
⚠ **Consequence for §126.1, which declared `k = 100` absolute:** the pool shrank, so k=100 is
now a **1.24× larger fraction** (0.0015305 → 0.0018987). §126.1's fraction argument must be
re-read.
⚑ The **KMP** runtime export was ALSO stale (`kmp_d3_deployment.npz` dated **Aug 26**) and
re-running its preflight could not fix it — see defect (d). Rebuilt via `NO_OUT`; export gate
PASS (mean 2.93e-13 m, var 1.62e-07 rel).
✅ Both export trees backed up under `exports/_backup_retired_cut/` before any rebuild.

### RESULTS FROM THE RE-CUT RUNS

**⚑ `d3_amplification` — the estimator's ONE surviving claim WEAKENS on the correct cut.**
§91 left **calibrated uncertainty alone** (§70) as the KMP's case. Re-cut, on the shipped
builder arm the KMP's eq.26 amplification median goes **1.115 → 0.959 — it crosses BELOW 1**,
while the k-NN's distance proxy sits at **1.140** and fails on **3 of 8** folds against the
KMP's **5 of 8**. ⛔ **On D3 re-cut the simpler estimator is the better-calibrated one by this
measure** — the reverse of §70 on D2. ⚠ **FLOOR NOT MEASURED**: `amplification` is not in
§128.8's set and has no control spread, so per §130.5 this is a **DIRECTION, not a
measurement**, and must not be cited as resolved until a volume-matched control exists.

**⚑ `d3_lowdata_curve` — W-LOWDATA arm A returns a NULL, and its own floor is what says so.**
Endpoints `k=1 → 7`: `arr∧face` **41.5 → 39.4** (natural), **44.2 → 37.2** (volume-matched).
⛔ Against the script's **own within-fold draw spread at k=1 — 58.4 pts (natural), 41.6
(volume-matched)** — the endpoint moves are **8–20× INSIDE the floor**. The frozen STOP RULE
(work order §7) fires: **write the null; do not fill in k = 2,3,4.**
⚑ Read against the script's OWN spread, not the imported floor: `d3_lowdata_cell` uses the
**order-invariant** builder, so an order floor is the wrong instrument here (§130.4).
⚠ At `k=7` the within-fold spread is correctly `None` — C(7,7)=1, only one draw exists — and
is recorded as absent rather than fabricated.
✅ Models sit far BELOW the demonstration throughout (`arr∧face` ~40 vs **74.1**), consistent
with §128's envelope.
⚑ One direction worth logging, not claiming: at these volumes the KMP is much smoother than
`knn k=100` (`jerk60` ~149 vs 222–381).

**`d3_abort_frontier` — aborts get SAFER under the re-cut, in both arms.** `knn [p0]`
commanded advance median **5.17 → 2.72 mm**, worst **58.45 → 25.65**. ⚑ This also **answers
the OPEN question about the abort family with evidence instead of a guess**: the test takes
are cut-invariant (0/28 aborts carry F/T), but the TRAINING pool is not, and the training-side
change moves abort behaviour materially. They needed the re-cut.

### COVERAGE: 37 UNDECLARED -> 0 UNREAD

Every one of the 37 was read. **20 decided and EXCLUDED with a reason** (latch/calibration
instruments that are cut-independent; the cut instrument itself, whose re-cutting would be
circular; the W-FT runs that BUILT the cut; answered one-off § audits; readers/figures).
**Lowdata moved from BLOCKED to a declared decision** now the harness gap is closed.
⚑ **17 are recorded in a NEW `OPEN` bucket — read, but the decision is not the reader's.**
The gate **still FAILS** on them, which is the existing design's intent; what changed is that
"undeclared" no longer conflates *nobody looked* with *looked, needs an answer*.
**UNDECLARED is now 0.**

### ⛔ ITEM 2 (240 Hz jerk grid for LOTO) — NOT DONE, and the premise was WRONG

`d3_loto`'s docstring says `d3_phase_within` "builds only the 60 Hz window". **Measured, it is
worse than that: `t_a` — the array used for arrival and `terminal` — has `dt = 16.67 ms`,
i.e. it is ALSO 60 Hz.** `sc_index()` subsamples the scoring stream 240 → 60.
⛔ So there is **no full-rate data anywhere in that scorer**, and adding `jerk240` is not a
window change but a **full-rate PREDICTION PATH** (4× the scoring points, every arm, every
fold) inside a shipped scorer — plus a re-run of `d3_loto` (320 folds) **and** of
`d3_loto_control`, since a jerk240 number with no LOTO-volume floor is unreadable (§130.5).
⚠ Deliberately **not attempted late in a session with a shipping deadline**, and it is not on
the critical path: LOTO is explicitly a **ceiling, never a deployment number** (§130), and its
`jerk60` was already only **MARGINAL at 1.9×** its floor. **Jerk from LOTO stays "@60 Hz"-
labelled and §115.1 remains unsatisfied for that arm.**

### ⚑ AND THE SAME BLIND SPOT HID A REVERSAL: THE KMP IS SAFER ON ABORTS ON THE RE-CUT

Defect (d) above was not merely untidy — **it concealed a result.** Once
`d3_export_model --folds` rebuilt the **per-fold** KMP stores (the deployment artifact alone
is not enough: `d3_preflight_pack` loads `kmp_d3_{subject}`, and those were still **Aug 26**),
the KMP preflight moved for the first time:

| commanded abort advance, 32 aborts | retired cut | re-cut | |
|---|---|---|---|
| **KMP** median / worst | 11.0 / 45.8 mm | **1.46 / 19.75 mm** | ~7× safer |
| KMP, commit +X axis | 18.2 / 63.4 mm | **2.9 / 30.1 mm** | |
| **k-NN** median / worst | 5.17 / 58.45 mm | **2.72 / 25.65 mm** | ~2× safer |

⛔ **This REVERSES §118.3 / §119.1.** Those sections measured the k-NN as *safer than the KMP
on an abort* (5.2 vs 11.0 mm median; the "convex combination cannot leave the demonstrated
envelope" mechanism of §119.1). On the corrected cut the ordering **flips**: the KMP is lower
on both the median (**1.46 vs 2.72**) and the worst case (**19.7 vs 25.65**).
⚑ The mechanism story is not thereby refuted — but the *observation it was invented to
explain* does not survive the cut, so **§119.1's extrapolation hypothesis is now explaining
something that is not there.**
⚠ **NO FLOOR.** Neither `cmd_advance_mm` nor its ordering has a measured control spread, so
per §130.5 this is a **DIRECTION, not a measurement.** ⛔ It must not be used to re-open
§126's deployment choice until a volume-matched control exists — it is flagged as the
strongest candidate for one.
⚑ **Both arms get substantially safer under the re-cut**, which is the coherent reading: the
retired cut trained both estimators on post-contact frames in which the arm keeps advancing
into a fist that is no longer there.

**CONFIRMED ON A PASSING GATE.** `d3_abort_frontier` was re-run after `d3_export_model --folds`
and `d3_preflight_pack` were corrected, and its reproduction gate now **PASSES at 3.46e-10**
against the re-cut preflight reference (median 1.4573, worst 19.7477) — where the first attempt
had failed at 54.14 mm against the stale one. Final rows: **KMP 1.46 / 19.75 mm**, **k-NN
2.72 / 25.65 mm**. ⚑ **The ordering reversal is therefore not a cross-cut artifact** — both
sides are on the frozen cut and the gate that connects them passes.

⚠ **STILL RUNNING at hand-off: `d3_lowdata_cross` (W-LOWDATA arm C2)**, ~80 min in, writing to
`lowdata_cross_recut.json.partial`. ⛔ Its `_recut` artifact does not yet exist, so
`W_LOWDATA_WORK_ORDER.md`'s banner lifts for **arm A only**; arms C1/C2 stay unquotable until
`lowdata_thin_recut.json` / `lowdata_cross_recut.json` are READ (thin has re-cut and is
unread; cross has not finished).

⚑ **ORCHESTRATION NOTE, worth carrying:** two runs were killed mid-flight when the background
tasks that launched them were reaped, and a relaunch briefly produced **two processes writing
the same `.partial`**. ✅ No artifact was corrupted — temp-then-rename meant the real files were
never touched, and the duplicate died during corpus load. **Launch long runs detached
(`setsid nohup`), and check for an existing process before relaunching.**

### ⚑ ARM C1 RE-READ (same session): the pre-registered prediction does NOT fire

`d3_lowdata_read` run under the harness as a **declared `CACHE_ONLY` reader** — it has no
loader of its own, and the pre-flight was refusing exactly the readers the redirect map exists
to serve, so `CACHE_ONLY` modules no longer need a `load_d3`. ⚑ **The redirect that made this
correct is tonight's pathlib fix**: `lowdata_thin.json → lowdata_thin_recut.json` fired through
`Path.read_text()`, the call shape that was silently bypassing the map before (§132.3a).
✅ Verified it genuinely re-read: the output differs from the shipped `lowdata_read.json`.

**C1 predicted** *"the paired KMP−kNN gap on `arr∧face` turns POSITIVE at some m ≤ 12, beyond
its paired within-fold spread"*. ⛔ **`FIRES: false`.** Every gap is NEGATIVE at every m and
every rule (**−0.91 … −14.37 pts**; `max_gap` −0.91, `max_frac_kmp_ahead` 0.25), and **the
trend runs against the hypothesis** — gaps widen as m rises (m=3 −0.91…−8.13 → m=18
−5.90…−14.37). **Scarcity does not turn the KMP into the better estimator on D3.**
⚑ C2's curation ordering **partially survives**: `bounds` is best for the KMP at m = 3/5/8
(`bounds − random` +8.03/+8.17/+5.70) but not at m = 12, and for the k-NN it fails from m = 8.
⚠ `d3_lowdata_read` defines `CROSS = notes/d3/lowdata_cross.json` at module scope and **never
reads it** (line 31 is its only occurrence) — checked before running, because if it were wired
up it would have mixed a re-cut thin arm with a shipped-cut cross arm. **Flagged in
`CACHE_ONLY`'s reason so the next person does not have to re-derive it.**

### ARM C2 (cross-person extreme scarcity) RE-READ — completes W-LOWDATA on the re-cut

`d3_lowdata_cross` finished `rc=0` at **19:11:52** (12/12 cells, ~1 h 55 m), artifact promoted
cleanly with no leftover `.partial`. Extreme scarcity: **7 / 14 / 21 takes TOTAL across 7
bodies**, scored LOSO.

⛔ **The KMP is behind the k-NN in ALL 12 cells** (`arr∧face` gap **−10.23 … −17.81 pts**,
`0 of 12` ahead), and the deficit does **not** shrink as takes fall.
⚑ **But every gap with a measurable null is INSIDE its own paired within-fold draw spread
(22.5–41.9 pts)**, so the reading is **"no resolvable separation in either direction, with a
uniform direction against the KMP"** — NOT "the k-NN wins". ⚠ `bounds` reports spread `None`
by construction (a coordinated rule gives one draw per fold): recorded, not fabricated.

⛔ **W-LOWDATA is now fully re-cut and read: arms A, C1 and C2 ALL fail to find the scarcity
regime in which the KMP overtakes the k-NN.** Arm A is a null on its own floor, C1's
pre-registered prediction does not fire and trends the wrong way, and C2 is uniformly negative
but inside its floor. **No cell in any arm clears its own floor in the KMP's favour.** The
work order's motivating hypothesis is not supported on the corrected cut.

## 2026-09-05 (cont.) — THE MISSING FLOORS, MEASURED. §132.6 IS CORRECTED IN PLACE

Both headline movements of §132 were flagged **DIRECTION, not measurement** because neither had
a control spread. Eric asked for the floors; both are now measured.

### ⛔ §132.6 CORRECTED — the amplification flip is INSIDE ITS FLOOR and is NOT claimable

`experiments/d3_amp_floor.py` → `notes/d3/amp_floor_recut.json`. ⚑ **No fit, and no new run —
the measurement already existed.** `d3_amplification` fits **8 volume-matched control draws**
and stores every draw's raw quantities; what was missing is that the amplification STATISTIC
was never computed ON those controls, only on the folds. **Leave-one-control-out** over the
existing draws gives the null distribution of the statistic.
⚑ **This is §130.7's situation again: the control already existed; the fix was a READING, not
a missing measurement.**

✅ **POSITIVE CONTROL PASSES: the null mean is 1.022 / 1.024** — a control draw, which holds
out no body, amplifies at ~1 exactly as it must. The construction is sound.

| arm | channel | null mean | **null spread** | observed median | folds < 1 |
|---|---|---|---|---|---|
| shipped | `kmp_eq26` | 1.022 | **0.666** | 0.959 | 4 |
| shipped | `knn_distk` | 1.007 | 0.397 | 1.140 | 3 |
| invariant | `kmp_eq26` | 1.024 | **1.223** | 0.597 | 5 |
| invariant | `knn_distk` | 1.005 | 0.285 | 1.104 | 3 |

⛔ **KMP − k-NN median gap: −0.181 against a 0.666 floor = 0.27× (shipped); −0.507 against
1.223 = 0.41× (invariant). INSIDE THE FLOOR ON BOTH ARMS.**
⛔ **And "the KMP's amplification is below 1" is ALSO not resolvable**: 0.959 sits 0.063 from a
null mean of 1.022 whose spread is 0.666.
⚑ **So §132.6's reading — "the simpler estimator is better calibrated on D3 re-cut" — is
WITHDRAWN as a claim.** What survives is much weaker and must be stated as such: *the KMP's
eq.26 amplification does not demonstrably exceed 1 on D3, and does not demonstrably differ from
the k-NN's proxy.* ⚑ **That is still a real loss for §70's case** — the D2 claim was that eq.26
stays above 1 on **every** fold while both k-NN proxies drop below — but it is a **failure to
replicate, not a reversal**, and the two must not be confused.
⚠ `knn_var`'s controls are ~1e-6, so its ratio is unstable and its null is wide (0.434–0.606);
reported, not hidden.

⚑ **METHOD NOTE, and it is the session's cleanest example.** §132.6 was written from a
**difference between two medians with no null attached** — 0.959 vs 1.140 read as a reversal of
§70. The floor was one derivation away from data already on disk. **§77's shape, committed in
the same session that re-derived three other floors.** ⛔ *A metric with an existing control is
not thereby a metric with a measured floor — the control has to be pushed through the statistic
the claim is made in.*

### ⛔ §132.5 CORRECTED — the abort "reversal" is INSIDE ITS FLOOR and the ORDERING FLIPS

`experiments/d3_abort_control.py` → `notes/d3/abort_control_recut.json`. 8 volume-matched
draws; each re-fits **both** arms on a different training sample and re-scores the **same 32
aborts**, so test-draw noise is absent by construction (§130.7) and the nuisance measured is
training composition alone. ⚠ **Declared compromise:** a LOSO fold has only ONE composition at
full volume, so each draw takes a 0.9 subsample of that fold's eligible pool — LOSO preserved,
and **conservative**, since a smaller training set is noisier.

| quantity | control mean | **spread** |
|---|---|---|
| KMP advance median | 2.370 | 1.349 |
| KMP advance worst | 24.901 | **19.286** |
| k-NN advance median | 2.518 | 0.809 |
| k-NN advance worst | 24.126 | 4.999 |
| **KMP − k-NN, median** | −0.148 | **1.369** |
| **KMP − k-NN, worst** | +0.776 | **15.313** |

⛔ **NOT RESOLVABLE, on either statistic.** Observed **Δmedian −1.26 against a 1.369 spread =
0.92×**; observed **Δworst −5.90 against 15.313 = 0.39×**. Both inside.
⚑ **AND THE DECISIVE STATISTIC IS THE ORDERING, WHICH A SPREAD ALONE CANNOT SHOW: the KMP comes
out safer on only 6/8 draws by median and 5/8 by worst.** On draws 2 and 6 the k-NN is safer;
on three draws it is safer on the worst case. **A "reversal" that flips on a quarter to a third
of training draws is not a reversal.**
⛔ **§132.5's claim is WITHDRAWN.** §118.3 / §119.1 are **not** overturned — but neither are
they confirmed on the re-cut: the honest statement is that **the abort ordering between the two
estimators is not resolvable on this corpus in either direction**, and §119.1's
convex-combination mechanism now has **no measured observation to explain**.
✅ **What DOES survive, and it is the safety-relevant part:** both arms' advance falls
substantially under the re-cut (KMP 11.0 → 1.46 mm median, k-NN 5.17 → 2.72), and that is a
*within-arm, across-cut* comparison, not a between-arm one. The retired cut trained both
estimators on post-contact frames in which the arm advances into a fist that is no longer there.

### ⚑ BOTH §132 HEADLINES ARE NOW WITHDRAWN — and that is the floors doing their job

Both movements were flagged **DIRECTION, not measurement** when first reported, precisely
because neither had a control. Measured, **neither survives**:

| claim | effect | floor | ratio | verdict |
|---|---|---|---|---|
| KMP safer on aborts (median) | −1.26 mm | 1.369 | **0.92×** | ⛔ inside; flips 2/8 draws |
| KMP safer on aborts (worst) | −5.90 mm | 15.313 | **0.39×** | ⛔ inside; flips 3/8 draws |
| k-NN better calibrated (shipped) | −0.181 | 0.666 | **0.27×** | ⛔ inside |
| k-NN better calibrated (invariant) | −0.507 | 1.223 | **0.41×** | ⛔ inside |

⛔ **Neither may be cited, and neither re-opens §126's deployment choice** — which is the
outcome the DIRECTION labelling was protecting against. ⚑ **The floors were the binding
constraint, exactly as §132.6 predicted they would be**, and in both cases the effect was
comfortably inside a null that took one derivation (amplification) or one 40-minute run (abort)
to obtain.

### ⛔ A THIRD INSTANCE OF THE FROZEN-EXPORT BLIND SPOT — AND IT WAS ON TOMORROW'S CRITICAL PATH

Found while writing the hand-off, from a number that **did not move when it should have**: the
k-NN pack's `check1` jerk ratios came back **identical to §126.7's retired-cut figures**
(×19.85 / ×52.99) even after the store was rebuilt.
⛔ **`check1` never rolls out the model.** It reads `cmd = a["expect_ee"][k]` — a **pre-computed
column in the frozen replay fixture** (`exports/*/replay_d3/`, dated **2026-09-04 09:41**, i.e.
before the 13:52 cut freeze). ⚑ **So hardware check 1 — the ×N jerk target the lab session is
specced against — described a command stream from the RETIRED cut**, for BOTH arms.
✅ Diagnosed by the `check2`/`check1` split: `check2` moved (5.17 → 2.72 mm) while `check1` did
not. **A partial move is the tell; a fully stale artifact would have looked like "nothing
changed under the re-cut", which is exactly what §132.3(d) looked like.**

✅ **FIXED:** `d3_export_replay` and `d3_export_replay_knn` declared in `NO_OUT` and re-run on
the frozen cut, then both packs rebuilt.

| arm | jerk ratio @240 Hz, median | p90 | max |
|---|---|---|---|
| KMP — retired cut | 11.37 | — | 41.55 |
| **KMP — re-cut** | **7.60** | 12.83 | **16.23** |
| k-NN (DEPLOYED) — retired cut | 19.85 | 30.91 | 52.99 |
| **k-NN (DEPLOYED) — re-cut** | **12.76** | 21.13 | **34.29** |

⚑ **The re-cut roughly HALVES the commanded jerk ratio on both arms** — the post-contact frames
were driving a large part of the commanded roughness. ⛔ **§115.1's ×11.4 and §126.7's ×19.85 /
×52.99 are superseded for check 1**; the deployed target is now **×12.76 median / ×34.29 max at
240 Hz**. ⚠ Still **COMMANDED, not executed** — the check exists precisely to measure whether
the arm can execute it.
⚑ The deployed arm remains the **rougher** of the two (12.76 vs 7.60), which is §126.7's
finding unchanged in direction.

⚠ **A MISTAKE I MADE AND CAUGHT, recorded because the recovery is the point.** I first
regenerated only `d3_export_replay` and **copied its output over `exports/knn_runtime/replay_d3/`**
— but the k-NN arm has its **own** fixture builder (`d3_export_replay_knn.py`) and its own
`expect_ee`; the two trees are **not interchangeable** (different file sets). The tell was both
packs suddenly reporting **identical** jerk (7.60/16.23), which cannot be true of two different
estimators. ✅ Restored from `exports/_backup_retired_cut/`, regenerated with the correct
builder, and both builders are now declared in `NO_OUT` with a warning not to copy one over the
other. ⚑ **The backup taken before touching `exports/` is what made this a five-minute
recovery.**

### ✅ THE DEPLOYMENT GATES RE-RUN ON THE RE-CUT ARTIFACT — all pass, and the numbers IMPROVE

⛔ **Found while answering "is anything left tonight": both §126 deployment gates were dated
2026-09-04 10:18 — before the 13:52 cut freeze — so the node's streaming, latency, refusal and
clamp evidence had been measured on an artifact that no longer exists.** A streaming gate that
passed on a different store is not evidence about this one. Declared in `CACHE_ONLY` (they read
the exported artifact and replay fixture, both already rebuilt, and no `notes/d3` input) and
re-run.

**k-NN arm (deployed) — G0–G5 all PASS**, and three numbers move materially:

| gate | retired cut | **re-cut (deployed)** |
|---|---|---|
| G1 streaming worst Δ | 2.22e-16 m, 48/48 takes | **2.22e-16 m, 48/48** (unchanged) |
| G2 determinism | byte-identical, 23 650 frames | **byte-identical, 22 220 frames** |
| G3 p99 latency | 0.0771 ms (1.85 % of cycle) | **0.0705 ms (1.69 %)** |
| ⚑ G3 **worst** query | **5.276 ms — OVER the 4.167 ms budget** | **0.131 ms** |
| G3 load time | 28.6 ms | 22.2 ms |
| G5 worst commanded speed | 7.105 m/s | **4.801 m/s** |
| G5 median % frames over clamp | 16.17 | **9.81** |
| G5 worst take % over clamp | 27.08 | **20.65** |
| G4 refusal paths | 3 asserted / 1 declared robot-side | unchanged |

⚑ **THE G3 WORST-CASE IS THE ONE TO NOTICE: the retired-cut store had a single query costing
5.276 ms against a 4.167 ms budget — a real-time overrun that the p99-keyed gate did not fail
on.** On the re-cut store the worst query is **0.131 ms**, 40× inside budget. The 19.4 % smaller
store removes the pathological neighbourhood as well as the post-contact frames.
⚑ **G5 says the deployed command stream is materially calmer**: worst commanded speed −32 %,
median take max speed **3.18 → 1.61 m/s**, and clamp exposure roughly halved. ⚠ `frac_takes_over
_clamp` is still **1.0** — every take crosses the 0.3 m/s clamp at some point, unchanged — so
this is *less* exposure, not *no* exposure, and G5 remains reported-not-pass/fail.
✅ **The KMP arm's Check 0 also passes on the re-cut artifact.**

### §132.11 — "IF THEY ARE INDISTINGUISHABLE, WHY NOT THE KMP?" (Eric). The answer is the one property that needs NO floor

⚑ **A fair challenge, and it forced the right framing: the arms are NOT symmetric, so
"indistinguishable" was my word about ACCURACY only and it under-described the situation.**

✅ **CONCEDED — two things are genuinely in the KMP's favour and are not withdrawn:**
* At the **deployed** configuration the KMP's commanded stream is **smoother**: jerk ratio
  **×7.60 median / ×16.23 max** at 240 Hz against the k-NN k=100's **×12.76 / ×34.29**.
  ⚠ §129.2 withdrew *"the KMP is smoother"* only in a **matched-accuracy** sense against
  high-`k` arms; at `k = 100` the KMP is the smoother arm and that stands.
* At low data volume it is smoother again (§132.7: `jerk60` ~149 vs 222–381).

⛔ **BUT THE THREE CITED ADVANTAGES DO NOT SURVIVE CONTACT WITH THIS CORPUS:**

1. **Covariance / calibrated uncertainty — TESTED TONIGHT AND IT FAILS TO REPLICATE.** eq.26
   amplification median **0.959**, below 1 on **4–5 of 8 folds**, and **not distinguishable
   from the k-NN's own distance proxy** (gap 0.27×/0.41× its floor). ⛔ Deploying *because of*
   the covariance would be deploying on an **untested premise** — and §105.6 already found P6
   the **worst fold on contact and the LEAST uncertain**, which is the wrong direction for a
   calibrated estimator. ⚑ Note the k-NN is not without a competence signal: `knn_distk` sits
   at 1.140.
2. **Via-point / endpoint conditioning — a real KMP capability that this architecture does not
   use.** §32 gives the DMP the approach, the **commit-relative frame** does the conditioning
   (§90: the output frame is worth **14×** the input frame), and contact ends the segment.
   An unexercised capability is not a deployed advantage.
3. ⛔ **Smooth extrapolation — INVERTS. In this application, leaving the training support IS
   the hazard**, and it is measured, not argued (`abort_envelope_recut.json`, §119.1 re-run on
   the frozen cut):

| window | KMP: takes leaving the demonstrated envelope | worst excursion | k-NN (k = 10 / 100 / 800) |
|---|---|---|---|
| abort (n=32) | **75.0 %** (was 65.6 % pre-re-cut) | **33.02 mm** | **0.0 %, 0.000 mm** |
| approach (n=320) | 7.8 % | **58.63 mm** | **0.0 %, 0.000 mm** |

⚑ **THIS IS WHY IT DECIDES, AND WHY IT IS DIFFERENT IN KIND FROM EVERYTHING WITHDRAWN TONIGHT:
a k-NN mean is a CONVEX COMBINATION of demonstrated targets, so it cannot leave their convex
hull. The excursion is exactly 0.000e+00 — algebra, not a measurement — so it needs NO FLOOR
and cannot be withdrawn by one.** It holds identically at k = 10, 100 and 800.
⛔ Both claims that died tonight died because an effect sat inside its control spread. **This
one has no control spread to sit inside.** ⚑ And track A invariant 7 said it before any of this
was measured: *a Gaussian kernel outside its training support extrapolates **smoothly, not
correctly*** — the excursion is the smoothness, arriving where it is not wanted.
⛔ **Scope, kept honest:** bounded by the demonstrations is **not** bounded by a safety envelope
(§126). The demonstrations were performed, never certified.

✅ **RECOMMENDATION UNCHANGED: ship the k-NN, k = 100.** ⚑ **The trade is now stateable in one
line — a smoothness ratio (COMMANDED, and hardware check 1 has not run) against a structural
bound on leaving the demonstrated envelope in front of a withdrawing human.** For a contact
interaction the bound outranks the ratio.
⚑ **AND THE DECISION NOW HAS A DEFINED TRIGGER FOR REVISION:** if hardware check 1 shows the
arm **cannot execute** the k-NN's ×12.76 commanded jerk while the KMP's ×7.60 is executable,
that is a real reason to re-open — and it is a *measurement to take tomorrow*, not an argument
to have tonight.

## 2026-09-05 (late) — §133: `n_ref` audited (NULL); the deployed `k` found to be inherited

Two hyperparameter fairness questions raised against the shipped configuration.

**Q1 — `n_ref`.** Both prior D3 sweeps (§104 test A, §121.6) ran under the RETIRED
`correspondence_gmr_reference`; the reported configuration had no neighbours. Built
`experiments/d3_nref_sweep.py` (registered: harness `LOAD_IN -> d3_loso_n8`, coverage EXCLUDED
with reason). 8 folds x n_ref {60,120,240,480}, one fit per cell (order floor is exactly 0.000
under the invariant builder), floors read LIVE from `knn_k_sweep_recut`.

    experiments/run_guarded.sh --mem 6G --slots 4 \
        python3 experiments/d3_recut_rerun.py d3_nref_sweep
    -> notes/d3/nref_sweep_recut.json   rc=0, 13m31s, 47 redirects armed, 8 loader calls

RESULT: NULL. Worst movement across an 8x range = 0.25x its floor (`arr∧face`; RMSE 0.18x,
on-face 0.08x). Reproduction gate PASSES at |dev| = 0.0 on 8/8 folds against
`loso_n8_recut`'s invariant arm -- the n_ref=120 cell IS the reported fit.
`n_ref` = 120 stands; it was never a risk to the online work (the KMP is not deployed and the
k-NN has no `n_ref`).

Caveat recorded, not acted on: `cov_median` falls with n_ref on 6/8 folds (pooled 0.300 ->
0.163). NO floor exists for it, so NO verdict. Consequence is a scope condition -- eq.26's
magnitude is n_ref-sensitive, so §110 and §132.6 are n_ref-CONDITIONAL, and the ratio-of-ratios
immunity is assumed not tested because the shift is non-uniform across folds.

**Q2 — is the k-NN compared fairly?** Verified in code, three ways: every k is fitted and
scored as a whole unit; no per-metric k selection exists anywhere; every reported table uses
`knn k=100` for every metric (and on D3 that is the k-NN's best only on `place_mm`).
THE COMPARISON IS CLEAN.

But the audit found the twelfth stale constant, and the first in a DEPLOYED artifact's own
rationale: `knn_d3_deployment.json`'s `selection_rule_evidence` cites `arr∧face` 3.59 (now 17.5)
and jerk@60 210.2 (now 47.8) -- both corrections point at a LARGER k. On the re-cut grid
`k = 800` is inside all four accuracy floors of `k = 100` and ~2.4x smoother at both rates.
NOT DECIDED: written into `notes/ONLINE_DEV_SETUP_20260906.md` §2a, gated on hardware check 1.

Also logged: `pkill -f "kill -0 <pid>"` matched its own command line and killed the enclosing
shell -- §129.6's trap, live, in this session.
