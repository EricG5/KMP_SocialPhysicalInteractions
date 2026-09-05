# D3 capture asks — before P4 records

**From the P1–P3 midway check (`D3_MIDWAY_READ.md`, 2026-08-23).** Every item below is
either free or nearly free, and every one of them is worth more today than a complete
analysis is worth in October. **Evidence pointers are given so nothing here has to be taken
on trust.**

⚑ **DECISION (Eric, 2026-08-23): collection CONTINUES to ≥ 8 subjects.** The midway check
found nothing that stops it, and the binding constraint on every result is **n, not the
corpus** — the two measurement floors that make fold-level comparisons unreadable both shrink
as bodies are added. Recorded as `kmp_development.md` **§101**.

⚑ **The headline ask is #1.** Two of the five pre-registered kill criteria fired, both trace
to one question, and the closing latch is the measurement that answers it.

⚠ **One thread has been DEMOTED since the first draft of this list: the commit-height /
preferred-height covariate** (§101.2). The commit rule no longer reads stature, the
measurement's re-don noise (18.5 and 46.7 mm) **exceeds** its between-subject signal (26 mm),
the dose was being read in the wrong frame, and the confound it guarded against cannot recur.
Ask #3 stays because it is free, but it is now **routine hygiene, not a flagship ask**, and
ask #7 is **withdrawn** in its original form.

---

## Zero cost — protocol, do these

### 1. ⚑ Keep the closing `k` latch, and treat it as a first-class measurement

**Already added from P4 — this is a request to protect it, not to build it.**

**Why.** Demonstrated contacts land **14.6 / 19.2 / 17.0 mm below** where that subject's own
deliberate square press puts the fist, same sign on all three subjects, and **every one of
the 23 misses is low** against a ±25 mm vertical half-extent. That single offset consumes
60–76 % of the vertical tolerance and accounts for the whole 11-point drop in on-face rate.

**Why it cannot be resolved on P1–P3.** Every latch in all three sessions lands *before the
first take*, so nothing brackets the take phase and a change in the arm's state between
calibration and takes is unmeasurable.

**What the closing latch decides, either way:**

- **closing ≈ opening** → the offset is **behavioural** (where on the fist contact happens —
  D2's §84 found this vector is a behavioural variable, not a fixture constant). The response
  is face geometry or commit placement, not a better reference.
- **closing ≠ opening** → the **reference** is the problem, P1–P3's on-face rates are
  understated, and the fix is the stiff-arm protocol in #2.

*Evidence: `D3_MIDWAY_READ.md` §2.3; `notes/d3/prop_face.json`.*

### 2. ⚑ Stiffen the arm during pass 2

**Why.** Pass 2 is the authoritative donning — every take runs under it — and it is the
corrupted one. P1's latch windows moved **13.9 / 14.3 mm** during the hold where P2/P3 moved
2.6–4.9, and P1's between-donning shift is **25.1 mm** against D2's 5.9–11.8. `CALIBRATION.md`
§6 already flags the slack arm; this quantifies it on the channel that reaches scoring, and
P1 is where it bit.

*Evidence: `D3_MIDWAY_READ.md` §2.2; `notes/d3/contact_offset.json`.*

### 3. Press `h` in step 1 of **both** passes — ⚠ *demoted, but still free*

**Why.** `step2_measurements` is empty in all three sessions, so gate R1 has no scoring set
and the preferred-bump-height covariate is **recovered rather than measured**.

⚠ **Demoted (§101.2).** This was drafted as a flagship ask on the strength of step 2 having
falsified α's functional form on D2. **That job is done and the fix has shipped** — D3's
commit height is a constant — and the covariate is now noise-dominated at the level it would
be used: **between-subject signal 26 mm against a re-don delta of 18.5 and 46.7 mm on the same
person.** So press `h` because it costs nothing and it is the only independent measurement of
the quantity; **do not** plan an analysis around it. ⚑ **If it is ever to become an axis
again, the fix is repeated measurement WITHIN a donning, not more subjects.**

*Evidence: `CALIBRATION.md` §3; `kmp_development.md` §101.2.*

### 4. Push `forty_five` away from `hip_front` — **that pair only**

**Why, and note this is narrower than the export's own advice.** The export says *"treat
`hand_start_cue` as ~2 levels, not 3"*. Read as separation ÷ within-level scatter — which is
what decides whether a factor is an instrument — **all three pairs separate pooled**:
`at_side`↔`hip_front` d′ **2.85**, `at_side`↔`forty_five` **2.29**, `forty_five`↔`hip_front`
**1.10**. So the factor is usable as three levels; only one contrast is weak, and it is the
weak one on every subject (d′ 0.78–1.86).

**The ask is therefore not "re-cue the levels" but "widen one gap"** — a smaller change, and
`hand_start_cue` is the instrument that partly fixes D2's *"start location is a tube"*
limitation, so it is worth protecting.

*Evidence: `D3_MIDWAY_READ.md` §3.3; `notes/d3/instrument_check.json`.*

### 5. Tap harder than 30 N at both ends of the session

**Why.** P1 and P2 each lost a tap group, so only P3 could measure the −40 ms/hour
within-session clock drift. Two sessions of three with no drift measurement is a gap in the
one channel that floors every timing claim.

*Evidence: `CALIBRATION.md` §7.*

### 6. One look at the contact detector on the P1 configuration

**Why.** P1's annotated `contact.sep_mm` disagrees with the streams by **2.12 mm median /
9.60 mm worst** against 0.50–0.89 mm on P2/P3 and 0.25–0.46 mm across all of D2. It is **not**
a one-frame timing offset: on the worst take the fist sits flat at 70.0 mm for 33 ms while
the export annotates 79.5 — a value the loaded separation held **221 ms earlier**. So the
detector's reported *value* and reported *time* can come apart.

**Bounded, but worth the look:** it does not touch the model (the training window is bounded
by `contact.t`, and the model reads the streams). It does reach every arrival-family metric.
Six takes in one session is not a broken detector, and it is cheap to check at the source.

*Evidence: `D3_MIDWAY_READ.md` F1; `notes/d3/contact_annotation.json`.*

---

### 0. ⚑⚑ **PUT A MARKER BODY ON THE PROP** — the highest-value item on this list

*Added 2026-08-25 from §107. Listed first because it is the only ask that closes a whole class
of question rather than tightening one number.*

**The problem.** D3's mocap carries `Hat_Observed`, `Observed_Hand`, `Observed_Torso`,
`Observed_UA` and `robot_top` — **nothing on the prop.** The contact face's pose is therefore
*inherited from EE forward kinematics* and has only ever been **inferred through a human fist on
a ~90 mm lever**. Measured in §107: the fist reorients **7.7–13.0°** between the calibration
presses, and that lever converts the rotation into **12–17 mm** of apparent marker motion along
the face normal.

**What it costs us right now.** Whether the physical face is square to the EE frame is
**undetermined** (§107.3 withdrew §106.3's "square"), so no D3 contact number can carry an
implied accuracy better than **~12–17 mm** — and the acceptance band being measured is only
20–51 mm wide (§107.4). ⚑ **The ambiguity is a third of the quantity.**

**Three fixes, cheapest first. Any one of them helps; the third closes it permanently.**

1. **Press a MARKED RIGID OBJECT at 3+ well-spread points on the face.** Not a fist — no lever,
   no compliance, none of §84's behavioural marker→contact variation. **~10 seconds, settles
   squareness outright**, and needs no hardware change.
2. **Take the acceptance bounds with a FIXED FIST ATTITUDE** — the participant *translates* to
   each extreme rather than reorienting. Removes the lever from the band at zero cost.
   ⚑ Pairs with ask #2 (stiffen the arm in pass 2), which the band also needs.
3. **Mount a marker body on the prop.** The face pose becomes **measured** rather than inherited,
   and squareness, the reference offset and the contact plane all stop being inferred. This is
   the one that makes the question go away.

⚠ **What is NOT affected, so the priority is honest:** §87's `place_mm` / `along_mm` are
EE-vs-EE in the demonstrated prop frame, so any *fixed* fixture transform cancels (§82). Affected
are `on-face %`, the acceptance band, `never_arrives` and §79's decomposition. That asymmetry is
a second reason the §87 family leads on D3 (§105.3).

⛔ **Do not attempt to correct this offline.** §107 tried: reconstructing the contact point from
the reference presses gives a correction whose own noise (4.7–23.8 mm on a ~90 mm vector) is the
**size of the effect**. It is a measurement problem, not an analysis problem.

---

## Recruitment

### 7. Recruit across stature — and **do not** try to target preferred bump height

⚑ **This ask has been downgraded after checking it, and the earlier stronger version
(§89's *"recruit a tall subject with a low preferred bump height"*) does not apply to D3.**
Three reasons, in order:

**(a) You cannot target it, and there is nothing to target toward.** Preferred bump height
is only measurable once the participant is in the room, and across the eight bodies now
measured it is **uncorrelated with stature**: r = **−0.007** on D2's five (Spearman exactly
0.00, over a 274 mm stature span), **−0.50** on D3's three, **−0.072** pooled. So *"tall with
a low preferred height"* is not a rare type to hunt for — it is just a person. **D3_P1 already
is one**: the tallest subject in the corpus at 1.675 m, with the second-lowest preferred
height.

**(b) The design change already removed the mechanism.** D2's confound existed because the
commit was `α · head_height`, so the commit height was a **function of stature by
construction** and the dose inherited it — measured, r(head height, commit-height residual) =
**+0.881**. D3's commit height is a **corpus constant**, so the dose is a pure function of
preferred height, which is independent of stature. **The confound is not just unlikely on D3,
it is structurally impossible.**

**(c) The odds were never bad anyway.** Given independence, the probability of landing at
|ρ| ≥ 0.9 by chance is **1.7 % at n = 5** and **0.4 % at n = 8** (200 k draws, using the
measured 31 mm residual sd of preferred height). D2's collinearity was a 1-in-60 draw — bad
luck, not a property of the population.

**What the ask reduces to, which is what you were already planning:** *recruit across
stature.* The reason is a different, D2-measured one — §89.3 found it is **unlikeness to the
corpus** that pushes queries off-support (|head height − corpus mean| → distance-to-support
ρ = **+0.90**, robust to jackknife; linear head height only +0.40 and fragile). That is about
**support coverage**, not about preference. D3's three bodies are **1.675 / 1.522 / 1.514 m**
— one tall and two nearly identical short — so **mid-stature bodies (1.55–1.65 m) and a second
tall one are what buy coverage**. No constraint beyond that.

*Evidence: `notes/d3/dose_frame.json`, `notes/d2/body_covariates.json`; check reproduced in
`D3_MIDWAY_READ.md` §5.*

---

## Documentation — corrections to the export's own notes

### 8. `DEFECTS.md` §4 — the drift claim points at the wrong subject on one channel

Re-measured with `linregress` on `realized_order_idx`, with P2/P3 as controls:

| claim | re-measured | verdict |
|---|---|---|
| P1 relative orientation at contact drifts **+12.4°** | **+10.4°, t = +3.81, p = 0.0005**, quartiles 151.8 → 162.6° | ✅ confirmed |
| P1 `contact_dz_mm` drifts **+14 mm** | **−2.5 mm, t = −0.14, p = 0.89** | ❌ not reproduced |
| P2 and P3 flat in every channel | **P3 `contact_dz_mm` +12.9 mm, t = +1.69, p = 0.099** | ❌ the dz trend is on **P3** |

**What still binds:** P1's orientation drift is real and reaches contact scoring, so P1's
`on-face %` is not a session constant and §4's handling stands. **What changes:** correct the
`contact_dz_mm` line, and give **P3** the same watch flag — weak (p = 0.10) at n = 44, so a
watch item rather than a defect, but it is unflagged today.

### 9. The defect list's lunge criterion is narrower than the failure

`DEFECTS.md` §1 flags the human launching before the arm settled (`hold_s < 0.5 s`, 3 takes on
P2). The **complementary** failure — the arm launching before the fist moved — is unflagged:
**ten takes run `ca_wait_ms` −29 to −1629 ms**, and the export's three flagged takes all pass
that gate. Two criteria, two disjoint sets. *A defect list is only as wide as the criterion
that built it.*

*Evidence: `D3_MIDWAY_READ.md` §2.1; `notes/d3/take_qc.json`.*

### 10. ⚑ The commit-height **dose** differences two different points on the same chain

`notes/d3/dose_frame.json`. `recover_step2.py` reads `Observed_Hand` **marker z**, while
`h_commit` is a prop **contact-face** height — verified here: **1.1277 m is exactly the EE
tracked point (`/t_ee`, the face's top edge) in floor coordinates, reproduced to 0.1 mm on all
three sessions.** The fist marker sits **46–53 mm above** the tracked point at contact
(D2: 48–54 mm; D2-1 documents 47–54 mm as a fixture constant), so the published dose
subtracts a marker height from a face height.

**Reconciled, the sign flips — in both corpora:**

| | published dose | **contact-referenced** |
|---|---|---|
| D3 P1 / P2 / P3 | −15.1 / −41.3 / −16.3 mm | **+31.2 / +11.4 / +31.9 mm** |
| D2 (five) | −30.0 … +49.8 mm | **+18.5 … +103.2 mm** |

⚑ **And the D3 news is good:** the mean excess falls from D2's **+61.3 mm to +24.8 mm** and
the spread from **84.7 mm to 20.5 mm**. The constant-height rule did what it was for. The
correction is to `CALIBRATION.md` §3's dose column and its *"commit sits below the subject"*
reading, not to the rule.

⛔ **It is not the explanation for the on-face deficit** — D2's excess is 2.5× larger and D2
scored 93.4 %. Checked and eliminated, so #1 remains the open question.

⚠ Magnitude carries ±~25 mm (the offset is marker-above-*tracked point*, and contact lands
within the 50 mm below it); both corpora use one convention, so the **comparison** is the
reliable part, not the absolute value.

### 11. Two numbers in the docs to correct

- **The fixture-offset spread that reaches the model is 14.0 mm, not 21 mm.** `CELLS.md` §4.5 /
  `CALIBRATION.md` §5 quote the **donning-1** range (86.1 − 65.0). Every take ran under donning
  2, whose range is 81.6 − 67.6 = **14.0 mm** — and the docs' own rule (*"the between-donning
  term never enters the corpus"*) is what says so. Real threat, a third smaller than stated.
- **`marker_notes` / `h_bump_measured` naming** — cosmetic, already renamed in the node; noted
  so it is not re-discovered. ⛔ `h_bump_measured` is the commanded constant wearing a
  measurement's name; read `derivation.L3.h_commit_m`.

---

## Not asked for, deliberately

- ⛔ **No change to the hold-subsampling ratio.** The whole ladder spans less than the
  training-order noise floor; picking a value from it would be picking noise. Keep D2's 10 Hz.
- ⛔ **No change to the model, the input spec, or the hyperparameters.** They are frozen from
  D2 so that a D3↔D2 difference is a corpus difference. A D2-trained model already transfers
  to D3 indistinguishably from D3's own fold.
- ⛔ **No re-derivation of the admission thresholds on D3's realized distribution.** They are
  physically anchored; re-deriving them destroys the only thing the port is for.
