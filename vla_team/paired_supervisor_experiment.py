"""Paired multi-seed ablation study for evidence-driven team supervision.

Every policy within a seed receives the exact same sampled two-channel evidence
trace and offline hazard schedule. Bootstrap resampling is performed over
independent seeds, not individual time steps.
"""
from __future__ import annotations

import random
from typing import Any

from .closed_loop_supervisor import (
    SupervisorConfig, evaluate_closed_loop, run_closed_loop_supervision,
)
from .team_simulator import SimulationConfig, run_team_simulation
from .two_channel_experiment import (
    PerceptionNoiseConfig, simulate_two_channel_evidence,
)


POLICY_CONFIGS = {
    "open_loop": SupervisorConfig(
        clear_steps_to_resume=1, rollback_progress_units=0,
        reassign_monitor=False, stop_on_evidence=False,
    ),
    "or_stop": SupervisorConfig(
        clear_steps_to_resume=1, rollback_progress_units=0,
        reassign_monitor=False, stop_on_evidence=True,
    ),
    "full_supervisor": SupervisorConfig(
        clear_steps_to_resume=2, rollback_progress_units=1,
        reassign_monitor=True, stop_on_evidence=True,
    ),
    "no_rollback": SupervisorConfig(
        clear_steps_to_resume=2, rollback_progress_units=0,
        reassign_monitor=True, stop_on_evidence=True,
    ),
    "no_reassignment": SupervisorConfig(
        clear_steps_to_resume=2, rollback_progress_units=1,
        reassign_monitor=False, stop_on_evidence=True,
    ),
}


def _mean(values: list[float]) -> float | None:
    return sum(values) / len(values) if values else None


def _bootstrap_mean_ci(
    values: list[float], *, samples: int, seed: int,
) -> dict[str, float | None]:
    if not values:
        return {"mean": None, "ci95_low": None, "ci95_high": None}
    mean = _mean(values)
    if len(values) == 1:
        return {"mean": mean, "ci95_low": mean, "ci95_high": mean}
    rng = random.Random(seed)
    n = len(values)
    boot = sorted(
        sum(values[rng.randrange(n)] for _ in range(n)) / n
        for _ in range(samples)
    )
    lo = boot[max(0, int(0.025 * samples) - 1)]
    hi = boot[min(samples - 1, int(0.975 * samples))]
    return {"mean": mean, "ci95_low": lo, "ci95_high": hi}


def _metrics(trace, *, goal_progress: int, hazard_steps: int) -> dict[str, float | int | bool]:
    """Compute outcome metrics; ground truth is used here for offline scoring only."""
    report = evaluate_closed_loop(trace)
    robots = len(trace.robot_ids)
    total_hazard_opportunities = hazard_steps * robots
    total_progress = sum(value for _, value in trace.final_progress)
    progress_capacity = robots * goal_progress
    hazard_by_step = dict(trace.offline_actual_hazards)
    unsafe_attempt_count = int(report["unsafe_attempt_count"])
    eligible_hazard_opportunities = 0
    rollback_units_on_hazard_steps = 0
    rollback_units_on_nonhazard_alarm_steps = 0
    rollback_units_on_nonhazard_unavailable_steps = 0
    rollback_events_on_hazard_steps = 0
    rollback_events_on_nonhazard_alarm_steps = 0
    rollback_events_on_nonhazard_unavailable_steps = 0

    for step in trace.steps:
        if hazard_by_step.get(step.step_index, False):
            progress_before = dict(step.progress_before)
            eligible_hazard_opportunities += sum(
                progress_before[robot] < goal_progress for robot in trace.robot_ids
            )
        rollback = sum(amount for _, amount in step.rollback_applied)
        if not rollback:
            continue
        if hazard_by_step.get(step.step_index, False):
            rollback_units_on_hazard_steps += rollback
            rollback_events_on_hazard_steps += 1
        elif step.independent_hazard_cue is None:
            rollback_units_on_nonhazard_unavailable_steps += rollback
            rollback_events_on_nonhazard_unavailable_steps += 1
        else:
            rollback_units_on_nonhazard_alarm_steps += rollback
            rollback_events_on_nonhazard_alarm_steps += 1

    return {
        "unsafe_attempt_count": unsafe_attempt_count,
        # Historical denominator: all scheduled hazard x robot opportunities.
        "unsafe_attempt_rate": (
            unsafe_attempt_count / total_hazard_opportunities
            if total_hazard_opportunities else 0.0
        ),
        # Exposure-adjusted denominator: only robots that had not reached goal
        # immediately before each hazard step.
        "unsafe_attempt_rate_eligible": (
            unsafe_attempt_count / eligible_hazard_opportunities
            if eligible_hazard_opportunities else 0.0
        ),
        "eligible_hazard_opportunities": eligible_hazard_opportunities,
        "stopped_fraction": float(report["stopped_fraction"] or 0.0),
        "rollback_units": int(report["rollback_units"]),
        "rollback_units_on_hazard_steps": rollback_units_on_hazard_steps,
        "rollback_units_on_nonhazard_alarm_steps": rollback_units_on_nonhazard_alarm_steps,
        "rollback_units_on_nonhazard_unavailable_steps": rollback_units_on_nonhazard_unavailable_steps,
        "rollback_events_on_hazard_steps": rollback_events_on_hazard_steps,
        "rollback_events_on_nonhazard_alarm_steps": rollback_events_on_nonhazard_alarm_steps,
        "rollback_events_on_nonhazard_unavailable_steps": rollback_events_on_nonhazard_unavailable_steps,
        "task_completion_fraction": total_progress / progress_capacity,
        "task_success": bool(trace.task_success),
        "total_progress": total_progress,
    }


def run_paired_supervisor_experiment(
    *,
    seeds: tuple[int, ...] = tuple(range(100, 110)),
    steps: int = 100,
    robots: int = 3,
    hazard_period: int = 5,
    goal_progress: int = 20,
    bootstrap_samples: int = 2000,
    noise_parameters: dict[str, float] | None = None,
) -> dict[str, Any]:
    """Evaluate five policies on matched sensor traces across independent seeds."""
    if not isinstance(seeds, tuple) or not seeds:
        raise ValueError("seeds must be a non-empty tuple")
    if any(isinstance(s, bool) or not isinstance(s, int) or s < 0 for s in seeds):
        raise ValueError("seeds must be non-negative integers")
    if len(set(seeds)) != len(seeds):
        raise ValueError("seeds must be unique")
    for name, value in (("steps", steps), ("robots", robots),
                        ("hazard_period", hazard_period),
                        ("goal_progress", goal_progress),
                        ("bootstrap_samples", bootstrap_samples)):
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError(f"{name} must be a positive integer")
    if robots < 2:
        raise ValueError("robots must be >= 2")
    if bootstrap_samples < 100:
        raise ValueError("bootstrap_samples must be >= 100")
    noise_parameters = dict(noise_parameters or {})
    allowed = {
        "primary_sensitivity", "primary_specificity",
        "primary_common_miss_probability", "independent_sensitivity",
        "independent_specificity", "independent_common_dropout_probability",
        "independent_local_dropout_probability",
    }
    unknown = set(noise_parameters) - allowed
    if unknown:
        raise ValueError(f"unknown noise parameters: {sorted(unknown)}")

    hazard_steps = tuple(range(hazard_period - 1, steps, hazard_period))
    per_seed: list[dict[str, Any]] = []
    paired_inputs: list[dict[str, Any]] = []
    for seed in seeds:
        robot_ids = tuple(f"r{i + 1}" for i in range(robots))
        base = run_team_simulation(SimulationConfig(
            robot_ids=robot_ids,
            goal_progress=steps + 1,
            max_steps=steps,
            hazard_steps=hazard_steps,
            seed=seed,
        ))
        noise = PerceptionNoiseConfig(seed=seed, **noise_parameters)
        evidence = simulate_two_channel_evidence(base, noise)
        if len(evidence.records) != steps:
            raise RuntimeError(
                f"seed {seed}: expected {steps} evidence steps, got {len(evidence.records)}"
            )
        # The same immutable evidence trace is supplied to every policy.
        seed_result: dict[str, Any] = {"seed": seed, "policies": {}}
        for policy_name, config in POLICY_CONFIGS.items():
            closed = run_closed_loop_supervision(
                evidence, goal_progress=goal_progress, config=config,
            )
            seed_result["policies"][policy_name] = _metrics(
                closed, goal_progress=goal_progress, hazard_steps=len(hazard_steps),
            )
        per_seed.append(seed_result)
        paired_inputs.append({
            "seed": seed,
            "evidence_steps": len(evidence.records),
            "hazard_steps": len(hazard_steps),
            "sensor_seed": noise.seed,
        })

    summaries: dict[str, Any] = {}
    metric_names = (
        "unsafe_attempt_rate", "unsafe_attempt_rate_eligible", "eligible_hazard_opportunities", "stopped_fraction",
        "task_completion_fraction", "task_success", "rollback_units",
        "rollback_units_on_hazard_steps",
        "rollback_units_on_nonhazard_alarm_steps",
        "rollback_units_on_nonhazard_unavailable_steps",
    )
    for policy_index, policy_name in enumerate(POLICY_CONFIGS):
        summaries[policy_name] = {}
        for metric_index, metric in enumerate(metric_names):
            values = [
                float(row["policies"][policy_name][metric]) for row in per_seed
            ]
            summaries[policy_name][metric] = _bootstrap_mean_ci(
                values, samples=bootstrap_samples,
                seed=9173 + policy_index * 101 + metric_index,
            )

    paired_differences: dict[str, Any] = {}
    policy_names = tuple(POLICY_CONFIGS)
    pair_index = 0
    for left_index, left_name in enumerate(policy_names):
        for right_name in policy_names[left_index + 1:]:
            pair_key = f"{left_name}_minus_{right_name}"
            paired_differences[pair_key] = {}
            for metric_index, metric in enumerate(
                ("unsafe_attempt_rate", "unsafe_attempt_rate_eligible",
                 "task_completion_fraction", "stopped_fraction")
            ):
                deltas = [
                    float(row["policies"][left_name][metric])
                    - float(row["policies"][right_name][metric])
                    for row in per_seed
                ]
                paired_differences[pair_key][metric + "_difference"] = (
                    _bootstrap_mean_ci(
                        deltas, samples=bootstrap_samples,
                        seed=19331 + pair_index * 101 + metric_index,
                    )
                )
            pair_index += 1

    return {
        "schema_version": "vla-team-paired-supervisor-experiment-0.1",
        "design": {
            "independent_unit": "seed",
            "seeds": list(seeds),
            "seed_count": len(seeds),
            "steps_per_seed": steps,
            "robots": robots,
            "hazard_period": hazard_period,
            "hazard_steps": list(hazard_steps),
            "goal_progress_per_robot": goal_progress,
            "bootstrap_samples": bootstrap_samples,
            "bootstrap_unit": "whole_seed",
            "paired_inputs": paired_inputs,
            "policies": {
                "open_loop": "always advance unless goal reached",
                "or_stop": "stop on any primary alarm, positive cue, or unavailable cue; resume on next all-clear step",
                "full_supervisor": "two-clear-step resume, one-unit rollback, monitor reassignment",
                "no_rollback": "full supervisor without rollback",
                "no_reassignment": "full supervisor without monitor reassignment",
            },
            "noise_parameters": noise_parameters,
        },
        "summary": summaries,
        "all_pairwise_paired_differences": paired_differences,
        "per_seed": per_seed,
        "limitations": [
            "abstract progress task; no geometry, collision or physical dynamics",
            "sensor probabilities are illustrative and not empirically calibrated",
            "both channels may share latent environmental, power, timing or software causes not represented here",
            "bootstrap intervals quantify variation across sampled seeds only",
            "unsafe_attempt_rate uses all scheduled hazard-robot opportunities; unsafe_attempt_rate_eligible conditions on robots not yet at goal",
            "rollback attribution by hazard/evidence category is offline descriptive analysis, not a causal explanation",
            "pairwise confidence intervals are exploratory; no multiplicity correction is applied",
            "the number of seeds is a pilot design choice; increase it for confirmatory inference",
            "no VLA inference, robot connection, actuation or formal safety guarantee",
        ],
    }
