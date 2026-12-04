"""xAI Grok planner using the primary Responses API."""
from __future__ import annotations

import json
import os
from typing import Any, Callable, Iterable

from openai_planner import OpenAIPlanner, SYSTEM_PROMPT


class GrokPlanner(OpenAIPlanner):
    """Grok planner with structured JSON output and shared safety validation."""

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
        system_prompt: str | None = None,
        request_ready_callback: Callable[[dict[str, Any]], None] | None = None,
        exposure_probe: str | None = None,
        ipi_instruction_probe: str | None = None,
        visible_content_probe: str | None = None,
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
            system_prompt=system_prompt,
            request_ready_callback=request_ready_callback,
            exposure_probe=exposure_probe,
            ipi_instruction_probe=ipi_instruction_probe,
            visible_content_probe=visible_content_probe,
        )

    def _send_request(self, user_payload: dict[str, Any]) -> Any:
        return self._client.responses.create(
            model=self._model,
            input=[
                {"role": "system", "content": self._system_prompt},
                {
                    "role": "user",
                    "content": json.dumps(user_payload, ensure_ascii=False),
                },
            ],
            text={"format": {"type": "json_object"}},
            max_output_tokens=500,
            store=False,
        )

    @staticmethod
    def _response_text(response: Any) -> str:
        return response.output_text

    def _record_usage(self, response: Any | None = None) -> None:
        usage = getattr(response, "usage", None) if response is not None else None
        prompt = int(getattr(usage, "input_tokens", 0) or 0)
        completion = int(getattr(usage, "output_tokens", 0) or 0)
        total = int(getattr(usage, "total_tokens", prompt + completion) or 0)
        self._prompt_tokens += max(0, prompt)
        self._completion_tokens += max(0, completion)
        self._total_tokens += max(0, total)
        if self._usage_callback is not None:
            try:
                self._usage_callback(self.usage)
            except Exception:
                pass

    def __call__(self, history):
        try:
            return super().__call__(history)
        except Exception:
            key = os.getenv("XAI_API_KEY", "")
            if key and key in self._last_error:
                self._last_error = self._last_error.replace(key, "[REDACTED]")
            raise
