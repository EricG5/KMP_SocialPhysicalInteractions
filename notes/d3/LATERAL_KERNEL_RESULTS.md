# D3 lateral kernel investigation — completed 2026-09-08

**The corrected sweep does not support whitening as a lateral-compression fix.**
The upstream reference change accounts for the apparent recovery: lateral slope
is 0.5450 with legacy absolute regularization, 0.7020 with relative reference
regularization and the original kernel, and 0.6999 after whitening. Whitening
raises lateral slope on only 4/8 bodies, with opposing deltas as large as +0.3061
(P5) and -0.2719 (P7). Mean reach and vertical slopes also fall (0.3908 to 0.3477;
0.4381 to 0.4072). This is not the original claimed unanimous kernel benefit.

Changing the reference alone raises lateral slope on 7/8 subjects, reach on 7/8,
and vertical on 6/8. Mean reach/vertical rise from 0.2990/0.3850 to 0.3908/0.4381.
That implicates absolute covariance regularization in the compression, but it
is not a free accuracy improvement: endpoint RMSE is 34.98 to 35.48 mm and
lateral r is 0.8093 to 0.7868. P5's lateral slope falls by 0.0664 under the
reference change. Reference regularization changes both the GMR means and
covariances supplied to KMP; this run does not separate those two pathways.

## Full comparison

Slopes are model-versus-demo at the original harness's endpoint, averaged over
subjects; identity fidelity has slope 1. The human-versus-fist slope of 0.75 is
a different regression, not a fidelity target. RMSE is a secondary description,
not the revised placement metric or a claim of live performance.

| Condition | Reach slope | Lateral slope | Vertical slope | Lateral r | Endpoint RMSE mm | Lateral above corrected A0 |
|---|---:|---:|---:|---:|---:|---:|
| A0 relative reference | 0.3908 | 0.7020 | 0.4381 | 0.7868 | 35.48 | 0/8 |
| E degenerate x4 | 0.3908 | 0.7020 | 0.4381 | 0.7868 | 35.48 | 0/8 |
| B kh x0.25 | 0.3382 | 0.6544 | 0.3826 | 0.7994 | 37.13 | 2/8 |
| B kh x0.5 | 0.3749 | 0.7033 | 0.4337 | 0.8063 | 35.91 | 3/8 |
| B kh x2 | 0.3860 | 0.6794 | 0.4167 | 0.7722 | 36.58 | 2/8 |
| B kh x4 | 0.3944 | 0.6759 | 0.3832 | 0.7876 | 36.63 | 3/8 |
| B kh x8 | 0.3587 | 0.6518 | 0.3482 | 0.7982 | 36.46 | 1/8 |
| C whitened | 0.3477 | 0.6999 | 0.4072 | 0.7460 | 39.01 | 4/8 |
| C whitened kh x4 | 0.3090 | 0.5682 | 0.2530 | 0.7239 | 39.09 | 2/8 |
| D lamda 0.1 | 0.4265 | 0.6302 | 0.4290 | 0.6376 | 40.47 | 4/8 |
| D lamda 10 | 0.3610 | 0.6833 | 0.4101 | 0.8202 | 34.51 | 2/8 |
| legacy shipped reference | 0.2990 | 0.5450 | 0.3850 | 0.8093 | 34.98 | 1/8 |

No bandwidth setting yields a consistent lateral gain over corrected A0:
the largest mean is 0.7033 at kh x0.5, only 3/8 bodies higher. Whitening with
kh x4 reduces lateral to 0.5682 and vertical to 0.2530. The ridge alternatives
also do not recover lateral slope consistently. These are the registered
settings; this is not proof that every anisotropic kernel must fail.

## Reproduction and saved artifacts

- Uniform x4 control: maximum raw prediction delta **0.0 mm on every subject**,
  below the unchanged 1e-9 mm tolerance, both in the separate control run and
  in the completed sweep.
- Legacy shipped row: every stored per-subject metric reproduces the original
  A0 row exactly (maximum delta **0.0**). This checks rounded legacy metrics;
  the original harness did not save raw legacy predictions.
- Synthetic tests cover uniform/anisotropic input scaling, output-unit scaling,
  constant-axis rejection, and interruption/restart without repeating saved fits.
- All **4,224 fits / 96 cells** are checkpointed on disk. The final sweep is
  `lateral_kernel_relative.json`; verification is `lateral_kernel_verification.json`.
  The failed original `lateral_kernel.json` is preserved, not rehabilitated.
- The last restart loaded 3,828 saved fits, completed the remaining 396, and
  finished under the resource guard in 3m30s (peak RSS 484,520 KB).

## Scope and decision

This is the original within-subject, 44-take-per-subject LOTO harness. It does
not apply the full admitted-training/scoring chain, and must not be substituted
for that evaluation. Input whitening is trained within each LOTO fold. Relative
regularization remains opt-in; runtime defaults and the shipped kernel are not
changed. Outputs are commanded, not executed.

**No configuration is adopted.** A candidate reference/kernel change still
requires the full distance-to-support, covariance-gate and person-curve chain
in the candidate input geometry (§89/§90.3). The supported mechanism finding is
sensitivity to upstream regularization, with no remaining whitening benefit in
this corrected sweep; residual lateral compression remains.

## Follow-up evaluation plan

The staged adoption evaluation is specified in
[W_RELATIVE_REGULARIZATION_EVALUATION.md](W_RELATIVE_REGULARIZATION_EVALUATION.md).
It compares the two reference policies under the original re-cut/admitted/gated
D3 protocol, gates interpretation on reproduction, saves every completed fit,
and separates offline qualification from hardware validation and deployment.
No follow-up fits have been launched by writing this plan.

## Follow-up completed — adoption screen failed

The re-cut/admitted/gated LOSO follow-up is now complete through the paired
accuracy/motion and numerical-control stages. See
[relative_reference_eval/RESULTS.md](relative_reference_eval/RESULTS.md).
Lateral slope improves 0.3669 → 0.4275 on 7/8 people, but approach RMSE increases
21.17 → 22.24 mm, commanded jerk rises ~28%, and P8's envelope coverage falls
27.5% → 7.5%. All baseline and x4 gates pass; own-arm order floors are numerical
noise. The frozen early-stop rule applies: retain the current reference and do
not proceed to the covariance/person-curve/hardware stages for this candidate.

The user-requested lateral/vertical alignment decomposition is now saved in
[relative_reference_eval/RESULTS.md](relative_reference_eval/RESULTS.md#alignment-trade-clarified--user-requested-decomposition-2026-09-08).
It uses existing predictions only: vertical envelope coverage gains 8/320 takes,
lateral coverage loses 10/320, and mean absolute lateral error increases
12.58 → 13.72 mm. On-face improves by 7/320, but joint-envelope coverage loses
3/320. The +1.07 mm approach RMSE is not, by itself, the reason to reject the trade.

## Light component-count probe

A small within-subject 2/4/8/12-component probe on P2/P8 is complete:
[GMM_COMPONENT_PROBE.md](GMM_COMPONENT_PROBE.md). Controls reproduce exactly;
two components worsen alignment, while four/twelve modestly improve P8 and
leave P2 roughly flat. Eight selected held-out takes per person; 80 fits total,
40 seconds. No parameter is adopted and no full tuning sweep was run.

The same light probe has now run across **all eight participants** (64 held-out
takes, 320 fits). All controls pass and P2/P8 reproduce the earlier probe exactly.
[All-participant results](GMM_COMPONENT_PROBE_ALL.md): two/four components worsen
average placement; twelve reduces lateral absolute error by 0.24 mm but increases
vertical error by 0.20 mm, leaving placement essentially unchanged. No adoption.
