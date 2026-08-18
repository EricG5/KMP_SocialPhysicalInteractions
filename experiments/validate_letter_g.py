"""Stage 0 port-validation oracle (CLAUDE.md Stage 0 gate).

Reproduces ``demo_KMP01.m`` (letter-G) with the ported Python core and checks
correctness. The literal gate is "overlay vs MATLAB/octave output", but octave
is not available in this environment, so we validate against the demo's
*intrinsic, octave-free* oracles, which are sufficient to trust the port:

  1. Via-point adaptation (PRIMARY): after inserting the 4 via-points published
     in demo_KMP01.m with tiny variance (1e-6), the KMP mean must pass through
     each via-point at its via-time to high precision. This exercises the full
     eq.21 mean path with the exact reference numbers from the demo.
  2. GMR consistency: with no via-points, the KMP mean tracks the GMR reference
     it was trained on (regularised, so close but not identical) — confirms the
     kernel-ridge mean and the GMM/GMR front-end agree.

Run: ``python3 -m experiments.validate_letter_g`` from the workspace root.
Writes an overlay plot to ``notes/letter_g_validation.png``.
"""

from __future__ import annotations

import os

import numpy as np
import scipy.io as sio

from kmp_core.gmm_gmr import init_gmm_time_based, em_gmm, gmr
from kmp_core.kernel import kernel_extend
from kmp_core.kmp import KMP

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GMAT = os.path.join(ROOT, "robInfLib-matlab", "2Dletters", "G.mat")
PLOT_OUT = os.path.join(ROOT, "notes", "letter_g_validation.png")

# ---- demo constants (verbatim from demo_KMP01.m) -----------------------------
DEMO_NUM = 5
DEMO_DT = 0.01
DIM = 2
NB_STATES = 8
MODEL_DT = 0.005
LAMDA = 1.0
KH = 6.0

# via-points: format [px py vx vy], times in seconds (demo_KMP01.m lines 78-87)
VIA_TIME = [MODEL_DT, 0.25, 1.2, 2.0]
VIA_POINT = [
    np.array([8.0, 10.0, -50.0, 0.0]),
    np.array([-1.0, 6.0, -25.0, -40.0]),
    np.array([8.0, -4.0, 30.0, 10.0]),
    np.array([-3.0, 1.0, -10.0, 3.0]),
]
VIA_VAR = 1e-6 * np.eye(4)


def build_demo_data():
    """Replicate the Data matrix [t; x; y; vx; vy] of demo_KMP01.m."""
    mat = sio.loadmat(GMAT)
    demos = mat["demos"][0]
    unwrap = lambda i: np.asarray(demos[i]["pos"])[0, 0]  # struct field is (1,1) object
    demo_len = unwrap(0).shape[1]
    cols = []
    for i in range(DEMO_NUM):
        pos = unwrap(i)[:DIM, :]  # (2, L)
        t = (np.arange(1, demo_len + 1) * DEMO_DT)
        vel = np.gradient(pos, axis=1) / DEMO_DT     # MATLAB gradient()/demo_dt
        cols.append(np.vstack([t, pos, vel]))        # (5, L)
    return np.hstack(cols), demo_len


def reference_trajectory(Data, demo_len):
    """GMM + GMR -> reference distribution {(t_i, mu_i, Sigma_i)}."""
    demo_dura = demo_len * DEMO_DT
    nb_data = int(round(demo_dura / MODEL_DT))
    model = init_gmm_time_based(Data, NB_STATES)
    model = em_gmm(Data, model)
    t_query = np.arange(1, nb_data + 1) * MODEL_DT
    DataOut, SigmaOut = gmr(model, t_query, in_idx=[0], out_idx=[1, 2, 3, 4])
    ref = [dict(s=float(t_query[i]), mu=DataOut[:, i], sigma=SigmaOut[:, :, i])
           for i in range(nb_data)]
    return ref, DataOut, t_query


def main() -> int:
    Data, demo_len = build_demo_data()
    ref, gmr_out, t_query = reference_trajectory(Data, demo_len)

    block = lambda sa, sb: kernel_extend(float(sa), float(sb), KH, DIM)  # noqa: E731

    # --- KMP without via-points: consistency with GMR -------------------------
    kmp_plain = KMP(block, out_dim=2 * DIM, lamda=LAMDA).fit(ref)
    pred_plain = kmp_plain.predict_traj(t_query)            # (4, T)
    gmr_dev = np.linalg.norm(pred_plain[:DIM] - gmr_out[:DIM], axis=0)
    max_gmr_dev = float(gmr_dev.max())

    # --- KMP with the demo's via-points: adaptation accuracy ------------------
    kmp = KMP(block, out_dim=2 * DIM, lamda=LAMDA).fit(ref)
    for vt, vp in zip(VIA_TIME, VIA_POINT):
        kmp.insert_point(vt, vp, VIA_VAR)
    kmp.refit()
    pred = kmp.predict_traj(t_query)

    print("=== Stage 0 letter-G port validation ===")
    print(f"  reference points (GMR): {len(ref)}   block: kernel_extend (4x4)")
    print(f"  [check 2] max KMP(no via) vs GMR position deviation: {max_gmr_dev:.4f} cm")

    via_pos_err, via_vel_err = [], []
    print("  [check 1] via-point adaptation (pos / vel error at each via-time):")
    for vt, vp in zip(VIA_TIME, VIA_POINT):
        mu = kmp.predict_mean(vt)
        pe = float(np.linalg.norm(mu[:DIM] - vp[:DIM]))
        ve = float(np.linalg.norm(mu[DIM:] - vp[DIM:]))
        via_pos_err.append(pe)
        via_vel_err.append(ve)
        print(f"    t={vt:<6}  pos_err={pe:.3e} cm   vel_err={ve:.3e} cm/s")

    max_via_pos = max(via_pos_err)
    max_via_vel = max(via_vel_err)

    # Tolerances: via_var=1e-6 => near-interpolation. Position is the binding
    # check (CLAUDE.md). Generous bounds that still catch a broken port.
    POS_TOL, VEL_TOL, GMR_TOL = 1e-2, 1.0, 3.0
    ok = (max_via_pos < POS_TOL) and (max_via_vel < VEL_TOL) and (max_gmr_dev < GMR_TOL)

    _save_plot(gmr_out, pred_plain, pred)

    print(f"\n  max via pos err {max_via_pos:.3e} cm (tol {POS_TOL}) | "
          f"max via vel err {max_via_vel:.3e} (tol {VEL_TOL}) | "
          f"max GMR dev {max_gmr_dev:.3f} (tol {GMR_TOL})")
    print(f"  overlay plot -> {os.path.relpath(PLOT_OUT, ROOT)}")
    print("\nRESULT:", "PASS — port validated" if ok else "FAIL — port suspect")
    return 0 if ok else 1


def _save_plot(gmr_out, pred_plain, pred):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(5, 5))
    ax.plot(gmr_out[0], gmr_out[1], "--", color="0.5", lw=1.5, label="GMR ref")
    ax.plot(pred_plain[0], pred_plain[1], color="tab:green", lw=1.5,
            label="KMP (no via)")
    ax.plot(pred[0], pred[1], color="tab:orange", lw=2, label="KMP (+via)")
    for vp in VIA_POINT:
        ax.plot(vp[0], vp[1], "o", color="purple", ms=9, mfc="none")
    ax.set_aspect("equal")
    ax.set_xlabel("x [cm]"); ax.set_ylabel("y [cm]")
    ax.set_title("Letter-G: GMR vs KMP (Stage 0 port validation)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(PLOT_OUT, dpi=120)
    plt.close(fig)


if __name__ == "__main__":
    raise SystemExit(main())
