"""CLI for repeated-seed paired joint/marginal Monte Carlo evaluation."""
import argparse
import json

from .joint_experiment import JointExperimentConfig
from .repeated_runs import run_repeated_joint_experiment


def main():
    parser = argparse.ArgumentParser(description="Repeated-seed paired joint vs marginal diagnosis.")
    parser.add_argument("--episodes", type=int, default=10000)
    parser.add_argument("--robots", type=int, default=3)
    parser.add_argument("--marginal-error", type=float, default=0.1)
    parser.add_argument("--correlation", type=float, default=0.6)
    parser.add_argument("--sensitivity", type=float, default=0.85)
    parser.add_argument("--fpr", type=float, default=0.05)
    parser.add_argument("--nominal-dropout", type=float, default=0.05)
    parser.add_argument("--faulty-dropout", type=float, default=0.25)
    parser.add_argument("--credible-mass", type=float, default=0.95)
    parser.add_argument("--seed-start", type=int, default=100)
    parser.add_argument("--seed-count", type=int, default=10)
    parser.add_argument("--bootstrap-samples", type=int, default=2000)
    parser.add_argument("--confidence-level", type=float, default=0.95)
    args = parser.parse_args()
    if args.seed_count < 2:
        parser.error("--seed-count must be at least 2")
    config = JointExperimentConfig(
        episodes=args.episodes, n_robots=args.robots,
        marginal_error_probability=args.marginal_error,
        correlation=args.correlation, detector_sensitivity=args.sensitivity,
        detector_false_positive_rate=args.fpr,
        nominal_dropout_probability=args.nominal_dropout,
        faulty_dropout_probability=args.faulty_dropout,
        credible_mass=args.credible_mass, seed=args.seed_start,
    )
    report = run_repeated_joint_experiment(
        config, range(args.seed_start, args.seed_start + args.seed_count),
        bootstrap_samples=args.bootstrap_samples,
        confidence_level=args.confidence_level,
    )
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
