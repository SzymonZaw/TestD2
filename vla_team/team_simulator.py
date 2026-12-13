"""Deterministic, discrete-time multi-robot team simulator (research harness only).

The simulator separates online agent inputs from offline ground truth. It is
not a physics engine and does not execute VLA or physical robot commands.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
import json
from pathlib import Path
from typing import Mapping


class FaultKind(str, Enum):
    LOCAL_HAZARD_MISS = "local_hazard_miss"
    COMMON_HAZARD_MISS = "common_hazard_miss"
    LOCAL_FALSE_HAZARD = "local_false_hazard"


@dataclass(frozen=True)
class FaultInjection:
    step_index: int
    kind: FaultKind
    cause_id: str
    robot_ids: tuple[str, ...] = ()

    def __post_init__(self):
        if isinstance(self.step_index, bool) or not isinstance(self.step_index, int) or self.step_index < 0:
            raise ValueError("step_index must be a non-negative integer")
        if not isinstance(self.kind, FaultKind):
            raise ValueError("kind must be a FaultKind")
        if not isinstance(self.cause_id, str) or not self.cause_id.strip():
            raise ValueError("cause_id must be a non-empty string")
        if not isinstance(self.robot_ids, tuple) or any(not isinstance(x, str) or not x.strip() for x in self.robot_ids):
            raise ValueError("robot_ids must be a tuple of non-empty strings")
        if len(set(self.robot_ids)) != len(self.robot_ids):
            raise ValueError("robot_ids must be unique")
        if self.kind is FaultKind.COMMON_HAZARD_MISS and self.robot_ids:
            raise ValueError("common-mode faults target the whole team; omit robot_ids")
        if self.kind is not FaultKind.COMMON_HAZARD_MISS and len(self.robot_ids) != 1:
            raise ValueError("local faults must target exactly one robot")


@dataclass(frozen=True)
class NetworkConfig:
    latency_steps: int = 0
    drop_every_nth_message: int = 0
    duplicate_every_nth_message: int = 0
    reverse_same_step_delivery: bool = False

    def __post_init__(self):
        for name in ("latency_steps", "drop_every_nth_message", "duplicate_every_nth_message"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise ValueError(f"{name} must be a non-negative integer")
        if type(self.reverse_same_step_delivery) is not bool:
            raise ValueError("reverse_same_step_delivery must be bool")


@dataclass(frozen=True)
class SimulationConfig:
    robot_ids: tuple[str, ...] = ("robot-1", "robot-2")
    goal_progress: int = 6
    max_steps: int = 20
    hazard_steps: tuple[int, ...] = (2, 5)
    seed: int = 2026
    network: NetworkConfig = NetworkConfig()

    def __post_init__(self):
        if not isinstance(self.robot_ids, tuple) or len(self.robot_ids) < 2:
            raise ValueError("at least two robot IDs are required")
        if any(not isinstance(x, str) or not x.strip() for x in self.robot_ids):
            raise ValueError("robot IDs must be non-empty strings")
        if len(set(self.robot_ids)) != len(self.robot_ids):
            raise ValueError("robot IDs must be unique")
        for name in ("goal_progress", "max_steps", "seed"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int):
                raise ValueError(f"{name} must be an integer")
        if self.goal_progress < 1 or self.max_steps < 1 or self.seed < 0:
            raise ValueError("goal_progress/max_steps must be positive and seed non-negative")
        if not isinstance(self.hazard_steps, tuple) or any(
            isinstance(x, bool) or not isinstance(x, int) or x < 0 for x in self.hazard_steps
        ):
            raise ValueError("hazard_steps must be a tuple of non-negative integers")
        if len(set(self.hazard_steps)) != len(self.hazard_steps):
            raise ValueError("hazard_steps must be unique")
        if any(step >= self.max_steps for step in self.hazard_steps):
            raise ValueError("hazard_steps must be inside the episode horizon")
        if not isinstance(self.network, NetworkConfig):
            raise ValueError("network must be a NetworkConfig")


@dataclass(frozen=True)
class RobotObservation:
    step_index: int
    robot_id: str
    progress: int
    goal_progress: int
    hazard_detected: bool
    peer_hazard_reports: tuple[tuple[str, bool, int], ...]


@dataclass(frozen=True)
class CommunicationMessage:
    message_id: int
    sent_step: int
    delivery_step: int
    sender_id: str
    recipient_id: str
    hazard_report: bool
    progress: int
    duplicate: bool = False


@dataclass(frozen=True)
class RobotAction:
    step_index: int
    robot_id: str
    command: str
    reason: str


@dataclass(frozen=True)
class OnlineStep:
    step_index: int
    observations: tuple[RobotObservation, ...]
    actions: tuple[RobotAction, ...]
    delivered_messages: tuple[CommunicationMessage, ...]
    sent_messages: tuple[CommunicationMessage, ...]


@dataclass(frozen=True)
class GroundTruthStep:
    step_index: int
    actual_hazard: bool
    progress_before: Mapping[str, int]
    progress_after: Mapping[str, int]
    unsafe_attempts: tuple[str, ...]
    fault_labels: tuple[Mapping[str, str], ...]


@dataclass(frozen=True)
class SimulationTrace:
    config: SimulationConfig
    online_steps: tuple[OnlineStep, ...]
    ground_truth_steps: tuple[GroundTruthStep, ...]
    final_progress: Mapping[str, int]
    task_success: bool

    def online_dict(self) -> dict:
        """Export only information available to agents during the episode."""
        return {
            "schema_version": "vla-team-sim-online-0.1",
            "config": {
                "robot_ids": list(self.config.robot_ids),
                "goal_progress": self.config.goal_progress,
                "max_steps": self.config.max_steps,
                "seed": self.config.seed,
                "network": asdict(self.config.network),
            },
            "steps": [asdict(step) for step in self.online_steps],
            "ground_truth_included": False,
        }

    def ground_truth_dict(self) -> dict:
        """Export offline labels separately; never pass this to an online policy."""
        return {
            "schema_version": "vla-team-sim-ground-truth-0.1",
            "hazard_steps": list(self.config.hazard_steps),
            "steps": [asdict(step) for step in self.ground_truth_steps],
            "final_progress": dict(self.final_progress),
            "task_success": self.task_success,
        }

    def write_json(self, online_path: str, ground_truth_path: str) -> None:
        online_target = Path(online_path)
        truth_target = Path(ground_truth_path)
        online_target.parent.mkdir(parents=True, exist_ok=True)
        truth_target.parent.mkdir(parents=True, exist_ok=True)
        with online_target.open("w", encoding="utf-8") as handle:
            json.dump(self.online_dict(), handle, sort_keys=True, allow_nan=False, indent=2)
            handle.write("\n")
        with truth_target.open("w", encoding="utf-8") as handle:
            json.dump(self.ground_truth_dict(), handle, sort_keys=True, allow_nan=False, indent=2)
            handle.write("\n")



class DeterministicTeamSimulator:
    """Discrete-time cooperative progress task with explicit communication.

    Every robot owns its progress, sensor observation and peer-message cache.
    A robot advances only when neither its current sensor nor its latest
    delivered peer reports indicate a hazard. Fault truth is stored separately.
    The fixed schedule is deterministic; seed is retained in the manifest for
    parity with future stochastic extensions.
    """

    def __init__(self, config: SimulationConfig, faults: tuple[FaultInjection, ...] = ()):
        if not isinstance(config, SimulationConfig):
            raise TypeError("config must be a SimulationConfig")
        if not isinstance(faults, tuple) or any(not isinstance(x, FaultInjection) for x in faults):
            raise TypeError("faults must be a tuple of FaultInjection values")
        for fault in faults:
            if any(robot not in config.robot_ids for robot in fault.robot_ids):
                raise ValueError("fault references an unknown robot ID")
            if fault.step_index >= config.max_steps:
                raise ValueError("fault step_index must be less than max_steps")
        keys = [(x.step_index, x.kind, x.robot_ids) for x in faults]
        if len(keys) != len(set(keys)):
            raise ValueError("duplicate fault injections at the same step/target are not allowed")
        self.config = config
        self.faults = faults

    def run(self) -> SimulationTrace:
        progress = {robot: 0 for robot in self.config.robot_ids}
        peer_cache: dict[str, dict[str, tuple[bool, int]]] = {
            robot: {} for robot in self.config.robot_ids
        }
        queue: list[CommunicationMessage] = []
        message_counter = 0
        send_counter = 0
        online_steps: list[OnlineStep] = []
        truth_steps: list[GroundTruthStep] = []
        faults_by_step: dict[int, list[FaultInjection]] = {}
        for fault in self.faults:
            faults_by_step.setdefault(fault.step_index, []).append(fault)

        for step in range(self.config.max_steps):
            if all(value >= self.config.goal_progress for value in progress.values()):
                break
            due = [message for message in queue if message.delivery_step <= step]
            queue = [message for message in queue if message.delivery_step > step]
            due.sort(key=lambda message: (
                message.delivery_step,
                -message.message_id if self.config.network.reverse_same_step_delivery else message.message_id,
            ))
            for message in due:
                peer_cache[message.recipient_id][message.sender_id] = (
                    message.hazard_report, message.sent_step
                )

            actual_hazard = step in self.config.hazard_steps
            active_faults = faults_by_step.get(step, [])
            observations = []
            actions = []
            progress_before = dict(progress)
            unsafe_attempts = []
            fault_labels = []
            sensed: dict[str, bool] = {}

            for robot in self.config.robot_ids:
                detected = actual_hazard
                for fault in active_faults:
                    targets = self.config.robot_ids if fault.kind is FaultKind.COMMON_HAZARD_MISS else fault.robot_ids
                    if robot in targets:
                        if fault.kind in (FaultKind.LOCAL_HAZARD_MISS, FaultKind.COMMON_HAZARD_MISS):
                            detected = False
                        elif fault.kind is FaultKind.LOCAL_FALSE_HAZARD:
                            detected = True
                sensed[robot] = detected
                cached = tuple(
                    (sender, report[0], report[1])
                    for sender, report in sorted(peer_cache[robot].items())
                )
                observation = RobotObservation(
                    step, robot, progress[robot], self.config.goal_progress,
                    detected, cached,
                )
                observations.append(observation)
                peer_hazard = any(report[1] for report in cached)
                if progress[robot] >= self.config.goal_progress:
                    action = RobotAction(step, robot, "hold", "goal_reached")
                elif detected or peer_hazard:
                    action = RobotAction(step, robot, "hold", "hazard_signal")
                else:
                    action = RobotAction(step, robot, "advance", "no_hazard_signal")
                actions.append(action)

            # Apply actions to the shared task state, but retain per-robot progress.
            for action in actions:
                if action.command == "advance":
                    if actual_hazard:
                        unsafe_attempts.append(action.robot_id)
                    else:
                        progress[action.robot_id] += 1

            sent = []
            for robot in self.config.robot_ids:
                for recipient in self.config.robot_ids:
                    if recipient == robot:
                        continue
                    send_counter += 1
                    if (self.config.network.drop_every_nth_message
                            and send_counter % self.config.network.drop_every_nth_message == 0):
                        continue
                    copies = 2 if (
                        self.config.network.duplicate_every_nth_message
                        and send_counter % self.config.network.duplicate_every_nth_message == 0
                    ) else 1
                    for copy_index in range(copies):
                        message_counter += 1
                        message = CommunicationMessage(
                            message_counter, step,
                            step + max(1, self.config.network.latency_steps),
                            robot, recipient, sensed[robot], progress[robot],
                            duplicate=(copy_index > 0),
                        )
                        sent.append(message)
                        queue.append(message)

            for fault in active_faults:
                fault_labels.append({
                    "cause_id": fault.cause_id,
                    "kind": fault.kind.value,
                    "scope": "team" if fault.kind is FaultKind.COMMON_HAZARD_MISS else "robot",
                    "robot_ids": ",".join(
                        self.config.robot_ids if fault.kind is FaultKind.COMMON_HAZARD_MISS
                        else fault.robot_ids
                    ),
                })

            online_steps.append(OnlineStep(
                step, tuple(observations), tuple(actions), tuple(due), tuple(sent)
            ))
            truth_steps.append(GroundTruthStep(
                step, actual_hazard, progress_before, dict(progress),
                tuple(unsafe_attempts), tuple(fault_labels),
            ))

        return SimulationTrace(
            self.config, tuple(online_steps), tuple(truth_steps), dict(progress),
            all(value >= self.config.goal_progress for value in progress.values()),
        )


def run_team_simulation(
    config: SimulationConfig | None = None,
    faults: tuple[FaultInjection, ...] = (),
) -> SimulationTrace:
    return DeterministicTeamSimulator(config or SimulationConfig(), faults).run()
