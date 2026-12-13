"""Finite, set-valued diagnosis over heterogeneous team evidence.

The model is experimenter-specified. It keeps action alarms, temporal RGB
alarms, an independent hazard cue, and directed communication availability
as separate observed channels. None means unavailable/unobserved, never clear.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from .diagnosability import DiagnosisStatus


@dataclass(frozen=True)
class MultiChannelSignature:
    action_alarms: tuple[bool, ...]
    perception_alarms: tuple[bool | None, ...]
    independent_hazard_cue: bool | None
    communication_available: tuple[tuple[bool | None, ...], ...]

    def validate(self, robot_count: int) -> None:
        if not isinstance(self.action_alarms, tuple) or not isinstance(self.perception_alarms, tuple):
            raise ValueError("per-robot evidence channels must be tuples")
        if (not isinstance(self.communication_available, tuple)
                or any(not isinstance(row, tuple) for row in self.communication_available)):
            raise ValueError("communication availability must be a tuple-of-tuples matrix")
        if len(self.action_alarms) != robot_count or any(type(x) is not bool for x in self.action_alarms):
            raise ValueError("action alarms must be bool values in robot order")
        if len(self.perception_alarms) != robot_count or any(
            x is not None and type(x) is not bool for x in self.perception_alarms
        ):
            raise ValueError("perception alarms must be bool or None in robot order")
        if self.independent_hazard_cue is not None and type(self.independent_hazard_cue) is not bool:
            raise ValueError("independent hazard cue must be bool or None")
        if len(self.communication_available) != robot_count or any(
            len(row) != robot_count for row in self.communication_available
        ):
            raise ValueError("communication availability must be a square robot matrix")
        for sender, row in enumerate(self.communication_available):
            if row[sender] is not None:
                raise ValueError("communication matrix diagonal must be None (no self-link)")
            if any(value is not None and type(value) is not bool for value in row):
                raise ValueError("communication availability entries must be bool or None")


@dataclass(frozen=True)
class MultiChannelHypothesisModel:
    robot_ids: tuple[str, ...]
    allowed_signatures: Mapping[str, frozenset[MultiChannelSignature]]

    def __post_init__(self) -> None:
        if not isinstance(self.robot_ids, tuple) or len(self.robot_ids) < 2:
            raise ValueError("robot_ids must contain at least two robots")
        if any(not isinstance(x, str) or not x.strip() for x in self.robot_ids):
            raise ValueError("robot IDs must be non-empty strings")
        if len(set(self.robot_ids)) != len(self.robot_ids):
            raise ValueError("robot IDs must be unique")
        if not isinstance(self.allowed_signatures, Mapping) or not self.allowed_signatures:
            raise ValueError("at least one hypothesis is required in a mapping")
        for hypothesis_id, signatures in self.allowed_signatures.items():
            if not isinstance(hypothesis_id, str) or not hypothesis_id.strip():
                raise ValueError("hypothesis IDs must be non-empty strings")
            if not isinstance(signatures, (set, frozenset)) or not signatures:
                raise ValueError(f"{hypothesis_id} needs a non-empty set of allowed signatures")
            for signature in signatures:
                if not isinstance(signature, MultiChannelSignature):
                    raise TypeError("allowed signatures must be MultiChannelSignature values")
                signature.validate(len(self.robot_ids))


@dataclass(frozen=True)
class MultiChannelDiagnosis:
    status: DiagnosisStatus
    candidate_hypothesis_ids: tuple[str, ...]
    identified_hypothesis_id: str | None
    observed_signature: MultiChannelSignature


def diagnose_multichannel(
    signature: MultiChannelSignature,
    model: MultiChannelHypothesisModel,
) -> MultiChannelDiagnosis:
    """Match the complete channel/missingness pattern without collapsing channels."""
    signature.validate(len(model.robot_ids))
    candidates = tuple(sorted(
        hypothesis_id
        for hypothesis_id, allowed in model.allowed_signatures.items()
        if signature in allowed
    ))
    if len(candidates) == 1:
        return MultiChannelDiagnosis(DiagnosisStatus.IDENTIFIED, candidates, candidates[0], signature)
    if len(candidates) > 1:
        return MultiChannelDiagnosis(DiagnosisStatus.AMBIGUOUS, candidates, None, signature)
    return MultiChannelDiagnosis(DiagnosisStatus.UNKNOWN, (), None, signature)


MultiChannelTrace = tuple[MultiChannelSignature, ...]


@dataclass(frozen=True)
class MultiChannelTemporalHypothesisModel:
    """Finite set of permitted heterogeneous evidence traces at a fixed horizon."""
    robot_ids: tuple[str, ...]
    allowed_traces: Mapping[str, frozenset[MultiChannelTrace]]

    def __post_init__(self) -> None:
        if not isinstance(self.robot_ids, tuple) or len(self.robot_ids) < 2:
            raise ValueError("robot_ids must contain at least two robots")
        if any(not isinstance(robot, str) or not robot.strip() for robot in self.robot_ids):
            raise ValueError("robot IDs must be non-empty strings")
        if len(set(self.robot_ids)) != len(self.robot_ids):
            raise ValueError("robot IDs must be unique")
        if not isinstance(self.allowed_traces, Mapping) or not self.allowed_traces:
            raise ValueError("allowed_traces must be a non-empty mapping")
        all_traces = []
        for hypothesis_id, traces in self.allowed_traces.items():
            if not isinstance(hypothesis_id, str) or not hypothesis_id.strip():
                raise ValueError("hypothesis IDs must be non-empty strings")
            if not isinstance(traces, (set, frozenset)) or not traces:
                raise ValueError(f"{hypothesis_id} needs a non-empty set of traces")
            for trace in traces:
                if not isinstance(trace, tuple) or not trace:
                    raise ValueError("each trace must be a non-empty tuple")
                for signature in trace:
                    if not isinstance(signature, MultiChannelSignature):
                        raise TypeError("trace entries must be MultiChannelSignature values")
                    signature.validate(len(self.robot_ids))
                all_traces.append(trace)
        horizons = {len(trace) for trace in all_traces}
        if len(horizons) != 1:
            raise ValueError("all permitted traces must have the same horizon")


@dataclass(frozen=True)
class MultiChannelTemporalDiagnosis:
    status: DiagnosisStatus
    candidate_hypothesis_ids: tuple[str, ...]
    identified_hypothesis_id: str | None
    observed_trace: MultiChannelTrace


def _signature_matches_observation(
    observed: MultiChannelSignature,
    permitted: MultiChannelSignature,
) -> bool:
    """Observed None is a wildcard for unavailable evidence; it is never False."""
    if observed.action_alarms != permitted.action_alarms:
        return False
    if any(
        value is not None and value != permitted_value
        for value, permitted_value in zip(observed.perception_alarms, permitted.perception_alarms)
    ):
        return False
    if (observed.independent_hazard_cue is not None
            and observed.independent_hazard_cue != permitted.independent_hazard_cue):
        return False
    for observed_row, permitted_row in zip(
        observed.communication_available, permitted.communication_available
    ):
        for value, permitted_value in zip(observed_row, permitted_row):
            if value is not None and value != permitted_value:
                return False
    return True


def diagnose_multichannel_trace(
    observed_trace: MultiChannelTrace,
    model: MultiChannelTemporalHypothesisModel,
) -> MultiChannelTemporalDiagnosis:
    """Diagnose a fixed temporal window, retaining all hypotheses consistent with observed channels."""
    if not isinstance(observed_trace, tuple) or not observed_trace:
        raise ValueError("observed_trace must be a non-empty tuple")
    first_hypothesis_traces = next(iter(model.allowed_traces.values()))
    expected_horizon = len(next(iter(first_hypothesis_traces)))
    if len(observed_trace) != expected_horizon:
        raise ValueError("observed trace horizon does not match temporal model")
    for signature in observed_trace:
        if not isinstance(signature, MultiChannelSignature):
            raise TypeError("observed trace entries must be MultiChannelSignature values")
        signature.validate(len(model.robot_ids))
    candidates = []
    for hypothesis_id, traces in model.allowed_traces.items():
        if any(
            all(_signature_matches_observation(obs, allowed)
                for obs, allowed in zip(observed_trace, permitted_trace))
            for permitted_trace in traces
        ):
            candidates.append(hypothesis_id)
    candidate_ids = tuple(sorted(candidates))
    if len(candidate_ids) == 1:
        return MultiChannelTemporalDiagnosis(
            DiagnosisStatus.IDENTIFIED, candidate_ids, candidate_ids[0], observed_trace
        )
    if candidate_ids:
        return MultiChannelTemporalDiagnosis(
            DiagnosisStatus.AMBIGUOUS, candidate_ids, None, observed_trace
        )
    return MultiChannelTemporalDiagnosis(
        DiagnosisStatus.UNKNOWN, (), None, observed_trace
    )
