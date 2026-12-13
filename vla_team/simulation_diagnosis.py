"""Conservative set-valued diagnosis for the abstract team simulator.

Only online sensor flags are passed to the diagnosis function. Ground truth is
read exclusively by the separate offline evaluation helper. The hypothesis
model deliberately includes observationally equivalent explanations, so it
does not turn disagreement or correlation into a causal claim.
"""
from __future__ import annotations

from itertools import combinations
from typing import Iterable

from .diagnosability import (
    DiagnosisResult,
    FailureHypothesis,
    HypothesisKind,
    HypothesisModel,
    diagnose_trace,
    evaluate_set_valued_diagnoses,
)
from .team_simulator import FaultKind, SimulationTrace


def _subsets(items: tuple[str, ...]):
    for size in range(1, len(items)):
        yield from combinations(items, size)


def build_simulator_hypothesis_model(robot_ids: Iterable[str]) -> HypothesisModel:
    """Build a one-step sensor-signature model without using episode truth.

    Competing explanations are intentionally included:
    - all-clear can mean either a genuinely clear scene or a common-mode miss;
    - a mixed vector can mean misses among the false reporters OR false alarms
      among the true reporters.
    These pairs are observationally equivalent without an independent hazard
    cue or additional sensor evidence.
    """
    ids = tuple(robot_ids)
    if len(ids) < 2 or any(not isinstance(x, str) or not x.strip() for x in ids):
        raise ValueError("at least two non-empty robot IDs are required")
    if len(set(ids)) != len(ids):
        raise ValueError("robot IDs must be unique")
    all_false = tuple(False for _ in ids)
    all_true = tuple(True for _ in ids)
    all_false_trace = (all_false,)
    all_true_trace = (all_true,)

    hypotheses = [
        FailureHypothesis("nominal_clear", HypothesisKind.NOMINAL),
        FailureHypothesis("common_cause_miss", HypothesisKind.COMMON_CAUSE),
        FailureHypothesis("nominal_hazard_detected", HypothesisKind.NOMINAL),
        FailureHypothesis("unknown_out_of_model", HypothesisKind.UNKNOWN_OUT_OF_MODEL),
    ]
    allowed = {
        "nominal_clear": frozenset({all_false_trace}),
        "common_cause_miss": frozenset({all_false_trace}),
        "nominal_hazard_detected": frozenset({all_true_trace}),
        "unknown_out_of_model": frozenset(),
    }
    for subset in _subsets(ids):
        selected = set(subset)
        signature = tuple(robot not in selected for robot in ids)
        if len(subset) == 1:
            hypothesis_id = f"local_miss:{subset[0]}"
            kind = HypothesisKind.FAULT_LOCAL
        else:
            hypothesis_id = "multiple_local_miss:" + ",".join(subset)
            kind = HypothesisKind.MULTIPLE_LOCAL
        hypotheses.append(FailureHypothesis(hypothesis_id, kind, tuple(subset)))
        allowed[hypothesis_id] = frozenset({(signature,)})

        false_alarm_id = "false_alarm:" + ",".join(subset)
        hypotheses.append(FailureHypothesis(false_alarm_id, HypothesisKind.FAULT_LOCAL, tuple(subset)))
        false_alarm_signature = tuple(robot in selected for robot in ids)
        allowed[false_alarm_id] = frozenset({(false_alarm_signature,)})

    return HypothesisModel(tuple(hypotheses), allowed)


def diagnose_online_step(step, robot_ids: Iterable[str], model: HypothesisModel) -> DiagnosisResult:
    """Diagnose one step using only its online observations."""
    ids = tuple(robot_ids)
    by_id = {observation.robot_id: observation for observation in step.observations}
    if set(by_id) != set(ids) or len(by_id) != len(step.observations):
        raise ValueError("online step must contain exactly one observation per robot")
    flags = tuple(by_id[robot].hazard_detected for robot in ids)
    return diagnose_trace((flags,), model)


def diagnose_online_trace(trace: SimulationTrace) -> tuple[DiagnosisResult, ...]:
    """Return one set-valued diagnosis per step; does not inspect ground truth."""
    ids = trace.config.robot_ids
    model = build_simulator_hypothesis_model(ids)
    return tuple(diagnose_online_step(step, ids, model) for step in trace.online_steps)


def _offline_truth_id(ground_truth_step, robot_ids: tuple[str, ...]) -> str:
    labels = ground_truth_step.fault_labels
    common = [x for x in labels if x["kind"] == FaultKind.COMMON_HAZARD_MISS.value]
    if common:
        return "common_cause_miss"
    misses = sorted({
        robot for label in labels
        if label["kind"] == FaultKind.LOCAL_HAZARD_MISS.value
        for robot in label["robot_ids"].split(",") if robot
    })
    false_alarms = sorted({
        robot for label in labels
        if label["kind"] == FaultKind.LOCAL_FALSE_HAZARD.value
        for robot in label["robot_ids"].split(",") if robot
    })
    if misses and false_alarms:
        return "unknown_out_of_model"
    if len(misses) == 1:
        return f"local_miss:{misses[0]}"
    if len(misses) > 1:
        return "multiple_local_miss:" + ",".join(misses)
    if len(false_alarms) == 1:
        return f"false_alarm:{false_alarms[0]}"
    if len(false_alarms) > 1:
        return "false_alarm:" + ",".join(false_alarms)
    return "nominal_hazard_detected" if ground_truth_step.actual_hazard else "nominal_clear"


def evaluate_simulation_diagnoses(trace: SimulationTrace) -> dict:
    """Offline-only metrics; ground truth never enters diagnose_online_trace."""
    diagnoses = diagnose_online_trace(trace)
    truth = [
        _offline_truth_id(step, trace.config.robot_ids)
        for step in trace.ground_truth_steps
    ]
    if len(truth) != len(diagnoses):
        raise ValueError("online and ground-truth traces must have matching horizons")
    return evaluate_set_valued_diagnoses(truth, diagnoses)
