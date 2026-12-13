"""Paired uncertainty-aware supervisor policies for unavailable evidence.

All policies consume the same sampled SensorEvidenceTrace within each seed.
UNKNOWN (independent cue is None) always causes HOLD and is never interpreted
as a negative/clear observation. Ground truth is used only for offline scoring.
"""
from __future__ import annotations

import random
from dataclasses import replace
from typing import Any

from .closed_loop_supervisor import (
    SupervisorConfig, SupervisorState, evaluate_closed_loop,
    run_closed_loop_supervision,
)
from .team_simulator import SimulationConfig, run_team_simulation
from .evidence_diagnosis import diagnose_temporal_evidence
from .evidence_diagnosis import EvidenceStep
from .two_channel_experiment import (
    PerceptionNoiseConfig, SensorEvidenceTrace, simulate_two_channel_evidence,
)


POLICIES = {
    "or_stop": SupervisorConfig(
        clear_steps_to_resume=1, rollback_progress_units=0,
        reassign_monitor=False, stop_on_evidence=True,
        rollback_on_unavailable=False,
    ),
    "legacy_fail_closed_rollback": SupervisorConfig(
        clear_steps_to_resume=2, rollback_progress_units=1,
        reassign_monitor=True, stop_on_evidence=True,
        rollback_on_unavailable=True,
    ),
    "unknown_hold": SupervisorConfig(
        clear_steps_to_resume=2, rollback_progress_units=0,
        reassign_monitor=False, stop_on_evidence=True,
        rollback_on_unavailable=False,
    ),
    "bounded_wait_recovery": SupervisorConfig(
        clear_steps_to_resume=3, rollback_progress_units=0,
        reassign_monitor=False, stop_on_evidence=True,
        rollback_on_unavailable=False,
    ),
    "hazard_evidence_rollback": SupervisorConfig(
        clear_steps_to_resume=2, rollback_progress_units=1,
        reassign_monitor=False, stop_on_evidence=True,
        rollback_on_unavailable=False,
    ),
}



def inject_cross_channel_common_cause(
    trace: SensorEvidenceTrace,
    *,
    probability: float,
    seed: int,
) -> SensorEvidenceTrace:
    """Inject a latent hazard-conditioned cause that makes both channels clear.

    The cause forces every primary robot flag to False and the independent cue
    to False. Its sampled label is stored only in the offline record; online
    evidence contains no cause identifier or ground-truth field.
    """
    if not isinstance(trace, SensorEvidenceTrace):
        raise TypeError("trace must be SensorEvidenceTrace")
    if isinstance(probability, bool) or not isinstance(probability, (int, float)) or not 0.0 <= probability <= 1.0:
        raise ValueError("probability must be in [0, 1]")
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ValueError("seed must be a non-negative integer")
    rng = random.Random(seed + 987654321)
    records = []
    for record in trace.records:
        sampled = bool(record.actual_hazard and rng.random() < probability)
        if sampled:
            evidence = EvidenceStep(
                step_index=record.evidence.step_index,
                robot_ids=record.evidence.robot_ids,
                primary_flags=tuple(False for _ in record.evidence.robot_ids),
                independent_hazard_cue=False,
            )
            record = replace(
                record,
                evidence=evidence,
                cross_channel_common_miss_sampled=True,
            )
        records.append(record)
    return SensorEvidenceTrace(trace.robot_ids, tuple(records), trace.noise_config)


def _shared_cause_diagnostics(trace: SensorEvidenceTrace) -> dict[str, float | int | None]:
    """Offline audit of how often the online signature remains ambiguous."""
    affected = [r for r in trace.records if r.cross_channel_common_miss_sampled]
    if not affected:
        return {
            "shared_cause_steps": 0,
            "ambiguous_signature_fraction": None,
            "identified_signature_fraction": None,
        }
    diagnoses = [diagnose_temporal_evidence((r.evidence,)) for r in affected]
    return {
        "shared_cause_steps": len(affected),
        "ambiguous_signature_fraction": sum(d.status.value == "ambiguous" for d in diagnoses) / len(diagnoses),
        "identified_signature_fraction": sum(d.status.value == "identified" for d in diagnoses) / len(diagnoses),
    }


def _mean_ci(values: list[float], *, samples: int, seed: int) -> dict[str, float | None]:
    if not values:
        return {"mean": None, "ci95_low": None, "ci95_high": None}
    mean = sum(values) / len(values)
    if len(values) == 1:
        return {"mean": mean, "ci95_low": mean, "ci95_high": mean}
    rng = random.Random(seed)
    n = len(values)
    draws = sorted(sum(values[rng.randrange(n)] for _ in range(n)) / n for _ in range(samples))
    return {
        "mean": mean,
        "ci95_low": draws[max(0, int(0.025 * samples) - 1)],
        "ci95_high": draws[min(samples - 1, int(0.975 * samples))],
    }


def _score(trace, *, goal_progress: int, hazard_count: int) -> dict[str, float | int | bool]:
    base = evaluate_closed_loop(trace)
    robots = len(trace.robot_ids)
    hazards = dict(trace.offline_actual_hazards)
    unsafe = int(base["unsafe_attempt_count"])
    eligible = sum(
        sum(value < goal_progress for _, value in step.progress_before)
        for step in trace.steps if hazards.get(step.step_index, False)
    )
    unknown_steps = sum(step.independent_hazard_cue is None for step in trace.steps)
    unknown_hold_steps = sum(
        step.independent_hazard_cue is None and step.supervisor_state is SupervisorState.STOPPED
        for step in trace.steps
    )
    unknown_streaks: list[int] = []
    streak = 0
    for step in trace.steps:
        if step.independent_hazard_cue is None:
            streak += 1
        elif streak:
            unknown_streaks.append(streak)
            streak = 0
    if streak:
        unknown_streaks.append(streak)
    progress = sum(value for _, value in trace.final_progress)
    return {
        "unsafe_attempt_count": unsafe,
        "unsafe_attempt_rate": unsafe / (hazard_count * robots) if hazard_count else 0.0,
        "unsafe_attempt_rate_eligible": unsafe / eligible if eligible else 0.0,
        "eligible_hazard_opportunities": eligible,
        "stopped_fraction": float(base["stopped_fraction"] or 0.0),
        "task_completion_fraction": progress / (robots * goal_progress),
        "task_success": bool(trace.task_success),
        "rollback_units": int(base["rollback_units"]),
        "unknown_steps": unknown_steps,
        "unknown_hold_fraction": unknown_hold_steps / unknown_steps if unknown_steps else None,
        "max_consecutive_unknown_steps": max(unknown_streaks, default=0),
        "mean_unknown_streak": sum(unknown_streaks) / len(unknown_streaks) if unknown_streaks else 0.0,
    }


def run_uncertainty_supervisor_experiment(
    *,
    seeds: tuple[int, ...] = tuple(range(100, 150)),
    steps: int = 100,
    robots: int = 3,
    hazard_period: int = 5,
    goal_progress: int = 20,
    bootstrap_samples: int = 2000,
    noise_parameters: dict[str, float] | None = None,
    cross_channel_common_miss_probability: float = 0.0,
) -> dict[str, Any]:
    """Run matched policy comparisons; bootstrap independent whole seeds."""
    if not isinstance(seeds, tuple) or not seeds:
        raise ValueError("seeds must be a non-empty tuple")
    if any(isinstance(seed, bool) or not isinstance(seed, int) or seed < 0 for seed in seeds):
        raise ValueError("seeds must contain non-negative integers")
    if len(set(seeds)) != len(seeds):
        raise ValueError("seeds must be unique")
    for name, value in (("steps", steps), ("robots", robots), ("hazard_period", hazard_period),
                        ("goal_progress", goal_progress), ("bootstrap_samples", bootstrap_samples)):
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError(f"{name} must be a positive integer")
    if robots < 2 or bootstrap_samples < 100:
        raise ValueError("robots must be >= 2 and bootstrap_samples >= 100")
    if (isinstance(cross_channel_common_miss_probability, bool)
            or not isinstance(cross_channel_common_miss_probability, (int, float))
            or not 0.0 <= cross_channel_common_miss_probability <= 1.0):
        raise ValueError("cross_channel_common_miss_probability must be in [0, 1]")
    noise_parameters = dict(noise_parameters or {})
    allowed = {
        "primary_sensitivity", "primary_specificity", "primary_common_miss_probability",
        "independent_sensitivity", "independent_specificity",
        "independent_common_dropout_probability", "independent_local_dropout_probability",
    }
    if set(noise_parameters) - allowed:
        raise ValueError(f"unknown noise parameters: {sorted(set(noise_parameters) - allowed)}")

    hazard_steps = tuple(range(hazard_period - 1, steps, hazard_period))
    per_seed = []
    paired_inputs = []
    for seed in seeds:
        ids = tuple(f"r{i + 1}" for i in range(robots))
        sim = run_team_simulation(SimulationConfig(
            robot_ids=ids, goal_progress=steps + 1, max_steps=steps,
            hazard_steps=hazard_steps, seed=seed,
        ))
        noise = PerceptionNoiseConfig(seed=seed, **noise_parameters)
        evidence = simulate_two_channel_evidence(sim, noise)
        evidence = inject_cross_channel_common_cause(
            evidence, probability=cross_channel_common_miss_probability, seed=seed,
        )
        diagnosis_audit = _shared_cause_diagnostics(evidence)
        if len(evidence.records) != steps:
            raise RuntimeError(f"seed {seed}: expected {steps} evidence steps, got {len(evidence.records)}")
        outcomes = {}
        for name, config in POLICIES.items():
            closed = run_closed_loop_supervision(evidence, goal_progress=goal_progress, config=config)
            outcomes[name] = _score(closed, goal_progress=goal_progress, hazard_count=len(hazard_steps))
            outcomes[name].update(diagnosis_audit)
            # The online policy trace is deliberately not exported with the offline labels.
        per_seed.append({"seed": seed, "policies": outcomes, "shared_cause_diagnosis": diagnosis_audit})
        paired_inputs.append({"seed": seed, "evidence_steps": len(evidence.records), "sensor_seed": noise.seed})

    metric_names = (
        "unsafe_attempt_rate", "unsafe_attempt_rate_eligible", "eligible_hazard_opportunities",
        "stopped_fraction", "task_completion_fraction", "task_success", "rollback_units",
        "unknown_steps", "unknown_hold_fraction", "max_consecutive_unknown_steps",
        "mean_unknown_streak",
    )
    summary = {}
    for p_index, policy in enumerate(POLICIES):
        summary[policy] = {}
        for m_index, metric in enumerate(metric_names):
            values = [float(row["policies"][policy][metric]) for row in per_seed
                      if row["policies"][policy][metric] is not None]
            summary[policy][metric] = _mean_ci(
                values, samples=bootstrap_samples, seed=44021 + p_index * 97 + m_index,
            )

    contrasts = {}
    names = tuple(POLICIES)
    pair_index = 0
    paired_metrics = (
        "unsafe_attempt_rate", "unsafe_attempt_rate_eligible",
        "task_completion_fraction", "stopped_fraction", "rollback_units",
        "unknown_hold_fraction",
    )
    for left_index, left in enumerate(names):
        for right in names[left_index + 1:]:
            key = f"{left}_minus_{right}"
            contrasts[key] = {}
            for m_index, metric in enumerate(paired_metrics):
                deltas = []
                for row in per_seed:
                    a, b = row["policies"][left][metric], row["policies"][right][metric]
                    if a is not None and b is not None:
                        deltas.append(float(a) - float(b))
                contrasts[key][metric + "_difference"] = _mean_ci(
                    deltas, samples=bootstrap_samples,
                    seed=55001 + pair_index * 101 + m_index,
                )
            pair_index += 1

    shared_cause_summary = {}
    for metric in ("shared_cause_steps", "ambiguous_signature_fraction", "identified_signature_fraction"):
        values = [
            float(row["shared_cause_diagnosis"][metric])
            for row in per_seed
            if row["shared_cause_diagnosis"][metric] is not None
        ]
        shared_cause_summary[metric] = _mean_ci(
            values, samples=bootstrap_samples, seed=66013 + len(shared_cause_summary),
        )

    return {
        "schema_version": "vla-team-uncertainty-supervisor-experiment-0.1",
        "design": {
            "independent_unit": "seed", "seeds": list(seeds), "seed_count": len(seeds),
            "steps_per_seed": steps, "robots": robots, "hazard_period": hazard_period,
            "hazard_steps": list(hazard_steps), "goal_progress_per_robot": goal_progress,
            "bootstrap_samples": bootstrap_samples, "bootstrap_unit": "whole_seed",
            "paired_inputs": paired_inputs, "noise_parameters": noise_parameters,
            "cross_channel_common_miss_probability": cross_channel_common_miss_probability,
            "policies": {
                "or_stop": "fail-closed stop; one explicit all-clear step to resume; no rollback",
                "legacy_fail_closed_rollback": "legacy behavior; rollback also on unavailable cue",
                "unknown_hold": "UNKNOWN causes hold; no rollback on unavailable cue; two explicit clear steps to resume",
                "bounded_wait_recovery": "UNKNOWN causes hold; no rollback on unavailable cue; three explicit clear steps to resume",
                "hazard_evidence_rollback": "rollback only on positive primary/independent hazard evidence, never on UNKNOWN",
            },
            "unknown_semantics": "None is UNKNOWN, not False; it always causes HOLD and cannot advance the clear streak",
        },
        "summary": summary, "paired_differences": contrasts, "per_seed": per_seed,
        "shared_cause_diagnosis_summary": shared_cause_summary,
        "limitations": [
            "abstract discrete progress simulator; no geometry, dynamics, physical robots or VLA inference",
            "synthetic sensor probabilities are illustrative and not empirically calibrated",
            "the injected shared cause is a synthetic hazard-conditioned stressor, not a calibrated physical fault model",
            "the same all-clear signature is observationally compatible with a nominal scene; shared-cause labels are offline only",
            "bounded_wait_recovery is implemented as a stricter explicit-clear recovery requirement, not a timed hardware retry protocol",
            "rollback attribution and hazard metrics use ground truth only for offline scoring",
            "whole-seed bootstrap intervals are exploratory and no multiplicity correction is applied",
            "zero unsafe attempts in this simulator is not a physical safety guarantee",
        ],
    }
