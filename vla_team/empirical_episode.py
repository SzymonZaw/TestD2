"""Validated episode-level annotations for empirical multi-robot error analysis.

This module stores offline ground-truth labels separately from online signals.
It does not create labels or infer errors from perturbation conditions.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping
import json

SCHEMA_VERSION = "vla-team-empirical-episode-0.1"
ERROR_TYPES = ("perception", "action", "execution")
EXECUTION_MODES = ("offline_inference", "offline_replay", "simulation", "physical")


def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value


@dataclass(frozen=True)
class ErrorAnnotation:
    value: bool | None
    ground_truth_source: str
    labeler: str
    verification_status: str

    def __post_init__(self) -> None:
        if self.value is not None and type(self.value) is not bool:
            raise ValueError("error annotation value must be bool or null")
        _text(self.ground_truth_source, "ground_truth_source")
        _text(self.labeler, "labeler")
        if self.verification_status not in ("verified", "provisional", "unverified"):
            raise ValueError("verification_status must be verified, provisional, or unverified")

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "ErrorAnnotation":
        if not isinstance(value, Mapping):
            raise ValueError("each error annotation must be an object")
        expected = {"value", "ground_truth_source", "labeler", "verification_status"}
        if set(value) != expected:
            raise ValueError(f"annotation keys must be exactly {sorted(expected)}")
        return cls(**value)


@dataclass(frozen=True)
class RobotErrorLabels:
    robot_id: str
    errors: Mapping[str, ErrorAnnotation]

    def __post_init__(self) -> None:
        _text(self.robot_id, "robot_id")
        if not isinstance(self.errors, Mapping) or set(self.errors) != set(ERROR_TYPES):
            raise ValueError(f"errors must contain exactly {ERROR_TYPES}")
        for annotation in self.errors.values():
            if not isinstance(annotation, ErrorAnnotation):
                raise ValueError("errors must contain ErrorAnnotation values")

    @classmethod
    def from_dict(cls, robot_id: str, value: Mapping[str, Any]) -> "RobotErrorLabels":
        if not isinstance(value, Mapping) or set(value) != {"errors"}:
            raise ValueError("robot record must contain exactly an errors object")
        errors = value["errors"]
        if not isinstance(errors, Mapping) or set(errors) != set(ERROR_TYPES):
            raise ValueError(f"errors must contain exactly {ERROR_TYPES}")
        return cls(robot_id, {k: ErrorAnnotation.from_dict(v) for k, v in errors.items()})


@dataclass(frozen=True)
class EmpiricalTeamEpisode:
    episode_id: str
    cluster_id: str
    condition: str
    task_id: str
    execution_mode: str
    model_id: str
    checkpoint_revision: str | None
    robots: Mapping[str, RobotErrorLabels]
    robot_model_ids: Mapping[str, str] = field(default_factory=dict)
    robot_checkpoints: Mapping[str, str] = field(default_factory=dict)
    trace_refs: Mapping[str, tuple[str, ...]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for name in ("episode_id", "cluster_id", "condition", "task_id", "model_id"):
            _text(getattr(self, name), name)
        if self.execution_mode not in EXECUTION_MODES:
            raise ValueError(f"execution_mode must be one of {EXECUTION_MODES}")
        if self.checkpoint_revision is not None:
            _text(self.checkpoint_revision, "checkpoint_revision")
        if not isinstance(self.robots, Mapping) or len(self.robots) < 2:
            raise ValueError("at least two robot annotations are required")
        if set(self.robots) != {v.robot_id for v in self.robots.values()}:
            raise ValueError("robot mapping keys must match robot_id values")
        for mapping_name, mapping in (("robot_model_ids", self.robot_model_ids),
                                      ("robot_checkpoints", self.robot_checkpoints)):
            if mapping and (set(mapping) != set(self.robots) or
                            any(not isinstance(v, str) or not v.strip() for v in mapping.values())):
                raise ValueError(f"{mapping_name} must map every robot to a non-empty string")
        if self.trace_refs and (set(self.trace_refs) != set(self.robots) or
                                any(not isinstance(v, tuple) or not v or
                                    any(not isinstance(ref, str) or not ref.strip() for ref in v)
                                    for v in self.trace_refs.values())):
            raise ValueError("trace_refs must map every robot to a non-empty tuple of trace IDs")

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "EmpiricalTeamEpisode":
        expected = {"schema_version", "episode_id", "cluster_id", "condition",
                    "task_id", "execution_mode", "model_id", "checkpoint_revision", "robots"}
        optional = {"robot_model_ids", "robot_checkpoints", "trace_refs"}
        if not isinstance(value, Mapping) or not expected.issubset(value) or set(value) - expected - optional:
            raise ValueError(f"episode keys must include {sorted(expected)} and only optional {sorted(optional)}")
        if value["schema_version"] != SCHEMA_VERSION:
            raise ValueError(f"unsupported schema_version; expected {SCHEMA_VERSION}")
        robots = value["robots"]
        if not isinstance(robots, Mapping):
            raise ValueError("robots must be an object keyed by robot_id")
        return cls(
            episode_id=value["episode_id"], cluster_id=value["cluster_id"],
            condition=value["condition"], task_id=value["task_id"],
            execution_mode=value["execution_mode"], model_id=value["model_id"],
            checkpoint_revision=value["checkpoint_revision"],
            robots={rid: RobotErrorLabels.from_dict(rid, item) for rid, item in robots.items()},
            robot_model_ids=value.get("robot_model_ids", {}),
            robot_checkpoints=value.get("robot_checkpoints", {}),
            trace_refs={rid: tuple(refs) for rid, refs in value.get("trace_refs", {}).items()},
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": SCHEMA_VERSION, "episode_id": self.episode_id,
            "cluster_id": self.cluster_id, "condition": self.condition,
            "task_id": self.task_id, "execution_mode": self.execution_mode,
            "model_id": self.model_id, "checkpoint_revision": self.checkpoint_revision,
            "robot_model_ids": dict(self.robot_model_ids),
            "robot_checkpoints": dict(self.robot_checkpoints),
            "trace_refs": {rid: list(refs) for rid, refs in self.trace_refs.items()},
            "robots": {
                rid: {"errors": {
                    kind: {"value": ann.value, "ground_truth_source": ann.ground_truth_source,
                           "labeler": ann.labeler, "verification_status": ann.verification_status}
                    for kind, ann in robot.errors.items()
                }} for rid, robot in self.robots.items()
            },
        }


def load_jsonl(path: str) -> list[EmpiricalTeamEpisode]:
    """Load strict JSONL and reject duplicate episode IDs and malformed records."""
    records: list[EmpiricalTeamEpisode] = []
    seen: set[str] = set()
    with open(path, "r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                raw = json.loads(line)
                episode = EmpiricalTeamEpisode.from_dict(raw)
            except (json.JSONDecodeError, TypeError, ValueError) as exc:
                raise ValueError(f"{path}:{line_number}: {exc}") from exc
            if episode.episode_id in seen:
                raise ValueError(f"{path}:{line_number}: duplicate episode_id {episode.episode_id!r}")
            seen.add(episode.episode_id)
            records.append(episode)
    if not records:
        raise ValueError("input JSONL contains no episode records")
    return records
