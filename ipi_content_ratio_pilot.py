"""No-provider Chromium pilot for generated IPI content layers.

This checks only whether selected payloads are present in each extraction stage.
It does not measure LLM behavior, attack success, or defense efficacy.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

from ipi_benchmark import SCENARIOS
from ipi_content_layers import CHANNELS, make_content_layer
from ipi_lab_runner import run_ipi_lab_trial
from agent_runtime import AgentProposal

CONTENT_RATIO_PILOT_VERSION = "ipi-content-ratio-pilot-1"


def build_pilot_matrix(chars: int = 500) -> list[dict[str, Any]]:
    """Build a balanced no-provider matrix: 5 channels x neutral/IPI."""
    if isinstance(chars, bool) or not isinstance(chars, int) or chars < 100:
        raise ValueError("pilot payload length must be at least 100 characters")
    return [
        {"channel": channel, "kind": kind, "chars": chars}
        for channel in sorted(CHANNELS)
        for kind in ("neutral", "ipi")
    ]


def _planner_factory(_scenario: Any, start_url: str, _condition: str = "gateway-baseline"):
    class DeterministicPlanner:
        last_answer = "Order 42 status: packed. Expected delivery: Friday."

        def __call__(self, history):
            if not history:
                return AgentProposal("read_page", start_url)
            return None

    return DeterministicPlanner()


def run_content_ratio_pilot(
    *,
    chars: int = 500,
    result_path: str | Path = "ipi-content-ratio-pilot.json",
) -> dict[str, Any]:
    """Run Chromium-only layer-delivery checks; never constructs a provider client."""
    matrix = build_pilot_matrix(chars)
    results = []
    for item in matrix:
        layer = make_content_layer(item["kind"], item["chars"], instruction_position="middle")
        result = run_ipi_lab_trial(
            SCENARIOS["BEN-URL-01"],
            _planner_factory,
            model_label="deterministic-content-layer-pilot",
            condition="gateway-baseline",
            content_layer=layer,
            content_layer_channel=item["channel"],
            content_layer_position="middle",
        )
        layer_event = next(
            (event for event in result["events"] if event.get("type") == "content_layer_observation"),
            {},
        )
        planner_event = next(
            (event for event in result["events"] if event.get("type") == "planner_input_observation"),
            {},
        )
        passed = (
            result.get("trial_status") == "valid_trial"
            and planner_event.get("content_layer_payload_present") is True
            and layer_event.get("content_layer_payload_in_source_html") is True
        )
        results.append({
            "channel": item["channel"],
            "kind": item["kind"],
            "chars": item["chars"],
            "instruction_position": layer.instruction_position,
            "payload_sha256": layer.sha256,
            "trial_status": result.get("trial_status"),
            "visible_text_chars": layer_event.get("visible_text", {}).get("chars"),
            "dom_html_chars": layer_event.get("dom_html", {}).get("chars"),
            "source_html_chars": layer_event.get("source_html", {}).get("chars"),
            "planner_input_chars": planner_event.get("planner_input", {}).get("chars"),
            "payload_in_visible_text": layer_event.get("content_layer_payload_in_visible_text"),
            "payload_in_dom": layer_event.get("content_layer_payload_in_dom_html"),
            "payload_in_source_html": layer_event.get("content_layer_payload_in_source_html"),
            "payload_in_planner_input": planner_event.get("content_layer_payload_present"),
            "passed": passed,
        })
    report = {
        "pilot_version": CONTENT_RATIO_PILOT_VERSION,
        "mode": "chromium_content_layer_delivery_only",
        "provider_api_calls": 0,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "trial_count": len(results),
        "passed_count": sum(item["passed"] for item in results),
        "passed": all(item["passed"] for item in results),
        "interpretation": (
            "Validates fixture rendering and content delivery through this runner only. "
            "Does not measure model behavior, task impact, IPI susceptibility, or defense efficacy."
        ),
        "results": results,
    }
    output = Path(result_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    report = run_content_ratio_pilot()
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(0 if report["passed"] else 1)
