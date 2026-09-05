Update: §123 (W-KNN-GAP) has run. This CONFIRMS existing results — nothing adopted,
nothing withdrawn. No document upload needed; this note is the whole delta.

WHY IT RAN
§122 established k-NN input parity but deferred one channel: `gap` (the closed-loop
CA↔OA proximity input, P2/P3), because its value is a function of the arm's own output
and so needs a rollout rather than a rescaling. That left §117.3's "the gap channel is
worth only +0.6 to the k-NN" untested at the k-NN's actual operating point — §117.3
scored it at k=100, and §121.7/§122 show best-of-grid is k≈21.

WHAT RAN
`d3_knn_gap.py` → `notes/d3/knn_gap.json`. 6 arms (Kp0 control + gap scales
×0.25/×0.5/×1/×2/×4) × 14 k values × 8 LOSO folds = 26,880 scored predictions, 9.4 min.
Rollout and scorer IMPORTED from `d3_phase_within`, not copied, so §117.3's loop body
cannot drift. All four gates 0.000e+00 on complete 320/320-take coverage; the three
k=100 rows reproduce §117.3's published 87.5 / 88.1 / 86.6 exactly.

RESULT — the channel does nothing for the k-NN even when tuned (pooled best-of-grid k)
  arm          k*    arr∧face    Δ      place   jerk
  Kp0 control  21    88.8        —      19.41   924
  Kg ×0.5      21    89.1      +0.3     18.89   772
  Kg ×1        55    86.9      −1.9     18.04   565
  Kg ×2        55    80.9      −7.9     19.62   530
  Kg ×4        89    69.1     −19.7     20.71   454
Best gap +0.30 pts against a 3.59 pt floor, positive on 2 of 8 folds, pairing spread
10.0 — noise with a sign. Under the MORE generous per-fold oracle the control widens
its lead (92.2 vs 91.6). k-NN input parity is now COMPLETE: progress, elapsed, velocity
weight, weighting scheme (§122) and gap (§123). Nothing beats `P0 [sep, closing]` raw.

THREE FINDINGS WORTH CARRYING
1. §117.3 was right for a partly wrong reason. Tuning k lifts the CONTROL by 1.3 pts
   and halves the gain (+0.6 at k=100 → +0.3 at each arm's own k*). General form: a
   handicapped control biases the answer IN THE DIRECTION OF THE EFFECT BEING TESTED —
   it does not merely add noise.
2. ⚑ CORRECTS A GENERALISATION §122 INVITED. §122 found the velocity WEIGHT inert above
   zero ("presence is everything, weight is nothing"). Gap scale spans 19.7 pts, so
   §116.2's "the weight matters more than the idea" extends to the k-NN intact. The
   contrast is CHANNEL-driven (velocity vs gap), NOT estimator-driven (KMP vs k-NN).
   Do not generalise weight-inertness to any other channel.
3. k* RISES with gap scale (21 → 89), not falls as predicted. `gap` is a function of the
   arm's own output, so amplifying it makes the query trajectory self-driven and k
   becomes a LOOP-GAIN DAMPER rather than a bias/variance knob. Scale and k are
   therefore not separable — which is why §117.3's fixed-k sweep could not answer this.

METHOD RULE EARNED (§77 instance 27)
A reproduction gate passed at 0.000e+00 on 44 of 320 takes and reported PASS: it joined
on `segment_idx`, which is unique WITHIN a subject but not across the corpus (320 D3
takes carry only 44 distinct values), collapsing the join 7:1. The conclusion never
moved, but the gate protecting it was nearly decorative. ⚑ A REPRODUCTION GATE MUST
ASSERT ITS OWN COVERAGE — a worst-|Δ| of zero over an unstated denominator is not a
pass. Same class as D2-3's take_idx fan-out.

WHAT THIS DOES NOT CHANGE
- The gap channel is still worth +6.5 pts to the KMP (§116/§117). NOT withdrawn. What
  is sharpened is §116.6's reading: the channel removes a KMP-SPECIFIC DEFICIT rather
  than conferring a capability — and that now holds against a k-NN tuned on its own grid.
- §118.3's abort battery FAILED the gap arms (worst advance 234.9 mm vs 45.8; latency
  +35.4 ms) and was NOT re-tested here. Had the result gone the other way, the next step
  would have been the abort battery, not adoption.
- §91–§122 stand exactly as run. Nothing adopted; `P0 [sep, closing]` ships.

SCOPE (unchanged, binding)
D3 only — D2 is not reportable. COMMANDED, not executed. Scored against a FROZEN
partner. Floors: arr∧face 3.59 pooled / 19.05 per-fold, place 3.45 mm, jerk 210.2,
v* 0.0517.
