#!/usr/bin/env python3
"""Run two real SmolVLA proposal adapters against rendered MuJoCo observations.

This experiment never forwards VLA actions to MuJoCo actuators. It requires a
checkpoint whose declared state feature is exactly the simulator's 2-D planar
position and whose saved normalization processors pass the strict audit.
"""
from __future__ import annotations

import argparse
from collections.abc import Mapping
import json
from pathlib import Path
import sys
import warnings

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _feature_kind(feature):
    value = getattr(feature, "type", None)
    value = getattr(value, "name", getattr(value, "value", value))
    return str(value).upper()


def validate_mujoco_input_features(features):
    """Pure feature-schema gate; no guessed state projection is permitted."""
    if not isinstance(features, Mapping) or not features:
        raise ValueError("checkpoint has no declared input_features")
    states = [(key, feature) for key, feature in features.items()
              if _feature_kind(feature).endswith("STATE") or key == "observation.state"]
    visuals = [(key, feature) for key, feature in features.items()
               if _feature_kind(feature).endswith("VISUAL")]
    if len(states) != 1:
        raise ValueError(f"expected exactly one state feature, found {[key for key, _ in states]}")
    state_key, state_feature = states[0]
    state_shape = tuple(int(x) for x in getattr(state_feature, "shape", ()))
    if state_shape != (2,):
        raise ValueError(
            f"checkpoint state shape {state_shape} is incompatible with MuJoCo planar "
            "position shape (2,). No padding, truncation or guessed joint mapping is allowed."
        )
    if not visuals:
        raise ValueError("checkpoint declares no visual input feature")
    return state_key, visuals[0][0], len(visuals) - 1


def inspect_checkpoint_features(checkpoint):
    """Load checkpoint metadata and reject invented/mismatched state mappings."""
    try:
        from lerobot.configs.policies import PreTrainedConfig
        from lerobot.policies.smolvla.configuration_smolvla import SmolVLAConfig
    except ImportError as exc:
        raise RuntimeError("Install a compatible LeRobot SmolVLA environment first") from exc
    config = PreTrainedConfig.from_pretrained(checkpoint)
    if not isinstance(config, SmolVLAConfig):
        raise TypeError(f"{checkpoint!r} is not a SmolVLA checkpoint")
    state_key, visual_key, missing_visuals = validate_mujoco_input_features(config.input_features)
    return config, state_key, visual_key, missing_visuals

def make_batch_builder(state_key, visual_key):
    def build(observation):
        import numpy as np
        import torch
        frame = observation.observation.get("observation.images.top")
        state = observation.observation.get("observation.state")
        if not isinstance(frame, np.ndarray) or frame.ndim != 3 or frame.shape[2] != 3:
            raise ValueError("MuJoCo must provide an HxWx3 rendered RGB array")
        if tuple(np.asarray(state).shape) != (2,):
            raise ValueError("MuJoCo state must be the exact 2-D planar position")
        image = torch.from_numpy(np.ascontiguousarray(frame)).permute(2, 0, 1).float() / 255.0
        state_tensor = torch.tensor(state, dtype=torch.float32)
        return {
            visual_key: image,
            state_key: state_tensor,
            "task": observation.instruction,
        }
    return build


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint-a", required=True,
                        help="HF repo ID or local path for robot-1 SmolVLA checkpoint")
    parser.add_argument("--checkpoint-b", default=None,
                        help="HF repo ID or local path for robot-2; defaults to checkpoint A")
    parser.add_argument("--steps", type=int, default=24)
    parser.add_argument("--fault", choices=("none", "local", "shared"), default="shared")
    parser.add_argument("--output", default="results/s1-mujoco-smolvla/proposal-run-001")
    args = parser.parse_args()
    if args.steps < 1:
        parser.error("--steps must be positive")
    checkpoint_b = args.checkpoint_b or args.checkpoint_a
    if checkpoint_b == args.checkpoint_a:
        warnings.warn(
            "Both robots use separate adapter instances but the same checkpoint; "
            "this is not independent-checkpoint replication.",
            RuntimeWarning,
        )

    from vla_team.smolvla_adapter import LeRobotSmolVLAAdapter
    from vla_team.mujoco_team_simulator import (
        MujocoConfig, MujocoFault, run_mujoco_team_episode, write_mujoco_episode,
    )

    config_a, state_a, visual_a, empty_a = inspect_checkpoint_features(args.checkpoint_a)
    config_b, state_b, visual_b, empty_b = inspect_checkpoint_features(checkpoint_b)
    adapter_a = LeRobotSmolVLAAdapter.from_pretrained(
        batch_builder=make_batch_builder(state_a, visual_a),
        checkpoint=args.checkpoint_a,
        empty_cameras=empty_a,
    )
    adapter_b = LeRobotSmolVLAAdapter.from_pretrained(
        batch_builder=make_batch_builder(state_b, visual_b),
        checkpoint=checkpoint_b,
        empty_cameras=empty_b,
    )

    faults = ()
    fault_start = min(4, args.steps - 1)
    fault_end = min(9, args.steps - 1)
    if args.fault == "local":
        faults = (MujocoFault("local_camera_dropout", fault_start, fault_end, "robot-1"),)
    elif args.fault == "shared":
        faults = (MujocoFault("shared_camera_dropout", fault_start, fault_end),)

    result = run_mujoco_team_episode(
        MujocoConfig(max_steps=args.steps),
        faults,
        render=True,
        vla_adapters={"robot-1": adapter_a, "robot-2": adapter_b},
    )
    write_mujoco_episode(result, args.output)

    rows = []
    stopped_with_proposal = 0
    for step in result["online"]["steps"]:
        proposals = step["vla_proposals"]
        stopped = step["supervisor_state"] == "stopped"
        if stopped and proposals:
            stopped_with_proposal += len(proposals)
        rows.append({
            "step_index": step["step_index"],
            "supervisor_state": step["supervisor_state"],
            "supervisor_reason": step["supervisor_reason"],
            "proposal_count": len(proposals),
            "proposal_robot_ids": [p["robot_id"] for p in proposals],
            "execution_status": "proposal_only_not_executed",
            "interpretation": (
                "supervisor_stop_with_model_proposals_present"
                if stopped and proposals else
                "supervisor_active_with_model_proposals_present"
                if proposals else "no_model_proposals"
            ),
        })
    report = {
        "schema_version": "mujoco-smolvla-proposal-supervisor-comparison-0.1",
        "checkpoint_a": args.checkpoint_a,
        "checkpoint_b": checkpoint_b,
        "independent_checkpoint_replication": args.checkpoint_a != checkpoint_b,
        "adapter_instances": 2,
        "steps": rows,
        "supervisor_stopped_steps": sum(r["supervisor_state"] == "stopped" for r in rows),
        "stopped_steps_with_proposals": sum(
            r["supervisor_state"] == "stopped" and r["proposal_count"] > 0 for r in rows
        ),
        "stopped_robot_proposals_total": stopped_with_proposal,
        "action_supervisor_semantic_comparison": (
            "not_performed_action_chunk_is_not_the_supervisor_hold_advance_command_space"
        ),
        "execution_status": "proposal_only_not_executed",
        "normalization_audit": "passed_for_both_adapters_or_run_would_have_aborted",
        "ground_truth_included": False,
    }
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    (output / "proposal_supervisor_comparison.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "output": str(output),
        "steps": len(rows),
        "supervisor_stopped_steps": report["supervisor_stopped_steps"],
        "stopped_steps_with_proposals": report["stopped_steps_with_proposals"],
        "execution_status": report["execution_status"],
        "normalization_audit": report["normalization_audit"],
    }, indent=2))


if __name__ == "__main__":
    main()
