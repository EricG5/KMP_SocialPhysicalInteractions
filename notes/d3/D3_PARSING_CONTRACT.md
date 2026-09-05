# D3 parsing contract — confirmed against the complete 8-subject export

**`data/D3_corpus_20260825/`, reviewed 2026-08-25. 352 takes, 8 subjects, loader gate PASS
on all eight.** This supersedes `D3_corpus_20260822/` (3 subjects).

⚑ **P1–P3 are BYTE-IDENTICAL between the two exports** — `takes.json`, `mocap.npz`,
`robot_ee.npz` and `contact_ref_windows.npz` all sha256-match. **Every P1–P3 result from the
midway check still reproduces**; the new export adds P4–P8 and much better documentation.

---

## The contract, confirmed

| item | rule | verified how |
|---|---|---|
| entry point | `experiments/dataset_d3.py` → `(segs, meta)`, D2-compatible, so `features_d2`, `eval/d1_arrival`, `eval/d1_metrics`, `d1_kmp.comparators` and `kmp_core` run **unmodified** | gate PASS ×8 |
| ⛔ **take window** | the export's window is **commit → NEXT COMMIT**, so it contains ≥ 2 s of post-contact retreat. **The loader cuts at `contact["t"]`, contact-exclusive** — D2-9 #11: never train on post-contact | code + gate |
| ⛔ **the hold is IN** the segment | trimming to approach-onset→contact is the most damaging available mistake — it puts the deployment query off-support and produces the lunge. Subsample at **fit** time, declared | D2-9 #2 |
| primary key | `(subject, segment_idx)`; `take_idx` is the manifest index; `realized_order_idx` for anything time-dependent; fold key is `subject` | gate |
| bodies | `Hat_Observed`, `Observed_Hand`, `Observed_Torso`, `Observed_UA`, `robot_top` — **`Observed_LA` retired**, so `dataset_d2.load_d2` raises on D3. `body` is `<U14` **str** | read |
| registration | **forward**, `p_base = R·p_mocap + t`, per take from `L2` | `L2.p_robot_mocap` lands on the base origin < 10 µm |
| ⚑ end-to-end | the loaded transform reproduces the export's own `contact.sep_mm` | **median 0.37–2.12 mm on all eight** |
| commit height | corpus constant **1.1277 m** on all 352 takes. ⛔ Read `derivation.L3.h_commit_m`, never `session.h_bump_measured` (P1–P3: the commanded constant wearing a measurement's name) | gate |
| realized fields | `d_realized` not `d_commanded`; `delta_*_mm` (millimetres) not `delta_dir` | gate: ‖vec‖ vs `delta_mag_mm` < 0.5 mm |
| model input | `[separation vector, closing speed]` in the commit frame. **No body measurement reaches the model** (C8 / D2-9 #7) | — |
| velocity | raw derivative on the **capture clock**; ⛔ no `stall_aware_velocity` (D1-legacy) | `dt` median 4.167 ms, **one** frame > 20 ms corpus-wide (P1) |
| timing ceiling | mocap runs **+26.6 ms late, uncorrected**; ~25 ms of any cross-stream offset is clock | export C11 |

---

## What changed, and what it changed in this workspace

### ⚑ 1. Cell A (aborts) must be screened from every contact statistic — this was a live bug

The export states it plainly: *"`contact` is computed for cell-A takes too, where no contact
happened… pooling the aborts in inflates the vertical-offset spread from ~10 mm to ~35 mm."*
`d3_prop_face` was scoring all 44 takes per subject. **Fixed 2026-08-25**, and it moves the
headline:

| | with aborts | **bump takes only** | D2 |
|---|---|---|---|
| demonstration on-face % | 87.5 | **90.0** | 93.4 |
| at 15 mm dilation | 96.9 | **100.0** | 100.0 |
| misses lateral | 9.1 % | **3.1 %** | ~0 % |

The loader gate's geometry checks (`dz`, fist/EE travel) are now scoped to bump takes as well,
matching the export's own health table; counts and keys stay over all takes, because those are
properties of the export rather than of the interaction.

### ⚑ 2. P4–P8 carry a CLOSING latch — the measurement the midway check was waiting for

Latch structure per session: 3 opening (donning 1) + 3 opening (donning 2), and from P4 a
**7th latch ~18–22 min in, after the take phase**. P7 has an extra re-latch as well.
`experiments/d3_closing_latch.py` → `notes/d3/closing_latch.json`.

### ⚑ 3. The fixture-offset gate was scoring my own filter

`corpus_index.fixture_offset_mm_donning2` is the mean of `|d_ee_frame_mm|` over **every**
pass-2 latch with **no stillness filter** — reproduced to **< 0.05 mm on all eight**, which
identifies the rule exactly. This scorer applies a declared 20 mm stillness bar, and on P4–P7
the two legitimately differ: **P4's rep6 has the fist moving 128 mm inside the window** and the
export averages it in. The gate now reproduces the exporter **by the exporter's rule** and
reports the filtered value as primary — scoring the filtered value against the unfiltered one
was measuring the filter, not the transform.

### 4. A hard-coded expectation went stale, exactly as predicted

`cap_takes` was frozen as *"3 on P3, 0 elsewhere"* for the 3-subject corpus. **P6 arrived with
2.** Now read per session from the export's own health block.

### 5. `final_z_long_hold` is new and is now joined into `meta`

`segment_idx` 43 is the end-of-session take: in **six of eight** sessions the arm sits at commit
for **22–66 s** against a ~1.7 s median. ⛔ Exclude it from hold-fraction pooling and
monotonicity scoring in those six; its contact is fine, so it stays a usable contact sample.
Verified: long-Z on P1/P3/P4/P5/P6/P7, not P2/P8 — matching the export.

### 6. The two-bearings trap is WIDER on D3 than on D2

The export's stated commit-frame convention (**+X = robot→torso**) is the *derivation* frame;
the **model** frame is +X = robot→**fist** (D2-4). Measured separation:

| | D2 | **D3** |
|---|---|---|
| mean | +9.2 … +10.1° | **≈ 10.2°** (per-subject 7.9–11.9°) |
| per-take sd | 0.4–1.3° | **6.7–10.8°**, range −42° to +15° |

Same magnitude, but on D3 it is **no longer a near-constant structural offset** — the
`hand_start_cue` factor deliberately moves where the fist starts, so the bearing swings take to
take. ⛔ D2-4's warning binds *harder* here: a consumer that assumes one frame throughout
mis-attributes the entire lateral ladder.
⚠ `frames/commitrel.commit_frame_d2` returns `R_base` with the model axes as **COLUMNS**
(`p' = R_baseᵀ(p − p0)`). Indexing a row gives the base axis in model coordinates — an 80°
error that looks like a result.

---

## What is NOT changed by the new export

- **The model path.** Input spec, commit-relative frame, gate, hyperparameters — all frozen
  from D2, all still correct, nothing re-tuned.
- **The contact cut.** Inherited from the export, verified, never re-derived.
- **F/T.** Exported, and **not used to detect contact anywhere** — the operator's grip is in the
  wrench. It is the comparison for when F/T becomes the *deployment* detector.
  ⚑ New in this export: an F/T impulse detector separates bumps from aborts **280/280 vs 0/28**,
  where the kinematic separation overlaps. Use F/T for contact/no-contact and for timing; the
  shipped kinematic value is fine for geometry.
- ⛔ **`commit_to_contact_s` is not a clean approach duration** — it runs to the kinematic
  minimum and so mixes approach with post-bump **dwell**, which is per-subject (340–390 ms on
  P2/P4/P5 against 44–117 ms on P1/P3/P6/P7).
