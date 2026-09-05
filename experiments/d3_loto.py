#!/usr/bin/env python3
"""D3 W-LOTO — within-participant LEAVE-ONE-TRAJECTORY-OUT on the frozen set.

⛑ WHY A HARNESS AND NOT A NEW SCRIPT.  ``d3_phase_within.py`` already carries
every arm this order needs -- the gated KMP, the matched k-NN controls, the
closed-loop ``gap`` arms, ``dist`` and ``hold`` -- behind a reproduction gate
against ``loso_n8``.  Rebuilding that machinery would duplicate the one thing
hardest to get right and easiest to get subtly wrong.  So this patches exactly
three module globals and runs it:

  * ``cell_folds``  -> TRUE leave-one-trajectory-out (one fold per take)
  * ``terminal``    -> additionally returns ``apex_lead_ms`` (§127.20's pair)
  * ``agg``         -> surfaces ``apex_lead_ms`` and ``backoff_mm``

⚑ WHY ``d3_phase_within`` IS NOT ALREADY THIS.  It runs **K = 5 cell-stratified
folds** within each subject -- NOT leave-one-out (it trains on ~32 takes, LOTO
on ~39).  It is also scoped to the phase-input question.  Neither is a defect;
it just is not the test Eric asked for.

⛔ WHAT THIS DOES **NOT** GIVE YOU, stated rather than discovered later:
``d3_phase_within`` builds only the 60 Hz window, so **jerk here is 60 Hz ONLY**.
§115.1 requires BOTH rates.  The 240 Hz grid is a real gap and a follow-up --
⛔ do not quote a jerk number from this artifact without "@60 Hz" attached.

⚑ THE LOSO COMPARATOR is ``notes/d3/phase_within_recut.json``'s ``loso`` block:
the SAME scorer, the SAME arms, the SAME takes.  That is what makes the
within-vs-LOSO difference a paired identity cost rather than two experiments
sharing an axis label (§91).

⛔ A within-participant result is NOT a deployment result -- deployment is a
stranger, so LOSO is the operating condition and LOTO is the CEILING a per-person
model could reach.  It is not licence for per-user enrollment (D2-9 #7).

    experiments/run_guarded.sh python3 experiments/d3_loto.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import experiments.d3_phase_within as W                             # noqa: E402
from experiments.dataset_d3 import load_d3                          # noqa: E402

OUT = Path("notes/d3/loto.json")


# ------------------------------------------------------------------- folds --
def loto_folds(idxs, cells, k=None):
    """TRUE leave-one-trajectory-out: every take is its own fold.

    ⚑ Deterministic and RNG-free, like the K-fold it replaces (§77 instance 23).
    ``cells`` is accepted and ignored -- with one take per fold there is nothing
    to stratify, which is itself the point of the design.
    """
    return np.arange(len(idxs), dtype=int)


# ---------------------------------------------------------------- terminal --
_orig_terminal = W.terminal


def terminal_with_apex(P, t_idx, nrm, t_star) -> dict:
    """``d3_phase_input.terminal`` plus ``apex_lead_ms``.

    ⚑ §127.20 made ``apex_lead_ms`` + ``backoff_mm`` the PRIMARY pair and demoted
    ``v_star`` to continuity.  ``terminal`` already returns ``backoff_mm``; this
    adds the other half so the pair can be read as a pair.

    ``apex_lead_ms`` = t* - argmax_t z(t), z the displacement along the face
    normal.  **0 = deepest AT contact**, which is what the human does.
    """
    d = dict(_orig_terminal(P, t_idx, nrm, t_star))
    A = np.asarray(P, float)
    if A.shape[0] == 3 and A.shape[1] != 3:
        A = A.T
    z = A @ np.asarray(nrm, float)
    t = np.asarray(t_idx, float)
    if z.size and t.size >= z.size:
        d["apex_lead_ms"] = float((t_star - t[int(np.nanargmax(z))]) * 1e3)
    else:
        d["apex_lead_ms"] = float("nan")
    return d


# --------------------------------------------------------------- aggregate --
_orig_agg = W.agg


def agg_with_pair(r):
    a = _orig_agg(r)
    if not a:
        return a
    def med(key):
        v = np.array([x.get(key, np.nan) for x in r], float)
        return round(float(np.nanmedian(v)), 2) if np.isfinite(v).any() else None
    a["apex_lead_ms"] = med("apex_lead_ms")
    a["backoff_mm"] = med("backoff_mm")
    # ⛔ jerk here is 60 Hz ONLY (no 240 Hz grid in d3_phase_within).  ALIAS it
    # rather than RENAME: d3_phase_within's own console table reads `jerk_rms`,
    # and popping it raised KeyError in the smoke test.  ⚑ `jerk_rms_240hz` is
    # written as an explicit None so no reader can mistake this for §115.1's
    # dual-rate pair.
    if "jerk_rms" in a:
        a["jerk_rms_60hz"] = a["jerk_rms"]
    a["jerk_rms_240hz"] = None
    return a


MAX_TAKES_PER_SUBJECT = 60   # safe upper bound; empty folds are skipped below


def main() -> int:
    # ⛑ HARNESS COMPATIBILITY, and the ONLY reason this line exists.
    # ``d3_recut_rerun.py`` re-cuts a module by patching ``<module>.load_d3``.
    # This module gets its data through ``d3_phase_within``, so without
    # re-exporting the (possibly patched) loader into W, the harness patches a
    # name nothing reads and the run silently uses the SHIPPED cut.
    # ⛔ That is exactly what happened on the first LOTO run: it produced
    # ``v_star`` POSITIVE (+0.020) where the re-cut gives NEGATIVE, and an
    # ``arr∧face`` of 76.6 % against the re-cut table's 39.4 %.  Caught only by
    # cross-checking the LOSO row against ``phase_within_recut.json`` — §127.11's
    # trap, third instance this session.  ⚑ ``load_d3`` is resolved from module
    # globals at call time, so it picks up whatever the harness installed.
    W.load_d3 = load_d3
    W.cell_folds = loto_folds
    # ⛑ MANDATORY, and the smoke test is the only reason this is here.
    # ``d3_phase_within`` iterates ``for kf in range(K_FOLDS)`` with K_FOLDS = 5.
    # Patching ``cell_folds`` alone gives every take its own fold NUMBER but the
    # loop still visits only 0..4, so **35 of ~40 takes per subject would be
    # silently skipped and the artifact would look complete** -- §129.5's exact
    # failure class.  Folds past the take count yield an empty test set and are
    # dropped by the existing ``if te and len(tr) >= 8`` guard.
    W.K_FOLDS = MAX_TAKES_PER_SUBJECT
    W.terminal = terminal_with_apex
    W.agg = agg_with_pair
    argv = sys.argv[1:]
    if not any(a.startswith("--modes") for a in argv):
        argv += ["--modes", "within,loso"]
    if not any(a.startswith("--out") for a in argv):
        argv += ["--out", str(OUT)]
    sys.argv = [sys.argv[0]] + argv
    print("⚑ W-LOTO: leave-one-trajectory-out within participant")
    print("⛔ jerk is 60 Hz ONLY in this artifact (§115.1 needs both rates)\n",
          flush=True)
    return W.main()


if __name__ == "__main__":
    raise SystemExit(main())
