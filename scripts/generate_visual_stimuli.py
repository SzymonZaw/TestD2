from __future__ import annotations

import argparse
import json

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
