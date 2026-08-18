"""Dataset loader — wraps ``build_trajectories`` from the sibling eBIP repo.

Keeps the ``sys.path`` shim in one place so the experiment scripts stay clean.
Returns the reframed 12D demos ``[Baton pos+rotvec | Receiver_Hand pos+rotvec]``
in the ``interaction_origin`` input frame (Invariant 8), exactly as the eBIP LOO
consumes them.
"""

from __future__ import annotations

import sys

import numpy as np

_INTPRIM_DEV = "/home/eric/Devel/intprim_py3/dev"
if _INTPRIM_DEV not in sys.path:
    sys.path.insert(0, _INTPRIM_DEV)


def load_session(name: str, *, verbose: bool = False) -> list[np.ndarray]:
    """Load one session (e.g. ``"BH1_2026_06_12"``) → list of ``(12, T)`` demos.

    BH1 is the 53 screened demos (AVOID_INDICES applied). BH2 is 58 and NOT yet
    screened — screen it before using it as the cross-user test set (run_log).
    """
    from Handover.vicon_handover_loo import build_trajectories
    demos, _sessions = build_trajectories([name], verbose=verbose)
    return demos
