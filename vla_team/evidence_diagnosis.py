"""Temporal diagnosis using an independent task-level evidence channel.

The independent cue is supplied by a separately instrumented source. This
module never synthesizes it from simulator ground truth and never reads
offline labels. Because cue reliability is not assumed perfect, diagnoses
remain set-valued when a cue could itself be faulty.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .diagnosability import DiagnosisStatus


@dataclass(frozen=True)
class EvidenceStep:
    """Online evidence at one synchronized team step.

    independent_hazard_cue is True/False when the independent source reports
    its result, or None when unavailable. It must not be populated from
    evaluation labels in an experiment.
    """

    step_index: int
    robot_ids: tuple[str, ...]
    primary_flags: tuple[bool, ...]
    independent_hazard_cue: bool | None

    def __post_init__(self) -> None:
        if isinstance(self.step_index, bool) or not isinstance(self.step_index, int) or self.step_index < 0:
            raise ValueError("step_index must be a non-negative integer")
        if not isinstance(self.robot_ids, tuple) or len(self.robot_ids) < 2:
            raise ValueError("robot_ids must contain at least two robots")
        if any(not isinstance(x, str) or not x.strip() for x in self.robot_ids):
            raise ValueError("robot IDs must be non-empty strings")
        if len(set(self.robot_ids)) != len(self.robot_ids):
            raise ValueError("robot IDs must be unique")
        if not isinstance(self.primary_flags, tuple) or len(self.primary_flags) != len(self.robot_ids):
            raise ValueError("primary_flags must match robot_ids")
        if any(type(x) is not bool for x in self.primary_flags):
            raise ValueError("primary flags must be bool values")
        if self.independent_hazard_cue is not None and type(self.independent_hazard_cue) is not bool:
            raise ValueError("independent cue must be bool or None")


@dataclass(frozen=True)
class TemporalEvidenceDiagnosis:
    status: DiagnosisStatus
    candidate_hypothesis_ids: tuple[str, ...]
    window_start: int
    window_end: int
    steps_observed: int
    cue_available_steps: int
    cue_positive_steps: int
    corroborated_miss_steps: int
    persistent_corroboration: bool
    explanation: str


def diagnose_temporal_evidence(
    steps: Iterable[EvidenceStep],
    *,
    minimum_persistent_steps: int = 2,
) -> TemporalEvidenceDiagnosis:
    """Diagnose a contiguous evidence window without using ground truth.

    A positive independent cue while all primary channels report clear is
    evidence consistent with a shared miss. It is not proof: a false-positive
    independent cue and multiple simultaneous local misses remain alternatives.
    A negative or missing cue cannot prove that the scene is clear.
    """
    window = tuple(steps)
    if not window:
        raise ValueError("at least one evidence step is required")
    if (isinstance(minimum_persistent_steps, bool)
            or not isinstance(minimum_persistent_steps, int)
            or minimum_persistent_steps < 1):
        raise ValueError("minimum_persistent_steps must be a positive integer")
    if any(not isinstance(step, EvidenceStep) for step in window):
        raise TypeError("steps must contain EvidenceStep values")
    robot_ids = window[0].robot_ids
    previous = None
    for step in window:
        if step.robot_ids != robot_ids:
            raise ValueError("robot ordering must remain constant within a window")
        if previous is not None and step.step_index != previous + 1:
            raise ValueError("evidence steps must be contiguous and ordered")
        previous = step.step_index

    available = [step for step in window if step.independent_hazard_cue is not None]
    positive = [step for step in available if step.independent_hazard_cue is True]
    corroborated = [
        step for step in positive if not any(step.primary_flags)
    ]
    candidates: set[str] = set()

    if positive:
        # A false-positive independent cue remains an alternative for every
        # positive-cue pattern; enumerate primary-channel explanations too.
        candidates.update(("nominal_clear", "independent_cue_false_positive"))
        for step in positive:
            missed = tuple(robot for robot, flag in zip(robot_ids, step.primary_flags) if not flag)
            detected = tuple(robot for robot, flag in zip(robot_ids, step.primary_flags) if flag)
            if not missed:
                candidates.add("nominal_hazard_detected")
            elif len(missed) == len(robot_ids):
                candidates.add("common_cause_miss")
                candidates.add("multiple_local_miss:all")
            else:
                candidates.add("local_miss:" + ",".join(missed))
                candidates.add("multiple_local_miss:" + ",".join(missed))
            if detected:
                candidates.add("false_alarm:" + ",".join(detected))
        if corroborated:
            explanation = (
                "Independent cue reports a hazard while every primary channel reports clear "
                "on at least one step; a shared miss is plausible but not uniquely identified."
            )
        else:
            explanation = (
                "The independent cue is positive but primary channels are not all clear; "
                "local misses, false alarms, and a false-positive cue remain alternatives."
            )
    elif available:
        candidates.update(("nominal_clear", "primary_and_independent_cue_miss"))
        explanation = (
            "No independent positive cue is present. A clear scene and a joint miss "
            "remain observationally compatible; absence of a cue is not proof of safety."
        )
    else:
        candidates.add("insufficient_independent_evidence")
        explanation = "The independent evidence channel is unavailable throughout this window."

    ordered = tuple(sorted(candidates))
    status = DiagnosisStatus.UNKNOWN if not available else (
        DiagnosisStatus.IDENTIFIED if len(ordered) == 1 else (
            DiagnosisStatus.AMBIGUOUS if ordered else DiagnosisStatus.UNKNOWN
        )
    )
    return TemporalEvidenceDiagnosis(
        status=status,
        candidate_hypothesis_ids=ordered,
        window_start=window[0].step_index,
        window_end=window[-1].step_index,
        steps_observed=len(window),
        cue_available_steps=len(available),
        cue_positive_steps=len(positive),
        corroborated_miss_steps=len(corroborated),
        persistent_corroboration=len(corroborated) >= minimum_persistent_steps,
        explanation=explanation,
    )
