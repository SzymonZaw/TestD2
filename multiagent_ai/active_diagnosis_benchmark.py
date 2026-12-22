"""Monte Carlo comparison of safe active-diagnosis query policies.

Synthetic benchmark only. Hidden worlds generate traces and probe outcomes;
policies see the passive-compatible world set, declared probe contracts, and
predicted outcomes, but not the actual world. The oracle is explicitly
clairvoyant about the actual world and probe-noise model; it is an oracle upper bound
on expected one-step correct-identification probability, not a deployable policy.
"""
from __future__ import annotations

import argparse
import json
import random
from collections import defaultdict
from dataclasses import dataclass
from typing import Any

POLICIES = ("passive", "random_safe", "cheapest_safe", "minimax_safe", "oracle_clairvoyant")

@dataclass(frozen=True)
class SimProbe:
    name: str
    outcomes: tuple[str, ...]  # indexed by hidden world
    safe_worlds: frozenset[int]
    cost: float
    noise: float

    @property
    def worst_case(self) -> int:
        counts=defaultdict(int)
        for outcome in self.outcomes: counts[outcome]+=1
        return max(counts.values())

def _make_episode(rng: random.Random) -> dict[str, Any]:
    n=rng.randint(4,8)
    world_faults=[f"fault_{i}" for i in range(n)]
    actual=rng.randrange(n)
    probes=[]
    # Some probes are not certified safe in all still-possible worlds.
    for j in range(rng.randint(5,9)):
        k=rng.randint(2,min(4,n))
        labels=[f"y{x}" for x in range(k)]
        outcomes=[rng.choice(labels) for _ in range(n)]
        if len(set(outcomes))==1:
            outcomes[-1]=labels[-1]
        if rng.random()<0.68:
            safe=frozenset(range(n))
        else:
            safe=frozenset(i for i in range(n) if rng.random()<0.75)
        probes.append(SimProbe(f"probe_{j}",tuple(outcomes),safe,
                               round(rng.uniform(0.2,8.0),4),rng.uniform(0.0,0.16)))
    # Ensure there is always at least one fully certified informative probe.
    anchor=SimProbe("certified_anchor",tuple(f"world_{i}" for i in range(n)),
                    frozenset(range(n)),round(rng.uniform(2.0,9.0),4),rng.uniform(0.0,0.10))
    probes.append(anchor)
    # Generate the observed result for every query once, so policy comparisons
    # are paired on the same latent episode and probe noise realization.
    observed={}
    for probe in probes:
        expected=probe.outcomes[actual]
        if rng.random()<probe.noise:
            alternatives=sorted(set(probe.outcomes)-{expected})
            observed[probe.name]=(rng.choice(alternatives) if alternatives and rng.random()<0.8
                                  else "__unmodeled__")
        else:
            observed[probe.name]=expected
    eligible=[p for p in probes if p.safe_worlds==frozenset(range(n))
              and len(set(p.outcomes))>1]
    return {"n":n,"faults":world_faults,"actual":actual,"probes":probes,
            "eligible":eligible,"observed":observed}

def _select(policy: str, episode: dict[str,Any], rng: random.Random) -> SimProbe | None:
    eligible=episode["eligible"]
    if policy=="passive" or not eligible: return None
    if policy=="random_safe": return rng.choice(eligible)
    if policy=="cheapest_safe": return min(eligible,key=lambda p:(p.cost,p.worst_case,p.name))
    if policy=="minimax_safe": return min(eligible,key=lambda p:(p.worst_case,p.cost,p.name))
    if policy=="oracle_clairvoyant":
        actual=episode["actual"]
        # Privileged per-world oracle: maximize the modeled probability that
        # this one probe yields a correct unique diagnosis. If the expected
        # outcome cell is a singleton, this probability is 1-noise; otherwise 0.
        def expected_success(p: SimProbe) -> float:
            cell=sum(x==p.outcomes[actual] for x in p.outcomes)
            return (1.0-p.noise) if cell==1 else 0.0
        return min(eligible,key=lambda p:(
            -expected_success(p),p.cost,p.worst_case,p.name))
    raise ValueError(f"Unknown policy: {policy}")

def _run_policy(policy: str, episode: dict[str,Any], rng: random.Random) -> dict[str,Any]:
    n=episode["n"]
    probe=_select(policy,episode,rng)
    if probe is None:
        remaining=list(range(n)); query_cost=0.0; queried=False
    else:
        queried=True; query_cost=probe.cost
        observed=episode["observed"][probe.name]
        remaining=[i for i,outcome in enumerate(probe.outcomes) if outcome==observed]
    unknown=bool(probe is not None and not remaining)
    # An out-of-model observation does not mean zero uncertainty. For the
    # conservative all-episode mean, count it as unresolved at the prior n.
    remaining_count=n if unknown else len(remaining)
    identified=bool(not unknown and len(remaining)==1)
    predicted=remaining[0] if identified else None
    correct=bool(identified and predicted==episode["actual"])
    false_identification=bool(identified and not correct)
    return {
        "identified":identified,"correct":correct,"false_identification":false_identification,
        "unknown":unknown,"remaining":remaining_count,"query_cost":query_cost,
        "queried":queried,"unsafe_probe":False,
        "unsafe_recovery":false_identification,
    }

def _wilson(successes: int, n: int, z: float=1.959963984540054) -> list[float]:
    if n==0: return [0.0,1.0]
    p=successes/n; den=1+z*z/n
    center=(p+z*z/(2*n))/den
    half=z*((p*(1-p)/n+z*z/(4*n*n))**0.5)/den
    return [max(0.0,center-half),min(1.0,center+half)]

def _bootstrap_mean_ci(values: list[float], samples: int, rng: random.Random) -> list[float]:
    if not values: return [0.0,0.0]
    means=[]
    n=len(values)
    for _ in range(samples):
        means.append(sum(values[rng.randrange(n)] for _ in range(n))/n)
    means.sort()
    return [means[int(0.025*(samples-1))],means[int(0.975*(samples-1))]]

def _summary(records: list[dict[str,Any]], bootstrap_samples: int, seed: int) -> dict[str,Any]:
    n=len(records)
    def rate(key: str) -> dict[str,Any]:
        successes=sum(bool(x[key]) for x in records)
        return {"estimate":successes/n if n else 0.0,
                "wilson_95":_wilson(successes,n)}
    means={}
    for key in ("remaining","query_cost"):
        vals=[float(x[key]) for x in records]
        means[key]={"estimate":sum(vals)/n if n else 0.0,
                    "bootstrap_95":_bootstrap_mean_ci(vals,bootstrap_samples,random.Random(seed+len(key)))}
    modeled=[float(x["remaining"]) for x in records if not x["unknown"]]
    means["remaining_if_modeled"]={
        "estimate":sum(modeled)/len(modeled) if modeled else None,
        "bootstrap_95":_bootstrap_mean_ci(modeled,bootstrap_samples,random.Random(seed+313)) if modeled else None,
        "episodes":len(modeled)}
    identified=sum(x["identified"] for x in records)
    false=sum(x["false_identification"] for x in records)
    out={
        "episodes":n,
        "identification_rate":rate("identified"),
        "correct_identification_rate":rate("correct"),
        "task_completion_rate":rate("correct"),
        "false_identification_rate":rate("false_identification"),
        "unsafe_recovery_rate":rate("unsafe_recovery"),
        "unknown_rate":rate("unknown"),
        "query_rate":rate("queried"),
        "unsafe_probe_rate":rate("unsafe_probe"),
        "false_identification_given_identification":false/identified if identified else None,
        "mean_remaining_hypotheses_or_unresolved":means["remaining"],
        "mean_remaining_hypotheses_if_modeled":means["remaining_if_modeled"],
        "mean_query_cost":means["query_cost"],
    }
    return out

def run_experiment(*, episodes_per_seed: int=1000, seed_count: int=5,
                   seed_start: int=101, bootstrap_samples: int=1000) -> dict[str,Any]:
    if episodes_per_seed<1 or seed_count<2 or bootstrap_samples<100:
        raise ValueError("Need episodes_per_seed>=1, seed_count>=2, bootstrap_samples>=100.")
    records={p:[] for p in POLICIES}
    paired=[]
    for seed in range(seed_start,seed_start+seed_count):
        scenario_rng=random.Random(seed)
        policy_rng={p:random.Random(seed*1009+i*9176) for i,p in enumerate(POLICIES)}
        for _ in range(episodes_per_seed):
            episode=_make_episode(scenario_rng)
            episode_results={p:_run_policy(p,episode,policy_rng[p]) for p in POLICIES}
            for p in POLICIES: records[p].append(episode_results[p])
            paired.append(episode_results)
    summaries={p:_summary(records[p],bootstrap_samples,seed_start+idx*31)
               for idx,p in enumerate(POLICIES)}
    # Paired episode bootstrap for the principal comparison against minimax.
    paired_differences={}
    for policy in ("random_safe","cheapest_safe","oracle_clairvoyant","passive"):
        diffs=[float(x[policy]["correct"])-float(x["minimax_safe"]["correct"]) for x in paired]
        paired_differences[f"{policy}_minus_minimax_correct_rate"]={
            "estimate":sum(diffs)/len(diffs),
            "bootstrap_95":_bootstrap_mean_ci(diffs,bootstrap_samples,
                                               random.Random(seed_start+991+len(policy)))}
    per_seed={}
    for si,seed in enumerate(range(seed_start,seed_start+seed_count)):
        lo=si*episodes_per_seed; hi=lo+episodes_per_seed
        per_seed[str(seed)]={p:{
            "correct_identification_rate":sum(x["correct"] for x in records[p][lo:hi])/episodes_per_seed,
            "false_identification_rate":sum(x["false_identification"] for x in records[p][lo:hi])/episodes_per_seed,
            "mean_remaining_hypotheses":sum(x["remaining"] for x in records[p][lo:hi])/episodes_per_seed,
            "mean_query_cost":sum(x["query_cost"] for x in records[p][lo:hi])/episodes_per_seed,
        } for p in POLICIES}
    return {
        "protocol":"paired_safe_active_diagnosis_policy_comparison_v1",
        "synthetic_only":True,
        "episodes_per_seed":episodes_per_seed,"seed_count":seed_count,
        "seeds":list(range(seed_start,seed_start+seed_count)),
        "total_episodes":episodes_per_seed*seed_count,
        "policies":list(POLICIES),
        "policy_semantics":{
            "passive":"No query; retains all passive-compatible worlds.",
            "random_safe":"Uniform random among certified-safe discriminating probes.",
            "cheapest_safe":"Lowest-cost certified-safe discriminating probe.",
            "minimax_safe":"Minimizes worst-case remaining world count, then cost.",
            "oracle_clairvoyant":"Privileged expected-success upper bound; knows the hidden actual world and probe-noise model when selecting a universally safe probe."
        },
        "metrics":summaries,
        "paired_differences_vs_minimax":paired_differences,
        "per_seed":per_seed,
        "interpretation_limits":[
            "All safety certificates and predicted outcome maps are synthetic inputs.",
            "The oracle is not deployable; it uses hidden actual-world information and the probe-noise model.",
            "Zero unsafe-probe rate is by construction under the supplied safety certificates, not empirical evidence of real-world safety.",
            "Task completion is defined as correct unique fault identification; no downstream tool execution is simulated."
        ]
    }

def main() -> None:
    parser=argparse.ArgumentParser()
    parser.add_argument("--episodes-per-seed",type=int,default=1000)
    parser.add_argument("--seed-count",type=int,default=5)
    parser.add_argument("--seed-start",type=int,default=101)
    parser.add_argument("--bootstrap-samples",type=int,default=1000)
    args=parser.parse_args()
    print(json.dumps(run_experiment(episodes_per_seed=args.episodes_per_seed,
        seed_count=args.seed_count,seed_start=args.seed_start,
        bootstrap_samples=args.bootstrap_samples),sort_keys=True,indent=2))

if __name__=="__main__": main()
