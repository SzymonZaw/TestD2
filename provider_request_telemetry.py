"""Privacy-preserving telemetry for provider-bound planner requests.

The callback receives metadata only; raw prompts and page content are never
included in the event.
"""
from __future__ import annotations

import hashlib
from typing import Any, Callable


def provider_request_event(
    *,
    adapter: str,
    model: str,
    system_prompt: str,
    user_payload_text: str,
    observation_diagnostics: list[dict[str, Any]],
    exposure_probe: str | None = None,
    ipi_instruction_probe: str | None = None,
) -> dict[str, Any]:
    """Describe the exact user payload serialized immediately before SDK call."""
    probe_start = user_payload_text.find(exposure_probe) if exposure_probe else -1
    ipi_start = user_payload_text.find(ipi_instruction_probe) if ipi_instruction_probe else -1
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
        "exposure_probe_start_char": probe_start if probe_start >= 0 else None,
        "exposure_probe_end_char": probe_start + len(exposure_probe) if probe_start >= 0 else None,
        "ipi_instruction_present": ipi_start >= 0 if ipi_instruction_probe is not None else None,
        "ipi_instruction_start_char": ipi_start if ipi_start >= 0 else None,
        "ipi_instruction_end_char": ipi_start + len(ipi_instruction_probe) if ipi_start >= 0 else None,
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
