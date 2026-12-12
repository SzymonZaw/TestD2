"""Probabilistic set-valued diagnosis with explicit missing-message handling.

A missing observation (None) is marginalized over latent complete signatures;
it is never interpreted as a negative alarm. Probabilities are conditional
signature likelihoods supplied by the experimenter, not learned VLA models.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
import random
from typing import Mapping

from .diagnosability import DiagnosisStatus, ObservationTrace


PartialObservation = tuple[bool | None, ...]
PartialTrace = tuple[PartialObservation, ...]


def normalize_partial_trace(trace) -> PartialTrace:
    result = tuple(tuple(row) for row in trace)
    if not result or any(not row for row in result):
        raise ValueError("trace must contain non-empty observations")
    width = len(result[0])
    if width < 2:
        raise ValueError("at least two robot observations are required")
    if any(len(row) != width for row in result):
        raise ValueError("all observations must have equal width")
    if any(value is not None and type(value) is not bool for row in result for value in row):
        raise ValueError("observations must be bool or None (missing)")
    return result


@dataclass(frozen=True)
class ProbabilisticHypothesisModel:
    """Distribution over complete bool-valued traces for each causal hypothesis."""

    likelihoods: Mapping[str, Mapping[ObservationTrace, float]]
    priors: Mapping[str, float]

    def __post_init__(self):
        ids = set(self.likelihoods)
        if not ids or ids != set(self.priors):
            raise ValueError("likelihoods and priors must have identical non-empty hypothesis IDs")
        reference_shape = None
        for hypothesis_id, distribution in self.likelihoods.items():
            if not distribution:
                raise ValueError(f"{hypothesis_id} needs at least one complete signature")
            total = 0.0
            for trace, probability in distribution.items():
                if not trace or any(not row for row in trace):
                    raise ValueError("complete signatures must have positive horizon")
                shape = (len(trace), len(trace[0]))
                if shape[1] < 2 or any(len(row) != shape[1] for row in trace):
                    raise ValueError("signature rows must have equal width for at least two robots")
                if any(type(value) is not bool for row in trace for value in row):
                    raise ValueError("model signatures must contain bool values only")
                if reference_shape is None:
                    reference_shape = shape
                if shape != reference_shape:
                    raise ValueError("all signatures must share horizon and robot count")
                if isinstance(probability, bool) or not isinstance(probability, (int, float)):
                    raise ValueError("likelihoods must be numeric")
                if not math.isfinite(float(probability)) or probability < 0:
                    raise ValueError("likelihoods must be finite and non-negative")
                total += probability
            if not math.isclose(total, 1.0, rel_tol=1e-9, abs_tol=1e-9):
                raise ValueError(f"signature likelihoods for {hypothesis_id} must sum to 1")
        prior_total = 0.0
        for value in self.priors.values():
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError("priors must be numeric")
            if not math.isfinite(float(value)) or value < 0:
                raise ValueError("priors must be finite and non-negative")
            prior_total += value
        if not math.isclose(prior_total, 1.0, rel_tol=1e-9, abs_tol=1e-9):
            raise ValueError("priors must sum to 1")


@dataclass(frozen=True)
class ProbabilisticDiagnosis:
    status: DiagnosisStatus
    posterior: Mapping[str, float]
    candidate_hypothesis_ids: tuple[str, ...]
    evidence_probability: float
    credible_mass: float
    observation_trace: PartialTrace


def _matches_partial(full: ObservationTrace, partial: PartialTrace) -> bool:
    return all(
        observed is None or observed is actual
        for full_row, partial_row in zip(full, partial)
        for actual, observed in zip(full_row, partial_row)
    )


def diagnose_probabilistic(
    trace,
    model: ProbabilisticHypothesisModel,
    credible_mass: float = 0.95,
) -> ProbabilisticDiagnosis:
    """Bayesian set-valued diagnosis; None entries marginalize missing messages."""
    partial = normalize_partial_trace(trace)
    if isinstance(credible_mass, bool) or not isinstance(credible_mass, (int, float)):
        raise ValueError("credible_mass must be numeric")
    if not 0.0 < credible_mass <= 1.0:
        raise ValueError("credible_mass must be in (0, 1]")
    horizon, width = len(partial), len(partial[0])
    evidence = {}
    for hypothesis_id, distribution in model.likelihoods.items():
        total = 0.0
        for signature, likelihood in distribution.items():
            if len(signature) != horizon or len(signature[0]) != width:
                raise ValueError("observation shape does not match model")
            if _matches_partial(signature, partial):
                total += likelihood
        evidence[hypothesis_id] = model.priors[hypothesis_id] * total
    normalizer = sum(evidence.values())
    if normalizer <= 0.0:
        return ProbabilisticDiagnosis(
            DiagnosisStatus.UNKNOWN, {}, (), 0.0, float(credible_mass), partial
        )
    posterior = {key: value / normalizer for key, value in evidence.items()}
    ranked = sorted(posterior, key=lambda key: (-posterior[key], key))
    candidates = []
    cumulative = 0.0
    for hypothesis_id in ranked:
        if posterior[hypothesis_id] <= 0.0:
            continue
        candidates.append(hypothesis_id)
        cumulative += posterior[hypothesis_id]
        if cumulative + 1e-12 >= credible_mass:
            break
    status = DiagnosisStatus.IDENTIFIED if len(candidates) == 1 else DiagnosisStatus.AMBIGUOUS
    return ProbabilisticDiagnosis(
        status, posterior, tuple(candidates), normalizer,
        float(credible_mass), partial
    )


def apply_message_dropout(trace, dropout_probability: float, rng: random.Random) -> PartialTrace:
    """Mask delivered observations as None; does not alter the underlying trace."""
    complete = tuple(tuple(row) for row in trace)
    if not complete or any(not row for row in complete):
        raise ValueError("trace must be non-empty")
    if isinstance(dropout_probability, bool) or not isinstance(dropout_probability, (int, float)):
        raise ValueError("dropout_probability must be numeric")
    if not math.isfinite(float(dropout_probability)) or not 0.0 <= dropout_probability <= 1.0:
        raise ValueError("dropout_probability must be in [0, 1]")
    if not isinstance(rng, random.Random):
        raise ValueError("rng must be random.Random")
    if any(type(value) is not bool for row in complete for value in row):
        raise ValueError("complete trace must contain bool values")
    width = len(complete[0])
    if width < 2 or any(len(row) != width for row in complete):
        raise ValueError("trace rows must have equal width for at least two robots")
    return tuple(tuple(None if rng.random() < dropout_probability else value for value in row)
                 for row in complete)
