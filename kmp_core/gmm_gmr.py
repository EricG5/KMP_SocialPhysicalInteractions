"""GMM/GMR front-end (Calinon PbDlib), ported from MATLAB.

Produces the reference distribution ``{(s_n, mu_n, Sigma_n)}`` that the KMP
conditions on. Ports of ``gaussPDF.m``, ``init_GMM_timeBased.m``, ``EM_GMM.m``,
``GMR.m``.

Conventions follow the MATLAB exactly:
* ``Data`` is ``D x N`` (variables x datapoints).
* A model is a dict with ``nb_states`` (int), ``Priors`` (K,), ``Mu`` (D, K),
  ``Sigma`` (D, D, K).
* Index arrays passed to :func:`gmr` are **0-based** here (MATLAB ``in``/``out``
  minus 1).
"""

from __future__ import annotations

import numpy as np

_REALMIN = np.finfo(float).tiny


def training_variance(Data):
    """Training-axis variance; constant axes require an explicit scale policy."""
    v = np.var(Data, axis=1)
    if not np.all(np.isfinite(v)) or np.any(v <= 0):
        raise ValueError("Relative regularization requires finite nonconstant axes")
    return v


def gauss_pdf(Data: np.ndarray, Mu: np.ndarray, Sigma: np.ndarray) -> np.ndarray:
    """Port of ``gaussPDF.m``. ``Data`` is ``D x N``; returns ``(N,)`` likelihoods."""
    Data = np.atleast_2d(Data)
    nb_var = Data.shape[0]
    Mu = np.asarray(Mu, dtype=float).reshape(nb_var)
    diff = Data.T - Mu  # (N, D)
    # (diff / Sigma) .* diff, summed over D  ==  Mahalanobis quadratic form
    prob = np.sum((diff @ np.linalg.inv(Sigma)) * diff, axis=1)  # (N,)
    denom = np.sqrt((2 * np.pi) ** nb_var * np.abs(np.linalg.det(Sigma)) + _REALMIN)
    return np.exp(-0.5 * prob) / denom


def init_gmm_time_based(Data: np.ndarray, nb_states: int,
                        diag_reg: float = 1e-8) -> dict:
    """Port of ``init_GMM_timeBased.m``: split row 0 (time) into equal bins."""
    nb_var, _ = Data.shape
    t = Data[0, :]
    sep = np.linspace(t.min(), t.max(), nb_states + 1)

    Priors = np.zeros(nb_states)
    Mu = np.zeros((nb_var, nb_states))
    Sigma = np.zeros((nb_var, nb_var, nb_states))
    for i in range(nb_states):
        if i == nb_states - 1:
            # MATLAB uses [sep(i), sep(i+1)) so the max point falls in no bin;
            # mirror that exactly (strict upper bound) for parity.
            idx = np.where((t >= sep[i]) & (t < sep[i + 1]))[0]
        else:
            idx = np.where((t >= sep[i]) & (t < sep[i + 1]))[0]
        Priors[i] = len(idx)
        Mu[:, i] = np.mean(Data[:, idx], axis=1)
        # cov with N-1 normalisation to match MATLAB cov()
        Sigma[:, :, i] = np.cov(Data[:, idx]) + np.eye(nb_var) * diag_reg
    Priors = Priors / Priors.sum()
    return {"nb_states": nb_states, "Priors": Priors, "Mu": Mu, "Sigma": Sigma}


def em_gmm(Data: np.ndarray, model: dict, nb_min: int = 5, nb_max: int = 100,
           max_diff_ll: float = 1e-4, diag_reg: float = 1e-4, *, variance_scale=None) -> dict:
    """Update priors/mu/sigma in place, preserving MATLAB defaults.

    With ``variance_scale``, diag_reg is a fraction of per-axis training
    variance, also retained for GMR output regularization. The initializer
    must use that same scale. This is opt-in: existing fitted configurations
    and MATLAB parity retain absolute regularization.
    """
    if variance_scale is not None:
        variance_scale = np.asarray(variance_scale, dtype=float)
        if (variance_scale.shape != (Data.shape[0],)
                or not np.all(np.isfinite(variance_scale))
                or np.any(variance_scale <= 0)):
            raise ValueError("variance_scale must be a positive finite vector, one per axis")
        diag_reg = diag_reg * variance_scale
        model["variance_scale"] = variance_scale.copy()
    nb_data = Data.shape[1]
    nb_states = model["nb_states"]
    nb_var = Data.shape[0]
    ll_prev = None
    for it in range(nb_max):
        # E-step
        L = np.zeros((nb_states, nb_data))
        for i in range(nb_states):
            L[i, :] = model["Priors"][i] * gauss_pdf(Data, model["Mu"][:, i],
                                                      model["Sigma"][:, :, i])
        GAMMA = L / (L.sum(axis=0, keepdims=True) + _REALMIN)
        GAMMA2 = GAMMA / GAMMA.sum(axis=1, keepdims=True)

        # M-step
        for i in range(nb_states):
            model["Priors"][i] = GAMMA[i, :].sum() / nb_data
            model["Mu"][:, i] = Data @ GAMMA2[i, :]
            data_tmp = Data - model["Mu"][:, i][:, None]
            model["Sigma"][:, :, i] = (
                (data_tmp * GAMMA2[i, :]) @ data_tmp.T + np.eye(nb_var) * diag_reg
            )

        ll = np.sum(np.log(L.sum(axis=0) + _REALMIN)) / nb_data
        if it > nb_min and ll_prev is not None and (ll - ll_prev) < max_diff_ll:
            break
        ll_prev = ll
    return model


def gmr(model: dict, DataIn: np.ndarray, in_idx, out_idx,
        diag_reg: float = 1e-8):
    """Port of ``GMR.m``. ``in_idx``/``out_idx`` are 0-based index arrays.

    Returns ``(expData (Vo, T), expSigma (Vo, Vo, T))``. When EM stored
    ``variance_scale``, the output diagonal regularizer uses that training
    variance (never query variance); otherwise MATLAB absolute units apply.
    """
    in_idx = np.atleast_1d(np.asarray(in_idx, dtype=int))
    out_idx = np.atleast_1d(np.asarray(out_idx, dtype=int))
    DataIn = np.atleast_2d(DataIn)
    if DataIn.shape[0] != len(in_idx):
        DataIn = DataIn.reshape(len(in_idx), -1)
    nb_data = DataIn.shape[1]
    nb_states = model["nb_states"]
    nb_var_out = len(out_idx)
    if "variance_scale" in model:
        diag_reg = diag_reg * model["variance_scale"][out_idx]

    exp_data = np.zeros((nb_var_out, nb_data))
    exp_sigma = np.zeros((nb_var_out, nb_var_out, nb_data))
    Mu, Sigma, Priors = model["Mu"], model["Sigma"], model["Priors"]

    for tt in range(nb_data):
        # activation weights
        # pass the input as a (Vin, 1) column so gauss_pdf reads it as ONE
        # datapoint of dim Vin (not Vin points of dim 1 — matters when Vin > 1).
        H = np.array([Priors[i] * gauss_pdf(DataIn[:, tt:tt + 1], Mu[in_idx, i],
                                            Sigma[np.ix_(in_idx, in_idx, [i])][:, :, 0])[0]
                      for i in range(nb_states)])
        H = H / (H.sum() + _REALMIN)

        mu_tmp = np.zeros((nb_var_out, nb_states))
        for i in range(nb_states):
            sig_oi = Sigma[np.ix_(out_idx, in_idx, [i])][:, :, 0]
            sig_ii = Sigma[np.ix_(in_idx, in_idx, [i])][:, :, 0]
            mu_tmp[:, i] = (Mu[out_idx, i]
                            + sig_oi @ np.linalg.solve(sig_ii, DataIn[:, tt] - Mu[in_idx, i]))
            exp_data[:, tt] += H[i] * mu_tmp[:, i]
        for i in range(nb_states):
            sig_oo = Sigma[np.ix_(out_idx, out_idx, [i])][:, :, 0]
            sig_oi = Sigma[np.ix_(out_idx, in_idx, [i])][:, :, 0]
            sig_ii = Sigma[np.ix_(in_idx, in_idx, [i])][:, :, 0]
            sig_io = Sigma[np.ix_(in_idx, out_idx, [i])][:, :, 0]
            sigma_tmp = sig_oo - sig_oi @ np.linalg.solve(sig_ii, sig_io)
            exp_sigma[:, :, tt] += H[i] * (sigma_tmp + np.outer(mu_tmp[:, i], mu_tmp[:, i]))
        exp_sigma[:, :, tt] += (-np.outer(exp_data[:, tt], exp_data[:, tt])
                                + np.eye(nb_var_out) * diag_reg)
    return exp_data, exp_sigma
