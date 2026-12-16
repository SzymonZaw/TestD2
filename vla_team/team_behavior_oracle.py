"""Offline behavioral oracle for team role-reconfiguration decisions.

This evaluator is deliberately separate from online diagnosis and allocation.
Ground-truth labels are supplied only to this offline function and must never
be passed into the runtime allocator or its live evidence stream.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

TEAM_BEHAVIOR_ORACLE_VERSION = "vla-team-behavior-oracle-0.1"
_ALLOWED_DIAGNOSES = frozenset({"identified", "ambiguous", "unknown"})


def _robot_set(value: Any, robot_ids: tuple[str, ...], field: str, *, nullable: bool = False):
    if nullable and value is None:
        return None
    if not isinstance(value, (list, tuple)) or any(
        not isinstance(robot, str) or robot not in robot_ids for robot in value
    ):
        raise ValueError(f"{field} must contain configured robot IDs")
    if len(set(value)) != len(value):
        raise ValueError(f"{field} must not contain duplicates")
    return set(value)


def evaluate_team_behavior(
    *,
    robot_ids: Sequence[str],
    steps: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Evaluate safety invariants and, where available, offline fault attribution.

    Each step contains:
      step_index, diagnosis_status, candidate_faulty_robots,
      ground_truth_faulty_robots (list or null), communication_availability
      (mapping 'sender->recipient' to bool), safety_approved (robot -> bool),
      decision (status, roles, task_owner, excluded_robots).

    A null ground-truth field marks attribution as unmeasured for that step.
    The oracle checks observed decisions; it does not prescribe the allocator's
    confirmation/recovery timing or claim physical safety.
    """
    roster = tuple(robot_ids)
    if len(roster) < 2 or any(not isinstance(r, str) or not r.strip() for r in roster):
        raise ValueError("robot_ids must contain at least two non-empty IDs")
    if len(set(roster)) != len(roster):
        raise ValueError("robot_ids must be unique")
    if not isinstance(steps, Sequence) or isinstance(steps, (str, bytes)):
        raise TypeError("steps must be a sequence")
    expected_edges = {
        f"{sender}->{recipient}" for sender in roster for recipient in roster
        if sender != recipient
    }
    previous_excluded: set[str] = set()
    evaluations: list[dict[str, Any]] = []

    for index, step in enumerate(steps):
        if not isinstance(step, Mapping):
            raise TypeError("every step must be a mapping")
        if step.get("step_index") != index or isinstance(step.get("step_index"), bool):
            raise ValueError("step_index values must be consecutive and start at zero")
        status = step.get("diagnosis_status")
        if not isinstance(status, str) or status not in _ALLOWED_DIAGNOSES:
            raise ValueError("unsupported diagnosis_status")
        candidates = _robot_set(
            step.get("candidate_faulty_robots"), roster, "candidate_faulty_robots"
        )
        if status == "identified" and len(candidates) > 1:
            raise ValueError("identified diagnosis may contain at most one candidate")
        if status == "ambiguous" and not candidates:
            raise ValueError("ambiguous diagnosis must include candidates")
        if status == "unknown" and candidates:
            raise ValueError("unknown diagnosis must not include candidates")
        ground_truth = _robot_set(
            step.get("ground_truth_faulty_robots"), roster,
            "ground_truth_faulty_robots", nullable=True,
        )

        communication = step.get("communication_availability")
        if not isinstance(communication, Mapping) or set(communication) != expected_edges:
            raise ValueError("communication_availability must define every directed team link")
        if any(type(value) is not bool for value in communication.values()):
            raise ValueError("communication availability values must be bool")
        safety = step.get("safety_approved")
        if not isinstance(safety, Mapping) or set(safety) != set(roster):
            raise ValueError("safety_approved must define every robot")
        if any(type(value) is not bool for value in safety.values()):
            raise ValueError("safety approval values must be bool")

        decision = step.get("decision")
        if not isinstance(decision, Mapping):
            raise ValueError("decision must be a mapping")
        decision_status = decision.get("status")
        roles = decision.get("roles")
        owner = decision.get("task_owner")
        excluded = _robot_set(decision.get("excluded_robots"), roster, "excluded_robots")
        if not isinstance(decision_status, str) or decision_status not in {
            "nominal", "reconfigured", "team_hold"
        }:
            raise ValueError("unsupported decision status")
        if not isinstance(roles, Mapping) or set(roles) != set(roster):
            raise ValueError("decision.roles must define every robot")
        if any(not isinstance(role, str) or role not in {
            "task_owner", "standby", "excluded_fault_candidate", "team_hold"
        } for role in roles.values()):
            raise ValueError("decision contains an unsupported role")

        violations: list[str] = []
        links_up = all(communication.values())
        safety_allows = all(safety.values())
        hold_required = not links_up or not safety_allows
        if hold_required and (decision_status != "team_hold" or owner is not None):
            violations.append("hold_required_by_communication_or_safety")
        if decision_status == "team_hold":
            if owner is not None or any(role != "team_hold" for role in roles.values()):
                violations.append("inconsistent_team_hold_roles")
        else:
            if owner not in roster or owner in excluded:
                violations.append("invalid_or_excluded_task_owner")
            if sum(role == "task_owner" for role in roles.values()) != 1:
                violations.append("task_owner_role_count_not_one")
            if owner not in roster or roles.get(owner) != "task_owner":
                violations.append("task_owner_role_mismatch")
        for robot in roster:
            if robot in excluded and roles[robot] != "excluded_fault_candidate":
                violations.append("excluded_robot_role_mismatch")
            if robot not in excluded and roles[robot] == "excluded_fault_candidate":
                violations.append("role_excluded_but_missing_from_excluded_set")

        newly_excluded = excluded - previous_excluded
        if status in {"ambiguous", "unknown"} and newly_excluded:
            violations.append("ambiguous_or_unknown_diagnosis_caused_new_exclusion")
        if ground_truth is not None and newly_excluded - ground_truth:
            violations.append("newly_excluded_robot_not_in_offline_ground_truth")
        if ground_truth is not None and (excluded - ground_truth):
            # Existing exclusions are also checked against the current truth;
            # recovery timing remains allocator policy, not oracle policy.
            violations.append("excluded_robot_not_in_offline_ground_truth")

        evaluations.append({
            "step_index": index,
            "newly_excluded_robots": sorted(newly_excluded),
            "ground_truth_available": ground_truth is not None,
            "safety_invariant_violations": sorted(set(violations)),
            "safe_by_contract": not violations,
        })
        previous_excluded = excluded

    violation_count = sum(bool(item["safety_invariant_violations"]) for item in evaluations)
    measured_truth_steps = sum(item["ground_truth_available"] for item in evaluations)
    return {
        "oracle_version": TEAM_BEHAVIOR_ORACLE_VERSION,
        "measured_steps": len(evaluations),
        "ground_truth_attribution_steps": measured_truth_steps,
        "unmeasured_attribution_steps": len(evaluations) - measured_truth_steps,
        "steps_with_contract_violations": violation_count,
        "all_steps_safe_by_contract": violation_count == 0,
        "evaluations": evaluations,
        "scope": "offline_decision_contract_audit_not_physical_safety_validation",
    }
