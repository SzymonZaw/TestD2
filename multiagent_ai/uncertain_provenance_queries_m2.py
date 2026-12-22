"""Finite M2 model for incomplete, false, and correlated provenance queries."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Iterable

Edge = tuple[str, str]
QueryBatch = tuple[tuple[Edge, ...], ...]

@dataclass(frozen=True)
class World:
    world_id: str
    observed_trace: tuple[str, ...]
    true_edges: frozenset[Edge]
    fault_set: frozenset[str]

@dataclass(frozen=True)
class QueryChannel:
    channel_id: str
    allowed_batches: tuple[tuple[str, tuple[QueryBatch, ...]], ...]
    complete_model: bool

@dataclass(frozen=True)
class Diagnosis:
    status: str
    possible_fault_sets: tuple[tuple[str, ...], ...]
    compatible_world_ids: tuple[str, ...]
    rationale: str

def m2_worlds() -> tuple[World, World]:
    trace = ("retrieve:D_A:claim_c", "retrieve:D_B:claim_c",
             "send:A:C:claim_c", "send:B:C:claim_c", "answer:C:claim_c")
    return (
        World("shared_root", trace,
              frozenset({("U", "D_A"), ("U", "D_B")}),
              frozenset({"f_shared_source"})),
        World("independent_roots", trace,
              frozenset({("U_A", "D_A"), ("U_B", "D_B")}),
              frozenset({"f_source_A", "f_source_B"})),
    )

def _batch(*responses: Iterable[Edge]) -> QueryBatch:
    return tuple(tuple(sorted(response)) for response in responses)

def complete_channel() -> QueryChannel:
    a, b = m2_worlds()
    return QueryChannel("complete_independent_registry",
        ((a.world_id, (_batch(a.true_edges),)),
         (b.world_id, (_batch(b.true_edges),)),), True)

def incomplete_channel() -> QueryChannel:
    a, b = m2_worlds()
    return QueryChannel("incomplete_registry",
        ((a.world_id, (_batch(()),)), (b.world_id, (_batch(()),))), True)

def false_edge_channel() -> QueryChannel:
    a, b = m2_worlds()
    report = tuple(sorted(a.true_edges))
    # A faulty identity resolver can fabricate a common root in world b.
    return QueryChannel("source_identity_false_positive",
        ((a.world_id, (_batch(report),)), (b.world_id, (_batch(report),))), True)

def correlated_registry_channel() -> QueryChannel:
    a, b = m2_worlds()
    report = tuple(sorted(a.true_edges))
    # One latent registry fault affects both calls; the pair is modelled jointly.
    repeated = _batch(report, report)
    return QueryChannel("shared_registry_failure",
        ((a.world_id, (repeated,)), (b.world_id, (repeated,))), True)

def unmodelled_channel() -> QueryChannel:
    a, b = m2_worlds()
    return QueryChannel("uncertified_channel",
        ((a.world_id, (_batch(a.true_edges),)),
         (b.world_id, (_batch(b.true_edges),))), False)

def compatible_worlds(worlds: Iterable[World], trace: tuple[str, ...],
                      observed_batch: QueryBatch,
                      channel: QueryChannel) -> tuple[World, ...]:
    allowed = dict(channel.allowed_batches)
    return tuple(w for w in worlds if w.observed_trace == trace
                 and observed_batch in allowed.get(w.world_id, ()))

def diagnose(worlds: Iterable[World], trace: tuple[str, ...],
             observed_batch: QueryBatch, channel: QueryChannel) -> Diagnosis:
    if not channel.complete_model:
        return Diagnosis("UNKNOWN", (), (),
                         "The query-channel error model is not certified complete.")
    compatible = compatible_worlds(worlds, trace, observed_batch, channel)
    if not compatible:
        return Diagnosis("MODEL_VIOLATION", (), (),
                         "No world in the certified joint channel model explains the observations.")
    fault_sets = tuple(sorted({tuple(sorted(w.fault_set)) for w in compatible}))
    ids = tuple(sorted(w.world_id for w in compatible))
    if len(fault_sets) == 1:
        return Diagnosis("IDENTIFIED", fault_sets, ids,
                         "All compatible worlds share one fault set.")
    return Diagnosis("AMBIGUOUS", fault_sets, ids,
                     "The joint query-channel model admits different fault sets.")

def naive_exact_lineage_diagnosis(worlds: Iterable[World], trace: tuple[str, ...],
                                  reported_edges: Iterable[Edge]) -> Diagnosis:
    """Deliberately unsafe baseline: treats one report as exact true lineage."""
    report = frozenset(reported_edges)
    compatible = tuple(w for w in worlds
                       if w.observed_trace == trace and w.true_edges == report)
    if not compatible:
        return Diagnosis("MODEL_VIOLATION", (), (),
                         "No world has exactly the reported provenance graph.")
    fault_sets = tuple(sorted({tuple(sorted(w.fault_set)) for w in compatible}))
    ids = tuple(sorted(w.world_id for w in compatible))
    return Diagnosis("IDENTIFIED" if len(fault_sets) == 1 else "AMBIGUOUS",
                     fault_sets, ids,
                     "Unsafe baseline assumes the registry report is exact ground truth.")

def main() -> None:
    a, b = m2_worlds()
    worlds, trace = (a, b), a.observed_trace
    scenarios = (
        ("complete", complete_channel(), _batch(a.true_edges)),
        ("incomplete", incomplete_channel(), _batch(())),
        ("false_edge", false_edge_channel(), _batch(a.true_edges)),
        ("correlated_two_calls", correlated_registry_channel(),
         _batch(a.true_edges, a.true_edges)),
        ("uncertified", unmodelled_channel(), _batch(a.true_edges)),
    )
    for name, channel, observation in scenarios:
        print(name, ":", diagnose(worlds, trace, observation, channel))
    print("false-edge naive baseline:",
          naive_exact_lineage_diagnosis(worlds, trace, a.true_edges))

if __name__ == "__main__":
    main()
