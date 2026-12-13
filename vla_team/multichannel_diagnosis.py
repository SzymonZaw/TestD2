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
