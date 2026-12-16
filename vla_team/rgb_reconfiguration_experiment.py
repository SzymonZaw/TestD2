"""Controlled offline replay from decoded RGB captures to role allocation.

This experiment runs the physical-capture RGB pipeline, converts each diagnosis
to the shared evidence contract, and replays it through the logical role
allocator. It does not connect to a live robot or actuate hardware.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

from .diagnosis_evidence import apply_diagnosis_evidence
from .rgb_perception_pipeline import RedMarkerDetector, run_rgb_perception_pipeline
from .team_reconfiguration import DiagnosisAwareRoleAllocator


def run_rgb_reconfiguration_experiment(
    records: Sequence[Mapping[str, Any]],
    robot_ids: tuple[str, ...],
    frame_root: str,
    *,
    communication_availability_by_step: Mapping[int, Mapping[tuple[str, str], bool]],
    safety_approved_by_step: Mapping[int, Mapping[str, bool]],
    detector: RedMarkerDetector | None = None,
    max_timestamp_skew_s: float = 0.05,
    minimum_persistent_steps: int = 3,
    confirmation_steps: int = 2,
    recovery_steps: int = 3,
) -> dict[str, Any]:
    """Run RGB detection -> diagnosis evidence -> logical role allocation."""
    pipeline = run_rgb_perception_pipeline(
        records, robot_ids, frame_root, detector=detector,
        max_timestamp_skew_s=max_timestamp_skew_s,
        minimum_persistent_steps=minimum_persistent_steps,
    )
    evidence_records = pipeline["diagnosis_evidence"]
    expected_steps = {record["step_index"] for record in evidence_records}
    if expected_steps != set(range(len(evidence_records))):
        raise ValueError("RGB-to-allocator replay requires zero-based consecutive step indices")
    if set(communication_availability_by_step) != expected_steps:
        raise ValueError("communication availability must be supplied for every and only every diagnosis step")
    if set(safety_approved_by_step) != expected_steps:
        raise ValueError("safety approvals must be supplied for every and only every diagnosis step")

    allocator = DiagnosisAwareRoleAllocator(
        robot_ids, confirmation_steps=confirmation_steps, recovery_steps=recovery_steps
    )
    decisions = []
    for evidence in evidence_records:
        step = evidence["step_index"]
        decision, parsed = apply_diagnosis_evidence(
            allocator, evidence,
            communication_availability=communication_availability_by_step[step],
            safety_approved=safety_approved_by_step[step],
        )
        decisions.append({
            "step_index": parsed.step_index,
            "timestamp_s": parsed.timestamp_s,
            "diagnosis_status": parsed.diagnosis_status,
            "candidate_faulty_robots": list(parsed.candidate_faulty_robots),
            "evidence_source": parsed.evidence_source,
            "communication_availability": [
                {"sender": sender, "recipient": recipient, "available": available}
                for (sender, recipient), available in sorted(
                    communication_availability_by_step[step].items()
                )
            ],
            "safety_approved": dict(safety_approved_by_step[step]),
            "reconfiguration": {
                "status": decision.status,
                "roles": dict(decision.roles),
                "task_owner": decision.task_owner,
                "excluded_robots": list(decision.excluded_robots),
                "reason_codes": list(decision.reason_codes),
                "transition": decision.transition,
            },
        })
    return {
        "schema_version": "vla-team-rgb-reconfiguration-experiment-0.1",
        "episode_id": pipeline["episode_id"],
        "robot_ids": list(robot_ids),
        "input_records": len(evidence_records),
        "diagnosis_evidence_schema": "vla-team-diagnosis-evidence-0.1",
        "pipeline": pipeline,
        "decisions": decisions,
        "execution_status": "logical_role_allocation_only_no_robot_actions_executed",
        "limitations": [
            "The detector is the red-marker pixel baseline, not a semantic hazard detector.",
            "Physical-origin metadata and independent sensor samples are caller supplied, not hardware attested.",
            "Communication availability and SafetyGateway approvals are explicit experiment inputs, not measured live services.",
            "This is an offline replay of physical-format captures, not a real-time robot integration.",
            "Role allocation changes logical ownership only; no robot actions are commanded.",
        ],
    }
