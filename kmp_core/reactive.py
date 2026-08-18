"""Reactive KMP front-end (the experiment's actual model, not the time demo).

The cross-user bet is on FRAMING (Invariant 7): the KMP conditions on the live
**hand pose** rather than on time, so the prediction reacts to what the receiver
does and queries stay in-support via the hand location. The kernel is the generic
Gaussian (``gaussian_block``) over hand-pose distance — its only job is smoothness.

Pipeline:

1. ``phase_gmr_reference`` — pool every training timestep as a joint vector
   ``[phase | input(hand) | output(baton)]``, fit a GMM (phase-based init + EM),
   and run GMR over a phase grid. This yields an *ordered, denoised* reference
   ``{(s_n = hand_pose_n, mu_n = baton_n, Sigma_n = output cov)}``. Phase is used
   ONLY to build a clean ordered reference; the KMP itself never sees phase.
2. ``fit_reactive_kmp`` — a :class:`~kmp_core.kmp.KMP` with a Gaussian kernel over
   the input (hand) distance. The reference *support* is the training hand
   manifold; a test hand pose off that manifold extrapolates smoothly (flagged by
   the predicted covariance) — the §7.2 position-predictability claim.
3. ``predict_demo`` — query the fitted KMP at each timestep of a test demo's hand
   pose, returning the predicted ``(O, T)`` output trajectory.

``input_fn``/``target_fn`` come from ``frames.handrel`` (the variant adapters), so
the same machinery runs both Variant A (absolute baton) and Variant B (hand-rel).
"""

from __future__ import annotations

from typing import Callable

import numpy as np

from .gmm_gmr import init_gmm_time_based, em_gmm, gmr
from .kernel import gaussian_block
from .kmp import KMP


def phase_gmr_reference(train_demos: list[np.ndarray],
                        input_fn: Callable[[np.ndarray], np.ndarray],
                        target_fn: Callable[[np.ndarray], np.ndarray],
                        n_states: int = 8, n_ref: int = 100):
    """Build the KMP reference ``{(s_n, mu_n, Sigma_n)}`` via a phase-conditioned GMR.

    Returns ``(ref, info)`` where ``ref`` is a list of dicts
    ``{"s": hand_pose (I,), "mu": baton (O,), "sigma": (O, O)}`` and ``info``
    carries the input/output dims and the reference input array (for kh heuristics
    and the distance-to-support analysis).
    """
    I = input_fn(train_demos[0]).shape[0]
    O = target_fn(train_demos[0]).shape[0]

    cols = []
    for d in train_demos:
        s_in = input_fn(d)                       # (I, T)
        s_out = target_fn(d)                     # (O, T)
        T = d.shape[1]
        phase = np.linspace(0.0, 1.0, T)
        cols.append(np.vstack([phase, s_in, s_out]))  # (1+I+O, T)
    Data = np.hstack(cols)                        # (1+I+O, Ntot)

    model = init_gmm_time_based(Data, n_states)
    model = em_gmm(Data, model)

    phase_grid = np.linspace(0.0, 1.0, n_ref)
    out_idx = list(range(1, 1 + I + O))
    DataOut, SigmaOut = gmr(model, phase_grid, in_idx=[0], out_idx=out_idx)

    in_mean = DataOut[:I]                         # (I, n_ref) reference hand poses
    out_mean = DataOut[I:]                        # (O, n_ref) reference batons
    out_cov = SigmaOut[I:, I:]                    # (O, O, n_ref) output covariance

    ref = [dict(s=in_mean[:, n].copy(), mu=out_mean[:, n].copy(),
                sigma=out_cov[:, :, n].copy()) for n in range(n_ref)]
    info = dict(I=I, O=O, ref_inputs=in_mean, n_states=n_states, n_ref=n_ref)
    return ref, info


def _init_gmm_ordered(Data: np.ndarray, order: np.ndarray, nb_states: int,
                      diag_reg: float = 1e-8) -> dict:
    """Like ``init_gmm_time_based`` but bins by an *external* order vector.

    Lets the GMM be fit over a joint ``[input | output]`` with **no phase row**
    (so GMR can condition on the input), while still seeding clusters along the
    reach progression.
    """
    nb_var = Data.shape[0]
    sep = np.linspace(order.min(), order.max(), nb_states + 1)
    Priors = np.zeros(nb_states)
    Mu = np.zeros((nb_var, nb_states))
    Sigma = np.zeros((nb_var, nb_var, nb_states))
    for i in range(nb_states):
        hi = order <= sep[i + 1] if i == nb_states - 1 else order < sep[i + 1]
        idx = np.where((order >= sep[i]) & hi)[0]
        Priors[i] = len(idx)
        Mu[:, i] = Data[:, idx].mean(axis=1)
        Sigma[:, :, i] = np.cov(Data[:, idx]) + np.eye(nb_var) * diag_reg
    Priors = Priors / Priors.sum()
    return {"nb_states": nb_states, "Priors": Priors, "Mu": Mu, "Sigma": Sigma}


def correspondence_gmr_reference(train_demos: list[np.ndarray],
                                 input_fn: Callable[[np.ndarray], np.ndarray],
                                 target_fn: Callable[[np.ndarray], np.ndarray],
                                 n_states: int = 8, n_ref: int = 100):
    """Build the KMP reference from pooled **instantaneous correspondences** (NO phase).

    For datasets that are instantaneous ``input → output`` correspondences rather
    than phase-alignable trajectories (the HR deployment dataset, CLAUDE.md
    2026-07-02). Pools every training step as ``[input | output]``, fits a GMM on
    that joint, and runs GMR conditioned on the INPUT at reference inputs
    subsampled from the **real training input manifold**. The reference support is
    therefore the actual hand manifold, so reactive queries stay in-support.

    Contrast :func:`phase_gmr_reference`, which averages across demos at matched
    phase — right for stereotyped BH trajectories, but on reactive correspondence
    data it *shrinks* the input support and off-support queries collapse toward
    zero.
    """
    I = input_fn(train_demos[0]).shape[0]
    O = target_fn(train_demos[0]).shape[0]

    ins, outs, order = [], [], []
    for d in train_demos:
        ins.append(input_fn(d))                          # (I, T)
        outs.append(target_fn(d))                        # (O, T)
        order.append(np.linspace(0.0, 1.0, d.shape[1]))  # per-demo progression (init only)
    Xin = np.hstack(ins)                                 # (I, Ntot)
    Xout = np.hstack(outs)                               # (O, Ntot)
    order = np.hstack(order)
    Data = np.vstack([Xin, Xout])                        # (I+O, Ntot) joint, no phase row

    model = _init_gmm_ordered(Data, order, n_states)
    model = em_gmm(Data, model)

    idx = np.linspace(0, Data.shape[1] - 1, n_ref).round().astype(int)
    ref_in = Xin[:, idx]                                 # (I, n_ref) real input poses
    in_idx = list(range(I))
    out_idx = list(range(I, I + O))
    out_mean, out_cov = gmr(model, ref_in, in_idx=in_idx, out_idx=out_idx)

    ref = [dict(s=ref_in[:, n].copy(), mu=out_mean[:, n].copy(),
                sigma=out_cov[:, :, n].copy()) for n in range(n_ref)]
    info = dict(I=I, O=O, ref_inputs=ref_in, n_states=n_states, n_ref=n_ref)
    return ref, info


def kh_from_inputs(ref_inputs: np.ndarray, scale: float = 1.0) -> float:
    """RBF median heuristic: ``kh = scale / median(pairwise sq-dist)``.

    ``ref_inputs`` is ``(I, N)``. The bandwidth is set from the *overall* spread of
    the reference inputs (the reach extent), so a query between reference points
    gets meaningful weight from several neighbours. (Using local step spacing
    instead makes kh huge and collapses the ridge-regression mean toward zero.)
    """
    X = np.asarray(ref_inputs, dtype=float).T          # (N, I)
    sq = np.sum((X[:, None, :] - X[None, :, :]) ** 2, axis=-1)
    upper = sq[np.triu_indices(X.shape[0], k=1)]
    med = float(np.median(upper[upper > 0])) if np.any(upper > 0) else 1.0
    return scale / med


def fit_reactive_kmp(train_demos, input_fn, target_fn, *, n_states=8, n_ref=100,
                     kh=None, kh_scale=1.0, lamda=1.0, lamda2=1.0, with_var=False,
                     ref_builder=phase_gmr_reference):
    """Fit a reactive KMP on training demos. Returns ``(kmp, info)``.

    ``kh`` may be given explicitly; otherwise it is set from the reference input
    spacing via :func:`kh_from_inputs` (``info["kh"]`` records the value used).
    ``ref_builder`` selects the reference construction — the default phase-GMR for
    the stereotyped BH trajectories, or :func:`correspondence_gmr_reference` for
    the instantaneous HR correspondence data.
    """
    ref, info = ref_builder(train_demos, input_fn, target_fn,
                            n_states=n_states, n_ref=n_ref)
    if kh is None:
        kh = kh_from_inputs(info["ref_inputs"], scale=kh_scale)
    O = info["O"]
    block = lambda a, b: gaussian_block(a, b, kh, O)  # noqa: E731
    kmp = KMP(block, out_dim=O, lamda=lamda, lamda2=lamda2).fit(ref, with_var=with_var)
    info["kh"] = kh
    return kmp, info


def predict_demo(kmp: KMP, test_demo: np.ndarray, input_fn) -> np.ndarray:
    """Reactively predict the output ``(O, T)`` for a test demo's hand-pose sequence."""
    s_in = input_fn(test_demo)                   # (I, T)
    return kmp.predict_traj([s_in[:, t] for t in range(s_in.shape[1])])
