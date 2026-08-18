"""Input ablation [pos] vs [pos, vel] on identical 5-subject LOSO folds.

The tempo cells (FB6/FB7 were captured with designed natural/slow/fast
blocks) exist to answer: does the observed hand's VELOCITY carry information
about the controlled response that its position does not? With the
contact-exclusive segment the approach is monotonic and distance-keyed, so
position-only is structurally sufficient — velocity is the empirical
question (CLAUDE.md track-C model plan #2).

Design (pre-registered before any number was computed):

- Same folds, same hyperparameters, same raw Variant-A target as
  ``loso_fistbump_5subj`` — the ONLY change is the input map.
- ``[pos]``: observed hand position (3, T) = ``variant_a_input``.
- ``[pos, vel]``: position + observed hand velocity scaled by TAU = 0.1 s
  (m/s → "meters of 100 ms lookahead", giving ~0.2 m velocity magnitudes
  against ~0.8 m position ranges; the kernel width then adapts via
  ``kh_from_inputs`` as everywhere else).
- **Stall-aware velocity** (the 07-08→07-10 bags carry 30–323 ms sender
  stalls whose post-gap catch-up samples make naive finite differences
  spike): central differences on the receive-clock timestamps
  (``meta["t_seg"]``), samples whose bracketing dt falls outside
  [2 ms, 8 ms] (nominal ~4.2 ms) flagged together with their neighbors and
  linearly interpolated from clean samples, then boxcar-5 smoothed. This
  approximates the clean-capture derivative; a deployment tracker would
  low-pass its own estimate similarly.
- Readouts: per-fold pos_rmse / pos@contact / orient@contact for both
  inputs; per-tempo-cell breakdown on the tempo-labeled test folds
  (fb0710, fb0710b); within-subject LOTO on the tempo-labeled subjects
  (velocity's best case: same person, tempo is the only varied condition).
- Pricing note (CLAUDE.md): even if [pos, vel] wins, tempo/velocity is the
  first channel to degrade on unseen users and a Vicon-240 Hz derivative
  overstates deployment sensing quality.

Run: python3 -m experiments.input_ablation_posvel
Outputs: console + notes/fistbump_loso/input_ablation_posvel.json
"""

from __future__ import annotations

import json

import numpy as np

from eval.loo import run_cross_session
from eval.score import score_prediction_fullrot
from frames.handrel import (variant_a_input, variant_a_target,
                            assemble_variant_a)
from kmp_core.reactive import (fit_reactive_kmp, predict_demo,
                               correspondence_gmr_reference)
from experiments.variant_ab_fistbump import N_STATES, N_REF, KH_SCALE, LAMDA
from experiments.dataset_fistbump import load_fistbump
from experiments.fistbump_qc import boxcar

OUT_JSON = ("/home/eric/Devel/kmp/notes/fistbump_loso/"
            "input_ablation_posvel.json")
TAU = 0.1                 # s — velocity scale in the input metric
DT_GOOD = (2e-3, 8e-3)    # receive-clock dt accepted as clean (~4.2 ms nom.)


def stall_aware_velocity(p: np.ndarray, t: np.ndarray) -> np.ndarray:
    """(3, T) velocity of ``p`` over timestamps ``t``, stall-repaired."""
    T = p.shape[1]
    if T < 3:
        return np.zeros_like(p)
    v = np.empty_like(p)
    v[:, 1:-1] = (p[:, 2:] - p[:, :-2]) / (t[2:] - t[:-2])
    v[:, 0], v[:, -1] = v[:, 1], v[:, -2]
    dt = np.diff(t)
    bad_dt = (dt < DT_GOOD[0]) | (dt > DT_GOOD[1])
    bad = np.zeros(T, dtype=bool)
    bad[:-1] |= bad_dt
    bad[1:] |= bad_dt                       # both samples bracketing a bad dt
    bad = np.convolve(bad, np.ones(3), mode="same") > 0   # + neighbors
    idx = np.arange(T)
    if not bad.all():
        for k in range(3):
            v[k] = np.interp(idx, idx[~bad], v[k][~bad])
    return np.vstack([boxcar(v[k], 5) for k in range(3)])


def augment(demos, meta):
    """(12, T) → (15, T): rows 12:15 = TAU-scaled observed-hand velocity.
    Rows 0:12 untouched, so every existing input/target/assemble fn and
    scorer keeps working on the augmented arrays."""
    out = []
    for d, m in zip(demos, meta):
        v = stall_aware_velocity(d[6:9], np.asarray(m["t_seg"], float))
        out.append(np.vstack([d, TAU * v]))
    return out


def posvel_input(demo15: np.ndarray) -> np.ndarray:
    d = np.asarray(demo15, dtype=float)
    return np.vstack([d[6:9], d[12:15]])


def make_fold_fn(inp, train15, test15):
    """Fit on the 15-row train set; predict each test demo from its 15-row
    version (looked up by ``idx``), assemble/score on the 12-row demo the
    harness passes (the scorer validates (12, T))."""
    kmp = fit_reactive_kmp(
        train15, inp, variant_a_target, n_states=N_STATES, n_ref=N_REF,
        kh_scale=KH_SCALE, lamda=LAMDA,
        ref_builder=correspondence_gmr_reference)[0]
    def predict_fn(train, test12, idx):
        return assemble_variant_a(predict_demo(kmp, test15[idx], inp), test12)
    return predict_fn


def _fmt(agg):
    return (f"pos_rmse {agg['pos_rmse_mm']:6.1f} mm  "
            f"pos@c {agg['pos_endpoint_err_mm_mean']:6.1f} mm  "
            f"orient@c {agg['orient_deg_grasp_mean']:5.1f}°")


def main():
    demos, meta = load_fistbump()
    demos15 = augment(demos, meta)
    by15, by12, by_m = {}, {}, {}
    for d15, d12, m in zip(demos15, demos, meta):
        by15.setdefault(m["subject"], []).append(d15)
        by12.setdefault(m["subject"], []).append(d12)
        by_m.setdefault(m["subject"], []).append(m)
    subjects = sorted(by15)
    inputs = {"[pos]": variant_a_input, "[pos,vel]": posvel_input}
    res = {"TAU_s": TAU, "dt_good_ms": [DT_GOOD[0] * 1e3, DT_GOOD[1] * 1e3],
           "loso": {}, "loto_tempo": {}}

    print("#### LOSO, raw Variant A, identical folds")
    for test in subjects:
        train15 = [d for s in subjects if s != test for d in by15[s]]
        row = {}
        for name, inp in inputs.items():
            fn = make_fold_fn(inp, train15, by15[test])
            agg = run_cross_session(train15, by12[test], fn,
                                    score_fn=score_prediction_fullrot,
                                    verbose=False)
            row[name] = {k: round(agg[k], 2) for k in
                         ("pos_rmse_mm", "pos_endpoint_err_mm_mean",
                          "orient_deg_grasp_mean")}
            print(f"  test={test:8s} {name:10s} {_fmt(agg)}")
            # per-tempo breakdown where the test fold is tempo-labeled
            tempos = [m["tempo"] for m in by_m[test]]
            if any(tempos):
                per = [score_prediction_fullrot(fn(train15, t, i), t)
                       for i, t in enumerate(by12[test])]
                cells = {}
                for c in sorted(set(tempos)):
                    sel = [p for p, tp in zip(per, tempos) if tp == c]
                    cells[c] = dict(
                        n=len(sel),
                        pos_rmse_mm=round(float(np.mean(
                            [p["pos_rmse_mm"] for p in sel])), 1),
                        pos_contact_mm=round(float(np.mean(
                            [p["pos_endpoint_err_mm"] for p in sel])), 1))
                    print(f"      [{c:7s}] n={cells[c]['n']}  pos_rmse "
                          f"{cells[c]['pos_rmse_mm']:6.1f} mm  pos@c "
                          f"{cells[c]['pos_contact_mm']:6.1f} mm")
                row[name]["per_tempo"] = cells
        d_rmse = (row["[pos,vel]"]["pos_rmse_mm"]
                  - row["[pos]"]["pos_rmse_mm"])
        print(f"    Δ(vel−pos) pos_rmse {d_rmse:+.1f} mm")
        row["delta_pos_rmse_mm"] = round(d_rmse, 2)
        res["loso"][f"test={test}"] = row

    print("\n#### within-subject LOTO on tempo-labeled subjects "
          "(velocity's best case)")
    for s in ("fb0710", "fb0710b"):
        own15, own12 = by15[s], by12[s]
        row = {}
        for name, inp in inputs.items():
            rs = []
            for i in range(len(own15)):
                tr15 = [d for j, d in enumerate(own15) if j != i]
                fn = make_fold_fn(inp, tr15, [own15[i]])
                agg = run_cross_session(tr15, [own12[i]], fn,
                                        score_fn=score_prediction_fullrot,
                                        verbose=False)
                rs.append((agg["pos_rmse_mm"],
                           agg["pos_endpoint_err_mm_mean"]))
            row[name] = dict(
                pos_rmse_mm=round(float(np.mean([r[0] for r in rs])), 2),
                pos_contact_mm=round(float(np.mean([r[1] for r in rs])), 2))
            print(f"  {s:8s} {name:10s} pos_rmse {row[name]['pos_rmse_mm']:6.1f} mm  "
                  f"pos@c {row[name]['pos_contact_mm']:6.1f} mm")
        row["delta_pos_rmse_mm"] = round(
            row["[pos,vel]"]["pos_rmse_mm"] - row["[pos]"]["pos_rmse_mm"], 2)
        print(f"    Δ(vel−pos) pos_rmse {row['delta_pos_rmse_mm']:+.1f} mm")
        res["loto_tempo"][s] = row

    with open(OUT_JSON, "w") as f:
        json.dump(res, f, indent=1)
    print(f"\n  -> {OUT_JSON}")


if __name__ == "__main__":
    main()
