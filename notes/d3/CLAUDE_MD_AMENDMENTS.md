# Proposed `CLAUDE.md` amendments — the D3 era and the deployment hand-off

> **STATUS: STAGED, NOT APPLIED. Updated 2026-08-28 with section F (the phase-input closeout).** `CLAUDE.md` is **INBOUND** per its own
> DOCUMENT FLOW section: authored in the claude.ai project and copied in, so *"an edit
> here is overwritten on the next copy-in, and the project never sees it."*
>
> ⚑ **The local copy is one corpus era behind.** Its CURRENT FOCUS is dated **2026-08-20**
> and describes D2 as the live track with all offline work closed. Since then a **D3
> corpus (8 subjects)** was captured and fully evaluated (**§102–§114**), and a **gated
> deployment package** was shipped (**§115**). Patching two lines would not fix that —
> the file needs a re-distil from the project side. This file says what must change and
> why, ordered by how much damage the current text does if left as-is.
>
> Evidence for every item is in `kmp_development.md`, which is the outbound channel the
> project reads. Precedent: `notes/d2/CLAUDE_MD_AMENDMENTS.md`.

---

## A. ⛔ SAFETY-ADJACENT — two frozen rules in `CLAUDE.md` are now WRONG

These are the only items that could cause harm if left unamended, because both are read
in the first hour of a lab session with a robot powered up.

### A1. The frozen jerk reading rule names a signature its own control does not produce

**CLAUDE.md, CURRENT FOCUS item 2 (≈ line 82)** currently reads:

> ⚑ **Frozen reading rule: a heavily filtered controller passes a jerk plot by DISCARDING
> the command** — read jerk and tracking error together.

⚑ **Amended by its own negative control (§115.2).** Run against a deliberately
over-filtered stream, the scorer returns **jerk ratio 0.02 with 0.7 mm of tracking
error** — a low-pass strips the high-frequency content while barely moving the **path**.
⛔ **Sub-millimetre position error does not exonerate a controller.** Replacement:

> ⚑ **Frozen reading rule (§115.2): read the JERK RATIO first, and read it with tracking
> error — but ⛔ sub-millimetre position error does NOT exonerate a controller.**
> ratio ≈ 1 + small error = the arm reproduces the command; **ratio ≪ 1 + small error =
> the controller is FILTERING and position error cannot see it**; ratio ≈ 1 + large error
> = a lag or a saturation (this is where the CLIK clamp shows up).

**§77 instance 21, same shape as the other twenty:** the formula was never wrong; the
*expected signature* was drawn from intuition rather than from a control.

### A2. The ×4.3 jerk target is the wrong corpus, and the ratio is rate-dependent

**Both occurrences** (CURRENT FOCUS item 2, ≈ line 82; and the STATUS-block "one hardware
check still outstanding" paragraph, ≈ line 1349) quote **×4.3** with no rate attached.

⛔ That is a **D2** figure (§71): D2 corpus, **60 Hz** decimation, *centred* featurizer,
*ungated* prediction. The system now ships a **D3** model. On the stream the node actually
commands — causal, gated, armed window:

| rate | median | p90 | worst |
|---|---|---|---|
| **240 Hz (the node's own)** | **×11.4** | ×16.8 | **×41.6** |
| 120 Hz | ×7.8 | ×12.5 | ×18.2 |
| 60 Hz *(D2's rate)* | ×9.8 | ×17.3 | ×20.3 |
| 30 Hz | ×6.4 | ×12.9 | ×21.2 |

⚑ **Jerk RMS is a third derivative, so the ratio is not stable across sampling grids** —
the decimation *phase* alone moves it 2–3×, which is why **120 Hz reads lower than 60 Hz**.
⛔ **Do not write "D3 is 2.6× rougher than D2"**; that comparison is not resolvable at this
precision. What is solid: **every D3 rate exceeds 4.3**, consistent with §112's 1.36× peak
speed, and it is still better than any k-NN.

**New standing rule to add to the traps list:** *a derivative-order metric carries its
sampling rate or it carries nothing.*

---

## B. The STATUS block describes the wrong corpus

**CURRENT FOCUS (2026-08-20)** says *"ALL WORK ORDERS CLOSED. Offline work is DONE"* about
**D2**, and the track table lists **D2 as ACTIVE**. Both are superseded:

| | current text | should say |
|---|---|---|
| live track | **D2** — 5 subjects, 290 takes | **D3** — 8 subjects, `exports/D3_corpus_*`; D2 is the comparator, its budget spent |
| status | D2 offline work closed 2026-08-19 | **D3 evaluation complete 2026-08-26, §102–§114**; `notes/d3/D3_RESULTS_TABLE.md` is the table to quote |
| what remains | write-up, 2 hardware checks, live trial | unchanged in kind, plus **re-measure P1–P3's step-2 covariate by the in-bag method** (§114.4) |

⚑ **The "more data is being collected" note (2026-08-20) was fulfilled — that corpus is
D3, and the §98 terminal-velocity routes were carried into it and answered.**

---

## C. Findings that change what may be written

| | |
|---|---|
| **§120–§121** | ⚑ **The estimator question is CLOSED across the full volume range.** 36 cells, **3 → 253 demonstrations**, within- and cross-person, **oracle `k`** for the baseline: the KMP is **never ahead beyond a floor**. ⛔ Nothing may claim a low-data KMP advantage. ✅ The framing claim now carries *"at every training volume this corpus can reach"*. Standalone: `notes/d3/D3_LOWDATA_REPORT.md` |
| **§121.4** | ⚑ **NEW capture-design result: selection beats volume.** 14 takes at the design bounds (5.5 % of the corpus) reach `arr∧face` **87.5** vs **89.1** for all 253, matching the demonstration's **86.9**. `bounds` over `random` is **+8.8/+10.5 pts at five takes** — larger than any estimator gap |
| **§121.7** | ⚑ **A cross-volume k-NN comparison must fix NEITHER `k` NOR `k/pool`** — median winning `k` is 2,2,2,1,1 from m=3→18 but **50** at full corpus. Fixed `k=100` at 28 takes collapses `arr∧face` **82.5 → 32.5**, manufacturing a large fake KMP win. **Best-of-grid is the only safe parameterisation**, and it is conservative |
| **§121.6** | ⚠ **`n_ref` stops being a hyperparameter at low volume** — it moves the gap 5.9–6.1 pts against a ~5.0 gap. **Any low-volume KMP number must state its `n_ref`** |
| **§111.1** | ⛔ **`never_arrives` is RETIRED on D3.** Already marked in `notes/d2/METRICS_INVENTORY.md` |
| **§112** | §92's terminal-velocity fault **replicates on the median but the advancing fraction went 8 % → 50 %** — the better commit rule improved it; it is **not solved** |
| **§111.2** | ⚑ **A taller contact face helps the HUMAN, not the model** — §98.3's pre-registered miss-direction test, run and answered |
| **§113** | Transfer **survives both ways** at matched volume (D2→D3 **90.7** vs demo 90.0; D3→D2 **81.0** vs 93.4). ⛔ §100.3's **"+17 over the k-NN" does not survive** — it is +0.5/+1.1 inside a 5–8 pt spread. ⚑ Robust instead: **+53 pts over `dist`** on every draw. ⛔ A KMP-stability finding built on 3 draws was **withdrawn by the 4th** |
| **§114** | ⛔ **§101.2's fourth leg is WITHDRAWN** — D2's *r* = −0.081 for preferred height vs stature **does not reproduce** (D3 pass-2: **r = +0.798 over 378 mm**), but the correlation is **confounded with measurement method** and is not established either. ⚑ **New forward obligation: any accommodation analysis on D3 must condition on stature** |
| **§109** | ⚑ **The model ADVANCES at a withdrawing human — on 88 % of takes** — where the demonstration never exceeds 3.5 mm. Aborts are **free in training**. ⛔ **The covariance is NOT an abort detector** (1.34×) — the retreat region is *thinly supported, not unsupported* (6.8 % of training below −0.05 m/s) |
| **§110** | ⛔ **§70's AMPLIFICATION GATE DOES NOT REPLICATE ON D3** — median AMP **0.660**, below 1 on **5 of 8** folds, and the failure is **P5, the only genuinely hard body, whose covariance went DOWN**. ⚑ **The chain breaks at the SECOND link**: eq26↔support **ρ = +0.93**, support↔error **ρ = +0.24** — **eq.26 is a faithful distance-to-support meter; on D3 support no longer predicts error.** ⛔ **§70 was a property of a CORPUS, not of eq.26.** This is the single largest change to what may be claimed, and `CLAUDE.md` currently rests the estimator's case on it (§70/§71/§75/§76) |
| **§100.2 / §104** | ⚑ **Permuting the TRAINING ORDER alone** moves results **4.67 mm / 6.8 pts** on the worst fold — against a volume-matched control spread of 5.5 mm, i.e. *permuting the training set costs almost as much as re-drawing the entire test set.* §97's order-dependence in `correspondence_gmr_reference`, arriving with teeth. §104 shows an **order-invariant reference gives spread exactly 0.000**, but the fix is a **method change and is NOT adopted**. ⚑ **Measure that floor before reading any fold-level difference** — add to the traps list |
| **§115** | The deployment package, and the two scope corrections in section A above |
| **§77** | ⚑ The catalogue is at **twenty-one instances**, not thirteen — `CLAUDE.md` says *"Thirteen instances now"*. A **continuation table for 14–21** is now in `kmp_development.md` §77.C |

---

## F. ⚑ ADDED 2026-08-28 — the PHASE / PROXIMITY INPUT is closed, and NOTHING is adopted

**Evidence: `kmp_development.md` §116 (characterisation) and §117 (closeout).** This is the
last offline work on D3; **no more data is being collected** and the next step is live.

### F1. The one-line version for CURRENT FOCUS

> ⚑ **A closed-loop CA↔OA proximity ("gap") input was proposed, characterised and CLOSED with
> nothing adopted. `P0 [sep, closing]` remains the shipped input.** It buys **+6.5 pts** of
> arrives-and-on-face on D3 at full training volume — and **nothing at 30 takes**, and it
> **REVERSES on D2 (−5.8)**. ⛔ Its weight is **not identified at n = 8**. ⛔ Never write that a
> proximity input was adopted, or that `×0.5` is an operating point.

### F2. The four findings, each of which changes what may be written

| | |
|---|---|
| **§117.2** | ⚑ **The gain is VOLUME-CONTINGENT.** +6.56 pts at ~250 training takes, **−2.42** at 30 takes drawn from other bodies (control excludes +6.56 at **3.7 SE**, so a real negative). ⛔ An earlier "transfer mechanism" reading was **WITHDRAWN** — the within-subject arm is not volume-matched and only *looked* like a control. ⛔ D3 **structurally cannot** separate "needs volume" from "needs cross-body volume": the high-volume/same-body cell **does not exist** (no subject has ~250 takes). A **recording** limit, like §89.6's n = 6 |
| **§117.3** | ⚑ **§91 applied at last: the k-NN had never been given the channel.** `d3_phase_eval` builds its tree from `in_p0`, so every gap-vs-k-NN comparison was against a comparator without the channel. Matched: `knn[gap ×0.5]` **88.1** vs `knn[p0]` **87.5** — the channel adds **+0.6** to a k-NN and **costs 0.9** at ×1. **It is the KMP recovering a KMP-specific deficit, not a capability.** The KMP keeps **on-face 97.2 vs 95.9** and **~1.7× smoothness** (329 vs 575) |
| **§117.5** | ⚑ **The gap scale is NOT IDENTIFIED at n = 8.** Nested selection (inner LOSO over the 7 training bodies) picks ×1 on five folds, ×0.5 on one, ×0.25 on two — and **per-fold selection is 4.7 pts WORSE than simply fixing ×1** (80.31 vs 85.00). A selector that loses to its own default is not selecting signal. `×0.5` is an **observed but UNSELECTED** optimum |
| **§117.7** | ⚑ **IT DOES NOT REPLICATE ON D2 — it reverses** (−5.84 / −5.52 against D3's +6.56; gate: P0 reproduces `prop_face.json` per fold to 0.05 pts). ⛔ A **fourth outcome the pre-registration did not anticipate**: a total non-replication **cannot** discriminate volume from bodies, because D2/D3 differ on four axes at once and the **arrival regimes were never comparable** (D2 never-arrives **0.590** vs D3 **0.234**). ⛔ Do NOT read it as "bodies beat volume". **What it establishes: §116/§117 are a SINGLE-CORPUS finding** |

### F3. Two measurement rules to add to the standing traps list

| | |
|---|---|
| ⚑ **A per-fold floor and a POOLED floor are different quantities; neither substitutes for the other** | The `arr ∧ face` order floor is now measured (`notes/d3/conj_floor.json`, gate 0.000e+00): **per-fold max 19.05 / median 4.82 pts**, so only **5/8** folds resolve for ×0.5 and **3/8** for ×1 — but the **pooled** floor is **3.59 pts** and both headline gains clear it. §89 warned against reading a pooled spread as sampling noise when fold identity dominates; this is the same lesson from the other side |
| ⚑ **§111.1's `never_arrives` floor is HETEROGENEOUS and must be applied PER FOLD** | 20.51 pts on P4, 17.95 on P1, **0.00 on three folds**. It caught a wrong sign test (p = 0.016 → **0.062**, restricted to the 5 readable folds) inside §117's own first draft. ⛔ "Retired" is too blunt: quote folds that clear their own floor, with the floor attached |

### F4. What this does to the contribution — and it is not a loss

The phase input is reportable as a **well-characterised negative with a mechanism**: a
commit-anchored map has **no state**, supplying one **does** change arrival at full volume on one
corpus, and it **fails to transfer** to a second. ⚑ On this evidence that is a **stronger and more
honest contribution than an adopted input** would have been, and it leaves the KMP's case exactly
where §76 and §110 put it — **the framing, plus smoothness**, not a metric-visible estimator win.

⚑ **`accept %` is the one bar that could not be resolved offline** — §117.6's decision missed it by
**0.16 of a single take**. It is a proxy scored against a **frozen partner** and a **fixed face**,
and what it proxies for is physical. **`HARDWARE_CHECKS_FIRST_HOUR.md` check 2b** now prices it on
the bench with no participant, which is where this question belongs.

### F5. ⛔ REPORTING SCOPE — D2 is decision support, not evidence

**Ethics approval for the paper covers D3.** D2 may inform decisions in this workspace and **must
not appear in the paper at all**. A **consent constraint**, not a strength-of-evidence judgement.

* ⛔ **§117.7 (the D2 non-replication) is INTERNAL ONLY.** The decision does not rest on it.
* ⚠ **§113 is a D2↔D3 transfer study end to end and has the same exposure** — audit before use.
* ⚑ **Where D3 is contrasted with D2, the D3-internal result is the argument.** For the §70
  amplification gate that is **§110** (eq.26↔support ρ = +0.93, support↔error ρ = +0.24), not
  "but it passed on D2".
* ⛔ **One framing is withdrawn:** the phase input may NOT be written as *"fails to transfer to a
  second corpus"*. **Paper-safe, D3-only, and no weaker:** *supplying interaction state measurably
  changes arrival — but only at full training volume, only at a weight this corpus cannot identify,
  and without overtaking a k-NN that needs no such channel.*
* **The differences that make D2 non-substitutable** (record once, do not re-litigate): different
  commit rule (α-ratio vs corpus-constant height), different trial/cell structure, **no take-level
  admission QC** in its shipped tables (§86), narrower stature span (256 vs 378 mm), different
  arrival regime (never-arrives 0.590 vs 0.234).

---

## D. Reuse-table rows to add (the "do not rebuild" contract)

The registry is missing every D3 script. The deployment-relevant ones, at minimum:

| Need | Reuse |
|---|---|
| D3 loader / corpus gate | `experiments/dataset_d3.py` |
| ⚑ post-contact window for aborts (the loader **cannot** see a withdrawal) | `experiments/d3_post_window.py` |
| order-invariant reference selection (§104) | `experiments/d3_ref_construction.py::input_sorted_gmr_reference` |
| deployment model + LOSO fold artifacts, export-gated | `experiments/d3_export_model.py` |
| replay fixture, 48 takes / 23,650 frames, no robot | `experiments/d3_export_replay.py` → `exports/kmp_runtime/replay_d3/` |
| **check 0** — streaming state machine vs the fixture | `experiments/d3_pipeline_gate.py` → ✅ 1.85e-14 m |
| **preflight pack** — command streams + scorer for checks 1–2 | `experiments/d3_preflight_pack.py` → `exports/kmp_runtime/preflight/` |
| the shipped runtime itself (numpy + scipy, no `rclpy`) | `kmp_runtime/` |

---

## E. Not amended, deliberately

- **The D2-0 … D2-9 corpus contract and its invariants.** D3 has its own contract
  (`notes/d3/D3_PARSING_CONTRACT.md`); the D2 one is still correct **for D2**.
  ⚑ One D2 invariant explicitly **does not carry**: **D2-9 #6** (`commit_height_residual`
  as a mandatory covariate) is **demoted on D3**.
- **The workspace boundary, the document flow, and the "what NOT to build" list.** All
  still correct, and §115 was built inside them.
- **Anything capture-side.** The α re-freeze, recruitment and the taller-face capture
  remain decisions this workspace reports and does not patch.
