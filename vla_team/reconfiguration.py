"""Backward-compatible import shim.

The historical module name was ambiguous: this code is a coarse alarm response
policy, not diagnosis-aware role allocation. New code should import
:mod:`vla_team.alarm_response`. The canonical role allocator is
:mod:`vla_team.team_reconfiguration`.
"""
from .alarm_response import Response, response_for_alarm_pattern

__all__ = ["Response", "response_for_alarm_pattern"]
