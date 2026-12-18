"""What the KMP is actually fitted to — the GMM/GMR reference, drawn for ONE LOSO fold.

**This is a look-at-the-model figure, not a result.**  Same status as
``d3_coupling_figure.py``, whose commit-frame axes it shares.

WHAT IS BEING DRAWN, AND WHY IT NEEDS SAYING
--------------------------------------------
The GMM is **not** fitted in the cartesian space ``D3_coupling.png`` draws.  It is
fitted to pooled per-timestep correspondences in a 7-D JOINT space

    [ sep_x, sep_y, sep_z, τ·closing speed  |  EE_x, EE_y, EE_z ]

with **no time or phase axis** (``correspondence_gmr_reference`` docstring).  GMR
then conditions on the INPUT at ``n_ref = 120`` real training inputs, and those
``{s_n, μ_n, Σ_n}`` are the reference the KMP is fitted to.

Two facts make that drawable in the coupling figure's x–z plane:

* ``sep = p_fist − p_commit`` in the commit frame (``features_d2`` l.20), so the
  INPUT marginal of a component is itself a **fist-marker** position.
* the output is the EE displacement from commit in the commit frame, so the
  OUTPUT marginal is an **EE** position.

A marginal of a Gaussian is a Gaussian, so the component ellipses are exact
projections.  Each component keeps ONE colour across the input and output
panels — the pairing is the joint model.

The fold
--------
**D3_P1 held out** — stature 1.675 m, the corpus median, and a typical fold
(approach RMSE 18.1 mm, 95.0 % on-face in ``loso_n8_recut.json``).  Training pool,
cut and builder are exactly the shipped full-corpus re-cut LOSO's ``invariant``
arm: ``input_sorted_gmr_reference``, 8 components, ``n_ref = 120``, hold
subsampled, ``d3_admission`` training set, frozen combined contact cut.

Reproduction gate (runs before anything is drawn)
--------------------------------------------------
The builder does not return its GMM, so this script REFITS it with the builder's
own steps.  Two checks, both must pass:

1. the refitted GMM's GMR reference equals the builder's reference **exactly**;
2. a KMP fitted from that reconstructed reference, pushed through the shipped
   ``d3_loso._fold`` scorer, reproduces P1's recorded RMSE / on-face / cov_median
   in ``notes/d3/loso_n8_recut.json``.

⚠ **Three things the figure must not be read as.**  (a) The §57 gate is NOT part
of GMR; the reference is ungated.  (b) eq.26's covariance is NOT in millimetres —
it is ``N/λ₂ · (k₀ − k K⁻¹ k)``, a kernel-space quantity — so it is drawn on its
own strip, never as a spatial band.  (c) The (sep_x, EE) panels are 2-D marginals
of a 4-D input; the ``τ·closing speed`` channel is shown as colour, the lateral
input is not shown at all.

Usage::

    experiments/run_guarded.sh python3 experiments/d3_gmr_figure.py   # fit + gate + draw
    python3 experiments/d3_gmr_figure.py --replot                      # draw from cache
"""

from __future__ import annotations

import json
import pickle
import sys
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Ellipse

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

SUBJECT = "D3_P1_Session"
CACHE = Path("notes/d3/gmr_figure_cache.pkl")
OUT = Path("notes/d3/D3_gmr")
SHIPPED = Path("notes/d3/loso_n8_recut.json")
N_STATES, N_REF = 8, 120

# reference categorical palette (dataviz skill, light mode), fixed order
COMP = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100",
        "#e87ba4", "#008300", "#4a3aa7", "#e34948"]
INK, INK2, MUTED, GRID = "#1a1a19", "#5f5e58", "#9a998f", "#e6e5df"
C_DEMO, C_GMR, C_KMP, C_GATE = "#5f5e58", "#2a78d6", "#eb6834", "#4a3aa7"
# closing speed: one neutral ramp, so it never competes with the component hues
SPEED = matplotlib.colors.LinearSegmentedColormap.from_list("speed", ["#d4d3cb", "#1a1a19"])


# =========================================================================
# fit + gate
# =========================================================================
def compute() -> dict:
    import experiments.d3_loso_recut as LR       # installs the take_qc re-cut redirect
    import experiments.d3_loso_n8 as N8
    import experiments.d3_loso as L
    import eval.d1_metrics as M
    from experiments.d1_kmp import SUB, _tgt
    from experiments.d2_deadband import apply_variant
    from experiments.d2_kmp import in_sep_close
    from experiments.d3_admission import sets
    from experiments.d3_contact_offset import run as offset_run
    from experiments.d3_ref_construction import input_sorted_gmr_reference
    from kmp_core.reactive import _init_gmm_ordered, em_gmm, fit_reactive_kmp, gmr

    N8.load_d3 = LR._patched                      # frozen combined contact cut
    subs, subj, r_bars, args, meta = N8._load()
    demos_tr, demos_ex, demos_sc, feats, _, _ = args
    refs = {s: np.asarray(v, float) for s, v in offset_run()["reference_mm"].items()}
    r_bar = np.mean([r_bars[s] for s in subs], axis=0)

    # pools — copied from d3_loso_n8.main, train_admitted / score bump takes
    S = sets(meta)
    TR, SC = set(S["train"]), set(S["score"])
    SC = {i for i in SC if meta[i]["cell"] != "A"}
    te = np.array([i for i in np.where(subj == SUBJECT)[0] if i in SC])
    tr = np.array([i for i in np.where(subj != SUBJECT)[0] if i in TR])
    tr_demos = [demos_tr[i] for i in tr]

    # ---- refit the builder's GMM with the builder's own steps ----
    Xin = np.hstack([in_sep_close(d) for d in tr_demos])
    Xout = np.hstack([_tgt(d) for d in tr_demos])
    order = np.hstack([np.linspace(0.0, 1.0, d.shape[1]) for d in tr_demos])
    I, O = Xin.shape[0], Xout.shape[0]
    Data = np.vstack([Xin, Xout])
    model = em_gmm(Data, _init_gmm_ordered(Data, order, N_STATES, diag_reg=1e-8))
    rank = np.lexsort(tuple(Xin[i] for i in range(I - 1, -1, -1)))
    idx = rank[np.linspace(0, rank.size - 1, N_REF).round().astype(int)]
    ref_in = Xin[:, idx]
    mu, sg = gmr(model, ref_in, in_idx=list(range(I)), out_idx=list(range(I, I + O)))

    # ---- gate 1: identical to the builder ----
    ref_b, _ = input_sorted_gmr_reference(tr_demos, in_sep_close, _tgt,
                                          n_states=N_STATES, n_ref=N_REF)
    g1 = max(max(np.abs(r["s"] - ref_in[:, n]).max(),
                 np.abs(r["mu"] - mu[:, n]).max(),
                 np.abs(r["sigma"] - sg[:, :, n]).max()) for n, r in enumerate(ref_b))

    # ---- gate 2: KMP from the RECONSTRUCTED reference reproduces the fold ----
    mine = [dict(s=ref_in[:, n].copy(), mu=mu[:, n].copy(), sigma=sg[:, :, n].copy())
            for n in range(N_REF)]
    info0 = dict(I=I, O=O, ref_inputs=ref_in, n_states=N_STATES, n_ref=N_REF)
    kw = {k: v for k, v in L.KMP_KW.items() if k not in ("ref_builder", "n_states", "n_ref")}
    kmp, kinfo = fit_reactive_kmp(tr_demos, in_sep_close, _tgt, with_var=True,
                                  ref_builder=lambda *a, **k: (mine, info0), **kw)
    f = L._fold(*args, tr, te, r_bar, refs, subj, fitted_model=kmp)
    ship = json.loads(SHIPPED.read_text())["arms"]["invariant"]["folds"][SUBJECT]
    pairs = dict(
        rmse_approach_mm=(f["windowed"]["kmp_gated"]["rmse_approach_mm"],
                          ship["windowed"]["kmp_gated"]["rmse_approach_mm"]),
        on_face_pct=(f["on_face_pct"]["kmp_gated"], ship["on_face_pct"]["kmp_gated"]),
        cov_median=(f["cov_median"], ship["cov_median"]),
        n_train=(f["n_train"], ship["n_train"]), n_test=(f["n_test"], ship["n_test"]))
    g2 = max(abs(float(a) - float(b)) for a, b in pairs.values())
    print(f"GATE 1  rebuilt reference vs builder: max |Δ| = {g1:.3e}")
    for k, (a, b) in pairs.items():
        print(f"GATE 2  {k:18s} this {a:.6f}  shipped {b:.6f}")
    if g1 > 0 or g2 > 1e-9:
        raise SystemExit("REPRODUCTION GATE FAILED — nothing drawn")
    print("GATE PASS")

    # ---- the held-out take for the last panel: median per-take RMSE ----
    takes = []
    for i in te:
        fi = feats[i]
        s_w = in_sep_close(demos_ex[i])[:, ::SUB]
        mv = [kmp.predict_mean_var(s_w[:, k]) for k in range(s_w.shape[1])]
        p = np.array([m for m, _ in mv]).T
        tr_ = np.array([np.trace(v) for _, v in mv])
        close = fi["closing_mps"][::SUB][:p.shape[1]]
        pg = apply_variant(p, close, "gate", L.GATE_C)
        true = demos_ex[i][0:3, ::SUB]
        t_w = fi["t_rel"][::SUB]
        g_mu, _ = gmr(model, s_w, in_idx=list(range(I)), out_idx=list(range(I, I + O)))
        takes.append(dict(i=int(i), seg=int(meta[i]["segment_idx"]), cell=meta[i]["cell"],
                          rmse=M.score(pg, true, t_w)["rmse_approach_mm"],
                          t=t_w, true=true, kmp=p, gated=pg, gmr=g_mu, cov_tr=tr_,
                          fist=s_w[:3], close=s_w[3]))
    rm = np.array([t["rmse"] for t in takes])
    pick = takes[int(np.argsort(rm)[len(rm) // 2])]

    # training EE / fist paths (contact-exclusive, full) for the context layer
    rng = np.random.default_rng(0)
    ctx = rng.choice(tr, size=min(40, len(tr)), replace=False)
    paths = [dict(ee=demos_ex[i][0:3], fist=demos_ex[i][6:9]) for i in ctx]

    return dict(subject=SUBJECT, n_train=len(tr), n_test=len(te),
                n_train_subjects=len(set(subj[tr])), n_points=Data.shape[1],
                Data=Data[:, ::4], model={k: (v.copy() if isinstance(v, np.ndarray) else v)
                                         for k, v in model.items()},
                ref_in=ref_in, mu=mu, sigma=sg, kh=kinfo["kh"], take=pick,
                take_rmse_median=float(np.median(rm)), paths=paths,
                gate=dict(g1=g1, g2=g2, pairs=pairs))


# =========================================================================
# drawing
# =========================================================================
def _ell(ax, mu, S, nsig, **kw):
    w, v = np.linalg.eigh(S)
    ang = np.degrees(np.arctan2(v[1, 1], v[0, 1]))
    e = Ellipse(mu, 2 * nsig * np.sqrt(w[1]), 2 * nsig * np.sqrt(w[0]), angle=ang, **kw)
    ax.add_patch(e)
    return e


def _style(ax, xl, yl, title):
    ax.set_xlabel(xl, color=INK2, fontsize=9)
    ax.set_ylabel(yl, color=INK2, fontsize=9)
    ax.set_title(title, loc="left", fontsize=10.5, color=INK, fontweight="bold")
    ax.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=INK2, labelsize=8)


def _components(ax, model, ix, iy, label=True):
    Mu, Sg, P = model["Mu"] * 1e3, model["Sigma"] * 1e6, model["Priors"]
    for k in range(model["nb_states"]):
        m = Mu[[ix, iy], k]
        S = Sg[np.ix_([ix, iy], [ix, iy], [k])][:, :, 0]
        _ell(ax, m, S, 2.0, fill=False, ec=COMP[k], lw=2.0, zorder=3)
        _ell(ax, m, S, 2.0, fc=COMP[k], ec="none", alpha=0.07, zorder=2)
        if label:
            ax.text(*m, str(k + 1), fontsize=8, fontweight="bold", color="white",
                    ha="center", va="center", zorder=6,
                    bbox=dict(boxstyle="circle,pad=0.18", fc=COMP[k], ec="white", lw=1))


def draw(c: dict) -> None:
    D = c["Data"] * 1e3                          # rows 0:3 sep, 3 τ·closing (m/s·0.1 → ×1e3), 4:7 EE
    model, ref_in, mu, sg = c["model"], c["ref_in"] * 1e3, c["mu"] * 1e3, c["sigma"] * 1e6
    tk = c["take"]
    close_ref = c["ref_in"][3] / 0.1             # τ = 0.1 s → m/s

    fig = plt.figure(figsize=(17, 11.6), facecolor="white")
    gs = fig.add_gridspec(2, 3, left=0.05, right=0.985, top=0.855, bottom=0.165,
                          wspace=0.24, hspace=0.36)

    # ---- (a) input marginal: fist marker position ----
    ax = fig.add_subplot(gs[0, 0])
    _style(ax, "+X toward fist (mm)", "+Z up (mm)",
           "a  INPUT side — fist marker relative to commit")
    ax.scatter(D[0], D[2], s=1, c=MUTED, alpha=0.14, lw=0, rasterized=True, zorder=1)
    _components(ax, model, 0, 2)
    ax.scatter(ref_in[0], ref_in[2], s=10, c=INK, lw=0, zorder=5)
    ax.set_aspect("equal", adjustable="datalim")

    # ---- (b) output marginal: EE position ----
    ax = fig.add_subplot(gs[0, 1])
    _style(ax, "+X toward fist (mm)", "+Z up (mm)",
           "b  OUTPUT side — robot EE relative to commit")
    ax.scatter(D[4], D[6], s=1, c=MUTED, alpha=0.14, lw=0, rasterized=True, zorder=1)
    _components(ax, model, 4, 6)
    for n in range(mu.shape[1]):
        _ell(ax, mu[[0, 2], n], sg[np.ix_([0, 2], [0, 2], [n])][:, :, 0], 1.0,
             fill=False, ec=INK, lw=0.5, alpha=0.18, zorder=4)
    ax.scatter(mu[0], mu[2], s=10, c=INK, lw=0, zorder=5)
    ax.plot(0, 0, marker="X", ms=10, color=INK, mec="white", zorder=7)
    ax.set_aspect("equal", adjustable="datalim")

    # ---- (c) one held-out take, x–z ----
    ax = fig.add_subplot(gs[0, 2])
    _style(ax, "+X toward fist (mm)", "+Z up (mm)",
           f"c  One held-out {c['subject'][3:5]} take — GMR vs KMP")
    for p in c["paths"]:
        ax.plot(p["ee"][0] * 1e3, p["ee"][2] * 1e3, color=MUTED, lw=0.6, alpha=0.35, zorder=1)
    ax.plot(tk["true"][0] * 1e3, tk["true"][2] * 1e3, color=C_DEMO, lw=2.6, zorder=3)
    ax.plot(tk["gmr"][0] * 1e3, tk["gmr"][2] * 1e3, color=C_GMR, lw=2.0, zorder=4)
    ax.plot(tk["kmp"][0] * 1e3, tk["kmp"][2] * 1e3, color=C_KMP, lw=2.0, zorder=5)
    ax.plot(tk["gated"][0] * 1e3, tk["gated"][2] * 1e3, color=C_GATE, lw=1.4, ls="--", zorder=6)
    for arr, col in ((tk["true"], C_DEMO), (tk["gmr"], C_GMR), (tk["kmp"], C_KMP)):
        ax.plot(arr[0, -1] * 1e3, arr[2, -1] * 1e3, marker="^", ms=8, color=col,
                mec="white", zorder=8)
    ax.plot(0, 0, marker="X", ms=10, color=INK, mec="white", zorder=7)
    ax.set_aspect("equal", adjustable="datalim")

    # ---- (d)(e) classic regression view: sep_x → EE_x / EE_z ----
    vmin, vmax = np.percentile(close_ref, [2, 98])
    for col, (oi, nm) in enumerate(((4, "x"), (6, "z"))):
        ax = fig.add_subplot(gs[1, col])
        _style(ax, "input: fist sep_x toward robot (mm)",
               f"output: EE {nm.upper()} (mm)",
               f"{'de'[col]}  GMR as regression — EE {nm.upper()} against fist distance")
        ax.scatter(D[0], D[oi], s=1, c=MUTED, alpha=0.14, lw=0, rasterized=True, zorder=1)
        _components(ax, model, 0, oi)
        j = oi - 4
        sd = np.sqrt(sg[j, j])
        ax.errorbar(ref_in[0], mu[j], yerr=sd, fmt="none", ecolor=INK, elinewidth=0.6,
                    alpha=0.45, zorder=4)
        sc = ax.scatter(ref_in[0], mu[j], s=16, c=close_ref, cmap=SPEED,
                        vmin=vmin, vmax=vmax, ec="white", lw=0.4, zorder=5)
        ax.invert_xaxis()                         # time runs left→right: fist approaches
    cb = fig.colorbar(sc, ax=ax, fraction=0.04, pad=0.02)
    cb.set_label("reference input: closing speed (m/s)", color=INK2, fontsize=8.5)
    cb.ax.tick_params(labelsize=7.5, colors=INK2)
    cb.outline.set_visible(False)

    # ---- (f) the same take against time + eq.26 strip ----
    sub = gs[1, 2].subgridspec(2, 1, height_ratios=[3, 1.1], hspace=0.12)
    ax = fig.add_subplot(sub[0])
    _style(ax, "", "EE +X toward fist (mm)",
           "f  Same take over time, + eq.26 uncertainty")
    t = tk["t"]
    ax.plot(t, tk["true"][0] * 1e3, color=C_DEMO, lw=2.6)
    ax.plot(t, tk["gmr"][0] * 1e3, color=C_GMR, lw=2.0)
    ax.plot(t, tk["kmp"][0] * 1e3, color=C_KMP, lw=2.0)
    ax.plot(t, tk["gated"][0] * 1e3, color=C_GATE, lw=1.4, ls="--")
    ax.tick_params(labelbottom=False)
    ax2 = fig.add_subplot(sub[1], sharex=ax)
    _style(ax2, "time since commit (s)", "eq.26 tr Σ", "")
    ax2.fill_between(t, 0, tk["cov_tr"], color=C_KMP, alpha=0.25, lw=0)
    ax2.plot(t, tk["cov_tr"], color=C_KMP, lw=1.2)
    ax2.set_ylim(bottom=0)

    # ---- title, subtitle, legend ----
    fig.text(0.05, 0.955, "What the KMP is fitted to — the GMM / GMR reference, "
             "D3, one LOSO fold", fontsize=19, fontweight="bold", color=INK)
    sub_txt = (
        f"{c['subject'][3:5]} held out (stature 1.675 m, corpus median); GMM fitted on "
        f"{c['n_train']} admitted takes from the other {c['n_train_subjects']} bodies, "
        f"{c['n_points']:,} pooled timesteps (hold subsampled), re-cut, shipped "
        f"`invariant` builder. The GMM lives in a 7-D JOINT space [fist sep (3), "
        f"closing speed | EE (3)] with NO time axis: (a) and (b) are the input and "
        f"output marginals of the SAME {N_STATES} Gaussians (2σ, same colour = same "
        f"component), so the fist picture and the arm picture are one model. Black dots "
        f"are the {N_REF} GMR reference points the KMP is fitted to (μ_n with 1σ Σ_n in "
        f"b). Reproduction gate passed: rebuilt reference identical to the builder's, "
        f"and the fold's RMSE / on-face / eq.26 match loso_n8_recut.json exactly.")
    fig.text(0.05, 0.935, textwrap.fill(sub_txt, 175), fontsize=10, color=INK2,
             style="italic", va="top")

    h = [Line2D([], [], color=MUTED, marker="o", ls="", ms=5, alpha=0.6),
         Line2D([], [], color=INK, marker="o", ls="", ms=5),
         Line2D([], [], color=C_DEMO, lw=2.6), Line2D([], [], color=C_GMR, lw=2.0),
         Line2D([], [], color=C_KMP, lw=2.0), Line2D([], [], color=C_GATE, lw=1.4, ls="--"),
         Line2D([], [], color=INK, marker="X", ls="", ms=9)]
    lab = ["training timesteps the GMM was fitted to", "GMR reference points (KMP's data)",
           "demonstrated EE (held-out take)", "GMR conditioned on that take's inputs",
           "KMP mean (eq.21)", "KMP + §57 closing-speed gate (deployed)", "derived commit pose"]
    h += [Line2D([], [], color=COMP[k], lw=2.4) for k in range(N_STATES)]
    lab += [f"component {k + 1}  (π = {model['Priors'][k]:.2f})" for k in range(N_STATES)]
    fig.legend(h, lab, loc="lower center", ncol=5, frameon=False, fontsize=9,
               bbox_to_anchor=(0.5, 0.0), labelcolor=INK2)

    foot = (f"Held-out take: segment {tk['seg']}, cell {tk['cell']}, gated approach RMSE "
            f"{tk['rmse']:.1f} mm (fold median {c['take_rmse_median']:.1f}). "
            "⚠ eq.26 is a kernel-space quantity (N/λ₂·(k₀−kK⁻¹k)), NOT millimetres — "
            "hence its own strip. (d)/(e) are 2-D marginals of a 4-D input: closing speed "
            "is colour, lateral sep is not shown. The §57 gate is not part of GMR.")
    fig.text(0.05, 0.112, textwrap.fill(foot, 210), fontsize=8.5, color=MUTED, va="top")

    for ext in ("png", "pdf"):
        fig.savefig(f"{OUT}.{ext}", dpi=150, facecolor="white")
    print(f"wrote {OUT}.png / .pdf")


def main() -> int:
    if "--replot" in sys.argv[1:] and CACHE.exists():
        c = pickle.loads(CACHE.read_bytes())
    else:
        c = compute()
        CACHE.write_bytes(pickle.dumps(c))
    draw(c)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
