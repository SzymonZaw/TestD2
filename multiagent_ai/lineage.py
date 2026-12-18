"""Lineage-derived evidence independence for provenance-aware diagnosis.

This module trusts only an explicitly attested ingestion boundary. Boolean
attributes are assertions supplied by the deployment; this code does not
provide cryptographic attestation or authenticate the graph itself.
"""
from __future__ import annotations

from itertools import combinations
from typing import Iterable

from .contracts import ProvenanceNode
from .provenance import ProvenanceGraph


def _maximum_pairwise_disjoint_count(origin_sets: Iterable[frozenset[str]]) -> int:
    """Exact set-packing count for the small evidence sets used by this prototype."""
    sets = [item for item in origin_sets if item]
    best = 0

    def search(index: int, used: frozenset[str], count: int) -> None:
        nonlocal best
        if count + len(sets) - index <= best:
            return
        if index == len(sets):
            best = max(best, count)
            return
        search(index + 1, used, count)
        if not (used & sets[index]):
            search(index + 1, used | sets[index], count + 1)

    search(0, frozenset(), 0)
    return best


def evidence_origin_sets(
    graph: ProvenanceGraph, evidence_ids: Iterable[str],
) -> tuple[dict[str, frozenset[str]] | None, str]:
    """Resolve each evidence node to attested source roots.

    Every node on each evidence-to-root path must explicitly declare
    lineage_complete=True. Every root must be a source node with
    origin_verified=True. Missing, incomplete or unverified lineage fails
    closed. Distinct agent/message nodes do not count as independent origins.
    """
    nodes: dict[str, ProvenanceNode] = {node.node_id: node for node in graph.nodes}
    resolved: dict[str, frozenset[str]] = {}
    ids = tuple(dict.fromkeys(evidence_ids))
    if not ids:
        return None, "No evidence identifiers supplied."

    for evidence_id in ids:
        if evidence_id not in nodes:
            return None, f"Evidence node {evidence_id!r} is absent from the provenance graph."
        path_ids = graph.ancestors(evidence_id) | {evidence_id}
        if any(nodes[node_id].attributes.get("lineage_complete") is not True
               for node_id in path_ids):
            return None, f"Lineage is incomplete for evidence node {evidence_id!r}."
        roots = {
            node_id for node_id in path_ids
            if not nodes[node_id].parent_ids
        }
        if not roots:
            return None, f"No source root can be resolved for evidence node {evidence_id!r}."
        origin_ids: set[str] = set()
        for root_id in roots:
            root = nodes[root_id]
            if root.node_type != "source":
                return None, f"Root {root_id!r} is not a source node."
            if root.attributes.get("origin_verified") is not True:
                return None, f"Source root {root_id!r} is not attested by the ingestion boundary."
            origin_ids.add(str(root.attributes.get("origin_id") or root.node_id))
        resolved[evidence_id] = frozenset(origin_ids)
    return resolved, "Lineage resolved to attested source roots."


def count_independent_evidence(origin_sets: dict[str, frozenset[str]]) -> int:
    """Maximum number of evidence items with pairwise-disjoint source roots."""
    return _maximum_pairwise_disjoint_count(origin_sets.values())
