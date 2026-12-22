"""Deterministic local RAG workflow with explicit, auditable provenance.

No network calls or LLM provider calls are made. The adapter is a controlled
instrumentation harness: canonical document/version identity, exact chunk
spans, retrieval events, claim derivations, agent messages and source ancestry
are recorded in a typed DAG. It deliberately does not infer independence from
different document IDs.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from typing import Any, Iterable

from .contracts import Diagnosis, ProvenanceNode
from .provenance import ProvenanceGraph
from .safety import SafetySupervisor


_TOKEN = re.compile(r"[a-z0-9]+", re.IGNORECASE)


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _tokens(text: str) -> set[str]:
    return {item.lower() for item in _TOKEN.findall(text)}


@dataclass(frozen=True)
class SourceDocument:
    document_id: str
    version: str
    text: str
    origin_id: str

    def __post_init__(self) -> None:
        if not all((self.document_id.strip(), self.version.strip(),
                    self.text.strip(), self.origin_id.strip())):
            raise ValueError("Document ID, version, text and origin ID must be non-empty.")


@dataclass(frozen=True)
class RetrievedChunk:
    chunk_id: str
    document_id: str
    version: str
    origin_id: str
    text: str
    start_char: int
    end_char: int
    score: int
    content_sha256: str
    node_id: str


class InstrumentedRAGWorkflow:
    """Small deterministic RAG pipeline intended for provenance experiments."""

    FAULTS = {None, "duplicate_evidence", "derived_copy", "stale_version"}

    def __init__(self, *, chunk_size: int = 480, overlap: int = 60,
                 top_k: int = 4) -> None:
        if chunk_size < 1 or overlap < 0 or overlap >= chunk_size or top_k < 1:
            raise ValueError("Require chunk_size > overlap >= 0 and top_k >= 1.")
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.top_k = top_k
        self.safety = SafetySupervisor()

    def _add(self, graph: ProvenanceGraph, node_id: str, node_type: str,
             label: str, parents: Iterable[str] = (), **attributes: Any) -> None:
        graph.add(ProvenanceNode(node_id, node_type, label, tuple(parents), attributes))

    def _chunk_document(self, document: SourceDocument) -> list[tuple[int, int, str]]:
        text = document.text
        chunks = []
        start = 0
        while start < len(text):
            end = min(len(text), start + self.chunk_size)
            chunks.append((start, end, text[start:end]))
            if end == len(text):
                break
            start = end - self.overlap
        return chunks

    def run(self, query: str, documents: Iterable[SourceDocument], *,
            fault: str | None = None) -> dict[str, Any]:
        if not query.strip():
            raise ValueError("Query must be non-empty.")
        docs = tuple(documents)
        if not docs:
            raise ValueError("At least one source document is required.")
        if fault not in self.FAULTS:
            raise ValueError(f"Unsupported fault injection: {fault}")
        identities = [(d.document_id, d.version) for d in docs]
        if len(set(identities)) != len(identities):
            raise ValueError("Document/version pairs must be unique in one run.")

        graph = ProvenanceGraph()
        doc_nodes: dict[tuple[str, str], str] = {}
        all_chunks: list[RetrievedChunk] = []
        for doc_index, doc in enumerate(docs):
            digest = _sha256(doc.text)
            source_id = f"source:{doc_index}:{doc.document_id}:{doc.version}"
            self._add(graph, source_id, "document_version",
                      f"{doc.document_id}@{doc.version}",
                      document_id=doc.document_id, version=doc.version,
                      origin_id=doc.origin_id, content_sha256=digest,
                      character_count=len(doc.text))
            doc_nodes[(doc.document_id, doc.version)] = source_id
            for chunk_index, (start, end, text) in enumerate(self._chunk_document(doc)):
                chunk_id = f"chunk:{doc_index}:{chunk_index}"
                chunk_digest = _sha256(text)
                self._add(graph, chunk_id, "document_chunk",
                          f"{doc.document_id}@{doc.version}#{chunk_index}",
                          (source_id,), start_char=start, end_char=end,
                          content_sha256=chunk_digest, origin_id=doc.origin_id)
                all_chunks.append(RetrievedChunk(
                    chunk_id, doc.document_id, doc.version, doc.origin_id,
                    text, start, end, 0, chunk_digest, chunk_id))

        query_terms = _tokens(query)
        ranked = []
        for chunk in all_chunks:
            score = len(query_terms.intersection(_tokens(chunk.text)))
            if score:
                ranked.append(RetrievedChunk(
                    chunk.chunk_id, chunk.document_id, chunk.version,
                    chunk.origin_id, chunk.text, chunk.start_char, chunk.end_char,
                    score, chunk.content_sha256, chunk.node_id))
        ranked.sort(key=lambda c: (-c.score, c.document_id, c.version, c.start_char))
        selected = ranked[:self.top_k]

        # Faults are explicit interventions; the untouched canonical corpus
        # and injected retrieval events remain distinguishable in the trace.
        if fault == "stale_version":
            stale = [c for c in ranked if c.version.lower() not in {"latest", "current"}]
            if stale:
                selected = (stale[:1] + [c for c in selected
                                         if (c.document_id, c.version, c.start_char)
                                         != (stale[0].document_id, stale[0].version, stale[0].start_char)])
        retrieval_nodes = []
        retrieved: list[RetrievedChunk] = []
        for index, chunk in enumerate(selected):
            retrieval_id = f"retrieval:{index}"
            self._add(graph, retrieval_id, "retrieval_event",
                      f"Retrieved {chunk.document_id}@{chunk.version}",
                      (chunk.node_id,), query_sha256=_sha256(query),
                      rank=index + 1, lexical_score=chunk.score,
                      start_char=chunk.start_char, end_char=chunk.end_char)
            retrieval_nodes.append(retrieval_id)
            retrieved.append(chunk)

        if fault == "duplicate_evidence" and retrieved:
            original = retrieved[0]
            duplicate_id = "fault:duplicate:0"
            self._add(graph, duplicate_id, "duplicated_evidence",
                      "Injected duplicate of retrieved evidence",
                      (original.node_id,), copied_from=original.node_id,
                      origin_id=original.origin_id)
            retrieval_id = "retrieval:injected-duplicate"
            self._add(graph, retrieval_id, "retrieval_event",
                      "Injected duplicate retrieval",
                      (duplicate_id,), query_sha256=_sha256(query),
                      rank=len(retrieved) + 1, lexical_score=original.score,
                      start_char=original.start_char, end_char=original.end_char,
                      injected_fault=fault)
            retrieval_nodes.append(retrieval_id)
            retrieved.append(RetrievedChunk(
                duplicate_id, original.document_id, original.version,
                original.origin_id, original.text, original.start_char,
                original.end_char, original.score, original.content_sha256,
                duplicate_id))

        if fault == "derived_copy" and retrieved:
            original = retrieved[0]
            derived_id = "fault:derived-copy:0"
            self._add(graph, derived_id, "derived_evidence",
                      "Injected paraphrase/copy with explicit ancestry",
                      (original.node_id,), transformation="deterministic_copy",
                      origin_id=original.origin_id)
            retrieval_id = "retrieval:derived-copy"
            self._add(graph, retrieval_id, "retrieval_event",
                      "Retrieved derived copy", (derived_id,),
                      query_sha256=_sha256(query), rank=len(retrieved) + 1,
                      lexical_score=original.score,
                      start_char=original.start_char, end_char=original.end_char,
                      injected_fault=fault)
            retrieval_nodes.append(retrieval_id)
            retrieved.append(RetrievedChunk(
                derived_id, original.document_id, original.version,
                original.origin_id, original.text, original.start_char,
                original.end_char, original.score, original.content_sha256,
                derived_id))

        claim_text = " ".join(dict.fromkeys(
            sentence.strip() for chunk in retrieved
            for sentence in re.split(r"(?<=[.!?])\s+", chunk.text)
            if sentence.strip()
        ))
        claim_id = "claim:0"
        claim_parents = tuple(retrieval_nodes)
        self._add(graph, claim_id, "claim", "Extracted answer claim",
                  claim_parents, text_sha256=_sha256(claim_text),
                  extraction="deterministic_sentence_union",
                  supporting_retrieval_ids=list(retrieval_nodes))

        # Agent stages are deterministic transforms, not calls to an LLM.
        researcher_id = "agent:researcher"
        self._add(graph, researcher_id, "agent_message", "researcher",
                  (claim_id,), role="researcher", implementation="deterministic_stub")
        verifier_id = "agent:verifier"
        self._add(graph, verifier_id, "agent_message", "verifier",
                  (researcher_id, *retrieval_nodes), role="verifier",
                  implementation="deterministic_exact-span-check")
        coordinator_id = "agent:coordinator"
        self._add(graph, coordinator_id, "agent_message", "coordinator",
                  (verifier_id,), role="coordinator",
                  implementation="deterministic_stub")

        # Root ancestry is computed from graph edges, never inferred from IDs.
        evidence_roots = set()
        for retrieval_id in retrieval_nodes:
            ancestors = graph.ancestors(retrieval_id)
            evidence_roots.update(
                node_id for node_id in ancestors
                if graph.get(node_id).node_type == "document_version"
            )
        origin_groups = sorted({
            str(graph.get(root).attributes["origin_id"])
            for root in evidence_roots
        })
        diagnosis = Diagnosis(
            status="UNKNOWN",
            candidate_causes=(),
            evidence_ids=tuple(retrieval_nodes),
            rationale=("Instrumentation trace only; no validated fault diagnosis "
                       "or statistical independence claim is made."),
        )
        policy = self.safety.decide(diagnosis, "continue")
        return {
            "protocol": "instrumented_local_rag_provenance_v1",
            "query": query,
            "fault_injection": fault,
            "claim": claim_text,
            "retrieved_chunks": [
                {"chunk_id": c.chunk_id, "document_id": c.document_id,
                 "version": c.version, "origin_id": c.origin_id,
                 "start_char": c.start_char, "end_char": c.end_char,
                 "score": c.score, "content_sha256": c.content_sha256,
                 "provenance_node_id": c.node_id}
                for c in retrieved
            ],
            "retrieval_node_ids": retrieval_nodes,
            "evidence_root_node_ids": sorted(evidence_roots),
            "origin_groups": origin_groups,
            "diagnosis": {
                "status": diagnosis.status,
                "candidate_causes": list(diagnosis.candidate_causes),
                "evidence_ids": list(diagnosis.evidence_ids),
                "rationale": diagnosis.rationale,
            },
            "policy_decision": {
                "action": policy.action, "allowed": policy.allowed,
                "reason": policy.reason,
            },
            "provenance_nodes": graph.to_dict(),
            "provenance_relations": graph.relations_to_dict(),
            "llm_provider_calls": 0,
            "network_calls": 0,
        }
