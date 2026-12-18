# Relative regularization adoption screen — 2026-09-08

**Decision: retain the current reference. Stop this candidate's adoption evaluation
at the paired accuracy/motion screen, as specified in the work order.** No runtime
configuration or export has changed. Stages 3–5 were not run: uncertainty controls,
nested gate calibration, person curve, hardware validation and deployment remain
unperformed, not passed. Continuing those expensive stages would not erase the
observed failure of the frozen accuracy/motion criteria.

## What ran and what was saved

The original re-cut/admitted/gated D3 protocol was used, with the input-sorted
reference builder for both arms. A uses absolute reference regularization; B uses
the §139 relative implementation. Input geometry, kernel parameters and splits
are identical. Each of eight folds trains on seven people and scores 40 bump
takes from the held-out person (320 scored in total); training counts and take
identities are in `protocol.json`. This is not the earlier all-44-takes LOTO test.

All **104 fits** are saved: 16 paired LOSO models, 8 uniform-x4 models, and 80
order-control models (five shuffles per arm/person). There are **96 score and
prediction/covariance checkpoints**, with the eight scaled models scored as
raw null comparisons. The guarded run completed in **38m26s**, peak RSS
604,072 KB. The re-cut driver verified eight actual loader calls and promoted
`paired_recut.json` only on successful completion. No live process is needed to
retain these results.

## Reproduction and numerical controls

- All eight A folds reproduce the saved invariant `loso_n8_recut.json` approach
  RMSE and normalized approach-error metrics (absolute tolerance 1e-8), covariance
  medians (rtol 1e-8, atol 1e-10), take identities and training counts.
- The eight B uniform-x4 tests pass on saved trajectory queries, with raw mean
  tolerance **1e-9 mm**, covariance atol **1e-10**, rtol **1e-8**. These are numerical
  gates, not physical task tolerances.
- A/B reference input locations are identical; reported distance-to-support is
  exactly equal on every identical split. Its relationship to error/uncertainty
  was not evaluated after the early stop.
- Each arm's own five-shuffle order floor was measured with the current scorers.
  Maximum approach-RMSE spread across all arms/subjects is 5.62e-10 mm.
  Envelope order spread is zero on every fold. The adverse effects below therefore
  exceed numerical/order variability; this does not establish sampling precision
  or statistical significance with only eight people.
- A synthetic saved-model reload reproduces raw means/covariances exactly and
  rejects a changed fingerprint. The prior per-fit resume test remains saved.

## Main comparison

All table values are means of the eight subject summaries. RMSE uses the original
approach metric; other current metrics use their existing per-subject aggregation.
Slopes are within held-out person, model-versus-demo at the contact-inclusive gated
endpoint, with identity target 1. They must not be compared directly to the old
within-subject, ungated mechanism slopes 0.545/0.702.

| Metric | A: current | B: relative |
|---|---:|---:|
| Approach RMSE (mm) | 21.1700 | 22.2414 |
| Lateral slope | 0.3669 | 0.4275 |
| Reach slope | 0.4206 | 0.4741 |
| Vertical slope | 0.4365 | 0.5517 |
| Placement magnitude (mm) | 16.1623 | 16.8054 |
| Contact envelope (%) | 65.0000 | 64.0625 |
| Commanded jerk, 60 Hz | 149.4614 | 191.6128 |
| Commanded jerk, 240 Hz | 6282.6665 | 8036.5386 |
| Backoff (mm) | 5.0481 | 6.5921 |
| Apex lead (ms) | 51.5625 | 52.6042 |

Lateral fidelity improves on **7/8 subjects**, clearing the consistency screen;
mean reach and vertical slopes improve too. Nevertheless, approach RMSE increases
by **1.07 mm** (worse on 5/8 subjects), placement magnitude rises by **0.64 mm**, and
commanded jerk increases about **28% in both bands**. Backoff grows from **5.05 to
6.59 mm**. The change is a fidelity/motion trade, not a general improvement.

| Subject | Lateral slope A → B | Approach RMSE mm A → B | Envelope % A → B |
|---|---:|---:|---:|
| D3_P1_Session | 0.4071 → 0.4705 | 18.06 → 18.70 | 55.0 → 60.0 |
| D3_P2_Session | 0.4154 → 0.4729 | 18.84 → 20.01 | 80.0 → 82.5 |
| D3_P3_Session | 0.3900 → 0.4279 | 19.03 → 19.97 | 82.5 → 85.0 |
| D3_P4_Session | 0.3049 → 0.3509 | 23.73 → 22.98 | 62.5 → 62.5 |
| D3_P5_Session | 0.3148 → 0.3723 | 30.28 → 28.68 | 75.0 → 72.5 |
| D3_P6_Session | 0.1413 → 0.0858 | 19.17 → 23.55 | 82.5 → 77.5 |
| D3_P7_Session | 0.3865 → 0.4560 | 19.11 → 18.61 | 55.0 → 65.0 |
| D3_P8_Session | 0.5753 → 0.7840 | 21.14 → 25.43 | 27.5 → 7.5 |

P6 is worse on both lateral slope and approach error (**+4.38 mm**). P8 has a
stronger lateral slope but approach error increases **4.29 mm** and envelope
coverage falls **27.5% → 7.5%**—**11 → 3 of 40 takes**, eight fewer contacts inside
the existing envelope. The pooled envelope difference is only −0.94 percentage
points because other subjects improve; that mean hides P8's deterioration.

The legacy `on-face` column improves (95.31% → 97.50%) even while the envelope
and error worsen. It remains retired as a ranking criterion; do not use it to
reverse the decision. Envelope coverage is an offline scoring region based on
observed demonstrations, not proof of physical contact or a safety guarantee.

## Scope and next decision

The original ~21 mm result is reproduced, so this comparison genuinely answers
the protocol mismatch raised after the lateral mechanism test. The candidate
improves lateral responsiveness but fails the conservative no-regression screen.
These data do not show every form or strength of relative regularization must
fail; they reject adopting this tested configuration as an overall improvement.

This is exploratory use of the same eight D3 subjects that motivated the change.
All motion is commanded, not executed. No calibration, safety, person-curve or
hardware claims follow from the paired scores. Investigating a different
regularization strength or explicitly accepting a trade would require a separate
work order; the current plan does not silently tune the failed candidate.

Artifacts: `paired_recut.json`, `decision.json`, `protocol.json`, `models/`,
`predictions/`, `scores/`. The running `progress.json` is a checkpoint; use the
final paired artifact and this decision for completed results.

## Alignment trade clarified — user-requested decomposition, 2026-09-08

The user correctly questioned whether +1.07 mm of approach RMSE could be worth
better alignment. RMSE alone does not decide that trade. On-face and the joint
envelope were already scored; the following axis marginals and absolute errors
are a **post-hoc descriptive replay of saved predictions**, with no new fits.
`alignment_recut.json` reproduces both original on-face and joint-envelope rates
on every fold before its axis columns are read.

| Metric | A current | B relative | Change |
|---|---:|---:|---:|
| Lateral envelope coverage | 70.31% (225/320) | 67.19% (215/320) | −10 takes |
| Vertical envelope coverage | 92.81% (297/320) | 95.31% (305/320) | +8 takes |
| Joint envelope coverage | 65.00% (208/320) | 64.06% (205/320) | −3 takes |
| Legacy on-face | 95.31% (305/320) | 97.50% (312/320) | +7 takes |
| Mean absolute lateral contact error | 12.58 mm | 13.72 mm | +1.14 mm |
| Mean absolute vertical contact error | 9.73 mm | 9.81 mm | +0.08 mm |

Marginal envelope coverage uses the same frozen ±2-SD per-person demonstrated
contact region and the existing evaluation instant as the joint metric.
Absolute errors are EE-versus-demo at the contact frame in the demonstrated
prop axes. These instants/references differ: coverage and absolute error are
complementary, not interchangeable. Rates count offline scored takes, not
executed physical contacts.

The candidate buys modest vertical envelope coverage but loses lateral coverage;
its larger lateral response slope does not translate to lower lateral error.
P8 is the largest loss: lateral coverage **32.5% → 7.5%** and mean absolute
lateral error **14.86 → 22.03 mm**, while vertical coverage **92.5% → 95.0%**.
Other folds are mixed; retain them rather than attributing every loss to P8.
On-face improves under its fixed-rectangle scorer, but this does not establish
closer tracking of the demonstrated contact locations. It remains an insufficient
ranking metric by the existing §128/§140 rules. A deliberate alignment-for-RMSE
trade could be reasonable; this candidate has not shown an overall alignment
improvement that would justify that trade on the current corpus.
