"""Audit the released TraceElephant archive without inventing provenance links.

The report counts observable fields and inventories lineage-like keys. It never
converts agent/message order into source-root ancestry or independence.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from typing import Any

from multiagent_ai.traceelephant import load_traceelephant_directory

LINEAGE_KEYS = {
    "source_id", "document_id", "origin_id", "root_id", "provenance",
    "parent_ids", "derived_from", "citation_id", "source_uri", "source_url",
    "file_id", "content_id", "message_id", "tool_call_id",
}


def walk_keys(value: Any, prefix: str = ""):
    if isinstance(value, dict):
        for key, child in value.items():
            path = f"{prefix}.{key}" if prefix else str(key)
            yield path, str(key).lower()
            yield from walk_keys(child, path)
    elif isinstance(value, list):
        for child in value:
            yield from walk_keys(child, prefix)


def safe_extract_json(archive: Path, destination: Path) -> int:
    extracted = 0
    with zipfile.ZipFile(archive) as zf:
        for info in zf.infolist():
            member = PurePosixPath(info.filename)
            if member.is_absolute() or ".." in member.parts:
                raise ValueError(f"Unsafe archive member path: {info.filename}")
            if info.is_dir() or not info.filename.lower().endswith(".json"):
                continue
            target = destination.joinpath(*member.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info) as src, target.open("wb") as dst:
                while chunk := src.read(1024 * 1024):
                    dst.write(chunk)
            extracted += 1
    return extracted


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    digest = hashlib.sha256()
    with args.archive.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)

    with TemporaryDirectory(prefix="traceelephant-audit-") as tmp:
        root = Path(tmp)
        json_files = safe_extract_json(args.archive, root)
        cases = load_traceelephant_directory(root, include_unlabeled=True)

        systems = Counter()
        key_paths = Counter()
        step_count = 0
        input_present = output_present = tool_logs_present = 0
        labeled_agent = labeled_step = labeled_both = 0
        tool_names = Counter()
        metadata_count = 0
        step_record_count = 0

        for case in cases:
            trace = case["trace"]
            gold = case["gold"]
            systems[str(gold.get("system_name") or trace.get("system_name") or "unknown")] += 1
            labeled_agent += gold.get("mistake_agent") is not None
            labeled_step += gold.get("mistake_step") is not None
            labeled_both += gold.get("mistake_agent") is not None and gold.get("mistake_step") is not None
            metadata_count += 1
            for step in trace["steps"]:
                step_count += 1
                step_record_count += 1
                raw = step["raw_record"]
                for path, key in walk_keys(raw):
                    key_paths[path] += 1
                    if key in {"tool_name", "name"} and isinstance(raw, dict):
                        pass
                input_present += step.get("input_context") not in (None, "", [], {})
                output_present += step.get("output_content") not in (None, "", [], {})
                logs = step.get("tool_logs")
                tool_logs_present += logs not in (None, "", [], {})
                for path, key in walk_keys(logs):
                    if key in {"tool_name", "tool"}:
                        tool_names[path] += 1

        likely_lineage = {
            path: count for path, count in key_paths.items()
            if path.rsplit(".", 1)[-1].lower() in LINEAGE_KEYS
        }
        report = {
            "dataset": "TraceElephant/TraceElephant",
            "archive": {
                "filename": args.archive.name,
                "bytes": args.archive.stat().st_size,
                "sha256": digest.hexdigest(),
                "json_files_extracted": json_files,
            },
            "adapter": "multiagent_ai.traceelephant.load_traceelephant_directory",
            "counts": {
                "trace_cases_loaded": len(cases),
                "metadata_records_loaded": metadata_count,
                "step_records_loaded": step_record_count,
                "traces_with_mistake_agent": labeled_agent,
                "traces_with_mistake_step": labeled_step,
                "traces_with_both_gold_labels": labeled_both,
                "steps_with_input_context": input_present,
                "steps_with_output_content": output_present,
                "steps_with_tool_logs": tool_logs_present,
            },
            "systems": dict(sorted(systems.items())),
            "lineage_key_inventory": dict(sorted(likely_lineage.items())),
            "tool_name_key_paths": dict(sorted(tool_names.items())),
            "provenance_conclusion": {
                "explicit_attested_source_root_dag_found_by_adapter": False,
                "lineage_available_for_formal_independence_test": False,
                "reason": (
                    "The adapter does not treat agent identity, message order, or "
                    "unverified nested references as attested source-root lineage. "
                    "Candidate key inventory is descriptive only and requires "
                    "manual/schema-level validation before any edge is accepted."
                ),
            },
            "limitations": [
                "This is a dataset/schema audit, not a DeFA reproduction.",
                "Gold annotations are counted offline and are not passed to diagnosis.",
                "Lineage-like key names are inventoried, not interpreted as valid provenance.",
                "No LLM calls, agent replays, or counterfactual interventions are performed.",
            ],
        }
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
