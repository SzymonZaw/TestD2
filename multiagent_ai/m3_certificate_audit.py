"""M3 finite oracle for auditing provenance hypothesis coverage."""
from __future__ import annotations
from dataclasses import dataclass
from itertools import combinations
from typing import Iterable, FrozenSet

FaultSet = FrozenSet[str]

@dataclass(frozen=True)
class World:
    world_id: str
    observation: str
    faults: FaultSet
    channel_state: str = "nominal"
    true_edges: tuple[tuple[str, str], ...] = ()
    reported_batches: tuple[tuple[tuple[str, str], ...], ...] = ()

@dataclass(frozen=True)
class Audit:
    observation: str
    exact_world_ids: tuple[str, ...]
    candidate_world_ids: tuple[str, ...]
    omitted_world_ids: tuple[str, ...]
    spurious_world_ids: tuple[str, ...]
    coverage_claimed: bool
    coverage_verified: bool
    candidate_status: str
    reference_status: str
    candidate_fault_sets: tuple[tuple[str, ...], ...]
    reference_fault_sets: tuple[tuple[str, ...], ...]
    feasible_witness_ids: tuple[str, ...]
    certificate_valid: bool
    rationale: str

def _fault_sets(worlds: Iterable[World]) -> tuple[tuple[str, ...], ...]:
    return tuple(sorted({tuple(sorted(w.faults)) for w in worlds}))

def _status(worlds: tuple[World, ...]) -> str:
    if not worlds:
        return "MODEL_VIOLATION"
    return "IDENTIFIED" if len(_fault_sets(worlds)) == 1 else "AMBIGUOUS"

def audit_certificate(worlds: Iterable[World], observation: str,
                      candidate_world_ids: Iterable[str], *,
                      coverage_claimed: bool,
                      feasible_witness_ids: Iterable[str] = ()) -> Audit:
    """Compare proposed candidates with exact enumeration of a finite model."""
    universe = tuple(worlds)
    by_id = {w.world_id: w for w in universe}
    if len(by_id) != len(universe):
        raise ValueError("world_id values must be unique")
    exact = tuple(w for w in universe if w.observation == observation)
    requested = tuple(sorted(set(candidate_world_ids)))
    unknown = set(requested) - set(by_id)
    if unknown:
        raise ValueError(f"unknown candidate world IDs: {sorted(unknown)}")
    candidates = tuple(by_id[i] for i in requested
                       if by_id[i].observation == observation)
    exact_ids = {w.world_id for w in exact}
    candidate_ids = {w.world_id for w in candidates}
    omitted = tuple(sorted(exact_ids - set(requested)))
    spurious = tuple(sorted(set(requested) - exact_ids))
    covered = not omitted
    claimed = set(feasible_witness_ids)
    valid_witnesses = tuple(sorted(claimed & exact_ids & candidate_ids))
    invalid_witnesses = claimed - set(valid_witnesses)
    cand_diag, ref_diag = _fault_sets(candidates), _fault_sets(exact)

    if not coverage_claimed:
        cand_status, reason = "UNKNOWN", "No coverage certificate was claimed."
    elif not covered:
        cand_status, reason = "UNKNOWN", "False coverage claim: an exact compatible world was omitted."
    elif not candidates:
        cand_status, reason = "MODEL_VIOLATION", "Covered candidate set is empty."
    elif len(cand_diag) == 1 and valid_witnesses:
        cand_status, reason = "IDENTIFIED", "Coverage, singleton diagnosis, and feasible witness verified."
    elif len(cand_diag) > 1 and len({
        tuple(sorted(by_id[i].faults)) for i in valid_witnesses
    }) > 1:
        cand_status, reason = "AMBIGUOUS", "Two feasible witnesses with different fault sets verified."
    else:
        cand_status, reason = "UNKNOWN", "No unique diagnosis or witnessed ambiguity established."

    if invalid_witnesses:
        cand_status = "UNKNOWN"
        reason += " Invalid feasibility witness claim rejected."
    return Audit(
        observation, tuple(sorted(exact_ids)), tuple(sorted(candidate_ids)),
        omitted, spurious, coverage_claimed, covered, cand_status,
        _status(exact), cand_diag, ref_diag, valid_witnesses,
        coverage_claimed and covered and not invalid_witnesses, reason,
    )

def hidden_common_cause_worlds() -> tuple[World, ...]:
    shared = (("U", "D_A"), ("U", "D_B"))
    independent = (("U_A", "D_A"), ("U_B", "D_B"))
    merged_report = (("U", "D_A"), ("U", "D_B"))
    separate_report = independent
    return (
        World("shared_honest", "trace|merged|merged",
              frozenset({"f_shared_source"}), "honest_registry",
              shared, (merged_report, merged_report)),
        World("independent_honest", "trace|separate|separate",
              frozenset({"f_source_A", "f_source_B"}), "honest_registry",
              independent, (separate_report, separate_report)),
        World("independent_registry_collision", "trace|merged|merged",
              frozenset({"f_source_A", "f_source_B", "f_registry"}),
              "latent_registry_collision", independent,
              (merged_report, merged_report)),
    )

def exhaustive_soundness_check() -> dict[str, int | bool]:
    """Exhaustively check sound singleton identification for two observations."""
    worlds = (
        World("w0", "o", frozenset({"f0"})),
        World("w1", "o", frozenset({"f0"})),
        World("w2", "o", frozenset({"f0"})),
        World("noise", "other", frozenset({"f1"})),
    )
    ids = tuple(w.world_id for w in worlds)
    checked = 0
    for observation in ("o", "other"):
        exact_ids = {w.world_id for w in worlds
                     if w.observation == observation}
        for n in range(len(ids) + 1):
            for subset in combinations(ids, n):
                if not exact_ids.issubset(set(subset)):
                    continue
                candidate = tuple(w for w in worlds
                                  if w.world_id in subset
                                  and w.observation == observation)
                if not candidate or len(_fault_sets(candidate)) != 1:
                    continue
                result = audit_certificate(
                    worlds, observation, subset, coverage_claimed=True,
                    feasible_witness_ids=(candidate[0].world_id,))
                checked += 1
                assert result.candidate_status == "IDENTIFIED"
                assert result.reference_status == "IDENTIFIED"
                assert result.candidate_fault_sets == result.reference_fault_sets
    return {"soundness_cases_checked": checked, "all_passed": checked > 0}

def run_demo() -> dict[str, object]:
    worlds = hidden_common_cause_worlds()
    false_cert = audit_certificate(
        worlds, "trace|merged|merged", ("shared_honest",),
        coverage_claimed=True, feasible_witness_ids=("shared_honest",))
    complete = audit_certificate(
        worlds, "trace|merged|merged",
        ("shared_honest", "independent_registry_collision"),
        coverage_claimed=True,
        feasible_witness_ids=("shared_honest", "independent_registry_collision"))
    return {
        "protocol": "m3_finite_coverage_certificate_audit_v1",
        "world_count": len(worlds),
        "false_certificate": false_cert.__dict__,
        "complete_joint_model": complete.__dict__,
        "exhaustive_soundness": exhaustive_soundness_check(),
        "interpretation": (
            "The exact finite oracle detects the omitted common-channel-fault "
            "world; repeated registry responses are not independent evidence."),
    }

if __name__ == "__main__":
    import json
    print(json.dumps(run_demo(), indent=2, sort_keys=True))
