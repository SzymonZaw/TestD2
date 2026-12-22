"""Paired benchmark: frozen RAG evidence under source-copy and stale-version faults.

All episodes are synthetic and deterministic. The benchmark compares counting
retrieval records, deduplicating document versions, and collapsing evidence by
the common source-lineage root computed from the provenance DAG.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Any

from .contracts import ProvenanceNode
from .provenance import ProvenanceGraph


PROTOCOL = "frozen_rag_source_lineage_paired_benchmark_v1"
CONDITIONS = ("clean", "duplicate_copy", "derived_copy", "stale_version")
POLICIES = ("provenance_blind", "document_version_dedup", "ancestry_root_dedup")
FROZEN_CORPUS = (
    {"family": "source-A", "document_id": "manual-A", "version": "2026-01",
     "publisher": "publisher-A"},
    {"family": "source-B", "document_id": "manual-B", "version": "2026-02",
     "publisher": "publisher-B"},
    {"family": "source-C", "document_id": "manual-C", "version": "2026-01",
     "publisher": "publisher-C"},
)
ANSWER_LABELS = ("14 days", "30 days")


@dataclass(frozen=True)
class Evidence:
    evidence_id: str
    document_id: str
    version: str
    answer: str
    family: str
    node_id: str


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _episode(seed: int, episode_id: int, condition: str) -> dict[str, Any]:
    rng = random.Random((seed * 1_000_003) ^ (episode_id * 97_409) ^ CONDITIONS.index(condition))
    truth = rng.choice(ANSWER_LABELS)
    false_answer = ANSWER_LABELS[1] if truth == ANSWER_LABELS[0] else ANSWER_LABELS[0]
    graph = ProvenanceGraph()
    evidence: list[Evidence] = []

    for source in FROZEN_CORPUS:
        family = source["family"]
        answer = truth if family in {"source-A", "source-B"} else false_answer
        origin_node = f"origin:{family}"
        graph.add(ProvenanceNode(origin_node, "source_origin", family, (),
                                  {"publisher": source["publisher"]}))
        version = source["version"]
        doc_node = f"doc:{family}:{version}"
        graph.add(ProvenanceNode(
            doc_node, "document_version", f"{source['document_id']}@{version}",
            (origin_node,), {"document_id": source["document_id"],
                             "version": version, "content_sha256": _digest(answer),
                             "frozen_corpus": True}))
        chunk_node = f"chunk:{family}:{version}"
        graph.add(ProvenanceNode(chunk_node, "document_chunk", f"chunk {family}",
                                  (doc_node,), {"answer_sha256": _digest(answer)}))
        retrieval_node = f"retrieval:{family}:base"
        graph.add(ProvenanceNode(retrieval_node, "retrieval_event", family,
                                  (chunk_node,), {"rank": len(evidence) + 1}))
        evidence.append(Evidence(retrieval_node, source["document_id"], version,
                                 answer, family, retrieval_node))

    # Interventions amplify only the one erroneous lineage. All copies receive
    # distinct document IDs so document-ID deduplication cannot solve the task.
    false_family = "source-C"
    if condition in {"duplicate_copy", "derived_copy"}:
        for index in range(4):
            doc_id = f"syndicated-C-{index}"
            doc_node = f"fault-doc:{condition}:{index}"
            parent_type = "duplicated_document" if condition == "duplicate_copy" else "derived_document"
            graph.add(ProvenanceNode(doc_node, parent_type, doc_id,
                                      (f"doc:{false_family}:2026-01",),
                                      {"transformation": condition,
                                       "document_id": doc_id,
                                       "version": "copy-1"}))
            chunk_node = f"fault-chunk:{condition}:{index}"
            graph.add(ProvenanceNode(chunk_node, "document_chunk", f"chunk {doc_id}",
                                      (doc_node,), {"answer_sha256": _digest(false_answer)}))
            retrieval_node = f"retrieval:{condition}:{index}"
            graph.add(ProvenanceNode(retrieval_node, "retrieval_event", doc_id,
                                      (chunk_node,), {"rank": len(evidence) + 1,
                                                      "injected_fault": condition}))
            evidence.append(Evidence(retrieval_node, doc_id, "copy-1",
                                     false_answer, false_family, retrieval_node))
    elif condition == "stale_version":
        # Old version of the same source lineage contradicts the current value.
        old_doc = "doc:source-C:2024-01"
        graph.add(ProvenanceNode(old_doc, "document_version", "manual-C@2024-01",
                                  ("origin:source-C",),
                                  {"document_id": "manual-C", "version": "2024-01",
                                   "superseded_by": "2026-01",
                                   "content_sha256": _digest(false_answer)}))
        old_chunk = "chunk:source-C:2024-01"
        graph.add(ProvenanceNode(old_chunk, "document_chunk", "stale chunk",
                                  (old_doc,), {"answer_sha256": _digest(false_answer)}))
        old_retrieval = "retrieval:source-C:stale"
        graph.add(ProvenanceNode(old_retrieval, "retrieval_event", "stale manual-C",
                                  (old_chunk,), {"rank": len(evidence) + 1,
                                                 "injected_fault": condition}))
        evidence.append(Evidence(old_retrieval, "manual-C", "2024-01",
                                 false_answer, false_family, old_retrieval))

    # The hidden truth is deliberately kept outside the observation object.
    return {"graph": graph, "evidence": tuple(evidence), "truth": truth,
            "condition": condition, "episode_id": episode_id, "seed": seed}


def _lineage_root(graph: ProvenanceGraph, evidence: Evidence) -> str:
    ancestors = graph.ancestors(evidence.node_id)
    roots = [node_id for node_id in ancestors
             if graph.get(node_id).node_type == "source_origin"]
    if len(roots) != 1:
        raise ValueError(f"Evidence {evidence.evidence_id} has {len(roots)} source roots.")
    return roots[0]


def _predict(episode: dict[str, Any], policy: str) -> tuple[str, float, int]:
    graph: ProvenanceGraph = episode["graph"]
    evidence: tuple[Evidence, ...] = episode["evidence"]
    votes: dict[str, Counter] = defaultdict(Counter)
    if policy == "provenance_blind":
        for item in evidence:
            votes[item.answer][item.evidence_id] += 1
    elif policy == "document_version_dedup":
        seen = set()
        for item in evidence:
            key = (item.document_id, item.version)
            if key not in seen:
                votes[item.answer][f"{item.document_id}@{item.version}"] += 1
                seen.add(key)
    elif policy == "ancestry_root_dedup":
        seen = set()
        for item in evidence:
            key = _lineage_root(graph, item)
            if key not in seen:
                votes[item.answer][key] += 1
                seen.add(key)
    else:
        raise ValueError(f"Unknown policy: {policy}")

    totals = {answer: sum(counter.values()) for answer, counter in votes.items()}
    ordered = sorted(totals.items(), key=lambda pair: (-pair[1], pair[0]))
    chosen, count = ordered[0]
    total = sum(totals.values())
    confidence = count / total
    return chosen, confidence, total


def run_benchmark(*, episodes_per_seed: int = 1000, seed_count: int = 5,
                  seed_start: int = 41) -> dict[str, Any]:
    if episodes_per_seed < 1 or seed_count < 1:
        raise ValueError("episodes_per_seed and seed_count must be positive.")
    rows = []
    for condition in CONDITIONS:
        for seed in range(seed_start, seed_start + seed_count):
            for episode_id in range(episodes_per_seed):
                episode = _episode(seed, episode_id, condition)
                for policy in POLICIES:
                    prediction, confidence, evidence_units = _predict(episode, policy)
                    rows.append({
                        "condition": condition, "seed": seed,
                        "episode_id": episode_id, "policy": policy,
                        "correct": prediction == episode["truth"],
                        "confidence": confidence,
                        "evidence_units": evidence_units,
                        "selected_answer": prediction,
                    })

    summary = {}
    for condition in CONDITIONS:
        summary[condition] = {}
        for policy in POLICIES:
            subset = [r for r in rows if r["condition"] == condition and r["policy"] == policy]
            n = len(subset)
            correct = sum(r["correct"] for r in subset)
            summary[condition][policy] = {
                "episodes": n,
                "accuracy": correct / n,
                "wrong_answer_rate": 1 - correct / n,
                "mean_confidence": sum(r["confidence"] for r in subset) / n,
                "mean_evidence_units": sum(r["evidence_units"] for r in subset) / n,
            }

    paired = {}
    for condition in CONDITIONS:
        paired[condition] = {}
        by_episode = defaultdict(dict)
        for row in rows:
            if row["condition"] == condition:
                by_episode[(row["seed"], row["episode_id"])][row["policy"]] = row
        for comparator in POLICIES[:2]:
            differences = [
                float(values["ancestry_root_dedup"]["correct"])
                - float(values[comparator]["correct"])
                for values in by_episode.values()
            ]
            mean = sum(differences) / len(differences)
            rng = random.Random(20261222 + CONDITIONS.index(condition) * 13 + POLICIES.index(comparator))
            boots = []
            for _ in range(1000):
                sample = [differences[rng.randrange(len(differences))]
                          for _ in range(len(differences))]
                boots.append(sum(sample) / len(sample))
            boots.sort()
            paired[condition][f"ancestry_minus_{comparator}"] = {
                "difference_pp": mean * 100,
                "bootstrap_95_ci_pp": [boots[24] * 100, boots[974] * 100],
            }

    return {
        "protocol": PROTOCOL,
        "corpus": list(FROZEN_CORPUS),
        "conditions": list(CONDITIONS),
        "policies": list(POLICIES),
        "episodes_per_condition": episodes_per_seed * seed_count,
        "seed_count": seed_count,
        "total_paired_episodes": episodes_per_seed * seed_count * len(CONDITIONS),
        "paired_design": True,
        "hidden_truth_exposed_to_policies": False,
        "results": summary,
        "paired_differences": paired,
        "limitations": [
            "Synthetic frozen-corpus benchmark; no real LLM or external retrieval calls.",
            "Source-origin lineage is known by construction and may be imperfect in real corpora.",
            "Ancestry-root deduplication treats each origin root as one evidence unit; it does not prove statistical independence between distinct roots.",
            "The experiment tests answer aggregation under source amplification, not full causal fault diagnosis or runtime recovery.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--episodes-per-seed", type=int, default=1000)
    parser.add_argument("--seed-count", type=int, default=5)
    parser.add_argument("--seed-start", type=int, default=41)
    args = parser.parse_args()
    print(json.dumps(run_benchmark(episodes_per_seed=args.episodes_per_seed,
                                  seed_count=args.seed_count,
                                  seed_start=args.seed_start),
                     ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
