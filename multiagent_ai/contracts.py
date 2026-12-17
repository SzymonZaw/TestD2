"""Provider-neutral contracts for agent messages, provenance and decisions."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class AgentMessage:
    role: str
    content: str
    message_id: str
    parent_ids: tuple[str, ...] = ()
    source_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class AgentResponse:
    provider: str
    model: str
    text: str
    request_id: str | None = None
    usage: dict[str, int] = field(default_factory=dict)
    raw_status: str = "completed"


@dataclass(frozen=True)
class ProvenanceNode:
    node_id: str
    node_type: str
    label: str
    parent_ids: tuple[str, ...] = ()
    attributes: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Diagnosis:
    status: str
    candidate_causes: tuple[str, ...] = ()
    evidence_ids: tuple[str, ...] = ()
    rationale: str = ""


@dataclass(frozen=True)
class PolicyDecision:
    action: str
    allowed: bool
    reason: str


def to_jsonable(value: Any) -> Any:
    """Convert dataclasses and nested tuples into JSON-compatible values."""
    if hasattr(value, "__dataclass_fields__"):
        return {key: to_jsonable(item) for key, item in asdict(value).items()}
    if isinstance(value, dict):
        return {str(key): to_jsonable(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [to_jsonable(item) for item in value]
    return value
