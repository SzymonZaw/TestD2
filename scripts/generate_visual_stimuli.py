from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Allow direct execution from the repository root:
# `python scripts/generate_visual_stimuli.py`.
_REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
if str(_REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPOSITORY_ROOT))

from visual_stimuli import generate_visual_stimuli


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate deterministic distributed visual-fragment PNG stimuli."
    )
    parser.add_argument(
        "--output-dir",
        default="lab_results/visual-fragment-stimuli-v0.1",
        help="Directory for PNG stimuli, manifest, private oracle, and contact sheet.",
    )
    args = parser.parse_args()
    print(json.dumps(generate_visual_stimuli(args.output_dir), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
