#!/usr/bin/env python3
"""Run the controlled temporal multi-channel diagnosability experiment."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from vla_team.multichannel_temporal_experiment import run_multichannel_temporal_experiment


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path,
        default=Path("results/multichannel-temporal-diagnosability.json"),
    )
    args = parser.parse_args()
    report = run_multichannel_temporal_experiment()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "output": str(args.output),
        "scenario_count": report["design"]["scenario_count"],
        "result_rows": len(report["results"]),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
