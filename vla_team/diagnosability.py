"""Set-valued fault diagnosis and finite-horizon diagnosability primitives.

The model is deliberately explicit: hypotheses map to the observation traces
they can produce. Matching observations identify a hypothesis only when the
compatible set is a singleton. Correlation or an alarm pattern alone is not a
causal explanation.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Iterable, Mapping


class HypothesisKind(str, Enum):
    NOMINAL = "nominal"
    FAULT_LOCAL = "fault_local"
    COMMON_CAUSE = "common_cause"
    MULTIPLE_LOCAL = "multiple_local"
    UNKNOWN_OUT_OF_MODEL = "unknown_out_of_model"


class DiagnosisStatus(str, Enum):
    IDENTIFIED = "identified"
    AMBIGUOUS = "ambiguous"
    UNKNOWN = "unknown"


Observation = tuple[bool, ...]
ObservationTrace = tuple[Observation, ...]


@dataclass(frozen=True)
class FailureHypothesis:
    """A named causal hypothesis; member_ids are claims, not observations."""

    hypothesis_id: str
    kind: HypothesisKind
    member_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.hypothesis_id, str) or not self.hypothesis_id.strip():
            raise ValueError("hypothesis_id must be a non-empty string")
        if not isinstance(self.kind, HypothesisKind):
            raise ValueError("kind must be a HypothesisKind")
        if len(set(self.member_ids)) != len(self.member_ids):
            raise ValueError("member_ids must be unique")
        if any(not isinstance(item, str) or not item.strip() for item in self.member_ids):
            raise ValueError("member_ids must contain non-empty strings")
        if self.kind in (HypothesisKind.NOMINAL, HypothesisKind.COMMON_CAUSE,
                         HypothesisKind.UNKNOWN_OUT_OF_MODEL) and self.member_ids:
            raise ValueError("member_ids are only valid for local-fault hypotheses")


@dataclass(frozen=True)
class HypothesisModel:
    """Finite observation model for a fixed observation horizon.

    Each hypothesis is associated with every trace it is allowed to produce.
    Traces have equal horizon and robot width within a model.
    """

    hypotheses: tuple[FailureHypothesis, ...]
    allowed_traces: Mapping[str, frozenset[ObservationTrace]]

    def __post_init__(self) -> None:
        ids = [h.hypothesis_id for h in self.hypotheses]
        if not ids or len(ids) != len(set(ids)):
            raise ValueError("model needs uniquely named hypotheses")
        if set(ids) != set(self.allowed_traces):
            raise ValueError("each hypothesis must have exactly one trace set")
        all_traces = [trace for traces in self.allowed_traces.values() for trace in traces]
        if not all_traces:
            raise ValueError("at least one allowed observation trace is required")
        horizon = len(all_traces[0])
        if horizon < 1:
            raise ValueError("observation traces must have a positive horizon")
        width = len(all_traces[0][0])
        if width < 2:
            raise ValueError("each observation must cover at least two robots")
        for trace in all_traces:
            if len(trace) != horizon:
                raise ValueError("all traces must have the same horizon")
            for observation in trace:
                if len(observation) != width or any(type(flag) is not bool for flag in observation):
                    raise ValueError("observations must be equal-width tuples of bools")


@dataclass(frozen=True)
class DiagnosisResult:
    status: DiagnosisStatus
    candidate_hypothesis_ids: tuple[str, ...]
    identified_hypothesis_id: str | None
    observation_trace: ObservationTrace

    @property
    def is_causally_identified(self) -> bool:
        return self.status is DiagnosisStatus.IDENTIFIED


def normalize_trace(trace: Iterable[Iterable[bool]]) -> ObservationTrace:
    normalized = tuple(tuple(row) for row in trace)
    if not normalized or any(not row for row in normalized):
        raise ValueError("trace must contain non-empty observations")
    if any(type(flag) is not bool for row in normalized for flag in row):
        raise ValueError("observation flags must be bool values")
    width = len(normalized[0])
    if width < 2 or any(len(row) != width for row in normalized):
        raise ValueError("observations must have equal width for at least two robots")
    return normalized


def diagnose_trace(trace: Iterable[Iterable[bool]], model: HypothesisModel) -> DiagnosisResult:
    """Return all compatible causes; never force a choice among indistinguishable causes."""
    observed = normalize_trace(trace)
    horizon = len(observed)
    if any(len(allowed) != horizon for traces in model.allowed_traces.values() for allowed in traces):
        raise ValueError("trace horizon does not match the hypothesis model")
    candidates = tuple(sorted(
        hypothesis_id
        for hypothesis_id, traces in model.allowed_traces.items()
        if observed in traces
    ))
    if len(candidates) == 1:
        return DiagnosisResult(DiagnosisStatus.IDENTIFIED, candidates, candidates[0], observed)
    if len(candidates) > 1:
        return DiagnosisResult(DiagnosisStatus.AMBIGUOUS, candidates, None, observed)
    return DiagnosisResult(DiagnosisStatus.UNKNOWN, (), None, observed)


def observational_equivalence_classes(model: HypothesisModel) -> tuple[tuple[str, ...], ...]:
    """Group hypotheses that permit exactly the same observation traces."""
    groups: dict[frozenset[ObservationTrace], list[str]] = {}
    for hypothesis in model.hypotheses:
        groups.setdefault(model.allowed_traces[hypothesis.hypothesis_id], []).append(hypothesis.hypothesis_id)
    return tuple(sorted((tuple(sorted(ids)) for ids in groups.values()), key=lambda ids: ids))


def identifiable_within_horizon(model: HypothesisModel, hypothesis_id: str) -> bool:
    """True iff every trace allowed by this hypothesis excludes every alternative."""
    if hypothesis_id not in model.allowed_traces:
        raise KeyError(hypothesis_id)
    target = model.allowed_traces[hypothesis_id]
    alternatives = set().union(*(
        traces for other_id, traces in model.allowed_traces.items()
        if other_id != hypothesis_id
    )) if len(model.hypotheses) > 1 else set()
    return bool(target) and target.isdisjoint(alternatives)


def evaluate_set_valued_diagnoses(
    true_hypothesis_ids: Iterable[str],
    diagnoses: Iterable[DiagnosisResult],
) -> dict:
    """Evaluate attribution, unknown handling, coverage and selective risk."""
    truths, results = list(true_hypothesis_ids), list(diagnoses)
    if not truths or len(truths) != len(results):
        raise ValueError("truths and diagnoses must have equal non-zero length")
    false_attributions = 0
    unknown_truths = 0
    unknown_recalled = 0
    covered = 0
    singleton = 0
    selective_errors = 0
    for truth, result in zip(truths, results):
        if not isinstance(truth, str) or not truth:
            raise ValueError("true hypothesis IDs must be non-empty strings")
        is_unknown_truth = truth == "unknown_out_of_model"
        unknown_truths += int(is_unknown_truth)
        if result.status is DiagnosisStatus.UNKNOWN:
            unknown_recalled += int(is_unknown_truth)
            continue
        if truth in result.candidate_hypothesis_ids:
            covered += 1
        else:
            false_attributions += int(result.status is DiagnosisStatus.IDENTIFIED)
        if result.status is DiagnosisStatus.IDENTIFIED:
            singleton += 1
            selective_errors += int(result.identified_hypothesis_id != truth)
    return {
        "episodes": len(truths),
        "false_attributions": false_attributions,
        "unknown_truths": unknown_truths,
        "unknown_recall": unknown_recalled / unknown_truths if unknown_truths else None,
        "set_valued_coverage": covered / len(truths),
        "identified_fraction": singleton / len(truths),
        "selective_risk": selective_errors / singleton if singleton else None,
    }
