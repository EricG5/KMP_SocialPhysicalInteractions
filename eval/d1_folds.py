"""Fold construction and subject-aware aggregation for track-D evaluations.

Why this exists NOW, on a one-subject corpus
---------------------------------------------
D1 is n = 1, so every current evaluation is leave-one-TAKE-out and the subject
axis is degenerate.  D2 recruits **8-10 subjects at ~50 takes across
`functional_reach_mean`**, at which point the primary evaluation becomes
leave-one-SUBJECT-out and *every* number in the track has to be re-read
per-subject.  Building the fold abstraction now means the D1 scripts run
unchanged against a multi-subject corpus instead of being retrofitted under
deadline — which is the failure mode track C hit when its tempo labels had to be
reconstructed after the fact.

Two things this deliberately gets right in advance
---------------------------------------------------
1. **Grouped folds, not trajectory splits.**  Track-C invariant 9: evaluation is
   leave-one-SUBJECT-out, never trajectory-level, and *all* of one subject's
   takes go to the same side of the split.  ``leave_one_group_out`` enforces that
   by construction for any grouping key, so "leave one subject out" and "leave
   one block out" are the same call with a different key.
2. **Subject-balanced aggregation.**  Pooling takes across subjects lets a
   prolific subject dominate the median, which is the pooled-neighbour trap §23
   caught on track C (a pooled fit's neighbours are mostly same-subject, so a
   pooled statistic mostly measures per-person means).  ``aggregate_by_subject``
   takes the median within each subject first, then across subjects, so each
   body carries equal weight regardless of take count.

On D1 both reduce to the current behaviour: one subject means
``aggregate_by_subject`` == ``aggregate``, and ``leave_one_group_out`` keyed on
take index == leave-one-take-out.  Nothing changes now; nothing needs rewriting
later.
"""

from __future__ import annotations

import numpy as np

from eval import d1_metrics as M


def leave_one_out(n: int):
    """Classic LOO over ``n`` items -> list of ``(train_idx, test_idx)``."""
    idx = list(range(n))
    return [([j for j in idx if j != i], [i]) for i in idx]


def leave_one_group_out(keys, order=None):
    """Grouped folds: every item sharing a key is held out together.

    ``keys`` is one hashable per take (subject id, block letter, standoff level).
    Returns ``(train_idx, test_idx, key)`` triples.  This is the call that makes
    leave-one-subject-out and leave-one-block-out the same code path.
    """
    keys = list(keys)
    uniq = list(order) if order else sorted(set(keys), key=str)
    folds = []
    for k in uniq:
        te = [i for i, x in enumerate(keys) if x == k]
        tr = [i for i, x in enumerate(keys) if x != k]
        if te and tr:
            folds.append((tr, te, k))
    return folds


def holdout(keys, held):
    """Single fold: train on everything whose key is not in ``held``.

    Used for the Tier-0.4 block probes, where the question is not "average over
    folds" but "what happens on THIS off-support region".
    """
    held = set(held if isinstance(held, (list, tuple, set)) else [held])
    keys = list(keys)
    tr = [i for i, k in enumerate(keys) if k not in held]
    te = [i for i, k in enumerate(keys) if k in held]
    return tr, te


def subjects_of(meta):
    return [m.get("subject", "unknown") for m in meta]


def aggregate_by_subject(rows: list[dict], subjects: list[str]) -> dict:
    """Median within each subject, then median across subjects.

    Equal weight per body regardless of take count.  On a one-subject corpus this
    is identical to :func:`eval.d1_metrics.aggregate`; on D2 it is the difference
    between a result about people and a result about whoever gave the most takes.
    """
    uniq = sorted(set(subjects))
    per = {s: M.aggregate([r for r, x in zip(rows, subjects) if x == s])
           for s in uniq}
    keys = list(next(iter(per.values())))
    out = {k: float(np.median([per[s][k] for s in uniq])) for k in keys}
    out["_n_subjects"] = len(uniq)
    out["_per_subject"] = per
    return out


def support_distance(train_inputs, test_input):
    """Per-timestep distance from each test query to the nearest training input.

    The parameterisation the distance-to-support shape test needs (track-A
    "smooth curve vs identity cliff", promoted to a D2 gate).  **On D1 this is
    near-vacuous** — the corpus is a thin tube, azimuth sd 6.6-12.3 deg, so every
    query is a near-neighbour of every other — which is exactly why the Tier-0.4
    block holdouts exist instead.  Provided here so the D2 evaluation has it
    ready, and so the D1 value can be reported as the baseline it degenerates to.
    """
    X = np.hstack(train_inputs).T                    # (Ntrain, I)
    Q = np.asarray(test_input).T                     # (T, I)
    d = np.sqrt(((Q[:, None, :] - X[None, :, :]) ** 2).sum(-1))
    return d.min(axis=1)
