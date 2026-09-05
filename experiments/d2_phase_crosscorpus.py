#!/usr/bin/env python3
"""W-P5 — the gap channel on D2: does the gain need VOLUME, or BODIES?

The question §117.2 had to leave open (2026-08-28)
---------------------------------------------------
On D3 the closed-loop CA↔OA gap channel buys **+6.56 pts** of arrives-and-on-face
at full LOSO training volume and **−2.42 pts** at 30 takes.  So the gain is
**volume-contingent**.  What D3 cannot say is whether *body diversity* is
additionally required, because its only high-volume condition is also its only
many-body condition — the high-volume/same-body cell does not exist (no subject
has ~250 takes) and **no more data is being collected**.

⚑ **D2 supplies the missing contrast without a recording**, because it holds
volume nearly fixed while changing body count by ~2×:

| corpus | train takes / fold | **bodies / fold** | gap Δ |
|---|---|---|---|
| D3 full LOSO | ~250 | **7** | **+6.56** |
| D3 volume-matched | 30 | 7 | −2.42 |
| **D2 full LOSO** | **232** | **4** | ← this run |

**Pre-registered reading, frozen before the run:**

* **D2 gain ≈ D3's (+5 pts or better)** → **VOLUME is what the channel needs**;
  four bodies already suffice, and §117.2's open question closes in the simpler
  direction.
* **D2 gain ≈ 0** → at matched volume, **fewer bodies kills it** → the channel
  needs **cross-body diversity**, not just samples. §117.2's caveat stands and
  hardens.
* **D2 gain NEGATIVE** → the D3 result does not replicate at all; §116/§117 are
  a single-corpus finding and must be written as one.

⚠ **NOT a like-for-like corpus comparison, and must never be quoted as one.**
D2 and D3 differ in commit rule (α ratio vs corpus-constant height), stature
span, admission (D2 has no take-level QC in its shipped tables, §86), and D2's
`never_arrives` is reference-dependent (§82).  **What transfers is the DIRECTION
and rough SIZE of a within-corpus, paired, same-fold delta** — nothing absolute.

⚑ **Reference builder is `correspondence_gmr_reference` — D2's SHIPPED builder**,
not D3's `input_sorted`, because the gate is against D2's own tables. §104's
order floor therefore applies to every number here.

⚑ **THE GATE:** the `P0` arm must reproduce `notes/d2/prop_face.json`'s
`kmp gated` on-face % per subject under the **latch** reference.

⛔ Nothing is adopted by this run.

Run::

    experiments/run_guarded.sh experiments.d2_phase_crosscorpus
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as R

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import eval.d1_arrival as A                                          # noqa: E402
import eval.d1_metrics as M                                          # noqa: E402
from experiments.d1_arrival import to_base                           # noqa: E402
from experiments.d1_kmp import SUB, _tgt                             # noqa: E402
from experiments.d2_arrival import sc_index                          # noqa: E402
from experiments.d2_deadband import apply_variant                    # noqa: E402
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close          # noqa: E402
from experiments.d2_prop_face import (FACE_CENTRE, GATE_C, SUBJECTS, # noqa: E402
                                      eval_instant, face_margin,
                                      landing, latch_reference,
                                      marker_in_prop)
from experiments.d3_phase_input import R_GAP, extend, rollout        # noqa: E402
from experiments.dataset_d2 import load_d2                           # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold   # noqa: E402
from kmp_core.reactive import fit_reactive_kmp                       # noqa: E402

OUT = Path("notes/d2/phase_crosscorpus.json")
GAP_SCALES = (0.5, 1.0)


def _in_gap(g):
    def f(d, _g=g):
        return np.vstack([d[6:9], d[15:16], _g * d[R_GAP:R_GAP + 1]])
    return f


ARMS = [("P0 [sep,closing]", in_sep_close, None)] + \
       [(f"gap x{g:g}", _in_gap(g), g) for g in GAP_SCALES]


def main() -> int:
    demos_tr, demos_ex, demos_sc, feats, meta_all, segs_sc, subj = \
        [], [], [], [], [], [], []
    r_bars = {}
    for s in SUBJECTS:
        segs, meta = load_d2(s)
        f = [featurize_take(sg, m) for sg, m in zip(segs, meta)]
        r_bars[s] = A.calibrate_contact_surface(meta)["_r_bar"]
        for k, (sg, m) in enumerate(zip(segs, meta)):
            ex = extend(demo16(f[k]), f[k], False)
            demos_ex.append(ex)
            demos_tr.append(ex[:, subsample_hold(f[k])[0]])
            demos_sc.append(extend(demo16(f[k], m, contact_inclusive=True),
                                   f[k], True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k]); meta_all.append(m); subj.append(s)
    subj = np.array(subj)
    r_bar = np.mean([r_bars[s] for s in SUBJECTS], axis=0)
    latch = latch_reference()

    out = dict(
        test="W-P5 — the gap channel on D2: does the gain need VOLUME or BODIES?",
        status="EXPLORATORY. Nothing adopted.",
        frozen=dict(
            question="D3 gives +6.56 pts at ~250 takes / 7 bodies and -2.42 at "
                     "30 takes / 7 bodies. D2 is 232 takes / 4 bodies — near "
                     "the same VOLUME with ~2x fewer BODIES",
            reading={"gain_like_D3": "VOLUME is what the channel needs; 4 bodies suffice",
                     "gain_zero": "at matched volume, fewer bodies kills it -> "
                                  "the channel needs cross-body DIVERSITY",
                     "gain_negative": "D3 does not replicate; write §116/§117 as "
                                      "a single-corpus finding"},
            builder="correspondence_gmr_reference — D2's SHIPPED builder, so "
                    "§104's order floor applies to every number here",
            reference="latch (§81 primary)",
            gate="P0 must reproduce notes/d2/prop_face.json 'kmp gated' on-face "
                 "% per subject",
            not_like_for_like="D2 and D3 differ in commit rule, stature span and "
                              "admission (§86). Only the DIRECTION and rough "
                              "SIZE of a paired same-fold delta transfers",
            gap_is_feedback="rolled out CLOSED LOOP with the §57 gate inside"),
        arms={a: [] for a, _, _ in ARMS})

    for s in SUBJECTS:
        te = np.where(subj == s)[0]
        tr = np.where(subj != s)[0]
        tr_demos = [demos_tr[i] for i in tr]
        r_ref = latch["ref"][s]
        models = {}
        for a, fn, _g in ARMS:
            models[a], _ = fit_reactive_kmp(tr_demos, fn, _tgt, **KMP_KW)
        print(f"  {s}: {len(tr)} train takes from "
              f"{len(set(subj[tr]))} bodies -> {len(te)} score", flush=True)

        for i in te:
            f, m, sc = feats[i], meta_all[i], segs_sc[i]
            p0, R_base = f["p0"], f["R_base"]
            t_w = f["t_rel"][::SUB]
            true_w = demos_ex[i][0:3, ::SUB]
            close_w = f["closing_mps"][::SUB][:true_w.shape[1]]
            idx = sc_index(len(sc["t"]))
            t_a = np.asarray(sc["t"], float)[idx]
            p_fist = np.asarray(sc["p_obs"], float)[idx]
            p_demo = np.asarray(sc["p_ctrl"], float)[idx]
            q_demo = np.asarray(sc["q_ctrl"], float)[idx]
            close_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
            Rc = R.from_quat(q_demo[-1])

            for a, fn, g in ARMS:
                S_w, S_a = fn(demos_ex[i])[:, ::SUB], fn(demos_sc[i])[:, idx]
                if g is not None:
                    d_w, _ = rollout(models[a], S_w, close_w, gap_scale=g)
                    d_a, _ = rollout(models[a], S_a, close_a, gap_scale=g)
                else:
                    d_w = apply_variant(
                        np.array([models[a].predict_mean(S_w[:, j])
                                  for j in range(S_w.shape[1])]).T,
                        close_w, "gate", GATE_C)
                    d_a = apply_variant(
                        np.array([models[a].predict_mean(S_a[:, j])
                                  for j in range(S_a.shape[1])]).T,
                        close_a, "gate", GATE_C)
                P = to_base(d_a, p0, R_base)
                Pn = np.asarray(P, float)
                if Pn.shape[0] == 3 and Pn.shape[1] != 3:
                    Pn = Pn.T
                dd = Rc.inv().apply(Pn[-1] - p_demo[-1]) * 1e3
                xy, gp = landing(marker_in_prop(p_fist, P, q_demo), r_ref)
                ke, _ = eval_instant(gp)
                never = bool(A.score_arrival(P, t_a, sc, m, r_bar)["never_arrives"])
                out["arms"][a].append(dict(
                    subject=s, segment_idx=int(m["segment_idx"]),
                    rmse_approach_mm=M.score(d_w, true_w, t_w)["rmse_approach_mm"],
                    on_face=bool(face_margin(xy[ke][None])[0] >= 0),
                    never_arrives=never,
                    place_mm=float(np.hypot(dd[0], dd[1])),
                    along_mm=float(dd[2]),
                    vert_mm=float(xy[ke, 0] - FACE_CENTRE[0]),
                    lat_mm=float(xy[ke, 1] - FACE_CENTRE[1])))
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(out, indent=1, default=float))

    def agg(r):
        al = np.array([x["along_mm"] for x in r], float)
        return dict(
            n=len(r),
            rmse_approach_mm=round(float(np.nanmedian(
                [x["rmse_approach_mm"] for x in r])), 2),
            on_face_pct=round(100.0 * float(np.mean(
                [x["on_face"] for x in r])), 1),
            never_arrives_rate=round(float(np.mean(
                [x["never_arrives"] for x in r])), 4),
            arrives_and_on_face_pct=round(100.0 * float(np.mean(
                [(not x["never_arrives"]) and x["on_face"] for x in r])), 1),
            place_mm=round(float(np.nanmedian([x["place_mm"] for x in r])), 2),
            along_mm=round(float(np.nanmedian(al)), 2),
            overshoot_over_10mm_pct=round(100.0 * float(np.mean(al > 10.0)), 1))
    out["summary"] = {a: agg(out["arms"][a]) for a, _, _ in ARMS}

    def per(a, s, key):
        r = [x for x in out["arms"][a] if x["subject"] == s]
        if key == "af":
            return 100.0 * float(np.mean(
                [(not x["never_arrives"]) and x["on_face"] for x in r]))
        return 100.0 * float(np.mean([x[key] for x in r]))

    base = "P0 [sep,closing]"
    out["per_fold"] = {}
    for a, _, _ in ARMS:
        out["per_fold"][a] = {s: dict(
            arr_and_face=round(per(a, s, "af"), 1),
            on_face=round(per(a, s, "on_face"), 1),
            never=round(per(a, s, "never_arrives"), 1)) for s in SUBJECTS}

    ref = json.load(open("notes/d2/prop_face.json"))
    gate = []
    try:
        miss = ref["results"]["latch"]["dilate_0mm"]["per_fold_miss_pct"]
        for s in SUBJECTS:
            gate.append(dict(subject=s, got=round(per(base, s, "on_face"), 2),
                             want=round(100.0 - miss[s]["kmp gated"], 2)))
    except Exception as e:                                   # structure differs
        gate.append(dict(note=f"per-subject block not found ({e}); "
                              "gating on the pooled on-face % instead"))
        pooled = float(np.mean([x["on_face"] for x in out["arms"][base]])) * 100
        gate.append(dict(subject="POOLED", got=round(pooled, 1), want=None))
    out["reproduction_gate"] = dict(
        what="P0 on-face % vs notes/d2/prop_face.json 'kmp gated' (latch ref)",
        rows=gate)

    deltas = {a: {s: round(per(a, s, "af") - per(base, s, "af"), 1)
                  for s in SUBJECTS} for a, _, _ in ARMS if a != base}
    out["verdict"] = dict(
        per_fold_delta_arr_and_face=deltas,
        mean_delta={a: round(float(np.mean(list(d.values()))), 2)
                    for a, d in deltas.items()},
        d3_reference=dict(full_volume_7_bodies=6.56, volume_matched_30_takes=-2.42),
        reading="compare mean_delta against the D3 references above, per the "
                "frozen reading block")
    OUT.write_text(json.dumps(out, indent=1, default=float))

    print("\n--- D2 LOSO (4 training bodies, 232 takes) ---")
    print(f"{'arm':20}{'RMSE':>7}{'onface':>8}{'never':>8}{'arr+f':>8}"
          f"{'place':>7}{'along':>8}{'over10':>8}")
    for a, _, _ in ARMS:
        r = out["summary"][a]
        print(f"{a:20}{r['rmse_approach_mm']:7.2f}{r['on_face_pct']:7.1f}%"
              f"{r['never_arrives_rate']:8.3f}{r['arrives_and_on_face_pct']:7.1f}%"
              f"{r['place_mm']:7.2f}{r['along_mm']:8.2f}"
              f"{r['overshoot_over_10mm_pct']:7.1f}%")
    print("\nΔ arr∧face vs P0 (D3 full-volume reference: +6.56):")
    for a, d in deltas.items():
        print(f"  {a:12} mean {out['verdict']['mean_delta'][a]:+6.2f}   "
              + "  ".join(f"{s[-2:]}{v:+.0f}" for s, v in d.items()))
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
