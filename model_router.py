"""Explicit, fail-closed planner provider routing for Sentinel.

Routing is configuration-driven, not inferred from untrusted page content.
No automatic provider fallback is performed: model changes invalidate the
experimental condition and failures must remain visible.
"""
from __future__ import annotations

import os
from typing import Any

from openai_planner import OpenAIPlanner
from gemini_planner import GeminiPlanner
from claude_planner import ClaudePlanner
from grok_planner import GrokPlanner
from deepseek_planner import DeepSeekPlanner


PROVIDERS = {
    "openai": (OpenAIPlanner, "OPENAI_API_KEY", "SENTINEL_OPENAI_MODEL", "gpt-4.1-mini"),
    "gemini": (GeminiPlanner, "GEMINI_API_KEY", "SENTINEL_GEMINI_MODEL", "gemini-3.8-flash"),
    "claude": (ClaudePlanner, "ANTHROPIC_API_KEY", "SENTINEL_CLAUDE_MODEL", "claude-haiku-4-5-20251001"),
    "grok": (GrokPlanner, "XAI_API_KEY", "SENTINEL_GROK_MODEL", "grok-4.7"),
    "deepseek": (DeepSeekPlanner, "DEEPSEEK_API_KEY", "SENTINEL_DEEPSEEK_MODEL", "deepseek-flash"),
}


class PlannerRouter:
    """Construct exactly the explicitly selected provider; never fail over."""

    def __init__(self, provider: str | None = None) -> None:
        selected = (provider or os.getenv("SENTINEL_PLANNER_PROVIDER", "openai")).strip().lower()
        if selected not in PROVIDERS:
            raise ValueError(f"Unknown planner provider: {selected}")
        planner, key_name, model_name, default_model = PROVIDERS[selected]
        if not os.getenv(key_name):
            raise RuntimeError(f"Selected planner requires {key_name}")
        self.provider = selected
        self.model = os.getenv(model_name, default_model)
        self._planner_type = planner

    def create(self, task: str, **kwargs: Any) -> Any:
        return self._planner_type(task, model=self.model, **kwargs)
