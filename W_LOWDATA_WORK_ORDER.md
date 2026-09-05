# W-LOWDATA — does the KMP earn its place when demonstrations are SCARCE?

> ✅ **RE-CUT AND RE-READ 2026-09-05 (§132.7). The unquotable banner is LIFTED for Arm A,
> and Arm A's answer is a NULL.** The family was re-run on the frozen contact cut through
> `d3_recut_rerun.py`'s new `LOAD_IN` table (§132.2), which closes the harness gap that had
> kept it on the retired cut. ⚑ **`d3_lowdata_curve` endpoints `k = 1 → 7` on `arr∧face`:
> 41.5 → 39.4 (natural), 44.2 → 37.2 (volume-matched)** — both move DOWN, and both are
> **8–20× INSIDE the script's own within-fold draw spread at k=1 (58.4 pts natural, 41.6
> volume-matched)**. ⛔ **The frozen STOP RULE (§7) fires: write the null, do not fill in
> k = 2,3,4.**
> ⚑ **Read against the script's OWN spread, not the imported floor.** `d3_lowdata_cell` uses
> the **order-invariant** builder, so an order floor is the wrong instrument here (§130.4);
> the within-fold draw spread is a volume-matched composition control at the cell's own volume,
> which is what §130.7 established the reading needs.
> ⚠ At `k = 7` the within-fold spread is correctly **`None`** — C(7,7)=1, only one draw exists
> — and is recorded as absent rather than fabricated.
> ✅ Models sit far BELOW the demonstration at every cell (`arr∧face` ~40 vs **74.1**),
> consistent with §128's envelope finding.
> ⚑ One DIRECTION worth logging and not claiming: at these volumes the KMP is markedly
> smoother than `knn k=100` (`jerk60` ~149 vs 222–381).
> ✅ **ARM C1 IS NOW RE-CUT AND RE-READ, AND ITS PRE-REGISTERED PREDICTION DOES NOT FIRE.**
> `lowdata_thin_recut.json` (22 cells, gates G8/G9 both PASS) read through
> `d3_lowdata_read` → `lowdata_read_recut.json`. C1 predicted *"the paired KMP−kNN gap on
> `arr∧face` turns POSITIVE at some m ≤ 12, beyond its paired within-fold spread"*.
> ⛔ **`FIRES: false`, and not marginally: every gap is NEGATIVE at every m and every rule**,
> from **−0.91 to −14.37 pts** (`max_gap` −0.91, `max_frac_kmp_ahead` 0.25).
> ⚑ **And the sign of the trend is against the hypothesis** — the gaps get *more* negative as
> m rises (m=3: −0.91…−8.13; m=18: −5.90…−14.37), i.e. the KMP is behind the k-NN at every
> scarcity level and is *least* behind at the very smallest m. **Scarcity does not turn the
> KMP into the better estimator on D3.**
> ⚑ **C2 (the curation-rule ordering) partially survives:** `bounds` is the best rule for the
> KMP at m = 3/5/8 (`bounds − random` **+8.03 / +8.17 / +5.70** pts) but **not at m = 12**,
> and for the k-NN it already fails at m = 8. The predicted
> *bounds ≥ stratified > random > clustered at every m* is **not** clean.
> ✅ **ARM C2's CROSS-PERSON CELL IS NOW RE-CUT AND READ** (`lowdata_cross_recut.json`,
> 12/12 cells, `COMPLETE`). Extreme scarcity, **7 / 14 / 21 takes TOTAL across 7 bodies**,
> scored LOSO. ⛔ **The KMP is behind the k-NN in ALL 12 cells** — `arr∧face` gap **−10.23 to
> −17.81 pts**, `0 of 12` cells with the KMP ahead, and the deficit does **not** shrink as
> takes fall (m=1/body **−12.8…−13.8**; m=3/body **−13.2…−17.8**).
> ⚑ **BUT NOTHING HERE IS RESOLVABLE, AND THAT IS THE HONEST READING:** every gap with a
> measurable null sits **INSIDE its own paired within-fold draw spread** (22.5–41.9 pts). So
> C2 supports **"no resolvable separation in either direction"**, with a **uniform direction
> against the KMP** — not "the k-NN wins".
> ⚠ The `bounds` rule reports spread `None` by construction (a coordinated rule gives one draw
> per fold), recorded as absent rather than fabricated — the same discipline as arm A at k=7.
> ⛔ **Taken together, arms A, C1 and C2 all fail to find the scarcity regime in which the KMP
> overtakes the k-NN on D3.** The work order's motivating hypothesis is not supported on the
> re-cut, and no cell in any arm clears its own floor in the KMP's favour.
> ⚠ §120/§121 were written on the retired cut; C1's re-read supersedes §121's within-person
> comparison, and **§121.5's "curated 14 takes beat all 253 for the KMP" is NOT re-tested by
> this run** (it is a full-volume contrast, not a thin cell).

> **STATUS: RUN AND CLOSED 2026-09-01. Results in `kmp_development.md` §120 (Arm A) and §121
> (Arms C1/C2).** Arm B as specified in §2.2 was **superseded by Arm C**, which asks the same
> within-person question at 3–18 takes instead of 4–27 and adds the cross-person extreme-scarcity
> cell; running it now would re-mine the same corpus for a range Arm C already covers.
> ⚑ **One hypothesis is left open and needs its own pre-registration: §121.5 — curated 14 takes
> beat all 253 FOR THE KMP (one cell, no draw spread, neighbours do not replicate).**
>
> **ORIGINAL STATUS: PRE-REGISTERED, AMENDED 2026-09-01 AGAINST THE CODE AND THE CORPUS.**
> ⚑ **Five amendments (A1-A5) were made before freezing, each because the order as first
> written conflicted with what `d3_admission.sets()`, `d3_loso._fold` or the realized take
> counts actually do.** They are marked ⚑A1..⚑A5 inline and listed in §8. Everything else
> stands as written. **Freeze this amended file before writing any code.**
> **SCOPE: D3 ONLY.** Ethics covers D3; no D2 arm, no D2 column, not internally either
> (§117 scope banner). D2's §89.2 result is the *motivation* for this order and must not
> appear in its output.
> **This reopens nothing.** `P0 [sep, closing]` remains the shipped input under every
> outcome below. No gap/phase arm appears anywhere in this order (§117 closed it).
> **Proposed artifacts:** `notes/d3/lowdata_curve.json`, `lowdata_thin.json`.
> **Proposed scripts:** `experiments/d3_lowdata_curve.py`, `d3_lowdata_thin.py`.

---

## 1. Why this exists — the empty cell in the record

After §91 (the k-NN gated fairly), §110 (the amplification gate does not replicate on D3)
and §118.1/§119.3 (at matched accuracy there is no readable smoothness difference), the
KMP's estimator-specific case on D3 is **thin at n = 352**. Everything that survives is a
statement about the *framing* — commit-relative output, derived commit, zero enrollment —
which a k-NN inherits for free.

**But every one of those comparisons was run at full corpus volume**, where a local
averager has ~5.9 × 10⁴ stored frames from ~250 takes and never needs to leave its own
support. **That is the regime most favourable to a k-NN and least favourable to a global
map, and it is not the regime pHRI LfD deploys in.**

⚑ **The open cell is (low training volume × estimator).** It has never been scored on D3:

| | KMP | k-NN |
|---|---|---|
| person curve, k = 1…7 bodies (§108.2) | ✅ scored | ⛔ **absent at every k** |
| volume-matched arm, 29 takes (§108.3) | ✅ scored | ⛔ **absent at every k** |
| frontier person curve (§116.8) | ✅ scored | ⛔ absent |
| within-person thinning (< 40 takes/body) | ⛔ **never run** | ⛔ **never run** |

**Two questions, and the second has never been asked in this project at all.**

* **Q1 — recruitment axis.** Does the KMP's advantage over a k-NN depend on the number of
  *bodies*, and does it survive to k = 7? The curve exists; the comparator does not.
* **Q2 — within-person axis.** D3 gives **44 takes/subject** (≈ 40 bump takes after the
  A-cell abort screen), designed for *spread* across cells (S 1–6, X-lat 7–14, X-vert
  15–18, X-obl 19–22, N 23–30, P 31–34, **A 35–38 = aborts**, Z 39–44). That is a large
  and deliberately redundant per-person set. **How few takes per person reach the same
  performance, and does the answer differ between the two estimators?**

**Why an effect is plausible rather than merely hoped for** — two mechanisms, both
structural, neither yet tested on D3:

1. **A global map interpolates across a thin, diverse training set; a local averager
   needs neighbours.** This is §86's mechanism read from the other side.
2. ⚑ **`k` is a FRACTION of stored frames and nobody has rescaled it.** §118.1: the full
   fold pool is ~5.9 × 10⁴ frames from ~250 takes (~236 frames/take). At 29 takes the
   pool is ~6.8 × 10³, so a fixed `k = 100` moves from **0.17 % to 1.5 %** of the pool —
   the k-NN's effective bandwidth widens ~9× as the corpus shrinks, and §118.1 shows
   large `k` is exactly where `arr∧face` collapses (49.1 at `k/pool` = 0.221).

⛔ **CONSEQUENCE, AND IT IS THE MOST IMPORTANT LINE IN THIS ORDER: a low-volume
comparison run at fixed `k = 100` would flatter the KMP for a reason that has nothing to
do with the KMP.** Any such result would be withdrawn on first review. `k` is swept as a
fraction throughout, and the absolute-`k` arm is reported only as a labelled artifact of
the wrong parameterisation.

---

## 2. Design

### 2.1 Arm A — the person curve WITH the comparator (Q1)

⚑ **A4 — FORK `experiments/d3_knn_k_sweep.py`, NOT `d3_ntrain_curve_n8.py`.** The order
first named the curve script, but it scores through `d3_loso._fold`, which returns RMSE /
`on-face` / `cov` / `dsup` and **hardcodes `KNN_K = 100`** — it has **neither primary
metric** (`place_mm` needs the prop-frame decomposition `Rc.inv().apply(P[-1] - p_demo[-1])`)
**and no multi-`k` path at all**. The sweep script already carries `place_mm`, the per-take
`never_arrives` flag that forms `arr∧face`, the chunked one-pass multi-`k` tree query, the
gated/ungated split, jerk at both rates and the global-mean positive control.

**So: fork `d3_knn_k_sweep.py` as the cell runner; borrow ONLY the draw / body-combination
machinery and the volume-matched budget rule from `d3_ntrain_curve_n8.py`. Modify neither**
(§89.6's sibling pattern — §108.2's and §118.1's numbers must stay independently
reproducible). Inherit the curve script's seeds and draw construction unmodified.

**Structure — one shared runner, two thin drivers, two artifacts:**

| file | role |
|---|---|
| `experiments/d3_lowdata_cell.py` | fork of the sweep's fold loop, parameterised on a **training-index selector**; converts `k/pool` → absolute `k` per cell; emits per-take rows |
| `experiments/d3_lowdata_curve.py` | Arm A driver → `notes/d3/lowdata_curve.json` |
| `experiments/d3_lowdata_thin.py` | Arm B driver → `notes/d3/lowdata_thin.json` |

* **Bodies** `k ∈ {1, 2, 3, 4, 7}`, both existing arms: `natural` and `volume_matched`
  (29 takes throughout — the minimum any one body contributes).
* **Estimators, all through the SAME rollout machinery** (§91; §118.1 found
  `d3_phase_eval.py:261` dispatching baselines outside the gate — check the fork does
  not inherit that):
  * `kmp P0 [sep, closing]`, gated, hyperparameters **frozen**, nothing re-tuned;
  * ⚑ **A3 — `knn` at `k/pool ∈ {0.0002, 0.0009, 0.0017, 0.0069, 0.0553}`**, recomputed
    per cell from that cell's own frame count. **Five settings, not seven, and each one is
    a named landmark on `knn_k_sweep.json`'s own full-corpus curve** rather than a round
    number — the four dropped k values sit on monotone stretches between retained points,
    so nothing about the U-shape (§119.3) is lost:

    | `k/pool` | full-corpus `k` | why this one | `arr∧face` | `place_mm` |
    |---|---|---|---|---|
    | 0.0002 | 10 | the low-`k` end — roughest, highest `v*` (0.116) | 86.2 | 20.06 |
    | 0.0009 | 50 | ⚑ the **`arr∧face` peak** | **89.1** | 19.36 |
    | 0.0017 | 100 | the shipped comparator — and see the identity gate G6 | 87.5 | 18.06 |
    | 0.0069 | 400 | ⚑ the **`place_mm` peak**, RMSE near-best | 81.9 | **17.29** |
    | 0.0553 | 3200 | the collapsed / over-smoothed regime | 62.2 | 18.76 |

  * `knn k = 100` **absolute**, carried as the *mis-parameterised* reference so the
    confound in §1 is visible in the table rather than argued about.
    ⚑ **A3b — this is now an INSTRUMENT, not just a labelled artifact.** At full corpus
    volume `k/pool = 0.0017` **is** `k = 100` (median pool 57 846 → k = 98), so the two
    arms must agree at the Arm A `k = 7 natural` cell and **their divergence anywhere else
    IS the §1 bandwidth confound, measured rather than argued.** See gate **G6**.
  * ⚑ **A3c — `k` is `max(1, round(frac × pool))` and the REALIZED `k` is reported per
    cell** (that is G4). At Arm B `m = 4` the pool is ~6.4 × 10³ frames, so `0.0002 → k = 1`
    and `0.0009 → k = 6`: **the two lowest fractions lose resolution exactly where P1 is
    being tested**, and `k = 1` is a genuine 1-NN returning a single stored frame. That is
    a legitimate arm, but ⛔ **where two fractions collapse to the same realized `k`, the
    cell is reported ONCE and merged, never twice as though it were two measurements.**
  * `dist` and `hold` unchanged, as the standing floor and ceiling.
* **Draws:** ≥ 4 per cell, read against their spread (§97 — a single draw returned the
  opposite verdict on the jitter mechanism and would have published a negative).

### 2.2 Arm B — within-person thinning (Q2), and the thinning RULE is the finding

⚑ **A2 — the grid is `m ∈ {4, 6, 8, 12, 20, 27}`, plus a separate `m = all` degenerate
cell.** The order first wrote `m ∈ {…, 30, 40}` with *"`m = 40` is the full corpus"*.
**It is not: `m = 40` is unreachable for six of the eight bodies.** Realized training takes
per body are **29 / 35 / 32 / 40 / 39 / 35 / 42 / 37** (D3_P1…P8), i.e. **27 / 34 / 30 /
38 / 38 / 33 / 40 / 36** once cell A is set aside. A cap of 40 is therefore "all takes" for
six bodies and a real cap for two — **the same silently-unfillable-budget class of bug that
G2 exists to catch** (§108.3's median-takes budget, which emptied four of eight folds).

**Hold bodies fixed at 7 (full LOSO), thin the takes each training body contributes:
`m ∈ {4, 6, 8, 12, 20, 27}`** — 27 is the largest cap every body can fill. ⛔ **The
degenerate cell for G1 is `m = all` (uncapped), NOT `m = 27`.** Every cell reports
**realized takes per body**, and a cell where any body cannot fill its budget is a **failed
cell, not a smaller one**.

⚑ **Three thinning rules, and the contrast between them is the deliverable the capture
side actually needs:**

| rule | construction | what it answers |
|---|---|---|
| **`stratified`** | draw `m` takes spread across the design cells, ⛔ **never from A**, and never omitting Z | *what a well-designed short session buys* |
| **`random`** | uniform over the body's bump takes | the null the other two are read against |
| **`clustered`** | `m` takes drawn from as few cells as possible | *what a lazy session costs* — the negative control |

⛔ **`hand_start_cue` is crossed over all 38 non-Z takes on D3 (§99.5), so any thinning
rule that shifts the cue balance confounds the comparison.** `stratified` and `clustered`
must both report their realized cue balance in the artifact, and a cue-balance shift is a
**reported covariate**, not something to correct away post hoc.

⚑ **A1 — CORRECTED, AND G1 CANNOT PASS AS THE ORDER FIRST WROTE IT. A-cell takes ARE in
the shipped training set.** The order said *"A-cell are excluded from training and from
every contact statistic"*. Verified in code: `d3_admission.sets()` sends only
`role == "drop"` and `role == "eval_only"` (advanced aborts) out of `train`; the
**hold-confirming aborts stay in**, and `d3_loso.py` fits on them — **13 of 289 training
takes, 1–2 per body** (2/1/2/2/1/2/2/1 across D3_P1…P8). Only the *scoring* set filters
them (`SC = {i for i in S["score"] if meta[i]["cell"] != "A"}`).

⛔ **Consequence: a thinning rule that never draws from A does NOT reproduce
`loso_n8.json`, so G1 would fail for a reason that has nothing to do with thinning.**

**The corrected rule:** thinning draws from the shipped `TR` set **as-is, A-eligible**;
A-cell exclusion applies to **contact statistics only**, which `SC` already enforces
(D3 parsing contract §1 — pooling them into a contact statistic inflates the
vertical-offset spread ~10 → ~35 mm). The `stratified` rule treats A as one more cell to
spread across; `clustered` may land on it like any other.

### 2.3 The hyperparameter that is NOT frozen, and it must be reported

⚠ **`n_ref = 120` is a fixed GMR reference count.** At `m = 4` × 7 bodies the training set
is ~28 takes ≈ 6.6 × 10³ frames, so 120 reference points is a **radically different
reference density** from the full corpus's ~5.9 × 10⁴. **A low-data KMP advantage that is
really an `n_ref`-density artifact is not a KMP advantage.**

**Required:** a secondary sweep `n_ref ∈ {40, 80, 120}` at the three smallest `m`, reported
as a spread beside the primary. If the primary effect moves more than that spread,
⛔ **the headline is an `n_ref` finding and must be written as one.**

⚠ **Second known order dependence:** `correspondence_gmr_reference` picks its reference
inputs by `np.linspace` over the **concatenated sample index**, so the fit depends on the
order demos are passed in (§97.3). Seed and record the order in every cell; the training-
order floors below exist because of this.

---

## 3. Gates — run these BEFORE reading any result cell

| gate | bar | why |
|---|---|---|
| **G1 — full-corpus reproduction** | ⚑**A2**: Arm B at **`m = all`** (not `m = 27`), all three rules, reproduces `loso_n8.json` per fold at **0.000e+00** | at full volume the three rules are the same set — but only if the cap is uncapped and ⚑**A1** keeps the hold-confirming A takes eligible |
| **G2 — endpoint agreement** | Arm A `natural` vs `volume_matched` at `k = 1` agree to **< 0.1 pt** `on-face` | ⚑ this is the free degenerate cell that caught §108.3's first, biased run (median-takes budget → empty-slice `np.mean`, reading 83.5 vs 88.8). ⚠ **A5 — it is a CONSISTENCY check, not an identity.** `ntrain_curve_n8.json` already reads 88.75 vs 88.67 (0.08 pt, passes) but the two arms are **not the same fits**: natural `k=1` trains on that body's *own* count (median 36), volume_matched on 29. Only the minimum-count body agrees by construction. **State that distinction; do not let it read as 0.000e+00.** |
| **G3 — demonstration invariance** | the unfitted demonstration rows are identical across every cell | they cannot depend on training volume |
| **G4 — `k/pool` arithmetic** | for each cell, the realized absolute `k` reproduces the requested fraction to ±1 frame | the entire §1 mechanism rests on this |
| **G5 — checkpointing** | artifact written after **every cell**, resumable | §108.2's method note: a 2 h job that cannot be stopped safely is a job that gets run twice |
| ⚑ **G6 — `k=100` identity (NEW, A3b)** | at Arm A `k = 7 natural`, `k/pool = 0.0017` and `k = 100` absolute agree **per take, per metric, to 0.000e+00** | at full volume they are arithmetically the same arm. If they do not agree, the fraction→`k` conversion is wrong and **G4 passed on a coincidence**. Everywhere else their divergence is the §1 confound, quantified |
| ⚑ **G7 — reference arm (NEW)** | every cell runs the `invariant` reference builder (`input_sorted_gmr_reference`) and records its seed + realized demo order | §104: the shipped arm's training-order floor is ±4.4 mm, which at low `m` is a large fraction of the effect. Thinning re-orders the demos on **every draw** — §2.3's `np.linspace` order dependence would otherwise be sampled, not controlled |

**Positive control:** carry `k/pool = 1.0` (the global mean). It must reproduce §118.1's
`k = N_train` row behaviour — accuracy destroyed, jerk → 0. If it does not, the harness is
wrong.

---

## 4. Reading rules — frozen before the run

**Primary metric pair, matching §118.1's pre-registered pair so the two orders are
commensurable: `arr∧face` and `place_mm`.** Approach RMSE, `on-face %`, `never`, `jerk@60`,
`v*` and `eq.26 cov` are reported as secondaries. ⛔ **Do not re-match on a different metric
after seeing which reads better — that is §117.6.** §119.3 binds: accuracy is **U-shaped**
in `k` (peaks at 50 / 400 / 800 for `arr∧face` / `place` / RMSE), so a matched set is
metric-dependent and the conditionality travels with the claim.

**Floors — apply before reading anything** (`D3_STATE_OF_PLAY.md` §3, §118.0):

| metric | floor | scope |
|---|---|---|
| approach RMSE | 4.43 mm | pooled |
| `on-face %` | 4.8 pts | pooled |
| `arr∧face` | **pooled 3.59**; per fold max 19.05, median 4.82 | ⚑ pooled for a headline, per-fold for a fold |
| `cov_median` | 2.33 | pooled |
| RMS jerk @60 Hz / @240 Hz | 210.2 / 2269.5 | pooled |
| `v*` | 0.0517 m/s | pooled |

⚑ **Draw the null WITHIN FOLD, never pooled.** On both corpora the pooled `on-face` spread
is 3–7× the within-fold spread and is dominated by *which body is tested* (§89.2, §108.2).
**A saturation curve read on pooled spread says "still rising" when it is flat.**

⛔ **Contact metrics pass through a ~90 mm fist lever** (no prop marker on D3). Quote no
contact number with implied accuracy better than ~12–17 mm. `place_mm` / `along_mm` are
immune (EE-vs-EE, the fixture transform cancels) — a second reason they lead here.

⛔ **`on-face %` is not a fidelity metric on D3** (§105.3): the model out-scores the
demonstration because it corrects the demonstration's own low bias. It is a secondary.

---

## 5. Predictions, with their traps — record these, do not retro-fit

| # | prediction | falsifier | ⚑ trap if it fires |
|---|---|---|---|
| **P1** | On the **fraction-swept** k-NN, the KMP − k-NN gap on `arr∧face` is **larger at low volume than at full volume**, in the KMP's favour, and the difference clears the pooled floor | gap flat or negative across the volume range | if it fires only on the **absolute `k = 100`** arm, ⛔ **it is the bandwidth confound of §1 and NOT a result** |
| **P2** | Arm B: `place_mm` for both estimators is within its floor of the `m = 40` value by **`m ≈ 12–20`** — i.e. most of the per-person set is redundant | still improving at `m = 30` | ⛔ do not read a plateau as "12 takes is enough" without the `clustered` arm attached — see P3 |
| **P3** | `stratified` ≥ `random` > `clustered` at every `m`, with the gap widening as `m` falls | rules indistinguishable → **the cell design buys nothing and the capture ask changes** | if `clustered` matches, the coverage grid is not doing what D2_CAPTURE_PLAN §45.4 assumed |
| **P4** | The KMP's advantage, if any, is **larger on `place_mm` than on `arr∧face`** — consistent with §87's *"as well-placed, slightly laggier"*, which replicated across corpora | advantage concentrated on arrival | an arrival advantage would contradict §117.3/§118.1 and needs a mechanism before it is believed |
| **P5** | `eq.26 cov` separates the estimators at low `m` more than accuracy does — §108.3 found calibrated uncertainty is the channel **bodies** buy (12× across the body range at fixed volume vs 1.34× for +224 takes) | cov tracks accuracy | ⛔ §110 stands regardless: eq.26 is a **support meter**, and on D3 support does not predict error (ρ = +0.24). A cov separation is **not** a competence claim |

⚑ **Pre-registered null result is a publishable outcome.** If P1 does not fire on the
fraction-swept arm, the honest finding is *the framing is the contribution at every
training volume this corpus can reach, and the estimator choice is free* — which is
already where §89.5, §91 and §110 put it. **Do not go looking for a metric on which it
fires.**

---

## 6. What each outcome licenses in the write-up

| outcome | writable |
|---|---|
| **P1 fires on the fraction-swept arm** | *the KMP's advantage over a non-parametric regressor is a **low-data** advantage; at the volumes pHRI demonstration collection actually reaches, the estimator earns its place* — ⚑ this is a materially stronger claim than parity at n = 352 and it reframes §91/§110 as *scope*, not *loss* |
| **P1 fires only on absolute `k`** | ⛔ nothing. Report the confound and stop |
| **P1 null, P2/P3 fire** | *the per-person set can be cut ~3× with a stratified design at no measurable cost, and the cell structure — not the take count — is what carries it* — a **capture-design** contribution, directly actionable for the next corpus |
| **all null** | the contribution stays exactly where §76 / §89.5 / §110 put it: **the framing, plus smoothness**. Write it as a measured scope statement, not a hedge |

⛔ **§78 still binds on every cell above.** These are offline proxies for fidelity to a
recorded demonstration, **commanded not executed**, scored against a **frozen partner**.
The object is a robot that meets a stranger's fist in a way that works for them.

---

## 7. Cost and sequencing

Arm A is ~5 body-counts × 2 arms × ~10 estimator settings × ≥ 4 draws × 8 folds. Arm B is
7 `m` values × 3 rules × ~10 settings × ≥ 4 draws × 8 folds, plus the `n_ref` side-sweep.
⚑ **COST ANCHOR — MEASURED, not projected off §108.2.** The full k sweep (8 folds × 11 `k`
× gated/ungated) ran in **16 min wall**
(`notes/d3/_runs/experiments_d3_knn_k_sweep_20260831_144417.log`, 14:44 → 15:00). With A3's
five settings and gated-only, a **full-volume** cell is ~8 min; low-volume cells are cheaper
(smaller KMP fit, smaller tree, smaller `kmax` gather). Stage 2 ≈ **35–50 min**; stage 3 ≈
**4–6 h**, checkpointed. ⚑ **Stage 0 additionally TIMES one low-volume cell and extrapolates
before stage 3 is committed**, so the 4–6 h is a measurement and not a projection. All runs
go through `experiments/run_guarded.sh` (one heavy run at a time, BLAS pinned to 1 thread).

**Run order — cheapest falsification first (asymmetric gates, standing practice):**

1. ⚑ **Stage 0 — G1–G4, G6, G7 on a single fold** (~5 min). If G4 or G6 fails, nothing else
   is worth running: the fraction→`k` conversion is the mechanism the whole order rests on.
   Stage 0 also **times one low-volume cell** to price stage 3.
2. **Stage 1/2 — Arm A at `k = 1` and `k = 7` only**, fraction-swept k-NN. Two cells decide whether P1
   has a signal at all. ⛔ **If the endpoints do not separate, stop and write the null** —
   filling in `k = 2, 3, 4` cannot rescue it.
3. **Stage 3 — Arm B**, which is independently valuable for the capture ask even if P1 is null.
4. **Stage 4 — `n_ref` side-sweep**, only if a primary effect exists to audit.

**Output back through the standard channel:** results to `kmp_development.md` as the next
appended section (numbering is global and permanent — append after the current highest §).

---

## 8. Amendments made before freezing (2026-09-01)

Each is a conflict with what the code or the corpus **actually does**, found by reading
`d3_admission.sets()`, `d3_loso._fold`, `d3_knn_k_sweep.py` and the realized take counts —
not a change of preference. The original wording is quoted at each site.

| # | site | the order said | the code / corpus says | consequence if unamended |
|---|---|---|---|---|
| **A1** | §2.2 | A-cell excluded from **training** | `sets()` keeps **hold-confirming** aborts in `train` — 13 of 289 takes, 1–2 per body; only `drop` / `eval_only` leave | ⛔ **G1 fails**, for a reason unrelated to thinning |
| **A2** | §2.2 | `m = 40` is the full corpus | per-body training takes are 29–42 (**27–40** bump-only); `m = 40` is unreachable for **six of eight** bodies | a cap that is "all" for six bodies and a cap for two — §108.3's bug class |
| **A3** | §2.1 | 7 fractions, round numbers | the full-corpus sweep's landmarks are `k` = 10 / **50** / 100 / **400** / 3200 | 7 settings carrying the information of 5; neither optimum deliberately sampled |
| **A3b** | §2.1 | `k = 100` absolute is a labelled artifact | at full volume it **is** `k/pool = 0.0017` | a free identity gate (**G6**) left unused |
| **A3c** | §2.1 | — | at `m = 4` the two lowest fractions both floor at `k ≤ 6` | a collapsed cell double-reported as two measurements |
| **A4** | §2.1 | fork `d3_ntrain_curve_n8.py` | it scores via `d3_loso._fold`: **no `place_mm`**, `KNN_K` hardcoded to 100 | **neither primary metric** available; multi-`k` rebuilt from scratch |
| **A5** | §3 G2 | endpoint agreement is a degenerate cell | natural `k=1` (median 36 takes) and volume_matched `k=1` (29) are **not the same fits** | a consistency check quoted as an identity |

⚑ **Nothing in §1, §4, §5 or §6 moves.** The mechanism, the reading rules, the five
predictions and the outcome table are unamended — including ⛔ *"a low-volume comparison run
at fixed `k = 100` would flatter the KMP for a reason that has nothing to do with the KMP"*.
A3b makes that confound **measurable** rather than merely declared.

---

## 9. ARM C — the EXPENSIVE-INTERACTION regime (added and pre-registered 2026-09-01, before any Arm C code)

> **Added after Arm A returned (§120), at Eric's direction, and frozen before running.** The
> standing rule binds: *anything beyond the frozen order is pre-registered before it is run or it
> does not get quoted.* Arm A is unaffected and is not re-run.

### 9.1 Why — Arm A's "low data" was not low, and its own trend points below it

⚑ **The smallest cell Arm A reached is 29 takes / 6 645 frames.** For an interaction as
stereotyped as a fist bump that is a *large* per-person set, and it exists only because D3 was
deliberately over-collected for exactly this flexibility. The deployment question Arm A does not
touch is **an interaction that is expensive to record.**

The measured trend is what justifies going lower — the paired gap (KMP − best k-NN, `arr∧face`):

| training set | frames | paired gap |
|---|---|---|
| 253 takes, 7 bodies | 57 846 | **−12.5** |
| 35 takes, 1 body | 7 492 | **−0.4** |
| 29 takes, 1 body | 6 645 | −3.4 |
| **~10 takes** | **~2 300** | ⛔ never measured |
| **~3 takes** | **~700** | ⛔ never measured |

**Monotone in volume, already closed to zero by 35 takes, and out of corpus below it.** §120.4's
mechanism predicts something below: the k-NN gained **+12.6 pts** from bodies against the KMP's
+2.9, and an estimator whose performance is that data-bought has the most to lose when the data
goes. At ~700 frames a k-NN is a 1-NN.

### 9.2 Arm C1 — WITHIN-PERSON scarcity (primary)

⛔ **SCOPE LABEL, AND IT IS NOT NEGOTIABLE. This is an ESTIMATOR-EFFICIENCY measurement, not a
deployment configuration.** D2-9 #7 / track-A #7 make **zero per-user enrollment** a hard
invariant. A within-person train/test result **can never be quoted as the transfer claim** and
must carry this label in the artifact and in any write-up. It answers *"does the estimator choice
matter when demonstrations are scarce"*, never *"can we train per person"*. §120's LOSO results
remain the transfer evidence.

* **Fixed test set per subject, frozen once, seeded, identical across every rule and every `m`.**
  ⛔ A test set that moves with the draw makes rules and volumes incomparable — and if `bounds`
  trained on the extremes were scored on the interior it would win **by construction**.
  **1/3 of each subject's non-abort training-admissible takes**, stratified by cell:
  9 / 11 / 10 / 13 / 13 / 11 / 13 / 12 (**92 pooled**). Training pool = the remaining 2/3:
  18 / 23 / 20 / 25 / 25 / 22 / 27 / 24.
* **`m ∈ {3, 5, 8, 12, 18}`** — 18 is the largest every subject can fill (P1's pool). Plus
  `m = all_pool` as the degenerate cell.
* **Four selection rules, and the contrast IS the capture deliverable.** All four operate on a
  normalised **design-factor** space — `[d_realized_mm, δ_y, δ_z, speed_cue, standoff_level,
  start_elevation]`, each axis scaled to unit range over that subject's pool:

  | rule | construction | what it answers |
  |---|---|---|
  | **`bounds`** | farthest-point sampling: seed at the take furthest from the pool centroid, then greedily add the take maximising the minimum distance to those already chosen | ⚑ *"if you could only record ten, record these"* — the actionable capture ask |
  | **`stratified`** | proportional allocation across design CELLS, random within cell | what a well-designed short session buys |
  | **`random`** | uniform over the pool | the null the other three are read against |
  | **`clustered`** | nearest-point: a random seed take plus its `m−1` nearest neighbours | what a lazy session costs — the negative control |

  `bounds` and `clustered` are the two extremes of one construction, so the contrast is a single
  knob. `bounds` is deterministic given the pool; the other three take **≥ 4 draws**, read
  against their spread (§97).
* ⛔ **Realized `hand_start_cue` balance is reported for every rule** (§99.5) — a cue-balance
  shift is a **reported covariate**, never corrected away post hoc.

### 9.3 ⚑ C-AMENDMENT: at Arm C volumes the k-NN grid changes from FRACTIONS to BEST-OF-GRID

The §2.1 five-fraction grid was chosen on the **full-corpus** curve. At ~700–2 300 frames its
three lowest fractions all floor at `k = 1` and the interesting range is `k = 1…50`, so that grid
would **handicap the k-NN at exactly the volumes being tested** — which would manufacture the
KMP win this whole order exists to prevent. Evidence the optimum moves: Arm A's best fraction was
**0.0009 at 7 bodies and 0.0017 at 1 body.**

**So for Arm C: sweep ABSOLUTE `k ∈ {1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144}`** (capped at pool)
**and report BEST-OF-GRID per cell, with the winning `k/pool` recorded.**
⚑ **This is strictly more conservative for the KMP than §2.1's fixed fractions** — it is an
**oracle `k` in the baseline's favour**, the same direction §69 used, and it removes the §1
bandwidth confound outright rather than controlling for it. The winning `k/pool` per volume also
answers, for free, whether the optimal bandwidth fraction is volume-invariant.

### 9.4 ⚠ `n_ref` STOPS BEING A HYPERPARAMETER AND BECOMES THE EXPERIMENT

At `m = 3` the training set is ~700 frames and `n_ref = 120` is **~17 % of the data**. §2.3
deferred the `n_ref` sweep to stage 4; at Arm C volumes it **runs alongside the primary, not
after**. Sweep `n_ref ∈ {40, 80, 120}` at `m ∈ {3, 5}`, report as a spread beside the primary.
⛔ **If the KMP−kNN gap moves by more than that spread, the headline is an `n_ref`-density finding
and must be written as one.**

### 9.5 Arm C2 — CROSS-PERSON extreme scarcity (follows C1; preserves the deployment claim)

Same total scarcity, transfer intact: **`m ∈ {1, 2, 3}` takes per body × 7 training bodies = 7 /
14 / 21 takes total, scored LOSO**, all four rules applied per body. This is Arm B's grid extended
below its floor, and it is the version of the question that **does not touch the zero-enrollment
invariant** — so it, not C1, is what could license a written claim about scarce data.

### 9.6 Predictions, with falsifiers — recorded, not retro-fitted

| # | prediction | falsifier | ⚑ trap |
|---|---|---|---|
| **C1** | the paired KMP − k-NN gap on `arr∧face` turns **positive** at some `m ≤ 12`, beyond its **paired** within-fold spread | gap ≤ 0, or inside its paired spread, at every `m` | ⛔ read the **paired** spread, never the per-arm one — §120.3 is exactly this error caught |
| **C2** | `bounds` ≥ `stratified` > `random` > `clustered` at every `m`, widening as `m` falls | rules indistinguishable → **the cell design buys nothing and the capture ask changes** | if `clustered` matches, the coverage grid is not doing what it was built to do |
| **C3** | any KMP advantage is larger on `place_mm` than `arr∧face` (P4 carried down) | advantage on arrival | an arrival advantage contradicts §117.3/§118.1/§120 and needs a mechanism first |
| **C4** | the `n_ref` spread at `m ∈ {3,5}` is **smaller** than the KMP−kNN gap | spread ≥ gap | ⛔ then the headline is an `n_ref` finding (§9.4) |
| **C5** | within-person absolute scores far exceed §120's LOSO scores | — | ⛔ **NOT a result.** Same body, same session, same donning, same commit rule. It is the scope label of §9.2, and quoting it as improvement would be the forbidden enrollment path wearing a new name |

⚑ **A pre-registered null is publishable here too.** If C1 does not fire, the honest finding is
*the framing is the contribution at every training volume this corpus can reach — down to three
demonstrations — and the estimator choice is free throughout.* That is a **stronger** and more
useful scope statement than §120 alone, because it closes the range rather than leaving the
bottom open. ⛔ **Do not go looking for a metric on which it fires.**

### 9.7 Gates — inherited, plus two new

G1 / G3 / G4 / G5 / G7 bind unchanged. Two additions:

| gate | bar |
|---|---|
| ⚑ **G8 — fixed test set** | the test-take key list is **byte-identical** across every rule, every `m`, every draw, and every `n_ref`, within a subject. ⛔ A drifting test set silently changes the question |
| ⚑ **G9 — degenerate rule cell** | at `m = all_pool` all four rules select the SAME set, so all four must agree **per take, per metric, to 0.000e+00** (§97's degenerate-cell rule — it costs one fit and is the only thing that catches a nuisance variable nobody thought to control) |

### 9.8 ⚑ SCOPE CONDITION found while running C1 — Arm C LEVELS are not comparable to §120's

To split within a person the test set must come from **train-admissible** takes, so it excludes
takes that failed the training QC gate; Arm A scored **all** bump takes in `SC`. **Arm C's test
set is therefore easier.** The measurement: the **unfitted demonstration** scores **95.6** in
Arm C against **86.9** in §120 — and the demonstration cannot depend on training, so that 8.7-pt
difference is **pure test-set composition** (§120's G3 logic, used here as a diagnostic rather
than a gate).

⛔ **GAPS within Arm C are comparable; LEVELS across arms are not.** Never quote an Arm C level
beside a §120 level. This is a property of the split, **not** of within-person scoring, and it
applies to Arm C1 only — C2 is LOSO and scores the same population Arm A does.
