"""Append-only provenance graph with parent-reference validation."""
from __future__ import annotations

from .contracts import ProvenanceNode


class ProvenanceGraph:
    def __init__(self) -> None:
        self._nodes: dict[str, ProvenanceNode] = {}

    @property
    def nodes(self) -> tuple[ProvenanceNode, ...]:
        return tuple(self._nodes.values())

    def add(self, node: ProvenanceNode) -> None:
        if not node.node_id or node.node_id in self._nodes:
            raise ValueError("Provenance node ID must be non-empty and unique.")
        missing = [parent for parent in node.parent_ids if parent not in self._nodes]
        if missing:
            raise ValueError(f"Unknown provenance parent(s): {', '.join(missing)}")
        if node.node_id in node.parent_ids:
            raise ValueError("A provenance node cannot be its own parent.")
        self._nodes[node.node_id] = node

    def get(self, node_id: str) -> ProvenanceNode:
        return self._nodes[node_id]

    def ancestors(self, node_id: str) -> set[str]:
        if node_id not in self._nodes:
            raise KeyError(node_id)
        found: set[str] = set()
        pending = list(self._nodes[node_id].parent_ids)
        while pending:
            current = pending.pop()
            if current not in found:
                found.add(current)
                pending.extend(self._nodes[current].parent_ids)
        return found

    def to_dict(self) -> list[dict]:
        return [
            {
                "node_id": n.node_id, "node_type": n.node_type, "label": n.label,
                "parent_ids": list(n.parent_ids), "attributes": n.attributes,
            }
            for n in self._nodes.values()
        ]
