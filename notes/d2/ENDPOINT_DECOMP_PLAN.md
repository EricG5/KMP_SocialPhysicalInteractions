# PLAN — two new metrics to replace `pos@contact`'s job

> ## ✅ IMPLEMENTED 2026-08-17 — `kmp_development.md` §87
> `experiments/d2_endpoint_decomp.py` → `notes/d2/endpoint_decomp.json`; M1/M2 added to
> `notes/d2/METRICS_INVENTORY.md` and to the metric matrix.
> **Two things did not go as planned and are recorded in §87 rather than patched here:**
> **(1) the frozen validation gate is VOID, not failed** — arrival `Δt` is frame-quantised
> (4 values, 97.7 % of takes, identical for `hold`), so it carries no model signal; a
> **post-hoc path-match test** replaced it, with `hold` = 0.00 as a working positive control.
> **(2) the lag/short split** could not use "crosses the plane later" because the scoring
> segment *ends* at `t*`; the observable used is the predicted EE's velocity at `t*`.
> **This file is left as written, as the pre-registration.** Do not edit it to match the
> outcome — that is the whole point of freezing it.

*Written 2026-08-17, **before implementation**, so the definitions and thresholds are frozen
rather than chosen after seeing results (corpus-fatigue rule). Eric's proposal; this is the
worked version of it, with the traps named.*

## The problem, stated precisely

`endpoint_mm` (`pos@contact`) is the **full 3-D distance** between predicted EE and
demonstrated EE at the demonstration's contact frame. §79 demoted it as *conflated*: an
output that is perfectly aligned but **lagging** is charged the same as one that is
**misaligned**, and those are different failures with different consequences. A lagging but
aligned robot still makes contact — later. A misaligned one misses.

**Eric's decomposition is the right one and the frame already exists.** The prop frame is
verified on all 290 takes (§80, 3.4–3.9° from ideal):

```
prop +x -> base +X   gravity UP        face half-extent +/-25 mm
prop +y -> base -Z   LATERAL           face half-extent +/-43 mm
prop +z -> base +Y   toward the user   = FACE NORMAL = the closing axis
```

So resolving `p_pred − p_demo` in the **demonstrated prop frame** splits the error into an
**in-plane** part (genuine placement) and a **normal** part (along the closing axis, which is
where a timing error shows up as distance).

## Evidence it is worth doing — probe already run

Median over 290 LOSO takes, prop frame, mm:

| arm | `endpoint_mm` | **planar** | \|normal\| | normal (signed) | normal ÷ total |
|---|---|---|---|---|---|
| kmp gated | 26.7 | **16.6** | 16.5 | **−14.7** | 0.67 |
| knn k=100 | 25.2 | **16.3** | 12.9 | **−11.5** | 0.62 |
| `dist` | 37.6 | **24.4** | 24.8 | **−24.8** | 0.69 |

Three things fall straight out, and they are the reason to build this:

1. **62–69 % of `pos@contact` lives on the closing axis** — i.e. the majority of the headline
   spatial metric is *not* placement. The conflation §79 named is not marginal; it is most of
   the number.
2. **The signed normal is consistently negative** — every arm sits *behind* the demonstrated
   contact point. That is the EE-vs-EE echo of §79's "aligned but short" (49 % of takes).
3. ⚑ **The KMP's `pos@contact` deficit against the k-NN is entirely on the normal axis.**
   Placement is a tie (16.6 vs 16.3 mm); the gap is 16.5 vs 12.9 mm along the closing
   direction. **So the KMP is as well-placed as the k-NN and slightly more laggy** — which is
   a different, more actionable statement than "the k-NN is more accurate", and it is
   invisible in the conflated metric.

## The two metrics

### M1 — `place_mm`: planar placement error *(inherits `pos@contact`'s intent)*

```
d      = R_demo(t*)^T · (p_pred(t*) − p_demo(t*))        # prop frame, mm
place_mm      = hypot(d_x, d_y)
place_vert_mm = d_x        # signed, the +/-25 mm axis
place_lat_mm  = d_y        # signed, the +/-43 mm axis
```

* Reported **as a signed pair as well as a magnitude**, because the face tolerance is
  asymmetric — 25 mm of vertical error is a miss and 25 mm of lateral error is comfortably
  inside. A scalar magnitude hides that, and §80 already showed **every** real miss is
  vertical.
* `t*` is the **demonstration's** contact frame — the same instant `endpoint_mm` uses — so
  M1 is a strict decomposition of the existing metric, not a new event definition.

### M2 — `along_mm` / `along_ms`: closing-axis displacement, and its time reading

```
along_mm = d_z                                    # signed; negative = behind = late
along_ms = along_mm / v_close_demo(t*)            # ms, using the DEMONSTRATED closing speed
```

* **The demonstrated closing speed is the yardstick, not the prediction's own.** Using each
  arm's own speed would let a slow arm launder a large displacement into a small time, which
  is the self-referential defect that retired `sync_ms`.
* `v_close_demo` is the demonstrated EE speed along prop +z over a short window at `t*`
  (**not** a single `np.gradient` sample — §74 lost a whole result to a one-frame gradient
  artifact, and the contact timestamp is duplicated in the scoring segment, which is what
  returned `NaN` in the probe).

## ⚠ The trap: the normal axis is NOT purely temporal

**A displacement along the closing axis is only a delay if the trajectory eventually gets
there.** If the predicted EE never crosses the demonstrated contact plane, the deficit is
*irrecoverable* — waiting does not fix it. Charging that as "temporal" would be the same
laundering in the opposite direction.

So M2 is **split on an observable**, not asserted:

| sub-metric | condition | meaning |
|---|---|---|
| `lag_mm` / `lag_ms` | the predicted trajectory **does** cross the plane later in the segment | genuine delay — recoverable, the human closes it |
| `short_mm` | it **never** crosses | genuine shortfall — not a timing error at all |

`short_pct` is reported alongside, and is the EE-vs-EE companion to `never_arrives`.

## The validation that makes "normal = temporal" earned rather than asserted

**Freeze this before running.** `along_ms` is an *inferred* time from a distance. There is an
**independently measured** arrival time — the signed `Δt` from `experiments/d2_arrival.py`,
computed against the observed fist rather than from EE geometry. The two are different
constructions of the same claim.

> **Gate: Spearman ρ(`along_ms`, arrival `Δt`) ≥ 0.5, per arm, on takes where both are
> defined.** If it fails, the temporal interpretation of the normal axis is **withdrawn** and
> M2 is reported as a signed displacement only, with no time reading.

Two scope conditions travel with any `along_ms` number regardless of the gate:

* the **~25 ms cross-stream ceiling** (D2-5) — never claim tighter;
* arrival `Δt` is a **fist-vs-EE** quantity and therefore **reference-dependent** (§82),
  while `along_ms` is **EE-vs-EE** and reference-**free**. They are being correlated, not
  equated, and the correlation is the point.

## What reference is needed — and where applying one would be an error

⚑ **M1 and M2 need NO contact-offset reference.** Both are differences between *predicted EE
and demonstrated EE* — the same tracked point on the same rigid prop — so the fixture offset
appears in both terms and **cancels exactly** (§82). Applying one would be a second error on
top of the first, exactly as §82 says for `pos@contact` itself.

**The reference is needed only for the optional pass/fail overlay:** to say whether a given
`(place_vert, place_lat)` would have *missed the face*, the pair is placed on the 50 × 86 mm
rectangle using the latch reference (§81). That is a separate, clearly-labelled output —
`place_on_face_pct` — and it is the bridge to the existing `on-face %`.

## Implementation

| step | deliverable |
|---|---|
| 1 | `experiments/d2_endpoint_decomp.py` — sibling of `d2_contact_alignment.py`; reuses `d2_prop_face`'s frame machinery and `d1_kmp`'s comparators. **Does not modify `d2_arrival.py` or `d1_metrics.py`** — `endpoint_mm` stays exactly as shipped so every §55/§72 number remains reproducible |
| 2 | `notes/d2/endpoint_decomp.json` — per-take rows + LOSO aggregate, thresholds frozen from this file |
| 3 | Validation gate run **first** and recorded in the JSON whether it passes or fails |
| 4 | Add M1/M2 to `notes/d2/METRICS_INVENTORY.md` §1 and to `experiments/d2_metrics_table.py`'s selected set |
| 5 | `kmp_development.md` §87 |

**Est. 60–90 min.** No refit of anything — same LOSO harness, one extra projection per take.

## What this does and does not settle

**Does:** gives placement and timing as **separate numbers on the EE-vs-EE side**, where the
fixture offset cancels and no reference choice can move them; makes the KMP-vs-k-NN
comparison legible (tie on placement, gap on lag); and gives the positional-tolerance study a
directly-matching quantity — it measures tolerance to *planar* offset, which is M1, not to a
3-D distance.

**Does not:** replace `on-face %`. That remains the primary contact headline because it asks
the physical question — did the fist and the face meet — and it is robust to the reference.
M1/M2 are the **diagnostic decomposition** underneath it, and they answer *why* an arm misses,
not *whether* it does.

**Does not:** license retiring `pos@contact`. It stays in the tables for continuity with §55,
§72 and D1 comparability, carrying its DEMOTED status. **Adding a better metric is not the
same as being allowed to delete the one every prior number was quoted in.**

---

# RESUME HERE — everything needed to pick this up cold

*Nothing has been implemented. This file is the whole state; no code was written and no
artifact produced. Written 2026-08-17 at a session boundary.*

## Status

| step | state |
|---|---|
| definitions + thresholds frozen | ✅ **done — this file** |
| probe confirming it separates | ✅ **done — table above** (session scratch, not re-runnable; code preserved below) |
| `experiments/d2_endpoint_decomp.py` | ⬜ not started |
| `notes/d2/endpoint_decomp.json` | ⬜ not started |
| validation gate (ρ ≥ 0.5) | ⬜ not run |
| inventory / table / §87 | ⬜ not started |

**Do not re-decide the definitions.** They are frozen above precisely so a later session
cannot quietly re-choose them after seeing results. If a definition turns out to be wrong,
record *why* and supersede it explicitly — do not edit it in place.

## Two things to fix that the probe hit

1. **`v_close_demo` returned `NaN`.** The scoring segment has a **duplicated contact
   timestamp**, so a bare `np.gradient` divides by a zero `dt`. `experiments/d2_rate_ablation.py`
   (`degrade16`) already handles this — copy that handling. Use a **short window**, not a
   single sample (§74 lost a whole result to a one-frame gradient artifact).
2. **Take the demonstration's attitude at `t*` for the frame** (`q_ctrl[-1]`), which is what
   the probe did and what `d2_prop_face.py` verifies to 3.4–3.9° of ideal.

## Entry points

* frame + face machinery — `experiments/d2_prop_face.py` (`marker_in_prop`, `landing`,
  `face_margin`, `latch_reference`)
* the harness to copy — `experiments/d2_contact_alignment.py` (closest sibling)
* arrival `Δt` for the validation gate — `notes/d2/arrival.json` (demo ref) /
  `arrival_latch.json` (latch ref); **state which**, they are not interchangeable (§82)
* gated KMP config — `apply_variant(pred, closing, "gate", 0.10)`, i.e. `deadband.json`'s
  `gate:0.1`. **`knn_full.json`'s KMP is UNGATED** — do not mistake it for the deployment arm

## The probe that produced the table above

Throwaway, but it is the core of the deliverable and re-deriving it costs ~40 min of runtime.
Preserved verbatim; it ran to completion apart from the `NaN` noted above.

```python
import sys, numpy as np
sys.path.insert(0, '.')
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R
from experiments.d2_prop_face import SUBJECTS
from experiments.d1_arrival import to_base
from experiments.d1_kmp import _tgt, comparators
from experiments.d2_arrival import sc_index
from experiments.d2_deadband import apply_variant
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close
from experiments.dataset_d2 import load_d2
from experiments.features_d2 import featurize_take, subsample_hold
from kmp_core.reactive import fit_reactive_kmp
import eval.d1_arrival as A

demos_tr, demos_sc, feats, meta_all, segs_sc, subj = [], [], [], [], [], []
for s in SUBJECTS:
    segs, meta = load_d2(s)
    f = [featurize_take(sg, m) for sg, m in zip(segs, meta)]
    for k, (sg, m) in enumerate(zip(segs, meta)):
        demos_tr.append(demo16(f[k])[:, subsample_hold(f[k])[0]])
        demos_sc.append(demo16(f[k], m, contact_inclusive=True))
        segs_sc.append(A.scoring_seg(sg, m))
        feats.append(f[k]); meta_all.append(m); subj.append(s)
subj = np.array(subj)

res = {a: {"plan": [], "norm": [], "tot": []} for a in ["kmp", "knn", "dist"]}
for s in SUBJECTS:
    te = np.where(subj == s)[0]; tr = np.where(subj != s)[0]
    trd = [demos_tr[i] for i in tr]
    kmp, _ = fit_reactive_kmp(trd, in_sep_close, _tgt, **KMP_KW)
    X = np.hstack([in_sep_close(d) for d in trd]).T
    Y = np.hstack([_tgt(d) for d in trd]).T
    tree = cKDTree(X)
    for i in te:
        f, m, sc = feats[i], meta_all[i], segs_sc[i]
        idx = sc_index(len(sc["t"]))
        p_demo = np.asarray(sc["p_ctrl"], float)[idx]
        q_demo = np.asarray(sc["q_ctrl"], float)[idx]
        p0, Rb = f["p0"], f["R_base"]
        sa = in_sep_close(demos_sc[i])[:, idx]
        pred = np.array([kmp.predict_mean(sa[:, k]) for k in range(sa.shape[1])]).T
        ca = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
        gated = apply_variant(pred, ca, "gate", 0.10)              # DEPLOYMENT config
        nb = tree.query(sa.T, k=100)[1]
        knn = Y[nb].mean(axis=1).T
        cmp_a = comparators(trd, demos_sc[i], len(idx), idx=idx)
        arms = {"kmp": to_base(gated, p0, Rb), "knn": to_base(knn, p0, Rb),
                "dist": to_base(cmp_a["dist"], p0, Rb)}
        Rc = R.from_quat(q_demo[-1])
        for a, P in arms.items():
            P = np.asarray(P, float)
            if P.shape[0] == 3 and P.shape[1] != 3:
                P = P.T
            d = Rc.inv().apply(P[-1] - p_demo[-1]) * 1e3           # prop frame, mm
            res[a]["plan"].append(np.hypot(d[0], d[1]))
            res[a]["norm"].append(d[2])
            res[a]["tot"].append(np.linalg.norm(d))

for a, v in res.items():
    pl, nm, to = (np.array(v[k]) for k in ("plan", "norm", "tot"))
    print(f"{a:6s} endpoint {np.median(to):6.1f}  planar {np.median(pl):6.1f}  "
          f"|normal| {np.median(abs(nm)):6.1f}  signed {np.median(nm):+6.1f}  "
          f"norm/tot {np.median(abs(nm)/np.maximum(to,1e-9)):.2f}")
```

## The one-line summary if you only read this section

**62–69 % of `pos@contact` is on the closing axis, not placement — and the KMP's whole
deficit against the k-NN is there (16.5 vs 12.9 mm) while placement is a tie (16.6 vs 16.3).**
Build M1/M2 to say that out loud, and run the ρ ≥ 0.5 gate before calling the normal axis
"temporal".
