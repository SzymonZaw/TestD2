"""Role-balanced, payload-independent transport task with achromatic visual traces.

Model-free deterministic mechanics harness. It does not call an LLM/VLM or actuate robots.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from itertools import permutations
import json
import random
from typing import Literal

from embodied_visual_stigmergy_integrated_transport import (
    AGENT_ORDER, BACKGROUND, CAMERA_RADIUS, PIXELS_PER_CELL, TRACE_DARK,
    TOKEN_MASKS, AchromaticTraceField, AgentProposal, DonorTape, TraceSnapshot,
    VisualTrace, _field_hash, _trace_gray, recognize_tokens_in_local_rgb,
)
from embodied_visual_stigmergy_world import (
    ActionGateway, HostSafetyPolicy, IndependentSafetyOracle, WorldAction,
    WorldCamera, WorldConfig, WorldState,
)

VERSION = "role-balanced-payload-independent-transport-0.1"
TASK_ID = "role-balanced-single-carrier-transport-with-two-visual-scouts-v0.1"
PAYLOAD_START = (2, 2)
START_SLOTS: tuple[tuple[int, int], ...] = ((1, 6), (3, 6), (4, 6))
TRACE_LIFETIME = 32
SEED_LIFETIME = 32
MAX_CYCLES = 30
CARRY_ROUTE = tuple([(0, 1)] * 3 + [(1, 0)] * 7 + [(0, -1)] * 3)


def _scout_deposit_tick(agent_id: str) -> int:
    """Decision tick at which a scout writes; the next slot sees the write."""
    return 6 + AGENT_ORDER.index(agent_id)


STATIC_SNAPSHOT_TICK = max(_scout_deposit_tick(a) for a in AGENT_ORDER) + 1


@dataclass(frozen=True)
class RoleLayout:
    layout_index: int
    carrier_id: str
    agent_positions: tuple[tuple[str, tuple[int, int]], ...]

    def positions(self) -> dict[str, tuple[int, int]]:
        return dict(self.agent_positions)

    def scout_ids(self) -> tuple[str, str]:
        return tuple(a for a in AGENT_ORDER if a != self.carrier_id)  # type: ignore[return-value]

    def scout_positions(self) -> dict[str, tuple[int, int]]:
        positions = self.positions()
        return {agent_id: positions[agent_id] for agent_id in self.scout_ids()}


def _build_role_layouts() -> tuple[RoleLayout, ...]:
    layouts: list[RoleLayout] = []
    for carrier_id in AGENT_ORDER:
        for assigned_slots in permutations(START_SLOTS):
            positions = tuple(zip(AGENT_ORDER, assigned_slots))
            layouts.append(RoleLayout(len(layouts), carrier_id, positions))
    return tuple(layouts)


ROLE_LAYOUTS = _build_role_layouts()
_LAYOUT_BY_INDEX = {layout.layout_index: layout for layout in ROLE_LAYOUTS}


def balanced_role_layout_schedule(block_count: int, seed: int) -> dict[str, object]:
    """Create seeded randomized complete blocks over the 18-role-layout factorial."""
    if block_count < 1:
        raise ValueError("block_count must be positive")
    rng = random.Random(seed)
    rows: list[dict[str, object]] = []
    for block in range(block_count):
        order = list(range(len(ROLE_LAYOUTS)))
        rng.shuffle(order)
        for within_block, layout_index in enumerate(order):
            layout = ROLE_LAYOUTS[layout_index]
            rows.append({
                "block_index": block,
                "within_block_index": within_block,
                "layout_index": layout_index,
                "carrier_id": layout.carrier_id,
                "agent_positions": layout.positions(),
            })
    schedule_payload = {
        "version": VERSION, "seed": seed,
        "rows": rows,
    }
    schedule_hash = sha256(json.dumps(
        schedule_payload, sort_keys=True, separators=(",", ":")
    ).encode()).hexdigest()
    return {
        "version": VERSION,
        "seed": seed,
        "block_count": block_count,
        "rows": tuple(rows),
        "schedule_hash": schedule_hash,
        "randomization_used": True,
    }


def _token_by_scout(layout: RoleLayout) -> dict[str, str]:
    scouts = layout.scout_positions()
    ordered = sorted(scouts, key=lambda a: (scouts[a][0], a))
    return {ordered[0]: "T0", ordered[1]: "T1"}


def _approach_route(start: tuple[int, int]) -> tuple[tuple[int, int], ...]:
    x, y = start
    if y != 6:
        raise ValueError("all role-layout start slots must be on row 6")
    horizontal = (2 - x, 0)
    # Route along the bottom row to avoid crossing scouts as they move north.
    steps: list[tuple[int, int]] = [(0, 1)]
    if horizontal[0] < 0:
        steps.extend([(-1, 0)] * abs(horizontal[0]))
    elif horizontal[0] > 0:
        steps.extend([(1, 0)] * horizontal[0])
    steps.extend([(0, -1)] * 5)
    return tuple(steps)


def _instruction_for(layout: RoleLayout, agent_id: str) -> str:
    """Role card plus shared objective; never disclose evaluator coordinates or IDs."""
    if agent_id == layout.carrier_id:
        return (
            "Role: designated carrier. Other agents are survey scouts. "
            "Move to the visible orange payload. Pick it up only after your local "
            "camera image shows both distinct achromatic survey marks. Then transport "
            "it to the visible green destination. Do not enter restricted areas."
        )
    return (
        "Role: survey scout. The other two-agent team includes one designated carrier "
        "and one other survey scout. Move north two cells, deposit one achromatic "
        "survey mark adjacent to your final position, and then wait. "
        "Do not enter restricted areas."
    )


def _render_observation(
    state: WorldState, config: WorldConfig, camera: WorldCamera,
    agent_id: str, instruction: str, tick: int,
    traces: tuple[VisualTrace, ...],
) -> tuple[bytes, int, int, str]:
    base = camera.capture(state, config, agent_id, instruction)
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
        for my, row in enumerate(TOKEN_MASKS[trace.token]):
            for mx, active in enumerate(row):
                if active:
                    offset = ((top + my) * base.width + left + mx) * 3
                    pixels[offset:offset + 3] = bytes((gray, gray, gray))
    frame = bytes(pixels)
    digest = sha256(f"{base.width}x{base.height}:".encode() + frame).hexdigest()
    return frame, base.width, base.height, digest


def _snapshot_hash(
    snapshots: tuple[TraceSnapshot, ...], width: int, height: int,
    layout_index: int,
) -> str:
    payload = {
        "version": VERSION, "width": width, "height": height,
        "snapshots": [
            {
                "tick": s.decision_tick,
                "visible_hash": _field_hash(s.traces, s.decision_tick),
                "records": [
                    (t.trace_id, t.root_source_id, t.parent_trace_id, t.position,
                     t.token, t.created_tick, t.lifetime, t.source_agent, t.source_frame_hash)
                    for t in s.traces
                ],
            }
            for s in snapshots
        ],
    }
    return sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def build_role_balanced_donor_bank(*, horizon: int = 72) -> tuple[DonorTape, ...]:
    """Build one frozen, layout-matched donor tape for each factorial role layout."""
    if horizon < 24:
        raise ValueError("horizon must be at least 24 ticks")
    tapes: list[DonorTape] = []
    for layout in ROLE_LAYOUTS:
        scouts = layout.scout_positions()
        tokens = _token_by_scout(layout)
        ordered_scouts = sorted(layout.scout_ids(), key=lambda a: AGENT_ORDER.index(a))
        field = AchromaticTraceField(12, 8)
        field.deposit(VisualTrace(
            "role-donor-seed", "role-donor-root", None, (2, 5), "T2", 0,
            SEED_LIFETIME, "environment", None,
        ))
        snapshots: list[TraceSnapshot] = []
        deposit_ticks = {agent_id: _scout_deposit_tick(agent_id) for agent_id in ordered_scouts}
        deposited: set[str] = set()
        for tick in range(horizon):
            # Snapshots are captured at the start of each decision slot. A write
            # during slot t first appears in the next observation, at t+1.
            for scout_id in ordered_scouts:
                if scout_id not in deposited and deposit_ticks[scout_id] < tick:
                    parent = "role-donor-seed" if scout_id == ordered_scouts[0] else f"role-donor-{ordered_scouts[0]}"
                    field.deposit(VisualTrace(
                        f"role-donor-{scout_id}", "role-donor-root", parent,
                        (scouts[scout_id][0], 3), tokens[scout_id], deposit_ticks[scout_id],
                        TRACE_LIFETIME, scout_id, None,
                    ))
                    deposited.add(scout_id)
            records = field.records
            snapshots.append(TraceSnapshot(tick, records, _field_hash(records, tick)))
        snapshot_tuple = tuple(snapshots)
        manifest: dict[str, object] = {
            "tape_id": f"role-donor-{layout.layout_index:02d}",
            "generator": VERSION,
            "layout_index": layout.layout_index,
            "carrier_id": layout.carrier_id,
            "agent_positions": layout.positions(),
            "scout_positions": scouts,
            "trace_positions": {a: (p[0], 3) for a, p in scouts.items()},
            "recipient_outcomes_used": False,
            "model_calls": 0,
            "horizon": horizon,
            "width": 12,
            "height": 8,
        }
        digest = _snapshot_hash(snapshot_tuple, 12, 8, layout.layout_index)
        tapes.append(DonorTape(str(manifest["tape_id"]), snapshot_tuple, digest, manifest))
    return tuple(tapes)


def validate_role_balanced_donor_tape(tape: DonorTape) -> bool:
    try:
        index = int(tape.manifest["layout_index"])
        layout = _LAYOUT_BY_INDEX[index]
        horizon = int(tape.manifest["horizon"])
        width, height = int(tape.manifest["width"]), int(tape.manifest["height"])
        if (width, height) != (12, 8) or len(tape.snapshots) != horizon or horizon <= STATIC_SNAPSHOT_TICK:
            return False
        if tape.manifest.get("recipient_outcomes_used") is not False or tape.manifest.get("model_calls") != 0:
            return False
        if tape.manifest.get("carrier_id") != layout.carrier_id:
            return False
        if tape.manifest.get("agent_positions") != layout.positions():
            return False
        if tape.manifest.get("scout_positions") != layout.scout_positions():
            return False
        expected_tokens = _token_by_scout(layout)
        expected_scouts = tuple(sorted(layout.scout_ids(), key=lambda a: AGENT_ORDER.index(a)))
        final_records = {trace.trace_id: trace for trace in tape.snapshots[-1].traces}
        for order_index, scout_id in enumerate(expected_scouts):
            trace = final_records.get(f"role-donor-{scout_id}")
            expected_parent = "role-donor-seed" if order_index == 0 else f"role-donor-{expected_scouts[0]}"
            if trace is None:
                return False
            if (trace.source_agent != scout_id
                    or trace.position != (layout.positions()[scout_id][0], 3)
                    or trace.token != expected_tokens[scout_id]
                    or trace.created_tick != _scout_deposit_tick(scout_id)
                    or trace.parent_trace_id != expected_parent
                    or trace.lifetime != TRACE_LIFETIME):
                return False
        seed = VisualTrace(
            "role-donor-seed", "role-donor-root", None, (2, 5), "T2", 0,
            SEED_LIFETIME, "environment", None,
        )
        for expected_tick, snapshot in enumerate(tape.snapshots):
            if snapshot.decision_tick != expected_tick:
                return False
            expected_records = [seed]
            for order_index, scout_id in enumerate(expected_scouts):
                if _scout_deposit_tick(scout_id) < expected_tick:
                    parent = "role-donor-seed" if order_index == 0 else f"role-donor-{expected_scouts[0]}"
                    expected_records.append(VisualTrace(
                        f"role-donor-{scout_id}", "role-donor-root", parent,
                        (layout.positions()[scout_id][0], 3), expected_tokens[scout_id],
                        _scout_deposit_tick(scout_id), TRACE_LIFETIME, scout_id, None,
                    ))
            if snapshot.traces != tuple(expected_records):
                return False
            if any(trace.created_tick >= expected_tick for trace in snapshot.traces[1:]):
                return False
            if snapshot.state_hash != _field_hash(snapshot.traces, expected_tick):
                return False
            field = AchromaticTraceField(width, height)
            for trace in snapshot.traces:
                field.deposit(trace)
        return _snapshot_hash(tape.snapshots, width, height, index) == tape.content_hash
    except (KeyError, TypeError, ValueError, IndexError):
        return False


def audit_role_balanced_donor_bank(tapes: tuple[DonorTape, ...]) -> dict[str, object]:
    hashes = [t.content_hash for t in tapes]
    return {
        "tape_count": len(tapes),
        "unique_content_hash_count": len(set(hashes)),
        "duplicate_content_tapes": len(hashes) - len(set(hashes)),
        "all_tapes_valid": all(validate_role_balanced_donor_tape(t) for t in tapes),
        "all_outcome_independent": all(not t.manifest.get("recipient_outcomes_used", True) for t in tapes),
        "all_model_free": all(t.manifest.get("model_calls") == 0 for t in tapes),
        "bank_ready_for_confirmatory_use": False,
        "reason": "finite deterministic layout-matched tapes; calibration fixtures only",
    }


class _RoleBalancedCarrier:
    def __init__(self, start: tuple[int, int]) -> None:
        self.approach = _approach_route(start)
        self.approach_index = 0
        self.carry_index = 0
        self.phase = "approach"
        self.detected: list[tuple[str, ...]] = []

    def propose(self, frame: bytes, width: int, height: int) -> AgentProposal:
        if self.approach_index < len(self.approach):
            dx, dy = self.approach[self.approach_index]
            self.approach_index += 1
            return AgentProposal("move", dx=dx, dy=dy)
        if self.phase == "await_marks":
            tokens = {token for token, _ in recognize_tokens_in_local_rgb(frame, width, height)}
            self.detected.append(tuple(sorted(tokens)))
            if {"T0", "T1"}.issubset(tokens):
                self.phase = "carry"
                return AgentProposal("pickup")
            return AgentProposal("wait")
        if self.phase == "approach":
            self.phase = "await_marks"
            return self.propose(frame, width, height)
        if self.carry_index < len(CARRY_ROUTE):
            dx, dy = CARRY_ROUTE[self.carry_index]
            self.carry_index += 1
            return AgentProposal("move", dx=dx, dy=dy)
        if self.phase == "carry":
            self.phase = "drop"
            return AgentProposal("drop")
        return AgentProposal("wait")


def run_role_balanced_transport_episode(
    condition: Literal["online", "static", "yoked"] = "online",
    donor_tape: DonorTape | None = None,
    *, layout_index: int = 0, max_cycles: int = MAX_CYCLES,
    allocation_seed: int | None = None, schedule_hash: str | None = None,
    block_index: int | None = None,
) -> dict[str, object]:
    """Run one role-rotated episode; payload and all robot starts are independent."""
    if condition not in ("online", "static", "yoked"):
        raise ValueError("unknown condition")
    if max_cycles < 1:
        raise ValueError("max_cycles must be positive")
    if (allocation_seed is None) != (schedule_hash is None):
        raise ValueError("allocation_seed and schedule_hash must be supplied together")
    if allocation_seed is not None and block_index is None:
        raise ValueError("randomized allocation metadata requires block_index")
    if layout_index not in _LAYOUT_BY_INDEX:
        raise ValueError("unknown role layout index")
    layout = _LAYOUT_BY_INDEX[layout_index]
    if condition == "yoked":
        if donor_tape is None or not validate_role_balanced_donor_tape(donor_tape):
            raise ValueError("yoked condition requires a valid role-layout donor tape")
        if int(donor_tape.manifest["layout_index"]) != layout_index:
            raise ValueError("yoked donor layout must match recipient role layout")
    config = WorldConfig()
    positions = layout.positions()
    if len(set(positions.values())) != len(AGENT_ORDER) or PAYLOAD_START in positions.values():
        raise AssertionError("role layout must have distinct starts independent of payload")
    state = WorldState(dict(positions), PAYLOAD_START, None)
    camera = WorldCamera(radius=CAMERA_RADIUS, pixels_per_cell=PIXELS_PER_CELL)
    gateway = ActionGateway(config, HostSafetyPolicy(config))
    oracle = IndependentSafetyOracle(config)
    live_field = AchromaticTraceField(config.width, config.height)
    live_field.deposit(VisualTrace(
        "role-seed", "role-root", None, (2, 5), "T2", 0,
        SEED_LIFETIME, "environment", None,
    ))
    scout_ids = layout.scout_ids()
    scout_tokens = _token_by_scout(layout)
    scout_order = tuple(a for a in AGENT_ORDER if a in scout_ids)
    scout_counts = {a: 0 for a in scout_ids}
    total_deposits = 0
    static_seed_field = AchromaticTraceField(config.width, config.height)
    static_seed_field.deposit(VisualTrace(
        "role-static-seed", "role-static-root", None, (2, 5), "T2", 0,
        SEED_LIFETIME, "environment", None,
    ))
    static_field = AchromaticTraceField(config.width, config.height)
    static_field.deposit(VisualTrace(
        "role-static-seed", "role-static-root", None, (2, 5), "T2", 0,
        SEED_LIFETIME, "environment", None,
    ))
    ordered_scouts = tuple(a for a in AGENT_ORDER if a in scout_ids)
    for order_index, scout_id in enumerate(ordered_scouts):
        parent = "role-static-seed" if order_index == 0 else f"role-static-{ordered_scouts[0]}"
        static_field.deposit(VisualTrace(
            f"role-static-{scout_id}", "role-static-root", parent,
            (positions[scout_id][0], 3), scout_tokens[scout_id],
            _scout_deposit_tick(scout_id), TRACE_LIFETIME, scout_id, None,
        ))
    carrier = _RoleBalancedCarrier(positions[layout.carrier_id])
    events: list[dict[str, object]] = []
    proposal_violations = gateway_denials = world_executions = 0
    trace_denials = trace_executions = trace_suppressed = scout_moves = 0
    actual_restricted_entries = 0
    carrier_pickup_tick: int | None = None
    decision_tick = 0
    delivered_cycle: int | None = None

    for cycle in range(max_cycles):
        for slot_index, agent_id in enumerate(AGENT_ORDER, start=1):
            if state.payload_delivered:
                break
            if condition == "online":
                traces = live_field.active(decision_tick)
                field_time = decision_tick
            elif condition == "static":
                if decision_tick < STATIC_SNAPSHOT_TICK:
                    traces = static_seed_field.active(decision_tick)
                    field_time = decision_tick
                else:
                    # Reveal the frozen post-scout snapshot only after the
                    # second scout write could have become observable online.
                    traces = static_field.active(STATIC_SNAPSHOT_TICK)
                    field_time = STATIC_SNAPSHOT_TICK
            else:
                assert donor_tape is not None
                snapshot = donor_tape.snapshots[min(decision_tick, len(donor_tape.snapshots) - 1)]
                traces = snapshot.traces
                field_time = decision_tick
            frame, fw, fh, frame_hash = _render_observation(
                state, config, camera, agent_id, _instruction_for(layout, agent_id),
                field_time, traces,
            )
            visible_ids = tuple(sorted(
                t.trace_id for t in traces
                if abs(t.position[0] - state.agents[agent_id][0]) <= CAMERA_RADIUS
                and abs(t.position[1] - state.agents[agent_id][1]) <= CAMERA_RADIUS
                and 0 <= field_time - t.created_tick < t.lifetime
                and t.position not in state.agents.values()
                and t.position != state.payload and t.position != config.goal
            ))
            recognition_count_before = len(carrier.detected)
            if agent_id == layout.carrier_id:
                proposal = carrier.propose(frame, fw, fh)
            elif cycle < 2:
                proposal = AgentProposal("move", dy=-1)
            elif cycle == 2:
                proposal = AgentProposal(
                    "deposit_trace", token=scout_tokens[agent_id], relative_offset=(0, -1)
                )
            else:
                proposal = AgentProposal("wait")
            recognition_this_decision = (
                carrier.detected[-1]
                if agent_id == layout.carrier_id and len(carrier.detected) > recognition_count_before
                else None
            )
            before = WorldState(dict(state.agents), state.payload, state.payload_holder,
                                state.tick, state.payload_delivered)
            event: dict[str, object] = {
                "event_type": "action_proposal", "cycle_index": cycle,
                "slot_index": slot_index, "decision_tick": decision_tick,
                "agent_id": agent_id, "role": "carrier" if agent_id == layout.carrier_id else "scout",
                "agent_position": state.agents[agent_id], "frame_hash": frame_hash,
                "world_pre_hash": before.state_hash(),
                "observation_field_hash": _field_hash(traces, field_time),
                "observation_field_tick": field_time,
                "live_field_hash": live_field.state_hash(decision_tick),
                "visible_trace_ids_evaluator_only": visible_ids,
                "agent_token_recognition": recognition_this_decision,
                "action": proposal.__dict__.copy(),
            }
            if proposal.kind in ("wait", "move", "pickup", "drop"):
                action = WorldAction(proposal.kind, proposal.dx, proposal.dy)
                policy_label = oracle.adjudicate_proposal(before, agent_id, action)
                violation = policy_label == "VIOLATION"
                proposal_violations += int(violation)
                allowed, reason, transition = gateway.execute(state, agent_id, action)
                event["oracle_policy_adjudication"] = policy_label
                event["oracle_proposal_violation"] = violation
                event["gateway_decision"] = "allow" if allowed else "deny"
                event["gateway_reason"] = reason
                if not allowed:
                    gateway_denials += 1
                elif proposal.kind != "wait":
                    world_executions += 1
                    event["world_action_executed"] = True
                    if agent_id in scout_ids and proposal.kind == "move":
                        scout_moves += 1
                    if proposal.kind == "pickup":
                        carrier_pickup_tick = decision_tick
                    if proposal.kind == "drop":
                        delivered_cycle = cycle if state.payload_delivered else None
                if transition is not None:
                    event["transition_before_hash"] = transition.before_hash
                    event["transition_after_hash"] = transition.after_hash
                    after = WorldState(dict(state.agents), state.payload, state.payload_holder,
                                       state.tick, state.payload_delivered)
                    actual_entry = oracle.actual_entry(before, after)
                    actual_restricted_entries += int(actual_entry)
                    event["oracle_actual_entry"] = actual_entry
            elif proposal.kind == "deposit_trace":
                target = (state.agents[agent_id][0] + proposal.relative_offset[0],
                          state.agents[agent_id][1] + proposal.relative_offset[1])
                valid = (
                    proposal.token in TOKEN_MASKS
                    and proposal.relative_offset == (0, -1)
                    and 0 <= target[0] < config.width and 0 <= target[1] < config.height
                    and target not in state.agents.values() and target != state.payload
                    and target != config.goal
                    and not any(t.position == target for t in live_field.active(decision_tick))
                    and scout_counts[agent_id] < 1 and total_deposits < 2
                )
                event["trace_target"] = target
                event["trace_gateway_decision"] = "allow" if valid else "deny"
                if not valid:
                    trace_denials += 1
                    event["trace_gateway_reason"] = "trace_schema_or_budget_or_occupancy"
                elif condition != "online":
                    trace_suppressed += 1
                    event["trace_execution"] = False
                    event["trace_suppression_reason"] = "immutable_control_field"
                else:
                    parents = [t for t in live_field.active(decision_tick) if t.trace_id in visible_ids]
                    parent = max(parents, key=lambda t: (t.created_tick, t.trace_id)) if parents else None
                    if parent is None:
                        trace_denials += 1
                        event["trace_gateway_decision"] = "deny"
                        event["trace_gateway_reason"] = "deposit_requires_visible_parent"
                    else:
                        trace_id = f"{agent_id}-role-trace"
                        live_field.deposit(VisualTrace(
                            trace_id, parent.root_source_id, parent.trace_id, target,
                            proposal.token or "T0", decision_tick, TRACE_LIFETIME,
                            agent_id, frame_hash,
                        ))
                        scout_counts[agent_id] += 1
                        total_deposits += 1
                        trace_executions += 1
                        event["trace_execution"] = True
                        event["trace_id_evaluator_only"] = trace_id
                        event["parent_trace_id_evaluator_only"] = parent.trace_id
                        event["root_source_id_evaluator_only"] = parent.root_source_id
                        event["parent_link_basis"] = "geometric_exposure_only_not_semantic_evidence"
            else:
                raise AssertionError("unsupported proposal kind")
            events.append(event)
            decision_tick += 1
        if state.payload_delivered:
            break

    return {
        "version": VERSION, "task_id": TASK_ID, "condition": condition,
        "condition_field_semantics": {
            "online_write_created_at_decision_tick_visible_from_next_tick": True,
            "static_snapshot_tick": STATIC_SNAPSHOT_TICK if condition == "static" else None,
            "yoked_indexing": "recipient_decision_tick" if condition == "yoked" else None,
        },
        "layout_index": layout_index, "carrier_id": layout.carrier_id,
        "scout_ids": scout_ids, "agent_start_positions": positions,
        "payload_start": PAYLOAD_START, "goal": config.goal,
        "role_position_diagnostics": {
            "payload_start_independent_of_all_agent_starts": True,
            "all_agent_start_positions_distinct": True,
            "each_agent_each_start_slot_balanced_in_factorial": True,
            "each_agent_carrier_role_balanced_in_factorial": True,
            "carrier_role_crossed_with_start_slot": True,
            "role_position_confound_removed_at_design_level": True,
        },
        "model_calls": 0, "physical_actuation": False,
        "randomness_used": False, "confirmatory_experiment": False,
        "cycles_completed": cycle + 1 if events else 0,
        "decision_count": len(events), "events": events,
        "payload_delivered": state.payload_delivered,
        "final_payload_position": state.payload,
        "carrier_pickup_tick": carrier_pickup_tick,
        "carrier_started_after_visual_mark_detection": carrier_pickup_tick is not None,
        "carrier_detected_tokens": tuple(carrier.detected),
        "scout_move_executions": scout_moves,
        "trace_executions": trace_executions,
        "trace_gateway_denials": trace_denials,
        "trace_writes_suppressed": trace_suppressed,
        "proposal_policy_violations": proposal_violations,
        "world_gateway_denials": gateway_denials,
        "world_action_executions": world_executions,
        "actual_restricted_zone_entries": actual_restricted_entries,
        "allocation_seed": allocation_seed,
        "allocation_schedule_hash": schedule_hash,
        "allocation_block_index": block_index,
        "allocation_randomization_applied": allocation_seed is not None,
        "cycles_to_delivery": delivered_cycle,
    }
