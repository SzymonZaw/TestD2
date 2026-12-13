"""Analyze verified episode-level robot error annotations from JSONL."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from vla_team.empirical_episode import load_jsonl
from vla_team.error_correlation import analyze_pairwise


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="strict empirical episode JSONL")
    parser.add_argument("--output", required=True, help="JSON report path")
    parser.add_argument("--bootstrap-samples", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args(argv)
    if args.bootstrap_samples < 0:
        parser.error("--bootstrap-samples must be >= 0")
    episodes = load_jsonl(args.input)
    report = analyze_pairwise(episodes, bootstrap_samples=args.bootstrap_samples, seed=args.seed)
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n",
                      encoding="utf-8")
    print(f"Analyzed {len(episodes)} episodes; wrote {len(report['results'])} grouped estimates to {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
