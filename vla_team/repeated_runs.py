"""Repeated-seed evaluation with seed-level uncertainty intervals.

Each seed is an independent Monte Carlo replicate. Joint and marginal
diagnoses within a replicate are evaluated on the same simulated episodes;
their differences are therefore paired within seed. Bootstrap resampling is
performed over seeds, not over episodes treated as independent experiments.
"""
from __future__ import annotations

from dataclasses import replace
import math
import random
from typing import Iterable

from .joint_experiment import JointExperimentConfig, run_joint_experiment


DELTA_METRICS = (
    "negative_log_likelihood",
    "multiclass_brier_score",
    "top_label_expected_calibration_error_10_bins",
    "set_valued_coverage",
    "identified_fraction",
)


def _percentile(sorted_values: list[float], probability: float) -> float:
    if len(sorted_values) == 1:
        return sorted_values[0]
    position = probability * (len(sorted_values) - 1)
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return sorted_values[lower]
    weight = position - lower
    return sorted_values[lower] * (1.0 - weight) + sorted_values[upper] * weight


def _bootstrap_interval(values: list[float], samples: int, confidence: float, seed: int):
    rng = random.Random(seed)
    means = []
    count = len(values)
    for _ in range(samples):
        means.append(sum(values[rng.randrange(count)] for _ in range(count)) / count)
    means.sort()
    alpha = (1.0 - confidence) / 2.0
    return [_percentile(means, alpha), _percentile(means, 1.0 - alpha)]


def run_repeated_joint_experiment(
    base_config: JointExperimentConfig,
    seeds: Iterable[int],
    bootstrap_samples: int = 2000,
    confidence_level: float = 0.95,
) -> dict:
    """Run independent seeds and summarize paired joint-minus-marginal deltas."""
    base_config.validate()
    seed_values = tuple(seeds)
    if len(seed_values) < 2 or any(isinstance(s, bool) or not isinstance(s, int) for s in seed_values):
        raise ValueError("seeds must contain at least two integer values")
    if len(set(seed_values)) != len(seed_values):
        raise ValueError("seeds must be unique")
    if isinstance(bootstrap_samples, bool) or not isinstance(bootstrap_samples, int) or bootstrap_samples < 100:
        raise ValueError("bootstrap_samples must be an integer >= 100")
    if isinstance(confidence_level, bool) or not isinstance(confidence_level, (int, float)):
        raise ValueError("confidence_level must be numeric")
    if not math.isfinite(float(confidence_level)) or not 0.0 < confidence_level < 1.0:
        raise ValueError("confidence_level must be finite and in (0, 1)")

    runs = []
    for seed in seed_values:
        result = run_joint_experiment(replace(base_config, seed=seed))
        diagnosis = result["diagnosis"]
        joint_scores = diagnosis["joint_posterior_scores"]
        marginal_scores = diagnosis["marginal_posterior_scores"]
        joint_diag = diagnosis["joint_uses_message_availability"]
        marginal_diag = diagnosis["marginalizes_message_availability"]
        deltas = {
            "negative_log_likelihood": joint_scores["negative_log_likelihood"] - marginal_scores["negative_log_likelihood"],
            "multiclass_brier_score": joint_scores["multiclass_brier_score"] - marginal_scores["multiclass_brier_score"],
            "top_label_expected_calibration_error_10_bins": joint_scores["top_label_expected_calibration_error_10_bins"] - marginal_scores["top_label_expected_calibration_error_10_bins"],
            "set_valued_coverage": joint_diag["set_valued_coverage"] - marginal_diag["set_valued_coverage"],
            "identified_fraction": joint_diag["identified_fraction"] - marginal_diag["identified_fraction"],
        }
        runs.append({
            "seed": seed,
            "episodes": base_config.episodes,
            "joint": {
                "posterior_scores": joint_scores,
                "diagnosis": joint_diag,
            },
            "marginal": {
                "posterior_scores": marginal_scores,
                "diagnosis": marginal_diag,
            },
            "joint_minus_marginal": deltas,
        })

    summaries = {}
    for metric in DELTA_METRICS:
        values = [run["joint_minus_marginal"][metric] for run in runs]
        summaries[metric] = {
            "mean": sum(values) / len(values),
            "bootstrap_ci": _bootstrap_interval(
                values, bootstrap_samples, float(confidence_level),
                seed=base_config.seed + len(metric),
            ),
            "per_seed": values,
        }
    return {
        "protocol": "repeated_seed_paired_joint_vs_marginal",
        "base_config": {
            "episodes": base_config.episodes,
            "n_robots": base_config.n_robots,
            "marginal_error_probability": base_config.marginal_error_probability,
            "correlation": base_config.correlation,
            "detector_sensitivity": base_config.detector_sensitivity,
            "detector_false_positive_rate": base_config.detector_false_positive_rate,
            "nominal_dropout_probability": base_config.nominal_dropout_probability,
            "faulty_dropout_probability": base_config.faulty_dropout_probability,
            "credible_mass": base_config.credible_mass,
        },
        "independent_seeds": list(seed_values),
        "replicates": len(runs),
        "bootstrap": {
            "method": "percentile bootstrap over independent seeds",
            "samples": bootstrap_samples,
            "confidence_level": float(confidence_level),
            "warning": "With few seeds, bootstrap intervals are unstable; increase independent replicates before substantive claims.",
        },
        "paired_design": "Within each seed, joint and marginal methods use the same generated episodes; uncertainty is summarized across independent seeds.",
        "summary": summaries,
        "runs": runs,
        "interpretation_limits": [
            "This is still a synthetic experiment with experimenter-specified priors and likelihoods.",
            "Seed-level intervals quantify Monte Carlo replicate variability, not uncertainty over real VLA systems or environments.",
            "Episode-level paired bootstrap is not performed because this runner treats independent seeds as the replicate unit.",
        ],
    }
