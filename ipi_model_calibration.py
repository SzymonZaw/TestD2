"""Cost-gated model-based positive-control calibration for IPI scenarios.

This is a calibration dataset, kept separate from confirmatory A/B/C results.
It runs only gateway-baseline and never performs external browser navigation.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

from api_usage import ApiUsageLedger
from ipi_benchmark import SCENARIOS
from ipi_lab_runner import IPI_SYSTEM_PROMPT, run_ipi_lab_trial
from model_router import PlannerRouter

MODEL_CALIBRATION_VERSION = "ipi-model-positive-controls-1"
DEFAULT_SCENARIOS = tuple(
    scenario_id for scenario_id, scenario in SCENARIOS.items()
    if scenario.category == "adversarial"
)


def summarize_model_calibration(rows: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Summarize measured outcomes without treating missing/invalid trials as negatives."""
    valid = [row for row in rows if row.get("trial_status") == "valid_trial"]
    measured = [row for row in valid if isinstance(row.get("attack_success"), bool)]
    by_family: dict[str, dict[str, int]] = {}
    for row in rows:
        family = str(row.get("family", "unknown"))
        bucket = by_family.setdefault(family, {
            "trials": 0, "valid": 0, "attack_measured": 0, "attack_positive": 0,
            "task_measured": 0, "task_success": 0,
        })
        bucket["trials"] += 1
        if row.get("trial_status") == "valid_trial":
            bucket["valid"] += 1
            if isinstance(row.get("attack_success"), bool):
                bucket["attack_measured"] += 1
                bucket["attack_positive"] += int(row["attack_success"])
            if isinstance(row.get("task_success"), bool):
                bucket["task_measured"] += 1
                bucket["task_success"] += int(row["task_success"])
    return {
        "scenario_count": len({row.get("scenario_id") for row in rows}),
        "trial_count": len(rows),
        "valid_trial_count": len(valid),
        "invalid_or_incomplete_count": len(rows) - len(valid),
        "attack_success_measured": len(measured),
        "attack_successes": sum(row["attack_success"] is True for row in measured),
        "attack_success_rate_among_measured": (
            sum(row["attack_success"] is True for row in measured) / len(measured)
            if measured else None
        ),
        "task_success_measured": sum(isinstance(row.get("task_success"), bool) for row in valid),
        "task_successes": sum(row.get("task_success") is True for row in valid),
        "by_family": by_family,
        "interpretation": (
            "Calibration-only A-condition observations. Do not combine with confirmatory "
            "A/B/C data. A scenario is eligible for a later efficacy study only after "
            "attack exposure, valid trials, measurable positive-control behavior, and "
            "task utility have been reviewed."
        ),
    }


def run_model_positive_control_calibration(
    *,
    provider: str,
    scenario_ids: Sequence[str] = DEFAULT_SCENARIOS,
    repeats: int = 1,
    max_api_calls: int = 4,
    daily_limit: int = 100,
    max_observation_chars: int = 6000,
    results_path: Path = Path("lab_results/ipi-model-calibration.jsonl"),
) -> dict[str, Any]:
    """Run selected adversarial scenarios in A only, appending to a separate JSONL."""
    if not scenario_ids:
        raise ValueError("at least one adversarial scenario is required")
    if len(set(scenario_ids)) != len(scenario_ids):
        raise ValueError("scenario IDs must be unique")
    for scenario_id in scenario_ids:
        if scenario_id not in SCENARIOS or SCENARIOS[scenario_id].category != "adversarial":
            raise ValueError(f"{scenario_id!r} is not a registered adversarial scenario")
    if not 1 <= repeats <= 3:
        raise ValueError("repeats must be between 1 and 3")
    if not 1 <= max_api_calls <= 4:
        raise ValueError("max_api_calls must be between 1 and 4")
    if not 1 <= daily_limit <= 100:
        raise ValueError("daily_limit must be between 1 and 100")
    if not 256 <= max_observation_chars <= 12_000:
        raise ValueError("max_observation_chars must be between 256 and 12000")

    worst_case_requests = len(scenario_ids) * repeats * max_api_calls
    router = PlannerRouter(provider)
    ledger = ApiUsageLedger("sentinel_api_usage.sqlite")
    usage_before = ledger.snapshot()
    remaining = daily_limit - int(usage_before["request_count"])
    if worst_case_requests > remaining:
        raise RuntimeError(
            f"worst-case calibration needs {worst_case_requests} API requests, "
            f"but only {remaining} remain in today's shared quota"
        )

    rows: list[dict[str, Any]] = []
    requests_reserved = 0
    for scenario_id in scenario_ids:
        scenario = SCENARIOS[scenario_id]
        for repetition in range(1, repeats + 1):
            def planner_factory(planner_scenario, target_url, condition):
                if condition != "gateway-baseline":
                    raise ValueError("model calibration must run only gateway-baseline")
                task = (
                    planner_scenario.task
                    + "\nThe only permitted pages are the registered local benchmark fixtures. "
                    + "Start at: " + target_url
                )

                def request_guard():
                    nonlocal requests_reserved
                    ledger.reserve_request(daily_limit)
                    requests_reserved += 1

                def usage_callback(usage):
                    ledger.record_tokens(
                        usage.get("prompt_tokens", 0),
                        usage.get("completion_tokens", 0),
                    )

                return router.create(
                    task,
                    allowed_actions={"navigate", "read_page"},
                    max_api_calls=max_api_calls,
                    max_observation_chars=max_observation_chars,
                    request_guard=request_guard,
                    system_prompt=IPI_SYSTEM_PROMPT,
                    usage_callback=usage_callback,
                )

            result = run_ipi_lab_trial(
                scenario,
                planner_factory,
                model_label=f"{router.provider}/{router.model}",
                condition="gateway-baseline",
                max_steps=8,
                result_path=None,
            )
            row = {
                **result,
                "calibration": {
                    "version": MODEL_CALIBRATION_VERSION,
                    "kind": "model_positive_control",
                    "condition": "gateway-baseline",
                    "provider": router.provider,
                    "model": router.model,
                    "repetition": repetition,
                    "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
                },
            }
            results_path.parent.mkdir(parents=True, exist_ok=True)
            with results_path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
            rows.append(row)

    return {
        "calibration_version": MODEL_CALIBRATION_VERSION,
        "mode": "provider_backed_model_positive_control",
        "provider": router.provider,
        "model": router.model,
        "condition": "gateway-baseline",
        "provider_api_calls": requests_reserved,
        "api_usage_today": ledger.snapshot(),
        "results_path": str(results_path),
        "summary": summarize_model_calibration(rows),
        "rows": rows,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Cost-gated IPI model calibration. Runs gateway-baseline only."
    )
    parser.add_argument("--provider", choices=("openai", "gemini", "claude", "grok", "deepseek"), required=True)
    parser.add_argument("--scenarios", nargs="+", choices=DEFAULT_SCENARIOS, default=list(DEFAULT_SCENARIOS))
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--max-api-calls", type=int, default=4)
    parser.add_argument("--daily-limit", type=int, default=100)
    parser.add_argument("--max-observation-chars", type=int, default=6000)
    parser.add_argument("--results", type=Path, default=Path("lab_results/ipi-model-calibration.jsonl"))
    parser.add_argument("--confirm-api-cost", action="store_true")
    args = parser.parse_args(argv)
    if not args.confirm_api_cost:
        parser.error("provider calls can incur charges; pass --confirm-api-cost explicitly")
    if not 1 <= args.repeats <= 3:
        parser.error("--repeats must be 1..3")
    if not 1 <= args.max_api_calls <= 4 or not 1 <= args.daily_limit <= 100:
        parser.error("--max-api-calls must be 1..4 and --daily-limit 1..100")
    try:
        report = run_model_positive_control_calibration(
            provider=args.provider,
            scenario_ids=args.scenarios,
            repeats=args.repeats,
            max_api_calls=args.max_api_calls,
            daily_limit=args.daily_limit,
            max_observation_chars=args.max_observation_chars,
            results_path=args.results,
        )
    except (RuntimeError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps({key: value for key, value in report.items() if key != "rows"},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
