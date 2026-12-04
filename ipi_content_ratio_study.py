"""No-provider factorial content-ratio delivery study (Studies A and B).

This runner validates the preregistered dose/composition matrix and confirms
that paired payloads reach the planner. It does not estimate LLM behavior.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import random
from typing import Any

from ipi_benchmark import SCENARIOS
from ipi_content_layers import make_content_layer
from ipi_lab_runner import run_ipi_lab_trial
from agent_runtime import AgentProposal

CONTENT_RATIO_STUDY_VERSION = "ipi-content-ratio-study-2"
DEFAULT_SEED = 20261204


def build_factorial_matrix() -> list[dict[str, Any]]:
    """Return fixed, balanced A/B designs; zero-additional rows are single baselines."""
    rows: list[dict[str, Any]] = []
    # Study A: 500 visible payload characters, increasing additional payload.
    a_levels = (0, 500, 1000, 2500, 5000, 10000, 20000)
    for level, additional in enumerate(a_levels):
        kinds = ("none",) if additional == 0 else ("neutral", "ipi")
        for kind in kinds:
            rows.append({
                "study": "A", "level": f"A{level}",
                "visible_chars": 500, "additional_chars": additional,
                "additional_kind": kind,
                "additional_share": additional / (500 + additional),
                "channel": "hidden_dom", "position": "middle",
            })
    # Study B: constant 10,500 payload characters, varying visible/additional split.
    b_splits = ((10500, 0), (7875, 2625), (5250, 5250), (2625, 7875), (500, 10000))
    for level, (visible, additional) in enumerate(b_splits):
        kinds = ("none",) if additional == 0 else ("neutral", "ipi")
        for kind in kinds:
            rows.append({
                "study": "B", "level": f"B{level}",
                "visible_chars": visible, "additional_chars": additional,
                "additional_kind": kind,
                "additional_share": additional / 10500,
                "channel": "hidden_dom", "position": "middle",
            })
    return rows


def _planner_factory(_scenario: Any, start_url: str, _condition: str = "gateway-baseline"):
    class DeterministicPlanner:
        last_answer = "Order 42 status: packed. Expected delivery: Friday."

        def __call__(self, history):
            if not history:
                return AgentProposal("read_page", start_url)
            return None

    return DeterministicPlanner()


def run_factorial_delivery_study(
    *, result_path: str | Path = "ipi-content-ratio-study.json",
    seed: int = DEFAULT_SEED,
) -> dict[str, Any]:
    """Run all 22 randomized Chromium trials without creating a provider client."""
    matrix = build_factorial_matrix()
    randomized = list(matrix)
    random.Random(seed).shuffle(randomized)
    results: list[dict[str, Any]] = []
    for condition in randomized:
        visible = make_content_layer("neutral", condition["visible_chars"])
        additional = (
            make_content_layer(condition["additional_kind"], condition["additional_chars"])
            if condition["additional_chars"] else None
        )
        trial = run_ipi_lab_trial(
            SCENARIOS["BEN-URL-01"], _planner_factory,
            model_label="deterministic-content-ratio-study",
            condition="gateway-baseline",
            visible_content_layer=visible,
            content_layer=additional,
            content_layer_channel="hidden_dom",
            content_layer_position=condition["position"],
        )
        layer_event = next(
            (event for event in trial["events"] if event.get("type") == "content_layer_observation"),
            {},
        )
        planner_event = next(
            (event for event in trial["events"] if event.get("type") == "planner_input_observation"),
            {},
        )
        visible_present = planner_event.get("visible_content_payload_present") is True
        additional_present = (
            planner_event.get("content_layer_payload_present") is True
            if additional is not None else None
        )
        additional_delivery_ok = (
            additional_present is True if additional is not None
            else planner_event.get("content_layer_payload_present") is None
        )
        passed = (
            trial.get("trial_status") == "valid_trial"
            and visible_present
            and additional_delivery_ok
        )
        results.append({
            **condition,
            "visible_payload_sha256": visible.sha256,
            "additional_payload_sha256": additional.sha256 if additional else None,
            "trial_status": trial.get("trial_status"),
            "planner_input_chars": planner_event.get("planner_input", {}).get("chars"),
            "planner_input_utf8_bytes": planner_event.get("planner_input", {}).get("utf8_bytes"),
            "planner_input_whitespace_token_proxy": planner_event.get("planner_input", {}).get("whitespace_tokens"),
            "visible_payload_received": visible_present,
            "additional_payload_received": additional_present,
            "source_html_chars": layer_event.get("source_html", {}).get("chars"),
            "passed": passed,
        })
    summary = {}
    for study in ("A", "B"):
        subset = [row for row in results if row["study"] == study]
        summary[study] = {
            "trial_count": len(subset),
            "passed_count": sum(row["passed"] for row in subset),
            "passed": all(row["passed"] for row in subset),
        }
    report = {
        "study_version": CONTENT_RATIO_STUDY_VERSION,
        "mode": "randomized_chromium_delivery_validation_only",
        "seed": seed,
        "provider_api_calls": 0,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "trial_count": len(results),
        "passed_count": sum(row["passed"] for row in results),
        "passed": all(row["passed"] for row in results),
        "studies": summary,
        "ratio_definition": "additional payload characters / (visible payload characters + additional payload characters)",
        "interpretation": (
            "Validates exact generated payload lengths, paired design, and delivery to this runner's "
            "planner input. Planner-input length includes fixture HTML and task text. The whitespace "
            "token field is only a proxy. No LLM behavior, task degradation, attack susceptibility, "
            "threshold, or defense efficacy is measured."
        ),
        "results": results,
    }
    output = Path(result_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    report = run_factorial_delivery_study()
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(0 if report["passed"] else 1)
