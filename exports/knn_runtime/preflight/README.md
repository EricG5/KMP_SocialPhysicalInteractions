# Preflight pack, **k-NN arm** — the offline half of hardware checks 1 and 2

**Both checks ask the one question offline work structurally cannot answer:
⚑ COMMANDED ≠ EXECUTED.** Everything in this directory is a **command stream**.
Nothing here measures what the arm does.

Built by `experiments/d3_preflight_pack_knn.py`; artifact
`notes/d3/preflight_pack_knn.json`.

## ⚠ Why this pack exists

`exports/kmp_runtime/preflight/check1.npz` replays the **KMP's** command stream.
Its 6 takes were declared by a rule evaluated on the **KMP's** distribution — so
"both jerk extremes / worst clamp exposure / median" are the KMP's extremes.
**Hardware check 1 as previously specced would certify an arm that is not being
deployed.**

Same builder, same declaring rule, k-NN k=100 stream. ⚑ **The rule picks
different takes**, which is the whole point:

| arm | declared takes |
|---|---|
| **k-NN (deployed)** | P2/5, P4/4, P5/11, P6/31, P7/7, P8/0 |
| KMP (second arm) | P2/5, P5/0, P6/0, P6/7, P6/31, P8/35 |

Only **2 of 6** overlap.

## Files

| | |
|---|---|
| `check1.npz` | 6 declared takes — `take_id`, `t`, `p_fist_base`, `cmd_ee_base`, `demo_ee_base`, `cmd_speed_mps` |
| `check2_abort.npz` | all **32** cell-A aborts over `[t_commit, t_abort + 4 s)`, plus `k_abort` |
| `score_executed.py` | numpy only. Run here or in the robot workspace |

## How to run

Replay `p_fist_base` through the node at its own clock, log the executed EE, then

```
python3 score_executed.py check1.npz       executed_check1.npz
python3 score_executed.py check2_abort.npz executed_check2.npz
```

`executed_*.npz` needs `take_id`, `t`, `ee_base` (N,3) in the robot base frame.

## ⚑ The commanded jerk ratio — and it carries its rate or it means nothing

Jerk RMS is a **third derivative**, so its ratio is **not stable across sampling
rates**: the decimation phase alone moves it, and 120 Hz reads *lower* than
60 Hz on both arms.

| rate | k-NN median | k-NN p90 | k-NN worst | *KMP median* |
|---|---|---|---|---|
| **240 Hz** | 19.85× | 30.91× | 52.99× | 11.37× |
| **120 Hz** | 12.17× | 19.42× | 38.66× | 7.82× |
| **60 Hz** | 15.38× | 27.92× | 51.45× | 9.82× |
| **30 Hz** | 9.41× | 17.22× | 33.51× | 6.37× |

n = 48 takes at every rate.

⛔ **The KMP's ×11.4 / ×41.6 do NOT transfer.** On the same fixture at 240 Hz
the deployed k-NN commands **×19.85 median /
×52.99 worst** — roughly **1.7× the KMP's ratio**, which is
the expected direction: §118.1 measured the k-NN's own jerk at 575 against the
KMP's 329 at 60 Hz. **The deployed arm is the rougher one, and that is a
disclosed property of the choice, not a surprise.**

⛔ And the ×4.3 in older drafts is a **D2** number at 60 Hz with a centred
featurizer and an ungated prediction, quoted with no rate. Not a target for
anything here.

## Check 2 — commanded abort advance

| axis | median | worst |
|---|---|---|
| robot→fist at the abort | **5.17 mm** | 58.45 mm |
| commit-frame +X (§109's axis) | 13.92 mm | 61.02 mm |

⚑ **REPRODUCTION GATE: PASS.** These reproduce §118.3's `knn [p0]` row
**exactly** on all four statistics over all 32 aborts. That row was already the
gated, causal, 240 Hz command, so exact agreement confirms this pack replays the
arm that was scored.

**Against the KMP's 10.99 mm median / 45.78 worst on the same axis and window,
the deployed arm advances less than half as far toward a withdrawing human at
the median.** §119.1 gives the mechanism: a k-NN mean is a convex combination of
demonstrated targets, so its commands cannot leave their envelope — measured
excursion **0.000e+00** on every abort take, where the KMP leaves it on **65.6 %**.

⛔ **Bounded by the demonstrations is NOT bounded by a safety envelope.** The
demonstrations were never certified safe, merely performed. The independent
safety bar is still required and this does not substitute for it.

## ⚑ The reading rule was amended by its own negative control

The rule shipped as *"a clean jerk trace beside a large tracking error is a
failed check."* Run against a deliberately over-filtered stream the scorer
returns **jerk ratio 0.02 with 0.7 mm of tracking error** — a low-pass strips
the high-frequency content while barely moving the *path*.

⛔ **Sub-millimetre position error does not exonerate a controller.** The jerk
ratio is the finding; position error separates a *filter* from a *lag or a
saturation*, and only the second shows up in millimetres.

## No absolute bar

⛔ There is **no absolute tolerability bar** in this project. Positional task
tolerance is unmeasured, so every figure is a margin against the commanded
stream, never a millimetre pass mark.

⛔ **The response to a check 1 failure is a controller or seam change, never a
model change.** Re-fitting to compensate for a controller would make the model
the record of a controller's defect.
