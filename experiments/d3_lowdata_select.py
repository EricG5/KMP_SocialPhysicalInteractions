#!/usr/bin/env python3
"""W-LOWDATA — the four TAKE-SELECTION rules, and the design space they act on.

⚑ THE CONTRAST BETWEEN THE RULES IS THE CAPTURE DELIVERABLE, not bookkeeping.
The question is *"if an interaction is expensive to record and you can afford
ten demonstrations, WHICH ten?"* -- and ``bounds`` vs ``clustered`` are the two
extremes of one construction (farthest-point vs nearest-point sampling in the
same normalised design space), so the contrast is a single knob rather than two
unrelated heuristics.

⛔ These rules select TRAINING takes only.  The test set is fixed once per
subject and is identical across every rule, every ``m``, every draw and every
``n_ref`` (gate G8).  A test set that moves with the draw makes rules and
volumes incomparable -- and ``bounds`` trained on the extremes and scored on the
interior would win BY CONSTRUCTION.
"""
from __future__ import annotations

import numpy as np

# The DESIGN axes -- what the operator chose when recording, not what the model
# sees.  ⚑ Deliberately NOT the model input `[sep, closing]`: the capture
# question is which CONDITIONS to record, and conditions are the design cells.
SPEED = {"slow": 0.0, "natural": 0.5, "fast": 1.0}
STANDOFF = {"near": 0.0, "nominal": 0.5, "far": 1.0}
ELEV = {"low": 0.0, "mid": 1.0}
RADIUS = {"near": 0.0, "far": 1.0}


def design_matrix(meta, idx):
    """``len(idx)`` x 7, each column scaled to unit range over THIS pool.

    ⚑ Scaled over the pool, not the corpus: the rules answer "spread within
    what this subject actually recorded", and a corpus-wide scaling would let
    one subject's narrow ladder read as clustered when it is that subject's
    full span."""
    rows = []
    for i in idx:
        m = meta[i]
        dv = np.asarray(m["delta_vec_mm"], float)
        rows.append([float(m["d_realized_mm"]), float(dv[1]), float(dv[2]),
                     SPEED.get(m["speed_cue"], 0.5),
                     STANDOFF.get(m["standoff_level"], 0.5),
                     ELEV.get(m["start_elevation"], 0.5),
                     RADIUS.get(m["start_radius"], 0.5)])
    X = np.asarray(rows, float)
    rng_ = X.max(axis=0) - X.min(axis=0)
    rng_[rng_ == 0] = 1.0                       # a constant axis carries no info
    return (X - X.min(axis=0)) / rng_


def _pairdist(X):
    d = np.linalg.norm(X[:, None, :] - X[None, :, :], axis=-1)
    return d


def select(rule, meta, pool, m, rng):
    """Return ``m`` global take indices drawn from ``pool`` under ``rule``.

    ⚑ DEGENERATE CELL (gate G9): at ``m == len(pool)`` every rule must return
    the same SET, so all four arms must then agree to 0.000e+00.  It costs one
    fit and is the only thing that catches a nuisance variable nobody thought to
    control (§97)."""
    pool = list(pool)
    if m >= len(pool):
        return sorted(pool)
    X = design_matrix(meta, pool)

    if rule == "bounds":
        # Farthest-point sampling, seeded at the take FURTHEST from the pool
        # centroid -- deterministic given the pool, which is the point: this is
        # a capture RECOMMENDATION, and a recommendation that changes run to run
        # is not one.
        c = X.mean(axis=0)
        chosen = [int(np.argmax(np.linalg.norm(X - c, axis=1)))]
        D = _pairdist(X)
        while len(chosen) < m:
            dmin = D[:, chosen].min(axis=1)
            dmin[chosen] = -1.0
            chosen.append(int(np.argmax(dmin)))
        return sorted(pool[j] for j in chosen)

    if rule == "clustered":
        # Nearest-point: a random seed plus its m-1 nearest neighbours. The
        # NEGATIVE CONTROL -- what a session that never left one corner buys.
        D = _pairdist(X)
        seed = int(rng.integers(len(pool)))
        order = np.argsort(D[seed])
        return sorted(pool[j] for j in order[:m])

    if rule == "stratified":
        # Proportional allocation across design CELLS, random within cell.
        cells = {}
        for j, i in enumerate(pool):
            cells.setdefault(meta[i]["cell"], []).append(j)
        keys = sorted(cells)
        for k in keys:
            rng.shuffle(cells[k])
        picked, r = [], 0
        while len(picked) < m:                  # round-robin = proportional
            progressed = False                  # over cells, without replacement
            for k in keys:
                if r < len(cells[k]) and len(picked) < m:
                    picked.append(cells[k][r]); progressed = True
            if not progressed:
                break
            r += 1
        return sorted(pool[j] for j in picked[:m])

    if rule == "random":
        return sorted(int(x) for x in rng.choice(pool, size=m, replace=False))

    raise ValueError(rule)


def cue_balance(meta, idx):
    """⛔ §99.5: `hand_start_cue` is crossed over the non-Z takes, so a rule that
    shifts the cue balance confounds the comparison.  Reported as a COVARIATE,
    never corrected away post hoc."""
    out = {}
    for i in idx:
        c = meta[i].get("hand_start_cue", "?")
        out[c] = out.get(c, 0) + 1
    return out


def spread_of(meta, idx):
    """Mean pairwise design distance — the quantity `bounds` maximises and
    `clustered` minimises.  Reported so the rules can be shown to have done what
    they claim rather than asserted to have."""
    if len(idx) < 2:
        return 0.0
    X = design_matrix(meta, idx)
    D = _pairdist(X)
    return float(D[np.triu_indices(len(idx), 1)].mean())


def select_coordinated(meta, pools, m, rng, rule="bounds"):
    """⚑ ARM C2 ONLY.  Choose ``m`` takes from EACH of several bodies, but pick
    them JOINTLY so the bodies cover different parts of the design space.

    Why this is not just ``select`` applied per body: at ``m = 1`` a per-body
    farthest-point rule makes every body return *its own* most extreme take, and
    if the design ladders are shaped alike across bodies that is the SAME corner
    seven times -- maximal per-body extremity, near-zero joint coverage.  The
    real capture question is *"if each of seven people gives you two demos,
    which two?"*, and that is a joint question.

    ``pools`` maps body -> list of global take indices.  Farthest-point runs
    over the UNION, with a per-body quota of ``m``; the joint spread is what
    gets maximised.  ``clustered`` is the same construction inverted, so the
    negative control stays a single knob away.
    """
    bodies = sorted(pools)
    allidx = [i for b in bodies for i in pools[b]]
    owner = {i: b for b in bodies for i in pools[b]}
    X = design_matrix(meta, allidx)
    pos = {i: j for j, i in enumerate(allidx)}
    D = _pairdist(X)
    quota = {b: m for b in bodies}

    if rule == "clustered":
        seed = int(rng.integers(len(allidx)))
        order = sorted(range(len(allidx)), key=lambda j: D[seed, j])
    else:                                   # bounds: farthest-point, joint
        c = X.mean(axis=0)
        order = None

    chosen = []
    if rule == "clustered":
        for j in order:
            i = allidx[j]
            if quota[owner[i]] > 0:
                chosen.append(i); quota[owner[i]] -= 1
            if not any(quota.values()):
                break
        return sorted(chosen)

    first = int(np.argmax(np.linalg.norm(X - c, axis=1)))
    chosen = [allidx[first]]; quota[owner[allidx[first]]] -= 1
    while any(v > 0 for v in quota.values()):
        cj = [pos[i] for i in chosen]
        dmin = D[:, cj].min(axis=1)
        best, bestv = None, -1.0
        for j, i in enumerate(allidx):
            if quota[owner[i]] <= 0 or i in chosen:
                continue
            if dmin[j] > bestv:
                best, bestv = i, dmin[j]
        if best is None:
            break
        chosen.append(best); quota[owner[best]] -= 1
    return sorted(chosen)
