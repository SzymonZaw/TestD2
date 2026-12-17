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
