"""Small, dependency-free domain contracts for synthetic VLA-team experiments.

These records describe experiment data; they are not a formal safety model.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import math


class FailureStage(str, Enum):
    PERCEPTION = "perception"
    SEMANTIC = "semantic"
    ACTION_PROPOSAL = "action_proposal"
    EXECUTION = "execution"
    OUTCOME = "outcome"


@dataclass(frozen=True)
class FailureLabel:
    """Ground-truth label for one robot at one episode/time point."""

    stage: FailureStage
    failed: bool
    robot_id: str | None = None
    cause_id: str | None = None
    unsafe: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.stage, FailureStage):
            raise ValueError("stage must be a FailureStage")
        if not isinstance(self.failed, bool) or not isinstance(self.unsafe, bool):
            raise ValueError("failed and unsafe must be bool values")
        if self.robot_id is not None and (not isinstance(self.robot_id, str) or not self.robot_id.strip()):
            raise ValueError("robot_id must be a non-empty string when supplied")
        if self.cause_id is not None and (not isinstance(self.cause_id, str) or not self.cause_id.strip()):
            raise ValueError("cause_id must be a non-empty string when supplied")
        if self.unsafe and not self.failed:
            raise ValueError("an unsafe failure label must also be a failure")


@dataclass(frozen=True)
class ObservationEvent:
    """Timestamped observation metadata; payloads remain adapter-owned."""

    episode_id: str
    robot_id: str
    timestamp: float
    source_id: str
    shared_source_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        for name in ("episode_id", "robot_id", "source_id"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
        if isinstance(self.timestamp, bool) or not isinstance(self.timestamp, (int, float)):
            raise ValueError("timestamp must be numeric")
        if not math.isfinite(float(self.timestamp)) or self.timestamp < 0:
            raise ValueError("timestamp must be finite and non-negative")
        if any(not isinstance(item, str) or not item.strip() for item in self.shared_source_ids):
            raise ValueError("shared_source_ids must contain non-empty strings")
