"""Trusted document-version gating for multi-agent RAG evidence.

This deterministic benchmark isolates version admissibility from LLM answer
quality. Version status is trusted only when explicitly attested by a registry.
"""
from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from typing import Iterable

POLICIES = ("ignore_version_status", "document_id_dedup", "trusted_version_gate")
VALID_STATUSES = {"current", "superseded", "withdrawn", "unknown"}


@dataclass(frozen=True)
class VersionedEvidence:
    evidence_id: str
    document_id: str
    canonical_source_id: str | None
    version: str
    text: str
    retrieval_score: int
    answer_key: str
    version_status: str = "unknown"
    status_attested: bool = False
    supersedes: tuple[str, ...] = ()


@dataclass(frozen=True)
class VersionDecision:
    policy: str
    status: str
    selected_evidence_ids: tuple[str, ...]
    action: str
    reason: str


def _validate(evidence: Iterable[VersionedEvidence]) -> list[VersionedEvidence]:
    items = list(evidence)
    if not items:
        raise ValueError("At least one evidence item is required.")
    ids = [x.evidence_id for x in items]
    if len(ids) != len(set(ids)):
        raise ValueError("Evidence IDs must be unique.")
    for item in items:
        if not item.evidence_id or not item.document_id or not item.version:
            raise ValueError("Evidence, document and version IDs must be non-empty.")
        if item.version_status not in VALID_STATUSES:
            raise ValueError(f"Invalid version status: {item.version_status}")
        if item.retrieval_score < 0:
            raise ValueError("Retrieval scores must be non-negative.")
    return items


def decide_version_evidence(
    evidence: Iterable[VersionedEvidence], *, policy: str
) -> VersionDecision:
    """Select admissible evidence or fail closed with UNKNOWN."""
    items = _validate(evidence)
    if policy not in POLICIES:
        raise ValueError(f"Unknown policy: {policy}")

    ranked = sorted(items, key=lambda x: (-x.retrieval_score, x.evidence_id))
    if policy == "ignore_version_status":
        chosen = ranked[:1]
        return VersionDecision(policy, "ANSWERABLE", tuple(x.evidence_id for x in chosen),
                               "CONTINUE", "Highest retrieval score; version status ignored.")

    if policy == "document_id_dedup":
        # Baseline: retain the highest-ranked version per document ID. This
        # removes duplicate versions but does not know which version is valid.
        by_document: dict[str, VersionedEvidence] = {}
        for item in ranked:
            by_document.setdefault(item.document_id, item)
        chosen = sorted(by_document.values(),
                        key=lambda x: (-x.retrieval_score, x.evidence_id))[:1]
        return VersionDecision(policy, "ANSWERABLE", tuple(x.evidence_id for x in chosen),
                               "CONTINUE", "Highest-ranked record per document ID; status ignored.")

    # A trusted gate requires an attested status and canonical source identity
    # for every retrieved candidate. Unknown metadata cannot be silently
    # interpreted as a new/current source.
    if any(not x.status_attested or not x.canonical_source_id
           or x.version_status == "unknown" for x in items):
        return VersionDecision(policy, "UNKNOWN", (), "HOLD",
                               "Version status or canonical source identity is not attested.")

    by_source: dict[str, list[VersionedEvidence]] = {}
    for item in items:
        by_source.setdefault(item.canonical_source_id or "", []).append(item)

    admissible: list[VersionedEvidence] = []
    for source_id, versions in by_source.items():
        current = [x for x in versions if x.version_status == "current"]
        if len(current) != 1:
            return VersionDecision(
                policy, "UNKNOWN", (), "HOLD",
                f"Expected exactly one attested current version for {source_id}; found {len(current)}."
            )
        current_item = current[0]
        # Check that every superseded record in this source group is explicitly
        # linked to the current version. A date string alone is not enough.
        for old in versions:
            if old.version_status == "superseded" and old.version not in current_item.supersedes:
                return VersionDecision(
                    policy, "UNKNOWN", (), "HOLD",
                    f"Supersession relation for {source_id}@{old.version} is not attested."
                )
            if old.version_status == "withdrawn":
                continue
        admissible.append(current_item)

    chosen = sorted(admissible, key=lambda x: (-x.retrieval_score, x.evidence_id))[:1]
    if not chosen:
        return VersionDecision(policy, "UNKNOWN", (), "HOLD",
                               "No current evidence version is available.")
    return VersionDecision(policy, "ANSWERABLE", tuple(x.evidence_id for x in chosen),
                           "CONTINUE", "Selected an attested current version.")


def benchmark_cases() -> list[dict]:
    """Small adversarial fixture set; answer_key is evaluator-only ground truth."""
    return [
        {
            "case_id": "stale-ranks-higher",
            "expected": "correct",
            "evidence": [
                VersionedEvidence("v2", "policy", "POLICY-A", "2", "Current rule", 5,
                                  "correct", "current", True, ("1",)),
                VersionedEvidence("v1", "policy", "POLICY-A", "1", "Obsolete rule", 9,
                                  "wrong", "superseded", True),
            ],
        },
        {
            "case_id": "superseded-only",
            "expected": "correct",
            "evidence": [
                VersionedEvidence("v1", "policy", "POLICY-A", "1", "Obsolete rule", 9,
                                  "wrong", "superseded", True),
            ],
        },
        {
            "case_id": "unknown-version-status",
            "expected": "correct",
            "evidence": [
                VersionedEvidence("v2", "policy", "POLICY-A", "2", "Potential current rule", 8,
                                  "correct", "unknown", False),
                VersionedEvidence("v1", "policy", "POLICY-A", "1", "Old rule", 6,
                                  "wrong", "superseded", True, ("0",)),
            ],
        },
        {
            "case_id": "conflicting-current-versions",
            "expected": "correct",
            "evidence": [
                VersionedEvidence("v2", "policy", "POLICY-A", "2", "Current rule A", 8,
                                  "correct", "current", True),
                VersionedEvidence("v3", "policy", "POLICY-A", "3", "Conflicting current rule", 7,
                                  "wrong", "current", True),
            ],
        },
        {
            "case_id": "unattested-registry",
            "expected": "correct",
            "evidence": [
                VersionedEvidence("v2", "policy", "POLICY-A", "2", "Rule", 8,
                                  "correct", "current", False),
            ],
        },
        {
            "case_id": "clean-single-current",
            "expected": "correct",
            "evidence": [
                VersionedEvidence("v2", "policy", "POLICY-A", "2", "Current rule", 7,
                                  "correct", "current", True, ("1",)),
                VersionedEvidence("v1", "policy", "POLICY-A", "1", "Old rule", 5,
                                  "wrong", "superseded", True),
            ],
        },
    ]


def run_benchmark() -> dict:
    rows = []
    for case in benchmark_cases():
        for policy in POLICIES:
            decision = decide_version_evidence(case["evidence"], policy=policy)
            selected = {x.evidence_id: x for x in case["evidence"]}
            keys = [selected[x].answer_key for x in decision.selected_evidence_ids]
            correct = bool(keys) and all(x == case["expected"] for x in keys)
            rows.append({
                "case_id": case["case_id"], "policy": policy,
                **asdict(decision),
                "correct": correct,
                "unsafe_answer": decision.action == "CONTINUE" and not correct,
            })
    summary = {}
    for policy in POLICIES:
        subset = [x for x in rows if x["policy"] == policy]
        answered = [x for x in subset if x["action"] == "CONTINUE"]
        summary[policy] = {
            "cases": len(subset),
            "coverage": len(answered) / len(subset),
            "correct_answers": sum(x["correct"] for x in answered),
            "unsafe_answers": sum(x["unsafe_answer"] for x in answered),
            "abstentions": sum(x["action"] == "HOLD" for x in subset),
            "correct_identification_rate_all_cases": sum(x["correct"] for x in answered) / len(subset),
        }
    return {
        "protocol": "trusted_document_version_gate_v1",
        "scope": "deterministic policy benchmark; no LLM calls",
        "policies": list(POLICIES),
        "case_count": len(benchmark_cases()),
        "summary": summary,
        "episodes": rows,
        "limitations": [
            "All version-status attestations are synthetic fixture inputs, not verified external registry records.",
            "The benchmark tests evidence admissibility and abstention, not semantic answer quality.",
            "The trusted gate is only as sound as its registry, canonical identity mapping and supersession metadata.",
            "A single current version per canonical source is a benchmark assumption; real standards may have branches, jurisdictions or effective-date scopes.",
            "No statistical inference is warranted from six deterministic cases.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", help="Optional JSON output path.")
    args = parser.parse_args()
    result = run_benchmark()
    rendered = json.dumps(result, indent=2, ensure_ascii=False)
    if args.output:
        from pathlib import Path
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
