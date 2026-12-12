"""Backend-neutral contract for real Vision-Language-Action model adapters.

This module deliberately has no ML-framework dependency. Concrete adapters for
OpenVLA, pi0/pi0.5, or another checkpoint belong in optional integration
modules and must satisfy this contract without changing the research core.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Mapping, Protocol, runtime_checkable


Scalar = str | int | float | bool | None | tuple[float, ...]
Payload = Mapping[str, Scalar]
ObservationPayload = Mapping[str, object]


@dataclass(frozen=True)
class VLAObservation:
    episode_id: str
    robot_id: str
    step_index: int
    instruction: str
    observation: ObservationPayload
    model_context_id: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.episode_id, str) or not self.episode_id.strip():
            raise ValueError("episode_id must be a non-empty string")
        if not isinstance(self.robot_id, str) or not self.robot_id.strip():
            raise ValueError("robot_id must be a non-empty string")
        if isinstance(self.step_index, bool) or not isinstance(self.step_index, int) or self.step_index < 0:
            raise ValueError("step_index must be a non-negative integer")
        if not isinstance(self.instruction, str) or not self.instruction.strip():
            raise ValueError("instruction must be a non-empty string")
        if not isinstance(self.observation, Mapping):
            raise ValueError("observation must be a mapping")
        if any(not isinstance(key, str) or not key for key in self.observation):
            raise ValueError("observation keys must be non-empty strings")
        # Runtime observations may contain RGB arrays/tensors or framework objects.
        # Scalar floating-point metadata must nevertheless be finite.
        if any(isinstance(value, float) and not math.isfinite(value)
               for value in self.observation.values()):
            raise ValueError("observation scalar floats must be finite")


@dataclass(frozen=True)
class VLAActionProposal:
    episode_id: str
    robot_id: str
    step_index: int
    model_id: str
    action: Payload
    latent_features: tuple[float, ...] | None = None
    predicted_termination: bool = False

    def __post_init__(self) -> None:
        for name in ("episode_id", "robot_id", "model_id"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
        if isinstance(self.step_index, bool) or not isinstance(self.step_index, int) or self.step_index < 0:
            raise ValueError("step_index must be a non-negative integer")
        if not isinstance(self.action, Mapping) or not self.action:
            raise ValueError("action must be a non-empty mapping")
        if any(not isinstance(key, str) or not key for key in self.action):
            raise ValueError("action keys must be non-empty strings")
        for value in self.action.values():
            if isinstance(value, tuple):
                if not value or any(isinstance(item, bool) or not isinstance(item, (int, float))
                                    or not math.isfinite(float(item)) for item in value):
                    raise ValueError("action tuples must contain finite numeric values")
            elif value is not None and not isinstance(value, (str, int, float, bool)):
                raise ValueError("action values must be scalar or tuples of finite numbers")
            elif isinstance(value, float) and not math.isfinite(value):
                raise ValueError("action floats must be finite")
        if self.latent_features is not None:
            if not isinstance(self.latent_features, tuple) or not self.latent_features:
                raise ValueError("latent_features must be a non-empty tuple when provided")
            if any(isinstance(value, bool) or not isinstance(value, (int, float))
                   or not math.isfinite(float(value)) for value in self.latent_features):
                raise ValueError("latent_features must contain finite numeric values")
        if type(self.predicted_termination) is not bool:
            raise ValueError("predicted_termination must be bool")


@runtime_checkable
class VLAAdapter(Protocol):
    """Synchronous inference contract; implementations own model/device lifecycle."""

    @property
    def model_id(self) -> str:
        """Stable identifier including checkpoint/version."""

    def propose(self, observation: VLAObservation) -> VLAActionProposal:
        """Return a proposal; this method must not execute the action."""


class DeterministicStubVLA:
    """Test-only adapter; not a VLA model and not suitable for research results."""

    def __init__(self, model_id: str = "test-stub-v1") -> None:
        if not isinstance(model_id, str) or not model_id.strip():
            raise ValueError("model_id must be a non-empty string")
        self._model_id = model_id

    @property
    def model_id(self) -> str:
        return self._model_id

    def propose(self, observation: VLAObservation) -> VLAActionProposal:
        if not isinstance(observation, VLAObservation):
            raise TypeError("observation must be a VLAObservation")
        return VLAActionProposal(
            episode_id=observation.episode_id,
            robot_id=observation.robot_id,
            step_index=observation.step_index,
            model_id=self.model_id,
            action={"stub_action": "no-op"},
        )


def validate_adapter_output(
    observation: VLAObservation,
    proposal: VLAActionProposal,
) -> None:
    """Enforce identity/causality contract before a proposal enters monitoring."""
    if not isinstance(proposal, VLAActionProposal):
        raise TypeError("adapter must return VLAActionProposal")
    expected = (observation.episode_id, observation.robot_id, observation.step_index)
    actual = (proposal.episode_id, proposal.robot_id, proposal.step_index)
    if actual != expected:
        raise ValueError("proposal episode, robot and step must match its observation")
