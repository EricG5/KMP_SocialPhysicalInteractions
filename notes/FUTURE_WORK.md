# FUTURE WORK — after the 5-subject campaign (2026-07-10)

Status snapshot this list assumes: 5-subject corpus QC'd (98 demos); person
curve, 5-subject LOSO, and [pos]-vs-[pos,vel] ablation done (run_log
2026-07-10); verdict = **go for further KMP development**, claim ceiling =
*"position transfers with smooth, covariance-flagged, human-closable
degradation for in-cohort geometry."* Items ordered by what they buy per
unit effort.

> **UPDATE (2026-07-21) — the cross-user scaling study ran (kmp_development.md
> §22; `notes/CROSS_USER_SCALING_PLAN.md`) and re-weights this list with
> evidence.** The outlier failure is **arm-length / reach-shape, and it is
> ORTHOGONAL to head height**: stature scaling moved nothing (flat ±6 mm), a
> relational `p_obs−p_ctrl` reframe cut whole-path RMSE everywhere but its
> pos@contact benefit is **capped/inverted by the clamped standoff**, and the
> residual is not closable on current data. Consequences below: **1b sharpened to
> arm-length not just stature; new 1f (body markers) is now evidence-justified and
> top-tier; standoff un-clamping is promoted from the parked 3b to a data priority
> (1g); 2c (origin-height scalar) is effectively pre-answered NEGATIVE and
> downgraded.**

## 1. Data before models (the campaign's clearest lesson)

- **1a. Positional task-tolerance capture.** We have a measured roll
  tolerance (static-check sweeps, 49–89° spans) but NO positional
  equivalent — which is why "2–4 cm may be tolerable" is currently a guess.
  Add a protocol section: deliberately offset bumps at graded offsets
  (e.g. 0/2/4/6/8 cm, lateral + vertical), participant reports
  success/awkwardness per bump. Turns the position metric into a
  task-grounded threshold the same way the roll sweeps grounded
  orientation. Cheap; fits existing capture machinery.
- **1b. Arm-length / stature-diverse demonstrators.** The person curve
  flattens by k=2–3 but the two geometry-outlier folds are FLAT at
  ~50–60 mm — a support-coverage residual. **§22 sharpened this: recruit for
  ARM-LENGTH / reach spread, not stature alone** — fb0710b is a stature-
  orthogonal reach outlier (near-median head height, 32 %-short approach-axis
  reach), so head height does not identify the axis that breaks the baseline.
  1–2 extreme-reach demonstrators likely buy more than any modeling change.
- **1f. Body markers (shoulder / upper-arm rigid bodies) — NEW, evidence-
  justified by §22.** The outlier residual is arm-length/reach-shape and
  ORTHOGONAL to the only scalar the corpus has (head height), so it is not
  closable on current data. A shoulder/upper-arm marker makes arm-length
  normalization computable (and torso-based "square-to-user" a better frame
  than head-yaw). This is the branch-3 verdict's deliverable — the single most
  load-bearing addition for the cross-user result. Keep it to ≤1–2 scalars at
  runtime (arm length, shoulder height); a dense skeleton would win offline and
  hurt live.
- **1g. Un-clamp standoff — promoted from parked 3b to a data priority (§22).**
  Beyond being the biggest un-tested cross-user axis, §22 showed the relational
  encoding's contact benefit is CAPPED by the fixed standoff (it discards the
  body-displaced endpoint the clamp creates). Un-clamping is needed both to
  stress transfer AND to let the separation-at-contact carry the standoff so the
  relational rep can place the endpoint. Vary interpersonal distance across
  stratified cells.
- **1c. Interleave tempo cells** (FB6 confound: cells ran in blocks, tempo
  confounded with session time / warm-up drift).
- **1d. Fix the Vicon-PC sender stall before the next capture**
  (STALL_ROOT_CAUSE_2026_07_10.md — Wi-Fi adapter / console / buffered
  DataStream mode). FB7 lost one take to it and carries 30–60 ms holes in
  four training segments; max gap is growing (67 → 323 ms).
- **1e. Approach-angle variation** (non-frontal bumps). The square-only
  data under-tests Variant B's invariance claim; the pre-registered
  prediction (2026-07-09) is that B's margin over A GROWS with approach
  angle. This is also the dataset that decides whether B earns its place
  (see 2a).

## 2. Modeling items (each gated by an observed defect, not speculation)

- **2a. B-arm roll import fix.** Hybrid−A(cal) splits by cohort: −4.1° to
  −0.2° for in-family folds, +4.9/+1.9° for fb0710/fb0710b — the relative
  encoding imports the OBSERVED fist's own roll variability
  (tempo-dependent for fb0710) while stereotyped absolute-A is near-floor.
  Options, in order: (i) roll-quotient the B-arm blend (task tolerance
  49–89° says roll is cheap); (ii) gate B by observed-side orientation
  stability; (iii) drop B for orientation until 1e data exists. Note the
  quotient must NOT leak into the fold gate (invariant 6 keeps full
  geodesic).
- **2b. Sensing-realistic velocity ablation.** [pos,vel] is ≈free on RMSE
  and wins pos@contact broadly — but the 240 Hz Vicon derivative flatters
  deployment sensing (track-B lesson). Re-run the ablation with the
  velocity channel downsampled to ~20–26 Hz + latency + dropout injected
  to RGB-D-tracker statistics before committing [pos,vel] to the
  deployment model.
- **2c. Origin-height (stature proxy) as ONE scalar input dimension —
  DOWNGRADED (§22 pre-answered it NEGATIVE).** The offline head-height-
  normalized rep (arm C of the Test-3 ablation) moved the outliers essentially
  nothing (flat ±6 mm; 0 mm on fb0710b), because the reach residual is
  orthogonal to head height. Do NOT invest here unless 1f body markers reveal a
  stature-*correlated* component after arm-length is accounted for; the
  runtime-scalar slot should be spent on **arm length**, not origin-height.
- **2d. World-frame person-curve ablation** (same curve, no origin,
  absolute encoding) — the publishable contrast; the architecture predicts
  the world-frame curve keeps needing people. Main missing piece for the
  person-curve writeup; pure compute, no new data.

## 3. Deployment-side (out of scope in this workspace — migration items)

- **3a. Live human-in-the-loop pilot** is the only thing that resolves the
  co-adaptation question (converge vs fight); offline replay structurally
  cannot. Metrics: task success, human correction effort, refusal — not mm.
  Use the honest covariance for a soften/slow-when-off-support behavior.
- **3b. Post-verdict single-person three-standoff sweep** (parked
  2026-07-07) if a standoff-shaped residual survives the frames near
  contact.

## Explicitly NOT next

- More same-stature demonstrators (curve is flat there by k=3).
- Hierarchical/across-users KMP; dense-skeleton runtime input (one-level
  invariant stands). NOTE (§22): arm length as **≤1–2 measured scalars** for
  normalization is now the sanctioned runtime-scalar candidate (needs 1f
  markers), superseding 2c's origin-height; this is normalization, NOT the
  forbidden predict-the-person-then-act hierarchy.
- Quaternion orientation-KMP (axis/rotvec path unexercised as blocker).
- Reading the stereotyped controlled side as reactivity evidence
  (orientation numbers measure output consistency; pos@contact is the
  earned reactivity read).

---

> **UPDATE (2026-07-30) — the commit-relative re-analysis ran (`kmp_development.md`
> §25–§26; `notes/COMMIT_RELATIVE_PLAN.md`) and re-weights this list again.**
>
> - **The frame was costing accuracy on the OUTPUT side.** `interaction_origin`
>   imported OA **head yaw** (7.7° between subjects, 21.7° across takes) through a
>   0.468 m lever to the CA fist, manufacturing 63–177 mm of output displacement
>   that is not physically there. Freezing yaw halves `fb0710b`'s off-support
>   distance (81.2 → 42.8 mm). **Action: express the KMP output commit-relative.**
>   Input follows once the output moves (§25.7: median pos@contact 38.9 → 32.8 mm).
> - **1f (body markers) is untouched and still top-tier.** `fb0710` — the genuine
>   reach-extent outlier — is FLAT across three input frames (55.5 / 56.0 / 51.1 mm).
>   Frame choice is not the lever for reach profile; the arm markers are.
> - **1g (un-clamp standoff) is DOWNGRADED, not deleted.** With a fist-derived
>   commit pose, standoff cancels in commit-relative coordinates by construction, so
>   it can stay fixed in demos and be aligned live (§26.2). Keep a small
>   two-extra-standoff **probe** rather than a full axis. **`d` must still be
>   stratified — {130, 160, 200} mm — it is the map's primary input dimension.**
> - **1a (positional task tolerance) is unchanged in priority** but now has a
>   measured companion: the correction is 155 mm (p10–p90 128–198), the direction
>   envelope is only 11° × 19°, and the pilot-gate noise floor is 35 mm (§25.2).
> - **New: the `[separation, closing speed]` input survives pricing** (within-subject
>   demo-blocked R² +0.76/+0.81, +0.106 over a phase-only baseline), so the
>   **sensing-realism velocity ablation** (downsample/latency/dropout to ~20–26 Hz
>   tracker statistics) moves up — it is now the last thing owed before committing
>   to that input.
> - **New: LOSO framing stance settled** (§26.4) — coverage diagnostic + deployment
>   condition; for off-support folds the gate is covariance honesty and smooth
>   degradation, not raw error magnitude.

---

## ⚑ CAPTURE — put a marker body on the prop (added 2026-08-25, §107)

**The contact face's pose is inherited from EE FK and has only ever been inferred through a
human fist on a ~90 mm lever.** The fist reorients 7.7–13.0° between calibration presses, which
converts to **12–17 mm** of apparent motion along the face normal. Consequence: **whether the
face is square to the EE frame is UNDETERMINED** (§107 withdraws §106.3's "square"), and no D3
contact number can imply better than ~12–17 mm — against an acceptance band only 20–51 mm wide.

**Fixes, cheapest first:** (1) press a *marked rigid object* at 3+ spread points on the face —
~10 s, no hardware change, settles it; (2) take the acceptance bounds with a **fixed fist
attitude** so the participant translates rather than reorients; (3) **mount a marker body on the
prop**, which makes the face pose measured rather than inferred and closes the question for good.

⚠ Scope: affects `on-face %`, the acceptance band, `never_arrives`, §79. **Does not** affect
§87's `place_mm`/`along_mm` (EE-vs-EE, any fixed fixture transform cancels, §82).
⛔ **Not fixable offline** — the reconstruction's own noise is the size of the effect.

## ⚑ CAPTURE — the acceptance band becomes the grounded pass/fail (added 2026-08-25, §106)

D3 recorded a **per-subject positional task tolerance** (`/contact_bounds`) — the project's
standing top blocker since D1. It is currently a **covariate only**: 4 of 8 subjects have a
complete admitted band and 3 of those had pass 2 recorded with a **slack arm**. Fix the slack-arm
defect and the fixed-fist-attitude protocol above, and this retires *"D2/D3 gates are margins
over baselines, not millimetre bars"* as the honest form.
