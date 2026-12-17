"""Conservative, provenance-aware diagnosis over finite fault signatures.

This is an experimental deterministic baseline, not a learned causal model.
Missing observations are treated as unknown (wildcards), never as negative evidence.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from .contracts import Diagnosis


@dataclass(frozen=True)
class Observation:
    channel: str
    value: str
    evidence_id: str
    origin_id: str
    origin_verified: bool = False
    lineage_complete: bool = False


@dataclass(frozen=True)
class FaultHypothesis:
    cause_id: str
    expected: Mapping[str, str]


def diagnose(
    observations: tuple[Observation, ...] | list[Observation],
    hypotheses: tuple[FaultHypothesis, ...] | list[FaultHypothesis],
    *,
    min_independent_origins: int = 2,
) -> Diagnosis:
    """Return IDENTIFIED only for one matching cause and enough distinct origins.

    origin_id denotes the underlying information origin, not the agent/provider
    that repeated or transformed it. Two calls over the same source must share
    an origin_id and therefore count once.
    """
    if min_independent_origins < 1:
        raise ValueError("min_independent_origins must be at least one.")
    if not observations or not hypotheses:
        return Diagnosis("UNKNOWN", rationale="No observations or no fault model.")

    evidence_ids = tuple(dict.fromkeys(item.evidence_id for item in observations))
    if any(not item.evidence_id or not item.origin_id or not item.channel for item in observations):
        return Diagnosis("UNKNOWN", (), evidence_ids, "Observation provenance is incomplete.")
    if any(not item.origin_verified for item in observations):
        return Diagnosis("UNKNOWN", (), evidence_ids, "Origin metadata is unverified; independent-source claims are not trusted.")
    if any(not item.lineage_complete for item in observations):
        return Diagnosis("UNKNOWN", (), evidence_ids, "Lineage is incomplete; diagnosis is held conservatively.")

    matching: list[str] = []
    for hypothesis in hypotheses:
        if not hypothesis.cause_id or not hypothesis.expected:
            continue
        # Every observed channel must be predicted and agree. Missing channels
        # are absent from observations and impose no constraint.
        if all(
            item.channel in hypothesis.expected
            and hypothesis.expected[item.channel] == item.value
            for item in observations
        ):
            matching.append(hypothesis.cause_id)

    matching = list(dict.fromkeys(matching))
    if len(matching) > 1:
        return Diagnosis(
            "AMBIGUOUS", tuple(matching), evidence_ids,
            "Multiple fault hypotheses are observationally equivalent under the available trace.",
        )
    if not matching:
        return Diagnosis(
            "UNKNOWN", (), evidence_ids,
            "No configured fault hypothesis explains all observed values.",
        )

    independent_origins = {item.origin_id for item in observations}
    if len(independent_origins) < min_independent_origins:
        return Diagnosis(
            "UNKNOWN", tuple(matching), evidence_ids,
            f"One candidate remains, but only {len(independent_origins)} independent origin(s) "
            f"are available; {min_independent_origins} required.",
        )
    return Diagnosis(
        "IDENTIFIED", tuple(matching), evidence_ids,
        "One hypothesis matches and the minimum number of distinct information origins is met.",
    )
