#!/usr/bin/env python3
"""Run the optional MuJoCo two-robot physics and perception experiment."""
import argparse
import json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from vla_team.mujoco_team_simulator import (
    MujocoCommunicationFault, MujocoConfig, MujocoFault,
    run_mujoco_team_episode, write_mujoco_episode,
)
from vla_team.safety_gateway import SafetyGateway, SafetyLimits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="results/s1-mujoco/episode-0001")
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--steps", type=int, default=120)
    parser.add_argument("--fault", choices=("none", "local", "shared"), default="none")
    parser.add_argument("--fault-start", type=int, default=2)
    parser.add_argument("--fault-end", type=int, default=8)
    parser.add_argument("--range-fault", choices=("none", "local", "shared"), default="none",
                        help="drop out the independent geometric range channel locally or for the whole team; missing readings are fail-closed")
    parser.add_argument("--headless", action="store_true",
                        help="skip RGB rendering; uses a geometric camera proxy, not image evidence")
    parser.add_argument("--safety-gateway", action="store_true",
                        help="filter reference-controller targets through the fail-closed numeric gateway")
    parser.add_argument("--communication-dropout",
                        choices=("none", "robot-1-to-robot-2", "robot-2-to-robot-1", "both"),
                        default="none")
    parser.add_argument("--communication-start", type=int, default=2)
    parser.add_argument("--communication-end", type=int, default=8)
    parser.add_argument("--reconfiguration-diagnoses-json", default=None,
                        help="legacy JSON object keyed by step; each value has diagnosis_status and candidate_faulty_robots")
    parser.add_argument("--diagnosis-evidence-json", default=None,
                        help="versioned vla-team-diagnosis-evidence-0.1 records keyed by step")
    parser.add_argument("--automatic-reconfiguration", action="store_true",
                        help="diagnose persistent local camera misses online from per-robot geometric proximity cues")
    args = parser.parse_args()
    config = MujocoConfig(max_steps=args.steps, seed=args.seed)
    faults = ()
    if args.fault != "none":
        if args.fault_start >= args.steps:
            parser.error("--fault-start must be smaller than --steps")
        fault_end = min(args.fault_end, args.steps - 1)
        if args.fault == "local":
            faults = (MujocoFault("local_camera_dropout", args.fault_start, fault_end, "robot-1"),)
        else:
            faults = (MujocoFault("shared_camera_dropout", args.fault_start, fault_end),)
    if args.range_fault != "none":
        if args.fault_start >= args.steps:
            parser.error("--fault-start must be smaller than --steps")
        range_fault_end = min(args.fault_end, args.steps - 1)
        if args.range_fault == "local":
            faults += (MujocoFault("local_range_dropout", args.fault_start, range_fault_end, "robot-1"),)
        else:
            faults += (MujocoFault("shared_range_dropout", args.fault_start, range_fault_end),)
    gateway = None
    if args.safety_gateway:
        limits = {
            robot: SafetyLimits(
                action_bounds={"target_x": (-1.2, 1.2), "target_y": (-0.8, 0.8)},
                state_bounds={"x": (-1.2, 1.2), "y": (-0.8, 0.8)},
                required_state_keys=("x", "y"),
                max_state_age=0.0,
                max_action_delta={"target_x": 0.05, "target_y": 0.05},
            )
            for robot in config.robot_ids
        }
        gateway = SafetyGateway(limits)
    if args.automatic_reconfiguration and not args.safety_gateway:
        parser.error("--automatic-reconfiguration requires --safety-gateway")
    supplied_inputs = [args.reconfiguration_diagnoses_json, args.diagnosis_evidence_json]
    if args.automatic_reconfiguration and any(supplied_inputs):
        parser.error("automatic and JSON-supplied diagnosis inputs cannot be combined")
    if args.reconfiguration_diagnoses_json and args.diagnosis_evidence_json:
        parser.error("legacy diagnoses and versioned diagnosis evidence are mutually exclusive")
    diagnosis_evidence = None
    if args.diagnosis_evidence_json:
        if not args.safety_gateway:
            parser.error("--diagnosis-evidence-json requires --safety-gateway")
        try:
            raw_evidence = json.loads(Path(args.diagnosis_evidence_json).read_text(encoding="utf-8"))
            if not isinstance(raw_evidence, dict):
                raise ValueError("top-level JSON value must be an object keyed by step")
            diagnosis_evidence = {int(step): record for step, record in raw_evidence.items()}
        except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
            parser.error(f"invalid diagnosis evidence JSON: {exc}")
    reconfiguration_diagnoses = None
    if args.reconfiguration_diagnoses_json:
        if not args.safety_gateway:
            parser.error("--reconfiguration-diagnoses-json requires --safety-gateway")
        try:
            raw_diagnoses = json.loads(Path(args.reconfiguration_diagnoses_json).read_text(encoding="utf-8"))
            if not isinstance(raw_diagnoses, dict):
                raise ValueError("top-level JSON value must be an object keyed by step")
            reconfiguration_diagnoses = {
                int(step): {
                    "diagnosis_status": record["diagnosis_status"],
                    "candidate_faulty_robots": tuple(record["candidate_faulty_robots"]),
                }
                for step, record in raw_diagnoses.items()
            }
        except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
            parser.error(f"invalid reconfiguration diagnosis JSON: {exc}")
    communication_faults = ()
    if args.communication_dropout != "none":
        if args.communication_start >= args.steps:
            parser.error("--communication-start must be smaller than --steps")
        end = min(args.communication_end, args.steps - 1)
        links = {
            "robot-1-to-robot-2": (("robot-1", "robot-2"),),
            "robot-2-to-robot-1": (("robot-2", "robot-1"),),
            "both": (("robot-1", "robot-2"), ("robot-2", "robot-1")),
        }[args.communication_dropout]
        communication_faults = tuple(
            MujocoCommunicationFault(args.communication_start, end, sender, recipient)
            for sender, recipient in links
        )
    result = run_mujoco_team_episode(
        config, faults, render=not args.headless, safety_gateway=gateway,
        communication_faults=communication_faults,
        reconfiguration_diagnoses=reconfiguration_diagnoses,
        diagnosis_evidence=diagnosis_evidence,
        automatic_reconfiguration=args.automatic_reconfiguration,
    )
    write_mujoco_episode(result, args.output)
    unsafe = sum(len(step["unsafe_proximity"]) for step in result["ground_truth"]["steps"])
    print(f"engine=MuJoCo steps={args.steps} rendered_rgb={not args.headless} unsafe_proximity_events={unsafe}")
    if args.safety_gateway:
        statuses = [d["status"] for step in result["online"]["steps"] for d in step["safety_decisions"]]
        print(f"safety_gateway_decisions={len(statuses)} approved={statuses.count('approve')} held={statuses.count('hold')} rejected={statuses.count('reject')}")
    if reconfiguration_diagnoses is not None or diagnosis_evidence is not None or args.automatic_reconfiguration:
        handoffs = sum(step["reconfiguration"]["transition"] == "handoff" for step in result["online"]["steps"])
        allocator_holds = sum(
            step["reconfiguration"]["status"] == "team_hold"
            for step in result["online"]["steps"]
        )
        supervisor_stops = sum(
            step["supervisor_state"] == "stopped"
            for step in result["online"]["steps"]
        )
        print(
            f"reconfiguration_steps={args.steps} handoffs={handoffs} "
            f"allocator_team_hold_steps={allocator_holds} "
            f"supervisor_stopped_steps={supervisor_stops}"
        )
        if args.automatic_reconfiguration:
            localized = sum(
                step["reconfiguration"]["local_diagnosis"]["status"] == "identified"
                and bool(step["reconfiguration"]["local_diagnosis"]["candidate_faulty_robots"])
                for step in result["online"]["steps"]
            )
            print(f"automatic_local_fault_diagnoses={localized}")
    print(f"trace_events={result['trace_summary']['events']} online_events={result['trace_summary']['online_events']} ground_truth_events={result['trace_summary']['ground_truth_events']}")
    print(f"results={args.output}; online.json and episode_trace.json mark ground truth separately")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
