"""The deployment state machine — commit latch, gate, prediction, command.

Pure numpy: **no rclpy, no topics, no clock of its own.**  Everything time-like
is passed in.  That is deliberate — it is what lets the whole of the node's
decision logic be gated against the replay fixture in the workspace that owns the
corpus, leaving the ROS2 node a thin wrapper with nothing left to verify.

The KMP owns ``commit -> contact`` and nothing else (§32).  The DMP delivers the
arm to commit and owns the retreat; contact ends the segment.

::

    IDLE ──DMP reports commit reached──▶ SETTLE  (collect the at_switch window)
                                            │ window full
                                            ▼
                                          HOLD   gate closed: command = commit pose
                                            │ closing speed > GATE_C, once
                                            ▼
                                          ARMED  command = commit + KMP correction
                                            │ F/T contact
                                            ▼
                                          DONE   hand back to the DMP

Three behaviours that are decisions, not details
-------------------------------------------------
1. **HOLD commands the commit pose, not nothing.**  The hold is IN the training
   segment by design (D2-9 #2); commanding ``p0`` is what the model was fitted to
   output there.  Publishing nothing would leave the previous command latched.
2. **A stale or invalid input never arms the gate and never moves the arm.**  It
   holds the last command.  Treating a dropout as "closing speed 0" would
   silently hold the gate shut; treating it as a fresh sample would differentiate
   across the gap.
3. **Orientation is not learned.**  §61 found the channel a stereotyped profile
   (~0.3 deg added on a 3.4 deg correction), so the shipped model is
   position-only and the node commands the **latched commit attitude**, held.
   That is what was scored; inventing an orientation output here would be a
   model the tables do not cover.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

import numpy as np

from .features import CausalClosingSpeed, CommitFrame, GateLatch, SettleWindow


class State(str, Enum):
    IDLE = "idle"
    SETTLE = "settle"
    HOLD = "hold"
    ARMED = "armed"
    DONE = "done"


@dataclass
class Command:
    """One cycle's output.  ``valid`` False means *do not publish*."""

    valid: bool
    state: State
    position: np.ndarray | None = None      # base frame, metres
    orientation: np.ndarray | None = None   # xyzw, the latched commit attitude
    correction: np.ndarray | None = None    # commit frame, metres
    v_close: float = float("nan")
    var_trace: float = float("nan")
    # ⚑ The k-NN's off-support diagnostic; NaN on the KMP arm, which has the
    # eq.26 covariance in `var_trace` instead. ⛔ UNCALIBRATED -- publish it, do
    # not gate on it (§110: the covariance itself tracked support at only
    # rho = +0.24, so assume no better here).
    nn_dist: float = float("nan")
    armed: bool = False
    speed_mps: float = float("nan")         # commanded speed, for the B2 clamp
    reason: str = ""


class KmpPipeline:
    """Drive one interaction segment.

    ``model`` is a :class:`kmp_runtime.model_io.RuntimeModel`.  Every frozen
    constant (``tau``, ``gate_c``, ``causal_span``, ``settle_n_samples``) is read
    from the artifact, never hard-coded here -- a node that compiles in its own
    copy is evaluating a different model than the one that was scored.
    """

    def __init__(self, model, *, max_command_speed_mps: float | None = None):
        self.model = model
        self.span = int(model.meta.get("causal_span", 3))
        self.settle = SettleWindow(model.settle_n_samples)
        self.speed = CausalClosingSpeed(span=self.span)
        self.gate = GateLatch(model.gate_c)
        self.frame: CommitFrame | None = None
        self.q_commit: np.ndarray | None = None
        self.state = State.IDLE
        # B2: the CLIK controller clamps at max_linear_velocity (0.3 m/s in
        # kuka_control/config/controllers.yaml) while the gated KMP's commanded
        # v_peak is 0.284 m/s pooled and 0.391 m/s on D2_01. The node does NOT
        # clamp -- silently clipping is how "commanded" and "executed" drift
        # apart -- it reports the commanded speed so the clipping is visible.
        self.max_command_speed_mps = max_command_speed_mps
        self._last_p: np.ndarray | None = None
        self._last_t: float | None = None
        self.n_over_speed = 0

    # ------------------------------------------------------------------ state
    def reset(self) -> None:
        self.settle.reset()
        self.speed.reset()
        self.gate.reset()
        self.frame = None
        self.q_commit = None
        self.state = State.IDLE
        self._last_p = self._last_t = None
        self.n_over_speed = 0

    def begin_settle(self) -> None:
        """The DMP reports the arm has arrived at commit."""
        self.reset()
        self.state = State.SETTLE

    def push_settle(self, p_ee, q_ee) -> bool:
        """Feed one achieved-FK sample.  Returns True once the window is full."""
        if self.state is not State.SETTLE:
            raise RuntimeError(f"push_settle in state {self.state}")
        self.settle.push(p_ee, q_ee)
        return self.settle.full

    def latch(self, p_fist_at_commit, up_base) -> None:
        """Freeze the commit frame.  Nothing after this reads the future."""
        if not self.settle.full:
            raise RuntimeError("settle window is not full — latching here would "
                               "put the frame origin somewhere the arm was not")
        p0 = self.settle.origin()
        self.frame = CommitFrame(p0, p_fist_at_commit, up_base)
        self.q_commit = self.settle.attitude()
        self.state = State.HOLD

    def latch_direct(self, p0, q_commit, p_fist_at_commit, up_base) -> None:
        """Latch from an already-known commit pose.

        For replay, where the commit was recorded rather than observed.  A node
        driving a real arm should use :meth:`push_settle` + :meth:`latch` so the
        origin is where the arm actually **is** (D2-3: achieved FK, not the
        commanded pose -- commit accuracy is 0.89-1.23 mm but it is not zero).
        """
        self.reset()
        self.frame = CommitFrame(p0, p_fist_at_commit, up_base)
        self.q_commit = np.asarray(q_commit, float).reshape(4) \
            if q_commit is not None else None
        self.state = State.HOLD

    def contact(self) -> None:
        """F/T fired: the segment is over, the DMP owns the retreat."""
        self.state = State.DONE

    # ----------------------------------------------------------------- update
    def update(self, t_native: float, p_fist) -> Command:
        """One mocap frame in, one command out.

        ``t_native`` MUST be the reconstructed capture clock (D2-5).  Bag or
        arrival time yields 70 m/s for a 2.6 m/s hand.
        """
        if self.state in (State.IDLE, State.SETTLE, State.DONE):
            return Command(False, self.state, reason=f"not running ({self.state})")
        assert self.frame is not None

        # ⚑ REFUSE A NON-FINITE INPUT BEFORE IT REACHES THE ESTIMATOR.
        # Found by gate G4 (W-KNN-NODE): a dropped mocap frame arriving as NaN
        # does not degrade gracefully -- `cKDTree.query` RAISES, so the k-NN arm
        # died with a ValueError inside the control loop instead of holding.
        # ⛔ A crash at 240 Hz is strictly worse than a refusal, and the KMP arm
        # was no better: it propagated NaN into a published pose, which is the
        # silent version of the same fault. The guard belongs HERE, above the
        # estimator, so both arms inherit it and neither has to re-implement it.
        p_fist = np.asarray(p_fist, float).reshape(3)
        if not np.all(np.isfinite(p_fist)):
            return Command(
                False, self.state, v_close=float("nan"), armed=self.gate.armed,
                reason="observed fist pose is not finite (body lost or "
                       "unlabelled) — holding, never substituting")

        sep = self.frame.separation(p_fist)
        v, ok = self.speed.update(t_native, sep)
        if not ok:
            # No measurement. Hold the commit pose rather than guessing; a
            # dropout must not arm the gate and must not move the arm.
            return Command(
                False, self.state, v_close=float("nan"), armed=self.gate.armed,
                reason="closing-speed estimate not available "
                       "(buffer filling, or the capture clock stalled)")

        armed = self.gate.update(v, ok)
        self.state = State.ARMED if armed else State.HOLD

        x = self.model.features(sep, v)
        # ⚑ One call, both estimators. `RuntimeModel` (KMP) and `KnnModel` expose
        # the same `predict` surface, so the state machine -- the part that
        # carries state and is therefore the part a streaming gate must test --
        # is written ONCE and is identical on both arms.
        mu, var, nn = self.model.predict(x)

        corr = mu if armed else np.zeros_like(mu)
        pos = self.frame.to_base(corr)

        speed = float("nan")
        if self._last_p is not None and self._last_t is not None:
            dt = t_native - self._last_t
            if dt > 0:
                speed = float(np.linalg.norm(pos - self._last_p) / dt)
                if (self.max_command_speed_mps is not None
                        and speed > self.max_command_speed_mps):
                    self.n_over_speed += 1
        self._last_p, self._last_t = pos, t_native

        return Command(True, self.state, position=pos, orientation=self.q_commit,
                       correction=corr, v_close=float(v), var_trace=var,
                       nn_dist=nn, armed=armed, speed_mps=speed)
