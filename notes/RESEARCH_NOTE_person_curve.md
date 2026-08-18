# RESEARCH NOTE — LOSO error vs number of training PEOPLE (circle back after the 2026-07-10 capture)

**Status: 5-SUBJECT RUN DONE 2026-07-10** —
`experiments/loso_ntrain_curve_5subj.py` →
`notes/fistbump_loso/ntrain_curve_5subj.json` + `.png`; full read in
`run_log.md` (2026-07-10 campaign entry). Headline: volume-matched mean
curve 47.9 → 43.1 → 41.0 → 41.3 mm (k=1→4) — **flattens by k=2–3 (no
linear descent)** but plateaus ~1.5–2× above the within-person floor
(16–28 mm), and the fold curves split: the three in-family subjects
descend toward ~1.4× floor while the two body-geometry extremes
(fb0710 tall, fb0710b short) stay FLAT — a support-COVERAGE residual
(smooth, covariance-flagged), not an identity cliff. Shape identity gap
vs k: +23.3/+18.2/+15.0/+14.1 mm. Hybrid orientation needs no people
(8.4→7.7°). The world-frame contrast ablation (below) is still open, and
is now the main missing piece for the writeup. Original note kept below.

Written 2026-07-09 after the 3-subject LOSO. This is
the analysis Eric flagged as core to his research topic (HRI): sample
efficiency in *persons*, not demos.

## The research question

*How many people must demonstrate a social-motor interaction before a robot
can perform it with a stranger?* Person-count is the quantity that actually
costs in HRI data collection. The flat cross-subject identity gap is the
"stranger tax"; the curve measures how fast it amortizes.

**Architecture tie-in (the publishable contrast):** the person-invariant
encoding (head-anchored `interaction_origin` input + near-contact relative
output) PREDICTS a fast-flattening curve. A world-frame model should keep
needing people. That ablation (same curve, world-frame encoding) is worth
running alongside.

## Current data points (3 subjects, 2026-07-09)

`experiments/loso_ntrain_curve.py` → `notes/fistbump_loso/ntrain_curve.json`
(raw KMP-A, position; volume-matched = pair subsampled to smaller single-
subject count, 3 seeds):

| held-out | worst 1p | best 1p | 2p matched | 2p full |
|---|---|---|---|---|
| fb0708 | 37.3 | 33.8 | 33.5 | 32.4 |
| fb0709 | 42.7 | 37.1 | 37.0 | 35.9 |
| pilot  | 28.4 | 25.8 | 24.9 | 23.2 |

- Trainer identity matters: 3–6 mm spread between single trainers.
- At matched volume, 2 people ≈ the BEST single person and beat the average
  by 2–3 mm — diversity buys what picking the right demonstrator would,
  without knowing who that is.
- Volume adds only ~1 mm beyond diversity.
- Consistent: shape-test identity gap halved +22 → +11 mm when LOSO training
  went 1 → 2 people (2-subj run → `results_3subj.json`).

## What to run with 5 subjects

1. Extend `loso_ntrain_curve.py`: per held-out subject, train on every
   subset of the other 4 with sizes 1..4 (or sampled subsets at each size),
   **always volume-matched** (subsample every pool to the smallest
   single-subject count; people and demos confound otherwise). Report
   pos_rmse + pos@contact; add hybrid orientation@contact as a secondary
   channel.
2. Shape-test identity gap vs n_train (does +11 mm keep shrinking?).
3. **The go/no-go read:** does cross-person error flatten toward the
   within-person floor (15–24 mm LOTO) by n_train = 4, or is it still
   dropping ~linearly? Flattening ⇒ the person-invariant encoding works and
   the approach scales. Linear descent ⇒ generalization is being bought with
   bodies — approach questionable.
4. Optional ablation for the paper: same curve with a world-frame (no
   origin, absolute) encoding as the contrast condition.

## Claim-scope framing to carry into the writeup (stereotypy discussion, 2026-07-09)

- Stereotyped controlled agent = robot surrogate; legible/repeatable output
  is a deployment feature, not a confound, BUT orientation numbers measure
  output consistency more than adaptivity (naive-mean is competitive there);
  position@contact is the earned reactivity evidence (naive 97–136 mm vs
  KMP 23–55 mm — the meet point moves with the person and the model tracks
  it).
- Scope condition to log: square, frontal, right-into-left bump, single
  tempo.
- Testable prediction: as approach-angle variation enters the data,
  Variant B's (hybrid's) orientation margin over A should GROW — the square
  configuration under-tests B's invariance claim, and B already wins.
