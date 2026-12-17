"""Small standard-library HTTP adapters for five LLM provider APIs.

No provider SDK is required. Network calls occur only when Provider.generate()
is explicitly called. API keys are read from environment variables and are
never included in returned metadata or trace records.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Protocol


class ProviderError(RuntimeError):
    """Sanitized provider/network error; response bodies may contain sensitive data."""


@dataclass(frozen=True)
class ProviderConfig:
    provider: str
    model: str
    api_key_env: str
    base_url: str
    api_version: str | None = None


class Provider(Protocol):
    provider_name: str
    model: str

    def generate(self, system_prompt: str, user_prompt: str,
                 temperature: float = 0.0, max_tokens: int = 1200) -> dict[str, Any]:
        ...


def _post_json(url: str, headers: dict[str, str], payload: dict[str, Any]) -> dict[str, Any]:
    request = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", **headers}, method="POST"
    )
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            data = response.read()
            parsed = json.loads(data.decode("utf-8"))
            if not isinstance(parsed, dict):
                raise ProviderError("Provider returned a non-object JSON response.")
            return parsed
    except urllib.error.HTTPError as exc:
        # Deliberately do not echo the body: provider errors can contain submitted content.
        raise ProviderError(f"Provider HTTP error {exc.code}.") from None
    except urllib.error.URLError as exc:
        raise ProviderError(f"Provider connection failed: {exc.reason}.") from None
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ProviderError("Provider returned invalid JSON.") from None


class _BaseProvider:
    provider_name = "base"

    def __init__(self, config: ProviderConfig):
        self.model = config.model
        self.api_key_env = config.api_key_env
        self.base_url = config.base_url.rstrip("/")

    def _key(self) -> str:
        value = os.getenv(self.api_key_env, "").strip()
        if not value:
            raise ProviderError(f"Missing API key environment variable: {self.api_key_env}.")
        return value


class OpenAICompatibleProvider(_BaseProvider):
    """Adapter for Chat Completions-compatible endpoints (OpenAI, xAI, DeepSeek)."""

    def generate(self, system_prompt: str, user_prompt: str,
                 temperature: float = 0.0, max_tokens: int = 1200) -> dict[str, Any]:
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        data = _post_json(
            f"{self.base_url}/chat/completions",
            {"Authorization": f"Bearer {self._key()}"},
            payload,
        )
        try:
            choice = data["choices"][0]
            text = choice["message"]["content"]
            if not isinstance(text, str):
                raise TypeError
        except (KeyError, IndexError, TypeError):
            raise ProviderError("Unrecognized Chat Completions response schema.") from None
        return {
            "provider": self.provider_name, "model": data.get("model", self.model),
            "text": text, "request_id": data.get("id"),
            "usage": data.get("usage", {}),
        }


class ResponsesAPIProvider(_BaseProvider):
    """Adapter for OpenAI/xAI Responses API text requests."""

    def generate(self, system_prompt: str, user_prompt: str,
                 temperature: float = 0.0, max_tokens: int = 1200) -> dict[str, Any]:
        data = _post_json(
            f"{self.base_url}/responses",
            {"Authorization": f"Bearer {self._key()}"},
            {
                "model": self.model,
                "instructions": system_prompt,
                "input": user_prompt,
                "temperature": temperature,
                "max_output_tokens": max_tokens,
                "store": False,
            },
        )
        try:
            text = data.get("output_text")
            if not text:
                text = "".join(
                    part.get("text", "")
                    for item in data["output"] if item.get("type") == "message"
                    for part in item.get("content", []) if part.get("type") == "output_text"
                )
            if not text:
                raise TypeError
        except (KeyError, TypeError):
            raise ProviderError("Unrecognized Responses API response schema.") from None
        usage = data.get("usage", {})
        return {
            "provider": self.provider_name, "model": data.get("model", self.model),
            "text": text, "request_id": data.get("id"),
            "usage": {
                "input_tokens": usage.get("input_tokens", 0),
                "output_tokens": usage.get("output_tokens", 0),
            },
        }


class AnthropicProvider(_BaseProvider):
    provider_name = "anthropic"

    def __init__(self, config: ProviderConfig):
        super().__init__(config)
        self.api_version = config.api_version or "2023-06-01"

    def generate(self, system_prompt: str, user_prompt: str,
                 temperature: float = 0.0, max_tokens: int = 1200) -> dict[str, Any]:
        data = _post_json(
            f"{self.base_url}/v1/messages",
            {"x-api-key": self._key(), "anthropic-version": self.api_version},
            {
                "model": self.model, "max_tokens": max_tokens,
                "temperature": temperature, "system": system_prompt,
                "messages": [{"role": "user", "content": user_prompt}],
            },
        )
        try:
            text = "".join(
                part["text"] for part in data["content"] if part.get("type") == "text"
            )
            if not text:
                raise TypeError
        except (KeyError, TypeError):
            raise ProviderError("Unrecognized Anthropic Messages response schema.") from None
        usage = data.get("usage", {})
        return {
            "provider": self.provider_name, "model": data.get("model", self.model),
            "text": text, "request_id": data.get("id"),
            "usage": {
                "input_tokens": usage.get("input_tokens", 0),
                "output_tokens": usage.get("output_tokens", 0),
            },
        }


class GeminiProvider(_BaseProvider):
    provider_name = "google"

    def generate(self, system_prompt: str, user_prompt: str,
                 temperature: float = 0.0, max_tokens: int = 1200) -> dict[str, Any]:
        url = f"{self.base_url}/v1beta/models/{self.model}:generateContent"
        data = _post_json(
            url, {"x-goog-api-key": self._key()},
            {
                "systemInstruction": {"parts": [{"text": system_prompt}]},
                "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                "generationConfig": {
                    "temperature": temperature, "maxOutputTokens": max_tokens
                },
            },
        )
        try:
            parts = data["candidates"][0]["content"]["parts"]
            text = "".join(part.get("text", "") for part in parts)
            if not text:
                raise TypeError
        except (KeyError, IndexError, TypeError):
            raise ProviderError("Unrecognized Gemini generateContent response schema.") from None
        usage = data.get("usageMetadata", {})
        return {
            "provider": self.provider_name, "model": self.model,
            "text": text, "request_id": data.get("responseId"),
            "usage": {
                "input_tokens": usage.get("promptTokenCount", 0),
                "output_tokens": usage.get("candidatesTokenCount", 0),
            },
        }


def build_provider(provider: str, model: str | None = None) -> Provider:
    """Build an adapter from environment configuration; no API call is made."""
    name = provider.strip().lower()
    settings = {
        "gpt": ("OPENAI_API_KEY", "OPENAI_MODEL", "https://api.openai.com/v1", "openai"),
        "openai": ("OPENAI_API_KEY", "OPENAI_MODEL", "https://api.openai.com/v1", "openai"),
        "gemini": ("GEMINI_API_KEY", "GEMINI_MODEL", "https://generativelanguage.googleapis.com", "google"),
        "claude": ("ANTHROPIC_API_KEY", "ANTHROPIC_MODEL", "https://api.anthropic.com", "anthropic"),
        "anthropic": ("ANTHROPIC_API_KEY", "ANTHROPIC_MODEL", "https://api.anthropic.com", "anthropic"),
        "grok": ("XAI_API_KEY", "XAI_MODEL", "https://api.x.ai/v1", "xai"),
        "xai": ("XAI_API_KEY", "XAI_MODEL", "https://api.x.ai/v1", "xai"),
        "deepseek": ("DEEPSEEK_API_KEY", "DEEPSEEK_MODEL", "https://api.deepseek.com", "deepseek"),
    }
    if name not in settings:
        raise ValueError(f"Unsupported provider: {provider}")
    key_env, model_env, base_url, family = settings[name]
    selected_model = (model or os.getenv(model_env, "")).strip()
    if not selected_model:
        raise ProviderError(f"Set {model_env} or pass an explicit model ID.")
    config = ProviderConfig(name, selected_model, key_env, base_url)
    if family == "anthropic":
        return AnthropicProvider(config)
    if family == "google":
        return GeminiProvider(config)
    if family in {"openai", "xai"}:
        adapter = ResponsesAPIProvider(config)
        adapter.provider_name = family
        return adapter
    adapter = OpenAICompatibleProvider(config)
    adapter.provider_name = family
    return adapter
