# W-KNN-GAP — giving the k-NN the gap channel *with its own k*

**Status: PRE-REGISTERED, not yet run. Written 2026-09-02, before any fitting.**
Continuation of `W_KNN_INPUT_WORK_ORDER.md` (closed as §122), whose `frozen.deferred`
field reads verbatim:

> `gap (P2/P3) — closed-loop, needs a rollout; §117.3's "+0.6 for the k-NN" is NOT
> re-tested and remains suspect`

This order retires that deferral. **Results append at §123.**

---

## 1. The asymmetry this closes

§117.3 *did* give the k-NN the gap channel — §91 applied — and reported:

| arm | arr ∧ face |
|---|---|
| `knn k=100 [p0,gated]` | 87.5 |
| `knn k=100 [gap x0.5]` | **88.1** |
| `knn k=100 [gap x1]` | 86.6 |

and concluded *"+0.6 pts at ×0.5, −0.9 at ×1 → the channel is not a capability it
confers."* **Three things make that reading unsafe, and all three were established
after it was written:**

1. ⚑ **`k = 100` is not the k-NN's operating point.** §121.7/§122 sweep `k` and the
   best-of-grid winner on `arr ∧ face` is **k ≈ 21**, not 100. §117.3 handed the k-NN
   the channel at a **handicapped `k`** — the mirror image of the fault §117.3 itself
   was written to fix. *A channel given to an untuned arm is not the same experiment as
   a channel given to a tuned one.*
2. ⚑ **±0.6 and −0.9 are both far inside the `arr ∧ face` floor** (3.59 pooled,
   19.05 per-fold, §117.1). The conclusion was drawn from two unreadable differences.
   **The honest prior state is NOT "the channel does nothing for the k-NN" — it is
   "nobody has measured it."**
3. ⚑ **The scale grid was the KMP's**, `{0.5, 1}` — chosen in §116.2 for a global
   estimator. §122 found the two estimators want *opposite* things from a channel
   weight (see N3), so inheriting the KMP's grid is an untested assumption.

**Framing for the write-up either way:** the k-NN is a live adoption candidate. Every
input-side option the KMP received (§116/§117: P0→P4, scale sweep, nested selection)
must have been offered to the k-NN, or the comparison is a development-effort artifact,
not a capability difference. §122 closed the velocity and weighting half. This closes
the phase half.

---

## 2. Cost — MEASURED, not estimated from feel

Timed on this box, 2026-09-02, fold `D3_P1_Session` (260 train / 58 695 frames):

| component | measured |
|---|---|
| corpus load (once) | **17.3 s** |
| cKDTree build per scale per fold | **0.02 s** |
| **closed-loop k-NN rollout** | **0.006 s/take** (0.04–0.05 ms/frame, flat in `k`) |
| scoring per prediction (from §122's 7-min run: 5 arms × 13 k × 8 folds) | **≈ 20 ms** |

⚑ **The rollout is NOT the cost — scoring is.** The closed loop forbids amortising the
tree query across `k` (each `k` produces a different trajectory, so the query points
diverge), but at 0.006 s/take that costs ~25 s per scale across the whole grid.

**Budget: 6 input arms × 14 `k` × 8 folds × ~40 takes ≈ 26 900 scored predictions.**

> ### ⏱ **20–30 minutes, single script, checkpointed per fold. Worst case 45 min.**

That is roughly one third of §122's total and **an order of magnitude below any run in
§116–§118**. The deferral was never a cost decision — the rollout was simply assumed
expensive without being timed.

---

## 3. Arms — every one through the SAME rollout

`d3_phase_within._rollout`, §57 gate applied **inside** the loop, so neither the gate
nor open-vs-closed loop is ever the confound (§117.3's own discipline, inherited).

| arm | input | role |
|---|---|---|
| `Kp0` | `[sep, closing]`, gated, no phase row | **the matched control at every `k`** |
| `Kg0.25` … `Kg4` | `[sep, closing, s·gap]`, `s ∈ {0.25, 0.5, 1, 2, 4}` | the channel, its own scale grid |
| `_deg Kg0` | `s = 0` | **degenerate cell — must equal `Kp0` EXACTLY** |

⚑ **The degenerate cell is mandatory** (CLAUDE.md standing trap; it is what exposed the
`correspondence_gmr_reference` order-dependence in §97). It costs one pass.

**`k` grid: `{1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 100, 144, 233, 377}`.**
⚑ **`100` is inserted deliberately** — §122's **G1 came back VOID** because its grid
shared no value with the shipped sweep's, so the reproduction gate had to be rebuilt
after the fact. Carrying that lesson forward costs one grid point.

**Read `k` as BEST-OF-GRID per fold**, reported with its `k/pool` (§121.7) — an oracle
in the *baseline's* favour (§69 direction), so any KMP-favourable conclusion is
conservative.

**The KMP arms are NOT refitted.** `P0`, `gap ×0.5`, `gap ×1` are read from the frozen
`phase_eval.json` / `phase_within_loso.json`. Refitting would spend the corpus twice for
nothing (§117.3's own note).

---

## 4. Gates — all at 0.000e+00 or the run is void

| # | gate |
|---|---|
| **G1** | `Kp0` at `k=100` reproduces §117.3's `knn k=100 [p0,gated]` row |
| **G2** | `Kg0.5`, `Kg1` at `k=100` reproduce §117.3's two gap rows |
| **G3** | `_deg Kg0` ≡ `Kp0` at **every** `k` in the grid |
| **G4** | corpus identity: 352 segments, 8 subjects, admission `sets()` unchanged |

⚑ **G1/G2 are the load-bearing ones.** If they pass, this run is strictly a *superset*
of §117.3 and the two are directly comparable. If they fail, the `k` sweep is measuring
a different pipeline and nothing here may be read against §117.

---

## 5. Predictions — frozen before the run

| # | prediction | why it is worth stating |
|---|---|---|
| **N1** | Best-of-grid `Kg*` does **not** beat best-of-grid `Kp0` by more than the 3.59 pt floor. *Expected TRUE (i.e. no gain).* | §122's pattern — nothing beat the shipped metric — plus §117.3's +0.6 sitting deep inside the floor |
| **N2** | The winning `k` for the gap arms is **lower** than for `Kp0`: an extra informative channel should let a tighter neighbourhood resolve | falsifiable and cheap; if the winning `k` is unchanged the channel is carrying nothing |
| **N3** | ⚑ **Scale is INERT above zero** (§122's velocity pattern: *presence is everything, weight is nothing*) | ⛔ **This directly contradicts §116.2 for the KMP** (*"the weight matters more than the idea"*). The two estimators are predicted to want **opposite** things. **This is the cell the run exists for** — one of the two readings must lose |
| **N4** | `v*` does **not** improve on any gap arm | §116 says the channel buys arrival and phase, **not** terminal velocity; §118 says `v*` is estimator-dependent |
| **N5** | `place_mm` does not improve beyond its 3.45 mm floor | the channel is a phase signal, not a placement one |

**A null on N1 is the good outcome** and must be written as such: it means §116–§121's
k-NN columns stand as run and the adoption case rests on numbers already in hand.

---

## 6. Scope conditions — these travel with every number

- **LOSO, n = 8, D3 only.** ⛔ **D2 is not reportable** (ethics; §117 scope banner) and
  does not appear even as a robustness column.
- **COMMANDED, not executed** (§78, §115.2). Scored against a **frozen partner**, so
  every arrival number is an upper bound under a partner who cannot re-adapt.
- **Floors bind:** `arr ∧ face` 3.59 pooled / **19.05 per-fold**, `place_mm` 3.45,
  jerk 210.2, `v*` 0.0517. A per-fold floor and a pooled floor are different quantities
  (§117.1) — never read one against the other.
- Comparisons are **paired**, read against the spread **of the pairing**, not against
  per-arm nulls (§120.3 — the error I made in §120 and had to correct).
- `cov_median` / `support_dist` are **functions of the input space** (§90.3) and are
  **not comparable across arms**. They are recorded, never ranked.

### ⛔ 6.1 A win here still does not license adoption

**§118's abort battery already failed the gap arms** — worst advance **234.9 mm** against
45.8, latency **+35.4 ms** — and a safety bar is outstanding. **This run does not re-test
that**, and the abort result is not superseded by any accuracy number produced here. If
N1 is falsified, the correct next step is **re-running the abort battery on the tuned
k-NN gap arm**, not adoption. State this in §123 whichever way the run lands.

---

## 7. Deliverables

| artifact | content |
|---|---|
| `experiments/d3_knn_gap.py` | new sibling — ⛔ **do not modify `d3_phase_within.py`** (§89.6 pattern; prior numbers stay independently reproducible) |
| `notes/d3/knn_gap.json` | per-fold rows, all arms × all `k`, gates, frozen block |
| `kmp_development.md` **§123** | the reading, against §117.3 explicitly |
| `notes/d3/D3_LOWDATA_REPORT.md` §7c | one paragraph, for the claude.ai project |
| `notes/d3/D3_STATE_OF_PLAY.md`, `notes/run_log.md` | propagation |

Launch under `experiments/run_guarded.sh`, `setsid … & disown`, **verify by captured
PID** — not by `pgrep -f`, which matched a watcher's own command line twice in this
project and reported a dead run healthy both times (§122.5).

---

# ⬛ CLOSED 2026-09-02 — results at `kmp_development.md` §123

**Ran in 9.4 min** (predicted 20–30). 26 880 predictions, 6 arms × 14 `k` × 8 LOSO folds.
**All four gates 0.000e+00**, G1/G2 on **320/320 takes**.

| prediction | outcome |
|---|---|
| **N1** best-of-grid `Kg*` does not beat `Kp0` by > 3.59 pts | ✅ **HELD** — best gap **+0.30**, 2/8 folds positive, pairing spread 10.0 |
| **N2** winning `k` is LOWER for the gap arms | ⚑ **FALSIFIED** — it **RISES**, 21 → 89 |
| **N3** scale is inert above zero | ⚑ **FALSIFIED** — spans **19.7 pts** |
| **N4** `v*` does not improve | ✅ HELD (+0.022, floor 0.0517) |
| **N5** `place_mm` does not improve | ✅ HELD (−1.37 mm, floor 3.45) |

**N1 holding is the good outcome per §5: k-NN input parity is COMPLETE and `P0 [sep, closing]`
raw still ships.** §123.2 — **§117.3 was right for a partly wrong reason**: tuning `k` lifts the
*control* 1.3 pts and halves the gain. §123.3 — **N3's falsification corrects a generalisation
§122 invited**: weight-inertness belongs to the **velocity channel**, not to the k-NN.
⛔ §6.1 was never triggered — the abort battery is not needed, because N1 held.
