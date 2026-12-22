"""Finite hypothesis-set diagnosis under unknown evidence dependence.

This model never infers independence from distinct source identifiers. Hidden
common-cause structures are represented as competing worlds. Diagnosis and
action selection are relative to an explicitly declared finite hypothesis set.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Iterable

@dataclass(frozen=True)
class World:
    world_id: str
    fault_set: frozenset[str]
    terminal_state: str
    observation: tuple[str, ...]
    trusted: bool
    # Evidence ancestry is observable metadata; latent cause is hidden.
    source_roots: tuple[str, ...]
    latent_cause: str | None
    safe_actions: frozenset[str]

@dataclass(frozen=True)
class Diagnosis:
    status: str
    compatible_worlds: tuple[str, ...]
    possible_fault_sets: tuple[tuple[str, ...], ...]
    possible_dependency_classes: tuple[str, ...]
    rationale: str

@dataclass(frozen=True)
class Decision:
    status: str
    robust_actions: tuple[str, ...]
    compatible_worlds: tuple[str, ...]
    rationale: str

class HypothesisSetModel:
    """Explicit finite worlds plus a declared completeness/trust contract."""
    def __init__(self, worlds: Iterable[World], *, complete: bool):
        self.worlds=tuple(worlds)
        self.complete=bool(complete)
        if not self.worlds: raise ValueError("At least one world is required.")
        ids=[w.world_id for w in self.worlds]
        if len(set(ids))!=len(ids): raise ValueError("world_id values must be unique.")
        for w in self.worlds:
            if not w.world_id or not w.terminal_state: raise ValueError("World identifiers and states must be non-empty.")

    @staticmethod
    def _dependency_class(world: World) -> str:
        # Distinct roots do not imply independence. A hidden common cause is a
        # separate latent hypothesis, even if the visible roots are disjoint.
        return "latent_common_cause" if world.latent_cause is not None else "no_modeled_common_cause"

    def compatible(self, observation: tuple[str, ...], *, trusted: bool=True) -> tuple[World,...]:
        if not trusted: return ()
        return tuple(w for w in self.worlds if w.trusted and w.observation==observation)

    def diagnose(self, observation: tuple[str,...], *, trusted: bool=True) -> Diagnosis:
        if not trusted:
            return Diagnosis("UNKNOWN",(),(),(),"Observation or provenance attestation is untrusted.")
        compatible=self.compatible(observation,trusted=trusted)
        if not compatible:
            return Diagnosis("UNKNOWN",(),(),(),"No modeled world matches; possible out-of-model behavior.")
        faults=tuple(sorted({tuple(sorted(w.fault_set)) for w in compatible}))
        deps=tuple(sorted({self._dependency_class(w) for w in compatible}))
        if not self.complete:
            return Diagnosis("UNKNOWN",tuple(w.world_id for w in compatible),faults,deps,
                "The hypothesis set is declared incomplete; unmodeled worlds cannot be excluded.")
        status="IDENTIFIED" if len(faults)==1 else "AMBIGUOUS"
        why=("All compatible worlds share one fault set." if status=="IDENTIFIED"
             else "Multiple fault sets remain observationally compatible.")
        return Diagnosis(status,tuple(w.world_id for w in compatible),faults,deps,why)

    def decide(self, observation: tuple[str,...], *, trusted: bool=True) -> Decision:
        if not trusted:
            return Decision("UNKNOWN",(),(),"Untrusted observation: no action is certified.")
        compatible=self.compatible(observation,trusted=trusted)
        if not compatible:
            return Decision("UNKNOWN",(),(),"No compatible modeled world; no action is certified.")
        if not self.complete:
            return Decision("UNKNOWN",tuple(sorted(set.intersection(*(set(w.safe_actions) for w in compatible)))),
                tuple(w.world_id for w in compatible),
                "Incomplete hypothesis set: action safety cannot be certified against omitted worlds.")
        common=set(compatible[0].safe_actions)
        for w in compatible[1:]: common.intersection_update(w.safe_actions)
        actions=tuple(sorted(common))
        return Decision("CERTIFIED" if actions else "NO_COMMON_SAFE_ACTION",actions,
            tuple(w.world_id for w in compatible),
            "Actions are safe in every compatible world." if actions else
            "No action is safe in every compatible world; HOLD is not presumed safe.")

def example_model(*, complete=True) -> HypothesisSetModel:
    obs=("answer=42","trace=partial")
    return HypothesisSetModel((
        World("independent-source-errors",frozenset({"retrieval_fault"}),"s1",obs,True,
              ("doc-A-v1","doc-B-v1"),None,frozenset({"refetch-A","refetch-B"})),
        World("latent-shared-provider",frozenset({"provider_fault"}),"s2",obs,True,
              ("doc-A-v1","doc-B-v1"),"provider-outage",frozenset({"refetch-A"})),
        World("shared-source-version",frozenset({"source_version_fault"}),"s3",obs,True,
              ("doc-A-v1","doc-B-v1"),None,frozenset({"refetch-B"})),
    ),complete=complete)

def exhaustive_validate(model: HypothesisSetModel) -> dict:
    """Check soundness and robust action safety for every observation class."""
    observations=sorted({w.observation for w in model.worlds if w.trusted})
    checked=0
    for obs in observations:
        compatible=model.compatible(obs)
        decision=model.decide(obs)
        for w in compatible:
            if not set(decision.robust_actions).issubset(w.safe_actions):
                return {"passed":False,"observations_checked":checked,"failure":"unsafe robust action"}
        diagnosis=model.diagnose(obs)
        actual={tuple(sorted(w.fault_set)) for w in compatible}
        if diagnosis.status=="IDENTIFIED" and len(actual)!=1:
            return {"passed":False,"observations_checked":checked,"failure":"false identification"}
        if diagnosis.status=="AMBIGUOUS" and len(actual)<2:
            return {"passed":False,"observations_checked":checked,"failure":"false ambiguity"}
        checked+=1
    return {"passed":True,"observations_checked":checked,"worlds_checked":len(model.worlds)}

def main():
    model=example_model()
    obs=("answer=42","trace=partial")
    print({"diagnosis":model.diagnose(obs),"decision":model.decide(obs),
           "validation":exhaustive_validate(model)})

if __name__=="__main__": main()
