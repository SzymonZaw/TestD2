from __future__ import annotations
import random
from collections.abc import Sequence

def sample_correlated_errors(n_robots: int, marginal_error_probability: float, correlation: float, rng: random.Random) -> tuple[bool, ...]:
    # Mixture model: shared Bernoulli(p) draw with probability rho, otherwise iid draws.
    # This preserves P(error_i)=p and pairwise Corr(error_i,error_j)=rho.
    if n_robots < 2:
        raise ValueError("n_robots must be at least 2")
    if not 0.0 <= marginal_error_probability <= 1.0:
        raise ValueError("marginal_error_probability must be in [0, 1]")
    if not 0.0 <= correlation <= 1.0:
        raise ValueError("correlation must be in [0, 1]")
    if rng.random() < correlation:
        shared = rng.random() < marginal_error_probability
        return (shared,) * n_robots
    return tuple(rng.random() < marginal_error_probability for _ in range(n_robots))

def sample_detector_alarms(errors: Sequence[bool], sensitivity: float, false_positive_rate: float, rng: random.Random) -> tuple[bool, ...]:
    if not 0.0 <= sensitivity <= 1.0:
        raise ValueError("sensitivity must be in [0, 1]")
    if not 0.0 <= false_positive_rate <= 1.0:
        raise ValueError("false_positive_rate must be in [0, 1]")
    return tuple(rng.random() < (sensitivity if error else false_positive_rate) for error in errors)
