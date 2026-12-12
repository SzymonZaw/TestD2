import argparse
import json
from .joint_experiment import JointExperimentConfig, run_joint_experiment


def main():
    parser = argparse.ArgumentParser(
        description="Synthetic Monte Carlo comparison of joint fault/communication diagnosis."
    )
    parser.add_argument("--episodes", type=int, default=5000)
    parser.add_argument("--robots", type=int, default=3)
    parser.add_argument("--marginal-error", type=float, default=0.2)
    parser.add_argument("--correlation", type=float, default=0.4)
    parser.add_argument("--sensitivity", type=float, default=0.85)
    parser.add_argument("--fpr", type=float, default=0.05)
    parser.add_argument("--nominal-dropout", type=float, default=0.05)
    parser.add_argument("--faulty-dropout", type=float, default=0.45)
    parser.add_argument("--credible-mass", type=float, default=0.95)
    parser.add_argument("--seed", type=int, default=17)
    args = parser.parse_args()
    config = JointExperimentConfig(
        episodes=args.episodes,
        n_robots=args.robots,
        marginal_error_probability=args.marginal_error,
        correlation=args.correlation,
        detector_sensitivity=args.sensitivity,
        detector_false_positive_rate=args.fpr,
        nominal_dropout_probability=args.nominal_dropout,
        faulty_dropout_probability=args.faulty_dropout,
        credible_mass=args.credible_mass,
        seed=args.seed,
    )
    print(json.dumps(run_joint_experiment(config), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
