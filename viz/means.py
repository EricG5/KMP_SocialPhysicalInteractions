"""Stage 3 — averaging trajectories across takes, and the convention that decides
whether the average means anything.

**This is the stage where a plotting layer manufactures a §77-class artifact if it
is careless.**  Take durations on this corpus run **1.0 s to 22.0 s** (median
1.8 s).  Averaging on raw time smears everything; averaging on *each take's own
normalised duration* makes a 22 s take and a 1 s take contribute equally to a
"typical" profile that neither resembles — and that is the temporal form of the
leakage rule this project already paid for once, when a schedule baseline indexed
on the test episode's own duration produced an unbeatable-looking 33 ms synchrony
on D1.

Three conventions, and they are not interchangeable
----------------------------------------------------
* :func:`sep_indexed` — **PRIMARY.**  Resample onto a common ``|sep|`` grid.
  Separation is the model's own input axis, it is monotone over the approach, and
  it is exactly what ``dist`` keys on — so the mean is expressed in the
  coordinate the comparison is about.  It also handles the hold for free: with
  the fist stationary ~620 mm out, the whole hold collapses into a narrow band at
  the far end of the grid instead of dominating the average by frame count.
* :func:`launch_aligned` — **DECLARED SENSITIVITY ARM.**  Time relative to the
  demonstration's launch.  Timing claims cannot be read off a separation-indexed
  mean, so this is the arm that carries them.
* :func:`duration_normalised` — **REJECTED, drawn only as its own negative
  control.**  Present so the disagreement can be *shown* rather than asserted.
  Never quote a number from it.

Spread is IQR, never ±sd
-------------------------
The per-grid-point distribution across takes is not Gaussian and is not expected
to be — it mixes subjects, cells and speeds.  An IQR band is a statement about
the takes that exist; a ±sd band is a statement about a distribution nobody has
checked for.

Means are within a stratum, never pooled across the corpus
-----------------------------------------------------------
Every function here takes an explicit list of takes.  Pooling levels of a ladder
into one mean averages away the effect the ladder measures.
"""

from __future__ import annotations

import numpy as np

from viz import data as D


def _component(t: D.Take, arm: str, comp) -> np.ndarray:
    """(N,) the quantity being averaged, in mm.  ``comp`` is 'norm' or an axis."""
    c = np.asarray(t.corr(arm)) * 1e3
    return np.linalg.norm(c, axis=1) if comp == "norm" else c[:, int(comp)]


def _monotone_sep(t: D.Take) -> np.ndarray:
    """|sep| in mm, forced non-increasing by a running minimum.

    The raw separation is not monotone — hesitations and marker jitter reverse it
    — and interpolation onto a separation grid needs a monotone abscissa.  The
    running minimum keeps the *closest approach so far*, which is the physically
    meaningful reading and never invents a sample.
    """
    return np.minimum.accumulate(np.linalg.norm(t.sep(), axis=1) * 1e3)


def sep_grid(takes, n: int = 60):
    """A common ``|sep|`` grid covered by EVERY take, plus the coverage it used.

    The grid spans only the range all takes actually reach, so ``n`` is constant
    across the grid and no point is a mean over a shifting subset — which is the
    same censoring trap ``never_arrives`` carries in the arrival metric.
    """
    lo = max(float(_monotone_sep(t)[-1]) for t in takes)
    hi = min(float(_monotone_sep(t)[0]) for t in takes)
    if not (hi > lo):
        raise ValueError("takes share no common separation range")
    return np.linspace(hi, lo, n), dict(hi_mm=hi, lo_mm=lo, n_takes=len(takes))


def sep_indexed(takes, arm: str, comp="norm", grid=None):
    """``(grid, median, q25, q75, n)`` — the PRIMARY convention.

    Every take contributes at every grid point, so the band is a spread across
    takes rather than across a changing sample.
    """
    grid = sep_grid(takes)[0] if grid is None else grid
    rows = []
    for t in takes:
        s = _monotone_sep(t)
        v = _component(t, arm, comp)
        # reverse to an increasing abscissa for np.interp
        rows.append(np.interp(grid[::-1], s[::-1], v[::-1])[::-1])
    A = np.vstack(rows)
    return (grid, np.median(A, 0), np.percentile(A, 25, 0),
            np.percentile(A, 75, 0), len(takes))


def launch_aligned(takes, arm: str, comp="norm", pre_s: float = 0.30,
                   post_s: float = 0.80, n: int = 80):
    """``(grid, median, q25, q75, n_per_point)`` — the SENSITIVITY arm.

    Time relative to the **demonstration's** launch, so every arm is aligned on
    the same external event rather than on its own motion.  Aligning each arm on
    its *own* launch would hide precisely the early/late difference this arm
    exists to show.

    ``n_per_point`` varies: a take shorter than ``post_s`` past its launch simply
    stops contributing, and pretending otherwise would extrapolate.  It is
    returned rather than hidden.
    """
    grid = np.linspace(-pre_s, post_s, n)
    rows = []
    for t in takes:
        tw = t.t() - t.ca_launch_s
        v = _component(t, arm, comp)
        r = np.full(len(grid), np.nan)
        m = (grid >= tw[0]) & (grid <= tw[-1])
        r[m] = np.interp(grid[m], tw, v)
        rows.append(r)
    A = np.vstack(rows)
    with np.errstate(all="ignore"):
        return (grid, np.nanmedian(A, 0), np.nanpercentile(A, 25, 0),
                np.nanpercentile(A, 75, 0), np.sum(~np.isnan(A), 0))


def duration_normalised(takes, arm: str, comp="norm", n: int = 80):
    """``(grid, median, q25, q75, n)`` — **the REJECTED convention**.

    Each take's segment is mapped onto [0, 1] by its own duration.  Provided so
    the failure can be drawn: on this corpus that maps a 1.0 s take and a 22.0 s
    take onto the same axis and weights them equally, which is the temporal form
    of indexing a baseline on the test episode's own duration.

    **Never quote a number from this.**
    """
    grid = np.linspace(0.0, 1.0, n)
    rows = []
    for t in takes:
        tw = t.t()
        u = (tw - tw[0]) / max(tw[-1] - tw[0], 1e-9)
        rows.append(np.interp(grid, u, _component(t, arm, comp)))
    A = np.vstack(rows)
    return (grid, np.median(A, 0), np.percentile(A, 25, 0),
            np.percentile(A, 75, 0), len(takes))


CONVENTIONS = {
    "sep": dict(fn=sep_indexed, xlabel="|separation| to commit (mm)",
                title="separation-indexed  (PRIMARY)",
                note=("the model's own input axis, monotone over the approach, "
                      "and what `dist` keys on. The hold collapses into the far "
                      "end of the grid instead of dominating by frame count."),
                invert=True),
    "launch": dict(fn=launch_aligned,
                   xlabel="time since the DEMONSTRATION's launch (s)",
                   title="launch-aligned time  (sensitivity arm)",
                   note=("timing claims cannot be read off a separation-indexed "
                         "mean, so this is the arm that carries them. Every arm "
                         "is aligned on the same external event."),
                   invert=False),
    "duration": dict(fn=duration_normalised,
                     xlabel="fraction of each take's OWN duration",
                     title="duration-normalised  (REJECTED)",
                     note=("durations run 1.0–22.0 s; this weights a 1 s take "
                           "and a 22 s take equally and calls the result "
                           "typical. Drawn as its own negative control — never "
                           "quote a number from it."),
                     invert=False),
}


def duration_spread(takes) -> dict:
    """The spread the rejected convention destroys — quoted beside it."""
    d = np.array([t.t()[-1] - t.t()[0] for t in takes])
    return dict(min_s=float(d.min()), median_s=float(np.median(d)),
                max_s=float(d.max()), ratio=float(d.max() / max(d.min(), 1e-9)))
