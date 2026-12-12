"""Versioned episode-level research records for multi-robot VLA experiments.

Ground-truth labels are stored separately from online signals so they cannot
accidentally become detector or diagnosis inputs.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
import json
import math
from pathlib import Path
from typing import Any, Mapping


class EpisodeEventKind(str, Enum):
    OBSERVATION = "observation"
    PROPOSAL = "proposal"
    DETECTOR = "detector"
    COMMUNICATION = "communication"
    DIAGNOSIS = "diagnosis"
    SAFETY_DECISION = "safety_decision"
    EXECUTION = "execution"
    OUTCOME = "outcome"
    GROUND_TRUTH = "ground_truth"


def _non_empty(value: Any, name: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")


def _finite_time(value: Any, name: str = "timestamp") -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be numeric")
    if not math.isfinite(float(value)) or value < 0:
        raise ValueError(f"{name} must be finite and non-negative")


def _json_value(value: Any, path: str = "payload") -> Any:
    """Validate strict JSON-compatible metadata and reject NaN/Inf."""
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(f"{path} contains a non-finite number")
        return value
    if isinstance(value, (list, tuple)):
        return [_json_value(item, f"{path}[]") for item in value]
    if isinstance(value, Mapping):
        result = {}
        for key, item in value.items():
            _non_empty(key, f"{path} key")
            result[key] = _json_value(item, f"{path}.{key}")
        return result
    raise ValueError(f"{path} contains non-JSON value {type(value).__name__}")


@dataclass(frozen=True)
class EpisodeEvent:
    """One timestamped event; online evidence and ground truth are distinct."""

    event_id: str
    episode_id: str
    robot_id: str
    step_index: int
    timestamp: float
    kind: EpisodeEventKind
    payload: Mapping[str, Any] = field(default_factory=dict)
    source_ids: tuple[str, ...] = ()
    ground_truth_only: bool = False

    def __post_init__(self) -> None:
        for name in ("event_id", "episode_id", "robot_id"):
            _non_empty(getattr(self, name), name)
        if isinstance(self.step_index, bool) or not isinstance(self.step_index, int) or self.step_index < 0:
            raise ValueError("step_index must be a non-negative integer")
        _finite_time(self.timestamp)
        if not isinstance(self.kind, EpisodeEventKind):
            raise ValueError("kind must be an EpisodeEventKind")
        if not isinstance(self.payload, Mapping):
            raise ValueError("payload must be a mapping")
        _json_value(self.payload)
        if not isinstance(self.source_ids, tuple):
            raise ValueError("source_ids must be a tuple")
        for source_id in self.source_ids:
            _non_empty(source_id, "source_id")
        if type(self.ground_truth_only) is not bool:
            raise ValueError("ground_truth_only must be bool")
        if self.kind is EpisodeEventKind.GROUND_TRUTH and not self.ground_truth_only:
            raise ValueError("ground_truth events must be marked ground_truth_only")
        if self.ground_truth_only and self.kind is not EpisodeEventKind.GROUND_TRUTH:
            raise ValueError("only ground_truth events may be ground_truth_only")


@dataclass(frozen=True)
class EpisodeTrace:
    """Ordered event collection for one episode, with no implicit label leakage."""

    episode_id: str
    events: tuple[EpisodeEvent, ...]

    def __post_init__(self) -> None:
        _non_empty(self.episode_id, "episode_id")
        if not isinstance(self.events, tuple):
            raise ValueError("events must be a tuple")
        seen_ids: set[str] = set()
        last_timestamp = -1.0
        for event in self.events:
            if not isinstance(event, EpisodeEvent):
                raise ValueError("events must contain EpisodeEvent values")
            if event.episode_id != self.episode_id:
                raise ValueError("all events must belong to the trace episode")
            if event.event_id in seen_ids:
                raise ValueError("event_id values must be unique within an episode")
            if event.timestamp < last_timestamp:
                raise ValueError("events must be ordered by non-decreasing timestamp")
            seen_ids.add(event.event_id)
            last_timestamp = event.timestamp

    def online_events(self) -> tuple[EpisodeEvent, ...]:
        """Return evidence available online; never exposes ground-truth labels."""
        return tuple(event for event in self.events if not event.ground_truth_only)

    def ground_truth_events(self) -> tuple[EpisodeEvent, ...]:
        """Return labels intended only for offline evaluation."""
        return tuple(event for event in self.events if event.ground_truth_only)

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": "vla-team-episode-0.1",
            "episode_id": self.episode_id,
            "events": [
                {
                    **asdict(event),
                    "kind": event.kind.value,
                    "source_ids": list(event.source_ids),
                }
                for event in self.events
            ],
        }


@dataclass(frozen=True)
class ExperimentManifest:
    """Minimum provenance needed to identify and reproduce an experiment."""

    run_id: str
    git_commit: str
    config: Mapping[str, Any]
    seed: int
    protocol: str
    model_id: str | None = None
    checkpoint_revision: str | None = None
    dataset_id: str | None = None
    dataset_revision: str | None = None
    split: str | None = None
    code_version: str = "vla-team-manifest-0.1"
    environment: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for name in ("run_id", "git_commit", "protocol", "code_version"):
            _non_empty(getattr(self, name), name)
        if isinstance(self.seed, bool) or not isinstance(self.seed, int):
            raise ValueError("seed must be an integer")
        if not isinstance(self.config, Mapping) or not isinstance(self.environment, Mapping):
            raise ValueError("config and environment must be mappings")
        _json_value(self.config, "config")
        _json_value(self.environment, "environment")
        for name in ("model_id", "checkpoint_revision", "dataset_id", "dataset_revision", "split"):
            value = getattr(self, name)
            if value is not None:
                _non_empty(value, name)

    def to_dict(self) -> dict[str, Any]:
        return {"schema_version": "vla-team-manifest-0.1", **asdict(self)}

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), sort_keys=True, allow_nan=False, separators=(",", ":"))

    def write_json(self, path: str | Path) -> Path:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(self.to_json() + "\n", encoding="utf-8")
        return target
