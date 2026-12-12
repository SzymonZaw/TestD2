import argparse
import json
from .experiment import ExperimentConfig, run_experiment

def main():
    parser = argparse.ArgumentParser(description="Synthetic correlated-perception-failure baseline; no model/API calls.")
    parser.add_argument("--episodes", type=int, default=10000)
    parser.add_argument("--robots", type=int, default=3)
    parser.add_argument("--marginal-error", type=float, default=0.2)
    parser.add_argument("--correlation", type=float, default=0.0)
    parser.add_argument("--sensitivity", type=float, default=0.85)
    parser.add_argument("--fpr", type=float, default=0.05)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    config = ExperimentConfig(args.episodes, args.robots, args.marginal_error, args.correlation, args.sensitivity, args.fpr, args.seed)
    print(json.dumps(run_experiment(config), indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
