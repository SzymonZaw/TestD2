from __future__ import annotations

import argparse
import json
from pathlib import Path

from visual_stigmergy_sensitivity import run_sensitivity_sweep, summarize_sweep


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run the full deterministic visual-stigmergy sensitivity sweep."
    )
    parser.add_argument("--full", action="store_true", help="Include every parameter-cell result.")
    parser.add_argument("--output", type=Path, help="Optional JSON output path.")
    args = parser.parse_args()

    report = run_sensitivity_sweep()
    payload = report if args.full else summarize_sweep(report)
    rendered = json.dumps(payload, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
        print(f"Wrote sensitivity report: {args.output}")
    else:
        print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
