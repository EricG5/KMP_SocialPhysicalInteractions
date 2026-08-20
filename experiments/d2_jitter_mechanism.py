"""W13c — IS ARRIVAL JITTER THE MECHANISM? A dose–response test of §96.5.

**The claim under test (§96.5).** Three mechanically unrelated interventions all
trade terminal velocity against contact placement, and the explanation offered was:
*averaging over demonstrations that arrive at slightly different moments flattens
the terminal gradient of the learned position field.* Quantitatively,
``E[v|s] = +0.153 m/s`` while ``grad E[p|s].s_dot = +0.009`` — the derivative of
the regression is not the regression of the derivative.

⚑ **That was an ASSERTION with circumstantial support**, not a measurement.
§93.2's "61 % of terminal-velocity variance is unexplained by the input" is
*consistent* with arrival jitter but does not isolate it: the same 61 % is equally
consistent with genuine terminal deceleration the map is correctly reproducing, or
with compression in the ``n_ref = 120`` GMR reference. **This module isolates it.**

The design — a DOSE–RESPONSE, not a single comparison
-------------------------------------------------------
If arrival jitter is the cause, then **reducing the jitter in the training set
should sharpen the terminal gradient, monotonically with how much is removed.**
A single low-jitter-vs-control comparison could be a fluke of one subset; a
monotone dose–response over four tightness levels cannot.

Per take, the **arrival-phase scalar** is the delivered correction magnitude at a
fixed separation::

    c_ref = || correction ||  at the first frame where |sep| < REF_SEP_MM

Two takes at the same input with different ``c_ref`` are at different points in
their own approach — that dispersion **is** the jitter the conditional mean
averages over.

* **``tight``** — keep the fraction ``f`` of each subject's takes **closest to that
  subject's own median** ``c_ref``.
* **``random``** — keep ``f`` of each subject's takes at random. **Volume-matched
  by construction**, which is what licenses the comparison (§37, §89.1).

⚑ **Stratified WITHIN subject, deliberately.** Selecting globally would let the
tight arm load onto one subject and confound the mechanism with the §89 cross-user
result. Within-subject stratification isolates *arrival* jitter and leaves body
composition identical in both arms.

**Free consistency check:** at ``f = 1.0`` both arms are the same training set and
**must agree exactly**. If they do not, the harness is wrong.

Pre-registered — including the outcome that withdraws §96.5
-------------------------------------------------------------
* **P1** ``tight`` raises ``v*`` above ``random`` at matched volume, and the gap
  **grows monotonically as ``f`` falls**. That is the mechanism.
* **P2** ⚑ **If it does not, §96.5's explanation is WRONG and must be withdrawn.**
  The tension would still be real — §94/§96 measured it — but its *cause* would be
  unidentified, and the paper must then say "we do not know why" rather than name
  a mechanism it has not isolated. **That is the uncomfortable outcome and it is
  named before the run.**
* **P3** ``tight`` should be **no better, and probably worse, on approach RMSE** —
  it trains on a less diverse set. A ``v*`` gain must therefore NOT be read as "a
  better model"; it is a targeted probe of one gradient.
* **P4** the ``random`` arm should be **flat in ``f``** apart from volume effects.
  If ``random`` also rises as ``f`` falls, the effect is training-set SIZE, not
  jitter, and P1 is confounded.

Run::

    OMP_NUM_THREADS=1 python3 -m experiments.d2_jitter_mechanism
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as R

from eval import d1_arrival as A
from eval import d1_metrics as M
from experiments.d1_arrival import to_base
from experiments.d1_kmp import SUB, _tgt
from experiments.d2_arrival import sc_index
from experiments.d2_deadband import apply_variant
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close
from experiments.d2_prop_face import GATE_C
from experiments.dataset_d2 import SUBJECTS, load_d2
from experiments.features_d2 import featurize_take, subsample_hold
from kmp_core.reactive import fit_reactive_kmp

OUT = Path("notes/d2/jitter_mechanism.json")
REF_SEP_MM = 150.0
FRACTIONS = [0.25, 0.50, 0.75, 1.00]
N_DRAW = 5          # random draws per (fraction, fold) — see the power note
SEED = 20260819
VSTAR_W = 0.100

FROZEN = dict(
    label="EXPLORATORY — W13c, pre-registered. Tests the MECHANISM claimed in "
          "§96.5; changes no recommendation either way.",
    claim_under_test="averaging over demonstrations that arrive at different "
                     "moments flattens the terminal gradient (§96.5)",
    why_not_already_shown="§93.2's 61 % unexplained variance is CONSISTENT with "
                          "jitter but equally consistent with genuine terminal "
                          "deceleration or with n_ref compression. Not isolated.",
    design="dose-response over 4 tightness levels, volume-matched random control, "
           "stratified WITHIN subject so body composition is identical",
    arrival_phase_scalar=f"||correction|| at the first frame where |sep| < "
                         f"{REF_SEP_MM} mm",
    predictions=[
        "P1 tight raises v* above random, and the gap GROWS as f falls.",
        "P2 ⚑ if not, §96.5's mechanism is WRONG and is withdrawn — the tension "
        "stays real but its cause becomes unidentified, and the paper must say "
        "'we do not know why'. Named before the run.",
        "P3 tight is no better, probably worse, on approach RMSE — less diverse "
        "training. A v* gain is NOT 'a better model'.",
        "P4 random is flat in f apart from volume. If random also rises, the "
        "effect is training-set SIZE and P1 is confounded."],
    consistency_check="at f = 1.0 both arms are the same training set and must "
                      "agree EXACTLY once demo order is canonicalised",
    power=("⚑ The FIRST run drew ONE random control per (fraction, fold) and the "
           "control arm's own draw-to-draw spread in v* (~0.023) came out as "
           "large as the effect (~0.007-0.038) — the test could not resolve its "
           "own question. This is §51/§89's lesson (a volume-matched control "
           "needs MULTIPLE draws) and it was made again here. The control is now "
           f"{5} draws per cell and the tight arm is read against their SPREAD."),
    order_dependence=("⚑ The first run's f=1.0 check failed by -1.7e-3, which is "
                      "not a bug in selection: at f=1.0 both arms hold the same "
                      "SET in a different ORDER, and correspondence_gmr_reference "
                      "picks reference inputs by np.linspace over the "
                      "CONCATENATED sample index — so the fit depends on demo "
                      "order. Indices are now sorted in both arms, which removes "
                      "order as a nuisance variable at every fraction."),
)


def main() -> int:
    feats, meta_all, segs_sc, subj, demos_ex, demos_sc, tr_ex, cref = (
        [], [], [], [], [], [], [], [])
    for s in SUBJECTS:
        segs, meta = load_d2(s, verbose=False)
        for sg, m in zip(segs, meta):
            f = featurize_take(sg, m)
            d16 = demo16(f)
            sep = np.linalg.norm(f["X"][:3], axis=0) * 1e3
            corr = np.linalg.norm(_tgt(d16), axis=0) * 1e3
            hit = np.flatnonzero(sep < REF_SEP_MM)
            cref.append(float(corr[hit[0]]) if hit.size else float("nan"))
            feats.append(f); meta_all.append(m); subj.append(s)
            demos_ex.append(d16)
            demos_sc.append(demo16(f, m, contact_inclusive=True))
            segs_sc.append(A.scoring_seg(sg, m))
            tr_ex.append(d16[:, subsample_hold(f)[0]])
    subj = np.array(subj); cref = np.array(cref)
    print(f"arrival-phase scalar c_ref: median {np.nanmedian(cref):.1f} mm, "
          f"sd {np.nanstd(cref):.1f} mm, n_nan {int(np.isnan(cref).sum())}")

    rng = np.random.default_rng(SEED)
    rows = {}

    def select(tr_idx, frac, mode):
        """Within-subject selection, volume-matched between modes."""
        keep = []
        for s_ in SUBJECTS:
            pool = [i for i in tr_idx if subj[i] == s_ and np.isfinite(cref[i])]
            if not pool:
                continue
            k = max(3, int(round(frac * len(pool))))
            if mode == "tight":
                med = np.median([cref[i] for i in pool])
                order = sorted(pool, key=lambda i: abs(cref[i] - med))
            else:
                order = list(rng.permutation(pool))
            keep += order[:k]
        return sorted(keep)   # canonical order — the fit is order-dependent

    def run_one(sel):
        """Fit on `sel` and score every held-out take of the current fold."""
        vs, rm = [], []
        kmp, _ = fit_reactive_kmp([tr_ex[i] for i in sel], in_sep_close,
                                  _tgt, **KMP_KW)
        for i in te_cur:
            f, m, sc = feats[i], meta_all[i], segs_sc[i]
            t_w = f["t_rel"][::SUB]
            cl_w = f["closing_mps"][::SUB]
            S_w = in_sep_close(demos_ex[i])[:, ::SUB]
            d_w = apply_variant(
                np.array([kmp.predict_mean(S_w[:, j])
                          for j in range(S_w.shape[1])]).T,
                cl_w, "gate", GATE_C)
            rm.append(M.score(d_w, demos_ex[i][0:3, ::SUB],
                              t_w)["rmse_approach_mm"])
            idx = sc_index(len(sc["t"]))
            t_a = np.asarray(sc["t"], float)[idx]
            cl_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
            S_a = in_sep_close(demos_sc[i])[:, idx]
            d_a = apply_variant(
                np.array([kmp.predict_mean(S_a[:, j])
                          for j in range(S_a.shape[1])]).T,
                cl_a, "gate", GATE_C)
            P = to_base(d_a, f["p0"], f["R_base"])
            if P.shape[0] == 3 and P.shape[1] != 3:
                P = P.T
            n = R.from_quat(
                np.asarray(sc["q_ctrl"], float)[idx][-1]).as_matrix()[:, 2]
            keep = np.concatenate([[True], np.diff(t_a) > 0])
            z = (P @ n)[keep]; tk = t_a[keep]
            msk = tk >= tk[-1] - VSTAR_W
            if msk.sum() < 3:
                msk = np.zeros_like(tk, bool); msk[-3:] = True
            X = np.vstack([tk[msk] - tk[-1], np.ones(int(msk.sum()))]).T
            vs.append(float(np.linalg.lstsq(X, z[msk], rcond=None)[0][0]))
        return vs, rm

    draws = {}
    for frac in FRACTIONS:
        nd = 1 if frac >= 1.0 else N_DRAW
        acc = {"tight": dict(v=[], r=[], d=[], n=[]),
               "random": [dict(v=[], r=[], d=[], n=[]) for _ in range(nd)]}
        for s in SUBJECTS:
            te_cur = np.where(subj == s)[0]
            tr = np.where(subj != s)[0]
            sel = select(tr, frac, "tight")
            v, r = run_one(sel)
            acc["tight"]["v"] += v; acc["tight"]["r"] += r
            acc["tight"]["d"].append(float(np.std([cref[i] for i in sel])))
            acc["tight"]["n"].append(len(sel))
            for k in range(nd):
                selr = select(tr, frac, "random")
                v, r = run_one(selr)
                acc["random"][k]["v"] += v; acc["random"][k]["r"] += r
                acc["random"][k]["d"].append(
                    float(np.std([cref[i] for i in selr])))
                acc["random"][k]["n"].append(len(selr))
        rows[f"tight f={frac:.2f}"] = dict(
            v_star=float(np.median(acc["tight"]["v"])),
            rmse_approach_mm=float(np.median(acc["tight"]["r"])),
            dose_cref_sd_mm=float(np.mean(acc["tight"]["d"])),
            n_train=int(np.mean(acc["tight"]["n"])),
            n_scored=len(acc["tight"]["v"]))
        rv = [float(np.median(a["v"])) for a in acc["random"]]
        rr = [float(np.median(a["r"])) for a in acc["random"]]
        rows[f"random f={frac:.2f}"] = dict(
            v_star=float(np.mean(rv)), v_star_draws=rv,
            v_star_sd=float(np.std(rv)),
            v_star_lo=float(np.min(rv)), v_star_hi=float(np.max(rv)),
            rmse_approach_mm=float(np.mean(rr)),
            dose_cref_sd_mm=float(np.mean(
                [np.mean(a["d"]) for a in acc["random"]])),
            n_train=int(np.mean(acc["random"][0]["n"])), n_draws=nd)
        print(f"  f={frac:.2f} done (tight + {nd} random)")

    print(f"\n{'arm':<16s} {'n_train':>8s} {'c_ref sd':>9s} {'v*':>8s} "
          f"{'draw spread':>22s} {'RMSE':>7s}")
    for frac in FRACTIONS:
        for mode in ("tight", "random"):
            k = f"{mode} f={frac:.2f}"; v = rows[k]
            sp = (f"[{v['v_star_lo']:+.4f},{v['v_star_hi']:+.4f}]"
                  if "v_star_lo" in v else "")
            print(f"{k:<16s} {v['n_train']:8d} {v['dose_cref_sd_mm']:9.1f} "
                  f"{v['v_star']:+8.4f} {sp:>22s} {v['rmse_approach_mm']:7.2f}")

    print("\nDOSE-RESPONSE — tight minus random, at matched volume")
    print(f"{'f':>6s} {'d c_ref sd':>11s} {'d v*':>9s} {'d RMSE':>8s}")
    deltas = {}
    for frac in FRACTIONS:
        t, r = rows[f"tight f={frac:.2f}"], rows[f"random f={frac:.2f}"]
        deltas[f"{frac:.2f}"] = dict(
            d_dose=t["dose_cref_sd_mm"] - r["dose_cref_sd_mm"],
            d_v_star=t["v_star"] - r["v_star"],
            d_rmse=t["rmse_approach_mm"] - r["rmse_approach_mm"])
        d = deltas[f"{frac:.2f}"]
        print(f"{frac:6.2f} {d['d_dose']:11.1f} {d['d_v_star']:+9.4f} "
              f"{d['d_rmse']:+8.2f}")

    ok10 = abs(deltas["1.00"]["d_v_star"]) < 1e-9
    print(f"\nconsistency at f=1.00 (must be exactly 0): "
          f"{deltas['1.00']['d_v_star']:+.2e} "
          f"({'PASS' if ok10 else 'FAIL — harness error'})")
    seq = [deltas[f"{f:.2f}"]["d_v_star"] for f in (0.25, 0.50, 0.75)]
    mono = seq[0] > seq[1] > seq[2]
    print(f"monotone dose-response (0.25 > 0.50 > 0.75): "
          f"{[round(x, 4) for x in seq]} -> {'YES' if mono else 'NO'}")
    # is the tight arm outside the control DRAW SPREAD at each fraction?
    outside = {}
    for frac in (0.25, 0.50, 0.75):
        t = rows[f"tight f={frac:.2f}"]["v_star"]
        r = rows[f"random f={frac:.2f}"]
        outside[f"{frac:.2f}"] = bool(t > r["v_star_hi"])
        print(f"  f={frac:.2f}: tight {t:+.4f} vs control draws "
              f"[{r['v_star_lo']:+.4f},{r['v_star_hi']:+.4f}] -> "
              f"{'OUTSIDE' if outside[f'{frac:.2f}'] else 'inside'}")
    n_out = sum(outside.values())
    verdict = ("MECHANISM SUPPORTED" if (mono and seq[0] > 0)
               else f"MECHANISM NOT SUPPORTED as pre-registered (dose-response "
                    f"not monotone); tight exceeds the control draw range at "
                    f"{n_out}/3 fractions")
    print(f"⚑ {verdict}")

    OUT.write_text(json.dumps(dict(
        test="W13c — is arrival jitter the mechanism? dose-response",
        frozen_before_running=FROZEN, arms=rows, deltas=deltas,
        consistency_f1_ok=bool(ok10), monotone=bool(mono),
        tight_outside_control_range=outside,
        verdict=verdict), indent=1))
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
