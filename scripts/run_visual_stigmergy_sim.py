from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from visual_stigmergy_sim import DEFAULT_RETENTION, run_simulation, summarize


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run the deterministic, model-free visual stigmergy mechanism sandbox."
    )
    parser.add_argument(
        "--retention",
        type=float,
        default=DEFAULT_RETENTION,
        help="Trace retention per agent turn, between 0 and 1 (default: %(default)s).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Optional path for the full JSON report. Without it, print the summary to stdout.",
    )
    parser.add_argument(
        "--full",
        action="store_true",
        help="Print the full trace-level JSON report instead of the compact summary.",
    )
    args = parser.parse_args()

    report = run_simulation(retention=args.retention)
    payload = report if args.full else summarize(report)
    rendered = json.dumps(payload, indent=2, sort_keys=True)

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
        print(f"Wrote deterministic report: {args.output}")
    else:
        print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
