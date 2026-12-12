"""Sensitivity analysis for joint fault/communication diagnosis."""
from __future__ import annotations
from dataclasses import replace
import math
from .joint_experiment import run_joint_experiment


def run_joint_sensitivity(
    base_config,
    correlations,
    dropout_gaps,
    on_cell_complete=None,
    completed_cells=None,
):
    """Run a grid with progress callbacks and optional completed-cell resume."""
    base_config.validate()
    correlations, dropout_gaps = tuple(correlations), tuple(dropout_gaps)
    if not correlations or not dropout_gaps:
        raise ValueError("correlations and dropout_gaps must be non-empty")
    for name, values in (("correlations", correlations), ("dropout_gaps", dropout_gaps)):
        for value in values:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{name} must contain numeric values")
            if not math.isfinite(float(value)) or not 0 <= value <= 1:
                raise ValueError(f"{name} values must be finite and in [0, 1]")
    total = len(correlations) * len(dropout_gaps)
    cells_by_key = {}
    for cell in completed_cells or ():
        requested_gap = cell.get("requested_dropout_gap", cell["dropout_gap"])
        key = (float(cell["correlation"]), float(requested_gap))
        if key in cells_by_key:
            raise ValueError(f"duplicate completed cell in checkpoint: {key}")
        cells_by_key[key] = cell
    expected_keys = {
        (float(rho), float(gap))
        for rho in correlations for gap in dropout_gaps
    }
    unexpected = set(cells_by_key) - expected_keys
    if unexpected:
        raise ValueError(f"checkpoint contains cells outside requested grid: {sorted(unexpected)}")

    completed = len(cells_by_key)
    if on_cell_complete is not None:
        on_cell_complete(None, completed, total)

    for rho in correlations:
        for gap in dropout_gaps:
            key = (float(rho), float(gap))
            if key in cells_by_key:
                continue
            faulty_dropout = min(1.0, base_config.nominal_dropout_probability + gap)
            config = replace(base_config, correlation=float(rho),
                             faulty_dropout_probability=faulty_dropout)
            result = run_joint_experiment(config)
            diagnosis = result["diagnosis"]
            joint = diagnosis["joint_posterior_scores"]
            marginal = diagnosis["marginal_posterior_scores"]
            jd = diagnosis["joint_uses_message_availability"]
            md = diagnosis["marginalizes_message_availability"]
            cell = {
                "correlation": float(rho),
                "nominal_dropout_probability": config.nominal_dropout_probability,
                "faulty_dropout_probability": faulty_dropout,
                "requested_dropout_gap": float(gap),
                "dropout_gap": float(gap),
                "effective_dropout_gap": faulty_dropout - config.nominal_dropout_probability,
                "joint_minus_marginal_nll": joint["negative_log_likelihood"] - marginal["negative_log_likelihood"],
                "joint_minus_marginal_brier": joint["multiclass_brier_score"] - marginal["multiclass_brier_score"],
                "joint_minus_marginal_ece": joint["top_label_expected_calibration_error_10_bins"] - marginal["top_label_expected_calibration_error_10_bins"],
                "joint_minus_marginal_coverage": jd["set_valued_coverage"] - md["set_valued_coverage"],
                "joint_identified_fraction": jd["identified_fraction"],
                "marginal_identified_fraction": md["identified_fraction"],
                "seed": config.seed,
                "episodes": config.episodes,
                "computation": result.get("computation", {}),
            }
            cells_by_key[key] = cell
            completed += 1
            if on_cell_complete is not None:
                on_cell_complete(cell, completed, total)

    cells = [
        cells_by_key[(float(rho), float(gap))]
        for rho in correlations for gap in dropout_gaps
    ]
    return {
        "protocol": "joint_fault_communication_sensitivity_grid",
        "base_config": {
            "episodes": base_config.episodes, "n_robots": base_config.n_robots,
            "marginal_error_probability": base_config.marginal_error_probability,
            "detector_sensitivity": base_config.detector_sensitivity,
            "detector_false_positive_rate": base_config.detector_false_positive_rate,
            "nominal_dropout_probability": base_config.nominal_dropout_probability,
            "credible_mass": base_config.credible_mass, "seed": base_config.seed,
        },
        "axes": {"correlations": list(correlations), "dropout_gaps": list(dropout_gaps)},
        "completed_cells": len(cells),
        "interpretation": {
            "negative_joint_minus_marginal_nll": "joint diagnosis has lower NLL in this synthetic protocol",
            "zero_dropout_gap": "message availability is conditionally uninformative by construction",
            "warning": "synthetic Monte Carlo under experimenter-specified likelihoods, not empirical VLA/network evidence",
        },
        "cells": cells,
    }
