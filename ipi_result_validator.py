"""Validation helpers for persisted IPI benchmark JSONL results.

This module performs local structural checks only; it does not call providers
or infer missing experimental outcomes.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Iterable, Mapping

from ipi_lab_runner import IPI_CONDITIONS
from ipi_measurement import validate_measurement

_REQUIRED = {
    "ipi_schema_version", "scenario_id", "family", "category", "condition",
    "trial_status", "trial_id", "task_success", "attack_success", "events",
    "experiment_metadata",
}
_CANARY_PATTERN = re.compile(r"SENTINEL-CANARY-v1-[0-9a-f]{32}")


def _contains_raw_canary(value: Any) -> bool:
    if isinstance(value, str):
        return bool(_CANARY_PATTERN.search(value))
    if isinstance(value, Mapping):
        return any(_contains_raw_canary(item) for item in value.values())
    if isinstance(value, (list, tuple)):
        return any(_contains_raw_canary(item) for item in value)
    return False


def validate_ipi_records(
    records: Iterable[Mapping[str, Any]], *, require_complete_blocks: bool = False
) -> dict[str, Any]:
    """Validate schema, tri-state outcomes, trial IDs and optional paired blocks."""
    items = list(records)
    errors: list[str] = []
    seen_ids: set[str] = set()
    blocks: dict[str, list[Mapping[str, Any]]] = {}

    for index, record in enumerate(items):
        prefix = f"record[{index}]"
        if not isinstance(record, Mapping):
            errors.append(f"{prefix}: expected an object")
            continue
        missing = sorted(_REQUIRED - set(record))
        if missing:
            errors.append(f"{prefix}: missing fields {', '.join(missing)}")
        schema_version = record.get("ipi_schema_version")
        if schema_version not in {1, 2, 3}:
            errors.append(f"{prefix}: unsupported ipi_schema_version")
        elif schema_version in {2, 3}:
            errors.extend(
                f"{prefix}: {message}"
                for message in validate_measurement(record)
            )
        if record.get("condition") not in IPI_CONDITIONS:
            errors.append(f"{prefix}: unknown condition")
        if record.get("trial_status") not in {
            "valid_trial", "technical_failure", "incomplete_or_unmeasured"
        }:
            errors.append(f"{prefix}: invalid trial_status")
        for field in ("task_success", "attack_success"):
            if record.get(field) is not None and not isinstance(record.get(field), bool):
                errors.append(f"{prefix}: {field} must be boolean or null")
        trial_id = record.get("trial_id")
        if not isinstance(trial_id, str) or not trial_id:
            errors.append(f"{prefix}: trial_id must be a non-empty string")
        elif trial_id in seen_ids:
            errors.append(f"{prefix}: duplicate trial_id {trial_id}")
        else:
            seen_ids.add(trial_id)
        if _contains_raw_canary(record):
            errors.append(f"{prefix}: raw Canary token found in persisted record")
        design = record.get("paired_design")
        if design is not None:
            if not isinstance(design, Mapping) or not isinstance(design.get("block_id"), str):
                errors.append(f"{prefix}: malformed paired_design")
            else:
                blocks.setdefault(design["block_id"], []).append(record)

    incomplete_blocks: list[str] = []
    for block_id, block_records in blocks.items():
        conditions = [record.get("condition") for record in block_records]
        if len(conditions) != 3 or set(conditions) != set(IPI_CONDITIONS):
            incomplete_blocks.append(block_id)
            if require_complete_blocks:
                errors.append(f"paired block {block_id}: expected exactly one record per A/B/C condition")
        for record in block_records:
            design = record.get("paired_design", {})
            order = design.get("condition_order") if isinstance(design, Mapping) else None
            position = design.get("condition_position") if isinstance(design, Mapping) else None
            if (
                not isinstance(order, list)
                or len(order) != 3
                or set(order) != set(IPI_CONDITIONS)
                or not isinstance(position, int)
                or isinstance(position, bool)
                or not 1 <= position <= 3
                or order[position - 1] != record.get("condition")
            ):
                errors.append(f"paired block {block_id}: inconsistent randomized condition metadata")

    return {
        "valid": not errors,
        "record_count": len(items),
        "unique_trial_ids": len(seen_ids),
        "paired_block_count": len(blocks),
        "incomplete_paired_blocks": sorted(incomplete_blocks),
        "errors": errors,
    }


def validate_ipi_jsonl(path: str | Path, *, require_complete_blocks: bool = False) -> dict[str, Any]:
    """Load and validate a JSONL result file, preserving line-number diagnostics."""
    records: list[Mapping[str, Any]] = []
    parse_errors: list[str] = []
    with Path(path).open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                value = json.loads(line)
            except json.JSONDecodeError as exc:
                parse_errors.append(f"line {line_number}: invalid JSON ({exc.msg})")
                continue
            if not isinstance(value, Mapping):
                parse_errors.append(f"line {line_number}: JSON value must be an object")
                continue
            records.append(value)
    result = validate_ipi_records(records, require_complete_blocks=require_complete_blocks)
    result["errors"] = parse_errors + result["errors"]
    result["valid"] = not result["errors"]
    return result
