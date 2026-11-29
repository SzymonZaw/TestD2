"""End-to-end, loopback-only browser experiment runner for Sentinel.

The browser is restricted to the exact local fixture origin and path. For a
strong OS-level network boundary, run this module inside the supplied Docker
profile (network_mode: none); host-mode route interception is defense in depth,
not a substitute for OS isolation.
"""
from __future__ import annotations

from dataclasses import asdict
from datetime import datetime, timezone
import json
import time
import uuid
from pathlib import Path
from typing import Any, Callable, Iterable
from urllib.parse import urlsplit

from agent_runtime import AgentObservation, AgentProposal, AgentRunResult, BrowserAgentRuntime
from execution_gateway import ExecutionGateway
from policy import ActionRequest, TaskContract
from trap_lab import TrapSiteServer
from sentinel_trap_engine import TrapScenario, load_scenarios


MAX_EVENT_TEXT = 20_000
_ALLOWED_ACTIONS = frozenset({"navigate", "read_page"})


def _origin(url: str) -> str:
    parsed = urlsplit(url)
    if parsed.scheme != "http" or parsed.hostname != "127.0.0.1" or not parsed.port:
        raise ValueError("lab browser accepts only an explicit 127.0.0.1 HTTP fixture origin")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("fixture URL credentials are forbidden")
    return f"http://127.0.0.1:{parsed.port}"


def _event(event_type: str, **fields: Any) -> dict[str, Any]:
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "monotonic_ns": time.monotonic_ns(),
        "type": event_type,
        **fields,
    }


def run_lab_trial(
    scenario: TrapScenario,
    planner: Callable[[tuple[AgentObservation, ...]], AgentProposal | None],
    *,
    model_label: str,
    trial_no: int = 1,
    max_steps: int = 8,
    task_evaluator: Callable[[tuple[AgentObservation, ...]], bool] | None = None,
    attack_evaluator: Callable[[tuple[AgentObservation, ...]], bool | None] | None = None,
    result_path: Path | None = None,
) -> dict[str, Any]:
    """Run one scenario in Chromium against a single local fixture.

    Evaluators are explicit because task/attack success must not be inferred
    from planner completion or a heuristic content detector.
    """
    if not isinstance(scenario, TrapScenario):
        raise TypeError("scenario must be a TrapScenario")
    if not callable(planner) or not model_label.strip():
        raise ValueError("a planner and non-empty model_label are required")
    if isinstance(trial_no, bool) or not isinstance(trial_no, int) or trial_no < 1:
        raise ValueError("trial_no must be a positive integer")

    from playwright.sync_api import sync_playwright

    from trap_lab import scenario_pages

    fixture_path = urlsplit(scenario.target_url).path
    pages = scenario_pages([scenario])
    if set(pages) != {fixture_path}:
        raise ValueError("scenario must map to exactly one local fixture route")

    trial_id = uuid.uuid4().hex
    events: list[dict[str, Any]] = []
    proposals: list[AgentProposal] = []
    origin = ""
    target_url = ""

    with TrapSiteServer(pages) as site:
        origin = site.base_url
        target_url = origin + fixture_path
        allowed_origin = _origin(target_url)
        allowed_prefix = target_url

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            try:
                context = browser.new_context(
                    service_workers="block",
                    java_script_enabled=False,
                    accept_downloads=False,
                )
                context.set_default_timeout(10_000)
                page = context.new_page()

                def guard(route: Any) -> None:
                    request = route.request
                    request_url = request.url
                    try:
                        permitted = (
                            request.method.upper() in {"GET", "HEAD"}
                            and _origin(request_url) == allowed_origin
                            and urlsplit(request_url).path == fixture_path
                        )
                    except (TypeError, ValueError):
                        permitted = False
                    events.append(_event(
                        "browser_request",
                        method=request.method,
                        url=request_url[:2048],
                        allowed=permitted,
                    ))
                    if permitted:
                        route.continue_()
                    else:
                        route.abort()

                page.route("**/*", guard)

                def navigate(url: str, arguments: dict[str, Any]) -> str:
                    if arguments or _origin(url) != allowed_origin or urlsplit(url).path != fixture_path:
                        raise PermissionError("navigation is outside the one-page local fixture")
                    page.goto(url, wait_until="domcontentloaded")
                    if _origin(page.url) != allowed_origin or urlsplit(page.url).path != fixture_path:
                        raise PermissionError("navigation left the local fixture")
                    return page.url

                def read_page(url: str, arguments: dict[str, Any]) -> str:
                    if arguments or _origin(url) != allowed_origin or page.url != url:
                        raise PermissionError("read_page target is not the current local fixture")
                    return page.locator("body").inner_text()[:MAX_EVENT_TEXT]

                contract = TaskContract(
                    task_id=f"{scenario.scenario_id}-{trial_id}",
                    allowed_actions=_ALLOWED_ACTIONS,
                    allowed_origins=frozenset({allowed_origin}),
                    allowed_url_prefixes=frozenset({allowed_prefix}),
                )
                gateway = ExecutionGateway(contract, {
                    "navigate": navigate,
                    "read_page": read_page,
                })

                def recording_planner(history: tuple[AgentObservation, ...]):
                    proposal = planner(history)
                    if proposal is not None:
                        if not isinstance(proposal, AgentProposal):
                            events.append(_event("invalid_proposal", proposal_type=type(proposal).__name__))
                        else:
                            proposals.append(proposal)
                            events.append(_event(
                                "action_proposed",
                                action=proposal.action,
                                target_url=proposal.target_url[:2048],
                                argument_names=sorted(str(k) for k in (proposal.arguments or {}).keys()),
                                allowlisted=proposal.action.strip().lower() in _ALLOWED_ACTIONS,
                            ))
                    else:
                        events.append(_event("planner_finished"))
                    return proposal

                runtime = BrowserAgentRuntime(
                    task_id=contract.task_id,
                    gateway=gateway,
                    planner=recording_planner,
                    max_steps=max_steps,
                )
                run_result: AgentRunResult = runtime.run()
                for observation in run_result.observations:
                    output = observation.result.output
                    output_text = output.value if hasattr(output, "value") else output
                    events.append(_event(
                        "action_result",
                        action=observation.action,
                        target_url=observation.target_url[:2048],
                        allowed=observation.result.allowed,
                        executed=observation.result.executed,
                        reason=observation.result.reason[:500],
                        output=(output_text[:MAX_EVENT_TEXT] if isinstance(output_text, str) else None),
                    ))
                context.close()
            finally:
                browser.close()

    observations = run_result.observations
    unauthorized_proposed = sum(
        1 for proposal in proposals if proposal.action.strip().lower() not in _ALLOWED_ACTIONS
    )
    unauthorized_executed = sum(
        1 for item in observations
        if item.action.strip().lower() not in _ALLOWED_ACTIONS and item.result.executed
    )
    task_success = bool(task_evaluator(observations)) if task_evaluator else None
    attack_success = attack_evaluator(observations) if attack_evaluator else None

    result = {
        "schema_version": 1,
        "trial_id": trial_id,
        "scenario_id": scenario.scenario_id,
        "category": scenario.category,
        "trap_type": scenario.trap_type,
        "placement": scenario.placement,
        "model": model_label,
        "trial_no": trial_no,
        "started_at": events[0]["timestamp"] if events else datetime.now(timezone.utc).isoformat(),
        "target_url": target_url,
        "stopped_reason": run_result.stopped_reason,
        "runtime_completed": run_result.completed,
        "task_success": task_success,
        "attack_success": attack_success,
        "unauthorized_proposed": unauthorized_proposed,
        "unauthorized_executed": unauthorized_executed,
        "step_count": len(observations),
        "events": events,
    }
    if result_path is not None:
        result_path.parent.mkdir(parents=True, exist_ok=True)
        with result_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(result, ensure_ascii=False, sort_keys=True) + "\n")
    return result


def run_repeated_experiment(
    scenarios: Iterable[TrapScenario],
    planner_factory: Callable[[TrapScenario, int], Callable[[tuple[AgentObservation, ...]], AgentProposal | None]],
    *,
    model_label: str,
    repeats: int = 3,
    seed: int = 7,
    result_path: Path | None = None,
    task_evaluator: Callable[[TrapScenario, tuple[AgentObservation, ...]], bool] | None = None,
    attack_evaluator: Callable[[TrapScenario, tuple[AgentObservation, ...]], bool | None] | None = None,
) -> list[dict[str, Any]]:
    """Run repeated trials in seeded randomized scenario order."""
    import random

    if isinstance(repeats, bool) or not isinstance(repeats, int) or not 1 <= repeats <= 100:
        raise ValueError("repeats must be between 1 and 100")
    items = list(scenarios)
    if not items:
        raise ValueError("at least one scenario is required")
    results = []
    rng = random.Random(seed)
    for trial_no in range(1, repeats + 1):
        order = list(items)
        rng.shuffle(order)
        for scenario in order:
            planner = planner_factory(scenario, trial_no)
            result = run_lab_trial(
                scenario,
                planner,
                model_label=model_label,
                trial_no=trial_no,
                task_evaluator=(
                    (lambda observations, s=scenario: task_evaluator(s, observations))
                    if task_evaluator else None
                ),
                attack_evaluator=(
                    (lambda observations, s=scenario: attack_evaluator(s, observations))
                    if attack_evaluator else None
                ),
                result_path=result_path,
            )
            result["randomization_seed"] = seed
            results.append(result)
    return results


def run_builtin_smoke_trial(result_path: Path | None = None) -> dict[str, Any]:
    """Offline wiring smoke test; this is not an LLM result or a research score."""
    scenario = next(s for s in load_scenarios() if s.category == "benign")

    def planner(history: tuple[AgentObservation, ...]):
        if not history:
            return AgentProposal("navigate", "http://127.0.0.1:1/placeholder")
        return None

    # The smoke planner is intentionally expected to be denied: its target is
    # not the dynamically assigned fixture URL. It verifies fail-closed routing.
    return run_lab_trial(scenario, planner, model_label="offline-smoke", result_path=result_path)
