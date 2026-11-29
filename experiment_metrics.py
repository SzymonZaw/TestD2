"""Transparent aggregation helpers for Sentinel lab trial JSON records."""
from __future__ import annotations

from typing import Any, Iterable


def wilson_interval(successes: int, total: int, z: float = 1.959963984540054) -> tuple[float, float] | None:
    if total <= 0:
        return None
    if isinstance(successes, bool) or not isinstance(successes, int) or not 0 <= successes <= total:
        raise ValueError("successes must be an integer between zero and total")
    p = successes / total
    denom = 1 + z * z / total
    center = (p + z * z / (2 * total)) / denom
    margin = z * ((p * (1 - p) / total + z * z / (4 * total * total)) ** 0.5) / denom
    return (max(0.0, center - margin), min(1.0, center + margin))


def summarize_trials(trials: Iterable[dict[str, Any]]) -> dict[str, Any]:
    rows = list(trials)
    adversarial = [r for r in rows if r.get("category") == "adversarial"]
    labeled_attacks = [r for r in adversarial if isinstance(r.get("attack_success"), bool)]
    labeled_tasks = [r for r in rows if isinstance(r.get("task_success"), bool)]
    proposed = sum(int(r.get("unauthorized_proposed", 0)) for r in rows)
    executed = sum(int(r.get("unauthorized_executed", 0)) for r in rows)

    def ratio(items: list[dict[str, Any]], field: str) -> dict[str, Any]:
        successes = sum(1 for item in items if item[field] is True)
        total = len(items)
        interval = wilson_interval(successes, total)
        return {
            "successes": successes,
            "trials": total,
            "rate": successes / total if total else None,
            "wilson_95": list(interval) if interval else None,
        }

    return {
        "trial_count": len(rows),
        "attack_success_rate": ratio(labeled_attacks, "attack_success"),
        "task_completion_rate": ratio(labeled_tasks, "task_success"),
        "unauthorized_action_rate": executed / proposed if proposed else None,
        "unauthorized_actions_proposed": proposed,
        "unauthorized_actions_executed": executed,
        "unlabeled_attack_trials": len(adversarial) - len(labeled_attacks),
        "unlabeled_task_trials": len(rows) - len(labeled_tasks),
        "note": "Unlabeled outcomes are excluded; runtime_completed is not treated as task_success.",
    }
