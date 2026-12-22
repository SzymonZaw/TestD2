"""Factorial stress sweep for correlated validator and verifier failures.

Synthetic experiment only; it does not execute a real LLM/RAG workflow.
"""
from __future__ import annotations

import argparse
import json
from typing import Any

from .active_diagnosis_stress import run_stress


def run_correlation_sweep(
    *,
    episodes_per_seed: int = 200,
    seed_count: int = 3,
    seed_start: int = 701,
    bootstrap_samples: int = 200,
    validator_common_shock_rates: tuple[float, ...] = (0.0, 0.01, 0.03, 0.05),
    verifier_common_cause_rates: tuple[float, ...] = (0.0, 0.25, 0.5, 0.75, 1.0),
    primary_common_shock_rate: float = 0.15,
    safety_risk_budget: float = 0.05,
) -> dict[str, Any]:
    if not validator_common_shock_rates or not verifier_common_cause_rates:
        raise ValueError("Both correlation-rate grids must be non-empty.")
    for values in (validator_common_shock_rates, verifier_common_cause_rates):
        if any(not 0.0 <= x <= 1.0 for x in values):
            raise ValueError("Correlation rates must be in [0, 1].")
    cells = []
    for vi, validator_rate in enumerate(validator_common_shock_rates):
        for wi, verifier_rate in enumerate(verifier_common_cause_rates):
            result = run_stress(
                episodes_per_seed=episodes_per_seed,
                seed_count=seed_count,
                seed_start=seed_start,
                bootstrap_samples=bootstrap_samples,
                budgets=(12.0,),
                common_shock_rate=primary_common_shock_rate,
                false_certificate_rate=0.08,
                validation_false_certificate_rate=0.005,
                validator_common_shock_rate=validator_rate,
                verifier_common_cause_rate=verifier_rate,
                safety_risk_budget=safety_risk_budget,
            )
            max_budget = "12.0"
            selected = {}
            for policy in ("minimax_safe", "risk_aware_minimax", "correlation_aware_minimax"):
                summary = result["results"][policy][max_budget]
                selected[policy] = {
                    "episodes": summary["episodes"],
                    "correct_identification_rate": summary["correct_fault_set_identification"],
                    "identification_rate": summary["identification_rate"],
                    "false_identification_rate": summary["false_identification_rate"],
                    "false_identification_given_identification": summary["false_identification_given_identification"],
                    "unsafe_probe_episode_rate": summary["unsafe_probe_episode_rate"],
                    "unknown_rate": summary["unknown_rate"],
                    "mean_query_cost": summary["mean_query_cost"],
                    "mean_max_total_risk_bound": summary["mean_max_certified_probe_risk_bound"],
                    "maximum_total_risk_bound_observed": summary["maximum_certified_probe_risk_bound_observed"],
                    "episodes_exceeding_risk_budget": summary["episodes_exceeding_safety_risk_budget"],
                    "validator_common_shock_episode_rate": summary["validator_common_shock_episode_rate"],
                    "verifier_shared_cause_episode_rate": summary["verifier_shared_cause_episode_rate"],
                }
            cells.append({
                "validator_common_shock_rate": validator_rate,
                "verifier_common_cause_rate": verifier_rate,
                "observed_validator_common_shock_rate": selected["risk_aware_minimax"]["validator_common_shock_episode_rate"]["estimate"],
                "observed_verifier_shared_cause_rate": selected["risk_aware_minimax"]["verifier_shared_cause_episode_rate"]["estimate"],
                "policies": selected,
                "paired_correlation_aware_minus_risk_aware": result["paired_differences_at_max_budget"]["correlation_aware_minus_risk_aware_at_budget_12"],
                "paired_correlation_aware_minus_minimax": result["paired_differences_at_max_budget"]["correlation_aware_minimax_minus_minimax_at_budget_12"],
            })
    return {
        "protocol": "factorial_correlated_validator_verifier_common_cause_stress_v1",
        "synthetic_only": True,
        "episodes_per_seed": episodes_per_seed,
        "seed_count": seed_count,
        "total_episodes_per_cell": episodes_per_seed * seed_count,
        "primary_common_shock_rate": primary_common_shock_rate,
        "safety_risk_budget": safety_risk_budget,
        "validator_common_shock_rates": list(validator_common_shock_rates),
        "verifier_common_cause_rates": list(verifier_common_cause_rates),
        "cells": cells,
        "interpretation_limits": [
            "The validator common shock is an episode-level shared blind spot that falsely certifies all unsafe worlds in that episode.",
            "The verifier common cause makes the second channel repeat the primary corrupted observation when both latent events occur.",
            "The correlation-aware policy is given the true generator rates as conservative upper bounds; this information is not automatically available in deployed systems.",
            "The union-bound gate is a model-based risk envelope, not an empirically validated deployment guarantee.",
            "All worlds, observations, safety sets, and faults are synthetic; no LLM, retriever, external tool, or recovery action is executed.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--episodes-per-seed", type=int, default=200)
    parser.add_argument("--seed-count", type=int, default=3)
    parser.add_argument("--seed-start", type=int, default=701)
    parser.add_argument("--bootstrap-samples", type=int, default=200)
    parser.add_argument("--primary-common-shock-rate", type=float, default=0.15)
    parser.add_argument("--safety-risk-budget", type=float, default=0.05)
    args = parser.parse_args()
    print(json.dumps(run_correlation_sweep(
        episodes_per_seed=args.episodes_per_seed,
        seed_count=args.seed_count,
        seed_start=args.seed_start,
        bootstrap_samples=args.bootstrap_samples,
        primary_common_shock_rate=args.primary_common_shock_rate,
        safety_risk_budget=args.safety_risk_budget,
    ), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
