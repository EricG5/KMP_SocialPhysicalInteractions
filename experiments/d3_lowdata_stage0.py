#!/usr/bin/env python3
"""W-LOWDATA STAGE 0 — the gates, on a SINGLE fold, before any result cell.

⚑ CHEAPEST FALSIFICATION FIRST (work order §7).  ⛔ **If G4 or G6 fails, nothing
else in this order is worth running**: the fraction -> k conversion is the
mechanism the whole order rests on, and a low-volume comparison run at a fixed
absolute k would flatter the KMP for a reason that has nothing to do with the
KMP.

Gates run here
--------------
* **G1** full-volume reproduction — this fold's ``P0`` and ``knn k=100`` rows
  reproduce ``knn_k_sweep.json`` **per take, per metric, to 0.000e+00**.  That
  is the strongest available form: this module is a verbatim fork of that
  script's fold loop, so any drift is OUR drift.
* **G3** demonstration invariance — the unfitted demo rows are identical between
  the full-volume cell and a low-volume cell.  They cannot depend on training
  volume.
* **G4** ``k/pool`` arithmetic — realized ``k`` reproduces ``frac * pool`` to
  <= 1 frame, at BOTH volumes.
* **G6** ``k = 100`` identity — where ``k/pool = 0.0017`` realizes to exactly
  100, that arm and the absolute arm must agree to 0.000e+00.  ⚠ The fold pools
  span 53921-59143 frames, so 0.0017 realizes to 92-101 and the identity is
  **conditional**; where it does not hold the k GAP is reported, because that
  gap is the §1 bandwidth confound in its smallest form.
* **G7** reference builder pinned + realized training order recorded.
* **TIMING** one low-volume cell is timed, to price stage 3 as a measurement
  rather than a projection off §108.2.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments import d3_lowdata_cell as LD                       # noqa: E402

OUT = Path("notes/d3/lowdata_stage0.json")
SWEEP = Path("notes/d3/knn_k_sweep.json")
FOLD = "D3_P1_Session"          # frozen: the first fold, chosen before any run
LOWVOL_M = 4                    # takes/body for the timed low-volume cell
CHECKED = ("rmse_approach_mm", "frac_err", "endpoint_mm", "place_mm",
           "along_mm", "on_face", "never_arrives", "jerk60", "jerk240",
           "v_star", "v_peak")


def per_take(rows):
    return {(r["subject"], r["segment_idx"]): r for r in rows}


def compare(mine, ref, what, tol=0.0):
    """Per take, per metric.  ⛔ Never pooled — a pooled median over a different
    subject subset differs for reasons that have nothing to do with the code."""
    Mn, Rf = per_take(mine), per_take(ref)
    keys = sorted(set(Mn) & set(Rf))
    worst, where, n = 0.0, None, 0
    for k in keys:
        for fld in CHECKED:
            a_, b_ = Mn[k].get(fld), Rf[k].get(fld)
            if a_ is None or b_ is None:
                continue
            a_, b_ = float(a_), float(b_)
            if not (np.isfinite(a_) and np.isfinite(b_)):
                continue
            n += 1
            d = abs(a_ - b_)
            if d > worst:
                worst, where = d, f"{k[0]}:{k[1]}:{fld}"
    return dict(what=what, n_takes=len(keys), n_values=n,
                worst_abs_delta=worst, worst_at=where, tolerance=tol,
                passes=bool(keys) and worst <= tol)


def main() -> int:
    t0 = time.time()
    print(f"loading corpus ...", flush=True)
    C = LD.load_corpus()
    print(f"  corpus loaded in {time.time() - t0:.1f} s", flush=True)

    subj, TR = C["subj"], C["TR"]
    out = dict(
        test="W-LOWDATA stage 0 — gates on a single fold",
        status="GATES ONLY. Adopts nothing, reads no result cell.",
        frozen=dict(fold=FOLD, fracs=list(LD.FRACS), abs_ks=list(LD.ABS_KS),
                    lowvol_takes_per_body=LOWVOL_M, seed=LD.SEED,
                    builder="input_sorted_gmr_reference (§104)",
                    a1_note="TR is A-ELIGIBLE as shipped: hold-confirming "
                            "aborts stay in training (work order A1)"),
        gates={}, timing={})

    # ---------------------------------------------------- full-volume cell --
    tr_full = [i for i in np.where(subj != FOLD)[0] if i in TR]
    print(f"\n=== full-volume cell: {len(tr_full)} training takes ===",
          flush=True)
    t = time.time()
    rows_f, info_f = LD.run_fold(C, FOLD, tr_full)
    dt_full = time.time() - t
    out["timing"]["full_volume_fold_s"] = round(dt_full, 1)
    out["full_volume_info"] = {k: v for k, v in info_f.items()
                               if k != "train_order"}
    print(f"  {dt_full:.1f} s   pool {info_f['n_train_frames']} frames, "
          f"{info_f['n_test']} test takes", flush=True)
    print(f"  realized k: {info_f['k_realized']}", flush=True)

    # ------------------------------------------------------------- G4 ------
    def g4(info):
        bad = []
        for nm, frac in info["k_requested"].items():
            want = frac * info["n_train_frames"]
            got = info["k_realized"][nm]
            if abs(got - want) > 1.0 and got != 1:
                bad.append(dict(arm=nm, requested=want, realized=got))
        return bad

    g4_bad = g4(info_f)
    out["gates"]["G4_full"] = dict(
        what="realized k reproduces frac*pool to <= 1 frame (full volume)",
        pool=info_f["n_train_frames"],
        detail={nm: dict(requested=round(f * info_f["n_train_frames"], 2),
                         realized=info_f["k_realized"][nm])
                for nm, f in info_f["k_requested"].items()},
        violations=g4_bad, passes=not g4_bad)

    # ------------------------------------------------------------- G6 ------
    k_frac100 = info_f["k_realized"][LD.frac_name(0.0017)]
    k_abs100 = info_f["k_realized"][LD.abs_name(100)]
    if k_frac100 == k_abs100:
        g6 = compare(rows_f[LD.frac_name(0.0017)], rows_f[LD.abs_name(100)],
                     "k/pool=0.0017 vs k=100 absolute, per take per metric")
        g6["identity_held"] = True
    else:
        g6 = dict(what="k/pool=0.0017 vs k=100 absolute",
                  identity_held=False, k_fraction=k_frac100, k_absolute=k_abs100,
                  k_gap=k_abs100 - k_frac100,
                  note="CONDITIONAL: this fold's pool does not realize the "
                       "fraction at exactly 100, so the arms are genuinely "
                       "different k. The gap IS the §1 bandwidth confound in "
                       "its smallest form and is reported, not suppressed.",
                  passes=None)
    out["gates"]["G6"] = g6

    # ------------------------------------------------------------- G1 ------
    if SWEEP.exists():
        sw = json.loads(SWEEP.read_text())["arms"]
        g1 = {}
        for mine_nm, ref_nm in ((LD.P0, "P0 [sep,closing]"),
                                (LD.abs_name(100), "knn k=100"),
                                (LD.DEMO, "demonstration"),
                                (LD.GLOBAL, "knn k=N_train (global mean)")):
            if ref_nm not in sw:
                continue
            ref = [r for r in sw[ref_nm] if r["subject"] == FOLD]
            g1[mine_nm] = compare(rows_f[mine_nm], ref,
                                  f"{mine_nm} vs knn_k_sweep '{ref_nm}', "
                                  f"fold {FOLD}")
        out["gates"]["G1"] = dict(
            what="full-volume rows reproduce knn_k_sweep.json per take per "
                 "metric to 0.000e+00 (this module is a verbatim fork)",
            arms=g1, passes=all(v["passes"] for v in g1.values()))
    else:
        out["gates"]["G1"] = dict(passes=None, note=f"{SWEEP} absent")

    # ----------------------------------------------------- low-volume cell --
    rng = np.random.default_rng(LD.SEED)
    tr_low = []
    for s in C["subs"]:
        if s == FOLD:
            continue
        pool_s = [i for i in np.where(subj == s)[0] if i in TR]
        tr_low += list(rng.choice(pool_s, size=LOWVOL_M, replace=False))
    tr_low = sorted(int(i) for i in tr_low)
    print(f"\n=== low-volume cell: m={LOWVOL_M}/body, {len(tr_low)} takes ===",
          flush=True)
    t = time.time()
    rows_l, info_l = LD.run_fold(C, FOLD, tr_low)
    dt_low = time.time() - t
    out["timing"]["low_volume_fold_s"] = round(dt_low, 1)
    out["low_volume_info"] = {k: v for k, v in info_l.items()
                              if k != "train_order"}
    print(f"  {dt_low:.1f} s   pool {info_l['n_train_frames']} frames",
          flush=True)
    print(f"  realized k: {info_l['k_realized']}", flush=True)
    if info_l["k_collisions"]:
        print(f"  ⚑ fraction collisions (A3c, merge in the table): "
              f"{info_l['k_collisions']}", flush=True)

    g4l = g4(info_l)
    out["gates"]["G4_low"] = dict(
        what=f"realized k arithmetic at m={LOWVOL_M}/body",
        pool=info_l["n_train_frames"],
        detail={nm: dict(requested=round(f * info_l["n_train_frames"], 2),
                         realized=info_l["k_realized"][nm])
                for nm, f in info_l["k_requested"].items()},
        collisions=info_l["k_collisions"], violations=g4l, passes=not g4l)

    # ------------------------------------------------------------- G3 ------
    out["gates"]["G3"] = dict(
        **compare(rows_l[LD.DEMO], rows_f[LD.DEMO],
                  "demonstration rows, low volume vs full volume"),
        why="the demonstration is not fitted; it cannot depend on training "
            "volume")

    # ------------------------------------------------------------- G7 ------
    out["gates"]["G7"] = dict(
        what="reference builder pinned + realized training order recorded",
        builder=info_f["reference_builder"],
        full_volume_order_n=len(info_f["train_order"]),
        low_volume_order=info_l["train_order"], passes=True)

    # --------------------------------------------------- the read (no cells)-
    out["summary_full"] = {a: LD.agg(r) for a, r in rows_f.items()}
    out["summary_low"] = {a: LD.agg(r) for a, r in rows_l.items()}

    # --------------------------------------------------- stage-3 pricing ----
    # 6 m-values x 3 rules x 4 draws x 8 folds, scaled from the measured cell.
    out["timing"]["stage3_projection_h"] = round(
        6 * 3 * 4 * 8 * dt_low / 3600.0, 2)
    out["timing"]["note"] = (
        f"measured: full-volume fold {dt_full:.1f} s, m={LOWVOL_M} fold "
        f"{dt_low:.1f} s. Stage-3 projection is the LOW-volume rate x "
        f"(6 m x 3 rules x 4 draws x 8 folds) and is therefore a LOWER bound — "
        f"larger m costs more per fold.")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, default=float))

    print("\n" + "=" * 72)
    for g, v in out["gates"].items():
        if g == "G1" and v.get("arms"):
            print(f"{g:9s} {'PASS' if v['passes'] else 'FAIL'}")
            for a, r in v["arms"].items():
                print(f"          {a:26s} worst {r['worst_abs_delta']:.3e} "
                      f"({r['n_takes']} takes, {r['n_values']} values) "
                      f"{'PASS' if r['passes'] else 'FAIL @ ' + str(r['worst_at'])}")
        else:
            p = v.get("passes")
            print(f"{g:9s} {'PASS' if p else ('n/a' if p is None else 'FAIL')}"
                  f"   {v.get('what', '')[:70]}")
            if "worst_abs_delta" in v:
                print(f"          worst {v['worst_abs_delta']:.3e} at "
                      f"{v['worst_at']}")
    print("=" * 72)
    print(f"timing: full {dt_full:.1f} s | low {dt_low:.1f} s | "
          f"stage-3 lower bound {out['timing']['stage3_projection_h']:.2f} h")
    print(f"wrote {OUT}")
    print("⛔ COMMANDED, not executed (§78, §115.2).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
