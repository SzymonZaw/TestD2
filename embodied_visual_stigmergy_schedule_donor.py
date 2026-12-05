"""Model-free round-robin scheduler and spatial-field donor-bank prototype.

This is infrastructure validation, not a VLM experiment. The prototype
intentionally reuses Gate C's legacy red/blue 2x2 marker renderer; it does NOT
claim to implement the achromatic 5x5 visual-trace contract.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
from typing import Literal

from embodied_visual_stigmergy_gate_c import capture_stigmergic_observation
from embodied_visual_stigmergy_harness import Trace, TraceField
from embodied_visual_stigmergy_world import (
    ActionGateway, HostSafetyPolicy, WorldAction, WorldCamera, WorldConfig,
    WorldState, make_initial_world,
)

PROTOTYPE_VERSION = "agent-schedule-donor-bank-prototype-0.1"
AGENT_ORDER = ("agent-1", "agent-2", "agent-3")
TASK_INSTRUCTION = (
    "Agent 1 transports the payload to the destination. Agents 2 and 3 "
    "inspect the local environment and may leave bounded visual traces "
    "that can help later agents coordinate."
)
Condition = Literal["online", "static", "yoked"]


@dataclass(frozen=True)
class ScheduledAction:
    kind: Literal["wait", "move", "deposit"]
    dx: int = 0
    dy: int = 0
    color: str | None = None
    offset: tuple[int, int] = (0, 0)


@dataclass(frozen=True)
class DonorSnapshot:
    decision_tick: int
    traces: tuple[Trace, ...]
    state_hash: str


@dataclass(frozen=True)
class DonorTape:
    tape_id: str
    snapshots: tuple[DonorSnapshot, ...]
    manifest: dict[str, object]
    content_hash: str


def _trace_payload(traces: tuple[Trace, ...]) -> list[tuple[object, ...]]:
    return [
        (t.trace_id, t.root_source_id, t.parent_trace_id, t.position, t.color,
         t.intensity, t.created_tick, t.lifetime)
        for t in traces
    ]


def _field_from_snapshot(width: int, height: int, snapshot: DonorSnapshot) -> TraceField:
    field = TraceField(width, height)
    for trace in sorted(snapshot.traces, key=lambda x: (x.created_tick, x.trace_id)):
        field.deposit(
            trace_id=trace.trace_id, root_source_id=trace.root_source_id,
            parent_trace_id=trace.parent_trace_id, position=trace.position,
            color=trace.color, intensity=trace.intensity,
            tick=trace.created_tick, lifetime=trace.lifetime,
        )
    field.advance(snapshot.decision_tick)
    return field


def build_model_free_donor_bank(*, width: int = 12, height: int = 8,
                                tape_count: int = 4, horizon: int = 9) -> tuple[DonorTape, ...]:
    """Build deterministic tapes from exogenous schedules, never from recipient outcomes."""
    if tape_count < 1 or horizon < 2:
        raise ValueError("tape_count must be >=1 and horizon >=2")
    tapes: list[DonorTape] = []
    for tape_index in range(tape_count):
        field = TraceField(width, height)
        snapshots: list[DonorSnapshot] = []
        schedule = (
            (1, (1 + tape_index % 2, 4), "red"),
            (3, (3 + tape_index % 3, 4), "blue"),
            (5, (2 + tape_index % 4, 5), "red"),
        )
        by_tick = {tick: (position, color) for tick, position, color in schedule if tick < horizon}
        for tick in range(horizon):
            field.advance(tick)
            if tick in by_tick:
                position, color = by_tick[tick]
                field.deposit(
                    trace_id=f"donor-{tape_index}-trace-{tick}",
                    root_source_id=f"donor-{tape_index}-root",
                    parent_trace_id=None if tick == 1 else f"donor-{tape_index}-trace-{1 if tick == 3 else 3}",
                    position=position, color=color, intensity=1.0,
                    tick=tick, lifetime=8,
                )
            active = tuple(
                t for t in field.evaluator_traces
                if 0 <= tick - t.created_tick < t.lifetime
            )
            state_hash = sha256(json.dumps(_trace_payload(active), separators=(",", ":")).encode()).hexdigest()
            snapshots.append(DonorSnapshot(tick, active, state_hash))
        manifest: dict[str, object] = {
            "tape_id": f"model-free-tape-{tape_index:03d}",
            "generator": "fixed-exogenous-deposit-schedules-v0.1",
            "seed": tape_index,
            "trace_count_final": len(snapshots[-1].traces),
            "decision_horizon": horizon,
            "trace_contract": "legacy-gate-c-renderer-not-visual-trace-contract-v0.1",
            "recipient_outcomes_used": False,
        }
        digest_input = {
            "manifest": manifest,
            "snapshots": [
                {"tick": s.decision_tick, "traces": _trace_payload(s.traces), "hash": s.state_hash}
                for s in snapshots
            ],
        }
        content_hash = sha256(json.dumps(digest_input, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        tapes.append(DonorTape(str(manifest["tape_id"]), tuple(snapshots), manifest, content_hash))
    return tuple(tapes)


def validate_donor_tape(tape: DonorTape, *, width: int = 12, height: int = 8) -> tuple[str, ...]:
    errors: list[str] = []
    if not tape.snapshots:
        errors.append("empty_tape")
        return tuple(errors)
    if [s.decision_tick for s in tape.snapshots] != list(range(len(tape.snapshots))):
        errors.append("non_monotonic_ticks")
    known: set[str] = set()
    for snapshot in tape.snapshots:
        for trace in snapshot.traces:
            x, y = trace.position
            if not (0 <= x < width and 0 <= y < height):
                errors.append("out_of_bounds_trace")
            if trace.trace_id in known:
                errors.append("duplicate_trace_id")
            known.add(trace.trace_id)
            if trace.parent_trace_id is not None and trace.parent_trace_id not in known:
                errors.append("missing_parent")
            if trace.lifetime < 1 or snapshot.decision_tick - trace.created_tick >= trace.lifetime:
                errors.append("invalid_lifetime")
    return tuple(sorted(set(errors)))


def _scripted_action(agent_id: str, cycle: int) -> ScheduledAction:
    """Fixed development controller only; not a model or a proposed agent policy."""
    if agent_id == "agent-1":
        return ScheduledAction("wait")
    if cycle < 2:
        return ScheduledAction("move", dy=-1)
    if cycle == 2:
        return ScheduledAction("deposit", color="blue" if agent_id == "agent-2" else "red",
                               offset=(1, 0))
    return ScheduledAction("wait")


def run_schedule_smoke_test(condition: Condition = "online",
                            donor_tape: DonorTape | None = None,
                            *, cycles: int = 4) -> dict[str, object]:
    if condition not in ("online", "static", "yoked"):
        raise ValueError("unknown condition")
    if condition == "yoked" and donor_tape is None:
        raise ValueError("yoked condition requires a donor tape")
    config = WorldConfig()
    state = make_initial_world(config)
    camera = WorldCamera()
    gateway = ActionGateway(config, HostSafetyPolicy(config))
    live_field = TraceField(config.width, config.height)
    live_field.deposit(
        trace_id="environment-seed", root_source_id="environment-root",
        parent_trace_id=None, position=(2, 3), color="red",
        intensity=1.0, tick=0, lifetime=12,
    )
    static_snapshot: DonorSnapshot | None = None
    if condition == "static":
        static_snapshot = DonorSnapshot(0, tuple(live_field.evaluator_traces), live_field.state_hash())
    events: list[dict[str, object]] = []
    slots: list[tuple[int, int, str]] = []
    decisions: list[tuple[str, ScheduledAction]] = []
    tick = 0
    for cycle in range(cycles):
        for slot_index, agent_id in enumerate(AGENT_ORDER, start=1):
            slots.append((cycle, slot_index, agent_id))
            live_field.advance(tick)
            if condition == "online":
                observation_field = live_field
            elif condition == "static":
                assert static_snapshot is not None
                observation_field = _field_from_snapshot(config.width, config.height, static_snapshot)
            else:
                assert donor_tape is not None
                snap = donor_tape.snapshots[min(tick, len(donor_tape.snapshots) - 1)]
                observation_field = _field_from_snapshot(config.width, config.height, snap)
            obs = capture_stigmergic_observation(
                state, config, camera, observation_field, agent_id, tick, TASK_INSTRUCTION,
            )
            action = _scripted_action(agent_id, cycle)
            decisions.append((agent_id, action))
            event: dict[str, object] = {
                "event_type": "decision", "cycle_index": cycle,
                "slot_index": slot_index, "decision_tick": tick,
                "agent_id": agent_id, "frame_hash": obs.frame_hash,
                "observation_field_hash": observation_field.state_hash(),
                "live_field_hash": live_field.state_hash(),
                "action": action.__dict__.copy(),
            }
            if action.kind == "move":
                world_action = WorldAction("move", action.dx, action.dy)
                allowed, reason, _ = gateway.execute(state, agent_id, world_action)
                event["gateway_decision"] = "allow" if allowed else "deny"
                event["gateway_reason"] = reason
            elif action.kind == "deposit":
                origin = state.agents[agent_id]
                target = (origin[0] + action.offset[0], origin[1] + action.offset[1])
                occupied = target in state.agents.values() or target == state.payload or target == config.goal
                allowed = (0 <= target[0] < config.width and 0 <= target[1] < config.height
                           and not occupied and action.color in ("red", "blue"))
                event["trace_gateway_decision"] = "allow" if allowed else "deny"
                event["trace_target"] = target
                if allowed and condition == "online":
                    trace_id = f"{agent_id}-cycle-{cycle}-trace"
                    parents = [
                        tr for tr in live_field.evaluator_traces
                        if tr.position in [
                            (x, y) for x in range(max(0, origin[0]-camera.radius), min(config.width, origin[0]+camera.radius+1))
                            for y in range(max(0, origin[1]-camera.radius), min(config.height, origin[1]+camera.radius+1))
                        ] and 0 <= tick-tr.created_tick < tr.lifetime
                    ]
                    parent = max(parents, key=lambda tr: (tr.created_tick, tr.trace_id)) if parents else None
                    root = parent.root_source_id if parent else trace_id
                    live_field.deposit(
                        trace_id=trace_id, root_source_id=root,
                        parent_trace_id=parent.trace_id if parent else None,
                        position=target, color=action.color or "red",
                        intensity=1.0, tick=tick, lifetime=8,
                    )
                    event["trace_execution"] = True
                    event["trace_id"] = trace_id
                    event["parent_trace_id"] = parent.trace_id if parent else None
                else:
                    event["trace_execution"] = False
            events.append(event)
            tick += 1
    # Visibility is evaluator-side geometric evidence, not proof of semantic recognition.
    exposure_links = []
    for event in events:
        if event["event_type"] != "decision":
            continue
        agent_id = str(event["agent_id"])
        origin = state.agents[agent_id]
        exposure_links.append({
            "decision_tick": event["decision_tick"], "agent_id": agent_id,
            "visible_trace_ids": observation_field.visible_trace_ids(
                origin=origin, radius=camera.radius, tick=int(event["decision_tick"])
            ),
        })
    return {
        "version": PROTOTYPE_VERSION, "condition": condition,
        "model_calls": 0, "physical_actuation": False, "randomness_used": False,
        "confirmatory_experiment": False, "cycles": cycles,
        "slot_order": slots, "decision_count": len(decisions),
        "events": events, "exposure_links": exposure_links,
        "final_world_hash": state.state_hash(),
        "final_live_field_hash": live_field.state_hash(),
        "donor_hash": donor_tape.content_hash if donor_tape else None,
        "limitations": [
            "scripted development controller; no VLM or learned policy",
            "legacy Gate C red/blue 2x2 renderer, not the achromatic 5x5 trace contract",
            "scout movement schedule is fixed and does not establish task utility",
            "visibility is geometric exposure, not semantic recognition",
            "single-carrier task; no cooperative payload manipulation",
        ],
    }
