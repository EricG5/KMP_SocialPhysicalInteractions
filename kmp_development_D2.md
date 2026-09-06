# KMP Development — D2 RESULTS (still live; the record D3 builds on)

> **The D2 findings that remain LIVE.** ⛔ **D2 is decision support and is NOT reportable** — ethics approval for the paper covers D3 (§117 scope banner). These sections are here because D3 cites them constantly, not because they can be published.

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

---


## 45. W1 — the D2 loader, and a registration trap that every other check survives

`experiments/dataset_d2.py`, a **sibling** of `dataset_d1.py` / `dataset_fistbump.py`; neither is
modified, so every prior track-C/D number stays reproducible. It reads the **export**, never a bag
(workspace boundary). Segment is `commit_event → contact`, contact-exclusive, **hold included**;
the retreat present in the export's commit→commit window is cut.

**The W1 gate passes on all five subjects: 290 segments, 288 distinct conditions.**

| subject | segs/cond | fist travel | EE travel | contact `dz` | hold frac | reg dev p90 |
|---|---|---|---|---|---|---|
| D2_01 | 58/58 | 657 mm | 111 mm | −48.4 mm | 0.63 | 3.3 mm |
| D2_02 | **58/56** | 625 | 100 | −53.4 | 0.33 | **18.1 mm** |
| D2_03 | 58/58 | 609 | 116 | −54.0 | 0.43 | 6.7 mm |
| D2_04 | 58/58 | 594 | 102 | −51.9 | 0.45 | 2.7 mm |
| D2_05 | 58/58 | 636 | 95 | −48.0 | 0.53 | 2.0 mm |

D2_02 resolves exactly as the export declares: takes 26 and 30 absent, take 58 present three times,
9 refusals, one unpaired commit event per bag.

**The trap, and it is the finding of W1.** The mocap→base registration was initially applied
**inverted**. Every other check still passed — counts, labels, cell composition, travel distances,
contact offsets — while the fist and the EE sat **1.47 m** apart at contact and never converged. The
only check that caught it was reproducing the export's independently-annotated `contact.sep_mm` from
the loaded streams. `T_base_mocap` is the **forward** transform (`p_base = R·p_mocap + t`), settled
numerically rather than from the field name: it carries `L2.p_robot_mocap` to the base origin within
**2 µm** and `L7.p_capped_mocap` to `out.t_goal_base_xyz` within **0.1 µm**.

> **Standing rule earned here: a loader gate must include one check that exercises the transform
> end to end against an independently-computed quantity.** Counts and labels verify bookkeeping and
> are blind to geometry. `contact_sep_reproduced_mm` is now permanent (realized 0.25–0.46 mm).

**Three corpus facts not in the export README, recorded so they are not rediscovered.**

1. **`delta_vec` is in millimetres**; every other position field is metres. A uniform loader puts the
   displacement ladder — the corpus's only coverage instrument — 1000× off.
2. **The mocap stream is clean, so the stall repair stays off.** `dt` median 4.167 ms with **one**
   frame above 20 ms across all 290 segments, against D1's every-take stall. D2-9 #9 is settled
   empirically: raw derivative, and the check is recorded per take (`n_stall`) rather than asserted.
3. **Hold fraction varies 0.33–0.63 across subjects.** An unweighted pooled RMSE is therefore
   silently subject-weighted by how long each person stood still — the zero-correction hazard
   arriving through the back door. The subsampling policy is load-bearing, not tidy.

**Parked:** D2_02's per-take registration jitter (p90 18.1 mm against 2–7 mm elsewhere) is ~18 % of
the EE correction that subject's model must produce. Field authority says use the per-take value, so
that is what the loader does; `reg_dev_mm` is recorded per take and `notes/d2/OPEN_ITEMS.md` carries
the trigger to revisit (anomalous LOSO fold or out-of-family accommodation split), as a **declared
sensitivity arm**, never a silent switch.

---

---

## 46. W2 — standoff substantially cancels under a derived commit, and the residual is on one axis

**The derived commit's central falsifiable prediction, tested before any model fit.** D1 used a fixed
preset commit and measured **141.5 mm of correction change per 231 mm of stance shift** — the largest
single driver of correction variation in that corpus. D2 derives the commit per take from the live
torso, so stance should cancel by construction.

Scored on the **P cell**: 30 takes, 5 subjects, standoff span **255 mm**, with `d` fixed at 160 mm,
δ = 0 and speed held at `natural`, so standoff is the only factor moving. Both §23 guards applied —
de-tautologized target (the **correction**, not the contact pose) and within-subject blocking.

| target | mm/mm | per 231 mm | 95 % CI |
|---|---|---|---|
| absolute contact position (base frame) — trivial control | 0.854 | 197.3 mm | [185.1, 208.6] |
| **correction from commit (commit frame)** | **0.160** | **36.9 mm** | **[22.7, 52.8]** |
| *D1 comparator, preset commit* | *0.613* | *141.5 mm* | — |

Within-level scatter (the noise floor) is **13.4 mm**, itself improved from D1's 24.7–37.0 mm.

**Reading: substantial but INCOMPLETE cancellation — a 3.8× reduction, with the CI excluding both
D1's 141.5 mm and zero.** The absolute-contact control behaves as it must (near 1:1 — the person is
standing somewhere else, so their fist arrives somewhere else), which is what makes the correction
row interpretable rather than a scaling artefact.

**The residual is confined to one axis, and that is the mechanistic part:**

| commit-frame axis | per 231 mm |
|---|---|
| **+X (robot→fist bearing, the reach axis)** | **−35.8 mm** |
| +Y (lateral) | −0.2 mm |
| +Z (vertical) | −8.9 mm |

**Lateral cancellation is essentially perfect (0.2 mm),** which is the strongest available evidence
that the commit-relative frame construction is correct. The leak is almost entirely along the reach
axis — which is the axis governed by the frozen `reach_offset` constant (~282 mm). That constant does
not scale with the person or their stance, so when someone stands further away the commit follows
them but the distance they must reach does not, and the residual correction absorbs the difference.
**This is the same class of finding as α's functional form: the value is not the problem, the
functional form is** — and like α, it is a capture-side decision this workspace reports rather than
patches.

**Frozen criterion, and an honest note about it.** `CANCELS` required the residual to fall below the
within-level scatter **and** the CI to exclude 141.5 mm. The second holds decisively; the first does
not (36.9 vs 13.4 mm), so the frozen rule outputs `UNDERPOWERED`. **That label is wrong for what
happened and is reported unchanged rather than retro-fitted.** The rule anticipated three outcomes —
clean cancel, no cancel, cannot tell — and the realized outcome is a fourth: a *resolved,
substantially reduced, non-zero* residual, with a tight CI excluding both endpoints. Note also that
the bar moved down as the effect did: judged against D1's 24.7–37.0 mm scatter the residual would be
marginal; against D2's own 13.4 mm it is resolved.

> **Rule for the remaining work orders: a frozen criterion needs a bucket for "the effect shrank a
> lot but is still measurable."** Freezing only pass / fail / indeterminate forces a real intermediate
> result into a label that misdescribes it.

**Scope.** 30 takes is thin and this was pre-registered as expecting a direction and an interval, not
a tight coefficient — an interval is what was obtained. D2_05 is included: the test is within-subject
and subject-centred, which removes any commit-placement offset, so its different commit rule does not
enter. The P cell holds δ at 0, so the corpus-wide azimuth/δ confound does not apply here.

---

---

## 62. Item 4 — THE CLOSING-SPEED ARRIVAL ADVANTAGE COLLAPSES AT DEPLOYMENT RATE ⚠ decision

`experiments/d2_rate_ablation.py` → `notes/d2/rate_ablation.json`. LOSO, five folds,
290 takes, both metrics, `hold` and `dist` scored at both rates — **the head-to-head Tier
1.1 specified and neither corpus ever ran.**

| | approach RMSE | pos@contact | never-arrives |
|---|---|---|---|
| **clean 240 Hz** | | | |
| `kmp [sep]` | 21.3 mm | 27.7 mm | 64.2 % |
| `kmp [sep, closing]` | 21.1 mm | 26.0 mm | **50.4 %** |
| `dist` | 29.3 mm | 37.5 mm | 84.5 % |
| `hold` | 63.7 mm | 103.5 mm | 100 % |
| **degraded 26 Hz / 50 ms** | | | |
| `kmp [sep]` | 21.3 mm | 26.6 mm | 57.1 % |
| `kmp [sep, closing]` | 21.8 mm | 27.9 mm | **58.0 %** |
| `dist` | 27.8 mm | 36.0 mm | 68.6 % |

**The closing-speed channel's arrival advantage goes from +13.7 points to −0.9 points.**
Sign inverted. Frozen verdict: **COLLAPSES** (the bar was half the clean gap, 6.9 points).
This reproduces D1's inversion (−27 ms against +133 ms clean) on a **five-body** corpus,
so it is no longer a single-subject curiosity.

**Placement is untouched.** Approach RMSE moves 21.1 → 21.8 mm and pos@contact 26.0 →
27.9 mm. **The KMP still beats `dist` decisively at both rates** (21.8 vs 27.8 mm approach;
58.0 vs 68.6 % never-arrives degraded). What degrades is specifically the *velocity
channel's* contribution, not the learned map.

**Three consequences, and the first one is a correction to §55.**

1. **§55 quotes a within-subject number inside a table headed "unseen person".** The
   "never-arrives 70.4 % → 25.9 %, a 44.5-point gap" is the **W5 within-subject fit on
   D2_03**. The **LOSO** gap is **13.7 points** — the closing-speed advantage is ~3×
   smaller across bodies than within one. This run's clean arm reproduces
   `notes/d2/loso.json` exactly (`[sep,closing]` 50.4 % vs published per-fold ~51 %,
   `dist` 84.5 % vs ~85 %), so the discrepancy is a quoting error in §55, not a
   disagreement between runs. *This was caught because the ablation's frozen bar was
   written from §55 and then failed to match the measured clean arm — the parity check
   is what exposed it.*
2. **The arrival result is a Vicon-rate claim.** Stated plainly: at a simulated
   deployment rate the closing-speed channel buys nothing on arrival. **D2 is a Vicon
   corpus, so this is a simulated bound, not a measurement of any tracker** — but it is
   now measured on both corpora and in the same direction.
3. **The contribution rests on placement and covariance honesty**, which both survive.
   Those were always real claims; §55 leads with the timing one, and that ordering should
   change.

**Carried confound:** a 50 ms input delay partially compensates the 240–270 ms operator
lag, which is why `[sep]`-alone *improves* under degradation (64.2 → 57.1 %). Read as a
direction, not a calibrated estimate. Both input channels were re-derived from the
degraded stream through the same `closing_speed_d2` the clean arm uses — never a
decimated clean derivative.

---

---

## 65. Item 5 — BLOCKED AT THE EXPORT. The six-step structure is not in the calibration bags

**Not a costing miss — the instrument is absent.** `calibration invariant 1` keys steps by
**index-in-order across writer stop/start boundaries**. Measured on the five exported
calibration bags:

| | writer gaps (> 0.05 s) | duration | sustained still-episodes |
|---|---|---|---|
| D2_01 | **1** | 362.2 s | 11 |
| D2_02 | **1** | 216.8 s | 9 |
| D2_03 | **1** | 175.8 s | 8 |
| D2_04 | **1** | 166.0 s | 6 |
| D2_05 | **1** | 172.1 s | 5 |

**One gap, not five, on every subject** — so the six segments the invariant depends on do
not exist in the export. And the obvious fallback does not work either: **still-episode
counts range 5 to 11**, so a motion-based segmenter would assign the six steps differently
per subject **with no ground truth to check against**.

**This was not built, deliberately.** A speculative segmenter would produce
`functional_reach_mean` values that feed W7's reach regression and the independent α
evidence — manufacturing exactly the class of artifact this workspace exists to catch, on
the covariate that is the recruitment axis. **Head height must not be substituted either**
(§22: approach-axis reach shape is orthogonal to stature, so the proxy manufactures a null).

**The fix is capture-side and is already an open item.** Track-D open item 2
(`calibration_manifest.json` at record time) has been open since 2026-07-29. Either:

* **re-export the calibration bags preserving the writer segments** (cheapest, the bags are
  in the capture workspace and are the authoritative source), or
* **ship a `calibration_manifest.json`** with step names, order and time boundaries.

Until one lands, **W7's `functional_reach_mean` regression stays BLOCKED**, and §52's
record of it as blocked-not-substituted stands unchanged.

*Salvage: the step-2 quantity is not lost.* Each subject's preferred bump height is already
recorded in CLAUDE.md D2-6 (own α 0.7320 / 0.6829 / 0.7211 / 0.7107 / 0.6128), extracted
capture-side. So the **α finding is unaffected** — what is blocked is reach shape, which is
a different measurement and the one §22 showed cannot be proxied by stature.

---

---

## 67. SCOPE DECISION (2026-08-14) — deploy live on Vicon; tracker transfer is future work

**Decided by Eric.** The P2 sensing fork in `notes/FORWARD_PLAN_2026_08_14.md` is resolved
as **option 1: run the KMP live on Vicon.** Transfer to other tracking modalities
(camera/markerless) is **deferred to future work**, not abandoned.

**What this changes.** §62 measured the closing-speed channel's arrival advantage collapsing
at a simulated 26 Hz / 50 ms. Under a Vicon deployment that degradation **is not on the
critical path** — the live system runs at the rate the model was trained on, so the timing
result transfers as measured and §62 becomes a **documented bound on future tracker work**
rather than a live constraint.

**What this does NOT change.** §62's two other consequences stand:

1. **§55 still needs correcting.** The 44.5-point closing-speed gap is within-subject; the
   LOSO gap is **13.7 points**. That is a cross-*body* shrinkage and has nothing to do with
   sensing rate, so it survives this decision intact.
2. **Placement remains the more robust leg of the claim** — it is stable across corpora
   (§64) *and* across rates (§62), where timing is stable across neither.

**What it makes load-bearing.** With markerless deferred, the live trial is the next real
evaluation, and **positional task tolerance becomes its prerequisite rather than a parallel
task** — without it the trial yields another set of margins with no absolute reading and its
subjective measures have nothing to calibrate against.

**Standing scope condition to carry on every live result:** *the timing contribution is
demonstrated at Vicon rate and is not claimed to transfer to a lower-rate or markerless
tracker; §62 is the measured bound and it predicts the advantage does not survive.*

---

---

## 68. Is `dist` a fair reference? — the audit says YES for its class, and raises a sharper question

`experiments/d2_dist_audit.py` → `notes/d2/dist_audit.json`. Every D2 headline is quoted as
a margin over `dist`, so the baseline's validity is load-bearing. **Baseline-validity
diagnostic — no threshold here decides anything about the KMP.**

### How `dist` actually works

Built fresh inside every fold from the training takes only (`d1_kmp.comparators`):

1. Pool every training frame as `(‖sep‖, EE displacement from commit)`.
2. Bin `‖sep‖` into **40 equal-width bins**; take the **mean** 3-D displacement per bin.
3. Predict by linear interpolation of that table at the test take's `‖sep‖`.

It is a **stateless 1-D function of scalar separation**. It has **no timing knowledge, no
velocity, no direction, no per-subject term**, and it never sees the test take's contact
time. That is what makes it the honest "no-learning" competitor: it captures *"the closer
the fist, the further the arm has moved"* and nothing else.

### The audit — five checks, LOSO, 290 takes

| check | result | reading |
|---|---|---|
| **Irreducible 1-D bound** (conditional mean of the target given `‖sep‖`, 60 quantile slices) | **29.1 mm** vs `dist`'s **29.3 mm** | **`dist` is within 0.6 % of the best achievable by ANY separation-only predictor** |
| Bin-count sweep, 10 → 320 | 29.4 → 29.1 mm | resolution is **not** what is being measured; the published 40 is fine |
| Bin occupancy | median **1204** samples/bin, min 26, **0 empty** | no thin bins, no silent interpolation across gaps |
| Queries outside table range (silently clamped by `np.interp`) | **0.00 %** | no hidden extrapolation |
| Bin **median** instead of mean | 28.1 mm | the published mean is handicapped by **1.2 mm** — small, and in the conservative direction |

**Verdict: `dist` is a legitimate, near-optimal reference for its model class.** It is not a
strawman, it is not under-resolved, and it is not being extrapolated. The margin over it is
real.

### But the margin is DIMENSIONALITY, not learning — and that needs saying

`dist` sees the **scalar** `‖sep‖`; the KMP sees the **3-D separation vector** plus closing
speed. So the `dist` → KMP gap bundles *scalar→vector* with *table→kernel*. Splitting them
with a **3-D k-NN lookup on the separation vector** — still no timing, no covariance, no
reference trajectory:

| 3-D k-NN, approach RMSE | |
|---|---|
| k = 1 | 32.0 mm |
| k = 5 | 27.7 mm |
| k = 20 | 24.0 mm |
| k = 100 | 22.4 mm |
| **k = 500** | **21.7 mm** |
| *KMP `[sep, closing]`, same folds* | *21.1 mm* |

**On approach RMSE, essentially the whole margin over `dist` is the scalar→vector change.**
A crude 3-D neighbour average lands within ~0.6 mm of the KMP.

**Two honest qualifications, in both directions.** k-NN at k = 500 over ~200 k training
samples is a wide smoothing kernel — that is Nadaraya–Watson regression in all but name, so
calling it "no learning" flatters the comparison; the meaningful contrast is *the KMP's
specific machinery* (GMR reference, kernel mean, eq. 26 covariance) against *a generic
non-parametric regressor*, and on this axis the machinery buys little. Conversely, **this
tests approach RMSE only.** The k-NN arm has **no covariance estimate at all**, so the
"degrades and says so" result (§51) has no counterpart in it, and its **arrival behaviour is
unmeasured** — which is where `dist` fails hardest (84.5 % never-arrives) and where a
stateless spatial average has no obvious mechanism to do better.

### What this changes about how results are quoted

* **Keep quoting the margin over `dist`** — the audit vindicates it. But describe it as
  **"what a scalar-keyed lookup cannot do"**, not as **"what learning buys"**.
* **The placement margin is NOT evidence that the KMP's machinery earns its place.** On
  approach RMSE a 3-D k-NN matches it. The claims that remain KMP-specific are **covariance
  honesty**, **arrival**, and **cross-body transfer** — none of which k-NN was tested on.
* **Open, and it should be answered before the live trial:** score the 3-D k-NN arm through
  the **arrival metric and the LOSO covariance test**. If it also matches there, the case for
  the KMP over a simpler regressor is thin and the contribution is the *framing* (commit-
  relative seam, derived commit, zero enrollment) rather than the estimator — which is a
  defensible result, but a different one from the one currently written. Pre-register and
  freeze before running.

---

---

## 70. The covariance gate — the ONE property that stays KMP-specific

`experiments/d2_knn_covariance.py` → `notes/d2/knn_covariance.json`. Replicates §51's gate
exactly — same five LOSO folds, same `N_CONTROL=3` volume-matched holdouts, same seed — and
scores three uncertainty channels through it.

| fold | error ×<br>(KMP) | **eq.26 ×** | error ×<br>(k-NN) | k-NN dist-k × | k-NN var × | support-dist × |
|---|---|---|---|---|---|---|
| D2_01 | 0.98 | 1.2 | 1.12 | 0.92 | 1.20 | 0.86 |
| D2_02 | 0.96 | 1.2 | 0.94 | 1.00 | 1.08 | 1.14 |
| D2_03 | 1.18 | 1.4 | 1.22 | 1.15 | 0.85 | 1.08 |
| D2_04 | 0.86 | **2.6** | 0.93 | 1.75 | 1.12 | **2.05** |
| D2_05 | 1.14 | **5.3** | 1.10 | 2.08 | 1.07 | **3.12** |

**Amplification** — the gate proper, uncertainty rise ÷ error rise. *A rise alone is not the
result; difficulty alone produces that. The claim is that uncertainty rises **faster** than
the error it is meant to warn about.*

| channel | median | range |
|---|---|---|
| **`kmp_eq26`** | **1.29** | **1.18 – 4.65** |
| `knn_distk` | 1.06 | **0.82** – 1.90 |
| `knn_var` | 1.07 | **0.69** – 1.20 |

### The result — and it is the one that goes the KMP's way

**The eq. 26 covariance never drops below 1 on any fold.** It always warns faster than it
fails. **Both k-NN proxies do drop below 1** (0.82 and 0.69), meaning on at least one held-out
body each was *more* confident than its error warranted — which is the failure mode that
matters, because that is the fold where a robot would proceed when it should hesitate.

The signal is also **located correctly**: eq. 26's two large rises (×2.6, ×5.3) land on
**D2_04 and D2_05** — the shortest and tallest subjects — which are exactly the two folds
with genuinely elevated support distance (×2.05, ×3.12). It is tracking real extrapolation,
not fold difficulty. This reproduces §51's finding on the two stature extremes.

`knn_distk` is **not useless** — it rises ×2.08 on D2_05 and orders roughly with support
distance, which is unsurprising since it *is* a distance-to-support measure. It is simply
weaker and not monotone in the way that matters. `knn_var` carries **no usable signal at all**
(0.85–1.20, flat).

### Three caveats, stated so the result is not over-read

1. **The magnitude is nothing like §51's ×8123.** That figure came from a **bearing-block
   holdout on D1** — a severe, deliberately off-support extrapolation. A held-out *body* is a
   mild extrapolation by comparison, which is precisely the **no-identity-cliff** result
   (§51). ×1.2–5.3 is the honest scale for this condition and the two numbers must not be
   quoted as if comparable.
2. **The fold-ordering Spearman is uninformative at n = 5** (+0.10 / −0.30 / −0.40) and is
   reported but not read. Five points cannot rank anything.
3. **This is a fold-level property, not a per-take one.** §69 established that none of these
   channels ranks per-take error (ρ 0.06–0.15). The covariance tells you *"this person is
   unlike my training set"*, **not** *"I am unsure right now"*. Those are different deployment
   affordances and only the first is supported.

### Where this leaves the estimator question — the close

§69 stands: on accuracy, arrival, hold creep and launch timing a k-NN at k = 100 matches or
beats the KMP, and the machinery does not earn its place on those axes. **§70 identifies the
one axis where it does.**

**The defensible position on the estimator is therefore narrow and specific:** choose the KMP
**not** because it predicts better — it does not — but because it is **the only arm tested
whose uncertainty reliably rises faster than its error when queried on an unfamiliar body.**
For a system whose entire premise is *working with people it has never met*, that is the
property worth paying for, and it is a principled reason rather than a post-hoc one.

**What this does not rescue:** the placement and arrival numbers are not evidence for the KMP
over a simpler regressor, and should stop being written as though they were. The contribution
remains the **framing** (§69) — the seam, the derived commit, zero enrollment, the evaluation
apparatus — now with **one estimator-level property** attached to it.

**Consequence for the live trial:** if the covariance is going to justify the KMP, it should
be *used* — surface it at runtime as a slow-down/abstain signal and report how often it fires.
An unused covariance is not a contribution, and a trial that ignores it forfeits the one
KMP-specific advantage this corpus supports.

---

---

## 71. Deployment readiness — the two axes every previous metric was blind to

`experiments/d2_deployment_readiness.py` → `notes/d2/deployment_readiness.json`.
**A readiness check, not a claim about the corpus.** Every metric to date scores *fidelity to
the demonstration*. Neither of these does, and both bear directly on whether the system can be
run with a stranger.

### Command smoothness — and it substantially qualifies §69

RMS jerk of the commanded correction over the approach window, against **the demonstration's
own jerk on the same take** (the operator backdrove a real arm, so the demo is executable by
construction):

| arm | RMS jerk (m/s³) | × demo |
|---|---|---|
| *demonstration* | *29.1* | *1.00* |
| **`kmp [sep,closing]`** | **126.3** | **×4.3** |
| `knn` k=500 | 207.7 | ×7.1 |
| `knn` k=100 | 428.3 | ×14.7 |
| `knn` k=20 | 801.5 | ×27.5 |

**The KMP produces a command 3–6× smoother than any k-NN arm, and the k-NN's advantage on
fidelity metrics is inverted here.** §69's k=100 — the configuration that matched or beat the
KMP on pos@contact, arrival, creep and launch — is **14.7× rougher than the demonstration**.
A neighbour average has no smoothness prior; the kernel does, and this is what it buys.

**This matters because the seam is justified by fluidity, not accuracy (§32.)** A jittery
command on a compliant arm reads as judder regardless of where it ends up, and **RMSE is blind
to it** — the same blindness that hid hold-phase creep (§57).

**But the KMP is flagged too, and that should not be soft-pedalled: ×4.3 the demonstration's
jerk is not obviously executable.** Three things are unknown offline and all are cheap to
settle against the real arm: whether command interpolation to the control rate absorbs it,
whether the compliant arm's own low-pass makes it moot, and whether the §57 input gate (which
was scored on creep, never on jerk) already reduces it. **This is the one open item that
should be checked on hardware early rather than late.**

### The covariance has a usable operating point

§70 recommended surfacing the covariance at runtime; a signal without a threshold and a
false-alarm rate is a slogan. Scored as detection, with off-support defined by **distance to
training support** rather than by outcome, so the test is not circular:

| | |
|---|---|
| in-support median trace | 0.059 |
| off-support median trace | 1.543 (**×26**) |
| **detection rate at a 10 % false-alarm threshold** | **79.7 %** |
| lift | **×8.0** |

**This is actionable.** A threshold set for one false alarm in ten catches ~80 % of
off-support queries. That is a deployable abstain/slow-down signal, not merely a diagnostic —
and it is the concrete form of the §70 claim.

### What §71 changes about the estimator question

§69 concluded the KMP's machinery does not earn its place; §70 found one axis where it does.
**§71 adds a second, and it is the more practical of the two.** The corrected position:

| axis | winner |
|---|---|
| approach RMSE, `frac_err` | tie (KMP +0.7 mm) |
| pos@contact, arrival, creep, launch timing | **k-NN** |
| **command smoothness** | **KMP, by 3–6×** |
| **uncertainty honesty + usable operating point** | **KMP** |

**The two axes the KMP wins are the two that are about behaviour rather than fidelity** —
whether the motion is executable, and whether the system knows when it is out of its depth.
For an interaction whose acceptance bar has always been *"good enough that the human's own
loop closes the residual"*, those are the axes that decide whether it works with a stranger.

**The honest form of the estimator claim is therefore:** a simpler regressor reproduces the
demonstrations at least as accurately, but the KMP produces a **markedly smoother command**
and is the **only arm with a calibrated notion of its own competence**. Neither property is
visible in any accuracy metric, and both were found only because they were looked for.

---

# Phase 15 — consolidation (2026-08-14)

---

---

## 72. CONSOLIDATED RESULT — supersedes §55. The section to quote from.

*Replaces §55, which is retained with a supersession banner. Every number is
leave-one-**subject**-out (an unseen person) unless stated. Nothing here is an absolute
pass/fail — positional task tolerance is still unmeasured, so every figure is a **margin over a
baseline**.*

### What the system does

A robot derives an offer pose from a stranger's **live body geometry**, traverses to it, holds,
and then produces a small closing correction to meet their fist. **No enrollment, no per-person
tuning.** The body reaches the model through exactly one channel: the observed fist trajectory
in the commit frame.

### Placement — the primary quantitative result

> **SUPERSEDED AS THE HEADLINE by §80–§81 — contact is now scored against the PROP FACE.**
> The physical criterion, under the **independent `k`-press latch reference** (primary):
> **the KMP lands on the prop face on 91.7 % of takes with an unseen person, against the
> demonstration's own 93.4 %**, `knn` 92.1 % and **`dist` 72.8 %** — which misses the prop on
> **more than one bump in four, on every fold**. The demo-derived reference gives 92.8 / 93.4 /
> 91.7 / 66.2 %: the two differ by 5–14 mm in-face and agree on every conclusion.
> **Every miss is vertical** — the face is
> ±43 mm laterally but only ±25 mm vertically. Robust to the reference: the independent `k`-press
> latch and the demo-derived offset differ by 5–14 mm in-face and give the **same 93.4 %** for the
> demonstration (§81). **`pos@contact` needs no offset correction** — it is EE-vs-EE, so the
> fixture cancels exactly (§82).
>
> **AMENDED by §79 — `pos@contact` is CONFLATED and demoted.** It is the full 3-D error at the
> *demonstration's* contact frame, so it charges **temporal lag as spatial error**. The headline
> pair is now **perpendicular alignment 15.5 mm** (the demonstration's own is 14.9 mm) and
> **along-axis shortfall 4.1 mm**; 49 % of takes are *aligned but short*, and genuine
> misalignment is **10.7 %** vs the demonstration's **10.0 %**. The table below is retained for
> continuity and for D1 comparability, **not as the headline**.

| | pos@contact | approach RMSE | frac_err |
|---|---|---|---|
| **KMP `[sep, closing]`, unseen person** | **25.6 mm** | 20.6 mm | 0.325 |
| KMP, same person | 23.2 mm | 18.0 mm | 0.288 |
| `dist` (1-D lookup) | 34.2 mm | 28.3 mm | 0.45 |
| `hold` (stay at commit) | 100.9 mm | 59.5 mm | 1.000 |
| *demonstrated EE travel* | *95–117 mm* | | |
| *metric noise floor* | *11.6–17.5 mm* | | |

~¾ of the correction reproduced. At ~1.5× the measurement noise floor, **this is not a number
modelling can drive much lower.**

### The four results that carry the contribution

0. **`dist` is a different class, not a nearby margin (§79).** Under the decomposed metric it is
   **misaligned on 52.4 % of takes against the KMP's 10.7 %**, on **every fold** — a capability
   gap. Under the conflated `pos@contact` this looked like 34.2 vs 25.6 mm, a 1.3× margin. **This
   is the strongest evidence in the record that a learned reactive map earns its place.**
1. **No identity cliff (§51).** Holding out an entire body costs **−2.9 to +3.8 mm** against a
   volume-matched control; unseen-vs-known is ~2 mm. New-user-ness dissolves into a task
   parameter — the architecture's central claim, tested across five bodies.
2. **The derived commit works (§46).** Standoff dependence falls from D1's 141.5 mm per 231 mm
   to **36.9 mm** (3.8×), with **lateral cancellation essentially perfect (0.2 mm)**.
3. **Calibrated competence (§70, §71).** The eq. 26 covariance **always rises faster than the
   error** on an unfamiliar body (amplification 1.18–4.65, never below 1), where both k-NN
   proxies drop below 1. As a runtime detector it gives **79.7 % detection at a 10 % false-alarm
   threshold** (×26 median separation, lift ×8).
4. ~~**Command smoothness (§71).** The KMP's commanded correction is **3–6× smoother** than any
   k-NN arm (×4.3 the demonstration's RMS jerk vs ×7.1–27.5).~~ ⚑ **WITHDRAWN BY §91 — DO NOT
   QUOTE.** That figure was measured on a `k` grid that **stopped at 500**, while the *accuracy*
   comparison in the same table already used `k` up to 2000. At **k = 2000 the k-NN is ×3.64
   against the KMP's ×4.08 — smoother than the KMP** — at an accuracy cost of +0.08 mm, inside
   the 0.5 mm noise floor. The KMP is **not strictly dominated but not separated**: it sits *on*
   a frontier the k-NN traces out by itself. The seam is still justified by **fluidity, not
   accuracy** (§32); what is withdrawn is the claim that the *estimator* is what delivers it.

### Contact is genuinely mutual (§52)

The robot absorbs **29 %** of an imposed displacement (human 71 %, CI [0.21, 0.41]), tightly
across five bodies. The split is **not constant** — it rises +0.128 per 100 mm of |δ|. The
**vertical** split is confounded with commit-height placement and is not interpretable; the
lateral one is.

### The estimator question, stated honestly (§68–§71)

**A k-NN regressor at k = 100 matches or beats the KMP on accuracy, arrival, hold creep and
launch timing.** The `dist` baseline is near-optimal for its class (within 0.6 % of the
irreducible 1-D bound, §68), so the margin over it is real — but it measures *what a
scalar-keyed lookup cannot do*, **not what learning buys**.

> **AMENDED by §75, then ⚑ LARGELY WITHDRAWN BY §91.** §75 corrected the paragraph below for
> scoring the **ungated** KMP — but it left the **k-NN ungated**, so it compared a gated arm
> against an ungated one. Scored through the **same** gate: **creep is 0.00 mm for the KMP, the
> k-NN *and* `dist`** — it is a property of the gate, not of any estimator, and is
> **non-discriminating in the deployment configuration**. Launch timing does not rescue it
> either: gated, the k-NN is at **−25.0 ms against the KMP's −33.3** (|launch| 66.7 vs 83.3),
> i.e. a tie the KMP does not win. **Quote neither the creep win nor the launch tie.** What
> survives from §75 is its *rule* — score the configuration you intend to deploy — which §91
> simply applies to both arms. **The framing-first argument is unchanged, and §90 has now
> measured it.** See also §76 for the value
> ordering, and §74 — profile shaping is reproduced by *nothing*, and for a bump that is
> largely correct, since velocity into contact is the point.

**The KMP's defensible advantages are smoothness and calibrated uncertainty.** ⚑ **AMENDED BY
§91: smoothness is NOT separated from a k-NN at k = 2000, so the estimator case rests on
CALIBRATED UNCERTAINTY ALONE.** The sentence below stands with "smoother" struck: Both are
invisible in every accuracy metric and both were found only because they were looked for. The
honest claim: *a simpler regressor reproduces the demonstrations at least as accurately, but the
KMP produces a markedly smoother command and is the only arm with a calibrated notion of its own
competence.* Note also that `hold` (103.5 mm) and `dist` (37.5 mm) remain far behind every
learned arm — **the reactive-map concept is vindicated even where the KMP specifically is not.**

### Negative and null results — all of them

| result | status |
|---|---|
| **Orientation channel** (§61) | **Negative.** 2.7–4.2° demonstrated; a no-input time profile lands within 0.15° of the learned map. |
| **Hold/go** (§63) | **Fails its pre-registered bar** (0.592 vs ≤0.5, null 1.060). The *genuine* sustained hesitations show none at all. |
| **Timing at deployment rate** (§62) | **Collapses** at a simulated 26 Hz (+13.7 → −0.9 points). Scoped by the §67 Vicon decision. |
| **Per-take uncertainty** (§69) | **Not usable.** ρ 0.06–0.15 for every channel. The covariance is a *fold-level* signal only. |
| **`n_ref`** (§58) | No action; the hypothesis does not replicate. |
| **Reach regression** (§65) | **Blocked** — calibration export lacks the six-step boundaries. |

### What this work supports, and what it does not

**Supports:** that a robot can produce a physically plausible, mutually-converging contact
interaction with people it has never met, without enrollment; that transfer across bodies is
essentially free; that the system can tell when it is out of its depth ~80 % of the time.

**Does not support:** that 25.6 mm is *good enough* — nobody has measured what residual a person
absorbs before a bump feels wrong; that the timing contribution generalises beyond Vicon rate;
that hold/go works; that the KMP predicts better than simpler methods; robustness to **where the
human starts** (still a tube); bearing effects **separable** from displacement (confounded by
design); **facing/yaw cancellation** (no instrument on either corpus).

### The realistic characterisation

**A method for producing physically plausible contact interactions with unseen people, with
calibrated competence awareness** — not a state-of-the-art trajectory predictor. That is a
smaller claim than "the learned KMP beats non-learned alternatives", and it is the one the data
carries. It is also the claim that matches the goal: **two parties converge and the human closes
the residual through their own loop, so being 1 mm closer to what an operator did in July is
worth little, while being smooth and knowing when you are out of your depth is worth a lot.**

### The one thing blocking a verdict

**Positional task tolerance.** Every number above is a margin. ~1 day, no robot, ≥8
participants, protocol written (`notes/POSITIONAL_TOLERANCE_PROTOCOL.md`). Until it runs,
"25.6 mm" has no absolute reading.

---

---

## 74. Profile shaping: NOT reproduced — and for a fist bump that is largely correct

`experiments/d2_profile_shaping.py` → `notes/d2/profile_shaping.json`. Every prior metric is
position-based; the three touching time are launch timing, `shape_r` (~0.94–0.97 for
*everything*, so it discriminates nothing) and jerk (roughness, not correctness). **Whether the
predicted EE accelerates and decelerates in the right places had never been checked.**

| arm | speed_r raw | speed_r smoothed | peak ratio | decel ratio | nRMSE |
|---|---|---|---|---|---|
| `knn k=100` | 0.189 | **0.280** | 2.42 | 0.48 | 0.589 |
| `dist` | 0.111 | 0.108 | 1.12 | 0.15 | 0.487 |
| **`ramp`** (zero profile, oracle-leaked) | 0.098 | **0.002** | 0.83 | 1.00 | **0.193** |
| **`kmp [sep,closing]`** | **−0.047** | **−0.045** | 1.45 | 0.42 | 0.405 |
| `fist_mirror` (oracle-scaled) | −0.231 | −0.260 | 1.00 | 0.27 | 0.407 |

*Demonstration terminal decel ratio (v_contact / v_peak): **0.724***

**No arm reproduces the demonstrated speed profile.** Every correlation is near zero with wide
spread (p10 −0.17 to −0.95), the KMP is the worst of the learned arms at ≈ 0, and a
**constant-speed ramp has the best normalised RMSE** (0.193 vs the KMP's 0.405).

### The reading — and the first draft of it was wrong

The demonstration's terminal decel ratio of **0.724** means the EE arrives at ~72 % of peak
speed: it does **not** decelerate into the meet. This was initially written up as a *capture
limitation* — kinesthetic demonstration terminating at contact, so no shaped deceleration to
learn. **That framing is wrong and Eric corrected it.**

> **A fist bump requires velocity into contact — the impact is the point.** A
> decelerate-into-contact profile is a *handover* profile, not a bump. The demonstration is
> **task-correct**, not deficient.

So the honest statement is not *"the corpus cannot show profile shaping"* but **"this task does
not call for much profile shaping, and none of the models produce any."** The near-featureless
target is exactly why a constant ramp fits it best.

### What survives, and the distinction that matters

Two temporal properties had been treated as one. They separate cleanly:

* **Onset timing IS reproduced** — launch error **−33 ms** in the deployment configuration
  (|err| 83 ms) against a ~25 ms cross-stream ceiling. The model gets *when to begin* right.
* **Within-approach shaping is NOT** — r ≈ 0 for every arm.

**The model decides when to start moving; it does not shape the motion after starting.** For a
bump that is a much smaller deficiency than it would be for a handover.

**Two method notes.** Smoothing barely moves the KMP (−0.047 → −0.045) but helps the k-NN
(0.189 → 0.280) — the k-NN's profile is *noisy*, the KMP's is simply *uncorrelated*; different
failures, which is what the raw/smoothed split was built to separate. And **the first run
reported `ramp` with the highest correlation of every arm** (0.354/0.539) — impossible for a
constant profile. It came from a single `np.gradient` artifact at the launch step, twice: once
from the boundary, and again after the trim because the ramp was rebuilt *inside* the trimmed
window so its discontinuity moved with it. Fixed by constructing the ramp at the true launch and
analysing strictly inside it. **The recurring pattern again — a number that looks like a result
until its null is drawn from the right place.**

---

---

## 75. CORRECTION to §69 — the k-NN was compared against the UNGATED KMP

**§69 and §71 scored `kmp [sep,closing]` without the §57 closing-speed gate. The deployment
configuration includes it.** The comparison was therefore against a configuration the project
does not intend to deploy. Corrected from `notes/d2/deadband.json`, same LOSO structure and
directly comparable (`none:0.0` reproduces §69's 21.1 mm exactly):

| | §69 as written (ungated) | **`gate:0.1` — deployment** | `knn k=100` |
|---|---|---|---|
| **hold creep** | 5.95 mm | **0.00 mm** | 1.92 mm |
| **launch error** | −67 ms | **−33 ms** | −33 ms |
| launch \|err\| | 108 ms | 83 ms | **67 ms** |
| approach RMSE | 21.1 mm | **21.0 mm** | 21.8 mm |
| late launches | 29.0 % | 34.1 % | 34.1 % |

**Two of the four columns §69 credited to the k-NN flip or tie.** Hold creep goes from a k-NN
win to a **decisive KMP win (0.00 vs 1.92 mm)**; launch error ties exactly. The k-NN retains a
slightly better launch |error| (67 vs 83 ms), pos@contact (24.9 vs 26.0 mm) and never-arrives
(43.8 vs 50.4 %) — **and that last one is a knife-edge threshold on a contact plane whose own
location is uncertain by 11.6–17.5 mm**, so a 6.6-point difference there should not be read as a
capability gap.

### The corrected estimator position

| axis | winner |
|---|---|
| approach RMSE, `frac_err` | **KMP** (21.0 vs 21.8 mm) |
| pos@contact | k-NN, by 1.1 mm |
| never-arrives | k-NN, by 6.6 pts — **inside the metric's own noise** |
| launch timing | tie (−33 ms both) |
| **hold creep** | **KMP** (0.00 vs 1.92 mm) |
| **command smoothness** | **KMP**, 3–6× |
| **calibrated uncertainty** | **KMP** — only arm whose amplification never drops below 1 |
| profile shaping | **neither** — r ≈ 0 for both (§74) |

**§69's headline — "the KMP's machinery does not earn its place" — was too strong and is
withdrawn in that form.** The accurate statement: **a k-NN regressor is competitive on accuracy
and arrival, and the KMP wins on creep, smoothness and calibrated uncertainty once it is scored
in the configuration it will actually be deployed in.** The framing contribution (§72) is
unchanged; the estimator is better supported than §69 concluded.

*Method note, and it is the third time this shape has appeared in two days: **score the
configuration you intend to deploy.** §69 compared a research configuration against a competitor
and drew a conclusion about the product.*

---

---

## 79. `pos@contact` IS CONFLATED — decomposed into alignment and shortfall ⚠ metric change

`experiments/d2_contact_alignment.py` → `notes/d2/contact_alignment.json`.
**Raised by Eric**, and the diagnosis was correct.

### The defect

`pos@contact` is `endpoint_mm` = **‖pred[:, −1] − true[:, −1]‖** — the full 3-D Euclidean error
at the **last frame of the segment**, i.e. at the *demonstration's* contact instant. It
**conflates two errors that mean opposite things**:

* a model that lags is charged its **along-axis shortfall as if it were spatial misalignment**,
  when in reality the human is still closing and would absorb it;
* a laterally-offset model and a merely-early-or-late one receive the same number.

**So the 25.6 mm headline has timing error baked into it**, and cannot distinguish *"in the right
place, slightly behind"* from *"going to miss the fist"*. The first the human closes; the second
they cannot.

### The decomposition

Axis = **robot base +Y** (the interpersonal axis); referent = **the observed fist**, because the
robot is meeting the person, not reproducing the operator. The expected relationship at contact
is **not zero offset** — the prop tool point sits ~47–54 mm from the hand marker and that offset
is *mostly perpendicular* to the closing direction — so error is deviation from the expected
fixture geometry:

```
e(t)     = (p_fist − p_EE) − R_ee · r_bar
along(t) = e · u          ← exactly the existing gap g(t)
perp(t)  = ‖e − (e·u)u‖   ← the lateral/vertical miss
```

Evaluated at the **plane crossing** if reached, else at the **minimum-gap instant** — both cases
scored, because failing to reach is information and the alignment error matters in both. The
alignment bar is **the demonstration's own perpendicular p90**, which is the only non-arbitrary
bar available (§77 rule: the null must come from the right place).

**Axis sensitivity: base +Y vs the per-take robot→fist bearing differ by a median 4.4° (p90
13.9°), and both axes give near-identical results.** The axis choice is not load-bearing here.

### Results, LOSO, 290 takes (base +Y; bar = 26.1 mm)

| arm | perp median | shortfall | reach % | **CONTACT %** | **temporal %** | **spatial %** |
|---|---|---|---|---|---|---|
| **demonstration** | 14.9 mm | 0.0 | 75.2 | 67.6 | 22.4 | **10.0** |
| **kmp (gated)** | **15.5 mm** | **4.1 mm** | 41.7 | 40.3 | **49.0** | **10.7** |
| `knn k=100` | 13.4 mm | 1.0 mm | 47.2 | 43.4 | 42.8 | 13.8 |
| `dist` | 27.1 mm | 17.2 mm | 15.2 | 7.9 | 39.7 | **52.4** |
| `hold` | 62.4 mm | 72.2 mm | 0.0 | 0.0 | 1.4 | 98.6 |

**The KMP's perpendicular alignment to the fist is 15.5 mm — indistinguishable from the
demonstration's own 14.9 mm.** The model aligns with the person about as well as the operator
did, and **49 % of takes are *aligned but short* by a median 4.1 mm** — recoverable by a human who
is still closing. Genuine misalignment is **10.7 %** against the demonstration's **10.0 %**.
Aligned overall: **KMP 89.3 %, demonstration 90.0 %.**

**Two caveats on reading the table.** The demonstration's 10.0 % spatial is **definitional** — the
bar is its own p90, so ~10 % exceed it by construction; read every spatial% against that floor,
not against zero. And the demonstration reaches the plane only **75.2 %** of the time, which is
the **metric's ceiling**, not a property of the bumps: it uses a pooled `r_bar` while the
per-subject contact offset disperses 11.6–17.5 mm.

### `dist` separates properly for the first time

Under `pos@contact`, `dist` was 34.2 vs 25.6 mm — a 1.3× margin that reads like tuning. Under the
decomposition it is **misaligned on 52.4 % of takes against the KMP's 10.7 %**, and it holds on
**every fold** (39.7 / 51.7 / 67.2 / 43.1 / 60.3 %). That is a **capability gap, not a margin**,
and it is the strongest evidence in the record that a learned reactive map earns its place. It
was invisible while the metric conflated the two error types.

### It does NOT separate the KMP from the k-NN

Paired, same takes (the valid use, §51):

| | |
|---|---|
| both aligned | 241 |
| neither | 22 |
| KMP aligned, k-NN not | **18** |
| k-NN aligned, KMP not | **9** |
| **McNemar exact p** | **0.122** (discordant n = 27) |
| folds where KMP better | 4 / 5 |

**263 of 290 takes agree.** The lean is toward the KMP and is consistent across folds, but
**p = 0.122 is not a result** and per-fold rates overlap heavily. **The two estimators remain
indistinguishable on every fidelity axis** — consistent with §69/§75, and it further concentrates
the KMP's case on **smoothness and calibrated uncertainty** (§70, §71).

**Fold note:** D2_05 is the worst fold for *every* arm including the demonstration (17.2 %). It is
the subject on the **different commit rule** (D2-6), so that fold is harder for everyone — not the
model failing there. Condition on it; do not pool it blindly.

### Consequence for how results are reported

**`pos@contact` is DEMOTED.** It stays in the tables for continuity with §55/§72 and for
comparability with D1, but it is **flagged as conflated** and must not be the headline. The
headline pair is:

> **perpendicular alignment 15.5 mm (demonstration 14.9 mm) and along-axis shortfall 4.1 mm.**

That pair also maps directly onto the §76 value ordering: **spatial adaptation is measured by
alignment; onset timing is measured by shortfall.** The conflated metric measured neither
cleanly.

**Method rule earned, and it is the §77 pattern in a new place:** *a Euclidean error at a fixed
time index silently charges temporal error as spatial error.* Whenever two agents converge along
a known axis, decompose before quoting.

# Phase 19 — the contact metric, made physical (2026-08-17)

---

---

## 80. CONTACT SCORED AGAINST THE PROP FACE — the alignment bar is now physical ⚑ metric change

`experiments/d2_prop_face.py` → `notes/d2/prop_face.json`.
**Physical context supplied by Eric (2026-08-17); it is what makes this possible.**

### What was missing, and it was missing from every alignment number in the project

Every alignment figure so far compared two **tracked points**: `/t_ee`, a single point on a 3-D
prop, and `Observed_Hand`, a single marker that sits **above** the subject's hand. Neither point
is where contact happens. So a point-to-point distance — `pos@contact`, and §79's perpendicular
error too — cannot answer the question that actually matters: **did the prop face and the fist
meet, or did the robot miss?** §79 caught the *temporal/spatial* conflation and was right to; it
could not fix the referent, so it had to score alignment against **the demonstration's own p90**.
That is a statistical bar, and it fails ~10 % of successful demonstrations by construction.

Two pieces of physical information remove the guesswork:

1. **The prop face.** From the tracked tool point, in the prop frame, the front face extends
   **+28 / −58 mm in prop y** and **−50 mm in prop x** — a **50 × 86 mm rectangle** with the
   tracked point on its **upper edge**, offset laterally.
2. **A normal offset between the two tracked points**, taken from configurations where the prop
   and fist are known to be correctly related, rather than assumed zero.

### The axis check corroborates the spec rather than assuming it

Across all 290 takes, at contact, the prop frame sits (mean, 3.4–3.9° from ideal):

```
prop +x -> base +X   gravity UP        <- the face's 50 mm extent
prop +y -> base -Z   LATERAL           <- the face's 86 mm extent
prop +z -> base +Y   toward the user   <- the FACE NORMAL
```

**The face is exactly perpendicular to the closing direction**, which is what a bump target should
be — and it means the along/across split now comes from the **prop's own attitude per take**.
That **retires §79's axis sensitivity arm**: the face normal is a property of the fixture, not a
choice between base +Y and the robot→fist bearing.

### The reference offset, and the external anchor that breaks the circularity

The marker→contact-patch offset is unobservable, so it is calibrated by asserting that a
reference configuration places the patch at the face centre. The reference is drawn
**leave-one-subject-out** — the mean contact offset of the four *training* subjects — so **a
held-out subject never calibrates its own bar.**

It has an independent anchor. **`D2_01_Calibration` contains three deliberate contact-reference
presses** (the operator holding the prop against the subject's fist to latch the contact
attitude): 5.5–12.1 s each, EE moving, fist held. Their offset is **[49.9, −32.9, −2.1] mm**
against D2_01's demo-derived **[47.1, −36.8, −4.9] mm** — **agreement 5.6 mm**. That is the
end-to-end check D2-3 demands: an independently computed quantity, not a count or a label.

Two things the offsets themselves settle. The vertical term is **47–55 mm across five subjects**
— tight, and exactly the "marker sits above the hand" constant. The **face-normal term is ~0**
(−8 to +11 mm): at contact the fist and the prop face really are coplanar. **The 52 mm "contact
separation" that has been carried as a mysterious fixture constant since D1 is almost entirely
marker-above-hand plus a lateral term, and almost nothing along the closing axis.**

> ### ⚑ THE PER-SUBJECT ALIGNMENT PRESS EXISTS AND IS **NOT IN THE EXPORT** (corrected 2026-08-17)
>
> **Raised by Eric: each demo bag has an initial `k`-press section in which the OA and CA are held
> in a contact-appropriate aligned pose, recorded specifically to supply this offset per person.
> It was NOT used here — for any subject — because the export does not contain it.** What was used
> instead: the **live demo contacts** for all five subjects, with D2_01's calibration-bag presses
> as the only external anchor. Established, not assumed:
>
> * The demo exports retain **take windows plus sync-tap windows, and nothing else**. The
>   `segment_idx == -1` region present in D2_02–05 (9–29 s) is **100 % `is_sync_tap_window`** —
>   clock alignment, not the press. D2_01 has no such region because it recorded no sync taps.
> * The press fires a `/commit_event` with **no `/cell_label` in front of it** — it is precisely
>   the **one unpaired event per bag** that D2-1's pairing rule discards. Every bag: 58 segments,
>   `n_unpaired_commit_events` = 1. **The filter that makes take recovery correct is the filter
>   that drops the press.**
> * `contact_ref` proves the presses happened — **3 latch reps per subject, `window_s` 3.0,
>   ~284 samples each** — but the export saved **only the latched quaternion**. There are **no
>   positions and no timestamp**, so the window cannot even be located in the streams that do
>   cover it.
> * The three genuine held presses used as the anchor (5.5–12.1 s at 58–62 mm, `r` sd 4–12 mm)
>   are in **`D2_01_Calibration`**, found by searching that bag geometrically.
>   **⚠ CORRECTED BY §81: those three holds are NOT the latches.** The contact-latch export shows
>   `D2_01_Calibration` rep1–3 with the fist **1105–1118 mm** from the prop — flagged
>   `usable_for_offset: false`, orientation-only. The close holds were some other deliberate
>   placement in the same bag. They happened to agree with the demo contacts to 5.6 mm, which is
>   why the anchor was not misleading — but **it was not the instrument it was labelled as.**
>
> **Consequence.** The reference offset rests on the live demos for 4 of 5 subjects, which is the
> circularity this metric was meant to break — broken only for D2_01, where the independent press
> agrees to **5.6 mm**. **`on-face %` is the least exposed number to this** (it uses only the two
> in-face coordinates, and the LOSO reference means no subject calibrates its own bar), but the
> honest statement is that **the corpus already contains the right measurement and this workspace
> cannot reach it.**
>
> **The fix is capture-side and cheap, and it is a RE-EXPORT, not a re-record — same shape as
> §65:** retain the unpaired-commit / `contact_ref` latch windows (positions **and** timestamps,
> both streams), or ship the latch `t` so the existing windows can be cut here. Until then this
> stays a one-subject anchor. **Do not record new presses for subjects 6–10 before fixing the
> export — five sessions' worth already exist and are being thrown away at the window filter.**

### The criterion

With `r(t) = R_ee(t)ᵀ (p_fist(t) − p_EE(t))` the marker in prop coordinates and `m` the
calibrated marker→patch offset:

```
gap(t)  = (r − m)_z          along the face normal; 0 = touching
landing = (r − m)_{x,y}      at the gap crossing, else at minimum gap
CONTACT <=> landing inside the 50 × 86 mm rectangle
```

**The tolerance is the prop's actual dimensions, and it is asymmetric: ±25 mm vertical against
±43 mm lateral.** No previous metric in this project could express that, because a scalar
perpendicular error discards the direction of the miss.

### Results — LOSO, 290 takes, fist dilation 0 mm (primary)

| arm | **on-face %** | miss % | miss vert % | miss lat % | \|vert\| med | \|lat\| med | reach % |
|---|---|---|---|---|---|---|---|
| **demonstration** | **93.4** | 6.6 | 6.6 | **0.0** | 8.0 mm | 10.1 mm | 65.5 |
| **kmp (gated)** | **92.8** | 7.2 | 6.9 | **0.3** | 10.3 mm | 6.7 mm | 36.9 |
| `knn k=100` | 91.7 | 8.3 | 8.3 | 0.0 | 9.1 mm | 6.2 mm | 39.3 |
| `dist` | **66.2** | **33.8** | 32.1 | 5.2 | 19.2 mm | 13.9 mm | 12.4 |
| `hold` | 4.5 | 95.5 | 95.5 | 26.2 | 50.9 mm | 32.9 mm | 0.0 |

Dilating the rectangle for the fist's own extent (a fist is not a point): at **15 mm**, demo
99.7 / KMP 98.6 / `dist` 88.3; at **30 mm**, demo 100 / KMP 99.3 / `dist` 95.9.

### Four findings

1. **The KMP lands on the prop face on 92.8 % of takes; the demonstration itself manages
   93.4 %.** *(These are the **demo-derived** reference. Under §81's independent latch reference —
   now the primary — it is KMP **91.7 %** against the demonstration's **93.4 %**. The two agree on
   every conclusion; that agreement is the point of §81.)* That is a **physical** statement about whether a bump would have happened, and it
   replaces §79's "perpendicular alignment 15.5 mm vs 14.9 mm" — same conclusion, but now in
   units anyone can act on. Per fold the KMP beats the demonstration on 2 of 5.
2. **`dist` misses the face on 1 take in 3** (33.8 %), on **every fold** (15.5 / 27.6 / 50.0 /
   27.6 / 48.3 %). §79 reported 52.4 % against a statistical bar and called it a capability gap;
   the physical criterion agrees and states it plainly: **a scalar-keyed lookup misses the prop
   on a third of bumps.** This remains the strongest evidence that a learned reactive map earns
   its place.
3. ⚑ **EVERY miss is vertical — the lateral axis is essentially never the problem.** Lateral
   misses are 0.0 % for the demonstration and the k-NN, **0.3 %** for the KMP. The face is
   ±43 mm laterally against ±25 mm vertically, while the errors are 6–10 mm in both. **The prop's
   50 mm vertical extent is the binding constraint on this task**, and that is the same axis the
   α finding lives on (D2-6: preferred bump height uncorrelated with stature, commit-height
   residual a mandatory covariate). Two consequences: **vertical commit placement is worth more
   than any further lateral accuracy**, and a taller prop face buys more than a better estimator.
4. **It still does NOT separate the KMP from a k-NN.** Paired on the same takes: 258 both on
   face, 13 neither, **11 KMP-only, 8 k-NN-only** — discordant *n* = 19 and balanced. Consistent
   with §79 (p = 0.122), §69 and §75. **The KMP's case remains smoothness and calibrated
   uncertainty**, exactly as §72 and §76 have it.

### Caveats, stated rather than discovered

* ⚑ **`on-face %` is robust to the reference; `reach %` measures FIXTURE DONNING, not the model.**
  The landing test uses only the two in-face coordinates, so an error in the reference's *normal*
  component cannot move it. The gap crossing uses that component directly — and the demonstration's
  per-fold reach rate is a **deterministic function of the sign of that subject's own donning
  residual**, not of anything the bump did:

  | | D2_01 | D2_02 | D2_03 | D2_04 | D2_05 |
  |---|---|---|---|---|---|
  | own face-normal offset | −4.9 | **+10.8** | −6.3 | −8.0 | **+9.2** mm |
  | residual vs its LOSO reference | −6.3 | **+13.3** | −8.0 | −10.2 | **+11.3** mm |
  | demonstration `reach %` | 91.4 | **12.1** | 94.8 | 98.3 | **31.0** |

  The two subjects whose fixture sat ~10 mm proud of the others "never arrive" on their own
  successful bumps. **`reach %` is therefore uninterpretable across subjects under a pooled or
  LOSO reference — quote `on-face %`.** It also puts a number on open item 25: the hand
  fixture's face-normal offset spans **~19 mm across five donnings**, which is the error bar the
  overdue re-don repeat was supposed to supply. That dispersion is a *donning* property; it does
  not touch `on-face %`, and it is a further reason to record a contact-reference press per
  subject.
* **The demonstration's 6.6 % is the metric's floor**, as §79's 10.0 % was. That it drops to
  0.3 % under a 15 mm dilation says the residue is fist extent, not misplacement.
* **Not interchangeable with §79's millimetres.** Different reference (LOSO vs pooled) and
  different axis (prop normal vs base +Y). §79's decomposition stands; **this replaces its bar.**
* **The vertical/lateral assignment was read off the spec, not measured.** Scored both ways:
  swapped, demo 4.8 / KMP 4.1 / `dist` 27.9 %. **Same ordering, same magnitude class — not
  load-bearing** (though finding 3 would invert, so confirm the assignment before quoting it).

### Consequence for how results are reported

**The headline placement result is now:** *the KMP puts the prop on the fist on **92.8 %** of
bumps with an unseen person, against the demonstration's own **93.4 %**, while a non-learned
distance lookup manages **66.2 %**.* `pos@contact` stays demoted (§79); §79's alignment/shortfall
pair stays as the millimetre-level decomposition; **this is the pass/fail layer above both.**

**Method rule earned, and it is §77's pattern once more — the null/scope/configuration was drawn
from the wrong place, never the formula:** *when a metric compares two tracked points, check
first whether either point is where the physics happens.* Both were proxies here, and the fix
was two numbers off a drawing plus one recording in which the fixture was deliberately placed.
It also **retires an arbitrary bar**: the tolerance was a statistic until the prop's dimensions
were available, and a physical bar was reachable the whole time.

**This does not close the positional-tolerance study.** That measures what a *person* accepts;
this measures whether the *prop* would have touched them. They are different questions, and
`on-face %` is a necessary condition for the bump, not evidence that it felt right.

# Phase 20 — the contact latches, exported (2026-08-17)

---

---

## 81. THE `k`-PRESS LATCHES ARRIVE — the reference is now an independent measurement, and the result holds

`data/D2_contact_alignment_20260817/` (`d2_contact_ref_poses_v1`, **55 latches, 46 usable,
all five subjects**) → re-run of `experiments/d2_prop_face.py` → `notes/d2/prop_face.json`.
**Eric exported the full EE pose for every `k`-press**, which is exactly what §80 said was
missing and could not be reached from the corpus export.

### First, a correction to §80

§80's external anchor was three held close approaches found geometrically in
`D2_01_Calibration`. **They are not the latches.** The export shows that bag's rep1–3 with the
fist **1105–1118 mm** from the prop — `usable_for_offset: false`, orientation-only, exactly as
the node always claimed. The holds were some other deliberate placement in the same recording.
They agreed with the demo contacts to 5.6 mm, so the anchor was not *wrong*; it was **not the
instrument it was labelled as**, and §80 is amended accordingly.

### The reference, measured rather than inferred

Admission is the export's own `usable_for_offset` **plus** `corpus_role == scoring_demos`
(a subject's latches are not all from its released bag) **plus** a declared stillness bar of
**20 mm** max body position sd — declared here because the export deliberately leaves stillness
a judgement rather than a hidden threshold. That yields 3 latches per subject, except D2_05
where 3 of 4 are dropped for motion (body sd 114–140 mm) leaving **n = 1**.

**Sign trap, recorded because it is the D2-3 pattern:** the export stores
`d_ee = (EE contact face) − (body origin)`; the scorer works in `r = fist − EE`. They are
negatives, and inverting it displaces the reference by twice the offset while leaving every
count and label intact.

| subject | latch `r` [up, lat, norm] mm | demo-derived `r` | in-face Δ |
|---|---|---|---|
| D2_01 | [51.0, −42.7, −4.5] | [47.1, −36.8, −4.9] | 7.1 mm |
| D2_02 | [68.5, −31.7, +0.1] | [54.5, −29.9, +10.8] | 14.0 mm |
| D2_03 | [55.4, −16.3, −4.7] | [52.8, −20.6, −6.3] | 5.0 mm |
| D2_04 | [59.0, −31.2, −3.6] | [50.7, −41.4, −8.0] | 13.2 mm |
| D2_05 | [50.6, −34.0, +19.9] *(n=1)* | [54.1, −29.4, +9.2] | 5.8 mm |

**Demo minus latch is mean [−5.0, −0.4, −1.3] mm, sd [5.8, 6.0, 7.0]** — *scatter, not a
systematic landing offset*, and of the same magnitude as the fixture's own reproducibility
(below). The deliberately-aligned pose and the actual bumps agree to within how well the
fixture can be re-donned.

### ⚑ The headline: the result is ROBUST to the reference

Both references scored on identical takes, LOSO, 290 takes, 0 mm dilation:

| arm | on-face % (**latch**) | on-face % (demo-LOSO) | Δ | reach % (latch) | reach % (demo) |
|---|---|---|---|---|---|
| **demonstration** | **93.4** | **93.4** | **+0.0** | **75.9** | 65.5 |
| **kmp (gated)** | **91.7** | 92.8 | −1.0 | 37.9 | 36.9 |
| `knn k=100` | 92.1 | 91.7 | +0.3 | 41.0 | 39.3 |
| `dist` | **72.8** | 66.2 | +6.6 | 20.3 | 12.4 |
| `hold` | 9.7 | 4.5 | +5.2 | 0.0 | 0.0 |

**The references differ by 5–14 mm in-face and the demonstration's on-face rate does not move at
all (93.4 % both ways).** The KMP moves −1.0 points, the k-NN +0.3 — both inside fold noise.
**§80's conclusions stand under an independent reference**, which is the check that licenses
them. What does move is `dist`, from 66.2 → 72.8 %; the capability gap narrows but holds
decisively (**27.2 % miss against the KMP's 8.3 %**, and on every fold).

**`reach %` improves materially and is now better founded** — the demonstration reaches the face
plane on **75.9 %** against 65.5 %. §80 showed the LOSO reference made reach a deterministic
function of fixture donning; a per-subject measured plane removes that. It is still the weaker
half of the metric and `on-face %` remains the number to quote.

**End-to-end validation, and it is the strongest one available:** at a 15 mm fist dilation the
demonstration is **100.0 %** on-face under the independent reference. **Every demonstrated bump
lands on the modelled prop face** once the fist's own extent is allowed. Face geometry, latch
reference and axis convention are mutually consistent with the physics.

### ⚑ Fixture reproducibility — open item 25 answered by a side door

D2_01 latched in **8 separate bags**, i.e. 8 donnings. That is the re-don repeat that has been
open since D1 and "five sessions overdue", arriving as a by-product:

| | up | lateral | normal |
|---|---|---|---|
| **within**-donning sd | 3.1 | 4.1 | 3.2 mm |
| **across**-donning sd | **4.1** | **10.4** | **5.3** mm |

So the hand fixture reproduces to **~3–4 mm within a donning** and **4–10 mm across donnings**,
with **lateral the least reproducible axis**. Two consequences: this is the floor on how well
*any* per-subject reference can be known, and it is **why the demo-minus-latch deltas above must
not be read as a systematic landing offset** — they are the same size. Note the axis ordering is
fortunate: the least reproducible axis (lateral, 10.4 mm) is the one with ±43 mm of face
tolerance, while the tight axis (vertical, ±25 mm) reproduces to 4.1 mm.

### Two further things the latch export makes measurable

1. **A per-subject contact-detector bias along the closing axis.** The latch normal is a *true*
   contact plane, so the demos' normal deviation from it is how far short or proud the detected
   contact frame fires: **−0.4 / +10.7 / −1.6 / −4.4 mm** for D2_01–04. Three of four sit within
   a few mm; **D2_02 fires ~11 mm early**. That is a *detector* property, not a model error, and
   it was previously invisible because the plane was estimated from the detections themselves.
   D2_05's is not readable at n = 1.
2. **The fixture offset in the hand's OWN frame** (`d_body_frame_mm`, invariant to how the fist
   was held): **59.3 / 74.9 / 58.0 / 67.1 / 74.0 mm** across subjects. This is the
   marker-to-contact-surface distance as a per-subject anatomical constant, and it spans ~17 mm —
   real variation in hand size and how the marker plate sits, now measured rather than absorbed.

### Caveats

* **Three latches per subject in the released bag, and D2_05 has one.** D2_05 is also the
  different-commit-rule subject and is the worst fold for every arm (KMP 32.8 % miss, demonstration
  12.1 %). **That fold's number is the least trustworthy in the table** and should be conditioned
  on, not pooled.
* **Per-subject reference is measurement calibration, not enrollment.** It never touches the model
  — D2-9 #7 is about the input channel, and the latch is an instrument constant. But it *is*
  per-subject information used in scoring, so it is declared, and the `demo_loso` arm is retained
  precisely so the dependence can be read.
* **KMP vs k-NN is, if anything, more clearly a tie**: 259 both on face, 16 neither, **7 KMP-only,
  8 k-NN-only**. Consistent with §69, §75, §79 and §80.

### What this closes

The reference offset is no longer estimated from the data being scored — for any subject. That
was the last circular quantity in the contact metric, and it was closed by a re-export of
recordings that already existed, exactly as §80 predicted. **Method note worth keeping:** the
fix was not a better estimator, it was **asking the capture side for a measurement that had
already been made** — the same shape as §65, and the opposite outcome.

---

---

## 82. METRIC AUDIT — which error metrics depend on the contact offset, and which cannot

**Raised by Eric: "do the error metrics need updating — e.g. `pos@contact` to account for the
contact offset?"** The answer splits cleanly, and half of it is a *don't*.

### `pos@contact` needs NO offset correction — and applying one would be a second error

`endpoint_mm = ‖pred[:, −1] − true[:, −1]‖` compares the **predicted EE to the demonstrated EE**.
Both terms are **the same tracked point on the same rigid prop**, so the fixture offset appears
in both and **cancels exactly**. The same holds for `rmse_*`, `frac_err_*`, `shape_r`, `sync_ms`,
hold creep, RMS jerk and the eq. 26 covariance — every one is EE-vs-EE or EE-only.

**`pos@contact`'s defect is the temporal/spatial conflation §79 identified, not a missing
offset.** They are different problems with different fixes, and adding an offset to an
already-cancelling quantity would inject the very bias the metric currently avoids.

### The affected family is everything derived from the fist↔EE gap

`g(t) = (p_fist − p_EE)·û − s₀` with `s₀ = (R_EE·r̄)·û`. `r̄` sets the contact plane directly, so
it drives **`never_arrives`, `min_gap`, signed `Δt`, the residual-gap figure**, §79's
alignment/shortfall decomposition, and §80/§81's prop-face metric (already on the latch).
Consumers: `d2_arrival`, `d2_kmp`, `d2_predictions`, `d2_contact_alignment`, `nref_sweep`.

`experiments/d2_contact_offset.py` is now the **single source of truth** for the fixture offset,
and `d2_arrival.py` takes `demo` (shipped) or `latch` (§81), writing to separate artifacts.

### ⚑ Pooled it looks robust. Per subject it is not — and that is §77's pattern again

| | pooled Δ (latch − demo) |
|---|---|
| `never_arrives` | +0.1 to +1.1 points |
| `min_gap` | +2.0 to +3.8 mm |
| signed `Δt` | +0.3 to +3.8 ms — **inside the ~25 ms cross-stream ceiling** |
| perpendicular miss | −0.3 to +1.1 mm |

That reads as a metric insensitive to its reference. **It is not.** Per fold, `dist`:

| fold | never-arrives, demo ref | latch ref |
|---|---|---|
| D2_01 | 77.6 % | 79.6 % |
| **D2_02** | **50.9 %** | **100.0 %** |
| D2_03 | 61.1 % | 72.0 % |
| D2_04 | 81.6 % | 84.1 % |
| **D2_05** | **58.2 %** | **31.0 %** |

**D2_02 and D2_05 swing 49 and 27 points in opposite directions and cancel in the pool.** A
~10 mm shift in the contact plane is enough to do it, because `never_arrives` is a **binary
threshold on that plane** and the median shortfall is only a few mm.

**This puts a number on a caveat §77 already carried.** `never_arrives` was flagged as a
threshold on a plane uncertain by 11.6–17.5 mm; the measured consequence is **up to 50 points of
fold-level movement**. It is confirmed as a **paired, single-reference** statistic — never
comparable across references, test sets or corpora.

### The two references answer different questions — do NOT silently swap

* the **latch** says where contact physically *is*;
* the **demo-derived** offset says where the *contact detector fires*.

Their difference is precisely the per-subject detector bias of §81. For *"did the robot reach the
person"* the latch is the right plane; for continuity with W4 and §72 the demo-derived one is
what shipped. **Both are retained** (`notes/d2/arrival.json`, `notes/d2/arrival_latch.json`);
swapping silently would move a fold-level headline by up to 50 points.

### §79's headline pair under the per-subject latch reference

| arm | perp median (latch) | perp median (demo-derived) |
|---|---|---|
| demonstration | **12.5 mm** | 15.6 mm |
| kmp (gated) | **15.2 mm** | 14.5 mm |
| `knn k=100` | 14.7 mm | 12.8 mm |
| `dist` | 23.5 mm | 26.5 mm |

**The demonstration improves (15.6 → 12.5 mm)** because a per-subject measured reference removes
the pooling error from its own contacts; the model arms barely move. So the KMP-minus-demonstration
alignment gap **widens from ~+0.6 mm to +2.7 mm** — still small, still the same conclusion (*the
model aligns with the person about as well as the operator did*), but no longer flattered by a
reference that pooled the demonstration's own scatter into its bar.

### A connection worth following: D2_02

D2_02 is simultaneously (a) the subject whose latch-vs-demo offset differs most (**17.9 mm** on
the closing axis), (b) the fold whose arrival swings 49 points, and (c) the holder of the
corpus's worst per-take registration jitter — **p90 18.14 mm**, ~5× every other subject
(`notes/d2/OPEN_ITEMS.md` #1, parked since W1). Those three numbers are the same size.
**Hypothesis, not a result:** the registration jitter is displacing D2_02's apparent contact
plane, and it would explain why its detector appears to fire ~11 mm early. It **upgrades the
parked registration item from cosmetic to load-bearing** and is worth one targeted check before
D2_02 is used in any absolute-contact claim.

### What to quote

Unchanged: **`on-face %` (§80/§81)** for placement, and it is the most reference-robust number
in the set — it uses only the two *in-face* coordinates, so the plane's position cannot move it.
`pos@contact` stays demoted and **uncorrected**. `never_arrives` stays a paired comparator with
its reference stated. **Method rule earned:** *check whether a metric's two terms are the same
physical point before "correcting" it — and check reference sensitivity per fold, never pooled.*

---

---

## 84. D2_02 RESOLVED — two independent events, and the contact one is BEHAVIOUR, not instrumentation

Continuation of §83, which got the falsification right and the attribution wrong.

### The method error in §83, because it is a general one

§83 compared the hand's pose **to the forearm's**, saw an 18.5° step, and concluded the *hand*
moved. **A relative measurement cannot attribute motion to either of its two members.** Scoring
all ten body pairs settles it immediately:

| pair | step @ order 28 | ratio |
|---|---|---|
| Hand vs **LA** | 18.5° | **4.7×** |
| Hand vs UA | 3.6° | 1.1× |
| Hand vs Torso | 0.9° | 0.4× |
| Hand vs Head | 0.9° | 0.2× |
| **LA** vs UA | 20.6° | **4.3×** |
| **LA** vs Torso | 25.7° | **6.3×** |
| **LA** vs Head | 23.7° | **4.2×** |
| UA / Torso / Head, pairwise | 1.2–5.6° | 0.3–1.9× |

**Every pair containing `Observed_LA` steps; no pair without it does.** The **forearm cluster**
moved, not the hand. **Rule: to attribute a relative change, score every pair — the member common
to all the moving pairs is the one that moved.**

### D2_02 has TWO unrelated events

**1. `Observed_LA` changed frame at realized order ~28.** Instrumentation. It invalidates D2_02's
forearm- and elbow-derived quantities after that point — and touches **nothing** in this
workspace's model path, because the forearm is not in the fist↔EE chain. (The two-segment arm
model was already retired on independent grounds.)

**2. The contact geometry changes at order ~39 — a different event, and behavioural.** Running the
changepoint on the quantity that actually matters, the **prop-frame contact offset**:

| subject | split @ order | step | ratio | variance explained |
|---|---|---|---|---|
| D2_01 | 24 | 6.3 mm | 0.6× | 3.0 % |
| **D2_02** | **46** | **39.6 mm** | **3.1×** | **35.1 %** |
| D2_03 | 18 | 14.4 mm | 0.7× | 11.8 % |
| D2_04 | 25 | 11.3 mm | 1.2× | 14.0 % |
| D2_05 | 12 | 14.1 mm | 1.1× | 9.4 % |

and it is **bimodal rather than a step** — from ~order 39 the takes alternate between two modes,
the second becoming dominant (44 takes in mode 1, 14 in mode 2).

### What it is: where on the fist the prop lands

Between the two modes, with the offset magnitude **preserved** (66.0 → 64.2 mm):

* prop-frame offset: `[57.7, −30.2, 8.4]` → `[34.5, −29.2, 45.3]` — rotated **37.6°**
* **hand**-frame offset: `[5.8, −17.1, 63.4]` → `[7.5, −54.0, 33.9]` — moved **47.2 mm**
* true relative hand↔prop attitude change: only **11.9°** — far too small to rotate a 65 mm vector
  by 40° (that would give ~13 mm, against 47 observed)

**The vector from the marker to the contact face rotates around the fist at constant length.** A
fist is roughly a ball ~64 mm in radius about a marker sitting above the hand, so this is the
subject **contacting the prop with a different part of their fist** — plausibly an adaptation to
D2_02's commit sitting ~50 mm high (α residual +50.5 mm, D2-6), which is the one thing that
session had to fight all the way through.

**Everything else is ruled out with evidence, not argument:**

| candidate | evidence against |
|---|---|
| registration | `robot_top` moved **0.13 mm** across the 19.8-min session; deviation uncorrelated with the contact residual (\|r\| ≤ 0.13) |
| hand fixture slip | hand vs Torso / UA / Head flat at **both** changepoints (0.2–1.7×) |
| contact detector firing early | fires at the true minimum on **every** take (contact-minus-min separation = **0.0 mm**) |
| tracking dropout / body re-solve | max `dt` **4.2 ms**, max angular step 2.25°/frame, no flips |
| a prop-frame artifact | the step is present in **base** coordinates too (43.5 mm, 3.6×) |

### ⚑ This is a corpus-wide property, not a D2_02 defect — and it explains the metric behaviour

**The marker→contact-point vector is a BEHAVIOURAL variable, not a fixture constant.** D2_02 is
the extreme case; `calibrate_contact_surface`'s own docstring already said it — *"most of the
scalar spread is direction, not magnitude — it is where on the fist the prop lands"*. **No
per-subject calibration can fix this, because it is not a calibration error.**

That is exactly why the two metrics behaved as they did (§82):

* **`on-face %` is robust** — it asks whether the prop face and the fist *met*, a question
  independent of *which part* of the fist landed. D2_02's demonstrations still land on the face
  **89.7 %** of the time straight through the mode change.
* **`never_arrives` swung 49 points** — it is a threshold on a *specific plane*, and the plane's
  position depends on the contact point.

> **⚠ RETRACTED BY §88 (2026-08-18) — the ball model was TESTED and it does not work.** The
> paragraph below is retained because the reasoning is instructive and the radius figures are
> correct; **the recommendation in it is withdrawn.** The offset it treats as a radius is
> **57.7–75.5 mm in-plane and only 0.1–19.9 mm along the face normal**, so applying it as a
> normal-direction gap term declares arrival ~64 mm early on every take, the demonstration
> included. §85's rule, applied to §84's own proposal: *a quantity is only an error if it is
> expressed where the error would be felt.* **Do not re-score anything under the ball model.**

**A direction-independent alternative exists** and is worth considering if arrival is ever
load-bearing: model the fist as a **ball of radius ~64 mm** about the marker, so the gap is
marker-to-face-plane distance minus the radius, with no direction term. The radius is strikingly
consistent **between** subjects (60.1 / 65.2 / 58.6 / 68.5 / 64.6 mm — spread of the medians only
**3.6 mm**), but its **within**-subject sd is 8–15 mm, comparable to the existing noise floor. So
it buys **robustness, not precision** — worth it for `never_arrives`, not a headline change.

### Handling — §83's prescription is withdrawn

**Do NOT treat D2_02 as two donning segments.** It is not a donning event, and splitting it would
segment a *behavioural* distribution the corpus is supposed to contain.

| metric class | action |
|---|---|
| EE-vs-EE (`pos@contact`, RMSE, `frac_err`, smoothness, covariance) | **none** — the fixture never enters (§82). Third finding in a row decided by this split. |
| `on-face %` (§80/§81) | **none** — robust by construction |
| arrival / `never_arrives` / `min_gap` | state the limit; D2_02's rate is **not comparable across references**. ~~Optionally re-score under the ball model~~ — **withdrawn, §88** |
| D2_02 forearm/elbow quantities after order 28 | invalid — unused here |

**Method rules earned, both general:** *to attribute a relative change, score every pair.* And
*run the changepoint on the quantity you care about, not on a proxy for it* — §83 scanned
hand-vs-forearm attitude and found order 28, which turned out to be a real but **irrelevant**
event; the contact offset's own changepoint is at 39–46.

---

---

## 85. Plan close — the forearm move is unique to D2_02, and the registration concern dissolves

The two items left open by §84, both now run.

### Item 1 — no other subject has a body that moved

Every body pair, every subject, scored at each subject's strongest candidate changepoint. The
diagnostic signature of a body having moved is **flagged in all of its own pairs, and in no pair
without it** (§84's rule):

| subject | candidate split | verdict |
|---|---|---|
| D2_01 | order 7 | **no** — 5 pairs flagged but diffuse; best common member is in 3/4 of its pairs with **2 flagged pairs without it**. Steps 3–10°, SS 23 %. |
| **D2_02** | order 28 | **YES — `Observed_LA`**, flagged in **4/4** of its pairs, **0** flagged pairs without it. Steps 18.5–25.7°, SS 65 %. |
| D2_03 | order 7 | **no** — nothing flagged; max ratio 1.6×. |
| D2_04 | order 12 | **no** — nothing flagged; max ratio 2.9×. |
| D2_05 | order 13 | **no** — 2 pairs flagged sharing **no common member**; steps 4.2–5.1°, SS 14 %. |

**D2_02's forearm cluster is the only body-movement event in the corpus.**

**D2_05's earlier 4.0× is a small-denominator artifact**, and it is worth recording as a rule.
Its hand-vs-forearm series has an unusually *low* within-segment noise floor (**1.3°** against
3.4–4.1° elsewhere), so a **5.1°** step — trivial in absolute terms, 14 % of variance — clears a
4× ratio bar that means something quite different on a noisier series. **A ratio needs an
absolute-magnitude companion**, exactly as `frac_err` accompanies RMSE elsewhere in this project.

### Item 2 — ⚑ the registration concern DISSOLVES, and the metric that raised it is the wrong one

D2_02's 14 outlier takes (deviation > 15 mm) turn out to share **almost identical deviation
vectors** — all ≈ `[−9, +8, −13] mm`. That is not jitter; the node published **two discrete
registration solutions** across the session, 44 takes on one and 14 on the other.

Substituting the session median barely moves the contact geometry (outlier takes 14.9 → 14.0 mm
residual; controls 14.2 → 13.6). **An 18 mm registration difference that displaces nothing is the
signature of a decomposition difference, not a geometric error** — the two solutions differ in
their (R, t) split while agreeing about where points actually are.

Confirmed directly, by asking where a point in the **interaction volume** lands under each
per-take registration rather than how long the translation vector is:

| subject | `reg_dev_mm` (translation-vector deviation) p90 | **actual displacement of an interaction-volume point** p90 | ratio |
|---|---|---|---|
| D2_01 | 3.32 mm | **1.24 mm** | 0.37 |
| **D2_02** | **18.14 mm** | **6.73 mm** | 0.37 |
| D2_03 | 6.70 mm | **2.72 mm** | 0.41 |
| D2_04 | 2.65 mm | **1.16 mm** | 0.44 |
| D2_05 | 1.99 mm | **0.96 mm** | 0.48 |

Worst single take corpus-wide: **8.0 mm**, not the 20.2 mm `reg_dev_mm` reports. Median take:
**0.5–1.2 mm**.

**`reg_dev_mm` overstates the geometric effect by 2.1–2.7×, consistently.** It measures the
**translation component of a rigid transform**, which is origin-dependent and not a geometric
quantity — the rotation partly compensates it. **The right metric is the displacement of a
representative point where the work happens.** This is the same family as the commit-frame axis
permutation and the prop-frame-vs-base checks: *a quantity is only an error if it is expressed
where the error would be felt.*

**Consequence: `notes/d2/OPEN_ITEMS.md` #1 closes.** D2_02's registration is not "~5× the other
subjects' and ~18 % of the modelled signal"; it is **6.7 mm p90 against a ~100 mm correction**,
in family with D2_03. Nothing in the corpus needs re-scoring for it, and the W1 decision to
follow field authority (per-take values) costs at most ~8 mm on one take and ~1 mm typically.
**Read any existing `reg_dev_mm` figure as ~2.5× the geometric effect**; the field is retained
unchanged so prior manifests stay reproducible.

### Where D2_02 finally lands

Three candidate causes were raised across §82–§85 and **all three are now closed as non-causes**:
registration (a decomposition artifact worth ~7 mm, §85), the hand fixture (flat against Torso,
UA and Head at both changepoints, §84), and the contact detector (fires at the true minimum on
every take, §84). The forearm cluster genuinely moved (§84) and is genuinely irrelevant to the
fist↔EE chain. **What remains is the behavioural finding: from order ~39 the subject contacted
the prop with a different part of the fist**, and that is a property of the interaction, not a
defect in the recording. It is the extreme case of something the corpus has everywhere —
**the marker→contact-point vector is behavioural, not a fixture constant** — and it is why
`on-face %` is robust and `never_arrives` is not.

---

---

---

## 86. THE ADMISSION GATE THAT NEVER EXISTED — per-take QC on contact and coordination ⚑ method gap closed

**Eric's question, 2026-08-17:** the demonstration itself scores **93.4 % on-face** (§80–§81),
so ~1 bump in 15 the operator's own contact would have missed the prop. *"Has any passing
criteria been implemented for the demos before being deemed good for the KMP? The
demonstrations are bound to have poor trials and therefore need to be checked and not assumed
that everything is perfect."*

**Answer: no, and it is a real gap.** Every D2 number in §45–§85 was fitted and scored on **all
290 segments** with **no take-level admission criterion of any kind**. Verified in code, not
assumed: `dataset_d2.load_d2` computes per-take quality *fields* — `n_stall`, `labelled_frac`,
`hold_frac`, travel distances, the reproduced contact separation — and `verify()` asserts
**corpus-level** counts, but **no downstream consumer ever filters on any of them.** `d2_kmp.py`
and `d2_loso.py` both take `load_d2` output whole.

**How the gap opened, because the mechanism is more interesting than the omission.** Track C had
`fistbump_qc.py` with a per-take manifest and explicit rejects; D1 had `d1_protocol_check.py`
scoring gates 1–10. D2 has had neither — because **the export arrived with the contact cut
already applied**, and that was tacitly read as the takes having been vetted. **Cutting the
segment is not the same as judging it.** The capture side decided *where the take ends*; nobody
decided *whether the take is any good*. The W1 gate was written to prove the loader was right
(and it did — it caught the inverted registration), and a loader gate answers a different
question from an admission gate.

### 86.1 The two failure families, and they are genuinely different

Frozen before running, into `notes/d2/take_qc.json`; every bar anchored on **protocol or fixture
geometry**, never on the realized distribution — a threshold read off the data it filters is
§77's failure mode wearing a QC costume.

| gate | rule | anchor | family |
|---|---|---|---|
| `demo_on_face` | face margin ≥ 0 mm | the **50 × 86 mm** prop face (§80) under the latch reference (§81) — the bump landed on the prop or it did not | contact |
| `no_lunge` | `ca_wait_ms > 0` | **CA-led protocol**: the arm holds its offer until the human is approaching, so launching *before* OA onset is a demonstrated lunge | coordination |
| `not_too_late` | `sep_at_ca_launch ≥ 100 mm` | **fixture**: marker 47–55 mm above the hand, face 50 mm tall — below ~100 mm the fist is already within one fixture-offset of the face and the human has closed everything | coordination |

**Result: 33 of 290 rejected (11.4 %)** — `demo_on_face` 19 (6.6 %), `no_lunge` 15 (5.2 %),
`not_too_late` 1 (0.3 %).

⚑ **The families are LARGELY DISJOINT, and that is the finding that justifies both gates:
contact-only 12, coordination-only 9, both 5.** A contact check alone would pass **nine takes in
which the two agents were visibly uncoordinated** — the arm lunging at a stationary human, up to
**1.58 s** before the fist began closing — because a lunge that happens to land on the prop still
scores as a hit. **`on-face %` is a landing test; it is blind to how the landing was reached.**
Eric's instinct that coordination needed a separate check was correct, and the overlap number is
what proves it rather than asserts it.

**Instrumental QC does not bind and never did.** `min_labelled_frac` is **1.000** on all 290
takes, exactly **one** take contains a stall, `dt_max` 33.3 ms. Recorded so *"checked"* is
distinguishable from *"assumed"* — but **the QC that matters on D2 is behavioural, not
instrumental.** This is the opposite of D1, where the sender stall was the whole story.

**Distribution of the rejects** — spread, not clustered: D2_01 3, D2_02 13 (22.4 %), D2_03 5,
D2_04 4, D2_05 8. By cell Z 18.2 %, H 16.7 %, X 13.3 %, P 10.0 %, N 8.0 %, S 6.7 %.

⚑ **D2_02's 13 rejections are NOT §84's behavioural change**, checked because it would have been
the obvious confound: they fall at session orders 0, 3, 10, 11, 12, 16, 25, 28, 33, 34, 37, 50, 55
— **spread across the whole session**, where §84's contact-geometry change begins at order ~39.
Independent defects. §84 stands unmodified.

### 86.2 The 2×2 — does exclusion change conclusions, or only make the test easier?

**The tempting next step is the trap.** Re-run the headline table on the survivors and quote the
better number: filtering the test set removes the takes every arm finds hardest, so **every arm
improves and the improvement says nothing about any of them.** Training and scoring are
independent choices, so run both (`experiments/d2_qc_effect.py` → `notes/d2/qc_effect.json`):

**on-face %, latch reference**

| arm | tr=all / sc=all *(shipped)* | tr=all / sc=admitted *(bar movement)* | tr=admitted / sc=all *(training hygiene)* | tr=admitted / sc=admitted |
|---|---|---|---|---|
| **demonstration** | 93.4 | **100.0** | 93.4 | 100.0 |
| **kmp (gated)** | 91.7 | 92.6 | **92.8** | 93.8 |
| `knn k=100` | **92.1** | 92.6 | 92.1 | 92.6 |
| `dist` | 72.8 | 72.4 | 72.4 | 72.0 |
| `hold` | 9.7 | 7.4 | 9.7 | 7.4 |
| *n* | 290 | 257 | 290 | 257 |

**The demonstration is the control, and it works in both directions.** It is not fitted, so
(a) its **+6.6** between score columns is **pure bar movement** — and it is 100.0 *by
construction*, since the contact gate defines it; and (b) its **0.0** between training columns is
the leakage check, which **passes**.

**Read the off-diagonals, never the corner.**

* **Bar movement:** demo **+6.6**, KMP **+0.9**, k-NN **+0.5**, `dist` **−0.4**, `hold` **−2.3**.
  **Every model gains far less than the demonstration does** — so the filter is overwhelmingly
  removing takes the *demonstration* failed, not takes the *models* failed. Those are largely
  different takes. `dist` and `hold` get **worse**, which is the giveaway that this column is not
  measuring model quality at all.
* **Training hygiene:** KMP **+1.1**, k-NN **0.0**, `dist` −0.4, `hold` 0.0.

⚑ **Training hygiene helps the KMP and does nothing for the k-NN, and the mechanism is
structural.** The KMP fits a **global** smooth map, so a single lunge demonstration — EE moving
while the fist is stationary — corrupts the hold region of that map *everywhere*. A k-NN at
k = 100 averages **locally** and a handful of outliers are simply outvoted. **This is the first
result in the project where the KMP's global-fit structure is a liability that cleaning fixes**,
and it is the mirror image of §70's finding that the same structure is what buys calibrated
uncertainty.

**Do not overclaim the direction change.** Shipped, KMP 91.7 < k-NN 92.1; with clean training,
KMP 92.8 > k-NN 92.1. **That is a swing of about two takes out of 290 and it does not separate
the two estimators** — §79's McNemar result (p = 0.122) is unaffected, and **§78's rule binds:
when offline numbers are this close, do not decide on decimal places.** What is worth carrying is
not the ordering but the **asymmetry in sensitivity**: the KMP is the arm that *responds* to
training quality, which is a statement about the estimator, not a win over the other one.

### 86.3 What this does and does not license

**Reported, not gated:** segment duration (median 1.99 s, max **21.96 s**) and EE travel (min
18.2 mm). A long segment is usually the operator waiting; a small EE travel is **correct** on the
Z (δ = 0) cell. **Gating either would delete a designed condition and call it cleaning.**

**Exclusion is applied per TAKE, never within a take.** Dropping frames inside a take is sample
selection — the trap `CLAUDE.md` flags for the parked-fist degeneracy: it leaves a biased
remainder and changes the input distribution without changing the protocol.

**The design cost is real and is reported per fold.** Levels are balanced within subject (D2-7),
and the gate breaks that unevenly: D2_02 loses H 6→3, X 18→14, Z 6→4; D2_05 loses X 20→15,
P 6→4. **Any per-cell statistic on a filtered corpus is unbalanced on those folds** and must say
so.

⚑ **RECOMMENDATION, and the two halves are not the same decision.**

1. **Apply the gate to TRAINING.** It is defensible without qualification: the fit should not
   learn from a demonstrated lunge or a bump that missed the prop, the demonstration control
   proves no leakage, and it is the only cell in the 2×2 that measures anything about the model.
   **Quote `train_admitted / score_all`** — clean fit, untouched test.
2. **Do NOT quote the filtered SCORING column as a headline.** It is a **different, easier
   question**, and the demonstration's +6.6 is the measure of how much easier. If it is reported
   at all it travels with the demonstration's row attached, so the reader can price it.

**And the honest caveat that outranks both:** this is post-hoc selection on a corpus whose
multiple-comparisons budget was declared spent. The gate is defensible because **every threshold
is physical and was frozen before the first score** — but *whether* the corpus is refiltered is a
capture/decision call, not something this workspace should apply silently. **The shipped §72/§80
numbers stay as they are; §86 is the amendment, not a replacement.**

**Standing rule earned (§77 catalogue, fourteenth instance — and the first that is an *absent*
check rather than a wrong null):** *an export that arrives pre-segmented has had its **boundaries**
decided, not its **quality** judged. A loader gate proves the loader; an admission gate proves the
take. Build both, and never let the first stand in for the second.*

---

---

---

## 87. M1/M2 — `pos@contact` DECOMPOSED into placement and lag ⚑ new metrics, and a void gate

Implements `notes/d2/ENDPOINT_DECOMP_PLAN.md`, whose definitions and thresholds were frozen
before a line was written. `experiments/d2_endpoint_decomp.py` → `notes/d2/endpoint_decomp.json`.
**Nothing was refitted** — same LOSO harness, one extra projection per take. `endpoint_mm`,
`d2_arrival.py` and `d1_metrics.py` are untouched, so every §55/§72 number stays reproducible.

**Eric's proposal, and the frame already existed.** `pos@contact` is a full 3-D distance, so an
aligned-but-lagging output is charged the same as a misaligned one (§79's conflation). Resolving
`p_pred − p_demo` in the **demonstrated prop frame** splits it: in-plane = placement, normal =
the closing axis, where a timing error shows up as distance.

### 87.1 The results

| arm | `pos@contact` | **M1 place** | \|vert\| | \|lat\| | **M2 along** | M2 as ms | M2 ÷ endpoint | short % | path-match |
|---|---|---|---|---|---|---|---|---|---|
| **kmp gated** | 26.7 | **16.6** | 11.7 | 7.6 | **−14.7** | +69 | 0.67 | 48.3 | 0.77 |
| kmp ungated | 26.7 | 16.6 | 11.7 | 7.6 | −14.7 | +69 | 0.67 | 48.3 | 0.77 |
| `knn k=100` | 25.2 | **16.3** | 10.7 | 8.6 | **−11.5** | +67 | 0.62 | 51.7 | 0.84 |
| `dist` | 37.6 | 24.4 | 18.1 | 11.9 | −24.8 | +126 | 0.69 | 63.4 | **0.52** |
| `hold` | 103.7 | 61.6 | 48.9 | 33.8 | −82.8 | +435 | 0.79 | 100.0 | **0.00** |

⚑ **62–69 % of `pos@contact` was never placement at all.** The conflation §79 named is not a
rounding term; it is most of the metric.

⚑ **The KMP's `pos@contact` deficit against the k-NN is entirely on the closing axis.**
Placement is a **tie** — 16.6 vs 16.3 mm, and on the axis that binds (vertical, ±25 mm of face)
the KMP is 11.7 against 10.7. The whole 1.5 mm endpoint gap is 14.7 vs 11.5 mm of lag.
**"As well-placed, slightly laggier" is a different and more actionable statement than "less
accurate", and the conflated metric could not express it.** It also does not change §78's ruling:
these are ~1 mm differences on 290 takes and still do not separate the two estimators.

**Every arm sits *behind* the demonstrated contact point** — the EE-vs-EE echo of §79's
"aligned but short" (49 %). Here it is `short %`: on **48.3 %** of takes the gated KMP's EE is
stalled or retreating at `t*`, so the shortfall is **irrecoverable**, not a delay.

### 87.2 ⚑ THE FROZEN GATE IS **VOID**, NOT FAILED — its reference was frame quantisation

The plan pre-registered: *Spearman ρ(`along_ms`, arrival `Δt`) ≥ 0.5, per arm; on failure the
temporal reading is withdrawn.* Realized ρ = **−0.09 to −0.17**. Taken at face value that is a
clean failure. **It is not, and the check that caught it is a one-line sanity read on the
reference itself:**

> Arrival `Δt` takes **four values — 0, 4.17, 8.33, 12.50 ms — on 97.7 % of takes**, which are
> exact multiples of the 4.167 ms frame period, **in identical proportions for every arm
> including `hold`.** sd 6.3–7.0 ms, entirely inside the ~25 ms cross-stream ceiling.

**A quantity that is distributed identically for a stationary arm and a fitted model carries no
model signal.** `Δt` here is measuring *which frame the gap crossing lands in*, because `t*` is
by construction the closest-approach frame the contact cut was defined on. Correlating against it
tests the grid, not the hypothesis. Recorded as **VOID** — §58's *indeterminate* bucket, the rule
this project earned precisely so a real effect is not forced into a wrong label by a broken test.

**This is §77's fourteenth instance and the third whose defect is the *reference*, not the
formula.** New standing check, cheap and general: **before correlating against a reference
quantity, count its distinct values and check it differs between a real model and a null.** If
`hold` and the KMP have the same distribution, the reference is instrumentation.

### 87.3 The post-hoc replacement — and it has a working positive control

Declared post-hoc, therefore **weaker than a pre-registered gate**, and labelled so everywhere.

**The path-match test.** If the closing-axis deficit is a *delay*, the prediction at `t*` should
lie on the demonstration's **own earlier path** — so matching on the normal axis alone ought to
collapse the in-plane residual too. Ratio = in-plane residual at the matched time ÷ `place_mm`.
Reference-free: two EE trajectories, no fist, no gap plane, no contact offset.

**Two arms validate the test by construction, and both behave exactly as they must:**

* **`hold` → 0.00.** The commit pose *is* on the demonstration's path (the demo starts there),
  so matching back must find it exactly, residual 0. **Positive control, passed.**
* **`dist` → 0.52, the most delay-like learned arm.** A separation-keyed lookup returns a point
  *on the training path*, re-parameterised by distance — so it should land on the path at the
  wrong time, and it does. **The test recovers a property of `dist` that follows from its
  definition and was not put in by hand.**

**The learned arms are on a DIFFERENT PATH: KMP 0.77, k-NN 0.84.** Matching out the closing-axis
offset removes only ~23 % of the KMP's planar error. Two consequences:

1. **M1 is mostly genuine placement — which is exactly the job it was built for.** The demo's EE
   moves in all three axes during the approach, so a pure time lag would contaminate the in-plane
   error too; the ratio says it largely does not.
2. **M2's deficit is NOT a pure delay.** `along_ms` is therefore reported as an **upper bound on
   the temporal component**, never as "the lag". The temporal interpretation is **qualified, not
   accepted and not withdrawn** — which is the honest third answer the void gate left available.

### 87.4 Status and scope

**M1 `place_mm` is promoted** to the reference-free spatial metric: EE-vs-EE, so the fixture
offset cancels exactly (§82) and **no reference choice can move it** — unlike §79's perp/along
pair, which is fist-vs-EE and shifts when the reference is swapped. Reported as a **signed
vert/lat pair as well as a magnitude**, because the face tolerance is asymmetric (±25 vs ±43 mm)
and a scalar hides the axis that binds.

**`place_on_face_pct`** (planar error alone, latch reference, evaluated at `t*`) is **91.0 %** for
the gated KMP against `on-face %` 91.7 — so the planar channel accounts for essentially all of
the on-face result, and the event choice contributes little.

**Not a replacement.** `on-face %` remains the primary contact headline — it asks the physical
question and is robust to the reference. `pos@contact` stays in the tables with DEMOTED status
for §55/§72 continuity and D1 comparability. **Adding a better metric is not licence to delete
the one every prior number was quoted in.**

**One deviation from the plan, recorded rather than substituted silently.** The plan defined the
lag/short split as "the trajectory crosses the plane later in the segment", but the scoring
segment **ends** at `t*` (`scoring_seg` appends the contact frame last), so there is no "later".
The observable used is the predicted EE's **velocity along +z at `t*`** — still advancing ⇒ lag,
stalled ⇒ short. It is an observable of the prediction, not a yardstick between arms, so it does
not reintroduce the self-referential defect that retired `sync_ms`.

**⚑ §87 AMENDMENT (2026-08-17) — the face-centre offset, checked after Eric flagged it.** `/t_ee`
sits on the face's **top edge** and the 50 mm face runs in **−x** from it, so `FACE_CENTRE` is
**25 mm below** the tracked point. Two consequences, and they point in opposite directions:

* **M1 and M2 are EXACTLY invariant to it, so it cannot explain the vertical bias.** Both are
  differences of the **same tracked point on the same rigid prop**, so a constant fixture offset
  appears in both terms and cancels — the §82 argument, applied to a second offset. The only
  leakage route is the prop *attitude* differing between predicted and demonstrated pose, which
  is 2.7–4.2° (§61) over a 25 mm lever ≈ **1.3 mm**. **The −10.8 mm downward median is real.**
* ⚠ **One derived statistic WAS wrong.** The `|place_vert| > 25` breach rate assumes the
  demonstration landed at the face *centre*, discarding per-take headroom — a downward model
  error from a demo that landed high still stays on the face. It runs **~7 points pessimistic**
  (15.5 % vs the correct 9.0 % off-face). **Demoted to a labelled proxy; quote
  `place_on_face_pct` = 91.0 %**, which shifts the actual landing.

**Measured landing distribution, which is why the proxy is only mildly wrong:** demos land at a
vertical median **−2.5 mm** from face centre (p10–p90 −18.5 → +12.8), i.e. ~27.5 mm *below* the
tracked point — **27.5 mm of upward and 22.5 mm of downward headroom**, near-symmetric.

**New: the model's own contribution.** Of the bumps the demonstration landed (n = 256 at `t*`),
the gated KMP's planar error keeps **93.8 %** on the face, k-NN 92.6 %, `dist` 71.5 %. *(The
n = 256 is evaluated at `t*`; §80's 93.4 % demo rate is at the gap-crossing instant — different
events, and §80's remains the headline.)*

**And the bias is not the estimator's.** A −10.8 / −9.2 / −17.2 mm downward median shared by a
KMP, a k-NN **and** a non-learned lookup is a property of the geometry all three inherit, not of
any of them. It points at **commit height** — the axis the α finding lives on (D2-6) — which is
the same conclusion §80 reached from the miss counts.

---

---

---

## 88. The ball model — TESTED and REJECTED ⚑ §84's recommendation withdrawn

**Why this was run.** Eric, 2026-08-18: fists differ in size, so the per-subject contact latches
(§81) ought to inform the *acceptable contact region* per subject, not just its centre. That is
exactly §84's parked proposal — **model the fist as a ball of radius ~64 mm about the marker**,
making the contact test direction-independent and the extent per-subject-measurable. §84
recommended it for `never_arrives`; §80's fist-extent dilation (0/15/30 mm) is currently
**global**, which is the gap the proposal would close.

**It does not work, and the reason is visible before any model is scored.**
`experiments/d2_ball_model.py` → `notes/d2/ball_model.json`.

**Method note — it runs off the frozen prediction cache, with a reproduction gate.** Rather than
refitting, it reads `notes/d2/predictions/` and **first reproduces §80/§81's point-model on-face
% from that cache**. Agreement is exact (worst |Δ| = **0.0000 pt** across all six arms), so the
ball numbers are scored on the same artifact the headline was. *A cheap gate that makes a cached
re-analysis trustworthy: reproduce the shipped number before computing the new one.*

### 88.1 Four diagnostics, in the order that localises the failure

**1. The marker is outside the face.** At contact the marker sits, in the prop frame, at median
**[54.0, −36.2, −4.2] mm**, and the face's top edge is at `x = 0`. **The marker is 54 mm *above*
the rectangle** — and only ~4 mm off its plane. A sphere centred there is tangent to the face
**plane** at the point directly below its centre, i.e. 54 mm above the face. **A marker-centred
ball can never *land* on the face.** It registers a hit only by grazing the rectangle's top
*edge* in 3-D.

**2. So it measures arrival, not placement.** Scored as a 3-D overlap test, on the demonstration:

| | ball-hit rate |
|---|---|
| takes that **reached** the face plane | **64.1 %** |
| takes that **did not** reach | **87.1 %** |

**A placement metric cannot pass non-arriving takes more often than arriving ones.** This is the
§79/§87 conflation returning through a new door — the ball charges along-axis distance as spatial
miss. The demonstration's own on-face rate falls **93.4 → 69.7 %** on takes that were real,
successful bumps.

**3. Neither radius convention rescues it.** Scored under both the naive `R = ‖r_ref‖`
(66.2 ± 6.3 mm) and the geometrically correct tangency radius `R = dist(r_ref → rectangle)`
(57.8 ± 6.6 mm) — demonstration **86.6 %** and **69.7 %** respectively, against 93.4 % shipped.

**4. ⚑ And §84's own formulation fails on its own terms, for the same reason.** §84 defined the
gap as *marker-to-face-**plane** distance minus the radius*. Decomposed, the marker→contact
offset is:

| | in-plane ‖(x,y)‖ | along-normal ‖z‖ |
|---|---|---|
| D2_01…05 | **57.7 / 75.5 / 57.7 / 66.8 / 61.0 mm** | **4.5 / 0.1 / 4.7 / 3.6 / 19.9 mm** |

**The offset is essentially entirely in-plane**, so a radius applied along the normal is applied
on the axis where the offset does not exist. At the demonstration's own closest approach the
marker is a median **2.0 mm** from the plane, so §84's gap is **−63.5 mm** — arrival declared
~64 mm early on **every** take, `hold` and `dist` included. This is §85's rule turned on §84:
*a quantity is only an error if it is expressed where the error would be felt.*

### 88.2 The fix collapses to what already ships

Centring the ball on the **fist** rather than the marker requires the offset `m` — the
direction-dependence the proposal existed to remove. And a sphere is tangent to the plane
directly below its centre, so once `m` is applied the test *is* the point model, dilated by the
ball's in-plane footprint. **Verified rather than argued:**

| arm | point model (§80/§81) | fist-centred ball | discordant |
|---|---|---|---|
| demonstration | 93.4 | 92.4 | 5/290 |
| kmp (gated) | 91.7 | 90.7 | 7/290 |
| `knn k=100` | 92.1 | 91.0 | 3/290 |
| `dist` | 72.8 | 73.4 | 4/290 |
| `hold` | 9.7 | 9.7 | **0/290** |

The 0–7 take discordance is the **evaluation-instant rule** (`argmin |c_z|` vs first plane
crossing), not the solid model. **A fist-centred ball is `on-face %` plus a dilation — which is
already the 0/15/30 mm sensitivity in `prop_face.json`.**

### 88.3 The per-subject-extent question is VOID, not answered

Reported anyway, because a void result and a null result are different things (§58): per-subject
vs LOSO-pooled radius moves each arm by **−1.0 to +2.8 points** with 34–71 discordant takes. Those
are two settings of a metric that does not measure the intended quantity, so **the numbers carry
no signal about fist extent** and must not be quoted as evidence that extent does or does not
matter.

**What survives from the premise, and it is already handled.** Fist size *does* vary — tangency
radius **51.2 → 68.5 mm** across the five subjects — and the **per-subject centre correction from
the latches absorbs it** (§81; `d2_prop_face.py` takes `latch["ref"][s]` per subject, not a
pooled offset). What this corpus cannot support is a *direction-independent extent* term, because
on this fixture the marker is not inside the fist in the direction of the face.

### 88.4 What does not change

**Nothing.** No number in §45–§87 moves, and the reason is §82: the primary accuracy family is
**EE-vs-EE** — `rmse_approach`, `frac_err`, `place_mm`, `along_mm`, `shape_r`, hold creep, jerk,
eq.26 covariance — and the fixture offset cancels exactly in all of it. The one
reference-dependent headline, **`on-face %`, is already documented as robust** (93.4 % under both
references, §81). Arrival, the family §84 scoped the proposal to, is already demoted:
`never_arrives` is **paired-only** and `reach %` is **not a headline** (§80).

**So this section exists to retract an instruction, not to record a result.** §84 carried a live
"optionally re-score under the ball model"; leaving a wrong next-step in the outbound record is
the one cost that staying silent would not have paid. The evidence stays workspace-local
(`experiments/d2_ball_model.py`, `notes/d2/ball_model.json`).

**Method rule earned, and it generalises past this corpus:** *before adopting a geometric model
of a body, check where its tracked point sits relative to the surface being scored.* The ball
model was proposed from a **magnitude** (‖offset‖ ≈ 64 mm, consistent between subjects to 3.6 mm)
without checking the **axis** that magnitude lived on. The magnitude was right and the conclusion
was wrong — the fourteenth instance of §77's pattern, and again not a wrong formula.

---

---

---

## 89. CROSS-USER — what an unseen body costs, what more bodies buy, and which body measurement matters

**Why this exists.** Eric, 2026-08-18: the cross-user result needs exporting and, more
importantly, *investigating* — the LOSO cost of an unseen user (generalizability **hinted at, not
claimed**), whether performance **asymptotes** in the number of subjects, and whether body
factors such as arm length or stature matter at all **given that the frame is commit-relative**.

| | artifact | scale | status |
|---|---|---|---|
| **89.1** | `notes/d2/loso.json` (§62) | 5 folds | shipped; re-read and exported here |
| **89.2** | `experiments/d2_ntrain_curve.py` → `notes/d2/ntrain_curve.json` | **145 fits** | **NEW** |
| **89.3** | `experiments/d2_body_covariates.py` → `notes/d2/body_covariates.json` | 290 takes / 5 bodies | **NEW** |
| **89.6** | `experiments/d2_ntrain_curve_jackknife.py` → `notes/d2/ntrain_curve_jackknife.json` | **140 fits** | **NEW** |
| | `experiments/d2_cross_user_tables.py` → `notes/d2/D2_cross_user_tables.png` / `.pdf` | T1–T5 | **NEW — the sheet to cite** |
| | `experiments/d2_cross_user_figure.py` → `notes/d2/D2_cross_user.png` / `.pdf` | 3 panels | **NEW** |

**⚑ CITE FROM THE SHEET, NOT FROM THIS PROSE.** `notes/d2/D2_cross_user_tables.png` / `.pdf`
carries every number below as T1 (unseen-body cost) · T2 (person curve, **with the k-NN column**)
· T3 (bodies-vs-takes) · T4 (mechanism + cliff test) · T5 (corpus jackknife). It renders from the
gated artifacts, so it cannot drift from the JSON; **regenerate, never hand-edit.**

**All three new scripts are beyond W1–W7**, so the corpus-fatigue rule binds: definitions and
thresholds are frozen into the output JSON *before* the run and the exploratory label travels
with the numbers. Each carries a **gate** — the curve's `k = 4` point **is** the shipped LOSO fold
and reproduces `prop_face.json` on-face % to **0.0000 pt** on all three arms and `loso.json`
approach RMSE to **0.033 mm**; the covariate script reproduces `prop_face.json` from the frozen
prediction cache before computing anything new (§88's pattern); the jackknife is a **sibling** of
the curve script, which is unmodified, so §89.2's numbers stay reproducible independently.

### 89.1 What an unseen body costs — the LOSO table, and the honest form of it

Scored against a **volume-matched control** (58 random test takes drawn across all subjects,
232 train), so "cross-subject generalization" and "fewer training takes" are separated. Without
that control they are the same number, which is the trap the D1 block holdouts had to be
redesigned around.

| held out | approach RMSE | `frac_err` | on-face % (gated KMP) | on-face % (demonstration) | eq.26 cov | dist-to-support | **identity cost** |
|---|---|---|---|---|---|---|---|
| D2_01 | 20.56 mm | 0.280 | **100.0** | 96.6 | 0.0400 | 0.0044 | **−0.38 mm** |
| D2_02 | 20.09 | 0.351 | 96.6 | 89.7 | 0.0425 | 0.0058 | **−0.85** |
| D2_03 | 24.72 | 0.325 | 96.6 | 98.3 | 0.0493 | 0.0055 | **+3.78** |
| D2_04 | 18.02 | 0.307 | 98.3 | 94.8 | 0.0907 | 0.0105 | **−2.91** |
| D2_05 | 23.91 | 0.405 | **67.2** | 87.9 | 0.1827 | 0.0159 | **+2.97** |
| *volume-matched control* | *20.94* | *0.318* | — | — | *0.0344* | *0.0051* | *— (draw spread 0.50 mm)* |
| `dist` (no learning) | 28.17 | 0.446 | 72.8 | | | | |
| `hold` | 64.1 | 1.000 | 9.7 | | | | |

**The mean identity cost is +0.52 mm.** Holding out an entire body, against a control that keeps
training volume identical, costs half a millimetre on average — and two of the five folds are
*better* than the control. **That is the architecture's central claim tested across bodies, and
it holds.** What it is not: five folds do not license "generalizes to unseen users". It licenses
*"on five bodies, an unseen body cost no more than a same-size random holdout, and the residual
is bounded by the fold scatter"*, which is the honest form.

**Per-fold scatter is ±3 mm and it exceeds the 0.50 mm control-draw spread — so the folds are
genuinely heterogeneous, they are just not heterogeneous in the direction "unseen is worse".**

⚑ **The covariance and the support distance order together, and both peak at the two stature
extremes.** cov ratio vs control 1.16 / 1.23 / 1.43 / **2.63** / **5.31** against support-distance
ratio 0.86 / 1.14 / 1.08 / **2.05** / **3.12** — the two largest are **D2_04 (1.5133 m, the
shortest)** and **D2_05 (1.7872 m, the tallest)**. **The model's uncertainty rises exactly where
the body is unlike the training set.** That is the calibrated-competence property (§70) measured
across bodies rather than across blocks.

⚑ **One fold does fail, and it is worth naming rather than averaging away: D2_05 at 67.2 %
on-face** against its own demonstration's 87.9 %, i.e. **−20.7 points of model-attributable
loss** where the other four folds are −1.7 to +6.9. Diagnosed, not left as an outlier:

* Its 19 misses sit at **distance-to-support 0.0341 against 0.0125 for its hits — 2.7× further
  off-support.** The failure is a coverage failure, not an identity failure.
* **All 19 misses are in the same vertical direction**, median **+29.0 mm high** against a face
  that is only ±25 mm tall — and **the demonstration's own D2_05 misses are +26.7 mm high**.
  The model amplifies a placement bias that is *already in the corpus*.
* D2_05 is confounded twice over: it is the stature extreme **and** the one subject on a
  different commit rule (D2-6), whose commit still sat **+37.5 mm above** its own preferred bump
  height. **This corpus cannot separate those two.**

Corpus-wide, only **5 of 24** model misses coincide with a demonstration miss, so the model's
misses are mostly its own — except on D2_05, where the direction is shared.

### 89.2 Does it asymptote? — the person curve, and the confound that defines its design

Track C ran a person curve and it flattened at k = 2–3. **That result does not transfer**: track
C's controlled side was a constant-output regressor (within-subject relative-pose R² ≈ −0.03), so
its curve measured how fast a *constant* becomes learnable. D2 is the first corpus where the
curve can mean something.

**k bodies also means 58k takes, so a rising curve measures diversity and volume together.** Both
nulls are drawn explicitly — this is the whole design:

* **`natural`** — all 58k takes from k bodies. *What recruiting k people buys.*
* **`volume_matched`** — **58 takes total**, balanced across the k bodies. Take count fixed, so
  only the **number of bodies** changes. *What diversity buys.*

145 fits, k ∈ {1,2,3,4}, exhaustive over subject combinations, every fold LOSO-scored.

| k | train takes | on-face % | approach RMSE | eq.26 cov | | k | train takes | on-face % | approach RMSE | eq.26 cov |
|---|---|---|---|---|---|---|---|---|---|---|
| **natural** | | | | | | **volume-matched** | | | | |
| 1 | 58 | 88.4 | 23.83 mm | 0.2849 | | 1 | 58 | 88.4 | 23.83 mm | 0.2849 |
| 2 | 116 | **91.7** | 22.01 | 0.1938 | | 2 | 58 | 90.5 | 22.09 | 0.2310 |
| 3 | 174 | 91.5 | 21.40 | 0.1306 | | 3 | 58 | 91.3 | 22.26 | 0.1053 |
| 4 | 232 | **91.7** | **21.43** | **0.0810** | | 4 | 58 | **91.6** | **21.50** | **0.1032** |
| | | *(demonstration 93.4)* | | | | | | | | |

**⚑ AND THE k-NN TRACKS IT THE WHOLE WAY — so this curve is NOT a KMP result.** Carried here
because leaving it out is what would let the section be mis-cited:

| k | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| on-face, KMP − k-NN (`natural`) | +0.17 | +0.40 | **−0.52** | **−0.34** |
| on-face, KMP − k-NN (`volume_matched`) | +0.17 | +0.86 | +0.43 | **+1.72** |

Differences of −0.5 to +1.7 points on 290 takes, against a standing McNemar p = 0.122 (§69, §78).
**The accuracy half of §89 is a property of the commit-relative FRAMING plus the derived commit,
not of the estimator** — which is on-message for this project (*bet on the framing, not the
kernel*) but is a different claim and must be written as one. See §89.5.

*One direction worth logging without over-reading:* the KMP leads at **every** k in the
**volume-matched** arm (+0.17 / +0.86 / +0.43 / **+1.72**), i.e. when takes are scarce but bodies
are not. That is the mirror of §86 — a **global** map extracts more from a thin, diverse training
set than a local averager at k = 100, which needs neighbours. Four of four in the same direction,
but ~5 takes at the widest point. **A direction, not a separation.**

**⚑ IT SATURATES AT TWO BODIES.** Frozen bar: an asymptote is claimed only if the k = 3 → k = 4
step is smaller than the spread across draws at k = 3. Reported as the **magnitude**, as the bar
requires — step ÷ **within-fold** spread:

| | on-face | approach RMSE | eq.26 covariance |
|---|---|---|---|
| `natural` | **0.27** | **0.03** | **1.04** *(and monotone in k)* |
| `volume_matched` | **0.08** | 0.62 | **0.07** |

⚑ **The spread had to be re-drawn to make this readable, and that is §77's pattern again.** The
*pooled* sd across draws at k = 3 is **10.9 points**, which makes every step look saturated
trivially — but most of that spread is **which body is being tested** (D2_05 sits ~25 points below
the rest at every k), not which bodies train. The question "does one more body help?" is asked
with the test body **fixed**, so the null must be drawn with it fixed: the **within-fold** spread
is **0.95 points**, an order of magnitude tighter, and it is the number above. *The formula was
never wrong; the null was drawn from the wrong place.*

**⚑ BODIES BUY; TAKES DO NOT.** The two arms cross at k = 4, which is the comparison the design
exists for:

| going from | to | on-face | approach RMSE | eq.26 cov |
|---|---|---|---|---|
| **58 takes, 1 body** → **58 takes, 4 bodies** *(bodies, volume fixed)* | | **+3.19 pts** | **−2.33 mm** | **−0.182** |
| **58 takes, 4 bodies** → **232 takes, 4 bodies** *(4× the takes, bodies fixed)* | | +0.17 pts | −0.08 mm | −0.022 |

**Four bodies' worth of takes buys ~19× less on-face and ~30× less RMSE than four bodies do.**
Once the bodies are there, more takes per subject are nearly inert. **The recruitment axis is
people, not repetitions** — which is what this project has assumed since track C's person curve
and is now measured on a corpus where the controlled side carries variance.

⚑ **The covariance is the one channel still moving at k = 4 in the `natural` arm — and the
volume-matched arm shows that residual movement is VOLUME, not bodies** (`natural` step/spread
1.04 and monotone; `volume_matched` 0.07, flat from k = 3). So: **diversity cuts the model's
uncertainty 2.8× and then saturates at three bodies; extra takes keep trimming it slowly.**
Neither arm's *accuracy* moves after two.

**⚑ THE CURVE IS FLAT FOR A REASON THAT IS NOT "THE PROBLEM IS SOLVED", AND THE PER-FOLD LINES
SAY SO.** Four of five subjects are at 93–100 % from a **single** training body and cannot
improve; the fifth is at **64.2 → 71.8 → 70.3 → 67.2 %** — non-monotone inside its own scatter,
**not rescued by any number of bodies this corpus can supply.**

| held out | k=1 | k=2 | k=3 | k=4 |
|---|---|---|---|---|
| D2_01 | 97.0 | 95.1 | 96.6 | 100.0 |
| D2_02 | 89.2 | 98.6 | 98.3 | 96.6 |
| D2_03 | 94.0 | 94.0 | 93.1 | 96.6 |
| D2_04 | 97.4 | 99.1 | 99.1 | 98.3 |
| **D2_05** | **64.2** | **71.8** | **70.3** | **67.2** |

**So the honest statement is not "performance asymptotes at two subjects" but "the ceiling this
metric can reach is set by the corpus, and four of five bodies are already at it after one
training body; the fifth is limited by something more bodies did not fix."** The pooled plateau
of 91.7 % sits **1.7 points below the demonstration's own 93.4 %** — the model is at the corpus's
ceiling, not at a modelling limit.

⚑ **Scope, stated rather than left to be inferred: k is capped at 4 because LOSO holds one of
five bodies out. The curve constrains the shape up to four bodies and is SILENT past it.** An
extrapolation to eight or ten subjects is not licensed by this corpus. What the curve *does*
license is a prediction to test: **recruiting subjects 6–10 should move the covariance and the
coverage, and should not move the accuracy** — which is a falsifiable claim and a cheap one to
check on the first new body.

### 89.3 Which body measurement matters — and why n = 5 cannot say

Body geometry reaches a commit-relative model through exactly two channels: **where the commit
was placed** (the rule is `α · head_height`, so head height is *inside the geometry*, it has
simply moved from the model input to the offer placement), and **the shape of the fist trajectory
in that frame**. So the question is not whether the frame cancels the body — it is what the
uncancelled remainder costs. That decomposes into a chain with very different power at each step.

**A1 — does body geometry move queries off-support?** *Within subject, nothing body-related
does*: |ρ| ≤ 0.07 for head height, fist travel and standoff; the only within-subject mover is
`d_realized` at +0.167, which is a **design** variable, not a body. **Between subjects it does**,
but only in the right functional form:

* **|head height − corpus mean| → distance-to-support: ρ = +0.90** (exact p = 0.083, jackknife
  [+0.80, +1.00] — robust to dropping any body).
* **head height *linearly* → distance-to-support: ρ = +0.40** (p = 0.517, **fragile**).

⚑ **It is UNLIKENESS to the training set, not stature, that moves queries off-support** — which
is exactly what the architecture predicts, because distance-to-support is the task parameter
new-user-ness is supposed to dissolve into. A linear-in-stature test is the wrong null shape and
returns nothing.

**A2 — does distance-to-support predict error?** Yes, and smoothly. Within-subject blocked
(§23 guard 2): ρ = **+0.19** on approach RMSE, +0.14 on `frac_err`, **−0.15** on face margin —
consistent in direction, modest in size. The shape test is the quintile table:

| distance-to-support quintile | Q1 | Q2 | Q3 | Q4 | Q5 |
|---|---|---|---|---|---|
| median distance | 0.0032 | 0.0049 | 0.0071 | 0.0115 | **0.0243** |
| approach RMSE | 20.09 mm | 20.20 | 21.93 | 20.51 | **23.92** |
| on-face % | 96.6 | 100.0 | 98.3 | 89.7 | **74.1** |

**The whole cost is in the top quintile.** Contact is at 89.7–100 % across the first four and
falls to 74.1 % in the fifth. **Degradation with distance is smooth and back-loaded, not a step —
and it is the architecture's actual generalization claim**, now measured at take level across
bodies rather than at fold level across blocks.

**A3 — is there an identity cliff left over?** Fit approach RMSE on distance-to-support
(21.94 mm + 124.6 × distance) and take the per-subject mean residual:

| | D2_01 | D2_02 | D2_03 | D2_04 | D2_05 |
|---|---|---|---|---|---|
| residual after the support trend | −1.32 mm | −1.21 | **+4.51** | **−3.46** | +1.48 |

**Span 7.97 mm against a within-subject residual scatter of 10.18 mm → NO CLIFF**, by the
criterion frozen before the run. **A body costs no more than its queries being off-support.**
This is the strongest form of §72's finding 1 the corpus can produce, and it is the sentence the
whole architecture rests on: *new-user-ness has dissolved into a task parameter.*

**B — which per-subject covariate should be measured? ⚑ THE CORPUS CANNOT SAY, AND THE REASON IS
STRUCTURAL, NOT A POWER COMPLAINT.** Every candidate was tested with an **exact** permutation
test over all 120 orderings (an asymptotic p at n = 5 reports confident nonsense) plus a
**jackknife**, because at five points one body can carry an entire ordering — and D2_05 is
exactly the point most able to. Five orderings survive both:

| covariate → outcome | ρ | exact p | jackknife | |
|---|---|---|---|---|
| head height → on-face % | **−0.90** | 0.083 | [−1.00, −0.80] | robust |
| \|head height − mean\| → distance-to-support | **+0.90** | 0.083 | [+0.80, +1.00] | robust |
| \|head height − mean\| → **demonstration** on-face % | **−0.90** | 0.083 | [−1.00, −0.80] | robust |
| own α (preferred bump height) → distance-to-support | −0.90 | 0.083 | [−1.00, −0.80] | robust |
| own α → **demonstration** on-face % | +0.90 | 0.083 | [+0.80, +1.00] | robust |

**Nothing reaches the floor.** At n = 5 the tightest two-sided exact p available is 2/120 =
**0.017**, and the best ordering here returns **0.083**. But the fatal problem is not p:

⚑ **The covariates are rank-collinear — max |ρ| between them is 0.90, so they are the SAME
ordering.** Attributing an effect to head height rather than to preferred bump height or to
commit-height residual is a coin flip. **Identification needs bodies that break the collinearity,
not a better test.**

⚑ **And the demonstration control settles the direction that matters.** The demonstration is not
fitted, so any covariate that orders *it* is ordering the **corpus** — commit placement,
protocol, the subject's own bump — and not the estimator. Head height orders the model at
ρ = −0.90 (robust) but the **de-tautologised** target (model on-face **minus** demonstration
on-face, §23 guard 1) at only **ρ = −0.40, fragile, jackknife [−1.00, +0.20]**. **So the corpus
cannot separate "the model is worse on tall bodies" from "this corpus is harder on tall bodies".**
The per-subject de-tautologised values are +3.45 / +6.90 / −1.72 / +3.45 / **−20.69** — one body
carries the whole thing.

**⚑ WHAT THIS MEANS FOR THE CAPTURE, WHICH IS THE ACTIONABLE PART.**

1. **Do not add a body measurement to the model.** D2-9 #7 is untouched and A1–A3 say why: within
   subject, no body covariate predicts anything, and between subjects the residual is already
   fully accounted for by distance-to-support. There is nothing left for a covariate to explain.
2. **Body measurements remain worth taking — for RECRUITMENT and ATTRIBUTION, which is what
   `functional_reach_mean` was always for.** The instrument that would identify them is more
   bodies chosen to **break the stature/preferred-height collinearity** — e.g. a tall subject with
   a low preferred bump height. Recruiting on stature alone will reproduce the same confound at
   n = 10.
3. ⚑ **The one covariate independently identified as load-bearing is exactly the one this corpus
   cannot test.** `functional_reach_mean` is **BLOCKED at the export** (§65), and §22 found reach
   *shape* to be **orthogonal to stature** — a subject at median stature failed by a reach-shape
   anomaly no anthropometric scalar predicted. **Head height must not be substituted for it: the
   proxy would manufacture a null.** The calibration re-export (open item 5) is therefore not
   housekeeping — it is the missing arm of this analysis.
4. **The commit rule, not the estimator, is where the tall-body loss lives.** Both the model's and
   the demonstration's D2_05 misses are ~+27 to +29 mm **high** on a face only ±25 mm tall, and
   §80 reached the same conclusion from the miss counts: **every miss is vertical**. That points
   at α's functional form (D2-6), which is a **capture-side** decision this workspace reports and
   does not patch.

### 89.4 What this does and does not license

**Does:** an unseen body costs **+0.52 mm on average** against a volume-matched control, with no
identity cliff at take level (span 7.97 mm < scatter 10.18 mm); the model's **uncertainty rises
where the body is unlike the training set**; accuracy **saturates at two bodies** and the
recruitment gain is in **bodies, not takes** (~19–30× on the metrics that move); the residual
error is **not coverage-limited**, so more subjects will buy calibration and coverage rather than
millimetres.

**Does not:** *"the KMP generalizes to unseen users."* **Five bodies is where LOSO becomes
possible, eight to ten is where it becomes a claim** — that has been the standing scope since the
corpus was recorded and none of the above changes it. The curve is silent past four training
bodies; the covariate question is unidentified; D2_05's failure is confounded between stature and
its commit rule; and **§78 still binds — these are offline proxies for fidelity to a July
demonstration, and the object is a robot that meets a stranger's fist in a way that works for
them.**

### 89.5 What kind of contribution this is — and the two ways it will be mis-cited

Recorded because the numbers above are more citable than they are self-explaining, and the two
readings that fit them best are both wrong.

**⚑ MIS-CITATION 1: "the KMP generalizes across bodies."** It does not say that, because **a k-NN
at k = 100 tracks it at every point on the curve** (−0.5 to +1.7 points, McNemar p = 0.122) and
matches it fold-for-fold in §69. What §89.1–89.3 establish is that **a reactive map queried in a
commit-relative frame, with the commit derived per person, transfers across bodies with no
identity cliff** — a result about the **framing and the seam**, which is what this project has bet
on since track A's invariant 7 (*bet on the framing, not the kernel*). That is a real and
defensible contribution. It is not an estimator result and must not be written as one; the k-NN
column is in this workspace's own tables and a reader will find it.

**The KMP-specific cross-user finding is the COVARIANCE, and it is in the same tables.** eq.26
rises **2.63×** on the shortest body and **5.31×** on the tallest, ordered with distance-to-support
— and §70 already showed eq.26 **never drops below amplification 1** on any fold while **both**
k-NN uncertainty proxies do. So the sentence the corpus supports is: *on an unfamiliar body the
map's accuracy is matched by a simpler estimator, and its **self-knowledge** is not.* That is
§76's rank 3 and §78's decision rule, now measured across bodies rather than across blocks, and it
is the half of §89 that is about the KMP.

**⚑ MIS-CITATION 2: "it saturates at two bodies, so recruitment is done."** This is the most
over-readable number in the section and it inverts the actual finding. The curve is flat because
**four of five subjects are at 93–100 % from a *single* training body** — they were never the
stressor — **and the fifth is never rescued** (D2_05: 64.2 → 71.8 → 70.3 → 67.2). The project's own
standing rule applies verbatim: *absence of a stressor plus failure on the one real stressor is
not a generalization result* (written for the eBIP handover and for track C's near-delta corpus;
it binds here too). **Quote the saturation only with D2_05 attached**, or it reads as *"we have
enough subjects"* when the data says *"the one body that matters was not fixed by more bodies."*

**What is genuinely new here, stated as narrowly as it should be quoted:**

1. **No identity cliff, at take level, across bodies** — residual span 7.97 mm against a
   within-subject scatter of 10.18 mm, after removing the distance-to-support trend. This is the
   architecture's central claim and the strongest form of it the corpus can produce. It is also
   the one result here that a simpler estimator matching the KMP does **not** weaken, because the
   claim is about the frame.
2. **The recruitment axis is measured, not argued** — bodies buy ~19–31× what takes buy. Track C
   asserted this from a flattening curve; D2 separates diversity from volume with the
   volume-matched arm and puts a ratio on it.
3. **Calibrated competence transfers across bodies** — the uncertainty rises exactly on the two
   stature extremes, with the support distance, and only for the KMP.
4. **A falsifiable prediction, cheap to test on subject 6** — coverage and covariance move,
   accuracy does not. If accuracy moves, the plateau was a five-body artifact and this section is
   wrong. **Run the curve again at n = 6 before writing any of it up as settled.**

**And what remains the ceiling on all of it: n = 5.** Five bodies is where LOSO becomes possible.
The curve is silent past four training bodies, the covariate question is unidentified by
collinearity rather than by noise, and D2_05's failure is confounded between stature and its
commit rule. **§78 binds throughout — these are offline proxies for fidelity to a July
demonstration, and the object is a robot that meets a stranger's fist in a way that works for
them.**

### 89.6 Is the plateau a five-body artifact? — the corpus jackknife ⚑ §89.5's warning is now PRICED

§89.5 argued the k = 2 plateau is flattered by four subjects who were never the stressor. That was
an argument. **This measures it.** `experiments/d2_ntrain_curve_jackknife.py` →
`notes/d2/ntrain_curve_jackknife.json`, 140 fits, thresholds frozen before the run.

**First, the correction this section exists because of.** §89.5 proposed *"run the curve again at
n = 6"* and called it cheap. **The compute is cheap; the sixth body is not.** The corpus on disk is
five subjects and a sixth is a recording session in the capture workspace — this workspace is
offline by design. **The n = 6 prediction stands untested and is not testable here.** What *is*
available is a jackknife on the corpus: drop each body, rebuild the entire curve over the
remaining four (LOSO within them, k = 1..3), and ask whether the plateau depends on which bodies
you happen to have.

| body dropped | k=1 | k=2 | k=3 | rise k1→k3 | step k2→k3 | within-fold sd | step ÷ sd | shape |
|---|---|---|---|---|---|---|---|---|
| D2_01 | 85.1 % | 89.2 | 89.7 | +4.6 | +0.43 | 3.05 | 0.14 | stable |
| D2_02 | 87.2 | 90.5 | 89.2 | +2.0 | −1.29 | 3.57 | 0.36 | stable |
| D2_03 | 89.5 | 93.7 | 91.4 | +1.9 | **−2.30** | 1.89 | **1.21** | **not stable** |
| D2_04 | 84.5 | 88.6 | 90.1 | +5.6 | +1.44 | 4.22 | 0.34 | stable |
| **D2_05** | **95.5** | **96.6** | **97.0** | **+1.4** | +0.43 | 1.35 | 0.32 | stable |

**⚑ THE SHAPE IS ROBUST; THE LEVEL IS NOT, AND THE DIFFERENCE IS THE WHOLE FINDING.**

**Shape — robust.** Four of five sub-corpora flatten by k = 2 with the k = 2 → k = 3 step well
inside their own within-fold spread. The one exception (drop D2_03) steps **−2.30 points, i.e.
downward**, so it is *not* evidence that the curve is still rising — it is non-monotonicity at
n = 3 training bodies. **No four-body sub-corpus shows a curve still climbing at k = 3.**

**Level — not robust, and one body carries it.** The k = 3 plateau spans **7.76 points** across
sub-corpora. **Dropping D2_05 puts the curve at 97.0 %**, against 89.2–91.4 % for every other
drop — and it rises only **+1.4 points from one training body to three**, the flattest curve in
the set. ⚑ **So the pooled 91.7 % is four easy bodies sitting near 97 % plus one at 67 %, and
§89.5's claim is now a measurement rather than an argument: among mutually similar bodies a
SINGLE training body already reaches 95.5 %.** The cross-user question does not live in the mean;
it lives entirely in D2_05.

**And the free one-step check points the same way.** Does the full curve's k = 1..3 predict its own
k = 4? Two extrapolators, both declared before looking: continuing the **last step** predicts
91.21 against an observed 91.72 — error **+0.52**, inside the 0.95 within-fold spread. Continuing
the **mean step** predicts 93.02 — error **−1.29**, *outside* it. ⚑ **Extrapolating the early rise
OVER-predicts.** The frozen conjunction (both within) therefore **fails** on the `natural` arm and
passes on `volume_matched`; recorded as failed rather than re-specified. The direction matters
more than the verdict: **naive optimism about what more bodies buy is precisely the error this
curve punishes.**

**⚑ WHAT THIS STILL CANNOT DO, stated because the result is the kind that invites over-reading in
the other direction.** Every sub-corpus here is **smaller** than the real one, so the jackknife
bounds the plateau's dependence on corpus composition **downward only**. A four-body curve that
flattens is consistent with a real plateau *and* with a plateau that breaks at k = 5. **It is not
evidence that the curve stays flat at five, six or ten bodies.**

**Net effect on §89.** Nothing in §89.1–89.4 moves. §89.5's second mis-citation warning is
**strengthened and quantified**: quoting "saturates at two bodies" without D2_05 attached now
misstates a measured 7.76-point spread, not merely an intuition. And the recruitment implication
sharpens — **subjects 6–10 are worth recruiting for the bodies that are UNLIKE the corpus, not for
more of the ones already at 97 %.**

---

---

---

## 90. W8 — THE WITHIN-D2 FRAME ABLATION ⚑ contribution 1 becomes a measurement, and it localises on the OUTPUT side

**Why this exists.** Eric, 2026-08-18: contribution 1 — *the commit-relative framing is what
enables cross-user transfer* — was **asserted from a different corpus**. The one within-project
number touching it, standoff cancellation **141.5 → 36.9 mm**, is a **D1↔D2** comparison and is
confounded with subjects, commit rule, coverage, take count and take duration. **The frame had
never been varied with everything else held fixed.** This is that run: same corpus, same folds,
same §57 gate, same input spec, same frozen hyperparameters — only the frame changes.

| | artifact | scale | status |
|---|---|---|---|
| **90.1** | `experiments/features_d2_frames.py` — three frames, independent in/out | 290 takes gated | **NEW** |
| **90.2** | `experiments/d2_frame_ablation.py` → `notes/d2/frame_ablation.json` | **594 fits** (18 arms × 33 folds) | **NEW** |
| | model-free half: standoff-by-frame + target-dispersion-by-frame | 30 P-cell / 290 takes | **NEW, and the more robust half** |

**Design.** The **full 3×3 input × output grid** — because input frame and output frame are
independent choices (D2-9 #4) and varying them silently together is how a frame result becomes
uninterpretable — plus **F2b** (`origin` input *plus the commit pose as three extra input
dimensions*) at each output frame. Three conditions: `loso` (body unseen), `control`
(volume-matched, same seed and construction as `d2_loso`), `within` (5-fold inside one body).
Sensitivities: fixed bandwidth, and a velocity channel anchored on each frame's own origin.

**⚑ THE F1 GATE PASSES 20/20, PER FOLD.** `commit→commit` reproduces `loso.json` approach RMSE
(ungated) and `prop_face.json` on-face % (gated, plus the `demo` and `hold` rows) to the digit on
every fold. Checked **per fold, not pooled** — a pooled agreement can hide two folds cancelling,
which is §77's pattern and has fired twice on this corpus already. The frame machinery is gated
separately: registration recovered exactly, cross-body round-trip and un-framing round-trip both
**0.0000 µm** over all 290 takes and all nine (in, out) pairs. That exactness is what licenses
comparing arms at all — RMSE differences are then model differences, not coordinate differences.

### 90.1 The result: the OUTPUT frame is what matters, by 14×

Every arm is un-framed to base and re-expressed as displacement-from-commit before scoring, so
`frac_err`'s commit-and-hold denominator is identical everywhere. **Paired per fold**, because
every arm sees the same folds and fold difficulty cancels — §89.2's lesson, and it is what makes
these readable despite a control-draw spread of **0.98–16.8 mm** across arms (0.98 mm on
`commit→commit`, rising with the output frame's error — the badly-framed arms are noisy as
well as wrong, which is itself consistent with the mechanism in 90.2).

| arm | appr mm | frac_err | pos@c | id cost | d_sup R | cov R | worse than F1 on |
|---|---|---|---|---|---|---|---|
| **`commit→commit`** (shipped) | **21.4** | **0.332** | **26.6** | **+0.65** | 1.65 | 2.35 | — |
| `origin+c→commit` (F2b) | 22.3 | 0.342 | 28.0 | +1.77 | 2.08 | 3.73 | **3/5** (+0.85) |
| `origin→commit` | 23.8 | 0.372 | 32.3 | +0.63 | 3.62 | 3.06 | **4/5** (+2.34) |
| `base→commit` | 24.5 | 0.394 | 31.2 | +1.55 | 6.40 | 15.31 | **5/5** (+3.11) |
| `origin+c→origin` | 29.5 | 0.479 | 40.4 | +4.97 | 2.08 | 3.66 | 5/5 (+8.1) |
| `origin→origin` | 50.5 | 0.811 | 43.0 | +8.29 | 3.62 | 2.04 | 5/5 (+29.0) |
| `base→base` | 52.2 | 0.895 | 42.3 | +9.02 | 6.40 | 6.16 | 5/5 (+30.8) |
| `origin→base` | 66.1 | 1.129 | 63.2 | +13.47 | 3.62 | 1.91 | 5/5 (+44.7) |
| `base→origin` | 71.7 | 1.165 | 73.8 | +20.00 | 6.40 | 6.03 | 5/5 (+50.3) |
| `commit→base` | 73.0 | 1.215 | 71.7 | +6.24 | 1.65 | 1.61 | 5/5 (+51.5) |
| `commit→origin` | 80.5 | 1.301 | 84.9 | +14.31 | 1.65 | 1.63 | 5/5 (+59.1) |

**Mean approach RMSE by OUTPUT frame** (averaged over inputs): `commit` **23.2**, `base` 63.8,
`origin` 67.6 → **spread 44.3 mm**.
**By INPUT frame, output held commit-relative:** `commit` **21.4**, `origin` 23.8, `base` 24.5 →
**spread 3.1 mm**.

> ⚑ **The output frame is worth 14× the input frame.** This is **track C §25 replicated within
> D2** (input-only +14.9 mm, *hurts*; output-only −24.1 mm) — and it removes the caveat that
> weakens the track-C version, whose CA reference was **pinned**. D2's commit is genuinely
> body-derived. **The general principle earned on track C — *spend frame quality on the OUTPUT
> side first* — now has a second, independent confirmation on a corpus built to test it.**

### 90.2 Mechanism: support and error are DIFFERENT axes, and the output frame is why

**Distance-to-support is a pure function of the INPUT frame** — identical to the digit across all
three output frames for a given input (1.65 / 3.62 / 6.40 for commit / origin / base). Error is a
function of the **output** frame. So the pre-registered mechanism prediction 4 (*the ranking
appears in support before it appears in error*) is not so much confirmed as **refined into
something sharper**:

> **The input frame decides how far off-support the queries land. The output frame decides what
> being off-support costs.**

And the cost is small when the output frame is right. `base→commit` sits **6.4× further
off-support** than the control and its eq.26 covariance rises **15.3×** — the model is loudly
aware it is out of its depth — yet its identity cost is **+1.55 mm**.

**⚑ The reason is in the estimator, and it was found by reading it rather than by fitting.**
`KMP.predict_mean` is `k @ Kinv @ Y`; off-support the Gaussian kernel row `k → 0`, so **the
prediction decays to the OUTPUT FRAME'S ORIGIN**. With a commit-relative output that origin is
*zero correction* — **"stay at the offer", which is exactly the `hold` baseline and the safest
available fallback**. With a `base` output it is the **robot's own base**; with `origin`, the
person's floor point. So the commit-relative output frame is not a re-parameterisation: **it makes
the estimator's off-support failure mode benign.** That is a far stronger and more articulable
claim than "it cancels stance", it is pre-registered as prediction 5, and the covariance/identity
-cost dissociation above is its signature.

### 90.3 F2b — on the INPUT side it is the commit as INFORMATION, not as a frame

`origin→commit` 23.8 → `origin+c→commit` **22.3** (worse than F1 on 3/5 folds, +0.85 mm), against
F1's 21.4. **Adding the commit pose as three constant input dimensions recovers ~60 % of the
input-side gap.** On the output side F2b helps far more in absolute terms (`origin→origin` 50.5 →
`origin+c→origin` 29.5) but **never recovers F1**, because the output frame's origin is the thing
doing the work and no input dimension can supply it.

⚑ **One caution that must travel with it:** F2b's identity cost is *higher* than plain `origin`
(+1.77 vs +0.63) even though its absolute error is lower. The commit-pose dimensions carry body
information, which helps within the corpus and transfers slightly worse. **Do not present F2b as a
free improvement.**

### 90.4 Transfer, or just accuracy? ⚑ the two sides answer differently

| arm | within (1 body) | control (volume-matched) | loso | id cost |
|---|---|---|---|---|
| `commit→commit` | **18.8** | 20.8 | 21.4 | **+0.65** |
| `origin→commit` | 22.8 | 23.1 | 23.8 | +0.63 |
| `base→commit` | 22.5 | 23.0 | 24.5 | +1.55 |
| `origin→origin` | 36.1 | 42.2 | 50.5 | +8.29 |
| `base→base` | 38.8 | 43.2 | 52.2 | +9.02 |

⚠ `within` trains on ~46 takes against 232, so it is **not** volume-matched; the clean cross-user
contrast is `id cost = loso − control`.

> **On the INPUT side the frame buys ACCURACY, not TRANSFER.** Identity costs are +0.65 / +0.63 /
> +1.55 — flat, and inside the control-draw spread (0.98–4.01 mm). The commit input frame is
> better at every condition *including within a single body*, which is a real result but is **not
> a cross-user result**.
> **On the OUTPUT side it buys both.** Identity costs go +0.65 → +8.29 / +9.02 / +20.00, an order
> of magnitude outside the noise floor.

**This is the sentence the write-up needs, and it is more precise than the one it replaces:** the
commit-relative framing's cross-user contribution is carried by the **output** frame; the input
frame contributes accuracy that is largely present within a single body too.

### 90.5 The model-free half — and it separates two mechanisms that were being argued as one

Neither of these fits anything. Both are properties of the *target*, computed before an estimator
exists, which makes them the more robust half of this section.

**(a) What each frame cancels — D1's 141.5 mm statistic, recomputed in three frames on the same 30
P-cell takes.** Both §23 guards apply. The `commit` row reproduces `standoff_cancellation.json`
(36.9 mm) and the `base` row its absolute-contact control (197.3 mm) — two free gates.

| frame | mm per 231 mm stance shift | CI95 | within-level scatter |
|---|---|---|---|
| `commit` | 36.9 | [22.7, 52.8] | 28.9 |
| `origin` | **24.5** | [3.3, 50.4] | 39.2 |
| `base` | 197.3 | [185.1, 208.6] | 81.5 |
| *D1, PRESET commit* | *141.5* | | *24.7–37.0* |

⚑ **PRE-REGISTERED PREDICTION 2 IS FALSIFIED, and recorded as such.** `origin` was predicted to sit
*between* `commit` and `base`. It does not — it cancels standoff **at least as well as `commit`**.
On reflection this is obvious and should have been predicted: **both frames anchor on the torso**,
`origin` directly and `commit` through the derivation rule, so both cancel stance by construction.
The CIs overlap heavily at n = 30, so the honest reading is **"`commit` and `origin` are
indistinguishable on standoff; `base` is not"**.

**(b) Does the frame normalise BODIES?** Ratio of between-subject to within-subject dispersion of
the target. Dimensionless, therefore — unlike distance-to-support — genuinely comparable across
frames. ~1 means the frame leaves identity in the quantity the model must produce.

| frame | between-subject sd | within-subject sd | **ratio** |
|---|---|---|---|
| `commit` | 11.3 mm | 34.7 mm | **0.32** |
| `origin` | 52.6 mm | 57.8 mm | **0.91** |
| `base` | 41.5 mm | 61.0 mm | 0.68 |

> ⚑ **CANCELLING STANCE AND NORMALISING BODIES ARE DIFFERENT PROPERTIES, AND ONLY THE COMMIT FRAME
> DOES BOTH.** In the commit frame, between-subject spread is **three times smaller** than
> within-subject spread — bodies are very nearly indistinguishable in the quantity the model must
> produce. In the `origin` frame they are not, and **`origin` is the WORST of the three — worse
> than no normalisation at all.** That is track C §25's mechanism, reproduced on D2: a
> person-anchored frame re-expresses a world-stereotyped output through five per-person frames and
> **manufactures cross-person variance that is not physically there.**

This is the cleanest statement of contribution 1 the corpus can produce, and it owes nothing to an
estimator, a fold structure or a hyperparameter. **It also explains 90.1**: the output frame
dominates because the output frame is where body identity either is or is not removed.

### 90.6 ⚑ METHOD FINDING — `on-face %` CANNOT RANK FRAMES (§77, instance 15)

`base→base` posts the **highest on-face % in the grid — 96.6 %** — above the shipped arm's 91.7
and above **the demonstration's own 93.4**, while being **52.2 mm** on approach RMSE against the
shipped 21.4. On D2_05, the fold nothing rescues, it scores **94.8 %** against the demonstration's
87.9.

**Diagnosis, and it is decisive:** its `reach %` is **23.8** against the demonstration's 75.9, so
on ~76 % of takes it is scored at **minimum gap** rather than at a plane crossing — and there it
sits vertically **dead-centre (2.1 mm)** because it predicts near the **mean EE position**.
`on-face %` is a **placement** test and is blind to along-axis shortfall by construction (§86's
"blind to how the landing was reached", §87's `along_mm`), **and the frames differ mainly ALONG the
closing axis.**

> **CONSEQUENCE: `on-face %` must not be used to rank frames.** W8's headline metrics are approach
> RMSE, `frac_err` and `pos@contact`. Wherever on-face appears it travels with `reach %` attached.
> **This is the zero-correction hazard arriving inside the contact metric** — the landing test
> rewards in-plane regression to the mean, and would have produced a confidently wrong ranking.
> Nothing in §80–§88 moves: on-face remains correct for the question it was built for (did the
> face and the fist meet, on arms that all reach), and D2's shipped arms all reach at comparable
> rates. It fails only when arms differ in *whether they arrive*, which is new to W8.

**A second harness finding, same shape.** `d2_deadband.apply_variant` implements the §57 gate as
`pred * armed` — multiply by zero until the closing speed fires. Zero means "stay at commit" **only
in the commit frame**; in a `base` output frame it commands the arm into its own base throughout
the hold. Reusing it would have made every `base`-output arm fail for a reason with nothing to do
with the frame. `d2_frame_ablation.apply_gate` holds **the commit pose expressed in the output
frame** and provably reduces to the shipped one when that frame is commit-relative — which is what
the 20/20 F1 gate confirms. **General rule: a baseline or a suppression rule that encodes "do
nothing" as a literal zero is frame-dependent, and silently wrong the moment the frame changes.**

### 90.7 Sensitivities, and what this cannot establish

**Fixed bandwidth changes nothing material** — `commit` 21.4 → 21.4, `origin` 50.5 → 50.6, `base`
52.2 → 52.4. ⚑ Note the work order's trap is stated the wrong way round: `fit_reactive_kmp` leaves
`kh=None`, which sets the bandwidth from a **per-fit median heuristic**, so the *shipped* behaviour
is already per-arm-scaled — the arm to quote. The fixed arm is the extra one, and **the ranking is
not a bandwidth artifact.**

**The `vel:own` arm on `origin` is degenerate and is not a frame result** — anchoring closing speed
on the person's own origin makes the fist *open* rather than close, so the §57 gate barely arms and
the arm is largely the `hold` baseline. Reported, not read.

**CANNOT: separate the frame from the derived commit.** On D2 they are the same mechanism — the
frame is anchored *on* the derived commit pose. Separating them needs a preset-commit arm, and D1
is the only such corpus, which reintroduces exactly the corpus confound this ablation exists to
remove. **State this in the write-up rather than let a reviewer find it.**

**CANNOT: close open item 23 (facing / yaw cancellation).** Between-subject torso yaw spans only
**~7°** on D2 and within-subject sd is 2–3°, so `origin`'s yaw cancellation has almost nothing to
cancel; what separates `origin` from `base` here is overwhelmingly floor-**position** anchoring.
Yaw cancellation remains untested **on two corpora**.

**CANNOT** say anything about frames not tested, about transfer to the handover track, or about
n > 5 bodies. The P-cell arm is **30 takes and underpowered**; a direction and an interval, not a
coefficient. **This is beyond W1–W7, so the exploratory label travels with every number.**

---

---

---

## 91. W9 — THE k-NN THROUGH THE §57 GATE ⚑ the behavioural case is withdrawn; the estimator case is now calibrated uncertainty ALONE

**Why this exists.** §75 corrected §69 by scoring the **gated** KMP — and left the k-NN
**ungated**. The §57 gate reads only the **input** closing speed and never touches the model's
output, so it wraps a k-NN, a lookup table or a GP identically. **The comparison therefore scored
one arm in its deployment configuration and the other in a configuration nobody would deploy** —
§75's own rule applied in one direction only. It is the first thing a reviewer says, and it is a
post-hoc mask on cached predictions, not a refit.

| | artifact | cost | status |
|---|---|---|---|
| **91.1** | `experiments/d2_w9_gated_knn.py` → `notes/d2/w9_gated_knn.json` | post-hoc mask, **no refit** | **NEW** |
| **91.2** | same script, part B — k-NN swept over `k`, jerk + accuracy together | KD-tree only, **no KMP fitted** | **NEW** |

**Two reproduction gates, both PASS** (§88's pattern — *any cached re-analysis runs behind a
reproduction gate*): the **ungated** creep / launch / late / RMSE recomputed from the frozen
prediction cache reproduce `knn_full.json` (**12/12**), and the **ungated** jerk reproduces
`deployment_readiness.json` (**4/4**). Two further free checks fell out: applying the gate post-hoc
to `kmp_ungated` reproduces the cached `kmp_gated` arm exactly, and the demonstration's own creep
comes out at **2.18 mm**, inside §54's measured 1.2–2.7 mm hold.

### 91.1 The pre-registered uncomfortable outcome FIRES — and the reason is worse than expected

| arm | config | creep mm | launch ms | \|launch\| ms | late % | appr mm | pos@c |
|---|---|---|---|---|---|---|---|
| *demonstration* | — | *2.18* | *0.0* | *0.0* | *0.0* | — | — |
| `kmp` | ungated | 5.96 | −66.7 | 108.3 | 29.0 | 21.1 | 26.0 |
| **`kmp`** | **gated** | **0.00** | **−33.3** | **83.3** | 34.1 | 21.0 | 26.0 |
| `knn k=100` | ungated | 1.92 | −33.3 | 66.7 | 34.1 | 21.8 | 24.8 |
| **`knn k=100`** | **gated** | **0.00** | **−25.0** | **66.7** | 35.2 | 21.8 | 24.8 |
| `dist` | gated | **0.00** | −66.7 | 100.0 | 27.9 | 29.3 | 37.5 |

> ⚑ **CREEP → 0 IS A PROPERTY OF THE GATE, NOT OF ANY ESTIMATOR.** The gate holds the output at
> the commit until the input closing speed fires, so pre-launch creep is **zero by construction for
> every arm** — the KMP, the k-NN *and* `dist` all land on 0.00. §75's headline ("the gate takes
> creep 5.95 → **0.00 mm**, beating the k-NN's 1.92") compared a **gated** arm against an
> **ungated** one. Gated against gated, the metric is **non-discriminating in the deployment
> configuration** and cannot support a comparison at all.

**And launch timing does not rescue it.** Gated, the k-NN's signed launch error is **−25.0 ms**
against the KMP's −33.3, and its **|launch| is 66.7 ms against 83.3** — the k-NN is *better on
both*. ⚠ These are frame-quantised medians (§87: arrival Δt takes frame-period multiples on 97.7 %
of takes), so an 8.3 ms gap is two frames and **is not a separation either way**. The honest
reading is a **tie the KMP does not win**.

> **⚑ §75's "the KMP takes creep to 0.00 and ties on launch" IS WITHDRAWN as a comparison.** §75
> was right that gating improves the KMP and right to insist on scoring the deployment
> configuration; it was wrong to read a gated-vs-ungated difference as a win over the k-NN. **The
> KMP's only behavioural advantages outside smoothness are gone.** This was pre-registered as the
> uncomfortable outcome, with the ungated table already pointing at it, and it is recorded as
> fired.

### 91.2 The smoothness arm — ⚑ the grid was truncated, and it was doing the work

The claim under test was "**command smoothness 3–6× better than any k-NN**". Two problems, and the
second is the one that matters:

1. The jerk ratio is **monotone in `k`** while **`k=500` had the best approach RMSE of any arm**,
   so scoring smoothness at k=100 and accuracy at k=500 lets the competitor be represented by
   whichever setting is weaker on the axis in question.
2. ⚑ **The frozen grid used `k` up to 2000 for ACCURACY but only up to 500 for JERK.** The two axes
   of one comparison were drawn from **different grids**, and jerk was still falling at the jerk
   grid's endpoint. A Pareto computed on that is a **truncation**, whose extreme point is an
   artifact of where the grid stopped. §77's pattern in a new costume: not a wrong formula, a
   *configuration* drawn from the wrong place.

Extending the grid so the competitor gets its best shot (**declared as an extension**, k = 5000 /
10 000 / 20 000; gated throughout, jerk over the approach window):

| arm | jerk | × demo | appr mm |
|---|---|---|---|
| *demonstration* | *31.7* | *1.00* | — |
| **`kmp` (gated)** | **129.4** | **4.08** | **20.86** |
| `knn k=20` | 801.5 | 25.28 | 23.73 |
| `knn k=100` | 428.3 | 13.51 | 21.76 |
| `knn k=500` | 209.0 | 6.59 | **20.75** |
| **`knn k=2000`** | **115.4** | **3.64** | 20.94 |
| `knn k=5000` | 68.1 | 2.15 | 23.02 |
| `knn k=10000` | 40.4 | 1.27 | 25.18 |
| `knn k=20000` | 37.5 | 1.18 | 28.97 |

**Accuracy genuinely turns** (best at k=500, degrading to 29.0 mm by k=20 000), so the k-NN cannot
be made arbitrarily smooth for free — that much of the smoothness argument survives. But:

> ⚑ **THE KMP IS NOT STRICTLY DOMINATED, AND IT IS NOT SEPARATED EITHER.** `knn k=2000` is **11 %
> smoother** than the KMP while giving up **+0.08 mm** of approach RMSE — inside the **0.5 mm**
> control-draw noise floor (W8 measured 0.98 mm on this arm). The KMP is wedged between `k=500`
> (−0.11 mm, 62 % rougher) and `k=2000` (+0.08 mm, 11 % smoother) by margins it cannot be told
> apart from. **It sits ON a frontier the k-NN traces out by itself, not above it.** §78 decision
> rule 1 binds verbatim: *when offline numbers are comparable, do not decide on decimal places.*
>
> **"3–6× smoother than any k-NN" is WITHDRAWN as written.** At k=2000 the k-NN is ×3.64 against
> the KMP's ×4.08 — **smoother than the KMP**. The claim was true of the grid it was measured on
> and false of the grid the accuracy claim already used.

⚑ **And the fallback argument fails too.** One might hope the k-NN needs a *different* `k` per axis
— k=500 for accuracy, k=2000 for smoothness — leaving "one model, no per-axis tuning" as the KMP's
advantage. It does not: **`k=2000` alone matches or beats the KMP on both axes** within the noise
floor. That argument is not available.

### 91.3 What is left, and it is a narrower and more defensible case

Putting §89.5 and W9 together, arm by arm:

| axis | status after W9 |
|---|---|
| approach RMSE / on-face / placement | **matched** by a k-NN (§89.5, McNemar p = 0.122; §87 placement a tie) |
| hold creep | **non-discriminating** — a gate property, 0.00 for every arm |
| launch timing | **no separation**; gated, the k-NN is marginally better and both are frame-quantised |
| command smoothness | **not separated** — `k=2000` is smoother at equal accuracy |
| **calibrated uncertainty** | ⚑ **still KMP-only.** §70: eq.26 never drops below amplification 1 on any fold while **both** k-NN proxies do. §89.5: cov rises **2.63× / 5.31×** on the two stature extremes, i.e. exactly where the body is unlike the training set. §71: usable at **79.7 % detection / 10 % false alarms**. |

> **⚑ THE ESTIMATOR CASE NOW RESTS ON CALIBRATED UNCERTAINTY ALONE.** That is §76 rank 3, narrowed
> further than §75 anticipated, and it is the case to write. It is still a real case — *on an
> unfamiliar body the accuracy is matched by a simpler estimator; the self-knowledge is not* — and
> it is the one an unseen-user deployment actually needs. But it must be written as **one** claim,
> not four.

**This strengthens the paper rather than weakening it, and the reason is structural.** Every
behavioural advantage that dissolves under a fair comparison is an advantage that was never
carrying the contribution. What survives is **contribution 1 — the framing — which §90 has just
converted from an assertion into a measurement** (the output frame is worth 14× the input frame;
bodies are 3× less dispersed in the commit frame than within-subject scatter). **The project's own
standing bet, "bet on the framing, not the kernel", is now the position the evidence forces rather
than the position it started from.** §89.5's first mis-citation warning is upgraded accordingly:
the cross-user result is a result about the **commit-relative framing plus the derived commit**,
and the KMP-specific part of it is the **covariance**, full stop.

**Two method rules earned, both general:**

1. ⚑ **A suppression rule applied to one arm must be applied to every arm before any column is
   read.** A gate, deadband or filter that improves arm A is not evidence about arm A until arm B
   has it too — and if it improves every arm to the same value, the metric it targets is
   **non-discriminating** and must be retired from the comparison, not quoted.
2. ⚑ **When a comparison has two axes, both axes must be swept over the same grid.** Accuracy at
   k ≤ 2000 against smoothness at k ≤ 500 is not a Pareto frontier; it is two different
   experiments sharing an axis label. **Check the grid before reading the frontier — the endpoint
   is a choice, and here it was the whole result.**

---

---

---

## 92. W10 — TERMINAL CLOSING VELOCITY ⚑ the arm arrives ALREADY STOPPED, and it is a PHASE fault, not a weak map

**The question (Eric, 2026-08-19).** A fist bump is not a placement task that happens to end
in touch — **the impact is the point**. Every D2 metric to date scores *where* the EE ended up
(`pos@contact`, `place_mm`, `on-face %`) or *when* it got there (arrival `Δt`, `along_ms`).
**None asks how fast it was still moving when the fists met.** An arm that is perfectly placed
but already stopped delivers a dead bump: the human supplies the whole contact and the robot
reads as a target rather than a partner.

⚑ **This is a NEW METRIC, added past the declared budget by explicit request.** CURRENT FOCUS
says to add none. The corpus-fatigue clause therefore binds in full: arms, windows, thresholds
and six predictions were frozen into `experiments/d2_contact_velocity.py` before the run, and
**the exploratory label travels with every number below.** No refit — it runs off the frozen
prediction cache behind a reproduction gate, which **reproduces §87's `v_pred_mps` to
0.000e+00 m/s on all 290 takes** (identical grid, identical window, independent code path).

| | artifact | cost | status |
|---|---|---|---|
| **92.1** | `experiments/d2_contact_velocity.py` → `notes/d2/contact_velocity.json` | post-hoc, **no refit** | **NEW** |
| **92.2** | same script — the back-off diagnostic (own max extension vs `t*`) | same pass | **NEW** |

**Why §74 and §87 did not already answer it.** §74 reported a **`decel_ratio`** (`v_contact /
v_peak`) — demonstration 0.724, KMP 0.424 — which is **a ratio with no absolute-magnitude
companion**, the exact reading error §85 caught on D2_05's "4.0×". A ratio of 0.42 is equally
consistent with 0.20 m/s and 0.02 m/s into the meet, and those are different systems. §87
computes the closing-axis speed at `t*` but uses it only to *classify* takes `lag` vs `short`,
stating explicitly that it is "an observable of the prediction, not a yardstick for comparing
arms". **W10 supplies the magnitudes and turns the observable into a yardstick, which that
sentence warns against — so it never quotes the terminal speed alone.**

### The conflation guard, and why the pair is the metric

`v_star` is measured at **`t*`, the DEMONSTRATION's contact instant**, and the learned arms are
late and short (§87: `short_pct` 48.3 %). **A merely late arm scores a low `v_star` even if it
would have driven through contact a moment later** — §79's temporal/spatial conflation in new
clothes. So `v_star` is read against the arm's **own peak** closing speed `v_peak`, which is
timing-free, and the pair separates two diagnoses with different fixes:

* `v_peak` low → the map produces a **low-energy approach** (a magnitude fault);
* `v_peak` fine, `v_star` ≈ 0 → the arm **spends its speed too early and arrives stopped**
  (a **phase** fault).

Axis = demonstrated prop **+z** at `t*` (face normal, toward the human), so this is EE-vs-EE on
the same tracked point of the same rigid prop: **the fixture offset cancels exactly (§82) and
no contact-reference choice can move any number here.** Speed is always a least-squares slope
over a window, never a one-frame gradient (§74's lost result), with duplicate contact stamps
dropped and edge frames trimmed from the peak.

### The table — 100 ms window, LOSO, all 290 takes

| arm | `v_star` m/s | `v_peak` m/s | decel | ÷demo `v_star` | ÷demo `v_peak` | stalled % | retreating % | `v_star` at `t*`−25 ms |
|---|---|---|---|---|---|---|---|---|
| **demonstration** | **+0.160** | 0.216 | 0.862 | 1.00 | 1.00 | 13.4 | 10.7 | +0.180 |
| **kmp (gated)** | **+0.009** | 0.284 | 0.031 | **0.05** | **1.32** | **50.3** | **42.1** | +0.036 |
| kmp (ungated) | +0.009 | 0.283 | 0.033 | 0.05 | 1.31 | 50.3 | 42.1 | +0.036 |
| `knn k=100` | +0.025 | 0.349 | 0.078 | 0.16 | **1.62** | 44.8 | 37.2 | +0.078 |
| `dist` | −0.002 | 0.240 | −0.010 | −0.01 | 1.11 | **65.2** | 43.4 | +0.010 |
| `hold` | −0.000 | 0.000 | — | 0.00 | 0.00 | 100.0 | 0.0 | +0.000 |

**P1 passes exactly** — `hold` returns 0.000 on every fold, so the pipeline is sound.
**P2 passes** — the demonstration carries a real +0.160 m/s into the meet.
**P3 passes and is not the result** — every learned arm is slower, partly by the §87 lag.
⚑ **P4, the mechanism prediction, PASSES and is the finding.** The learned arms are **not**
short of speed: the KMP peaks at **1.32×** and the k-NN at **1.62×** the demonstration's own
peak. **They carry ample speed and spend it before the meet.** The deficit is **phase, not
magnitude** — and that is a different fix from "the map is too gentle".
**P5 passes** — `dist` is worst (65.2 % stalled): a separation-keyed lookup must decelerate as
separation closes, by construction.

### ⚑ The positional mechanism, measured rather than inferred

A negative commanded velocity at the meet is not a windowing artifact. Each arm's own maximum
extension along +z is reached **before** `t*`, and it then backs off:

| arm | back-off from own max at `t*` | p90 | takes backing off > 2 mm | net +z travel |
|---|---|---|---|---|
| demonstration | **0.00 mm** | 2.37 | **11.4 %** | 82.8 mm |
| **kmp (gated)** | **2.79 mm** | 18.44 | **55.2 %** | 64.3 mm |
| `knn k=100` | 5.47 mm | 21.48 | 62.8 % | 67.0 mm |
| `dist` | 3.26 mm | 15.29 | 63.1 % | 54.2 mm |

**The learned arms reach out, peak early, and are creeping backwards at the moment of contact
on more than half of takes.** The demonstration does not — its median back-off is exactly zero.
This reconciles with §87 rather than contradicting it: the arm is **short in position**
(`along_mm` −14.7 mm) *and* **reversing in velocity**, because it overshot its own trajectory's
timing rather than its extent.

### ⚑ How much this matters — the context that bounds it, and P6 FAILED

**P6 predicted the human would supply most of the meet, bounding how much the robot's terminal
velocity could matter. It is wrong, and is recorded as a failed prediction rather than
retro-fitted.** At `t*` the fist closes at **0.208 m/s** against the demonstration's EE at
**0.160 m/s** — a closing **rate** of 0.368 m/s of which **the robot supplies 44 %**.
*(Sign trap, caught on the first run: the axis points toward the human, so the EE closes at +z
and the fist at −z. Read unnegated it returns a confident "human retreating at −0.208 m/s" —
§77's pattern on an axis rather than on a null.)*

**So the robot's contribution to the impact is nearly half of it in the demonstration, and the
model withdraws essentially all of that.** This is the sharpest form yet of §78's rule: the
KMP's `on-face %` is 91.7 against the demonstration's 93.4 and its `place_mm` is a tie with the
k-NN — **the arm lands in the right place and arrives dead**, and no accuracy metric in the
corpus can see it. It joins hold creep, command smoothness and calibrated uncertainty as the
**fourth** real-world property found only because it was looked for.

### Robustness, and the one fold that breaks the pattern

* **The ~25 ms cross-stream ceiling (D2-5) does not overturn it.** Re-read at `t*`−25 ms the
  gap narrows but the ordering and the conclusion hold (KMP +0.036 vs demonstration +0.180).
* **Window sweep 50 / 100 / 150 ms** — KMP −0.018 / +0.009 / +0.038 against the demonstration's
  +0.143 / +0.160 / +0.170. **An order of magnitude at every window.** 50 ms is only 3 samples
  on the 60 Hz grid and is reported, not quoted.
* ⚑ **D2_05 is the ONLY fold where the KMP drives in** — `v_star` **+0.218 m/s**, 7 % stalled,
  against 57–71 % stalled on the other four. **It is also the fold with the worst `on-face %`
  (67.2, §89.1) and the one recorded under the different, constant-height commit rule.**
  Confounded exactly as §89 found it, and **this corpus cannot separate the two** — do not read
  it as "the constant-height rule fixes terminal velocity", but it is the first place that
  hypothesis has any signal at all and it is cheap to test at subjects 6–10.
* **`decel_ratio` here is 0.862 for the demonstration against §74's 0.724.** Not a
  contradiction: §74 uses 3-D speed on the `w` grid, W10 the closing-axis component on the `a`
  grid. **Different quantities with the same name — quote the grid with the ratio.**

### What this can and cannot establish

* **Can:** that the commanded trajectory arrives at the meet with ~5 % of the demonstrated
  closing speed while carrying 1.32× its peak; that the cause is phase and back-off, not a weak
  map; that no arm in the comparator set escapes it (**the k-NN is no better — §78 binds and
  this is not a separation**); and that the robot's share of the demonstrated closing rate is
  44 %, so what is being withdrawn is substantial.
* **Cannot: say anything about EXECUTED velocity.** These are **commanded** trajectories. What
  a compliant arm under position control actually does at contact is a hardware question,
  unmeasured, and sits in the same bucket as §71's unverified ×4.3 jerk. **Nothing here is an
  impact-force claim.**
* **Cannot** say what terminal velocity *feels* like a fist bump. That is a live-trial question
  (§78), and it is now a second reason — alongside positional tolerance — that the live run is
  the gating item.
* **Cannot** be scored past `t*`: the segment ends there, so "it would have driven through a
  moment later" is untestable on this corpus. That is precisely why `v_peak` is carried.

**Consequence, and it is a design one, not a scoring one.** The obvious fix is not a better
estimator — the k-NN is worse. It is either (a) **a terminal velocity term in the deployment
controller**, which is a seam decision and belongs with the DMP/KMP handover, or (b) **accepting
that the human's 0.208 m/s carries the bump** and saying so, which is defensible but retires
"the robot meets you" as a claim. ⚑ **Decide it against the live trial, not against this
table** — and put the question to the trial explicitly, because it is not one the participants
will volunteer.

**Method rule earned, and it is general:** ⚑ **a ratio metric hides the axis it was normalised
on.** §74's `decel_ratio` was correct, published, and read for four days as "the model
decelerates more than the demonstration" — when the truth is that the model *accelerates harder
and stops sooner*. §85 already said a ratio needs an absolute-magnitude companion; this is the
same rule biting on a different quantity. **Report the numerator and denominator, not only the
quotient.**

### 92.5 ⚑ AMENDMENT (2026-08-19) — two thirds of the demonstration's "stalled" takes are OPEN ITEM 20, and the contrast WIDENS

§92 reported the demonstration as stalled on **13.4 %** of takes and §93 checked that this was
not QC, not off-face and not one subject. It is none of those — **it is `notes/d2/OPEN_ITEMS.md`
item 20**, raised 2026-08-15 from the visualisation layer: on a minority of takes the
demonstrated EE peaks well before the inherited contact cut fires.

Recomputing item 20's own statistic here reproduces it **exactly — 26 / 290 = 9.0 %**, which is
a free reproduction gate on a number derived from a different pipeline. And the association is
total:

| | demonstration stalled | back-off > 2 mm |
|---|---|---|
| item-20 takes (n = 26) | **100.0 %** | 92.3 % |
| all others (n = 264) | **4.9 %** | 3.4 % |

**All 26 item-20 takes are stalled, and they are two thirds of the whole stalled population.**
Excluding them:

| arm | `v*` all | `v*` clean | stalled, all | **stalled, clean** |
|---|---|---|---|---|
| **demonstration** | +0.160 | +0.170 | 13.4 % | **4.9 %** |
| **kmp (gated)** | +0.009 | +0.017 | 50.3 % | **46.2 %** |
| `knn k=100` | +0.025 | +0.030 | 44.8 % | 42.4 % |
| `dist` | −0.002 | −0.003 | 65.2 % | 64.4 % |

⚑ **This strengthens §92 rather than qualifying it.** The demonstration's residual stall was
mostly an artifact of where the cut fires, so the true baseline is **cleaner** than reported —
the operator drives into contact on **95 %** of takes — while the model's stall barely moves.
**The gap goes from 13.4 vs 50.3 to 4.9 vs 46.2.**

**Item 20 is CLOSED by this**: its stated trigger was *"if D2_03 seg00 or the 26 behave
anomalously in any per-take statistic"*, and they do — but its parking reasons hold unchanged.
**Nothing is re-scored and no take is excluded from any frozen number.** The clean column is a
**diagnostic on the demonstration**, not a filtered result: §86's rule binds — *filtering the
test set is not a result* — and the models' own stalls are not caused by the cut.

---

---

---

## 93. W11 SCOPING PROBE — the demonstration does NOT stop, and the fault is in the OUTPUT parameterisation

**Two questions from Eric, 2026-08-19, both raised against §92.** First a correctness
challenge — *are the demonstrations also coming to a stop before contact? They should not be.*
Second a design question — *should a different input/output structure be investigated to better
match the demos on impact and speed?*

⚑ **This section is a SCOPING PROBE, not a result.** It scores **only the terminal 200 ms on
the closing axis** and says **nothing** about placement, smoothness, creep or eq.26 covariance —
the four properties any change to the output parameterisation would put at risk. It exists to
decide whether a work order is worth writing. **Do not quote it as a model comparison.**

| | artifact | cost | status |
|---|---|---|---|
| **93.1** | `experiments/d2_output_param_probe.py` → `notes/d2/output_param_probe.json` | cache only, **no KMP fitted** | **NEW** |

### 93.1 The correctness challenge — answered, and §92 survives it

**No. The demonstration does not stop, and the challenge was the right one to make:** had it
been stalling, §92 would have been measuring the **contact detector**, not the model.

Pooled median profile along the closing axis, relative to each arm's own position at `t*`:

| lag from `t*` | demonstration | kmp gated | knn | `dist` |
|---|---|---|---|---|
| −240 ms | −42.4 mm | −22.6 | −25.9 | −11.5 |
| −160 ms | −27.5 mm | −8.3 | −13.8 | −2.5 |
| −80 ms | **−12.5 mm** | −0.9 | −1.8 | +0.3 |
| −40 ms | −5.7 mm | **+0.6** | +0.3 | +0.2 |

⚑ **The demonstration advances 12.5 mm in its final 80 ms and is still moving into the frame
the detector fires on. The models are flat from ~150 ms out**, and the KMP is marginally
*behind* its own maximum by −40 ms. Separation over the same window runs 25.9 → −0.6 mm.

**Three checks that the stalled 13.4 % of demonstration takes are not an artifact:** they are
**not** QC rejects (13.6 % stalled among admitted vs 12.1 % among rejected — §86's gate does not
sort on this), **not** takes where the demonstration missed the face (14.0 % on-face vs 5.3 %
off-face, i.e. the wrong direction), and **not** concentrated in one subject (D2_02 and D2_03 sit
at 24 %, D2_05 at 0 %). **80 % of demonstration takes are still closing at ≥ 0.05 m/s.**

> ⚑ **One precision correction to §92, and it matters for how the number is quoted.** `v_star` is
> a least-squares slope over the final **100 ms**, so it is an *average over the approach into
> contact*, **not the instantaneous velocity at the contact sample**. Measured over the final
> 40 ms the closing rate is 0.221 m/s against 0.388 m/s over 100 ms — there **is** genuine
> terminal deceleration, as there must be near a closest-approach detection. **The demonstration
> is decelerating into contact and still arriving with substantial speed; those are compatible.**
> The §92 comparison is unaffected — the same estimator is applied to every arm — but "closing at
> 0.160 m/s at contact" should read "**averaged over the final 100 ms**".

### 93.2 Is the terminal speed recoverable from the input the model already has? ⚑ YES

The §68 move — **audit the bound before blaming the estimator.** Terminal frames binned on the
model's own input `[|sep|, closing]`, within-bin variance of the demonstrated velocity:

* variance explained by the input: **39.4 %** — most of the take-to-take scatter is *not*
  predictable, and the irreducible sd for **any** stateless map on this input is **0.075 m/s**;
* but the **conditional mean is +0.153 m/s — the demonstrated value.**

⚑ **So the input spec is NOT the bottleneck.** A map on `[sep, closing]` can produce the right
terminal speed *on average*; the shipped KMP returns **+0.009**. **Any proposal to add input
channels has to beat that finding first** — and it also means §90's framing contribution and
§62's rate bound are untouched by whatever is done here.

### 93.3 Where it goes — and boundary bias is FALSIFIED

Input, estimator (k-NN k=100) and training window held identical; **only the output
parameterisation varies.** LOSO, terminal velocity in m/s:

| fold | demonstration | **position** output, differentiated | **velocity** output | local-*linear* |
|---|---|---|---|---|
| D2_01 | +0.184 | −0.004 | +0.106 | +0.100 |
| D2_02 | +0.171 | +0.137 | +0.190 | +0.190 |
| D2_03 | +0.218 | +0.289 | +0.180 | +0.170 |
| D2_04 | +0.188 | +0.090 | +0.189 | +0.188 |
| D2_05 | +0.162 | +0.001 | +0.191 | +0.190 |
| **pooled** | **+0.184** | **+0.103** | **+0.171** | +0.168 |

*(the shipped whole-segment KMP's realised `v_star` is **+0.009**.)*

⚑ **The obvious hypothesis is FALSIFIED and is recorded as such.** Local-constant estimators
under-shoot at the edge of their domain, so boundary bias was the natural explanation — but
**local-linear adds nothing** (+0.168 vs +0.171). It is not an edge effect.

**Two separate causes, and the probe separates them because only one thing moved at a time:**

1. **Whole-segment dilution.** Restricting the *training window* to the terminal region, with
   the position output unchanged, moves +0.009 → **+0.103**. The terminal frames are a few
   percent of a segment that is 69–80 % hold, so the fit barely sees them.
2. **The position parameterisation.** At the same window, predicting **velocity** rather than
   position gives **+0.171** — and, more tellingly, it is **stable across folds** (0.106–0.191)
   where the position output swings from **−0.004 to +0.289**. **Smoothing a position field
   preserves position and destroys its terminal derivative.**

### 93.4 The answer to the design question, and what it would cost

**Yes — investigate the OUTPUT, not the input.** That is the narrow, evidence-backed form:

* ⛔ **Do not add input channels.** §93.2 shows the existing input carries the terminal speed.
* ✅ **The candidate is a rate-aware output** — predict the correction *and* its rate, or a
  hybrid position output with a terminal-velocity term, or terminal-region re-weighting in the
  fit (which §93.3 shows is worth ~half the gap on its own and is by far the cheapest thing to
  try first).

⚑ **The four risks that make this a work order rather than a change, and they are the reason
this section is not a recommendation to adopt anything:**

1. **Commanding an arm from a velocity output requires INTEGRATION, and integration drift is
   why the position output was chosen.** The §57 gate exists to stop drift during the hold; a
   rate output puts that back on the table at the other end of the segment.
2. **Every property the estimator's case now rests on is unscored here.** After §91 that case is
   **calibrated uncertainty alone** — and eq.26 covariance on a rate output is a different
   quantity. A fix that buys terminal velocity and loses the covariance is a net loss.
3. **`place_mm`, creep and jerk are unmeasured by this probe.** A rate output that arrives fast
   and misses the face is worse than what ships.
4. **n = 5 folds, and D2_01 is an outlier in every column** — exactly as it is in §92, where its
   demonstration median is +0.072 against the corpus's +0.160. **The corpus cannot say why.**

**Recommended sequencing, if it is taken up:** terminal re-weighting first (cheapest, no
architecture change, and it is worth roughly half the gap), then the rate-aware output as W11
proper — **pre-registered, and scored on the full §92 + §80 + §70 set, not on terminal velocity
alone.** ⚑ **And it stays a deadline-side judgement:** §78 binds, the object is a live
interaction, and **whether a 0.16 m/s meet actually reads better than a 0.01 m/s one is a
live-trial question this table cannot answer.** Fixing a number that no one has yet shown to
matter is the failure mode this project has caught fourteen times.

**Method note, and it is why the probe was built this way:** three candidate causes — input
insufficiency, boundary bias, output parameterisation — were separated by **moving one thing at
a time on a fixed estimator**, and the most plausible of the three was the one that died.
*A mechanism that explains the observation is not thereby the mechanism; it has to be the one
left standing after the others are given their chance to fail.*

---

---

---

## 94. W11 — OUTPUT PARAMETERISATION ⚑ the trade-off is REAL and steep, and the rate family buys smoothness nobody asked for

**Why this exists (Eric, 2026-08-19).** §93 ended by cautioning that nobody has shown a
0.16 m/s meet *reads* better than a 0.01 m/s one. **That caution was over-weighted and the
push-back was right:** terminal velocity is in the ground truth, so reproducing it is a
fidelity question in its own right — and, the operative point, *if a different output framing
buys terminal velocity but costs `pos@contact` or `on-face %`, that is a design trade-off that
has to be measured rather than assumed away.* **This work order measures it.**

| | artifact | cost | status |
|---|---|---|---|
| **94.1** | `experiments/d2_output_param.py` → `notes/d2/output_param.json` | **50 KMP fits**, 10 arms × 5 folds | **NEW** |

⚑ **THE DILUTION MECHANISM, found by reading the code.** §93 inferred it; here is the concrete
form. `correspondence_gmr_reference` picks its `n_ref = 120` reference inputs with
`np.linspace` over the **concatenated sample index** — uniformly over pooled training *frames*.
The segment is 69–80 % hold, so reference points are allocated in proportion to frame density
and the terminal region receives only its frame share. **The KMP was never given the reference
points to represent the terminal region.**

**Held fixed:** input `[sep, closing]`, LOSO folds, the §57 gate **on every arm** (§91's rule),
`KMP_KW`, hold subsampling. **Varied:** the output parameterisation only.

**Reproduction gate — four checks, all PASS.** A0 reproduces the cached `kmp_gated` approach
RMSE to **4.1e-10 mm on all 290 takes**, and §87's `place_mm`, `endpoint_mm` and
`place_on_face_pct` **exactly**.

> ⚑ **The gate's first version FAILED, and the reason is worth more than the gate.** It compared
> A0 against `loso.json`'s `folds[s]["windowed"]` — which is the **`kmp_ungated`** arm. The two
> coincide on four folds and differ by 0.165 mm on D2_01, so it read as harness drift when it was
> a **configuration mismatch**. **§75/§91's own pattern, biting inside the gate built to catch
> it.** *Check which configuration a reference table stores before gating against it.*

### 94.1 The frontier

`x_t = x_{t-1} + v̂_t·dt + α·(p̂_t − x_{t-1})`, gated; **α = 0 is pure rate**, α → 1 anchors on
the position prediction. A0 is the shipped position arm; A1 replicates terminal frames in the
pooled training set to test §93's dilution hypothesis directly.

| arm | `v*` m/s | final-80 ms mm | back-off | stalled % | appr RMSE | `place_mm` | **on-face %** | `pos@c` | **jerk ×demo** |
|---|---|---|---|---|---|---|---|---|---|
| **A0 position (shipped)** | +0.009 | 0.93 | 2.79 | 50.3 | **20.97** | 16.62 | **91.0** | 26.73 | 4.38 |
| A1 terminal-weight | +0.001 | 0.38 | 3.39 | 54.8 | 22.86 | **15.65** | **91.7** | **24.85** | 5.49 |
| **α = 0.00 (pure rate)** | **+0.100** | **7.63** | 0.00 | **24.5** | **20.61** | 20.99 | 72.8 | 30.33 | 1.81 |
| α = 0.05 | +0.085 | 6.38 | 0.00 | 24.1 | 20.90 | 19.63 | 77.9 | 27.41 | 1.50 |
| **α = 0.10** | +0.063 | 4.93 | 0.00 | 25.5 | 20.84 | 18.90 | 78.6 | 26.46 | **1.15** |
| α = 0.15 | +0.046 | 3.13 | 0.00 | 29.3 | 20.93 | 18.17 | 79.3 | 25.96 | 1.17 |
| α = 0.25 | +0.018 | 0.95 | 0.00 | 45.2 | 21.31 | 17.40 | 81.7 | 25.57 | 1.41 |
| α = 0.40 | +0.000 | 0.00 | 0.66 | 56.9 | 22.08 | 17.82 | 82.8 | 26.58 | 1.88 |
| α = 0.60 | +0.000 | 0.00 | 1.37 | 62.4 | 22.60 | 18.38 | 83.1 | 28.53 | 2.41 |
| α = 1.00 | −0.000 | 0.00 | 2.41 | 68.6 | 23.17 | 18.86 | 83.1 | 30.28 | 3.25 |
| *demonstration* | *+0.160* | *12.51* | *0.00* | *13.4* | — | — | ***93.4*** | — | *1.00* |

*(`creep` is **0.00 mm for every arm** and is omitted — the gate halts integration during the
hold, so drift never accumulates. §91's non-discriminating-metric rule applies: it prices the
gate, not the parameterisation.)*

### 94.2 ⚑ P4 CONFIRMED — the trade-off is real, monotone, and steep

**Both axes move monotonically in α and in opposite directions.** Terminal velocity runs
+0.100 → 0.000 as α goes 0 → 1; on-face runs 72.8 % → 83.1 % over the same sweep. **No member
of the family is best on both.** Concretely: **pure rate buys 63 % of the demonstration's
terminal velocity, eliminates the back-off entirely, and halves the stalled rate — and costs
18.2 points of on-face %.**

⚑ **And the ceiling matters more than the slope: the entire rate family tops out at 83.1 %
on-face against the shipped arm's 91.0 %.** Anchoring recovers placement only part-way, because
at large α the command becomes `p̂ + v̂·dt` — the position prediction plus a persistent one-step
lead, which is itself a placement error. **So this is not a frontier that touches the shipped
point.** On this corpus, terminal velocity is bought at a placement cost that does not go to
zero.

### 94.3 ⚑ FOUR OF SIX PREDICTIONS FALSIFIED — recorded, not retro-fitted

* **P1 FALSIFIED.** A1 (terminal weighting) did **not** improve terminal velocity — +0.001
  against A0's +0.009, marginally *worse* — and cost 1.9 mm of approach RMSE. **§93's dilution
  finding does not transfer to this implementation:** restricting the *training window* helped
  (§93.3, +0.009 → +0.103), but *replicating terminal frames inside a whole-segment fit* does
  not, because the GMM/GMR still averages them against everything else. **Reference allocation
  was the wrong lever; the target was.** *A mechanism confirmed in a probe is not thereby
  confirmed in the system.*
  ⚑ **But A1 is the best placement arm in the table** — `place_mm` 15.65, `pos@c` 24.85,
  on-face 91.7 — so terminal weighting buys *placement*, which is not what it was built for and
  is worth its own look.
* **P2 FALSIFIED.** The rate arm's creep is **0.00**, not the worst. The gate halts integration
  during the hold, so the drift P2 predicted never gets started. **The §57 gate turns out to be
  what makes a rate output viable at all.**
* **P3 FALSIFIED in its strong form.** α = 0.15 does not recover A2's velocity at A0's
  placement; it is a genuine midpoint on both axes. There is no free lunch on this curve.
* **P5 FALSIFIED, and this is the finding nobody ordered.** I predicted jerk would **rise** on
  the rate arms — differentiate the demonstration, re-integrate the prediction, amplify noise
  twice. **It falls, hard: 4.38× → 1.15× at α = 0.10, against the demonstration's own 1.00.**
  Integration is a **low-pass filter**, and predicting a rate and integrating it produces a
  command far smoother than predicting position directly. ⚑ **This nearly retires §71's
  outstanding hardware risk** — the shipped arm's unverified ×4.3 commanded jerk becomes ×1.15.

### 94.4 ⚑ THE TWO CONTACT METRICS RANK THESE ARMS IN OPPOSITE DIRECTIONS

`pos@contact` says α = 0.05–0.25 is **better** than the shipped arm (25.57–27.41 against 26.73);
**`on-face %` says it is much worse** (77.9–81.7 against 91.0). **They disagree in direction on
the same comparison** — and this is exactly why §79 demoted `pos@contact` and §80 replaced it
with a physical hit/miss. The demoted metric **flatters the new arm**, because a rate-integrated
command trades in-plane placement for closing-axis advance and `endpoint_mm` sums the two into
one number. **Quote `on-face %`. Had this run been scored on `pos@contact`, W11 would have
reported a free win.**

**Same trap on the accuracy column:** the pure-rate arm has the **best approach RMSE in the
table** (20.61) while having the **worst on-face %** (72.8). A reader who selects on RMSE adopts
the arm that misses the prop most often.

### 94.5 What this settles, and what it does not

**Settles:** the trade-off Eric posed hypothetically is **real, monotone and measurable** on this
corpus; it is **steep** (≈ 18 points of on-face for 63 % of the demonstrated terminal velocity);
and the rate family **cannot reach the shipped arm's placement at any α**. It also settles that
the *output* is the effective lever and the **input spec is not** (§93.2), and that a rate output
is **not** blocked by drift (the gate handles it) or by roughness (it improves it 4×).

**Does not settle — and these are the reasons this is not a recommendation to switch:**

1. ⛔ **The eq.26 covariance is NOT comparable across arms with different targets** (P6, frozen
   in advance): position and rate have different units, so the `var_trace` column is recorded but
   **not compared**. After §91 the covariance is the estimator's **entire** remaining claim, so a
   rate output cannot be adopted until its calibrated-uncertainty behaviour is scored on §70's
   amplification test. **That is the blocking item, not the placement cost.**
2. **COMMANDED, not executed** (§92) — no impact-force claim, and the jerk improvement is also
   commanded-side.
3. **α is a free parameter fitted to nothing.** The sweep is a frontier, not a tuned choice;
   picking a point on it is a design decision, and picking it on these numbers would be tuning on
   the test set.
4. **n = 5 folds**, and §78 binds: **whether 40 % of the demonstrated terminal velocity reads
   better than 6 % is a live-trial question.** What W11 supplies is the **price list** for that
   decision, which is what was missing.

**If one point had to be named** — and it should be named as a *hypothesis for the trial*, not a
recommendation — it is **α ≈ 0.10**: 7× the shipped terminal velocity (+0.063 vs +0.009), no
back-off, approach RMSE unchanged (20.84 vs 20.97), **jerk 1.15× the demonstration against the
shipped 4.38×**, at a cost of **12.4 points of on-face %**. **Whether that trade is worth taking
is exactly what the live trial is for, and it can now be put to it as a concrete pair of
configurations rather than as a question.**

**Method rule earned:** ⚑ **when a new arm changes the shape of the output, re-check which
metrics still mean what they meant.** Three metrics that agree across estimators — `pos@contact`,
approach RMSE and `on-face %` — **split in direction** the moment the output parameterisation
changed. *A metric set validated on one family of models is not thereby validated on another.*

---

---

---

## 95. W12 — DOES THE RATE OUTPUT KEEP THE CALIBRATED UNCERTAINTY? ⚑ NO. The α family is not adoptable.

**The blocking question W11 left open.** §94's α family buys terminal velocity and a 4×
smoothness improvement at a real placement cost. Whether that trade is even *available* turns
on the one thing §94 deliberately did not score: after §91 withdrew the behavioural wins,
**calibrated uncertainty is the estimator's entire remaining unique claim** (§70 — eq.26 never
drops below amplification 1 on any fold, while both k-NN proxies do).

| | artifact | cost | status |
|---|---|---|---|
| **95.1** | `experiments/d2_rate_covariance.py` → `notes/d2/rate_covariance.json` | 16 KMP fits, 8 splits | **NEW** |

> ⚑ **A correction to my own pre-registration, recorded rather than quietly dropped.** §94's P6
> said the covariance is "not comparable across arms with different targets". **That is true of
> the MAGNITUDES and false of the GATE.** §70's amplification is a **ratio of ratios** — fold ÷
> volume-matched control, for both uncertainty and error — so the (m/s)² vs m² unit difference
> **cancels exactly**. The gate was runnable all along; P6 over-stated the obstacle and deferred
> a decidable question. *Check whether a unit mismatch survives the statistic before declaring a
> comparison impossible.*

**Replicates `d2_knn_covariance.py` exactly** — same folds, same `N_CONTROL = 3`, same
`SEED`, same volume-matched controls — at **α = 0.10**, §94's named hypothesis point, not
re-selected here. **Reproduction gate 10/10 PASS.**

### 95.1 The result — the uncomfortable outcome, and it was pre-registered

| fold | err ratio (pos) | cov ratio (pos) | **AMP pos** | err ratio (rate) | cov ratio (rate) | **AMP rate** |
|---|---|---|---|---|---|---|
| **D2_01** | 0.98 | 1.16 | **1.18** | 1.02 | **0.61** | ⛔ **0.59** |
| D2_02 | 0.97 | 1.23 | 1.28 | 0.96 | 1.58 | 1.65 |
| D2_03 | 1.19 | 1.43 | 1.21 | 1.22 | 2.16 | 1.77 |
| D2_04 | 0.87 | 2.63 | 3.04 | 0.93 | 3.21 | 3.46 |
| D2_05 | 1.15 | 5.31 | 4.61 | 1.03 | 5.77 | 5.58 |
| **minimum** | | | **1.18** | | | ⛔ **0.59** |

⚑ **The rate output FAILS the gate.** On D2_01 its predicted covariance *falls* to 0.61× the
control while its error *rises* to 1.02× — **the arm gets no worse and reports itself more
confident, on the one fold where it should be most cautious.** The position arm holds at 1.18
on the same fold and above 1 everywhere, reproducing §70 exactly.

**On the other four folds the rate channel is not merely adequate but better than position**
(1.65 / 1.77 / 3.46 / 5.58 against 1.28 / 1.21 / 3.04 / 4.61). **That is what makes this a
clean failure rather than a weak arm:** the gate is *"above 1 on EVERY fold"*, precisely because
a warning system is worth what it does in its worst case, not on average. **An arm that warns
beautifully four times in five and goes quiet on the fifth is the failure mode the gate exists
to catch.**

### 95.2 What it decides

⛔ **The α family is NOT adoptable on this evidence, and §94's frontier is a curve nobody should
walk yet.** This is the answer to the trade-off question posed in §94 and it does **not** come
from the placement cost — 18 points of on-face % was a price that could have been argued about.
**It comes from the property the whole estimator case now rests on.** A rate-integrated command
that is smoother, faster into contact, and *unable to tell when it is out of its depth on an
unfamiliar body* is not a better system for this task; §78's ordering puts competence awareness
above decimal places on accuracy, and this is that ordering biting.

**Three things it does not decide, stated so the door is not closed by overreach:**

1. **α = 0.10 only.** The frontier was not swept here. It is possible the failure is α-dependent
   — the pure-rate arm might behave differently, in either direction. **One point was scored
   because one point was named; scoring the sweep to find a passing α would be selecting the
   configuration on the gate it must pass.**
2. **D2_01 is the fold that has been anomalous throughout** — §92's lowest demonstration terminal
   velocity (+0.072 against the corpus's +0.160), and the fold that broke both §94's and this
   module's first reproduction gate. **The corpus cannot say whether the rate channel has a
   general blind spot or D2_01 has a specific one**, and at n = 5 it will not be able to.
   ⚑ **This is a falsifiable prediction for subject 6: if the rate output's amplification is
   below 1 on a new body too, the failure is general.**
3. **It says nothing about a rate output with a different uncertainty construction** — a GP or
   kernel-ridge arm with its own predictive variance is the standing cheap-insurance item in
   CLAUDE.md, and it is untouched by this.

**Method note.** ⚑ **The same gated-vs-ungated mismatch broke this module's first gate as broke
§94's** — `knn_covariance.json` scores the position arm **ungated**, and scoring it gated moves
D2_01 by 0.165 mm and nothing else. Both channels are gated in the **result** (§91's rule); the
ungated position error is carried **solely** to reproduce the reference. *Twice in two work
orders, the reference table stored a different configuration from the one under test. Check
which configuration a table holds before gating against it — it is now the most common way a
gate fails in this workspace for a reason that is not a real defect.*

---

---

---

## 96. W13 — CAN THE POSITION OUTPUT DELIVER TERMINAL VELOCITY? ⚑ Branch B, and the tension is STRUCTURAL

**Why this exists (Eric, 2026-08-19).** §94 tested **one** of two branches and §95's failure was
written as if it closed the question. It did not, and the push-back was right: terminal velocity
is a key component of the interaction, so the branch that keeps everything §95 protects had to
be tried before the question could be closed.

| | artifact | cost | status |
|---|---|---|---|
| **96.1** | `experiments/d2_terminal_fix.py` → `notes/d2/terminal_fix.json` | 35 fits, 8 arms × 5 folds | **NEW** |
| **96.2** | `experiments/d2_progress_covariance.py` → `notes/d2/progress_covariance.json` | 16 fits, 8 splits | **NEW** |

**The mechanism, stated properly.** The KMP commands position, so the commanded velocity is
never fitted — it is **v(t) = ∇p̂(s)·ṡ(t)**, the gradient of the learned position field along the
query path. Two families of fix: **(A) stop commanding position** (§94/§95 — works, costs 18 pts
of on-face, fails the covariance gate) and **(B) steepen the field**, which keeps the position
output and everything §95 protects. **Branch B had never been tried.**

⚑ **The number that makes it sharp:** `E[v|s]` = **+0.153 m/s** (§93.2) against
`∇E[p|s]·ṡ` = **+0.009** (§92). **The derivative of the regression is not the regression of the
derivative** — a ~17× gap on the same data. And it is **not KMP-specific**: `knn` stalls on
44.8 % of takes, `dist` on 65.2 %. Every conditional-mean estimator in the comparison shows it.

**Reproduction gate 4/4 PASS** — B0 reproduces the cached `kmp_gated` per take and §87's
placement family exactly. **The output FORM is unchanged on every arm, so `on-face %`,
`place_mm` and RMSE keep their meaning — §94.4's warning does not bite here**, which is the
methodological advantage of this branch.

### 96.1 The table

| arm | `v*` m/s | Δ`v*` vs B0, paired [95 % CI] | final-80 ms | back-off | stalled % | appr RMSE | **on-face %** | McNemar lost/gained | jerk ×demo |
|---|---|---|---|---|---|---|---|---|---|
| **B0 shipped** | +0.009 | — | 0.93 | 2.79 | 50.3 | **20.97** | **91.0** | — | 4.38 |
| B1 `kh`×2 | +0.004 | **−0.0072** [−0.0103, −0.0032] | 0.38 | 2.49 | 54.8 | 21.51 | 89.7 | 6/2 | 4.53 |
| B1 `kh`×4 | +0.001 | **−0.0111** [−0.0150, −0.0055] | 0.32 | 2.33 | 53.4 | 22.07 | 88.6 | 10/3 | 4.80 |
| B1 `kh`×8 | +0.003 | — | 0.26 | 2.46 | 52.4 | 22.19 | 85.5 | — | 5.38 |
| B1 `kh`×16 | −0.001 | — | −0.38 | 3.21 | 53.4 | 22.70 | 83.4 | — | 6.43 |
| **B2 local-linear** | **+0.038** | **+0.0155** [+0.0103, +0.0235] | 3.19 | **0.29** | **36.6** | 23.14 | ⛔ **74.8** | ⛔ **47/0** | 2.89 |
| B3 joint [p;v] | +0.014 | +0.0042 [+0.0007, +0.0068] | 1.43 | 1.95 | 46.9 | **20.86** | 89.7 | 8/4 | 3.83 |
| **B4 progress input** | **+0.027** | **+0.0133** [+0.0083, +0.0192] | 2.32 | 2.05 | 42.4 | 21.04 | **89.0** | 10/4 | 4.65 |
| *demonstration* | *+0.160* | — | *12.51* | *0.00* | *13.4* | — | ***93.4*** | — | *1.00* |

### 96.2 ⚑ P1 IS FALSIFIED, and it kills the most attractive hypothesis

**Narrowing the kernel does not raise terminal velocity — it LOWERS it**, monotonically
(+0.009 → +0.004 → +0.001 → −0.001), while costing 7.6 points of on-face %, 1.7 mm of RMSE and
making the command **47 % rougher**. **Over-smoothing is not the cause**, and the reason is
visible once stated: the reference points are themselves **GMR conditional means**, already
flattened in the terminal region, so tracking them harder buys variance, not gradient. ⚑ *The
bandwidth was the cheapest and most plausible explanation, and it is simply wrong.*

**P3 confirmed as a null, exactly as pre-registered.** The joint [p;v] output moves `v*` by
+0.0042 — the Gaussian block kernel is block-diagonal, so the extra rows couple to the position
rows only through the ridge term. **Stated in advance so that the null reads as confirmation of
the mechanism rather than as a failed arm.**

**P2 confirmed in direction and prohibitive in cost.** Local-linear is the textbook boundary-bias
fix and it works on the physics — back-off collapses **2.79 → 0.29 mm**, stalled 50.3 → 36.6 %,
jerk *improves* to 2.89× — but it loses **16.2 points of on-face %** on **47 takes lost against
0 gained.** That is not a trade-off, it is a different, worse operating point.

### 96.3 ⚑ P4's ANTECEDENT IS SATISFIED — and §93.2's conclusion was over-generalised

The causal progress channel (`1 − min-separation-so-far / initial`; monotone, zero-enrollment)
**raises `v*` by +0.0133 [CI excludes zero] AND reduces back-off (2.79 → 2.05 mm)** at a cost of
**2.1 points** of on-face — 10 takes lost, 4 gained.

**P4's frozen reading was: *if it raises `v*` AND reduces back-off, the fault was never the
output at all and §93/§94's framing needs amending.* It does, so it does.** ⚑ **§93.2 concluded
"the input is not the bottleneck" from the fact that `E[v|s]` already equals the demonstrated
value. That is true of the terminal-velocity MAGNITUDE and false of the PHASE** — the arm peaking
early is a trajectory-level property, and a progress variable is exactly what separates "early,
slow, holding" from "late, slow, arriving". **I over-generalised a correct result about one
quantity into a claim about the whole fault.**

**Efficiency, Δ`v*` per point of on-face surrendered:** B4 **0.0063**, α = 0.10 (§94) 0.0044,
B2 0.00096. **B4 is the most efficient lever found — and only 1.4× better than the α family it
was meant to beat.**

### 96.4 ⚑ B4 KEEPS THE COVARIANCE GATE — but the margin erodes

| fold | AMP position | AMP progress |
|---|---|---|
| **D2_01** | 1.18 | **1.02** |
| D2_02 | 1.29 | 1.15 |
| D2_03 | 1.21 | 1.24 |
| D2_04 | 3.06 | 2.39 |
| D2_05 | 4.65 | 3.41 |
| **minimum** | **1.18** | **1.02** |

**It passes** — unlike the α family's 0.59 — but **1.02 is not a comfortable pass**, and it is on
D2_01, the fold anomalous in every analysis since §92. There is no error bar on amplification at
n = 5. **Reproduction gate 10/10.**

⚑ **And there is a bill that is larger than the gate.** B4 changes the **input**, and
distance-to-support is a **pure function of the input frame** (§90.3). So **§89's entire
cross-user chain — support-distance quintiles, the identity-cliff test, the person curve, the
bodies-vs-takes result — is computed on the frozen input and would have to be re-run before B4
could be adopted.** That is the paper's spine. **A pass here is a licence to investigate, not to
switch.**

### 96.5 The verdict, read against the frozen stopping rule

The rule was: *if no branch-B arm moves `v*` beyond the noise floor while holding on-face within
~2 points of 91.0, the finding is structural.* **B4 moves `v*` beyond the noise floor (CI excludes
zero) and lands at 89.0 — 2.1 points below, marginally outside the bar.** ⚑ **That is neither a
clean pass nor a clean trigger, and it must not be rounded in either direction.** The honest
statement is the one the magnitudes force:

> **The best branch-B arm reaches 17 % of the demonstrated terminal velocity while holding
> placement. The best arm at any cost (local-linear) reaches 24 % and destroys placement.**

⚑ **THE STRUCTURAL FINDING, and it is the result of this work order.** Three mechanically
unrelated interventions — changing the **output form** (§94), changing the **local estimator**
(B2), and changing the **kernel bandwidth** (B1) — all move terminal velocity and contact
placement in **opposite directions**, and the third does not even buy velocity. **The tension is
not an artefact of one parameterisation.** It is a property of commanding the **conditional mean**
of a set of demonstrations that arrive at slightly different moments: averaging over arrival
jitter flattens the terminal gradient, and every estimator in this project's comparison set —
KMP, k-NN, `dist` — inherits it.

**What this licenses in the write-up.** Not "we fixed it", and not "it is a tuning failure". It
is a **characterised limitation with a measured frontier and a named mechanism**:
*a conditional-mean estimator commanded in position cannot deliver the demonstrated terminal
velocity without surrendering contact placement, and we show this across three independent
interventions.* That is a stronger and more general statement than any of the individual arms.

**⛔ The stopping rule binds and there is no sixth arm.** The obvious next move — **combine B4's
progress input with a small α** — is exactly the post-hoc arm-hunting the rule was frozen to
prevent. If it is taken up it is **W14, pre-registered from scratch**, and it must carry §89's
re-run in its cost estimate.

---

---

---

## 97. W13c — IS ARRIVAL JITTER THE MECHANISM? ⚑ YES, with a monotone dose–response — and it explains about HALF

**Why this exists.** §96.5 explained the terminal-velocity/placement tension by *averaging over
demonstrations that arrive at slightly different moments flattens the terminal gradient*. That
was an **assertion with circumstantial support**: §93.2's "61 % of terminal-velocity variance is
unexplained by the input" is *consistent* with arrival jitter but equally consistent with genuine
terminal deceleration the map is correctly reproducing, or with compression in the `n_ref = 120`
reference. **This isolates it.** It changes no recommendation — it decides whether the paper may
name a mechanism or must say *"we do not know why"*.

| | artifact | cost | status |
|---|---|---|---|
| **97.1** | `experiments/d2_jitter_mechanism.py` → `notes/d2/jitter_mechanism.json` | 100 fits (dose × control draws × folds) | **NEW** |

**Design — a dose–response, not a single comparison.** Per take, the arrival-phase scalar is
`c_ref` = ‖correction‖ at the first frame where `|sep| < 150 mm`; two takes at the same input
with different `c_ref` are at different points in their own approach, and that dispersion **is**
the jitter the conditional mean averages over. **`tight`** keeps the fraction `f` of each
subject's takes closest to that subject's own median `c_ref`; **`random`** keeps `f` at random,
**volume-matched by construction**. ⚑ **Stratified WITHIN subject**, so body composition is
identical in both arms and the §89 cross-user result cannot leak in.

### 97.1 The result — supported on every pre-registered criterion

| `f` | n train | `c_ref` sd (the dose) | `tight` `v*` | `random` `v*` [draw range] | **Δ`v*`** | Δ RMSE |
|---|---|---|---|---|---|---|
| 0.25 | 48 | **14.5 mm** | **+0.0552** | +0.0233 [+0.0118, +0.0338] | **+0.0319** | +2.25 |
| 0.50 | 94 | 18.0 mm | +0.0532 | +0.0283 [+0.0232, +0.0400] | **+0.0249** | +1.87 |
| 0.75 | 140 | 22.9 mm | +0.0408 | +0.0215 [+0.0186, +0.0260] | **+0.0193** | +0.95 |
| 1.00 | 188 | 30.2 mm | +0.0206 | +0.0206 [exact] | **0.0000** | 0.00 |

* **P1 CONFIRMED.** Δ`v*` is **monotone in the dose** (+0.0319 > +0.0249 > +0.0193), and `tight`
  lies **outside the control draw range at all three fractions**.
* **P4 CONFIRMED** — the `random` arm is flat in `f` (0.0233 / 0.0283 / 0.0215 / 0.0206), so the
  effect is **not** training-set size.
* **P3 CONFIRMED, and it matters for how this is read.** `tight` is **worse** on approach RMSE at
  every fraction (+2.25 / +1.87 / +0.95 mm). ⚑ **The `v*` gain is NOT "a better model"** — it is
  a targeted probe of one gradient, bought by training on a less diverse set. **Nobody should
  deploy a jitter-filtered training set.**
* **Consistency check PASSES exactly** (Δ = 0.00e+00 at `f = 1.00`).

**So §96.5's mechanism stands, and it is now measured rather than asserted:** *averaging over
demonstrations with different arrival phase flattens the terminal gradient of the learned
position field.*

### 97.2 ⚑ But it explains about HALF, and the honest bound says so

The dose–response is roughly linear at **0.0022 m/s per mm** of `c_ref` sd removed. Extrapolating
from the full corpus (dose 30.2 mm, `v*` +0.0206) to **zero** jitter gives ≈ **+0.087 m/s** —
about **54 %** of the demonstration's +0.160.

⚠️ **That is an extrapolation past the sampled range, and this project has already measured what
such extrapolations do:** §89.6 found that extrapolating the early rise of the person curve
**over-predicts**. So **treat 54 % as an UPPER BOUND on jitter's share.** Even perfect temporal
alignment of the demonstrations would leave roughly half the terminal-velocity deficit standing.

**The residue is not identified**, and the paper should say so. The live candidates — none tested
— are genuine within-take deceleration the map reproduces correctly, compression in the 120-point
GMR reference, and the §57 gate's effect near contact.

### 97.3 ⚑ THE METHOD FINDING — the first run said the opposite, and it was underpowered

**The first version of this test drew ONE random control per (fraction, fold) and returned
"MECHANISM NOT SUPPORTED".** The dose–response was non-monotone (+0.038 / +0.007 / +0.015) and
the frozen verdict would have **withdrawn a mechanism that is real**.

The cause is exactly the failure this workspace has catalogued fifteen times: **the control arm's
own draw-to-draw spread was as large as the effect.** With five draws it is now visible —
±0.011 at `f = 0.25` — and it is comparable to the Δ being measured. §51 and §89.1 both say a
volume-matched control needs **multiple draws**; **I used one, and would have published the
negative.**

⚑ **A second, separate defect surfaced through the `f = 1.00` consistency check, which is the
only reason it was caught.** At `f = 1.00` both arms hold the **same set of takes in a different
order**, and they disagreed by −1.7e-3. That is not a selection bug:
**`correspondence_gmr_reference` picks its reference inputs by `np.linspace` over the
CONCATENATED sample index, so the fit depends on the ORDER the demos are passed in.** Indices are
now sorted in both arms and the check passes exactly.

> **Two standing rules, both general:**
> 1. **A volume-matched control needs multiple draws, and the effect must be read against their
>    SPREAD, not their mean.** A single draw is a null with an unknown variance.
> 2. ⚑ **Put a degenerate cell in every comparison** — a setting where the two arms *must* agree
>    exactly. It costs one extra fit and it is the only thing that catches a nuisance variable
>    nobody thought to control. Here it exposed **order-dependence in the reference construction**
>    that has been present in every KMP fit in this project.

**Does the order-dependence invalidate anything?** No. Every frozen result loads takes in the
same deterministic order from the same loader, so it is a *constant*, not a variance — and §96's
reproduction gate reproduces the shipped arm to 4.1e-10 mm. **It is a latent hazard for any
future analysis that re-orders demos, and it is now recorded.**

---

---

---

## 98. ⚑ THE TERMINAL-VELOCITY TRADE-OFF IS AN OFFLINE TRADE-OFF — parked for the next corpus

**Why this exists (Eric, 2026-08-20).** §92–§97 priced the terminal-velocity/placement trade
across two families and four interventions and concluded that no arm is adoptable. That
conclusion is correct **as an offline conclusion**, and the distinction is load-bearing enough
to record as its own section rather than as a caveat inside §94: **every number in the trade is
fidelity to a July demonstration, and the object is a robot that meets a stranger's fist in a
way that works for them** (§78). The cost side of the trade — `on-face %` — is scored against a
*fixed* prop face with a *frozen* partner trajectory. **Neither of those is fixed live.**

### 98.1 What the trade actually costs, stated precisely

⚑ **The currency is NOT millimetres, and this is the first thing to get right.** Across the α
family the *placement* metrics barely move and the approach RMSE **improves**:

| arm | `v*` (frac of demo) | **on-face %** (Δ, ≈ takes) | approach RMSE | `place_mm` | jerk ÷ demo |
|---|---|---|---|---|---|
| **shipped (position)** | +0.009 (5 %) | **91.0** | 20.97 | 16.62 | 4.38 |
| B4 progress input | +0.027 (17 %) | 89.0 (−2.1, **6**) | 21.04 (+0.08) | 16.86 (**+0.24**) | 4.65 |
| α = 0.10 | +0.063 (39 %) | 78.6 (−12.4, **36**) | 20.84 (**−0.13**) | 18.90 (+2.28) | 1.15 |
| α = 0.00 (pure rate) | **+0.100 (63 %)** | 72.8 (−18.3, **53**) | **20.61 (−0.36)** | 20.99 (+4.37) | **1.81** |

**Pure rate is better on approach RMSE, 4× smoother, carries 63 % of the demonstrated terminal
velocity — and misses the prop on 53 more takes out of 290.** So the trade is not "millimetre
accuracy for velocity"; it is **discrete contact misses for velocity**, and it is only visible
at all because `on-face %` exists. §94.4's rule in its sharpest form: *the demoted metric
flatters the new arm, and reading `pos@contact` alone would have adopted a worse system.*

### 98.2 ⚑ Three routes could recover that cost, and this corpus can settle NONE of them

**The 18.3-point cost is measured under two assumptions that only hold offline: the partner
trajectory is frozen (§the arrival metric's coupled-counterfactual scope condition), and the
contact face is 50 × 86 mm.** Relax either and the cost changes. Three branches, and they are
**different mechanisms with different evidence requirements** — the paper should name all three
and commit to none:

1. **The human's own loop closes it.** The acceptance bar has been *"good enough that the
   human's own loop closes the residual"* since track A, and the human does **~71 %** of the
   accommodating (§72 finding 5). ⚠ **But this is weaker than it first sounds and the reason is
   §87:** `on-face %` is built **in-plane**, precisely so the closing axis cannot launder into
   it. So the residual the α arms add is **placement**, not §79's "aligned but short" 49 % —
   and those are absorbed differently. A shortfall is closed by a human who was *still closing
   anyway*; a vertical misplacement must be absorbed by re-aiming. **Do not transfer §79's
   result to this question.** *Live evidence required.*
2. **Positional tolerance is wider than the face.** Unmeasured, and it is the standing top
   blocker (`notes/POSITIONAL_TOLERANCE_PROTOCOL.md`). If a person accepts ±40 mm vertically,
   most of the α family's extra misses are inside tolerance and the trade nearly vanishes.
   *Capture-side, no robot, ~1 day.*
3. ⚑ **A taller contact face.** §81 measured that **every miss is vertical** (lateral 0.0–0.3 %)
   because the face is ±43 mm laterally but only **±25 mm vertically**, and concluded a taller
   prop face buys more than a better estimator. **If the α arms' *extra* misses are vertical
   too, a large part of the 18.3 points is a FIXTURE property, not a model property** — and it
   is bought back with hardware rather than with tolerance or with the human. *This is the only
   one of the three that is answerable offline, from the cached margins.*

### 98.3 What is parked, and what would settle it

⚑ **PARKED 2026-08-20 by explicit decision — more data is being collected and this belongs to
that corpus, not to a re-mine of D2.** The corpus-fatigue budget is spent twice over and §94's
frontier already sits past it; running the miss-direction check now would be a fifth exploratory
pass on the same 290 takes to sharpen a claim the paper is not making.

**For the next corpus, in cost order:**

* **(cheap, offline) Miss-direction decomposition of the α arms.** Are the *extra* misses
  vertical, and how many sit within a hypothetical taller face? Answerable from the cached
  per-take margins in `output_param.json`. **Pre-register it** — it is a new question on
  existing data and the standing rule binds.
* **(capture-side) Positional task tolerance**, unchanged and still the top blocker on any
  absolute reading. It is what converts branch 2 from a hope into a number.
* **(live) The terminal-velocity fork in `notes/LIVE_TRIAL_PROTOCOL.md`**, which already carries
  the four-step unprompted-first questioning order and records **at which step** a participant
  raises the stopped arrival. That is branch 1's instrument and it is already specified.
* **(live, and it is the real question) Does a faster meet READ better?** Nothing offline can
  answer it. §92 is a **disclosure** precisely because no evidence exists either way — and if a
  live trial finds that participants do not notice an arm arriving stopped, the entire trade
  becomes moot and the shipped configuration is simply correct.

### 98.4 The framing consequence for the write-up

**Write the limitation three-branched, not hedged.** *"We chose placement over velocity"* is
weaker and less true than *"the offline trade costs contact placement; three distinct routes
could recover it — the human's own loop, task tolerance wider than our fixture, or a taller
contact face — and we name what would decide each."* The second says **what experiment settles
it**, which is the difference between a limitation and a research direction. ⚑ **It is also the
honest form:** the project's own standing rule (§78) says the offline tables are outranked by
positional tolerance and a live trial the moment either exists, and §92–§97 are exactly the kind
of result that rule was written for.

---

---
