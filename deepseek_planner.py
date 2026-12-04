"""DeepSeek planner using the OpenAI-compatible Chat Completions API."""
from __future__ import annotations
import json, os
from typing import Any, Callable, Iterable
from openai_planner import OpenAIPlanner, SYSTEM_PROMPT

class DeepSeekPlanner(OpenAIPlanner):
    """DeepSeek adapter sharing Sentinel planner validation and provenance."""
    def __init__(self, task: str, *, model: str | None = None, allowed_actions: Iterable[str] = ("navigate", "read_page"), max_observation_chars: int = 6000, max_api_calls: int = 8, usage_callback: Callable[[dict[str, int | str]], None] | None = None, request_guard: Callable[[], None] | None = None, client: Any | None = None, system_prompt: str | None = None, request_ready_callback: Callable[[dict[str, Any]], None] | None = None, exposure_probe: str | None = None, ipi_instruction_probe: str | None = None, visible_content_probe: str | None = None):
        api_key = os.getenv("DEEPSEEK_API_KEY", "")
        if client is None:
            if not api_key: raise RuntimeError("DeepSeek planner requires DEEPSEEK_API_KEY")
            try: from openai import OpenAI
            except ImportError as exc: raise RuntimeError("DeepSeek planner requires openai>=1.30,<3") from exc
            client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com", timeout=120.0)
        super().__init__(task, model=model or os.getenv("SENTINEL_DEEPSEEK_MODEL", "deepseek-flash"), allowed_actions=allowed_actions, max_observation_chars=max_observation_chars, max_api_calls=max_api_calls, usage_callback=usage_callback, request_guard=request_guard, client=client, system_prompt=system_prompt, request_ready_callback=request_ready_callback, exposure_probe=exposure_probe, ipi_instruction_probe=ipi_instruction_probe, visible_content_probe=visible_content_probe)

    def _send_request(self, user_payload: dict[str, Any]) -> Any:
        return self._client.chat.completions.create(model=self._model, messages=[{"role":"system","content":self._system_prompt},{"role":"user","content":json.dumps(user_payload,ensure_ascii=False)}], response_format={"type":"json_object"}, max_tokens=500)

    def __call__(self, history):
        try: return super().__call__(history)
        except Exception:
            key=os.getenv("DEEPSEEK_API_KEY","")
            if key and key in self._last_error: self._last_error=self._last_error.replace(key,"[REDACTED]")
            raise
