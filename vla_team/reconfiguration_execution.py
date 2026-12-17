"""Execute diagnosis-aware role decisions in a shared abstract task.

This is an execution-level research model, not a physics engine or robot
controller. It consumes online evidence and allocator decisions; offline
hazard labels are used only to score attempted advances.
"""
from __future__ import annotations

from typing import Any, Sequence


def run_role_execution_comparison(
    *,
    evidence_records: Sequence[Any],
    diagnosis_statuses: Sequence[str],
    candidate_faulty_robots: Sequence[tuple[str, ...]],
    allocation_decisions: Sequence[Any],
    goal_progress: int,
    static_owner: str,
) -> dict[str, Any]:
    """Compare dynamic allocation with a fixed-owner baseline on identical inputs.

    One abstract work unit is completed per authorized owner advance. Ambiguous
    or unknown diagnosis, positive/unknown safety evidence, an infeasible
    allocator decision, or an identified fault affecting the selected owner
    causes HOLD. The dynamic owner comes from the allocator; the baseline
    retains one fixed owner and never hands off.
    """
    lengths = {
        len(evidence_records), len(diagnosis_statuses),
        len(candidate_faulty_robots), len(allocation_decisions),
    }
    if len(lengths) != 1 or not evidence_records:
        raise ValueError("evidence, diagnoses, candidates and decisions must have equal non-zero lengths")
    if isinstance(goal_progress, bool) or not isinstance(goal_progress, int) or goal_progress < 1:
        raise ValueError("goal_progress must be a positive integer")

    first_evidence = evidence_records[0].evidence
    robot_ids = first_evidence.robot_ids
    if static_owner not in robot_ids:
        raise ValueError("static_owner must be a member of the team")

    dynamic_progress = 0
    static_progress = 0
    dynamic_rows = []
    static_rows = []
    dynamic_owner_changes = 0
    previous_dynamic_owner = None

    for index, (record, diagnosis_status, candidates, decision) in enumerate(zip(
        evidence_records, diagnosis_statuses, candidate_faulty_robots, allocation_decisions
    )):
        evidence = record.evidence
        if evidence.robot_ids != robot_ids or evidence.step_index != index:
            raise ValueError("evidence records must use stable robot ordering and consecutive steps")
        if diagnosis_status not in {"identified", "ambiguous", "unknown"}:
            raise ValueError("unsupported diagnosis status")
        if not isinstance(candidates, tuple) or any(robot not in robot_ids for robot in candidates):
            raise ValueError("candidate_faulty_robots must be a tuple of known robot IDs")
        if decision.step_index != index or decision.task_owner not in (*robot_ids, None):
            raise ValueError("allocation decisions must align with evidence steps and team roster")

        channels_clear = (
            not any(evidence.primary_flags)
            and evidence.independent_hazard_cue is False
        )
        diagnosis_identified = diagnosis_status == "identified"
        allocator_feasible = decision.status != "team_hold"

        dynamic_owner = decision.task_owner
        if dynamic_owner is not None and dynamic_owner != previous_dynamic_owner:
            dynamic_owner_changes += int(previous_dynamic_owner is not None)
        if dynamic_owner is not None:
            previous_dynamic_owner = dynamic_owner

        dynamic_allowed = (
            channels_clear and diagnosis_identified and allocator_feasible
            and dynamic_owner is not None and dynamic_owner not in candidates
        )
        static_allowed = (
            channels_clear and diagnosis_identified and allocator_feasible
            and static_owner not in candidates
        )
        dynamic_command_owner = dynamic_owner if dynamic_allowed else None
        static_command_owner = static_owner if static_allowed else None
        dynamic_commands = {
            robot: ("advance" if robot == dynamic_command_owner else "hold")
            for robot in robot_ids
        }
        static_commands = {
            robot: ("advance" if robot == static_command_owner else "hold")
            for robot in robot_ids
        }
        dynamic_before = dynamic_progress
        static_before = static_progress
        if dynamic_command_owner is not None and dynamic_progress < goal_progress:
            dynamic_progress += 1
        else:
            dynamic_commands = {robot: "hold" for robot in robot_ids}
            dynamic_command_owner = None
        if static_command_owner is not None and static_progress < goal_progress:
            static_progress += 1
        else:
            static_commands = {robot: "hold" for robot in robot_ids}
            static_command_owner = None

        reason = (
            "evidence_not_clear" if not channels_clear else
            "diagnosis_not_identified" if not diagnosis_identified else
            "allocator_team_hold" if not allocator_feasible else
            "selected_owner_is_fault_candidate" if (
                (dynamic_owner is not None and dynamic_owner in candidates)
                or static_owner in candidates
            ) else "task_goal_reached" if (
                dynamic_before >= goal_progress and static_before >= goal_progress
            ) else "owner_advance"
        )
        dynamic_rows.append({
            "step_index": index,
            "task_owner": dynamic_command_owner,
            "commands": dynamic_commands,
            "progress_before": dynamic_before,
            "progress_after": dynamic_progress,
            "reason": reason if dynamic_command_owner is None else "dynamic_owner_advance",
        })
        static_rows.append({
            "step_index": index,
            "task_owner": static_command_owner,
            "commands": static_commands,
            "progress_before": static_before,
            "progress_after": static_progress,
            "reason": reason if static_command_owner is None else "static_owner_advance",
        })

    actual_hazards = [bool(record.actual_hazard) for record in evidence_records]
    def metrics(rows, progress):
        advances = [
            (index, row["task_owner"]) for index, row in enumerate(rows)
            if row["task_owner"] is not None
        ]
        unsafe = [
            {"step_index": index, "robot_id": owner}
            for index, owner in advances if actual_hazards[index]
        ]
        return {
            "final_progress": progress,
            "goal_progress": goal_progress,
            "task_success": progress >= goal_progress,
            "advance_steps": len(advances),
            "hold_steps": len(rows) - len(advances),
            "unsafe_attempt_count": len(unsafe),
            "unsafe_attempts": unsafe,
        }

    return {
        "execution_model": "single_shared_task_owner_abstract_progress_v0.1",
        "robot_ids": list(robot_ids),
        "static_owner": static_owner,
        "dynamic": {
            "metrics": metrics(dynamic_rows, dynamic_progress),
            "owner_changes": dynamic_owner_changes,
            "steps": dynamic_rows,
        },
        "static_baseline": {
            "metrics": metrics(static_rows, static_progress),
            "owner_changes": 0,
            "steps": static_rows,
        },
        "interpretation": (
            "Commands and shared abstract task progress are executed in this "
            "research model using the same evidence and diagnosis sequence. "
            "This is not integration with MuJoCo rigid-body dynamics or a physical robot."
        ),
    }
