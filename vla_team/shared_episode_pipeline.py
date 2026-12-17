"""Shared-episode diagnosis, supervisory gate, and role-reconfiguration benchmark.

All three stages consume the same generated episode observations. The
supervisory stage is deliberately a one-step fail-closed decision gate, not
the multi-step closed-loop task-progress simulator.
"""
from __future__ import annotations

from dataclasses import asdict
import hashlib
import json
from typing import Any

from .diagnosis_evidence import DiagnosisReconfigurationPipeline, make_diagnosis_evidence
from .joint_diagnosis import diagnose_joint
from .probabilistic_diagnosis import diagnose_probabilistic
from .joint_experiment import JointExperimentConfig, _build_models
from .shared_diagnosis_benchmark import (
    scenario_catalog, generate_shared_episodes,
)


RESULT_SCHEMA_VERSION = "vla-team-shared-episode-result-0.1"
MANIFEST_SCHEMA_VERSION = "vla-team-research-manifest-0.1"


def build_manifest(*, experiment_id: str, scenario_ids: list[str], episodes: int,
                   seed: int, credible_mass: float = 0.95) -> dict[str, Any]:
    if not isinstance(experiment_id, str) or not experiment_id.strip():
        raise ValueError("experiment_id must be a non-empty string")
    if not scenario_ids or len(set(scenario_ids)) != len(scenario_ids):
        raise ValueError("scenario_ids must be non-empty and unique")
    if isinstance(episodes, bool) or not isinstance(episodes, int) or episodes < 1:
        raise ValueError("episodes must be a positive integer")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an integer")
    return {
        "schema_version": MANIFEST_SCHEMA_VERSION,
        "experiment_id": experiment_id,
        "protocol": "shared_episode_diagnosis_supervision_reconfiguration_v0.1",
        "scenario_ids": list(scenario_ids),
        "episodes_per_scenario": episodes,
        "seed": seed,
        "credible_mass": credible_mass,
        "robot_ids": ["robot_1", "robot_2", "robot_3"],
        "stages": ["diagnosis_joint", "diagnosis_marginal",
                   "supervisory_gate", "role_reconfiguration"],
        "ground_truth_access": "offline_evaluator_only",
        "episode_identity_rule": "scenario_id-seed-zero_padded_episode_index",
    }


def _robot_candidates(hypothesis_ids: tuple[str, ...], robot_ids: tuple[str, ...]) -> tuple[str, ...]:
    selected = set()
    for hypothesis_id in hypothesis_ids:
        if not hypothesis_id.startswith("errors:"):
            raise ValueError(f"unexpected hypothesis ID: {hypothesis_id}")
        bits = hypothesis_id.split(":", 1)[1]
        if len(bits) != len(robot_ids) or any(bit not in "01" for bit in bits):
            raise ValueError(f"invalid error-vector hypothesis: {hypothesis_id}")
        selected.update(robot for robot, bit in zip(robot_ids, bits) if bit == "1")
    return tuple(robot for robot in robot_ids if robot in selected)


def _canonical_status(diagnosis, robot_ids):
    candidates = _robot_candidates(diagnosis.candidate_hypothesis_ids, robot_ids)
    if diagnosis.status.value == "identified" and len(candidates) <= 1:
        return "identified", candidates
    if candidates:
        return "ambiguous", candidates
    return "unknown", ()


def run_shared_episode_pipeline(*, episodes: int = 100, seed: int = 17,
                                credible_mass: float = 0.95,
                                experiment_id: str = "shared-pipeline-v0.1") -> dict[str, Any]:
    """Run diagnosis, fail-closed supervision, and allocation on identical episodes."""
    scenarios = [item for item in scenario_catalog() if item.implemented]
    manifest = build_manifest(
        experiment_id=experiment_id,
        scenario_ids=[item.scenario_id for item in scenarios],
        episodes=episodes, seed=seed, credible_mass=credible_mass,
    )
    robot_ids = tuple(manifest["robot_ids"])
    completed = []
    for scenario in scenarios:
        records = generate_shared_episodes(
            scenario, episodes=episodes, seed=seed, credible_mass=credible_mass
        )
        parameters = records[0]["model_parameters"]
        config = JointExperimentConfig(
            episodes=len(records), n_robots=3, credible_mass=credible_mass,
            seed=seed, **parameters,
        )
        joint_model, marginal_model, _ = _build_models(config)
        episode_rows = []
        for record in records:
            observed = tuple(tuple(row) for row in record["observed_trace"])
            observation_sha256 = hashlib.sha256(
                json.dumps(observed, separators=(",", ":"), allow_nan=False).encode("utf-8")
            ).hexdigest()
            joint = diagnose_joint(observed, joint_model, credible_mass)
            marginal = diagnose_probabilistic(observed, marginal_model, credible_mass)
            status, candidates = _canonical_status(joint, robot_ids)
            evidence = make_diagnosis_evidence(
                robot_ids=robot_ids,
                episode_id=record["episode_id"],
                step_index=0,
                timestamp_s=0.0,
                diagnosis_status=status,
                candidate_faulty_robots=candidates,
                evidence_source="synthetic_shared_episode_joint_diagnosis",
                window_start_step=None, window_end_step=None,
                observations_in_window=0,
            )
            comm = {(sender, recipient): True for sender in robot_ids
                    for recipient in robot_ids if sender != recipient}
            safety = {robot: True for robot in robot_ids}
            allocator = DiagnosisReconfigurationPipeline(
                robot_ids, confirmation_steps=1, recovery_steps=1
            )
            decision, _ = allocator.process(
                evidence, communication_availability=comm, safety_approved=safety
            )
            # One-step, fail-closed supervisor gate. It consumes the same
            # canonical diagnosis, communication and safety inputs.
            supervisor_status = (
                "HOLD" if status != "identified" else
                ("CONTINUE" if decision.task_owner is not None else "HOLD")
            )
            episode_rows.append({
                "episode_id": record["episode_id"],
                "scenario_id": record["scenario_id"],
                "online_observation": [list(row) for row in observed],
                "diagnosis": {
                    "joint": {"episode_id": record["episode_id"], "observation_sha256": observation_sha256, "status": joint.status.value,
                              "candidate_hypothesis_ids": list(joint.candidate_hypothesis_ids)},
                    "marginal": {"episode_id": record["episode_id"], "observation_sha256": observation_sha256, "status": marginal.status.value,
                                 "candidate_hypothesis_ids": list(marginal.candidate_hypothesis_ids)},
                    "canonical_evidence": evidence,
                },
                "supervisory_gate": {
                    "episode_id": record["episode_id"],
                    "observation_sha256": observation_sha256,
                    "status": supervisor_status,
                    "reason": "diagnosis_not_uniquely_identified" if supervisor_status == "HOLD" else "identified_and_allocator_feasible",
                },
                "reconfiguration": {
                    "episode_id": record["episode_id"],
                    "observation_sha256": observation_sha256,
                    "status": decision.status,
                    "roles": dict(decision.roles),
                    "task_owner": decision.task_owner,
                    "excluded_robots": list(decision.excluded_robots),
                    "reason_codes": list(decision.reason_codes),
                    "transition": decision.transition,
                },
                "offline_ground_truth": {
                    "truth_hypothesis_id": record["truth_hypothesis_id"]
                },
            })
        completed.append({
            "scenario": asdict(scenario),
            "episode_ids": [row["episode_id"] for row in episode_rows],
            "episode_count": len(episode_rows),
            "episodes": episode_rows,
        })
    return {
        "schema_version": RESULT_SCHEMA_VERSION,
        "manifest": manifest,
        "completed_scenarios": completed,
        "limitations": [
            "Synthetic one-step error-vector scenarios; no physical or captured RGB data.",
            "Joint and marginal diagnosis are scored on the same observations; the canonical role path uses the joint diagnosis only.",
            "The supervisory gate is a one-step fail-closed gate, not the existing multi-step closed-loop progress supervisor.",
            "Communication and safety approvals are held true in this v0.1 controlled comparison; dropout/safety-veto integration is not yet crossed into the shared generator.",
            "Role allocation is logical only and executes no robot actions.",
            "S7 open-set and S9 temporal scenarios remain unimplemented.",
        ],
    }


def _temporal_fault_candidates(hypothesis_ids, robot_ids):
    """Extract only explicit local-miss robot IDs from temporal hypotheses."""
    candidates = set()
    for hypothesis_id in hypothesis_ids:
        if hypothesis_id in {"common_cause_miss", "multiple_local_miss:all"}:
            candidates.update(robot_ids)
            continue
        for prefix in ("local_miss:", "multiple_local_miss:"):
            if hypothesis_id.startswith(prefix):
                suffix = hypothesis_id[len(prefix):]
                if suffix == "all":
                    candidates.update(robot_ids)
                else:
                    candidates.update(item for item in suffix.split(",") if item in robot_ids)
                break
    return tuple(robot for robot in robot_ids if robot in candidates)


def _summarize_numeric(values, *, samples=1000, seed=1907):
    """Deterministic percentile bootstrap over independent episode/seed values."""
    import random

    values = [float(value) for value in values if value is not None]
    if not values:
        return {"mean": None, "ci95_low": None, "ci95_high": None}
    mean = sum(values) / len(values)
    if len(values) == 1:
        return {"mean": mean, "ci95_low": mean, "ci95_high": mean}
    rng = random.Random(seed)
    draws = sorted(
        sum(values[rng.randrange(len(values))] for _ in values) / len(values)
        for _ in range(samples)
    )
    return {
        "mean": mean,
        "ci95_low": draws[max(0, int(0.025 * samples) - 1)],
        "ci95_high": draws[min(samples - 1, int(0.975 * samples))],
    }


def run_shared_multistep_pipeline(
    *,
    seeds: tuple[int, ...] = tuple(range(100, 120)),
    steps: int = 40,
    robots: int = 3,
    hazard_period: int = 5,
    goal_progress: int = 12,
    temporal_window: int = 3,
    confirmation_steps: int = 2,
    recovery_steps: int = 3,
    bootstrap_samples: int = 1000,
    noise_parameters: dict[str, float] | None = None,
    cross_channel_common_miss_probability: float = 0.0,
    local_primary_miss_probability: float = 0.0,
    communication_dropout_probability: float = 0.0,
    safety_veto_probability: float = 0.0,
    experiment_id: str = "shared-multistep-v0.2",
) -> dict[str, Any]:
    """Run temporal diagnosis, role allocation and all supervisors on the same episodes.

    The simulator and both perception channels are sampled once per seed.
    Every supervisor policy receives that exact SensorEvidenceTrace; the
    temporal diagnosis and stateful role allocator consume its same online
    EvidenceStep sequence. Offline labels are exported separately.
    """
    import hashlib

    from .closed_loop_supervisor import evaluate_closed_loop, run_closed_loop_supervision
    from .diagnosis_evidence import DiagnosisReconfigurationPipeline, make_diagnosis_evidence
    from .evidence_diagnosis import diagnose_temporal_evidence
    from .team_simulator import SimulationConfig, run_team_simulation
    from .reconfiguration_execution import run_role_execution_comparison
    from .two_channel_experiment import (
        PerceptionNoiseConfig, SensorEvidenceTrace, simulate_two_channel_evidence,
    )
    from .evidence_diagnosis import EvidenceStep
    from dataclasses import replace
    import random
    from .uncertainty_supervisor_experiment import (
        POLICIES, _score, inject_cross_channel_common_cause,
    )

    if not isinstance(seeds, tuple) or not seeds:
        raise ValueError("seeds must be a non-empty tuple")
    if any(isinstance(seed, bool) or not isinstance(seed, int) or seed < 0 for seed in seeds):
        raise ValueError("seeds must contain non-negative integers")
    if len(set(seeds)) != len(seeds):
        raise ValueError("seeds must be unique")
    for name, value in (
        ("steps", steps), ("robots", robots), ("hazard_period", hazard_period),
        ("goal_progress", goal_progress), ("temporal_window", temporal_window),
        ("confirmation_steps", confirmation_steps), ("recovery_steps", recovery_steps),
        ("bootstrap_samples", bootstrap_samples),
    ):
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError(f"{name} must be a positive integer")
    if robots < 2 or bootstrap_samples < 100:
        raise ValueError("robots must be >= 2 and bootstrap_samples >= 100")
    if hazard_period > steps:
        raise ValueError("hazard_period must not exceed steps")
    for probability_name, probability in (
        ("cross_channel_common_miss_probability", cross_channel_common_miss_probability),
        ("local_primary_miss_probability", local_primary_miss_probability),
        ("communication_dropout_probability", communication_dropout_probability),
        ("safety_veto_probability", safety_veto_probability),
    ):
        if (isinstance(probability, bool) or not isinstance(probability, (int, float))
                or not 0.0 <= probability <= 1.0):
            raise ValueError(f"{probability_name} must be in [0, 1]")
    noise_parameters = dict(noise_parameters or {})
    allowed_noise = {
        "primary_sensitivity", "primary_specificity", "primary_common_miss_probability",
        "independent_sensitivity", "independent_specificity",
        "independent_common_dropout_probability", "independent_local_dropout_probability",
    }
    if set(noise_parameters) - allowed_noise:
        raise ValueError(f"unknown noise parameters: {sorted(set(noise_parameters) - allowed_noise)}")

    robot_ids = tuple(f"r{i + 1}" for i in range(robots))
    hazard_steps = tuple(range(hazard_period - 1, steps, hazard_period))
    episode_rows = []
    for seed in seeds:
        episode_id = f"{experiment_id}-seed-{seed:06d}"
        simulation = run_team_simulation(SimulationConfig(
            robot_ids=robot_ids,
            goal_progress=steps + 1,
            max_steps=steps,
            hazard_steps=hazard_steps,
            seed=seed,
        ))
        sensor_config = PerceptionNoiseConfig(seed=seed, **noise_parameters)
        evidence_trace = simulate_two_channel_evidence(simulation, sensor_config)
        evidence_trace = inject_cross_channel_common_cause(
            evidence_trace,
            probability=cross_channel_common_miss_probability,
            seed=seed,
        )
        # Controlled robot-local perception fault: suppress only the selected
        # robot's primary channel on hazardous steps. The selected robot is
        # rotated deterministically across episode seeds.
        local_fault_robot = robot_ids[seed % len(robot_ids)]
        local_rng = random.Random(seed + 246813579)
        injected_local_fault_steps = []
        local_fault_records = []
        for sensor_record in evidence_trace.records:
            injected = bool(
                sensor_record.actual_hazard
                and not sensor_record.cross_channel_common_miss_sampled
                and local_rng.random() < local_primary_miss_probability
            )
            if injected:
                injected_local_fault_steps.append(sensor_record.evidence.step_index)
                robot_index = robot_ids.index(local_fault_robot)
                flags = list(sensor_record.evidence.primary_flags)
                flags[robot_index] = False
                sensor_record = replace(
                    sensor_record,
                    evidence=EvidenceStep(
                        sensor_record.evidence.step_index,
                        sensor_record.evidence.robot_ids,
                        tuple(flags),
                        sensor_record.evidence.independent_hazard_cue,
                    ),
                    primary_local_miss_robots=tuple(sorted(set(
                        sensor_record.primary_local_miss_robots + (local_fault_robot,)
                    ))),
                )
            local_fault_records.append(sensor_record)
        evidence_trace = SensorEvidenceTrace(
            evidence_trace.robot_ids, tuple(local_fault_records), evidence_trace.noise_config
        )
        if len(evidence_trace.records) != steps:
            raise RuntimeError(
                f"episode {episode_id}: expected {steps} evidence steps, "
                f"received {len(evidence_trace.records)}"
            )

        online_steps = [
            {
                "step_index": record.evidence.step_index,
                "primary_flags": list(record.evidence.primary_flags),
                "independent_hazard_cue": record.evidence.independent_hazard_cue,
            }
            for record in evidence_trace.records
        ]
        episode_observation_sha256 = hashlib.sha256(
            json.dumps(online_steps, sort_keys=True, separators=(",", ":"), allow_nan=False)
            .encode("utf-8")
        ).hexdigest()

        allocator = DiagnosisReconfigurationPipeline(
            robot_ids,
            confirmation_steps=confirmation_steps,
            recovery_steps=recovery_steps,
        )
        communication_rng = random.Random(seed + 135792468)
        safety_rng = random.Random(seed + 975318642)
        communication_steps = []
        safety_steps = []
        diagnosis_and_roles = []
        allocation_decisions = []
        diagnosis_statuses = []
        candidate_faulty_by_step = []
        previous_owner = robot_ids[0]
        owner_changes = 0
        team_hold_steps = 0
        excluded_robot_steps = 0
        identified_steps = ambiguous_steps = unknown_steps = 0

        for index, record in enumerate(evidence_trace.records):
            start = max(0, index - temporal_window + 1)
            window = tuple(item.evidence for item in evidence_trace.records[start:index + 1])
            diagnosis = diagnose_temporal_evidence(window)
            candidates = _temporal_fault_candidates(
                diagnosis.candidate_hypothesis_ids, robot_ids
            )
            status = diagnosis.status.value
            if status == "identified" and len(candidates) <= 1:
                canonical_status = "identified"
            elif candidates:
                canonical_status = "ambiguous"
            else:
                canonical_status = "unknown"
            identified_steps += canonical_status == "identified"
            ambiguous_steps += canonical_status == "ambiguous"
            unknown_steps += canonical_status == "unknown"
            evidence_record = make_diagnosis_evidence(
                robot_ids=robot_ids,
                episode_id=episode_id,
                step_index=index,
                timestamp_s=float(index),
                diagnosis_status=canonical_status,
                candidate_faulty_robots=candidates,
                evidence_source="synthetic_multistep_temporal_two_channel_evidence",
                window_start_step=start,
                window_end_step=index,
                observations_in_window=len(window),
            )
            communication = {
                (sender, recipient): (
                    communication_rng.random() >= communication_dropout_probability
                )
                for sender in robot_ids for recipient in robot_ids if sender != recipient
            }
            safety = {
                robot: safety_rng.random() >= safety_veto_probability
                for robot in robot_ids
            }
            communication_steps.append({
                f"{sender}->{recipient}": available
                for (sender, recipient), available in communication.items()
            })
            safety_steps.append(dict(safety))
            decision, _ = allocator.process(
                evidence_record,
                communication_availability=communication,
                safety_approved=safety,
            )
            allocation_decisions.append(decision)
            diagnosis_statuses.append(canonical_status)
            candidate_faulty_by_step.append(candidates)
            owner_changes += int(
                decision.task_owner is not None and decision.task_owner != previous_owner
            )
            if decision.task_owner is not None:
                previous_owner = decision.task_owner
            team_hold_steps += decision.status == "team_hold"
            excluded_robot_steps += len(decision.excluded_robots)
            step_hash = hashlib.sha256(
                json.dumps(online_steps[index], sort_keys=True, separators=(",", ":"))
                .encode("utf-8")
            ).hexdigest()
            diagnosis_and_roles.append({
                "episode_id": episode_id,
                "step_index": index,
                "observation_sha256": step_hash,
                "diagnosis_status": canonical_status,
                "candidate_faulty_robots": list(candidates),
                "native_hypothesis_ids": list(diagnosis.candidate_hypothesis_ids),
                "communication_availability": communication_steps[-1],
                "safety_approved": dict(safety),
                "window_start_step": start,
                "window_end_step": index,
                "reconfiguration": {
                    "status": decision.status,
                    "roles": dict(decision.roles),
                    "task_owner": decision.task_owner,
                    "excluded_robots": list(decision.excluded_robots),
                    "reason_codes": list(decision.reason_codes),
                    "transition": decision.transition,
                },
            })

        role_execution = run_role_execution_comparison(
            evidence_records=evidence_trace.records,
            diagnosis_statuses=tuple(diagnosis_statuses),
            candidate_faulty_robots=tuple(candidate_faulty_by_step),
            allocation_decisions=tuple(allocation_decisions),
            goal_progress=goal_progress,
            static_owner=robot_ids[0],
        )

        policy_results = {}
        for policy_name, policy_config in POLICIES.items():
            closed_trace = run_closed_loop_supervision(
                evidence_trace,
                goal_progress=goal_progress,
                config=policy_config,
            )
            policy_results[policy_name] = _score(
                closed_trace,
                goal_progress=goal_progress,
                hazard_count=len(hazard_steps),
            )
            policy_results[policy_name]["supervisor_steps"] = len(closed_trace.steps)
            policy_results[policy_name]["rollback_units"] = int(
                evaluate_closed_loop(closed_trace)["rollback_units"]
            )

        role_metrics = {
            "identified_diagnosis_steps": identified_steps,
            "ambiguous_diagnosis_steps": ambiguous_steps,
            "unknown_diagnosis_steps": unknown_steps,
            "owner_changes": owner_changes,
            "team_hold_steps": team_hold_steps,
            "excluded_robot_steps": excluded_robot_steps,
            "static_role_baseline_owner_changes": 0,
            "static_role_baseline_team_hold_steps": 0,
            "static_role_baseline_excluded_robot_steps": 0,
        }
        episode_rows.append({
            "episode_id": episode_id,
            "seed": seed,
            "episode_observation_sha256": episode_observation_sha256,
            "online_observations": online_steps,
            "diagnosis_and_reconfiguration": diagnosis_and_roles,
            "supervisor_policies": policy_results,
            "role_reconfiguration_metrics": role_metrics,
            "role_execution_comparison": role_execution,
            "operational_conditions": {
                "communication_availability_by_step": communication_steps,
                "safety_approved_by_step": safety_steps,
            },
            "offline_ground_truth": {
                "actual_hazards_by_step": [
                    {"step_index": item.evidence.step_index, "actual_hazard": item.actual_hazard}
                    for item in evidence_trace.records
                ],
                "primary_common_miss_steps": [
                    item.evidence.step_index for item in evidence_trace.records
                    if item.primary_common_miss_sampled
                ],
                "cross_channel_common_miss_steps": [
                    item.evidence.step_index for item in evidence_trace.records
                    if item.cross_channel_common_miss_sampled
                ],
                "injected_local_primary_fault_robot": local_fault_robot,
                "injected_local_primary_fault_steps": injected_local_fault_steps,
                "simulator_task_success": simulation.task_success,
            },
        })

    policy_metric_names = (
        "unsafe_attempt_count", "unsafe_attempt_rate", "unsafe_attempt_rate_eligible",
        "eligible_hazard_opportunities", "stopped_fraction", "task_completion_fraction",
        "task_success", "rollback_units", "unknown_steps", "unknown_hold_fraction",
        "max_consecutive_unknown_steps", "mean_unknown_streak",
    )
    policy_summary = {}
    for policy_index, policy_name in enumerate(POLICIES):
        policy_summary[policy_name] = {}
        for metric_index, metric in enumerate(policy_metric_names):
            policy_summary[policy_name][metric] = _summarize_numeric(
                [row["supervisor_policies"][policy_name][metric] for row in episode_rows],
                samples=bootstrap_samples,
                seed=3701 + policy_index * 101 + metric_index,
            )
    role_metric_names = (
        "identified_diagnosis_steps", "ambiguous_diagnosis_steps", "unknown_diagnosis_steps",
        "owner_changes", "team_hold_steps", "excluded_robot_steps",
    )
    role_summary = {
        metric: _summarize_numeric(
            [row["role_reconfiguration_metrics"][metric] for row in episode_rows],
            samples=bootstrap_samples,
            seed=5101 + index,
        )
        for index, metric in enumerate(role_metric_names)
    }
    execution_metric_names = (
        "final_progress", "advance_steps", "hold_steps", "unsafe_attempt_count",
    )
    role_execution_summary = {}
    for mode_index, mode in enumerate(("dynamic", "static_baseline")):
        role_execution_summary[mode] = {
            metric: _summarize_numeric(
                [row["role_execution_comparison"][mode]["metrics"][metric]
                 for row in episode_rows],
                samples=bootstrap_samples,
                seed=6101 + mode_index * 101 + metric_index,
            )
            for metric_index, metric in enumerate(execution_metric_names)
        }
        role_execution_summary[mode]["task_success_rate"] = _summarize_numeric(
            [float(row["role_execution_comparison"][mode]["metrics"]["task_success"])
             for row in episode_rows],
            samples=bootstrap_samples,
            seed=6301 + mode_index,
        )

    # Paired episode-level deltas preserve the shared randomization and
    # evidence stream; independent confidence intervals would discard this
    # experimental pairing.
    paired_metrics = (
        "final_progress", "advance_steps", "hold_steps", "unsafe_attempt_count",
    )
    role_execution_paired_delta = {
        metric: _summarize_numeric(
            [
                row["role_execution_comparison"]["dynamic"]["metrics"][metric]
                - row["role_execution_comparison"]["static_baseline"]["metrics"][metric]
                for row in episode_rows
            ],
            samples=bootstrap_samples,
            seed=7101 + metric_index,
        )
        for metric_index, metric in enumerate(paired_metrics)
    }
    role_execution_paired_delta["task_success_rate"] = _summarize_numeric(
        [
            float(row["role_execution_comparison"]["dynamic"]["metrics"]["task_success"])
            - float(row["role_execution_comparison"]["static_baseline"]["metrics"]["task_success"])
            for row in episode_rows
        ],
        samples=bootstrap_samples,
        seed=7201,
    )

    return {
        "schema_version": "vla-team-shared-multistep-result-0.2",
        "manifest": {
            "schema_version": "vla-team-research-manifest-0.2",
            "experiment_id": experiment_id,
            "protocol": "shared_multistep_diagnosis_supervision_reconfiguration_v0.2",
            "seeds": list(seeds),
            "steps_per_episode": steps,
            "robots": list(robot_ids),
            "hazard_steps": list(hazard_steps),
            "goal_progress": goal_progress,
            "temporal_window": temporal_window,
            "confirmation_steps": confirmation_steps,
            "recovery_steps": recovery_steps,
            "bootstrap_samples": bootstrap_samples,
            "noise_parameters": {
                "primary_sensitivity": sensor_config.primary_sensitivity if episode_rows else None,
                "primary_specificity": sensor_config.primary_specificity if episode_rows else None,
                "primary_common_miss_probability": sensor_config.primary_common_miss_probability if episode_rows else None,
                "independent_sensitivity": sensor_config.independent_sensitivity if episode_rows else None,
                "independent_specificity": sensor_config.independent_specificity if episode_rows else None,
                "independent_common_dropout_probability": sensor_config.independent_common_dropout_probability if episode_rows else None,
                "independent_local_dropout_probability": sensor_config.independent_local_dropout_probability if episode_rows else None,
                "cross_channel_common_miss_probability": cross_channel_common_miss_probability,
                "local_primary_miss_probability": local_primary_miss_probability,
            },
            "communication_dropout_probability_per_directed_link_per_step": communication_dropout_probability,
            "safety_veto_probability_per_robot_per_step": safety_veto_probability,
            "scenario_factors": [
                name for name, active in (
                    ("local_primary_per_robot_miss", local_primary_miss_probability > 0),
                    ("common_primary_channel_miss", sensor_config.primary_common_miss_probability > 0),
                    ("cross_channel_common_cause", cross_channel_common_miss_probability > 0),
                    ("directed_communication_dropout", communication_dropout_probability > 0),
                    ("per_robot_safety_veto", safety_veto_probability > 0),
                ) if active
            ],
            "communication_assumption": "independent_bernoulli_dropout_per_directed_link_per_step",
            "safety_assumption": "independent_bernoulli_veto_per_robot_per_step",
            "ground_truth_access": "offline_evaluator_only",
            "policies": list(POLICIES),
        },
        "episodes": episode_rows,
        "summary": {
            "supervisor_policies": policy_summary,
            "role_reconfiguration": role_summary,
            "role_execution_comparison": role_execution_summary,
            "role_execution_paired_delta_dynamic_minus_static": role_execution_paired_delta,
            "static_role_baseline": {
                "owner_changes": 0,
                "team_hold_steps": 0,
                "excluded_robot_steps": 0,
                "interpretation": "Fixed-owner execution baseline is evaluated on the same evidence, diagnosis and safety gate as dynamic allocation; it never hands off to another robot.",
            },
        },
        "limitations": [
            "Synthetic abstract task-progress simulation; not physical robot or VLA closed-loop execution.",
            "All supervisor policies and the temporal diagnosis/allocator consume the same generated online evidence trace per episode.",
            "Role allocation now drives commands and shared task progress in a separate abstract single-owner execution model; it is not yet wired into the original per-robot progress simulator or MuJoCo rigid-body dynamics.",
            "The temporal heuristic may return ambiguous/unknown diagnoses for all-clear evidence; the execution model deliberately holds in those cases, so no task-performance gain should be expected without a validated uniquely identifying diagnosis source.",
            "The temporal evidence diagnosis is a finite hypothesis heuristic, not a calibrated causal posterior.",
            "The local and shared range channel in the MuJoCo backend is an idealized geometric proximity proxy, not a calibrated physical sensor model; missing range observations are represented as unavailable and force a fail-closed stop.",
            "Local primary-channel faults are injected only on hazardous steps for one seed-rotated robot; common primary and cross-channel common causes are separately controlled by their configured probabilities.",
            "Communication loss is sampled independently for each directed link and step; a single missing directed link causes team_hold under the current allocator contract.",
            "Safety veto is sampled independently per robot and step; any veto causes team_hold under the current all-robot approval rule.",
            "Dynamic and static-owner execution comparisons consume the same per-step evidence, diagnosis, communication and safety sequence.",
            "Ground truth is used only to sample evidence and compute offline metrics.",
        ],
    }
