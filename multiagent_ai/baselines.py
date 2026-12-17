"""Independent diagnosis baselines for controlled synthetic traces.

The model-based baseline performs consistency-based minimal diagnosis over the
provided finite system model. The trace baseline is a deliberately lightweight
first-failure localizer; it uses event order and ignores downstream observations.
Neither baseline is claimed to reproduce a particular published implementation.
"""
from __future__ import annotations

from .contracts import Diagnosis
from .diagnosis import FaultHypothesis, Observation


def model_based_diagnose(
    observations: tuple[Observation, ...] | list[Observation],
    hypotheses: tuple[FaultHypothesis, ...] | list[FaultHypothesis],
) -> Diagnosis:
    """Enumerate consistent fault hypotheses and retain minimum-cardinality ones.

    Each configured non-nominal hypothesis represents one faulty component;
    the no_fault model has cardinality zero. Missing channels impose no
    constraint. Provenance is intentionally not consulted in this baseline.
    """
    if not observations or not hypotheses:
        return Diagnosis("UNKNOWN", rationale="No observations or system model.")
    if any(not item.channel or not item.evidence_id for item in observations):
        return Diagnosis("UNKNOWN", rationale="Trace contains incomplete observations.")

    consistent = []
    for hypothesis in hypotheses:
        if not hypothesis.cause_id or not hypothesis.expected:
            continue
        if all(
            item.channel in hypothesis.expected
            and hypothesis.expected[item.channel] == item.value
            for item in observations
        ):
            cost = 0 if hypothesis.cause_id == "no_fault" else 1
            consistent.append((cost, hypothesis.cause_id))

    if not consistent:
        return Diagnosis("UNKNOWN", rationale="No system model is consistent with the observations.")
    minimum = min(cost for cost, _ in consistent)
    candidates = tuple(dict.fromkeys(
        cause for cost, cause in consistent if cost == minimum
    ))
    if len(candidates) != 1:
        return Diagnosis(
            "AMBIGUOUS", candidates,
            tuple(item.evidence_id for item in observations),
            "Multiple minimum-cardinality model diagnoses remain consistent.",
        )
    return Diagnosis(
        "IDENTIFIED", candidates,
        tuple(item.evidence_id for item in observations),
        "One minimum-cardinality model diagnosis is consistent with all observed channels.",
    )


def trace_first_failure_diagnose(
    observations: tuple[Observation, ...] | list[Observation],
    hypotheses: tuple[FaultHypothesis, ...] | list[FaultHypothesis],
    *,
    nominal_value: str = "ok",
) -> Diagnosis:
    """Attribute the earliest non-nominal event using only its local signature.

    This intentionally ignores later events, source provenance and causal
    propagation. It is a transparent trace-localization heuristic, not a
    general-purpose trace diagnosis algorithm.
    """
    if not observations or not hypotheses:
        return Diagnosis("UNKNOWN", rationale="No trace events or fault model.")
    first = next((item for item in observations if item.value != nominal_value), None)
    if first is None:
        return Diagnosis(
            "IDENTIFIED", ("no_fault",),
            tuple(item.evidence_id for item in observations),
            "No non-nominal event occurs in the supplied trace.",
        )

    candidates = tuple(dict.fromkeys(
        hypothesis.cause_id
        for hypothesis in hypotheses
        if hypothesis.cause_id != "no_fault"
        and hypothesis.expected.get(first.channel) == first.value
    ))
    if not candidates:
        return Diagnosis(
            "UNKNOWN", (), (first.evidence_id,),
            "The first non-nominal event is not explained by any configured local signature.",
        )
    if len(candidates) > 1:
        return Diagnosis(
            "AMBIGUOUS", candidates, (first.evidence_id,),
            "Several causes explain the first failing event; later trace context is intentionally ignored.",
        )
    return Diagnosis(
        "IDENTIFIED", candidates, (first.evidence_id,),
        "A unique configured cause matches the first non-nominal event.",
    )



def reiter_minimal_hitting_set_diagnose(
    conflict_sets: tuple[tuple[str, ...], ...] | list[list[str]],
    components: tuple[str, ...] | list[str],
    *,
    evidence_ids: tuple[str, ...] = (),
) -> Diagnosis:
    """Reiter-style diagnosis as minimal hitting sets of model-derived conflicts.

    A conflict set states that at least one listed component cannot be healthy.
    Diagnoses are minimal sets intersecting every conflict. Conflict sets must
    be produced by a system model, not copied from the hidden truth labels.
    """
    known = set(components)
    if not known:
        return Diagnosis("UNKNOWN", rationale="No modeled components.")
    if not conflict_sets:
        return Diagnosis("IDENTIFIED", ("no_fault",), evidence_ids,
                         "The system model produced no conflict.")
    conflicts = [frozenset(item) for item in conflict_sets]
    if any(not item for item in conflicts):
        return Diagnosis("UNKNOWN", rationale="An empty conflict set is invalid.")
    if any(not item.issubset(known) for item in conflicts):
        return Diagnosis("UNKNOWN", rationale="A conflict references an unmodeled component.")

    candidates: set[frozenset[str]] = {frozenset()}
    for conflict in conflicts:
        expanded: set[frozenset[str]] = set()
        for candidate in candidates:
            if candidate.intersection(conflict):
                expanded.add(candidate)
            else:
                expanded.update(candidate | {component} for component in conflict)
        minimal: set[frozenset[str]] = set()
        for candidate in sorted(expanded, key=lambda value: (len(value), sorted(value))):
            if not any(existing.issubset(candidate) for existing in minimal):
                minimal.add(candidate)
        candidates = minimal

    labels = tuple(sorted("+".join(sorted(item)) for item in candidates))
    if len(labels) != 1:
        return Diagnosis("AMBIGUOUS", labels, evidence_ids,
                         "Several minimal hitting-set diagnoses satisfy all conflict sets.")
    return Diagnosis("IDENTIFIED", labels, evidence_ids,
                     "One minimal hitting-set diagnosis satisfies all model-derived conflict sets.")


def pinpoint_request_correlation_diagnose(
    requests: list[dict[str, object]] | tuple[dict[str, object], ...],
    *,
    known_components: tuple[str, ...] | list[str],
) -> dict[str, Diagnosis]:
    """Pinpoint-inspired request/component correlation localizer.

    It ranks components by the difference between request failure rates when
    the component is present and absent. This is a transparent association
    baseline inspired by Pinpoint's request tagging and failure/success
    correlation, not a reproduction of its original data-mining engine.
    """
    if not requests:
        return {}
    failed_total = sum(bool(item.get("failed")) for item in requests)
    success_total = len(requests) - failed_total
    if not failed_total or not success_total:
        return {
            str(item.get("request_id", index)): Diagnosis(
                "UNKNOWN", rationale="Both failed and successful request traces are required."
            )
            for index, item in enumerate(requests)
        }

    all_components = set()
    for item in requests:
        raw = item.get("components", ())
        if isinstance(raw, (list, tuple, set)):
            all_components.update(str(value) for value in raw)
    scores: dict[str, float] = {}
    for component in all_components:
        present = [item for item in requests if component in item.get("components", ())]
        absent = [item for item in requests if component not in item.get("components", ())]
        if not present or not absent:
            continue
        present_rate = sum(bool(item.get("failed")) for item in present) / len(present)
        absent_rate = sum(bool(item.get("failed")) for item in absent) / len(absent)
        scores[component] = present_rate - absent_rate

    results: dict[str, Diagnosis] = {}
    known = set(known_components)
    for index, item in enumerate(requests):
        request_id = str(item.get("request_id", index))
        if not bool(item.get("failed")):
            results[request_id] = Diagnosis("IDENTIFIED", ("no_fault",), (),
                                            "The request trace is classified as successful.")
            continue
        local = [str(value) for value in item.get("components", ())]
        local_scores = {key: scores.get(key, 0.0) for key in local}
        if not local_scores:
            results[request_id] = Diagnosis("UNKNOWN", rationale="No component spans in failed request.")
            continue
        best = max(local_scores.values())
        if best <= 0.0:
            results[request_id] = Diagnosis("UNKNOWN", rationale="No component is positively associated with request failure.")
            continue
        winners = tuple(sorted(key for key, value in local_scores.items() if value == best))
        if any(key not in known for key in winners):
            results[request_id] = Diagnosis("UNKNOWN", rationale="Top-ranked component is outside the configured system model.")
        elif len(winners) > 1:
            results[request_id] = Diagnosis("AMBIGUOUS", winners, (),
                                            "Several request components have equal maximum failure association.")
        else:
            results[request_id] = Diagnosis("IDENTIFIED", winners, (),
                                            "One request component has the highest failure association.")
    return results



def pinpoint_batch_diagnose(
    requests: list[dict[str, object]] | tuple[dict[str, object], ...],
    *,
    known_components: tuple[str, ...] | list[str],
) -> Diagnosis:
    """Return one request-batch diagnosis from observed spans and outcomes.

    Components are ranked by the difference in failure rates between requests
    that include and exclude each component. The routine never receives a
    fault label; it uses only request IDs, observed outcomes and span sets.
    """
    if not requests:
        return Diagnosis("UNKNOWN", rationale="No request traces.")
    failed = [item for item in requests if bool(item.get("failed"))]
    successful = [item for item in requests if not bool(item.get("failed"))]
    evidence = tuple(str(item.get("request_id", index))
                     for index, item in enumerate(requests))
    if any("outcome" in item and item.get("outcome") not in {"ok", "bad"} for item in requests):
        return Diagnosis("UNKNOWN", rationale="The request trace contains an outcome outside the configured nominal/anomalous alphabet.")
    if not failed:
        return Diagnosis("IDENTIFIED", ("no_fault",), evidence,
                         "All supplied request traces completed successfully.")
    if not successful:
        return Diagnosis("UNKNOWN", rationale="Both failed and successful control requests are required.")

    all_components: set[str] = set()
    for item in requests:
        raw = item.get("components", ())
        if isinstance(raw, (list, tuple, set)):
            all_components.update(str(value) for value in raw)
    scores: dict[str, float] = {}
    for component in all_components:
        present = [item for item in requests if component in item.get("components", ())]
        absent = [item for item in requests if component not in item.get("components", ())]
        if not present or not absent:
            continue
        rate_present = sum(bool(item.get("failed")) for item in present) / len(present)
        rate_absent = sum(bool(item.get("failed")) for item in absent) / len(absent)
        scores[component] = rate_present - rate_absent

    if not scores:
        return Diagnosis("UNKNOWN", rationale="No component has both present and absent request controls.")
    best = max(scores.values())
    if best <= 0.0:
        return Diagnosis("UNKNOWN", rationale="No component is positively associated with request failure.")
    winners = tuple(sorted(component for component, score in scores.items() if score == best))
    known = set(known_components)
    if any(component not in known for component in winners):
        return Diagnosis("UNKNOWN", rationale="The strongest request-failure association is outside the configured model.")
    if len(winners) > 1:
        return Diagnosis("AMBIGUOUS", winners, evidence,
                         "Several components have equal maximum request-failure association.")
    return Diagnosis("IDENTIFIED", winners, evidence,
                     "One component has the strongest request-failure association.")


def gde_select_discriminating_measurement(
    hypotheses: tuple[FaultHypothesis, ...] | list[FaultHypothesis],
    candidate_causes: tuple[str, ...] | list[str],
    observed_channels: tuple[str, ...] | list[str] = (),
) -> str | None:
    """Choose an unobserved channel that best partitions surviving hypotheses.

    This is the measurement-selection step of a finite-model GDE-inspired
    workflow. It maximizes the number of distinct predicted-value partitions;
    ties are resolved lexicographically for reproducibility. It is not the
    full de Kleer-Williams incremental conflict-directed engine.
    """
    candidates = [item for item in hypotheses
                  if item.cause_id in set(candidate_causes)]
    if len(candidates) < 2:
        return None
    observed = set(observed_channels)
    channels = sorted(set.intersection(*[
        set(item.expected) for item in candidates
    ]) - observed) if candidates else []
    if not channels:
        return None
    ranked = []
    for channel in channels:
        partitions: dict[str, int] = {}
        for hypothesis in candidates:
            value = hypothesis.expected[channel]
            partitions[value] = partitions.get(value, 0) + 1
        ranked.append((len(partitions), -max(partitions.values()), channel))
    best = max(ranked)
    return best[2]
