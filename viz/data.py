"""Reader for the Stage-0 prediction artifact.  Fits nothing, scores nothing.

Everything here is a **re-expression of stored streams** — a projection onto a
declared axis, a gap computed from positions already on disk.  Where a quantity
was already scored by ``eval.d1_metrics`` / ``eval.d1_arrival`` it is *read from
the record*, never recomputed, so a figure and its caption cannot disagree.

:meth:`Take.check` is the figure-side half of the Stage-0 gate: it confirms the
geometry this module reconstructs reproduces the scored scalars for that take.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import json

import numpy as np
from scipy.spatial.transform import Rotation as R

ROOT = Path("notes/d2/predictions")
SUBJECTS = ("D2_01", "D2_02", "D2_03", "D2_04", "D2_05")


def _unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


@lru_cache(maxsize=1)
def manifest() -> dict:
    p = ROOT / "manifest.json"
    if not p.exists():
        raise FileNotFoundError(
            f"{p} not found — run `python3 -m experiments.d2_predictions` "
            "first. Figures may only be drawn from a GATED artifact.")
    return json.loads(p.read_text())


@lru_cache(maxsize=8)
def _subject(subject: str):
    z = np.load(ROOT / f"{subject}.npz")
    recs = json.loads((ROOT / f"{subject}_takes.json").read_text())
    return {k: z[k] for k in z.files}, recs


def r_bar() -> np.ndarray:
    """Pooled contact-surface offset in EE coordinates, metres."""
    return np.asarray(manifest()["frozen"]["r_bar_pooled_ee_mm"], float) / 1e3


@dataclass
class Take:
    """One take: the record, both grids, and the geometry figures need."""

    rec: dict
    w: dict
    a: dict

    # ------------------------------------------------------------------ ids
    @property
    def subject(self) -> str:
        return self.rec["subject"]

    @property
    def seg(self) -> int:
        return self.rec["segment_idx"]

    @property
    def name(self) -> str:
        return f"{self.subject} seg{self.seg:02d} [{self.rec['cell']}]"

    # --------------------------------------------------------------- frames
    def axis(self, which: str = "Y") -> np.ndarray:
        """The decomposition axis.  ``'Y'`` = base +Y (§79's primary),
        ``'horiz'`` = the per-take robot→fist bearing (the sensitivity arm).

        They differ by 9.2–10.1° (D2-4), so this is a labelled choice.  A figure
        that does not say which one it used is not readable.
        """
        if which == "Y":
            return np.array([0.0, 1.0, 0.0])
        if which == "horiz":
            return _unit(self.rec["u_horiz"])
        raise ValueError(f"axis must be 'Y' or 'horiz', got {which!r}")

    def basis(self, which: str = "Y"):
        """``(u, e_lat, e_vert)`` — orthonormal, vertical from ``up_base``.

        ``up_base`` is gravity-up expressed in base and lands on base **+X** on
        this corpus.  Constructing "vertical" as +Z here would tilt the contact
        plane by ~90° and the figure would still look plausible.
        """
        u = self.axis(which)
        up = _unit(self.rec["up_base"])
        e_lat = _unit(np.cross(up, u))
        e_vert = _unit(up - np.dot(up, u) * u)
        return u, e_lat, e_vert

    @property
    def R_base(self) -> np.ndarray:
        return np.asarray(self.rec["R_base"], float)

    @property
    def p0(self) -> np.ndarray:
        return np.asarray(self.rec["p0"], float)

    # --------------------------------------------------------------- streams
    def corr(self, arm: str, grid: str = "w") -> np.ndarray:
        """(N,3) EE correction in the COMMIT frame, metres."""
        return getattr(self, grid)[f"corr_{arm}"]

    def ee(self, arm: str, grid: str = "w") -> np.ndarray:
        """(N,3) absolute EE position in the BASE frame, metres."""
        return getattr(self, grid)[f"ee_{arm}"]

    def sep(self, grid: str = "w") -> np.ndarray:
        """(N,3) fist relative to commit, in the COMMIT frame, metres."""
        return getattr(self, grid)["sep"]

    def t(self, grid: str = "w") -> np.ndarray:
        return getattr(self, grid)["t"]

    # ------------------------------------------------------- derived, arrival
    def s0(self) -> float:
        """Contact-surface standoff along the closing axis, metres.

        Read from the scored arrival row rather than recomputed: it is a
        property of ground truth, identical for every arm, and recomputing it
        here would let the figure disagree with the metric.
        """
        return self.rec["arrival"]["demo"]["s0_mm"] / 1e3

    def gap(self, arm: str) -> np.ndarray:
        """``g(t) = (p_fist − p_EE)·û − s₀`` on the arrival grid, millimetres.

        ``g > 0`` approaching, ``g = 0`` contact, ``g < 0`` the fist has passed
        where the robot was.  This is the metric's own construction — the
        never-arrives flag *is* "this curve never reaches zero".
        """
        u = self.axis("horiz")
        return ((self.a["fist"] - self.ee(arm, "a")) @ u - self.s0()) * 1e3

    def err_components(self, arm: str, which: str = "Y"):
        """``(along, lat, vert)`` in millimetres on the arrival grid.

        Error against the **expected fixture geometry**, not against zero: at a
        real bump the fist sits ``R_ee·r̄`` from the EE, because the prop's tool
        point is 47–54 mm from the hand marker.  Deviation from *that* is the
        error; deviation from zero would be measuring the prop.
        """
        u, e_l, e_v = self.basis(which)
        exp = R.from_quat(self.a["q_demo"]).apply(r_bar())
        e = (self.a["fist"] - self.ee(arm, "a")) - exp
        return (e @ u) * 1e3, (e @ e_l) * 1e3, (e @ e_v) * 1e3

    def eval_idx(self, arm: str, which: str = "Y") -> int:
        """Index of the scored evaluation instant (plane crossing, else min gap)."""
        return self.rec["alignment"][arm][which]["idx_eval"]

    @property
    def search_idx(self) -> int:
        """Arrival-grid index where ``score_arrival`` starts hunting the crossing.

        A crossing before this index is not one the metric counted, so a figure
        that marks one is disagreeing with the number in its own caption.
        """
        return self.rec["arrival_search_idx_a"]

    # ------------------------------------------------------------- windows
    def launch_idx(self, arm: str, tol_m: float = 0.010) -> int | None:
        n = np.linalg.norm(self.corr(arm), axis=1)
        i = np.where(n > tol_m)[0]
        return int(i[0]) if i.size else None

    @property
    def ca_launch_s(self) -> float:
        return self.rec["ca_launch_s"]

    @property
    def oa_onset_s(self) -> float:
        return self.rec["oa_onset_s"]

    def approach_mask(self, grid: str = "w") -> np.ndarray:
        """Frames from the DEMONSTRATION's launch onward — the scoring window.

        Keyed on the demonstrated EE, not on any model's own motion: a window
        defined by when the model moves would flatter a model that never moves.
        """
        n = np.linalg.norm(self.corr("demo", grid), axis=1)
        i = np.where(n > 0.010)[0]
        j = int(i[0]) if i.size else len(n) - 1
        m = np.zeros(len(n), dtype=bool)
        m[j:] = True
        return m

    # ------------------------------------------------------------------ gate
    def check(self, tol_mm: float = 1e-6) -> dict:
        """Figure-side half of the Stage-0 gate.

        Confirms the geometry reconstructed here reproduces the scalars scored
        by the unmodified eval modules.  If this disagrees, the *figure* is
        wrong even though the artifact passed — which is exactly the failure a
        plausible-looking curve hides.
        """
        out = {}
        for arm in manifest()["arms"]:
            for which in ("Y", "horiz"):
                al, lat, vert = self.err_components(arm, which)
                k = self.eval_idx(arm, which)
                got_perp = float(np.hypot(lat[k], vert[k]))
                got_short = float(max(al[k], 0.0))
                exp = self.rec["alignment"][arm][which]
                out[f"{arm}/{which}"] = dict(
                    perp_ok=abs(got_perp - exp["perp_mm"]) <= tol_mm,
                    short_ok=abs(got_short - exp["shortfall_mm"]) <= tol_mm,
                    perp=got_perp, perp_ref=exp["perp_mm"])
            g = self.gap(arm)[self.search_idx:]
            ref_never = self.rec["arrival"][arm]["never_arrives"]
            ref_min = self.rec["arrival"][arm]["min_g_pred_mm"]
            out[f"{arm}/arrival"] = dict(
                never_ok=bool(np.all(g > 0.0)) == ref_never,
                min_g_ok=abs(float(g.min()) - ref_min) <= 1e-6,
                min_g=float(g.min()), min_g_ref=ref_min)
        return out


def load(subject: str) -> list[Take]:
    """Every take of one subject, in recorded order."""
    arrs, recs = _subject(subject)
    out = []
    for rec in recs:
        seg = rec["segment_idx"]
        mw = arrs["w_segment_idx"] == seg
        ma = arrs["a_segment_idx"] == seg
        w = {k[2:]: v[mw] for k, v in arrs.items() if k.startswith("w_")}
        a = {k[2:]: v[ma] for k, v in arrs.items() if k.startswith("a_")}
        out.append(Take(rec=rec, w=w, a=a))
    return out


@lru_cache(maxsize=1)
def _load_all_cached() -> tuple:
    return tuple(t for s in SUBJECTS for t in load(s))


def load_all() -> list[Take]:
    """Every take in the corpus.

    Cached: the artifact is immutable for the lifetime of a process, and this is
    called from inside per-take helpers (:func:`alignment_bar` in particular), so
    an uncached version turns a linear sweep into a quadratic one.
    """
    return list(_load_all_cached())


def get(subject: str, segment_idx: int) -> Take:
    for t in load(subject):
        if t.seg == segment_idx:
            return t
    raise KeyError(f"{subject} has no segment_idx {segment_idx}")


@lru_cache(maxsize=1)
def _calibration() -> dict:
    """Per-subject contact-surface calibration, read from the W4 record.

    Not recomputed here.  It is the metric's **noise floor** and it belongs to
    the scorer; a figure that recomputed it could quote a floor the scored
    numbers were never measured against.
    """
    return json.loads(Path("notes/d2/arrival.json").read_text())["calibration"]


def contact_dispersion(subject: str) -> float:
    """Median dispersion of the contact-surface offset for one subject (mm).

    11.6–17.5 mm across the corpus.  Quoted beside every alignment number this
    layer draws: a difference inside it is not a difference.
    """
    return float(_calibration()[subject]["dispersion_median_mm"])


@lru_cache(maxsize=4)
def alignment_bar(which: str = "Y") -> float:
    """The demonstration's own p90 perpendicular error, in millimetres.

    Data-derived, not chosen: the demonstrations are successful bumps by
    definition, so their own alignment spread is the only non-arbitrary bar —
    the §77 rule that a null must come from the right place.
    """
    v = [t.rec["alignment"]["demo"][which]["perp_mm"] for t in load_all()]
    return float(np.percentile(v, 90))
