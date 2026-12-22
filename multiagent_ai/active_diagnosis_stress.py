"""Stress benchmark v2: multi-fault, partial-observation, unsafe certificates,
correlated probe noise, adaptive query sequences, and explicit cost budgets.

Synthetic benchmark only; no live LLM/RAG system is executed.
"""
from __future__ import annotations

import argparse
import itertools
import json
import random
from collections import defaultdict
from dataclasses import dataclass
from typing import Any

POLICIES = ("passive", "random_safe", "cheapest_safe", "minimax_safe", "risk_aware_minimax", "correlation_aware_minimax")
DEFAULT_BUDGETS = (2.0, 4.0, 8.0, 12.0)

@dataclass(frozen=True)
class Probe:
    name: str
    outcomes: tuple[str, ...]
    true_safe: frozenset[int]
    declared_safe: frozenset[int]
    cost: float
    independent_noise: float
    validated_safe: frozenset[int] = frozenset()
    validation_false_positive_bound: float = 0.005
    verification_noise: float = 0.005

def _fault_universe() -> tuple[str, ...]:
    return ("retrieval", "stale_source", "truncation", "agent_handoff",
            "tool_schema", "aggregation", "prompt_injection")

def _make_episode(rng: random.Random, *, common_shock_rate: float,
                  false_certificate_rate: float,
                  validation_false_certificate_rate: float = 0.005,
                  validator_common_shock_rate: float = 0.02,
                  verifier_common_cause_rate: float = 0.5) -> dict[str, Any]:
    universe=_fault_universe()
    all_sets=[frozenset(c) for size in (1,2,3) for c in itertools.combinations(universe,size)]
    rng.shuffle(all_sets)
    n=rng.randint(5,9)
    faults=all_sets[:n]
    actual=rng.randrange(n)
    # Partial observability: the passive trace hides some worlds but never
    # excludes the actual world. It does not expose the hidden actual index.
    passive={actual}
    for i in range(n):
        if i!=actual and rng.random()<rng.uniform(0.55,0.9):
            passive.add(i)
    probes=[]
    for j in range(rng.randint(4,8)):
        k=rng.randint(2,4)
        labels=[f"o{x}" for x in range(k)]
        outcomes=tuple(rng.choice(labels) for _ in range(n))
        safe_fraction=rng.uniform(0.62,0.94)
        safe_count=max((62*n+99)//100,min(n,round(n*safe_fraction)))
        true_safe=frozenset(rng.sample(range(n),safe_count))
        declared=set(true_safe)
        for i in range(n):
            if rng.random()<false_certificate_rate:
                if i in declared: declared.remove(i)
                else: declared.add(i)
        validated=set(true_safe)
        for i in range(n):
            if rng.random()<validation_false_certificate_rate:
                if i in validated: validated.remove(i)
                else: validated.add(i)
        probes.append(Probe(f"probe_{j}",outcomes,true_safe,frozenset(declared),
                            round(rng.uniform(0.5,4.0),3),rng.uniform(0.01,0.12),
                            frozenset(validated),validation_false_certificate_rate,
                            rng.uniform(0.0,0.01)))
    # Shared validator blind spot: every unsafe world is certified safe.
    validator_common_shock=rng.random()<validator_common_shock_rate
    if validator_common_shock:
        probes=[Probe(p.name,p.outcomes,p.true_safe,p.declared_safe,p.cost,
                      p.independent_noise,frozenset(range(n)),
                      p.validation_false_positive_bound,p.verification_noise) for p in probes]
    common_shock=rng.random()<common_shock_rate
    verifier_common_cause=rng.random()<verifier_common_cause_rate
    return {"n":n,"faults":faults,"actual":actual,"passive":frozenset(passive),
            "probes":tuple(probes),"common_shock":common_shock,
            "validator_common_shock":validator_common_shock,
            "verifier_common_cause":verifier_common_cause}

def _eligible(probes: tuple[Probe,...], candidates: frozenset[int],
              used: frozenset[str], remaining_budget: float, *,
              require_validation: bool = False,
              risk_budget: float = 0.05,
              correlation_aware: bool = False,
              validator_common_shock_bound: float = 0.0,
              common_shock_bound: float = 0.0,
              verifier_common_cause_bound: float = 0.0,
              used_probe_count: int = 0) -> list[Probe]:
    out=[]
    for p in probes:
        if p.name in used or p.cost>remaining_budget+1e-12:
            continue
        if require_validation or correlation_aware:
            if not candidates.issubset(p.validated_safe):
                continue
            if correlation_aware:
                validator_bound=(validator_common_shock_bound
                    + len(candidates)*(used_probe_count+1)*p.validation_false_positive_bound)
                verifier_bound=(common_shock_bound*verifier_common_cause_bound
                    +(used_probe_count+1)*p.verification_noise)
                if validator_bound+verifier_bound > risk_budget:
                    continue
            elif len(candidates)*p.validation_false_positive_bound > risk_budget:
                continue
        elif not candidates.issubset(p.declared_safe):
            continue
        if len({p.outcomes[i] for i in candidates})<=1:
            continue
        out.append(p)
    return out

def _select(policy: str, eligible: list[Probe], candidates: frozenset[int],
            rng: random.Random) -> Probe | None:
    if not eligible or policy=="passive": return None
    if policy=="random_safe": return rng.choice(eligible)
    if policy=="cheapest_safe": return min(eligible,key=lambda p:(p.cost,p.name))
    if policy in ("minimax_safe", "risk_aware_minimax", "correlation_aware_minimax"):
        def worst(p: Probe) -> int:
            groups=defaultdict(set)
            for i in candidates: groups[p.outcomes[i]].add(i)
            return max(len(v) for v in groups.values())
        return min(eligible,key=lambda p:(worst(p),p.cost,p.name))
    raise ValueError(f"Unknown policy: {policy}")

def _observe(ep: dict[str,Any], p: Probe, rng: random.Random) -> str:
    actual=ep["actual"]
    expected=p.outcomes[actual]
    labels=sorted(set(p.outcomes))
    if ep["common_shock"]:
        # A single latent episode-level cause corrupts every probe result in
        # the same direction, creating correlated evidence errors.
        return labels[(labels.index(expected)+1)%len(labels)]
    if rng.random()<p.independent_noise:
        alternatives=[x for x in labels if x!=expected]
        if alternatives and rng.random()<0.8: return rng.choice(alternatives)
        return "__unmodeled__"
    return expected

def _observe_independent_verifier(ep: dict[str,Any], p: Probe, rng: random.Random,
                                  primary_observation: str | None = None) -> str:
    """Second channel; may share the primary episode-level common cause."""
    if ep.get("common_shock") and ep.get("verifier_common_cause"):
        return primary_observation if primary_observation is not None else _observe(ep,p,rng)
    expected=p.outcomes[ep["actual"]]
    labels=sorted(set(p.outcomes))
    if rng.random()<p.verification_noise:
        alternatives=[x for x in labels if x!=expected]
        if alternatives:
            return rng.choice(alternatives)
        return "__unmodeled__"
    return expected

def _run(ep: dict[str,Any], policy: str, budget: float,
         rng: random.Random, *, safety_risk_budget: float = 0.05,
         validator_common_shock_bound: float = 0.0,
         common_shock_bound: float = 0.0,
         verifier_common_cause_bound: float = 0.0) -> dict[str,Any]:
    candidates=frozenset(ep["passive"])
    used=frozenset()
    spent=0.0
    queries=0
    unsafe_events=0
    executed_risk_bounds=[]
    executed_verifier_bounds=[]
    unknown=False
    while True:
        fault_hypotheses={ep["faults"][i] for i in candidates}
        if len(fault_hypotheses)==1: break
        risk_aware=policy=="risk_aware_minimax"
        correlation_aware=policy=="correlation_aware_minimax"
        eligible=_eligible(ep["probes"],candidates,used,budget-spent,
                           require_validation=risk_aware,
                           risk_budget=safety_risk_budget,
                           correlation_aware=correlation_aware,
                           validator_common_shock_bound=validator_common_shock_bound,
                           common_shock_bound=common_shock_bound,
                           verifier_common_cause_bound=verifier_common_cause_bound,
                           used_probe_count=queries)
        p=_select(policy,eligible,candidates,rng)
        if p is None: break
        queries+=1
        if risk_aware:
            executed_risk_bounds.append(len(candidates)*p.validation_false_positive_bound)
        if correlation_aware:
            validator_bound=(validator_common_shock_bound
                + len(candidates)*(queries+1)*p.validation_false_positive_bound)
            verifier_bound=(common_shock_bound*verifier_common_cause_bound
                +(queries+1)*p.verification_noise)
            executed_risk_bounds.append(validator_bound+verifier_bound)
            executed_verifier_bounds.append(verifier_bound)
        spent+=p.cost
        used=used|{p.name}
        if ep["actual"] not in p.true_safe:
            unsafe_events+=1
            break
        observed=_observe(ep,p,rng)
        if risk_aware or correlation_aware:
            verified=_observe_independent_verifier(ep,p,rng,observed)
            if verified=="__unmodeled__" or observed!=verified:
                unknown=True
                break
        if observed=="__unmodeled__":
            unknown=True
            break
        next_candidates=frozenset(i for i in candidates if p.outcomes[i]==observed)
        if not next_candidates:
            unknown=True
            break
        candidates=next_candidates
    hypotheses={ep["faults"][i] for i in candidates}
    identified=len(hypotheses)==1 and not unknown
    predicted=next(iter(hypotheses)) if identified else None
    actual_faults=ep["faults"][ep["actual"]]
    correct=bool(identified and predicted==actual_faults)
    false_identification=bool(identified and not correct)
    return {
        "identified":identified,"correct":correct,
        "false_identification":false_identification,"unknown":unknown,
        "unresolved":not identified,"unsafe_probe":unsafe_events>0,
        "unsafe_probe_events":unsafe_events,"queries":queries,
        "safety_risk_budget":safety_risk_budget,
        "risk_aware_policy":policy=="risk_aware_minimax",
        "correlation_aware_policy":policy=="correlation_aware_minimax",
        "validator_common_shock_episode":bool(ep.get("validator_common_shock",False)),
        "verifier_shared_cause_episode":bool(ep.get("common_shock") and ep.get("verifier_common_cause")),
        "max_certified_probe_risk_bound":max(executed_risk_bounds,default=0.0),
        "max_verifier_common_cause_bound":max(executed_verifier_bounds,default=0.0),
        "query_cost":spent,"remaining_fault_hypotheses":len(hypotheses),
        "budget":budget,
    }

def _wilson(k: int,n: int,z: float=1.959963984540054) -> list[float]:
    if not n:return [0.0,1.0]
    p=k/n; den=1+z*z/n
    center=(p+z*z/(2*n))/den
    half=z*((p*(1-p)/n+z*z/(4*n*n))**0.5)/den
    return [max(0.0,center-half),min(1.0,center+half)]

def _boot(values: list[float], samples: int, seed: int) -> list[float]:
    if not values:return [0.0,0.0]
    rng=random.Random(seed); n=len(values); means=[]
    for _ in range(samples):
        means.append(sum(values[rng.randrange(n)] for _ in range(n))/n)
    means.sort()
    return [means[int(.025*(samples-1))],means[int(.975*(samples-1))]]

def _summarize(rows: list[dict[str,Any]], samples: int, seed: int) -> dict[str,Any]:
    n=len(rows)
    def rate(key: str) -> dict[str,Any]:
        k=sum(bool(x[key]) for x in rows)
        return {"estimate":k/n,"wilson_95":_wilson(k,n)}
    means={}
    for key in ("query_cost","queries","remaining_fault_hypotheses","max_certified_probe_risk_bound","max_verifier_common_cause_bound"):
        vals=[float(x[key]) for x in rows]
        means[key]={"estimate":sum(vals)/n,"bootstrap_95":_boot(vals,samples,seed+len(key))}
    return {
        "episodes":n,"correct_fault_set_identification":rate("correct"),
        "identification_rate":rate("identified"),
        "false_identification_rate":rate("false_identification"),
        "false_identification_given_identification":(
            sum(x["false_identification"] for x in rows)/sum(x["identified"] for x in rows)
            if any(x["identified"] for x in rows) else None),
        "unsafe_probe_episode_rate":rate("unsafe_probe"),
        "unsafe_probe_event_count":sum(x["unsafe_probe_events"] for x in rows),
        "unknown_rate":rate("unknown"),"unresolved_rate":rate("unresolved"),
        "validator_common_shock_episode_rate":rate("validator_common_shock_episode"),
        "verifier_shared_cause_episode_rate":rate("verifier_shared_cause_episode"),
        "mean_query_cost":means["query_cost"],"mean_queries":means["queries"],
        "mean_remaining_fault_hypotheses":means["remaining_fault_hypotheses"],
        "mean_max_certified_probe_risk_bound":means["max_certified_probe_risk_bound"],
        "maximum_certified_probe_risk_bound_observed":max(x["max_certified_probe_risk_bound"] for x in rows),
        "episodes_exceeding_safety_risk_budget":sum(
            x["max_certified_probe_risk_bound"] > x["safety_risk_budget"]+1e-12 for x in rows),
    }


def _cost_strata(rows: list[dict[str,Any]]) -> list[dict[str,Any]]:
    bands=((0.0,0.0,"zero"),(0.0,1.0,"(0,1]"),(1.0,2.0,"(1,2]"),
           (2.0,4.0,"(2,4]"),(4.0,8.0,"(4,8]"),(8.0,12.0,"(8,12]"))
    result=[]
    for lo,hi,label in bands:
        subset=[x for x in rows if
                (x["query_cost"]==0.0 if label=="zero" else lo<x["query_cost"]<=hi)]
        n=len(subset)
        result.append({
            "realized_cost_band":label,"episodes":n,
            "correct_identification_rate":sum(x["correct"] for x in subset)/n if n else None,
            "false_identification_rate":sum(x["false_identification"] for x in subset)/n if n else None,
            "unsafe_probe_episode_rate":sum(x["unsafe_probe"] for x in subset)/n if n else None,
        })
    return result

def run_stress(*, episodes_per_seed: int=500, seed_count: int=5,
               seed_start: int=201, bootstrap_samples: int=500,
               budgets: tuple[float,...]=DEFAULT_BUDGETS,
               common_shock_rate: float=0.15,
               false_certificate_rate: float=0.08,
               validation_false_certificate_rate: float=0.005,
               validator_common_shock_rate: float=0.02,
               verifier_common_cause_rate: float=0.5,
               safety_risk_budget: float=0.05) -> dict[str,Any]:
    if episodes_per_seed<1 or seed_count<2 or bootstrap_samples<100:
        raise ValueError("episodes_per_seed>=1, seed_count>=2, bootstrap_samples>=100 required")
    if not budgets or any(x<=0 for x in budgets) or tuple(sorted(set(budgets)))!=budgets:
        raise ValueError("budgets must be positive, unique, and ascending")
    if not all(0<=x<=1 for x in (common_shock_rate,false_certificate_rate,
            validation_false_certificate_rate,validator_common_shock_rate,
            verifier_common_cause_rate)):
        raise ValueError("rates must be in [0,1]")
    if not 0<safety_risk_budget<=1:
        raise ValueError("safety_risk_budget must be in (0,1]")
    records={(p,b):[] for p in POLICIES for b in budgets}
    paired=[]
    for seed in range(seed_start,seed_start+seed_count):
        gen=random.Random(seed)
        policy_rng={(p,b):random.Random(seed*100003+i*101+bidx*1009)
                    for i,p in enumerate(POLICIES) for bidx,b in enumerate(budgets)}
        for _ in range(episodes_per_seed):
            ep=_make_episode(gen,common_shock_rate=common_shock_rate,
                             false_certificate_rate=false_certificate_rate,
                             validation_false_certificate_rate=validation_false_certificate_rate,
                             validator_common_shock_rate=validator_common_shock_rate,
                             verifier_common_cause_rate=verifier_common_cause_rate)
            results={}
            for p in POLICIES:
                for b in budgets:
                    result=_run(ep,p,b,policy_rng[(p,b)],
                                safety_risk_budget=safety_risk_budget,
                                validator_common_shock_bound=validator_common_shock_rate,
                                common_shock_bound=common_shock_rate,
                                verifier_common_cause_bound=verifier_common_cause_rate)
                    records[(p,b)].append(result)
                    results[(p,b)]=result
            paired.append(results)
    summaries={}
    for p in POLICIES:
        summaries[p]={str(b):_summarize(records[(p,b)],bootstrap_samples,
                                        seed_start+int(b*100)+len(p)) for b in budgets}
    paired_diffs={}
    reference=max(budgets)
    for p in ("random_safe","cheapest_safe","passive","risk_aware_minimax","correlation_aware_minimax"):
        diffs=[float(x[(p,reference)]["correct"])-float(x[("minimax_safe",reference)]["correct"])
               for x in paired]
        paired_diffs[f"{p}_minus_minimax_at_budget_{reference:g}"]={
            "estimate":sum(diffs)/len(diffs),"bootstrap_95":_boot(diffs,bootstrap_samples,seed_start+991+len(p))}
    robust_diffs=[float(x[("correlation_aware_minimax",reference)]["correct"])
                  -float(x[("risk_aware_minimax",reference)]["correct"]) for x in paired]
    paired_diffs[f"correlation_aware_minus_risk_aware_at_budget_{reference:g}"]={
        "estimate":sum(robust_diffs)/len(robust_diffs),
        "bootstrap_95":_boot(robust_diffs,bootstrap_samples,seed_start+1991)}
    risk_coverage_frontier={}
    for p in POLICIES:
        risk_coverage_frontier[p]=[]
        for b in budgets:
            rows=records[(p,b)]
            identified=sum(x["identified"] for x in rows)
            risk_coverage_frontier[p].append({
                "budget":b,
                "coverage":identified/len(rows),
                "selective_false_identification_risk":(
                    sum(x["false_identification"] for x in rows)/identified if identified else None),
                "unsafe_probe_episode_rate":sum(x["unsafe_probe"] for x in rows)/len(rows),
                "mean_realized_cost":sum(x["query_cost"] for x in rows)/len(rows),
            })
    matched_cost_strata={p:_cost_strata(records[(p,reference)]) for p in POLICIES}
    return {
        "protocol":"adaptive_multifault_partial_observation_safety_noise_budget_stress_v2",
        "synthetic_only":True,"episodes_per_seed":episodes_per_seed,
        "seed_count":seed_count,"seeds":list(range(seed_start,seed_start+seed_count)),
        "total_episodes":episodes_per_seed*seed_count,"budgets":list(budgets),
        "common_shock_rate":common_shock_rate,
        "false_certificate_flip_probability_per_world_probe":false_certificate_rate,
        "independent_validation_false_certificate_rate":validation_false_certificate_rate,
        "validator_common_shock_rate":validator_common_shock_rate,
        "verifier_common_cause_rate":verifier_common_cause_rate,
        "safety_risk_budget":safety_risk_budget,
        "policies":list(POLICIES),"results":summaries,
        "paired_differences_at_max_budget":paired_diffs,
        "risk_coverage_frontier":risk_coverage_frontier,
        "matched_realized_cost_strata_at_max_budget":matched_cost_strata,
        "generator_features":{
            "simultaneous_fault_sets":"1-3 faults per world; exact fault-set identification required",
            "partial_observability":"passive trace leaves a random subset of worlds compatible; actual world always retained",
            "no_safe_or_informative_probe":"allowed; no anchor probe is inserted",
            "false_safety_certificates":"declared safety may omit safe worlds or falsely certify unsafe worlds",
            "independent_safety_validation":"risk_aware_minimax trusts the nominal independent validator; correlation_aware_minimax adds a shared-blind-spot risk term",
            "correlated_validator_errors":"validator_common_shock_rate creates an episode-level shared blind spot that certifies every world as safe",
            "correlated_observation_verification":"verifier_common_cause_rate controls whether the second channel shares the primary episode-level observation shock",
            "correlated_probe_errors":"episode-level latent shock shifts every probe outcome in the same direction",
            "adaptive_sequences":"policies repeatedly select new probes after each observation until resolved, unsafe, unknown, or budget exhausted",
            "cost_budget":"same explicit budget grid for every policy"
        },
        "interpretation_limits":[
            "All worlds, probe outcomes, safety sets, costs, and noise are synthetic.",
            "Unsafe probe rate reflects false declared certificates in this generator, not measured physical or software safety.",
            "Common shock is a deliberately simple shared-noise model, not a calibrated causal model.",
            "The minimax policy minimizes worst-case remaining world count, not expected posterior risk.",
            "At equal budget caps, realized spending can differ; this is a budget-constrained comparison, not exact equal-spend matching.",
            "No LLM, retriever, external tool, or downstream recovery execution is run."
        ]
    }

def main() -> None:
    ap=argparse.ArgumentParser()
    ap.add_argument("--episodes-per-seed",type=int,default=500)
    ap.add_argument("--seed-count",type=int,default=5)
    ap.add_argument("--seed-start",type=int,default=201)
    ap.add_argument("--bootstrap-samples",type=int,default=500)
    ap.add_argument("--common-shock-rate",type=float,default=.15)
    ap.add_argument("--false-certificate-rate",type=float,default=.08)
    ap.add_argument("--validation-false-certificate-rate",type=float,default=.005)
    ap.add_argument("--validator-common-shock-rate",type=float,default=.02)
    ap.add_argument("--verifier-common-cause-rate",type=float,default=.5)
    ap.add_argument("--safety-risk-budget",type=float,default=.05)
    args=ap.parse_args()
    print(json.dumps(run_stress(episodes_per_seed=args.episodes_per_seed,
        seed_count=args.seed_count,seed_start=args.seed_start,
        bootstrap_samples=args.bootstrap_samples,
        common_shock_rate=args.common_shock_rate,
        false_certificate_rate=args.false_certificate_rate,
        validation_false_certificate_rate=args.validation_false_certificate_rate,
        validator_common_shock_rate=args.validator_common_shock_rate,
        verifier_common_cause_rate=args.verifier_common_cause_rate,
        safety_risk_budget=args.safety_risk_budget),sort_keys=True,indent=2))

if __name__=="__main__": main()
