#!/usr/bin/env python3
"""D3 W-P1b — is the WITHIN-SUBJECT null a VOLUME artifact?

The hole this closes (Eric, 2026-08-28)
----------------------------------------
W-P1 found the gap channel worth **+6.6 / +8.4 pts** of arrives-and-on-face
under LOSO (7/8 bodies improve on never-arrives, sign p = 0.016) and **nothing**
within subject (+0.6 / +0.9 pts, 4 better / 3 worse, p = 1.000).  Read straight,
that is the pre-registered *transfer mechanism* verdict.

⚑ **But the two modes are not volume-matched.**  A within-subject fit sees ~23-34
takes; a LOSO fit sees ~250.  So the within-subject null has a second possible
cause that has nothing to do with transfer:

    "30 takes is not enough to LEARN the gap channel at all."

Both explanations predict the same table.  The control that separates them is
the one §89/§97 already established for this project: **hold the training
volume fixed and vary only what the reading depends on.**

    volume-matched LOSO:  train on ~30 takes drawn from OTHER bodies,
                          score on the held-out body.

* **gap still helps at matched volume** → the within-subject null is NOT a
  volume artifact.  The channel is learnable from 30 takes; it simply has
  nothing to fix when the model already knows the body.  ⇒ TRANSFER confirmed.
* **gap stops helping at matched volume** → the LOSO gain is a VOLUME effect,
  the within-subject null is uninformative, and W-P1's reading is withdrawn.

⚑ **MULTIPLE DRAWS, READ AGAINST THEIR SPREAD** (§97).  A single draw is a null
with an unknown variance — §97's first run returned the *opposite* verdict on
one control per cell.  ``N_DRAWS`` draws per fold, and the effect is judged
against the draw spread, never against a single control's mean.

Only two arms are carried (`P0`, `gap x0.5`), because the question is about the
DELTA and `x0.5` is the arm whose LOSO gain is distributed rather than
concentrated (jackknife +5.00..+7.50 against `x1`'s +3.93..+9.64).

⛔ Nothing is adopted here.  Builder is `invariant` (§104).

Run::

    experiments/run_guarded.sh experiments.d3_phase_volume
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
from experiments.d2_kmp import KMP_KW, demo16                        # noqa: E402
from experiments.d2_prop_face import (eval_instant, face_margin,     # noqa: E402
                                      landing, marker_in_prop)
from experiments.d3_admission import sets                            # noqa: E402
from experiments.d3_contact_offset import run as offset_run          # noqa: E402
from experiments.d3_loso import GATE_C                               # noqa: E402
from experiments.d3_phase_input import (R_GAP, extend, in_p0,        # noqa: E402
                                        rollout)
from experiments.d3_ref_construction import (                        # noqa: E402
    input_sorted_gmr_reference,
)
from experiments.dataset_d3 import load_d3, subjects                 # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold   # noqa: E402
from kmp_core.reactive import fit_reactive_kmp                       # noqa: E402
from experiments.d3_floors import floor as _floor, source as _fsrc  # noqa: E402

OUT = Path("notes/d3/phase_volume.json")
N_DRAWS = 4          # §97: multiple draws, read against their SPREAD
N_TAKES = 30         # matches the within-subject fit size (~23-34)
SEED = 20260828


def _in_gap(g):
    def f(d, _g=g):
        return np.vstack([d[6:9], d[15:16], _g * d[R_GAP:R_GAP + 1]])
    return f


ARMS = (("P0 [sep,closing]", in_p0, None), ("gap x0.5", _in_gap(0.5), 0.5))


def score(kmp, g, te, ctx):
    demos_ex, demos_sc, feats, meta, segs_sc, refs, r_bar = ctx
    fn = in_p0 if g is None else _in_gap(g)
    af, nv, rm = [], [], []
    for i in te:
        f, m, sc = feats[i], meta[i], segs_sc[i]
        t_w = f["t_rel"][::SUB]
        true_w = demos_ex[i][0:3, ::SUB]
        close_w = f["closing_mps"][::SUB][:true_w.shape[1]]
        idx = sc_index(len(sc["t"]))
        t_a = np.asarray(sc["t"], float)[idx]
        p_fist = np.asarray(sc["p_obs"], float)[idx]
        q_demo = np.asarray(sc["q_ctrl"], float)[idx]
        close_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
        S_w, S_a = fn(demos_ex[i])[:, ::SUB], fn(demos_sc[i])[:, idx]
        if g is not None:
            d_w, _ = rollout(kmp, S_w, close_w, gap_scale=g)
            d_a, _ = rollout(kmp, S_a, close_a, gap_scale=g)
        else:
            d_w = apply_variant(
                np.array([kmp.predict_mean(S_w[:, j])
                          for j in range(S_w.shape[1])]).T,
                close_w, "gate", GATE_C)
            d_a = apply_variant(
                np.array([kmp.predict_mean(S_a[:, j])
                          for j in range(S_a.shape[1])]).T,
                close_a, "gate", GATE_C)
        P = to_base(d_a, f["p0"], f["R_base"])
        Pn = np.asarray(P, float)
        if Pn.shape[0] == 3 and Pn.shape[1] != 3:
            Pn = Pn.T
        xy, gp = landing(marker_in_prop(p_fist, P, q_demo), refs[i])
        ke, _ = eval_instant(gp)
        on_face = bool(face_margin(xy[ke][None])[0] >= 0)
        never = bool(A.score_arrival(P, t_a, sc, m, r_bar)["never_arrives"])
        af.append((not never) and on_face); nv.append(never)
        rm.append(M.score(d_w, true_w, t_w)["rmse_approach_mm"])
    return dict(arrives_and_on_face_pct=round(100.0 * float(np.mean(af)), 2),
                never_arrives_rate=round(float(np.mean(nv)), 4),
                rmse_approach_mm=round(float(np.nanmedian(rm)), 2))



def _full_volume_delta(default: float = 6.56) -> tuple[float, str]:
    """The full-volume gap advantage this script's verdict is scored against.

    §127.12: this was HARDCODED at 6.56, measured under the SHIPPED contact cut.
    Under the frozen combined cut the full-volume advantage is ~+2 pts, so the
    shipped verdict's force -- "-2.42 is 3.68 SE from +6.56, therefore a REAL
    negative rather than an underpowered null" -- did not survive the re-cut,
    while the constant went on silently asserting it.  Read it from whichever
    phase_input artifact matches the cut in force, and RECORD WHICH was used.
    """
    import pathlib
    for cand in ("notes/d3/phase_input_recut.json", "notes/d3/phase_input.json"):
        f = pathlib.Path(cand)
        if not f.exists():
            continue
        try:
            sm = json.loads(f.read_text())["summary"]
            k = "arrives_and_on_face_pct"
            return (round(float(sm["P2 gap (closed loop)"][k]
                                - sm["P0 [sep,closing]"][k]), 2), cand)
        except Exception:
            continue
    return default, "HARDCODED FALLBACK (no phase_input artifact found)"



def main() -> int:
    subs = subjects()
    demos_tr, demos_ex, demos_sc, feats, meta, segs_sc, subj = \
        [], [], [], [], [], [], []
    r_bars = {}
    for s in subs:
        segs, m_ = load_d3(s)
        f = [featurize_take(sg, m) for sg, m in zip(segs, m_)]
        r_bars[s] = A.calibrate_contact_surface(m_)["_r_bar"]
        for k, (sg, m) in enumerate(zip(segs, m_)):
            ex = extend(demo16(f[k]), f[k], False)
            demos_ex.append(ex)
            demos_tr.append(ex[:, subsample_hold(f[k])[0]])
            demos_sc.append(extend(demo16(f[k], m, contact_inclusive=True),
                                   f[k], True))
            segs_sc.append(A.scoring_seg(sg, m))
            feats.append(f[k]); meta.append(m); subj.append(s)
    subj = np.array(subj)
    ref_mm = {s: np.asarray(v, float)
              for s, v in offset_run()["reference_mm"].items()}
    refs = [ref_mm[s] for s in subj]
    r_bar = np.mean([r_bars[s] for s in subs], axis=0)
    S = sets(meta)
    TR = set(S["train"])
    SC = {i for i in S["score"] if meta[i]["cell"] != "A"}
    KMP_KW.update({"ref_builder": input_sorted_gmr_reference})
    ctx = (demos_ex, demos_sc, feats, meta, segs_sc, refs, r_bar)

    out = dict(
        test="D3 W-P1b — volume-matched control for the within-subject null",
        status="EXPLORATORY. Nothing adopted.",
        frozen=dict(
            question="is the within-subject null caused by TRANSFER (nothing "
                     "left to fix when the body is known) or by VOLUME "
                     "(30 takes cannot learn the channel)?",
            n_takes=N_TAKES, n_draws=N_DRAWS, seed=SEED,
            draw_rule="§97 — multiple draws, effect read against their SPREAD; "
                      "a single draw is a null with unknown variance",
            arms=[a for a, _, _ in ARMS],
            arms_note="x1 omitted deliberately: the question is the DELTA and "
                      "x0.5's LOSO gain is distributed (jackknife +5.0..+7.5) "
                      "where x1's is concentrated on one body (+3.9..+9.6)",
            builder="input_sorted_gmr_reference (§104)"),
        folds={})

    for s in subs:
        pool = [i for i in range(len(meta)) if subj[i] != s and i in TR]
        te = [i for i in range(len(meta)) if subj[i] == s and i in SC]
        rows = {a: [] for a, _, _ in ARMS}
        for d in range(N_DRAWS):
            rng = np.random.default_rng(SEED + 1000 * d)
            pick = list(rng.choice(pool, size=N_TAKES, replace=False))
            trd = [demos_tr[i] for i in pick]
            for a, fn, g in ARMS:
                k, _ = fit_reactive_kmp(trd, fn, _tgt, with_var=True, **KMP_KW)
                rows[a].append(dict(draw=d, **score(k, g, te, ctx)))
        out["folds"][s] = rows
        d0 = [r["arrives_and_on_face_pct"] for r in rows["P0 [sep,closing]"]]
        d1 = [r["arrives_and_on_face_pct"] for r in rows["gap x0.5"]]
        print(f"  {s[3:5]}: P0 {np.mean(d0):5.1f} (sd {np.std(d0):4.1f})   "
              f"gap {np.mean(d1):5.1f} (sd {np.std(d1):4.1f})   "
              f"Δ {np.mean(d1)-np.mean(d0):+5.1f}", flush=True)
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(out, indent=1, default=float))

    dl = []
    for s in subs:
        r = out["folds"][s]
        dl.append(np.mean([x["arrives_and_on_face_pct"] for x in r["gap x0.5"]])
                  - np.mean([x["arrives_and_on_face_pct"]
                             for x in r["P0 [sep,closing]"]]))
    spread = float(np.mean([
        np.std([x["arrives_and_on_face_pct"] for x in out["folds"][s]["P0 [sep,closing]"]])
        for s in subs]))
    _fvd, _fvd_src = _full_volume_delta()
    out["summary"] = dict(
        mean_delta_pts=round(float(np.mean(dl)), 2),
        per_fold_delta={s: round(float(d), 2) for s, d in zip(subs, dl)},
        bodies_improved=int(sum(1 for x in dl if x > 0)),
        bodies_worse=int(sum(1 for x in dl if x < 0)),
        mean_within_fold_draw_sd_pts=round(spread, 2),
        reference_full_volume_delta_pts=_fvd,
        reference_full_volume_source=_fvd_src,
        # ⚑ READ LIVE (§128.6) — 0.62 was a MEASUREMENT frozen as a literal, in
        # the very script §127.12 repaired for the same defect one site over.
        reference_within_subject_delta_pts=_floor("arr_face_pts", "median_spread"),
        reference_within_subject_source=_fsrc("arr_face_pts"),
        reading="If mean_delta_pts is comfortably ABOVE the draw spread, the "
                "channel is learnable at 30 takes and the within-subject null "
                "is NOT a volume artifact -> TRANSFER confirmed. If it collapses "
                "toward the within-subject delta (0.62), the LOSO gain is a "
                "VOLUME effect and W-P1's reading is WITHDRAWN.")
    OUT.write_text(json.dumps(out, indent=1, default=float))
    print(f"\nmean Δ (volume-matched, {N_TAKES} takes) = "
          f"{out['summary']['mean_delta_pts']:+.2f} pts   "
          f"draw sd {spread:.2f}   improved {out['summary']['bodies_improved']}/8")
    print(f"  full-volume Δ  = {_fvd:+.2f} pts   [{_fvd_src}]")
    print(f"  within-subj Δ  = +0.62 pts")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
