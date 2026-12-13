"""Controlled finite-horizon experiment for multi-channel team diagnosability.

This is a deterministic design experiment, not an empirical robot fault-rate
study. Each hypothesis specifies a permitted three-step trace; missing channel
observations are masked and handled as wildcards by the set-valued diagnoser.
"""
from __future__ import annotations

from dataclasses import replace
from typing import Iterable

from .diagnosability import DiagnosisStatus
from .multichannel_diagnosis import (
    MultiChannelSignature,
    MultiChannelTemporalHypothesisModel,
    diagnose_multichannel_trace,
)


ROBOT_IDS = ("r1", "r2")
HYPOTHESIS_IDS = (
    "nominal",
    "local-perception-r1",
    "local-perception-r2",
    "common-cause-perception",
    "multiple-local-perception",
    "local-communication-r1-to-r2",
)


def _communication(r1_to_r2: bool = True, r2_to_r1: bool = True):
    return ((None, r1_to_r2), (r2_to_r1, None))


def _signature(
    action=(False, False),
    perception=(False, False),
    cue=False,
    communication=None,
) -> MultiChannelSignature:
    return MultiChannelSignature(
        tuple(action),
        tuple(perception),
        cue,
        _communication() if communication is None else communication,
    )


def controlled_hypothesis_traces() -> dict[str, tuple[MultiChannelSignature, ...]]:
    """Return six explicit, inspectable three-step fault/nominal scenarios."""
    clear = _signature()
    local_r1_step = _signature(action=(True, False), perception=(True, False))
    local_r2_step = _signature(action=(False, True), perception=(False, True))
    common_step_1 = _signature(perception=(True, True))
    common_step_2 = _signature(perception=(True, True), cue=True)
    multi_step_2 = _signature(action=(False, True), perception=(False, True))
    comm_fault = _signature(communication=_communication(r1_to_r2=False))

    return {
        "nominal": (clear, clear, clear),
        "local-perception-r1": (clear, local_r1_step, local_r1_step),
        "local-perception-r2": (clear, local_r2_step, local_r2_step),
        "common-cause-perception": (clear, common_step_1, common_step_2),
        "multiple-local-perception": (clear, local_r1_step, multi_step_2),
        "local-communication-r1-to-r2": (comm_fault, comm_fault, comm_fault),
    }


def _mask_communication(trace: Iterable[MultiChannelSignature]):
    return tuple(
        replace(
            signature,
            communication_available=(
                (None, None),
                (None, None),
            ),
        )
        for signature in trace
    )


def run_multichannel_temporal_experiment() -> dict:
    traces = controlled_hypothesis_traces()
    horizons = (1, 2, 3)
    conditions = ("communication_observed", "communication_unavailable")
    rows = []
    for horizon in horizons:
        model = MultiChannelTemporalHypothesisModel(
            ROBOT_IDS,
            {
                hypothesis_id: frozenset({trace[:horizon]})
                for hypothesis_id, trace in traces.items()
            },
        )
        for condition in conditions:
            statuses = []
            candidate_counts = []
            correct_singletons = 0
            for truth_id, full_trace in traces.items():
                observed = full_trace[:horizon]
                if condition == "communication_unavailable":
                    observed = _mask_communication(observed)
                diagnosis = diagnose_multichannel_trace(observed, model)
                statuses.append(diagnosis.status.value)
                candidate_counts.append(len(diagnosis.candidate_hypothesis_ids))
                if (diagnosis.status is DiagnosisStatus.IDENTIFIED
                        and diagnosis.identified_hypothesis_id == truth_id):
                    correct_singletons += 1
            total = len(traces)
            rows.append({
                "horizon_steps": horizon,
                "communication_condition": condition,
                "episodes": total,
                "identified": statuses.count(DiagnosisStatus.IDENTIFIED.value),
                "ambiguous": statuses.count(DiagnosisStatus.AMBIGUOUS.value),
                "unknown": statuses.count(DiagnosisStatus.UNKNOWN.value),
                "correct_identified": correct_singletons,
                "identified_fraction": statuses.count(DiagnosisStatus.IDENTIFIED.value) / total,
                "correct_identified_fraction": correct_singletons / total,
                "mean_candidate_count": sum(candidate_counts) / total,
                "max_candidate_count": max(candidate_counts),
            })
    return {
        "schema_version": "vla-team-multichannel-temporal-experiment-0.1",
        "design": {
            "robot_ids": list(ROBOT_IDS),
            "hypothesis_ids": list(HYPOTHESIS_IDS),
            "horizons": list(horizons),
            "independent_unit": "deterministic_scenario",
            "scenario_count": len(traces),
            "condition_count": len(conditions),
            "scenario_definitions": {
                "nominal": "all channels clear and both directed links available",
                "local-perception-r1": "robot r1 action and RGB alarms after initial clear step",
                "local-perception-r2": "robot r2 action and RGB alarms after initial clear step",
                "common-cause-perception": "both RGB channels alarm, followed by independent cue",
                "multiple-local-perception": "r1 alarms first, then r2 alarms",
                "local-communication-r1-to-r2": "only directed r1-to-r2 communication unavailable",
            },
            "missingness": "unavailable RGB/cue/communication values are None and match as unknown wildcards, never as False",
        },
        "results": rows,
        "limitations": [
            "deterministic constructed traces; no stochastic sampling or empirical fault-rate calibration",
            "hypothesis signatures are specified by the experimenter and may omit real fault behaviours",
            "the independent cue is a separate synthetic channel, not physical ground truth",
            "temporal windows are prefixes of one fixed three-step design, not learned temporal models",
            "communication masking removes observation of link state; it does not simulate packet scheduling or network dynamics",
            "identified means unique only within this finite configured hypothesis set",
        ],
    }
