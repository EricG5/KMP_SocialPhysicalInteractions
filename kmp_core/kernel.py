"""KMP kernels.

Two kernels live here, used at different stages:

* ``kernel_extend`` — the *time + velocity-derivative* kernel from Huang's
  ``kernel_extend.m``. Each block is ``2*dim x 2*dim`` and couples position with
  its time derivative. This is ONLY used to reproduce the letter-G demo
  (``demo_KMP01.m``) for port validation — see CLAUDE.md Stage 0.

* ``gaussian_block`` — a plain Gaussian kernel over a *generic* input ``s`` with
  output block ``k(s_i, s_j) * I_O``. This is the kernel the actual experiment
  uses (CLAUDE.md Invariant 7: "the kernel's job is smoothness"; DEVELOPMENT_PLAN
  Stage 0 step 1: NOT the velocity-derivative kernel). The experiment input is a
  hand pose, not time, and there is no derivative channel.

Both return a ``D x D`` numpy block so they are interchangeable inside the KMP
core (``kmp.py``), which is kernel-agnostic.
"""

from __future__ import annotations

import numpy as np


def kernel_extend(ta: float, tb: float, h: float, dim: int) -> np.ndarray:
    """Port of ``kernel_extend.m`` (Huang).

    Builds the ``2*dim x 2*dim`` block that couples ``dim`` positions with their
    ``dim`` time-derivatives, via finite differences of the scalar Gaussian
    ``k(ta, tb) = exp(-h (ta-tb)^2)`` with step ``dt = 0.001`` (matches MATLAB).

    Parameters mirror the MATLAB signature exactly; ``ta``/``tb`` are scalar
    inputs (time).
    """
    dt = 0.001
    tadt = ta + dt
    tbdt = tb + dt

    kt_t = np.exp(-h * (ta - tb) * (ta - tb))  # k(ta, tb)

    kt_dt_temp = np.exp(-h * (ta - tbdt) * (ta - tbdt))  # k(ta, tb+dt)
    kt_dt = (kt_dt_temp - kt_t) / dt  # d/dtb

    kdt_t_temp = np.exp(-h * (tadt - tb) * (tadt - tb))  # k(ta+dt, tb)
    kdt_t = (kdt_t_temp - kt_t) / dt  # d/dta

    kdt_dt_temp = np.exp(-h * (tadt - tbdt) * (tadt - tbdt))  # k(ta+dt, tb+dt)
    kdt_dt = (kdt_dt_temp - kt_dt_temp - kdt_t_temp + kt_t) / dt / dt  # d2/dta dtb

    K = np.zeros((2 * dim, 2 * dim))
    for i in range(dim):
        K[i, i] = kt_t
        K[i, i + dim] = kt_dt
        K[i + dim, i] = kdt_t
        K[i + dim, i + dim] = kdt_dt
    return K


def gaussian_block(sa, sb, h: float, out_dim: int) -> np.ndarray:
    """Plain Gaussian kernel over a generic input, as an ``out_dim x out_dim`` block.

    ``k(sa, sb) = exp(-h ||sa - sb||^2)`` and the block is ``k * I_O``. ``sa``,
    ``sb`` may be scalars or vectors (the experiment input is a hand pose).
    This is the kernel the cross-user experiment uses (NOT ``kernel_extend``).
    """
    sa = np.atleast_1d(np.asarray(sa, dtype=float))
    sb = np.atleast_1d(np.asarray(sb, dtype=float))
    d2 = float(np.dot(sa - sb, sa - sb))
    return np.exp(-h * d2) * np.eye(out_dim)
