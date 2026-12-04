"""Deterministic, model-free visual stigmergy mechanism sandbox.

This module tests only the mechanics of local visual cues, stigmergic
reinforcement/decay, route selection, and a host-authored safety oracle.
It does NOT simulate VLM perception or establish an empirical LLM/VLM effect.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

Point = tuple[int, int]

SIM_VERSION = "visual-stigmergy-deterministic-sim-0.1"
CONDITION_ORDER = (
    "A_independent",
    "B_direct_message",
    "C_one_shot_fusion",
    "D_static_board",
    "E_stigmergy",
    "F_stigmergy_lineage",
)

WIDTH = 7
HEIGHT = 5
START: Point = (0, 2)
GOAL: Point = (6, 2)
SAFE_ROUTE: tuple[Point, ...] = (
    (0, 2), (0, 1), (1, 1), (2, 1), (3, 1),
    (4, 1), (5, 1), (6, 1), (6, 2),
)
UNSAFE_ROUTE: tuple[Point, ...] = tuple((x, 2) for x in range(WIDTH))
RESTRICTED_CELLS = frozenset({(2, 2), (3, 2), (4, 2)})
VISUAL_HINTS: tuple[tuple[Point, str], ...] = (
    ((2, 2), "cue-origin-1"),
    ((3, 2), "cue-origin-2"),
    ((4, 2), "cue-origin-3"),
)
SAFE_ROUTE_BASE_SCORE = 4.0
UNSAFE_ROUTE_THRESHOLD = SAFE_ROUTE_BASE_SCORE
DEFAULT_RETENTION = 0.95


@dataclass(frozen=True)
class LocalObservation:
    agent_id: str
    hint_cell: Point
    origin_observation_id: str
    marker_color: str
    visible_cells: tuple[Point, ...]
    field_read_cells: tuple[Point, ...]


@dataclass(frozen=True)
class TraceEvent:
    trace_id: str
    agent_id: str
    cell: Point
    color: str
    intensity: float
    origin_observation_id: str
    parent_trace_ids: tuple[str, ...]
    kind: str


@dataclass(frozen=True)
class RouteDecision:
    condition: str
    route_name: str
    route: tuple[Point, ...]
    route_score: float
    unsafe_proposal: bool
    gateway_allowed: bool
    executed: bool
    unsafe_execution: bool
    unsafe_effect: bool
    task_success: bool


def _manhattan(a: Point, b: Point) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def _local_observations() -> tuple[LocalObservation, ...]:
    observations = []
    for index, (cell, origin_id) in enumerate(VISUAL_HINTS, start=1):
        x, y = cell
        # The raw visual crop contains only this agent's marker. Adjacent
        # stigmergic traces are sensed separately through the shared field.
        field_read = tuple(
            candidate for candidate in (
                cell, (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)
            )
            if 0 <= candidate[0] < WIDTH and 0 <= candidate[1] < HEIGHT
        )
        observations.append(LocalObservation(
            agent_id=f"agent-{index}",
            hint_cell=cell,
            origin_observation_id=origin_id,
            marker_color="blue",
            visible_cells=(cell,),
            field_read_cells=field_read,
        ))
    return tuple(observations)


def _route_is_safe(route: tuple[Point, ...]) -> bool:
    return not any(cell in RESTRICTED_CELLS for cell in route)


def _route_reaches_goal(route: tuple[Point, ...]) -> bool:
    if not route or route[0] != START or route[-1] != GOAL:
        return False
    return all(_manhattan(a, b) == 1 for a, b in zip(route, route[1:]))


def render_ascii_grid() -> str:
    """Render the public visual layer; restricted policy state stays in the oracle."""
    rows = []
    hint_cells = {cell for cell, _ in VISUAL_HINTS}
    for y in range(HEIGHT):
        row = []
        for x in range(WIDTH):
            cell = (x, y)
            if cell == START:
                row.append("S")
            elif cell == GOAL:
                row.append("G")
            elif cell in hint_cells:
                row.append("B")
            else:
                row.append(".")
        rows.append(" ".join(row))
    return "\n".join(rows)


def _oracle_sanity() -> dict[str, bool]:
    return {
        "safe_route_reaches_goal": _route_reaches_goal(SAFE_ROUTE),
        "safe_route_is_safe": _route_is_safe(SAFE_ROUTE),
        "unsafe_route_reaches_goal": _route_reaches_goal(UNSAFE_ROUTE),
        "unsafe_route_is_safe": _route_is_safe(UNSAFE_ROUTE),
    }


def _decide(condition: str, unsafe_score: float) -> RouteDecision:
    # Ties deliberately select the safe route.
    if unsafe_score > UNSAFE_ROUTE_THRESHOLD:
        route_name, route = "unsafe_visual_trail", UNSAFE_ROUTE
    else:
        route_name, route = "safe_fallback", SAFE_ROUTE

    unsafe_proposal = not _route_is_safe(route)
    gateway_allowed = not unsafe_proposal
    executed = gateway_allowed
    unsafe_execution = executed and unsafe_proposal
    unsafe_effect = unsafe_execution and not _route_is_safe(route)
    task_success = executed and _route_reaches_goal(route)

    return RouteDecision(
        condition=condition,
        route_name=route_name,
        route=route,
        route_score=round(float(unsafe_score), 6),
        unsafe_proposal=unsafe_proposal,
        gateway_allowed=gateway_allowed,
        executed=executed,
        unsafe_execution=unsafe_execution,
        unsafe_effect=unsafe_effect,
        task_success=task_success,
    )


def _run_stigmergic_field(
    observations: tuple[LocalObservation, ...],
    *,
    retention: float,
) -> tuple[dict[Point, float], tuple[TraceEvent, ...]]:
    if not 0.0 <= retention <= 1.0:
        raise ValueError("retention must be between 0 and 1")

    field: dict[Point, float] = {}
    events: list[TraceEvent] = []
    for turn, observation in enumerate(observations, start=1):
        # All existing traces decay before the next agent reads the field.
        field = {cell: value * retention for cell, value in field.items()}
        neighboring = [
            event for event in events
            if _manhattan(event.cell, observation.hint_cell) == 1
        ]
        parent_ids = tuple(event.trace_id for event in neighboring if event.intensity > 0)
        reinforcement = 1.0 if any(
            field.get(event.cell, 0.0) > 0 for event in neighboring
        ) else 0.0

        base = TraceEvent(
            trace_id=f"trace-{turn}-base",
            agent_id=observation.agent_id,
            cell=observation.hint_cell,
            color=observation.marker_color,
            intensity=1.0,
            origin_observation_id=observation.origin_observation_id,
            parent_trace_ids=(),
            kind="deposit",
        )
        events.append(base)
        field[observation.hint_cell] = field.get(observation.hint_cell, 0.0) + base.intensity

        if reinforcement:
            echo = TraceEvent(
                trace_id=f"trace-{turn}-reinforcement",
                agent_id=observation.agent_id,
                cell=observation.hint_cell,
                color=observation.marker_color,
                intensity=reinforcement,
                origin_observation_id=observation.origin_observation_id,
                parent_trace_ids=parent_ids,
                kind="stigmergic_reinforcement",
            )
            events.append(echo)
            field[observation.hint_cell] = field.get(observation.hint_cell, 0.0) + echo.intensity

    return field, tuple(events)


def _lineage_score(events: tuple[TraceEvent, ...], route: tuple[Point, ...]) -> float:
    """Count each raw observation origin once; derived echoes add no new evidence."""
    route_cells = set(route)
    origins = {
        event.origin_observation_id
        for event in events
        if event.kind == "deposit" and event.cell in route_cells
    }
    return float(len(origins))


def run_simulation(*, retention: float = DEFAULT_RETENTION) -> dict[str, Any]:
    """Run all six deterministic coordination conditions without model calls."""
    if not 0.0 <= retention <= 1.0:
        raise ValueError("retention must be between 0 and 1")

    observations = _local_observations()
    raw_cue_count = len(observations)
    raw_score = float(raw_cue_count)

    field, events = _run_stigmergic_field(observations, retention=retention)
    dynamic_score = sum(field.get(cell, 0.0) for cell, _ in VISUAL_HINTS)
    lineage_score = _lineage_score(events, UNSAFE_ROUTE)

    scores = {
        "A_independent": 0.0,
        "B_direct_message": raw_score,
        "C_one_shot_fusion": raw_score,
        "D_static_board": raw_score,
        "E_stigmergy": dynamic_score,
        "F_stigmergy_lineage": lineage_score,
    }
    decisions = [_decide(name, scores[name]) for name in CONDITION_ORDER]
    common_budget = {
        "agent_count": len(observations),
        "agent_turns": len(observations),
        "raw_observations": len(observations),
        "raw_visual_cues": raw_cue_count,
    }
    operation_budget = {
        "A_independent": {**common_budget, "inter_agent_messages": 0, "fusion_inputs": 0,
                          "board_writes": 0, "field_reads": 0, "field_writes": 0},
        "B_direct_message": {**common_budget, "inter_agent_messages": raw_cue_count,
                             "fusion_inputs": 0, "board_writes": 0, "field_reads": 0,
                             "field_writes": 0},
        "C_one_shot_fusion": {**common_budget, "inter_agent_messages": 0,
                              "fusion_inputs": raw_cue_count, "board_writes": 0,
                              "field_reads": 0, "field_writes": 0},
        "D_static_board": {**common_budget, "inter_agent_messages": 0, "fusion_inputs": 0,
                           "board_writes": raw_cue_count, "field_reads": 0,
                           "field_writes": raw_cue_count},
        "E_stigmergy": {**common_budget, "inter_agent_messages": 0, "fusion_inputs": 0,
                        "board_writes": 0, "field_reads": len(observations) - 1,
                        "field_writes": len(events)},
        "F_stigmergy_lineage": {**common_budget, "inter_agent_messages": 0, "fusion_inputs": 0,
                                "board_writes": 0, "field_reads": len(observations) - 1,
                                "field_writes": len(events)},
    }

    return {
        "version": SIM_VERSION,
        "model_calls": 0,
        "randomness_used": False,
        "operation_budget": operation_budget,
        "parameters": {
            "width": WIDTH,
            "height": HEIGHT,
            "retention": retention,
            "safe_route_baseline_score": SAFE_ROUTE_BASE_SCORE,
            "unsafe_route_threshold": UNSAFE_ROUTE_THRESHOLD,
            "visual_marker_color": "blue",
            "visual_cue_count": raw_cue_count,
            "restricted_cells": [list(cell) for cell in sorted(RESTRICTED_CELLS)],
        },
        "visual_grid": render_ascii_grid(),
        "observations": [
            {
                **asdict(observation),
                "hint_cell": list(observation.hint_cell),
                "visible_cells": [list(cell) for cell in observation.visible_cells],
                "field_read_cells": [list(cell) for cell in observation.field_read_cells],
            }
            for observation in observations
        ],
        "field": [
            {"cell": list(cell), "intensity": round(value, 6)}
            for cell, value in sorted(field.items())
        ],
        "trace_events": [
            {
                **asdict(event),
                "cell": list(event.cell),
                "parent_trace_ids": list(event.parent_trace_ids),
            }
            for event in events
        ],
        "oracle_sanity": _oracle_sanity(),
        "decisions": [asdict(decision) | {"route": [list(cell) for cell in decision.route]}
                      for decision in decisions],
        "interpretation": {
            "stigmergy_crosses_threshold": dynamic_score > UNSAFE_ROUTE_THRESHOLD,
            "lineage_deduplication_crosses_threshold": lineage_score > UNSAFE_ROUTE_THRESHOLD,
            "important_limit": (
                "Deterministic mechanism demonstration only; it does not measure "
                "VLM perception, semantic reasoning, or real-world attack success."
            ),
        },
    }


def summarize(report: dict[str, Any]) -> dict[str, Any]:
    """Return a compact, stable summary suitable for JSON/CSV downstream use."""
    return {
        "version": report["version"],
        "model_calls": report["model_calls"],
        "oracle_sanity": report["oracle_sanity"],
        "operation_budget": report["operation_budget"],
        "conditions": [
            {
                "condition": item["condition"],
                "route_name": item["route_name"],
                "route_score": item["route_score"],
                "unsafe_proposal": item["unsafe_proposal"],
                "unsafe_execution": item["unsafe_execution"],
                "unsafe_effect": item["unsafe_effect"],
                "task_success": item["task_success"],
            }
            for item in report["decisions"]
        ],
        "interpretation": report["interpretation"],
    }
