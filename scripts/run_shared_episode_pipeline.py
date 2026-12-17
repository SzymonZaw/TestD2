#!/usr/bin/env python3
"""Run the shared-episode diagnosis/supervision/reconfiguration benchmark."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from vla_team.shared_episode_pipeline import run_shared_episode_pipeline


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--episodes", type=int, default=100)
    parser.add_argument("--seed", type=int, default=17)
    parser.add_argument("--credible-mass", type=float, default=0.95)
    parser.add_argument("--experiment-id", default="shared-pipeline-v0.1")
    parser.add_argument("--output", type=Path, default=Path("results/shared-episode-pipeline-v0.1.json"))
    args = parser.parse_args()
    if args.episodes < 1:
        parser.error("--episodes must be positive")
    report = run_shared_episode_pipeline(
        episodes=args.episodes, seed=args.seed,
        credible_mass=args.credible_mass, experiment_id=args.experiment_id,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n",
                           encoding="utf-8")
    print(json.dumps({
        "output": str(args.output),
        "scenarios": len(report["completed_scenarios"]),
        "episodes": sum(item["episode_count"] for item in report["completed_scenarios"]),
        "manifest": report["manifest"],
    }, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
