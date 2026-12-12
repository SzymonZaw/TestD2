"""CLI for joint diagnosis sensitivity analysis."""
import argparse
import json
from .joint_experiment import JointExperimentConfig
from .sensitivity import run_joint_sensitivity


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--episodes", type=int, default=1000)
    parser.add_argument("--robots", type=int, default=3)
    parser.add_argument("--marginal-error", type=float, default=0.2)
    parser.add_argument("--detector-sensitivity", type=float, default=0.85)
    parser.add_argument("--detector-fpr", type=float, default=0.05)
    parser.add_argument("--nominal-dropout", type=float, default=0.05)
    parser.add_argument("--correlations", type=float, nargs="+", default=[0.0, 0.3, 0.6, 0.9])
    parser.add_argument("--dropout-gaps", type=float, nargs="+", default=[0.0, 0.2, 0.5])
    parser.add_argument("--seed", type=int, default=17)
    args = parser.parse_args(argv)
    config = JointExperimentConfig(
        episodes=args.episodes, n_robots=args.robots,
        marginal_error_probability=args.marginal_error,
        detector_sensitivity=args.detector_sensitivity,
        detector_false_positive_rate=args.detector_fpr,
        nominal_dropout_probability=args.nominal_dropout,
        faulty_dropout_probability=args.nominal_dropout, seed=args.seed,
    )
    print(json.dumps(run_joint_sensitivity(config, args.correlations, args.dropout_gaps),
                     indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
