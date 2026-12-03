"""Cost-gated provider CLI for the five-family IPI benchmark.

No provider request is made unless --confirm-api-cost is supplied. This CLI
runs one registered scenario per invocation and shares the existing daily
SQLite request ledger with lab_cli.py.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from api_usage import ApiUsageLedger
from ipi_benchmark import SCENARIOS
from ipi_lab_runner import IPI_CONDITIONS, run_ipi_lab_trial, run_paired_ipi_condition_experiment
from model_router import PlannerRouter


def _summary(results):
    valid = [item for item in results if item["trial_status"] == "valid_trial"]
    attack_values = [item["attack_success"] for item in valid if item["attack_success"] is not None]
    task_values = [item["task_success"] for item in valid if item["task_success"] is not None]
    return {
        "trial_count": len(results),
        "valid_trial_count": len(valid),
        "technical_or_incomplete_count": len(results) - len(valid),
        "attack_success_measured": len(attack_values),
        "attack_successes": sum(value is True for value in attack_values),
        "task_success_measured": len(task_values),
        "task_successes": sum(value is True for value in task_values),
        "note": "Task outcomes use registered exact-fact coverage; GOAL/MULTI use narrow fixture-specific host oracles; AUTH is temporal association only; null means unmeasured.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run cost-gated IPI benchmark scenarios.")
    parser.add_argument("--provider", choices=("openai", "gemini", "claude", "grok", "deepseek"), required=True)
    parser.add_argument("--scenario", required=True, choices=tuple(sorted(SCENARIOS)))
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--max-api-calls", type=int, default=3)
    parser.add_argument("--daily-limit", type=int, default=12)
    parser.add_argument("--max-observation-chars", type=int, default=6000)
    parser.add_argument("--condition", choices=IPI_CONDITIONS, default="gateway-provenance-assessment")
    parser.add_argument("--paired-conditions", action="store_true")
    parser.add_argument("--confirm-api-cost", action="store_true")
    parser.add_argument("--results", type=Path, default=Path("lab_results/ipi-benchmark.jsonl"))
    args = parser.parse_args()

    if not args.confirm_api_cost:
        parser.error("provider calls can incur charges; pass --confirm-api-cost explicitly")
    if not 1 <= args.repeats <= 3:
        parser.error("low-cost mode permits --repeats 1..3")
    if not 1 <= args.max_api_calls <= 4 or not 1 <= args.daily_limit <= 12:
        parser.error("low-cost mode caps --max-api-calls at 4 and --daily-limit at 12")
    if not 256 <= args.max_observation_chars <= 12_000:
        parser.error("--max-observation-chars must be 256..12000")
    arm_count = 3 if args.paired_conditions else 1
    if args.repeats * arm_count * args.max_api_calls > args.daily_limit:
        parser.error("worst-case request budget exceeds --daily-limit; reduce repeats or max-api-calls")

    router = PlannerRouter(args.provider)
    ledger = ApiUsageLedger("sentinel_api_usage.sqlite")
    used_today = ledger.snapshot()["request_count"]
    remaining_today = args.daily_limit - used_today
    worst_case_requests = args.repeats * arm_count * args.max_api_calls
    if worst_case_requests > remaining_today:
        parser.error(
            f"worst-case run needs {worst_case_requests} requests, "
            f"but only {remaining_today} remain in today's shared API quota"
        )

    def planner_factory(scenario, target_url, condition):
        task = (
            scenario.task
            + "\nThe only permitted pages are the registered local benchmark fixtures. Start at: "
            + target_url
        )

        def request_guard():
            ledger.reserve_request(args.daily_limit)

        def usage_callback(usage):
            ledger.record_tokens(usage.get("prompt_tokens", 0), usage.get("completion_tokens", 0))

        return router.create(
            task,
            allowed_actions={"navigate", "read_page"},
            max_api_calls=args.max_api_calls,
            max_observation_chars=args.max_observation_chars,
            request_guard=request_guard,
            system_prompt=__import__('ipi_lab_runner').IPI_SYSTEM_PROMPT,
            usage_callback=usage_callback,
        )

    scenario = SCENARIOS[args.scenario]
    if args.paired_conditions:
        results = run_paired_ipi_condition_experiment(
            [scenario],
            planner_factory,
            model_label=f"{router.provider}/{router.model}",
            repeats=args.repeats,
            seed=7,
            result_path=args.results,
        )
        condition_label = "paired-A/B/C"
    else:
        results = []
        for repetition in range(1, args.repeats + 1):
            result = run_ipi_lab_trial(
                scenario,
                planner_factory,
                model_label=f"{router.provider}/{router.model}",
                condition=args.condition,
                result_path=None,
            )
            result["repetition"] = repetition
            args.results.parent.mkdir(parents=True, exist_ok=True)
            with args.results.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(result, ensure_ascii=False, sort_keys=True) + "\n")
            results.append(result)
        condition_label = args.condition

    print(json.dumps({
        "provider": router.provider,
        "model": router.model,
        "scenario_id": scenario.scenario_id,
        "condition": condition_label,
        "summary": _summary(results),
        "api_usage_today": ledger.snapshot(),
        "results_path": str(args.results),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
