"""Diagnosis-aware, fail-closed role allocation for multi-robot teams.

This allocator changes logical roles only. It does not execute robot actions.
A robot is excluded from task execution only after a persistent, uniquely
identified local-fault diagnosis and a safety/communication feasibility check.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping


@dataclass(frozen=True)
class ReconfigurationDecision:
    step_index: int
    status: str
    roles: Mapping[str, str]
    task_owner: str | None
    excluded_robots: tuple[str, ...]
    reason_codes: tuple[str, ...]
    transition: str


@dataclass
class DiagnosisAwareRoleAllocator:
    """Hysteretic single-task-owner allocator with conservative ambiguity handling."""

    robot_ids: tuple[str, ...]
    confirmation_steps: int = 2
    recovery_steps: int = 3
    _step: int = -1
    _fault_streaks: dict[str, int] | None = None
    _clear_streaks: dict[str, int] | None = None
    _excluded: set[str] | None = None
    _task_owner: str | None = None

    def __post_init__(self) -> None:
        if len(self.robot_ids) < 2 or len(set(self.robot_ids)) != len(self.robot_ids):
            raise ValueError("robot_ids must contain at least two unique robots")
        if any(not isinstance(robot, str) or not robot.strip() for robot in self.robot_ids):
            raise ValueError("robot IDs must be non-empty strings")
        for name in ("confirmation_steps", "recovery_steps"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int) or value < 1:
                raise ValueError(f"{name} must be a positive integer")
        self._fault_streaks = {robot: 0 for robot in self.robot_ids}
        self._clear_streaks = {robot: 0 for robot in self.robot_ids}
        self._excluded = set()
        self._task_owner = self.robot_ids[0]

    def update(
        self,
        *,
        step_index: int,
        diagnosis_status: str,
        candidate_faulty_robots: tuple[str, ...],
        communication_availability: Mapping[tuple[str, str], bool],
        safety_approved: Mapping[str, bool],
    ) -> ReconfigurationDecision:
        if isinstance(step_index, bool) or not isinstance(step_index, int) or step_index != self._step + 1:
            raise ValueError("step_index must be consecutive and start at zero")
        if diagnosis_status not in {"identified", "ambiguous", "unknown"}:
            raise ValueError("unsupported diagnosis_status")
        if not isinstance(candidate_faulty_robots, tuple):
            raise ValueError("candidate_faulty_robots must be a tuple")
        if any(robot not in self.robot_ids for robot in candidate_faulty_robots):
            raise ValueError("diagnosis references an unknown robot")
        if not isinstance(communication_availability, Mapping):
            raise TypeError("communication_availability must be a mapping")
        expected_edges = {
            (sender, recipient) for sender in self.robot_ids
            for recipient in self.robot_ids if sender != recipient
        }
        if set(communication_availability) != expected_edges or any(
            type(value) is not bool for value in communication_availability.values()
        ):
            raise ValueError("communication availability must define every directed team link")
        if not isinstance(safety_approved, Mapping) or set(safety_approved) != set(self.robot_ids):
            raise ValueError("safety_approved must define every robot")
        if any(type(value) is not bool for value in safety_approved.values()):
            raise ValueError("safety approval values must be bool")

        self._step = step_index
        reasons: list[str] = []
        previous_owner = self._task_owner
        links_up = all(communication_availability.values())
        uniquely_identified = diagnosis_status == "identified" and len(candidate_faulty_robots) == 1

        if not links_up:
            reasons.append("communication_incomplete")
        if not uniquely_identified:
            reasons.append("diagnosis_not_unique")
        if not all(safety_approved.values()):
            reasons.append("safety_not_approved_for_all_robots")

        # Count only a unique diagnosis with complete communication and an
        # all-approved safety state. Ambiguous evidence never excludes a robot.
        if links_up and uniquely_identified and all(safety_approved.values()):
            faulty = candidate_faulty_robots[0]
            for robot in self.robot_ids:
                if robot == faulty:
                    self._fault_streaks[robot] += 1
                    self._clear_streaks[robot] = 0
                else:
                    self._fault_streaks[robot] = 0
                    self._clear_streaks[robot] += 1
            if self._fault_streaks[faulty] >= self.confirmation_steps:
                self._excluded.add(faulty)
        else:
            # Missing/ambiguous evidence resets confirmation; it never creates
            # a new exclusion. Existing exclusions require sustained clear
            # evidence before recovery.
            for robot in self.robot_ids:
                self._fault_streaks[robot] = 0
                # Recovery evidence is valid only when the team can exchange
                # evidence and every robot has an affirmative safety approval.
                # A clear-looking diagnosis during a veto/link loss must not
                # accumulate toward re-admission.
                if (links_up and all(safety_approved.values())
                        and diagnosis_status == "identified"
                        and not candidate_faulty_robots):
                    self._clear_streaks[robot] += 1
                else:
                    self._clear_streaks[robot] = 0

        for robot in tuple(self._excluded):
            if self._clear_streaks[robot] >= self.recovery_steps and safety_approved[robot] and links_up:
                self._excluded.remove(robot)
                self._clear_streaks[robot] = 0

        eligible = [
            robot for robot in self.robot_ids
            if robot not in self._excluded and safety_approved[robot]
        ]
        if not links_up or not all(safety_approved.values()) or not eligible:
            owner = None
            status = "team_hold"
            reasons.append("no_feasible_team_reconfiguration")
        else:
            # Preserve the current owner where feasible; otherwise deterministic
            # handoff to the first eligible robot in the configured roster.
            owner = self._task_owner if self._task_owner in eligible else eligible[0]
            status = "reconfigured" if owner != self._task_owner or self._excluded else "nominal"
            self._task_owner = owner

        roles = {
            robot: (
                "team_hold" if owner is None
                else "task_owner" if robot == owner
                else "excluded_fault_candidate" if robot in self._excluded
                else "standby"
            )
            for robot in self.robot_ids
        }
        transition = "hold" if owner is None else (
            "handoff" if previous_owner != owner else "no_owner_change"
        )
        return ReconfigurationDecision(
            step_index=step_index,
            status=status,
            roles=roles,
            task_owner=owner,
            excluded_robots=tuple(robot for robot in self.robot_ids if robot in self._excluded),
            reason_codes=tuple(sorted(set(reasons))),
            transition=transition,
        )
