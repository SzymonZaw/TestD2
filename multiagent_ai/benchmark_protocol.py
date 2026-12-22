"""Structural validation for the frozen HTTP RAG benchmark."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

ALLOWED_CONDITIONS = {
    "clean", "duplicate_copy_amplification", "derived_copy_amplification",
    "missing_lineage", "unattested_false_roots", "hidden_shared_ancestor", "stale_version",
}


def load_cases(path: str | Path) -> tuple[list[dict[str, Any]], str]:
    raw = Path(path).read_bytes()
    cases = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
    return cases, hashlib.sha256(raw).hexdigest()


def validate_cases(cases: list[dict[str, Any]]) -> dict[str, Any]:
    if not cases:
        raise ValueError("Benchmark must contain at least one case.")
    seen_cases: set[str] = set()
    document_count = 0
    conditions: dict[str, int] = {}
    for case in cases:
        required = {"case_id", "question", "gold_answer", "gold_keywords", "gold_claims",
                    "expected_evidence", "condition", "documents"}
        missing = required - set(case)
        if missing:
            raise ValueError(f"Case is missing required fields: {sorted(missing)}")
        case_id = str(case["case_id"])
        if not case_id or case_id in seen_cases:
            raise ValueError(f"Case IDs must be non-empty and unique: {case_id!r}")
        seen_cases.add(case_id)
        if case["condition"] not in ALLOWED_CONDITIONS:
            raise ValueError(f"Unknown condition in {case_id}: {case['condition']}")
        conditions[case["condition"]] = conditions.get(case["condition"], 0) + 1
        if not isinstance(case["documents"], list) or not case["documents"]:
            raise ValueError(f"Case {case_id} needs at least one document.")
        seen_versions: set[tuple[str, str]] = set()
        for doc in case["documents"]:
            for key in ("document_id", "version", "text"):
                if not isinstance(doc.get(key), str) or not doc[key].strip():
                    raise ValueError(f"Case {case_id} has a document without valid {key}.")
            identity = (doc["document_id"], doc["version"])
            if identity in seen_versions:
                raise ValueError(f"Duplicate document/version in case {case_id}: {identity}")
            seen_versions.add(identity)
            if doc.get("origin_id") is not None and not str(doc["origin_id"]).strip():
                raise ValueError(f"Empty origin label in case {case_id}.")
            if not isinstance(doc.get("lineage_complete", True), bool):
                raise ValueError(f"lineage_complete must be boolean in {case_id}.")
            if not isinstance(doc.get("root_attested", True), bool):
                raise ValueError(f"root_attested must be boolean in {case_id}.")
            document_count += 1
        if not isinstance(case["gold_keywords"], list) or not case["gold_keywords"]:
            raise ValueError(f"Case {case_id} needs gold keywords.")
        if not isinstance(case["expected_evidence"], list) or not case["expected_evidence"]:
            raise ValueError(f"Case {case_id} needs expected evidence IDs.")
    return {
        "protocol": "http_rag_benchmark_structural_validation_v1",
        "cases": len(cases),
        "documents": document_count,
        "conditions": conditions,
        "case_ids": sorted(seen_cases),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate frozen HTTP RAG benchmark JSONL.")
    parser.add_argument("--cases", default="data/http_rag_benchmark_v1/cases.jsonl")
    args = parser.parse_args()
    cases, digest = load_cases(args.cases)
    report = validate_cases(cases)
    report["sha256"] = digest
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
