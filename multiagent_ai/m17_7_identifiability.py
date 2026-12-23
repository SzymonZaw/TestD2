"""M17.7: exact finite-world diagnosis and adaptive intervention selection.

Finite model: 3 latent causes, 4 observed failures, 18 structural edges.
The bitset backend is an exact extensional index over the generated universe,
not a general-purpose SAT/SMT solver.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations, product
from typing import Iterable, Sequence

N_FAILURES = 4
N_CAUSES = 3
PROP_EDGES = ((0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3))
N_STRUCTURAL_EDGES = N_CAUSES * N_FAILURES + len(PROP_EDGES)
PROVENANCE_EDGE_INDICES = (0, 4, 9)


def _closure(
    cause_masks: Sequence[int],
    prop_mask: int,
    disabled_cause: int | None = None,
    blocked_edge: int | None = None,
) -> int:
    active = 0
    for cause, footprint in enumerate(cause_masks):
        if cause != disabled_cause:
            active |= footprint
    # Edges are sorted by source in the fixed topological order.
    for edge_index, (source, target) in enumerate(PROP_EDGES):
        if (
            edge_index != blocked_edge
            and ((prop_mask >> edge_index) & 1)
            and ((active >> source) & 1)
        ):
            active |= 1 << target
    return active


@dataclass(frozen=True)
class Observation:
    baseline: int
    provenance: tuple[int, int, int]  # 0/1; -1 means missing


@dataclass(frozen=True)
class Classification:
    compatible_worlds: int
    edge_status: tuple[str, ...]  # PRESENT / ABSENT / AMBIGUOUS
    ambiguous_edges: int


class WorldUniverse:
    """Compact exact universe represented by byte-array feature columns."""

    def __init__(self) -> None:
        self.base = bytearray()
        self.knockouts = [bytearray() for _ in range(N_CAUSES)]
        self.blocks = [bytearray() for _ in PROP_EDGES]
        self.edges = [bytearray() for _ in range(N_STRUCTURAL_EDGES)]
        self.provenance = [bytearray() for _ in range(3)]
        self._generate()
        self.size = len(self.base)

    def _generate(self) -> None:
        # Every latent cause has a nonempty direct footprint.
        for cause_masks in product(range(1, 1 << N_FAILURES), repeat=N_CAUSES):
            for prop_mask in range(1 << len(PROP_EDGES)):
                self.base.append(_closure(cause_masks, prop_mask))
                for cause in range(N_CAUSES):
                    self.knockouts[cause].append(
                        _closure(cause_masks, prop_mask, disabled_cause=cause)
                    )
                for edge_index in range(len(PROP_EDGES)):
                    self.blocks[edge_index].append(
                        _closure(cause_masks, prop_mask, blocked_edge=edge_index)
                    )
                edge_values = [
                    (cause_masks[cause] >> failure) & 1
                    for cause in range(N_CAUSES)
                    for failure in range(N_FAILURES)
                ] + [
                    (prop_mask >> edge) & 1
                    for edge in range(len(PROP_EDGES))
                ]
                for index, value in enumerate(edge_values):
                    self.edges[index].append(value)
                for index, edge_index in enumerate(PROVENANCE_EDGE_INDICES):
                    self.provenance[index].append(edge_values[edge_index])

    def observation_for_world(
        self,
        index: int,
        missing: Iterable[int] = (),
        flip: int | None = None,
    ) -> Observation:
        missing_set = set(missing)
        reports = []
        for report_index, column in enumerate(self.provenance):
            value = int(column[index])
            if report_index in missing_set:
                value = -1
            elif flip == report_index:
                value = 1 - value
            reports.append(value)
        return Observation(int(self.base[index]), tuple(reports))


class BitsetIndex:
    """Exact bitset index over all worlds in a WorldUniverse."""

    def __init__(self, universe: WorldUniverse) -> None:
        self.universe = universe
        self.full = (1 << universe.size) - 1
        self.base_masks = self._value_masks(universe.base)
        self.provenance_masks = [
            self._value_masks(column) for column in universe.provenance
        ]
        self.query_masks = [
            self._value_masks(column)
            for column in universe.knockouts + universe.blocks
        ]
        self.edge_masks = [
            self._value_masks(column) for column in universe.edges
        ]

    @staticmethod
    def _value_masks(column: Sequence[int]) -> dict[int, int]:
        masks: dict[int, int] = {}
        for index, value in enumerate(column):
            masks[int(value)] = masks.get(int(value), 0) | (1 << index)
        return masks

    def compatible_mask(
        self,
        observation: Observation,
        query_outcomes: dict[int, int] | None = None,
    ) -> int:
        result = self.base_masks[observation.baseline]
        known = [
            index
            for index, value in enumerate(observation.provenance)
            if value != -1
        ]
        if known:
            # At most one reported provenance bit may be incorrect.
            provenance_mask = 0
            for number_of_flips in (0, 1):
                for flipped in combinations(known, number_of_flips):
                    flipped_set = set(flipped)
                    candidate = self.full
                    for index in known:
                        wanted = observation.provenance[index]
                        if index in flipped_set:
                            wanted = 1 - wanted
                        candidate &= self.provenance_masks[index][wanted]
                    provenance_mask |= candidate
            result &= provenance_mask
        if query_outcomes:
            for query, outcome in query_outcomes.items():
                result &= self.query_masks[query][outcome]
        return result

    def classify(
        self,
        observation: Observation,
        query_outcomes: dict[int, int] | None = None,
    ) -> Classification:
        mask = self.compatible_mask(observation, query_outcomes)
        count = mask.bit_count()
        if count == 0:
            return Classification(
                0,
                tuple("UNKNOWN" for _ in range(N_STRUCTURAL_EDGES)),
                0,
            )
        statuses = []
        for edge_masks in self.edge_masks:
            has_absent = bool(mask & edge_masks[0])
            has_present = bool(mask & edge_masks[1])
            if has_absent and has_present:
                statuses.append("AMBIGUOUS")
            elif has_present:
                statuses.append("PRESENT")
            else:
                statuses.append("ABSENT")
        result = tuple(statuses)
        return Classification(count, result, result.count("AMBIGUOUS"))


def enumerate_compatible(
    universe: WorldUniverse,
    observation: Observation,
    query_outcomes: dict[int, int] | None = None,
) -> list[int]:
    """Reference enumerator returning indices of all compatible worlds."""
    result = []
    for world in range(universe.size):
        if universe.base[world] != observation.baseline:
            continue
        mismatches = sum(
            universe.provenance[index][world] != observation.provenance[index]
            for index in range(3)
            if observation.provenance[index] != -1
        )
        if mismatches > 1:
            continue
        if query_outcomes:
            valid = True
            for query, outcome in query_outcomes.items():
                column = (
                    universe.knockouts[query]
                    if query < N_CAUSES
                    else universe.blocks[query - N_CAUSES]
                )
                if column[world] != outcome:
                    valid = False
                    break
            if not valid:
                continue
        result.append(world)
    return result


def classify_enumeration(
    universe: WorldUniverse,
    observation: Observation,
    query_outcomes: dict[int, int] | None = None,
) -> Classification:
    worlds = enumerate_compatible(universe, observation, query_outcomes)
    if not worlds:
        return Classification(
            0,
            tuple("UNKNOWN" for _ in range(N_STRUCTURAL_EDGES)),
            0,
        )
    statuses = []
    for column in universe.edges:
        first = column[worlds[0]]
        if all(column[world] == first for world in worlds):
            statuses.append("PRESENT" if first else "ABSENT")
        else:
            statuses.append("AMBIGUOUS")
    result = tuple(statuses)
    return Classification(len(worlds), result, result.count("AMBIGUOUS"))


def _partition_score(
    universe: WorldUniverse,
    worlds: list[int],
    query: int,
) -> tuple[float, int]:
    """Expected and worst-case ambiguous-edge counts after a query."""
    column = (
        universe.knockouts[query]
        if query < N_CAUSES
        else universe.blocks[query - N_CAUSES]
    )
    branches: dict[int, list[int]] = {}
    for world in worlds:
        branches.setdefault(int(column[world]), []).append(world)

    expected = 0.0
    worst = 0
    for branch in branches.values():
        ambiguous = 0
        for edge_column in universe.edges:
            first = edge_column[branch[0]]
            if any(edge_column[world] != first for world in branch[1:]):
                ambiguous += 1
        expected += len(branch) / len(worlds) * ambiguous
        worst = max(worst, ambiguous)
    return expected, worst


def choose_greedy_intervention(
    universe: WorldUniverse,
    worlds: list[int],
    used: set[int] | None = None,
) -> int:
    used = used or set()
    available = [
        query
        for query in range(N_CAUSES + len(PROP_EDGES))
        if query not in used
    ]
    if not available:
        raise ValueError("No interventions remain")
    return min(
        available,
        key=lambda query: (*_partition_score(universe, worlds, query), query),
    )


def apply_observed_intervention(
    universe: WorldUniverse,
    worlds: list[int],
    query: int,
    outcome: int,
) -> list[int]:
    column = (
        universe.knockouts[query]
        if query < N_CAUSES
        else universe.blocks[query - N_CAUSES]
    )
    return [world for world in worlds if column[world] == outcome]


def adaptive_policy(
    universe: WorldUniverse,
    observation: Observation,
    true_world_index: int,
    budget: int = 5,
) -> tuple[dict[int, int], Classification]:
    """Greedy adaptive policy; the true world supplies the simulated outcome."""
    worlds = enumerate_compatible(universe, observation)
    if true_world_index not in set(worlds):
        raise ValueError("True world is not compatible with the initial observation")

    used: set[int] = set()
    outcomes: dict[int, int] = {}
    for _ in range(budget):
        if len(worlds) <= 1 or len(used) == N_CAUSES + len(PROP_EDGES):
            break
        query = choose_greedy_intervention(universe, worlds, used)
        used.add(query)
        column = (
            universe.knockouts[query]
            if query < N_CAUSES
            else universe.blocks[query - N_CAUSES]
        )
        outcome = int(column[true_world_index])
        outcomes[query] = outcome
        worlds = apply_observed_intervention(universe, worlds, query, outcome)

    return outcomes, classify_enumeration(universe, observation, outcomes)


def make_scenarios(
    universe: WorldUniverse,
    count: int = 20,
    seed: int = 20261222,
) -> list[tuple[int, Observation]]:
    """Deterministic scenarios with optional missing and one false report."""
    import random

    rng = random.Random(seed)
    scenarios = []
    for _ in range(count):
        true_world = rng.randrange(universe.size)
        missing = {index for index in range(3) if rng.random() < 0.10}
        available = [index for index in range(3) if index not in missing]
        flip = None
        if available and rng.random() < 0.30:
            flip = rng.choice(available)
        scenarios.append(
            (
                true_world,
                universe.observation_for_world(
                    true_world, missing=missing, flip=flip
                ),
            )
        )
    return scenarios


def run_demo(scenario_count: int = 20, budget: int = 5) -> dict[str, object]:
    universe = WorldUniverse()
    bitsets = BitsetIndex(universe)
    scenarios = make_scenarios(universe, scenario_count)
    rows = []
    for true_world, observation in scenarios:
        exact = classify_enumeration(universe, observation)
        indexed = bitsets.classify(observation)
        if exact != indexed:
            raise AssertionError("Enumeration and bitset classifications differ")
        outcomes, after = adaptive_policy(
            universe, observation, true_world, budget
        )
        rows.append(
            {
                "compatible_before": exact.compatible_worlds,
                "ambiguous_edges_before": exact.ambiguous_edges,
                "queries": outcomes,
                "compatible_after": after.compatible_worlds,
                "ambiguous_edges_after": after.ambiguous_edges,
                "status_match": True,
            }
        )
    return {
        "world_count": universe.size,
        "scenario_count": scenario_count,
        "budget": budget,
        "rows": rows,
        "mean_ambiguous_before": sum(
            row["ambiguous_edges_before"] for row in rows
        ) / len(rows),
        "mean_ambiguous_after": sum(
            row["ambiguous_edges_after"] for row in rows
        ) / len(rows),
    }


if __name__ == "__main__":
    result = run_demo()
    print(f"worlds={result['world_count']}")
    print(f"scenarios={result['scenario_count']}")
    print(f"mean_ambiguous_before={result['mean_ambiguous_before']:.3f}")
    print(f"mean_ambiguous_after={result['mean_ambiguous_after']:.3f}")
