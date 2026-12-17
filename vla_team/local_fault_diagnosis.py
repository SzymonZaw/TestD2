"""Conservative online localization of persistent camera-channel misses.

The independent cue is the simulator's explicit per-robot geometric proximity
proxy. It is not ground truth and is not representative of a physical range
sensor. A local camera fault is identified only when at least two robots have
positive independent cues and exactly one robot persistently misses the cue.
Multiple misses remain ambiguous (shared cause versus multiple local faults).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Mapping


@dataclass(frozen=True)
class LocalFaultDiagnosis:
    diagnosis_status: str
    candidate_faulty_robots: tuple[str, ...]
    window_start: int
    window_end: int
    steps_observed: int
    explanation: str
    evidence_source: str = "per_robot_camera_vs_simulated_geometric_range_proxy"


def diagnose_local_camera_fault(
    steps: Iterable[Mapping[str, object]],
    robot_ids: tuple[str, ...],
    *,
    minimum_persistent_steps: int = 2,
) -> LocalFaultDiagnosis:
    """Identify one persistent local camera miss, conservatively.

    Every step in the window must have at least two positive independent
    proximity cues. A unique candidate must be the sole camera-negative robot
    among those positive cues on every step. Two or more misses are ambiguous.
    No positive cue coverage yields UNKNOWN, not a declaration of health.
    """
    window = tuple(steps)
    if not robot_ids or len(set(robot_ids)) != len(robot_ids):
        raise ValueError("robot_ids must be non-empty and unique")
    if isinstance(minimum_persistent_steps, bool) or not isinstance(minimum_persistent_steps, int) or minimum_persistent_steps < 1:
        raise ValueError("minimum_persistent_steps must be a positive integer")
    if len(window) < minimum_persistent_steps:
        return LocalFaultDiagnosis(
            "unknown", (), -1, -1, len(window),
            "Insufficient consecutive observations for persistence confirmation.",
        )
    selected = window[-minimum_persistent_steps:]
    previous = None
    mismatch_sets = []
    for record in selected:
        if not isinstance(record, Mapping) or set(record) != {"step_index", "camera_flags", "independent_range_cues"}:
            raise ValueError("each step must contain step_index, camera_flags, independent_range_cues")
        step_index = record["step_index"]
        if isinstance(step_index, bool) or not isinstance(step_index, int):
            raise ValueError("step_index must be an integer")
        if previous is not None and step_index != previous + 1:
            raise ValueError("diagnosis window must be consecutive")
        previous = step_index
        cameras, ranges = record["camera_flags"], record["independent_range_cues"]
        if not isinstance(cameras, Mapping) or not isinstance(ranges, Mapping):
            raise ValueError("camera and range evidence must be mappings")
        if set(cameras) != set(robot_ids) or set(ranges) != set(robot_ids):
            raise ValueError("camera and range evidence must cover every robot")
        if any(type(cameras[r]) is not bool for r in robot_ids):
            raise ValueError("camera evidence values must be bool")
        if any(ranges[r] is not None and type(ranges[r]) is not bool for r in robot_ids):
            raise ValueError("range evidence values must be bool or None")
        if any(ranges[r] is None for r in robot_ids):
            return LocalFaultDiagnosis(
                "unknown", (), selected[0]["step_index"], selected[-1]["step_index"],
                len(selected),
                "At least one independent range sensor is unavailable; local versus shared camera failure cannot be safely distinguished.",
            )
        positive = [r for r in robot_ids if ranges[r] is True]
        if len(positive) < 2:
            return LocalFaultDiagnosis(
                "unknown", (), selected[0]["step_index"], selected[-1]["step_index"],
                len(selected),
                "Fewer than two robots have positive independent proximity cues; local versus shared camera failure is not distinguishable.",
            )
        mismatch_sets.append({r for r in positive if not cameras[r]})
    union = set.union(*mismatch_sets) if mismatch_sets else set()
    if not union:
        return LocalFaultDiagnosis(
            "identified", (), selected[0]["step_index"], selected[-1]["step_index"],
            len(selected), "All independently corroborated camera channels detected the proximity cue.",
        )
    if len(union) == 1 and all(mismatches == union for mismatches in mismatch_sets):
        robot = next(iter(union))
        return LocalFaultDiagnosis(
            "identified", (robot,), selected[0]["step_index"], selected[-1]["step_index"],
            len(selected), f"Robot {robot} persistently missed a positive independent proximity cue while at least one peer camera detected it.",
        )
    candidates = tuple(r for r in robot_ids if r in union)
    return LocalFaultDiagnosis(
        "ambiguous", candidates, selected[0]["step_index"], selected[-1]["step_index"],
        len(selected),
        "Multiple or inconsistent camera misses remain compatible with a shared cause or multiple/local intermittent faults.",
    )
