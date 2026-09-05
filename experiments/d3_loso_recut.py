#!/usr/bin/env python3
"""D3 — the FULL-CORPUS LOSO table re-fitted on the frozen combined contact cut.

⛔ ``experiments/d3_loso_n8.py`` is NOT modified.  This sibling patches exactly
two module globals — ``load_d3`` and ``OUT`` — so the whole shipped pipeline
(featurizer, hold subsampling, KMP hyperparameters, §57 gate, k-NN, comparators,
on-face scoring, both reference-builder arms, the §97 controls, the degenerate
cell and the §86 2x2) runs **unchanged**, and the ONLY difference between the two
tables is where the take ends.

    python3 experiments/d3_loso_recut.py --gate   # unpatched -> must reproduce loso_n8.json
    python3 experiments/d3_loso_recut.py          # re-fit on the frozen cut

⚑ The comparator is ``notes/d3/loso_n8.json`` — the FULL-CORPUS table.
``notes/d3/loso.json`` is the **interim 3-subject** artifact and gating against it
fails by construction (38/54 values, worst 51.3): different corpus, not a
different cut.  That mistake was made once here and the gate is what caught it.

WHAT MOVES, AND WHY THE SIGNS DIFFER
====================================
Cutting earlier changes three things at once:

1. **Training** loses the post-contact dwell — the frames that teach the arm to
   retreat while the fist is close.  Expected to HELP.
2. **Scoring** moves ``t*`` earlier, to a moment when the demonstration is still
   closing at ~0.23 m/s instead of ~0.15.  A late arm now has LESS time.
   Expected to HURT arrival / ``never_arrives``.
3. **The bar moves** — the demonstration is re-scored at the new instant too.

⚑ §86 binds: **the demonstration is not fitted, so its row is pure bar
movement.**  A model row that improves by less than the demonstration's row has
got worse, not better.  Never read a model row alone.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import experiments.d3_loso_n8 as N8                               # noqa: E402
from experiments.d3_contact_cut import FROZEN, recut              # noqa: E402
from experiments.dataset_d3 import load_d3 as _load               # noqa: E402

# --- admission redirect -------------------------------------------------
# d3_admission.py:44 opens notes/d3/take_qc.json BY NAME.  Under a re-cut that
# file is stale -- the cut changes which takes pass the §86 gate (289 -> 293
# admitted for training).  d3_recut_rerun.py carries this shim; THIS harness
# predates it and silently fitted the OLD pool: fold sizes came out exactly 4
# low (P7 247 vs 251).  The reproduction gate cannot catch that, because the
# shipped artifact it gates against is on the old pool too -- so a stale-pool
# run is precisely what the gate would bless.
import builtins as _bi, pathlib as _pl
_real_open = _bi.open
_REDIRECT = {"notes/d3/take_qc.json": "notes/d3/take_qc_recut.json"}
def _shim(file, *a, **k):
    f = str(file)
    for src, dst in _REDIRECT.items():
        if f.endswith(src) and _pl.Path(dst).exists():
            print(f"[recut] admission redirected: {src} -> {dst}", flush=True)
            return _real_open(dst, *a, **k)
    return _real_open(file, *a, **k)
_bi.open = _shim
# ------------------------------------------------------------------------


SHIPPED = Path("notes/d3/loso_n8.json")
OUT = Path("notes/d3/loso_n8_recut.json")
GATE_OUT = Path("notes/d3/loso_n8_gate.json")
ARMS = ("kmp_gated", "knn_k100", "dist", "hold")


def _patched(subject, *a, **k):
    return recut(*_load(subject, *a, **k))


def _rows(doc):
    """{(arm, fold, metric): value} over BOTH reference-builder arms."""
    out = {}
    for nm, arm in doc.get("arms", {}).items():
        for s, f in arm.get("folds", {}).items():
            out[(nm, s, "demo", "on_face_pct")] = f["on_face_pct"]["demo"]
            out[(nm, s, "-", "cov_median")] = f["cov_median"]
            for a in ARMS:
                out[(nm, s, a, "on_face_pct")] = f["on_face_pct"][a]
                for k in ("rmse_approach_mm", "frac_err_approach"):
                    out[(nm, s, a, k)] = f["windowed"][a][k]
                out[(nm, s, a, "never_arrives_rate")] = \
                    f["arrival"][a]["never_arrives_rate"]
    return out


def main() -> int:
    gate = "--gate" in sys.argv[1:]
    N8.OUT = GATE_OUT if gate else OUT
    if not gate:
        N8.load_d3 = _patched
    t0 = time.time()
    N8.main()
    dt = time.time() - t0
    doc = json.loads(N8.OUT.read_text())

    if gate:
        a, b = _rows(json.loads(SHIPPED.read_text())), _rows(doc)
        keys = sorted(set(a) & set(b), key=str)
        worst = max((abs(float(a[k]) - float(b[k])) for k in keys), default=0.0)
        nbad = sum(abs(float(a[k]) - float(b[k])) > 1e-6 for k in keys)
        ok = nbad == 0 and len(keys) > 0
        print(f"\nREPRODUCTION GATE — unpatched vs shipped loso_n8.json")
        print(f"  {len(keys)} values compared, {nbad} disagree, "
              f"worst |delta| = {worst:.3e}")
        print(f"  ==> {'PASS' if ok else 'FAIL — harness is not neutral'} ({dt:.0f}s)")
        return 0 if ok else 1

    doc["cut"] = dict(instrument="experiments/d3_contact_cut.py", frozen=FROZEN)
    doc["status"] = ("RE-CUT — identical to notes/d3/loso_n8.json except that the "
                     "take ends at the frozen combined force+spatial contact "
                     "instant instead of the mocap closest approach")
    N8.OUT.write_text(json.dumps(doc, indent=1, default=str))

    ship = json.loads(SHIPPED.read_text())
    print(f"\n\nD3 FULL-CORPUS LOSO — shipped cut vs FROZEN COMBINED CUT  ({dt:.0f}s)")
    for nm in ("shipped", "invariant"):
        if nm not in doc.get("arms", {}):
            continue
        print(f"\n  reference builder: {nm}")
        print(f"  {'arm':12} {'metric':22} {'shipped':>9} {'re-cut':>9} {'delta':>9}")
        sp, rp = ship["arms"][nm]["pooled"], doc["arms"][nm]["pooled"]
        for a in ("demo",) + ARMS:
            for k in ("on_face_pct", "rmse_approach_mm", "frac_err_approach",
                      "never_arrives_rate"):
                if k not in sp.get(a, {}):
                    continue
                s_, r_ = sp[a][k], rp[a][k]
                print(f"  {a:12} {k:22} {s_:9.3f} {r_:9.3f} {r_ - s_:+9.3f}")
        print(f"  {'(kmp)':12} {'cov_median':22} {sp['_cov_median']:9.4f} "
              f"{rp['_cov_median']:9.4f} {rp['_cov_median'] - sp['_cov_median']:+9.4f}")
    print("\n  ⚑ The demonstration row is the control (§86): it is not fitted, so "
          "its movement\n    is pure bar movement. A model row must be read "
          "against it, never alone.")
    print(f"\nwrote {N8.OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
