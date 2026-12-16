"""Shared one-step scenario generator and paired diagnosis evaluator.

The benchmark deliberately reuses one generated observation per episode for
joint and marginal Bayesian diagnosis. Ground-truth hypothesis IDs are kept in
the episode record and are never passed to either diagnosis function.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import json
import math
import random
from pathlib import Path
from typing import Any

from .diagnosability import DiagnosisResult, DiagnosisStatus, evaluate_set_valued_diagnoses
from .joint_diagnosis import diagnose_joint
from .probabilistic_diagnosis import diagnose_probabilistic
from .joint_experiment import (
    JointExperimentConfig,
    _build_models,
    _hypothesis_id,
    _posterior_metrics,
)


@dataclass(frozen=True)
class Scenario:
    scenario_id: str
    description: str
    error_pattern: tuple[bool, ...] | None
    detector_sensitivity: float = 0.9
    detector_false_positive_rate: float = 0.03
    nominal_dropout_probability: float = 0.03
    faulty_dropout_probability: float = 0.5
    correlation: float = 0.0
    partial_robot: int | None = None
    implemented: bool = True
    limitation: str | None = None


def scenario_catalog(n_robots: int = 3) -> tuple[Scenario, ...]:
    """Return the versioned S0-S9 scenario catalogue.

    S7 and S9 are explicitly reserved: the current one-step likelihood model
    cannot honestly score semantic out-of-model causes or temporal ordering.
    """
    if n_robots != 3:
        raise ValueError("v1 shared scenario catalogue is defined for exactly three robots")
    return (
        Scenario("S0", "Nominal: no latent robot fault", (False, False, False)),
        Scenario("S1", "Single local fault on robot 1", (True, False, False)),
        Scenario("S2", "Single local fault on robot 2", (False, True, False)),
        Scenario("S3", "Common-cause fault affecting all robots", (True, True, True), correlation=0.7),
        Scenario("S4", "Multiple local faults on robots 1 and 2", (True, True, False)),
        Scenario("S5", "Informative communication dropout correlated with faults",
                 (True, False, False), faulty_dropout_probability=0.75,
                 nominal_dropout_probability=0.02),
        Scenario("S6", "Non-informative dropout control",
                 (True, False, False), faulty_dropout_probability=0.2,
                 nominal_dropout_probability=0.2),
        Scenario("S7", "Out-of-model semantic or compound cause", None, implemented=False,
                 limitation="Requires an explicit open-set/unknown-cause observation model."),
        Scenario("S8", "Partial channel: robot 3 messages unavailable",
                 (True, False, False), partial_robot=2),
        Scenario("S9", "Temporal separation of correlated and sequential faults", None,
                 implemented=False,
                 limitation="Requires a shared multi-step likelihood model; v1 model is one-step."),
    )


def _sample_weighted(distribution: dict, rng: random.Random):
    draw = rng.random()
    cumulative = 0.0
    last = None
    for signature, probability in distribution.items():
        last = signature
        cumulative += probability
        if draw <= cumulative:
            return signature
    if last is None:
        raise ValueError("cannot sample an empty likelihood distribution")
    return last


def generate_shared_episodes(
    scenario: Scenario,
    *,
    episodes: int = 1000,
    seed: int = 17,
    credible_mass: float = 0.95,
) -> tuple[dict[str, Any], ...]:
    """Generate common observations from one fixed latent scenario.

    The Bayesian models retain the same full error-vector hypothesis space
    and prior construction. A scenario fixes the generating truth, making
    these controlled conditional stress tests rather than prior-predictive runs.
    """
    if not scenario.implemented or scenario.error_pattern is None:
        raise ValueError(f"{scenario.scenario_id} is not implemented: {scenario.limitation}")
    if isinstance(episodes, bool) or not isinstance(episodes, int) or episodes < 1:
        raise ValueError("episodes must be a positive integer")
    config = JointExperimentConfig(
        episodes=episodes,
        n_robots=3,
        marginal_error_probability=0.2,
        correlation=scenario.correlation,
        detector_sensitivity=scenario.detector_sensitivity,
        detector_false_positive_rate=scenario.detector_false_positive_rate,
        nominal_dropout_probability=scenario.nominal_dropout_probability,
        faulty_dropout_probability=scenario.faulty_dropout_probability,
        credible_mass=credible_mass,
        seed=seed,
    )
    joint_model, _, _ = _build_models(config)
    truth_id = _hypothesis_id(scenario.error_pattern)
    distribution = joint_model.likelihoods[truth_id]
    rng = random.Random(seed)
    records = []
    for episode_index in range(episodes):
        observations, availability = _sample_weighted(distribution, rng)
        if scenario.partial_robot is not None:
            availability = tuple(
                tuple(False if column == scenario.partial_robot else delivered
                      for column, delivered in enumerate(row))
                for row in availability
            )
        observed = tuple(
            tuple(value if delivered else None for value, delivered in zip(obs_row, mask_row))
            for obs_row, mask_row in zip(observations, availability)
        )
        records.append({
            "scenario_id": scenario.scenario_id,
            "episode_id": f"{scenario.scenario_id}-{seed}-{episode_index:06d}",
            "seed": seed,
            "truth_hypothesis_id": truth_id,  # offline evaluation label only
            "latent_observations": observations,
            "message_available": availability,
            "observed_trace": observed,
            "model_parameters": {
                "correlation": scenario.correlation,
                "detector_sensitivity": scenario.detector_sensitivity,
                "detector_false_positive_rate": scenario.detector_false_positive_rate,
                "nominal_dropout_probability": scenario.nominal_dropout_probability,
                "faulty_dropout_probability": scenario.faulty_dropout_probability,
            },
        })
    return tuple(records)


def _as_common_result(result, observed_trace) -> DiagnosisResult:
    identified = (
        result.candidate_hypothesis_ids[0]
        if result.status is DiagnosisStatus.IDENTIFIED else None
    )
    return DiagnosisResult(
        result.status, result.candidate_hypothesis_ids, identified, observed_trace
    )


def evaluate_shared_episodes(
    records: tuple[dict[str, Any], ...],
    *,
    credible_mass: float = 0.95,
) -> dict[str, Any]:
    """Evaluate joint and marginal models on exactly the same episode records."""
    if not records:
        raise ValueError("at least one shared episode is required")
    scenario_ids = {record["scenario_id"] for record in records}
    if len(scenario_ids) != 1:
        raise ValueError("evaluate one scenario at a time")
    parameters = records[0].get("model_parameters")
    if not isinstance(parameters, dict) or any(
        record.get("model_parameters") != parameters for record in records
    ):
        raise ValueError("all records must carry identical model_parameters")
    config = JointExperimentConfig(
        episodes=len(records),
        credible_mass=credible_mass,
        **parameters,
    )
    joint_model, marginal_model, _ = _build_models(config)
    hypothesis_ids = tuple(sorted(joint_model.likelihoods))
    truths = [record["truth_hypothesis_id"] for record in records]
    joint_results, marginal_results = [], []
    joint_posteriors, marginal_posteriors = [], []
    for record in records:
        observed = tuple(tuple(row) for row in record["observed_trace"])
        joint = diagnose_joint(observed, joint_model, credible_mass)
        marginal = diagnose_probabilistic(observed, marginal_model, credible_mass)
        joint_results.append(_as_common_result(joint, observed))
        marginal_results.append(_as_common_result(marginal, observed))
        joint_posteriors.append(joint.posterior)
        marginal_posteriors.append(marginal.posterior)
    return {
        "scenario_id": next(iter(scenario_ids)),
        "episodes": len(records),
        "paired_episode_ids": [record["episode_id"] for record in records],
        "joint": {
            "set_valued": evaluate_set_valued_diagnoses(truths, joint_results),
            "posterior": _posterior_metrics(truths, joint_posteriors, hypothesis_ids),
            "status_counts": _status_counts(joint_results),
        },
        "marginal": {
            "set_valued": evaluate_set_valued_diagnoses(truths, marginal_results),
            "posterior": _posterior_metrics(truths, marginal_posteriors, hypothesis_ids),
            "status_counts": _status_counts(marginal_results),
        },
        "paired_comparison": {
            "joint_minus_marginal_nll": (
                _posterior_metrics(truths, joint_posteriors, hypothesis_ids)["negative_log_likelihood"]
                - _posterior_metrics(truths, marginal_posteriors, hypothesis_ids)["negative_log_likelihood"]
            ),
            "interpretation": "Negative values favour joint diagnosis on this scenario; positive values favour marginal diagnosis.",
        },
        "ground_truth_access": "offline_evaluator_only",
        "model_scope": "synthetic_three_robot_one_step_error_vector",
    }


def _status_counts(results: list[DiagnosisResult]) -> dict[str, int]:
    return {
        status.value: sum(result.status is status for result in results)
        for status in DiagnosisStatus
    }


def run_shared_benchmark(
    *,
    episodes: int = 1000,
    seed: int = 17,
    credible_mass: float = 0.95,
) -> dict[str, Any]:
    catalogue = scenario_catalog()
    completed, skipped = [], []
    for scenario in catalogue:
        if not scenario.implemented:
            skipped.append({
                "scenario_id": scenario.scenario_id,
                "description": scenario.description,
                "status": "NOT_IMPLEMENTED",
                "limitation": scenario.limitation,
            })
            continue
        records = generate_shared_episodes(
            scenario, episodes=episodes, seed=seed, credible_mass=credible_mass
        )
        completed.append({
            "scenario": asdict(scenario),
            "evaluation": evaluate_shared_episodes(records, credible_mass=credible_mass),
        })
    return {
        "schema_version": "vla-team-shared-diagnosis-benchmark-0.1",
        "benchmark": "paired_joint_vs_marginal_shared_scenarios",
        "configuration": {
            "episodes_per_scenario": episodes,
            "seed": seed,
            "credible_mass": credible_mass,
            "robot_ids": ["robot_1", "robot_2", "robot_3"],
        },
        "completed_scenarios": completed,
        "skipped_scenarios": skipped,
        "limitations": [
            "Synthetic observations and caller-defined scenario parameters; no physical dataset.",
            "Only joint and marginal probabilistic diagnosis are quantitatively compared in v0.1.",
            "S7 open-set causes and S9 multi-step temporal separation are not implemented.",
            "Scenario-conditioned truths are stress tests; reported scores are not prior-predictive population estimates.",
            "The detector and dropout likelihoods are specified by the experimenter, not empirically calibrated.",
        ],
    }


def write_benchmark_report(report: dict[str, Any], output_path: str | Path) -> None:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
