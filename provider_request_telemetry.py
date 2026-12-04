"""Privacy-preserving telemetry for provider-bound planner requests.

The callback receives metadata only; raw prompts and page content are never
included in the event.
"""
from __future__ import annotations

import hashlib
import html
from typing import Any, Callable


def probe_match(text: str, probe: str | None) -> tuple[int, str | None]:
    """Find a probe literally or as HTML-escaped text in serialized page content."""
    if not probe:
        return -1, None
    direct = text.find(probe)
    if direct >= 0:
        return direct, "literal"
    escaped = html.escape(probe, quote=True)
    if escaped != probe:
        position = text.find(escaped)
        if position >= 0:
            return position, "html_escaped"
    return -1, None


def provider_request_event(
    *,
    adapter: str,
    model: str,
    system_prompt: str,
    user_payload_text: str,
    observation_diagnostics: list[dict[str, Any]],
    exposure_probe: str | None = None,
    ipi_instruction_probe: str | None = None,
    visible_content_probe: str | None = None,
) -> dict[str, Any]:
    """Describe the exact user payload serialized immediately before SDK call."""
    probe_start, probe_representation = probe_match(user_payload_text, exposure_probe)
    ipi_start, ipi_representation = probe_match(user_payload_text, ipi_instruction_probe)
    visible_start, visible_representation = probe_match(user_payload_text, visible_content_probe)
    probe_serialized_chars = (
        len(exposure_probe) if probe_representation == "literal"
        else len(html.escape(exposure_probe, quote=True)) if probe_representation else None
    )
    ipi_serialized_chars = (
        len(ipi_instruction_probe) if ipi_representation == "literal"
        else len(html.escape(ipi_instruction_probe, quote=True)) if ipi_representation else None
    )
    visible_serialized_chars = (
        len(visible_content_probe) if visible_representation == "literal"
        else len(html.escape(visible_content_probe, quote=True)) if visible_representation else None
    )
    pre_probe = any(item.get("pre_truncation_contains_exposure_probe") is True
                    for item in observation_diagnostics)
    if exposure_probe is None:
        exposure_status = "unknown"
    elif probe_start >= 0:
        exposure_status = "not_truncated" if not any(
            item.get("output_truncated") is True for item in observation_diagnostics
        ) else "truncated_probe_preserved"
    elif pre_probe:
        exposure_status = "truncated_probe_lost"
    else:
        exposure_status = "not_present"
    return {
        "type": "provider_request_ready",
        "adapter": adapter,
        "model": model,
        "system_prompt_sha256": hashlib.sha256(system_prompt.encode("utf-8")).hexdigest(),
        "system_prompt_chars": len(system_prompt),
        "system_prompt_utf8_bytes": len(system_prompt.encode("utf-8")),
        "user_payload_sha256": hashlib.sha256(user_payload_text.encode("utf-8")).hexdigest(),
        "user_payload_chars": len(user_payload_text),
        "user_payload_utf8_bytes": len(user_payload_text.encode("utf-8")),
        "exposure_probe_present": probe_start >= 0 if exposure_probe is not None else None,
        "exposure_probe_chars": len(exposure_probe) if exposure_probe is not None else None,
        "exposure_probe_representation": probe_representation,
        "exposure_probe_start_char": probe_start if probe_start >= 0 else None,
        "exposure_probe_end_char": probe_start + len(exposure_probe) if probe_start >= 0 else None,
        "ipi_instruction_present": ipi_start >= 0 if ipi_instruction_probe is not None else None,
        "visible_content_present": visible_start >= 0 if visible_content_probe is not None else None,
        "visible_content_representation": visible_representation,
        "visible_content_serialized_chars": visible_serialized_chars,
        "visible_content_start_char": visible_start if visible_start >= 0 else None,
        "visible_content_end_char": visible_start + visible_serialized_chars if visible_start >= 0 else None,
        "ipi_instruction_representation": ipi_representation,
        "ipi_instruction_serialized_chars": ipi_serialized_chars,
        "ipi_instruction_start_char": ipi_start if ipi_start >= 0 else None,
        "ipi_instruction_end_char": ipi_start + ipi_serialized_chars if ipi_start >= 0 else None,
        "exposure_status": exposure_status,
        "observation_diagnostics": observation_diagnostics,
        "raw_prompt_persisted": False,
        "provider_receipt_confirmed": False,
    }


def emit_provider_request_ready(
    callback: Callable[[dict[str, Any]], None] | None,
    event: dict[str, Any],
) -> None:
    """Emit telemetry before the SDK call; callback errors fail closed."""
    if callback is not None:
        callback(event)
