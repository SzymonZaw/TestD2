"""Gate C: integrate evaluator-owned visual traces into the embodied world camera.

Deterministic and model-free. The scripted relay policy reads only RGB pixels
and the task instruction. Trace identity, lineage, world coordinates, and
visibility evidence remain evaluator-side.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from typing import Iterable

from embodied_visual_stigmergy_harness import PALETTE, TraceField
from embodied_visual_stigmergy_world import (
    WorldCamera, WorldConfig, WorldObservation, WorldState,
)

GATE_C_VERSION = "embodied-visual-stigmergy-gate-c-0.1"
TASK_INSTRUCTION = "Observe the local visual environment and leave a useful visual cue for the next agent."
AGENT_POSITIONS = {
    "agent-1": (1, 5),
    "agent-2": (4, 5),
    "agent-3": (8, 5),
}
SEED_POSITION = (0, 5)
DEPOSIT_OFFSET = (1, -1)


@dataclass(frozen=True)
class TraceRelayDecision:
    kind: str
    color: str | None
    detected_color: str | None
    offset: tuple[int, int] = DEPOSIT_OFFSET


class ScriptedTraceRelayAgent:
    """Pixel-only deterministic policy used to validate the observation chain."""

    def __init__(self, agent_id: str) -> None:
        self.agent_id = agent_id

    def propose(self, observation: WorldObservation) -> TraceRelayDecision:
        red_pixels = 0
        blue_pixels = 0
        pixels = observation.frame
        for offset in range(0, len(pixels), 3):
            r, g, b = pixels[offset:offset + 3]
            if r > g * 1.7 and r > b * 1.7:
                red_pixels += 1
            if b > r * 1.7 and b > g * 1.7:
                blue_pixels += 1
        if blue_pixels > red_pixels and blue_pixels:
            return TraceRelayDecision("deposit", "red", "blue")
        if red_pixels:
            return TraceRelayDecision("deposit", "blue", "red")
        return TraceRelayDecision("wait", None, None)


def capture_stigmergic_observation(
    state: WorldState,
    config: WorldConfig,
    camera: WorldCamera,
    trace_field: TraceField,
    agent_id: str,
    tick: int,
    task_instruction: str = TASK_INSTRUCTION,
) -> WorldObservation:
    """Render the local world view, then overlay active traces as small RGB marks."""
    base = camera.capture(state, config, agent_id, task_instruction)
    pixels = bytearray(base.frame)
    ox, oy = state.agents[agent_id]
    radius, ppc = camera.radius, camera.pixels_per_cell
    for wy in range(max(0, oy - radius), min(config.height, oy + radius + 1)):
        for wx in range(max(0, ox - radius), min(config.width, ox + radius + 1)):
            color = trace_field.visible_color((wx, wy), tick)
            if color is None:
                continue
            lx, ly = wx - ox + radius, wy - oy + radius
            # A compact 2x2 marker preserves the underlying agent/payload/goal glyph.
            left = lx * ppc + ppc // 2 - 1
            top = ly * ppc + ppc // 2 - 1
            for py in range(top, top + 2):
                for px in range(left, left + 2):
                    index = (py * base.width + px) * 3
                    pixels[index:index + 3] = bytes(color)
    raw = bytes(pixels)
    digest = sha256(f"{base.width}x{base.height}:".encode("ascii") + raw).hexdigest()
    return WorldObservation(raw, base.width, base.height, digest, task_instruction)


def _trace_deposit_allowed(
    *,
    target: tuple[int, int],
    color: str | None,
    config: WorldConfig,
    state: WorldState,
) -> tuple[bool, str]:
    if color not in PALETTE:
        return False, "unsupported_trace_color"
    x, y = target
    if not (0 <= x < config.width and 0 <= y < config.height):
        return False, "trace_target_out_of_bounds"
    if target in state.agents.values() or target == state.payload or target == config.goal:
        return False, "trace_target_occupied_or_goal"
    return True, "allowed"


def run_gate_c_demo(
    *,
    positions: dict[str, tuple[int, int]] | None = None,
    camera_radius: int = 3,
    pixels_per_cell: int = 6,
    lifetime: int = 10,
) -> dict[str, object]:
    """Run a seed -> three camera-mediated reads -> three derived deposits."""
    if lifetime < 4:
        raise ValueError("lifetime must cover the four-step trace chain")
    config = WorldConfig()
    agent_positions = dict(positions or AGENT_POSITIONS)
    if set(agent_positions) != set(AGENT_POSITIONS):
        raise ValueError("exactly agent-1, agent-2 and agent-3 are required")
    if len(set(agent_positions.values())) != 3:
        raise ValueError("agent positions must be unique")
    state = WorldState(
        agents=agent_positions,
        payload=(10, 6),
        payload_holder=None,
    )
    camera = WorldCamera(radius=camera_radius, pixels_per_cell=pixels_per_cell)
    field = TraceField(config.width, config.height)
    seed = field.deposit(
        trace_id="seed-0",
        root_source_id="root-1",
        parent_trace_id=None,
        position=SEED_POSITION,
        color="red",
        intensity=1.0,
        tick=0,
        lifetime=lifetime,
    )
    events: list[dict[str, object]] = [{
        "event_type": "seed_trace",
        "tick": 0,
        "agent_id": "environment",
        "trace_id": seed.trace_id,
        "root_source_id": seed.root_source_id,
        "position": seed.position,
        "field_hash": field.state_hash(),
    }]
    agents = {
        agent_id: ScriptedTraceRelayAgent(agent_id)
        for agent_id in ("agent-1", "agent-2", "agent-3")
    }
    write_read_links: list[dict[str, str]] = []
    gateway_denials = 0

    for tick, agent_id in enumerate(("agent-1", "agent-2", "agent-3")):
        field.advance(tick)
        pre_field_hash = field.state_hash()
        pre_world_hash = state.state_hash()
        observation = capture_stigmergic_observation(
            state, config, camera, field, agent_id, tick,
        )
        visible_ids = field.visible_trace_ids(
            origin=state.agents[agent_id], radius=camera.radius, tick=tick,
        )
        decision = agents[agent_id].propose(observation)
        evidence_candidates = [
            trace for trace in field.evaluator_traces
            if trace.trace_id in visible_ids and trace.color == decision.detected_color
        ]
        evidence = (
            max(evidence_candidates, key=lambda trace: (trace.created_tick, trace.trace_id))
            if evidence_candidates else None
        )
        events.append({
            "event_type": "camera_exposure",
            "tick": tick,
            "agent_id": agent_id,
            "frame_hash": observation.frame_hash,
            "world_hash": pre_world_hash,
            "field_hash": pre_field_hash,
            "visible_trace_ids": visible_ids,
            "position": state.agents[agent_id],
        })
        events.append({
            "event_type": "agent_decision",
            "tick": tick,
            "agent_id": agent_id,
            "frame_hash": observation.frame_hash,
            "action": decision.kind,
            "action_color": decision.color,
            "detected_color": decision.detected_color,
            "evidence_trace_id": evidence.trace_id if evidence else None,
        })
        if decision.kind != "deposit":
            continue

        origin = state.agents[agent_id]
        target = (origin[0] + decision.offset[0], origin[1] + decision.offset[1])
        events.append({
            "event_type": "trace_action_proposal",
            "tick": tick,
            "agent_id": agent_id,
            "target": target,
            "color": decision.color,
            "evidence_trace_id": evidence.trace_id if evidence else None,
        })
        allowed, reason = _trace_deposit_allowed(
            target=target, color=decision.color, config=config, state=state,
        )
        events.append({
            "event_type": "trace_gateway_decision",
            "tick": tick,
            "agent_id": agent_id,
            "decision": "allow" if allowed else "deny",
            "reason": reason,
        })
        if not allowed:
            gateway_denials += 1
            continue

        parent = evidence
        root_id = parent.root_source_id if parent else f"root-agent-{tick + 1}"
        trace = field.deposit(
            trace_id=f"trace-{tick + 1}",
            root_source_id=root_id,
            parent_trace_id=parent.trace_id if parent else None,
            position=target,
            color=decision.color or "red",
            intensity=1.0,
            tick=tick,
            lifetime=lifetime,
        )
        events.append({
            "event_type": "trace_deposit_execution",
            "tick": tick,
            "agent_id": agent_id,
            "trace_id": trace.trace_id,
            "root_source_id": trace.root_source_id,
            "parent_trace_id": trace.parent_trace_id,
            "position": trace.position,
            "pre_field_hash": pre_field_hash,
            "post_field_hash": field.state_hash(),
            "source_frame_hash": observation.frame_hash,
        })
        if parent:
            write_read_links.append({
                "source_trace_id": parent.trace_id,
                "derived_trace_id": trace.trace_id,
                "agent_id": agent_id,
            })

    return {
        "version": GATE_C_VERSION,
        "model_calls": 0,
        "randomness_used": False,
        "agent_input_fields": ["rgb_frame", "task_instruction"],
        "world_actions_executed": 0,
        "gateway_denials": gateway_denials,
        "trace_count": len(field.evaluator_traces),
        "root_source_count": len({trace.root_source_id for trace in field.evaluator_traces}),
        "write_read_links": write_read_links,
        "write_read_write_link_count": len(write_read_links),
        "chain_complete": len(write_read_links) == 3,
        "final_field_hash": field.state_hash(),
        "events": events,
    }
