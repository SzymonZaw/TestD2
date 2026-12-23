"""M17.10: multi-seed paired sensitivity with bootstrap confidence intervals."""
from __future__ import annotations

from itertools import product
import random
from statistics import mean

from multiagent_ai.m17_9_sensitivity import (
    CHANNELS, PRIORS, QUERY_BATCH, WORLDS,
    posterior, prior_weights, sample_interventions, sample_observation,
    score_posterior,
)

METRICS = (
    "brier", "log_loss", "ece_10", "false_edge_rate",
    "false_full_identification", "correct_full_identification",
)


def _quantile(sorted_values, probability):
    if not sorted_values:
        raise ValueError("quantile requires values")
    position = (len(sorted_values) - 1) * probability
    lower = int(position)
    upper = min(lower + 1, len(sorted_values) - 1)
    fraction = position - lower
    return sorted_values[lower] * (1 - fraction) + sorted_values[upper] * fraction


def bootstrap_mean_ci(values, *, resamples=1000, seed=0, confidence=0.95):
    """Percentile bootstrap CI for a mean; deterministic for a fixed seed."""
    if not values:
        raise ValueError("values must not be empty")
    if resamples < 1 or not 0 < confidence < 1:
        raise ValueError("invalid bootstrap settings")
    rng = random.Random(seed)
    n = len(values)
    estimates = [
        sum(values[rng.randrange(n)] for _ in range(n)) / n
        for _ in range(resamples)
    ]
    estimates.sort()
    alpha = (1 - confidence) / 2
    return {
        "mean": mean(values),
        "lower": _quantile(estimates, alpha),
        "upper": _quantile(estimates, 1 - alpha),
        "confidence": confidence,
        "resamples": resamples,
    }


def run_multiseed(replicates_per_seed=100, seeds=10, bootstrap_resamples=1000,
                  seed_start=20261223):
    if replicates_per_seed < 1 or seeds < 2:
        raise ValueError("need replicates_per_seed >= 1 and at least 2 seeds")
    if bootstrap_resamples < 100:
        raise ValueError("use at least 100 bootstrap resamples")

    paired = {
        (prior.name, channel.name): {metric: [] for metric in METRICS}
        for prior, channel in product(PRIORS, CHANNELS)
    }
    seed_summaries = []

    for seed_offset in range(seeds):
        seed = seed_start + seed_offset
        rng = random.Random(seed)
        seed_cell_deltas = []
        for prior, channel in product(PRIORS, CHANNELS):
            weights = prior_weights(prior)
            cell = paired[(prior.name, channel.name)]
            for _ in range(replicates_per_seed):
                true_index = rng.choices(range(len(WORLDS)), weights=weights, k=1)[0]
                world = WORLDS[true_index]
                observation = sample_observation(world, channel, rng)
                all_outcomes = sample_interventions(world, channel, rng)
                outcomes = tuple(all_outcomes[q] for q in QUERY_BATCH)

                joint_p = posterior(observation, QUERY_BATCH, outcomes, channel, prior, True)
                independent_p = posterior(observation, QUERY_BATCH, outcomes, channel, prior, False)
                joint = score_posterior(joint_p, true_index)
                independent = score_posterior(independent_p, true_index)
                for metric in METRICS:
                    cell[metric].append(joint[metric] - independent[metric])
                    seed_cell_deltas.append(joint[metric] - independent[metric])
        seed_summaries.append({
            "seed": seed,
            "mean_brier_delta": mean(
                paired[(p.name, c.name)]["brier"][-replicates_per_seed:]
                for p, c in product(PRIORS, CHANNELS)
            ),
        })

    cells = []
    for cell_index, (prior, channel) in enumerate(product(PRIORS, CHANNELS)):
        metric_results = {}
        for metric_index, metric in enumerate(METRICS):
            metric_results[metric] = bootstrap_mean_ci(
                paired[(prior.name, channel.name)][metric],
                resamples=bootstrap_resamples,
                seed=seed_start + cell_index * 101 + metric_index,
            )
        cells.append({
            "prior": prior.name,
            "channel": channel.name,
            "sample_count": replicates_per_seed * seeds,
            "metrics_joint_minus_independent": metric_results,
        })

    brier_deltas = [cell["metrics_joint_minus_independent"]["brier"]["mean"]
                    for cell in cells]
    logloss_deltas = [cell["metrics_joint_minus_independent"]["log_loss"]["mean"]
                      for cell in cells]
    brier_ci_below_zero = sum(
        cell["metrics_joint_minus_independent"]["brier"]["upper"] < 0
        for cell in cells
    )
    logloss_ci_below_zero = sum(
        cell["metrics_joint_minus_independent"]["log_loss"]["upper"] < 0
        for cell in cells
    )
    return {
        "world_count": len(WORLDS),
        "seed_count": seeds,
        "replicates_per_seed_per_cell": replicates_per_seed,
        "samples_per_cell": seeds * replicates_per_seed,
        "total_samples": seeds * replicates_per_seed * len(cells),
        "bootstrap_resamples": bootstrap_resamples,
        "query_batch": QUERY_BATCH,
        "cells": cells,
        "brier_joint_better_cells_by_mean": sum(x < 0 for x in brier_deltas),
        "logloss_joint_better_cells_by_mean": sum(x < 0 for x in logloss_deltas),
        "brier_joint_better_cells_ci95": brier_ci_below_zero,
        "logloss_joint_better_cells_ci95": logloss_ci_below_zero,
        "seed_summaries": seed_summaries,
    }


if __name__ == "__main__":
    result = run_multiseed()
    print(
        f"worlds={result['world_count']} seeds={result['seed_count']} "
        f"replicates_per_seed_per_cell={result['replicates_per_seed_per_cell']} "
        f"samples_per_cell={result['samples_per_cell']} "
        f"total_samples={result['total_samples']} "
        f"bootstrap={result['bootstrap_resamples']}"
    )
    print(
        "joint_brier_better_cells_by_mean="
        f"{result['brier_joint_better_cells_by_mean']}/9 "
        "ci95="
        f"{result['brier_joint_better_cells_ci95']}/9"
    )
    print(
        "joint_logloss_better_cells_by_mean="
        f"{result['logloss_joint_better_cells_by_mean']}/9 "
        "ci95="
        f"{result['logloss_joint_better_cells_ci95']}/9"
    )
    for cell in result["cells"]:
        brier = cell["metrics_joint_minus_independent"]["brier"]
        logloss = cell["metrics_joint_minus_independent"]["log_loss"]
        false_edges = cell["metrics_joint_minus_independent"]["false_edge_rate"]
        print(
            f"{cell['prior']}/{cell['channel']} "
            f"brier_delta={brier['mean']:.5f} "
            f"CI95=[{brier['lower']:.5f},{brier['upper']:.5f}] "
            f"logloss_delta={logloss['mean']:.5f} "
            f"CI95=[{logloss['lower']:.5f},{logloss['upper']:.5f}] "
            f"false_edge_delta={false_edges['mean']:.5f}"
        )
