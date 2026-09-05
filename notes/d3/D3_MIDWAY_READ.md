# D3 midway read — P1–P3

**Running record of the investigation in `D3_INITIAL_INVESTIGATION_PLAN.md`.**
⚑ Interim, 3 of 8 subjects. **Nothing here is a result**; every number is a magnitude
reported against a D2 reference, and the point of the exercise is to change the capture
before P4–P8 record.

---

## ⚑ MIDWAY VERDICT — read this page, the rest is the evidence

> ⚑ **DECISION TAKEN (Eric, 2026-08-23): collection CONTINUES to ≥ 8 subjects**, factoring in
> everything below. ⚑ **And the commit-height / preferred-height covariate thread is DEMOTED** —
> the commit rule no longer reads stature, the measurement's re-don noise exceeds its
> between-subject signal, and the dose was being read in the wrong frame. Recorded as
> `kmp_development.md` **§101**; the reasoning is in the Phase 5 addendum at the foot of this
> file. **The binding constraint on every number here is `n`, not the corpus.**

**Recommendation: PROCEED with P4–P8, with the seven changes in
[`CAPTURE_ASKS_P4.md`](CAPTURE_ASKS_P4.md)** — six of them free, one a recruitment
constraint, plus three corrections to the export's own documentation. Nothing found here is a stop-the-collection
defect. The protocol changes worked — the α functional-form fix landed, the start-posture
factor is a real instrument, aborts behave as designed, and a model fitted on D2 transfers
to D3 without adjustment. **Two of the five pre-registered kill criteria fired**, both on
the *scoring* side, and both trace to the **same unresolved question** — where the fist
actually lands relative to the reference — which the closing `k` latch already added from P4
is exactly the measurement that settles.

### Kill criteria, as pre-registered

| # | criterion | status |
|---|---|---|
| 1 | standoff does not cancel in the commit frame | ✅ **clear** — cancels on all three (a naive read fired a false alarm; see 3.4) |
| 2 | demonstration `on-face %` materially below D2's 93.4 % | 🔴 **fired** — **82.6 %**, and −7.8 pts even under the alternative reference. Not resolvable at P1–P3 |
| 3 | admission rejects far above D2's 11.4 % | 🔴 **fired** — **21.7 %**, concentrated in the contact gate (13.6 %), which inherits criterion 2 |
| 4 | commit-frame input spread collapsed | ✅ **clear** — `d` slope +0.915, δ ladder 212–234 mm, cue separates 3/3 |
| 5 | KMP's LOSO margin over `hold` disappears | ✅ **clear** — +31.1 pts pooled (90.9 vs 59.8). ⚠ But the *headroom* moved; see below |

### Per axis

| axis | D2 reference | D3 realized | verdict | action for P4 |
|---|---|---|---|---|
| export / loader integrity | — | all gates pass, 3 sessions | ✅ | — |
| registration (geometric, §85) | 2.1–2.7× the translation term | 0.76–3.21 mm; ratio 2.57–2.81× | ✅ | — |
| contact annotation | 0.25–0.46 mm median | 0.50 / 0.89 / **2.12** mm | ⚠ **P1 only** | one look at the detector (F1) |
| latch reference | within-donning 2.3–4.5 mm | 2.15 / 2.15 / **4.09** mm | ✅ gate passes to ≤ 0.10 mm | — |
| donning shift | 5.9–11.8 mm | 8.0 / 8.8 / **25.1** mm | ⚠ **P1 only** | stiffen the arm in pass 2 |
| **demonstration `on-face %`** | **93.4 %** | **82.6 %** (72.7 / 93.2 / 81.8) | 🔴 | **keep the closing latch — it decides this** |
| admission rejects | 11.4 % | **21.7 %** (31.8 / 6.8 / 22.7) | 🔴 | follows criterion 2; re-read after the latch |
| `d` axis | slope 1.00 | **+0.915**, R² 0.72 | ✅ | — |
| δ ladder | 230 / 221 / 256 mm | **212 / 203 / 234 mm** | ✅ | — |
| `hand_start_cue` | *no instrument in D2* | 3/3 pairs separate (d′ 1.10–2.85) | ✅ **better than documented** | push `forty_five` off `hip_front` |
| standoff cancellation | identity, 0.0 mm | 8–57 mm vs 18–46 mm scatter | ✅ | — |
| commit-height rule | α · head_height (falsified) | constant 1.1277 m, 132/132 | ✅ **the fix landed** | — |
| fixture offset → contact | — | slope +0.69, spread 14.0 mm | ⚠ **not identified at n = 3** | re-test at n = 8 |
| cell A (aborts) | *no counterpart* | early 1.0–4.1 %, late 16–66 % EE travel | ✅ reproduces | hold out of training |
| KMP LOSO | k = 2: 91.72 % / 22.01 mm | **90.9 % / 23.8 mm** | ✅ **transfers** | — |
| cross-corpus (D2 → D3) | — | 92.5 % vs D3's own 94.2 % | ✅ **indistinguishable** | — |
| eq.26 covariance | rises off-support | 30× across folds, highest on P1 | ✅ **calibrated** | — |
| `pos@contact` decomposed (§87) | place 16.6 / along −14.7 mm | **place 15.7 / along −14.8 mm** | ✅ **replicates to 0.1 mm** | — |
| commit-height **dose** | — | published sign is **wrong** in both corpora; D3 **+24.8 mm** mean vs D2's +61.3 | ⚠ **doc correction** | fix `CALIBRATION.md` §3 |
| stature ↔ preferred height | *collinear at n = 5* | r = **−0.007** (D2), −0.50 (D3), −0.072 pooled | ✅ **confound impossible on D3** | recruit on stature only |
| hold-subsample ratio | 10 Hz (shipped) | whole ladder inside the noise floor | — **unresolvable at n = 3** | keep 10 Hz; re-run at n = 8 |

### The one finding that is not about the capture

⚑ **The demonstration's bar fell 10.8 points while `hold` rose 50.1** — 9.7 % → **61.7 %** on
identical code and geometry. The margin the KMP seam exists to fill has gone from **83.7
points to 22.8**. The model is unchanged and still clears `hold` by 31 points; what moved is
**how much there was to win**, because the derived commit now does more of the placement.
That is a **contribution-level** reading, not a tuning problem, and it is far better known at
three subjects than at eight. ⚠ Part of it is criterion 2's unresolved offset, so the *size*
is uncertain — the **direction** is corroborated independently by EE travel (71–100 mm
against D2's 95–117).

### Two measurement floors that bound every number in this document

| floor | magnitude | what it means |
|---|---|---|
| **training-order sensitivity** (same demos, different order) | up to **4.67 mm / 6.8 pts** | any fold-level difference smaller than this is not readable |
| **volume-matched control draws** (8 draws) | **5.5 mm / 13.7 pts** | any test-set difference smaller than this is not readable |

⛔ **Consequence: almost nothing at fold level in Phase 4 is interpretable**, and no
recommendation in this document rests on a difference smaller than these. Both shrink as the
corpus grows, which is the second reason to re-run this check at n = 8.

---

## Phase 1 — loader and gate: **PASS**

`experiments/dataset_d3.py` (sibling; `dataset_d2.py` untouched) →
`notes/d3/<subject>_manifest.json`, `notes/d3/loader_gate.json`.

| subject | segs | fist | EE | EE/fist | dz | hold (region / phase) | dt med / max | stalls | gate |
|---|---|---|---|---|---|---|---|---|---|
| D3_P1 | 44 | 581.0 | 100.1 | 0.172 | −46.5 | 0.53 / 0.61 | 4.167 / 62.5 ms | 1 | PASS |
| D3_P2 | 44 | 649.8 | 91.0 | 0.140 | −52.3 | 0.39 / 0.49 | 4.167 / 4.2 ms | 0 | PASS |
| D3_P3 | 44 | 612.0 | 70.8 | 0.116 | −48.5 | 0.56 / 0.64 | 4.167 / 4.4 ms | 0 | PASS |

Gate contents (all pass, per session): `takes.json` **sha256** against
`corpus_index.json`; counts against the export's own declarations, never a literal;
contact `dz` ±1 mm; fist/EE travel ±25 mm; head height ±10 mm; EE÷fist < 0.3;
**δ_x = 0** and **δ units are millimetres** (‖vec‖ vs `delta_mag_mm` < 0.5 mm);
`h_commit` is the **corpus constant 1.1277 m** on every take; `L6.source` is
`contact_ref_reyawed` on every take; the reachability cap engages on exactly 3 takes,
all P3; **registration is forward** (`L2.p_robot_mocap` lands on the base origin, < 10 µm);
and the end-to-end check — the loader's own separation reproduces the export's
`contact.sep_mm`.

**Two findings, both worth acting on now.**

### F1 — ⚠ the contact annotation is noticeably worse on P1 than anywhere in D2

`notes/d3/contact_annotation.json`. Median |export − loaded| separation at contact:

| | D3_P1 | D3_P2 | D3_P3 | D2 (all five sessions) |
|---|---|---|---|---|
| median | **2.12 mm** | 0.89 mm | 0.50 mm | 0.25 – 0.46 mm |
| max | **9.60 mm** | 3.35 mm | 1.62 mm | — |
| takes > 3 mm | **6** | 1 | 0 | — |

⚑ **It is not the one-frame offset.** The measured terminal closing rate is
0.16–0.19 mm/frame in all three sessions, so the frame between the last pre-contact
sample and the annotated contact instant predicts ~0.2 mm. On the worst take
(P1/seg 17) the fist sits flat at 70.0 mm for the final 33 ms while the export
annotates 79.5 — a **stationary** geometry disagreeing by 9.6 mm, which no timing
explanation covers. That value matches the loaded separation **221 ms earlier**, so the
annotation appears to take its value from a different instant than `contact.t` on those
takes.

**Consequences, in order of how much they cost:**
- **Model-side: none.** The training window is bounded by `contact.t`, and the model
  reads the streams, not the annotation.
- **Metric-side: real but bounded.** Every arrival-family metric reads `sep_mm` /
  `dz_mm`. ⚑ **Compute separation from the loaded streams, not from the annotation**,
  wherever it is available — the loader already does.
- **Capture-side: worth one look before P4.** Six takes in one session is not a
  detector that is broken; it is a detector whose *reported value* and *reported time*
  can come apart. Cheap to check at the source.

### F2 — ⚑ `DEFECTS.md` §4 is half right, and the half that is wrong points at the wrong subject

Re-measured, not inherited (`linregress` on `realized_order_idx`, P2/P3 as controls):

| claim (`DEFECTS.md` §4) | re-measured | verdict |
|---|---|---|
| P1 relative orientation at contact drifts **+12.4°**, monotone across quartiles, P2/P3 flat | **+10.4°, t = +3.81, p = 0.0005**; quartiles **151.8 → 157.6 → 156.8 → 162.6°** (doc: 152.4 → 157.2 → 157.6 → 162.7); P2 −0.9° (t = −0.30), P3 −0.8° (t = −0.43) | ✅ **CONFIRMED** |
| P1 `contact_dz_mm` drifts **+14 mm** | **−2.5 mm, t = −0.14, p = 0.89** | ❌ **NOT REPRODUCED** |
| P2 and P3 flat in **every** channel | **P3 `contact_dz_mm` +12.9 mm, t = +1.69, p = 0.099** — the largest dz trend in the corpus | ❌ the dz trend is on **P3**, not P1 |

**What still binds:** the orientation drift is real, it is P1's, and it reaches contact
scoring — so ⛔ **P1's `on-face %` is still not a session constant** and the handling in
`DEFECTS.md` §4 stands. **What changes:** the `contact_dz_mm` line should be corrected,
and **P3 needs the same treatment P1 was given** — its dz trend is weak (p = 0.10) and
n = 44, so it is a watch item, not a defect, but it is unflagged today.

⚠ Read F2 with F1 attached: `contact_dz_mm` is the same annotation family F1 just found
to be softest on P1. The orientation drift is computed from the **streams** and is
unaffected.

---

## Phase 2 — corpus health and admission QC

Built (siblings, nothing existing edited): `experiments/d3_contact_offset.py`,
`experiments/d3_prop_face.py`, `experiments/d3_take_qc.py`. The prop-face geometry and
every landing/margin helper are **imported from `d2_prop_face`, not copied** — same prop
(`h_tool_realized` 0.378 on all 132 takes), so the two corpora are scored by the same code.

### 2.2 The per-subject fixture offset — **gate PASS**, one session anomalous

`notes/d3/contact_offset.json`. Built from the corpus's own `k` latches
(`contact_ref_windows.npz`), **pass 2 only** — assigned by timestamp against
`calibration_steps`, not by rep index — median over each 3 s window, per latch, never the
node's accumulating published pose.

| | admitted | ‖r‖ | export's own figure | Δ | within-donning sd | between-donning shift | latch stillness p1/p2 |
|---|---|---|---|---|---|---|---|
| P1 | **5**/6 | 81.49 | 81.58 | −0.10 | 4.09 mm | **25.07 mm** | **13.9 / 14.3 mm** |
| P2 | 6/6 | 74.73 | 74.75 | −0.02 | 2.15 mm | 8.00 mm | 2.6 / 4.2 mm |
| P3 | 6/6 | 67.59 | 67.56 | +0.03 | 2.15 mm | 8.80 mm | 4.9 / 3.4 mm |

⚑ The computed reference reproduces the exporter's independently-derived
`fixture_offset_mm_donning2` to **≤ 0.10 mm** on all three — a real cross-check, since the
two paths share no code.

**Two findings.**
- ⚠ **P1's latches are unreliable and P1's donning shift is 2–4× D2's.** Within-donning
  scatter is in D2's family (2.3–4.5 mm) for all three, but P1 shifted **25.1 mm** between
  donnings against D2's 5.9–11.8 mm, and its latch windows moved 14 mm where P2/P3 moved
  3–5. `CALIBRATION.md` §6 already warns the arm was **slack during pass 2** — this
  quantifies it on the channel that matters, and P1 is where it bit.
- ⚑ **The between-subject spread that actually reaches the model is 14.0 mm, not 21 mm.**
  The 21 mm quoted in `CELLS.md` §4.5 / `CALIBRATION.md` §5 as *"the term that reaches the
  model"* is the **donning-1** range (86.1 − 65.0). Every take ran under **donning 2**,
  whose range is 81.6 − 67.6 = **14.0 mm** — and the docs' own rule (*"the between-donning
  term never enters the corpus"*) is what says so. The threat is real but a third smaller
  than documented.

### 2.3 ⚑ `on-face %` — **kill criterion 2 is triggered, and the reference is not resolvable here**

`notes/d3/prop_face.json`. Demonstration only, deliberately: no model has been fitted, and
the demonstration is the control that makes the QC readable because it is **not fitted**.

| | P1 | P2 | P3 | **pooled** | D2 |
|---|---|---|---|---|---|
| on-face % (**latch**, primary) | **72.7** | 93.2 | 81.8 | **82.6** | **93.4** |
| on-face % (demo-LOO, robustness) | 81.8 | 79.5 | 95.5 | **85.6** | **93.4** |
| reach % | 63.6 | 65.9 | 52.3 | 60.6 | 75.9 |
| on-face % at 15 mm fist dilation | — | — | — | 96.2 | **100.0** |
| misses vertical / lateral | | | | **100 % / 4.3 %** | every miss vertical |

**The corpus is landing on the prop less reliably than D2 did, and it is not an artifact of
the reference alone** — the deficit is 7.8 points even under the reference derived from the
demonstrations themselves. But **the reference is genuinely unstable here**, which D2's was
not: §81 recorded 93.4 % under *both* references, while D3's per-subject rates **swap**
(P2 93.2 → 79.5, P3 81.8 → 95.5) when the reference changes.

⚑ **The mechanism is a systematic vertical offset, and it is the same sign on all three
subjects.** Demonstrated contacts land **14.6 / 19.2 / 17.0 mm below** where a deliberate
square press puts the fist (D2: 5–14 mm, and read as *scatter*, not a systematic offset).
The sign was verified rather than assumed — landing height correlates at r = 0.65–0.99 with
how far the fist marker sits above the EE tracked point in world-up — and **every one of the
23 misses is low**, at −25 to −39 mm against a **±25 mm** vertical half-extent. A systematic
15–19 mm offset therefore consumes 60–76 % of the vertical tolerance, which is the whole
arithmetic of the 11-point drop.

⛔ **Whether this is a bad reference or a real placement offset cannot be decided on
P1–P3**, because **every latch in all three sessions lands before the first take**
(`CALIBRATION.md` §5) — nothing brackets the take phase, so a change in the arm's state
between calibration and takes is unmodelled and unmeasurable. ⚑ **The protocol already
added a closing latch from P4, and that is exactly the measurement that settles it:**

- closing latch ≈ opening latch → the ~15 mm offset is **behavioural** (where on the fist
  contact happens — D2's §84 finding that this vector is a behavioural variable, not a
  fixture constant), and the response is **face geometry or commit placement**, i.e. §98's
  route 3: *a taller contact face buys more than a better estimator*;
- closing latch ≠ opening latch → the **reference** is the problem, P1–P3's on-face rates
  are understated, and the fix is the stiff-arm / bracketing-latch protocol already in hand.

**Either way this is worth knowing at three subjects rather than at eight**, and either way
it does not touch the model's input channel — `contact_sep_mm` is flat on P1 and the
training signal is unaffected.

### 2.1 Admission QC — **21.7 % rejected against D2's 11.4 %**

`notes/d3/take_qc.json`. Same three gates at **unchanged thresholds** — re-deriving them on
D3's realized distribution would destroy the only thing the port is for.

| | fail | D2 |
|---|---|---|
| `demo_on_face` | 18 (13.6 %) | — |
| `no_lunge` (`ca_wait_ms > 0`) | 10 (7.6 %) | — |
| `not_too_late` (`sep ≥ 100 mm`) | 0 | does not bind |
| **rejected, bump takes** | **26 / 120 = 21.7 %** | **33 / 290 = 11.4 %** |
| per subject | P1 31.8 %, P2 6.8 %, P3 22.7 % | — |
| families (contact-only / coord-only / both) | 17 / 9 / 1 | 12 / 9 / 5 |

⚑ **The two families are again largely disjoint** — a landing test is still blind to how the
landing was reached, so both gates still earn their place.

**Three things to carry.**
- ⚑ **The contact gate had to be scoped to bump takes: cell A is exempt by construction.**
  An early-cue abort moves the EE 1–4 mm, so scoring it against a landing test asks whether
  a take that was told to stop stopped. Five of the 23 original contact failures were
  early-cue aborts. D2 had no abort cell, so this is new scope, and it follows the standing
  pre-registration that aborts are held out — but it was **found by running** and is declared
  rather than folded in.
- ⚠ **The contact gate inherits 2.3's unresolved reference: 28 of 120 takes flip admission**
  when the reference changes (18 fail under latch, 12 under demo-LOO). D2's gate did not
  depend on the choice.
- ⚑ **Ten takes where the arm launched before the fist moved, none of them flagged by the
  export.** `ca_wait_ms` median is **+402 ms** (the arm waits, as designed), but ten takes
  run **−29 to −1629 ms** — genuine lunges, not threshold noise. The export's `DEFECTS.md`
  §1 flags the *complementary* failure (`hold_s < 0.5 s`, the human launching before the arm
  settled, 3 takes on P2) and its three takes all **pass** `no_lunge`. Two criteria, two
  disjoint sets, and this is §86's lesson arriving on a new corpus: **a defect list is only
  as wide as the criterion that built it.**

### 2.4 / 2.5 — defects and the P1 drift

The export's `defect` column is joined into the loader's `meta` and **nothing is dropped**;
handling is a per-analysis decision. The P1 drift check was completed in Phase 1 (F2).


---

## Phase 2 review — three assertions promoted to gates, one hypothesis eliminated

Re-examined before extending. Everything Phase 2 reported stands; what changed is that
three claims which lived only in scrollback are now **checks inside the code**, and one
candidate explanation for the on-face deficit is **ruled out**.

| review item | outcome |
|---|---|
| ⚑ **Prop axis convention on D3** — asserted, never verified | **Now a hard gate in `d3_prop_face.py`**, and it holds: prop +x → base +X, +y → base −Z, +z → base +Y, all within **3.0–4.7°** of the convention D2 verified on its own 290 takes. Had it not held, *"every miss is vertical"* would have been a statement about the wrong axis — §77's fourth instance, and it was one unverified assumption away |
| ⚑ **Latch windows are in the base frame** — assumed from the field values | **Now asserted per latch**: the window's own mean EE attitude must reproduce the node's published `quat_xyzw_base` within 2°. Passes on all 18 latches. This is the class of error that leaves every count and label intact |
| ⚠ **Latch vs take registration** — never compared | **Priced and eliminated.** The two differ by 9.0 / 4.4 / 2.0 mm in *translation*, but read where the error is felt (§85 — apply both to the commit point) it is **3.21 / 1.57 / 0.76 mm**. So it contributes at most ~3 mm of P1's 19 mm offset and under 2 mm elsewhere: **not the mechanism.** ⚑ The §85 ratio reproduces on a fresh corpus — 2.57–2.81× against D2's 2.1–2.7× |
| **Featurizer cross-check** | `ca_wait_ms` medians **+346 / +479 / +390 ms** against the export's independently-computed operator lead **+410 / +500 / +490 ms** — differently defined, so agreement to ~0.1 s is the sanity check that `features_d2.onsets` behaves on D3 |
| Code | dead placeholder loop and a broken `reference()` helper removed; the onset cross-check now lands in the artifact instead of the terminal |

---

## Phase 3 — is each design axis still an instrument?

`experiments/d3_instrument_check.py` → `notes/d3/instrument_check.json`.

| # | axis | realized | reference | verdict |
|---|---|---|---|---|
| 3.1 | `d` | **dX/dd = +0.915**, R² 0.722, pooled with the cue as a covariate | export +0.95; D2 **1.00** | ✅ **working** |
| 3.2 | δ ladder | realized query separation **212 / 203 / 234 mm** (derivation frame) | export 230 / 221 / 256 | ✅ **spans** |
| 3.3 | `hand_start_cue` | **3/3 level pairs separated pooled** (d′ 1.10–2.85) | export: *"treat as ~2 levels"* | ✅ better than documented, with one weak contrast |
| 3.4 | standoff | residual query shift **8–57 mm** against Z residual scatter 18–46 mm | **0.0 mm — an identity** | ✅ **cancels on all three** |
| 3.5 | commit height | 1.1277 m on all 132 takes; stature spans 161 mm | constant-height rule | ✅ as designed |
| 3.6 | fixture offset | slope **+0.69** to contact separation | export 0.75 | ⚠ magnitude only — **not identified at n = 3** |
| 3.7 | cell A | early **1.0–4.1 %** EE travel, fist stops 185–319 mm; late **16–66 %**, fist reaches 89–137 mm | export: early 1–4 % / 186–319; late 18–56 % / 90–120 | ✅ reproduces; the split is real |

**Four things worth carrying.**

### ⚑ 3.4 — the naive standoff test fired a false alarm, and the reason is general

Read the obvious way — P-cell takes against the Z cell — P1 appears to move **207 mm** in a
frame where the prediction is a flat **0.0 mm**, which is kill criterion 1. It is an
artifact: **the P cell crosses `hand_start_cue`** (P1's four P takes are `forty_five` /
`at_side` / `hip_front` / `forty_five`) and on P3 it crosses `d` as well (180 / 190 mm,
where the cap engaged), while **every Z take is `at_side` at `d` = 160**. Since 3.3 measures
the cue at 86–166 mm of commit-frame X, the raw comparison **charges the cue to the stance**.

Residualising `hand_start_cue` and `d` first — regress the query on them over the non-P
takes, then score P takes as residuals — the shifts drop to **8–57 mm against a Z residual
scatter of 18–46 mm, and standoff cancels on all three subjects**. The identity holds and the
derivation is doing what it claims.

⚠ **The formula was never wrong; the comparison set was drawn from the wrong place** — §77's
signature, arriving on the first corpus that crosses a factor inside the cell that tests an
identity. **Carry it forward: D3 crosses `hand_start_cue` over all 38 non-Z takes, so *any*
per-cell comparison on this corpus is cue-confounded unless the cue is controlled.** That is
new relative to D2, where no such factor existed.

### ⚑ 3.2 — the lateral ladder is ~3× smaller in the model's input space than in the design

The δ ladder spans **212–234 mm** in the derivation frame, matching the export. But the same
separation measured in the **model commit frame** — the space the model actually sees — is
only **63–73 mm**, and the query's lateral spread there is **~1 mm**.

That is not a failure, it is construction: `commit_frame_d2` builds +X along the robot→fist
bearing, so the fist at commit lies in the X–Z plane with Y ≈ 0 on every take, and a lateral
δ enters as a **rotation of the frame** rather than as a lateral coordinate. ⚑ It is the
mechanical form of the confound `CELLS.md` §2.3 names — *bearing and displacement cannot be
told apart here* — and it applies identically to D2, so it is a **clarification of what the
instrument does, not a D3 regression**. It does mean the corpus buys less lateral coverage
*in the input space* than the design figure suggests, which is worth stating plainly when the
coverage claim is written.

### ⚑ 3.3 — `hand_start_cue` is stronger than the export credits, with one weak contrast

The export's advice is *"treat this as ~2 levels, not 3"*, from raw millimetre gaps. Read as
**separation ÷ within-level scatter** — which is what decides whether a factor is an
instrument — all three pairs separate pooled:

| pair | gap | d′ |
|---|---|---|
| `at_side` ↔ `hip_front` | 152 mm | **2.85** |
| `at_side` ↔ `forty_five` | 98 mm | **2.29** |
| `forty_five` ↔ `hip_front` | 54 mm | **1.10** |

Per subject: P2 and P3 separate 3/3; **P1 fails only `forty_five` ↔ `hip_front`** (29 mm,
d′ 0.78). So the factor is usable as three levels, but `forty_five` ↔ `hip_front` is the weak
contrast on every subject (d′ 0.78–1.86) and is the one to widen. ⚑ **The capture-side ask
narrows accordingly**: not *"re-cue the levels"* but *"push `forty_five` away from
`hip_front`"* — a smaller, more precise change, and it is available for P4.

### ⚠ 3.6 — the fixture offset does reach contact, and it is still not identified

Slope **+0.69** against the export's 0.75, R² 0.993 — but that R² is three points with no
replication, and the pairwise deltas (+6.8 → +5.3, +13.9 → +9.5, +7.1 → +4.2 mm) are the
whole dataset. ⛔ **A magnitude, not a coefficient.** What is solid is the direction and the
scale: a **14.0 mm** between-subject spread (Phase 2.2, donning 2 — the donning that reaches
the corpus) propagating to contact at roughly two-thirds. It sits **inside the model's own
input channel with no deployment counterpart**, and the honest next step is to re-test at
n = 8 rather than to model it.


---

## Phase 4 — the KMP, and the D2 comparison

Everything frozen from D2 and nothing re-tuned: input `[sep, closing speed]`, hold
subsampled at fit time, hyperparameters unchanged from the D1/D2 fit, the §57
closing-speed gate applied to the KMP arm (the configuration D2's curve was scored in),
and the k-NN at k = 100 carried deliberately per §89.5.

### 4.1 Within-subject, D3_P2 — the machinery lands

`notes/d3/kmp_w5.json`. Subject declared before running: P2 is the session with the fewest
problems on every Phase 1–3 channel. LOTO within subject, 44 takes.

| arm | approach RMSE | `frac_err` | pos@contact | never-arrives |
|---|---|---|---|---|
| **kmp `[sep, closing]`** | **19.6 mm** | **0.290** | **27.7 mm** | **15.0 %** |
| kmp `[sep]` | 23.1 mm | 0.355 | 31.1 mm | 20.0 % |
| `dist` | 29.9 mm | 0.437 | 37.4 mm | 30.0 % |
| `hold` | 69.0 mm | 1.000 | 91.2 mm | 97.5 % |

The frozen bar is met: the map beats `dist` on the approach window **and** on the
never-arrives rate, which is the part a 1-D lookup structurally cannot do. Closing speed
earns its place again (−3.5 mm, −5 points of never-arrives). ⚑ **A sanity read, not a
result** — one clean subject, and the claims live in 4.2.

### 4.2 ⚑ LOSO — the model transfers at D2's k = 2 level, and the degenerate cell FAILED

`notes/d3/loso.json`. Three folds, each training on **two bodies**, so the comparator is
D2's person curve at k = 2 (on-face 91.72 %, RMSE 22.01 mm), **not** its five-fold LOSO.

| fold | demo | **kmp gated** | knn k=100 | `dist` | `hold` | kmp RMSE | cov median |
|---|---|---|---|---|---|---|---|
| P1 | 72.7 | **86.4** | 86.4 | 84.1 | 56.8 | 32.4 mm | 1.06 |
| P2 | 93.2 | **95.5** | 93.2 | 77.3 | 40.9 | 21.4 mm | 0.29 |
| P3 | 81.8 | **90.9** | 86.4 | 93.2 | 81.8 | 17.7 mm | 0.035 |
| **pooled** | **82.6** | **90.9** | 88.7 | 84.9 | **59.8** | **23.8 mm** | — |
| *D2, k = 2* | *93.45* | *91.72* | *91.32* | *71.44* | *—* | *22.01 mm* | *—* |

**Four readings, in order of how much they matter.**

⚑ **1. Transfer is intact.** The KMP reaches **90.9 %** on-face against D2's k = 2 value of
**91.72 %**, and 23.8 mm approach RMSE against 22.01 — i.e. **a D3 fold trained on two
bodies performs like a D2 fold trained on two bodies**, on a corpus whose commit rule, cell
structure, start-posture factor and marker set all changed. That is the single most
reassuring number in this check.

⚑ **2. But the DEMONSTRATION's bar fell 10.8 points and `hold`'s rose 50.** This is the
finding that matters most for the contribution, and it is kill criterion 5's concern
arriving in a different currency than expected:

| | D2 | D3 | change |
|---|---|---|---|
| demonstration on-face | 93.4 % | 82.6 % | **−10.8** |
| `hold` (stay at commit) on-face | **9.7 %** | **59.8 %** | **+50.1** |
| demonstration − `hold` | **83.7 pts** | **22.8 pts** | **−60.9** |
| EE travel (median) | 95–117 mm | 71–100 mm | lower |

**The margin the seam exists to fill has shrunk from 83.7 points to 22.8.** On P3 `hold`
(81.8 %) *equals* the demonstration (81.8 %) — a robot that never moves lands on the prop as
often as the person's own demonstrations did. The commit is now placed close enough to where
contact happens that "stay still" is a much better policy than it was on D2, which is the
derived commit working *and* the KMP having less left to earn. ⚠ Part of this is the
reference offset from Phase 2.3 — an unresolved 15–19 mm systematic — so the exact size is
uncertain; **the direction is not**, and it is corroborated by EE travel independently.

⚑ **3. The degenerate cell FAILED, and it sets a resolution floor under everything else.**
Refitting a fold on the **same demonstrations in a different order** — nothing else changes —
moves the result. Quantified over five shuffles plus the loader order per fold
(`notes/d3/order_dependence.json`, 18 fits):

| fold | approach RMSE spread | on-face spread | cov spread | (fold cov median) |
|---|---|---|---|---|
| P1 | **4.67 mm** | **6.8 pts** | 0.385 | 1.06 |
| P2 | 2.46 mm | 4.5 pts | 0.160 | 0.29 |
| P3 | 1.48 mm | 2.3 pts | 0.039 | 0.035 |

§97 found this order-dependence in `correspondence_gmr_reference` — its reference inputs come
from `np.linspace` over the **concatenated sample index**, so re-ordering the demonstrations
moves where they land — and recorded it as *"harmless while the loader order is
deterministic"*. That remains true for **reproducibility**; it is not true for
**interpretation**. On P1 the training order alone accounts for **4.67 mm**, against a
volume-matched control spread of 5.5 mm: **permuting the training set costs almost as much as
re-drawing the entire test set.**

⚑ **And the sensitivity is not random — it tracks the covariance exactly** (P1 > P2 > P3 in
both). The fits least constrained by data are the ones most sensitive to where the reference
points land, which is the mechanism behaving as §97 described rather than noise.

⚠ **Scope, stated so it is not over-read.** This is *not* a claim that D2's numbers carry the
same spread: D2's folds train on 232 takes against D3's 88, and the effect should shrink as
the training set grows. It **is** a claim about every comparison on a small corpus —
including all of D3 until n = 8. ⛔ **Do not "fix" it by sorting the demos**: a canonical
order makes the number reproducible without making it correct, and hides the sensitivity
instead of removing it. Measuring it on one D2 fold would cost one fit and would settle the
scope — but D2 is frozen, so that is **Eric's call, not this workspace's**.

⚠ **4. Almost nothing at fold level is readable.** Eight volume-matched control draws span
**5.5 mm** of RMSE and **13.7 points** of on-face, and training order alone contributes up to
4.67 mm / 6.8 points of that. So `dist` beating the KMP on P3 (93.2 vs 90.9), the k-NN
trailing by 2.2 points pooled, and every fold-to-fold difference are **inside the noise** —
D2's finding again, and the reason §78 says not to decide on decimal places. The only
fold-level quantity that clears its own floor is the identity cost on P1 (+12.8 mm).

⚑ **The covariance behaves.** It spans **30×** across folds — 1.06 (P1) / 0.29 (P2) / 0.035
(P3) against a control mean of 0.050 — and it is **highest on P1, the session that is worst
on every other channel measured in Phases 1–3**. The model's uncertainty rises exactly where
the data is unlike its training set, which is §70/§89's calibrated-competence result
reproducing on a fresh corpus. It is also the one metric here that does *not* inherit
test-set draw noise, being model-internal.

⚠ **One reading to refuse.** On P1 and P3 the model scores **above its own demonstration**
(86.4 vs 72.7; 90.9 vs 81.8). That is **not** the model outperforming the human: it is
trained on *other* bodies, so it predicts a pooled commit-relative correction and regresses
toward the training mean — and if each session's contacts sit low by an idiosyncratic amount,
the pooled prediction lands nearer the face centre by construction. What it *is* is further
evidence that the low demonstration rate is a **per-session placement/reference offset**
rather than something in the training signal.


### 4.3 ⚑ Cross-corpus transfer — the sharpest test available, and it cost two fits

`notes/d3/cross_corpus.json` (+ `notes/d3/loso_bump_only.json`, the matched within-corpus
reference). Every other item asks whether D3 *looks* like D2; this asks directly whether a map
fitted on one works on the other. Aborts are excluded from both test sets, and the matched D3
LOSO was re-run on the same 120 bump takes so the comparison is exact rather than approximate.

| | demo | **kmp gated** | knn k=100 | `dist` | `hold` | RMSE |
|---|---|---|---|---|---|---|
| **D3 own LOSO** (2 bodies, 88 takes) | 85.0 | **94.2** | 91.7 | 87.5 | 61.7 | 23.5 mm |
| **D2 → D3** (5 bodies, 290 takes) | 85.0 | **92.5** | 75.8 | 81.7 | 61.7 | 20.2 mm |
| **D3 → D2** (3 bodies, 132 takes) | 93.4 | **86.6** | 81.0 | **36.2** | **9.7** | 24.1 mm |
| *D2 own LOSO* (4 bodies, 232 takes) | *93.4* | *91.7* | *92.1* | *72.8* | *9.7* | *21.5 mm* |

**1. ⚑ Transfer is intact, and the pre-registered prediction passes.** A model trained on
D2's five bodies scores **92.5 %** on D3 against D3's own two-body LOSO at **94.2 %** — a
1.7-point difference, inside the 6.8-point order floor, with better RMSE (20.2 vs 23.5 mm).
**The changed commit rule, cell structure, start-posture factor and marker set did not break
the map.** The prediction was *"at least as well as D3's own two-body fold"*; realized, the
two are **indistinguishable**, which is the strongest form this corpus can resolve. (It also
does not show the *gain* more bodies might buy — consistent with §89's curve being flat past
two bodies.)

**2. ⚑ Under corpus shift the learned map separates from BOTH baselines, by margins far
outside the floor — and this is a claim neither corpus could make alone.**

| | within corpus | across corpora |
|---|---|---|
| kmp − `dist` | +18.9 pts (D2) | **+50.4 pts** (D3→D2: 86.6 vs 36.2) |
| kmp − `knn` | −0.4 pts (D2) | **+16.7 pts** (D2→D3: 92.5 vs 75.8) |

`dist` is a 1-D table keyed on separation, so a corpus whose commit placement moved sends it
to the wrong correction — it falls from 72.8 % to **36.2 %**. The k-NN averages its 100
nearest neighbours, so off-support queries average a region that is not near the query — it
falls from 92.1 % to **75.8 %**. The KMP's **global** map degrades far less. ⚑ This is §86's
mirror and §89.5's *"one logged direction, not a separation"* becoming a separation: within a
corpus a local averager tracks the KMP at every point, and **under distribution shift it does
not.** ⚠ It is one fit per direction and the training volumes are deliberately unmatched, so
it is a **direction with a large magnitude**, not a coefficient — but 50 points is not a
decimal-place argument, and §78's rule about not deciding on decimals cuts the other way here.

**3. The margin collapse, measured by one script on both corpora in a single run.** `hold` is
not fitted, so its two rows are directly comparable: **9.7 % on D2, 61.7 % on D3.** Same code,
same face geometry, each corpus's own latch reference. This is the Phase 4.2 finding without
the cross-run caveat.

**4. D2_05 stays the hard body.** Under a D3-trained model it collapses to **56.9 %** against
its own demonstration's 87.9 % — worse than the 67.2 % it scored under D2's own LOSO (§89).
The one fold §89 said *"is never rescued"* is not rescued by a different corpus either.

⛔ **One reading to refuse: the covariance columns are not comparable across directions**
(0.261 for D2→D3 against 0.039 for D3→D2). Predictive variance scales with the training set
that produced it, so two differently-trained models cannot be ranked by raw eq.26 magnitude.
The comparable form is §70's **amplification** — uncertainty rise ÷ error rise — and it is not
computed here.

### 4.4 The hold-subsampling sweep — the export's open question, answered as far as it can be

`notes/d3/hold_sweep.json`. LOSO across all three folds at each policy, so the ratio is not
confounded with which body is held out.

⚑ **One correction to the premise first.** The export's ladder (1× / 2× / 4× / 8× / 16×
decimation → 50.2 / 33.5 / 20.1 / 11.2 / 5.9 % hold share) is written as though nothing had
been cut. **The shipped D2 fit-time policy already cuts harder than the bottom of that
ladder**: `features_d2.subsample_hold` keeps hold frames at **10 Hz** against a 240 Hz stream
— a ~24× decimation — taking D3 from **62.7 % hold to 7.8 %**, and 78 027 frames to 28 537.
So the live question is not *"should the hold be cut"* but *"is the cut D2 froze still right"*.

| policy | hold share of retained | frames kept | on-face % | approach RMSE | `frac_err` | never-arrives |
|---|---|---|---|---|---|---|
| raw (as exported) | 62.7 % | 100 % | **93.20** | 25.54 mm | 0.430 | 24.6 % |
| 40 Hz | 23.5 % | 45.0 % | 90.17 | 22.60 mm | 0.373 | 27.2 % |
| 20 Hz | 13.8 % | 39.4 % | 91.70 | 23.84 mm | 0.400 | 26.3 % |
| **10 Hz (shipped)** | **7.8 %** | 36.6 % | 90.93 | 23.83 mm | 0.418 | 32.3 % |
| 5 Hz | 4.4 % | 35.1 % | 90.17 | 23.10 mm | 0.392 | 32.3 % |
| 2.5 Hz | 2.6 % | 34.4 % | 89.40 | 22.42 mm | 0.381 | 26.3 % |

**The whole ladder spans 3.8 points of on-face and 3.1 mm of RMSE — smaller than the
training-order floor measured in 4.2b (6.8 points, 4.67 mm).** ⛔ **So the ratio is not
resolvable on this corpus**, and picking a value from this table would be picking noise.

Two things can still be said, and they are worth saying because both cut against expectation:

- ⚑ **The export's stated concern is not observed.** It predicts that a kernel fitted at
  capture density *"will put its mass on the hold and under-resolve the closing phase — the
  part that actually sets contact placement"*. The contact-placement metric is `on-face %`,
  and the raw arm scores **highest** on it (93.20). The concern is reasonable a priori; it is
  not visible here.
- ⚠ **The two metrics point in opposite directions.** Keeping the hold is mildly better for
  on-face (93.2 → 89.4 as it is cut away); cutting it is mildly better for RMSE
  (25.5 → 22.4). Both trends are inside the floor, but the *direction* is a reminder that
  pooled RMSE is dominated by the hold and would have answered this question by assuming it —
  which is why the reading rule was frozen on `on-face %` before the sweep ran.

**Recommendation: keep the shipped 10 Hz policy.** Not because it wins — nothing wins — but
because it is D2's frozen value, changing it would break the D2↔D3 comparison for no measured
gain, and **the honest statement is that this corpus cannot resolve the ratio.** ⚑ Re-run the
sweep at n = 8, where the order floor will be smaller and the folds more numerous; that is
when the question becomes answerable.


### Phase 4 in one paragraph

**The model is fine; the corpus is what moved.** The KMP transfers across D3's bodies at
D2's k = 2 level (90.9 vs 91.72 % on-face), a D2-trained model works on D3 indistinguishably
from D3's own LOSO, and under corpus shift the learned map pulls **50 points** clear of the
lookup and **17** clear of the k-NN — a separation neither corpus could demonstrate alone.
What changed is the **job**: the demonstration's own on-face bar fell 10.8 points while
`hold` rose from **9.7 % to 61.7 %**, so the margin the seam exists to fill has gone from
**83.7 points to 22.8**. And two measurement floors were established that bound every number
above — training-order sensitivity up to **4.67 mm / 6.8 points**, and volume-matched control
draws spanning **5.5 mm / 13.7 points**.


---

## Phase 5 — what left this workspace

| deliverable | where | for whom |
|---|---|---|
| **the verdict** | the MIDWAY VERDICT block at the top of this file | the person running P4 |
| **the capture asks** | [`CAPTURE_ASKS_P4.md`](CAPTURE_ASKS_P4.md) — 10 items, six of them free | the capture side, **before P4 records** |
| **the outbound write-up** | `kmp_development.md` **§99** (corpus + design axes) and **§100** (the KMP, cross-corpus, the margin collapse) | the project |

**§99/§100 append from 99 as the split rule requires** — numbering is global across the live
and archive files and never restarts — and both carry the same scope banner: **interim, n = 3,
pre-registered, D2 as a reference column and never merged**. The `§-INDEX` in both files is
updated to 100 sections.

⚑ **Three things are queued for the n = 8 re-run rather than answered here**, and each has a
named reason: the **reference question** (99.3 — the closing latch decides it, and it is
already in the protocol), the **hold-subsample ratio** (100.5 — the whole ladder is inside the
training-order floor), and the **fixture-offset covariate** (99.5 — three points, no
replication). ⛔ None of the three is a judgement call being deferred; all three are
measurements this corpus cannot make.

**One question left for Eric, not for this workspace.** The training-order floor (100.2) was
measured on D3 only. Measuring it on **one D2 fold** would cost one fit and would settle
whether it is a small-corpus effect or a property of `correspondence_gmr_reference` at every
training size — but **D2 is frozen and its multiple-comparisons budget is spent**, so opening
it is a project-level decision.


---

## Phase 5 addendum — the recruitment ask was challenged, checked, and WITHDRAWN

**Eric, 2026-08-23:** *"we have no ground truth understanding of preferred fist-bump height —
I am recruiting people who happen to not fit a linear model we don't even know is right. I
will recruit varying height, but I don't think there needs to be stress about this."*

**Correct, and the check makes it stronger than "don't stress."** `notes/d3/dose_frame.json`,
`experiments/d3_dose_frame.py`; written up as `kmp_development.md` **§99.7**.

| | result |
|---|---|
| r(stature, preferred height) | **−0.007** on D2's five (Spearman **0.00**, over 274 mm of stature); **−0.50** on D3's three; **−0.072** pooled at n = 8 |
| is *"tall with low preference"* a rare type? | **No — D3_P1 already is one**: tallest body in the corpus, second-lowest preference |
| can the D2 confound recur on D3? | **No, structurally.** D2's commit was `α · head_height`, so r(stature, dose) = **+0.881** *by construction*. D3's commit is a constant, so the dose is a pure function of preference — which is stature-independent |
| was the D2 collinearity even likely? | **No.** P(\|ρ\| ≥ 0.9 \| independent) = **1.7 % at n = 5**, **0.4 % at n = 8**. It was a 1-in-60 draw |

**The ask reduces to what was already planned — recruit across stature — for a different and
better-founded reason:** §89.3's *unlikeness* result (|head height − corpus mean| →
distance-to-support ρ = +0.90, jackknife-robust; linear stature only +0.40 and fragile). That
is **support coverage**, not preference. D3's three are 1.675 / 1.522 / 1.514 m, so
mid-stature bodies and a second tall one are what buy coverage. No constraint beyond that.

### ⚑ And the challenge turned up a real defect in the covariate itself

Chasing it exposed that **the published dose differences two different points on the same
kinematic chain, in BOTH corpora**. `recover_step2.py` reads `Observed_Hand` **marker z**;
`h_commit` is a prop **contact-face** height — verified: **1.1277 m is exactly the EE tracked
point in floor coordinates, reproduced to 0.1 mm on all three sessions.** The marker sits
**46–53 mm above** it at contact (D2: 48–54 mm — D2-1's documented fixture constant, arriving
a third time).

| | published | **contact-referenced** | mean | spread |
|---|---|---|---|---|
| **D3** | −15.1 / −41.3 / −16.3 mm | **+31.2 / +11.4 / +31.9** | **+24.8** | **20.5 mm** |
| *D2* | −30.0 … +49.8 mm | *+18.5 … +103.2* | *+61.3* | *84.7 mm* |

⚑ **The commit sits ABOVE preference in every session of both corpora, never below** — and
**D3 is better placed than D2 on both counts**, mean excess more than halved and spread down
**4×**. The constant-height rule did what D2-6 argued it was for.

⛔ **Checked as an explanation for the on-face deficit and ELIMINATED** — D2's excess is 2.5×
larger and D2 scored 93.4 %. The closing latch remains the discriminator.

⚑ **§77, instance 18 — the fixture-offset trap for the third time**, after the two `h_tool`
values and §88's ball model. *Before differencing two heights, state which point on the chain
each is measured at.* The arithmetic was never wrong; the terms were measured 50 mm apart.

### ⚑ Decision, and what the covariate demotion means for the remaining sessions

**Eric, 2026-08-23: continue the collection.** Recorded as `kmp_development.md` **§101**.

**Demoted, and it is a real reduction in scope:** `commit_height_residual` was a **mandatory**
covariate on D2 (D2-9 #6) and **does not carry to D3**. Four reasons, in order of how much
each settles:

1. **The rule that created the obligation is gone.** D2's commit was `α · head_height` →
   r(stature, residual) = **+0.881**, manufactured. D3's is a corpus constant, and **every D3
   subject is on one rule**, so D2_05's exception has no analogue.
2. **The measurement is noise-dominated where it would be used:** between-subject signal
   **26 mm** against a re-don delta of **18.5 and 46.7 mm on the same person**. A dose–response
   built on it would be fitting re-donning.
3. **The dose was in the wrong frame** — corrected, D3's excess is **+24.8 mm, spread 20.5 mm**
   against D2's +61.3 / 84.7. Small and tight; not a plausible driver of between-subject
   variation.
4. **The confound cannot recur** — preferred height is stature-independent, and at n = 8 the
   chance of rank-collinearity under independence is 0.4 %.

⛔ **What this is NOT.** It is not *"commit placement doesn't matter"*. It matters exactly as
much as before; it stopped being an **analysis axis** because it became a **constant with a
small measured offset**. That is the constant-height rule succeeding.

**So the remaining five sessions are for, in priority order:** (1) **resolve the contact
reference** — the closing latch gates both fired kill criteria and nothing offline substitutes
for it; (2) **shrink the measurement floors**, which is what makes §100's fold-level
comparisons unreadable today and falls with more bodies; (3) **support coverage** — mid-stature
bodies and a second tall one, on stature alone; (4) **re-run what this corpus could not
resolve** — the hold-subsample ratio, the fixture-offset covariate, and the person curve, where
§89's prediction for bodies 6–10 (*coverage and covariance move, accuracy does not*) becomes
testable for the first time.
