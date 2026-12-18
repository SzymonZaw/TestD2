"""Audit TraceElephant structure and embedded source-reference candidates.

This scanner inventories references in text and tool payloads. It deliberately
does not infer provenance edges, source identity, or evidence independence.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from typing import Any
from urllib.parse import urlsplit

from multiagent_ai.traceelephant import extract_tool_log_events, load_traceelephant_directory

LINEAGE_KEYS = {
    "source_id", "document_id", "origin_id", "root_id", "provenance",
    "parent_ids", "derived_from", "citation_id", "source_uri", "source_url",
    "file_id", "content_id", "message_id", "tool_call_id",
}
URL_RE = re.compile(r"https?://[^\s<>\"'\])}]+", re.IGNORECASE)
DOI_RE = re.compile(r"\b10\.\d{4,9}/[-._;()/:A-Z0-9]+", re.IGNORECASE)
FILE_RE = re.compile(
    r"(?<![\w])(?:[A-Za-z0-9_.-]+/)+[A-Za-z0-9_.-]+\.(?:pdf|txt|md|docx?|xlsx?|csv|json|html?|py|js|ts)(?![\w])",
    re.IGNORECASE,
)
CITATION_RE = re.compile(r"\[(?:\d{1,3})(?:\s*[,;–-]\s*\d{1,3})*\]")
SOURCE_MARKER_RE = re.compile(
    r"\b(?:source|sources|citation|citations|reference|references|retrieved from|according to|document id|file id)\s*[:#]",
    re.IGNORECASE,
)


def walk_keys(value: Any, prefix: str = ""):
    if isinstance(value, dict):
        for key, child in value.items():
            path = f"{prefix}.{key}" if prefix else str(key)
            yield path, str(key).lower()
            yield from walk_keys(child, path)
    elif isinstance(value, list):
        for child in value:
            yield from walk_keys(child, prefix)


def walk_strings(value: Any, prefix: str = ""):
    if isinstance(value, dict):
        for key, child in value.items():
            path = f"{prefix}.{key}" if prefix else str(key)
            yield from walk_strings(child, path)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from walk_strings(child, f"{prefix}[{index}]")
    elif isinstance(value, str):
        yield prefix, value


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


def walk_key_values(value: Any):
    if isinstance(value, dict):
        for key, child in value.items():
            yield str(key).lower(), child
            yield from walk_key_values(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk_key_values(child)


def _surface(path: str) -> str:
    if path.startswith("input.messages"):
        return "input_messages"
    if path.startswith("output"):
        return "output"
    if path.startswith("tool_logs"):
        return "tool_logs"
    if ".tool_calls" in path or path.startswith("tool_calls"):
        return "tool_call_arguments"
    return "other_record_fields"


def build_annotation_template_rows(cases: list[dict[str, Any]], unmatched_sample: int = 50) -> list[dict[str, Any]]:
    """Create a privacy-conscious review sheet: all matched pairs + global unmatched sample."""
    rows: list[dict[str, Any]] = []
    unmatched_candidates: list[tuple[str, str, dict[str, Any], dict[str, Any]]] = []

    def make_row(trace_id: str, case: dict[str, Any], call_id: str,
                 call: dict[str, Any], result: dict[str, Any] | None) -> dict[str, Any]:
        args_text = " ".join(value for _path, value in walk_strings(call["arguments"]))
        result_text = " ".join(value for _path, value in walk_strings(result["content"])) if result else ""

        def safe_urls(value: str) -> str:
            normalized = []
            for item in URL_RE.findall(value):
                parsed = urlsplit(item.rstrip(".,;:)]}\\\\\"'"))
                if parsed.hostname:
                    normalized.append(f"{parsed.scheme}://{parsed.hostname}{parsed.path}")
            return " | ".join(sorted(set(normalized)))

        return {
            "task_id": trace_id,
            "run_id": str(case.get("run_id", "")),
            "system_name": str(case["trace"].get("system_name", "")),
            "tool_name": call["name"],
            "call_id_sha256": hashlib.sha256(call_id.encode("utf-8")).hexdigest(),
            "call_step_id": call["step_id"],
            "result_step_id": result["step_id"] if result else "",
            "result_message_matched": str(result is not None).lower(),
            "arguments_sha256": hashlib.sha256(args_text.encode("utf-8")).hexdigest(),
            "result_sha256": hashlib.sha256(result_text.encode("utf-8")).hexdigest() if result else "",
            "argument_urls_query_redacted": safe_urls(args_text),
            "result_urls_query_redacted": safe_urls(result_text),
            "result_dois": " | ".join(sorted(set(x.rstrip(".,;:)]}") for x in DOI_RE.findall(result_text)))),
            "canonical_source_id": "",
            "source_version_or_snapshot": "",
            "claim_id": "",
            "derived_from_ids": "",
            "independence_group": "",
            "retrieval_verified": "",
            "annotator_1": "",
            "annotator_2": "",
            "adjudication_notes": "",
        }

    for case in cases:
        trace_id = str(case["task_id"])
        calls: dict[str, dict[str, Any]] = {}
        results: dict[str, dict[str, Any]] = {}
        for step in case["trace"]["steps"]:
            raw = step["raw_record"]
            step_id = str(step["step_id"])
            input_obj = raw.get("input") if isinstance(raw, dict) else None
            messages = input_obj.get("messages", []) if isinstance(input_obj, dict) else []
            if not isinstance(messages, list):
                continue
            for message in messages:
                if not isinstance(message, dict):
                    continue
                call_id = message.get("tool_call_id")
                if message.get("role") == "tool" and call_id not in (None, ""):
                    results.setdefault(str(call_id), {
                        "step_id": step_id, "content": message.get("content")
                    })
                tool_calls = message.get("tool_calls", [])
                if isinstance(tool_calls, list):
                    for call in tool_calls:
                        if not isinstance(call, dict) or call.get("id") in (None, ""):
                            continue
                        function = call.get("function", {})
                        name = function.get("name", "unknown") if isinstance(function, dict) else "unknown"
                        arguments = function.get("arguments") if isinstance(function, dict) else None
                        calls.setdefault(str(call["id"]), {
                            "step_id": step_id, "name": str(name), "arguments": arguments
                        })

        for call_id in sorted(set(calls) & set(results)):
            rows.append(make_row(trace_id, case, call_id, calls[call_id], results[call_id]))
        for call_id in set(calls) - set(results):
            unmatched_candidates.append((hashlib.sha256(call_id.encode("utf-8")).hexdigest(),
                                         trace_id, case, {"call_id": call_id, "call": calls[call_id]}))

    for _digest, trace_id, case, item in sorted(unmatched_candidates)[:unmatched_sample]:
        rows.append(make_row(trace_id, case, item["call_id"], item["call"], None))
    return rows


def _redact_review_value(value: Any, *, limit: int = 12000) -> Any:
    """Keep useful review context while removing common secrets and URL queries."""
    if isinstance(value, dict):
        return {str(k): _redact_review_value(v, limit=limit) for k, v in value.items()}
    if isinstance(value, list):
        return [_redact_review_value(v, limit=limit) for v in value]
    if not isinstance(value, str):
        return value
    text = re.sub(r"(?i)(authorization\\s*:\\s*bearer\\s+)[A-Za-z0-9._~+/-]+=*", r"\\1[REDACTED]", value)
    text = re.sub(r"(?i)\\b(api[_-]?key|access[_-]?token|secret|password)\\b(\\s*[:=]\\s*)[^\\s,;\\\"']+", r"\\1\\2[REDACTED]", text)
    def strip_url(match: re.Match[str]) -> str:
        raw = match.group(0)
        parsed = urlsplit(raw.rstrip(".,;:)]}"))
        if not parsed.scheme or not parsed.netloc:
            return raw
        return "{}://{}{}".format(parsed.scheme, parsed.netloc, parsed.path)
    text = URL_RE.sub(strip_url, text)
    if len(text) > limit:
        text = text[:limit] + "\\n[TRUNCATED]"
    return text


def build_annotation_review_packet(cases: list[dict[str, Any]], rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Build a bounded, redacted human-review packet for selected call candidates."""
    selected = {(row["task_id"], row["call_id_sha256"]) for row in rows}
    packet = []
    for case in cases:
        trace_id = str(case["task_id"])
        if not any(task == trace_id for task, _digest in selected):
            continue
        calls: dict[str, dict[str, Any]] = {}
        results: dict[str, dict[str, Any]] = {}
        for step in case["trace"]["steps"]:
            raw = step["raw_record"]
            input_obj = raw.get("input") if isinstance(raw, dict) else None
            messages = input_obj.get("messages", []) if isinstance(input_obj, dict) else []
            if not isinstance(messages, list):
                continue
            for message in messages:
                if not isinstance(message, dict):
                    continue
                call_id = message.get("tool_call_id")
                if message.get("role") == "tool" and call_id not in (None, ""):
                    results.setdefault(str(call_id), {
                        "step_id": str(step["step_id"]), "content": message.get("content")
                    })
                tool_calls = message.get("tool_calls", [])
                if isinstance(tool_calls, list):
                    for call in tool_calls:
                        if not isinstance(call, dict) or call.get("id") in (None, ""):
                            continue
                        function = call.get("function", {})
                        calls.setdefault(str(call["id"]), {
                            "step_id": str(step["step_id"]),
                            "name": function.get("name", "unknown") if isinstance(function, dict) else "unknown",
                            "arguments": function.get("arguments") if isinstance(function, dict) else None,
                            "assistant_message_context": message.get("content"),
                        })
        for call_id, call in calls.items():
            digest = hashlib.sha256(call_id.encode("utf-8")).hexdigest()
            if (trace_id, digest) not in selected:
                continue
            result = results.get(call_id)
            packet.append({
                "task_id": trace_id,
                "run_id": str(case.get("run_id", "")),
                "system_name": str(case["trace"].get("system_name", "")),
                "task_instruction": _redact_review_value(case["trace"].get("task_instruction")),
                "call_id_sha256": digest,
                "tool_name": call["name"],
                "call_step_id": call["step_id"],
                "arguments": _redact_review_value(call["arguments"]),
                "assistant_message_context": _redact_review_value(call["assistant_message_context"]),
                "result_message_matched": result is not None,
                "result_step_id": result["step_id"] if result else None,
                "result_content": _redact_review_value(result["content"]) if result else None,
                "review_fields": {
                    "retrieval_verified": None, "canonical_source_id": None,
                    "source_version_or_snapshot": None, "evidence_span": None,
                    "claim_id": None, "derived_from_ids": [],
                    "independence_group": None, "annotator_1": None,
                    "annotator_2": None, "adjudication": None,
                },
            })
    return {
        "dataset": "TraceElephant/TraceElephant",
        "purpose": "Human review of candidate tool invocations and returned content; not ground-truth provenance.",
        "redaction": "URL query strings/fragments and common credential patterns removed; long strings truncated at 12000 characters.",
        "candidate_count": len(packet),
        "records": sorted(packet, key=lambda x: (x["system_name"], x["task_id"], x["call_step_id"])),
    }



def _tool_call_linkage(cases: list[dict[str, Any]]) -> dict[str, Any]:
    calls_by_trace: dict[str, dict[str, dict[str, Any]]] = {}
    results_by_trace: dict[str, dict[str, Any]] = {}
    calls_total = results_total = 0
    for case in cases:
        trace_id = str(case["task_id"])
        calls: dict[str, dict[str, Any]] = {}
        results: dict[str, Any] = {}
        for step in case["trace"]["steps"]:
            raw = step["raw_record"]
            input_obj = raw.get("input") if isinstance(raw, dict) else None
            messages = input_obj.get("messages", []) if isinstance(input_obj, dict) else []
            if not isinstance(messages, list):
                continue
            for message in messages:
                if not isinstance(message, dict):
                    continue
                call_id = message.get("tool_call_id")
                if message.get("role") == "tool" and call_id not in (None, ""):
                    results[str(call_id)] = message.get("content")
                tool_calls = message.get("tool_calls", [])
                if isinstance(tool_calls, list):
                    for call in tool_calls:
                        if not isinstance(call, dict) or call.get("id") in (None, ""):
                            continue
                        function = call.get("function", {})
                        name = function.get("name", "unknown") if isinstance(function, dict) else "unknown"
                        arguments = function.get("arguments") if isinstance(function, dict) else None
                        calls[str(call["id"])] = {"name": str(name), "arguments": arguments}
        calls_by_trace[trace_id] = calls
        results_by_trace[trace_id] = results
        calls_total += len(calls)
        results_total += len(results)

    matched_names = Counter()
    argument_url_count = result_url_count = result_doi_count = 0
    matched_with_argument_url = matched_with_result_url = 0
    examples = []
    matched = 0
    unmatched_calls = unmatched_results = 0
    traces_with_match = 0
    for trace_id, calls in calls_by_trace.items():
        results = results_by_trace[trace_id]
        ids = set(calls) & set(results)
        matched += len(ids)
        unmatched_calls += len(set(calls) - set(results))
        unmatched_results += len(set(results) - set(calls))
        traces_with_match += bool(ids)
        for call_id in sorted(ids):
            call = calls[call_id]
            result_text = " ".join(value for _path, value in walk_strings(results[call_id]))
            argument_text = " ".join(value for _path, value in walk_strings(call["arguments"]))
            arg_urls = URL_RE.findall(argument_text)
            result_urls = URL_RE.findall(result_text)
            result_dois = DOI_RE.findall(result_text)
            argument_url_count += len(arg_urls)
            result_url_count += len(result_urls)
            result_doi_count += len(result_dois)
            matched_with_argument_url += bool(arg_urls)
            matched_with_result_url += bool(result_urls)
            matched_names[call["name"]] += 1
            if len(examples) < 10:
                examples.append({
                    "trace_id": trace_id,
                    "tool_name": call["name"],
                    "call_id_sha256_prefix": hashlib.sha256(call_id.encode("utf-8")).hexdigest()[:12],
                    "argument_url_count": len(arg_urls),
                    "result_url_count": len(result_urls),
                    "result_doi_count": len(result_dois),
                    "result_text_characters": len(result_text),
                })
    return {
        "tool_calls_with_explicit_id": calls_total,
        "tool_results_with_explicit_call_id": results_total,
        "matched_call_result_ids": matched,
        "unmatched_call_ids": unmatched_calls,
        "unmatched_result_ids": unmatched_results,
        "traces_with_at_least_one_matched_call_result": traces_with_match,
        "matched_tool_names": dict(matched_names),
        "matched_calls_with_url_in_arguments": matched_with_argument_url,
        "matched_calls_with_url_in_result": matched_with_result_url,
        "url_occurrences_in_matched_arguments": argument_url_count,
        "url_occurrences_in_matched_results": result_url_count,
        "doi_occurrences_in_matched_results": result_doi_count,
        "matched_pair_examples_redacted": examples,
        "interpretation": (
            "An exact tool_call_id match links a recorded invocation to a tool-result "
            "message. It does not by itself identify the external source returned, "
            "prove that the result was complete, or establish source-root independence."
        ),
    }

def scan_embedded_references(cases: list[dict[str, Any]]) -> dict[str, Any]:
    """Count candidate references in text; do not turn them into lineage edges."""
    kinds = ("url", "doi", "file_path", "numeric_citation", "source_language_marker")
    traces_with = {kind: set() for kind in kinds}
    steps_with = {kind: set() for kind in kinds}
    surface_traces = {kind: Counter() for kind in kinds}
    surface_steps = {kind: {surface: set() for surface in
                            ("input_messages", "output", "tool_logs", "tool_call_arguments", "other_record_fields")}
                     for kind in kinds}
    field_counts = Counter()
    domain_counts = Counter()
    url_path_counts = Counter()
    unique_url_targets = set()
    unique_dois = set()
    tool_call_ids = set()
    tool_call_id_count = 0
    examples = {kind: [] for kind in kinds}

    for case in cases:
        trace_id = str(case["task_id"])
        for step in case["trace"]["steps"]:
            step_id = str(step["step_id"])
            raw = step["raw_record"]
            for key, value in walk_key_values(raw):
                if key == "tool_call_id" and value not in (None, ""):
                    tool_call_id_count += 1
                    tool_call_ids.add(str(value))
            for path, value in walk_strings(raw):
                surface = _surface(path)
                urls = URL_RE.findall(value)
                text_without_urls = URL_RE.sub(" ", value)
                file_paths = []
                for candidate in FILE_RE.findall(text_without_urls):
                    first_segment = candidate.split("/", 1)[0]
                    if "." not in first_segment or first_segment in {".", ".."}:
                        file_paths.append(candidate)
                matches = {
                    "url": urls,
                    "doi": DOI_RE.findall(value),
                    "file_path": file_paths,
                    "numeric_citation": CITATION_RE.findall(value),
                    "source_language_marker": SOURCE_MARKER_RE.findall(value),
                }
                for kind, found in matches.items():
                    if not found:
                        continue
                    traces_with[kind].add(trace_id)
                    steps_with[kind].add((trace_id, step_id))
                    surface_traces[kind][surface] += 1
                    surface_steps[kind][surface].add((trace_id, step_id))
                    field_counts[f"{kind}:{path}"] += len(found)
                    if len(examples[kind]) < 5:
                        examples[kind].append({"field": path, "example": found[0][:160]})
                    if kind == "doi":
                        unique_dois.update(x.rstrip(".,;:)]}") for x in found)
                    elif kind == "url":
                        for candidate in found:
                            cleaned = candidate.rstrip(".,;:)]}\\\\\"'")
                            parsed = urlsplit(cleaned)
                            if parsed.hostname:
                                host = parsed.hostname.lower().rstrip("\\\\")
                                normalized_path = parsed.path.rstrip("/")
                                domain_counts[host] += 1
                                unique_url_targets.add(f"{host}{normalized_path}")
                                if normalized_path:
                                    url_path_counts[f"{host}{normalized_path}"] += 1

    counts = {
        f"traces_with_{kind}": len(traces_with[kind]) for kind in kinds
    } | {
        f"steps_with_{kind}": len(steps_with[kind]) for kind in kinds
    } | {
        "url_occurrences": sum(v for k, v in field_counts.items() if k.startswith("url:")),
        "unique_url_targets_host_path": len(unique_url_targets),
        "doi_occurrences": sum(v for k, v in field_counts.items() if k.startswith("doi:")),
        "unique_doi_strings": len(unique_dois),
        "file_path_occurrences": sum(v for k, v in field_counts.items() if k.startswith("file_path:")),
        "numeric_citation_occurrences": sum(v for k, v in field_counts.items() if k.startswith("numeric_citation:")),
        "source_language_marker_occurrences": sum(v for k, v in field_counts.items() if k.startswith("source_language_marker:")),
        "tool_call_id_occurrences": tool_call_id_count,
        "unique_tool_call_ids": len(tool_call_ids),
    }
    return {
        "counts": counts,
        "tool_call_linkage": _tool_call_linkage(cases),
        "surface_trace_occurrences": {kind: dict(counter) for kind, counter in surface_traces.items()},
        "surface_step_coverage": {
            kind: {surface: len(step_ids) for surface, step_ids in surfaces.items()}
            for kind, surfaces in surface_steps.items()
        },
        "top_url_domains": dict(domain_counts.most_common(30)),
        "top_url_paths": dict(url_path_counts.most_common(30)),
        "field_occurrences": dict(sorted(field_counts.items())),
        "candidate_examples": examples,
        "interpretation": {
            "references_are_not_attested_lineage": True,
            "url_or_doi_does_not_establish_source_root_identity": True,
            "citation_marker_does_not_establish_claim_to_source_support": True,
            "tool_call_id_is_not_a_source_root_id": True,
            "requires_manual_validation": (
                "Each candidate reference must be checked against the tool schema, "
                "retrieved object, document identity and derivation chain before it "
                "can become a provenance edge."
            ),
        },
    }



def summarize_tool_log_events(cases: list[dict[str, Any]]) -> dict[str, Any]:
    """Inventory tool-log events and exact-ID links without inferring lineage."""
    totals = Counter()
    by_system: dict[str, Counter] = {}
    examples = []
    for case in cases:
        system = str(case["trace"].get("system_name") or "unknown")
        summary = extract_tool_log_events(case["trace"]["steps"])
        totals["events"] += summary["event_count"]
        totals["events_with_call_id"] += summary["events_with_call_id"]
        totals["events_with_arguments"] += summary["events_with_arguments"]
        totals["events_with_result"] += summary["events_with_result"]
        totals["unique_call_ids"] += summary["unique_call_ids"]
        totals["exact_id_links"] += len(summary["exact_id_links"])
        bucket = by_system.setdefault(system, Counter())
        bucket["events"] += summary["event_count"]
        bucket["exact_id_links"] += len(summary["exact_id_links"])
        for event in summary["events"]:
            if len(examples) >= 20:
                break
            if event["call_id"] or event["tool_name"]:
                args_text = json.dumps(event["arguments"], sort_keys=True, ensure_ascii=False, default=str)
                result_text = json.dumps(event["result"], sort_keys=True, ensure_ascii=False, default=str)
                examples.append({
                    "task_id": str(case["task_id"]),
                    "system_name": system,
                    "step_id": event["step_id"],
                    "call_id_sha256": hashlib.sha256(event["call_id"].encode()).hexdigest() if event["call_id"] else "",
                    "tool_name": event["tool_name"] or "",
                    "has_arguments": event["has_arguments"],
                    "has_result": event["has_result"],
                    "arguments_sha256": hashlib.sha256(args_text.encode()).hexdigest() if event["has_arguments"] else "",
                    "result_sha256": hashlib.sha256(result_text.encode()).hexdigest() if event["has_result"] else "",
                })
    return {
        "counts": dict(totals),
        "by_system": {key: dict(value) for key, value in sorted(by_system.items())},
        "redacted_event_examples": examples,
        "interpretation": (
            "Generic field-name extraction from tool_logs; not source retrieval counts. "
            "Exact-ID links require separate argument and result records under the same ID. "
            "No document identity, version, claim support or independence is inferred."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--annotation-output", type=Path)
    parser.add_argument("--review-packet-output", type=Path)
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
        input_present = output_present = tool_logs_present = 0
        labeled_agent = labeled_step = labeled_both = 0
        for case in cases:
            trace = case["trace"]
            gold = case["gold"]
            systems[str(gold.get("system_name") or trace.get("system_name") or "unknown")] += 1
            labeled_agent += gold.get("mistake_agent") is not None
            labeled_step += gold.get("mistake_step") is not None
            labeled_both += gold.get("mistake_agent") is not None and gold.get("mistake_step") is not None
            for step in trace["steps"]:
                raw = step["raw_record"]
                for path, key in walk_keys(raw):
                    key_paths[path] += 1
                input_present += step.get("input_context") not in (None, "", [], {})
                output_present += step.get("output_content") not in (None, "", [], {})
                tool_logs_present += step.get("tool_logs") not in (None, "", [], {})

        likely_lineage = {
            path: count for path, count in key_paths.items()
            if path.rsplit(".", 1)[-1].lower() in LINEAGE_KEYS
        }
        embedded = scan_embedded_references(cases)
        tool_log_audit = summarize_tool_log_events(cases)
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
                "metadata_records_loaded": len(cases),
                "step_records_loaded": sum(len(c["trace"]["steps"]) for c in cases),
                "traces_with_mistake_agent": labeled_agent,
                "traces_with_mistake_step": labeled_step,
                "traces_with_both_gold_labels": labeled_both,
                "steps_with_input_context": input_present,
                "steps_with_output_content": output_present,
                "steps_with_tool_logs": tool_logs_present,
            },
            "systems": dict(sorted(systems.items())),
            "lineage_key_inventory": dict(sorted(likely_lineage.items())),
            "embedded_reference_scan": embedded,
            "tool_log_event_audit": tool_log_audit,
            "provenance_conclusion": {
                "explicit_attested_source_root_dag_found": False,
                "tool_log_events_audited": True,
                "lineage_available_for_formal_independence_test": False,
                "reason": (
                    "The content scan identifies candidate URLs, DOIs, file paths "
                    "and citation markers only. It does not validate retrieval "
                    "events, document identity, derivation or source-root attestations."
                ),
            },
            "limitations": [
                "This is a dataset content/schema audit, not a DeFA reproduction.",
                "Gold annotations are counted offline and are not passed to diagnosis.",
                "Candidate references are not interpreted as provenance edges.",
                "No LLM calls, agent replays, or counterfactual interventions are performed.",
            ],
        }
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        if args.annotation_output:
            import csv
            rows = build_annotation_template_rows(cases)
            args.annotation_output.parent.mkdir(parents=True, exist_ok=True)
            with args.annotation_output.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0]) if rows else [])
                writer.writeheader()
                writer.writerows(rows)
            if args.review_packet_output:
                packet = build_annotation_review_packet(cases, rows)
                args.review_packet_output.parent.mkdir(parents=True, exist_ok=True)
                args.review_packet_output.write_text(
                    json.dumps(packet, indent=2, ensure_ascii=False) + "\\n",
                    encoding="utf-8",
                )
        print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
