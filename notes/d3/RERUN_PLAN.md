# D3 full re-run — plan of record (written 2026-09-04, to run tonight)

**One command:**

```bash
cd /home/eric/Devel/kmp
experiments/d3_rerun_all.sh              # 10 slots; ~2.5 h on the dedicated laptop
experiments/d3_rerun_all.sh --slots 1    # serial (~8 h) if the box is in use
experiments/d3_rerun_all.sh --dry-run    # list what would run, change nothing
```

It is **resumable**: any artifact newer than `notes/d3/rerun/.stamp` is skipped, so
re-running after an interrupt continues rather than restarting. To force one script,
delete its `notes/d3/<name>_recut.json`. To force everything, delete the stamp.
Progress: `notes/d3/rerun/rerun.log`; per-script output `notes/d3/rerun/rr_<name>.log`.

---

## Why a re-run is needed

Three changes landed on 2026-09-04, and each moves the admission pool or the fit.
**All three are in the code already** — nothing below is a pending edit.

| # | Change | Where | Effect |
|---|---|---|---|
| 1 | **Frozen combined contact cut** | `experiments/d3_contact_cut.py` | the shipped cut landed at the END of the contact dwell; 34 % of admitted bumps carried >200 ms of post-contact frames (violates D2-9 #11) |
| 2 | **`no_post_arrival_retreat` gate** | `d3_take_qc.py` (§127.13) | catches 5 cell-Z `take_idx 44` takes that arrive and then withdraw 29–77 mm |
| 3 | **Order-invariant reference builder** | 5 scripts (§127.12) | the default's degenerate cell was wrong by 5.0 pts of on-face |

**Pool of record: `notes/d3/take_qc_recut.json` → admitted 309/352, train 288, score 333.**
Every existing `*_recut.json` predates change 2 (and five predate change 3), so they are
all stale. That is the whole reason for the re-run.

---

## Stages (the script does these in order; order matters)

0. **`d3_take_qc`** — rebuilds the admission pool. **Serial, and a failure aborts the
   run**, because everything downstream depends on it.
1. **29 artifacts**, longest-first so the tail does not strand on one slow job.
2. **`d3_loso_recut.py`** — the LOSO re-fit. Runs **last**, so it sees the final pool.
   This is the ordering that was got wrong earlier today.
3. **Figures** — `d3_commit_frame_interactive.py`, `d3_trajectory_figure.py`.
4. **`d3_rerun_gates.py`** — read these. See below.

---

## ⚑ Read the gates, not the exit codes

`experiments/d3_rerun_gates.py` runs automatically at stage 4 and can be re-run alone
at any time. **A green batch is not a correct batch.** Twice on 2026-09-04 a
reproduction gate failed to do its job, for a structural reason: every script gates
against a **shipped** artifact, which under a data-definition change is the artifact
being migrated *away from*. Once it **falsely passed** — `d3_loso_recut.py` fitted the
old admission pool and the shipped comparator shared the defect, so the gate blessed it.

These gates therefore check **invariants that reference no shipped artifact**:

| gate | what it proves | the failure it exists to catch |
|---|---|---|
| **G1 / G1b** | pool built; retreat gate catches exactly the 5 take-44 takes | the new gate silently not firing |
| **G2 / G2b** | fold `n_train` is consistent with the **live, recomputed** pool | a **stale-pool re-fit** — the false pass |
| **G3a** | `invariant` degenerate cell is **exactly 0** | order-dependence leaking into the fit |
| **G3b** | `shipped` cell **still shows its 5.0-pt floor** | ⚑ **both arms zero = the builder promotion leaked into `d3_loso._fold`** and the two-arm comparison has collapsed. **This failure presents as success** |
| **G4** | `phase_volume` scores against a live artifact | reverting to the retired hardcoded 6.56 |
| **G5** | no admitted non-abort take retreats ≥ 25 mm | the gate present but not wired into admission |

---

## What to expect, and what would be surprising

- **Pool:** 309/352 admitted (12.2 % rejected; 13.1 % on bump takes). Fold `n_train`
  around **247–258**. A largest fold near 262 means the **old 293-take pool** — stale.
- **Direction:** the previous re-run made nothing better. Removing 5 scripted retreats
  from *training* is the one change with a plausible reason to help, because the models'
  headline defect is arriving with **negative terminal velocity** and these takes teach
  exactly that. ⚠ **Predict it, then read it — do not assume it.** 5 takes in 293 is a
  small share, but a global KMP has no local majority to outvote them (D2 §86 found the
  KMP gains from training hygiene where a k-NN gains nothing).
- **Surprising, and worth stopping for:** `hold` RMSE moving much at all (it is a null and
  the takes removed are model-side), or the demonstration's on-face falling (§86 — the
  demonstration is the control; if its bar moves, the exclusion is doing something other
  than what it claims).

---

## After the run

1. Read `notes/d3/rerun/rerun.log` for non-zero `rc=`.
2. Read the stage-4 gate block.
3. Update **`kmp_development_D3.md` §127** with what moved — that is the only channel the
   project reads; a result recorded solely in `notes/` never arrives.
4. Re-check the two attribution limits that do **not** go away:
   - the **30 sub-8-subject artifacts** still conflate the cut with corpus growth
     (the "middle leg" decision, still open);
   - `never_arrives` is a **single-reference** statistic — quote it, never difference it
     across cuts (§82).

## Note on D2

`FROZEN["thresholds_unchanged_from_d2"]` is now **False** — D3 has a gate D2 never had.
**This does not matter for the paper.** D2 is the pilot; D3 is the ethics-approved
collection and the only corpus that can be referenced. D2 remains useful for *method*
(its standing rules and failure catalogue) and as a source of frozen thresholds, but a
D2↔D3 admission-set comparison is not a deliverable.
