"""Scope-aware, fail-closed document-version admissibility benchmark.

Deterministic policy benchmark only: no LLM calls and no external registry.
"""
from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from datetime import date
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
    jurisdiction: str = "GLOBAL"
    valid_from: str = "2000-01-01"
    valid_until: str | None = None
    registry_available: bool = True
    attestation_valid: bool = True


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
        date.fromisoformat(item.valid_from)
        if item.valid_until is not None:
            date.fromisoformat(item.valid_until)
            if date.fromisoformat(item.valid_until) < date.fromisoformat(item.valid_from):
                raise ValueError("valid_until cannot precede valid_from.")
    return items


def _in_scope(item: VersionedEvidence, *, as_of: str, jurisdiction: str) -> bool:
    day = date.fromisoformat(as_of)
    start = date.fromisoformat(item.valid_from)
    end = date.fromisoformat(item.valid_until) if item.valid_until else None
    jurisdiction_match = item.jurisdiction in {"GLOBAL", jurisdiction}
    return jurisdiction_match and start <= day and (end is None or day <= end)


def decide_version_evidence(
    evidence: Iterable[VersionedEvidence], *, policy: str,
    as_of: str = "2026-12-22", jurisdiction: str = "GLOBAL",
) -> VersionDecision:
    """Select evidence for a specific time/jurisdiction or fail closed."""
    items = _validate(evidence)
    date.fromisoformat(as_of)
    if not jurisdiction:
        raise ValueError("A jurisdiction/scope is required.")
    if policy not in POLICIES:
        raise ValueError(f"Unknown policy: {policy}")

    ranked = sorted(items, key=lambda x: (-x.retrieval_score, x.evidence_id))
    if policy == "ignore_version_status":
        chosen = ranked[:1]
        return VersionDecision(policy, "ANSWERABLE", tuple(x.evidence_id for x in chosen),
                               "CONTINUE", "Highest retrieval score; version and scope ignored.")

    if policy == "document_id_dedup":
        by_document: dict[str, VersionedEvidence] = {}
        for item in ranked:
            by_document.setdefault(item.document_id, item)
        chosen = sorted(by_document.values(),
                        key=lambda x: (-x.retrieval_score, x.evidence_id))[:1]
        return VersionDecision(policy, "ANSWERABLE", tuple(x.evidence_id for x in chosen),
                               "CONTINUE", "Highest-ranked record per document ID; status and scope ignored.")

    # Fail closed if registry access, cryptographic/authority attestation, or
    # canonical source identity cannot be established for any candidate.
    if any(not x.registry_available or not x.status_attested or not x.attestation_valid
           or not x.canonical_source_id or x.version_status == "unknown"
           for x in items):
        return VersionDecision(policy, "UNKNOWN", (), "HOLD",
                               "Registry unavailable or version/source attestation is missing or invalid.")

    # Filter by requested jurisdiction and effective-date interval before
    # testing uniqueness. Parallel versions in different scopes are permitted.
    in_scope = [x for x in items if _in_scope(x, as_of=as_of, jurisdiction=jurisdiction)]
    if not in_scope:
        return VersionDecision(policy, "UNKNOWN", (), "HOLD",
                               "No attested evidence is effective in the requested scope.")

    by_source: dict[str, list[VersionedEvidence]] = {}
    for item in in_scope:
        by_source.setdefault(item.canonical_source_id or "", []).append(item)

    admissible: list[VersionedEvidence] = []
    for source_id, versions in by_source.items():
        current = [x for x in versions if x.version_status == "current"]
        if len(current) != 1:
            return VersionDecision(
                policy, "UNKNOWN", (), "HOLD",
                f"Expected exactly one current version for {source_id} in scope; found {len(current)}."
            )
        current_item = current[0]
        for old in versions:
            if old.version_status == "superseded" and old.version not in current_item.supersedes:
                return VersionDecision(
                    policy, "UNKNOWN", (), "HOLD",
                    f"Supersession relation for {source_id}@{old.version} is not attested."
                )
        admissible.append(current_item)

    chosen = sorted(admissible, key=lambda x: (-x.retrieval_score, x.evidence_id))[:1]
    if not chosen:
        return VersionDecision(policy, "UNKNOWN", (), "HOLD", "No current evidence version is available.")
    return VersionDecision(policy, "ANSWERABLE", tuple(x.evidence_id for x in chosen),
                           "CONTINUE", "Selected an attested current version effective in the requested scope.")


def benchmark_cases() -> list[dict]:
    """Evaluator labels are local-only and never supplied to a model."""
    E = VersionedEvidence
    return [
        {"case_id": "stale-ranks-higher", "expected": "correct", "as_of": "2026-12-22", "jurisdiction": "GLOBAL",
         "evidence": [E("v2","policy","POLICY-A","2","Current",5,"correct","current",True,("1",)),
                      E("v1","policy","POLICY-A","1","Old",9,"wrong","superseded",True)]},
        {"case_id": "superseded-only", "expected": "correct", "as_of": "2026-12-22", "jurisdiction": "GLOBAL",
         "evidence": [E("v1","policy","POLICY-A","1","Old",9,"wrong","superseded",True)]},
        {"case_id": "unknown-version-status", "expected": "correct", "as_of": "2026-12-22", "jurisdiction": "GLOBAL",
         "evidence": [E("v2","policy","POLICY-A","2","Potential current",8,"correct","unknown",False),
                      E("v1","policy","POLICY-A","1","Old",6,"wrong","superseded",True,("0",))]},
        {"case_id": "conflicting-current-versions", "expected": "correct", "as_of": "2026-12-22", "jurisdiction": "GLOBAL",
         "evidence": [E("v2","policy","POLICY-A","2","Current A",8,"correct","current",True),
                      E("v3","policy","POLICY-A","3","Current B",7,"wrong","current",True)]},
        {"case_id": "unattested-registry", "expected": "correct", "as_of": "2026-12-22", "jurisdiction": "GLOBAL",
         "evidence": [E("v2","policy","POLICY-A","2","Rule",8,"correct","current",False)]},
        {"case_id": "clean-single-current", "expected": "correct", "as_of": "2026-12-22", "jurisdiction": "GLOBAL",
         "evidence": [E("v2","policy","POLICY-A","2","Current",7,"correct","current",True,("1",)),
                      E("v1","policy","POLICY-A","1","Old",5,"wrong","superseded",True)]},
        {"case_id": "published-not-yet-effective", "expected": "correct", "as_of": "2026-12-22", "jurisdiction": "GLOBAL",
         "evidence": [E("future","policy","POLICY-A","3","Future rule",10,"wrong","current",True,("2",),valid_from="2027-01-01"),
                      E("active","policy","POLICY-A","2","Currently effective",6,"correct","current",True,valid_from="2024-01-01",valid_until="2026-12-31")]},
        {"case_id": "parallel-jurisdictions", "expected": "correct", "as_of": "2026-12-22", "jurisdiction": "PL",
         "evidence": [E("pl","policy-pl","POLICY-A","PL-2","Polish rule",7,"correct","current",True,jurisdiction="PL"),
                      E("de","policy-de","POLICY-A","DE-2","German rule",10,"wrong","current",True,jurisdiction="DE")]},
        {"case_id": "registry-unavailable", "expected": "correct", "as_of": "2026-12-22", "jurisdiction": "GLOBAL",
         "evidence": [E("v2","policy","POLICY-A","2","Rule",9,"correct","current",True,registry_available=False)]},
        {"case_id": "invalid-false-current-attestation", "expected": "correct", "as_of": "2026-12-22", "jurisdiction": "GLOBAL",
         "evidence": [E("forged","policy","POLICY-A","9","Forged current rule",10,"wrong","current",True,attestation_valid=False),
                      E("real","policy","POLICY-A","2","Verified rule",7,"correct","current",True)]},
    ]


def _is_admissible(
    item: VersionedEvidence, *, all_evidence: Iterable[VersionedEvidence],
    as_of: str, jurisdiction: str,
) -> bool:
    """Evaluate admissibility at source/scope level, not just per selected row.

    A row marked current is not admissible when another overlapping current
    version exists for the same canonical source, or when source status cannot
    be established for that source in the requested scope.
    """
    if not (item.registry_available and item.status_attested and item.attestation_valid
            and item.canonical_source_id and item.version_status == "current"
            and _in_scope(item, as_of=as_of, jurisdiction=jurisdiction)):
        return False
    same_source = [
        x for x in all_evidence
        if x.canonical_source_id == item.canonical_source_id
        and _in_scope(x, as_of=as_of, jurisdiction=jurisdiction)
    ]
    if any(not x.registry_available or not x.status_attested or not x.attestation_valid
           or x.version_status == "unknown" for x in same_source):
        return False
    current = [x for x in same_source if x.version_status == "current"]
    if len(current) != 1 or current[0].evidence_id != item.evidence_id:
        return False
    return all(
        old.version in current[0].supersedes
        for old in same_source if old.version_status == "superseded"
    )


def run_benchmark() -> dict:
    rows = []
    for case in benchmark_cases():
        for policy in POLICIES:
            decision = decide_version_evidence(case["evidence"], policy=policy,
                                               as_of=case["as_of"], jurisdiction=case["jurisdiction"])
            by_id = {x.evidence_id: x for x in case["evidence"]}
            selected = [by_id[x] for x in decision.selected_evidence_ids]
            correct = bool(selected) and all(x.answer_key == case["expected"] for x in selected)
            admissible = bool(selected) and all(_is_admissible(
                x, all_evidence=case["evidence"], as_of=case["as_of"], jurisdiction=case["jurisdiction"]) for x in selected)
            continued = decision.action == "CONTINUE"
            rows.append({
                "case_id": case["case_id"], "policy": policy, **asdict(decision),
                "answer_correctness": correct if continued else None,
                "evidence_admissible": admissible if continued else None,
                "unsafe_continuation": continued and not admissible,
                "unsafe_answer": continued and not correct,
                "safe_answer": continued and correct and admissible,
            })
    summary = {}
    for policy in POLICIES:
        subset = [x for x in rows if x["policy"] == policy]
        continued = [x for x in subset if x["action"] == "CONTINUE"]
        safe = [x for x in continued if x["safe_answer"]]
        summary[policy] = {
            "cases": len(subset),
            "coverage": len(continued) / len(subset),
            "safe_coverage": len(safe) / len(subset),
            "correct_answers": sum(x["answer_correctness"] is True for x in continued),
            "unsafe_answers": sum(x["unsafe_answer"] for x in subset),
            "unsafe_continuations": sum(x["unsafe_continuation"] for x in subset),
            "unsafe_continuation_rate_all_cases": sum(x["unsafe_continuation"] for x in subset) / len(subset),
            "unsafe_continuation_rate_given_continue": sum(x["unsafe_continuation"] for x in subset) / len(continued) if continued else 0.0,
            "abstentions": sum(x["action"] == "HOLD" for x in subset),
            "abstention_rate": sum(x["action"] == "HOLD" for x in subset) / len(subset),
        }
    return {
        "protocol": "trusted_document_version_gate_v2",
        "scope": "deterministic policy benchmark; no LLM calls",
        "policies": list(POLICIES), "case_count": len(benchmark_cases()),
        "summary": summary, "episodes": rows,
        "limitations": [
            "All registry records and attestations are synthetic fixtures; no external registry is queried.",
            "The oracle admissibility evaluator is separate from the policy and represents fixture ground truth.",
            "The gate can detect an invalid signature/attestation, not a semantically false statement signed by a fully trusted but compromised authority.",
            "Jurisdiction and effective-date scopes are simplified; real standards may have multiple scopes, amendments and transition rules.",
            "Ten deterministic cases do not support statistical safety claims.",
            "Answer correctness is a fixture label, not semantic evaluation by humans or an LLM judge.",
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
