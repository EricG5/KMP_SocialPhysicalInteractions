# The write-up — claims, evidence, and the caveats that must travel with each

**Written 2026-08-19, after W12 (`kmp_development.md` §95). All offline work is closed.**
This is the plan of record for the mid-September submission. It is organised **by claim**
rather than by section, because this project's recurring failure mode is not a wrong number —
it is a **correct number quoted without the scope that makes it true** (§77, fifteen instances).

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

## 3. THE KMP-SPECIFIC CLAIM — it is calibrated uncertainty, and ONLY that

⚑ **This section changed twice in three days and the final form is the narrow one.** §75
restored the KMP's behavioural wins by scoring the **gated** KMP against an **ungated** k-NN;
§91 applied the gate to every arm and **withdrew them**.

| write | from |
|---|---|
| eq.26 covariance rises **2.63× / 5.31×** on the two stature extremes and **never drops below amplification 1** on any fold, while **both** k-NN proxies do | §70, §89.1 |
| Usable operating point: **79.7 % detection at 10 % false alarms** | §71 |
| *On an unfamiliar body the accuracy is matched by a simpler estimator; the self-knowledge is not* | §89.5 — **this is the sentence** |

**What must be withdrawn from any earlier draft:**

* ⛔ `hold_drift_mm` (creep) — **non-discriminating**. Gated, every arm is **0.00** (§91).
* ⛔ launch timing — gated, the **k-NN is better** (−25.0 vs −33.3 ms) (§91).
* ⚠️ smoothness — survives only as a **direction**. Swept over the same `k` grid, `k=2000` is
  **11 % smoother for +0.08 mm** of RMSE, inside the 0.5 mm noise floor (§91).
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
