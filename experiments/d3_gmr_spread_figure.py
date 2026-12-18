"""ONE figure: the GMM's Gaussian spread of the robot EE across demonstrations.

**A look-at-the-model figure, not a result** — companion to ``d3_gmr_figure.py``
and drawn entirely from that script's cache (``notes/d3/gmr_figure_cache.pkl``),
which is only written after its two-part reproduction gate passes.  Nothing is
refitted here, so this figure shows exactly the fold that one does
(D3_P1 held out, 8 components, re-cut, shipped ``invariant`` builder).

What is drawn
-------------
Three stacked panels — EE ``+X`` (toward fist), ``+Y`` (lateral), ``+Z`` (up),
relative to commit — against ONE shared input: the fist's distance along
``+X`` (``sep_x``), reversed so the approach runs left → right.  On each:

* faint grey: training demonstrations' EE paths (the 40-take context sample the
  gated cache carries), so the spread is visibly *across demonstrations*;
* line: the GMR conditional mean ``E[EE | sep_x]``;
* bands: ±1σ and ±2σ of ``Var[EE | sep_x]`` — GMR's full law-of-total-variance
  covariance (within-component + between-component spread).

⚠ **This conditions on ``sep_x`` ALONE.**  The model's input is 4-D
``[sep_x, sep_y, sep_z, τ·closing speed]``; conditioning on one coordinate
marginalises the other three, so at a given distance hold-phase and moving-phase
timesteps are mixed and the band is WIDER than the reference the KMP is fitted
to (which conditions on all four, ``d3_gmr_figure`` panels d/e).  It is the
honest picture of "how much do demonstrations disagree at this distance", not
of the KMP's own uncertainty — and it is in millimetres, unlike eq.26.

⚠ **Far from contact the band is the EM REGULARISER, not the demonstrations.**
``em_gmm`` adds ``diag_reg = 1e-4 m²`` to every component covariance — a
**10 mm σ floor**.  During the hold the training EE sits within ~1–3 mm of
commit, so there the ±1σ band (~10 mm) is the floor showing through.  The raw
training data's own ±1σ, binned on ``sep_x``, is drawn as dashed lines so the
two are never confused: where the dashes sit inside the band, the band is
regularisation; where they meet it (inside ~250 mm), it is real disagreement
between demonstrations.

⚠ **The x-axis stops at 100 mm, deliberately.**  Each take ends at contact,
and the takes whose arm advanced least are the ones whose fist must come
closest to commit — so below ~100 mm the pooled set thins (16 of 40 drawn takes
remain at 70 mm) and is the low-arm subset.  There the conditional mean FALLS
while every individual take still rises (98 % still advancing in their last
60 mm): a composition effect, real in the raw data too, but read as a
trajectory it is wrong.  ``X_STOP`` cuts the plot where ≥80 % of takes remain.

Usage::

    python3 experiments/d3_gmr_spread_figure.py      # needs the gated cache
"""

from __future__ import annotations

import pickle
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kmp_core.gmm_gmr import gmr                  # noqa: E402

CACHE = Path("notes/d3/gmr_figure_cache.pkl")
OUT = Path("notes/d3/D3_gmr_spread")

INK, INK2, MUTED, GRID = "#1a1a19", "#5f5e58", "#9a998f", "#e6e5df"
X_STOP = 0.100         # m — plot stops here; see the composition note above
CA_COLOR = "#D55E00"   # robot EE — same vermillion as the coupling figures


def _style(ax):
    ax.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=INK2, labelsize=8.5)


def main() -> int:
    if not CACHE.exists():
        raise SystemExit(f"{CACHE} missing — run d3_gmr_figure.py first "
                         "(it writes the cache only after its gate passes)")
    c = pickle.loads(CACHE.read_bytes())
    g = c["gate"]
    if g["g1"] > 0 or g["g2"] > 1e-9:
        raise SystemExit("cached fit did not pass its reproduction gate")
    model = c["model"]

    sx = c["Data"][0]                             # training sep_x, metres
    lo, hi = np.percentile(sx, [0.5, 99.5])
    lo = max(lo, X_STOP)
    q = np.linspace(lo, hi, 300)
    mu, sg = gmr(model, q[None, :], in_idx=[0], out_idx=[4, 5, 6])
    mu, sd = mu * 1e3, np.sqrt(np.einsum("iit->it", sg)) * 1e3
    x = q * 1e3

    fig, axes = plt.subplots(3, 1, figsize=(8.6, 9.4), sharex=True,
                             facecolor="white")
    fig.subplots_adjust(left=0.11, right=0.97, top=0.89, bottom=0.12,
                        hspace=0.12)
    names = ("+X toward fist", "+Y lateral", "+Z up")
    # drop the ONE drawn path furthest from the GMR mean (display only — the
    # GMM was fitted with it, and the bands and raw ±1σ still include it)
    def _dev(p):
        m, _ = gmr(model, p["fist"][0][None, :], in_idx=[0], out_idx=[4, 5, 6])
        return float(np.linalg.norm(p["ee"] - m, axis=0).mean())
    devs = [_dev(p) for p in c["paths"]]
    drop = int(np.argmax(devs))
    print(f"display outlier dropped: path {drop}, mean deviation "
          f"{devs[drop] * 1e3:.1f} mm (next {sorted(devs)[-2] * 1e3:.1f} mm)")
    paths = [p for i, p in enumerate(c["paths"]) if i != drop]

    for j, ax in enumerate(axes):
        _style(ax)
        for p in paths:
            k = p["fist"][0] >= X_STOP
            ax.plot(p["fist"][0][k] * 1e3, p["ee"][j][k] * 1e3, color=MUTED, lw=0.6,
                    alpha=0.35, zorder=1)
        ax.fill_between(x, mu[j] - 2 * sd[j], mu[j] + 2 * sd[j],
                        color=CA_COLOR, alpha=0.12, lw=0, zorder=2)
        ax.fill_between(x, mu[j] - sd[j], mu[j] + sd[j],
                        color=CA_COLOR, alpha=0.25, lw=0, zorder=3)
        ax.plot(x, mu[j], color=CA_COLOR, lw=2.2, zorder=4)
        ax.axhline(0, color=INK2, lw=0.6, ls=":", zorder=0)
        ax.set_ylabel(f"EE {names[j]} (mm)", color=INK2, fontsize=9.5)
    # raw training spread, binned on sep_x — the check on the band
    D = c["Data"]
    edges = np.arange(lo, hi + 0.025, 0.025)
    b = np.digitize(sx, edges)
    ok = [k for k in range(1, len(edges)) if (b == k).sum() >= 30
          and edges[k - 1] >= X_STOP - 1e-9]
    bx = np.array([(edges[k - 1] + edges[k]) / 2 for k in ok]) * 1e3
    bm = np.array([D[4:7, b == k].mean(1) for k in ok]).T * 1e3
    bs = np.array([D[4:7, b == k].std(1) for k in ok]).T * 1e3
    for j, ax in enumerate(axes):
        for sgn in (-1, 1):
            ax.plot(bx, bm[j] + sgn * bs[j], color=INK, lw=1.0, ls=(0, (3, 2)),
                    alpha=0.8, zorder=5)
    axes[-1].set_xlim(x[-1], x[0])                # approach runs left → right
    axes[-1].set_xlabel("fist distance from commit along +X, sep_x (mm)   "
                        "→ fist approaching", color=INK2, fontsize=9.5)

    fig.text(0.11, 0.965, "Robot EE across demonstrations — GMR mean and spread",
             fontsize=14, fontweight="bold", color=INK)
    fig.text(0.11, 0.952,
             f"D3, {c['n_train']} training takes from {c['n_train_subjects']} "
             f"bodies ({c['subject'][3:5]} held out), {model['nb_states']}-component "
             "GMM, conditioned on fist distance only.\nFar from contact the band "
             "is the GMM's 10 mm σ regularisation floor, not the demonstrations.",
             fontsize=9.5, color=INK2, style="italic", va="top")

    h = [Line2D([], [], color=MUTED, lw=1.2, alpha=0.6),
         Line2D([], [], color=CA_COLOR, lw=2.2),
         Patch(fc=CA_COLOR, alpha=0.40, lw=0),
         Patch(fc=CA_COLOR, alpha=0.15, lw=0),
         Line2D([], [], color=INK, lw=1.0, ls=(0, (3, 2)))]
    lab = [f"training demonstrations ({len(paths)} shown)",
           "GMR mean  E[EE | sep_x]", "GMR ±1σ", "GMR ±2σ",
           "raw training data ±1σ (25 mm bins)"]
    fig.legend(h, lab, loc="lower center", ncol=3, frameon=False, fontsize=9,
               bbox_to_anchor=(0.54, 0.0), labelcolor=INK2)

    for ext in ("png", "pdf"):
        fig.savefig(f"{OUT}.{ext}", dpi=200, facecolor="white")
    i_peak = int(np.argmax(sd.max(0)))
    print(f"wrote {OUT}.png / .pdf  (max σ {sd.max():.1f} mm at sep_x "
          f"{x[i_peak]:.0f} mm; σ at far end {sd[:, -1].round(1)} mm)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
