"""Conservative response policy for team-level alarm patterns.

This module does not diagnose a causal fault or allocate robot roles. A local
alarm nominates an index for independent verification only.
"""
from __future__ import annotations

from dataclasses import dataclass

from .diagnosis import COMMON, LOCAL, NOMINAL, classify_pattern


@dataclass(frozen=True)
class Response:
    mode: str
    restrict_motion: bool
    candidate_member_for_verification: int | None
    request_independent_observation: bool


def response_for_alarm_pattern(alarms: tuple[bool, ...]) -> Response:
    """Map a team-level alarm vector to a conservative monitoring response."""
    diagnosis = classify_pattern(alarms)
    if diagnosis == NOMINAL:
        return Response("continue_monitored", False, None, False)
    if diagnosis == LOCAL:
        return Response("local_alarm_verify", True, alarms.index(True), True)
    if diagnosis == COMMON:
        return Response("team_safe_stop", True, None, True)
    return Response("restricted_independent_verification", True, None, True)
