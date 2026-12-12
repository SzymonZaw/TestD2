from __future__ import annotations

import random
from collections.abc import Sequence


def sample_correlated_errors(
    n_robots: int,
    marginal_error_probability: float,
    correlation: float,
    rng: random.Random,
) -> tuple[bool, ...]:
    """Sample exchangeable Bernoulli errors with controlled marginal and dependence.

    A shared Bernoulli(p) draw is used with probability rho; otherwise each
    robot receives an independent Bernoulli(p) draw. For 0 < p < 1 this
    construction has pairwise Pearson correlation rho. At p in {0, 1} the
    outcomes are constant, so Pearson correlation is mathematically undefined.
    The rho argument is the mixture probability, not an identified cause.
    """
    if isinstance(n_robots, bool) or not isinstance(n_robots, int) or n_robots < 2:
        raise ValueError("n_robots must be an integer of at least 2")
    if isinstance(marginal_error_probability, bool) or not isinstance(marginal_error_probability, (int, float)):
        raise ValueError("marginal_error_probability must be numeric")
    if not 0.0 <= marginal_error_probability <= 1.0:
        raise ValueError("marginal_error_probability must be in [0, 1]")
    if isinstance(correlation, bool) or not isinstance(correlation, (int, float)):
        raise ValueError("correlation must be numeric")
    if not 0.0 <= correlation <= 1.0:
        raise ValueError("correlation must be in [0, 1]")
    if not isinstance(rng, random.Random):
        raise ValueError("rng must be an instance of random.Random")

    if rng.random() < correlation:
        shared = rng.random() < marginal_error_probability
        return (shared,) * n_robots
    return tuple(rng.random() < marginal_error_probability for _ in range(n_robots))


def sample_detector_alarms(
    errors: Sequence[bool],
    sensitivity: float,
    false_positive_rate: float,
    rng: random.Random,
) -> tuple[bool, ...]:
    if len(errors) < 2 or any(not isinstance(error, bool) for error in errors):
        raise ValueError("errors must contain at least two bool values")
    if isinstance(sensitivity, bool) or not isinstance(sensitivity, (int, float)) or not 0.0 <= sensitivity <= 1.0:
        raise ValueError("sensitivity must be numeric and in [0, 1]")
    if isinstance(false_positive_rate, bool) or not isinstance(false_positive_rate, (int, float)) or not 0.0 <= false_positive_rate <= 1.0:
        raise ValueError("false_positive_rate must be numeric and in [0, 1]")
    if not isinstance(rng, random.Random):
        raise ValueError("rng must be an instance of random.Random")
    return tuple(rng.random() < (sensitivity if error else false_positive_rate) for error in errors)
