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

## 3. First hour, no participant in the room

Run `notes/HARDWARE_CHECKS_FIRST_HOUR.md` — **read its new banner first**, the check-1 target
has changed.

1. **Check 1 — is the commanded jerk executable?** Target on the **deployed k-NN**:
   **×12.76 median / ×34.29 max at 240 Hz**. ⚑ The ratio is **rate-dependent** — quote the rate
   or it means nothing. ⚑ **Frozen reading rule: a heavily filtered controller passes a jerk
   plot by DISCARDING the command** — read jerk and tracking error **together**.
   ⛔ Certify the **k-NN**, not the KMP: the deployed arm is the rougher one (12.76 vs 7.60), so
   certifying the KMP certifies the easier arm.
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
* ⚑ **What would actually change the estimator choice:** a *resolvable* between-arm difference
  on safety or calibration. Both were tested tonight and both are inside their floors, so the
  next move is not another offline re-read — it is **hardware checks 1 and 2**, and then the
  live feasibility run. **The offline tables have stopped being the binding constraint.**
