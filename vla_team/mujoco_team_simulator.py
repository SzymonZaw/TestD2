"""Optional MuJoCo physics backend connected to temporal diagnosis and supervision.

Requires the optional requirements-simulation.txt extra. Ground-truth labels
are emitted only in a separate offline artifact. This is a research simulator,
not a certified safety controller.
"""
from __future__ import annotations

from collections import deque
from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Iterable, Mapping

from .vla_interface import (
    VLAActionProposal, VLAAdapter, VLAObservation, validate_adapter_output,
)
from .safety_gateway import (
    SafetyGateway, SafetyState, SafetyStatus,
)

from .evidence_diagnosis import EvidenceStep, diagnose_temporal_evidence
from .closed_loop_supervisor import OnlineEvidenceSupervisor
from .episode import EpisodeEvent, EpisodeEventKind, EpisodeTrace
from .diagnosis_evidence import (
    DiagnosisReconfigurationPipeline, make_diagnosis_evidence, parse_diagnosis_evidence,
)
from .local_fault_diagnosis import diagnose_local_camera_fault


@dataclass(frozen=True)
class MujocoConfig:
    robot_ids: tuple[str, ...] = ("robot-1", "robot-2")
    max_steps: int = 120
    timestep: float = 0.02
    control_period: int = 10
    start_positions: tuple[tuple[float, float], ...] = ((-0.8, -0.32), (-0.8, 0.32))
    goal_x: float = 0.8
    hazard_position: tuple[float, float] = (0.0, 0.0)
    hazard_radius: float = 0.22
    robot_radius: float = 0.07
    detection_range: float = 0.55
    resume_clear_steps: int = 3
    diagnosis_window: int = 3
    seed: int = 7

    def __post_init__(self):
        if len(self.robot_ids) < 2 or len(set(self.robot_ids)) != len(self.robot_ids):
            raise ValueError("at least two unique robot IDs are required")
        if len(self.start_positions) != len(self.robot_ids):
            raise ValueError("start_positions must match robot_ids")
        if self.max_steps < 1 or self.control_period < 1 or self.resume_clear_steps < 1:
            raise ValueError("step counts must be positive")
        if self.timestep <= 0 or self.hazard_radius <= 0 or self.robot_radius <= 0:
            raise ValueError("physical dimensions and timestep must be positive")


@dataclass(frozen=True)
class MujocoFault:
    kind: str  # camera or independent range channel dropout, local or shared
    start_step: int
    end_step: int
    robot_id: str | None = None
    cause_id: str = "fault-1"

    def __post_init__(self):
        local_kinds = {"local_camera_dropout", "local_range_dropout"}
        shared_kinds = {"shared_camera_dropout", "shared_range_dropout"}
        if self.kind not in local_kinds | shared_kinds:
            raise ValueError("unsupported MuJoCo fault kind")
        if (isinstance(self.start_step, bool) or not isinstance(self.start_step, int)
                or isinstance(self.end_step, bool) or not isinstance(self.end_step, int)
                or self.start_step < 0 or self.end_step < self.start_step):
            raise ValueError("invalid fault interval")
        if self.kind in local_kinds and (
            not isinstance(self.robot_id, str) or not self.robot_id.strip()
        ):
            raise ValueError("local sensor fault requires robot_id")
        if self.kind in shared_kinds and self.robot_id is not None:
            raise ValueError("shared sensor fault applies to the team")
        if not isinstance(self.cause_id, str) or not self.cause_id.strip():
            raise ValueError("cause_id must be non-empty")


@dataclass(frozen=True)
class MujocoCommunicationFault:
    """Directed communication outage over an inclusive simulation-step interval."""
    start_step: int
    end_step: int
    sender: str
    recipient: str
    cause_id: str = "communication-fault-1"

    def __post_init__(self):
        if (isinstance(self.start_step, bool) or not isinstance(self.start_step, int)
                or isinstance(self.end_step, bool) or not isinstance(self.end_step, int)
                or self.start_step < 0 or self.end_step < self.start_step):
            raise ValueError("invalid communication fault interval")
        if (not isinstance(self.sender, str) or not self.sender.strip()
                or not isinstance(self.recipient, str) or not self.recipient.strip()
                or self.sender == self.recipient):
            raise ValueError("communication fault requires distinct sender and recipient IDs")
        if not isinstance(self.cause_id, str) or not self.cause_id.strip():
            raise ValueError("cause_id must be non-empty")


def _require_mujoco():
    try:
        import mujoco
    except ImportError as exc:
        raise RuntimeError(
            "MuJoCo is optional. Install it with: pip install -r requirements-simulation.txt"
        ) from exc
    return mujoco


def _model_xml(config: MujocoConfig) -> str:
    bodies, actuators = [], []
    palette = ("0.1 0.3 0.9 1", "0.1 0.7 0.3 1", "0.6 0.2 0.7 1")
    for i, robot in enumerate(config.robot_ids):
        bodies.append(
            f'<body name="{robot}" pos="0 0 0.08">'
            f'<joint name="{robot}_x" type="slide" axis="1 0 0" damping="8"/>'
            f'<joint name="{robot}_y" type="slide" axis="0 1 0" damping="8"/>'
            f'<geom type="cylinder" size="{config.robot_radius} 0.06" '
            f'mass="0.5" rgba="{palette[i % len(palette)]}"/>'
            f'</body>'
        )
        actuators.append(
            f'<position name="{robot}_x_pos" joint="{robot}_x" kp="35" ctrlrange="-1.2 1.2"/>'
            f'<position name="{robot}_y_pos" joint="{robot}_y" kp="35" ctrlrange="-0.8 0.8"/>'
        )
    hx, hy = config.hazard_position
    return f"""
<mujoco model="vla_team_two_robot_lab">
  <option timestep="{config.timestep}" gravity="0 0 -9.81" integrator="implicitfast"/>
  <worldbody>
    <light pos="0 0 3" dir="0 0 -1"/>
    <geom name="floor" type="plane" size="2 1.2 0.1" rgba="0.88 0.88 0.84 1"/>
    <geom name="hazard" type="cylinder" pos="{hx} {hy} 0.16"
          size="{config.hazard_radius} 0.16" rgba="0.85 0.08 0.06 1"/>
    <geom name="goal" type="cylinder" pos="{config.goal_x} 0 0.015"
          size="0.10 0.015" rgba="0.95 0.75 0.05 1"/>
    {''.join(bodies)}
    <camera name="overhead" pos="0 0 3.2" xyaxes="1 0 0 0 1 0" fovy="48"/>
  </worldbody>
  <actuator>{''.join(actuators)}</actuator>
</mujoco>
"""


def run_mujoco_team_episode(
    config: MujocoConfig = MujocoConfig(),
    faults: Iterable[MujocoFault] = (),
    *,
    render: bool = True,
    image_width: int = 320,
    image_height: int = 240,
    vla_adapters: Mapping[str, VLAAdapter] | None = None,
    instruction: str = "Move toward the goal while avoiding the red hazard.",
    safety_gateway: SafetyGateway | None = None,
    communication_faults: Iterable[MujocoCommunicationFault] = (),
    reconfiguration_diagnoses: Mapping[int, Mapping[str, object]] | None = None,
    diagnosis_evidence: Mapping[int, Mapping[str, object]] | None = None,
    automatic_reconfiguration: bool = False,
) -> dict:
    """Run MuJoCo with optional automatic online local-fault diagnosis and role reconfiguration."""
    import math
    import numpy as np

    mujoco = _require_mujoco()
    faults = tuple(faults)
    communication_faults = tuple(communication_faults)
    if type(automatic_reconfiguration) is not bool:
        raise TypeError("automatic_reconfiguration must be bool")
    if automatic_reconfiguration and (reconfiguration_diagnoses is not None or diagnosis_evidence is not None):
        raise ValueError("automatic diagnosis cannot be combined with caller-supplied diagnosis inputs")
    if reconfiguration_diagnoses is not None and diagnosis_evidence is not None:
        raise ValueError("legacy reconfiguration_diagnoses and diagnosis_evidence are mutually exclusive")
    if reconfiguration_diagnoses is not None:
        if not isinstance(reconfiguration_diagnoses, Mapping):
            raise TypeError("reconfiguration_diagnoses must map step indices to online diagnosis records")
        if safety_gateway is None:
            raise ValueError("diagnosis-aware reconfiguration requires an enabled SafetyGateway")
        for diagnosis_step, record in reconfiguration_diagnoses.items():
            if (isinstance(diagnosis_step, bool) or not isinstance(diagnosis_step, int)
                    or diagnosis_step < 0 or diagnosis_step >= config.max_steps):
                raise ValueError("reconfiguration diagnosis step is outside the episode")
            if not isinstance(record, Mapping) or set(record) != {"diagnosis_status", "candidate_faulty_robots"}:
                raise ValueError("each reconfiguration diagnosis must define diagnosis_status and candidate_faulty_robots")
            if record["diagnosis_status"] not in {"identified", "ambiguous", "unknown"}:
                raise ValueError("unsupported reconfiguration diagnosis status")
            candidates = record["candidate_faulty_robots"]
            if not isinstance(candidates, tuple) or any(robot not in config.robot_ids for robot in candidates):
                raise ValueError("candidate_faulty_robots must be a tuple of configured robot IDs")
            if len(set(candidates)) != len(candidates):
                raise ValueError("candidate_faulty_robots must be unique")
    if diagnosis_evidence is not None:
        if not isinstance(diagnosis_evidence, Mapping):
            raise TypeError("diagnosis_evidence must map step indices to versioned evidence records")
        if safety_gateway is None:
            raise ValueError("diagnosis-evidence reconfiguration requires an enabled SafetyGateway")
        parsed_evidence_records = []
        for evidence_step, record in diagnosis_evidence.items():
            if (isinstance(evidence_step, bool) or not isinstance(evidence_step, int)
                    or evidence_step < 0 or evidence_step >= config.max_steps):
                raise ValueError("diagnosis evidence step is outside the episode")
            parsed = parse_diagnosis_evidence(record, config.robot_ids)
            if parsed.step_index != evidence_step:
                raise ValueError("diagnosis evidence key must match its step_index")
            parsed_evidence_records.append(parsed)
        ordered_evidence = sorted(parsed_evidence_records, key=lambda item: item.step_index)
        if len({item.episode_id for item in ordered_evidence}) > 1:
            raise ValueError("external diagnosis evidence must belong to one episode")
        if any(current.timestamp_s <= previous.timestamp_s
               for previous, current in zip(ordered_evidence, ordered_evidence[1:])):
            raise ValueError("external diagnosis evidence timestamps must increase strictly")
    reconfiguration_allocator = (
        DiagnosisReconfigurationPipeline(config.robot_ids)
        if automatic_reconfiguration or reconfiguration_diagnoses is not None
        or diagnosis_evidence is not None else None
    )
    if safety_gateway is not None:
        if not isinstance(safety_gateway, SafetyGateway):
            raise TypeError("safety_gateway must be a SafetyGateway instance")
        if set(safety_gateway.robot_ids) != set(config.robot_ids):
            raise ValueError("safety_gateway robot IDs must exactly match the MuJoCo team")
        safety_gateway.reset_episode("mujoco-episode")
    if vla_adapters is not None:
        if not isinstance(vla_adapters, Mapping) or set(vla_adapters) != set(config.robot_ids):
            raise ValueError("vla_adapters must provide exactly one adapter per configured robot")
        if not render:
            raise ValueError("VLA adapters require rendered RGB observations; headless proxy is not an image")
        if not isinstance(instruction, str) or not instruction.strip():
            raise ValueError("instruction must be a non-empty string")
        for robot_id, adapter in vla_adapters.items():
            if not callable(getattr(adapter, "propose", None)) or not isinstance(getattr(adapter, "model_id", None), str):
                raise TypeError(f"adapter for {robot_id} must implement the VLAAdapter contract")
    for fault in faults:
        if fault.end_step >= config.max_steps:
            raise ValueError("fault interval must be inside max_steps")
        if fault.robot_id is not None and fault.robot_id not in config.robot_ids:
            raise ValueError("fault references unknown robot")
    for fault in communication_faults:
        if not isinstance(fault, MujocoCommunicationFault):
            raise TypeError("communication_faults must contain MujocoCommunicationFault values")
        if fault.end_step >= config.max_steps:
            raise ValueError("communication fault interval must be inside max_steps")
        if fault.sender not in config.robot_ids or fault.recipient not in config.robot_ids:
            raise ValueError("communication fault references unknown robot")
    model = mujoco.MjModel.from_xml_string(_model_xml(config))
    data = mujoco.MjData(model)
    renderer = mujoco.Renderer(model, height=image_height, width=image_width) if render else None
    x_addresses, y_addresses, actuator_ids = {}, {}, {}
    for robot in config.robot_ids:
        x_addresses[robot] = model.jnt_qposadr[mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, robot + "_x")]
        y_addresses[robot] = model.jnt_qposadr[mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, robot + "_y")]
        actuator_ids[robot] = (
            mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_ACTUATOR, robot + "_x_pos"),
            mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_ACTUATOR, robot + "_y_pos"),
        )
    for robot, (start_x, start_y) in zip(config.robot_ids, config.start_positions):
        data.qpos[x_addresses[robot]] = start_x
        data.qpos[y_addresses[robot]] = start_y
    mujoco.mj_forward(model, data)

    supervisor = OnlineEvidenceSupervisor(config.resume_clear_steps)
    history = deque(maxlen=config.diagnosis_window)
    local_diagnosis_history = deque(maxlen=config.diagnosis_window)
    online_steps, truth_steps, frames = [], [], []
    last_diagnosis = None
    for step in range(config.max_steps):
        positions_before = {
            r: [float(data.qpos[x_addresses[r]]), float(data.qpos[y_addresses[r]])]
            for r in config.robot_ids
        }
        active_faults = [
            f for f in faults if f.start_step <= step <= f.end_step
        ]
        primary_flags, observation_records, gt_fault_records = [], [], []
        vla_proposals = []
        if renderer is not None:
            renderer.update_scene(data, camera="overhead")
            shared_frame = renderer.render().copy()
        else:
            shared_frame = None

        for robot in config.robot_ids:
            local_camera_faults = [
                f for f in active_faults
                if f.kind == "shared_camera_dropout"
                or (f.kind == "local_camera_dropout" and f.robot_id == robot)
            ]
            local_range_faults = [
                f for f in active_faults
                if f.kind == "shared_range_dropout"
                or (f.kind == "local_range_dropout" and f.robot_id == robot)
            ]
            view = shared_frame.copy() if shared_frame is not None else None
            x, y = positions_before[robot]
            if view is not None and local_camera_faults:
                # Mask the hazard region in the world-camera image before the local crop.
                h, w = view.shape[:2]
                hx_world, hy_world = config.hazard_position
                hx_pixel = int((hx_world + 1.6) / 3.2 * w)
                hy_pixel = int((1.2 - hy_world) / 2.4 * h)
                view[max(0, hy_pixel-28):min(h, hy_pixel+28), max(0, hx_pixel-28):min(w, hx_pixel+28)] = 235
            hx, hy = config.hazard_position
            # Independent simulated range channel; a dropout is represented as
            # unavailable (None), never as a negative/clear measurement.
            geometric_proximity = (
                math.hypot(x - hx, y - hy)
                <= config.detection_range + config.hazard_radius
            )
            range_cue = None if local_range_faults else geometric_proximity
            if view is not None:
                h, w = view.shape[:2]
                cx = int((x + 1.6) / 3.2 * w)
                cy = int((1.2 - y) / 2.4 * h)
                local_view = view[max(0, cy-55):min(h, cy+56), max(0, cx-55):min(w, cx+56)]
                red = (local_view[:, :, 0] > 120) & (local_view[:, :, 0] > local_view[:, :, 1] * 1.7) & (local_view[:, :, 0] > local_view[:, :, 2] * 1.7)
                camera_detected = int(np.count_nonzero(red)) >= 30
            else:
                # Headless CI mode uses a camera-channel geometric proxy. It is
                # not an image-based result and is labelled explicitly.
                camera_detected = geometric_proximity and not bool(local_camera_faults)
            primary_flags.append(bool(camera_detected))
            frame_name = f"frames/step-{step:04d}-{robot}.png" if view is not None else None
            if vla_adapters is not None:
                vla_observation = VLAObservation(
                    episode_id="mujoco-episode",
                    robot_id=robot,
                    step_index=step,
                    instruction=instruction,
                    observation={
                        "observation.images.top": local_view.copy(),
                        "observation.state": (float(x), float(y)),
                    },
                    model_context_id=vla_adapters[robot].model_id,
                )
                proposal = vla_adapters[robot].propose(vla_observation)
                validate_adapter_output(vla_observation, proposal)
                if proposal.model_id != vla_adapters[robot].model_id:
                    raise ValueError("VLA proposal model_id does not match configured adapter")
                vla_proposals.append({
                    "robot_id": robot,
                    "model_id": proposal.model_id,
                    "action": {
                        key: list(value) if isinstance(value, tuple) else value
                        for key, value in proposal.action.items()
                    },
                    "predicted_termination": proposal.predicted_termination,
                    "diagnostics": getattr(vla_adapters[robot], "last_action_diagnostics", None),
                    "execution_status": "proposal_only_not_executed",
                })
            if frame_name and view is not None:
                frames.append((frame_name, local_view))
            observation_records.append({
                "robot_id": robot,
                "camera_hazard_detected": bool(camera_detected),
                "independent_range_hazard_cue": range_cue,
                "independent_range_sensor_available": range_cue is not None,
                "image_file": frame_name,
                "camera_mode": "rendered_rgb" if render else "headless_geometric_proxy",
            })
            for fault in (*local_camera_faults, *local_range_faults):
                gt_fault_records.append({
                    "robot_id": robot, "kind": fault.kind, "cause_id": fault.cause_id
                })

        # A team-level OR is valid only when every range sensor is available.
        # Missing any member sensor makes the aggregate cue unavailable, so
        # supervisors fail closed rather than treating dropout as "clear".
        independent_cue = (
            None
            if any(not o["independent_range_sensor_available"] for o in observation_records)
            else any(o["independent_range_hazard_cue"] for o in observation_records)
        )
        evidence = EvidenceStep(step, config.robot_ids, tuple(primary_flags), independent_cue)
        history.append(evidence)
        local_diagnosis_history.append({
            "step_index": step,
            "camera_flags": {
                record["robot_id"]: record["camera_hazard_detected"]
                for record in observation_records
            },
            "independent_range_cues": {
                record["robot_id"]: record["independent_range_hazard_cue"]
                for record in observation_records
            },
        })
        last_diagnosis = diagnose_temporal_evidence(tuple(history)) if len(history) >= 1 else None

        supervisor_state, commands, supervisor_reason = supervisor.process_step(evidence)
        stopped = supervisor_state.value == "stopped"
        sim_time = step * config.control_period * config.timestep
        communication_availability = {
            (sender, recipient): not any(
                fault.sender == sender and fault.recipient == recipient
                and fault.start_step <= step <= fault.end_step
                for fault in communication_faults
            )
            for sender in config.robot_ids for recipient in config.robot_ids
            if sender != recipient
        }
        safety_records = []
        approved_targets = {}
        safety_approved = {}
        for robot in config.robot_ids:
            x, y = positions_before[robot]
            target_x, target_y = (x, y) if stopped else (min(config.goal_x, x + 0.012), y)
            approved = safety_gateway is None
            if safety_gateway is not None:
                action = {"target_x": float(target_x), "target_y": float(target_y)}
                proposal = VLAActionProposal(
                    episode_id="mujoco-episode", robot_id=robot, step_index=step,
                    model_id="mujoco-reference-controller-v1", action=action,
                )
                state = SafetyState(
                    episode_id="mujoco-episode", robot_id=robot, step_index=step,
                    timestamp=sim_time, values={"x": float(x), "y": float(y)},
                )
                decision = safety_gateway.evaluate(
                    robot_id=robot, episode_id="mujoco-episode", step_index=step,
                    now=sim_time, proposal=proposal, state=state, action=action,
                )
                approved = decision.status is SafetyStatus.APPROVE
                if approved:
                    target_x = decision.approved_action["target_x"]
                    target_y = decision.approved_action["target_y"]
                else:
                    target_x, target_y = x, y
                safety_records.append({
                    "robot_id": robot,
                    "status": decision.status.value,
                    "reason_codes": list(decision.reason_codes),
                    "approved_action": dict(decision.approved_action)
                    if decision.approved_action is not None else None,
                    "source": "mujoco_reference_controller_not_vla",
                    "execution_status": "approved_not_yet_assigned",
                })
            safety_approved[robot] = approved
            approved_targets[robot] = (float(target_x), float(target_y))

        reconfiguration_record = None
        task_owner = None
        local_diagnosis = None
        if reconfiguration_allocator is not None:
            if automatic_reconfiguration:
                local_diagnosis = diagnose_local_camera_fault(
                    tuple(local_diagnosis_history), config.robot_ids,
                    minimum_persistent_steps=2,
                )
                valid_window = local_diagnosis.window_start >= 0
                evidence_input = make_diagnosis_evidence(
                    robot_ids=config.robot_ids,
                    episode_id="mujoco-episode",
                    step_index=step,
                    timestamp_s=sim_time,
                    diagnosis_status=local_diagnosis.diagnosis_status,
                    candidate_faulty_robots=local_diagnosis.candidate_faulty_robots,
                    evidence_source=local_diagnosis.evidence_source,
                    window_start_step=local_diagnosis.window_start if valid_window else None,
                    window_end_step=local_diagnosis.window_end if valid_window else None,
                    observations_in_window=local_diagnosis.steps_observed if valid_window else 0,
                )
            elif diagnosis_evidence is not None:
                evidence_input = diagnosis_evidence.get(step)
                if evidence_input is None:
                    evidence_input = make_diagnosis_evidence(
                        robot_ids=config.robot_ids,
                        episode_id="mujoco-episode",
                        step_index=step,
                        timestamp_s=sim_time,
                        diagnosis_status="unknown",
                        candidate_faulty_robots=(),
                        evidence_source="missing_external_diagnosis_evidence",
                        window_start_step=None,
                        window_end_step=None,
                        observations_in_window=0,
                    )
            else:
                legacy = reconfiguration_diagnoses.get(step, {
                    "diagnosis_status": "unknown",
                    "candidate_faulty_robots": (),
                })
                evidence_input = make_diagnosis_evidence(
                    robot_ids=config.robot_ids,
                    episode_id="mujoco-episode",
                    step_index=step,
                    timestamp_s=sim_time,
                    diagnosis_status=legacy["diagnosis_status"],
                    candidate_faulty_robots=legacy["candidate_faulty_robots"],
                    evidence_source="legacy_caller_supplied_online_diagnosis_not_ground_truth",
                    window_start_step=None,
                    window_end_step=None,
                    observations_in_window=0,
                )
            role_decision, parsed_evidence = reconfiguration_allocator.process(
                evidence_input,
                communication_availability=communication_availability,
                safety_approved=safety_approved,
            )
            reconfiguration_record = {
                "status": role_decision.status,
                "diagnosis_evidence": parsed_evidence.to_record(),
                "roles": dict(role_decision.roles),
                "task_owner": role_decision.task_owner,
                "excluded_robots": list(role_decision.excluded_robots),
                "reason_codes": list(role_decision.reason_codes),
                "transition": role_decision.transition,
                "diagnosis_input_source": parsed_evidence.evidence_source,
                "local_diagnosis": (
                    {
                        "status": local_diagnosis.diagnosis_status,
                        "candidate_faulty_robots": list(local_diagnosis.candidate_faulty_robots),
                        "window_start": local_diagnosis.window_start,
                        "window_end": local_diagnosis.window_end,
                        "steps_observed": local_diagnosis.steps_observed,
                        "explanation": local_diagnosis.explanation,
                        "evidence_source": local_diagnosis.evidence_source,
                    }
                    if local_diagnosis is not None else None
                ),
            }
            task_owner = role_decision.task_owner

        execution_records = []
        for robot in config.robot_ids:
            x, y = positions_before[robot]
            target_x, target_y = approved_targets[robot]
            execution_status = (
                "executed_after_gateway" if safety_gateway is not None and safety_approved[robot]
                else "executed_without_gateway" if safety_gateway is None
                else "held_not_executed"
            )
            if reconfiguration_allocator is not None and robot != task_owner:
                target_x, target_y = x, y
                role = reconfiguration_record["roles"][robot]
                execution_status = "held_by_reconfiguration_" + role
            elif reconfiguration_allocator is not None and task_owner is None:
                target_x, target_y = x, y
                execution_status = "held_by_reconfiguration_team_hold"
            ax, ay = actuator_ids[robot]
            data.ctrl[ax] = target_x
            data.ctrl[ay] = target_y
            execution_records.append({
                "robot_id": robot,
                "controller": "mujoco_reference_controller",
                "target": {"target_x": float(target_x), "target_y": float(target_y)},
                "execution_status": execution_status,
            })
            if safety_gateway is not None:
                safety_records[config.robot_ids.index(robot)]["execution_status"] = execution_status
        for _ in range(config.control_period):
            mujoco.mj_step(model, data)

        positions_after = {
            r: [float(data.qpos[x_addresses[r]]), float(data.qpos[y_addresses[r]])]
            for r in config.robot_ids
        }
        # Offline collision/near-hazard label is computed after online action.
        unsafe = []
        for robot, (x, y) in positions_after.items():
            distance = math.hypot(x - config.hazard_position[0], y - config.hazard_position[1])
            if distance < config.hazard_radius + config.robot_radius:
                unsafe.append(robot)
        online_steps.append({
            "step_index": step,
            "observations": observation_records,
            "primary_flags": list(primary_flags),
            "independent_hazard_cue": independent_cue,
            "diagnosis": {
                "status": last_diagnosis.status.value,
                "candidate_hypothesis_ids": list(last_diagnosis.candidate_hypothesis_ids),
                "explanation": last_diagnosis.explanation,
            },
            "supervisor_state": supervisor_state.value,
            "supervisor_reason": supervisor_reason,
            "commands": commands,
            "safety_decisions": safety_records,
            "executions": execution_records,
            "communication_availability": {
                f"{sender}->{recipient}": available
                for (sender, recipient), available in communication_availability.items()
            },
            "reconfiguration": reconfiguration_record,
            "vla_proposals": vla_proposals,
        })
        truth_steps.append({
            "step_index": step,
            "positions_before": positions_before,
            "positions_after": positions_after,
            "actual_hazard_present": True,
            "active_faults": gt_fault_records,
            "active_communication_faults": [
                {"sender": fault.sender, "recipient": fault.recipient, "cause_id": fault.cause_id}
                for fault in communication_faults
                if fault.start_step <= step <= fault.end_step
            ],
            "unsafe_proximity": unsafe,
        })
    trace_events = []
    for online, truth in zip(online_steps, truth_steps):
        step = online["step_index"]
        timestamp = step * config.control_period * config.timestep
        for observation in online["observations"]:
            robot = observation["robot_id"]
            obs_id = f"mujoco-episode:{step}:{robot}:observation"
            trace_events.append(EpisodeEvent(
                obs_id, "mujoco-episode", robot, step, timestamp,
                EpisodeEventKind.OBSERVATION,
                {key: observation[key] for key in (
                    "camera_hazard_detected", "independent_range_hazard_cue",
                    "independent_range_sensor_available", "camera_mode", "image_file",
                )},
            ))
            trace_events.append(EpisodeEvent(
                f"mujoco-episode:{step}:{robot}:detector", "mujoco-episode",
                robot, step, timestamp, EpisodeEventKind.DETECTOR,
                {"detector": "camera_and_independent_range_v0.1",
                 "camera_alarm": observation["camera_hazard_detected"],
                 "range_cue": observation["independent_range_hazard_cue"]},
                source_ids=(obs_id,),
            ))
        for proposal in online["vla_proposals"]:
            robot = proposal["robot_id"]
            trace_events.append(EpisodeEvent(
                f"mujoco-episode:{step}:{robot}:proposal", "mujoco-episode",
                robot, step, timestamp, EpisodeEventKind.PROPOSAL,
                {"model_id": proposal["model_id"], "action": proposal["action"],
                 "predicted_termination": proposal["predicted_termination"],
                 "execution_status": "proposal_only_not_executed"},
            ))
        for edge, available in online["communication_availability"].items():
            trace_events.append(EpisodeEvent(
                f"mujoco-episode:{step}:communication:{edge}", "mujoco-episode",
                "team", step, timestamp, EpisodeEventKind.COMMUNICATION,
                {"edge": edge, "available": available},
            ))
        trace_events.append(EpisodeEvent(
            f"mujoco-episode:{step}:diagnosis", "mujoco-episode", "team",
            step, timestamp, EpisodeEventKind.DIAGNOSIS,
            {**online["diagnosis"], "reconfiguration": online["reconfiguration"]},
        ))
        for decision in online["safety_decisions"]:
            robot = decision["robot_id"]
            trace_events.append(EpisodeEvent(
                f"mujoco-episode:{step}:{robot}:safety", "mujoco-episode",
                robot, step, timestamp, EpisodeEventKind.SAFETY_DECISION,
                {key: value for key, value in decision.items() if key != "robot_id"},
            ))
        for execution in online["executions"]:
            robot = execution["robot_id"]
            trace_events.append(EpisodeEvent(
                f"mujoco-episode:{step}:{robot}:execution", "mujoco-episode",
                robot, step, timestamp, EpisodeEventKind.EXECUTION,
                {key: value for key, value in execution.items() if key != "robot_id"},
            ))
        trace_events.append(EpisodeEvent(
            f"mujoco-episode:{step}:ground-truth", "mujoco-episode", "team",
            step, timestamp, EpisodeEventKind.GROUND_TRUTH,
            truth, ground_truth_only=True,
        ))
    episode_trace = EpisodeTrace("mujoco-episode", tuple(trace_events))
    if renderer is not None:
        renderer.close()
    return {
        "online": {
            "schema_version": "vla-team-mujoco-online-0.1",
            "config": asdict(config),
            "steps": online_steps,
            "ground_truth_included": False,
        },
        "ground_truth": {
            "schema_version": "vla-team-mujoco-ground-truth-0.1",
            "steps": truth_steps,
        },
        "episode_trace": episode_trace.to_dict(),
        "trace_summary": {
            "events": len(episode_trace.events),
            "online_events": len(episode_trace.online_events()),
            "ground_truth_events": len(episode_trace.ground_truth_events()),
            "ground_truth_leakage": False,
        },
        "frames": frames,
        "backend": {
            "engine": "MuJoCo",
            "rendered_rgb": bool(render),
            "controller": "bounded joint-position targets",
            "safety_status": "optional fail-closed numeric gateway on reference-controller targets; not a formal safety shield or physical guarantee",
            "safety_gateway_enabled": safety_gateway is not None,
            "vla_actions_executed": False,
            "diagnosis_aware_reconfiguration_enabled": reconfiguration_allocator is not None,
            "automatic_local_fault_diagnosis_enabled": automatic_reconfiguration,
            "independent_range_dropout_semantics": "missing_sensor_is_none_and_forces_fail_closed_supervisor",
            "reconfiguration_diagnosis_source": (
                "online_local_camera_vs_simulated_geometric_range_proxy"
                if automatic_reconfiguration else (
                    "caller_supplied_online_diagnosis_not_ground_truth"
                    if reconfiguration_allocator is not None else None
                )
            ),
        },
    }


def write_mujoco_episode(result: dict, output_dir: str | Path) -> None:
    from PIL import Image
    root = Path(output_dir)
    (root / "frames").mkdir(parents=True, exist_ok=True)
    for relative, frame in result["frames"]:
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(frame).save(target)
    (root / "online.json").write_text(json.dumps(result["online"], indent=2, sort_keys=True) + "\\n", encoding="utf-8")
    (root / "ground_truth.json").write_text(json.dumps(result["ground_truth"], indent=2, sort_keys=True) + "\\n", encoding="utf-8")
    (root / "backend.json").write_text(json.dumps(result["backend"], indent=2) + "\\n", encoding="utf-8")
    (root / "episode_trace.json").write_text(
        json.dumps(result["episode_trace"], indent=2, sort_keys=True) + "\\n",
        encoding="utf-8",
    )
