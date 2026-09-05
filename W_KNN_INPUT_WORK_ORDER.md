# W-KNN-INPUT — the k-NN's own P0-vs-P1: is it under-developed relative to the KMP?

> **PRE-REGISTERED 2026-09-01, frozen before any code. SCOPE: D3 ONLY.**
> **PURPOSE — read this before reading any number below.** This is an **initial scoping
> investigation with two goals**: (1) find out whether there is **performance available** to the
> k-NN that has never been looked for, and (2) **raise the parity** between how the two estimators
> were developed and evaluated. ⛔ **It is NOT a confirmatory study and adopts nothing.**
> `P0 [sep, closing]` + KMP remains the shipped configuration under every outcome.

---

## 1. The gap, measured before the order was written

Every scored k-NN in the record (§91, §110, §117, §118, §119, §120, §121) is built on
`in_sep_close` = `[sep_x, sep_y, sep_z, closing]` — **the same input and target as P0**. So the
k-NN is not a spatial map *by construction*. **But it is one in effect:**

| channel | std | share of the Euclidean metric |
|---|---|---|
| sep_x (m) | 0.177 | **49.2 %** |
| sep_z (m) | 0.171 | **45.8 %** |
| sep_y (m) | 0.027 | 1.1 % |
| **closing (m/s)** | 0.049 | **3.8 %** |

⚑ **`cKDTree` uses raw Euclidean distance over mixed units and no scored k-NN in this project has
ever scaled it.** The velocity channel governs **3.8 %** of neighbour selection — set by nothing
but the accident that metres and m/s have similar magnitudes here. Standardising changes **50 %
of the neighbour set at k = 50** and 26 % at k = 5. The KMP's GMM/GMR front-end fits full
covariances and adapts its own metric; **the k-NN was never given the equivalent.**

⛔ **And the input exploration was KMP-ONLY.** `d3_phase_input.py` contains **no k-NN at all**, and
`d3_phase_eval.py:195` builds the tree once on `in_p0` *outside* the KMP arm loop — so while the
KMP ranged over P0/P1/P2/P4, the k-NN was held at P0 throughout. **There has been no k-NN
equivalent of the P0-vs-P1 investigation.** A third axis is also untried: every k-NN prediction in
the record is an **unweighted** mean over neighbours.

**Why it matters now:** the k-NN entered as a comparator and has become a candidate for adoption
(§118–§121). **A candidate must not be adopted, or rejected, on an under-developed configuration.**

---

## 2. Arms — all LOSO n = 8, KMP `P0` gated as the fixed reference

Every k-NN arm uses **best-of-grid `k`** over `k ∈ {1,2,3,5,8,13,21,34,55,89,144,233,377}`, with
the winning `k` and `k/pool` reported (§121.7: neither `k` nor `k/pool` is invariant across
configurations, so a fixed value would confound the comparison).

| id | arm | what it isolates |
|---|---|---|
| **S0** | `raw` — the shipped metric | the **reproduction gate**, and the baseline every other arm is read against |
| **S1** | `std` — each channel ÷ its training std | the direct fix; the k-NN's analogue of an adapted kernel metric |
| **K2** | `std` + closing-channel weight `w ∈ {0, 0.5, 2, 4}` (`w = 1` **is** S1) | ⚑ **the true P0↔P1 analogue.** `w = 0` is a purely spatial k-NN — the null that says what the velocity channel is worth at all; `w > 1` asks whether MORE velocity buys terminal speed, the §92 axis |
| **C1** | `std` + `progress` channel | P1's channel, given to the k-NN for the first time |
| **C2** | `std` + `elapsed` channel | P4's channel, likewise |
| **W1** | inverse-distance weighting, on the best scaling | untried anywhere in the record; costs no new tree |

⛔ **`gap` (P2/P3) is DEFERRED, with a reason.** It is closed-loop — the k-NN would have to roll
its own gap out at test time — which is a mechanism, not a scaling change, and out of scope for an
initial investigation. **Consequence to state: §117.3's *"giving the k-NN the gap channel adds only
+0.6"* is NOT re-tested here and remains suspect**, because a raw 5th channel inherits the same
arbitrary weighting this order exists to expose.

---

## 3. Reading rules — frozen

* **Primary pair:** `arr∧face` and `place_mm`. **Secondary, and load-bearing for K2:** `v*`
  (terminal closing velocity, §92), `jerk@60Hz`, `never_arrives`.
* **Floors, applied before anything is read:** `arr∧face` **3.59** pooled / 19.05 per fold;
  `place_mm` **3.45**; `jerk` 210.2; `v*` **0.0517**.
* ⚑ **Every comparison is PAIRED and read against the spread OF THE PAIRING**, per fold, never the
  per-arm spread (§120.3, where the per-arm null nearly produced a wrong verdict).
* ⚑ **Report the number of folds each arm wins, beside the mean** (§121.9) — a mean gap with a
  flipping sign is a noise-centred cell, not a result.
* ⛔ **`on-face %` is not a fidelity metric on D3** (§105.3) and stays secondary.
* ⛔ Contact numbers pass through a ~90 mm fist lever; quote no implied accuracy better than
  ~12–17 mm. `place_mm` is immune (EE-vs-EE) and leads.

## 4. Gates — before any result cell

| gate | bar |
|---|---|
| **G1** | **S0 reproduces the shipped k-NN per take, per metric, to 0.000e+00** against `knn_k_sweep.json`. The scaling machinery must be provably inert at `scale = 1` |
| **G2** | the `w = 0` arm equals a tree built on the three spatial channels **alone**, to 0.000e+00 — a purely spatial k-NN by two constructions |
| **G3** | at `k = 1`, inverse-distance weighting equals the uniform mean to 0.000e+00 — one neighbour cannot be weighted |
| **G4** | the KMP `P0` reference row is **identical across every arm** — it does not depend on the k-NN's metric |

## 5. Predictions, with falsifiers

| # | prediction | falsifier | ⚑ trap |
|---|---|---|---|
| **N1** | standardising (S1) moves `arr∧face` **beyond the 3.59 floor** vs S0 | inside the floor → the 3.8 % weighting was harmless and the shipped k-NN was already near its best | ⚑ **either outcome is a result.** "No gain" **closes** the parity question rather than leaving it open |
| **N2** | `v*` rises monotonically with `w` and clears the **0.0517** floor between `w = 0` and `w = 4` | flat in `w` → the velocity channel does not carry terminal speed **for a local averager**, whatever weight it is given | ⛔ do not read a `v*` gain alone — §92's lesson: **quote `v*` with `v_peak`**, or lag is charged as a velocity deficit |
| **N3** | `w = 0` (purely spatial) is **worse** than `w = 1` beyond the floor | `w = 0` ties or wins → ⚑ **the k-NN's entire recorded performance was achieved WITHOUT velocity**, which re-frames every k-NN row in the project | this is the most informative single cell in the order |
| **N4** | C1/C2 (progress / elapsed) do not beat S1 beyond the floor | one of them does → §117's KMP-only conclusion needs a k-NN column before it can be restated | |
| **N5** | inverse-distance weighting (W1) is inside the floor of uniform | it wins → the shipped reduction was the under-developed part, not the metric | |

⚑ **A null across N1–N5 is the ideal outcome for the project's standing position**, not a
disappointment: it would mean the k-NN was **already fairly developed**, and every comparison in
§91–§121 stands as run. **Do not go looking for a configuration on which something fires.**

## 6. What each outcome licenses

| outcome | consequence |
|---|---|
| **nothing fires** | ✅ **parity established.** §91–§121 stand as run; the k-NN was not under-developed, and its adoption case rests on numbers already in hand |
| **S1 or W1 fires** | ⛔ **every k-NN number in the record is a LOWER bound**, and the KMP's position is weaker than written — restate, do not re-run everything |
| **N3 falsified (`w = 0` ties)** | ⚑ the k-NN never needed the velocity channel — a **finding about the task**, and it makes the §92 terminal-velocity fault an estimator-independent property |
| **N2 fires** | a lever on terminal velocity that the KMP's P0↔P1 exploration never found for the k-NN. ⛔ Still **commanded, not executed** (§78) |

⛔ **§78 binds: offline proxies for fidelity to a recorded demonstration, COMMANDED not executed,
scored against a FROZEN partner.** Nothing here is adopted without the hardware checks.

**Output:** `notes/d3/knn_input.json`; results appended to `kmp_development.md` from §122.
