# W-FRAME — does the STRUCTURE buy cross-user transfer? The alternative-frame comparator

**Written 2026-09-06 (Eric's ask).**

> ## ✅ STAGE 0 IS RUN AND IT PASSES — 2026-09-06
>
> **`check_frames` on ALL 352 D3 takes, re-cut: 0 failures.** The frame machinery ports from D2
> **unmodified**; D3 carries `p_Observed_Torso`/`q_Observed_Torso` and their `p_mocap_*` twins, so
> both alternative frames are constructible.
>
> | check | worst over 352 takes | bar |
> |---|---|---|
> | registration reproduces `meta['up_base']` | **3.5e-15** | < 1e-9 |
> | cross-body round-trip (Hand, not Torso) | **1.4e-08 µm** | < 1 µm |
> | orthonormality / right-handedness, all frames | **2.4e-15** | < 1e-9 |
> | ⚑ **un-framing round-trip, all 9 (in,out) pairs** | **2.7e-09 µm** | < 1 µm |
>
> ⚑ **The fourth is the one that licenses the comparison:** un-framing is exact, so RMSE differences
> between frames are **model** differences, not coordinate differences. **The D2-4 floor-plane trap
> (base +X is up, so a base-frame floor passes through the robot) is cleared by measurement, not by
> assumption.**
>
> ⛔ **STILL OPEN in Stage 0: the F1 reproduction gate** — `commit→commit` must reproduce
> `loso_n8_recut`'s invariant arm **fold-for-fold at |dev| = 0.0**. That needs the runner port
> below, and **without it the ablation is a lookalike, not the reported fit** (§133.2).
>
> **NEXT, and it is the real work:** `d2_frame_ablation.py` is D2-bound — it imports
> `dataset_d2.load_d2`/`SUBJECTS`, `d2_prop_face` and D2's admission. The port needs D3's loader,
> `d3_admission.sets`, the frozen re-cut and D3's prop-face scorer. **Estimated half a day; it is a
> sibling, and `d2_frame_ablation.py` must NOT be edited** (every D2 number stays reproducible).

> **THE ASK.** Contribution 1 is *the structure of the approach is what creates cross-user
> performance* — commit-pose definition, estimator-agnostic, LOSO steady across training bodies.
> The gap Eric names: **no alternative framing is shown to fail**, so a reviewer can say nothing
> else was tested. His prior eBIP work used a ground-projected head/torso frame and got poor LOSO
> because of arm length and differing approach paths. **That negative result belongs beside the
> positive one.**

---

## 1. ⛑ PUSHBACK FIRST — four things to settle before spending a run

### 1.1 ⚑ THIS IS ALREADY MEASURED — on D2, as §90. The gap is CITABILITY, not evidence.

W8/§90 ran the **full 3×3 input × output frame grid, 594 fits**, same folds, same gate, F1
reproducing `loso.json` **20/20 per fold**. `experiments/features_d2_frames.py` already implements
exactly the comparator asked for: ⚑ **`origin` IS the floor-projected torso, yaw-only frame** — the
eBIP construction.

| in→out | LOSO appr mm | within | control | **identity cost** | on-face % |
|---|---|---|---|---|---|
| **commit→commit** | **21.43** | 18.76 | 20.78 | **0.65** | 91.7 |
| `origin→origin` | **50.46** | 36.06 | 42.17 | **8.29** | 78.3 |
| `base→base` | 52.23 | 38.81 | 43.22 | 9.02 | 96.6 |
| `origin→commit` | 23.76 | 22.76 | 23.13 | 0.63 | 79.0 |
| `commit→origin` | 80.54 | 49.90 | 66.23 | 14.31 | 16.6 |

⚑ **The result Eric wants exists and is large:** the torso frame is **2.4× worse** on LOSO approach
RMSE and its **identity cost is 12.8× larger** (8.29 vs 0.65 mm).

⛔ **So the honest framing of this work order is REPLICATION ON CITABLE DATA, not discovery.** D3 is
the only reportable corpus (D2 is a pilot); §90 cannot be cited. That is a real and sufficient
reason to run it — but it is a **low-risk confirmation**, and it should be scheduled and described
as one. **Do not re-derive; port.**

### 1.2 ⛔ THE FRAME AND THE DERIVED COMMIT ARE ONE MECHANISM — say "structure", not "frame"

§90's stated limit: *cannot separate the frame from the derived commit — on D2 they are one
mechanism.* **That carries to D3 unchanged**, because the commit frame is *defined* by the derived
commit pose. ⚑ Eric's own wording — *"the structure of the approach"* — is already the correct
claim. **A reviewer will press anyone who says "the frame".**

⚑ **AND THE CONFOUND IS LESS DAMAGING THAN IT LOOKS (Eric, 2026-09-06), because the commit
derivation is justified on its OWN terms, independently of any frame choice.** The commit rule
places the prop **live, per person**, at a height and standoff derived from that person's observed
body — it earns its place as *good physical placement for this individual*, and it would be the
right thing to do whatever frame the model were then expressed in. ⛑ **So the two halves of the
structure are separately motivated even though this corpus cannot separate them statistically:**
the derivation is defended by **placement**, the frame by **the ablation below**.
⛔ That is an argument, not a measurement, and it must be labelled as one — but it means a reviewer
who presses the confound gets a principled answer rather than a shrug.

✅ **But the grid DOES buy a partial decomposition, and it is the strongest part of §90:**
`origin→commit` scores **23.76** (near commit→commit's 21.43) while `commit→origin` scores
**80.54**. **The OUTPUT frame carries the effect; the input frame barely matters** — the within-D2
replication of track C §25, without §25's pinned-reference caveat. **Carry that: it says the
correction's frame of expression is doing the work, which is a mechanism, not just a win.**

### 1.3 ⚠ "LOSO steady from 1 to 6 bodies" IS NOT WHAT THE D3 FLOOR SAYS

§132.7 (W-LOWDATA arm A) measured the person curve on D3: endpoints `k` = 1 → 7 move **2.1–7.0
pts** against a **k = 1 within-fold draw spread of 58.4 / 41.6 pts** — **8–20× INSIDE the floor**,
and the frozen stop rule fired as a **NULL**.
⛔ **So the curve is flat because it cannot resolve anything at low `k`, not because steadiness was
measured.** *"Steady from 1 to 6 bodies"* overstates it; **"no resolvable dependence, floor
quoted"** is what the data supports. A reviewer who reads the floor will otherwise turn the
project's own rigour against it.
⚠ Also §125: person-curve saturation **survives for the KMP and FAILS for the k-NN** — it is
**estimator-specific**. ⛔ **Do not fold that into the estimator-agnostic claim.**

### 1.4 ⛔ `on-face %` CANNOT RANK FRAMES (§90.6)

`base→base` scores **96.6 % on-face** — better than the shipped commit frame — while its approach
RMSE is **2.4× worse**. A landing test is blind to an arm that never reaches the plane. **Primary
metric is approach RMSE + `place_mm`. `on-face %` is reported, never ranked on.**

---

## 2. THE PLAN — four stages, each gating the next

**Reuse, do not rebuild:** `experiments/features_d2_frames.py` (three frames, in/out independent,
`check_frames` round-trip) + `experiments/d2_frame_ablation.py` (runner, already emits
`within` / `loso` / `control` per arm and computes `identity_cost`). ⚑ **The `within` condition is
already the LOTO-style arm Eric asked to start with — it exists and needs no new code.**

### ⛑ STAGE 0 — the port gate (~15 min, no fits)

D3 carries `p_Observed_Torso`, `q_Observed_Torso` and their `p_mocap_*` twins, so both frames are
constructible. Run `check_frames` on D3 takes and require:
* the mocap→base registration round-trip passes (**D2-4: build the floor plane in MOCAP and convert
  once** — base **+X** is up, so a base-frame floor passes through the robot);
* `commit→commit` reproduces `loso_n8_recut`'s invariant arm **fold-for-fold at |dev| = 0.0**.
⛔ **Without that second gate the ablation is a lookalike, not the reported fit** (§133.2's pattern).

### STAGE 1 — the DIAGONAL, all three conditions (~30 min at 4 slots, ~168 fits)

Three complete alternative *structures*, which is what a reviewer wants — **not a factorial**:
`commit→commit`, `origin→origin`, `base→base`, each under **within (LOTO) · LOSO · volume-matched
control**.

⚑ **THE HEADLINE STATISTIC IS THE IDENTITY COST (LOSO − control), NOT THE LOSO LEVEL.** It is what
answers the obvious objection *"maybe the torso frame is just a worse frame"*: the `within` column
prices general quality, the identity cost prices **cross-user transfer specifically**. On D2 the
torso frame is worse on **both** (within 36.06 vs 18.76; identity cost 8.29 vs 0.65) — ⚑ **report
both, because they are different claims and the second is the contribution.**

⛔ Floors are mandatory (§130.4/§131.2). Under the invariant builder the **order floor is exactly
0.000**, so **one fit per cell** — the §133.1 saving.

### STAGE 2 — localise it to the OUTPUT side (~15 min, 2 arms)

Add `origin→commit` and `commit→origin`. Pre-registered: the **output** frame carries the effect.
This is the mechanism half and it is what makes §1.2's confound survivable.

### ⚑ STAGE 2b — THE LOSO CURVE OVER NUMBER OF TRAINING BODIES, PER FRAME (~40 min)

**Required (Eric).** `k` = 1…7 training bodies, LOSO, **for each of the three structures**, so the
claim *performance holds as bodies are added* is shown to be a property of **this** structure and
not of the task. Reuse `d2_ntrain_curve.py`'s design (natural + volume-matched arms), which the D3
lowdata driver already wraps.

⛔ **AND IT MUST CARRY ITS FLOOR, per §1.3.** §132.7 measured the k = 1 within-fold draw spread on
D3 at **58.4 / 41.6 pts** — so a *flat* curve is expected for **every** frame and proves nothing on
its own. ⚑ **The readable statistic is the SEPARATION BETWEEN CURVES at matched `k`, against that
same spread** — not the flatness of any one of them. If the three curves are indistinguishable at
every `k`, the honest report is *"no resolvable frame effect in the low-body regime"*, and the
Stage-1 identity cost carries the claim alone.
⚠ Draw the per-frame curves **with the floor band drawn on the figure**, and per §89's rule, **no
error bars that would show fold identity while looking like sampling noise** — per-subject lines
instead.

### STAGE 3 — is it ESTIMATOR-AGNOSTIC? (~free, no fits)

Repeat the Stage-1 diagonal with **`knn k=100`**. A k-NN needs no fit, so this is a query-time
sweep. ⚑ **This is the only place the estimator-agnostic claim gets measured** — and per §1.3 it
must be kept separate from the person curve, where §125 already found estimator-*specific*
behaviour.

---

## 3. PRE-REGISTERED PREDICTIONS — freeze before running

Because §90 exists, this is a **genuine replication test with real content**, not a fishing trip:

1. `origin→origin` identity cost **exceeds** `commit→commit`'s by a large multiple (D2: 12.8×).
2. `origin→origin` LOSO approach RMSE ≈ **2× or worse** than `commit→commit` (D2: 2.4×).
3. The **output** frame dominates the input frame (D2: `origin→commit` 23.76 vs `commit→origin`
   80.54).
4. The ordering is the **same for the k-NN** as for the KMP.

⛔ **FALSIFICATION, and it is a real possibility:** if `origin→origin`'s identity cost sits **inside
its control-draw floor** on D3, §90 does **not** replicate and the claim must be **scoped to D2** —
which, D2 being a pilot, would mean **withdrawing it from the paper**. ⚑ **D3 has 8 bodies against
D2's 5 and a corrected contact cut, so this is not a formality.**

---

## 4. WHAT THIS DOES NOT ADDRESS — state it, do not let a reviewer find it

* ⛔ **Frame vs derived commit stays confounded** (§1.2). Claim the structure.
* ⛔ **The eBIP result itself is not reproduced here** — different corpus, different task, different
  estimator. It is **motivation and prior**, not a D3 data point. Cite it as such.
* ⚠ **`origin` is a torso frame, not the eBIP head frame.** D3 carries `p_Hat_Observed`, so a head
  variant is a cheap fourth arm if the paper's narrative needs the exact prior construction.
* ⛔ **COMMANDED, not executed** (§78). This is an offline frame comparison and ranks nothing about
  what the arm does.

---

## 5. COST AND SCHEDULING

| stage | fits | wall (4 slots) |
|---|---|---|
| 0 port gate | 8 | ~15 min |
| 1 diagonal | ~168 | ~30 min |
| 2 output localisation | ~112 | ~15 min |
| **2b LOSO curve over bodies, per frame** | ~330 | **~40 min** |
| 3 k-NN | 0 | ~5 min |

⚑ **Roughly one hour forty of machine time, and it is entirely off the hardware critical path** — it
touches no deployment artifact, no store, no fixture. **Run it while the hardware session is
happening, not before it.**
