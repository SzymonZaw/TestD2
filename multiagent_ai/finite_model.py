"""Exhaustive finite-state model for diagnosability and robust recovery.

This module is a small explicit-state research prototype. It is not a
probabilistic model, a general-purpose model checker, or a proof of novelty.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from itertools import product
from typing import Iterable


@dataclass(frozen=True)
class Transition:
    source: str
    action: str
    target: str
    observation: str | None
    faults: frozenset[str] = frozenset()
    trusted: bool = True


@dataclass(frozen=True)
class History:
    states: tuple[str, ...]
    actions: tuple[str, ...]
    fault_set: frozenset[str]
    observations: tuple[str, ...]
    trusted: bool

    @property
    def final_state(self) -> str:
        return self.states[-1]


@dataclass(frozen=True)
class ObservationTrace:
    symbols: tuple[str, ...]
    trusted: bool = True


@dataclass(frozen=True)
class DiagnosisResult:
    status: str
    possible_fault_sets: tuple[tuple[str, ...], ...]
    compatible_histories: int
    rationale: str


@dataclass(frozen=True)
class ExhaustiveCheck:
    histories_checked: int
    observation_classes: int
    identified_classes: int
    ambiguous_classes: int
    unknown_classes: int
    robust_action_checks: int
    propositions_passed: bool


class FiniteWorkflow:
    """Finite transition system evaluated over an exact action horizon.

    A transition with observation=None is intentionally unobservable. It is
    not automatically a telemetry failure. Set trusted=False to represent an
    untrusted observation channel/attestation; diagnosis then returns UNKNOWN.
    """

    def __init__(
        self,
        initial_states: Iterable[str],
        transitions: Iterable[Transition],
        safe_states: Iterable[str],
    ) -> None:
        self.initial_states = tuple(dict.fromkeys(initial_states))
        self.transitions = tuple(transitions)
        self.safe_states = frozenset(safe_states)
        if not self.initial_states:
            raise ValueError("At least one initial state is required.")
        if not self.safe_states:
            raise ValueError("At least one invariant-satisfying state is required.")
        if any(not t.source or not t.target or not t.action for t in self.transitions):
            raise ValueError("Transition source, target and action must be non-empty.")
        self._outgoing: dict[str, tuple[Transition, ...]] = {}
        grouped: dict[str, list[Transition]] = defaultdict(list)
        for transition in self.transitions:
            grouped[transition.source].append(transition)
        self._outgoing = {key: tuple(value) for key, value in grouped.items()}

    @property
    def actions(self) -> tuple[str, ...]:
        return tuple(sorted({transition.action for transition in self.transitions}))

    def enumerate_histories(self, horizon: int) -> tuple[History, ...]:
        """Enumerate all paths of exactly horizon transitions."""
        if horizon < 0:
            raise ValueError("horizon must be non-negative.")
        partial = [
            (state, (state,), (), frozenset(), (), True)
            for state in self.initial_states
        ]
        for _ in range(horizon):
            extended = []
            for state, states, actions, faults, observations, trusted in partial:
                for transition in self._outgoing.get(state, ()):
                    next_observations = observations
                    if transition.observation is not None:
                        next_observations += (transition.observation,)
                    extended.append((
                        transition.target,
                        states + (transition.target,),
                        actions + (transition.action,),
                        faults | transition.faults,
                        next_observations,
                        trusted and transition.trusted,
                    ))
            partial = extended
            if not partial:
                break
        return tuple(
            History(states, actions, faults, observations, trusted)
            for _, states, actions, faults, observations, trusted in partial
        )

    @staticmethod
    def observation_of(history: History) -> ObservationTrace:
        return ObservationTrace(history.observations, history.trusted)

    def compatible_histories(
        self, horizon: int, observation: ObservationTrace
    ) -> tuple[History, ...]:
        if not observation.trusted:
            return ()
        return tuple(
            history for history in self.enumerate_histories(horizon)
            if history.trusted and history.observations == observation.symbols
        )

    def diagnose(self, horizon: int, observation: ObservationTrace) -> DiagnosisResult:
        if not observation.trusted:
            return DiagnosisResult(
                "UNKNOWN", (), 0, "Observation or provenance attestation is untrusted."
            )
        compatible = self.compatible_histories(horizon, observation)
        if not compatible:
            return DiagnosisResult(
                "UNKNOWN", (), 0, "No model-consistent history matches the observation."
            )
        fault_sets = tuple(sorted({
            tuple(sorted(history.fault_set)) for history in compatible
        }))
        if len(fault_sets) == 1:
            return DiagnosisResult(
                "IDENTIFIED", fault_sets, len(compatible),
                "All compatible histories have the same fault set (model-relative).",
            )
        return DiagnosisResult(
            "AMBIGUOUS", fault_sets, len(compatible),
            "Multiple fault sets remain compatible with the trusted observation.",
        )

    def safe_actions_for_state(self, state: str) -> frozenset[str]:
        """Actions enabled at state whose every modeled successor is invariant-safe."""
        outgoing = self._outgoing.get(state, ())
        by_action: dict[str, list[Transition]] = defaultdict(list)
        for transition in outgoing:
            by_action[transition.action].append(transition)
        return frozenset(
            action for action, edges in by_action.items()
            if all(edge.target in self.safe_states for edge in edges)
        )

    def robust_safe_actions(self, histories: Iterable[History]) -> frozenset[str]:
        """Intersection of safe actions over all compatible current states."""
        histories = tuple(histories)
        if not histories:
            return frozenset()
        common = set(self.actions)
        for history in histories:
            common.intersection_update(self.safe_actions_for_state(history.final_state))
        return frozenset(common)

    def robust_safe_actions_for_observation(
        self, horizon: int, observation: ObservationTrace
    ) -> frozenset[str]:
        if not observation.trusted:
            return frozenset()
        return self.robust_safe_actions(self.compatible_histories(horizon, observation))


def exhaustive_check(model: FiniteWorkflow, horizon: int) -> ExhaustiveCheck:
    """Exhaustively check the three elementary propositions on this finite model.

    The check groups all model histories by their trusted observation. For each
    group it verifies diagnosis soundness relative to the model, robust-action
    safety for every compatible history, and the empty-intersection condition.
    """
    histories = model.enumerate_histories(horizon)
    classes: dict[tuple[tuple[str, ...], bool], list[History]] = defaultdict(list)
    for history in histories:
        classes[(history.observations, history.trusted)].append(history)

    identified = ambiguous = unknown = action_checks = 0
    passed = True
    for (symbols, trusted), members in classes.items():
        observation = ObservationTrace(symbols, trusted)
        diagnosis = model.diagnose(horizon, observation)
        actual_fault_sets = {tuple(sorted(h.fault_set)) for h in members}

        if not trusted:
            unknown += 1
            if diagnosis.status != "UNKNOWN":
                passed = False
            continue

        if diagnosis.status == "IDENTIFIED":
            identified += 1
            if len(actual_fault_sets) != 1 or set(diagnosis.possible_fault_sets) != actual_fault_sets:
                passed = False
        elif diagnosis.status == "AMBIGUOUS":
            ambiguous += 1
            if len(actual_fault_sets) < 2 or set(diagnosis.possible_fault_sets) != actual_fault_sets:
                passed = False
        else:
            unknown += 1
            passed = False

        compatible = model.compatible_histories(horizon, observation)
        robust = model.robust_safe_actions(compatible)
        for history in compatible:
            safe_here = model.safe_actions_for_state(history.final_state)
            action_checks += 1
            if not robust.issubset(safe_here):
                passed = False
        if not robust:
            # Empty intersection means there is no action safe in every
            # compatible terminal state; verify directly against all actions.
            for action in model.actions:
                if all(action in model.safe_actions_for_state(h.final_state)
                       for h in compatible):
                    passed = False

    return ExhaustiveCheck(
        histories_checked=len(histories),
        observation_classes=len(classes),
        identified_classes=identified,
        ambiguous_classes=ambiguous,
        unknown_classes=unknown,
        robust_action_checks=action_checks,
        propositions_passed=passed,
    )


def example_models() -> tuple[FiniteWorkflow, FiniteWorkflow]:
    """Return one diagnosability example and one incompatible-recovery example."""
    diagnosis_model = FiniteWorkflow(
        initial_states=("start",),
        transitions=(
            Transition("start", "inspect", "left", "same-trace", frozenset({"source_fault"})),
            Transition("start", "inspect", "right", "same-trace", frozenset({"agent_fault"})),
            Transition("left", "finish", "safe", "done"),
            Transition("right", "finish", "safe", "done"),
        ),
        safe_states=("safe",),
    )
    recovery_model = FiniteWorkflow(
        initial_states=("start",),
        transitions=(
            Transition("start", "inspect", "state-a", "uncertain"),
            Transition("start", "inspect", "state-b", "uncertain"),
            Transition("state-a", "recover-a", "safe-a", "a-done"),
            Transition("state-a", "recover-b", "unsafe", "b-failed"),
            Transition("state-a", "hold", "unsafe", "hold-failed"),
            Transition("state-b", "recover-a", "unsafe", "a-failed"),
            Transition("state-b", "recover-b", "safe-b", "b-done"),
            Transition("state-b", "hold", "unsafe", "hold-failed"),
        ),
        safe_states=("safe-a", "safe-b"),
    )
    return diagnosis_model, recovery_model


def main() -> None:
    diagnosis_model, recovery_model = example_models()
    diagnosis_check = exhaustive_check(diagnosis_model, horizon=2)
    recovery_histories = recovery_model.compatible_histories(
        1, ObservationTrace(("uncertain",))
    )
    print("diagnosis_model:", diagnosis_check)
    print("recovery_compatible_histories:", len(recovery_histories))
    print("recovery_robust_safe_actions:",
          sorted(recovery_model.robust_safe_actions(recovery_histories)))
    print("state_a_safe_actions:",
          sorted(recovery_model.safe_actions_for_state("state-a")))
    print("state_b_safe_actions:",
          sorted(recovery_model.safe_actions_for_state("state-b")))


if __name__ == "__main__":
    main()
