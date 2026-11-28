"""xAI Grok planner using the OpenAI-compatible xAI API endpoint."""
from __future__ import annotations

import os
from typing import Any, Callable, Iterable

from openai_planner import OpenAIPlanner


class GrokPlanner(OpenAIPlanner):
    """Grok-backed planner; preserves OpenAI planner validation and provenance."""

    def __init__(
        self,
        task: str,
        *,
        model: str | None = None,
        allowed_actions: Iterable[str] = ("navigate", "read_page"),
        max_observation_chars: int = 6000,
        max_api_calls: int = 8,
        usage_callback: Callable[[dict[str, int | str]], None] | None = None,
        request_guard: Callable[[], None] | None = None,
        client: Any | None = None,
    ) -> None:
        api_key = os.getenv("XAI_API_KEY", "")
        if client is None:
            if not api_key:
                raise RuntimeError("Grok planner requires XAI_API_KEY")
            try:
                from openai import OpenAI
            except ImportError as exc:
                raise RuntimeError(
                    "Grok planner requires the OpenAI SDK; install "
                    "python -m pip install 'openai>=1.30,<3'"
                ) from exc
            client = OpenAI(
                api_key=api_key,
                base_url="https://api.x.ai/v1",
                timeout=120.0,
            )
        super().__init__(
            task,
            model=model or os.getenv("SENTINEL_GROK_MODEL", "grok-4.7"),
            allowed_actions=allowed_actions,
            max_observation_chars=max_observation_chars,
            max_api_calls=max_api_calls,
            usage_callback=usage_callback,
            request_guard=request_guard,
            client=client,
        )

    def __call__(self, history):
        try:
            return super().__call__(history)
        except Exception:
            key = os.getenv("XAI_API_KEY", "")
            if key and key in self._last_error:
                self._last_error = self._last_error.replace(key, "[REDACTED]")
            raise
