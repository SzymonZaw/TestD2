"""Versioned diagnosis evidence contract and adapter for role allocation.

The contract carries a diagnosis result and its provenance. It does not assert
that the evidence source is trustworthy, calibrated, independent, or physical.
Safety approvals and communication availability remain separate required inputs.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import math
from typing import Any, Mapping

from .team_reconfiguration import DiagnosisAwareRoleAllocator, ReconfigurationDecision

DIAGNOSIS_EVIDENCE_SCHEMA_VERSION = "vla-team-diagnosis-evidence-0.1"
_ALLOWED_STATUS = {"identified", "ambiguous", "unknown"}


@dataclass(frozen=True)
class DiagnosisEvidence:
    episode_id: str
    step_index: int
    timestamp_s: float
    diagnosis_status: str
    candidate_faulty_robots: tuple[str, ...]
    evidence_source: str
    window_start_step: int | None
    window_end_step: int | None
    observations_in_window: int

    def to_record(self) -> dict[str, Any]:
        return {
            "schema_version": DIAGNOSIS_EVIDENCE_SCHEMA_VERSION,
            "episode_id": self.episode_id,
            "step_index": self.step_index,
            "timestamp_s": self.timestamp_s,
            "diagnosis_status": self.diagnosis_status,
            "candidate_faulty_robots": list(self.candidate_faulty_robots),
            "evidence_source": self.evidence_source,
            "window_start_step": self.window_start_step,
            "window_end_step": self.window_end_step,
            "observations_in_window": self.observations_in_window,
        }


def parse_diagnosis_evidence(
    record: Mapping[str, Any], robot_ids: tuple[str, ...]
) -> DiagnosisEvidence:
    """Validate a diagnosis record before it can affect the role allocator."""
    expected = {
        "schema_version", "episode_id", "step_index", "timestamp_s",
        "diagnosis_status", "candidate_faulty_robots", "evidence_source",
        "window_start_step", "window_end_step", "observations_in_window",
    }
    if not isinstance(record, Mapping) or set(record) != expected:
        raise ValueError(f"diagnosis evidence keys must be exactly {sorted(expected)}")
    if record["schema_version"] != DIAGNOSIS_EVIDENCE_SCHEMA_VERSION:
        raise ValueError(f"schema_version must be {DIAGNOSIS_EVIDENCE_SCHEMA_VERSION}")
    episode_id = record["episode_id"]
    if not isinstance(episode_id, str) or not episode_id.strip():
        raise ValueError("episode_id must be a non-empty string")
    step = record["step_index"]
    if isinstance(step, bool) or not isinstance(step, int) or step < 0:
        raise ValueError("step_index must be a non-negative integer")
    timestamp = record["timestamp_s"]
    if (isinstance(timestamp, bool) or not isinstance(timestamp, (int, float))
            or not math.isfinite(float(timestamp)) or timestamp < 0):
        raise ValueError("timestamp_s must be finite and non-negative")
    status = record["diagnosis_status"]
    if not isinstance(status, str) or status not in _ALLOWED_STATUS:
        raise ValueError("diagnosis_status must be identified, ambiguous or unknown")
    candidates = record["candidate_faulty_robots"]
    if not isinstance(candidates, list) or any(
        not isinstance(robot, str) or robot not in robot_ids for robot in candidates
    ):
        raise ValueError("candidate_faulty_robots must be a list of configured robot IDs")
    if len(set(candidates)) != len(candidates):
        raise ValueError("candidate_faulty_robots must be unique")
    if status == "identified" and len(candidates) > 1:
        raise ValueError("identified diagnosis may contain at most one candidate")
    if status == "ambiguous" and not candidates:
        raise ValueError("ambiguous diagnosis must name at least one candidate")
    if status == "unknown" and candidates:
        raise ValueError("unknown diagnosis must not name candidate robots")
    source = record["evidence_source"]
    if not isinstance(source, str) or not source.strip():
        raise ValueError("evidence_source must be a non-empty string")
    start, end = record["window_start_step"], record["window_end_step"]
    count = record["observations_in_window"]
    if isinstance(count, bool) or not isinstance(count, int) or count < 0:
        raise ValueError("observations_in_window must be a non-negative integer")
    if (start is None) != (end is None):
        raise ValueError("window_start_step and window_end_step must both be null or integers")
    if start is None:
        if count != 0:
            raise ValueError("a null diagnosis window requires zero observations")
    else:
        if (isinstance(start, bool) or not isinstance(start, int) or start < 0
                or isinstance(end, bool) or not isinstance(end, int) or end < start):
            raise ValueError("diagnosis window steps are invalid")
        if end != step or count != end - start + 1:
            raise ValueError("diagnosis window must end at step_index and match observations_in_window")
    return DiagnosisEvidence(
        episode_id, step, float(timestamp), status, tuple(candidates), source,
        start, end, count,
    )


def make_diagnosis_evidence(
    *,
    robot_ids: tuple[str, ...],
    episode_id: str,
    step_index: int,
    timestamp_s: float,
    diagnosis_status: str,
    candidate_faulty_robots: tuple[str, ...],
    evidence_source: str,
    window_start_step: int | None,
    window_end_step: int | None,
    observations_in_window: int,
) -> dict[str, Any]:
    """Build and validate a canonical diagnosis evidence record."""
    record = {
        "schema_version": DIAGNOSIS_EVIDENCE_SCHEMA_VERSION,
        "episode_id": episode_id,
        "step_index": step_index,
        "timestamp_s": timestamp_s,
        "diagnosis_status": diagnosis_status,
        "candidate_faulty_robots": list(candidate_faulty_robots),
        "evidence_source": evidence_source,
        "window_start_step": window_start_step,
        "window_end_step": window_end_step,
        "observations_in_window": observations_in_window,
    }
    parse_diagnosis_evidence(record, robot_ids)
    return record



@dataclass
class DiagnosisReconfigurationPipeline:
    """Canonical evidence-to-role-decision path shared by replay and simulation.

    Source adapters must provide versioned evidence plus complete communication
    and safety maps. This class deliberately does not infer diagnosis or execute
    robot actions; it validates the evidence and delegates stateful hysteresis
    to the single canonical role allocator.
    """

    robot_ids: tuple[str, ...]
    confirmation_steps: int = 2
    recovery_steps: int = 3
    allocator: DiagnosisAwareRoleAllocator = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self.allocator = DiagnosisAwareRoleAllocator(
            self.robot_ids,
            confirmation_steps=self.confirmation_steps,
            recovery_steps=self.recovery_steps,
        )

    def process(
        self,
        record: Mapping[str, Any],
        *,
        communication_availability: Mapping[tuple[str, str], bool],
        safety_approved: Mapping[str, bool],
    ) -> tuple[ReconfigurationDecision, DiagnosisEvidence]:
        return apply_diagnosis_evidence(
            self.allocator,
            record,
            communication_availability=communication_availability,
            safety_approved=safety_approved,
        )


def apply_diagnosis_evidence(
    allocator: DiagnosisAwareRoleAllocator,
    record: Mapping[str, Any],
    *,
    communication_availability: Mapping[tuple[str, str], bool],
    safety_approved: Mapping[str, bool],
) -> tuple[ReconfigurationDecision, DiagnosisEvidence]:
    """Validate evidence, then pass only its diagnosis fields to the allocator."""
    evidence = parse_diagnosis_evidence(record, allocator.robot_ids)
    decision = allocator.update(
        step_index=evidence.step_index,
        diagnosis_status=evidence.diagnosis_status,
        candidate_faulty_robots=evidence.candidate_faulty_robots,
        communication_availability=communication_availability,
        safety_approved=safety_approved,
    )
    return decision, evidence
