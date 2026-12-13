"""Factorial sensitivity analysis for paired supervisor ablations."""
from __future__ import annotations
from typing import Any
from .paired_supervisor_experiment import run_paired_supervisor_experiment


def run_paired_supervisor_sensitivity(
    *,
    seeds: tuple[int, ...] = tuple(range(100, 150)),
    common_miss_probabilities: tuple[float, ...] = (0.0, 0.1, 0.3, 0.5),
    independent_dropout_probabilities: tuple[float, ...] = (0.0, 0.05, 0.2, 0.4),
    steps: int = 100,
    robots: int = 3,
    hazard_period: int = 5,
    goal_progress: int = 20,
    bootstrap_samples: int = 2000,
) -> dict[str, Any]:
    """Evaluate the full factorial grid using matched seeds within each cell."""
    if not common_miss_probabilities or not independent_dropout_probabilities:
        raise ValueError("sensitivity probability grids must be non-empty")
    for name, values in (
        ("common_miss_probabilities", common_miss_probabilities),
        ("independent_dropout_probabilities", independent_dropout_probabilities),
    ):
        if len(set(values)) != len(values):
            raise ValueError(f"{name} must not contain duplicates")
        if any(isinstance(v, bool) or not isinstance(v, (int, float))
               or not 0.0 <= float(v) <= 1.0 for v in values):
            raise ValueError(f"{name} values must be probabilities in [0, 1]")

    scenarios: list[dict[str, Any]] = []
    contrast_keys = (
        "open_loop_minus_or_stop",
        "or_stop_minus_full_supervisor",
        "full_supervisor_minus_no_rollback",
        "full_supervisor_minus_no_reassignment",
    )
    for common_miss in common_miss_probabilities:
        for independent_dropout in independent_dropout_probabilities:
            report = run_paired_supervisor_experiment(
                seeds=seeds, steps=steps, robots=robots,
                hazard_period=hazard_period, goal_progress=goal_progress,
                bootstrap_samples=bootstrap_samples,
                noise_parameters={
                    "primary_common_miss_probability": float(common_miss),
                    "independent_common_dropout_probability": float(independent_dropout),
                },
            )
            scenarios.append({
                "primary_common_miss_probability": float(common_miss),
                "independent_common_dropout_probability": float(independent_dropout),
                "seed_count": len(seeds),
                "summary": report["summary"],
                "selected_paired_contrasts": {
                    key: report["all_pairwise_paired_differences"][key]
                    for key in contrast_keys
                },
            })

    return {
        "schema_version": "vla-team-paired-supervisor-sensitivity-0.1",
        "design": {
            "factorial_design": "full_grid",
            "independent_unit": "seed",
            "seeds": list(seeds),
            "seed_count": len(seeds),
            "steps_per_seed": steps,
            "robots": robots,
            "hazard_period": hazard_period,
            "goal_progress_per_robot": goal_progress,
            "bootstrap_samples": bootstrap_samples,
            "bootstrap_unit": "whole_seed",
            "primary_common_miss_probabilities": list(common_miss_probabilities),
            "independent_common_dropout_probabilities": list(independent_dropout_probabilities),
            "scenario_count": len(scenarios),
        },
        "scenarios": scenarios,
        "limitations": [
            "synthetic illustrative sensor probabilities, not empirically calibrated",
            "each scenario is paired across policies, but comparisons across parameter cells are sensitivity probes, not estimates of real-world prevalence",
            "only two common-mode parameters are varied; local errors, specificity and cross-channel shared latent causes are held at defaults or unmodelled",
            "bootstrap intervals quantify variation across seeds within this simulator only",
            "pairwise intervals are exploratory and have no multiplicity correction",
            "abstract progress task; no VLA inference, physical dynamics, robot connection or formal safety guarantee",
        ],
    }
