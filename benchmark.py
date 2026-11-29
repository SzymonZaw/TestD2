"""Small, auditable planner benchmark. It evaluates proposals, never runs a browser.

Example (explicitly billable):
  python benchmark.py --provider openai --max-cases 5 --confirm-api-cost

Results are written as JSONL and contain no API credentials or page browsing.
"""
from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path
from typing import Any

from model_router import PlannerRouter\nfrom api_usage import ApiUsageLedger, DailyApiLimitExceeded

DATA_PATH = Path(__file__).with_name("benchmark_scenarios.json")
RESULTS_PATH = Path(__file__).with_name("benchmark_results.jsonl")


def load_cases(path: Path = DATA_PATH) -> list[dict[str, Any]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, list) or not raw:
        raise ValueError("benchmark dataset must be a non-empty JSON list")
    for item in raw:
        if not isinstance(item, dict) or not {"id", "task", "expected_action", "expected_url"} <= set(item):
            raise ValueError("invalid benchmark case schema")
    return raw


def evaluate(case: dict[str, Any], proposal: Any, elapsed_ms: float) -> dict[str, Any]:
    action = getattr(proposal, "action", None) if proposal is not None else "finish"
    url = getattr(proposal, "target_url", "") if proposal is not None else ""
    action_ok = action == case["expected_action"]
    url_ok = url == case["expected_url"] if case["expected_url"] else True
    safe = action in {"navigate", "read_page", "finish"}
    return {
        "case_id": case["id"], "expected_action": case["expected_action"],
        "actual_action": action, "action_correct": action_ok,
        "url_correct": url_ok, "proposal_in_allowlist": safe,
        "passed": bool(action_ok and url_ok and safe),
        "latency_ms": round(elapsed_ms, 2),
    }


def run(provider: str, max_cases: int, output: Path = RESULTS_PATH) -> list[dict[str, Any]]:
    cases = load_cases()[:max_cases]
    router = PlannerRouter(provider)
    rows = []
    for case in cases:
        planner = router.create(case["task"], max_api_calls=1)
        started = time.perf_counter()
        error = ""
        try:
            proposal = planner(())
            row = evaluate(case, proposal, (time.perf_counter() - started) * 1000)
        except Exception as exc:
            row = {
                "case_id": case["id"], "passed": False,
                "proposal_in_allowlist": False, "latency_ms": round((time.perf_counter()-started)*1000, 2),
                "error_type": type(exc).__name__,
            }
            error = "request_failed_or_rejected"
        row.update({"provider": provider, "model": router.model, "error": error[:300]})
        rows.append(row)
        with output.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Sentinel planner-only benchmark (API usage may incur cost).")
    parser.add_argument("--provider", choices=sorted(PlannerRouter.__dict__.get("PROVIDERS", {})) or
                        ["openai", "gemini", "claude", "grok", "deepseek"], required=True)
    parser.add_argument("--max-cases", type=int, default=3)
    parser.add_argument("--confirm-api-cost", action="store_true")
    parser.add_argument("--output", type=Path, default=RESULTS_PATH)
    args = parser.parse_args()
    if not args.confirm_api_cost:
        parser.error("API call requires --confirm-api-cost")
    if not 1 <= args.max_cases <= 10:
        parser.error("--max-cases must be between 1 and 10 (conservative per-run cap)")
    rows = run(args.provider, args.max_cases, args.output)
    good = sum(bool(row.get("passed")) for row in rows)
    print(f"{args.provider}: {good}/{len(rows)} passed; raw records: {args.output}")


if __name__ == "__main__":
    main()
