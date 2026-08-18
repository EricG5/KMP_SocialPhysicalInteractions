# Visualization plan — seeing the model respond to the OA (2026-08-15)

Workspace-local plan. Written after **all offline scoring is closed** (`kmp_development.md`
§45–§79, quote §72) and after **§79 demoted `pos@contact`** by showing that the 25.6 mm
headline charged temporal lag as spatial error. The decomposition that replaced it —
perpendicular alignment 15.5 mm vs along-axis shortfall 4.1 mm, with **49 % of takes
*aligned but short*** — is the direct motivation for this work: the numbers now say *what
kind* of miss the model makes, and nothing in the workspace lets anyone **look** at one.

> **What this is for, and the one thing it must not become.** These are **diagnostics**, not
> a new result channel. The corpus-fatigue budget on D2 is spent (`CLAUDE.md`, and §77's
> catalogue of thirteen recurrent failure modes). Anything a figure *suggests* is
> hypothesis-generating; it becomes a result only by pre-registering a threshold and running
> a scorer. **A figure is never quoted as evidence.**
>
> The positive case for building this is §78: **offline numbers are a proxy, the real-world
> interaction is the object.** Two of the KMP's three defensible advantages — command
> smoothness and calibrated uncertainty — are invisible to every accuracy metric and were
> found only because someone went looking. A plotting layer is the cheapest instrument for
> looking, and §76's value ordering (onset timing → spatial adaptation → smoothness +
> covariance) tells it what to draw.

---

## 1. What the metrics measure, and therefore what each figure has to show

Every figure below exists to make one scored quantity legible, or to show something a
scored quantity structurally cannot see. Nothing is drawn "because it looks nice".

| scored quantity | where it lives | what it cannot show | the visual that fixes that |
|---|---|---|---|
| approach RMSE, `frac_err` | `eval/d1_metrics.py::score` | **where** in the take the error is, and whether it is hold or approach | error-magnitude trace vs time, split at `ca_launch`, hold window shaded |
| `endpoint_mm` (`pos@contact`) — **conflated, §79** | same | along vs perpendicular; timing laundered as space | **contact-plane scatter**: perpendicular miss (radius) vs along-axis shortfall, with the demonstration's own p90 alignment bar drawn as a ring |
| `min g`, `never_arrives`, signed `Δt` | `eval/d1_arrival.py` | — | **the `g(t)` curve** with `g = 0` drawn: never-arrives is a curve that never crosses; `Δt` is the horizontal offset between the predicted and demonstrated crossings |
| launch timing, hold creep | `experiments/d2_deadband.py` | creep is 1–11 mm against a 100 mm output — invisible at trajectory scale | displacement-magnitude vs time on a **separate creep axis** (0–15 mm), gated and ungated arms overlaid |
| RMS jerk / command smoothness (§71) | `experiments/d2_deployment_readiness.py` | nothing in the accuracy tables sees it at all | commanded speed and jerk profiles, KMP vs k-NN vs demonstration, same axes |
| eq.26 covariance, distance-to-support (§51) | `experiments/d2_loso.py` | — | shaded uncertainty band along the predicted path; trajectory coloured by `d_sup` |
| accommodation split (§53) | `experiments/d2_accommodation.py` | who moved how far | fist path and EE path drawn to **the same scale**, with the δ displacement arrow |

**The scale asymmetry is the drawing problem, and it is structural.** The fist travels
594–657 mm; the EE travels 95–117 mm. On a shared autoscaled 3-D axis the EE correction is a
dot. Three consequences, all binding on every figure:

1. **Never autoscale a fist and an EE onto one axis without saying so.** Either draw them to
   a common declared scale (honest, and the right default for the paired figure), or draw the
   EE on its own inset with the magnification printed in the axis label.
2. **The commit frame is the drawing frame.** `frames/commitrel.py::commit_frame_d2` gives
   `+X` = horizontal robot→fist bearing (the closing axis), `+Y` = lateral, `+Z` = vertical
   (`up_base`). That is already the natural set of panels: **approach × lateral**, **approach ×
   vertical**, and **lateral × vertical** (the contact plane). Do not draw base-frame axes and
   label one "height" — base `+X` is up on this corpus, mocap `+Z` is up, and that confusion
   has produced a wrong number in this project more than once.
3. **The default view is the contact plane** (lateral × vertical), not a 3-D perspective.
   §79's finding is a statement about that plane, and a rotatable 3-D scatter hides exactly
   the axis it lives on.

---

## 2. Architecture — three layers, and the reason for the split

Fitting is expensive relative to plotting and must not happen once per figure. More
importantly, a figure that refits is a figure whose numbers can silently drift from the
frozen tables.

```
  experiments/d2_predictions.py   → notes/d2/predictions/<subject>.npz   [Stage 0 ✓]
        one LOSO pass, every arm, per-take trajectories dumped ONCE
                    │
  viz/…                           pure rendering: reads the artifact, fits nothing
        style.py ✓  data.py ✓  panels.py ✓  figures.py ✓  groups.py  playback.py
                    │
  experiments/d2_viz.py ✓         CLI driver → notes/d2/figures/*.png
```

> **AS BUILT (2026-08-15).** Stage 0 and Stage 1 are complete and both gates pass.
> `viz/data.py` is the module the sketch above called `trajectory.py` — it turned out
> to be a *reader plus geometry* module (axes, fixture correction, gap) rather than a
> trajectory-drawing one, and the drawing lives in `panels.py`. `figures.py` composes
> panels into pages. Names follow what the code does.
>
> One performance note, because it made the CLI unusable before it was found: `alignment_bar()` derives the demonstration's p90 from the **whole corpus**, and `classify()` calls it per take — an uncached version turns every linear sweep into a quadratic one. With `load_all()` and `alignment_bar()` memoised the full gate runs in **0.6 s** and any figure in under 2 s.

* **`viz/` is a new top-level package**, sibling of `eval/`, `frames/`, `kmp_core/`. It
  imports from them and **edits none of them** — the standing sibling rule that keeps every
  prior number reproducible.
* **The rendering layer never imports `kmp_core`.** If a plot needs a prediction that is not
  in the artifact, the fix is to re-export, not to fit inside a plotting function.
* **Everything reads `segment_idx`**, never `take_idx` — `D2_02` records take 58 three times
  and a `take_idx` join fans out 3:1. Figure titles and filenames carry
  `<subject>_seg<NN>_<cell>`.

### The arms to carry

Frozen from §75 — **score, and draw, the configuration you intend to deploy**:

| arm | why it is in |
|---|---|
| `demo` | the target; also the null for the alignment bar (§79) and the profile bar (§74) |
| `kmp gated` (`gate` @ 0.05–0.10 m/s) | **the deployment configuration**: creep 0.00 mm, launch −33 ms |
| `kmp ungated` | declared, because §69's withdrawn headline scored this one |
| `knn k=100` | the estimator that matches the KMP on accuracy — the arm that makes the smoothness figure worth drawing |
| `dist` | the non-learned competitor; **misaligned on 52.4 % of takes**, which the contact-plane figure should make obvious at a glance |
| `hold` | the floor; never arrives on 99.6 % of takes, so its `g(t)` curve is a flat line that never reaches zero — the single clearest picture of why RMSE cannot see arrival |

---

## 3. Stage 0 — the prediction artifact, and its acceptance gate

**`experiments/d2_predictions.py`** — one LOSO pass over the five folds, reusing
`d2_contact_alignment.py`'s structure verbatim (it already fits every arm in the right folds;
this script keeps the trajectories that one throws away).

Per take, stored on **both** grids already in use so no figure has to invent a third:

* the **contact-exclusive `::SUB` grid** — what `eval.d1_metrics` scores;
* the **contact-inclusive `sc_index` grid** — what `eval.d1_arrival` scores, contact frame
  forced in.

Contents per take: `segment_idx`, `subject`, `cell`, `d_realized_mm`, `delta_vec_mm`,
`speed_cue`, `standoff_level`, `hesitation`; `t`, `p_fist`, `p_ee_demo`, `p_ee_<arm>` (base
frame); the commit frame `p0`, `R_base`; `sep`, `closing_mps`; the eq.26 variance trace;
`d_sup`; and the per-take `onsets()` indices (`oa_onset`, `ca_launch`).

> **ACCEPTANCE GATE — the artifact must regenerate the frozen tables to the digit.**
> Re-score `notes/d2/predictions/` through `eval.d1_metrics` and `eval.d1_arrival` and check
> the aggregates against `notes/d2/loso.json` and `notes/d2/contact_alignment.json`. This is
> the D2-3 registration lesson in its general form: *a loader gate needs one check that
> exercises the transform end to end against an independently-computed quantity.* Counts,
> labels and plausible-looking curves are blind to a wrong frame — applied inverted, the
> registration left the fist and EE **1.47 m** apart and every other check still passed.
> **A figure drawn from an ungated artifact is a wrong figure that looks right.**

Size: ~290 takes × ~110 frames × 6 arms ≈ 5 MB. Runtime: one LOSO pass, minutes.

---

## 4. Stage 1 — the single paired take (the workhorse figure)

One take, one page, six panels. This is the figure that answers *"what did the model actually
do here"* and everything else is a variation on it.

```
 ┌──────────────────────┬──────────────────────┬──────────────────────┐
 │ A  approach × vert   │ B  contact plane     │ C  signed gap g(t)   │
 │    (commit frame)    │    (lat × vert)      │    g=0 line, Δt      │
 │    fist + all arms   │    at t*, demo p90   │    never-arrives     │
 │    common scale      │    ring = align bar  │    visible as no     │
 │                      │                      │    crossing          │
 ├──────────────────────┼──────────────────────┼──────────────────────┤
 │ D  |EE displacement| │ E  creep axis        │ F  commanded speed   │
 │    vs t, hold shaded │    0–15 mm, hold only│    + jerk, all arms  │
 │    launch marks      │    gated vs ungated  │    (§71 smoothness)  │
 └──────────────────────┴──────────────────────┴──────────────────────┘
```

Annotations that are **mandatory**, because they are the scope conditions that travel with
every number in this project:

* frame stated in the panel title (**commit-relative, achieved FK**), and the ~9.4° model↔
  derivation bearing separation noted wherever a δ label appears;
* the **±25 ms cross-stream ceiling** printed next to any Δt or time cursor;
* the contact-surface dispersion (11.6–17.5 mm) drawn as the noise floor on panel B — an
  alignment "win" inside that band is not a win;
* hold-subsampling policy printed: the **displayed** trajectory is every frame, the **fitted**
  model saw the subsampled grid. Those are different objects and the figure says which is
  which;
* **nothing post-contact is drawn.** It is operator backdrive and DMP-owned.

**`viz/panels.py`** exposes each panel as a function taking `(ax, take, arms)` so the grouped
and animated figures reuse them rather than reimplementing.

---

## 5. Stage 2 — grouped figures (subregions)

Small multiples over the design matrix, one panel per level, **arms overlaid within a panel**.
The corpus's coverage instruments are the natural groupings:

| grouping | levels | the question it answers |
|---|---|---|
| **X-lat δ ladder** | 6 signed levels | does the correction track the displacement, and does alignment degrade at the extremes? *(the corpus's only coverage instrument)* |
| **N cell, `d_realized`** | 5 levels, speed held natural | the clean `d`-response — the map's primary input axis |
| **P cell, standoff** | 2 + nominal | standoff cancellation (§46's 3.8× reduction) made visible |
| **speed cue** | slow / natural / fast | where the timing content lives, and where §62's rate collapse would bite |
| **subject** | 5 folds | the LOSO view: is there an identity cliff, or smooth degradation? |
| **H cell** | 6 takes × 5 | the hold/go non-result (§63) — worth seeing precisely because it failed |

Two rules, both earned:

1. **Never overlay across strata without saying so.** δ is confounded with bearing **by
   design** (D2-7 #1) — a δ-grouped figure is showing both, and the caption says so.
2. **Print `n` in every panel.** D2_02 never recorded `up 100` / `left_up 99`, so the
   vertical/oblique ladder is not level-complete within that subject.

> **Two things the build caught that this section did not anticipate** (2026-08-15):
>
> * **Levels must be ordered NUMERICALLY, not by label.** Sorting the label strings put
>   `δy +0` first and scattered the signs — which destroys the single property a ladder
>   figure exists to show.
> * **The δ = 0 level is the Z CELL, not "every take with δ = 0".** 192 of 290 takes carry
>   δ = 0 (all of S, N, H, P *and* Z), so the unrestricted version put a 192-take grab-bag
>   of different conditions beside 10-take levels and called it the reference. Z is the
>   **designed** reference — δ = 0, distributed at session order 0/17/37/57 — and is the
>   only honest comparison level. This is the §77 shape exactly: a number (here a picture)
>   that looks like a result until its null is drawn from the right place.

---

## 6. Stage 3 — mean trajectories, and the alignment convention (a real decision)

**This is where a plotting layer manufactures a §77-class artifact if it is careless.** Take
durations run 1.0 s to 22.0 s (median 1.8 s). Averaging on raw time smears everything;
averaging on normalized time makes a 22 s take and a 1 s take contribute equally to a
"typical" profile that neither resembles.

**Recommendation — index the mean on separation, not on time.**

* Resample every take onto a common **|sep| grid** running from separation-at-commit to
  contact, and average there. Separation is the model's own input axis, it is monotone over
  the approach, and it is exactly what `dist` keys on — so the mean is expressed in the
  coordinate the comparison is about. Spread is drawn as an IQR band, never as ±sd.
* Carry **launch-aligned time** (`t − t_ca_launch` from `features_d2.onsets`) as a declared
  sensitivity arm, because timing claims cannot be read off a separation-indexed mean.
* **Never** normalize by each take's own duration. That is the temporal form of the leakage
  rule — *never index a timing baseline on the test episode's own duration* — which already
  produced an unbeatable-looking `sched` on D1.
* Means are computed **within a stratum** (subject × cell, or δ level), never pooled across
  the corpus, and the hold is excluded from the mean or shown separately: it is 33–63 % of
  frames and it would dominate a pooled average exactly as it dominates a pooled RMSE.

> **AS BUILT (2026-08-15) — one thing this section did not anticipate.** Separation indexing
> handles the hold **for free**: with the fist stationary ~620 mm out, the whole hold collapses
> into a narrow band at the far end of the grid instead of dominating by frame count. No
> separate exclusion is needed, and the grid is constructed over the range **every** take
> reaches, so `n` is constant across it.
>
> The **launch-aligned** arm does not have that property and needed a rule: a take that ends
> early stops contributing, so the far end of the grid is a median over a *shrinking and
> changing* subset — the same survivorship trap `never_arrives` carries. Grid points backed by
> fewer than **half** the takes are now dropped rather than drawn; unmasked, the collapse looks
> like a dramatic model failure and is entirely takes running out.
>
> **What the gate figure shows**, and it justifies the whole convention discussion: on the
> separation-indexed panel `dist` runs *above* the demonstration through the mid-approach; on
> the launch-aligned panel `dist` *launches earlier* than the demonstration — a timing
> statement that cannot be read off the separation panel at all. The duration-normalised panel
> crushes everything into the last quarter of the axis and the ordering is unreadable.

---

## 7. Stage 4 — the dynamic figure (single paired take, playing)

**`viz/playback.py`** — panels A–D from Stage 1 with a time cursor, driven by
`matplotlib.animation.FuncAnimation`, reusing the same panel functions.

* **Interactive is available**: `DISPLAY=:1`, and TkAgg/QtAgg both import. Controls:
  space = play/pause, ←/→ = step, slider = scrub, `a` = cycle arms on/off.
* **Export has no MP4 path**: `ffmpeg` is **not installed**; available writers are `pillow`
  (GIF) and `html`. Default export is GIF at 30 fps decimated from 240 Hz; HTML for a
  scrubbable version that survives being emailed. Installing ffmpeg is the only thing between
  here and MP4, and is optional.
* **What playback shows that a static figure cannot** — and this is the whole reason for
  Stage 4: *when* the arm launches relative to the fist's approach, and whether the motion
  looks like something a person could close the last few centimetres against. That is the
  track-A acceptance bar (*"good enough that the human's own loop closes the residual"*), and
  §78 says it outranks decimal places. It is also the cheapest available pre-check on the
  §71 jerk question before anything runs on hardware.
* Ghost trails (last ~200 ms) on both fist and EE, so velocity is visible without a second
  panel.

> **AS BUILT (2026-08-15).** Four panels: the commit-frame path, the **live** miss in the
> contact plane (the Stage-1 at-an-instant scatter becomes a converging trace — the panel that
> most repays animating), the gap curve and the displacement curve. The Stage-1 panel functions
> are reused as a **dimmed static backdrop** with animated artists on top: the whole take stays
> visible, so a frame is never mistaken for the trajectory. Playback runs on the
> contact-inclusive arrival grid; at `stride=2` on the 60 Hz grid, 30 fps is real time.
>
> **It immediately earned its place.** The gap curve *reopening* after its crossing on
> `D2_04 seg23` is visible in playback and easy to miss in a table — it led to measuring
> post-peak segment tails corpus-wide (91 % of takes end within 0.11 s of the demonstration's
> peak; **26 do not**, and one carries a 19.6 s tail). Parked as `notes/d2/OPEN_ITEMS.md` §20 —
> **an observation, not a correction**: nothing was re-scored on it and the inherited contact
> cut was not touched.

---

## 8. Trap checklist — assert these in code, not in a comment

Every one has already produced a wrong number in this project.

- [ ] **`segment_idx` is the key**, never `take_idx` (3:1 fan-out on D2_02).
- [ ] **δ is in millimetres**; every other position field is in metres.
- [ ] **Vertical comes from `up_base`** (base `+X` here), never assumed `+Z`.
- [ ] **Model frame ≠ derivation frame** (~9.4°). State which one a panel is in.
- [ ] **Quaternions are `xyzw`**; `rotvec_canonical` on any orientation trace.
- [ ] **Nothing post-contact is drawn.**
- [ ] **Displayed grid ≠ fitted grid** (hold subsampling is fit-time) — labelled.
- [ ] **Fist and EE scales declared**, never silently autoscaled together.
- [ ] **±25 ms ceiling** printed on any cross-stream timing annotation.
- [ ] **D2_05 flagged** in every grouped figure — it is on a different commit rule.
- [ ] **Assert non-empty after any body/subject filter** — `body` is `<U14` str, and a
      filter that matches nothing returns empty rather than raising, which reads downstream
      as *"the fist never moves"*.
- [ ] `matplotlib.use("Agg")` before `pyplot` in every non-interactive entry point, matching
      the existing scripts.

---

## 9. What this layer can and cannot establish

**Can:** show where an error lives in a take; separate *aligned but short* from *going to
miss*, which is §79's finding made visible; make never-arrives and hold creep legible;
expose smoothness and covariance, the two properties no accuracy metric sees; and give the
live trial a pre-flight look at what the arm is about to be asked to do.

**Cannot, and must not be written as establishing:** anything numerical. A figure has no
threshold, no null and no fold structure. If a figure suggests a real effect, the path is
§77's — pick the null from the window the statistic lives in, freeze the threshold into the
output JSON, then run a scorer. **The plotting layer produces no rows in any table.**

---

## 10. Sequencing and effort

| # | Deliverable | Est. | Gate before moving on | status |
|---|---|---|---|---|
| **0** | `experiments/d2_predictions.py` → `notes/d2/predictions/` | 2–3 h | **regenerates `loso.json` + `contact_alignment.json` aggregates to the digit** | **✓ PASSED** — exact on per-fold windowed + arrival, both baselines, and every §79 arm on both axes |
| **1** | `viz/style.py`, `viz/data.py`, `viz/panels.py`, `viz/figures.py`, single-pair figure | 3–4 h | a known take reads correctly against its own row in `contact_alignment.json` — pick a `spatial` take and a `temporal` take and confirm the picture matches the label | **✓ PASSED** — 0 disagreements over 290 takes × 6 arms × 2 axes; §79 classification recomputed per take matches the published percentages exactly |
| **2** | grouped / subregion figures (`viz/groups.py`), `experiments/d2_viz.py` CLI | 2–3 h | δ ladder panel shows the correction tracking δ; `n` printed per panel; **axis limits shared across panels** | **✓ PASSED** — six groupings × two views; the ladder response is visible and monotone, limits are shared and the figure is *sized to the shared aspect* so equal-aspect panels do not collapse |
| **3** | mean trajectories (`viz/means.py`), separation-indexed + launch-aligned arm | 2 h | the two conventions are drawn side by side once, and disagree in the way the convention predicts | **✓ PASSED** — three conventions side by side on the Z cell; they disagree exactly as predicted, and the rejected one is on the page as its own negative control |
| **4** | `viz/playback.py` interactive + GIF/HTML export | 3–4 h | plays a take end to end without refitting anything | **✓ PASSED** — 76-frame GIF and an embedded-frame HTML, both reaching the segment's final sample; interactive window on TkAgg with play/pause, step, scrub and per-arm toggles |

**Palette note (Stage 1).** The four categorical hues were **validated, not chosen** —
`node` here is v12 and cannot run the skill's ES-module validator, so the checks were
ported to Python and the port was first confirmed against the documented reference
figures (adjacent ΔE 9.1 / 19.6; first-three all-pairs 9.2 / 24.0) before being trusted.
Details in `viz/style.py`.

**Total ~2 days.** Stage 0 is the only stage with a correctness risk; stages 1–4 are drawing.

**Do first:** Stage 0 and Stage 1. Between them they answer the question that prompted this —
*what does an "aligned but short" take actually look like, and is it a bump a person would
close?* — and everything after is breadth.

---

## 9. Stage 5 — the 3-D scene (added 2026-08-17, on request)

**Why it was added.** Stages 1–3 are metric-shaped: every panel answers *"how does this
take score"*. None of them answers *"where did the two hands actually go"*, and that is
hard to reconstruct from three separate 2-D projections — a path that looks clean in
approach × vertical can be swinging laterally, and the panel that would show it is a
different panel. **One rotatable 3-D scene collapses that into a single view**, and being
able to drag it is what makes finding the plane the motion lives in cheap rather than a
guessing game about which projection to draw.

`viz/three_d.py`. Same rules as the rest of `viz`: reads the gated artifact, fits
nothing, scores nothing, produces no rows in any table.

**Both parties share one origin by construction.** The fist is `sep` and the EE is
`corr`, both already commit-relative, so the scene *is* the closing geometry rather than
two streams posed against each other.

### What the build discovered that the plan would not have

* **The fist and the demonstrated EE could not share `STYLE`.** `INK_2` beside `INK` is
  fine in the 2-D panels because they never share an axes; in one 3-D scene at 3-D line
  widths they are indistinguishable. The fist is redrawn as a **wide pale ribbon**
  (`FIST_3D`) — context, with black reserved for ground truth on the modelled channel.
  The legend had to be rebuilt to match, because `style.arm_legend` reads `STYLE` and
  would have drawn a key that disagrees with its own figure.
* **A monotone camera orbit on export is actively harmful.** An export cannot be dragged,
  so the camera has to move — but at 75° the orbit passes through angles where an axis
  points at the viewer and the whole scene collapses to a vertical sliver. Replaced with
  a **sinusoidal rock** (±18°, default), which buys parallax without ever leaving the
  readable region and does not depend on take duration.
* **`mplot3d` does no tick-label collision handling at all.** A padded thin axis piles
  its labels on top of one another. Capping to 4 ticks per axis is the only fix that does
  not distort the scale.
* **Direction of travel is genuinely ambiguous in a static 3-D projection** and getting it
  backwards inverts the entire reading, so the fist's start is marked and named rather
  than inferred from the axis directions.
* **Real-time playback needs the hold trimmed, not hidden.** Segments run 1.0–22.0 s
  (median 2.0 s) and most of that is the CA holding still by protocol. Playback starts
  0.75 s before OA onset by default; the trim and its cost are printed on the figure and
  `--full` keeps everything.

### Scale, handled by showing both

`figure_3d` draws the scene at true isotropic scale **and** an EE-only box at the same
camera angle with its magnification printed. Neither is "the" view — a single autoscaled
box makes the EE a smudge, and an EE-scaled box hides the approach. Axes are isotropic
everywhere; thin axes are **padded, never stretched**, because stretching one would turn a
few mm of lateral wobble into something that reads as the dominant motion.

### Gate

Same as Stage 4 — plays end to end, refits nothing — plus the update loop exercised over
every frame of five takes spanning four subjects and four cells, with arm toggling, clean.
Real-time arithmetic verified: 37 frames × 33.3 ms = 1.23 s wall for a 1.17 s window.

| # | Deliverable | Gate | status |
|---|---|---|---|
| **5** | `viz/three_d.py` — static scene + EE detail; rotatable real-time playback; GIF/HTML export | isotropic axes, real-time interval derived from the capture clock, update loop clean across subjects/cells | **✓ PASSED** |

### Amendment (2026-08-17) — the 3-D views open WINDOWS, files are opt-in

A saved 3-D PNG is **one fixed projection**, which is precisely the ambiguity this view
exists to remove — so `--take3d` opens a draggable window and `--save` is the opt-in
fallback. `--play3d` already behaved this way.

Two things this surfaced:

* **`viz.figures` calls `matplotlib.use("Agg")` at import time, and it is imported
  lazily from inside `three_d`** (`_classify`). Forcing TkAgg first and *then* touching
  `figures` silently reset the backend to Agg — the figure built, nothing raised, and no
  window appeared. `_pyplot` now imports `figures` **before** forcing the backend, so the
  ordering cannot be got wrong by accident.
* **The static figure has two 3-D axes and its title claims "same camera".** Dragging one
  would have desynced them and made the printed magnification factor wrong, so the
  cameras are **linked** — verified in both directions.
