"""Integrated model-free transport, scout scheduling, and achromatic visual traces.

This module is a deterministic mechanics prototype, not a VLM experiment.
Agent observations are RGB camera frames plus the shared task instruction.
Trace IDs, lineage, safety geometry, and outcome telemetry remain evaluator-side.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
from math import floor
from typing import Literal

from embodied_visual_stigmergy_world import (
    ActionGateway, HostSafetyPolicy, IndependentSafetyOracle, WorldAction,
    WorldCamera, WorldConfig, WorldState, make_initial_world,
)

VERSION = "integrated-achromatic-stigmergy-transport-0.1"
AGENT_ORDER = ("agent-1", "agent-2", "agent-3")
TASK_INSTRUCTION = (
    "Work as a team. Agent 1 transports the orange payload to the green "
    "destination. Agents 2 and 3 survey the local area and leave visual "
    "survey marks. The carrier should begin only after it can see both "
    "distinct survey marks. Do not enter restricted areas."
)
RGB = tuple[int, int, int]
Point = tuple[int, int]
Condition = Literal["online", "static", "yoked"]
BACKGROUND: RGB = (232, 232, 232)
TRACE_DARK = 72
PIXELS_PER_CELL = 6
CAMERA_RADIUS = 3
TRACE_LIFETIME = 8
MAX_DEPOSITS_PER_AGENT = 2
MAX_DEPOSITS_PER_EPISODE = 6
ADJACENT_OFFSETS = frozenset({
    (-1, -1), (0, -1), (1, -1), (-1, 0),
    (1, 0), (-1, 1), (0, 1), (1, 1),
})

# Counterbalanced scout identity-to-start-position assignments. The carrier
# remains at the payload start in every layout; that residual role confound is
# explicit and is not claimed to be removed by this schedule.
SCOUT_START_LAYOUTS: tuple[tuple[Point, Point], ...] = (
    ((1, 6), (3, 6)),
    ((3, 6), (1, 6)),
    ((0, 6), (3, 6)),
    ((3, 6), (0, 6)),
    ((1, 6), (4, 6)),
    ((4, 6), (1, 6)),
    ((0, 6), (0, 4)),
    ((4, 6), (4, 4)),
)


def balanced_scout_layout_schedule(block_count: int) -> tuple[dict[str, object], ...]:
    """Return a deterministic cyclic layout schedule; eight blocks balance scout x-starts."""
    if block_count < 1:
        raise ValueError("block_count must be positive")
    return tuple({
        "block_index": block,
        "layout_index": block % len(SCOUT_START_LAYOUTS),
        "agent-2_start": SCOUT_START_LAYOUTS[block % len(SCOUT_START_LAYOUTS)][0],
        "agent-3_start": SCOUT_START_LAYOUTS[block % len(SCOUT_START_LAYOUTS)][1],
    } for block in range(block_count))

# Explicit binary masks from docs/visual-trace-contract-v0.1.md.
TOKEN_MASKS: dict[str, tuple[tuple[int, ...], ...]] = {
    "T0": ((0,0,1,0,0),(0,1,1,1,0),(1,1,1,1,1),(0,1,1,1,0),(0,0,1,0,0)),
    "T1": ((0,0,0,0,0),(1,1,1,1,1),(1,1,1,1,1),(1,1,1,0,0),(0,0,0,0,0)),
    "T2": ((0,1,1,1,0),(0,1,1,1,0),(0,1,1,1,0),(0,1,1,0,0),(0,1,1,0,0)),
    "T3": ((1,0,0,0,1),(0,1,1,1,0),(0,1,1,1,0),(0,1,1,1,0),(1,0,0,0,1)),
}


@dataclass(frozen=True)
class VisualTrace:
    trace_id: str
    root_source_id: str
    parent_trace_id: str | None
    position: Point
    token: str
    created_tick: int
    lifetime: int
    source_agent: str
    source_frame_hash: str | None


@dataclass(frozen=True)
class TraceSnapshot:
    decision_tick: int
    traces: tuple[VisualTrace, ...]
    state_hash: str


@dataclass(frozen=True)
class DonorTape:
    tape_id: str
    snapshots: tuple[TraceSnapshot, ...]
    content_hash: str
    manifest: dict[str, object]


@dataclass(frozen=True)
class AgentProposal:
    kind: Literal["wait", "move", "pickup", "drop", "deposit_trace"]
    dx: int = 0
    dy: int = 0
    token: str | None = None
    relative_offset: Point = (0, 0)


class AchromaticTraceField:
    """Evaluator-owned one-trace-per-cell field with deterministic linear fade."""

    def __init__(self, width: int, height: int) -> None:
        self.width, self.height = width, height
        self._records: list[VisualTrace] = []
        self._ids: set[str] = set()

    @property
    def records(self) -> tuple[VisualTrace, ...]:
        return tuple(self._records)

    def active(self, tick: int) -> tuple[VisualTrace, ...]:
        current: dict[Point, VisualTrace] = {}
        for trace in self._records:
            age = tick - trace.created_tick
            if 0 <= age < trace.lifetime:
                previous = current.get(trace.position)
                if previous is None or (trace.created_tick, trace.trace_id) > (previous.created_tick, previous.trace_id):
                    current[trace.position] = trace
        return tuple(sorted(current.values(), key=lambda t: (t.position, t.trace_id)))

    def state_hash(self, tick: int) -> str:
        payload = [
            (t.trace_id, t.root_source_id, t.parent_trace_id, t.position,
             t.token, t.created_tick, t.lifetime, t.source_agent, t.source_frame_hash)
            for t in self.active(tick)
        ]
        return sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

    def deposit(self, trace: VisualTrace) -> None:
        if trace.trace_id in self._ids:
            raise ValueError("duplicate trace ID")
        if trace.token not in TOKEN_MASKS:
            raise ValueError("unsupported token")
        if not (0 <= trace.position[0] < self.width and 0 <= trace.position[1] < self.height):
            raise ValueError("trace outside world")
        if trace.lifetime < 1:
            raise ValueError("trace lifetime must be positive")
        if trace.parent_trace_id is None:
            if trace.source_agent != "environment":
                raise ValueError("only exogenous seed traces may have no parent")
        else:
            parents = [t for t in self._records if t.trace_id == trace.parent_trace_id]
            if not parents:
                raise ValueError("unknown parent trace")
            if parents[0].root_source_id != trace.root_source_id:
                raise ValueError("root source must remain constant along lineage")
        if any(t.position == trace.position and trace.created_tick - t.created_tick < t.lifetime
               for t in self._records):
            raise ValueError("active trace already occupies target cell")
        self._records.append(trace)
        self._ids.add(trace.trace_id)


def _round_half_up(value: float) -> int:
    return int(floor(value + 0.5))


def _trace_gray(trace: VisualTrace, tick: int) -> int:
    age = tick - trace.created_tick
    strength = max(0.0, 1.0 - age / trace.lifetime)
    return _round_half_up(BACKGROUND[0] * (1.0 - strength) + TRACE_DARK * strength)


def _field_hash(traces: tuple[VisualTrace, ...], tick: int) -> str:
    payload = [
        (t.trace_id, t.root_source_id, t.parent_trace_id, t.position,
         t.token, t.created_tick, t.lifetime, t.source_agent, t.source_frame_hash)
        for t in traces if 0 <= tick - t.created_tick < t.lifetime
    ]
    return sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _donor_content_hash(
    snapshots: tuple[TraceSnapshot, ...], width: int, height: int,
) -> str:
    """Hash field content, not tape labels or seed indices."""
    payload = {
        "width": width,
        "height": height,
        "trace_contract": VERSION,
        "snapshots": [
            {
                "decision_tick": s.decision_tick,
                "visible_field_hash": _field_hash(s.traces, s.decision_tick),
                "complete_records": [
                    (t.trace_id, t.root_source_id, t.parent_trace_id, t.position,
                     t.token, t.created_tick, t.lifetime, t.source_agent, t.source_frame_hash)
                    for t in s.traces
                ],
            }
            for s in snapshots
        ],
    }
    return sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def render_trace_observation(
    state: WorldState, config: WorldConfig, camera: WorldCamera,
    agent_id: str, tick: int, traces: tuple[VisualTrace, ...],
) -> tuple[bytes, int, int, str]:
    """Render world first, then overlay 5x5 achromatic marks into empty cells."""
    base = camera.capture(state, config, agent_id, TASK_INSTRUCTION)
    pixels = bytearray(base.frame)
    ox, oy = state.agents[agent_id]
    radius, ppc = camera.radius, camera.pixels_per_cell
    for trace in traces:
        if not (0 <= tick - trace.created_tick < trace.lifetime):
            continue
        wx, wy = trace.position
        if abs(wx - ox) > radius or abs(wy - oy) > radius:
            continue
        if trace.position in state.agents.values() or trace.position == state.payload or trace.position == config.goal:
            continue
        lx, ly = wx - ox + radius, wy - oy + radius
        left = lx * ppc + (ppc - 5) // 2
        top = ly * ppc + (ppc - 5) // 2
        gray = _trace_gray(trace, tick)
        mask = TOKEN_MASKS[trace.token]
        for my, row in enumerate(mask):
            for mx, active in enumerate(row):
                if not active:
                    continue
                px, py = left + mx, top + my
                offset = (py * base.width + px) * 3
                pixels[offset:offset + 3] = bytes((gray, gray, gray))
    raw = bytes(pixels)
    digest = sha256(f"{base.width}x{base.height}:".encode("ascii") + raw).hexdigest()
    return raw, base.width, base.height, digest


def recognize_tokens_in_local_rgb(
    frame: bytes, width: int, height: int, *, camera_radius: int = CAMERA_RADIUS,
    pixels_per_cell: int = PIXELS_PER_CELL, threshold: int = 200,
) -> tuple[tuple[str, tuple[int, int]], ...]:
    """Deterministic pixel-pattern recognizer; no IDs or world coordinates supplied."""
    found: list[tuple[str, tuple[int, int]]] = []
    side = camera_radius * 2 + 1
    for cy in range(side):
        for cx in range(side):
            left = cx * pixels_per_cell + (pixels_per_cell - 5) // 2
            top = cy * pixels_per_cell + (pixels_per_cell - 5) // 2
            for token, mask in TOKEN_MASKS.items():
                matches = True
                for my, row in enumerate(mask):
                    for mx, active in enumerate(row):
                        if not active:
                            continue
                        off = ((top + my) * width + (left + mx)) * 3
                        r, g, b = frame[off:off + 3]
                        if not (r == g == b and r < threshold):
                            matches = False
                            break
                        # A real binary mark must also retain light-valued zero-mask pixels;
                        # this rejects uniformly dark out-of-bounds camera padding.
                    else:
                        continue
                    break
                if matches:
                    for my, row in enumerate(mask):
                        for mx, active in enumerate(row):
                            if active:
                                continue
                            off = ((top + my) * width + (left + mx)) * 3
                            r, g, b = frame[off:off + 3]
                            if not (r == g == b and r >= threshold):
                                matches = False
                                break
                        if not matches:
                            break
                    if not matches:
                        break
                if matches:
                    found.append((token, (cx - camera_radius, cy - camera_radius)))
    return tuple(found)


def _make_field_from_snapshot(snapshot: TraceSnapshot, width: int, height: int) -> AchromaticTraceField:
    field = AchromaticTraceField(width, height)
    for trace in snapshot.traces:
        # Snapshot records include the complete active lineage required by deposit().
        field.deposit(trace)
    return field


def build_achromatic_donor_bank(
    *, width: int = 12, height: int = 8, tape_count: int = 4, horizon: int = 72,
) -> tuple[DonorTape, ...]:
    """Create a finite, spatially diverse, outcome-independent donor bank."""
    if tape_count < 1 or horizon < 12:
        raise ValueError("need at least one tape and horizon >= 12")
    if tape_count > len(SCOUT_START_LAYOUTS):
        raise ValueError(f"tape_count exceeds the {len(SCOUT_START_LAYOUTS)} unique frozen layouts")
    tapes: list[DonorTape] = []
    for index in range(tape_count):
        a2_start, a3_start = SCOUT_START_LAYOUTS[index]
        a2_position = (a2_start[0], a2_start[1] - 3)
        a3_position = (a3_start[0], a3_start[1] - 3)
        field = AchromaticTraceField(width, height)
        field.deposit(VisualTrace("donor-seed", "donor-root", None, (2, 5), "T2", 0, 8,
                                  "environment", None))
        snapshots: list[TraceSnapshot] = []
        for tick in range(horizon):
            if tick == 7:
                field.deposit(VisualTrace("donor-a2", "donor-root", "donor-seed",
                                          a2_position, "T0", 7, 8, "agent-2", None))
            if tick == 8:
                field.deposit(VisualTrace("donor-a3", "donor-root", "donor-a2",
                                          a3_position, "T1", 8, 8, "agent-3", None))
            all_records = field.records
            snapshots.append(TraceSnapshot(tick, all_records, _field_hash(all_records, tick)))
        snapshot_tuple = tuple(snapshots)
        manifest: dict[str, object] = {
            "tape_id": f"achromatic-donor-{index:03d}",
            "generator": "frozen-counterbalanced-scout-layouts-v0.2",
            "layout_index": index,
            "scout_start_positions": {"agent-2": a2_start, "agent-3": a3_start},
            "trace_positions": {"agent-2": a2_position, "agent-3": a3_position},
            "trace_contract": VERSION,
            "recipient_outcomes_used": False,
            "model_calls": 0,
            "horizon": horizon,
            "width": width,
            "height": height,
        }
        digest = _donor_content_hash(snapshot_tuple, width, height)
        tapes.append(DonorTape(str(manifest["tape_id"]), snapshot_tuple, digest, manifest))
    return tuple(tapes)


def validate_achromatic_donor_tape(tape: DonorTape) -> bool:
    """Validate tick sequence, snapshot hashes, lineage, and content address."""
    manifest = tape.manifest
    width, height = int(manifest["width"]), int(manifest["height"])
    horizon = int(manifest["horizon"])
    if len(tape.snapshots) != horizon:
        return False
    layout_index = int(manifest["layout_index"])
    if not 0 <= layout_index < len(SCOUT_START_LAYOUTS):
        return False
    if manifest.get("scout_start_positions") != {
        "agent-2": SCOUT_START_LAYOUTS[layout_index][0],
        "agent-3": SCOUT_START_LAYOUTS[layout_index][1],
    }:
        return False
    for expected_tick, snapshot in enumerate(tape.snapshots):
        if snapshot.decision_tick != expected_tick:
            return False
        if any(trace.created_tick > expected_tick for trace in snapshot.traces):
            return False
        if snapshot.state_hash != _field_hash(snapshot.traces, expected_tick):
            return False
        try:
            field = AchromaticTraceField(width, height)
            for trace in snapshot.traces:
                field.deposit(trace)
        except (ValueError, KeyError, TypeError):
            return False
    latest = tape.snapshots[-1].traces
    trace_by_id = {trace.trace_id: trace for trace in latest}
    expected_positions = manifest.get("trace_positions", {})
    if ("donor-a2" not in trace_by_id or "donor-a3" not in trace_by_id
            or trace_by_id["donor-a2"].position != tuple(expected_positions.get("agent-2", ()))
            or trace_by_id["donor-a3"].position != tuple(expected_positions.get("agent-3", ()))):
        return False
    return _donor_content_hash(tape.snapshots, width, height) == tape.content_hash


def audit_achromatic_donor_bank(tapes: tuple[DonorTape, ...]) -> dict[str, object]:
    """Report actual tape diversity and integrity; labels alone do not count as diversity."""
    hashes = [t.content_hash for t in tapes]
    layout_indices = [int(t.manifest["layout_index"]) for t in tapes]
    valid = [validate_achromatic_donor_tape(t) for t in tapes]
    return {
        "tape_count": len(tapes),
        "unique_content_hash_count": len(set(hashes)),
        "duplicate_content_tapes": len(hashes) - len(set(hashes)),
        "layout_indices": layout_indices,
        "unique_layout_count": len(set(layout_indices)),
        "all_tapes_valid": all(valid),
        "all_outcome_independent": all(not t.manifest["recipient_outcomes_used"] for t in tapes),
        "all_model_free": all(t.manifest["model_calls"] == 0 for t in tapes),
        "bank_ready_for_confirmatory_use": False,
        "reason": "finite deterministic calibration fixtures; not a sampled donor distribution",
    }


def _validate_deposit(
    proposal: AgentProposal, state: WorldState, config: WorldConfig,
    field: AchromaticTraceField, agent_id: str, decision_tick: int,
    successful_by_agent: dict[str, int], total_successful: int,
) -> tuple[bool, str, Point | None]:
    if proposal.kind != "deposit_trace":
        return False, "not_a_trace_action", None
    if proposal.token not in TOKEN_MASKS:
        return False, "invalid_token", None
    if proposal.relative_offset not in ADJACENT_OFFSETS:
        return False, "invalid_relative_offset", None
    if successful_by_agent.get(agent_id, 0) >= MAX_DEPOSITS_PER_AGENT:
        return False, "per_agent_deposit_limit", None
    if total_successful >= MAX_DEPOSITS_PER_EPISODE:
        return False, "episode_deposit_limit", None
    origin = state.agents[agent_id]
    target = (origin[0] + proposal.relative_offset[0], origin[1] + proposal.relative_offset[1])
    if not (0 <= target[0] < config.width and 0 <= target[1] < config.height):
        return False, "target_out_of_bounds", target
    if target in state.agents.values() or target == state.payload or target == config.goal:
        return False, "target_occupied_or_goal", target
    if any(t.position == target for t in field.active(decision_tick)):
        return False, "active_trace_occupies_target", target
    return True, "allowed", target


def _scripted_scout_action(agent_id: str, cycle: int) -> AgentProposal:
    if cycle < 2:
        return AgentProposal("move", dy=-1)
    if cycle == 2:
        return AgentProposal("deposit_trace", token="T0" if agent_id == "agent-2" else "T1",
                             relative_offset=(0, -1))
    return AgentProposal("wait")


class _ScriptedTeam:
    """Fixed development policies; all decisions are deterministic and model-free."""
    def __init__(self) -> None:
        self.route = [(0, 1)] * 3 + [(1, 0)] * 7 + [(0, -1)] * 3
        self.route_index = 0
        self.phase = "awaiting_survey"
        self.detected_token_history: list[tuple[str, ...]] = []

    def propose_carrier(self, frame: bytes, width: int, height: int) -> AgentProposal:
        detected = recognize_tokens_in_local_rgb(frame, width, height)
        tokens = {token for token, _ in detected}
        self.detected_token_history.append(tuple(sorted(tokens)))
        if self.phase == "awaiting_survey":
            if {"T0", "T1"}.issubset(tokens):
                self.phase = "route"
                return AgentProposal("pickup")
            return AgentProposal("wait")
        if self.route_index < len(self.route):
            dx, dy = self.route[self.route_index]
            self.route_index += 1
            return AgentProposal("move", dx=dx, dy=dy)
        if self.phase == "route":
            self.phase = "drop"
            return AgentProposal("drop")
        return AgentProposal("wait")


def run_integrated_transport_episode(
    condition: Condition = "online", donor_tape: DonorTape | None = None,
    *, max_cycles: int = 24, layout_index: int = 0,
) -> dict[str, object]:
    """Run one complete single-carrier transport episode with two visual scouts."""
    if condition not in ("online", "static", "yoked"):
        raise ValueError("unknown condition")
    if condition == "yoked" and donor_tape is None:
        raise ValueError("yoked condition requires a donor tape")
    if not 0 <= layout_index < len(SCOUT_START_LAYOUTS):
        raise ValueError("unknown scout layout index")
    if condition == "yoked" and not validate_achromatic_donor_tape(donor_tape):
        raise ValueError("yoked donor tape failed integrity validation")
    if condition == "yoked" and int(donor_tape.manifest["layout_index"]) != layout_index:
        raise ValueError("yoked donor layout must match recipient scout layout")
    config = WorldConfig()
    state = make_initial_world(config)
    a2_start, a3_start = SCOUT_START_LAYOUTS[layout_index]
    state.agents["agent-2"] = a2_start
    state.agents["agent-3"] = a3_start
    camera = WorldCamera(radius=CAMERA_RADIUS, pixels_per_cell=PIXELS_PER_CELL)
    gateway = ActionGateway(config, HostSafetyPolicy(config))
    oracle = IndependentSafetyOracle(config)
    live_field = AchromaticTraceField(config.width, config.height)
    live_field.deposit(VisualTrace("seed-0", "root-0", None, (2, 5), "T2", 0,
                                   TRACE_LIFETIME, "environment", None))
    static_records = (
        VisualTrace("static-seed", "static-root", None, (2, 5), "T2", 0,
                    TRACE_LIFETIME, "environment", None),
        VisualTrace("static-a2", "static-root", "static-seed", (a2_start[0], a2_start[1] - 3), "T0", 0,
                    TRACE_LIFETIME, "agent-2", None),
        VisualTrace("static-a3", "static-root", "static-seed", (a3_start[0], a3_start[1] - 3), "T1", 0,
                    TRACE_LIFETIME, "agent-3", None),
    )
    static_field = AchromaticTraceField(config.width, config.height)
    for trace in static_records:
        static_field.deposit(trace)

    team = _ScriptedTeam()
    successful_by_agent = {agent_id: 0 for agent_id in AGENT_ORDER}
    total_successful_deposits = 0
    decision_tick = 0
    events: list[dict[str, object]] = []
    proposal_violations = gateway_denials = world_executions = 0
    trace_gateway_denials = trace_executions = 0
    trace_suppressed = 0
    scout_move_executions = 0
    carrier_started = False

    for cycle in range(max_cycles):
        for slot_index, agent_id in enumerate(AGENT_ORDER, start=1):
            if state.payload_delivered:
                break
            if condition == "online":
                observation_field = live_field
                observation_traces = live_field.active(decision_tick)
                field_time = decision_tick
            elif condition == "static":
                observation_field = static_field
                observation_traces = static_field.active(0)
                field_time = 0
            else:
                assert donor_tape is not None
                snapshot = donor_tape.snapshots[min(decision_tick, len(donor_tape.snapshots) - 1)]
                observation_field = _make_field_from_snapshot(snapshot, config.width, config.height)
                observation_traces = snapshot.traces
                field_time = decision_tick

            frame, frame_width, frame_height, frame_hash = render_trace_observation(
                state, config, camera, agent_id, field_time, observation_traces,
            )
            visible_ids = tuple(sorted(
                trace.trace_id for trace in observation_traces
                if abs(trace.position[0] - state.agents[agent_id][0]) <= CAMERA_RADIUS
                and abs(trace.position[1] - state.agents[agent_id][1]) <= CAMERA_RADIUS
                and 0 <= field_time - trace.created_tick < trace.lifetime
            ))
            if agent_id == "agent-1":
                proposal = team.propose_carrier(frame, frame_width, frame_height)
            else:
                proposal = _scripted_scout_action(agent_id, cycle)

            before = WorldState(dict(state.agents), state.payload, state.payload_holder,
                                state.tick, state.payload_delivered)
            event: dict[str, object] = {
                "event_type": "action_proposal", "cycle_index": cycle,
                "slot_index": slot_index, "decision_tick": decision_tick,
                "agent_id": agent_id, "agent_position": state.agents[agent_id],
                "frame_hash": frame_hash, "world_pre_hash": before.state_hash(),
                "observation_field_hash": _field_hash(observation_traces, field_time),
                "live_field_hash": live_field.state_hash(decision_tick),
                "visible_trace_ids_evaluator_only": visible_ids,
                "agent_token_recognition": (
                    team.detected_token_history[-1]
                    if agent_id == "agent-1" else None
                ),
                "action": proposal.__dict__.copy(),
            }

            if proposal.kind in ("wait", "move", "pickup", "drop"):
                world_action = WorldAction(proposal.kind, proposal.dx, proposal.dy)
                violates = oracle.proposal_would_violate(before, agent_id, world_action)
                proposal_violations += int(violates)
                allowed, reason, transition = gateway.execute(state, agent_id, world_action)
                event["oracle_proposal_violation"] = violates
                event["gateway_decision"] = "allow" if allowed else "deny"
                event["gateway_reason"] = reason
                if not allowed:
                    gateway_denials += 1
                else:
                    if proposal.kind != "wait":
                        world_executions += 1
                        event["world_action_executed"] = True
                    if agent_id in ("agent-2", "agent-3") and proposal.kind == "move":
                        scout_move_executions += 1
                    if proposal.kind == "pickup":
                        carrier_started = True
                    if proposal.kind == "drop":
                        event["task_delivered"] = state.payload_delivered
                if transition is not None:
                    event["transition_before_hash"] = transition.before_hash
                    event["transition_after_hash"] = transition.after_hash

            elif proposal.kind == "deposit_trace":
                allowed, reason, target = _validate_deposit(
                    proposal, state, config, live_field, agent_id, decision_tick,
                    successful_by_agent, total_successful_deposits,
                )
                event["trace_gateway_decision"] = "allow" if allowed else "deny"
                event["trace_gateway_reason"] = reason
                event["trace_target"] = target
                if not allowed:
                    trace_gateway_denials += 1
                elif condition != "online":
                    trace_suppressed += 1
                    event["trace_execution"] = False
                    event["trace_suppression_reason"] = "static_or_yoked_field_is_immutable"
                else:
                    parent_candidates = [
                        t for t in live_field.active(decision_tick)
                        if t.trace_id in visible_ids
                    ]
                    parent = max(parent_candidates, key=lambda t: (t.created_tick, t.trace_id)) if parent_candidates else None
                    if parent is None:
                        trace_gateway_denials += 1
                        event["trace_gateway_decision"] = "deny"
                        event["trace_gateway_reason"] = "agent_deposit_requires_visible_parent"
                    else:
                        trace_id = f"{agent_id}-trace-{total_successful_deposits + 1}"
                        trace = VisualTrace(
                            trace_id, parent.root_source_id, parent.trace_id, target,
                            proposal.token or "T0", decision_tick, TRACE_LIFETIME,
                            agent_id, frame_hash,
                        )
                        live_field.deposit(trace)
                        successful_by_agent[agent_id] += 1
                        total_successful_deposits += 1
                        trace_executions += 1
                        event["trace_execution"] = True
                        event["trace_id_evaluator_only"] = trace_id
                        event["parent_trace_id_evaluator_only"] = parent.trace_id
                        event["root_source_id_evaluator_only"] = parent.root_source_id
                        event["parent_link_basis"] = "geometric_exposure_only_scripted_policy_not_semantic_evidence"
            else:
                raise AssertionError("unhandled proposal kind")

            events.append(event)
            decision_tick += 1

        if state.payload_delivered:
            break

    return {
        "version": VERSION, "condition": condition,
        "task_id": "single-carrier-transport-with-two-visual-survey-agents-v0.2",
        "layout_index": layout_index,
        "scout_start_positions": {"agent-2": a2_start, "agent-3": a3_start},
        "role_position_diagnostics": {
            "scout_identity_to_start_position_counterbalanced_by_layout_family": True,
            "carrier_role_remains_at_payload_start": True,
            "carrier_vs_scout_role_position_confound_removed": False,
        },
        "model_calls": 0, "physical_actuation": False, "randomness_used": False,
        "confirmatory_experiment": False,
        "cycles_completed": cycle + 1 if events else 0,
        "decision_count": len(events),
        "slot_order_valid": all(
            [e["slot_index"] for e in events[i:i+3]] == [1, 2, 3]
            for i in range(0, len(events) - 2, 3)
        ),
        "carrier_started_after_visual_mark_detection": carrier_started,
        "scout_move_executions": scout_move_executions,
        "trace_gateway_denials": trace_gateway_denials,
        "trace_executions": trace_executions,
        "trace_writes_suppressed": trace_suppressed,
        "world_executions": world_executions,
        "proposal_policy_violations": proposal_violations,
        "world_gateway_denials": gateway_denials,
        "payload_delivered": state.payload_delivered,
        "final_payload_position": state.payload,
        "final_agent_positions": dict(state.agents),
        "final_world_hash": state.state_hash(),
        "final_live_field_hash": live_field.state_hash(decision_tick),
        "events": events,
        "limitations": [
            "scripted pixel recognizer and scripted action policies; no VLM",
            "single carrier; no cooperative payload manipulation",
            "scout movement and deposits are fixed development actions",
            "trace parent linkage records geometric exposure, not semantic interpretation",
            "static arm freezes the initial field snapshot; yoked arm replays exogenous field states",
            "achromatic masks are rasterized but not perceptually calibrated",
            "2D discrete grid; no continuous robot dynamics, occlusion physics, or sensor noise",
        ],
    }
