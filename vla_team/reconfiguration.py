"""Coarse alarm-pattern response policy used by TeamMonitoringRunner.

Despite the historical module name, this is not the task/role allocator.
It maps team-level boolean alarm patterns to conservative monitoring requests.
It must not infer a robot-specific causal fault or reassign task ownership.
The canonical diagnosis-aware role allocator lives in team_reconfiguration.py.
"""
from dataclasses import dataclass
from .diagnosis import classify_pattern, NOMINAL, LOCAL, COMMON

@dataclass(frozen=True)
class Response:
    mode: str
    restrict_motion: bool
    candidate_member_for_verification: int | None
    request_independent_observation: bool

def response_for_alarm_pattern(alarms: tuple[bool, ...]) -> Response:
    # A single alarm nominates a candidate for verification; it does not prove fault.
    diagnosis = classify_pattern(alarms)
    if diagnosis == NOMINAL:
        return Response("continue_monitored", False, None, False)
    if diagnosis == LOCAL:
        return Response("local_alarm_verify", True, alarms.index(True), True)
    if diagnosis == COMMON:
        return Response("team_safe_stop", True, None, True)
    return Response("restricted_independent_verification", True, None, True)
