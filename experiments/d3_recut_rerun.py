#!/usr/bin/env python3
"""D3 — re-run a shipped analysis on the FROZEN combined contact cut.

⛔ No shipped script is modified.  This driver patches at most three things in
the target module and lets everything else run unchanged:

  * ``load_d3``  -> the re-cutting wrapper (``d3_contact_cut.recut``)
  * ``OUT``      -> a ``*_recut.json`` sibling, so the shipped artifact is never
                    overwritten.  ⚑ The module actually writes to
                    ``*_recut.json.partial`` and the driver PROMOTES it with an
                    atomic rename only after the run and the reachability gate
                    both pass (§131.5) -- so an artifact under its real name is
                    always a complete run, and a leftover ``.partial`` is
                    evidence that a run died.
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


# ⛑ SPLIT-MODULE LOADERS (added 2026-09-05, §129.5's lowdata gap).
# ⛔ THE PROBLEM.  This driver patches ``<module>.load_d3`` and ``<module>.OUT``.
# The lowdata family splits them across TWO modules: the five front-ends
# (``curve``/``cross``/``stage0``/``thin``/``read``) own ``OUT``, while the
# single shared ``d3_lowdata_cell`` owns ``load_d3`` and does all the loading in
# ``load_corpus()``.  The pre-flight ``hasattr(mod, "load_d3")`` check therefore
# refused the whole family -- correctly, but it left them permanently on the
# RETIRED cut, which is why ``W_LOWDATA_WORK_ORDER.md`` is bannered unquotable.
# ⚑ WHY THIS AND NOT A STANDALONE ``d3_lowdata_recut.py``.  The obvious
# precedent is ``d3_loso_recut.py``, but that script PREDATES the three
# safeguards this driver has since grown: the redirect map built FROM DISK
# (§131.1), the reachability counter (§130), and temp-then-rename (§131.5).  A
# new standalone harness would reintroduce exactly the hand-maintained-redirect
# weakness §131.1 was written to remove.  Declaring where the loader lives is a
# one-line fact per module; re-implementing the harness is not.
# ⛔ An entry here is a claim that the named module is where the target's data
# ACTUALLY enters.  It is not taken on trust -- the reachability gate below
# still counts real loader calls and REFUSES at zero, so a wrong entry fails
# loudly rather than producing a shipped-cut artifact.
LOAD_IN: dict[str, str] = {
    "d3_lowdata_curve":  "d3_lowdata_cell",
    "d3_lowdata_cross":  "d3_lowdata_cell",
    "d3_lowdata_stage0": "d3_lowdata_cell",
    "d3_lowdata_thin":   "d3_lowdata_cell",
    # d3_nref_sweep reuses d3_loso_n8._load so the POOL is provably identical
    # to the reported set's -- which is what makes its reproduction gate a real
    # gate. The consequence is that `load_d3` lives in d3_loso_n8's namespace.
    "d3_nref_sweep":     "d3_loso_n8",
    # d3_frame_curve imports _load from d3_frame_ablation (§138's sibling), so
    # load_d3 lives THERE. Same shape as d3_nref_sweep above -- found the same
    # way, by the reachability gate refusing a 0-call run after a 75-minute
    # fit rather than silently shipping it on the retired cut.
    "d3_frame_curve":    "d3_frame_ablation",
}


# ⛑ MODULES WITH NO `notes/d3` ARTIFACT (added 2026-09-05).
# ⛔ `d3_export_model` writes the KMP runtime store to `exports/kmp_runtime/`
# and has no module-level `OUT`, so the pre-flight check refused it -- which
# left the DEPLOYED KMP artifact (dated Aug 26) permanently on the RETIRED cut
# while every notes/d3 analysis was re-cut around it.
# ⚑ AND IT IS INVISIBLE TO THE COVERAGE GATE, which scans only modules writing
# `notes/d3/*`: an artifact under `exports/` is not checked at all.  A second
# coverage blind spot, of the same shape as §129.5's missing SCRIPTS entry.
# ⛔ DECLARING A MODULE HERE FORFEITS TEMP-THEN-RENAME for its artifact -- it
# writes its export directly.  Back the export directory up before re-running
# one, because a killed run CAN leave that tree half-written.
NO_OUT: dict[str, str] = {
    "d3_export_model": "writes exports/kmp_runtime/ (no notes/d3 artifact)",
    # ⛔ Builds the REPLAY FIXTURE whose `expect_ee` column IS the command stream
    # that `check1` of BOTH preflight packs replays -- so a stale fixture makes
    # hardware check 1 certify a model that is not deployed (§132.3d, third
    # instance).  Dated Sep 4 09:41, i.e. before the 13:52 cut freeze.
    "d3_export_replay": "writes exports/kmp_runtime/replay_d3/ (no notes/d3 artifact)",
    # ⚑ The k-NN arm has its OWN fixture builder and its OWN expect_ee -- the
    # two replay trees are NOT interchangeable (different file sets).  Do not
    # copy one over the other.
    "d3_export_replay_knn": "writes exports/knn_runtime/replay_d3/ (no notes/d3 artifact)",
}


# ⛑ REACHABILITY COUNTER (added 2026-09-05).  See the REACHABILITY GATE below:
# presence of a ``load_d3`` attribute does NOT mean the module reads it.
_LOAD_CALLS = [0]


# ⛔ Modules that legitimately NEVER call load_d3 because they run entirely off
# a cached artifact.  Each needs a reason; ⛔ never add one to silence the gate.
CACHE_ONLY = {
    "d3_terminal_apex": "runs off contact_velocity_d3_recut.json, no fit",
    # ⚑ Reader over `lowdata_thin.json` (redirected to its `_recut` sibling); no
    # fit and no loader of its own.  ⚠ It also DEFINES `CROSS =
    # notes/d3/lowdata_cross.json` at module scope and never reads it -- checked,
    # line 31 is its only occurrence.  ⛔ If that constant is ever wired up, this
    # module must not run until `lowdata_cross_recut.json` exists, or it will mix
    # a re-cut thin arm with a shipped-cut cross arm.
    "d3_lowdata_read": "reader over lowdata_thin (redirected), no fit",
    # ⚑ Derives the amplification NULL from d3_amplification's own control
    # draws (§132.6). No fit — the measurement already existed; this reads it.
    "d3_amp_floor": "derives the amplification null from amplification.json (redirected), no fit",
    # ⚑ Deployment gates: they read the EXPORTED artifact and the replay
    # fixture (both already rebuilt on the frozen cut) and no notes/d3 input,
    # so they have no loader of their own.  ⛔ They MUST be re-run whenever
    # the store is rebuilt — a streaming gate that passed on a different
    # artifact is not evidence about this one.
    "d3_knn_pipeline_gate": "gates the exported k-NN artifact + replay fixture, no fit",
    "d3_pipeline_gate": "gates the exported KMP artifact + replay fixture, no fit",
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

    # Where does this module's data actually enter?  Usually itself; for the
    # lowdata family, a declared sibling (see LOAD_IN).
    loader_mod = mod
    if name in LOAD_IN:
        loader_mod = importlib.import_module(f"experiments.{LOAD_IN[name]}")
        print(f"[recut] {name}: loader declared in "
              f"experiments/{LOAD_IN[name]}.py", flush=True)

    # ⚑ A DECLARED CACHE_ONLY module legitimately has no loader at all -- it
    # reads artifacts that are themselves redirected to their `_recut` siblings.
    # Requiring `load_d3` here refused exactly the readers the redirect map is
    # designed to serve.  The reachability gate below still applies: it just
    # expects ZERO calls for these, and prints the declared reason.
    if not hasattr(loader_mod, "load_d3") and name not in CACHE_ONLY:
        print(f"{name}: no module-level load_d3 to patch — "
              f"this driver cannot re-cut it safely")
        return 2
    if not hasattr(mod, "OUT") and name not in NO_OUT:
        print(f"{name}: no module-level OUT to patch — this driver cannot "
              f"re-cut it safely (declare it in NO_OUT if its artifact lives "
              f"outside notes/d3)")
        return 2

    no_out = name in NO_OUT
    if no_out:
        print(f"[recut] {name}: NO notes/d3 artifact — {NO_OUT[name]}.\n"
              f"        ⛔ temp-then-rename does NOT apply; it writes its "
              f"export in place.", flush=True)
        shipped_out = final_out = temp_out = None
    else:
        shipped_out = Path(mod.OUT)
        final_out = shipped_out.with_name(shipped_out.stem + "_recut.json")

    # ---------------------------------------------- TEMP-THEN-RENAME (§131.5) --
    # ⛑ WHY.  A killed run left a PLAUSIBLE PARTIAL artifact: fresh mtime, the
    # correct new floor constant, no `verdict` key, and a log ending in
    # `Terminated`.  It reads as a completed run to anything that checks the
    # file's existence or date.  ⛔ That is not hypothetical -- 21 of the D3
    # modules CHECKPOINT `OUT` mid-run (a second `write_text` part-way through a
    # sweep), so being killed at any point leaves a well-formed but partial JSON
    # under the artifact's real name.
    # ⚑ THE FIX: the module writes to `<artifact>.partial` throughout, and the
    # driver renames it onto the real name ONLY after the run returns AND the
    # reachability gate passes.  `os.replace` is atomic on the same filesystem,
    # so an artifact under its real name is always a complete run.
    # ⚑ The temp name is DETERMINISTIC, not pid-stamped, so that
    # `d3_gap_scale_nested --resume` (the one module that reads its own OUT)
    # still finds the checkpoint of the run that was killed.  It also means a
    # stale `.partial` is VISIBLE on disk rather than being cleaned away: a
    # leftover is evidence a run died, which is the signal §131.5 wanted.
    # ⛔ A previous COMPLETE artifact is deliberately left in place if this run
    # dies -- it keeps its OLD mtime, which is the honest state, instead of
    # being overwritten by a partial that looks newer.
    if not no_out:
        temp_out = final_out.with_name(final_out.name + ".partial")
        mod.OUT = temp_out
    if hasattr(loader_mod, "load_d3"):
        loader_mod.load_d3 = _patched_load

    # ⚑ RESUME PRESERVATION.  Three modules (`gap_scale_nested`,
    # `lowdata_curve`, `lowdata_cross`) support `--resume` by reading their own
    # OUT.  Now that OUT is the temp name, a resume after a COMPLETED run would
    # find nothing and silently recompute from scratch -- expensive, and a
    # silent behaviour change.  Seeding the temp from a finished artifact keeps
    # resume semantics exactly as before; a `.partial` left by a KILLED run is
    # never clobbered, because that is the checkpoint resume actually wants.
    if not no_out and final_out.exists() and not temp_out.exists():
        temp_out.write_bytes(final_out.read_bytes())

    real_open = builtins.open
    redirects = _auto_redirects()
    print(f"[recut] {len(redirects)} shipped->recut read redirects armed "
          f"({len(EXEMPT_READS)} exempt: "
          f"{', '.join(Path(k).name for k in EXEMPT_READS)})", flush=True)
    _fired: set[str] = set()

    # ⛑ LAZY RESOLUTION (2026-09-05).  ⛔ The map above is a STARTUP SNAPSHOT of
    # the disk, and that is a race: running two modules in parallel where one
    # reads the other's re-cut output silently falls back to the SHIPPED file,
    # because the sibling did not exist when this process globbed.
    # ⚑ THAT HAPPENED, tonight: `d3_phase_covariance` gates against
    # `amplification.json`, was launched alongside `d3_amplification`, and armed
    # 34 redirects at 17:33 while `amplification_recut.json` appeared at
    # 17:38:15 -- so its gate compared ACROSS CUTS and FAILED by construction.
    # ✅ Resolving at READ time instead of at startup closes it: a sibling that
    # appears mid-run is picked up on the next read.  The startup map is kept
    # for the explicit REDIRECT/EXEMPT entries and for the printed count.
    def _resolve(f: str) -> str | None:
        for src, dst in redirects.items():
            if f.endswith(src) and Path(dst).exists():
                return dst
        # not in the snapshot -- derive the sibling and check it NOW
        if "notes/d3/" in f and f.endswith(".json") \
                and not f.endswith("_recut.json"):
            base = "notes/d3/" + f.split("notes/d3/")[-1]
            if base in EXEMPT_READS:
                return None
            cand = base.replace(".json", "_recut.json")
            if Path(cand).exists():
                return cand
        return None

    def shim(file, *a, **k):
        f = str(file)
        dst = _resolve(f)
        if dst is not None:
            if dst not in _fired:
                _fired.add(dst)
                print(f"[recut] read redirected: {f} -> {dst}", flush=True)
            return real_open(dst, *a, **k)
        return real_open(file, *a, **k)

    # ⛔ `builtins.open` IS NOT ENOUGH -- and this was found the hard way.
    # `pathlib.Path.read_text()` / `.read_bytes()` / `.open()` call `io.open`
    # directly and NEVER consult `builtins.open`, so every redirect armed above
    # was invisible to any call site written in the pathlib style.  ⚑ It
    # surfaced when `d3_lowdata_stage0`'s G1 gate -- `SWEEP.read_text()` on
    # `knn_k_sweep.json` -- failed with the DEMONSTRATION among the failing
    # rows.  The demonstration is unfitted, so it can only differ across a CUT:
    # the gate was silently comparing a re-cut run against a shipped-cut
    # artifact, which is precisely what the 32 armed redirects exist to prevent.
    # ⚑ Blast radius, checked rather than assumed: of the 9 scripts that read a
    # redirectable artifact through `Path.*`, 6 are self-reads of their own
    # (already patched) `OUT`, 1 is `d3_loso_recut`'s deliberate shipped
    # comparator, and the two genuine leaks -- `d3_lowdata_stage0` and
    # `d3_export_replay` -- have never been run under this driver.  ✅ So NO
    # published §129/§131 verdict is affected.  Fixed at the mechanism anyway:
    # a redirect that depends on which SPELLING of "read a file" a script used
    # is the hand-maintained weakness of §131.1 wearing a new costume.
    real_read_text, real_read_bytes = Path.read_text, Path.read_bytes
    real_path_open = Path.open

    def _redirected(self):
        dst = _resolve(str(self))
        if dst is not None:
            if dst not in _fired:
                _fired.add(dst)
                print(f"[recut] read redirected (pathlib): {self} -> {dst}",
                      flush=True)
            return Path(dst)
        return self

    def p_read_text(self, *a, **k):
        return real_read_text(_redirected(self), *a, **k)

    def p_read_bytes(self, *a, **k):
        return real_read_bytes(_redirected(self), *a, **k)

    def p_open(self, mode="r", *a, **k):
        # ⛔ WRITES ARE NEVER REDIRECTED -- only reads.  Redirecting a write
        # would have a module overwrite the artifact it is being compared to.
        if any(c in mode for c in "wax+"):
            return real_path_open(self, mode, *a, **k)
        return real_path_open(_redirected(self), mode, *a, **k)

    builtins.open = shim
    Path.read_text, Path.read_bytes, Path.open = (p_read_text, p_read_bytes,
                                                  p_open)
    try:
        rc = mod.main()
    finally:
        builtins.open = real_open
        Path.read_text, Path.read_bytes = real_read_text, real_read_bytes
        Path.open = real_path_open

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
        if temp_out is not None and temp_out.exists():
            temp_out.unlink()
            print(f"         removed {temp_out} so it cannot be quoted.")
        # ⚑ The real artifact is NOT touched: it was never written, because the
        # module wrote only to the temp name.  A previous good run's artifact
        # survives with its own (older) mtime, which is the honest state.
        return 3
    if name in CACHE_ONLY and _LOAD_CALLS[0] == 0:
        print(f"[recut] {name}: 0 loader calls, DECLARED cache-only "
              f"({CACHE_ONLY[name]})")
    else:
        print(f"[recut] reachability OK: {_LOAD_CALLS[0]} re-cut loader calls")

    if no_out:
        print(f"\n[recut] {name} completed on the re-cut; its export was "
              f"written in place (no *_recut.json sibling by design).")
        return rc or 0

    # ⛔ If the module re-assigned its own `OUT` during the run, the temp-name
    # contract is broken and we do NOT know which file is the artifact.  Refuse
    # to promote anything rather than rename a file we cannot identify.
    if Path(mod.OUT) != temp_out:
        print(f"\n[recut] ⛔ REFUSED: {name} re-assigned OUT during the run "
              f"({mod.OUT!s} != {temp_out!s}).\n"
              f"         The temp-then-rename contract cannot be honoured; no "
              f"artifact promoted.")
        return 4

    if not temp_out.exists():
        print(f"\n[recut] ⛔ REFUSED: {name} returned rc={rc} but wrote no "
              f"artifact at {temp_out}.")
        return 5

    doc = json.loads(temp_out.read_text())
    doc["cut"] = dict(instrument="experiments/d3_contact_cut.py",
                      frozen=FROZEN,
                      shipped_comparator=str(shipped_out))
    doc["status"] = (str(doc.get("status", "")) + "  |  RE-CUT at the frozen "
                     "combined force+spatial contact instant")
    temp_out.write_text(json.dumps(doc, indent=1, default=str))

    # ⚑ ATOMIC PROMOTION (§131.5).  Only now does the artifact acquire its real
    # name.  Everything before this point -- the run, the reachability gate, the
    # stamp -- has succeeded, so a file under the real name always means a
    # complete run.  `os.replace` is atomic within a filesystem.
    os.replace(temp_out, final_out)
    print(f"\n[recut] wrote {final_out}  (shipped comparator: {shipped_out})")
    return rc or 0


if __name__ == "__main__":
    raise SystemExit(main())
