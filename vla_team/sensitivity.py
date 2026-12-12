"""Sensitivity analysis for joint fault/communication diagnosis."""
from __future__ import annotations
from dataclasses import replace
import math
from .joint_experiment import JointExperimentConfig, run_joint_experiment


def run_joint_sensitivity(base_config, correlations, dropout_gaps):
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
    cells = []
    for rho in correlations:
        for gap in dropout_gaps:
            faulty_dropout = min(1.0, base_config.nominal_dropout_probability + gap)
            config = replace(base_config, correlation=float(rho),
                             faulty_dropout_probability=faulty_dropout)
            result = run_joint_experiment(config)
            diagnosis = result["diagnosis"]
            joint = diagnosis["joint_posterior_scores"]
            marginal = diagnosis["marginal_posterior_scores"]
            jd = diagnosis["joint_uses_message_availability"]
            md = diagnosis["marginalizes_message_availability"]
            cells.append({
                "correlation": float(rho),
                "nominal_dropout_probability": config.nominal_dropout_probability,
                "faulty_dropout_probability": faulty_dropout,
                "dropout_gap": faulty_dropout - config.nominal_dropout_probability,
                "joint_minus_marginal_nll": joint["negative_log_likelihood"] - marginal["negative_log_likelihood"],
                "joint_minus_marginal_brier": joint["multiclass_brier_score"] - marginal["multiclass_brier_score"],
                "joint_minus_marginal_ece": joint["top_label_expected_calibration_error_10_bins"] - marginal["top_label_expected_calibration_error_10_bins"],
                "joint_minus_marginal_coverage": jd["set_valued_coverage"] - md["set_valued_coverage"],
                "joint_identified_fraction": jd["identified_fraction"],
                "marginal_identified_fraction": md["identified_fraction"],
                "seed": config.seed,
                "episodes": config.episodes,
            })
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
        "interpretation": {
            "negative_joint_minus_marginal_nll": "joint diagnosis has lower NLL in this synthetic protocol",
            "zero_dropout_gap": "message availability is conditionally uninformative by construction",
            "warning": "synthetic Monte Carlo under experimenter-specified likelihoods, not empirical VLA/network evidence",
        },
        "cells": cells,
    }
