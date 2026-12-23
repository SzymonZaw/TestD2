"""M17.8: Bayesian diagnosis with correlated provenance and intervention channels."""
from __future__ import annotations
from dataclasses import dataclass
from itertools import combinations, product
import random
from typing import Sequence

N_CAUSES, N_FAILURES = 2, 3
PROP_EDGES = tuple((s,t) for s in range(N_FAILURES) for t in range(s+1,N_FAILURES))
PROVENANCE_EDGES = ((0,0),(1,1),(0,2))
N_QUERIES = N_CAUSES + len(PROP_EDGES)
N_STRUCTURAL_EDGES = N_CAUSES*N_FAILURES + len(PROP_EDGES)
P_COMMON_REPORT_FLIP, P_INDIVIDUAL_REPORT_FLIP, P_REPORT_MISSING = .18, .025, .08
P_GOOD_BATCH, P_SUCCESS_GOOD, P_SUCCESS_BAD = .72, .94, .22
CONFIDENCE_THRESHOLD, DEFAULT_BUDGET = .95, 2
QUERY_COSTS = (1.0,)*N_QUERIES
REPORT_MARGINAL_FLIP = P_COMMON_REPORT_FLIP*(1-P_INDIVIDUAL_REPORT_FLIP)+(1-P_COMMON_REPORT_FLIP)*P_INDIVIDUAL_REPORT_FLIP
INTERVENTION_MARGINAL_SUCCESS = P_GOOD_BATCH*P_SUCCESS_GOOD+(1-P_GOOD_BATCH)*P_SUCCESS_BAD

@dataclass(frozen=True)
class World:
    direct_masks: tuple[int,...]
    propagation_mask: int
    features: tuple[int,...]
    baseline: int
    intervention_outputs: tuple[int,...]
    provenance: tuple[int,...]

@dataclass(frozen=True)
class Observation:
    baseline: int
    provenance: tuple[int,int,int]

@dataclass(frozen=True)
class Diagnosis:
    status: str
    posterior: tuple[float,...]
    edge_status: tuple[str,...]
    ambiguous_edges: int
    decided_edges: int
    wrong_decisions: int

def closure(direct_masks: Sequence[int], propagation_mask: int, disabled_cause=None, blocked_edge=None):
    active=0
    for cause,footprint in enumerate(direct_masks):
        if cause != disabled_cause: active |= footprint
    for ei,(source,target) in enumerate(PROP_EDGES):
        if ei != blocked_edge and ((propagation_mask>>ei)&1) and ((active>>source)&1):
            active |= 1<<target
    return active

def build_worlds():
    result=[]
    for direct_masks in product(range(1,1<<N_FAILURES),repeat=N_CAUSES):
        for propagation_mask in range(1<<len(PROP_EDGES)):
            features=tuple((direct_masks[c]>>b)&1 for c in range(N_CAUSES) for b in range(N_FAILURES))+tuple((propagation_mask>>e)&1 for e in range(len(PROP_EDGES)))
            baseline=closure(direct_masks,propagation_mask)
            interventions=tuple([closure(direct_masks,propagation_mask,disabled_cause=c) for c in range(N_CAUSES)]+[closure(direct_masks,propagation_mask,blocked_edge=e) for e in range(len(PROP_EDGES))])
            provenance=tuple((direct_masks[c]>>b)&1 for c,b in PROVENANCE_EDGES)
            result.append(World(tuple(direct_masks),propagation_mask,features,baseline,interventions,provenance))
    return tuple(result)

WORLDS=build_worlds()

def simulate_observation(world,rng):
    common=int(rng.random()<P_COMMON_REPORT_FLIP)
    reports=[]
    for truth in world.provenance:
        if rng.random()<P_REPORT_MISSING: reports.append(-1)
        else: reports.append(truth^common^int(rng.random()<P_INDIVIDUAL_REPORT_FLIP))
    return Observation(world.baseline,tuple(reports))

def simulate_intervention_batch(world,rng):
    good=rng.random()<P_GOOD_BATCH
    success=P_SUCCESS_GOOD if good else P_SUCCESS_BAD
    return tuple(ideal if rng.random()<success else world.baseline for ideal in world.intervention_outputs)

def report_likelihood(world,observation,joint=True):
    if world.baseline != observation.baseline: return 0.0
    known=[(i,v) for i,v in enumerate(observation.provenance) if v!=-1]
    if not known: return 1.0
    if joint:
        total=0.0
        for common,prob in ((0,1-P_COMMON_REPORT_FLIP),(1,P_COMMON_REPORT_FLIP)):
            likelihood=prob
            for i,reported in known:
                expected=world.provenance[i]^common
                likelihood *= 1-P_INDIVIDUAL_REPORT_FLIP if reported==expected else P_INDIVIDUAL_REPORT_FLIP
            total+=likelihood
        return total
    likelihood=1.0
    for i,reported in known:
        likelihood *= 1-REPORT_MARGINAL_FLIP if reported==world.provenance[i] else REPORT_MARGINAL_FLIP
    return likelihood

def intervention_likelihood(world,queries,outcomes,joint=True):
    if len(queries)!=len(outcomes): raise ValueError("queries and outcomes length mismatch")
    def conditional(success):
        likelihood=1.0
        for q,observed in zip(queries,outcomes):
            ideal,base=world.intervention_outputs[q],world.baseline
            if ideal==base:
                if observed!=base: return 0.0
            elif observed==ideal: likelihood*=success
            elif observed==base: likelihood*=1-success
            else: return 0.0
        return likelihood
    if joint:
        return P_GOOD_BATCH*conditional(P_SUCCESS_GOOD)+(1-P_GOOD_BATCH)*conditional(P_SUCCESS_BAD)
    return conditional(INTERVENTION_MARGINAL_SUCCESS)

def posterior_weights(observation,queries=(),outcomes=(),joint=True):
    weights=[report_likelihood(w,observation,joint)*intervention_likelihood(w,queries,outcomes,joint) for w in WORLDS]
    total=sum(weights)
    return tuple(x/total for x in weights) if total>0 else None

def diagnose(observation,queries=(),outcomes=(),joint=True,true_world_index=None):
    posterior=posterior_weights(observation,queries,outcomes,joint)
    if posterior is None:
        return Diagnosis("MODEL_VIOLATION",(),tuple("UNKNOWN" for _ in range(N_STRUCTURAL_EDGES)),N_STRUCTURAL_EDGES,0,0)
    statuses=[]; wrong=0
    for edge in range(N_STRUCTURAL_EDGES):
        p1=sum(m for m,w in zip(posterior,WORLDS) if w.features[edge])
        status="PRESENT" if p1>=CONFIDENCE_THRESHOLD else ("ABSENT" if p1<=1-CONFIDENCE_THRESHOLD else "AMBIGUOUS")
        statuses.append(status)
        if true_world_index is not None and status!="AMBIGUOUS":
            truth=WORLDS[true_world_index].features[edge]
            if (status=="PRESENT") != bool(truth): wrong+=1
    ambiguous=statuses.count("AMBIGUOUS"); decided=N_STRUCTURAL_EDGES-ambiguous
    overall="IDENTIFIED" if ambiguous==0 else ("AMBIGUOUS" if decided==0 else "PARTIAL")
    return Diagnosis(overall,posterior,tuple(statuses),ambiguous,decided,wrong)

def expected_edge_bayes_loss(observation,queries):
    prior=[report_likelihood(w,observation,True)/len(WORLDS) for w in WORLDS]
    evidence=sum(prior)
    if evidence<=0: return float("inf")
    loss=0.0
    for outcomes in product(range(1<<N_FAILURES),repeat=len(queries)):
        masses=[p*intervention_likelihood(w,queries,outcomes,True) for p,w in zip(prior,WORLDS)]
        if sum(masses)<=1e-18: continue
        for edge in range(N_STRUCTURAL_EDGES):
            absent=sum(m for m,w in zip(masses,WORLDS) if not w.features[edge])
            present=sum(m for m,w in zip(masses,WORLDS) if w.features[edge])
            loss+=min(absent,present)
    return loss/evidence

def choose_greedy_batch(observation,budget=DEFAULT_BUDGET):
    if not 0<=budget<=N_QUERIES: raise ValueError("invalid intervention budget")
    selected=[]
    for _ in range(budget):
        candidates=[q for q in range(N_QUERIES) if q not in selected]
        selected.append(min(candidates,key=lambda q:(expected_edge_bayes_loss(observation,selected+[q]),q)))
    return tuple(selected)

def choose_exact_batch(observation,budget=DEFAULT_BUDGET):
    if not 0<=budget<=N_QUERIES: raise ValueError("invalid intervention budget")
    return min(combinations(range(N_QUERIES),budget),key=lambda qs:(expected_edge_bayes_loss(observation,qs),qs))

def evaluate_diagnosis(diagnosis):
    if diagnosis.status=="MODEL_VIOLATION":
        return {"status":diagnosis.status,"ambiguous":N_STRUCTURAL_EDGES,"decided":0,"wrong":0,"false_edge_rate":0.0,"false_structure":0,"correct_full_identification":0}
    return {"status":diagnosis.status,"ambiguous":diagnosis.ambiguous_edges,"decided":diagnosis.decided_edges,"wrong":diagnosis.wrong_decisions,
            "false_edge_rate":diagnosis.wrong_decisions/diagnosis.decided_edges if diagnosis.decided_edges else 0.0,
            "false_structure":int(diagnosis.decided_edges==N_STRUCTURAL_EDGES and diagnosis.wrong_decisions>0),
            "correct_full_identification":int(diagnosis.decided_edges==N_STRUCTURAL_EDGES and diagnosis.wrong_decisions==0)}

def run_benchmark(scenario_count=12,seed=20261223,budget=DEFAULT_BUDGET):
    rng=random.Random(seed); rows=[]; gaps=[]
    for _ in range(scenario_count):
        true_index=rng.randrange(len(WORLDS)); world=WORLDS[true_index]
        observation=simulate_observation(world,rng); potential=simulate_intervention_batch(world,rng)
        greedy=choose_greedy_batch(observation,budget); exact=choose_exact_batch(observation,budget)
        gaps.append(max(0.0,expected_edge_bayes_loss(observation,greedy)-expected_edge_bayes_loss(observation,exact)))
        for policy,queries in (("greedy",greedy),("exact",exact)):
            outcomes=tuple(potential[q] for q in queries)
            for inference,joint in (("joint",True),("independent",False)):
                diagnosis=diagnose(observation,queries,outcomes,joint,true_index)
                rows.append({"policy":policy,"inference":inference,"queries":queries,**evaluate_diagnosis(diagnosis)})
    summaries={}
    for policy in ("greedy","exact"):
        for inference in ("joint","independent"):
            group=[r for r in rows if r["policy"]==policy and r["inference"]==inference]
            summaries[policy+"_"+inference]={
                "mean_ambiguous_edges":sum(r["ambiguous"] for r in group)/len(group),
                "mean_decided_edges":sum(r["decided"] for r in group)/len(group),
                "false_edge_rate":sum(r["wrong"] for r in group)/max(1,sum(r["decided"] for r in group)),
                "false_structure_rate":sum(r["false_structure"] for r in group)/len(group),
                "correct_full_identification_rate":sum(r["correct_full_identification"] for r in group)/len(group),
                "model_violation_rate":sum(r["status"]=="MODEL_VIOLATION" for r in group)/len(group),
                "unknown_rate":0.0,
                "mean_query_cost":sum(QUERY_COSTS[q] for q in group[0]["queries"])}
    return {"world_count":len(WORLDS),"scenario_count":scenario_count,"budget":budget,
            "report_marginal_flip":REPORT_MARGINAL_FLIP,
            "intervention_marginal_success":INTERVENTION_MARGINAL_SUCCESS,
            "summaries":summaries,"mean_greedy_optimality_gap":sum(gaps)/len(gaps),
            "max_greedy_optimality_gap":max(gaps,default=0.0),"rows":rows}

if __name__=="__main__":
    result=run_benchmark()
    print("world_count=",result["world_count"],"scenarios=",result["scenario_count"],"budget=",result["budget"])
    for name,metrics in result["summaries"].items():
        print(name,metrics)
    print("greedy_optimality_gap=",result["mean_greedy_optimality_gap"])
