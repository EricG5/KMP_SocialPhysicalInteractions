"""Stage 1 self-test — verifies the scorer/LOO mechanics on synthetic data.

No real data needed: constructs (12, T) arrays with known errors and checks the
metric definitions, including the two properties that matter for the verdict —
position reproduces eBIP's RMS definition, and orientation is roll-free (Invariant
6). Run: ``python3 -m experiments.validate_eval``.
"""

from __future__ import annotations

import numpy as np
from scipy.spatial.transform import Rotation as R

from eval.score import score_prediction, axis_direction_error_deg
from eval.loo import run_loo, run_cross_session

TOL = 1e-9


def _check(name, ok):
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    return ok


def main() -> int:
    rng = np.random.default_rng(0)
    T = 50
    ok = True

    # --- exact-match → zero error --------------------------------------------
    true = rng.standard_normal((12, T))
    s = score_prediction(true, true)
    # arccos near dot=1 loses ~1e-3° of precision — inherent to the S² axis metric,
    # so position must be exactly 0 but orientation only near-0.
    ok &= _check("pred==true → 0 pos, ~0 orient",
                 abs(s["pos_rmse_mm"]) < TOL and abs(s["orient_deg_mean"]) < 1e-3)

    # --- known position offset → eBIP RMS definition -------------------------
    d = 0.01  # 10 mm on x only
    pred = true.copy(); pred[0] += d
    s = score_prediction(pred, true)
    expected = np.sqrt((d ** 2) / 3.0) * 1000.0  # one of three axes offset, over step×axis
    ok &= _check(f"10mm x-offset → pos_rmse_mm={s['pos_rmse_mm']:.4f} (expect {expected:.4f})",
                 abs(s["pos_rmse_mm"] - expected) < 1e-6)
    ok &= _check("per-step euclidean = 10 mm everywhere",
                 np.allclose(s["per_step_pos_err_mm"], d * 1000.0))

    # --- orientation: tilt of body-z by θ about x → axis error = θ ------------
    theta = np.radians(15.0)
    true_o = np.zeros((12, T))                     # identity rotation → body-z = +z
    pred_o = np.zeros((12, T))
    pred_o[3:6] = (R.from_rotvec([theta, 0, 0]).as_rotvec())[:, None]  # rotate about x
    err = axis_direction_error_deg(pred_o[3:6].T, true_o[3:6].T)
    ok &= _check(f"15° x-tilt → axis error {err[0]:.4f}° (expect 15)", abs(err[0] - 15.0) < 1e-6)

    # --- roll about body-z is FREE: axis error ≈ 0 (Invariant 6) -------------
    pred_roll = np.zeros((12, T))
    pred_roll[3:6] = (R.from_rotvec([0, 0, np.radians(40.0)]).as_rotvec())[:, None]
    err_roll = axis_direction_error_deg(pred_roll[3:6].T, true_o[3:6].T)
    ok &= _check(f"40° roll about body-z → axis error {err_roll[0]:.2e}° (≈0, free DoF)",
                 err_roll[0] < 1e-6)

    # --- LOO harness mechanics: perfect predictor → 0 aggregate --------------
    demos = [rng.standard_normal((12, 30 + i)) for i in range(4)]
    perfect = lambda train, test, idx: test  # noqa: E731
    agg = run_loo(demos, perfect, verbose=False)
    ok &= _check("LOO perfect predictor → 0 pos_rmse, n=4",
                 agg["n"] == 4 and agg["pos_rmse_mm"] < TOL)

    # --- cross-session harness: constant offset predictor --------------------
    train = [rng.standard_normal((12, 20)) for _ in range(3)]
    test = [rng.standard_normal((12, 25)) for _ in range(2)]
    off = lambda tr, te, idx: te + np.concatenate([np.full((3, te.shape[1]), 0.005),  # 5mm xyz
                                                   np.zeros((9, te.shape[1]))])  # noqa: E731
    agg_x = run_cross_session(train, test, off, verbose=False)
    expect_x = np.sqrt(np.mean((0.005 ** 2) * np.ones(3))) * 1000.0  # 5mm each axis
    ok &= _check(f"cross-session 5mm/axis → pos_rmse_mm≈{agg_x['pos_rmse_mm']:.3f} (expect {expect_x:.3f})",
                 abs(agg_x["pos_rmse_mm"] - expect_x) < 1e-6)

    print("\nRESULT:", "PASS — eval adapter validated" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
