"""Joint probabilistic diagnosis of robot observations and message availability.

Unlike marginalizing missing values, this model treats the communication
availability pattern as part of the evidence. The experimenter specifies
P(observation trace, availability mask | hypothesis).
"""
from __future__ import annotations

from dataclasses import dataclass
import math
import random
from typing import Mapping

from .diagnosability import DiagnosisStatus, ObservationTrace
from .probabilistic_diagnosis import PartialTrace, normalize_partial_trace

AvailabilityTrace = tuple[tuple[bool, ...], ...]
JointSignature = tuple[ObservationTrace, AvailabilityTrace]


@dataclass(frozen=True)
class JointHypothesisModel:
    """Joint likelihood tables over latent observations and delivery masks."""

    likelihoods: Mapping[str, Mapping[JointSignature, float]]
    priors: Mapping[str, float]

    def __post_init__(self):
        ids = set(self.likelihoods)
        if not ids or ids != set(self.priors):
            raise ValueError("likelihoods and priors must have identical non-empty hypothesis IDs")
        reference_shape = None
        for hypothesis_id, distribution in self.likelihoods.items():
            if not distribution:
                raise ValueError(f"{hypothesis_id} needs at least one joint signature")
            total = 0.0
            for signature, probability in distribution.items():
                if not isinstance(signature, tuple) or len(signature) != 2:
                    raise ValueError("joint signature must be (observation_trace, availability_trace)")
                observations, availability = signature
                if not observations or len(observations) != len(availability):
                    raise ValueError("observation and availability horizons must match")
                shape = (len(observations), len(observations[0]))
                if shape[1] < 2:
                    raise ValueError("at least two robots are required")
                if any(len(row) != shape[1] for row in observations + availability):
                    raise ValueError("all signature rows must have equal width")
                if any(type(x) is not bool for row in observations for x in row):
                    raise ValueError("latent observations must contain bool values")
                if any(type(x) is not bool for row in availability for x in row):
                    raise ValueError("availability masks must contain bool values")
                if reference_shape is None:
                    reference_shape = shape
                if shape != reference_shape:
                    raise ValueError("all joint signatures must share horizon and robot count")
                if isinstance(probability, bool) or not isinstance(probability, (int, float)):
                    raise ValueError("joint likelihoods must be numeric")
                if not math.isfinite(float(probability)) or probability < 0:
                    raise ValueError("joint likelihoods must be finite and non-negative")
                total += probability
            if not math.isclose(total, 1.0, rel_tol=1e-9, abs_tol=1e-9):
                raise ValueError(f"joint likelihoods for {hypothesis_id} must sum to 1")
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
class JointDiagnosis:
    status: DiagnosisStatus
    posterior: Mapping[str, float]
    candidate_hypothesis_ids: tuple[str, ...]
    evidence_probability: float
    credible_mass: float
    observation_trace: PartialTrace


@dataclass(frozen=True)
class JointSample:
    """One sampled episode, retaining latent truth for evaluation."""

    hypothesis_id: str
    latent_observations: ObservationTrace
    message_available: AvailabilityTrace
    observed_trace: PartialTrace


def _matches_joint(signature: JointSignature, partial: PartialTrace) -> bool:
    observations, availability = signature
    for obs_row, available_row, partial_row in zip(observations, availability, partial):
        for value, delivered, received in zip(obs_row, available_row, partial_row):
            if delivered:
                if received is None or received is not value:
                    return False
            elif received is not None:
                return False
    return True


def diagnose_joint(
    trace,
    model: JointHypothesisModel,
    credible_mass: float = 0.95,
) -> JointDiagnosis:
    """Bayesian diagnosis using both received values and missing-message pattern."""
    partial = normalize_partial_trace(trace)
    if isinstance(credible_mass, bool) or not isinstance(credible_mass, (int, float)):
        raise ValueError("credible_mass must be numeric")
    if not math.isfinite(float(credible_mass)) or not 0.0 < credible_mass <= 1.0:
        raise ValueError("credible_mass must be finite and in (0, 1]")
    horizon, width = len(partial), len(partial[0])
    evidence = {}
    for hypothesis_id, distribution in model.likelihoods.items():
        likelihood = 0.0
        for signature, probability in distribution.items():
            observations, _ = signature
            if len(observations) != horizon or len(observations[0]) != width:
                raise ValueError("observation shape does not match model")
            if _matches_joint(signature, partial):
                likelihood += probability
        evidence[hypothesis_id] = model.priors[hypothesis_id] * likelihood
    normalizer = sum(evidence.values())
    if normalizer <= 0.0:
        return JointDiagnosis(DiagnosisStatus.UNKNOWN, {}, (), 0.0, float(credible_mass), partial)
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
    return JointDiagnosis(status, posterior, tuple(candidates), normalizer, float(credible_mass), partial)


def sample_joint_episode(
    hypothesis_id: str,
    model: JointHypothesisModel,
    rng: random.Random,
) -> JointSample:
    """Sample an episode from P(observations, delivery | hypothesis)."""
    if hypothesis_id not in model.likelihoods:
        raise ValueError("unknown hypothesis_id")
    if not isinstance(rng, random.Random):
        raise ValueError("rng must be random.Random")
    distribution = model.likelihoods[hypothesis_id]
    draw = rng.random()
    cumulative = 0.0
    selected = None
    for signature, probability in distribution.items():
        cumulative += probability
        if draw < cumulative:
            selected = signature
            break
    if selected is None:
        selected = next(reversed(distribution))
    observations, availability = selected
    observed = tuple(
        tuple(value if delivered else None for value, delivered in zip(obs_row, mask_row))
        for obs_row, mask_row in zip(observations, availability)
    )
    return JointSample(hypothesis_id, observations, availability, observed)
