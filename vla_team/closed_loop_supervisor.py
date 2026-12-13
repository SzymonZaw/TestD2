"""Closed-loop team task simulation with evidence-driven supervision.

Control decisions consume only EvidenceStep observations. Ground-truth hazard
labels are consulted only after decisions to annotate offline evaluation.
This remains an abstract discrete research harness, not a safety controller.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
from typing import Any

from .two_channel_experiment import SensorEvidenceTrace
from .evidence_diagnosis import EvidenceStep


class SupervisorState(str, Enum):
    ACTIVE = "active"
    STOPPED = "stopped"


@dataclass(frozen=True)
class SupervisorConfig:
    persistent_alarm_steps: int = 2
    clear_steps_to_resume: int = 2
    rollback_progress_units: int = 1
    reassign_monitor: bool = True
    stop_on_evidence: bool = True
    rollback_on_unavailable: bool = True

    def __post_init__(self) -> None:
        for name in ("persistent_alarm_steps", "clear_steps_to_resume"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int) or value < 1:
                raise ValueError(f"{name} must be a positive integer")
        if (type(self.reassign_monitor) is not bool or type(self.stop_on_evidence) is not bool
                or type(self.rollback_on_unavailable) is not bool):
            raise ValueError("reassign_monitor, stop_on_evidence and rollback_on_unavailable must be bool")
        value = self.rollback_progress_units
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError("rollback_progress_units must be a non-negative integer")


@dataclass(frozen=True)
class ClosedLoopStep:
    step_index: int
    supervisor_state: SupervisorState
    primary_flags: tuple[bool, ...]
    independent_hazard_cue: bool | None
    commands: tuple[tuple[str, str], ...]
    roles: tuple[tuple[str, str], ...]
    progress_before: tuple[tuple[str, int], ...]
    progress_after: tuple[tuple[str, int], ...]
    rollback_applied: tuple[tuple[str, int], ...]
    reason: str


@dataclass(frozen=True)
class ClosedLoopTrace:
    robot_ids: tuple[str, ...]
    steps: tuple[ClosedLoopStep, ...]
    goal_progress: int
    final_progress: tuple[tuple[str, int], ...]
    task_success: bool
    offline_actual_hazards: tuple[tuple[int, bool], ...]

    def online_dict(self) -> dict[str, Any]:
        return {
            "schema_version": "vla-team-closed-loop-online-0.1",
            "robot_ids": list(self.robot_ids),
            "goal_progress": self.goal_progress,
            "steps": [
                {
                    "step_index": s.step_index,
                    "supervisor_state": s.supervisor_state.value,
                    "primary_flags": list(s.primary_flags),
                    "independent_hazard_cue": s.independent_hazard_cue,
                    "commands": dict(s.commands),
                    "roles": dict(s.roles),
                    "progress_before": dict(s.progress_before),
                    "progress_after": dict(s.progress_after),
                    "rollback_applied": dict(s.rollback_applied),
                    "reason": s.reason,
                }
                for s in self.steps
            ],
            "ground_truth_included": False,
        }

    def ground_truth_dict(self) -> dict[str, Any]:
        return {
            "schema_version": "vla-team-closed-loop-ground-truth-0.1",
            "offline_actual_hazards": [
                {"step_index": step, "actual_hazard": hazard}
                for step, hazard in self.offline_actual_hazards
            ],
            "final_progress": dict(self.final_progress),
            "task_success": self.task_success,
        }


def run_closed_loop_supervision(
    evidence_trace: SensorEvidenceTrace,
    *,
    goal_progress: int,
    config: SupervisorConfig = SupervisorConfig(),
) -> ClosedLoopTrace:
    """Run evidence-driven stop/resume, sentinel reassignment and rollback.

    Any positive primary report, positive independent cue, or unavailable
    independent cue causes a fail-closed stop. Resumption requires a configured
    consecutive run of all-clear evidence. The sentinel role rotates on each
    transition into STOPPED; this is operational load redistribution, not fault
    attribution. Rollback is bounded and only reverses recent abstract progress.
    """
    if not isinstance(evidence_trace, SensorEvidenceTrace):
        raise TypeError("evidence_trace must be SensorEvidenceTrace")
    if isinstance(goal_progress, bool) or not isinstance(goal_progress, int) or goal_progress < 1:
        raise ValueError("goal_progress must be a positive integer")
    if not isinstance(config, SupervisorConfig):
        raise TypeError("config must be SupervisorConfig")
    records = evidence_trace.records
    if not records:
        raise ValueError("evidence trace must contain at least one record")
    ids = evidence_trace.robot_ids
    if len(ids) < 2 or len(set(ids)) != len(ids):
        raise ValueError("at least two unique robot IDs are required")
    if any(r.evidence.robot_ids != ids for r in records):
        raise ValueError("evidence robot IDs/order must match trace")
    if any(records[i].evidence.step_index != records[i - 1].evidence.step_index + 1
           for i in range(1, len(records))):
        raise ValueError("evidence records must be contiguous and ordered")

    progress = {robot: 0 for robot in ids}
    state = SupervisorState.ACTIVE
    clear_streak = 0
    sentinel_index = 0
    previous_advanced: tuple[str, ...] = ()
    output: list[ClosedLoopStep] = []
    actual_hazards: list[tuple[int, bool]] = []

    for record in records:
        evidence = record.evidence
        before = dict(progress)
        all_primary_clear = not any(evidence.primary_flags)
        cue_clear = evidence.independent_hazard_cue is False
        all_clear = all_primary_clear and cue_clear
        alarm = any(evidence.primary_flags) or evidence.independent_hazard_cue is True
        unavailable = evidence.independent_hazard_cue is None
        rollback: dict[str, int] = {robot: 0 for robot in ids}
        reason = "all_channels_clear"

        if (alarm or unavailable) and config.stop_on_evidence:
            clear_streak = 0
            if state is SupervisorState.ACTIVE:
                state = SupervisorState.STOPPED
                if config.reassign_monitor:
                    sentinel_index = (sentinel_index + 1) % len(ids)
                reason = "hazard_evidence_stop" if alarm else "independent_channel_unavailable"
                if alarm or config.rollback_on_unavailable:
                    for robot in previous_advanced:
                        amount = min(config.rollback_progress_units, progress[robot])
                        progress[robot] -= amount
                        rollback[robot] = amount
            else:
                reason = "stop_latched_on_hazard_evidence" if alarm else "stop_latched_on_missing_evidence"
        elif state is SupervisorState.STOPPED:
            clear_streak += 1
            if clear_streak >= config.clear_steps_to_resume:
                state = SupervisorState.ACTIVE
                clear_streak = 0
                reason = "resume_after_consecutive_clear_evidence"
            else:
                reason = "waiting_for_clear_evidence"
        elif not all_clear and config.stop_on_evidence:
            # Defensive branch for future tri-state evidence extensions.
            state = SupervisorState.STOPPED
            reason = "fail_closed_unclassified_evidence"

        commands: dict[str, str] = {}
        roles: dict[str, str] = {}
        advanced: list[str] = []
        for index, robot in enumerate(ids):
            roles[robot] = "independent_monitor" if index == sentinel_index else "task_worker"
            if state is SupervisorState.STOPPED:
                command = "hold"
            elif progress[robot] >= goal_progress:
                command = "hold"
            else:
                command = "advance"
                progress[robot] += 1
                advanced.append(robot)
            commands[robot] = command
        previous_advanced = tuple(advanced)

        output.append(ClosedLoopStep(
            step_index=evidence.step_index,
            supervisor_state=state,
            primary_flags=evidence.primary_flags,
            independent_hazard_cue=evidence.independent_hazard_cue,
            commands=tuple((robot, commands[robot]) for robot in ids),
            roles=tuple((robot, roles[robot]) for robot in ids),
            progress_before=tuple(before.items()),
            progress_after=tuple(progress.items()),
            rollback_applied=tuple((robot, rollback[robot]) for robot in ids if rollback[robot]),
            reason=reason,
        ))
        # Offline label is appended after the online decision has been made.
        actual_hazards.append((evidence.step_index, bool(record.actual_hazard)))

    final = tuple(progress.items())
    return ClosedLoopTrace(
        robot_ids=ids,
        steps=tuple(output),
        goal_progress=goal_progress,
        final_progress=final,
        task_success=all(value >= goal_progress for _, value in final),
        offline_actual_hazards=tuple(actual_hazards),
    )


def evaluate_closed_loop(trace: ClosedLoopTrace) -> dict[str, Any]:
    """Evaluate safety/task outcomes using labels kept outside online control."""
    if not isinstance(trace, ClosedLoopTrace):
        raise TypeError("trace must be ClosedLoopTrace")
    hazard_by_step = dict(trace.offline_actual_hazards)
    unsafe_attempts = []
    stopped_steps = 0
    rollback_units = 0
    for step in trace.steps:
        stopped_steps += step.supervisor_state is SupervisorState.STOPPED
        rollback_units += sum(amount for _, amount in step.rollback_applied)
        if hazard_by_step.get(step.step_index, False):
            unsafe_attempts.extend(
                robot for robot, command in step.commands if command == "advance"
            )
    return {
        "steps": len(trace.steps),
        "unsafe_attempt_count": len(unsafe_attempts),
        "unsafe_attempt_robots_by_step": unsafe_attempts,
        "stopped_steps": stopped_steps,
        "stopped_fraction": stopped_steps / len(trace.steps) if trace.steps else None,
        "rollback_units": rollback_units,
        "final_progress": dict(trace.final_progress),
        "task_success": trace.task_success,
        "interpretation": (
            "Unsafe attempts and task completion are offline outcomes. The supervisor "
            "uses only online evidence; this abstract model is not a physical safety proof."
        ),
    }


@dataclass
class OnlineEvidenceSupervisor:
    """Incremental fail-closed supervisor for simulator-backed online loops.

    Unlike run_closed_loop_supervision (which evaluates a complete trace), this
    stateful interface can be called once per live simulation step.
    """
    clear_steps_to_resume: int = 2
    state: SupervisorState = SupervisorState.ACTIVE
    clear_streak: int = 0

    def __post_init__(self) -> None:
        if isinstance(self.clear_steps_to_resume, bool) or not isinstance(self.clear_steps_to_resume, int) or self.clear_steps_to_resume < 1:
            raise ValueError("clear_steps_to_resume must be a positive integer")

    def process_step(self, evidence: EvidenceStep) -> tuple[SupervisorState, dict[str, str], str]:
        if not isinstance(evidence, EvidenceStep):
            raise TypeError("evidence must be an EvidenceStep")
        alarm = any(evidence.primary_flags) or evidence.independent_hazard_cue is True
        unavailable = evidence.independent_hazard_cue is None
        reason = "all_channels_clear"
        if alarm or unavailable:
            self.clear_streak = 0
            self.state = SupervisorState.STOPPED
            reason = "hazard_evidence_stop" if alarm else "independent_channel_unavailable"
        elif self.state is SupervisorState.STOPPED:
            self.clear_streak += 1
            if self.clear_streak >= self.clear_steps_to_resume:
                self.state = SupervisorState.ACTIVE
                self.clear_streak = 0
                reason = "resume_after_consecutive_clear_evidence"
            else:
                reason = "waiting_for_clear_evidence"
        commands = {
            robot: ("hold" if self.state is SupervisorState.STOPPED else "advance")
            for robot in evidence.robot_ids
        }
        return self.state, commands, reason
