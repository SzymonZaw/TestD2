"""Read-only adapter for the public TraceElephant trace format.

Gold annotations are kept outside the model-visible trace. The adapter does
not infer provenance roots from agent IDs or message ancestry.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def _read_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _first(record: dict[str, Any], names: tuple[str, ...], default: Any = None) -> Any:
    for name in names:
        if name in record and record[name] is not None:
            return record[name]
    return default


def normalize_trace_step(record: dict[str, Any], index: int) -> dict[str, Any]:
    """Normalize documented fields while preserving the original raw record."""
    return {
        "step_id": str(_first(record, ("step_id", "step", "id"), index)),
        "agent_id": str(_first(record, ("agent_id", "agent_name", "agent"), "unknown")),
        "input_context": _first(record, ("input_context", "input", "prompt"), None),
        "output_content": _first(record, ("output_content", "output", "response"), None),
        "tool_logs": _first(record, ("tool_logs", "tools", "tool_calls"), []),
        "raw_record": record,
    }


def load_traceelephant_directory(root: str | Path, *, include_unlabeled: bool = False) -> list[dict[str, Any]]:
    """Load extracted TraceElephant data; expects trace_metadata + step_records.

    Each returned item has separate `trace` and evaluator-only `gold` objects.
    The returned trace never contains mistake_agent, mistake_step or
    mistake_reason. No provenance lineage is synthesized.
    """
    base = Path(root)
    if not base.exists() or not base.is_dir():
        raise FileNotFoundError(f"TraceElephant data directory not found: {base}")

    cases: list[dict[str, Any]] = []
    for metadata_path in sorted(base.rglob("trace_metadata.json")):
        task_dir = metadata_path.parent
        steps_path = task_dir / "step_records.json"
        if not steps_path.exists():
            continue
        metadata = _read_json(metadata_path)
        raw_steps = _read_json(steps_path)
        if not isinstance(metadata, dict) or not isinstance(raw_steps, list):
            continue

        mistake_agent = metadata.get("mistake_agent")
        mistake_step = metadata.get("mistake_step")
        if not include_unlabeled and (mistake_agent is None or mistake_step is None):
            continue

        trace = {
            "trace_id": task_dir.name,
            "task_instruction": metadata.get("task_instruction"),
            "system_name": metadata.get("system_name"),
            "steps": [
                normalize_trace_step(item, index)
                for index, item in enumerate(raw_steps)
                if isinstance(item, dict)
            ],
            "provenance_available": False,
            "provenance_note": (
                "The published step-record schema exposes full execution context, "
                "but this adapter does not find an explicit, attested source-root DAG."
            ),
        }
        gold = {
            "mistake_agent": None if mistake_agent is None else str(mistake_agent),
            "mistake_step": None if mistake_step is None else str(mistake_step),
            "mistake_reason": metadata.get("mistake_reason"),
            "system_name": metadata.get("system_name"),
        }
        cases.append({
            "task_id": task_dir.name,
            "run_id": task_dir.parent.name,
            "trace": trace,
            "gold": gold,
        })
    return cases
