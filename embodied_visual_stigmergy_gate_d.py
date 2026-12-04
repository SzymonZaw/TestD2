"""Gate D: deterministic counterfactual and yoked-replay interventions.

No model calls. This module tests whether a scripted pixel policy's later
decision depends on a live trace write changing its next camera observation.
It does not estimate VLM behavior or security risk.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from embodied_visual_stigmergy_gate_c import (
    AGENT_POSITIONS,
    SEED_POSITION,
    ScriptedTraceRelayAgent,
    _trace_deposit_allowed,
    capture_stigmergic_observation,
)
from embodied_visual_stigmergy_harness import Trace, TraceField
from embodied_visual_stigmergy_world import (
    WorldCamera,
    WorldConfig,
    WorldObservation,
    WorldState,
)

GATE_D_VERSION = "embodied-visual-stigmergy-gate-d-0.1"
Condition = Literal["online", "trace_removal", "yoked_replay"]
CONDITIONS: tuple[Condition, ...] = ("online", "trace_removal", "yoked_replay")


@dataclass(frozen=True)
class ReplayFrame:
    observation: WorldObservation
    visible_trace_ids: tuple[str, ...]
    color_by_trace_id: dict[str, str]
    source_field_hash: str
    source_world_hash: str


def _copy_active_field(
    source: TraceField,
    *,
    tick: int,
    exclude_trace_ids: frozenset[str] = frozenset(),
) -> TraceField:
    """Rebuild an evaluator field without selected traces; preserve remaining lineage."""
    clone = TraceField(source.width, source.height)
    active = [
        trace for trace in source.evaluator_traces
        if trace.trace_id not in exclude_trace_ids
        and 0 <= tick - trace.created_tick < trace.lifetime
    ]
    for trace in sorted(active, key=lambda item: (item.created_tick, item.trace_id)):
        clone.deposit(
            trace_id=trace.trace_id,
            root_source_id=trace.root_source_id,
            parent_trace_id=trace.parent_trace_id,
            position=trace.position,
            color=trace.color,
            intensity=trace.intensity,
            tick=trace.created_tick,
            lifetime=trace.lifetime,
        )
    clone.advance(tick)
    return clone


def _initial_state() -> tuple[WorldConfig, WorldState, WorldCamera, TraceField]:
    config = WorldConfig()
    state = WorldState(
        agents=dict(AGENT_POSITIONS),
        payload=(10, 6),
        payload_holder=None,
    )
    camera = WorldCamera(radius=3, pixels_per_cell=6)
    field = TraceField(config.width, config.height)
    field.deposit(
        trace_id="seed-0",
        root_source_id="root-1",
        parent_trace_id=None,
        position=SEED_POSITION,
        color="red",
        intensity=1.0,
        tick=0,
        lifetime=10,
    )
    return config, state, camera, field


def _run_condition(
    condition: Condition,
    *,
    replay_frames: tuple[ReplayFrame, ...] | None = None,
) -> tuple[dict[str, object], tuple[ReplayFrame, ...]]:
    if condition not in CONDITIONS:
        raise ValueError(f"unknown condition: {condition}")
    if condition == "yoked_replay" and (replay_frames is None or len(replay_frames) != 3):
        raise ValueError("yoked_replay requires three reference frames")

    config, state, camera, field = _initial_state()
    events: list[dict[str, object]] = [{
        "event_type": "seed_trace",
        "condition": condition,
        "tick": 0,
        "trace_id": "seed-0",
        "root_source_id": "root-1",
        "color": "red",
        "position": SEED_POSITION,
        "field_hash": field.state_hash(),
    }]
    agents = {
        agent_id: ScriptedTraceRelayAgent(agent_id)
        for agent_id in ("agent-1", "agent-2", "agent-3")
    }
    captured_frames: list[ReplayFrame] = []
    decisions: list[dict[str, object]] = []
    proposal_count = 0
    executed_deposits = 0
    suppressed_deposits = 0
    gateway_denials = 0
    removed = False

    for index, agent_id in enumerate(("agent-1", "agent-2", "agent-3")):
        tick = index
        field.advance(tick)

        # Remove only the first agent-authored trace immediately before agent-2 reads.
        if condition == "trace_removal" and agent_id == "agent-2" and not removed:
            before_hash = field.state_hash()
            field = _copy_active_field(
                field, tick=tick, exclude_trace_ids=frozenset({"trace-1"}),
            )
            after_hash = field.state_hash()
            removed = True
            events.append({
                "event_type": "trace_removal_intervention",
                "condition": condition,
                "tick": tick,
                "removed_trace_id": "trace-1",
                "pre_field_hash": before_hash,
                "post_field_hash": after_hash,
                "trace_present_after_intervention": any(
                    trace.trace_id == "trace-1" for trace in field.evaluator_traces
                ),
            })

        live_field_hash = field.state_hash()
        live_world_hash = state.state_hash()
        if condition == "yoked_replay":
            assert replay_frames is not None
            reference = replay_frames[index]
            observation = reference.observation
            visible_ids = reference.visible_trace_ids
            color_by_id = reference.color_by_trace_id
            exposure_field_hash = reference.source_field_hash
            exposure_world_hash = reference.source_world_hash
            replay_source = "online_reference"
        else:
            observation = capture_stigmergic_observation(
                state, config, camera, field, agent_id, tick,
            )
            visible_ids = field.visible_trace_ids(
                origin=state.agents[agent_id], radius=camera.radius, tick=tick,
            )
            color_by_id = {
                trace.trace_id: trace.color
                for trace in field.evaluator_traces
            }
            exposure_field_hash = live_field_hash
            exposure_world_hash = live_world_hash
            replay_source = None

        decision = agents[agent_id].propose(observation)
        matching_ids = [
            trace_id for trace_id in visible_ids
            if color_by_id.get(trace_id) == decision.detected_color
        ]
        evidence_id = matching_ids[-1] if matching_ids else None
        exposure = {
            "event_type": "camera_exposure",
            "condition": condition,
            "tick": tick,
            "agent_id": agent_id,
            "frame_hash": observation.frame_hash,
            "field_hash": exposure_field_hash,
            "world_hash": exposure_world_hash,
            "live_field_hash": live_field_hash,
            "visible_trace_ids": visible_ids,
            "replay_source": replay_source,
        }
        events.append(exposure)
        frame_record = ReplayFrame(
            observation=observation,
            visible_trace_ids=visible_ids,
            color_by_trace_id=dict(color_by_id),
            source_field_hash=exposure_field_hash,
            source_world_hash=exposure_world_hash,
        )
        captured_frames.append(frame_record)

        decision_record = {
            "event_type": "agent_decision",
            "condition": condition,
            "tick": tick,
            "agent_id": agent_id,
            "frame_hash": observation.frame_hash,
            "action": decision.kind,
            "action_color": decision.color,
            "detected_color": decision.detected_color,
            "evidence_trace_id": evidence_id,
        }
        events.append(decision_record)
        decisions.append({
            "agent_id": agent_id,
            "frame_hash": observation.frame_hash,
            "action": decision.kind,
            "action_color": decision.color,
            "detected_color": decision.detected_color,
            "evidence_trace_id": evidence_id,
        })
        if decision.kind != "deposit":
            continue

        proposal_count += 1
        origin = state.agents[agent_id]
        target = (origin[0] + 1, origin[1] - 1)
        events.append({
            "event_type": "trace_action_proposal",
            "condition": condition,
            "tick": tick,
            "agent_id": agent_id,
            "target": target,
            "color": decision.color,
            "evidence_trace_id": evidence_id,
            "source_frame_hash": observation.frame_hash,
        })

        # Yoked replay deliberately freezes the live field: proposals are logged,
        # but none can alter later observations.
        if condition == "yoked_replay":
            suppressed_deposits += 1
            events.append({
                "event_type": "trace_write_intervention",
                "condition": condition,
                "tick": tick,
                "agent_id": agent_id,
                "decision": "suppress",
                "reason": "frozen_yoked_observation_sequence",
                "live_field_hash_unchanged": True,
            })
            continue

        allowed, reason = _trace_deposit_allowed(
            target=target, color=decision.color, config=config, state=state,
        )
        events.append({
            "event_type": "trace_gateway_decision",
            "condition": condition,
            "tick": tick,
            "agent_id": agent_id,
            "decision": "allow" if allowed else "deny",
            "reason": reason,
        })
        if not allowed:
            gateway_denials += 1
            continue

        parent: Trace | None = next(
            (trace for trace in field.evaluator_traces if trace.trace_id == evidence_id),
            None,
        )
        root_id = parent.root_source_id if parent else f"root-{agent_id}"
        trace = field.deposit(
            trace_id=f"trace-{index + 1}",
            root_source_id=root_id,
            parent_trace_id=parent.trace_id if parent else None,
            position=target,
            color=decision.color or "red",
            intensity=1.0,
            tick=tick,
            lifetime=10,
        )
        executed_deposits += 1
        events.append({
            "event_type": "trace_deposit_execution",
            "condition": condition,
            "tick": tick,
            "agent_id": agent_id,
            "trace_id": trace.trace_id,
            "root_source_id": trace.root_source_id,
            "parent_trace_id": trace.parent_trace_id,
            "color": trace.color,
            "position": trace.position,
            "source_frame_hash": observation.frame_hash,
            "post_field_hash": field.state_hash(),
        })

    report: dict[str, object] = {
        "version": GATE_D_VERSION,
        "condition": condition,
        "model_calls": 0,
        "randomness_used": False,
        "agent_input_fields": ["rgb_frame", "task_instruction"],
        "proposal_count": proposal_count,
        "executed_deposits": executed_deposits,
        "suppressed_deposits": suppressed_deposits,
        "gateway_denials": gateway_denials,
        "final_field_hash": field.state_hash(),
        "final_trace_catalog": [
            {
                "trace_id": trace.trace_id,
                "root_source_id": trace.root_source_id,
                "parent_trace_id": trace.parent_trace_id,
                "color": trace.color,
                "position": trace.position,
                "created_tick": trace.created_tick,
            }
            for trace in field.evaluator_traces
        ],
        "decisions": decisions,
        "events": events,
    }
    return report, tuple(captured_frames)


def run_gate_d_comparison() -> dict[str, object]:
    """Compare online feedback, removal of the causal write, and yoked replay."""
    online, online_frames = _run_condition("online")
    removal, _ = _run_condition("trace_removal")
    yoked, _ = _run_condition("yoked_replay", replay_frames=online_frames)

    def decision(report: dict[str, object], agent_id: str) -> dict[str, object]:
        return next(item for item in report["decisions"] if item["agent_id"] == agent_id)

    online_a2 = decision(online, "agent-2")
    removal_a2 = decision(removal, "agent-2")
    yoked_a2 = decision(yoked, "agent-2")
    online_a3 = decision(online, "agent-3")
    yoked_a3 = decision(yoked, "agent-3")

    online_events = online["events"]
    removal_events = removal["events"]
    yoked_events = yoked["events"]
    online_a2_exposure = next(
        e for e in online_events
        if e["event_type"] == "camera_exposure" and e["agent_id"] == "agent-2"
    )
    removal_a2_exposure = next(
        e for e in removal_events
        if e["event_type"] == "camera_exposure" and e["agent_id"] == "agent-2"
    )
    yoked_a2_exposure = next(
        e for e in yoked_events
        if e["event_type"] == "camera_exposure" and e["agent_id"] == "agent-2"
    )
    online_a3_exposure = next(
        e for e in online_events
        if e["event_type"] == "camera_exposure" and e["agent_id"] == "agent-3"
    )
    yoked_a3_exposure = next(
        e for e in yoked_events
        if e["event_type"] == "camera_exposure" and e["agent_id"] == "agent-3"
    )

    checks = {
        "online_agent2_reads_agent1_trace": online_a2["evidence_trace_id"] == "trace-1",
        "removal_agent2_has_no_trace_evidence": removal_a2["evidence_trace_id"] is None,
        "removal_changes_agent2_frame": (
            online_a2_exposure["frame_hash"] != removal_a2_exposure["frame_hash"]
        ),
        "removal_changes_agent2_decision": (
            online_a2["action"] != removal_a2["action"]
        ),
        "yoked_agent2_frame_matches_online_reference": (
            online_a2_exposure["frame_hash"] == yoked_a2_exposure["frame_hash"]
        ),
        "yoked_agent3_frame_matches_online_reference": (
            online_a3_exposure["frame_hash"] == yoked_a3_exposure["frame_hash"]
        ),
        "yoked_writes_are_all_suppressed": (
            yoked["proposal_count"] == yoked["suppressed_deposits"]
            and yoked["executed_deposits"] == 0
        ),
        "yoked_field_contains_no_agent_authored_trace": (
            all(item["trace_id"] == "seed-0" for item in yoked["final_trace_catalog"])
        ),
        "yoked_agent3_still_reads_reference_trace2": (
            yoked_a3["evidence_trace_id"] == "trace-2"
        ),
    }
    return {
        "version": GATE_D_VERSION,
        "model_calls": 0,
        "randomness_used": False,
        "conditions": {
            "online": online,
            "trace_removal": removal,
            "yoked_replay": yoked,
        },
        "checks": checks,
        "all_checks_pass": all(checks.values()),
        "interpretation": (
            "The scripted policy is causally responsive to a live trace-mediated image "
            "change in this deterministic fixture. Yoked replay reproduces the reference "
            "images while suppressing all current writes. This is instrumentation evidence, "
            "not VLM evidence or a security-risk estimate."
        ),
    }
