# Online interaction development — setup brief, 2026-09-06

**Written 2026-09-05 at the end of the D3 re-evaluation (§132).** This is the state to start
from tomorrow: what ships, what is decided, what may NOT be claimed, and the order of
operations. ⛔ **Everything below is COMMANDED, not executed** — offline work structurally
cannot tell you what the arm does (§78, §115.2). Closing that gap is the first hour's job.

---

## 1. What ships, and re-copy it

⛔ **RE-COPY THE ARTIFACT EVEN IF YOU COPIED IT YESTERDAY.** Everything in
`exports/knn_runtime/` was rebuilt on the frozen contact cut on 2026-09-05. The 2026-09-04
copy was built **before the cut instrument was frozen** and is on the retired cut.

Follow `exports/knn_runtime/HANDOFF.md` (updated). The store changed materially:

| | retired cut | **frozen re-cut (ship this)** |
|---|---|---|
| training takes | 289 | **288** |
| stored frames | 65 339 | **52 669 (−19.4 %)** |

⚑ **For a k-NN the store IS the model**, so this is not a scoring detail — nearly one frame in
five being served at run time was post-contact dwell, the frames that taught the arm to keep
advancing into a fist that is no longer there.

Rebuilt and verified on the re-cut: the deployment store, the 8 LOSO fold stores, the KMP
runtime store (`--folds`), **both replay fixtures**, **both preflight packs**, and — added
2026-09-05 — **both deployment gate suites re-run against the new artifact**.

✅ **G0–G5 all PASS on the store you will ship**, and three numbers improve materially:

| gate | retired cut | **re-cut (ship this)** |
|---|---|---|
| G1 streaming | 2.22e-16 m, 48/48 takes | **2.22e-16 m, 48/48** |
| G3 p99 latency | 0.0771 ms (1.85 % of cycle) | **0.0705 ms (1.69 %)** |
| ⚑ G3 **worst** query | **5.276 ms — OVER the 4.167 ms budget** | **0.131 ms** |
| G5 worst commanded speed | 7.105 m/s | **4.801 m/s** |
| G5 median % frames over clamp | 16.17 | **9.81** |

⚑ **The worst-case latency is the one to notice** — the old store had a query costing 5.276 ms
against a 4.167 ms budget, a real-time overrun the p99-keyed gate did not fail on. The smaller
store removes it (0.131 ms, 40× inside budget).
⚠ **G5 is still reported-not-pass/fail and `frac_takes_over_clamp` is still 1.0** — every take
crosses the 0.3 m/s clamp at some point. This is *less* exposure, not *no* exposure.
⛔ The two `replay_d3/` trees are **NOT interchangeable** — each arm has its own builder and its
own `expect_ee`. Never copy one over the other.

---

## 2. The decision, and exactly how strongly it is supported

**The deployed estimator is the k-NN, k = 100 (§126). Nothing found tonight changes that.**

✅ **Established, floor-attached:**
* Both arms' commanded advance at a **withdrawing** human falls sharply under the re-cut —
  k-NN **5.17 → 2.72 mm** median (worst 58.45 → 25.65), KMP **11.0 → 1.46**. This is a
  *within-arm, across-cut* comparison and it is the safety-relevant one.
* Commanded **jerk ratio roughly halves** on both arms (deployed k-NN ×19.85 → **×12.76**
  median, ×52.99 → **×34.29** max @240 Hz).
* `place_mm` and `along_mm` are resolved against ground truth (4.4× and 1.5× their floors);
  the per-person **contact envelope** ranks the demonstration above every model at every `k`.

⛔ **NOT claimable — measured tonight and withdrawn by their own floors:**
* *"The KMP is safer on aborts."* Δmedian **0.92×** its floor, Δworst **0.39×**, and the
  ordering **flips on 2–3 of 8 training draws**. The between-arm abort ordering is **not
  resolvable in either direction**.
* *"The k-NN is better calibrated."* eq.26 amplification gap **0.27× / 0.41×** its floor.
  What survives: eq.26 **does not demonstrably exceed 1 on D3, nor differ from the k-NN's
  proxy** — a **failure to replicate D2 §70, not a reversal**.
* *"The KMP earns its place when data is scarce."* All three W-LOWDATA arms fail; **no cell in
  any arm clears its own floor in the KMP's favour**.

### ⚑ THE DECIDING EVIDENCE — and it is the one property that needs NO floor

> ⛔ **AMENDED 2026-09-06 — READ §134 BEFORE USING THIS BLOCK. The numbers below all
> reproduce exactly; their DIRECTION was never measured.** `excursion()` computed
> `max(over, under)`, collapsing the sign. Split out: **24 of 24 KMP abort excursions are
> RETREATS** past the training minimum on the closing axis (worst 33.02 mm); only 2 are
> toward the fist and both are LATERAL (worst 3.17 mm). On approach, **25 of 25 are
> retreats, zero over**. ⚑ **Corpus-wide the KMP never once left the envelope toward the
> fist on the closing axis.**
> ⛔ So the clause *"in front of a withdrawing human"* below is **not what was measured**,
> and this **reconciles** the two safety instruments rather than leaving them in conflict:
> §132.5's commanded advance also had the KMP nominally safer (1.46 vs 2.72 mm).
> ✅ **The ALGEBRA is untouched** — a k-NN cannot leave the hull, a KMP can — but the
> surviving argument is a **PRIOR** (a kernel regressor is unbounded off-support and could
> extrapolate toward the human on data D3 lacks), **not a measured D3 hazard.**
> ⚑ **THE RECOMMENDATION IS NOT CHANGED HERE.** It rested on this block, so it is a call to
> re-take with §134 in hand — deliberately left to Eric, not edited in.


⛔ **Both claims withdrawn above died the same way: an effect sitting inside its control
spread. This one has no spread to sit inside.** `abort_envelope_recut.json` (§119.1, re-run on
the frozen cut) measures how often each arm's command leaves the **convex hull of the
demonstrated targets**:

| window | KMP leaves the demonstrated envelope | worst excursion | **k-NN (k = 10 / 100 / 800)** |
|---|---|---|---|
| **abort** (n = 32) | **75.0 %** (65.6 % pre-re-cut) | **33.02 mm** | **0.0 %, 0.000 mm** |
| **approach** (n = 320) | 7.8 % | **58.63 mm** | **0.0 %, 0.000 mm** |

⚑ **A k-NN mean is a CONVEX COMBINATION of demonstrated targets, so it cannot leave their hull:
the excursion is exactly `0.000e+00` by ALGEBRA, not by measurement.** It needs no floor, cannot
be withdrawn by one, and holds identically at k = 10, 100 and 800 — a structural property of the
estimator family, not a tuning outcome.
⚑ Track A invariant 7 said it before any of this was measured: *a Gaussian kernel outside its
training support extrapolates **smoothly, not correctly***. **The excursion IS the smoothness,
arriving where it is not wanted.**
⛔ **Scope, kept honest: bounded by the demonstrations is NOT bounded by a safety envelope**
(§126). The demonstrations were performed, never certified.

### ✅ What is genuinely in the KMP's favour — stated, not buried

* At the **deployed** configuration the KMP's commanded stream is **smoother**: jerk ratio
  **×7.60 median / ×16.23 max** @240 Hz against the k-NN k=100's **×12.76 / ×34.29**.
  ⚠ §129.2 withdrew *"the KMP is smoother"* only in a **matched-accuracy** sense against high-`k`
  arms — **at k = 100 the KMP is the smoother arm and that stands.**
* At low data volume it is smoother again (`jerk60` ~149 vs 222–381).
* On accuracy the two are **not separable** — "indistinguishable" is about accuracy only.

⚑ **THE TRADE, IN ONE LINE: a smoothness ratio — COMMANDED, and hardware check 1 has not run —
against a structural bound on leaving the demonstrated envelope in front of a withdrawing
human. For a contact interaction the bound outranks the ratio.**

⚑ **AND THE DECISION HAS A DEFINED TRIGGER FOR REVISION:** if check 1 shows the arm **cannot
execute** the k-NN's ×12.76 commanded jerk while the KMP's ×7.60 **is** executable, that is a
real reason to re-open the choice. ⛔ It is a **measurement to take tomorrow**, not an argument
to have first.

---

## 2a. ⚑ OPEN DECISION: `k` = 100 or `k` = 800? — gated on check 1

⛔ **The estimator FAMILY is settled (§2). The value of `k` is not, and it was never chosen on
D3 evidence with the current floors.** Raised 2026-09-05 while auditing the k-NN comparison for
cherry-picking. **The audit came back clean** — every reported table uses `knn k=100` for every
metric, no per-metric `k` selection exists anywhere in the code, and `k=100` was inherited from
D2 §69 *before D3 existed*, so it is not fitted to this corpus. **But that same property is the
problem: an inherited constant is not a justified one.**

### The artifact states its own selection rule, and the rule's inputs have since changed

`knn_d3_deployment.json` carries `selection_rule`:

> *"Select the smoothest `k` within the band where arrival is inside floor of its maximum."*

and `selection_rule_evidence`, which cites **two floors that were later corrected**:

| floor used to select `k = 100` | corrected to | effect on the rule |
|---|---|---|
| `arr∧face` **3.59** (§117.1 pooled) | **8.33** (§128.9) → **17.5** (§130.4, same-builder control) | band **WIDENS** → admits larger `k` |
| jerk@60 Hz **210.2** (§118.0) | **47.8** (§130.4 / §131.2) | more `k` are **resolvably** smoother |

⚑ **Both corrections push the same way — toward a larger `k`.** This is §128.9's stale-constant
class landing in the **deployed artifact's own rationale**, and it is the twelfth instance.
⛔ Not an error in `k = 100`: it is a *k* selected under superseded floors, which is a different
and weaker statement than a *k* selected under the right ones.

### What the re-cut grid says, every metric against its own live floor

Every `k` is fitted and scored as a whole unit in `knn_k_sweep_recut.json`. Deltas **vs the
deployed `k = 100`** (negative = better for RMSE/place/jerk, positive = better for the rates):

| Δ vs k=100 | RMSE | `place` | `arr∧face` | on-face | jerk@60 | jerk@240 |
|---|---|---|---|---|---|---|
| *floor* | 3.39 | 4.34 | 17.5 | 12.5 | 47.8 | 1306 |
| k = 200 | −0.9 | +0.1 | −1.2 | +0.7 | **−94.8** | **−3371** |
| **k = 800** | −1.2 | +1.0 | −4.6 | −2.5 | **−219.3 (4.6× floor)** | **−6499 (5.0× floor)** |
| k = 12800 | +2.4 | **+5.1 ⛔** | −10.9 | **−15.9 ⛔** | −331.5 | −10013 |

**`k = 800` sits inside all four accuracy floors of `k = 100` and is ~2.4× smoother at both
rates, far beyond floor.** ⚑ This is **not** a decimal-places decision (§78 forbids those): the
accuracy axis genuinely does not resolve, and the smoothness axis genuinely does.

### Four guards before acting on it

1. ⛔ **The rule is NOT "maximise `k`".** The drift is monotone, so "inside the floor at each
   step" **accumulates** — by `k = 12800` both `place` and `on-face` are resolvably **worse**.
   §77's shape: a per-step null does not license a cumulative claim.
2. ⚑ **`on-face` gives a natural stopping point.** `k = 800` lands at **90.6 %** against the
   **demonstration's 91.2 %**. Past it (`k` ≥ 1600) the arm falls below the human it imitates,
   which §128.3 says is where a fitted model is measuring central tendency rather than skill.
3. ⚠ **`arr∧face` falls monotonically 38.4 → 33.8** across the band. Inside its floor, but it is
   the **strict conjunction** and the primary — so the trade is *smoothness bought with arrival*,
   and arrival is the axis §125 says the k-NN wins on. Read it as a cost, not as free.
4. ✅ **Two things do NOT change with `k`.** The envelope bound holds identically at
   `k = 10 / 100 / 800` (0.0 %, `0.000e+00` — it is algebraic, §119.1), and cost stays trivial
   (`k = 800`: **0.14 ms median / 0.2025 p99 = 4.9 % of the cycle**).

### How to switch, if check 1 says to

⚑ **`k` is a QUERY parameter, not a store property.** The `.npz` is `store_x (52669×4)` +
`store_y (52669×3)` and contains no `k`; `k` lives only in the JSON manifest. So the change is
one field — **but the derived fixtures are not free**:

⛔ **`preflight/` and `replay_d3/`'s `expect_ee` are computed AT `k`.** Changing the manifest
without regenerating them leaves fixtures that certify a different estimator than the one
running — the exact failure mode that produced two packs reporting *identical* jerk on
2026-09-05. Regenerate with `d3_export_knn.py`, `d3_export_replay_knn.py`, `d3_preflight_pack_knn.py`,
then re-run G0–G5.

### The decision rule, frozen here

* **Check 1 says the k-NN's ×12.76 commanded jerk IS executable** → **keep `k = 100`.** The
  smoothness gain buys nothing the hardware needed, and `k = 100` costs the least arrival.
* **Check 1 says it is NOT executable** → ⚑ **go to `k = 800` before going to the KMP.** It buys
  ~2.4× smoothness *while keeping the structural envelope bound* that §2 chose the family for.
  The KMP's ×7.60 gives up that bound; `k = 800` does not.
* ⛔ **Do not tune `k` live, and do not tune it per participant** (`k_frozen`, §117.5). Pick once,
  from check 1, before the first participant.

---

## 3. First hour, no participant in the room

Run `notes/HARDWARE_CHECKS_FIRST_HOUR.md` — **read its new banner first**, the check-1 target
has changed.

1. **Check 1 — is the commanded jerk executable?** Target on the **deployed k-NN**:
   **×12.76 median / ×34.29 max at 240 Hz**. ⚑ The ratio is **rate-dependent** — quote the rate
   or it means nothing. ⚑ **Frozen reading rule: a heavily filtered controller passes a jerk
   plot by DISCARDING the command** — read jerk and tracking error **together**.
   ⛔ Certify the **k-NN**, not the KMP: the deployed arm is the rougher one (12.76 vs 7.60), so
   certifying the KMP certifies the easier arm.
   ⚑ **Check 1 now decides TWO things, not one** — whether the family changes (§2's trigger) and
   whether `k` changes (**§2a**). Record the *tracking error* alongside the jerk verdict: §2a's
   fork needs to know whether the command was followed, not just whether the plot looked smooth.
2. **Check 2 — does the commanded behaviour at an abort survive a compliant arm?**
   `preflight/check2_abort.npz`, 32 aborts. Commanded median **2.72 mm**, worst **25.65**.
3. **Check 0 — streaming/state gate** against the artifact the node will actually load.

⛔ **Until checks 1 and 2 pass, every number in the record is a command, not a motion.**

---

## 4. What to watch for live, stated in advance

* ⚑ **The models arrive with a phase fault the demonstration does not have** — they peak ~60 ms
  early and ease back ~6 mm (§127.20's `apex_lead_ms` + `backoff_mm` **pair**; `v_star` is
  demoted to continuity). Within-participant (LOTO) the arm stops arriving retreating, which is
  the ceiling a per-person model could reach — **not a deployment number** and **not licence
  for per-user enrollment** (D2-9 #7).
* ⚑ **`on-face %` is a landing test and is blind to arrival** — never quote it without
  `arr∧face` beside it (§90.6). And a **fitted model outscoring the demonstrations it was
  fitted to is measuring central tendency, not skill** (§128.3).
* ⚠ **The acceptance question is not answered offline.** The envelope says a divergence
  occurred in a real force-verified bump, **not that the person found it acceptable**. That is
  the live trial's question (`notes/LIVE_TRIAL_PROTOCOL.md`: feasibility demonstration,
  objective measures only, **no Likert at n ≈ 8**).

---

## 5. Open, and what would change the decision

* **17 coverage entries are OPEN** (`python3 experiments/d3_rerun_coverage.py`) — read, but
  awaiting a decision that is not the reader's. The gate FAILS by design while they stand.
* **The 240 Hz jerk grid for LOTO is not built** (§132.9): `d3_phase_within`'s `t_a` is also
  60 Hz, so it needs a full-rate prediction path **plus** a LOTO-volume floor. §115.1 remains
  unsatisfied for that arm. **Not on the deployment path.**
* ⚑ **`k` = 100 vs `k` = 800 is OPEN and gated on check 1 (§2a).** `k = 100` is inherited from
  D2 §69 and the artifact's own `selection_rule_evidence` cites **two floors since corrected**
  (`arr∧face` 3.59 → 17.5, jerk@60 210.2 → 47.8) — **both corrections point at a larger `k`.**
  `k = 800` is inside every accuracy floor of `k = 100`, ~2.4× smoother at both rates, and keeps
  the §119.1 envelope bound. ⛔ Switching requires regenerating the preflight and replay fixtures,
  which bake in `expect_ee` at `k`.
* ✅ **`n_ref` is CLOSED — audited and NULL (§133).** Both prior D3 sweeps (§104 test A, §121.6)
  ran under the **retired** reference builder, leaving the shipped configuration without
  neighbours. `experiments/d3_nref_sweep.py` filled the row under the **reported** builder
  (`input_sorted_gmr_reference`), 8 folds × `n_ref` ∈ {60, 120, 240, 480}, one fit per cell
  because the order floor is exactly 0.000 there. **Worst movement across an 8× range: 0.25 ×
  its floor** (`arr∧face`; on-face 0.08×, RMSE 0.18×). ⛑ The `n_ref` = 120 cell reproduces
  `loso_n8_recut`'s invariant arm fold-for-fold at **|dev| = 0.0**, so this is the reported
  fit, not a lookalike. **`n_ref` = 120 stands and was never a risk to the online work** —
  the KMP is not the deployed arm and the k-NN has no `n_ref`.
  ⚠ **One channel does move and it has NO floor, so it carries NO verdict:** `cov_median`
  falls with `n_ref` on 6 of 8 folds (pooled 0.300 → 0.163; P2 0.580 → 0.125). ⛔ Consequence
  to carry, not to act on: eq.26 **magnitude** is `n_ref`-sensitive, so §110's support
  self-report and §132.6's amplification are `n_ref`-**conditional**. Amplification is a ratio
  of ratios, so a *uniform* shift cancels — **but this shift is not uniform** (P2 ~4.6×, P8
  ~1.6× and non-monotone), so immunity is **assumed, not tested**.
  ⛔ And raising `n_ref` is not free regardless: the projected p99 goes **19.3 % → 77.1 %** of
  the 240 Hz cycle from 120 to 480.
* ⚑ **What would actually change the estimator choice:** a *resolvable* between-arm difference
  on safety or calibration. Both were tested tonight and both are inside their floors, so the
  next move is not another offline re-read — it is **hardware checks 1 and 2**, and then the
  live feasibility run. **The offline tables have stopped being the binding constraint.**
