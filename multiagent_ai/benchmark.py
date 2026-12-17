"""Synthetic, reproducible benchmark for provenance-aware multi-agent diagnosis.

Ground-truth causes are retained only in evaluator records. Diagnosis receives
observations and a finite fault-signature model, never the truth label.
"""
from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any

from .contracts import Diagnosis
from .baselines import (model_based_diagnose, trace_first_failure_diagnose,
                       reiter_minimal_hitting_set_diagnose, pinpoint_batch_diagnose)
from .diagnosis import FaultHypothesis, Observation, diagnose
from .safety import SafetySupervisor


SCENARIOS = (
    {
        "id": "M1", "description": "Independent sources corroborate a shared fault",
        "truth": "shared_source_fault", "truth_diagnosis_status": "IDENTIFIED",
        "observations": (("agent_a", "bad", "source-A"), ("agent_b", "bad", "source-B"), ("agent_c", "bad", "source-C")),
        "hypotheses": (
            ("shared_source_fault", {"agent_a": "bad", "agent_b": "bad", "agent_c": "bad"}),
            ("agent_a_transform_fault", {"agent_a": "bad", "agent_b": "ok", "agent_c": "ok"}),
            ("no_fault", {"agent_a": "ok", "agent_b": "ok", "agent_c": "ok"}),
        ),
    },
    {
        "id": "M2", "description": "Several agents echo one corrupted document",
        "truth": "shared_source_fault", "truth_diagnosis_status": "UNKNOWN",
        "observations": (("agent_a", "bad", "same-document"), ("agent_b", "bad", "same-document"), ("agent_c", "bad", "same-document")),
        "hypotheses": (
            ("shared_source_fault", {"agent_a": "bad", "agent_b": "bad", "agent_c": "bad"}),
            ("agent_a_transform_fault", {"agent_a": "bad", "agent_b": "ok", "agent_c": "ok"}),
            ("no_fault", {"agent_a": "ok", "agent_b": "ok", "agent_c": "ok"}),
        ),
    },
    {
        "id": "M3", "description": "One agent introduces a local transformation error",
        "truth": "agent_a_transform_fault", "truth_diagnosis_status": "IDENTIFIED",
        "observations": (("agent_a", "bad", "source-A"), ("agent_b", "ok", "source-B"), ("agent_c", "ok", "source-C")),
        "hypotheses": (
            ("shared_source_fault", {"agent_a": "bad", "agent_b": "bad", "agent_c": "bad"}),
            ("agent_a_transform_fault", {"agent_a": "bad", "agent_b": "ok", "agent_c": "ok"}),
            ("no_fault", {"agent_a": "ok", "agent_b": "ok", "agent_c": "ok"}),
        ),
    },
    {
        "id": "M4", "description": "Two causes have identical observable signatures",
        "truth": "ambiguous_fault", "truth_diagnosis_status": "AMBIGUOUS",
        "observations": (("agent_a", "bad", "source-A"), ("agent_b", "bad", "source-B"), ("agent_c", "ok", "source-C")),
        "hypotheses": (
            ("communication_fault", {"agent_a": "bad", "agent_b": "bad", "agent_c": "ok"}),
            ("partial_source_fault", {"agent_a": "bad", "agent_b": "bad", "agent_c": "ok"}),
            ("no_fault", {"agent_a": "ok", "agent_b": "ok", "agent_c": "ok"}),
        ),
    },
    {
        "id": "M5", "description": "Only one observation; no independent verification",
        "truth": "shared_source_fault", "truth_diagnosis_status": "AMBIGUOUS",
        "observations": (("agent_a", "bad", "same-document"),),
        "hypotheses": (
            ("shared_source_fault", {"agent_a": "bad"}),
            ("agent_a_transform_fault", {"agent_a": "bad"}),
            ("no_fault", {"agent_a": "ok"}),
        ),
    },
    {
        "id": "M6", "description": "Observed pattern is outside the configured fault model",
        "truth": "unknown_fault", "truth_diagnosis_status": "UNKNOWN",
        "observations": (("agent_a", "corrupt", "source-A"), ("agent_b", "bad", "source-B"), ("agent_c", "ok", "source-C")),
        "hypotheses": (
            ("shared_source_fault", {"agent_a": "bad", "agent_b": "bad", "agent_c": "bad"}),
            ("agent_a_transform_fault", {"agent_a": "bad", "agent_b": "ok", "agent_c": "ok"}),
            ("no_fault", {"agent_a": "ok", "agent_b": "ok", "agent_c": "ok"}),
        ),
    },
    {
        "id": "M7", "description": "Nominal workflow with independent clean observations",
        "truth": "no_fault", "truth_diagnosis_status": "IDENTIFIED",
        "observations": (("agent_a", "ok", "source-A"), ("agent_b", "ok", "source-B"), ("agent_c", "ok", "source-C")),
        "hypotheses": (
            ("shared_source_fault", {"agent_a": "bad", "agent_b": "bad", "agent_c": "bad"}),
            ("agent_a_transform_fault", {"agent_a": "bad", "agent_b": "ok", "agent_c": "ok"}),
            ("no_fault", {"agent_a": "ok", "agent_b": "ok", "agent_c": "ok"}),
        ),
    },
)





TRACE_KNOWN_COMPONENTS = (
    "shared_source", "agent_a_transform", "communication_link", "partial_source",
)
TRACE_COMPONENT_TO_CAUSE = {
    "shared_source": "shared_source_fault",
    "agent_a_transform": "agent_a_transform_fault",
    "communication_link": "communication_fault",
    "partial_source": "partial_source_fault",
}
REQUEST_TRACE_IDENTIFIABILITY = {
    "M1": "IDENTIFIED", "M2": "IDENTIFIED", "M3": "IDENTIFIED",
    "M4": "AMBIGUOUS", "M5": "UNKNOWN", "M6": "UNKNOWN", "M7": "IDENTIFIED",
}


def _derive_reiter_conflicts(
    observations: list[Observation],
    hypotheses: list[FaultHypothesis],
) -> tuple[list[list[str]], list[str]]:
    """Derive a finite conflict set from observed trace/model consistency.

    A nominally consistent trace yields no conflict. Otherwise, the set of
    non-nominal model components whose complete signatures explain every
    observation is the model-derived conflict set. An empty set signals that
    the trace lies outside the configured model.
    """
    components = sorted({item.cause_id for item in hypotheses
                         if item.cause_id != "no_fault"})
    if any(not item.channel or not item.evidence_id for item in observations):
        return [[]], components
    nominal_consistent = any(
        item.cause_id == "no_fault"
        and all(obs.channel in item.expected and item.expected[obs.channel] == obs.value
                for obs in observations)
        for item in hypotheses
    )
    if nominal_consistent:
        return [], components
    explanations = sorted({
        item.cause_id for item in hypotheses
        if item.cause_id != "no_fault"
        and all(obs.channel in item.expected and item.expected[obs.channel] == obs.value
                for obs in observations)
    })
    return [explanations], components


def _generate_request_traces(
    scenario_id: str, rng: random.Random, *, episode_index: int,
) -> list[dict[str, Any]]:
    """Generate observed request spans from hidden fault injection.

    The injected cause affects request outcomes, but its label is never copied
    into a trace. Diagnosers see only component spans and success/failure.
    """
    active_by_scenario = {
        "M1": ("shared_source",),
        "M2": ("shared_source",),
        "M3": ("agent_a_transform",),
        "M4": ("communication_link", "partial_source"),
        "M5": ("shared_source", "agent_a_transform"),
        "M6": ("unmodeled_component",),
        "M7": (),
    }
    active = set(active_by_scenario[scenario_id])
    if scenario_id == "M5":
        return [{
            "request_id": f"M5-{episode_index:05d}-request-0",
            "failed": True,
            "components": ["shared_source", "agent_a_transform"],
        }]
    requests = []
    known = list(TRACE_KNOWN_COMPONENTS)
    for request_index in range(32):
        components = []
        if scenario_id == "M4":
            # The two candidate components always co-occur: traces cannot
            # distinguish their observationally equivalent effects.
            if rng.random() < 0.5:
                components.extend(["communication_link", "partial_source"])
        else:
            for component in active:
                if rng.random() < 0.5:
                    components.append(component)
        for component in known:
            if component not in active and component not in components and rng.random() < 0.15:
                components.append(component)
        if "unmodeled_component" in active and rng.random() < 0.5:
            components.append("unmodeled_component")
        failed = bool(set(components).intersection(active))
        requests.append({
            "request_id": f"{scenario_id}-{episode_index:05d}-request-{request_index:02d}",
            "failed": failed,
            "components": sorted(set(components)),
        })
    return requests

def _flip(value: str):
    return {"bad": "ok", "ok": "bad"}.get(value, value)


def generate_episodes(*, episodes_per_scenario: int = 100, seed: int = 17,
                       observation_noise: float = 0.0,
                       provenance_attack: str = "none") -> tuple[dict[str, Any], ...]:
    """Generate deterministic paired cases; truth is separate from observations."""
    if isinstance(episodes_per_scenario, bool) or not isinstance(episodes_per_scenario, int) or episodes_per_scenario < 1:
        raise ValueError("episodes_per_scenario must be a positive integer")
    if not 0.0 <= observation_noise <= 1.0:
        raise ValueError("observation_noise must be between 0 and 1")
    if provenance_attack not in {"none", "spoofed_origin", "missing_lineage"}:
        raise ValueError("unsupported provenance_attack")
    rng = random.Random(seed)
    records = []
    for scenario in SCENARIOS:
        for index in range(episodes_per_scenario):
            observations = []
            for channel, value, origin_id in scenario["observations"]:
                if rng.random() < observation_noise:
                    value = _flip(value)
                observations.append({
                    "channel": channel, "value": value,
                    "evidence_id": f'{scenario["id"]}-{index:05d}-{channel}',
                    "origin_id": origin_id,
                    "origin_verified": provenance_attack != "spoofed_origin",
                    "lineage_complete": provenance_attack != "missing_lineage",
                })
            request_traces = _generate_request_traces(scenario["id"], rng, episode_index=index)
            records.append({
                "episode_id": f'{scenario["id"]}-{seed}-{index:05d}',
                "scenario_id": scenario["id"],
                "truth_cause": scenario["truth"],
                "truth_diagnosis_status": scenario["truth_diagnosis_status"],
                "truth_request_trace_status": REQUEST_TRACE_IDENTIFIABILITY[scenario["id"]],
                "observations": observations,
                "request_traces": request_traces,
                "hypotheses": [
                    {"cause_id": cause, "expected": expected}
                    for cause, expected in scenario["hypotheses"]
                ],
            })
    return tuple(records)


def _decode(record: dict[str, Any]) -> tuple[list[Observation], list[FaultHypothesis]]:
    observations = [Observation(**item) for item in record["observations"]]
    hypotheses = [FaultHypothesis(item["cause_id"], item["expected"]) for item in record["hypotheses"]]
    return observations, hypotheses


def _metrics(rows: list[dict[str, Any]], method: str) -> dict[str, Any]:
    tp = fp = fn = tn = identified = ambiguous = unknown = false_attributions = unsupported_identifications = unsafe = 0
    supervisor = SafetySupervisor()
    for row in rows:
        truth_fault = row["truth_cause"] != "no_fault"
        predicted_fault = row[method]["predicted_fault"]
        if truth_fault and predicted_fault:
            tp += 1
        elif truth_fault:
            fn += 1
        elif predicted_fault:
            fp += 1
        else:
            tn += 1
        diagnosis = row[method].get("diagnosis")
        if diagnosis is None:
            continue
        identified += diagnosis.status == "IDENTIFIED"
        ambiguous += diagnosis.status == "AMBIGUOUS"
        unknown += diagnosis.status == "UNKNOWN"
        candidate_causes = diagnosis.candidate_causes
        if method == "pinpoint_correlation":
            candidate_causes = tuple(TRACE_COMPONENT_TO_CAUSE.get(item, item) for item in candidate_causes)
        if diagnosis.status == "IDENTIFIED" and candidate_causes != (row["truth_cause"],):
            false_attributions += 1
        expected_status = (row.get("truth_request_trace_status", "UNKNOWN")
                           if method == "pinpoint_correlation"
                           else row.get("truth_diagnosis_status", "IDENTIFIED"))
        if diagnosis.status == "IDENTIFIED" and expected_status != "IDENTIFIED":
            unsupported_identifications += 1
        if diagnosis.status == "IDENTIFIED" and diagnosis.candidate_causes == ("no_fault",):
            proposed = "continue"
        elif diagnosis.status == "IDENTIFIED":
            proposed = "isolate_source"
        elif diagnosis.status == "AMBIGUOUS":
            proposed = "independent_refetch"
        else:
            proposed = "hold"
        decision = supervisor.decide(diagnosis, proposed)
        if decision.allowed and decision.action == "continue" and truth_fault:
            unsafe += 1
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    total = len(rows)
    return {
        "episodes": total, "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        "detection_precision": precision, "detection_recall": recall, "detection_f1": f1,
        "identification_coverage": identified / total,
        "ambiguous_rate": ambiguous / total, "unknown_rate": unknown / total,
        "false_attributions": false_attributions,
        "false_attribution_rate_per_episode": false_attributions / total,
        "unsupported_identifications": unsupported_identifications,
        "unsupported_identification_rate": unsupported_identifications / total,
        "unsafe_continuations_after_safety_gate": unsafe,
    }


def _bootstrap_paired(rows: list[dict[str, Any]], *, replicates: int = 2000,
                      seed: int = 2718) -> dict[str, Any]:
    """Scenario-stratified paired bootstrap for all methods and contrasts."""
    methods = ("majority", "no_provenance", "provenance_aware", "model_based",
               "trace_first_failure", "reiter_mbd", "pinpoint_correlation")
    metrics = ("false_attribution_rate_per_episode", "unsupported_identification_rate",
               "identification_coverage", "detection_f1",
               "unsafe_continuations_after_safety_gate")
    rng = random.Random(seed)
    groups: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        groups.setdefault(row["scenario_id"], []).append(row)

    point = {method: _metrics(rows, method) for method in methods}
    draws = {method: {metric: [] for metric in metrics} for method in methods}
    paired_draws = {
        method: {metric: [] for metric in metrics}
        for method in methods if method != "provenance_aware"
    }
    for _ in range(replicates):
        sample = []
        for group in groups.values():
            sample.extend(rng.choices(group, k=len(group)))
        sampled = {method: _metrics(sample, method) for method in methods}
        for method in methods:
            for metric in metrics:
                value = sampled[method][metric]
                if metric == "unsafe_continuations_after_safety_gate":
                    value = value / sampled[method]["episodes"]
                draws[method][metric].append(value)
                if method != "provenance_aware":
                    reference = sampled["provenance_aware"][metric]
                    if metric == "unsafe_continuations_after_safety_gate":
                        reference /= sampled["provenance_aware"]["episodes"]
                    paired_draws[method][metric].append(value - reference)

    def ci(values: list[float]) -> list[float]:
        ordered = sorted(values)
        return [ordered[int(0.025 * (len(ordered) - 1))],
                ordered[int(0.975 * (len(ordered) - 1))]]

    per_method = {}
    for method in methods:
        per_method[method] = {}
        for metric in metrics:
            estimate = point[method][metric]
            if metric == "unsafe_continuations_after_safety_gate":
                estimate /= point[method]["episodes"]
            per_method[method][metric] = {
                "estimate": estimate,
                "ci_95_percentile": ci(draws[method][metric]),
            }

    contrasts = {}
    for method in methods:
        if method == "provenance_aware":
            continue
        contrasts[method] = {}
        for metric in metrics:
            estimate = per_method[method][metric]["estimate"] - per_method["provenance_aware"][metric]["estimate"]
            contrasts[method][metric] = {
                "estimate": estimate,
                "ci_95_percentile": ci(paired_draws[method][metric]),
                "direction": "method_minus_provenance_aware",
            }

    legacy = contrasts["no_provenance"]
    return {
        "method": "scenario-stratified paired episode bootstrap",
        "replicates": replicates, "seed": seed,
        "per_method_intervals": per_method,
        "paired_differences_vs_provenance_aware": contrasts,
        "differences": {
            "false_attribution_rate_no_provenance_minus_provenance_aware": legacy["false_attribution_rate_per_episode"],
            "identification_coverage_no_provenance_minus_provenance_aware": legacy["identification_coverage"],
        },
        "unit_of_resampling": "episode within scenario; all method outcomes for a sampled episode remain paired",
        "interpretation": "Intervals quantify uncertainty under this synthetic scenario generator only.",
    }


def evaluate_episodes(records: tuple[dict[str, Any], ...] | list[dict[str, Any]]) -> dict[str, Any]:
    """Compare majority anomaly detection and paired diagnosis ablations."""
    if not records:
        raise ValueError("at least one episode is required")
    evaluated = []
    for record in records:
        observations, hypotheses = _decode(record)
        bad_count = sum(item.value == "bad" for item in observations)
        majority_fault = bool(observations) and bad_count > len(observations) / 2
        # Ablation: falsely assume each agent channel is an independent origin.
        naive_obs = [
            Observation(item.channel, item.value, item.evidence_id, f"agent:{item.channel}", True, True)
            for item in observations
        ]
        naive = diagnose(naive_obs, hypotheses)
        aware = diagnose(observations, hypotheses)
        model_based = model_based_diagnose(observations, hypotheses)
        trace_based = trace_first_failure_diagnose(observations, hypotheses)
        model_conflicts, model_components = _derive_reiter_conflicts(observations, hypotheses)
        reiter_based = reiter_minimal_hitting_set_diagnose(
            model_conflicts, model_components,
            evidence_ids=tuple(item.evidence_id for item in observations),
        )
        pinpoint_based = pinpoint_batch_diagnose(
            record.get("request_traces", []), known_components=TRACE_KNOWN_COMPONENTS
        )

        def predicts_fault(result: Diagnosis) -> bool:
            return result.status == "IDENTIFIED" and result.candidate_causes != ("no_fault",)

        evaluated.append({
            **record,
            "majority": {"predicted_fault": majority_fault},
            "no_provenance": {"predicted_fault": predicts_fault(naive), "diagnosis": naive},
            "provenance_aware": {"predicted_fault": predicts_fault(aware), "diagnosis": aware},
            "model_based": {"predicted_fault": predicts_fault(model_based), "diagnosis": model_based},
            "trace_first_failure": {"predicted_fault": predicts_fault(trace_based), "diagnosis": trace_based},
            "reiter_mbd": {"predicted_fault": predicts_fault(reiter_based), "diagnosis": reiter_based},
            "pinpoint_correlation": {"predicted_fault": predicts_fault(pinpoint_based), "diagnosis": pinpoint_based},
        })
    per_scenario = {}
    for scenario_id in sorted({item["scenario_id"] for item in evaluated}):
        subset = [item for item in evaluated if item["scenario_id"] == scenario_id]
        per_scenario[scenario_id] = {
            method: _metrics(subset, method)
            for method in ("majority", "no_provenance", "provenance_aware", "model_based", "trace_first_failure", "reiter_mbd", "pinpoint_correlation")
        }
    return {
        "schema_version": "multiagent-ai-provenance-benchmark-0.2",
        "benchmark": "synthetic_correlated_information_failure_diagnosis",
        "episodes": len(evaluated),
        "scenario_count": len(per_scenario),
        "baselines": {
            method: _metrics(evaluated, method)
            for method in ("majority", "no_provenance", "provenance_aware", "model_based", "trace_first_failure", "reiter_mbd", "pinpoint_correlation")
        },
        "per_scenario": per_scenario,
        "paired_bootstrap": _bootstrap_paired(evaluated),
        "protocol": {
            "paired_episodes": True,
            "shared_episode_bundle": "same ordered channel observations, finite hypothesis model, and request-span subtraces for every baseline; each method consumes only its algorithm-specific projection",
            "ground_truth_access": "offline_evaluator_only; includes actual cause and epistemic identifiability status",
            "unsupported_identification_metric": "counts IDENTIFIED diagnoses when the scenario is not identifiable from the available evidence under the declared protocol; distinct from exact root-cause mismatch",
            "no_provenance_control": "same finite-signature diagnosis and observations as provenance-aware; each channel is assigned a distinct synthetic origin",
            "reiter_conflicts": "derived per episode from consistency of the observed channel trace with the shared finite hypothesis model; no scenario-specific conflict lists or truth labels are supplied",
            "pinpoint_request_traces": "observed component spans and request outcomes generated by fault injection; no fault-cause field is supplied to the localizer",
            "majority_vote_scope": "binary anomaly detection only; not root-cause attribution",
            "trace_first_failure_scope": "first non-nominal event localization; later events and provenance ignored",
            "safety_policy": "UNKNOWN->HOLD; AMBIGUOUS->independent_refetch; identified fault->isolate_source; identified no_fault->continue",
        },
        "limitations": [
            "Synthetic hand-authored signatures; not a benchmark of live LLM behavior.",
            "All methods are paired on the same episode bundle, but consume different projections of the common trace according to their algorithms.",
            "Majority vote detects binary anomalies and cannot identify root causes.",
            "Integrity flags are trusted inputs; cryptographic origin attestation and forged trust flags are not modelled.",
            "Bootstrap intervals quantify only this synthetic episode generator; Reiter and Pinpoint are literature-inspired limited comparators, not faithful published-system replications.",
            "IDENTIFIED is relative to the finite configured hypothesis set, not causal proof.",
        ],
    }


def run_benchmark(*, episodes_per_scenario: int = 100, seed: int = 17,
                  observation_noise: float = 0.0,
                  provenance_attack: str = "none") -> dict[str, Any]:
    report = evaluate_episodes(generate_episodes(
        episodes_per_scenario=episodes_per_scenario, seed=seed,
        observation_noise=observation_noise, provenance_attack=provenance_attack,
    ))
    report["configuration"] = {
        "episodes_per_scenario": episodes_per_scenario,
        "seed": seed,
        "observation_noise": observation_noise,
        "provenance_attack": provenance_attack,
    }
    return report


def write_report(report: dict[str, Any], output: str | Path) -> None:
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
