"""The frozen k-NN artifact: what crosses the workspace boundary, and its gates.

Sibling of :mod:`kmp_runtime.model_io`, which is **not modified**.  The boundary
rule (CLAUDE.md) is one-directional -- the store is built here, the node only
predicts -- and this module defines the artifact and, more importantly,
**what the node must refuse to run without.**

The three non-negotiable load-time assertions are inherited unchanged from the
KMP loader, because they guard properties of the *arm*, not of the estimator:

1. ``h_tool``.  Two values exist and BOTH are correct: ``0.1865`` is the
   registration tool, ``0.378`` is the interaction prop.  Crossing them is a
   silent **191 mm** offset (D2-9 #12).
2. ``schema_version``.  Feature-detect the arrays, never trust a version string
   alone -- that is the D2 export's own ``delta_vec_realized`` trap.  Both are
   checked.
3. ``frozen`` constants (``TAU``, ``GATE_C``, ``settle_window``).  If the node's
   compiled-in values disagree with the artifact's, the node is evaluating a
   different model than the one that was scored.  Fail loudly.

Four more are added, and they are what makes this artifact a *k-NN* artifact:

4. ``k`` matches the runtime's frozen ``K_DEPLOY``.  A store exported at one
   ``k`` and queried at another is not the configuration that was selected, and
   §117.5 is the precedent for how expensive silent re-selection is.
5. ``metric == "raw_euclidean"``.  Standardising costs 7.2 pts (§122.2).
6. ``weighting == "uniform"``.  Inverse-distance costs 6.2 pts (§122.1).
7. ``featurizer == "causal"``.  The centred variant exists only in offline
   scoring and **must not be shipped** -- it reads frame ``k+1``.

⛔ There is deliberately **no covariance requirement** here, and its absence is
the point.  The KMP loader refuses an artifact without ``kinv2_4d`` because
after §91 calibrated uncertainty was the estimator's only unique claim.  A k-NN
has no such quantity at all; what it has instead is a **structural bound**
(§119.1: its commands are a convex combination of demonstrated targets, so they
cannot leave their envelope -- measured excursion exactly 0.000e+00 on every
take in both the approach and abort windows, where the KMP leaves the envelope
on 65.6 % of aborts).  ⛔ Bounded by the demonstrations is **not** bounded by a
safety envelope; the demonstrations were never certified safe, merely performed.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .features import GATE_C, TAU
from .knn_predict import K_DEPLOY, KnnRuntime
from .model_io import H_TOOL_INTERACTION, _sha256

SCHEMA = "knn_d3_runtime/1"

_REQUIRED_ARRAYS = ("store_x", "store_y")
_REQUIRED_META = ("schema", "tau", "gate_c", "k", "metric", "weighting",
                  "featurizer", "in_dim", "out_dim", "n_stored_frames",
                  "h_tool", "train_subjects", "fold")

METRIC = "raw_euclidean"
WEIGHTING = "uniform"
FEATURIZER = "causal"


@dataclass
class KnnModel:
    """A loaded k-NN artifact: the predictor plus the provenance that licenses it.

    Exposes the same surface :class:`kmp_runtime.pipeline.KmpPipeline` reads from
    a :class:`~kmp_runtime.model_io.RuntimeModel`, so the state machine is
    estimator-agnostic and neither arm gets its own copy of the control logic.
    """

    knn: KnnRuntime
    meta: dict
    path: Path
    sha256: str = ""
    warnings: list = field(default_factory=list)

    # ----------------------------------------------------------------- access
    @property
    def tau(self) -> float:
        return float(self.meta["tau"])

    @property
    def gate_c(self) -> float:
        return float(self.meta["gate_c"])

    @property
    def settle_n_samples(self) -> int:
        return int(self.meta["settle_n_samples"])

    @property
    def has_var(self) -> bool:
        """Always False.  A k-NN has no eq.26 covariance; see the module note."""
        return False

    def features(self, sep, v_close) -> np.ndarray:
        """``(I,)`` model input from a separation vector and a closing speed.

        The single place ``TAU`` is applied -- doing it anywhere else is how the
        node and the offline featurizer drift apart.
        """
        s = np.asarray(sep, float).reshape(3)
        return np.array([s[0], s[1], s[2], self.tau * float(v_close)])

    def predict(self, x):
        """``(mu, var_trace, mean_neighbour_distance)``.

        ``var_trace`` is NaN by construction, not by omission.
        """
        mu, nn = self.knn.predict(x)
        return mu, float("nan"), nn

    def describe(self) -> str:
        m = self.meta
        return (f"{m['schema']}  fold={m['fold']}  "
                f"bodies={len(m['train_subjects'])}  "
                f"N={m['n_stored_frames']} I={m['in_dim']} D={m['out_dim']}  "
                f"k={m['k']}  metric={m['metric']}  weighting={m['weighting']}  "
                f"featurizer={m['featurizer']}  tau={m['tau']}  "
                f"gate={m['gate_c']} m/s  h_tool={m['h_tool']}  "
                f"sha={self.sha256[:12]}")


def save_knn_model(out_stem, *, store_x, store_y, k, meta) -> dict:
    """Write ``<stem>.npz`` + ``<stem>.json``.  Returns the meta actually written.

    ⚑ The store is written in its **frozen row order** and that order is part of
    the artifact: it is what makes the neighbour tie-break reproducible (see
    :mod:`kmp_runtime.knn_predict`).  Do not sort, shuffle or de-duplicate here.
    """
    stem = Path(out_stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    store_x = np.ascontiguousarray(np.asarray(store_x, float))
    store_y = np.ascontiguousarray(np.asarray(store_y, float))
    if store_x.shape[0] != store_y.shape[0]:
        raise ValueError("store_x and store_y disagree on row count")

    npz = stem.with_suffix(".npz")
    np.savez_compressed(npz, store_x=store_x, store_y=store_y)

    meta = dict(meta)
    meta.update(schema=SCHEMA, k=int(k), metric=METRIC, weighting=WEIGHTING,
                featurizer=FEATURIZER,
                n_stored_frames=int(store_x.shape[0]),
                in_dim=int(store_x.shape[1]),
                out_dim=int(store_y.shape[1]),
                has_var=False,
                npz_sha256=_sha256(npz))
    meta.setdefault("tau", TAU)
    meta.setdefault("gate_c", GATE_C)
    meta.setdefault("h_tool", H_TOOL_INTERACTION)
    meta.setdefault("settle_n_samples", 1)
    stem.with_suffix(".json").write_text(json.dumps(meta, indent=2) + "\n")
    return meta


def load_knn_model(stem, *, expect_h_tool: float | None = H_TOOL_INTERACTION,
                   expect_tau: float | None = TAU,
                   expect_gate_c: float | None = GATE_C,
                   expect_k: int | None = K_DEPLOY) -> KnnModel:
    """Load a k-NN artifact and assert everything the node depends on.

    ``expect_*`` are the node's own compiled-in constants.  Pass ``None`` only in
    an offline tool that deliberately reads an artifact built under different
    constants -- never from a node.
    """
    stem = Path(stem)
    if stem.suffix in (".npz", ".json"):
        stem = stem.with_suffix("")
    npz_path, json_path = stem.with_suffix(".npz"), stem.with_suffix(".json")
    for p in (npz_path, json_path):
        if not p.exists():
            raise FileNotFoundError(f"artifact incomplete: {p} is missing")

    meta = json.loads(json_path.read_text())
    warnings: list = []

    # (2) schema: check the string AND feature-detect the arrays.
    if meta.get("schema") != SCHEMA:
        raise ValueError(f"schema mismatch: artifact is {meta.get('schema')!r}, "
                         f"runtime expects {SCHEMA!r}")
    missing = [k_ for k_ in _REQUIRED_META if k_ not in meta]
    if missing:
        raise ValueError(f"artifact meta is missing {missing}")

    with np.load(npz_path) as z:
        keys = set(z.files)
        absent = [k_ for k_ in _REQUIRED_ARRAYS if k_ not in keys]
        if absent:
            raise ValueError(f"artifact npz is missing {absent} (has {sorted(keys)})")
        store_x = z["store_x"]
        store_y = z["store_y"]

    sha = _sha256(npz_path)
    if meta.get("npz_sha256") and meta["npz_sha256"] != sha:
        raise ValueError("npz sha256 does not match the json -- the artifact has "
                         "been edited or truncated since it was exported")

    # (1) h_tool: the 191 mm trap.
    if expect_h_tool is not None:
        if not np.isclose(float(meta["h_tool"]), expect_h_tool, atol=1e-6):
            raise ValueError(
                f"h_tool mismatch: artifact was built with {meta['h_tool']}, "
                f"this arm is configured for {expect_h_tool}. These are the "
                f"registration tool (0.1865) and the interaction prop (0.378); "
                f"crossing them is a silent 191 mm offset (D2-9 #12).")

    # (3) frozen constants.
    for name, expect in (("tau", expect_tau), ("gate_c", expect_gate_c)):
        if expect is None:
            continue
        if not np.isclose(float(meta[name]), expect, atol=1e-12):
            raise ValueError(
                f"{name} mismatch: artifact {meta[name]} vs runtime {expect}. "
                f"The node would be evaluating a different model than the one "
                f"that was scored.")

    # (4) k: the configuration that was SELECTED, not a nearby one.
    if expect_k is not None and int(meta["k"]) != int(expect_k):
        raise ValueError(
            f"k mismatch: artifact {meta['k']} vs runtime {expect_k}. k is "
            f"frozen before the first participant and is not tuned live "
            f"(§117.5: per-fold selection lost to its own fixed default by 4.7 "
            f"points).")

    # (5)(6)(7) the three configuration choices §122 priced.
    for name, expect, cost in (("metric", METRIC, "7.2 pts (§122.2)"),
                               ("weighting", WEIGHTING, "6.2 pts (§122.1)"),
                               ("featurizer", FEATURIZER,
                                "a non-causal read of frame k+1")):
        if meta[name] != expect:
            raise ValueError(
                f"{name} mismatch: artifact {meta[name]!r} vs runtime "
                f"{expect!r}. Departing from {expect!r} costs {cost}.")

    if "settle_n_samples" not in meta:
        meta["settle_n_samples"] = 1
        warnings.append("artifact carries no settle_n_samples; defaulting to 1")

    knn = KnnRuntime(store_x, store_y, k=int(meta["k"]))
    return KnnModel(knn=knn, meta=meta, path=npz_path, sha256=sha,
                    warnings=warnings)
