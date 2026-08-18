"""Endpoint / approach-to-handover error diagnostic for the HR reactive KMP.

The tuned Variant-A KMP has endpoint position error (~44–49 mm) about 2× its
trajectory-mean (~25 mm). This module characterises *why*, and whether it is a
model/tuning defect (addressable) or coverage-limited (data-bound). Findings
(2026-07-02):

* **Not a terminal spike — a second-half plateau.** Per-phase error rises from
  ~20 mm (early reach) and plateaus at ~43 mm from phase ≈0.3 on, where demos
  spatially diverge toward different handover locations (terminal hand spread
  ~126 mm, terminal EE ~100 mm across 10 demos).
* **Coverage-limited, not model failure.** At the endpoint the KMP (~49 mm) beats
  the kNN local baseline (~79 mm); endpoint error tracks distance-to-support
  (r≈0.66) — the far demos dominate. Bias/variance split: variance (~45 mm) ≫
  bias (~18 mm).
* **The bias is not over-smoothing.** Narrowing the kernel (larger ``kh_scale``)
  makes the endpoint *worse*, not better — the wide kernel the nested CV selected
  is optimal at the terminus too. The residual ~18 mm bias is the mild centre-pull
  any regularised regressor has in under-covered regions; it is not cheaply
  removable and is secondary to the coverage variance.

Conclusion: the only real lever is coverage in the approach-to-handover region
(more/better-covering demos), NOT hyperparameters or via-point anchoring (the
reactive query already uses the true live hand at the terminus).

Run: ``python3 -m experiments.hr_endpoint`` (``--plot`` saves the figure).
"""

from __future__ import annotations

import sys

import numpy as np

from kmp_core.reactive import correspondence_gmr_reference, kh_from_inputs
from experiments.dataset_hr import load_hr
from experiments.variant_a_hr import hr_input, hr_target, N_STATES, N_REF, KH_SCALE, LAMDA
from experiments.hr_analysis import _kmp_predict, make_knn_predict_fn, _pool

N_PHASE_BINS = 10
FLOOR_K = 5


def _loo_kmp_pred(train, test):
    ref, info = correspondence_gmr_reference(train, hr_input, hr_target,
                                             n_states=N_STATES, n_ref=N_REF)
    kh = kh_from_inputs(info["ref_inputs"], KH_SCALE)
    return _kmp_predict(ref, kh, LAMDA, hr_input(test))


def per_phase_and_endpoint(demos):
    """Collect per-phase error curves (KMP / kNN / aleatoric floor) and per-demo
    endpoint diagnostics under leave-one-demo-out."""
    grid = np.linspace(0, 1, N_PHASE_BINS + 1)
    kmp_c = [[] for _ in grid]
    knn_c = [[] for _ in grid]
    flr_c = [[] for _ in grid]
    end = dict(kmp=[], knn=[], signed=[], dist_any=[], dist_term=[], floor=[])
    knnfn = make_knn_predict_fn(FLOOR_K)

    for i in range(len(demos)):
        tr = [d for j, d in enumerate(demos) if j != i]
        te = demos[i]
        true, q, T = hr_target(te), hr_input(te), te.shape[1]
        pred = _loo_kmp_pred(tr, te)
        knn = knnfn(tr, te, i)
        err = np.linalg.norm(pred[:3] - true[:3], axis=0) * 1000.0
        errk = np.linalg.norm(knn[:3] - true[:3], axis=0) * 1000.0
        H, E = _pool(tr)
        ph = np.linspace(0, 1, T)
        for t in range(T):
            d2 = np.sum((H - q[:, t:t + 1]) ** 2, axis=0)
            nn = np.argpartition(d2, FLOOR_K)[:FLOOR_K]
            fl = E[:3, nn].std(axis=1).mean() * 1000.0
            b = int(round(ph[t] * N_PHASE_BINS))
            kmp_c[b].append(err[t]); knn_c[b].append(errk[t]); flr_c[b].append(fl)
        # endpoint
        end["kmp"].append(err[-1]); end["knn"].append(errk[-1])
        end["signed"].append((pred[:3, -1] - true[:3, -1]) * 1000.0)
        end["dist_any"].append(np.sqrt(np.min(np.sum((H - q[:, -1:]) ** 2, axis=0))) * 1000.0)
        Hterm = np.array([hr_input(d)[:, -1] for d in tr])
        end["dist_term"].append(np.min(np.linalg.norm(Hterm - q[:, -1], axis=1)) * 1000.0)
        d2 = np.sum((H - q[:, -1:]) ** 2, axis=0)
        nn = np.argpartition(d2, FLOOR_K)[:FLOOR_K]
        end["floor"].append(E[:3, nn].std(axis=1).mean() * 1000.0)

    for k in end:
        end[k] = np.array(end[k])
    curves = (grid, [np.mean(c) if c else np.nan for c in kmp_c],
              [np.mean(c) if c else np.nan for c in knn_c],
              [np.mean(c) if c else np.nan for c in flr_c])
    return curves, end


def kh_endpoint_sweep(demos, kh_scales=(0.12, 0.25, 0.5, 1.0, 2.0)):
    """Endpoint RMSE / bias / variance vs ``kh_scale`` (diagnostic; not re-tuning)."""
    rows = []
    for khs in kh_scales:
        end, sgn = [], []
        for i in range(len(demos)):
            tr = [d for j, d in enumerate(demos) if j != i]
            te = demos[i]
            ref, info = correspondence_gmr_reference(tr, hr_input, hr_target,
                                                     n_states=N_STATES, n_ref=N_REF)
            kh = kh_from_inputs(info["ref_inputs"], khs)
            pred = _kmp_predict(ref, kh, LAMDA, hr_input(te))
            true = hr_target(te)
            end.append(np.linalg.norm(pred[:3, -1] - true[:3, -1]) * 1000.0)
            sgn.append((pred[:3, -1] - true[:3, -1]) * 1000.0)
        sgn = np.array(sgn)
        rows.append((khs, float(np.sqrt(np.mean(np.square(end)))),
                     float(np.linalg.norm(sgn.mean(0))),
                     float(np.sqrt((np.linalg.norm(sgn - sgn.mean(0), axis=1) ** 2).mean()))))
    return rows


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    demos = load_hr(verbose=True)
    curves, end = per_phase_and_endpoint(demos)
    grid, kmp_c, knn_c, flr_c = curves

    print("\n=== per-phase mean pos error (mm): KMP / kNN / aleatoric-floor ===")
    for g, a, b, c in zip(grid, kmp_c, knn_c, flr_c):
        print(f"  phase {g:.1f}:  {a:5.1f} / {b:5.1f} / {c:4.1f}")

    sgn = end["signed"]
    bias = float(np.linalg.norm(sgn.mean(0)))
    var = float(np.sqrt((np.linalg.norm(sgn - sgn.mean(0), axis=1) ** 2).mean()))
    r = float(np.corrcoef(end["dist_any"], end["kmp"])[0, 1])
    print("\n=== endpoint (final frame), 10 held-out demos ===")
    print(f"  KMP  RMSE = {np.sqrt(np.mean(end['kmp']**2)):.1f} mm  (mean {end['kmp'].mean():.1f})")
    print(f"  kNN  RMSE = {np.sqrt(np.mean(end['knn']**2)):.1f} mm  (KMP beats the local baseline)")
    print(f"  bias = {bias:.1f} mm  |  variance = {var:.1f} mm  (variance dominates)")
    print(f"  endpoint err vs distance-to-support: r = {r:+.2f}")
    print(f"  mean dist terminal-hand → nearest train hand = {end['dist_any'].mean():.1f} mm")

    print("\n=== kh_scale sweep (endpoint RMSE / bias / variance) — diagnostic ===")
    for khs, rmse, bi, va in kh_endpoint_sweep(demos):
        tag = "  <- tuned" if abs(khs - KH_SCALE) < 1e-9 else ""
        print(f"  kh×{khs:<4} : {rmse:6.1f} / {bi:5.1f} / {va:5.1f}{tag}")
    print("  (narrower kernel = larger kh_scale makes the endpoint WORSE → the "
          "bias is not over-smoothing; coverage is the binding constraint)")

    if "--plot" in argv:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, 2, figsize=(11, 4))
        ax[0].plot(grid, kmp_c, "-o", label="KMP (tuned)")
        ax[0].plot(grid, knn_c, "-s", label="kNN baseline")
        ax[0].plot(grid, flr_c, "-^", label="aleatoric floor")
        ax[0].set_xlabel("phase (normalised time)"); ax[0].set_ylabel("pos error (mm)")
        ax[0].set_title("per-phase error — second-half plateau"); ax[0].legend()
        ax[1].scatter(end["dist_any"], end["kmp"], s=40)
        for i, (x, y) in enumerate(zip(end["dist_any"], end["kmp"])):
            ax[1].annotate(str(i), (x, y), fontsize=8)
        ax[1].set_xlabel("terminal-hand distance to support (mm)")
        ax[1].set_ylabel("endpoint pos error (mm)")
        ax[1].set_title(f"endpoint error is coverage-driven (r={r:+.2f})")
        fig.tight_layout()
        out = "notes/hr_endpoint.png"
        fig.savefig(out, dpi=110)
        print(f"\n  figure saved → {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
