"""Uniform k-NN over the stored demonstration frames — the DEPLOYED estimator.

Sibling of :mod:`kmp_runtime.predict`, which is **not modified**: both estimators
ship, the KMP artifact stays loadable, and every KMP gate keeps passing.

FROZEN SPEC — do not re-derive any line of this block
-----------------------------------------------------
::

    estimator   k-NN, uniform (unweighted) neighbour mean
    k           100                       [DECISION 1, below]
    input       P0 = [sep_to_commit (3-vec), TAU * closing (scalar)]
    distance    RAW Euclidean on the input vector.  DO NOT STANDARDISE.
    weighting   uniform
    output      commit-relative EE displacement (3-D)
    featurizer  CAUSAL, not centred
    gate        the §57 gate, applied INSIDE the loop by the pipeline
    rate        240 Hz, 4.167 ms budget

SELECTION RULE — written here once and never changed
-----------------------------------------------------
    "Select the smoothest k within the band where arrival is inside floor of
     its maximum."

Arrival (``arr∧face``) is flat across the band: **88.8** at ``k=21``
(§122.1's best-of-grid ``k*`` for this exact raw-metric arm), **89.1** at
``k=50`` and **87.5** at ``k=100`` (§118.1).  That spread is **1.6 pts**
against the **3.59 pt** pooled conjunction floor (§117.1), so nothing inside
the band is separable on arrival.  Jerk@60 Hz falls **924 → 575** across the
same band, a drop of **349** against the **210.2** control spread (§118.0), so
smoothness *is* separable and it selects the top of the band.  **→ k = 100.**

⛔ ``k`` IS FROZEN BEFORE THE FIRST PARTICIPANT AND IS NOT TUNED LIVE.
§117.5's precedent: nested per-fold selection of the gap scale picked three
different values across eight folds and lost to its own fixed default by 4.7
points.

⚑ THE RAW METRIC IS CORPUS-LUCKY, AND THAT IS RECORDED, NOT FIXED
-----------------------------------------------------------------
Channel shares on the deployed 8-body store are **sep_x 49.2 / sep_z 45.8 /
sep_y 1.1 / closing 3.8 %** — reproducing §122.1's shares, measured
independently on the 7-body fold pools, to a tenth of a point.  Those shares
are set by nothing but the accident that metres and m/s have similar
magnitudes here.

The accident happens to be *right*: ``sep_y`` is the lateral δ ladder, mostly
zeros with a few ±140 mm steps, so it is low-information variance and deserves
its 1.1 %.  Standardising equalises the channels, inflates ``sep_y`` to ~25 %,
and **costs 7.2 pts** (§122.2).  Inverse-distance weighting costs **6.2**
(§122.1).

⛔ So: do not standardise, do not distance-weight, and **do not "clean this
up"**.  It is load-bearing and it is luck, and both halves of that sentence
have to survive into the next corpus, where the luck may not.

⚑ WHAT THE VELOCITY CHANNEL'S 3.8 % DOES *NOT* MEAN
----------------------------------------------------
Its small share is not evidence it is inert.  Removing it entirely (§122.3)
costs **8.1 pts**, doubles jerk, and drives ``v*`` **negative** — the arm
retreats at contact.  **Presence matters; weight above zero does not.**

DETERMINISM
-----------
:meth:`predict` is a pure function of the query and the frozen store.  The
neighbour set is resolved by :class:`scipy.spatial.cKDTree`, whose traversal is
a deterministic function of the stored array order; that order is frozen at
export (admitted takes in ascending corpus index, frames in take order) and is
carried in the artifact, so a replay is bit-reproducible.

⚑ **Measured on the deployed store: the tie-break never fires.**  Zero exact
duplicate input rows in 65,339, and zero ties at the k=100/101 boundary over
4,000 queries (smallest boundary gap 2.8e-9).  The rule is therefore a
determinism *guarantee*, not a live code path — state it that way rather than
claiming ties are impossible.

MEAN NEIGHBOUR DISTANCE
-----------------------
Returned every query, free, because the tree already computed it.

⛔ **It is UNCALIBRATED.**  The KMP's eq.26 covariance was the only off-support
signal this project ever had, and a k-NN has no equivalent; this is the natural
substitute, not a proven one.  §110 found the covariance itself tracked support
at only ρ = +0.24, so assume no better here.  **Publish it, do not gate on it,
and do not claim it means anything** until it is scored offline against the
support proxies.
"""

from __future__ import annotations

import numpy as np
from scipy.spatial import cKDTree

# The deployed neighbour count.  See SELECTION RULE above.  DECISION 1 records
# why this stays absolute on a larger store.
K_DEPLOY = 100


class KnnRuntime:
    """Predict-only uniform k-NN over a frozen store.

    ``X`` ``(N, I)``  stored input vectors ``[sep_x, sep_y, sep_z, TAU*closing]``
    ``Y`` ``(N, D)``  commit-relative EE displacements
    ``k``  neighbour count; frozen, never tuned at runtime.
    """

    def __init__(self, X, Y, k: int = K_DEPLOY):
        self.X = np.ascontiguousarray(np.asarray(X, float))
        self.Y = np.ascontiguousarray(np.asarray(Y, float))
        if self.X.shape[0] != self.Y.shape[0]:
            raise ValueError(f"store has {self.X.shape[0]} inputs but "
                             f"{self.Y.shape[0]} outputs")
        self.N, self.I = self.X.shape
        self.D = self.Y.shape[1]
        self.k = int(k)
        if not 1 <= self.k <= self.N:
            raise ValueError(f"k={self.k} outside [1, {self.N}]")
        # Raw Euclidean.  No scaling, no weighting: see the module docstring.
        self.tree = cKDTree(self.X)

    # ---------------------------------------------------------------- predict
    def predict_mean(self, x) -> np.ndarray:
        """``(D,)`` uniform mean over the ``k`` nearest stored outputs."""
        return self.predict(x)[0]

    def predict(self, x):
        """Return ``(mu, mean_neighbour_distance)``.

        ⚑ The mean is taken with ``.mean(axis=0)`` on a fresh gather, NOT from a
        cumulative sum -- a cumsum reassociates the additions and would break the
        0.000e+00 reproduction gate against the offline scorer
        (``d3_knn_k_sweep.knn_all`` carries the same note for the same reason).
        """
        q = np.asarray(x, float).reshape(1, self.I)
        d, idx = self.tree.query(q, k=self.k)
        idx = np.atleast_2d(idx)[0]
        d = np.atleast_2d(d)[0]
        return self.Y[idx].mean(axis=0), float(d.mean())

    # ------------------------------------------------------------------ batch
    def predict_batch(self, Xq) -> np.ndarray:
        """``(M, D)`` -- offline convenience only; the node never batches.

        Present so a gate can score a whole take through the *same* arithmetic
        the node runs frame-at-a-time.  A control loop gets one fist sample per
        cycle, so a batched throughput figure would flatter every arm (§119.2).
        """
        Q = np.asarray(Xq, float).reshape(-1, self.I)
        _, ii = self.tree.query(Q, k=self.k)
        ii = np.atleast_2d(ii)
        return self.Y[ii].mean(axis=1)

    def __repr__(self) -> str:
        return (f"KnnRuntime(N={self.N}, I={self.I}, D={self.D}, k={self.k}, "
                f"metric='raw euclidean', weighting='uniform')")
