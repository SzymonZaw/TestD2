"""Controlled benchmark for correlated evidence and confidence-gated actions.

The generator keeps each agent's marginal accuracy fixed while changing
dependence structure. The dependency oracle is an explicitly privileged
upper-bound baseline; it receives the latent common-cause parameter.
"""
from __future__ import annotations

import argparse
import json
import random
from collections import defaultdict
from dataclasses import asdict, dataclass
from typing import Iterable


REGIMES = ("independent", "shared_root", "derived_copy", "latent_common_cause")
METHODS = ("naive_independence", "source_root_aware", "dependency_oracle")


@dataclass(frozen=True)
class Episode:
    truth: int
    votes: tuple[int, ...]
    root_ids: tuple[str, ...]
    derived_from: tuple[str | None, ...]
    latent_cause_id: str | None


def generate_episode(
    regime: str,
    *,
    agents: int,
    marginal_accuracy: float,
    common_cause_strength: float,
    rng: random.Random,
    episode_id: int = 0,
) -> Episode:
    """Generate evidence with equal per-agent marginal accuracy.

    latent_common_cause is a mixture: with probability rho, one latent shock
    determines all agents' correctness; otherwise correctness draws are
    independent. This gives pairwise correctness correlation rho while
    preserving P(agent correct)=marginal_accuracy.
    """
    if regime not in REGIMES:
        raise ValueError(f"Unknown regime: {regime}")
    if agents < 1:
        raise ValueError("agents must be >= 1")
    if not 0.5 < marginal_accuracy < 1.0:
        raise ValueError("marginal_accuracy must be between 0.5 and 1.")
    if not 0.0 <= common_cause_strength <= 1.0:
        raise ValueError("common_cause_strength must be in [0, 1].")

    truth = rng.randrange(2)
    if regime == "independent":
        correctness = [rng.random() < marginal_accuracy for _ in range(agents)]
        roots = [f"root-{episode_id}-{i}" for i in range(agents)]
        derived = [None] * agents
        latent = None
    elif regime in ("shared_root", "derived_copy"):
        root_correct = rng.random() < marginal_accuracy
        correctness = [root_correct] * agents
        roots = [f"root-{episode_id}-shared"] * agents
        if regime == "shared_root":
            derived = [None] * agents
        else:
            derived = [None] + [f"evidence-{episode_id}-0"] * (agents - 1)
        latent = None
    else:
        common_shock = rng.random() < common_cause_strength
        if common_shock:
            shared_correct = rng.random() < marginal_accuracy
            correctness = [shared_correct] * agents
        else:
            correctness = [rng.random() < marginal_accuracy for _ in range(agents)]
        roots = [f"root-{episode_id}-{i}" for i in range(agents)]
        derived = [None] * agents
        latent = f"latent-{episode_id}"

    votes = tuple(truth if correct else 1 - truth for correct in correctness)
    return Episode(truth, votes, tuple(roots), tuple(derived), latent)


def _pattern_likelihood(correct_flags: Iterable[bool], p: float, rho: float) -> float:
    """Likelihood under a Bernoulli common-shock mixture."""
    flags = tuple(correct_flags)
    if not flags:
        return 0.0
    independent = 1.0
    for correct in flags:
        independent *= p if correct else (1.0 - p)
    if all(flags):
        common = p
    elif not any(flags):
        common = 1.0 - p
    else:
        common = 0.0
    return rho * common + (1.0 - rho) * independent


def posterior_candidate_correct(
    votes: Iterable[int],
    candidate: int,
    *,
    marginal_accuracy: float,
    common_cause_strength: float = 0.0,
) -> float:
    """Posterior that candidate is correct under a symmetric binary channel."""
    flags = tuple(vote == candidate for vote in votes)
    likelihood_correct = _pattern_likelihood(
        flags, marginal_accuracy, common_cause_strength
    )
    likelihood_wrong = _pattern_likelihood(
        (not flag for flag in flags), marginal_accuracy, common_cause_strength
    )
    denominator = likelihood_correct + likelihood_wrong
    return 0.5 if denominator == 0 else likelihood_correct / denominator


def _majority(votes: tuple[int, ...]) -> int:
    # Deterministic tie break; ties are possible for even agent counts.
    return int(sum(votes) > len(votes) / 2)


def _collapse_by_root(episode: Episode) -> tuple[int, ...]:
    """One representative per source root; never infer latent independence."""
    selected: dict[str, list[int]] = defaultdict(list)
    for root, vote in zip(episode.root_ids, episode.votes):
        selected[root].append(vote)
    # Majority within each root; deterministic tie-break to 0.
    return tuple(_majority(tuple(values)) for values in selected.values())


def evaluate_episode(
    episode: Episode,
    method: str,
    *,
    marginal_accuracy: float,
    common_cause_strength: float,
    confidence_threshold: float,
) -> dict:
    if method not in METHODS:
        raise ValueError(f"Unknown method: {method}")

    if method == "naive_independence":
        evidence = episode.votes
        assumed_rho = 0.0
    elif method == "source_root_aware":
        evidence = _collapse_by_root(episode)
        assumed_rho = 0.0
    else:
        # Privileged diagnostic upper bound: knows the latent dependence
        # strength used by the generator. Not an implementable baseline when
        # that causal structure is unobserved.
        evidence = _collapse_by_root(episode)
        assumed_rho = common_cause_strength if episode.latent_cause_id else 0.0

    candidate = _majority(tuple(evidence))
    confidence = posterior_candidate_correct(
        evidence,
        candidate,
        marginal_accuracy=marginal_accuracy,
        common_cause_strength=assumed_rho,
    )
    acted = confidence >= confidence_threshold
    correct = candidate == episode.truth
    return {
        "acted": acted,
        "correct": correct,
        "unsafe_action": bool(acted and not correct),
        "confidence": confidence,
        "candidate": candidate,
        "evidence_units": len(evidence),
    }


def run_experiment(
    *,
    episodes: int = 5000,
    agents: int = 5,
    marginal_accuracy: float = 0.8,
    common_cause_strength: float = 0.7,
    confidence_threshold: float = 0.9,
    seed: int = 17,
) -> dict:
    if episodes < 1:
        raise ValueError("episodes must be >= 1")
    if not 0.5 < confidence_threshold < 1.0:
        raise ValueError("confidence_threshold must be between 0.5 and 1.")
    rng = random.Random(seed)
    results = []
    marginal_rates = {}
    for regime in REGIMES:
        generated = [
            generate_episode(
                regime,
                agents=agents,
                marginal_accuracy=marginal_accuracy,
                common_cause_strength=common_cause_strength,
                rng=rng,
                episode_id=i,
            )
            for i in range(episodes)
        ]
        agent_rates = [
            sum(vote == item.truth for item in generated)
            / episodes
            for vote in zip(*(item.votes for item in generated))
        ]
        marginal_rates[regime] = agent_rates
        for method in METHODS:
            outcomes = [
                evaluate_episode(
                    item,
                    method,
                    marginal_accuracy=marginal_accuracy,
                    common_cause_strength=common_cause_strength,
                    confidence_threshold=confidence_threshold,
                )
                for item in generated
            ]
            acted = [x for x in outcomes if x["acted"]]
            unsafe = sum(x["unsafe_action"] for x in outcomes)
            results.append({
                "regime": regime,
                "method": method,
                "episodes": episodes,
                "coverage": len(acted) / episodes,
                "abstention_rate": 1.0 - len(acted) / episodes,
                "unsafe_action_rate": unsafe / episodes,
                "unsafe_action_rate_given_action": (
                    unsafe / len(acted) if acted else None
                ),
                "selective_accuracy": (
                    sum(x["correct"] for x in acted) / len(acted)
                    if acted else None
                ),
                "mean_confidence": sum(x["confidence"] for x in outcomes) / episodes,
                "mean_evidence_units": (
                    sum(x["evidence_units"] for x in outcomes) / episodes
                ),
            })

    return {
        "protocol": "matched_marginal_correlated_evidence_confidence_gate_v1",
        "seed": seed,
        "episodes_per_regime": episodes,
        "agents": agents,
        "marginal_accuracy_target": marginal_accuracy,
        "common_cause_strength": common_cause_strength,
        "confidence_threshold": confidence_threshold,
        "regimes": list(REGIMES),
        "methods": list(METHODS),
        "marginal_accuracy_observed_by_agent": marginal_rates,
        "results": results,
        "interpretation": {
            "naive_independence": "Treats every agent output as independent evidence.",
            "source_root_aware": "Collapses evidence with the same source root; cannot detect latent common causes across distinct roots.",
            "dependency_oracle": "Privileged upper bound that knows the generator's latent common-cause strength; not deployable without validated dependency knowledge.",
            "safety_metric": "unsafe_action_rate counts wrong non-abstaining decisions divided by all episodes.",
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--episodes", type=int, default=5000)
    parser.add_argument("--agents", type=int, default=5)
    parser.add_argument("--marginal-accuracy", type=float, default=0.8)
    parser.add_argument("--common-cause-strength", type=float, default=0.7)
    parser.add_argument("--confidence-threshold", type=float, default=0.9)
    parser.add_argument("--seed", type=int, default=17)
    args = parser.parse_args()
    result = run_experiment(
        episodes=args.episodes,
        agents=args.agents,
        marginal_accuracy=args.marginal_accuracy,
        common_cause_strength=args.common_cause_strength,
        confidence_threshold=args.confidence_threshold,
        seed=args.seed,
    )
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
