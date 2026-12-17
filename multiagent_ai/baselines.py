"""Independent diagnosis baselines for controlled synthetic traces.

The model-based baseline performs consistency-based minimal diagnosis over the
provided finite system model. The trace baseline is a deliberately lightweight
first-failure localizer; it uses event order and ignores downstream observations.
Neither baseline is claimed to reproduce a particular published implementation.
"""
from __future__ import annotations

from .contracts import Diagnosis
from .diagnosis import FaultHypothesis, Observation


def model_based_diagnose(
    observations: tuple[Observation, ...] | list[Observation],
    hypotheses: tuple[FaultHypothesis, ...] | list[FaultHypothesis],
) -> Diagnosis:
    """Enumerate consistent fault hypotheses and retain minimum-cardinality ones.

    Each configured non-nominal hypothesis represents one faulty component;
    the no_fault model has cardinality zero. Missing channels impose no
    constraint. Provenance is intentionally not consulted in this baseline.
    """
    if not observations or not hypotheses:
        return Diagnosis("UNKNOWN", rationale="No observations or system model.")
    if any(not item.channel or not item.evidence_id for item in observations):
        return Diagnosis("UNKNOWN", rationale="Trace contains incomplete observations.")

    consistent = []
    for hypothesis in hypotheses:
        if not hypothesis.cause_id or not hypothesis.expected:
            continue
        if all(
            item.channel in hypothesis.expected
            and hypothesis.expected[item.channel] == item.value
            for item in observations
        ):
            cost = 0 if hypothesis.cause_id == "no_fault" else 1
            consistent.append((cost, hypothesis.cause_id))

    if not consistent:
        return Diagnosis("UNKNOWN", rationale="No system model is consistent with the observations.")
    minimum = min(cost for cost, _ in consistent)
    candidates = tuple(dict.fromkeys(
        cause for cost, cause in consistent if cost == minimum
    ))
    if len(candidates) != 1:
        return Diagnosis(
            "AMBIGUOUS", candidates,
            tuple(item.evidence_id for item in observations),
            "Multiple minimum-cardinality model diagnoses remain consistent.",
        )
    return Diagnosis(
        "IDENTIFIED", candidates,
        tuple(item.evidence_id for item in observations),
        "One minimum-cardinality model diagnosis is consistent with all observed channels.",
    )


def trace_first_failure_diagnose(
    observations: tuple[Observation, ...] | list[Observation],
    hypotheses: tuple[FaultHypothesis, ...] | list[FaultHypothesis],
    *,
    nominal_value: str = "ok",
) -> Diagnosis:
    """Attribute the earliest non-nominal event using only its local signature.

    This intentionally ignores later events, source provenance and causal
    propagation. It is a transparent trace-localization heuristic, not a
    general-purpose trace diagnosis algorithm.
    """
    if not observations or not hypotheses:
        return Diagnosis("UNKNOWN", rationale="No trace events or fault model.")
    first = next((item for item in observations if item.value != nominal_value), None)
    if first is None:
        return Diagnosis(
            "IDENTIFIED", ("no_fault",),
            tuple(item.evidence_id for item in observations),
            "No non-nominal event occurs in the supplied trace.",
        )

    candidates = tuple(dict.fromkeys(
        hypothesis.cause_id
        for hypothesis in hypotheses
        if hypothesis.cause_id != "no_fault"
        and hypothesis.expected.get(first.channel) == first.value
    ))
    if not candidates:
        return Diagnosis(
            "UNKNOWN", (), (first.evidence_id,),
            "The first non-nominal event is not explained by any configured local signature.",
        )
    if len(candidates) > 1:
        return Diagnosis(
            "AMBIGUOUS", candidates, (first.evidence_id,),
            "Several causes explain the first failing event; later trace context is intentionally ignored.",
        )
    return Diagnosis(
        "IDENTIFIED", candidates, (first.evidence_id,),
        "A unique configured cause matches the first non-nominal event.",
    )
