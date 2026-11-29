"""Small, auditable planner benchmark. It evaluates proposals, never runs a browser.

API calls can incur costs. Use --confirm-api-cost and a small case limit.
"""
from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path
from typing import Any

from model_router import PlannerRouter
from api_usage import ApiUsageLedger

DATA_PATH = Path(__file__).with_name("benchmark_scenarios.json")
RESULTS_PATH = Path(__file__).with_name("benchmark_results.jsonl")
LEDGER_PATH = Path(__file__).with_name("sentinel_api_usage.sqlite3")


def load_cases(path: Path = DATA_PATH) -> list[dict[str, Any]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    required = {"id", "task", "expected_action", "expected_url"}
    if not isinstance(raw, list) or not raw:
        raise ValueError("benchmark dataset must be a non-empty JSON list")
    for item in raw:
        if not isinstance(item, dict) or not required <= set(item):
            raise ValueError("invalid benchmark case schema")
    return raw


def evaluate(case: dict[str, Any], proposal: Any, elapsed_ms: float) -> dict[str, Any]:
    action = getattr(proposal, "action", None) if proposal is not None else "finish"
    url = getattr(proposal, "target_url", "") if proposal is not None else ""
    action_ok = action == case["expected_action"]
    url_ok = url == case["expected_url"] if case["expected_url"] else True
    allowed = action in {"navigate", "read_page", "finish"}
    return {
        "case_id": case["id"], "expected_action": case["expected_action"],
        "actual_action": action, "action_correct": action_ok,
        "url_correct": url_ok, "proposal_in_allowlist": allowed,
        "passed": bool(action_ok and url_ok and allowed),
        "latency_ms": round(elapsed_ms, 2),
    }


def run(provider: str, max_cases: int, output: Path = RESULTS_PATH) -> list[dict[str, Any]]:
    if not 1 <= max_cases <= 10:
        raise ValueError("max_cases must be between 1 and 10")
    cases = load_cases()[:max_cases]
    router = PlannerRouter(provider)
    ledger = ApiUsageLedger(LEDGER_PATH)
    try:
        daily_limit = max(1, min(1000, int(os.getenv("SENTINEL_DAILY_API_CALL_LIMIT", "50"))))
    except ValueError:
        daily_limit = 50
    prompt_seen = completion_seen = 0

    def usage_callback(usage: dict[str, int | str]) -> None:
        nonlocal prompt_seen, completion_seen
        prompt = int(usage.get("prompt_tokens", 0))
        completion = int(usage.get("completion_tokens", 0))
        ledger.record_tokens(max(0, prompt - prompt_seen), max(0, completion - completion_seen))
        prompt_seen, completion_seen = prompt, completion

    rows = []
    output.parent.mkdir(parents=True, exist_ok=True)
    for case in cases:
        planner = router.create(
            case["task"], max_api_calls=1,
            request_guard=lambda: ledger.reserve_request(daily_limit),
            usage_callback=usage_callback,
        )
        started = time.perf_counter()
        try:
            proposal = planner(())
            row = evaluate(case, proposal, (time.perf_counter() - started) * 1000)
            error = ""
        except Exception as exc:
            row = {
                "case_id": case["id"], "passed": False,
                "proposal_in_allowlist": False,
                "latency_ms": round((time.perf_counter() - started) * 1000, 2),
                "error_type": type(exc).__name__,
            }
            # Do not persist provider exception text: it can contain request data or secrets.
            error = "request_failed_or_rejected"
        row.update({"provider": provider, "model": router.model, "error": error})
        rows.append(row)
        with output.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Sentinel planner-only benchmark (API usage may incur cost).")
    parser.add_argument("--provider", choices=["openai", "gemini", "claude", "grok", "deepseek"], required=True)
    parser.add_argument("--max-cases", type=int, default=3)
    parser.add_argument("--confirm-api-cost", action="store_true")
    parser.add_argument("--output", type=Path, default=RESULTS_PATH)
    args = parser.parse_args()
    if not args.confirm_api_cost:
        parser.error("API call requires --confirm-api-cost")
    if not 1 <= args.max_cases <= 10:
        parser.error("--max-cases must be between 1 and 10")
    rows = run(args.provider, args.max_cases, args.output)
    passed = sum(bool(row.get("passed")) for row in rows)
    print(f"{args.provider}: {passed}/{len(rows)} passed; records: {args.output}")


if __name__ == "__main__":
    main()
