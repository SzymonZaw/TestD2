"""Exact finite counterexample for hidden common-cause provenance ambiguity.

Deterministic model-relative example. It does not infer hidden causes from
traces; it enumerates worlds admitted by an explicit hypothesis class.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class World:
    world_id: str
    observed_trace: tuple[str, ...]
    provenance_edges: frozenset[tuple[str, str]]
    fault_set: frozenset[str]


@dataclass(frozen=True)
class Diagnosis:
    status: str
    possible_fault_sets: tuple[tuple[str, ...], ...]
    compatible_world_ids: tuple[str, ...]
    rationale: str


@dataclass(frozen=True)
class ProvenanceQueryResult:
    observation: tuple[tuple[str, str], ...]
    trusted: bool


def m1_worlds() -> tuple[World, World]:
    """Two worlds with identical execution traces but different causes."""
    trace = (
        "retrieve:D_A:claim_c",
        "retrieve:D_B:claim_c",
        "send:A:C:claim_c",
        "send:B:C:claim_c",
        "answer:C:claim_c",
    )
    shared = World(
        "shared_root", trace,
        frozenset({("U", "D_A"), ("U", "D_B")}),
        frozenset({"f_shared_source"}),
    )
    independent = World(
        "independent_roots", trace,
        frozenset({("U_A", "D_A"), ("U_B", "D_B")}),
        frozenset({"f_source_A", "f_source_B"}),
    )
    return shared, independent


def compatible_worlds(
    worlds: Iterable[World],
    trace: tuple[str, ...],
    trusted_provenance: frozenset[tuple[str, str]] | None = None,
) -> tuple[World, ...]:
    """Match trace and, optionally, exact trusted provenance edges."""
    result = []
    for world in worlds:
        if world.observed_trace != trace:
            continue
        if trusted_provenance is not None and world.provenance_edges != trusted_provenance:
            continue
        result.append(world)
    return tuple(result)


def diagnose(
    worlds: Iterable[World],
    trace: tuple[str, ...],
    *,
    hypothesis_class_complete: bool,
    observation_trusted: bool = True,
    trusted_provenance: frozenset[tuple[str, str]] | None = None,
) -> Diagnosis:
    """Diagnose only relative to a certified-complete finite hypothesis class."""
    if not observation_trusted:
        return Diagnosis("UNKNOWN", (), (), "Observation channel is not trusted.")
    if not hypothesis_class_complete:
        return Diagnosis(
            "UNKNOWN", (), (),
            "Candidate-world set is not certified complete; a singleton is insufficient.",
        )
    compatible = compatible_worlds(worlds, trace, trusted_provenance)
    if not compatible:
        return Diagnosis(
            "MODEL_VIOLATION", (), (),
            "No world in the certified hypothesis class matches the observation.",
        )
    fault_sets = tuple(sorted({
        tuple(sorted(world.fault_set)) for world in compatible
    }))
    ids = tuple(sorted(world.world_id for world in compatible))
    if len(fault_sets) == 1:
        return Diagnosis(
            "IDENTIFIED", fault_sets, ids,
            "Every compatible world has the same fault set.",
        )
    return Diagnosis(
        "AMBIGUOUS", fault_sets, ids,
        "Identical observations admit worlds with different fault sets.",
    )


def source_lineage_query(world: World, *, trusted: bool) -> ProvenanceQueryResult:
    """Idealized query returning true edges; trust is explicit, not inferred."""
    return ProvenanceQueryResult(tuple(sorted(world.provenance_edges)), trusted)


def diagnose_after_lineage_query(
    worlds: Iterable[World],
    trace: tuple[str, ...],
    query_result: ProvenanceQueryResult,
    *,
    hypothesis_class_complete: bool,
) -> Diagnosis:
    if not query_result.trusted:
        return diagnose(
            worlds, trace, hypothesis_class_complete=hypothesis_class_complete,
            observation_trusted=False,
        )
    return diagnose(
        worlds, trace, hypothesis_class_complete=hypothesis_class_complete,
        trusted_provenance=frozenset(query_result.observation),
    )


def main() -> None:
    worlds = m1_worlds()
    trace = worlds[0].observed_trace
    print("passive:", diagnose(worlds, trace, hypothesis_class_complete=True))
    print("incomplete:", diagnose(
        worlds[:1], trace, hypothesis_class_complete=False
    ))
    query = source_lineage_query(worlds[0], trusted=True)
    print("after trusted lineage query:", diagnose_after_lineage_query(
        worlds, trace, query, hypothesis_class_complete=True
    ))


if __name__ == "__main__":
    main()
