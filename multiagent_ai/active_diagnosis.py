"""Safe active diagnosis by selecting observations that separate worlds.

The planner uses no hidden-world probabilities. It selects only probes certified
safe in every currently compatible world, then minimizes worst-case partition
size (ties: probe cost, name). Probe outcomes are model predictions; actual
outcomes must be checked against trusted runtime telemetry.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Iterable
from .hypothesis_set_safety import HypothesisSetModel, World

@dataclass(frozen=True)
class Probe:
    name: str
    outcomes: tuple[tuple[str, str], ...]  # (world_id, predicted outcome)
    safe_worlds: frozenset[str]
    cost: float = 1.0

    def outcome_for(self, world_id: str) -> str | None:
        return dict(self.outcomes).get(world_id)

@dataclass(frozen=True)
class ProbePlan:
    status: str
    probe_name: str | None
    worst_case_remaining: int
    partitions: tuple[tuple[str, tuple[str, ...]], ...]
    rationale: str

def plan_safe_probe(model: HypothesisSetModel, observation: tuple[str, ...],
                    probes: Iterable[Probe], *, trusted: bool = True) -> ProbePlan:
    """Choose a universally safe probe with best worst-case discrimination."""
    if not trusted:
        return ProbePlan("UNKNOWN",None,0,(),"Current observation is untrusted.")
    compatible=model.compatible(observation,trusted=True)
    if not compatible:
        return ProbePlan("UNKNOWN",None,0,(),"No compatible worlds.")
    if not model.complete:
        return ProbePlan("UNKNOWN",None,len(compatible),(),
            "Cannot certify probe safety against omitted worlds.")
    ids={w.world_id for w in compatible}
    candidates=[]
    for probe in probes:
        if not probe.name or probe.cost < 0: raise ValueError("Probe name and non-negative cost required.")
        if not ids.issubset(probe.safe_worlds):
            continue
        predicted={world_id:probe.outcome_for(world_id) for world_id in ids}
        if any(value is None for value in predicted.values()):
            continue
        groups={}
        for world_id,value in predicted.items():
            groups.setdefault(value,[]).append(world_id)
        partitions=tuple(sorted((outcome,tuple(sorted(group))) for outcome,group in groups.items()))
        worst=max(len(group) for _,group in partitions)
        # A probe that does not split any world cannot improve diagnosis.
        if worst==len(ids):
            continue
        candidates.append((worst,probe.cost,probe.name,partitions))
    if not candidates:
        return ProbePlan("NO_SAFE_DISCRIMINATING_PROBE",None,len(ids),(),
            "No modeled probe is both safe in every compatible world and discriminating.")
    worst,cost,name,partitions=min(candidates,key=lambda x:(x[0],x[1],x[2]))
    return ProbePlan("PROBE_AVAILABLE",name,worst,partitions,
        f"Probe is safe in all {len(ids)} compatible worlds; worst-case remaining set is {worst}. Cost={cost:g}.")

def resolve_probe_outcome(model: HypothesisSetModel, observation: tuple[str,...],
                          probe: Probe, actual_outcome: str, *, trusted: bool=True) -> dict:
    """Update diagnosis using a trusted observed probe outcome."""
    if not trusted:
        return {"status":"UNKNOWN","worlds":(),"rationale":"Probe result is untrusted."}
    compatible=model.compatible(observation,trusted=True)
    if not model.complete:
        return {"status":"UNKNOWN","worlds":(),"rationale":"Hypothesis set is incomplete."}
    ids={w.world_id for w in compatible}
    if not ids.issubset(probe.safe_worlds):
        return {"status":"UNSAFE_PROBE","worlds":(),"rationale":"Probe was not certified safe in all compatible worlds."}
    mapping=dict(probe.outcomes)
    if any(wid not in mapping for wid in ids):
        return {"status":"UNKNOWN","worlds":(),"rationale":"Probe outcome model is incomplete."}
    remaining=tuple(sorted(wid for wid in ids if mapping[wid]==actual_outcome))
    if not remaining:
        return {"status":"UNKNOWN","worlds":(),"rationale":"Observed result matches no modeled world; model misspecification suspected."}
    worlds=[w for w in compatible if w.world_id in remaining]
    fault_sets={tuple(sorted(w.fault_set)) for w in worlds}
    status="IDENTIFIED" if len(fault_sets)==1 else "AMBIGUOUS"
    return {"status":status,"worlds":remaining,
        "possible_fault_sets":tuple(sorted(fault_sets)),
        "rationale":"Diagnosis refined by trusted active observation."}

def example_probes() -> tuple[Probe,...]:
    return (
        Probe("verify_source_version",(
            ("independent-source-errors","versions-match"),
            ("latent-shared-provider","provider-version-mismatch"),
            ("shared-source-version","versions-match"),
        ),frozenset({"independent-source-errors","latent-shared-provider","shared-source-version"}),1.0),
        Probe("independent_provider_health_check",(
            ("independent-source-errors","healthy"),
            ("latent-shared-provider","degraded"),
            ("shared-source-version","healthy"),
        ),frozenset({"independent-source-errors","shared-source-version"}),0.5),
        Probe("inspect_signed_retrieval_receipts",(
            ("independent-source-errors","receipt-a"),
            ("latent-shared-provider","receipt-provider"),
            ("shared-source-version","receipt-b"),
        ),frozenset({"independent-source-errors","latent-shared-provider","shared-source-version"}),2.0),
    )
