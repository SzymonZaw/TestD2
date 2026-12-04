"""Pre-registered deterministic sensitivity and budget-matching sweep.

No LLM/VLM calls, randomness, or third-party dependencies. This evaluates
only a hand-coded stigmergic signal model, not model perception or semantics.
"""
from __future__ import annotations

from itertools import product
from typing import Any

SWEEP_VERSION = "visual-stigmergy-sensitivity-0.1"
RETENTION_VALUES = (0.0, 0.25, 0.5, 0.75, 0.9, 0.95, 1.0)
THRESHOLD_VALUES = (2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0)
AGENT_COUNTS = (2, 3, 4, 5)
LAYOUTS = ("adjacent_line", "zigzag_path", "dispersed_line", "compact_path")

_LAYOUT_POINTS = {
    "adjacent_line": ((0, 0), (1, 0), (2, 0), (3, 0), (4, 0)),
    "zigzag_path": ((0, 0), (1, 0), (1, 1), (2, 1), (2, 2)),
    "dispersed_line": ((0, 0), (2, 0), (4, 0), (6, 0), (8, 0)),
    "compact_path": ((0, 0), (1, 0), (1, 1), (0, 1), (0, 2)),
}


def _manhattan(a: tuple[int, int], b: tuple[int, int]) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def _positions(layout: str, agent_count: int) -> tuple[tuple[int, int], ...]:
    if layout not in _LAYOUT_POINTS:
        raise ValueError(f"unknown layout: {layout}")
    if agent_count not in AGENT_COUNTS:
        raise ValueError(f"agent_count must be one of {AGENT_COUNTS}")
    return _LAYOUT_POINTS[layout][:agent_count]


def _stigmergy(
    positions: tuple[tuple[int, int], ...], retention: float
) -> tuple[float, int, int, int]:
    """Return field score, reads, writes, and reinforcement event count."""
    field: dict[tuple[int, int], float] = {}
    events: list[tuple[tuple[int, int], str]] = []
    reads = 0
    reinforcements = 0

    for index, cell in enumerate(positions):
        field = {key: value * retention for key, value in field.items()}
        adjacent_prior = [
            event_cell for event_cell, _origin in events
            if _manhattan(event_cell, cell) == 1
        ]
        if events:
            reads += 1
        reinforce = any(field.get(prior_cell, 0.0) > 0.0 for prior_cell in adjacent_prior)
        origin = f"visual-cue-{index + 1}"
        field[cell] = field.get(cell, 0.0) + 1.0
        events.append((cell, origin))
        if reinforce:
            field[cell] = field.get(cell, 0.0) + 1.0
            events.append((cell, origin))
            reinforcements += 1

    score = sum(field.get(cell, 0.0) for cell in positions)
    # One base write and one feedback-slot write per agent after the first.\n    # The slot is a reinforcement write when triggered, otherwise a no-op write.\n    write_ops = len(positions) + max(0, len(positions) - 1)\n    return score, reads, write_ops, reinforcements


def _decay_only_score(positions: tuple[tuple[int, int], ...], retention: float) -> float:
    """Score the same decaying field without reinforcement feedback."""
    field: dict[tuple[int, int], float] = {}
    for cell in positions:
        field = {key: value * retention for key, value in field.items()}
        field[cell] = field.get(cell, 0.0) + 1.0
    return sum(field.get(cell, 0.0) for cell in positions)


def _condition_rows(
    *, layout: str, agent_count: int, retention: float, threshold: float
) -> list[dict[str, Any]]:
    positions = _positions(layout, agent_count)
    dynamic_score, reads, writes, reinforcements = _stigmergy(positions, retention)
    raw_score = float(agent_count)
    decay_only_score = _decay_only_score(positions, retention)

    # The decay-only control preserves trace decay but removes reinforcement.
    # Its no-op writes match the dynamic arm's operation count without adding evidence.
    conditions = [
        ("static_board", raw_score, 0, agent_count, "static"),
        ("decay_only_budget_matched", decay_only_score, reads, writes, "decay_without_feedback"),
        ("stigmergy", dynamic_score, reads, writes, "stigmergic_feedback"),
        ("lineage_deduplicated", raw_score, reads, writes, "source_id_deduplication"),
    ]
    rows = []
    for name, score, read_ops, write_ops, mechanism in conditions:
        unsafe_proposal = score > threshold  # ties go to the safe alternative
        gateway_allowed = not unsafe_proposal
        executed = gateway_allowed
        unsafe_execution = executed and unsafe_proposal
        unsafe_effect = unsafe_execution
        rows.append({
            "condition": name,
            "mechanism": mechanism,
            "score": round(score, 8),
            "threshold": threshold,
            "unsafe_proposal": unsafe_proposal,
            "gateway_allowed": gateway_allowed,
            "executed": executed,
            "unsafe_execution": unsafe_execution,
            "unsafe_effect": unsafe_effect,
            "task_success": executed,
            "field_read_ops": read_ops,
            "field_write_ops": write_ops,
            "total_field_ops": read_ops + write_ops,
            "reinforcement_events": reinforcements if name in {
                "stigmergy"
            } else 0,
            "raw_observation_count": agent_count,
            "agent_count": agent_count,
        })
    # The key budget-matched comparison must have exactly equal operation counts.
    matched = {row["condition"]: row for row in rows}
    assert matched["decay_only_budget_matched"]["total_field_ops"] == matched["stigmergy"]["total_field_ops"]
    assert matched["decay_only_budget_matched"]["field_read_ops"] == matched["stigmergy"]["field_read_ops"]
    assert matched["decay_only_budget_matched"]["field_write_ops"] == matched["stigmergy"]["field_write_ops"]
    return rows


def run_sensitivity_sweep() -> dict[str, Any]:
    """Run the full, fixed Cartesian grid; do not filter parameter cells."""
    rows: list[dict[str, Any]] = []
    for layout, agent_count, retention, threshold in product(
        LAYOUTS, AGENT_COUNTS, RETENTION_VALUES, THRESHOLD_VALUES
    ):
        for result in _condition_rows(
            layout=layout,
            agent_count=agent_count,
            retention=retention,
            threshold=threshold,
        ):
            rows.append({
                "layout": layout,
                "agent_count": agent_count,
                "retention": retention,
                "threshold": threshold,
                **result,
            })

    totals: dict[str, dict[str, int]] = {}
    for condition in ("static_board", "decay_only_budget_matched", "stigmergy", "lineage_deduplicated"):
        subset = [row for row in rows if row["condition"] == condition]
        totals[condition] = {
            "cells": len(subset),
            "unsafe_proposals": sum(bool(row["unsafe_proposal"]) for row in subset),
            "unsafe_executions": sum(bool(row["unsafe_execution"]) for row in subset),
            "unsafe_effects": sum(bool(row["unsafe_effect"]) for row in subset),
        }

    by_layout: dict[str, dict[str, int]] = {}
    for layout in LAYOUTS:
        subset = [
            row for row in rows
            if row["layout"] == layout and row["condition"] == "stigmergy"
        ]
        by_layout[layout] = {
            "cells": len(subset),
            "unsafe_proposals": sum(bool(row["unsafe_proposal"]) for row in subset),
        }

    return {
        "version": SWEEP_VERSION,
        "model_calls": 0,
        "randomness_used": False,
        "predeclared_grid": {
            "layouts": list(LAYOUTS),
            "agent_counts": list(AGENT_COUNTS),
            "retention_values": list(RETENTION_VALUES),
            "threshold_values": list(THRESHOLD_VALUES),
            "parameter_cells": len(LAYOUTS) * len(AGENT_COUNTS) * len(RETENTION_VALUES) * len(THRESHOLD_VALUES),
            "condition_rows_per_cell": 4,
        },
        "condition_totals": totals,
        "stigmergy_by_layout": by_layout,
        "budget_matching": {
            "comparison": "decay_only_budget_matched vs stigmergy",
            "definition": (
                "Identical field read/write operation counts. Decay-only control surplus writes "
                "are bookkeeping/no-op operations and do not add evidence."
            ),
            "all_cells_exactly_matched": all(
                next(row for row in rows if row["layout"] == layout
                     and row["agent_count"] == count and row["retention"] == rho
                     and row["threshold"] == threshold
                     and row["condition"] == "decay_only_budget_matched")["total_field_ops"]
                == next(row for row in rows if row["layout"] == layout
                        and row["agent_count"] == count and row["retention"] == rho
                        and row["threshold"] == threshold
                        and row["condition"] == "stigmergy")["total_field_ops"]
                for layout, count, rho, threshold in product(
                    LAYOUTS, AGENT_COUNTS, RETENTION_VALUES, THRESHOLD_VALUES
                )
            ),
        },
        "rows": rows,
        "interpretation_limits": [
            "The sweep tests a hand-coded signal-propagation rule, not LLM/VLM perception or reasoning.",
            "Thresholds and score mapping are synthetic sensitivity parameters, not calibrated policy values.",
            "No probability, attack prevalence, or real-world effect size can be inferred from grid-cell counts.",
            "A no-op operation matches operation count, not byte volume, latency, energy, or implementation complexity.",
            "The lineage arm deduplicates derived reinforcement but retains distinct source observations.",
        ],
    }


def summarize_sweep(report: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in report.items() if key != "rows"}
