"""Small finite checker for Formal Model v0.4 diagnosis statuses."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Iterable, FrozenSet

FaultSet = FrozenSet[str]

@dataclass(frozen=True)
class World:
    world_id: str
    observation: str
    faults: FaultSet

@dataclass(frozen=True)
class Result:
    status: str
    fault_set: tuple[str, ...] = ()
    witness_world_ids: tuple[str, ...] = ()
    rationale: str = ""

def diagnose_exact(worlds: Iterable[World], observation: str) -> Result:
    compatible = tuple(w for w in worlds if w.observation == observation)
    if not compatible:
        return Result("MODEL_VIOLATION", rationale="Exact compatible-world set is empty.")
    diagnoses = {w.faults for w in compatible}
    if len(diagnoses) == 1:
        only = next(iter(diagnoses))
        return Result("IDENTIFIED", tuple(sorted(only)),
                      tuple(sorted(w.world_id for w in compatible)),
                      "All exact compatible worlds have one fault set.")
    witnesses = {}
    for w in compatible:
        witnesses.setdefault(w.faults, w)
    pair = sorted(witnesses.values(), key=lambda w: w.world_id)[:2]
    return Result("AMBIGUOUS", witness_world_ids=tuple(w.world_id for w in pair),
                  rationale="Two exact compatible worlds have different fault sets.")

def diagnose_overapprox(
    candidates: Iterable[World],
    observation: str,
    *,
    coverage_certified: bool,
    feasible_witness_ids: Iterable[str] = (),
) -> Result:
    if not coverage_certified:
        return Result("UNKNOWN", rationale="No sound coverage certificate.")
    compatible = tuple(w for w in candidates if w.observation == observation)
    if not compatible:
        return Result("MODEL_VIOLATION",
                      rationale="Certified over-approximation is empty; exact set must be empty.")
    diagnoses = {w.faults for w in compatible}
    if len(diagnoses) == 1:
        feasible = set(feasible_witness_ids)
        witness = next((w for w in compatible if w.world_id in feasible), None)
        if witness is None:
            return Result("UNKNOWN",
                          rationale="Unique over-approximate diagnosis, but no feasible world is certified.")
        return Result("IDENTIFIED", tuple(sorted(next(iter(diagnoses)))),
                      (witness.world_id,),
                      "Coverage plus a feasible witness proves unique diagnosis.")
    feasible = set(feasible_witness_ids)
    witnesses = {}
    for w in compatible:
        if w.world_id in feasible:
            witnesses.setdefault(w.faults, w)
    if len(witnesses) >= 2:
        pair = sorted(witnesses.values(), key=lambda w: w.world_id)[:2]
        return Result("AMBIGUOUS",
                      witness_world_ids=tuple(w.world_id for w in pair),
                      rationale="Two feasible candidates have different fault sets.")
    return Result("UNKNOWN",
                  rationale="Over-approximation has multiple diagnoses but no feasible ambiguity witness.")

def example() -> None:
    shared = World("shared", "same-trace", frozenset({"f_shared"}))
    independent = World("independent", "same-trace", frozenset({"f_A", "f_B"}))
    print("exact:", diagnose_exact((shared, independent), "same-trace"))
    print("sound singleton overapprox:",
          diagnose_overapprox((shared,), "same-trace", coverage_certified=True,
                              feasible_witness_ids=("shared",)))
    print("spurious ambiguity candidate set:",
          diagnose_overapprox((shared, independent), "same-trace",
                              coverage_certified=True, feasible_witness_ids=("shared",)))
    print("uncertified coverage:",
          diagnose_overapprox((shared,), "same-trace", coverage_certified=False,
                              feasible_witness_ids=("shared",)))

if __name__ == "__main__":
    example()
