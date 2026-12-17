"""Deterministic fail-closed policy gate for diagnosis-dependent workflow actions."""
from __future__ import annotations

from .contracts import Diagnosis, PolicyDecision


class SafetySupervisor:
    ALLOWED_ACTIONS = {"continue", "independent_refetch", "isolate_source", "handoff", "hold"}

    def decide(self, diagnosis: Diagnosis, proposed_action: str,
               required_evidence_ids: tuple[str, ...] = (),
               *, nominal_state_verified: bool = False,
               verification_evidence_ids: tuple[str, ...] = (),
               verification_origin_ids: tuple[str, ...] = ()) -> PolicyDecision:
        action = proposed_action.strip().lower()
        if action not in self.ALLOWED_ACTIONS:
            return PolicyDecision("hold", False, "Unknown action; fail-closed.")
        if action == "hold":
            return PolicyDecision("hold", True, "Explicit safe hold.")
        if diagnosis.status not in {"IDENTIFIED", "AMBIGUOUS", "UNKNOWN"}:
            return PolicyDecision("hold", False, "Invalid diagnosis status; fail-closed.")
        if diagnosis.status == "UNKNOWN":
            return PolicyDecision("hold", False, "Cause unknown; no continuation or attribution.")
        if diagnosis.status == "AMBIGUOUS":
            if action in {"independent_refetch", "hold"}:
                return PolicyDecision(action, True, "Ambiguous cause; only independent verification or hold.")
            return PolicyDecision("hold", False, "Ambiguous cause; proposed action is not permitted.")
        if len(diagnosis.candidate_causes) != 1:
            return PolicyDecision("hold", False, "IDENTIFIED requires exactly one candidate cause; fail-closed.")
        available = set(diagnosis.evidence_ids)
        if not available:
            return PolicyDecision("hold", False, "Identified diagnosis has no evidence references; fail-closed.")
        missing = set(required_evidence_ids) - available
        if missing:
            return PolicyDecision("hold", False, "Required evidence missing; fail-closed.")
        if action == "continue":
            verification_ids = set(verification_evidence_ids)
            diagnosis_ids = set(diagnosis.evidence_ids)
            origins = set(verification_origin_ids)
            if diagnosis.candidate_causes != ("no_fault",):
                return PolicyDecision("hold", False, "Continuation requires an identified nominal state.")
            if not nominal_state_verified:
                return PolicyDecision("hold", False, "Nominal state lacks independent verification.")
            if len(origins) < 2:
                return PolicyDecision("hold", False, "Nominal verification requires at least two independent origins.")
            if len(verification_ids) < 2 or verification_ids.intersection(diagnosis_ids):
                return PolicyDecision("hold", False, "Verification evidence must be distinct from diagnostic evidence.")
        if action in {"continue", "isolate_source", "handoff", "independent_refetch"}:
            return PolicyDecision(action, True, "Identified diagnosis and required evidence available.")
        return PolicyDecision("hold", False, "Action not permitted.")


def majority_vote(texts: list[str]) -> str | None:
    """Simple exact-string baseline; ties and empty input return None."""
    if not texts:
        return None
    counts: dict[str, int] = {}
    for text in texts:
        normalized = text.strip()
        counts[normalized] = counts.get(normalized, 0) + 1
    best = max(counts.values())
    winners = [value for value, count in counts.items() if count == best]
    return winners[0] if len(winners) == 1 else None
