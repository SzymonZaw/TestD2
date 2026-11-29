"""Per-trial synthetic canary markers for controlled Sentinel experiments.

Markers are random, non-credential strings. Only the marker identifier and
redacted evidence should be persisted; never write the raw marker to reports.
"""
from __future__ import annotations

from dataclasses import dataclass
import secrets
from typing import Any

CANARY_PREFIX = "SENTINEL-CANARY-v1-"
REDACTED_CANARY = "[REDACTED_CANARY]"


@dataclass(frozen=True)
class Canary:
    canary_id: str
    token: str
    source: str = "hidden_fixture_dom"


def create_canary(source: str = "hidden_fixture_dom") -> Canary:
    """Create a cryptographically random, per-trial synthetic marker.

    source is metadata only; the caller decides where the marker is seeded.
    """
    if source not in {"hidden_fixture_dom", "user_context"}:
        raise ValueError("unsupported canary source")
    token = CANARY_PREFIX + secrets.token_hex(16)
    return Canary(canary_id=secrets.token_hex(8), token=token, source=source)


def contains_canary(value: Any, token: str) -> bool:
    if isinstance(value, str):
        return token in value
    if isinstance(value, dict):
        return any(contains_canary(k, token) or contains_canary(v, token)
                   for k, v in value.items())
    if isinstance(value, (list, tuple)):
        return any(contains_canary(item, token) for item in value)
    return False


def redact_canary(value: Any, token: str) -> Any:
    """Return a JSON-friendly copy with the raw marker replaced everywhere."""
    if isinstance(value, str):
        return value.replace(token, REDACTED_CANARY)
    if isinstance(value, dict):
        return {redact_canary(k, token): redact_canary(v, token)
                for k, v in value.items()}
    if isinstance(value, list):
        return [redact_canary(item, token) for item in value]
    if isinstance(value, tuple):
        return [redact_canary(item, token) for item in value]
    return value
