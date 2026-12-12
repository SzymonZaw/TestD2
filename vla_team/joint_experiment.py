"""Monte Carlo comparison of joint and marginal probabilistic diagnosis.

The finite hypothesis space is every robot error vector. Its prior follows the
exchangeable Bernoulli mixture used by the core experiment, preserving the
requested marginal error probability and pairwise correlation. Detector
alarms and message delivery are then generated conditionally on that vector.
"""
from __future__ import annotations

from bisect import bisect_right
from dataclasses import asdict, dataclass
import itertools
import math
import random

from .baselines import evaluate_binary_detection
from .diagnosability import (
    DiagnosisResult, DiagnosisStatus, evaluate_set_valued_diagnoses,
)
from .joint_diagnosis import JointHypothesisModel, diagnose_joint
from .probabilistic_diagnosis import (
    ProbabilisticHypothesisModel, diagnose_probabilistic,
)


@dataclass(frozen=True)
class JointExperimentConfig:
    episodes: int = 5000
    n_robots: int = 3
    marginal_error_probability: float = 0.2
    correlation: float = 0.4
    detector_sensitivity: float = 0.85
    detector_false_positive_rate: float = 0.05
    nominal_dropout_probability: float = 0.05
    faulty_dropout_probability: float = 0.45
    credible_mass: float = 0.95
    seed: int = 17

    def validate(self):
        if isinstance(self.episodes, bool) or not isinstance(self.episodes, int) or self.episodes < 1:
            raise ValueError("episodes must be a positive integer")
        if isinstance(self.n_robots, bool) or not isinstance(self.n_robots, int) or not 2 <= self.n_robots <= 5:
            raise ValueError("n_robots must be an integer in [2, 5] for exhaustive enumeration")
        if isinstance(self.seed, bool) or not isinstance(self.seed, int):
            raise ValueError("seed must be an integer")
        for name in (
            "marginal_error_probability", "correlation", "detector_sensitivity",
            "detector_false_positive_rate", "nominal_dropout_probability",
            "faulty_dropout_probability",
        ):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{name} must be numeric")
            if not math.isfinite(float(value)) or not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be finite and in [0, 1]")
        if isinstance(self.credible_mass, bool) or not isinstance(self.credible_mass, (int, float)):
            raise ValueError("credible_mass must be numeric")
        if not math.isfinite(float(self.credible_mass)) or not 0.0 < self.credible_mass <= 1.0:
            raise ValueError("credible_mass must be finite and in (0, 1]")


def _hypothesis_id(errors):
    return "errors:" + "".join("1" if flag else "0" for flag in errors)


def _mixture_pattern_prior(errors, p, rho):
    """P(error vector) under shared-Bernoulli/independent mixture."""
    independent = math.prod(p if flag else 1.0 - p for flag in errors)
    shared = p if all(errors) else (1.0 - p if not any(errors) else 0.0)
    return rho * shared + (1.0 - rho) * independent


def _build_models(config):
    n = config.n_robots
    error_patterns = tuple(itertools.product((False, True), repeat=n))
    alarm_patterns = tuple(itertools.product((False, True), repeat=n))
    delivery_patterns = tuple(itertools.product((False, True), repeat=n))
    priors = {
        _hypothesis_id(errors): _mixture_pattern_prior(
            errors, config.marginal_error_probability, config.correlation
        )
        for errors in error_patterns
    }
    prior_total = sum(priors.values())
    priors = {key: value / prior_total for key, value in priors.items()}

    joint_likelihoods = {}
    marginal_likelihoods = {}
    for errors in error_patterns:
        hypothesis_id = _hypothesis_id(errors)
        joint_distribution = {}
        marginal_distribution = {}
        for alarms in alarm_patterns:
            alarm_probability = math.prod(
                (config.detector_sensitivity if error else config.detector_false_positive_rate)
                if alarm else
                (1.0 - config.detector_sensitivity if error else 1.0 - config.detector_false_positive_rate)
                for error, alarm in zip(errors, alarms)
            )
            for delivered in delivery_patterns:
                delivery_probability = math.prod(
                    (1.0 - (config.faulty_dropout_probability if error else config.nominal_dropout_probability))
                    if is_delivered else
                    (config.faulty_dropout_probability if error else config.nominal_dropout_probability)
                    for error, is_delivered in zip(errors, delivered)
                )
                probability = alarm_probability * delivery_probability
                signature = ((tuple(alarms),), (tuple(delivered),))
                joint_distribution[signature] = probability
                observation_signature = (tuple(alarms),)
                marginal_distribution[observation_signature] = (
                    marginal_distribution.get(observation_signature, 0.0) + probability
                )
        joint_likelihoods[hypothesis_id] = joint_distribution
        marginal_likelihoods[hypothesis_id] = marginal_distribution

    return (
        JointHypothesisModel(joint_likelihoods, priors),
        ProbabilisticHypothesisModel(marginal_likelihoods, priors),
        priors,
    )


def _wilson(successes, total, z=1.959963984540054):
    if total <= 0:
        return None
    proportion = successes / total
    denominator = 1.0 + z * z / total
    center = (proportion + z * z / (2.0 * total)) / denominator
    half = z * math.sqrt(
        proportion * (1.0 - proportion) / total + z * z / (4.0 * total * total)
    ) / denominator
    return [max(0.0, center - half), min(1.0, center + half)]


def _posterior_metrics(truths, posteriors, hypothesis_ids):
    count = len(truths)
    brier_total = 0.0
    log_loss_total = 0.0
    confidence_pairs = []
    for truth, posterior in zip(truths, posteriors):
        brier_total += sum(
            (posterior.get(hypothesis_id, 0.0) - float(hypothesis_id == truth)) ** 2
            for hypothesis_id in hypothesis_ids
        )
        log_loss_total -= math.log(max(posterior.get(truth, 0.0), 1e-15))
        predicted = max(hypothesis_ids, key=lambda key: (posterior.get(key, 0.0), key))
        confidence_pairs.append((posterior.get(predicted, 0.0), float(predicted == truth)))

    bins = 10
    ece = 0.0
    bin_counts = []
    for index in range(bins):
        lower, upper = index / bins, (index + 1) / bins
        selected = [
            (confidence, correct) for confidence, correct in confidence_pairs
            if lower <= confidence < upper or (index == bins - 1 and confidence == 1.0)
        ]
        bin_counts.append(len(selected))
        if selected:
            mean_confidence = sum(item[0] for item in selected) / len(selected)
            accuracy = sum(item[1] for item in selected) / len(selected)
            ece += len(selected) / count * abs(mean_confidence - accuracy)
    return {
        "multiclass_brier_score": brier_total / count,
        "negative_log_likelihood": log_loss_total / count,
        "top_label_expected_calibration_error_10_bins": ece,
        "calibration_bin_counts": bin_counts,
    }


def _diagnosis_result(result):
    identified = result.candidate_hypothesis_ids[0] if result.status is DiagnosisStatus.IDENTIFIED else None
    return DiagnosisResult(
        result.status, result.candidate_hypothesis_ids, identified, result.observation_trace
    )


def _sampling_tables(joint_model):
    """Precompute CDFs so episode sampling uses binary search, not a full scan."""
    tables = {}
    for hypothesis_id, distribution in joint_model.likelihoods.items():
        signatures = []
        cumulative = []
        running = 0.0
        for signature, probability in distribution.items():
            running += probability
            signatures.append(signature)
            cumulative.append(running)
        cumulative[-1] = 1.0
        tables[hypothesis_id] = (cumulative, signatures)
    return tables


def _sample_signature(table, rng):
    cumulative, signatures = table
    index = bisect_right(cumulative, rng.random())
    if index >= len(signatures):
        index = len(signatures) - 1
    return signatures[index]


def run_joint_experiment(config: JointExperimentConfig):
    """Run reproducible paired evaluation with cached finite-trace diagnoses."""
    config.validate()
    joint_model, marginal_model, priors = _build_models(config)
    sampling_tables = _sampling_tables(joint_model)
    rng = random.Random(config.seed)
    hypothesis_ids = tuple(sorted(priors))
    joint_diagnosis_cache = {}
    marginal_diagnosis_cache = {}
    cumulative_prior = []
    running_prior = 0.0
    for hypothesis_id in hypothesis_ids:
        running_prior += priors[hypothesis_id]
        cumulative_prior.append(running_prior)
    cumulative_prior[-1] = 1.0

    joint_diagnoses = []
    marginal_diagnoses = []
    joint_posteriors = []
    marginal_posteriors = []
    truths = []
    team_truth = []
    received_alarms = []

    for _ in range(config.episodes):
        selected_index = bisect_right(cumulative_prior, rng.random())
        if selected_index >= len(hypothesis_ids):
            selected_index = len(hypothesis_ids) - 1
        selected_id = hypothesis_ids[selected_index]
        observations, availability = _sample_signature(sampling_tables[selected_id], rng)
        observed_trace = tuple(
            tuple(value if delivered else None for value, delivered in zip(obs_row, mask_row))
            for obs_row, mask_row in zip(observations, availability)
        )

        joint_result = joint_diagnosis_cache.get(observed_trace)
        if joint_result is None:
            joint_result = diagnose_joint(observed_trace, joint_model, config.credible_mass)
            joint_diagnosis_cache[observed_trace] = joint_result
        marginal_result = marginal_diagnosis_cache.get(observed_trace)
        if marginal_result is None:
            marginal_result = diagnose_probabilistic(observed_trace, marginal_model, config.credible_mass)
            marginal_diagnosis_cache[observed_trace] = marginal_result

        joint_diagnoses.append(_diagnosis_result(joint_result))
        marginal_diagnoses.append(_diagnosis_result(marginal_result))
        joint_posteriors.append(joint_result.posterior)
        marginal_posteriors.append(marginal_result.posterior)
        truths.append(selected_id)

        errors = tuple(char == "1" for char in selected_id.split(":", 1)[1])
        team_truth.append(any(errors))
        received_alarms.append(tuple(
            bool(alarm) if delivered else False
            for alarm, delivered in zip(observations[0], availability[0])
        ))

    joint_metrics = evaluate_set_valued_diagnoses(truths, joint_diagnoses)
    marginal_metrics = evaluate_set_valued_diagnoses(truths, marginal_diagnoses)
    joint_metrics["set_valued_coverage_95ci"] = _wilson(
        round(joint_metrics["set_valued_coverage"] * config.episodes), config.episodes
    )
    joint_metrics["identified_fraction_95ci"] = _wilson(
        round(joint_metrics["identified_fraction"] * config.episodes), config.episodes
    )
    marginal_metrics["set_valued_coverage_95ci"] = _wilson(
        round(marginal_metrics["set_valued_coverage"] * config.episodes), config.episodes
    )
    marginal_metrics["identified_fraction_95ci"] = _wilson(
        round(marginal_metrics["identified_fraction"] * config.episodes), config.episodes
    )

    alarm_team = [any(row) for row in received_alarms]
    majority_team = [sum(row) > config.n_robots / 2 for row in received_alarms]
    disagreement_team = [any(row) and not all(row) for row in received_alarms]
    baselines = {
        "or_received_alarm": evaluate_binary_detection(team_truth, alarm_team),
        "majority_received_alarm": evaluate_binary_detection(team_truth, majority_team),
        "disagreement_received_alarm": evaluate_binary_detection(team_truth, disagreement_team),
    }
    for metrics in baselines.values():
        metrics["recall_95ci"] = _wilson(metrics["tp"], metrics["tp"] + metrics["fn"])
        metrics["false_positive_rate_95ci"] = _wilson(metrics["fp"], metrics["fp"] + metrics["tn"])

    return {
        "protocol": "exhaustive_finite_hypothesis_joint_fault_communication_monte_carlo",
        "config": asdict(config),
        "prior_model": {
            "kind": "exchangeable_bernoulli_shared_draw_mixture",
            "marginal_error_probability": config.marginal_error_probability,
            "pairwise_correlation_parameter": config.correlation,
            "hypothesis_prior_sum": sum(priors.values()),
            "warning": "Prior is synthetic and exchangeable; correlation is not evidence of a shared physical cause.",
        },
        "communication_model": {
            "nominal_dropout_probability": config.nominal_dropout_probability,
            "faulty_robot_dropout_probability": config.faulty_dropout_probability,
            "conditional_independence": "message delivery is independent across robots conditional on the fixed error vector",
            "warning": "Fault-dependent dropout is an experimental intervention, not an empirical network estimate.",
        },
        "diagnosis": {
            "joint_uses_message_availability": joint_metrics,
            "marginalizes_message_availability": marginal_metrics,
            "joint_posterior_scores": _posterior_metrics(truths, joint_posteriors, hypothesis_ids),
            "marginal_posterior_scores": _posterior_metrics(truths, marginal_posteriors, hypothesis_ids),
        },
        "binary_team_detection_baselines": baselines,
        "computation": {
            "unique_observation_patterns": len(joint_diagnosis_cache),
            "possible_partial_patterns": 3 ** config.n_robots,
            "joint_diagnoses_reused": config.episodes - len(joint_diagnosis_cache),
            "marginal_diagnoses_reused": config.episodes - len(marginal_diagnosis_cache),
        },
        "interpretation_limits": [
            "The finite hypotheses are exact binary error vectors, not semantic VLA root-cause classes.",
            "The detector and communication likelihoods are specified by the experimenter, not learned or calibrated from robot data.",
            "The model has one observation time step and no delays, burst loss, network topology, or temporal fault dynamics.",
            "OR, majority, and disagreement baselines treat a missing alarm as no received alarm; this is a deliberately simple communication-unaware comparator.",
            "No result constitutes physical robot validation, a safety case, or evidence that a real fault causes communication loss.",
        ],
    }
