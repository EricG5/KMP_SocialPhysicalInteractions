# Preflight pack — the offline half of hardware checks 1 and 2

**Both checks ask the one question offline work structurally cannot answer:
⚑ COMMANDED ≠ EXECUTED.** Everything in this directory is a **command stream**.
Nothing here measures what the arm does.

Built by `experiments/d3_preflight_pack.py`; artifact `notes/d3/preflight_pack.json`.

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

## ⚑ The reading rule was amended by its own negative control

The rule shipped as *"a clean jerk trace beside a large tracking error is a failed
check."* Run against a deliberately over-filtered stream this scorer returns
**jerk ratio 0.02 with 0.7 mm of tracking error** — a low-pass strips the
high-frequency content while barely moving the *path*.

⛔ **Sub-millimetre position error does not exonerate a controller.** The jerk
ratio is the finding; position error separates a *filter* from a *lag or a
saturation*, and only the second shows up in millimetres.

## What the numbers are, and what they are not

| | |
|---|---|
| commanded jerk vs the demonstration | **×11.4 median, ×41.6 worst** at the node's 240 Hz |
| ⚑ rate sensitivity | the ratio is a **third derivative** and is **not stable across rates** — 7.8× at 120 Hz, 9.8× at 60 Hz, 6.4× at 30 Hz. **Quote the rate or the number means nothing** |
| ⛔ the ×4.3 in earlier drafts | a **D2** number, at 60 Hz, centred featurizer, ungated prediction, quoted with no rate. Not the D3 target |
| commanded abort advance | **11.0 mm median / 45.8 mm worst** toward the withdrawing fist; on §109's commit-frame +X axis **18.2 / 63.4 mm** |
| ⚑ vs §109's 15.1 / 58 mm | that is the **ungated, centred** prediction at 30 Hz on a probe subset. This is the **gated, causal, 240 Hz command** on all 32. Different quantities — the command is the slightly worse of the two |
| CLIK clamp exposure | 2.0–22.0 % of frames per take exceed 0.30 m/s |

⛔ There is **no absolute tolerability bar** in this project. Positional task
tolerance is unmeasured, so every figure is a margin against the commanded
stream, never a millimetre pass mark.
