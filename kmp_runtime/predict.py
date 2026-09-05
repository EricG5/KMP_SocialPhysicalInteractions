"""eq.21 mean + eq.26 covariance, evaluated from a frozen artifact.

Mathematically identical to :class:`kmp_core.kmp.KMP` **for the Gaussian kernel
only**, which is the kernel the D2 model uses.  The specialisation is what buys
the speed: because ``gaussian_block(sa, sb) = k(sa, sb) * I_D``, every ``D x D``
block is a scalar multiple of the identity, so the ``(D, N*D) @ (N*D, N*D)``
products collapse to weighted sums.  Measured on the shipped config
(``N=120, D=3, I=4``): the generic path costs ~1.4 ms per query, this one ~15 us.

⚑ **This is an optimisation, not a model change, and it is gated as such.**
``experiments.d2_export_model --gate`` reproduces the frozen prediction cache
through *this* class, not through ``kmp_core``.  If the two ever disagree by more
than float reassociation, this file is wrong.
"""

from __future__ import annotations

import numpy as np


class KMPRuntime:
    """Predict-only KMP over a Gaussian kernel.

    Parameters come from the exported artifact, never from a fit:

    ``ref_inputs`` ``(N, I)``   the reference input manifold (GMR output).
    ``kinv_y``     ``(N, D)``   ``inv(K + lamda*Sigma) @ Y``, precomputed offline.
    ``kh``         scalar       kernel bandwidth (median heuristic, frozen).
    ``kinv2_4d``   ``(N,D,N,D)`` optional; ``inv(K + lamda2*Sigma)`` reshaped.
                                Required for :meth:`predict_mean_var`.
    """

    def __init__(self, ref_inputs, kinv_y, kh, *, kinv2_4d=None, lamda2=1.0):
        self.S = np.ascontiguousarray(np.asarray(ref_inputs, float))   # (N, I)
        self.KY = np.ascontiguousarray(np.asarray(kinv_y, float))      # (N, D)
        if self.S.shape[0] != self.KY.shape[0]:
            raise ValueError(f"ref_inputs has {self.S.shape[0]} rows but "
                             f"kinv_y has {self.KY.shape[0]}")
        self.kh = float(kh)
        self.N, self.I = self.S.shape
        self.D = self.KY.shape[1]
        self.K2 = None if kinv2_4d is None else np.ascontiguousarray(
            np.asarray(kinv2_4d, float))
        if self.K2 is not None and self.K2.shape != (self.N, self.D,
                                                     self.N, self.D):
            raise ValueError(f"kinv2_4d must be {(self.N, self.D, self.N, self.D)}, "
                             f"got {self.K2.shape}")
        self.lamda2 = float(lamda2)

    # ------------------------------------------------------------------ weights
    def weights(self, s) -> np.ndarray:
        """``(N,)`` kernel weights ``exp(-kh * ||s - s_i||^2)``."""
        d = self.S - np.asarray(s, float).reshape(1, self.I)
        return np.exp(-self.kh * np.einsum("ni,ni->n", d, d))

    # ------------------------------------------------------------------ predict
    def predict_mean(self, s) -> np.ndarray:
        """``(D,)`` eq.21 mean.  ~15 us at N=120."""
        return self.weights(s) @ self.KY

    def predict_mean_var(self, s):
        """``(mu (D,), Sigma (D, D))`` — eq.21 mean and eq.26 covariance.

        ⚑ **The covariance is not optional at deployment.**  After §91 the
        estimator's only remaining unique claim is calibrated uncertainty; a node
        that ships the mean alone ships the half of the KMP a k-NN matches.
        """
        if self.K2 is None:
            raise RuntimeError("artifact carries no kinv2 — export with "
                               "--with-var to use predict_mean_var")
        w = self.weights(s)
        mu = w @ self.KY
        # k0 = block_fn(s, s) = exp(0) * I_D = I_D
        quad = np.einsum("i,j,iajb->ab", w, w, self.K2, optimize=True)
        sigma = self.N / self.lamda2 * (np.eye(self.D) - quad)
        return mu, sigma

    def predict_var_trace(self, s) -> float:
        """``trace(Sigma)`` alone — the scalar the competence monitor reads.

        Same arithmetic as :meth:`predict_mean_var`, kept separate because the
        node calls it every frame and only ever uses the trace.
        """
        return float(np.trace(self.predict_mean_var(s)[1]))

    def __repr__(self) -> str:
        return (f"KMPRuntime(N={self.N}, I={self.I}, D={self.D}, "
                f"kh={self.kh:.6g}, var={'yes' if self.K2 is not None else 'no'})")
