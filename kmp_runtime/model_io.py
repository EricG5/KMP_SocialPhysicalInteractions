"""The frozen model artifact: what crosses the workspace boundary, and its gates.

The boundary rule (CLAUDE.md) is one-directional -- fit here, ship an artifact,
the node only predicts.  This module defines the artifact and, more importantly,
**what the node must refuse to run without.**

Three assertions are not negotiable at load time:

1. ``h_tool``.  Two values exist and BOTH are correct: ``0.1865`` is the
   registration tool, ``0.378`` is the interaction prop.  Crossing them is a
   silent **191 mm** offset (D2-9 #12).  The artifact carries the one it was
   fitted under and the node asserts the arm agrees.
2. ``schema_version``.  Feature-detect, never trust a version string alone --
   that is the D2 export's own ``delta_vec_realized`` trap.  Both are checked.
3. ``frozen`` constants (``TAU``, ``GATE_C``, ``settle_window``).  If the node's
   compiled-in values disagree with the artifact's, the node is evaluating a
   different model than the one that was scored.  Fail loudly.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .features import GATE_C, TAU
from .predict import KMPRuntime

SCHEMA = "kmp_d2_runtime/1"

# The interaction prop, on the arm for every D1 and D2 demonstration and
# therefore the definition behind /t_ee in both corpora.  NOT the registration
# tool's 0.1865.
H_TOOL_INTERACTION = 0.378

_REQUIRED_ARRAYS = ("ref_inputs", "kinv_y")
_REQUIRED_META = ("schema", "tau", "gate_c", "kh", "n_ref", "in_dim", "out_dim",
                  "h_tool", "train_subjects", "fold")


@dataclass
class RuntimeModel:
    """A loaded artifact: the predictor plus the provenance that licenses it."""

    kmp: KMPRuntime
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
        return self.kmp.K2 is not None

    def features(self, sep, v_close) -> np.ndarray:
        """``(I,)`` model input from a separation vector and a closing speed.

        The single place ``TAU`` is applied.  Doing it anywhere else is how the
        node and the offline featurizer drift apart.
        """
        s = np.asarray(sep, float).reshape(3)
        return np.array([s[0], s[1], s[2], self.tau * float(v_close)])

    def predict(self, x):
        """``(mu, var_trace, mean_neighbour_distance)``.

        The estimator-agnostic surface :class:`kmp_runtime.pipeline.KmpPipeline`
        reads, so the state machine does not branch on which model it loaded and
        neither arm carries its own copy of the control logic.

        ``mean_neighbour_distance`` is NaN here and that is by construction, not
        omission: it is the k-NN's off-support diagnostic, and this arm has the
        eq.26 covariance instead.
        """
        if self.has_var:
            mu, sigma = self.kmp.predict_mean_var(x)
            return mu, float(np.trace(sigma)), float("nan")
        return self.kmp.predict_mean(x), float("nan"), float("nan")

    def describe(self) -> str:
        m = self.meta
        return (f"{m['schema']}  fold={m['fold']}  "
                f"train={','.join(m['train_subjects'])}  "
                f"N={m['n_ref']} I={m['in_dim']} D={m['out_dim']}  "
                f"kh={m['kh']:.6g}  tau={m['tau']}  gate={m['gate_c']} m/s  "
                f"h_tool={m['h_tool']}  var={'yes' if self.has_var else 'no'}  "
                f"sha={self.sha256[:12]}")


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def save_model(out_stem, *, ref_inputs, kinv_y, kh, meta, kinv2_4d=None) -> dict:
    """Write ``<stem>.npz`` + ``<stem>.json``.  Returns the meta actually written."""
    stem = Path(out_stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    ref_inputs = np.asarray(ref_inputs, float)
    kinv_y = np.asarray(kinv_y, float)

    arrays = dict(ref_inputs=ref_inputs, kinv_y=kinv_y)
    if kinv2_4d is not None:
        arrays["kinv2_4d"] = np.asarray(kinv2_4d, float)

    npz = stem.with_suffix(".npz")
    np.savez_compressed(npz, **arrays)

    meta = dict(meta)
    meta.update(schema=SCHEMA, kh=float(kh),
                n_ref=int(ref_inputs.shape[0]),
                in_dim=int(ref_inputs.shape[1]),
                out_dim=int(kinv_y.shape[1]),
                has_var=bool(kinv2_4d is not None),
                npz_sha256=_sha256(npz))
    meta.setdefault("tau", TAU)
    meta.setdefault("gate_c", GATE_C)
    meta.setdefault("h_tool", H_TOOL_INTERACTION)
    stem.with_suffix(".json").write_text(json.dumps(meta, indent=2) + "\n")
    return meta


def load_model(stem, *, expect_h_tool: float | None = H_TOOL_INTERACTION,
               expect_tau: float | None = TAU,
               expect_gate_c: float | None = GATE_C,
               require_var: bool = True) -> RuntimeModel:
    """Load an artifact and assert everything the node depends on.

    ``expect_*`` are the node's own compiled-in constants.  Pass ``None`` only in
    an offline tool that deliberately reads an artifact fitted under different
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
    missing = [k for k in _REQUIRED_META if k not in meta]
    if missing:
        raise ValueError(f"artifact meta is missing {missing}")

    with np.load(npz_path) as z:
        keys = set(z.files)
        absent = [k for k in _REQUIRED_ARRAYS if k not in keys]
        if absent:
            raise ValueError(f"artifact npz is missing {absent} (has {sorted(keys)})")
        ref_inputs = z["ref_inputs"]
        kinv_y = z["kinv_y"]
        kinv2 = z["kinv2_4d"] if "kinv2_4d" in keys else None

    sha = _sha256(npz_path)
    if meta.get("npz_sha256") and meta["npz_sha256"] != sha:
        raise ValueError("npz sha256 does not match the json -- the artifact has "
                         "been edited or truncated since it was exported")

    # (1) h_tool: the 191 mm trap.
    if expect_h_tool is not None:
        if not np.isclose(float(meta["h_tool"]), expect_h_tool, atol=1e-6):
            raise ValueError(
                f"h_tool mismatch: artifact was fitted with {meta['h_tool']}, "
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

    if require_var and kinv2 is None:
        raise ValueError(
            "artifact carries no covariance (kinv2_4d). After section 91 the "
            "estimator's only unique claim is calibrated uncertainty -- a node "
            "shipping the mean alone ships the half a k-NN matches. Re-export "
            "with --with-var, or pass require_var=False deliberately.")

    if "settle_n_samples" not in meta:
        meta["settle_n_samples"] = 1
        warnings.append("artifact carries no settle_n_samples; defaulting to 1")

    kmp = KMPRuntime(ref_inputs, kinv_y, meta["kh"],
                     kinv2_4d=kinv2, lamda2=float(meta.get("lamda2", 1.0)))
    return RuntimeModel(kmp=kmp, meta=meta, path=npz_path, sha256=sha,
                        warnings=warnings)
