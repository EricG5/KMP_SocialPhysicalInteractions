# D3 lateral kernel mechanism test — 2026-09-07

The original `lateral_kernel.json` failed its uniform-rescale null and is invalid
for mechanism inference. Preserve it as the failed experiment record.

Corrected protocol (declared before corrected sweep):

- Preserve absolute regularization as the default to avoid adopting a method
  change in the runtime or invalidating the existing cross-user record.
- Opt in to per-training-axis relative covariance regularization in initialization,
  EM and GMR. Calculate in standardized joint coordinates and restore output units.
  Constant training axes raise an error rather than receiving an arbitrary floor.
- Corrected A0 retains the original kernel but changes the reference regularization.
  A separate legacy row measures that reference change. E compares with corrected
  A0; agreement with the old shipped model cannot be required after changing its
  regularization. The synthetic test verifies anisotropic reference invariance too.
- Fit whitening scales on each LOTO training set, excluding the held-out take.
- Compare raw endpoint predictions (mm), require maximum absolute difference below
  1e-9, reject nonfinite values, fail closed before reading alternative cells.
- Run all eight subjects' controls before the sweep; sweep repeats controls.
- Read model-versus-demo lateral slope alongside reach/vertical slopes and per-body
  direction. Identity fidelity has slope 1. The human-versus-fist slope of 0.75 is
  a DIFFERENT regression and must not be treated as the fidelity target.
- This retains the original harness's within-subject dataset/window definition;
  it is not a replacement for the admitted/scoring cross-user chain.

Numerical diagnostic: applying relative diagonal additions in raw coordinates
reduced P1's null difference to 1.0106637304829746e-08 mm, still above the frozen
1e-9 mm gate. Standardized arithmetic is used to avoid this unit sensitivity;
the tolerance was not relaxed.

Validation command (ROS environment sourced):
`OPENBLAS_NUM_THREADS=1 python3 -m experiments.check_relative_gmr`.
Corpus commands: `experiments/run_guarded.sh python3 experiments/d3_lateral_kernel.py --gate-only`,
then the same command without `--gate-only`. No wall-clock timeout is imposed.

Adoption remains prohibited pending distance-to-support, covariance gate and
person-curve re-evaluation in the candidate geometry. All predictions are
commanded, not executed.

Control result: all eight subjects pass with exactly **0.0 mm** maximum absolute
prediction difference. Artifact: `lateral_kernel_relative_gate.json`. Guarded
runtime 7m26s, peak RSS 486,668 KB. The complete sweep started only after this pass.

## Paused at user request

The full sweep was suspended with SIGSTOP, verified process state `TN`:
PID **14936**, command `python3 experiments/d3_lateral_kernel.py`, CPU time
11m13s at suspension. All completed sweep work remains in this process's memory;
the full sweep has NOT yet written a result file. The separate eight-subject
control artifact is safely on disk. P1 is complete; P2 was in progress.

Resume the existing process with `kill -CONT 14936`, after verifying its command
with `ps -p 14936 -o pid,stat,etime,time,rss,args`. The guard remains attached.
Do not start another sweep. Original tool session ID: 68323.

This is an in-memory pause, NOT a disk checkpoint. Rebooting or terminating the
process loses the unfinished sweep. The current harness writes only at the end;
editing it now cannot add checkpointing to the already-running Python process.
A future runner should save raw fold predictions atomically and validate the
code/data/configuration identity on resume. Do not claim that capability exists.

## Restart with disk checkpoints

On the user's instruction to continue, PID 14936 was absent and no other sweep
was running. The unfinished sweep must be repeated; the completed control
artifact remains available. The runner now saves raw predictions after EVERY
fit under `notes/d3/lateral_kernel_checkpoints/<subject>/<cell>.json`, using an
atomic replacement. Restart the same guarded command to reuse completed fits.
Code, input/output arrays, configuration and NumPy version are fingerprinted;
a mismatch fails closed instead of mixing results. Gates are re-evaluated from
restored raw predictions. Synthetic interruption/restart verification passes:
only missing fits run, and fully cached reruns reproduce gate and metrics.

## COMPLETE — 2026-09-08

All 4,224 fits are saved, including all 96 cell checkpoints. No process needs
to remain alive. Final results: `lateral_kernel_relative.json`; interpretation:
`LATERAL_KERNEL_RESULTS.md`; reproduction checks: `lateral_kernel_verification.json`.
The final restart reused 3,828 saved fits and ran only the missing 396.
