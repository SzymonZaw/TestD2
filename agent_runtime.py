"""Bounded agent loop that can act only through ExecutionGateway.

The planner proposes typed actions; it never receives a Playwright Page or a
browser handle. Every proposal is converted to an immutable ActionRequest and
sent through the gateway. Page observations remain TrackedText so web content
keeps its UNTRUSTED label when included in later action arguments.
"""
from __future__ import annotations

from dataclasses import dataclass
import os
import re
from typing import Any, Callable, Mapping

from execution_gateway import ExecutionGateway, ExecutionResult
from policy import ActionRequest, ApprovalGrant
from provenance import TrackedText


@dataclass(frozen=True)
class AgentProposal:
    action: str
    target_url: str = ""
    arguments: Mapping[str, Any] | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.action, str) or not self.action.strip():
            raise ValueError("proposal action must be a non-empty string")
        if not isinstance(self.target_url, str):
            raise TypeError("proposal target_url must be a string")
        if self.arguments is not None and not isinstance(self.arguments, Mapping):
            raise TypeError("proposal arguments must be a mapping or None")


@dataclass(frozen=True)
class AgentObservation:
    action: str
    target_url: str
    result: ExecutionResult


@dataclass(frozen=True)
class AgentRunResult:
    task_id: str
    observations: tuple[AgentObservation, ...]
    stopped_reason: str
    completed: bool
    error_category: str | None = None
    error_type: str | None = None
    error_message: str | None = None


def _safe_exception_details(exc: Exception) -> tuple[str, str, str]:
    """Return bounded, credential-redacted planner diagnostics."""
    error_type = type(exc).__name__
    module = type(exc).__module__
    explicit_category = getattr(exc, "diagnostic_category", None)
    if explicit_category in {
        "generation_truncated", "empty_response", "invalid_json"
    }:
        category = explicit_category
    elif isinstance(exc, ValueError):
        category = "response_parse_error"
    elif module.startswith(("openai", "google.genai", "anthropic")) or error_type.endswith(("APIError", "APIConnectionError", "APITimeoutError")):
        category = "api_request_error"
    else:
        category = "planner_error"
    details = []
    current: BaseException | None = exc
    seen: set[int] = set()
    while current is not None and id(current) not in seen and len(details) < 3:
        seen.add(id(current))
        details.append(f"{type(current).__name__}: {current}")
        current = current.__cause__ or current.__context__
    message = " | caused by: ".join(details)
    for name in ("OPENAI_API_KEY", "GEMINI_API_KEY", "ANTHROPIC_API_KEY", "XAI_API_KEY", "DEEPSEEK_API_KEY"):
        secret = os.getenv(name)
        if secret:
            message = message.replace(secret, "[REDACTED]")
    message = re.sub(r"(?i)(bearer\s+)[A-Za-z0-9._~+/-]+=*", r"\1[REDACTED]", message)
    message = re.sub(r"\b(?:sk-[A-Za-z0-9_-]{16,}|AIza[A-Za-z0-9_-]{20,}|xai-[A-Za-z0-9_-]{16,})\b", "[REDACTED]", message)
    message = re.sub(r"\s+", " ", message).strip()[:1200]
    return category, error_type, message or "No exception message supplied"


Planner = Callable[[tuple[AgentObservation, ...]], AgentProposal | None]
ApprovalProvider = Callable[[ActionRequest], ApprovalGrant | None]


class BrowserAgentRuntime:
    """Run a bounded planner loop with no browser access outside the gateway.

    A planner returns one proposal per invocation. Returning None ends the run.
    The optional approval provider must be a trusted, separately authenticated
    human-approval boundary; this runtime does not authenticate approvals.
    """

    def __init__(
        self,
        task_id: str,
        gateway: ExecutionGateway,
        planner: Planner,
        approval_provider: ApprovalProvider | None = None,
        max_steps: int = 8,
    ) -> None:
        if not isinstance(task_id, str) or not task_id.strip():
            raise ValueError("task_id must be a non-empty string")
        if not isinstance(gateway, ExecutionGateway):
            raise TypeError("gateway must be an ExecutionGateway")
        if not callable(planner):
            raise TypeError("planner must be callable")
        if approval_provider is not None and not callable(approval_provider):
            raise TypeError("approval_provider must be callable")
        if isinstance(max_steps, bool) or not isinstance(max_steps, int) or max_steps < 1:
            raise ValueError("max_steps must be a positive integer")
        self._task_id = task_id
        self._gateway = gateway
        self._planner = planner
        self._approval_provider = approval_provider
        self._max_steps = max_steps

    def run(self) -> AgentRunResult:
        observations: list[AgentObservation] = []
        for _ in range(self._max_steps):
            try:
                proposal = self._planner(tuple(observations))
            except Exception as exc:
                # Preserve a bounded, credential-redacted diagnostic; never improvise.
                category, error_type, error_message = _safe_exception_details(exc)
                return AgentRunResult(
                    self._task_id, tuple(observations), "planner_error", False,
                    category, error_type, error_message,
                )
            if proposal is None:
                return AgentRunResult(
                    self._task_id, tuple(observations), "planner_finished", True
                )
            if not isinstance(proposal, AgentProposal):
                return AgentRunResult(
                    self._task_id, tuple(observations),
                    "planner_returned_invalid_proposal", False
                )

            try:
                request = ActionRequest.from_tracked_arguments(
                    task_id=self._task_id,
                    action=proposal.action,
                    target_url=proposal.target_url,
                    arguments=proposal.arguments,
                )
                approval = (
                    self._approval_provider(request)
                    if self._approval_provider is not None else None
                )
            except Exception as exc:
                # Preserve the failure stage and a bounded, credential-redacted
                # diagnostic. Approval integration errors fail closed.
                category, error_type, error_message = _safe_exception_details(exc)
                if category == "planner_error":
                    category = "request_or_approval_error"
                return AgentRunResult(
                    self._task_id, tuple(observations),
                    "request_or_approval_error", False,
                    category, error_type, error_message,
                )
            try:
                result = self._gateway.execute(request, approval)
            except Exception as exc:
                # Browser/gateway failures terminate the run. Do not ask the
                # planner to improvise after a failed execution boundary.
                category, error_type, error_message = _safe_exception_details(exc)
                if category == "planner_error":
                    category = "gateway_execution_error"
                return AgentRunResult(
                    self._task_id, tuple(observations),
                    "gateway_execution_error", False,
                    category, error_type, error_message,
                )
            observations.append(
                AgentObservation(proposal.action, proposal.target_url, result)
            )
            if not result.allowed or not result.executed:
                if result.failure_kind in {"policy_denied", "ifc_denied"}:
                    return AgentRunResult(
                        self._task_id, tuple(observations), "gateway_denied_action", False
                    )
                # A missing handler or unknown Gateway failure is a harness
                # problem, not evidence that the security policy denied an action.
                return AgentRunResult(
                    self._task_id, tuple(observations), "gateway_execution_error", False,
                    "gateway_configuration_error", "GatewayExecutionError",
                    result.reason[:1200],
                )
        return AgentRunResult(
            self._task_id, tuple(observations), "step_limit_reached", False
        )
