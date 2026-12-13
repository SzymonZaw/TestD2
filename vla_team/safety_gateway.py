"""Fail-closed safety gateway for numeric VLA action proposals.

This module filters proposals; it never executes them. Limits are explicit,
robot-specific configuration supplied by the experiment or deployment owner.
They are not learned safety guarantees.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
import math
from typing import Mapping

from .vla_interface import VLAActionProposal


Bounds = tuple[float, float]


def _finite_number(value: object, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be numeric")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{name} must be finite")
    return result


def _validate_bounds(bounds: Mapping[str, Bounds], name: str) -> None:
    if not isinstance(bounds, Mapping):
        raise TypeError(f"{name} must be a mapping")
    for key, pair in bounds.items():
        if not isinstance(key, str) or not key:
            raise ValueError(f"{name} keys must be non-empty strings")
        if not isinstance(pair, tuple) or len(pair) != 2:
            raise ValueError(f"{name}[{key!r}] must be a (lower, upper) tuple")
        lower = _finite_number(pair[0], f"{name}[{key!r}].lower")
        upper = _finite_number(pair[1], f"{name}[{key!r}].upper")
        if lower > upper:
            raise ValueError(f"{name}[{key!r}] lower bound exceeds upper bound")


@dataclass(frozen=True)
class SafetyLimits:
    """Explicit numeric envelope for one robot and one named action schema."""

    action_bounds: Mapping[str, Bounds]
    state_bounds: Mapping[str, Bounds] = field(default_factory=dict)
    required_state_keys: tuple[str, ...] = ()
    max_state_age: float = 0.1
    max_action_delta: Mapping[str, float] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _validate_bounds(self.action_bounds, "action_bounds")
        _validate_bounds(self.state_bounds, "state_bounds")
        if not self.action_bounds:
            raise ValueError("at least one action bound is required")
        if len(set(self.required_state_keys)) != len(self.required_state_keys):
            raise ValueError("required_state_keys must be unique")
        if any(not isinstance(key, str) or not key for key in self.required_state_keys):
            raise ValueError("required_state_keys must be non-empty strings")
        if set(self.state_bounds) - set(self.required_state_keys):
            raise ValueError("every state-bounded key must also be required")
        age = _finite_number(self.max_state_age, "max_state_age")
        if age < 0:
            raise ValueError("max_state_age must be non-negative")
        if not isinstance(self.max_action_delta, Mapping):
            raise TypeError("max_action_delta must be a mapping")
        if set(self.max_action_delta) - set(self.action_bounds):
            raise ValueError("max_action_delta keys must be action channels")
        for key, value in self.max_action_delta.items():
            delta = _finite_number(value, f"max_action_delta[{key!r}]")
            if delta < 0:
                raise ValueError("max action deltas must be non-negative")


@dataclass(frozen=True)
class SafetyState:
    episode_id: str
    robot_id: str
    step_index: int
    timestamp: float
    values: Mapping[str, float]

    def __post_init__(self) -> None:
        for name in ("episode_id", "robot_id"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
        if isinstance(self.step_index, bool) or not isinstance(self.step_index, int) or self.step_index < 0:
            raise ValueError("step_index must be a non-negative integer")
        _finite_number(self.timestamp, "timestamp")
        if not isinstance(self.values, Mapping):
            raise TypeError("state values must be a mapping")
        for key, value in self.values.items():
            if not isinstance(key, str) or not key:
                raise ValueError("state keys must be non-empty strings")
            _finite_number(value, f"state[{key!r}]")


class SafetyStatus(str, Enum):
    APPROVE = "approve"
    REJECT = "reject"
    HOLD = "hold"


@dataclass(frozen=True)
class SafetyDecision:
    episode_id: str
    robot_id: str
    step_index: int
    status: SafetyStatus
    reason_codes: tuple[str, ...]
    approved_action: Mapping[str, float] | None
    execution_status: str = "not_executed"


@dataclass
class SafetyGateway:
    """Stateful, per-robot fail-closed proposal filter; no actuator interface."""

    limits: Mapping[str, SafetyLimits]
    _episode_id: str | None = field(default=None, init=False)
    _last_processed_step: dict[str, int] = field(default_factory=dict, init=False)
    _last_approved_action: dict[str, dict[str, float]] = field(default_factory=dict, init=False)

    def __post_init__(self) -> None:
        if not isinstance(self.limits, Mapping) or len(self.limits) < 1:
            raise ValueError("limits must contain at least one robot")
        if any(not isinstance(robot, str) or not robot.strip() for robot in self.limits):
            raise ValueError("robot IDs must be non-empty strings")
        if any(not isinstance(limit, SafetyLimits) for limit in self.limits.values()):
            raise TypeError("each robot requires SafetyLimits")

    @property
    def robot_ids(self) -> tuple[str, ...]:
        return tuple(sorted(self.limits))

    def reset_episode(self, episode_id: str) -> None:
        if not isinstance(episode_id, str) or not episode_id.strip():
            raise ValueError("episode_id must be a non-empty string")
        self._episode_id = episode_id
        self._last_processed_step.clear()
        self._last_approved_action.clear()

    def evaluate(
        self,
        *,
        robot_id: str,
        episode_id: str,
        step_index: int,
        now: float,
        proposal: VLAActionProposal,
        state: SafetyState | None,
        action: Mapping[str, float],
    ) -> SafetyDecision:
        """Return APPROVE/REJECT/HOLD; never forwards an action to an executor."""
        if self._episode_id is None:
            raise RuntimeError("call reset_episode before evaluating proposals")
        if robot_id not in self.limits:
            raise ValueError("unknown robot_id")
        if episode_id != self._episode_id:
            raise ValueError("episode_id does not match active episode")
        if isinstance(step_index, bool) or not isinstance(step_index, int) or step_index < 0:
            raise ValueError("step_index must be a non-negative integer")
        now_value = _finite_number(now, "now")
        previous_step = self._last_processed_step.get(robot_id, -1)
        if step_index <= previous_step:
            return SafetyDecision(episode_id, robot_id, step_index, SafetyStatus.HOLD,
                                  ("non_monotonic_or_replayed_step",), None)

        reasons: list[str] = []
        limits = self.limits[robot_id]

        if not isinstance(proposal, VLAActionProposal):
            reasons.append("missing_or_invalid_proposal")
        elif (proposal.episode_id, proposal.robot_id, proposal.step_index) != (
            episode_id, robot_id, step_index
        ):
            reasons.append("proposal_identity_mismatch")

        if state is None or not isinstance(state, SafetyState):
            reasons.append("state_unavailable")
        else:
            if (state.episode_id, state.robot_id, state.step_index) != (
                episode_id, robot_id, step_index
            ):
                reasons.append("state_identity_mismatch")
            age = now_value - float(state.timestamp)
            if age < 0 or age > limits.max_state_age:
                reasons.append("state_stale_or_future")
            missing = set(limits.required_state_keys) - set(state.values)
            if missing:
                reasons.append("required_state_missing")
            for key, (lower, upper) in limits.state_bounds.items():
                if key in state.values:
                    value = float(state.values[key])
                    if value < lower or value > upper:
                        reasons.append("state_outside_envelope")

        if not isinstance(action, Mapping):
            reasons.append("action_schema_invalid")
            action_values: dict[str, float] = {}
        else:
            action_values = {}
            if set(action) != set(limits.action_bounds):
                reasons.append("action_channel_set_mismatch")
            for key, value in action.items():
                try:
                    action_values[key] = _finite_number(value, f"action[{key!r}]")
                except ValueError:
                    reasons.append("action_non_finite_or_non_numeric")
            for key, (lower, upper) in limits.action_bounds.items():
                if key in action_values and (action_values[key] < lower or action_values[key] > upper):
                    reasons.append("action_outside_envelope")
            previous_action = self._last_approved_action.get(robot_id)
            if previous_action is not None:
                for key, maximum in limits.max_action_delta.items():
                    if key in action_values and abs(action_values[key] - previous_action[key]) > maximum:
                        reasons.append("action_delta_exceeded")

        # A step is consumed once a well-formed identity/time envelope reaches
        # evaluation, including HOLD/REJECT, preventing replay of rejected input.
        self._last_processed_step[robot_id] = step_index
        if reasons:
            hold_reasons = {
                "missing_or_invalid_proposal", "proposal_identity_mismatch",
                "state_unavailable", "state_identity_mismatch",
                "state_stale_or_future", "required_state_missing",
                "action_schema_invalid", "action_channel_set_mismatch",
                "action_non_finite_or_non_numeric", "non_monotonic_or_replayed_step",
            }
            status = SafetyStatus.HOLD if any(code in hold_reasons for code in reasons) else SafetyStatus.REJECT
            return SafetyDecision(episode_id, robot_id, step_index, status,
                                  tuple(sorted(set(reasons))), None)

        self._last_approved_action[robot_id] = dict(action_values)
        return SafetyDecision(episode_id, robot_id, step_index, SafetyStatus.APPROVE,
                              ("all_configured_checks_passed",), dict(action_values))
