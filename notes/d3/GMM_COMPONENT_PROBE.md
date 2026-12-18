# Light GMM component probe — 2026-09-08

**Component count matters, but there is no clear universal winner in this small
probe.** Two components worsened endpoint alignment on both subjects. Four and
twelve components modestly improved P8; P2 was largely flat across 4/8/12.
This supports a bounded follow-up, not immediate tuning/adoption or a claim that
more components recover lateral adjustment.

Frozen before fitting: P2 (historically clean first-fit subject), P8 (prior
alignment failure case); eight evenly spaced eligible bump IDs per person;
within-subject leave-one-take-out against the other admitted training takes.
The test population is selected from eligible scored bumps, not filtered to
training-admitted takes. Components 2/4/8/12; original absolute regularization,
input-sorted reference, kernel/ridge, 120 reference points, and runtime gate held
fixed. Uses the re-cut driver. No whitening or relative-regularization arm.

80 fits including a separate default-eight control on each of 16 test takes.
Explicit-eight reproduces default-eight predictions exactly (0.0 mm maximum
raw difference on both subjects; 1e-9 mm tolerance). This is a harness identity
control, not reproduction of the full previous LOSO/LOTO experiment.
Runtime 39.38 seconds, peak RSS 478,024 KB. All scored endpoints and per-take
metrics are saved in `gmm_component_probe_recut.json`; partial progress was
written after each take. This small runner saves progress but has no automatic
resume or serialized model cache. No ongoing process is needed.

| Subject | Components | Approach RMSE mm | Mean absolute lateral error mm | Mean absolute vertical error mm | Placement magnitude mm |
|---|---:|---:|---:|---:|---:|
| D3_P2_Session | 2 | 22.43 | 17.29 | 16.42 | 26.05 |
| D3_P2_Session | 4 | 20.65 | 12.90 | 11.23 | 19.56 |
| D3_P2_Session | 8 | 20.62 | 12.49 | 11.86 | 19.26 |
| D3_P2_Session | 12 | 20.48 | 12.54 | 11.68 | 19.32 |
| D3_P8_Session | 2 | 14.89 | 11.82 | 14.72 | 20.13 |
| D3_P8_Session | 4 | 14.60 | 9.51 | 13.77 | 17.43 |
| D3_P8_Session | 8 | 15.40 | 9.69 | 14.24 | 18.21 |
| D3_P8_Session | 12 | 14.33 | 9.54 | 13.62 | 17.66 |

These are means over just eight selected takes per person, not the full reported
D3 population or its aggregation. Alignment errors are measured in the demonstrated
prop frame at contact. Approach uses the existing subsampled window and gate;
the contact sample is appended to that query sequence using the last closing
value. No on-face/envelope or jerk claim is made by this probe. Endpoint slopes
are saved as diagnostics, but eight points (and two deliberately selected bodies)
are too few for a robust slope or population conclusion.

P8 versus eight components: four reduces approach RMSE by 0.80 mm and placement
magnitude by 0.78 mm; twelve reduces them by 1.07 mm and 0.55 mm. P2: four changes
approach RMSE by +0.03 mm and placement by +0.30 mm; twelve changes them by
−0.13 mm and +0.06 mm. Two components illustrate why approach alone is inadequate:
P8's approach error improves, while lateral/vertical alignment worsens.

If pursued, the next bounded check is all eligible held-out takes on these same
two people for 4/8/12, before spending on a larger cross-user/nested selection
study. Any such step remains exploratory; no configuration is adopted. The
collection contains normal converging bumps, not demonstrated lateral retargeting.

## All-eight extension complete

See [GMM_COMPONENT_PROBE_ALL.md](GMM_COMPONENT_PROBE_ALL.md). P2/P8 reproduce
exactly. Across eight people, four components worsen average placement; twelve
has a small lateral/vertical trade with essentially unchanged placement. This
supersedes the initial two-person reading for deciding whether to expand tuning.
