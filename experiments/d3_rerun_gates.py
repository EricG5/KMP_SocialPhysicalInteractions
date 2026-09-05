"""Gates for the D3 full re-run.  A green batch is NOT a correct batch.

§127: twice on 2026-09-04 a reproduction gate failed to do its job, and the
reason was structural — every script gates against a SHIPPED artifact, which
under a data-definition change is the artifact you are migrating AWAY from.
Once it FALSELY PASSED: `d3_loso_recut.py` silently fitted the old admission
pool, and the shipped comparator shared the defect, so the gate blessed it.

So these gates check INVARIANTS that do not reference any shipped artifact.
Run after the batch; read the output; do not quote a number that fails.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

N = Path("notes/d3")
ok = True


def check(name: str, passed: bool, detail: str) -> None:
    global ok
    ok &= bool(passed)
    print(f"  [{'PASS' if passed else 'FAIL'}] {name}: {detail}")


def main() -> int:
    print("D3 re-run gates\n")

    # G1 -- the pool of record, and the gate that created it.
    qc = json.loads((N / "take_qc_recut.json").read_text())
    s = qc["summary"]
    retreat = [r for r in qc["per_take"]
               if not r["gates"].get("no_post_arrival_retreat", True)]
    check("G1 pool", s["n_admitted"] > 0,
          f"admitted {s['n_admitted']}/{s['n_takes']}, "
          f"rejected {s['pct_rejected']} %")
    check("G1b retreat gate fires", len(retreat) == 5,
          f"{len(retreat)} takes caught (expect the 5 cell-Z take_idx 44); "
          + ", ".join(f"{r['subject'][3:5]}/{r['take_idx']}" for r in retreat))

    # G2 -- fold sizes.  THE invariant that caught the stale-pool re-fit on
    # 2026-09-04: a fold trains on the ADMITTED TRAIN POOL minus the held-out
    # subject.  Checked against the pool ITSELF, never against a shipped
    # artifact -- that is the whole point.  n_train must equal
    # (train pool) - (that subject's admitted training takes), so the LARGEST
    # fold size must be < the pool, and the pool is recomputed here.
    import builtins
    _ro = builtins.open
    builtins.open = lambda f, *a, **k: _ro(
        "notes/d3/take_qc_recut.json"
        if str(f).endswith("notes/d3/take_qc.json") else f, *a, **k)
    try:
        import experiments.d3_contact_cut as C
        from experiments.d3_admission import sets
        from experiments.dataset_d3 import load_corpus, subjects
        meta = []
        for sub in subjects():
            sg, m = load_corpus(subs=[sub])
            meta += C.recut(sg, m)[1]
        pool = len(sets(meta)["train"])
    finally:
        builtins.open = _ro

    lo = json.loads((N / "loso_n8_recut.json").read_text())
    tr = sorted({f["n_train"] for a in lo["arms"].values()
                 for f in a.get("folds", {}).values() if "n_train" in f})
    check("G2 fold sizes match the LIVE pool", bool(tr) and max(tr) < pool
          and pool - max(tr) < pool,
          f"train pool {pool}; fold n_train {min(tr)}..{max(tr)}"
          if tr else "no per-fold n_train recorded — inspect by hand")
    check("G2b LOSO is on the CURRENT pool", bool(tr) and pool - max(tr) <= 60,
          f"largest fold {max(tr) if tr else '?'} vs pool {pool} — a gap of a "
          f"whole extra subject means the re-fit used a STALE pool")

    # G3 -- the degenerate cell.  Must be EXACTLY zero on `invariant`, and must
    # STILL SHOW ITS FLOOR on `shipped`.  Both-zero is the failure that looks
    # like success: it means the builder promotion leaked into d3_loso._fold
    # and the two-arm comparison has collapsed.
    dc = lo.get("degenerate_cell", {})
    inv, shp = dc.get("invariant", {}), dc.get("shipped", {})
    check("G3a invariant cell is zero",
          abs(inv.get("rmse_delta_mm", 9)) < 1e-3
          and abs(inv.get("on_face_delta_pts", 9)) < 1e-9,
          f"rmse {inv.get('rmse_delta_mm')} on-face {inv.get('on_face_delta_pts')}")
    check("G3b shipped cell RETAINS its floor",
          abs(shp.get("on_face_delta_pts", 0)) > 1e-9,
          f"on-face {shp.get('on_face_delta_pts')} "
          "(both arms zero => promotion leaked into _fold)")

    # G4 -- phase_volume must not be scoring against the retired constant.
    pv = json.loads((N / "phase_volume_recut.json").read_text())["summary"]
    src = str(pv.get("reference_full_volume_source", ""))
    check("G4 phase_volume reference is live", "phase_input" in src,
          f"{pv.get('reference_full_volume_delta_pts')} pts from {src or 'MISSING'}")

    # G5 -- no admitted non-abort take may retreat past the gate threshold.
    bad = [r for r in qc["per_take"]
           if r["admit"] and not r["is_abort"] and r.get("ee_retreat_mm", 0) >= 25]
    check("G5 no admitted take retreats", not bad,
          f"{len(bad)} offender(s)" if bad else "clean")

    print("\n" + ("ALL GATES PASS" if ok else "*** GATE FAILURE — do not quote ***"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
