"""CLI for resumable joint diagnosis sensitivity analysis."""
import argparse
import json
import os
from pathlib import Path
import sys
import tempfile

from .joint_experiment import JointExperimentConfig
from .sensitivity import run_joint_sensitivity


PROTOCOL = "joint_fault_communication_sensitivity_grid"


def _base_config_payload(config):
    return {
        "episodes": config.episodes,
        "n_robots": config.n_robots,
        "marginal_error_probability": config.marginal_error_probability,
        "detector_sensitivity": config.detector_sensitivity,
        "detector_false_positive_rate": config.detector_false_positive_rate,
        "nominal_dropout_probability": config.nominal_dropout_probability,
        "credible_mass": config.credible_mass,
        "seed": config.seed,
    }


def _atomic_write_json(path, payload):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent,
            prefix=path.name + ".", suffix=".tmp", delete=False
        ) as handle:
            temporary_path = Path(handle.name)
            json.dump(payload, handle, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary_path, path)
    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()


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
    parser.add_argument(
        "--output", type=Path,
        help="write an atomic checkpoint after each grid cell and final JSON to this path",
    )
    parser.add_argument(
        "--resume", action="store_true",
        help="resume completed cells from the existing --output checkpoint",
    )
    args = parser.parse_args(argv)

    if args.resume and args.output is None:
        parser.error("--resume requires --output")
    if args.resume and not args.output.is_file():
        parser.error("--resume requires an existing checkpoint file")

    config = JointExperimentConfig(
        episodes=args.episodes, n_robots=args.robots,
        marginal_error_probability=args.marginal_error,
        detector_sensitivity=args.detector_sensitivity,
        detector_false_positive_rate=args.detector_fpr,
        nominal_dropout_probability=args.nominal_dropout,
        faulty_dropout_probability=args.nominal_dropout, seed=args.seed,
    )
    config.validate()
    axes = {
        "correlations": list(args.correlations),
        "dropout_gaps": list(args.dropout_gaps),
    }
    base_payload = _base_config_payload(config)
    completed_cells = []

    if args.resume:
        with args.output.open("r", encoding="utf-8") as handle:
            checkpoint = json.load(handle)
        if checkpoint.get("protocol") != PROTOCOL:
            parser.error("checkpoint protocol does not match this sensitivity CLI")
        if checkpoint.get("base_config") != base_payload or checkpoint.get("axes") != axes:
            parser.error("checkpoint configuration/grid differs; use the original arguments to resume")
        completed_cells = checkpoint.get("cells", [])
        if not isinstance(completed_cells, list):
            parser.error("checkpoint cells must be a JSON list")

    def report_progress(cell, completed, total_cells):
        if cell is None:
            print(
                f"Starting sensitivity grid: {completed}/{total_cells} cells already complete.",
                file=sys.stderr, flush=True,
            )
            return
        if args.output is not None:
            checkpoint_payload = {
                "protocol": PROTOCOL,
                "base_config": base_payload,
                "axes": axes,
                "cells": cells_for_checkpoint,
                "status": "in_progress",
            }
            _atomic_write_json(args.output, checkpoint_payload)
        print(
            f"[{completed}/{total_cells}] rho={cell['correlation']:.3g}, "
            f"dropout_gap={cell['dropout_gap']:.3g} complete.",
            file=sys.stderr, flush=True,
        )

    cells_for_checkpoint = list(completed_cells)
    if args.output is not None and not args.resume:
        _atomic_write_json(args.output, {
            "protocol": PROTOCOL,
            "base_config": base_payload,
            "axes": axes,
            "cells": [],
            "status": "in_progress",
        })

    def checkpoint_progress(cell, completed, total_cells):
        if cell is not None:
            cells_for_checkpoint.append(cell)
        report_progress(cell, completed, total_cells)

    result = run_joint_sensitivity(
        config, axes["correlations"], axes["dropout_gaps"],
        on_cell_complete=checkpoint_progress,
        completed_cells=completed_cells,
    )
    if args.output is not None:
        _atomic_write_json(args.output, result)
    json.dump(result, sys.stdout, indent=2, sort_keys=True)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
