#!/usr/bin/env python3
"""D3 — re-run a shipped analysis on the FROZEN combined contact cut.

⛔ No shipped script is modified.  This driver patches at most three things in
the target module and lets everything else run unchanged:

  * ``load_d3``  -> the re-cutting wrapper (``d3_contact_cut.recut``)
  * ``OUT``      -> a ``*_recut.json`` sibling, so the shipped artifact is never
                    overwritten
  * for ``d3_contact_velocity`` only, the ONE hard-coded read of
    ``notes/d3/endpoint_decomp_n8.json`` is redirected to its re-cut sibling.
    ⚑ That read is the script's fit-independent GATE (the demonstration's own
    terminal slope).  Under a re-cut the ``sc`` arrays change, so gating against
    the shipped file would compare two different cuts and fail by construction —
    the same class of mistake that made the first LOSO gate fail against the
    interim 3-subject table.  The redirect is a read-only shim; no file on disk
    is moved or rewritten.

    python3 experiments/d3_recut_rerun.py d3_endpoint_decomp
    python3 experiments/d3_recut_rerun.py d3_contact_velocity

⚑ ALWAYS launch through ``experiments/run_guarded.sh`` — BLAS pinned to one
thread, a cgroup memory ceiling, and an exclusive lock so two of these can never
run at once.  Two unpinned parallel runs hard-froze the machine on 2026-09-04.
"""
from __future__ import annotations

import builtins
import importlib
import json
import os
import sys
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

sys.path.insert(0, str(Path(__file__).resolve().parent))

from experiments.d3_contact_cut import FROZEN, recut               # noqa: E402
from experiments.dataset_d3 import load_d3 as _load                # noqa: E402

# Reads redirected to their re-cut siblings for the duration of a re-cut run.
# ⚑ `take_qc.json` is here because the ADMISSION SET ITSELF depends on the cut:
# `d3_take_qc` computes `demo_on_face` from `contact_state`, so re-cutting moves
# it (+4 takes, 310 -> 314 admitted, none newly rejected).  Every downstream
# script reaches admission through `d3_admission.sets`, which opens that file by
# a hard-coded path, so without this redirect a re-cut run would be fitted on the
# OLD cut's take set — a silent mismatch between the data and the pool.
# ⛔ `abort_screen.json` is deliberately NOT redirected: cell-A aborts carry no
# F/T impulse (0/28), so `recut` returns them UNCHANGED and the screen still
# applies.
REDIRECT = {"notes/d3/endpoint_decomp_n8.json":
            "notes/d3/endpoint_decomp_n8_recut.json",
            "notes/d3/take_qc.json": "notes/d3/take_qc_recut.json",
            # §127.17 — d3_knn_k_sweep.py:632 reads the DEMONSTRATION reference
            # and its reproduction gate from phase_eval.json.  Under a re-cut
            # that is the OLD cut's file, so the artifact carried
            # `demonstration_v_star` 0.145 (old) beside a correctly re-derived
            # 0.234, and its gate compared across cuts and reported a
            # meaningless FAIL.  d3_phase_eval only WRITES this file, so the
            # redirect cannot make it read its own output.
            "notes/d3/phase_eval.json": "notes/d3/phase_eval_recut.json"}

# ⛑ AUTOMATIC REDIRECT (2026-09-05, at Eric's instruction: "no future tests use
# anything but the re-cut D3 data").
# ⛔ THE TABLE ABOVE WAS HAND-MAINTAINED AND COVERED 3 FILES.  An audit found
# **33 scripts** reading a shipped `notes/d3/X.json` for which an `X_recut.json`
# sibling exists — so a re-cut run could silently mix cuts in 30 places.  That is
# the same weakness as the driver's hand-maintained SCRIPTS list (§129.5): a
# missing entry fails SILENTLY and looks exactly like a correct run.
# ⚑ So the map is now BUILT FROM DISK: every `notes/d3/X.json` with an
# `X_recut.json` sibling is redirected for the duration of a re-cut run, and each
# redirect is PRINTED so the mixing cannot be invisible.
# ⛔ EXEMPT_READS is the escape hatch, and every entry needs a reason.  Never add
# one to silence a surprise — a surprise here means two cuts were about to be
# compared.
EXEMPT_READS: dict[str, str] = {
    # cell-A aborts carry no F/T impulse (0/28), so `recut` returns them
    # UNCHANGED and the shipped screen still applies.
    "notes/d3/abort_screen.json": "aborts are cut-invariant (0/28 have F/T)",
    # the acceptance bounds come from CALIBRATION presses, which the contact cut
    # never touches (§128, stated at the read site in d3_contact_envelope).
    "notes/d3/accept_band.json": "calibration presses, cut-independent",
}


def _auto_redirects() -> dict[str, str]:
    out = dict(REDIRECT)
    for q in sorted(Path("notes/d3").glob("*_recut.json")):
        src = f"notes/d3/{q.name.replace('_recut.json', '.json')}"
        if src in EXEMPT_READS or src in out:
            continue
        if Path(src).exists():
            out[src] = f"notes/d3/{q.name}"
    return out


# ⛑ REACHABILITY COUNTER (added 2026-09-05).  See the REACHABILITY GATE below:
# presence of a ``load_d3`` attribute does NOT mean the module reads it.
_LOAD_CALLS = [0]


# ⛔ Modules that legitimately NEVER call load_d3 because they run entirely off
# a cached artifact.  Each needs a reason; ⛔ never add one to silence the gate.
CACHE_ONLY = {
    "d3_terminal_apex": "runs off contact_velocity_d3_recut.json, no fit",
}


def _patched_load(subject, *a, **k):
    _LOAD_CALLS[0] += 1
    return recut(*_load(subject, *a, **k))


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    name = sys.argv[1]
    # Hand the target module a clean argv.  Several D3 scripts parse args at
    # module scope or in main(); leaving OUR module name in argv[1] makes their
    # argparse abort with "unrecognized arguments" before anything runs.  Only
    # scripts WITH an argparse were affected, which is why the first nine in the
    # batch passed and this only surfaced later.
    sys.argv = [f"experiments/{name}.py"] + sys.argv[2:]
    mod = importlib.import_module(f"experiments.{name}")

    if not hasattr(mod, "load_d3") or not hasattr(mod, "OUT"):
        print(f"{name}: no module-level load_d3/OUT to patch — "
              f"this driver cannot re-cut it safely")
        return 2

    shipped_out = Path(mod.OUT)
    mod.OUT = shipped_out.with_name(shipped_out.stem + "_recut.json")
    mod.load_d3 = _patched_load

    real_open = builtins.open
    redirects = _auto_redirects()
    print(f"[recut] {len(redirects)} shipped->recut read redirects armed "
          f"({len(EXEMPT_READS)} exempt: "
          f"{', '.join(Path(k).name for k in EXEMPT_READS)})", flush=True)
    _fired: set[str] = set()

    def shim(file, *a, **k):
        f = str(file)
        for src, dst in redirects.items():
            if f.endswith(src) and Path(dst).exists():
                if src not in _fired:
                    _fired.add(src)
                    print(f"[recut] read redirected: {src} -> {dst}", flush=True)
                return real_open(dst, *a, **k)
        return real_open(file, *a, **k)

    builtins.open = shim
    try:
        rc = mod.main()
    finally:
        builtins.open = real_open

    # ------------------------------------------------- REACHABILITY GATE --
    # ⛑ WHY (2026-09-05).  The pre-flight check above tests only that the module
    # HAS a ``load_d3`` attribute -- not that it READS it.  A module that gets
    # its data indirectly (e.g. through another module) passes that check, gets
    # a name patched that nothing consumes, and runs on the SHIPPED cut while
    # reporting success.
    # ⛔ THAT HAPPENED: ``d3_loto`` produced v_star POSITIVE (+0.020) where the
    # re-cut gives NEGATIVE, and arr^face 76.6 % against the re-cut table's
    # 39.4 %.  Every gate PASSED, because the reproduction gate compared against
    # ``loso_n8.json`` -- which is ALSO on the shipped cut.  A green gate on the
    # wrong data.
    # ⚑ Leakage of un-re-cut trials changes the admission pool and flatters every
    # arm, so this is refused, not warned about.
    if _LOAD_CALLS[0] == 0 and name not in CACHE_ONLY:
        print(f"\n[recut] ⛔ REFUSED: {name} never called the re-cutting loader "
              f"({_LOAD_CALLS[0]} calls).\n"
              f"         Its data did NOT come through d3_contact_cut.recut, so "
              f"the artifact would be on the SHIPPED cut.\n"
              f"         Fix the module to read a module-level `load_d3`, or "
              f"declare it in CACHE_ONLY with a reason.")
        if Path(mod.OUT).exists():
            Path(mod.OUT).unlink()
            print(f"         removed {mod.OUT} so it cannot be quoted.")
        return 3
    if name in CACHE_ONLY and _LOAD_CALLS[0] == 0:
        print(f"[recut] {name}: 0 loader calls, DECLARED cache-only "
              f"({CACHE_ONLY[name]})")
    else:
        print(f"[recut] reachability OK: {_LOAD_CALLS[0]} re-cut loader calls")

    if Path(mod.OUT).exists():
        doc = json.loads(Path(mod.OUT).read_text())
        doc["cut"] = dict(instrument="experiments/d3_contact_cut.py",
                          frozen=FROZEN,
                          shipped_comparator=str(shipped_out))
        doc["status"] = (str(doc.get("status", "")) + "  |  RE-CUT at the frozen "
                         "combined force+spatial contact instant")
        Path(mod.OUT).write_text(json.dumps(doc, indent=1, default=str))
    print(f"\n[recut] wrote {mod.OUT}  (shipped comparator: {shipped_out})")
    return rc or 0


if __name__ == "__main__":
    raise SystemExit(main())
