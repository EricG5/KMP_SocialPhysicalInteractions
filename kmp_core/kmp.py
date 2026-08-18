"""Kernelized Movement Primitives core (Huang et al., IJRR 2019).

Ports ``kmp_estimateMatrix_mean.m`` (eq.21 mean precompute),
``kmp_pred_mean.m`` (eq.21 mean), ``kmp_estimateMatrix_mean_var.m`` /
``kmp_pred_mean_var.m`` (eq.26 covariance), and ``kmp_insertPoint.m`` (via-points).

The core is **kernel-agnostic**: it takes a ``block_fn(sa, sb) -> (D, D)``
callable and the block size ``D``. Pass :func:`kmp_core.kernel.kernel_extend`
(bound to ``h, dim``) to reproduce the letter-G demo, or
:func:`kmp_core.kernel.gaussian_block` for the real experiment. This is the
CLAUDE.md Invariant 7 split: the framing changes, the kernel only smooths.

Reference data is a list of points, each a dict ``{"s": input, "mu": (D,),
"sigma": (D, D)}`` — the GMM/GMR output the KMP conditions on.
"""

from __future__ import annotations

from typing import Callable

import numpy as np


class KMP:
    """Kernelized Movement Primitive over a generic input ``s``.

    Parameters
    ----------
    block_fn : Callable[[Any, Any], np.ndarray]
        Returns the ``D x D`` kernel block between two inputs.
    out_dim : int
        Block size ``D`` (= output dimensionality; for the velocity-derivative
        demo kernel this is ``2*dim``).
    lamda : float
        Mean regularisation (eq.21). MATLAB demo uses ``1``.
    lamda2 : float
        Covariance regularisation (eq.26). Only used by the *_var path.
    """

    def __init__(self, block_fn: Callable, out_dim: int,
                 lamda: float = 1.0, lamda2: float = 1.0):
        self.block_fn = block_fn
        self.D = out_dim
        self.lamda = lamda
        self.lamda2 = lamda2
        self.ref: list[dict] = []
        self._Kinv = None      # inv(K + lamda * Sigma)
        self._Kinv2 = None     # inv(K + lamda2 * Sigma)
        self._Y = None         # stacked reference means (D*N,)

    # ------------------------------------------------------------------ fit
    def fit(self, ref: list[dict], with_var: bool = False) -> "KMP":
        """Store the reference distribution and precompute the inverse matrix/matrices."""
        self.ref = [dict(s=p["s"],
                         mu=np.asarray(p["mu"], dtype=float).reshape(self.D),
                         sigma=np.asarray(p["sigma"], dtype=float).reshape(self.D, self.D))
                    for p in ref]
        self._build()
        if with_var:
            self._build_var()
        return self

    def _kc(self, lamda: float) -> np.ndarray:
        N, D = len(self.ref), self.D
        kc = np.zeros((N * D, N * D))
        for i in range(N):
            for j in range(N):
                kc[i * D:(i + 1) * D, j * D:(j + 1) * D] = \
                    self.block_fn(self.ref[i]["s"], self.ref[j]["s"])
            kc[i * D:(i + 1) * D, i * D:(i + 1) * D] += lamda * self.ref[i]["sigma"]
        return kc

    def _build(self) -> None:
        self._Kinv = np.linalg.inv(self._kc(self.lamda))
        self._Y = np.concatenate([p["mu"] for p in self.ref])

    def _build_var(self) -> None:
        self._Kinv2 = np.linalg.inv(self._kc(self.lamda2))

    def _k_row(self, s) -> np.ndarray:
        N, D = len(self.ref), self.D
        k = np.zeros((D, N * D))
        for i in range(N):
            k[:, i * D:(i + 1) * D] = self.block_fn(s, self.ref[i]["s"])
        return k

    # -------------------------------------------------------------- predict
    def predict_mean(self, s) -> np.ndarray:
        """eq.21 mean: ``k @ inv(K + lamda*Sigma) @ Y``. Returns ``(D,)``."""
        return self._k_row(s) @ self._Kinv @ self._Y

    def predict_mean_var(self, s):
        """eq.21 mean + eq.26 covariance. Returns ``(mu (D,), Sigma (D, D))``."""
        if self._Kinv2 is None:
            self._build_var()
        N = len(self.ref)
        k = self._k_row(s)
        k0 = self.block_fn(s, s)
        mu = k @ self._Kinv @ self._Y
        sigma = N / self.lamda2 * (k0 - k @ self._Kinv2 @ k.T)
        return mu, sigma

    def predict_traj(self, inputs) -> np.ndarray:
        """Mean for a sequence of inputs. Returns ``(D, len(inputs))``."""
        return np.stack([self.predict_mean(s) for s in inputs], axis=1)

    # ------------------------------------------------------------ via-points
    def insert_point(self, s, mu, sigma, tol: float = 5e-4) -> None:
        """Port of ``kmp_insertPoint.m``: replace the nearest existing input
        within ``tol`` (scalar distance) or append. Invalidates the cached inverses."""
        mu = np.asarray(mu, dtype=float).reshape(self.D)
        sigma = np.asarray(sigma, dtype=float).reshape(self.D, self.D)
        for p in self.ref:
            if abs(float(np.asarray(p["s"]) - np.asarray(s))) < tol:
                p["s"], p["mu"], p["sigma"] = s, mu, sigma
                break
        else:
            self.ref.append(dict(s=s, mu=mu, sigma=sigma))
        self._Kinv = self._Kinv2 = None  # stale until refit

    def refit(self, with_var: bool = False) -> "KMP":
        """Rebuild inverses after :meth:`insert_point` edits."""
        self._build()
        if with_var:
            self._build_var()
        return self
