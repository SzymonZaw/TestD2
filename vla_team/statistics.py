"""Descriptive statistics for sampled multi-robot binary failure patterns."""
from __future__ import annotations

import math
from collections.abc import Sequence


def _validate_patterns(patterns: Sequence[Sequence[bool]]) -> tuple[int, int]:
    if len(patterns) < 2:
        raise ValueError("at least two episodes are required")
    n_robots = len(patterns[0])
    if n_robots < 2:
        raise ValueError("at least two robots are required")
    for row in patterns:
        if len(row) != n_robots:
            raise ValueError("all patterns must have the same number of robots")
        if any(not isinstance(value, bool) for value in row):
            raise ValueError("failure patterns must contain bool values")
    return len(patterns), n_robots


def _pearson_binary(x: list[bool], y: list[bool]) -> float | None:
    n = len(x)
    px = sum(x) / n
    py = sum(y) / n
    vx = px * (1.0 - px)
    vy = py * (1.0 - py)
    if vx == 0.0 or vy == 0.0:
        return None
    covariance = sum((int(a) - px) * (int(b) - py) for a, b in zip(x, y)) / n
    return covariance / math.sqrt(vx * vy)


def estimate_error_dependence(patterns: Sequence[Sequence[bool]]) -> dict:
    """Estimate marginal rates, pairwise Pearson/phi correlations and joint rate.

    A pairwise correlation is None when either robot has a constant outcome.
    This is descriptive sample statistics, not a causal estimate.
    """
    episodes, n_robots = _validate_patterns(patterns)
    columns = [[row[i] for row in patterns] for i in range(n_robots)]
    marginals = [sum(column) / episodes for column in columns]
    matrix: list[list[float | None]] = []
    pairs = []
    for i in range(n_robots):
        row_values = []
        for j in range(n_robots):
            value = 1.0 if i == j and marginals[i] not in (0.0, 1.0) else (
                None if i == j else _pearson_binary(columns[i], columns[j])
            )
            row_values.append(value)
            if j > i:
                pairs.append({"robot_i": i, "robot_j": j, "correlation": value})
        matrix.append(row_values)
    return {
        "episodes": episodes,
        "robots": n_robots,
        "marginal_error_rates": marginals,
        "pairwise_correlation_matrix": matrix,
        "pairwise_correlations": pairs,
        "all_robot_error_rate": sum(all(row) for row in patterns) / episodes,
        "interpretation": "Descriptive empirical dependence; correlation does not identify a common cause.",
    }
