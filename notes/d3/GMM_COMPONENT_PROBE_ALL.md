# GMM component probe — all eight participants

Completed 2026-09-08. **Nothing was lost:** the final all-eight artifact contains
all 64 selected held-out takes × four component settings (256 scored fits),
plus results of the 64 duplicate-default controls: 320 fits total. All controls
have 0.0 mm raw difference, and the P2/P8 records reproduce the earlier probe
exactly. The original two-person artifact remains intact. Predictions at contact
and per-take scores are saved; this light probe does not serialize fitted models
or full trajectories. No running process is needed to retain the results.

Same protocol as the first probe: eight evenly spaced eligible bump IDs per
participant, within-subject LOTO with admitted training, re-cut data, absolute
reference regularization, input-sorted reference, original kernel/ridge and gate,
n_ref=120. Counts 2/4/8/12. Runtime **2m52s**, peak RSS 513,524 KB. The re-cut driver
verified eight actual loader calls and promoted the complete artifact.

## Average results

Means over subjects, each itself an eight-take mean. Lower is better throughout.
These are not the full D3 headline population or aggregation.

| Components | Approach RMSE mm | Absolute lateral error mm | Absolute vertical error mm | Placement magnitude mm |
|---|---:|---:|---:|---:|
| 2 | 20.94 | 11.90 | 13.49 | 19.70 |
| 4 | 19.60 | 9.94 | 11.00 | 16.49 |
| 8 | 19.52 | 9.20 | 10.51 | 15.60 |
| 12 | 19.36 | 8.96 | 10.71 | 15.62 |

**Two components clearly lose alignment:** placement and vertical error worsen
on all eight people. Four components also lose on average; placement improves
only on P8 (1/8). The P8-specific four-component improvement from the initial
probe does not generalize across this sample.

**Twelve versus eight is a small trade, not a clear overall gain:** approach
RMSE −0.16 mm (5/8 improve), lateral absolute error −0.24 mm (6/8), vertical
absolute error +0.20 mm (4/8 improve), and placement magnitude +0.02 mm
(4/8 improve). P1's vertical error rises **1.84 mm** while its approach RMSE
improves **1.45 mm**; P6's placement improves **0.88 mm** while approach RMSE
worsens **0.74 mm**. Read those opposing effects together.

## Per-person differences, twelve minus eight

Negative means improvement. This table exposes the trade hidden by the average.

| Subject | Approach RMSE Δ mm | Lateral absolute error Δ mm | Vertical absolute error Δ mm | Placement magnitude Δ mm |
|---|---:|---:|---:|---:|
| D3_P1_Session | -1.451 | -0.688 | +1.838 | +0.917 |
| D3_P2_Session | -0.133 | +0.055 | -0.179 | +0.060 |
| D3_P3_Session | -0.055 | -0.283 | -0.033 | -0.488 |
| D3_P4_Session | -0.297 | +0.381 | +0.132 | +0.321 |
| D3_P5_Session | +0.307 | -0.386 | +0.820 | +0.791 |
| D3_P6_Session | +0.743 | -0.635 | -0.573 | -0.877 |
| D3_P7_Session | +0.655 | -0.189 | +0.226 | -0.029 |
| D3_P8_Session | -1.069 | -0.149 | -0.623 | -0.548 |

## Reading and next step

This expanded probe weakens the case for broad component-count tuning as a large
performance lever. Eight remains a reasonable setting; twelve offers a small
lateral-error reduction with no mean placement improvement. This is a light
screen, not an equivalence test, validated optimum, or evidence of a data ceiling.
Only eight takes per participant were evaluated; slope diagnostics from those
eight points must not carry a strong conclusion. P2/P8 had already been examined,
so the extension remains exploratory, not independent validation.

No further tuning was run and nothing was adopted. If a focused continuation is
wanted, compare 8 versus 12 on all eligible within-subject held-out takes before
considering a cross-user study. Do not automatically expand the grid based on
these results. This probe did not score on-face/envelope, uncertainty, or jerk.
The demonstrations represent normal convergent bumps, not lateral retargeting.

Artifacts: `gmm_component_probe_all_recut.json` (complete per-take results),
`gmm_component_probe_all_summary.json` (aggregation and verification),
`gmm_component_probe_all_checkpoint.json` (partial-progress record), and the
unchanged earlier `gmm_component_probe_recut.json`. Use the final artifact for
reporting; the checkpoint may lag its final summary.
