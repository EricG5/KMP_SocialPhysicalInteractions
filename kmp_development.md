# KMP Development — SPINE (index + cross-corpus method)

> **STATUS 2026-09-02 — SPINE of the outbound record. FOUR files share ONE §-INDEX, so any `§NN` resolves from any of them; the index's `file` column says which one holds it.** This file carries the index plus the **cross-corpus method only** — §32 (settled scope), §57 (the deployment gate), §76 (value ordering), §77 (the failure-mode catalogue), §78 (offline numbers are a proxy). ⚑ **Results live elsewhere:** `kmp_development_D3.md` is the reportable corpus and is where new work appends (from §126); `kmp_development_D2.md` holds the 30 D2 sections still LIVE that D3 cites; `kmp_development_archive.md` holds everything closed, superseded or withdrawn. ⛔ **Ethics approval for the paper covers D3; D2 is decision support and is NOT reportable** (§117). ⚑ **Start with `notes/d3/D3_STATE_OF_PLAY.md`** for the consolidated read, the all-arms table and the measurement floors. **Newest section: §125** (W-PERSON-ARRIVAL — §108.2's saturation is **estimator-specific, not metric-specific**; the KMP saturates, the k-NN is still climbing at 7 bodies, and bodies buy **alignment, not reach**).


**The workspace's OUTBOUND decision record.** Written in the offline evaluation workspace and
attached back to the claude.ai project; it is the only channel completed work travels through.
Companion to `CLAUDE.md` (workspace guide, inbound) and the eBIP `KNOWLEDGE_TRANSFER.md`.

> ## ⚑ RE-SPLIT 2026-08-28 — the boundary moved from *status* to *corpus*, and the reason is the ethics scope.
>
> The record was split by STATUS on 2026-08-20. **It is now split by CORPUS**, because the paper's
> corpus is **D3** and **D2 is internal decision-support that cannot be reported** (§117 scope banner).
> D2's results are closed *and* unreportable, so they no longer belong in the file that governs
> current work.
>
> * **`kmp_development.md` (live)** — **§99–§118 (all D3)**, plus the nine D2 sections that are
>   **corpus-independent** and still bind: **§32** (settled scope), **§57** (the deployment
>   configuration), **§76** (the value ordering), **§77** (the failure-mode catalogue), **§78**
>   (offline numbers are a proxy), **§80 / §82 / §87** (the contact-face geometry and the metric
>   audit D3 inherits) and **§86** (the admission-gate method `d3_admission` descends from).
> * **`kmp_development_archive.md`** — tracks A/B/C, D1, Tier 0/1, W1–W13, **every D2 result**, and
>   every superseded or withdrawn section, banners intact.
>
> **Nothing was deleted and nothing was renumbered.** Section bodies are byte-identical to what they
> were; the only edits are to this preamble and to the §-INDEX, whose thirteen longest rows were
> compressed from abstracts back into index entries (their full text is in the sections themselves).
>
> ⚑ **The rule is unchanged: numbering is global and permanent.** New sections append to **`kmp_development_D3.md`**, from **§126**. Never renumber — `CLAUDE.md`, `notes/`, the commit history and the figures all cite these numbers.

## Where to start

**If you read four things:** **`notes/d3/D3_STATE_OF_PLAY.md`** (the consolidated read — decision,
all-arms table, measurement floors) → **§105** (D3 LOSO across eight bodies, the headline result) →
**§77** (the failure-mode catalogue — read before designing any comparison) → **§117** (the newest
section: the phase input is closed and nothing was adopted).

**⛔ SCOPE, before anything is quoted.** Ethics approval for the paper covers **D3**. **D2 informs
decisions and never appears in the write-up** — where a section carries a D2 number, it is internal
context, and §117.7 in particular is marked NOT REPORTABLE. D2 and D3 also differ in commit rule,
trial structure and admission, so a D2↔D3 delta is a check, never a claim.

**The three contributions and where each lives:** the **framing** (commit-relative input *and*
output) → §90 + §89 in the archive, replicated on D3 by §105 and §113; the **input/output spec** →
§57 (the deployed configuration) and §117 (the phase input, closed); the **recreated interaction** →
§105 / §111 / §112 for placement and the seam's margin, §110 for what happened to calibrated
uncertainty, and §109 / §112 for the terminal-velocity and abort limitations.

**What the D3 record does NOT support, stated once:** ⛔ after §91 and §110 the KMP has **no
metric-visible advantage a k-NN does not match** — the contribution is the **framing**, not the
estimator. ⛔ `on-face %` scores the model **above the human demonstration** and is a metric
finding, not a capability one (§105, §108). ⛔ Face squareness is **UNDETERMINED** (§107).

---


> ⚑ **RE-CUT 2026-09-02 — the outbound record is now FOUR files, split by ROLE, not by status.**
> The 2026-08-20 status split (live / archive) stopped doing its job: a citation count over the
> D3 body found the **ten most-cited D2 sections all sitting in the archive** — **§89 alone is
> cited 60 times from D3**, then §70 (25), §97 (23), §92, §91, §98, §90, §96, §95, §81. Reading
> D3 therefore required the archive open anyway. The axis is now **role**:
>
> | file | holds | ~tokens | upload |
> |---|---|---|---|
> | **`kmp_development.md`** (spine) | this index + the cross-corpus method: §32, §57, §76, §77, §78 | ~10k | **always** |
> | **`kmp_development_D2.md`** | the 30 D2 sections still LIVE (§45–§98) | ~55k | with D3 |
> | **`kmp_development_D3.md`** | §99 onward — the reportable corpus | ~66k | when D3 is the topic |
> | **`kmp_development_archive.md`** | tracks A/B/C, D1, Tier 0/1, W1–W7, everything superseded or withdrawn | ~76k | rarely |
>
> **Nothing was deleted, edited or renumbered** — every section is byte-identical to the record it
> came from, banners intact. Only the index's *file* column changed. ⛔ **Numbering stays global
> and permanent**; the `file` column below is the only place that says where a `§NN` lives.

## §-INDEX — all 131 sections, their status, and which of FOUR files holds them

> **Read this before resolving any `§NN`.** Numbering is **global and permanent across all four
> files** — a section keeps its number wherever it lives, and new work **appends to `kmp_development_D3.md`, from §126 onward**. Never renumber: `CLAUDE.md`, `notes/`, the commit history and the
> figures all cite these numbers.
>
> **Status key** — `LIVE` still governs current work · `SUPERSEDED BY §NN` / `WITHDRAWN BY §NN`
> ⛔ **must not be quoted** · `HIST` is closed and accurate, kept for reference.

| § | file | status | what it is |
|---|---|---|---|
| **§1** | archive | HIST | the one question — track A framing |
| **§2** | archive | HIST | why the pivot: design philosophy, not 'eBIP failed' |
| **§3** | archive | HIST | track-A hard invariants — the live set is in `CLAUDE.md` |
| **§4** | archive | HIST | ⚑ BH1/BH2 cannot deliver the orientation verdict (bad hand marker, distance-only cutoff) |
| **§5** | archive | HIST | baton cylindrical symmetry — roll is free. **Does NOT apply to the fist bump** |
| **§6** | archive | ⛔ SUPERSEDED BY §25, §90 | frame architecture — `interaction_origin` gave way to the commit-relative frame |
| **§7** | archive | HIST | track-A decision criteria |
| **§8** | archive | HIST | staged build plan (stages 0–3) |
| **§9** | archive | HIST | re-record protocol + capture sequence |
| **§10** | archive | HIST | what NOT to build — the live list is in `CLAUDE.md` |
| **§11** | archive | HIST | reuse surface — the live registry is in `CLAUDE.md` |
| **§12** | archive | HIST | track-A open items |
| **§13** | archive | HIST | development status as of 2026-07-03 |
| **§14** | archive | HIST | HR recording-methodology critique (track B) |
| **§15** | archive | HIST | use-case fit — why fist bump / high five over static handover |
| **§16** | archive | HIST | anticipatory-interaction design; hindsight relabelling |
| **§17** | archive | HIST | state of play 2026-07-20 |
| **§18** | archive | HIST | ⚑ the authoritative track-C corpus description (5 subjects, 98 demos) |
| **§19** | archive | HIST | the 5-subject LOSO result — **track C is CLOSED, do not re-open** |
| **§20** | archive | HIST | the honest ledger of strengths and limitations, 2026-07-20 |
| **§21** | archive | HIST | required next steps as of 2026-07-20 |
| **§22** | archive | HIST | ⚑ the arm-length verdict — *measure the body* — which is why D2 has body markers. Superseded as a plan by §89 |
| **§23** | archive | HIST | reactive-content audit. ⚑ **Its two confound guards are a STANDING RULE** and bind on any 'does X explain Y' claim |
| **§24** | archive | HIST | calibration instrumentation validated — the pipeline itself is LIVE, see `CLAUDE.md` track-D part 1 |
| **§25** | archive | HIST | the track-C frame question. **Replicated within D2 by §90**, which is the version to cite |
| **§26** | archive | HIST | capture-design decisions settled from §25 |
| **§27** | archive | ⛔ SUPERSEDED BY §29 | the first D1 capture plan |
| **§28** | archive | HIST | pre-capture offline items |
| **§29** | archive | HIST | the D1 recording structure (planned OA-led, recorded CA-led) |
| **§30** | archive | HIST | D1 session results — the comparator corpus. **Numbers frozen; do not re-score** |
| **§31** | archive | HIST | D1 model results. ⚠ corrected in place by §34–§40; the synchrony statistic is retired |
| **§32** | **spine** | **LIVE** | ⚑ **SETTLED SCOPE** — the KMP owns the post-commit dynamic segment. Still the deliverable's definition |
| **§33** | archive | HIST | the D2 block-design critique that produced the recorded design |
| **§34** | archive | HIST | the 83 ms synchrony is not a stall-repair artefact |
| **§35** | archive | HIST | the 3-way input-frame test on D1. **Replicated within D2 by §90** |
| **§36** | archive | HIST | the lag correction is not an improvement — `pad` manufactured a plateau |
| **§37** | archive | HIST | block holdouts + volume-matched controls. ⚠ its 'bearing' reading is corrected by §41 |
| **§38** | archive | HIST | multi-subject readiness |
| **§39** | archive | HIST | the observed-fist ARRIVAL METRIC spec — what `d2_arrival.py` implements. ⚠ arrival is now DEMOTED (§87); `on-face %` is primary |
| **§40** | archive | HIST | the D1 rate-conditional timing verdict. **The D2 version is §62** |
| **§41** | archive | HIST | block C is three start locations, not a bearing axis |
| **§42** | archive | HIST | the D1 accommodation split is not a constant. **The D2 version is §52 / §72** |
| **§43** | archive | HIST | what Tier 1 changed in the D2 design |
| **§44** | archive | HIST | Tier-1 tooling registry |
| **§45** | **D2** | **LIVE** | ⚑ W1 — the D2 loader, and the registration trap every other check survives |
| **§46** | **D2** | **LIVE** | W2 — standoff substantially cancels under a derived commit (141.5 → 36.9 mm) |
| **§47** | archive | HIST | W1/W2 tooling registry |
| **§48** | archive | HIST | W3 — the D2 baseline table. Result folded into §72 |
| **§49** | archive | HIST | W4 — `hold` never arrives, and RMSE cannot see it. Folded into §72 |
| **§50** | archive | HIST | W5 — the first D2 KMP fit. ⚠ its headline is WITHIN-subject; see §62 |
| **§51** | archive | ⛔ SUPERSEDED BY §89 | W6 — LOSO, no identity cliff. §89 measures it properly across bodies |
| **§52** | archive | HIST | W7 — the accommodation split (~71 % human). Result carried in §72 |
| **§53** | archive | HIST | Phase 10 close |
| **§54** | archive | ⛔ SUPERSEDED BY §57, §91 | launch timing and hold creep. **Creep is now non-discriminating and RETIRED** |
| **§55** | archive | ⛔ SUPERSEDED BY §72 | ⛔ **the old consolidated result. DO NOT QUOTE** — its arrival figure is within-subject under a cross-subject heading |
| **§56** | archive | HIST | W3–W7 tooling registry |
| **§57** | **spine** | **LIVE** | ⚑ hold creep FIXED by an INPUT gate, not an output deadband — **the deployment configuration** |
| **§58** | archive | HIST | `n_ref` — no action; the §51 hypothesis does not replicate |
| **§59** | archive | HIST | agenda close |
| **§60** | archive | HIST | what was left on D2, priced |
| **§61** | archive | HIST | the orientation channel — a NEGATIVE result; a stereotyped profile |
| **§62** | **D2** | **LIVE** | ⚑ the closing-speed arrival advantage COLLAPSES at 26 Hz — the honest bound on contribution 2 |
| **§63** | archive | HIST | the H-cell hold/go test FAILS its pre-registered bar |
| **§64** | archive | HIST | the D1 ↔ D2 delta — the margin over `dist` is preserved |
| **§65** | **D2** | **LIVE** | the calibration re-export is BLOCKED AT THE EXPORT — **an open capture-side item for subjects 6–10** |
| **§66** | archive | HIST | Phase 14 close |
| **§67** | **D2** | **LIVE** | SCOPE DECISION — deploy live on Vicon; tracker transfer is future work |
| **§68** | **D2** | **LIVE** | the `dist` audit — it is near-optimal for its class, which is what licenses the margin over it |
| **§69** | archive | ⛔ WITHDRAWN BY §75 | ⛔ 'the machinery does not earn its place' — it scored the UNGATED KMP. **Do not quote** |
| **§70** | **D2** | **LIVE** | ⚑ **the covariance gate — the ONE property that stays KMP-specific** |
| **§71** | **D2** | **LIVE** | deployment readiness — smoothness and the ×4.3 jerk that gates the hardware check |
| **§72** | **D2** | **LIVE** | ⚑ **CONSOLIDATED RESULT — the section to quote**, as amended by §74–§98 |
| **§73** | archive | HIST | Phase 14–15 tooling registry |
| **§74** | **D2** | **LIVE** | profile shaping is reproduced by NOTHING — and for a fist bump that is largely correct |
| **§75** | **D2** | **LIVE** | the correction to §69: score the configuration you intend to deploy |
| **§76** | **spine** | **LIVE** | the value ordering that decides which results are load-bearing |
| **§77** | **spine** | **LIVE** | ⚑ **RECURRENT FAILURE MODES — the catalogue. Read before designing any comparison** |
| **§78** | **spine** | **LIVE** | ⚑ **STANDING RULE — offline numbers are a proxy; the real interaction is the object** |
| **§79** | **D2** | **LIVE** | `pos@contact` is CONFLATED — decomposed into alignment and shortfall |
| **§80** | **D2** | **LIVE** | ⚑ contact scored against the PROP FACE — the alignment bar is physical |
| **§81** | **D2** | **LIVE** | the `k`-press latches — the contact reference is an independent measurement |
| **§82** | **D2** | **LIVE** | ⚑ METRIC AUDIT — which metrics depend on the contact offset and which cannot |
| **§83** | archive | ⛔ SUPERSEDED BY §84 | D2_02 first pass — the hand-body attribution is WRONG |
| **§84** | **D2** | **LIVE** | ⚑ D2_02 resolved — the marker→contact vector is BEHAVIOURAL, corpus-wide |
| **§85** | **D2** | **LIVE** | `reg_dev_mm` is the wrong metric — read any value as ~2.5× the geometric effect |
| **§86** | **D2** | **LIVE** | ⚑ **the admission gate that never existed** — per-take QC, and why filtering the TEST set is not a result |
| **§87** | **D2** | **LIVE** | ⚑ M1/M2 — `pos@contact` decomposed into placement and lag. **Quote `place_mm`** |
| **§88** | **D2** | **LIVE** | the ball model TESTED and REJECTED — §84's recommendation withdrawn |
| **§89** | **D2** | **LIVE** | ⚑ **CROSS-USER** — unseen-body cost, the person curve, and which body measurement matters |
| **§90** | **D2** | **LIVE** | ⚑ W8 — the within-D2 frame ablation; the OUTPUT frame is worth 14× the input |
| **§91** | **D2** | **LIVE** | ⚑ W9 — the k-NN through the §57 gate; the behavioural case is WITHDRAWN |
| **§92** | **D2** | **LIVE** | ⚑ W10 — terminal closing velocity; the arm arrives ALREADY STOPPED (a PHASE fault) |
| **§93** | **D2** | **LIVE** | W11 scoping probe — the demonstration does NOT stop; the fault is the output parameterisation |
| **§94** | **D2** | **LIVE** | W11 — the output-parameterisation frontier; the trade-off is real and steep |
| **§95** | **D2** | **LIVE** | W12 — the rate output FAILS the §70 covariance gate; the α family is not adoptable |
| **§96** | **D2** | **LIVE** | W13 — branch B; the terminal-velocity/placement tension is STRUCTURAL |
| **§97** | **D2** | **LIVE** | W13c — arrival jitter IS the mechanism, dose–response confirmed, but it explains ≤ 54 % |
| **§98** | **D2** | **LIVE** | ⚑ the terminal-velocity trade is an OFFLINE trade — three recovery routes, PARKED for the next corpus |
| **§99** | **D3** | **LIVE** ⚑ *interim, n = 3* | **D3 arrives** — the P1–P3 midway check: corpus health, the reference question, every design axis re-tested, and **§89's recruitment ask WITHDRAWN** (§99.7) |
| **§100** | **D3** | **LIVE** ⚑ *interim, n = 3* | ⚑ **the KMP on D3** — transfer intact, separation under corpus shift, and **the margin the seam fills has COLLAPSED** |
| **§101** | **D3** | **LIVE** | ⚑ **DECISION** — D3 collection continues to ≥ 8; the commit-height/preferred-height covariate is **DEMOTED** and D2-9 #6 does not carry to D3 |
| **§102** | **D3** | **LIVE** | ⚑ **D3 CELL A — the abort intake.** Taxonomy is realized, not labelled (13 trainable / 17 eval-only / 2 dropped); ⚑ **the demonstration does NOT return to commit**; ⚑ the operator's noted takes are a **VERIFICATION input, not an exclusion list**. §77 instances 19–20 |
| **§103** | **D3** | **LIVE** | ⚑ **D3 PHASE 1** — admission (12.8 % vs D2's 11.4 %); ⚑ **the D2 coordination gate is blind to the OA-side fault by construction**; ⚑ **every subject lands LOW** — a corpus-level vertical offset, §98 route 3 priced offline; ⛔ **the resolution floor did NOT shrink at 3× the training data**, and the covariance channel swings 8× on one fold |
| **§104** | **D3** | **LIVE** | ⚑ **THE ORDER FLOOR IS THE REFERENCE SELECTION** — an order-invariant pick gives spread **exactly 0.000** on both worst folds, proving nothing else in the fit is order-sensitive; ⛔ **my `n_ref` sweep was underpowered by design** (a range over 4 draws); the fix is a METHOD CHANGE and is NOT adopted — run Phase 2 under both |
| **§105** | **D3** | **LIVE** | ⚑ **D3 PHASE 2 — LOSO on 8 bodies.** Degenerate cell PASSES exactly (first time); ⚑ **the model out-scores the DEMONSTRATION on `on-face %`** — a metric finding, not a capability one, so on-face is no longer a fidelity metric on D3; the seam's margin is **31.9 pts vs D2's 83.7**; §87 replicates |
| **§106** | **D3** | **LIVE** | ⚑ **THE ACCEPTANCE BAND** — D3 measured a per-subject positional tolerance and **nothing was using it**; the band is much tighter than the plate and the demonstration's 90 % becomes **~57 %** (quality-limited, direction unanimous); ⛔ **the prop face IS square** — the apparent tilt is §84's behaviour, quantified at −26° to +49° per subject |
| **§107** | **D3** | **LIVE** | ⚑ **THE LATCHES ARE PRESSED CONTACTS** — §106.3's "the face is square" is **WITHDRAWN**; the apparent tilt is a **~90 mm fist LEVER** (attitude moves 8–13° between axes). ⛔ **Face squareness is UNDETERMINED** — the correction's noise is the size of the effect. The acceptance band survives. Capture ask: **put a marker on the prop** |
| **§108** | **D3** | **LIVE** | ⚑ **D3 PHASE 3.2 — D3 has NO D2_05** (worst model-minus-own-demo gap −5.0 pts vs D2_05's −20.7). The model's on-face is ~constant while demos vary 75–100 %, so **on-face measures the DEMONSTRATION's bias**. ⚑ **3.1 — the person curve to k = 7 confirms §89.5:** accuracy flat past k = 3, covariance −42 %. ⛔ §89's 19–31× bodies-vs-takes does **NOT** replicate, but **covariance IS bought by bodies (42.7×)** |
| **§109** | **D3** | **LIVE** | ⚑ **D3 PHASE 4 — THE ABORT BATTERY.** The 13 hold-confirming aborts are **FREE in training**. ⚑ **The model ADVANCES at a withdrawing human** — +15 mm median, +58 mm worst, on 88 % of takes, where the demonstration never exceeds 3.5 mm; §92's phase fault from the other side, and **COMMANDED, not executed**. ⛔ **The covariance is NOT the abort detector** (1.34×) — the retreat region is **thinly supported, not unsupported** |
| **§110** | **D3** | **LIVE** | ⚑ **§70'S AMPLIFICATION GATE DOES NOT REPLICATE ON D3** — median AMP **0.660**, below 1 on **5 of 8** folds. ⚑ **The chain breaks at the SECOND link:** eq26↔support ρ = +0.93 but support↔error ρ = +0.24 — **eq.26 is a faithful support meter; on D3 support no longer predicts error**. §70 was a property of a **CORPUS**, not of eq.26. ⛔ The median is not quotable — the reference builder flips it. ⛔ After §91 + §110 **the contribution is the FRAMING** |
| **§111** | **D3** | **LIVE** | ⚑ **D3 PHASE 5.1–5.2.** Across a **24× hold-decimation range** placement moves 0.57 mm / 2.19 pts against 4.43 mm / 4.8 pt floors — **the hold policy is NOT load-bearing**, retiring D2-9 #2's caveat. ⚑ **A taller face buys the DEMONSTRATION +8.1 pts and the KMP +1.6** — the vertical deficit geometry fixes is the **HUMAN's**; ⛔ never quote it as a model improvement. ⛔ `never_arrives` has no measured floor and is not read |
| **§112** | **D3** | **LIVE** | ⚑ **D3 PHASE 5.3–5.4.** §92 replicates on the MEDIAN but ⚑ **the ADVANCING FRACTION went 8 % → ~50 %, six-fold** — **never quote the median without the advancing fraction**. The demo−`hold` margin is **31.9 pts vs D2's 83.7 because `hold` ROSE 9.7 → 58.1 %**: the derived commit does the placement work and the KMP adds 39.1 on top. ⛔ `v_star` differs 2.4× between reference arms. **112.1:** a reproduction gate binds only on a quantity computed the SAME way (§77 #21) |
| **§113** | **D3** | **LIVE** | ⚑ **D3 PHASE 6.1 + 6.3.** Transfer **survives both ways** at matched volume (D2→D3 90.7 vs demo 90.0). ⛔ **§100.3's "+17 over the k-NN" DOES NOT SURVIVE** — inside a 5–8 pt draw spread; robust instead: **+53 pts over `dist`** on every draw. ⚑ **6.3 DECIDED: `input_sorted_gmr_reference` primary for D3 forward**, on **reproducibility, not accuracy**. ⚠ **This is a D2↔D3 transfer study end to end — audit its reportability before the paper leans on it** (§117.7's exposure) |
| **§114** | **D3** | **LIVE** | ⚑ **D3 PHASE 6.2 — §101.2's FOURTH LEG WITHDRAWN.** D2's *r* = −0.081 does **NOT** reproduce (D3 pass-2 gives **+0.798** over 378 mm) — ⛔ but the correlation is **not established either**: confounded with measurement method, clean-subset permutation *p* = 0.083, and **P7's re-don delta exceeds the whole between-subject range**. ⚑ **The demotion STANDS on legs 1–3.** Forward obligation: **any accommodation analysis on D3 must condition on stature** |
| **§115** | **D3** | **LIVE** | ⚑ **PREFLIGHT PACK — the offline half of hardware checks 1 and 2, plus two scope corrections.** ⛔ The **×4.3 RMS jerk** the outbound docs carried is a **D2** number at 60 Hz; on the stream the node actually commands (causal, gated, 240 Hz) the D3 model is **×11.4 median / ×41.6 worst**, and ⚑ **the ratio is a THIRD derivative, NOT stable across rates** — the cross-corpus comparison is unresolvable. ⚑ **The frozen reading rule was amended by its own negative control:** ⛔ **sub-millimetre position error does not exonerate a controller — the RATIO is the finding** (§77 #21) |
| **§116** | **D3** | **LIVE** | ⚑ **PHASE INPUT — the commit-anchored map has NO STATE; a closed-loop CA↔OA gap supplies it.** `gap = \|sep − corr\|` is a function of the OUTPUT, so it is a **feedback law scorable only in CLOSED LOOP**. At ×0.5 arrivals go **76.6 → 83.4 %** at no measured cost; ⛔ it buys **ARRIVAL and PHASE, not terminal velocity**; ⚑ **the WEIGHT matters more than the idea**. ⚑ **§116.6 inverts the framing — a plain `knn k=100` on the UNCHANGED input already beats the shipped KMP**, so the channel **removes a KMP-specific deficit**; ⛔ never write that it beats the k-NN. §116.7–.8: better self-knowledge, **worse body transfer**; the cost is **VARIANCE, not level**. ⚑ **AMENDED THROUGHOUT BY §117** |
| **§117** | **D3** | **LIVE** | ⚑ **PHASE-INPUT CLOSEOUT — NOTHING ADOPTED; `P0 [sep, closing]` remains the shipped input**, and that is **over-determined on D3 alone**: the gain is **VOLUME-contingent** (+6.56 pts at ~250 training takes, **−2.42** at 30 from other bodies), a **matched k-NN is ahead on arrival** (88.1 vs 87.5 — §91 finally applied), and **the scale is NOT IDENTIFIED at n = 8** (per-fold selection is **4.7 pts WORSE** than fixing ×1). ⛔ The "transfer mechanism" reading is **WITHDRAWN**; ⛔ §117.6 — the selected arm fails the frozen `accept %` bar **by 0.16 of one take**, so decide on the reasons that do not hinge on one take. ⛔ **§117.7 (the D2 cross-corpus check) is INTERNAL ONLY, NOT REPORTABLE.** ⚑ **§117.1 — the conjunction floor is measured: per-fold max 19.05 / median 4.82, POOLED 3.59; a per-fold floor and a pooled floor are different quantities.** ⚑ §117.8 — **body count is NOT the mechanism** behind §70's non-replication |
| **§118** | **D3** | **LIVE** | ⚑ **W-FINAL — the k frontier, the abort on the gap arms, the frozen-partner confound, the feedback path.** ⚑ **TWO NEW FLOORS: jerk 210.2 @60 Hz / 2269.5 @240 Hz, `v*` 0.0517** — neither existed, and the 60 Hz jerk floor is 64 % of `P0`'s own value. ⚑ **At matched accuracy there is NO measurable smoothness difference** (B1, both readings) — §117.3's 1.7× holds only against a k-NN **10.9 pts MORE accurate**. ⚑ **`v*` is ESTIMATOR-dependent**: monotone dose–response, `k=10` reaches **80 %** of the demonstrated value where the KMP reaches 14 % — ⛔ the input was never the bottleneck — **but it trades against smoothness**. ⛔ **ABORT: the prediction FAILED — the gap arms are worse on BOTH** advance (worst **234.9 mm** vs 45.8) and latency (+35.4 ms); a **safety bar** is now required, §116.5 amended; the **k-NN is safer than the KMP**. ⚑ **OVERSHOOT: the LEVEL is a proxy artifact (3.4–37.8 %), the GAP is NOT** (+16.6 at the matched horizon) — ⛔ §117.6 stands. ⚑ **HARDWARE REQUIREMENT: feedback lag < 50 ms** (a 10 mm static offset is harmless) |
| **§119** | **D3** | **LIVE** | ⚑ **Two follow-ups to §118, both explanatory, nothing adopted.** ⚑ **§119.1 — the k-NN's abort safety is STRUCTURAL:** a k-NN mean is a convex combination and its envelope excursion is **exactly 0** everywhere (positive control); the KMP leaves the demonstrated envelope on **65.6 % of abort takes vs 3.1 % of approach takes** for a query only 1.6× further off-support. ⚠ Worst excursion is the SAME in both windows — it separates by **prevalence, not an absolute barrier**. ⛔ Bounded by demonstrations ≠ bounded by a safety envelope; §118.3's safety bar stands. ⚑ **§119.2 — cost does NOT discriminate:** every arm fits the 4.167 ms budget at p99 (KMP 19.3 %, `k=12800` 48.4 %); resident set **3.26 MB** — ⛔ two of this workspace's own claims WITHDRAWN. ⚑ **§119.3 — the frontier is THREE-way:** accuracy is **U-shaped** in `k` with three metrics peaking at three different `k` (50/400/800), so §118.1's "matched accuracy" is **metric-dependent**. §77 instance 26 |
| **§120** | **D3** | **LIVE** | ⚑ **W-LOWDATA Arm A — at ONE training body the estimator choice is UNRESOLVABLE, not equal.** ⛔ §120.3: reading the `k = 1` cells as "parity" was the trap — the **paired** gap's within-fold spread is **20.6–29.1 pts** against a gap of 0.4–3.4, and the sign flips. ⚑ **The k-NN's arrival lead is bought by BODIES, not by takes.** ⚑ **The `k`/pool confound is MEASURED:** a fixed `k = 100` at 28 takes collapses `arr∧face` **82.5 → 32.5** while fraction-matched holds at 80.0 |
| **§121** | **D3** | **LIVE** | ⚑ **W-LOWDATA Arms C1/C2 — genuinely low data, 3–21 takes.** ⚑ **SELECTION BEATS VOLUME at low volume:** `bounds` over `random` is **+3.71/+4.21 pts** pooled and **+8.8/+10.5 at five takes** — larger than any estimator gap in the same table. ⚑ **14 bounds-selected takes reach `arr∧face` 87.5** against 89.1 for all 253 — **98 % of performance from 5.5 % of the data**, and level with the human demonstration's 86.9. ⛔ C1 is an ESTIMATOR-EFFICIENCY measurement, **not** a deployment configuration (D2-9 #7); its LEVELS are not comparable to §120's |
| **§122** | **D3** | **LIVE** | ⚑ **W-KNN-INPUT — the k-NN was NOT under-developed.** Nothing beats the shipped **raw** metric (88.8); standardising costs **−7.2**, inverse-distance **−6.2**, +`progress` **−7.2**, +`elapsed` **−14.7**. ⚑ **Standardising HURTS because it EQUALISES channels**, inflating the sparse lateral `sep_y` from 1.1 % to 25 % — **a small metric share is not a defect until it is tested.** ⚑ **Velocity IS load-bearing:** removing it costs **8.1 pts** and `v*` goes **NEGATIVE (−0.047 m/s — the arm retreats)**; weight above zero is inert. ⛔ `gap` deferred → §123 |
| **§123** | **D3** | **LIVE** | ⚑ **W-KNN-GAP — the gap channel given to the k-NN with its OWN `k`. k-NN input parity is now COMPLETE and nothing beats `P0 [sep, closing]` raw.** Best gap **+0.30 pts** against a 3.59 floor, **positive on 2 of 8 folds** with a 10.0 pt pairing spread — noise with a sign. ⚑ **§117.3 was right for a partly wrong reason:** tuning `k` lifts the **CONTROL** 1.3 pts and halves the gain (+0.6 → +0.3) — **a handicapped control biases, it does not merely add noise.** ⚑ **N3 falsified: §122's "weight is nothing" is a property of the VELOCITY CHANNEL, not of the k-NN** — gap scale spans **19.7 pts**, so §116.2 extends intact. ⚑ **N2 falsified informatively: `k*` RISES with gap scale** (21 → 89) because `gap` is a function of the arm's own output, so `k` becomes a **loop-gain damper**. ⛔ §118.3's abort failure is NOT re-tested; nothing adopted. §77 instance 27 |
| **§124** | **D3** | **LIVE** | **W-GATE-AUDIT — a reflexive coverage audit of every reproduction gate in §99–§123. VERIFICATION ONLY; nothing moves.** **36 gates across 23 artifacts, all opened; every one reconciles and no conclusion changes.** ⚑ §120.1's G1 reconciles **exactly** to its pre-registered 440 = 40 takes × 11 metrics, complete on both sides — the defect was an unstated denominator, not the gate. ⚑ **G1 was RE-POINTED**: the order's Arm-B G1 never ran (Arm B was superseded by Arm C). ⚑ **`segment_idx` alone appears in three joins and is safe in all three** — each is subject-scoped; the key was never the defect, **the key's scope not matching the join's** is. ⚠ One AT RISK (§121.1's G9, a control nothing depends on). ⚑ **Only 4 of 36 gates make coverage part of `passes`** — build that in from the start on the next corpus |
| **§125** | **D3** | **LIVE** | ⚑ **W-PERSON-ARRIVAL — the person curve on the PRIMARY metric.** §108.2's *"flat past k = 3"* **SURVIVES for the KMP** (−1.33 natural / +2.97 VM, floor 3.59) and **FAILS for the k-NN** (+5.70 k3→7, +12.26 k1→7) — the saturation is **ESTIMATOR-specific, not metric-specific**, so a recruitment call from §108.2 **under-recruits for the arm that wins**. ⚑ **Bodies buy ALIGNMENT, not REACH:** `on-face` +7.3 while `arrives` **−1.5**; the reach/alignment divergence SHRINKS to **0.0**. `place`/`v*` inside their floors. ⛔ **No crossing** — the k-NN leads wherever anything is resolvable. ⛔ Worst fold **P5 = 37.5**; KMP **10.3 pts BELOW the human** on `arr∧face`. ⚑ **The k=1 degenerate gate was mis-SCOPED** (budget 29 ≠ median 36) — re-scoped it passes **0.000e+00 over 336** |
| **§126** | **D3** | **LIVE** | ⚑ **W-KNN-NODE — the deployable k-NN node, its export artifact and six gates. BUILD + GATE; nothing evaluated, nothing adopted.** Ships `exports/knn_runtime/`: **289/352 admitted takes, 8 bodies, 65 339 stored frames, 3.66 MB, 28 ms load**. ⚑ **DECISION 1 — `k = 100` ABSOLUTE, declared arbitrary:** the pool grows **1.1429×**, so the fraction falls 0.0017491 → 0.0015305 and the fraction-preserving **k = 114** is recorded as not taken; ⛔ re-sweeping `k` on the 8-body store is test-set tuning with no held-out data left. ⚑ **DECISION 2 — ship the full corpus:** §121.5's curation gain is **ESTIMATOR-SPECIFIC** (KMP +9.1, k-NN flat). ⚑ **The raw metric's channel shares REPRODUCE §122.1 on a pool it never saw** (49.24/45.82/1.12/3.82) — corpus-lucky, shipped as such. **Six gates, coverage inside `passes`:** G0 estimator equivalence **0.000e+00**, G1 streaming **2.22e-16 m over 48/48 takes and 23 650/23 650 rows, symmetric difference ∅**, G2 byte-identical, G3 p99 **0.093 ms = 2.2 % of cycle**, G4 **3 of 4 paths, the 4th DECLARED not exercisable**, G5 reported-not-pass/fail. ⚑ **G4 FOUND A LIVE CRASH IN BOTH ARMS** — a non-finite fist pose **raises** inside the k-NN control loop and propagated NaN on the KMP; guarded above the estimator, KMP gate unchanged at 1.849e-14. ⚑ **G5's two halves rank the arms OPPOSITELY:** the k-NN crosses the clamp more often (16.2 vs 12.8 %) with a worst command **less than half** (7.11 vs 15.75 m/s). ⚑ **Preflight rebuilt — the declaring rule picks DIFFERENT takes (2 of 6 overlap)**; jerk ratio **×19.85 median / ×52.99 worst at 240 Hz**, ⛔ **§115.1's ×11.4/×41.6 do NOT transfer** and the deployed arm is the rougher one. ⚑ **An exact agreement with §118.3 was a WRONG CAVEAT, now a PASSING reproduction gate** |
| **§127** | **D3** | **LIVE** | ⚑ **W-FT-CUT — the contact cut was landing AFTER the bump.** The shipped cut is a 3-D closest approach on a marker ~64 mm behind the face (D2 §84), so it lands at the END of the contact dwell — **34 %** of admitted bumps carry > 200 ms of post-contact frames, violating D2-9 #11. New FROZEN instrument `d3_contact_cut.py`: `t = min(t_FT_onset, t_fist_deepest)` gated on an F/T impulse > 8 N, 5/5 gates. ⛔ **NEITHER channel alone works** — F/T alone leaves P4 receding, spatial alone cannot separate aborts. ⚑ **HEADLINE: the demonstration does NOT back off** — retreating **27.8 % → 0.3 %**, `v*` **0.145 → 0.234 m/s**, `v_peak` unchanged. ⛔ And the models are indicted: `v*` goes **NEGATIVE** (KMP −0.032, k-NN −0.051), retreating **61 %/59 %** — §92's phase fault WIDENS and `frac_of_demo_v_star` is no longer a fraction. ⚑ LOSO re-fit (harness gate 288 @ 2.1e-09): **nothing improved** — RMSE fell for `hold` too, margin over the null **−9.8 mm**, `frac_err` flat-to-worse, `never_arrives` **58 %** (new reference, NOT differenced, §82), on-face deltas INSIDE a control spread that doubled to 12.5 pts. ⛔ **§117's closing-axis distinction DIES** (KMP↔k-NN `along_mm` gap 6.96 → 0.44 mm; `reached_pct` an exact tie). ⚑ Pre-registration **FALSIFIED** — cleaning training did NOT help, so the retreat is intrinsic to the map. ⚑ Re-cut makes `correspondence_gmr_reference`'s order floor WORSE (cov −0.744); the covariance rise is real only on `invariant` (0.227 → **0.546**) — the one result the re-cut strengthens  ⚑ **DEFINITIVE RE-RUN DONE 2026-09-04 (§127.15): strict 4-gate pool 309/352, train 288, ALL 8 GATES PASS — and the pre-registered prediction FAILS A SECOND TIME.** Both models arrive with **NEGATIVE** `v*` (KMP −0.039, k-NN −0.045) retreating **~60 %** against the demonstration's **+0.234 / 0.3 %**, so **the retreat is INTRINSIC to the map, not taught by the excluded takes**. RMSE falls only because the window shortened (`hold` −13.3 mm vs KMP −3.9; `frac_err` **worse**). Both stop-and-look controls clean (`hold` and demo on-face unmoved). ⛔ The KMP's +0.6 pt gain is INSIDE its 2.5-pt order floor. ⚑ **§127.18–§127.20 audit the metric itself:** conditioning on ARRIVAL makes `v*` WORSE (the retreat is real, not lag); it is a **PHASE** fault (every model's `v_peak` EXCEEDS the human's while survival is NEGATIVE; the human contacts at **98 %** of its own peak); and the honest physical description is **"peaks ~60 ms early, eases back ~6 mm"**, not "arrives retreating" — so **`apex_lead_ms` + `backoff_mm` become PRIMARY and `v*` is DEMOTED to continuity** |
| **§128** | **D3** | **LIVE** | ⚑ **THE CONTACT METRICS WERE MIS-REFERENCED — raised by Eric, and the metric set is REDEFINED.** The **demonstration** failed its own arrival bar on **21 %** of takes while gate G1 proves an F/T impulse on **280/280** — both cannot be true. Failures are a **THRESHOLD** (median 6.48 mm short, continuous −29→+24 mm, **no bimodality**), not a miss. ⛔ **`arr∧face` scores its two halves against two DIFFERENT references** — `on-face` on the per-subject LATCH, `arrival` on a corpus-mean DEMO-DERIVED one (D2 §82 forbids swapping; this uses **both at once**). ⚑ **The LATCH reference is ACCURATE and that is why it scores 50 %** (`min_gap` median **−0.22 mm** — an instrument validation); the shipped reference reads 79 % only by being **~13 mm biased generous**. ⛔ *"Make the demo read 100 %"* is reachable only by bias or by the circular oracle — **a positive control true by construction is not a control**. ⚑ **`on-face %` REWARDS CENTRAL TENDENCY:** the KMP has a larger median margin **and a smaller spread (7.34 vs 8.57)** than the demonstrations it was fitted to — arithmetic, not skill — so it **structurally cannot rank a model against its own ground truth**. ⛔ Hypothesis FALSIFIED: `eval_instant`'s two-branch rule is **not** asymmetric (demo −0.31 pts) — but the demonstration crosses the face plane on only **55.94 %** of takes, so 91.25 % is ~54 % landings + ~37 % argmin rescues. ✅ **THE FIX — a per-person contact ENVELOPE from force-verified contacts:** the static press **does not predict the dynamic bump** (centroid **−11.1 mm vertical, same sign on all 8 subjects**, eating **44 %** of a ±25 mm axis); **the stated bounds are CONSERVATIVE on 3 of 4** scorable subjects, so `accept %` 56.9 is the band's fault; scatter is **within-person** (9.8/8.5) not between (3.1/7.1). LOTO coverage 75.9/88.1/95.9/97.5 at k=1.5/2/2.5/3, and ⚑ **THE ORDERING IS RESTORED AT EVERY k** (k=2.5: **demo 95.6**, kmp 78.4, knn 74.7, `dist` 53.4, `hold` 23.8) with the KMP **17.2 pts BELOW the human**. ⚑ **ASYMMETRIC DECISION: the envelope REPLACES placement and RETIRES the arrival rate** — on the normal axis there is **no offset to remove** (median −1.13 mm) and the residual is **pure dispersion** (sd 13, tail +35), so no rate can work there. ⛔ **§127.12's constant sweep was ONE INSTANCE, NOT THE CLASS** — stale measured floors remain in `d3_person_arrival`, `d3_knn_gap`, `d3_lowdata_curve` and **`d3_phase_volume` itself**, so every "inside the floor" verdict is judged on the retired cut. ⚠ Bug: `crossing_time`'s **boundary-exact** `g <= 0.0` silently censors **44/320** takes. **Authorises a RE-EVALUATION (44 scripts, 63 artifacts, 54 citations) with `k = 2` frozen by convention, order floors RE-MEASURED first, and D2 comparability accepted as DEAD**. ⚑ **§128.8 fixes the REPORTED SET** — `place_mm` (signed pair, not the magnitude), `along_mm` (an UPPER BOUND on lag, with `short_pct` **70 %** attached), jerk (**60 AND 240 Hz**, and COMMANDED-not-executed), terminal velocity (`apex_lead_ms` + `backoff_mm` as a PAIR), and the envelope — kept because it is the **ONLY** one of them on which the **DEMONSTRATION can be scored**. ⚑ **§128.9 MEASURES THE ORDER FLOOR for that set** (8 folds × 6 fits): ⛔ *"models beat the human on on-face"* is **3.75 pts against a 5.00 max floor — never resolvable in EITHER direction**, so the floor retires it independently of §128.3's mechanism; ⚠ **`jerk240`'s floor is large** (1971/3077) — ⛔ **but §128.9's first reading, *"unusable"*, was WRONG and is corrected in place: it judged the floor without computing the effect (§77 inside the section that catalogues §77). Measured, the gap **4307.9 CLEARS the 3076.7 floor at 1.40×**; ⚠ **`apex_lead_ms`'s max floor 58.3 ms EQUALS §127.20's 58.3 ms effect** — pooled only, never per fold; ⚑ the stale `place_mm` floor 3.45 was **over-conservative** (true 1.69/3.60) so old nulls **move in both directions**. ✅ Robust: `survival`, `v_star`, `backoff_mm`, `along_mm`-vs-zero and the **envelope gap 18.1 pts at the frozen k=2**. ⛔ **No KMP-vs-k-NN placement or closing-axis claim clears any floor**. ⚑ **§128.10 — a MATCHED low-pass is REFUSED, and the demonstration's own column proves it:** filtered identically across every arm, the unfitted demonstration's `j60` goes **24.3 → 17.5 → 12.7 → 21.8 → 25.8** — it FALLS then **RISES**, so **below ~12 Hz the filter ADDS jerk** and the statistic measures the filter. Best gap/floor under any cutoff (1.52 @ 20 Hz) ≈ unfiltered (1.40/1.55), so filtering buys nothing. ✅ **Unfiltered, BOTH bands clear** (`j60` 1.55×, `j240` 1.40×) — pooled only. ⚑ Smoothing would have made the model look **worse** (ratio 5.49 → 6.29), and had §91 been broken by smoothing only the model, 8 Hz would have read as a dramatic win that is **pure artifact** |
| **§129** | **D3** | **LIVE** | ⚑ **THE RE-EVALUATION AS RUN — not one fit moved, and a properly measured floor WITHDREW the smoothness claim.** 29 artifacts + LOSO re-fit, ALL 8 GATES PASS, every job `rc=0`. ⚑ **Exactly 7 JSON artifacts changed; every other one is BYTE-IDENTICAL to the pre-run commit** — pool, builder and per-take predictions all unchanged — so **the run's ENTIRE effect is the floor constants**, and no verdict below is confounded with a re-fit. ⛔ **It therefore produces no new number about the robot and cannot be cited for any model claim.** ⚑ **HEADLINE: `d3_knn_k_sweep` flips to "smoothness claim WITHDRAWN on D3"** — and **a LARGER floor is what withdrew it**: §128.9 moved `arr∧face` 3.59 → **8.33 pts**, which pulls `knn k=6400` (Δ `arr∧face` −4.7, Δ `place` +2.92) INSIDE the matched criterion, where it beats the KMP on jerk at **BOTH** rates (**62.1 vs 139.8** @60 Hz, **1845.3 vs 5824.2** @240 Hz). **Two arms clear it (k=3200, 6400)**, so it is not a grid-edge artifact. ⚠ **The qualification the script's verdict omits:** the criterion is `arr∧face`+`place` and excludes `on-face %`, where k=6400 is **80.9 vs 95.3 — 14.4 pts, ~2.9× its own floor, resolvably WORSE**. "Matched accuracy" is **criterion-dependent** (§94, §90.6) — **report the withdrawal WITH the on-face column**. ⚑ Consequence: after §91 took the behavioural wins, **contribution 3 rests on §110's support self-report ALONE**, not smoothness — `WRITE_UP_PLAN.md` still leans on it. ⛔ The **demonstration stays far smoother than everything** (24.2 / 828.9): both estimators are rough, one less so. ⚑ **Two further flips, both toward NULL, both from the same stale floors:** the gap-feedback "HARDWARE REQUIREMENT" bounds **largely dissolve** (gain now inside 8.33 at nearly every cell), and `gap_scale_nested` goes null (floor 6.8 → **16.67**, all inner spreads inside). ⛔ **THE LOWDATA FAMILY WAS NEVER RE-RUN** — `d3_lowdata_curve`/`_cell` are absent from the driver's hand-maintained `SCRIPTS` list, so their **1 September** artifacts are on the RETIRED cut AND stale floors; `W_LOWDATA_WORK_ORDER.md` is unquotable as it stands. ⚑ **A batch driver must assert its own COVERAGE** (§123.7's rule, earned again). ⚑ **§129.6 — three self-referential checks failed in-session, all §77's shape:** a waiter matched a **stale** `DONE` from the previous run, an exit audit swept **both** runs and blamed this one for an old failure, and a liveness `pgrep` **matched its own command line** and could never exit. **STANDING RULE: an append-only log is HISTORY, not STATE — scope every read to the current run's marker, and never let a liveness check match itself.** ⛔ §129.7 — the envelope was first re-scored by running the script **directly** (the §127.11 trap); harmless (byte-identical) but it exposed that `d3_contact_envelope.py` **hard-codes `loso_n8_recut.json`**, so run bare it mixes shipped-cut demos with re-cut predictions (§127.17). **A stated exemption for one read is not a licence for the next** |
| **§130** | **D3** | **LIVE** | ⚑ **W-LOTO — within-participant leave-one-trajectory-out, and the ORDER FLOOR CAME BACK ZERO for a reason that indicts how §128.9's floors were APPLIED.** ⛔ No within-participant LOTO existed on D3 at all: `d3_phase_within` is **K=5 cell-stratified folds**, a different estimator of a different quantity (~32 train takes vs LOTO's ~39). Built as a HARNESS over it (`d3_loto.py`) reusing its gated arms incl. the closed-loop `gap` arms. ⚑ **The smoke test caught a SILENT DATA-LOSS bug:** `for kf in range(K_FOLDS)` with K_FOLDS=5 means patching `cell_folds` alone visits only folds 0–4 — **35 of ~40 takes per subject silently dropped, artifact looking complete** (§129.5's class). ⛔ **THE FIRST RUN WAS ON THE SHIPPED CUT AND EVERY GATE PASSED** — `d3_loto` loads *through* `d3_phase_within`, so the harness patched a name nothing read; `v*` came back **POSITIVE +0.020** vs the re-cut's negative and `arr∧face` **76.6 vs 39.4**, while `G1_loso_reproduction` passed at **0.000e+00 because it compares to `loso_n8.json`, ALSO shipped-cut — a green gate on the wrong data.** ✅ **Fixed in the harness, not by care:** `d3_recut_rerun.py` now COUNTS re-cut loader calls and **REFUSES + DELETES** the artifact at zero (`CACHE_ONLY` allowlist for cache-fed modules); the old check tested `hasattr` — **presence, not reachability**. The correct run reports **48 loader calls** and its LOSO row reproduces `phase_within_recut.json` EXACTLY. ⚑ **RESULT — within participant the arm STOPS ARRIVING RETREATING:** `v*` **+0.0417 vs LOSO −0.0171**, and the §127.20 PAIR agrees rather than `v*` alone — `apex_lead_ms` **20.83 vs 58.3**, `backoff_mm` **1.77 vs 5.91**; RMSE 16.16 vs 20.67, `place` 13.50 vs 16.18, `arr∧face` 41.9 vs 39.4, jerk@60 **128.6 vs 139.8 (SMOOTHER** — an earlier 'LOTO is rougher' reading was the shipped-cut smoke run and is WITHDRAWN). **That is §97's phase-misaligned-averaging direction.** ✅ Gap arms as pre-registered: `gap x1` `arr∧face` **40.6 vs 41.9 — no gain at ~36 takes**. ⚑ **§130.4 — THE ORDER FLOOR IS EXACTLY 0.0000 ON ALL 11 METRICS, AND THAT IS CORRECT:** `d3_phase_within` uses `input_sorted_gmr_reference`, the **ORDER-INVARIANT** builder (§104), so nothing can move — a **passing positive control**. ⛔ **But `d3_order_floor_v2` ASSERTS `correspondence_gmr_reference`, and `d3_knn_k_sweep` / `d3_gap_scale_nested` / `d3_gap_feedback_robustness` / `d3_hold_sweep` all use the ORDER-INVARIANT one — so §129 read floors from a DIFFERENT ESTIMATOR into analyses whose true order floor is ZERO.** ⚑ `knn_k_sweep` measures its own control spread — `arr∧face` **17.5** vs imported **8.33**, `place` **4.34** vs **3.599** — and uses the imported floors for ACCURACY while using its own for JERK: **two axes, two standards, §91 violated inside the script carrying §129's headline.** ✅ **§129.2 RE-TESTED, NOT ASSUMED: WITHDRAWN under BOTH** (8 matched arms vs 10; `k=3200` and `k=6400` beat P0 at both jerk rates either way). ⛔ **§130.5 — §130.3 IS NOT YET READABLE:** a zero ORDER floor does not mean a zero RESOLUTION floor — it means order is not the nuisance variable, so the floor must be a **volume-matched control draw spread AT LOTO FOLD SIZE**, read against its spread over multiple draws (§97). **That control does not exist yet.** Borrowing `knn_k_sweep`'s LOSO `v_star` spread (0.0551, which +0.059 clears by a hair) would be §128.9's stale-constant error in a third costume. ⛔ **Until then §130.3 is a DIRECTION, not a measurement, and must NOT be cited in W-TERMINAL-PHASE as support for arm C.** ⛔ LOTO is the CEILING a per-person model could reach, never a deployment number, never licence for per-user enrollment (D2-9 #7), and COMMANDED not executed ✅ **§130.7 — RESOLVED SAME DAY, the control was BUILT and the result SURVIVES.** `d3_loto_control.py`: 8 volume-matched draws, K=10 random within-subject folds so every fit trains on **~36 takes — LOTO's exact volume, different composition**; **asserts the order-invariant builder in code** so §130.4 cannot recur; reachability 64 loader calls. ⛔ The LOSO-volume half needed **no run** — `knn_k_sweep`'s `controls/spread` is the same construction at LOSO volume under the same builder, so **§130.4 is a READING fix, not a missing measurement**. ⚑ **THE TERMINAL-PHASE RESULT CLEARS, AND AS A PAIR:** `v*` **11.8×**, `backoff_mm` **9.1×**, `apex_lead_ms` **6.5×** (also rmse 8.4×, place 6.2×, along 2.5×) — §127.20's pair moving TOGETHER is what makes it a phase finding, not a single-metric artifact. ⛔ **THE CONTACT-RATE GAINS DO NOT:** `on-face` **0.6× — INSIDE the floor** and `arr∧face` **1.1× marginal**, so **"LOTO lands better" is NOT claimable; only "LOTO arrives with velocity" is** (§90.6 again — the landing test is blind to the thing that moved). ⚑ **The LOSO-side control column is deliberately NOT used:** `knn_k_sweep`'s control varies the TEST set, but this contrast is **PAIRED on all 320 takes**, so test-draw noise is absent by construction; the LOTO control varies **training composition only**, which is the nuisance that applies. ⚠ **Unmeasured residual:** the LOSO arm's own training-composition noise has no paired-compatible control, so the ratios are **optimistic** — a LOSO-side floor would need to be **~10×** the LOTO one to erase `v*`/`backoff`, but barely larger to erase `jerk` (1.9×) or `arr∧face`. ✅ **§129.3's two flips are ROBUST by DIRECTION, not by re-running:** the correct floor there (17.5) is **LARGER** than the imported one (8.33/16.67) and both verdicts were *toward null*, and a larger floor can only make them more null. ⛔ **W-TERMINAL-PHASE may now cite `v*`, `apex_lead_ms` and `backoff_mm` ONLY**, with the caveat attached |
| **§131** | **D3** | **LIVE** | ⚑ **THE READING FIX — cut leakage closed at the HARNESS, floors corrected at the SOURCE, and the numbers MOVED OUT of the record.** ⛔ **§131.1 — the shipped→re-cut redirect table was HAND-MAINTAINED and covered 3 files; an audit found 33 scripts reading a shipped `notes/d3/X.json` that HAS an `X_recut.json` sibling** — 30 places where a re-cut run could silently mix cuts, failing the same silent way a missing `SCRIPTS` entry does (§129.5). ✅ **The map is now BUILT FROM DISK**, every redirect PRINTS, and `EXEMPT_READS` carries the two genuine exceptions with reasons (`abort_screen` — aborts are cut-invariant, 0/28 have F/T; `accept_band` — calibration presses). **32 armed, 2 exempt.** ✅ **§131.2 — `d3_floors` gained `control(metric, volume)`** (LOSO ~250 / LOTO ~36 training takes), raising rather than defaulting, and the four order-invariant scripts now read it instead of an order floor measured on `correspondence_gmr_reference`. ⚑ **CORRECTION MADE BEFORE THE RUN: my own prediction that this moves verdicts "toward null because the bar gets larger" is WRONG for half the metrics** — `arr∧face` 16.67→17.5 ↑, `place` 3.599→4.34 ↑, `on_face` 5.0→12.5 ↑, but **`rmse` 8.29→3.39 ↓, `jerk60` 70.28→47.8 ↓, `v_star` 0.0967→0.0551 ↓ — things become MORE resolvable.** ⛔ So the switch is NOT conservative and every verdict had to be RE-READ, not reasoned about. ✅ **§131.3 — NOTHING REVERSED, ONE STRENGTHENED:** `knn_k_sweep` matched set **8→10 arms, still WITHDRAWN** (so §129.2 now stands on the CORRECT instrument, not just a robustness re-test); `gap_scale_nested` still null; ⚑ **`gap_feedback` goes 23/24 → 24/24 cells INSIDE the floor — the "HARDWARE REQUIREMENT" is now FULLY dissolved, no (τ, offset) condition shows a resolvable gain**; `hold_sweep` unmoved **even though its RMSE bar HALVED**, which is the direction that makes effects appear. ✅ **§131.4 — `experiments/d3_results_recut.py` → `notes/d3/D3_RESULTS_RECUT.md`**, because the record is ~6 200 lines and was accreting VALUES where it should carry DECISIONS. ⛔ **It reads `*_recut.json` and NOTHING else — a missing sibling RAISES, never falls back.** Separate file from `D3_RESULTS_TABLE.md`, which keeps its STALE banner. ⚑ **Two first-draft defects caught by checking:** `dist` and `hold` were **missing entirely** (absent from `knn_k_sweep`'s summary) — ⛔ a KMP number without `hold` beside it is unreadable (the zero-correction hazard) — and they are now in a **separate table with its scorer NAMED**, because the same KMP scores `place_mm` **15.74** in `endpoint_decomp` against **16.18** in the arm table: **the same metric name under two windows, stated rather than blended.** ⛔ **§131.5 — a killed run left a PLAUSIBLE PARTIAL ARTIFACT** (fresh mtime, correct new floor, **no `verdict` key**, log ending `Terminated`) that would read as complete — deleted and re-run; ⚑ **the harness should write temp-then-rename, NOT DONE and the cheapest remaining safety fix.** ⚑ And `run_guarded.sh --slots N` swaps the exclusive lock for counted slots: omitting it serialised a re-run for no reason — **~2 h 10 m against ~60 min at 3 slots** |
| **§132** | **D3** | **LIVE** | ⚑ **THE FOUR §131 ITEMS CLOSED — and the DEPLOYED ARTIFACTS WERE ON THE RETIRED CUT.** ✅ **§132.1 temp-then-rename**, verified BOTH ways (promotion byte-identical + gate 0.000e+00; a killed run leaves the artifact at its ORIGINAL mtime) — it earned its keep the same night when an orchestration reap killed two runs and **both real artifacts survived intact**. ✅ **§132.2 the lowdata harness is a declared `LOAD_IN` table, NOT a second harness** — the `d3_loso_recut` precedent PREDATES the from-disk redirect map, the reachability counter and temp-then-rename, so a standalone script would have re-lost all three; one mechanism now covers all five front-ends. ⛔ **§132.3 — FIVE CUT-LEAKAGE DEFECTS, every one found by RUNNING not reading:** (a) **`Path.read_text()` BYPASSES the §131.1 redirect map entirely** (the shim patched only `builtins.open`), found because a gate failed with the **DEMONSTRATION** among the failing rows — an unfitted arm can only differ across a CUT — ✅ blast radius CHECKED, **no published verdict affected**; (b) the map was a **STARTUP SNAPSHOT**, so running `phase_covariance` beside `amplification` compared ACROSS CUTS and failed by construction — ✅ now resolved **lazily, at read time**; (c) an **11th stale constant** (`REF_118_3`) that §128.6's twice-run sweep missed because it is an **in-function dict literal**, a third shape; (d) ⛔ **THE REACHABILITY GATE PROVES THE LOADER WAS REACHED, NOT THAT THE NUMBERS CAME THROUGH IT** — `d3_preflight_pack` re-ran `rc=0` with 8 loader calls and produced a **byte-identical** artifact because it loads the KMP from a FROZEN EXPORT; (e) the coverage gate **cannot see `exports/`** at all. ⛔ **§132.4 — the k-NN store IS the model, and it was built BARE at 09:40 before the cut was frozen at 13:52:** stored frames **65 339 → 52 669 (−19.4 %)** on **289 → 288 takes**, i.e. almost entirely **per-take shortening** — the post-contact dwell §127 showed teaches retreat was **literally deployed**; ⚠ §126.1's absolute `k = 100` is now a **1.24× larger fraction**. ⛔ **§132.5 — A REVERSAL THAT DID NOT SURVIVE ITS FLOOR.** The re-cut moves BOTH arms' abort advance sharply down (KMP **11.0 → 1.46 mm** median, k-NN **5.17 → 2.72**), which looked like it flipped §118.3 / §119.1's *"the k-NN is safer"*. ⛔ **A volume-matched control (8 draws, both arms re-fitted, same 32 aborts) WITHDRAWS it:** Δmedian **−1.26 = 0.92×** the 1.369 floor, Δworst **−5.90 = 0.39×** the 15.313 floor, **and the ordering FLIPS — the KMP is safer on only 6/8 draws by median, 5/8 by worst.** ✅ §118.3/§119.1 are neither overturned NOR confirmed: **the between-arm abort ordering is not resolvable in either direction**, and §119.1's mechanism has no observation left to explain. ✅ The **within-arm, across-cut** drop is unaffected and stands. ⛔ **§132.6 — AND THE SAME FOR THE ESTIMATOR'S LAST CLAIM.** eq.26 amplification median **1.115 → 0.959 (below 1)** against the k-NN proxy's **1.140** read as *"the simpler estimator is better calibrated"*. ⛔ **`d3_amplification`'s OWN 8 control draws, pushed through the statistic leave-one-control-out, WITHDRAW it:** null mean **1.022** (a passing positive control), null spread **0.666**, so the gap **−0.181 = 0.27×** — and *"below 1"* is **also** unresolvable. ⚑ **The control existed; the fix was a READING (§130.7's situation).** ⚑ What survives: eq.26 **does not demonstrably exceed 1 on D3, nor differ from the k-NN's proxy** — a **FAILURE TO REPLICATE §70, not a reversal**. ⚑ **BOTH §132 headlines are withdrawn by their floors, neither re-opens §126, and that is the DIRECTION labelling doing its job.** ✅ **§132.7 — W-LOWDATA arm A is a NULL on its OWN floor**: endpoints move 2.1–7.0 pts against a **k=1 within-fold draw spread of 58.4 / 41.6 pts**, 8–20× inside it, so the frozen STOP RULE fires (and at k=7 the spread is correctly `None` — C(7,7)=1 — recorded, not fabricated). ✅ **§132.8 — coverage 37 undeclared → 0 UNREAD**: 20 EXCLUDED with reasons, and a new **OPEN** bucket carries 17 that are read but whose decision is not the reader's — the gate still FAILS on them, by design. ⛔ **§132.9 — the 240 Hz LOTO jerk grid is NOT done and the premise was WRONG:** `t_a` is **also 60 Hz** (`sc_index` subsamples 240→60), so there is **no full-rate data anywhere in that scorer** and `jerk240` needs a full-rate PREDICTION PATH plus a LOTO-volume floor — **§115.1 stays unsatisfied for LOTO** ✅ **§132.10 — THE DEPLOYMENT GATES WERE ALSO STALE** (dated 10:18, before the 13:52 freeze) and are re-run: **k-NN G0–G5 all PASS** on the shipped store. ⚑ **A real-time overrun disappears — the retired store had a query costing 5.276 ms against a 4.167 ms budget, which the p99-keyed gate did not fail on; on the re-cut store the worst query is 0.131 ms.** G5 worst commanded speed 7.105 → **4.801 m/s**, clamp exposure 16.17 → **9.81 %**; ⚠ `frac_takes_over_clamp` still **1.0** — less exposure, not none. ⚑ **§132.11 — WHY THE k-NN AND NOT THE KMP, asked directly:** *indistinguishable* was about ACCURACY only, and ✅ **two things genuinely favour the KMP** — at the DEPLOYED k=100 it is **smoother** (jerk **×7.60/×16.23** vs **×12.76/×34.29**; §129.2 withdrew that only in a MATCHED-ACCURACY sense against high-k arms) and smoother again at low volume. ⛔ **But its three cited capabilities do not survive:** covariance **fails to replicate** (§132.6); via-point conditioning is **unused** (the DMP owns the approach, the commit frame does the conditioning, §90's 14×); and **smooth extrapolation INVERTS** — leaving the training support IS the hazard, and the KMP leaves the demonstrated envelope on **75.0 % of aborts (worst 33.02 mm)** and **7.8 % of approaches (worst 58.63 mm)** where the k-NN leaves it on **0.0 %, 0.000 mm, at k = 10, 100 AND 800**. ⚑ **THAT IS DIFFERENT IN KIND FROM EVERYTHING WITHDRAWN HERE: both dead claims died INSIDE a control spread; a convex combination cannot leave its hull, so the excursion is 0.000e+00 by ALGEBRA — it needs no floor and cannot be withdrawn by one.** ✅ **Ship the k-NN, k=100** — a smoothness ratio (COMMANDED) against a structural bound in front of a withdrawing human — ⚑ with a **DEFINED TRIGGER**: if check 1 shows ×12.76 is not executable while ×7.60 is, re-open it |
| **§133** | **D3** | **LIVE** | ⚑ **TWO HYPERPARAMETER FAIRNESS QUESTIONS — `n_ref` comes back NULL; the DEPLOYED `k` comes back INHERITED, NOT JUSTIFIED.** ✅ **§133.1–2 — `n_ref` audited under the REPORTED builder for the first time.** ⛔ Both prior D3 sweeps (§104 test A, §121.6) ran under the **retired** `correspondence_gmr_reference`, so the shipped configuration (`input_sorted_gmr_reference`, `n_ref` = 120) had **no neighbours** — one point from §104 test B. ⚑ **And filling the row is CHEAPER than §104's design:** the order floor is exactly 0.000 under this builder, so **one fit per cell is the whole measurement** (32 fits vs §104's 2 folds × 4 values × 4 orderings) — §104.3's own rule (*a causal intervention beats an indirect dose–response*) applied to itself. **RESULT: NULL across an 8× range** — worst movement `arr∧face` **0.25×** its floor, RMSE 0.18×, on-face 0.08×; floors read LIVE from `knn_k_sweep_recut`'s own control spread. ⛑ **The `n_ref` = 120 cell reproduces `loso_n8_recut`'s `invariant` arm fold-for-fold at |dev| = 0.0 on 8/8** (it reuses `d3_loso_n8._load`, so the pool is provably identical) — *the reported fit, not a lookalike*. **§58 replicates on D3; §121.6's caveat stays scoped to LOW VOLUME.** ⚠ **§133.3 — the ONE channel that moves is the one with NO floor, so it gets NO verdict:** `cov_median` falls on **6 of 8 folds** (pooled 0.300 → 0.163, P2 0.580 → 0.125). ⛔ **Scope condition, not a finding: eq.26's MAGNITUDE is `n_ref`-sensitive, so §110's support self-report and §132.6's amplification are `n_ref`-CONDITIONAL.** Amplification is a ratio of ratios so a *uniform* shift cancels — **but this shift is NOT uniform** (P2 ~4.6×, P8 ~1.6× and non-monotone) — immunity is **assumed, not tested**, and it matters because after §91/§129.2 the KMP's case rests on §110 alone. **Measure a `cov_median` floor before reviving it.** ✅ **§133.4 — the k-NN comparison IS fair, verified in code not asserted:** every `k` is fitted and scored as a WHOLE UNIT (all metrics, 11 `k`, + `k=N_train` positive control + demonstration); **no per-metric `k` selection exists anywhere** (every `d3_*.py` searched); every reported table uses ONE arm, `knn k=100`, for every metric — and on D3 that is the k-NN's best on **`place_mm` only** (16.46, the grid minimum), i.e. where it is special it favours the k-NN. The one selection, `matched_sets`, is §91's both-axes-same-grid rule reporting a whole row. ⛔ **§133.5 — BUT `k` = 100 WAS SELECTED UNDER TWO FLOORS SINCE CORRECTED: §128.9's TWELFTH INSTANCE, and the first found in a DEPLOYED ARTIFACT'S OWN RATIONALE.** `knn_d3_deployment.json`'s `selection_rule_evidence` cites `arr∧face` **3.59** (now **17.5**) and jerk@60 **210.2** (now **47.8**) — ⚑ **both corrections point the SAME way, at a larger `k`.** On the re-cut grid **`k` = 800 is inside ALL FOUR accuracy floors of `k` = 100 and ~2.4× smoother at BOTH rates** (jerk@60 −219.3 = **4.6×** floor, @240 −6499 = **5.0×**), at 4.9 % of the cycle, and the §119.1 envelope bound is **identical** at k = 10/100/800. ⚑ **NOT a §78 decimal-places call** — accuracy genuinely does not resolve and smoothness genuinely does. ⛔ **Nor is the rule 'maximise `k`':** the drift is monotone so *inside the floor at each step* **ACCUMULATES** — by `k` = 12800 `place` (+5.1 vs 4.34) and `on-face` (−15.9 vs 12.5) are resolvably WORSE (§77's shape); and `arr∧face` falls 38.4 → 33.8 across the band, so the trade is **smoothness bought with arrival**, the axis §125 says the k-NN wins on. ⛔ **NOT DECIDED HERE** — the fork is written into `notes/ONLINE_DEV_SETUP_20260906.md` §2a and **gated on hardware check 1**; if ×12.76 is not executable, **go to `k` = 800 BEFORE the KMP**, which keeps the structural bound the family was chosen for. ⚑ `k` is a QUERY parameter, not a store property (`.npz` is `store_x`/`store_y`) — one manifest field, ⛔ **but `preflight/` and `replay_d3/`'s `expect_ee` are computed AT `k` and must be regenerated or the fixtures certify a different estimator than the one running.** ⛔ **STANDING RULE: a deployed artifact's stated selection rationale is a CITATION and goes stale exactly like a constant — re-read every deployed justification whenever the floors it cites are re-measured.** §128.6's sweep searched SOURCE; this one was in shipped JSON, where no sweep looked |
| **§134** | **D3** | **LIVE** | ⛔ **THE DECIDING EVIDENCE FOR THE ESTIMATOR CHOICE WAS UNSIGNED — EVERY KMP ENVELOPE EXCURSION IS A *RETREAT*.** §132.11 / the deployment brief rest the k-NN recommendation on the one property that **needs no floor**: a k-NN mean is a convex combination and cannot leave the demonstrated hull, while the KMP leaves it on **75.0 %** of aborts, worst **33.02 mm**. ⛔ But `excursion()` computed `out = max(over, under)`, **collapsing the sign** — so *commanded past every demonstration TOWARD the fist* and *retreated further than any demonstration* scored **identically**, on a statistic where those are **opposite hazards**. ⚑ Never academic: all 24 abort excursions sit on **axis 0, the closing axis**. ⛑ **Re-run reproduces all four published figures exactly** (33.02 / 58.63 / 0.750 / 0.078) **and the k-NN positive control at 0.000e+00**; `worst_mm` is unchanged. ⚑ **THE SPLIT: abort — 24 of 24 outside-takes are UNDER (retreat, axis 0, worst 33.02 mm); only 2 are OVER and both on the LATERAL axis, worst 3.17 mm. Approach — 25 of 25 UNDER, ZERO over. Corpus-wide, over-excursions on the closing axis = ZERO.** ⛔ **Does NOT touch the algebra** (a KMP can leave the hull, a k-NN cannot) **or any accuracy/smoothness/`k` result. DOES touch the sentence the recommendation is carried on** — *'in front of a withdrawing human'* is not what was measured; the KMP left the envelope **backwards**, hardest where the human withdraws. ⚑ **And it RECONCILES the two safety instruments:** §132.5's commanded advance had the KMP nominally safer (1.46 vs 2.72 mm) but was treated as unresolved while the envelope was treated as deciding — **both now point the same way**, and the conflict was an artifact of `max(over, under)`. ⚑ **The remaining argument is a PRIOR, not a measurement:** a kernel regressor is unbounded off-support and *could* extrapolate toward the human on data D3 lacks — a real reason to prefer a bounded family for contact, ⛔ but state it as an **unfalsified worst case**, never as *'the KMP advances past the demonstrations at a withdrawing human'* (**zero takes**). ⚠ Scope both ways: §126 still binds (G5 `frac_takes_over_clamp` = **1.0**, so the hull the k-NN cannot leave itself breaks the clamp on every take), and a 33 mm unmodelled retreat is an arrival/legibility cost, not a free one. ⛑ **STANDING RULE: when a metric is cited as SAFETY evidence, check its sign convention distinguishes the hazard from its opposite — a magnitude collapsing 'toward' and 'away' cannot support a directional claim, however large.** §77's mirror of §132.6: there, a difference with no null; here, a magnitude with no direction |
| **§135** | **D3** | **LIVE** | ⚑ **THE COVARIANCE FALLBACK DOES NOT EXIST — and a gate lives in the TAIL, not the distribution.** ⛔ **Premise corrected (Eric):** the shipped KMP does **not** return to commit on unrecognised input. `commanded()`'s only fallback is the §57 closing-speed gate, **latched by cumsum so it never disarms**, while `var` (eq.26) is computed every step and **discarded** — so on an abort the gate is still armed from the approach and the arm follows the kernel (§134: backwards, 33 mm past the hull). ⚑ **The KMP's headline capability is absent from the command stream**, as §132.11 said of via-point conditioning; it is the one mechanism a k-NN cannot have (no calibrated scale on its distance proxy). ⛔ **§135.1 — the pre-registered kill FIRED and the criterion was the WRONG INSTRUMENT.** Rule 1 (*overlap > 0.5 ⇒ null and STOP*) fires at **0.713** — ⚑ but distributional overlap is wrong for a **one-sided threshold**, which needs only the **upper tail**: approach p90/p99 **2.71 / 31.7** against abort **131.6 / 360.0**, i.e. **~50× and ~11×**. **Recorded as a mis-specification; the sweep is therefore POST-HOC and must not be quoted as a validated gate.** ⚑ **§135.2 — and the sweep finds a clean operating point.** Re-gating is **EXACT with no refit** (open-loop at `gap_scale=None`, §91's W9 mask): at a **p90** threshold the worst commanded abort advance falls **17.59 → 9.81 mm (−44 %)** at **ZERO approach cost (median AND p90)**, firing on **3.9 %** of armed approach samples. ⛔ **A cliff sits immediately below:** p75 costs **101 mm** at the approach p90, p50 costs 66 mm median — **any operating point needs margin above p90, re-measured on any `n_ref` or input-spec change.** ⚠ **§135.3 — NOT a vindication of §70** (amplification failed to replicate, 0.27–0.41× floor; magnitude is `n_ref`-conditional per §133.3, so the threshold is tied to `n_ref` = 120 and does not transfer) and **NOT a reason to change the deployed arm today** — it says the KMP has an *unexercised* option, cheap and hardware-testable, not that the shipped arm is wrong |
| **§136** | **D3** | **LIVE** | ✅ **MEAN COLLAPSE REFUTED — and D3 had NO MEAN ARM to ask with.** ⛔ The null set is `hold` (zero correction) and `dist` (a 1-D lookup that DOES vary with input); **neither is the constant-output regressor**, so §23's *constant-output regressor in costume* had never been tested here. D1 carried `const`; D3 dropped it — and CLAUDE.md predicts the exposure (EE ~92 mm against the fist's ~628 mm). ✅ **§136.1 HALF 1 — there IS something to explain:** demonstrated contact-endpoint sd **within subject** **23.97 / 15.85 / 16.04 mm** (ranges 226 / 124 / 134), and 16 mm of vertical sd is large against a face only **±25 mm** tall (§81), the axis every miss lives on. ⚑ **The model reproduces 70–85 % of that spread** (sd ratio 0.70 / 0.85 / 0.69) — a collapsed arm scores 0.00 by construction. ✅ **§136.2 HALF 2 — it beats the LEGITIMATE null decisively:** pooled, against the mean of the fold's TRAINING targets, model **36.3 mm** vs **78.3 mm**, **skill 0.785**; endpoint correlation 0.53 / 0.61 / 0.78. ⛔ **§136.3 — BUT the within-subject null is an ORACLE and my frozen criterion was OVER-STRONG:** it uses the **test** subject's own mean endpoint, which LOSO denies the model, so it is a **CEILING** comparison and *skill ≤ 0 ⇒ collapsed* does **not** apply to it (it does apply to the pooled arm). **Mis-specification recorded.** ⚑ **mean −0.134 but MEDIAN +0.129, 5 of 8 folds positive** — dragged by **P5 alone** (64.9 mm vs its own-mean 38.9); excluding P5 the mean is **+0.101**. ⛔ **§89's rule binds: one fold fails and it must be NAMED, not averaged.** ⚠ **P5 is NOT flagged by the covariance** (fold `cov_median` 0.1, mid-range) — §105.6's pattern, *the worst fold on contact is not the least certain*. **Honest statement: against an oracle knowing the held-out person's average contact point the model is at PARITY on 5 of 8 bodies and fails on one — so D3's adaptation is largely BETWEEN-person (recovered from the fist trajectory alone under LOSO, which IS the cross-user claim) plus partial within-person tracking.** ⛔ **GUARD NAMED NOT REMOVED (§23): the demonstrated endpoint is ~where the fist was at contact because they met — these numbers show the output TRACKS THE INPUT, and are NOT evidence of anticipation or reactive content** |
| **§137** | **D3** | **LIVE** | ⛔ **TWO LIVE CUT HAZARDS IN `exports/`, both found by LISTING THE DIRECTORY, not by reading a script.** §132.4 rebuilt the deployed artifacts and **did not catch these.** ⛔ **§137.1 — `exports/knn_ros2/` was the RETIRED-CUT store** (**65 339** frames / 289 takes against the certified **52 669** / 288), hand-assembled 09-04 **09:40**, i.e. **before the 13:52 cut freeze** — the store carrying the **5.276 ms** query against a 4.167 ms budget. ⚑ **Nothing in `experiments/` referenced it**: `d3_knn_pipeline_gate.py` sets `ARTIFACTS = exports/knn_runtime`, so **every G0–G5 pass ever reported was about the OTHER tree.** ⚑ **It was the most dangerous tree present because it looked the most ready** — the only one carrying the ROS2 node code beside a store, i.e. what a hurried copy grabs. ✅ **Resolved by removing the choice:** node code moved to `knn_runtime/node/`, `knn_ros2` quarantined under `DO_NOT_SHIP.md`. ⛔ **§137.2 — the D3 KMP export shared a directory with the D2 PILOT stores** (`kmp_d2_*`, 08-21): a loader globbing `*.npz` matched **both corpora** and `kmp_d2_deployment.npz` **sorts first**. Quarantined; ⚑ and `kmp_runtime` **had no HANDOFF at all** — the non-deployed arm was the undocumented one, which is backwards since its bench role (check 1 on both arms, the two open forks) is what needs explaining. ✅ **§137.3 — `exports/SHIP_THIS.md` is the copy index; both trees now carry `docs/`** (hardware checks, setup brief, live-trial protocol, results table) so a number is checkable at the bench without the repo. **G0–G5 re-run on the consolidated tree: ALL PASS** (G3 p99 **0.0845 ms = 2.0 %** of cycle, worst 0.1165). ⚠ G4 is **3 of 4** — IK feasibility is robot-side, **DECLARED not exercised, never assumed passed**; ⚠ G5 stays **reported-not-pass/fail** (48/48 takes cross the 0.3 m/s clamp, worst 4.801 m/s — **less exposure, not none**). ⛔ **`replay_d3/`/`preflight/` are NOT interchangeable between arms** — `expect_ee` is computed AT the arm's hyperparameters (the failure that produced two packs reporting identical jerk on 09-05); now stated in both HANDOFFs. ⛑ **STANDING RULE — §133.5 generalised past JSON: a DEPLOYED TREE is part of the artifact surface and goes stale like a constant or a citation. Enumerate `exports/` and re-check every tree's provenance whenever the cut moves — a gate that names one path proves NOTHING about the directory beside it.** |
| **§138** | **D3** | **LIVE** | ✅ **W-FRAME ON D3 — §90 REPLICATES ON CITABLE DATA, ⛔ but the PRE-REGISTERED HEADLINE STATISTIC IS A NULL.** ⛑ **Two gates first:** `check_frames` **352/352** — un-framing returns the EE to **2.7e-09 µm** across all nine (in,out) pairs, and *that* is what licenses the comparison (RMSE differences are MODEL differences, not coordinate ones) — and F1 reproduces `loso_n8_recut` at **\|dev\| 6.6e-11 mm on 8/8**. ⛔ **A PORT BUG NEARLY SOLD AS A RESULT: the first run returned `origin→origin` 967.59 mm / `base→base` 778.52** against D2's 50.46/52.23 — ⚑ a ~1 m *"result"* pointing exactly the way the hypothesis wanted. `d3_loso._fold` un-frames the PREDICTION correctly so it LOOKS frame-agnostic, but the `hold` baseline and the §57 gate's fallback are **frame-dependent constants valid only in the commit frame** — zero means *the origin of the output frame*, i.e. the floor-projected TORSO in `origin`, ~1 m away, across a hold that is half the segment. ✅ Fixed by holding **the commit pose expressed in the output frame** (reduces exactly to shipped code where that vector is zero — **F1 came back bit-identical**, proving the fix touched only non-commit arms). ⛑ **`d2_frame_ablation.py` documents this trap at its own line 228 and the port walked into it anyway** — §77: the formula was right, the CONSTANT came from the wrong frame. ⛔ **§138.2 — IDENTITY COST (LOSO−control) IS INSIDE ITS OWN FLOOR ON EVERY ARM** (0.01×–0.23×), read against each arm's **own** 8 draws, never a borrowed floor (§130.5): bad frames swing violently with training composition (`origin→origin` draws **41.6→173.4**, `commit→origin` **122.9→675.8**). ⚑ **The tell: going 5→8 control draws moved `commit→origin`'s id cost from +142.83 to +1.29** — a statistic that moves 110× on the number of null draws is measuring the null. **The cross-user PENALTY is NOT resolvable on D3 and must not carry the claim.** ✅ **§138.3 — WHAT RESOLVES IS THE PAIRED PER-FOLD COMPARISON, §90's own fix:** vs F1 on the same 8 folds — `origin→origin` **+77.23, 8/8 worse**; `base→base` **+26.46, 8/8**; `commit→origin` **+276.56, 8/8**; `origin→commit` +4.67, 7/8. **8/8 is a sign test at p = 0.0078.** ⚑ **The OUTPUT frame carries it — output-only +276.56 vs input-only +4.67, ~59×** — replicating §25/§90 without §25's pinned-reference caveat. ⚑ **BEYOND D2: the torso frame is WORSE THAN NO NORMALISATION** (98.40 vs 47.63; paired +50.77, **6/8**) where D2 had them level — it **manufactures** cross-person variance (§25's yaw-through-a-lever); ⚠ but 6/8 not 8/8, driven by **P6 (+150.8) and P8 (+129.9)** — name them, do not average (§89). ⚠ **§138.4 SCOPE: the alternatives are worse WITHIN one body too** (within 44.41/39.83/94.96 vs commit's 17.13), so the paired result is about **absolute LOSO LEVEL, not specifically cross-user transfer**. The mechanism signal is **LOSO÷within** — commit **1.24**, base **1.20**, `origin→origin` **2.22**, `commit→origin` **3.14**: torso-anchored frames degrade disproportionately when the BODY changes while base is uniformly bad — ⛔ but `within` trains on ~32 takes vs ~250 and is **NOT volume-matched**, so it is **a direction, not a measurement**. ⛔ `on-face %` again cannot rank frames (§90.6): `base→base` **90.3 %** while 2.25× worse on RMSE. ⛔ Frame and derived commit stay ONE mechanism — **claim the STRUCTURE** |
| **§139** | **D3** | **LIVE** | Lateral kernel mechanism test: corrected uniform-rescale control is exact; relative reference raises lateral slope 0.545→0.702, whitening adds no recovery (0.700, 4/8). No adoption. |
| **§140** | **D3** | **LIVE** | Relative reference LOSO: lateral gain transfers (7/8), but approach RMSE 21.17→22.24 mm, jerk +28%, P8 envelope −20 points. Gates pass; frozen adoption screen fails; later stages not run. |

---

## 32. SETTLED SCOPE (2026-07-31) — the KMP owns the post-commit dynamic segment, and that is the deliverable

*Plan-level decision, taken on the §30–§31 evidence. It narrows the KMP's remit deliberately and
should be read as the current definition of what this component is for.*

### 32.1 The decision

**The KMP encodes the dynamic post-commit motion into contact — nothing more.** The DMP delivers the
robot to a commit pose; from there the KMP produces the robot's motion to meet the observed fist at an
online-determined contact point. Contact ends the segment; F/T and the DMP own the retreat.

**The justification is fluidity, not accuracy.** The claim being made is that this segment is what
makes the interaction feel like a real fist bump rather than a robot executing a plan while a person
happens to be nearby. That is a legitimate and narrow objective, and it is what the evidence supports.

**Explicitly OUT of scope, and dropped as goals rather than deferred:**

- **Spatial adjustment / correction-space coverage.** §30.5's gates 1, 4 and 4b fail and are not being
  chased. The correction envelope is narrow (41 mm variation, 26° × 17°) and that is accepted.
  *Confirmed independently 2026-08-04 (§37):* holding out the entire 23-take commit-displacement grid
  costs **−2.6 mm** against a volume-matched control, i.e. nothing — that grid is inside the map's
  support and buys no generalization. Dropping it as a goal was correct, and D2 is right to fold it in
  as a crossed factor rather than spend 24 takes on it.
- **Anticipation.** The CA cannot know where the OA is going before the arm is raised, and does not
  try to. The early approach is a cue to begin, not a prediction target. This is also the more
  faithful account of the human interaction.
- **A trigger model.** §30.7 found the launch trigger keyed to nothing measured (separation is the
  tightest candidate at ±32 %). **This stopped mattering** once §31.3 showed the go behaviour emerges
  continuously from the map — demonstrated displacement is 9 mm at 650 mm separation and 105 mm at
  100 mm, so *no discrete trigger is needed at all*.
- **Timing control.** Gate 5 fails at 271 ms and block E shows no hold/go differentiation. What the
  model does deliver is **arrival synchrony**, which is a weaker and different claim (§32.2).
  *Sharpened 2026-08-04:* the block-E holdout re-scored on the approach window gives **175 ms
  synchrony** against an 83 ms reference (§36.3) — the model does not synchronise on hesitation takes
  at all, which is the positive confirmation that hold/go is out of scope rather than merely unproven.
  Hold/go becomes testable only once D2 demonstrates it deliberately.

### 32.2 What the evidence actually supports, stated at the strength it will bear

1. **Mutual convergence is real and measured** (§30.6): displacing the commit pose is absorbed ~50/50
   by the two parties, at r ≈ 0.9 in all three axes. The controlled side is genuinely co-adapting —
   the first corpus in this project of which that is true (§23 established the opposite for track C).
   **QUALIFIED 2026-08-04 (Tier 1.4, §42): the split is a median with per-take sd 0.430 and it varies
   with displacement magnitude (0.197 at 40 mm vs 0.556 at 90 mm). The convergence is real; "the
   split" as a constant is not.**
2. **The learned map beats both non-learned alternatives** (§31.3, figures refreshed §36.2): **23.0 mm
   held-out RMSE over the approach window**, **27.2 mm at contact**, `frac_err` **0.311** and **67 ms
   synchrony**, against 69.5 mm approach / 50.5 mm contact for DMP-alone and 33.8 mm / 41.2 mm for a
   distance-keyed lookup. *(The whole-segment 11.3 mm quoted elsewhere is diluted by the 83 % hold and
   is not the headline — see §31.3. The 22.9/29.9/0.32 previously quoted here are the same quantities
   **before** the stall repair, which the published model never actually applied; §34.3 prices it and
   it is strictly better.)*
3. **The decomposition is the finding, not the win.** Separation buys the spatial path — a lookup
   table with no learning reaches 15.3 mm and shape r 0.965. **Velocity buys the arrival timing and
   requires a learned map:** `[sep]`-only synchrony is 199 ms, indistinguishable from the lookup's
   191 ms; with velocity it is **83 ms**. A schedule or a table cannot represent that at any
   resolution. **This is the specific, defensible reason the KMP earns its place in this seam**, and
   it maps directly onto the fluidity objective.
4. ~~**It survives structure it never saw** (§31.3, block-E holdout): 15.1 mm on hesitation takes
   excluded from training, against an 11.3 mm reference.~~ **WITHDRAWN 2026-08-04 (Tier 0.5).** Block E
   is a **passed negative control, not a capability**: the EE never differentiates hold from go, so the
   output is insensitive in the region the input excursion probes. Re-scored on the approach window it
   degrades to 32.0 mm / `frac_err` 0.488 / **175 ms synchrony** against 24.1 / 0.341 / 83. See §31.3
   (corrected) and §36.3. **The supported claim is narrower: the map extrapolates safely at
   `[sep ≈ 350 mm, speed ≈ 0]`, off-support in the velocity channel.**
5. **It degrades predictably and flags it** (§37, added 2026-08-04) — the replacement for item 4, and a
   stronger claim because it was earned against a volume-matched control. On the bearing holdout the
   predicted eq.26 covariance rises **8123×** while error rises ~2×, and error tracks
   distance-to-support monotonically across all three block probes. **The model degrades and says so**,
   which is the architecture's actual generalization claim.

### 32.3 The honest ceiling

**n = 1 subject, leave-one-TAKE-out.** This is within-subject generalization. The accuracy figures and
the ~0.5 accommodation split may both be properties of this person; whether either transfers is the
open question and the reason D2 recruits across `functional_reach_mean`. **Do not write this up as a
cross-user result** — the §19–§20 lesson about beating a baseline on a low-variance interaction applies
here with more force, not less, at n = 1.

**Positional task tolerance remains unmeasured**, so 27.2 mm at contact has no grounded pass/fail. It
sits alongside track C's 21–57 mm band and below the ~52 mm fixture contact floor, which is
*suggestive of adequacy* and nothing more.

**Added 2026-08-04 — a second ceiling that is not about subject count.** §37 shows the map is on a
**thin tube**: holding out the one block carrying bearing diversity costs **+29.4 mm at contact** over a
volume-matched control. So even *within* this subject, the result is "works on this person's habitual
approach path", and the bearing axis is priced. Recruiting more subjects without also widening the
approach grid would buy a cross-user claim on a one-dimensional input manifold — §33's crossed bearing
× speed grid is not optional garnish, it is what makes the subject axis interpretable.

Uncorrected numbers carry the **242 ms instrumental lag**; every number carries the **1.378 mm
registration** term; and D1's commit is a **fixed preset**, so standoff does not cancel in the
commit-relative frame (§31.2) — a 141 mm effect and the largest single driver of correction variance
in the corpus.

### 32.4 What this scope decision changes for D2

The narrowed scope makes the next capture's requirements sharper, not looser:

1. **Fist-derived commit pose**, per the architecture spec — §31.2 prices the preset at 141 mm of
   uncancelled standoff dependence.
2. **Stratify standoff deliberately.** It is the dominant variance axis and D1 sampled it 3 / 53 / 4.
3. **Recruit across arm length** — 8–10 subjects at ~50 takes. This is now the *only* thing between
   the current result and a transferable claim, which makes it the top priority.
4. **Record per-cell labels in-bag.** Block E's hesitation timing is already lost.
5. **Add an F/T stream** so gate 9 becomes scoreable, and a re-don repeat so donning becomes an error
   bar rather than an assumption.
6. **Retire as gates, keeping only as diagnostics:** correction variation and direction span (1, 4,
   4b) — out of scope per §32.1; gate 2 — not applicable to CA-led (§30.5); orientation thresholds —
   the bolted prop leaves 1.5° at contact, so there is nothing to gate (§31.1).
7. **Keep as binding:** occlusion, dropout and timing continuity, registration residual, hunting
   rate, contact agreement once F/T exists — and **arrival synchrony as the primary model metric**,
   since §32.2 makes it the quantity the contribution rests on.

### 32.5 Standing methodological lessons from this session

Three analysis errors and one comparator error were caught by re-checking rather than by results
looking wrong; all are recorded in §30.9 and §31.4. The generalizable forms:

- **State the frame of every quantity before regressing two of them against each other.** The input
  side is Vicon, the output side is robot FK, and the commit frame is rotated from the base frame.
- **Draw null controls from the window the statistic lives in.** A take is 79 % pre-approach hold; a
  whole-take null makes everything look stable.
- **Never index a timing baseline on the test episode's own duration.** That is the temporal form of
  the tautology this project already guards against spatially, and it made a trivial schedule appear
  to beat a learned model on the one metric that mattered.
- **When a trivial baseline wins one metric and loses the rest, suspect the baseline.**

---

---

## 57. Hold-phase creep is FIXED — by an input gate, and NOT by an output deadband

The defect (§54): the fitted map drifts **1–11 mm through the hold** where the demonstration holds
within 1.2–2.7 mm. Invisible to every RMSE number, reads as twitchy on a real arm, and trips the
10 mm launch-detection threshold.

**The trade under test** is not "does suppression reduce the bias" — it must, by construction — but
**"is there a setting that removes the creep while leaving launch timing and contact accuracy
intact?"** Late launches are the dangerous direction: the fist arrives at an arm that is not there.

LOSO, all five folds. Predictions are computed **once per fold** and every variant applied post-hoc,
so the comparison is exactly **paired** — required, since `never_arrives` is a paired-only metric
(§51).

| variant | hold bias | launch err | \|err\| | late % | appr | pos@c | never % | min_g |
|---|---|---|---|---|---|---|---|---|
| none | 6.0 mm | −67 ms | 108 | 29.0 | 21.1 | 26.0 | 50.4 | 4.1 |
| hard 5 mm | 6.0 | −67 | 108 | 29.0 | 21.1 | 26.0 | 50.4 | 4.1 |
| hard 10 mm | 0.0 | −67 | 108 | 29.0 | 21.1 | 26.0 | 50.4 | 4.1 |
| soft 5 mm | 1.0 | **+17** | 83 | **53.4** | 21.1 | 29.6 | 57.5 | 7.8 |
| soft 10 mm | 0.0 | **+67** | 100 | **72.8** | 22.3 | 33.3 | 67.7 | 11.7 |
| soft 15 mm | 0.0 | **+100** | 125 | **82.8** | 24.2 | 37.7 | 74.8 | 15.7 |
| **gate 0.05 m/s** | **0.0** | −50 | 100 | 32.8 | **21.0** | **26.0** | **50.4** | **4.1** |
| **gate 0.10 m/s** | **0.0** | **−33** | **83** | 34.1 | **21.0** | **26.0** | **50.4** | **4.1** |

### The answer: gate the output on the INPUT closing speed

**Gating removes the creep entirely, *improves* launch timing (−67 → −33 ms, |err| 108 → 83 ms), and
costs nothing** — approach RMSE, pos@contact, never-arrives and min-gap are all unchanged to the
digit. It works because it enforces a structure the demonstration already has: the operator did not
move until the human moved either.

It is also the right *kind* of fix. It reads only the **causal input**, never the model's own output,
so it is a deployment state machine rather than an output filter, and it cannot be fooled by the very
bias it is meant to suppress. The gate latches (armed once closing speed has exceeded threshold), so
hesitation behaviour after arming is left entirely to the map.

**Recommend `gate` at 0.05–0.10 m/s**, which is also the threshold already used to define the hold
elsewhere in the pipeline — one constant, not two. The one real cost: late launches rise from 29.0 %
to ~33 %, so the gate converts a few early launches into late ones while cutting the median absolute
error by 25 ms. Worth stating explicitly since late is the worse direction.

### Two traps in this table that would mislead a reader

1. **`hard 10 mm` looks free and is not.** Every column is identical to `none` — but that is an
   artifact: **the deadband threshold equals the launch-detection threshold**, so it cannot by
   construction change a metric defined as "first frame above 10 mm". The metric is blind to it. Its
   real cost is invisible here and physical: the output **jumps by 10 mm** the moment the threshold is
   crossed, which is a step command on a compliant arm — the opposite of the fluidity this seam
   exists to buy. **Do not adopt it on the strength of this row.**
2. **`hard 5 mm` does nothing** because the median hold bias (6.0 mm) is already above it. A deadband
   below the bias it targets is not a weak fix, it is no fix.

**Soft thresholding is the honest failure.** It genuinely removes the creep, and it pays for it
exactly where predicted: launch shifts from early to **late** (29 % → 53–83 % of takes late) and
pos@contact degrades 26.0 → 29.6–37.7 mm. It is the trade this experiment was designed to detect, and
it is a bad one.

**Tooling:** `experiments/d2_deadband.py` → `notes/d2/deadband.json`.

---

---

## 76. The value ordering, as set by the project's goals (2026-08-14)

Eric's prioritisation, and what the evidence says about each. **Recorded because the ordering
determines which results are load-bearing and which are supporting.**

| rank | property | evidence | KMP-specific? |
|---|---|---|---|
| **1** | **Onset timing** — when to begin moving | **Supported.** Launch error −33 ms, \|err\| 83 ms, against a ~25 ms ceiling. Late on ~34 %. | **No** — k-NN ties exactly |
| **2** | **Spatial adaptation to an intermediate point** | **Well supported.** 25.6 mm at contact on an unseen body (~2 mm identity cost), robot absorbing 29 % of an imposed displacement, standoff cancelling 3.8×. | **No** — k-NN within ~1 mm |
| **3** | **Smoothness + covariance** — motion predictable for a human who is closing the gap, and low-confidence output catchable | ⚑ **AMENDED BY §91.** ~~3–6× smoother than any k-NN; zero creep gated~~ — **both withdrawn**: creep is 0.00 for *every* gated arm (a gate property), and `knn k=2000` is **smoother** than the KMP at equal accuracy. **Covariance survives intact**: usable at 79.7 % / 10 %, amplification never below 1 where both k-NN proxies drop below it. | ⚑ **COVARIANCE ONLY** |

**The ordering is inverted relative to where the KMP-specific evidence sits**, and that is worth
stating plainly rather than discovering in review. Ranks 1 and 2 are **properties of the
approach** — the commit-relative seam, the derived commit, a reactive map with zero enrollment —
and are reproduced by a simpler estimator. Rank 3 is where the KMP itself earns its place.

**This is coherent, not contradictory:** the framing delivers the two most important properties,
and the estimator choice is justified on the third. It does mean the paper's argument is
*"framing first, estimator second"*, which §72 already says.

**Smoothness is upgraded by rank 3's justification.** It had been recorded as a deployment
nicety. Eric's reasoning makes it functional: **the human is closing the gap, so the robot's
motion has to be predictable enough for them to close it.** That is the track-A acceptance bar —
*"good enough that the human's own loop can close the residual"* — and a jittery command
undermines it directly, independent of where the motion ends up. **A 14.7× rougher k-NN command
is not a cosmetic difference under that bar.**

**Withdrawn by its author:** the acceleration-matching claim ("the fist doesn't move linearly,
it has acceleration control in the right areas"). §74 does not support it, and for a bump it is
not the right thing to want.

---

# Phase 17 — standing rules (2026-08-14)

---

---

## 77. RECURRENT FAILURE MODES IN THIS PROJECT'S EVALUATIONS — the catalogue

**Across track C, D1, D2 and D3 the failure has never once been a wrong formula.** It is always a
number that looks like a result until its null, its scope or its configuration is drawn from the
right place. **Twenty-one instances are now on record** (updated 2026-08-26). The table below
catalogues 1–13; **14–21 are recorded in their own sections and indexed in the continuation table
at the end of this section.** **Read this before designing any comparison.**

### A. The null is drawn from the wrong place

| # | Instance | What made it look real |
|---|---|---|
| 1 | **`sched` indexed on the test episode's own duration** (D1) | Unbeatable 33 ms synchrony. Oracle leakage. |
| 2 | **`hold`'s synchrony best in the table** (W3) | A flat prediction's `t90` falls back to the last index, and truth also lands near the end. `hold` has no timing content at all. |
| 3 | **Null control drawn from the whole take** (D1) | A take is ~79 % pre-approach hold, so every candidate looked artificially stable. |
| 4 | **Orientation scored against a ZERO null** (§61) | A flattering 1.32° gain. Half the correction is a per-subject constant, so a constant-output regressor looks like skill. |
| 5 | **The `ramp` null's `np.gradient` artifact** (§74) | A constant-speed profile showed the **highest** speed correlation of any arm (0.354/0.539). The entire correlation came from **one** boundary frame at the launch step; `std` was 0.000000 over every later frame. **It survived the first fix**, because the ramp was rebuilt *inside* the trimmed window so its discontinuity moved with the trim. |

### B. The metric is degenerate for the arms being compared

| # | Instance | What made it look real |
|---|---|---|
| 6 | **The hesitation ratio** (§63) | `dist` — a 1-D lookup with no timing input — "passes" the hold/go test at **0.033**. Any map that is a pure function of separation emits ~0 output speed whenever separation is frozen, so it scores ~0 **without detecting anything**. Valid for the demonstration; meaningless for any separation-only model. |
| 7 | **`never_arrives` as a fine-grained ranking** (§49 → 2026-08-14) | A 6.6-point difference between two models read as a capability gap. It is a **binary threshold on a contact plane whose own location is uncertain by 11.6–17.5 mm**, and the median shortfall is ~4 mm — so roughly half the takes fall either side by construction. **Valid as a qualitative separator between moving and not moving** (`hold` sits 61–85 mm short); **invalid as a ranking between two models that both arrive within millimetres.** |
| 8 | **A survivorship correction that reported nothing** (W5) | The common subset over all conditions is empty, because `hold` never arrives on any take. |

### C. The comparison is against the wrong scope or configuration

| # | Instance | What made it look real |
|---|---|---|
| 9 | **A within-subject figure quoted as LOSO** (§55 → §62) | The 44.5-point closing-speed gap is the W5 fit on D2_03, printed in a table headed *"unseen person"*. The LOSO gap is **13.7**. Caught only because a frozen bar written from it failed to match the measured clean arm. |
| 10 | **§69 scored the UNGATED KMP** (§75) | A conclusion about the product drawn from a research configuration. With the deployment gate, creep 5.95 → **0.00 mm** and launch −67 → **−33 ms**; two of four columns flip or tie. |
| 11 | **Mixed-construction normaliser** (§64) | pos@contact divided by 231 mm on D1 (a stance-shift *range*) and 105 mm on D2 (demonstrated *travel*). Made D2 look ~0.13 worse for a purely definitional reason. |
| 12 | **Registration applied inverted** (W1) | Fist and EE 1.47 m apart at contact while **every** count, label, travel and offset check passed. |
| 13 | **A caveat not applied to its own analysis's speculation** (§51 → §58) | The `n_ref` hypothesis was generated from `never_arrives` — the statistic that same section had just disqualified for cross-fold use. |

### The checks that catch them, worth running by default

1. **Exercise the transform end to end** against an independently computed quantity. Counts and
   labels verify bookkeeping and are blind to geometry.
2. **Draw the null from the window the statistic lives in.**
3. **Zero is not automatically the right null.** If any part of the output is a per-subject or
   corpus constant, include a **constant-output** arm and a **no-input** arm.
4. **Before comparing arms on a metric, ask whether any arm scores well on it by
   construction.** If a baseline with no relevant information passes, the metric is degenerate
   for that comparison — not the baseline impressive.
5. **When a trivial baseline wins one metric and loses the rest, suspect the baseline.**
6. **Score the configuration you intend to deploy**, not the research one.
7. **Check the scope of every number you quote or freeze a bar against** — within-subject and
   LOSO are different experiments.
8. **Both sides of a ratio must be the same construction**, read from the same scorer.
9. **Build a null so its artifacts fall OUTSIDE the analysis window**, and re-verify after any
   windowing change — the trim can move the artifact with it.
10. **Flag degenerate cases explicitly** (constant profile → correlation undefined) rather than
    emitting a number.
11. **A caveat established in an analysis binds the speculations in that same analysis.**
12. **A frozen criterion needs a bucket for "shrank a lot but still measurable."**

---

### 77.C — CONTINUATION, instances 14–21 (recorded in their own sections)

⚠ **Numbering note:** three sections each claim the *"fourteenth instance"* (§86, §87's void gate,
§88's ball model) — an artifact of three findings landing in one week. The catalogue treats **§88
as 14** and the other two as part of the same cluster; **the numbers are labels, not a ranking**,
and nothing depends on which is which.

| # | Instance | What made it look real | where |
|---|---|---|---|
| 14 | **The ball model proposed from a magnitude without its axis** | ‖offset‖ ≈ 64 mm, consistent to 3.6 mm between subjects — but **57.7–75.5 mm of it is IN-PLANE** and only 0.1–19.9 mm along the normal, so the radius was applied on the axis where the offset does not exist | §88 |
| 15 | **`on-face %` used to rank FRAMES** | A landing test is **blind to an arm that never reaches the plane**, so a frame that never arrives can score well | §90.6 |
| 16 | **The admission gate's rejects DOUBLED** | They inherited the previous section's defect rather than being a new signal — a landing test is still blind to how the landing was reached | §99.4 |
| 17 | ⚑ **The null was the SAME FIT** | The first instance where the null and the arm **share a fit** — every prior one had two. Training **order alone** moved the result **4.67 mm / 6.8 pts**, against a control spread of 5.5 mm | §100.2 |
| 18 | **The fixture-offset trap, third occurrence — and the SIGN was wrong** | `recover_step2.py` reads `Observed_Hand` **marker** z, so the covariate carried a marker-above-hand offset, signed the wrong way | §99.7 |
| 19 | **A magnitude without its axis, again** | would have discarded a third of the cell | §102.2 |
| 20 | **The window's tail read as the reaction** | it is the **RESET**, not the response | §102.3 |
| 21 | ⚑ **A frozen READING RULE that named a signature its own control does not produce** | *"a filtered controller shows up as position error"* — an over-filtered stream scores **jerk ratio 0.02 with 0.7 mm of error**. ⛔ **Sub-millimetre position error does not exonerate a controller** | §115.2 |
| 22 | ⚑ **Two contact metrics on which the MODEL beats the HUMAN demonstration** | `on-face %` scores the shipped arm **88 % on the 75 takes it never reaches the plane** (it is read at closest approach); `accept %` rewards central tendency. **A metric the model wins against the human is not a quality ordering** | §116.3 |
| 23 | ⚑ **A reproduction gate that failed on the REFERENCE artifact's PROVENANCE** | the shipped curve's two sub-arms were each drawn from a **fresh seed across a resume**, which its script's control flow does not show. **When a gate matches one cell family exactly and misses another, suspect the DRAW, not the scorer** — and run gates MID-FLIGHT | §116.9 |
| 24 | ⚑ **A within-subject arm read as the CONTROL for a cross-subject result** | it is not volume-matched (~30 vs ~250 training takes), so "gap helps LOSO but not within subject" reads as a TRANSFER mechanism when the volume-matched control shows **volume** doing the work (−2.42 pts at 30 takes). **The formula was right; the null came from the wrong condition** | §117.2 |
| 25 | ⚑ **A partner-motion model estimated from the final pre-contact window** | the fist marker is decelerating through hand compliance exactly there, so the velocity is barely sign-stable (positive on **56 %** of takes against the measured motion's **90 %**; sign agreement 63 %, r = 0.68). The extrapolation injects impact-window noise and moves overshoot in the **OPPOSITE** direction to the measured partner. **The formula was fine; the estimator was drawn from the wrong window** | §118.4 |
| 27 | ⚑ **A reproduction gate that passed at 0.000e+00 on 14 % of the corpus and reported PASS** | it joined on `segment_idx`, which is unique WITHIN a subject but not across it — D3's 320 scored takes carry only **44 distinct values**, so the join collapsed **7:1** and each subject's take was compared against whichever subject overwrote it last. Agreement was perfect and nearly meaningless. **A reproduction gate must assert its own COVERAGE: a worst-\|Δ\| of zero over an unstated denominator is not a pass** | §123.7 |
| 26 | ⚑ **A `k` sweep read as a two-way trade** | jerk and `v*` are monotone in `k`, so the whole sweep read as "smoothness vs accuracy". But **accuracy is U-shaped** — `arr∧face`, `place_mm` and RMSE peak at `k` = 50 / 400 / 800 — so a "trade" framing hid three interior optima and made "matched accuracy" silently metric-dependent. **Before calling a sweep a trade-off, check EVERY axis for monotonicity** | §119.3 |

⚑ **Instance 21 is the first that is not about a metric at all — it is about the sentence used to
READ one.** New standing check, and it is cheap: **a reading rule needs a negative control as much
as a metric does.** Feed the scorer a deliberately broken input and confirm the failure looks the
way the rule says it will.

---

---

## 78. STANDING RULE — offline numbers are a proxy; the real-world interaction is the object

**This is the rule that should govern how every table in this record is read, and it is written
last because it took the whole of Phase 14–16 to earn.**

Every metric here scores **fidelity to a July demonstration**. That is a *proxy* for what the
project is actually building: **a robot that meets a stranger's fist in a way that works for
them.** The proxy and the object are correlated, but they are not the same thing, and this record
now contains three demonstrations of them coming apart:

* **Hold-phase creep** (§57) — invisible to every RMSE number, and it would have read as a
  twitchy arm.
* **Command smoothness** (§71) — the k-NN wins several accuracy columns while producing a
  command **14.7× rougher than the demonstration**. No accuracy metric sees this.
* **Calibrated uncertainty** (§70) — the only property that tells a robot it is out of its depth,
  and it appears in no accuracy metric at all.

**Three consequences, and they are decision rules, not sentiment.**

1. **When offline numbers are comparable, do not decide on decimal places.** A 0.7 mm RMSE edge
   or a 1.1 mm pos@contact difference is not a reason to prefer a model. **Decide on the
   properties that bear on the live interaction** — smoothness, predictability, competence
   awareness, failure behaviour — even when those are harder to quantify.
2. **A real-world advantage that no offline metric captures is still a real advantage.** The
   smoothness and covariance results are exactly this, and both were found **only because they
   were looked for.** The absence of a metric is not evidence of the absence of value; it is
   usually evidence that the metric set grew around something else.
3. **The acceptance bar has always been a live property.** Since track A it has been *"good
   enough that the human's own loop closes the residual."* The human does ~71 % of the
   accommodating and is still closing while the robot moves — so **predictability matters to
   whether they CAN close it**, and a 4 mm residual to someone still moving toward you is not a
   missed bump. **None of that is measurable offline.**

**The practical instruction:** every offline result in this record is a **margin over a
baseline**, and it stays that way until positional task tolerance and a live trial exist. When
those arrive, **they outrank the offline tables** on any question about whether the interaction
works. Offline evaluation's job is to **rule things out cheaply and to catch defects that a live
trial would blame on the wrong cause** — not to select the deployed system on the fourth decimal
place.

*Corollary for the live trial:* if the KMP is justified by smoothness and calibrated uncertainty,
**those must be exercised and reported** — surface the covariance as a slow-down/abstain signal
and record its firing rate. An advantage that is not used is not a contribution.

---

# Phase 18 — the contact metric, decomposed (2026-08-14)

---

---

