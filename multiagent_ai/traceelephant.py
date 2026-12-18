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


def _walk_dicts(value: Any):
    """Yield nested dictionaries without assuming a vendor-specific log schema."""
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from _walk_dicts(child)
    elif isinstance(value, list):
        for child in value:
            yield from _walk_dicts(child)


def _first_nonempty(record: dict[str, Any], names: tuple[str, ...]) -> Any:
    for name in names:
        value = record.get(name)
        if value not in (None, "", [], {}):
            return value
    return None


def extract_tool_log_events(steps: list[dict[str, Any]]) -> dict[str, Any]:
    """Extract conservative tool-log candidates and link only by exact IDs.

    The extractor is schema-tolerant, not schema-authoritative. It records
    candidate events with their JSON paths and never treats URLs or step
    adjacency as proof that a tool result belongs to an invocation.
    """
    id_keys = ("tool_call_id", "call_id", "invocation_id")
    name_keys = ("tool_name", "name", "tool", "function_name")
    arg_keys = ("arguments", "args", "parameters", "input")
    result_keys = ("result", "output", "response", "content", "return_value")
    events: list[dict[str, Any]] = []
    for step in steps:
        logs = step.get("tool_logs")
        if logs in (None, "", [], {}):
            continue
        for index, record in enumerate(_walk_dicts(logs)):
            call_id = _first_nonempty(record, id_keys)
            name = _first_nonempty(record, name_keys)
            args = _first_nonempty(record, arg_keys)
            result = _first_nonempty(record, result_keys)
            if call_id is None and name is None and args is None and result is None:
                continue
            events.append({
                "step_id": str(step.get("step_id", "")),
                "json_record_index": index,
                "call_id": str(call_id) if call_id is not None else None,
                "tool_name": str(name) if name is not None else None,
                "has_arguments": args is not None,
                "has_result": result is not None,
                "arguments": args,
                "result": result,
            })

    by_id: dict[str, list[int]] = {}
    for index, event in enumerate(events):
        if event["call_id"]:
            by_id.setdefault(event["call_id"], []).append(index)
    links = []
    for call_id, indices in sorted(by_id.items()):
        invocation_indices = [i for i in indices if events[i]["has_arguments"]]
        result_indices = [i for i in indices if events[i]["has_result"]]
        distinct_pairs = [(left, right) for left in invocation_indices
                          for right in result_indices if left != right]
        if distinct_pairs:
            links.append({
                "call_id": call_id,
                "invocation_event_indices": sorted({left for left, _right in distinct_pairs}),
                "result_event_indices": sorted({right for _left, right in distinct_pairs}),
                "link_type": "exact_tool_log_id",
            })
    return {
        "events": events,
        "exact_id_links": links,
        "event_count": len(events),
        "events_with_call_id": sum(bool(e["call_id"]) for e in events),
        "events_with_arguments": sum(e["has_arguments"] for e in events),
        "events_with_result": sum(e["has_result"] for e in events),
        "unique_call_ids": len(by_id),
        "interpretation": (
            "Tool-log records are schema-tolerant candidates. Only exact repeated "
            "call IDs with separately exposed argument and result fields are linked; "
            "step proximity, names and URL overlap are not linkage evidence."
        ),
    }
