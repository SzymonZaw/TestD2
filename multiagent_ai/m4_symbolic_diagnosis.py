"""M4 symbolic finite diagnosis without materializing the world universe.

The solver searches a factorized finite CSP and returns concrete witnesses.
A node budget exhaustion is UNKNOWN, never a proof of absence/coverage.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Callable, Mapping, Sequence

Assignment = dict[str, str]
Cube = tuple[tuple[str, str], ...]

@dataclass(frozen=True)
class Constraint:
    variables: tuple[str, ...]
    allowed: frozenset[tuple[str, ...]]

@dataclass(frozen=True)
class SearchResult:
    assignment: Assignment | None
    complete: bool
    visited_nodes: int

@dataclass(frozen=True)
class SymbolicAudit:
    status: str
    coverage_verified: bool
    first_witness: tuple[tuple[str, str], ...]
    alternative_witness: tuple[tuple[str, str], ...]
    omitted_world_witness: tuple[tuple[str, str], ...]
    visited_nodes: int
    rationale: str

class FiniteCSP:
    def __init__(self, domains: Mapping[str, Sequence[str]],
                 constraints: Sequence[Constraint]):
        self.domains = {k: tuple(v) for k, v in domains.items()}
        if any(not values for values in self.domains.values()):
            raise ValueError("domains must be non-empty")
        self.constraints = tuple(constraints)
        for c in self.constraints:
            if not set(c.variables).issubset(self.domains):
                raise ValueError("constraint references an unknown variable")
            if any(len(row) != len(c.variables) for row in c.allowed):
                raise ValueError("constraint tuple has wrong arity")

    def find(self, predicate: Callable[[Assignment], bool] = lambda _: True,
             *, max_nodes: int = 100_000,
             prune: Callable[[Assignment], bool] | None = None,
             variable_order: Sequence[str] = ()) -> SearchResult:
        """Find a satisfying assignment; optional variables are branched on first."""

        if max_nodes < 1:
            raise ValueError("max_nodes must be positive")
        unknown_priority = set(variable_order) - set(self.domains)
        if unknown_priority:
            raise ValueError(f"variable_order contains unknown variables: {sorted(unknown_priority)}")
        priority = tuple(dict.fromkeys(variable_order))
        assigned: Assignment = {}
        visited = 0
        exhausted = False

        def consistent() -> bool:
            for c in self.constraints:
                known = [(i, assigned[v]) for i, v in enumerate(c.variables)
                         if v in assigned]
                if not known:
                    continue
                if not any(all(row[i] == value for i, value in known)
                           for row in c.allowed):
                    return False
            return True

        # Constraint degree is static; precompute it once rather than
        # rescanning every factor at every search node.
        degree = {v: sum(v in c.variables for c in self.constraints)
                  for v in self.domains}

        def dfs() -> Assignment | None:
            nonlocal visited, exhausted
            if visited >= max_nodes:
                exhausted = True
                return None
            visited += 1
            if prune is not None and prune(assigned):
                return None
            if len(assigned) == len(self.domains):
                candidate = dict(assigned)
                return candidate if consistent() and predicate(candidate) else None
            # MRV, then highest constraint degree, then deterministic name.
            pending_priority = [v for v in priority if v not in assigned]
            if pending_priority:
                var = pending_priority[0]
            else:
                var = min((v for v in self.domains if v not in assigned),
                          key=lambda v: (len(self.domains[v]), -degree[v], v))
            for value in self.domains[var]:
                assigned[var] = value
                if consistent():
                    found = dfs()
                    if found is not None:
                        return found
                del assigned[var]
                if exhausted:
                    return None
            return None

        found = dfs()
        return SearchResult(found, found is not None or not exhausted, visited)

def _matches(assignment: Assignment, cube: Cube) -> bool:
    return all(assignment.get(k) == v for k, v in cube)

def _faults(a: Assignment) -> frozenset[str]:
    if a["source_mode"] == "shared" and a["registry"] == "honest":
        return frozenset({"f_shared_source"})
    if a["source_mode"] == "independent" and a["registry"] == "collision":
        return frozenset({"f_source_A", "f_source_B", "f_registry"})
    return frozenset({"f_unmodelled_fixture"})

def hidden_common_channel_csp() -> FiniteCSP:
    # The joint observation is 'merged, merged'. A single latent registry
    # state explains both reports; the two reports are not independent vars.
    return FiniteCSP(
        {"source_mode": ("shared", "independent"),
         "registry": ("honest", "collision")},
        (Constraint(("source_mode", "registry"), frozenset({
            ("shared", "honest"), ("independent", "collision")
        })),),
    )

def _freeze(a: Assignment | None) -> tuple[tuple[str, str], ...]:
    return tuple(sorted(a.items())) if a is not None else ()

def symbolic_audit(csp: FiniteCSP, candidate_cubes: Sequence[Cube], *,
                   max_nodes: int = 100_000) -> SymbolicAudit:
    """Audit a union of candidate cubes against the exact CSP model."""
    # Search for an exact model world not represented by any candidate cube.
    def already_covered(partial: Assignment) -> bool:
        # A cube covers every completion once all its literals are assigned
        # and match. This prunes an entire subtree, not just a leaf.
        return any(
            all(key in partial and partial[key] == value for key, value in cube)
            for cube in candidate_cubes
        )

    omitted = csp.find(
        lambda a: not any(_matches(a, cube) for cube in candidate_cubes),
        max_nodes=max_nodes,
        prune=already_covered)
    if not omitted.complete:
        return SymbolicAudit("UNKNOWN", False, (), (), _freeze(omitted.assignment),
                             omitted.visited_nodes,
                             "Node budget exhausted while checking coverage.")
    if omitted.assignment is not None:
        return SymbolicAudit("UNKNOWN", False, (), (), _freeze(omitted.assignment),
                             omitted.visited_nodes,
                             "Coverage counterexample found; candidate set under-approximates.")
    first = csp.find(max_nodes=max_nodes)
    if not first.complete:
        return SymbolicAudit("UNKNOWN", True, (), (), (), 
                             omitted.visited_nodes + first.visited_nodes,
                             "Coverage holds, but feasibility was not resolved.")
    if first.assignment is None:
        return SymbolicAudit("MODEL_VIOLATION", True, (), (), (),
                             omitted.visited_nodes + first.visited_nodes,
                             "Closed finite CSP has no world compatible with the observation.")
    target_faults = _faults(first.assignment)
    def same_faults_already_fixed(partial: Assignment) -> bool:
        # In this fixture, the diagnosis is determined by these two latent
        # variables. Once both are assigned, equal-diagnosis subtrees can be
        # discarded without enumerating irrelevant nuisance variables.
        return ("source_mode" in partial and "registry" in partial
                and _faults(partial) == target_faults)

    alternative = csp.find(lambda a: _faults(a) != target_faults,
                           max_nodes=max_nodes,
                           prune=same_faults_already_fixed)
    total = omitted.visited_nodes + first.visited_nodes + alternative.visited_nodes
    if not alternative.complete:
        return SymbolicAudit("UNKNOWN", True, _freeze(first.assignment), (), (),
                             total, "Could not exclude a different diagnosis within node budget.")
    if alternative.assignment is not None:
        return SymbolicAudit("AMBIGUOUS", True, _freeze(first.assignment),
                             _freeze(alternative.assignment), (), total,
                             "Two symbolic witnesses have different fault sets.")
    return SymbolicAudit("IDENTIFIED", True, _freeze(first.assignment), (), (),
                         total, "Coverage and exhaustive exclusion of alternative fault sets verified.")

def run_demo() -> dict[str, object]:
    csp = hidden_common_channel_csp()
    false_cover = symbolic_audit(csp, ((("source_mode", "shared"),),))
    complete_cover = symbolic_audit(
        csp, ((("source_mode", "shared"),), (("source_mode", "independent"),)))
    bounded = symbolic_audit(csp, ((("source_mode", "shared"),),
                                   (("source_mode", "independent"),)), max_nodes=1)
    return {
        "protocol": "m4_symbolic_finite_diagnosis_v1",
        "variable_count": len(csp.domains),
        "cartesian_assignments_before_constraints": 4,
        "false_cover": false_cover.__dict__,
        "complete_cover": complete_cover.__dict__,
        "bounded_search": bounded.__dict__,
        "interpretation": "Symbolic search proves coverage and diagnosis by counterexample queries; budget exhaustion returns UNKNOWN."
    }

if __name__ == "__main__":
    import json
    print(json.dumps(run_demo(), indent=2, sort_keys=True))
