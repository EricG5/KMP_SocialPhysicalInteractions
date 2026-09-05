"""Live featurizer — the commit frame, the closing-speed channel, and the gate.

Every constant here is frozen and must match the artifact it is used with; the
loader asserts that.  Nothing in this file may look ahead in time.

⚑ THE ONE PLACE THE OFFLINE PIPELINE IS NOT CAUSAL
---------------------------------------------------
``frames.commitrel.closing_speed_d2`` differentiates with ``np.gradient``, a
**centred** difference: the value at frame *k* reads frames *k-1* and *k+1*.  A
live node has no *k+1*.  Both estimators live here:

* :func:`centred_closing_speed` — bit-identical to the offline path.  It exists
  so the port can be proven equivalent to the frozen prediction cache, and it is
  the ONLY thing the export gate is allowed to use.
* :class:`CausalClosingSpeed` — a backward least-squares slope over the same
  *span* the centred difference covers.  Matching the span rather than the sample
  count keeps the noise properties comparable; the cost is a group delay of about
  one frame (~4.2 ms at 240 Hz), which is **below the corpus's own ~25 ms
  cross-stream ceiling** (D2-5) and must be reported that way, not as if it were
  resolved.

The difference between the two is measured by ``experiments.d2_causal_check``.
It is a port-equivalence question, not a corpus claim.
"""

from __future__ import annotations

from collections import deque

import numpy as np

# Scales m/s into "metres of 100 ms lookahead" so one kernel width serves both
# input blocks.  Frozen; matches experiments.features_d2.TAU.
TAU = 0.1

# §57 deployment configuration: gate the output on the INPUT closing speed.
GATE_C = 0.10                 # m/s

# Sanity bound on the capture clock.  D2's dt is 4.167 ms median with ONE frame
# above 20 ms across all 290 segments (D2-9 #9), so anything past this is a
# stream defect, not a slow frame.
MAX_DT_S = 0.020


# --------------------------------------------------------------------------- #
# the commit frame                                                            #
# --------------------------------------------------------------------------- #
class CommitFrame:
    """The commit-relative model frame (D2-4), latched once at commit.

    ::

        origin   = achieved-FK EE position at the prop CONTACT FACE
        vertical = up_base (base +X is up on this corpus)
        +X       = horizontal robot->FIST bearing
        +Y       = up x X

    Everything it needs is available the instant the arm arrives — nothing here
    reads the future.  **The fist's own orientation is deliberately unused**: the
    hand fixture carries donning and roll noise, and a frame built on it
    propagates that into every input sample.

    ⚑ NOT interchangeable with the derivation frame (robot->TORSO bearing), which
    is what ``delta_vec`` lives in.  Measured separation +9.2 deg to +10.1 deg
    across the five subjects.  A consumer that assumes one frame throughout
    mis-attributes the entire lateral ladder.
    """

    def __init__(self, p0, p_fist_at_commit, up_base):
        a = np.asarray(p0, float).reshape(3)
        z = np.asarray(up_base, float).reshape(3)
        nz = np.linalg.norm(z)
        if nz < 1e-9:
            raise ValueError("up_base is degenerate")
        z = z / nz
        b = np.asarray(p_fist_at_commit, float).reshape(3) - a
        b = b - np.dot(b, z) * z                      # horizontal component only
        n = np.linalg.norm(b)
        if n <= 1e-6:                                 # fist directly above commit
            # ⚑ Pick the basis axis LEAST parallel to `z`, never a fixed one.
            # A hard-coded [1,0,0] fallback is itself degenerate on this robot:
            # base +X IS up (D2-4), so an exactly axis-aligned `up_base` --
            # which a node may well hard-code -- makes the rescue vector zero
            # and yields a NaN frame that then poisons every sample in the
            # segment. Measured up_base is [0.999, 0.005, -0.041], so the old
            # fallback happened to survive on real data and would have failed
            # on a plausible integration shortcut.
            axis = np.zeros(3)
            axis[int(np.argmin(np.abs(z)))] = 1.0
            b = axis - np.dot(axis, z) * z
            n = np.linalg.norm(b)
        if not np.isfinite(n) or n <= 1e-9:
            raise ValueError(
                "commit frame is degenerate: the horizontal robot->fist bearing "
                "could not be constructed from p0, p_fist_at_commit and up_base. "
                "⛔ Refuse to latch rather than build a NaN frame — it would "
                "silently poison every sample in the segment.")
        x = b / n
        y = np.cross(z, x)
        self.p0 = a
        self.R = np.column_stack([x, y, z])           # basis as COLUMNS

    def separation(self, p_fist) -> np.ndarray:
        """``(3,)`` fist position in the commit frame.

        Measured to the **frozen commit**, not to the live EE — matching how the
        model was trained.  Separation from the live EE makes the map a feedback
        law and is a different question (``sep_to='live_ee'`` offline); it is not
        what was scored.
        """
        return (np.asarray(p_fist, float).reshape(3) - self.p0) @ self.R

    def to_base(self, correction) -> np.ndarray:
        """``(3,)`` commit-frame correction -> absolute EE position in base.

        ⚑ **The rotation is not optional.**  A commit-frame displacement added
        straight to a base-frame origin is the axis permutation that took D1
        gate 3 from FAIL to PASS when it was fixed.
        """
        return np.asarray(correction, float).reshape(3) @ self.R.T + self.p0

    def as_dict(self) -> dict:
        return dict(p0=self.p0.tolist(), R_base=self.R.tolist())


def to_base(correction, p0, R_base) -> np.ndarray:
    """Batch form: ``(3, N)`` correction -> ``(N, 3)`` base positions.

    Kept signature-compatible with ``eval.d1_arrival.to_base`` so the gate can
    compare against the cache without an adapter.
    """
    return np.asarray(correction).T @ np.asarray(R_base).T + np.asarray(p0)


# --------------------------------------------------------------------------- #
# the closing-speed channel                                                   #
# --------------------------------------------------------------------------- #
def centred_closing_speed(sep, t_native) -> np.ndarray:
    """``(T,)`` closing speed, positive = approaching.  **NON-CAUSAL.**

    Bit-identical to ``frames.commitrel.closing_speed_d2``.  Offline gating only
    -- never call this from a node.

    The stall repair is deliberately not applied (D2-9 #9): it is a D1-legacy fix
    for a sender defect that is fixed at source, and applying a repair to a clean
    stream is an unpriced smoother on the channel that carries the timing claim.
    """
    sep = np.asarray(sep, dtype=float)
    if sep.shape[0] != 3:
        sep = sep.T
    t = np.asarray(t_native, dtype=float)
    v = np.gradient(sep, t, axis=1)              # (3, T), true m/s
    n = np.linalg.norm(sep, axis=0)
    u = sep / np.maximum(n, 1e-9)
    return -np.sum(u * v, axis=0)                # + = closing


class CausalClosingSpeed:
    """Online closing speed from a backward least-squares slope.  **CAUSAL.**

    ``span`` is the number of samples in the regression window.  The default 3
    covers the same time span the centred difference does (k-1 .. k+1), so the
    two see the same amount of signal; the causal one just sees it later.

    Returns ``(v_close, ok)``.  ``ok`` is False while the buffer is filling or
    when the capture clock has stalled past :data:`MAX_DT_S` -- the caller must
    treat a stale sample as *no measurement*, never as zero closing speed, or a
    dropout silently disarms the gate.
    """

    def __init__(self, span: int = 3, max_dt_s: float = MAX_DT_S):
        if span < 2:
            raise ValueError("span must be >= 2")
        self.span = int(span)
        self.max_dt_s = float(max_dt_s)
        self._t = deque(maxlen=self.span)
        self._s = deque(maxlen=self.span)
        self.last_dt = float("nan")

    def reset(self) -> None:
        self._t.clear()
        self._s.clear()
        self.last_dt = float("nan")

    def update(self, t_native: float, sep):
        """Push one sample on the CAPTURE clock.  Returns ``(v_close, ok)``.

        ⚑ ``t_native`` must be the reconstructed capture clock, never bag/arrival
        time.  Sub-millisecond arrival intervals are the block-then-burst
        signature and yield 70 m/s for a 2.6 m/s hand -- a 13x error that looks
        plausible until plotted (D2-5).
        """
        s = np.asarray(sep, float).reshape(3)
        t = float(t_native)
        if self._t:
            self.last_dt = t - self._t[-1]
            if not (0.0 < self.last_dt <= self.max_dt_s):
                # A stall or a non-monotonic stamp: drop the history rather than
                # differentiate across the gap.
                self.reset()
                self._t.append(t)
                self._s.append(s)
                return float("nan"), False
        self._t.append(t)
        self._s.append(s)
        if len(self._t) < self.span:
            return float("nan"), False

        tt = np.asarray(self._t, float)
        ss = np.asarray(self._s, float)                  # (span, 3)
        tt = tt - tt[-1]                                 # condition the fit
        denom = float(np.dot(tt - tt.mean(), tt - tt.mean()))
        if denom <= 0.0:
            return float("nan"), False
        v = ((tt - tt.mean()) @ (ss - ss.mean(axis=0))) / denom   # (3,) m/s
        n = float(np.linalg.norm(s))
        u = s / max(n, 1e-9)
        return float(-np.dot(u, v)), True


# --------------------------------------------------------------------------- #
# the gate                                                                    #
# --------------------------------------------------------------------------- #
class GateLatch:
    """The §57 closing-speed gate: zero output until the INPUT has moved.

    ``armed = cumsum(closing > C) > 0`` -- a latch, already causal, and it reads
    **only the input**.  That is what makes it a deployment state machine rather
    than an output filter, and it is why it cannot be fooled by the bias it
    suppresses.

    It takes hold creep 5.95 -> 0.00 mm and *improves* launch timing
    (-67 -> -33 ms).  One stated cost: late launches rise 29% -> ~33%, and late
    is the worse direction.

    ⚑ An output deadband is the WRONG fix and must not be substituted.  A hard
    deadband at 10 mm looks free on every column only because the deadband
    threshold equals the launch-detection threshold, so the metric is blind to it
    by construction.
    """

    def __init__(self, threshold: float = GATE_C):
        self.threshold = float(threshold)
        self.armed = False

    def reset(self) -> None:
        self.armed = False

    def update(self, v_close: float, ok: bool = True) -> bool:
        """Latch on a valid sample above threshold.  A bad sample never arms."""
        if ok and np.isfinite(v_close) and v_close > self.threshold:
            self.armed = True
        return self.armed

    def apply(self, correction) -> np.ndarray:
        """Zero the correction until armed."""
        c = np.asarray(correction, float)
        return c if self.armed else np.zeros_like(c)


def apply_gate_batch(pred, closing, threshold: float = GATE_C) -> np.ndarray:
    """Offline batch form of the gate, for the export reproduction gate.

    Identical to ``experiments.d2_deadband.apply_variant(..., 'gate', C)``.
    """
    armed = np.cumsum(np.asarray(closing, float) > threshold) > 0
    return np.asarray(pred, float) * armed


# --------------------------------------------------------------------------- #
# the settle window                                                           #
# --------------------------------------------------------------------------- #
class SettleWindow:
    """Accumulates EE pose over the ``at_switch`` window to latch the commit.

    The frame's origin should be where the arm actually IS when the segment
    starts, so the origin is the **median** over the window (robust to a single
    bad FK sample) and the attitude is the quaternion mean.

    ⚑ The window length must match the artifact's ``settle_n_samples`` or the
    origin moves and every correction inherits the offset.
    """

    def __init__(self, n_samples: int):
        self.n = int(n_samples)
        self._p: list = []
        self._q: list = []

    def reset(self) -> None:
        self._p.clear()
        self._q.clear()

    @property
    def full(self) -> bool:
        return len(self._p) >= self.n

    def push(self, p_ee, q_ee=None) -> None:
        self._p.append(np.asarray(p_ee, float).reshape(3))
        if q_ee is not None:
            self._q.append(np.asarray(q_ee, float).reshape(4))

    def origin(self) -> np.ndarray:
        if not self._p:
            raise RuntimeError("settle window is empty")
        return np.median(np.asarray(self._p), axis=0)

    def attitude(self) -> np.ndarray:
        """Quaternion mean (xyzw) by the leading eigenvector of the outer-product
        sum -- sign-ambiguity safe, unlike a componentwise average.

        ⚑ Quaternions are scalar-last ``xyzw`` on every ROS topic; the
        ``intprim_py3`` heritage is scalar-first ``wxyz``.  Audit every
        conversion (track-C invariant 1).
        """
        if not self._q:
            raise RuntimeError("settle window carries no orientation")
        Q = np.asarray(self._q, float)
        Q = Q / np.linalg.norm(Q, axis=1, keepdims=True)
        w, V = np.linalg.eigh(Q.T @ Q)
        q = V[:, int(np.argmax(w))]
        return q if q[3] >= 0 else -q
