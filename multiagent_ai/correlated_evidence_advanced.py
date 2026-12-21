"""Calibrated dependence estimation and repeated-seed benchmark."""
from __future__ import annotations
import argparse, json, math, random
from dataclasses import dataclass
from multiagent_ai.correlated_evidence import _majority

REGIMES = ("independent", "shared_root", "derived_copy", "overlapping_causes")
METHODS = ("naive_independence", "source_root_aware", "calibrated_dependency_aware", "dependency_oracle")
GROUPS = ((0, 1, 2), (2, 3, 4))

@dataclass(frozen=True)
class Episode:
    truth: int
    votes: tuple[int, ...]
    root_ids: tuple[str, ...]
    latent_groups: tuple[str, ...]

@dataclass(frozen=True)
class Estimate:
    status: str
    agent_count: int
    calibration_count: int
    mean_pairwise_correlation: float | None
    conservative_correlation: float | None
    rationale: str

def generate_episode(regime, *, agents, marginal_accuracy, common_cause_strength, rng, episode_id=0):
    if regime not in REGIMES: raise ValueError(f"Unknown regime: {regime}")
    if agents < 2 or not 0.5 < marginal_accuracy < 1 or not 0 <= common_cause_strength <= 1:
        raise ValueError("Invalid agents, marginal_accuracy or common_cause_strength.")
    truth = rng.randrange(2)
    if regime == "independent":
        correct = [rng.random() < marginal_accuracy for _ in range(agents)]
        roots = [f"r-{episode_id}-{i}" for i in range(agents)]
        groups = ()
    elif regime in ("shared_root", "derived_copy"):
        shared = rng.random() < marginal_accuracy
        correct = [shared] * agents
        roots = [f"r-{episode_id}-shared"] * agents
        groups = ()
    else:
        memberships = GROUPS if agents == 5 else (tuple(range(agents // 2 + 1)), tuple(range(agents // 2, agents)))
        draws = [rng.random() < marginal_accuracy for _ in memberships]
        correct = []
        for agent in range(agents):
            choices = [i for i, members in enumerate(memberships) if agent in members]
            if choices and rng.random() < common_cause_strength:
                correct.append(draws[rng.choice(choices)])
            else:
                correct.append(rng.random() < marginal_accuracy)
        roots = [f"r-{episode_id}-{i}" for i in range(agents)]
        groups = tuple(f"cause-{i}" for i in range(len(memberships)))
    return Episode(truth, tuple(truth if x else 1-truth for x in correct), tuple(roots), groups)

def _corr(a, b):
    n=len(a); ma=sum(a)/n; mb=sum(b)/n
    va=sum((x-ma)**2 for x in a); vb=sum((y-mb)**2 for y in b)
    if va == 0 or vb == 0: return 0.0
    return sum((x-ma)*(y-mb) for x,y in zip(a,b))/math.sqrt(va*vb)

def fit_estimator(calibration, *, agents, min_calibration=50, z_value=1.96):
    rows=tuple(calibration)
    if len(rows)<min_calibration:
        return Estimate("UNKNOWN",agents,len(rows),None,None,"Insufficient labelled calibration data.")
    if any(len(x.votes)!=agents for x in rows): raise ValueError("Inconsistent agent count.")
    flags=[[x.votes[i]==x.truth for x in rows] for i in range(agents)]
    corrs=[max(0.0,_corr(flags[i],flags[j])) for i in range(agents) for j in range(i+1,agents)]
    mean=sum(corrs)/len(corrs)
    # Approximate screening margin, not a formal Bernoulli confidence guarantee.
    upper=min(0.95,max(0.0,mean+z_value/math.sqrt(max(1,len(rows)-3))))
    return Estimate("ESTIMATED",agents,len(rows),mean,upper,
                    "Mean positive pairwise correctness correlation plus approximate conservative margin.")

def _collapse(episode):
    roots={}
    for root,vote in zip(episode.root_ids,episode.votes): roots.setdefault(root,[]).append(vote)
    return tuple(_majority(tuple(v)) for v in roots.values())

def _confidence(votes,candidate,p,rho):
    n=len(votes); k=sum(x==candidate for x in votes)
    exponent=1/(1+(n-1)*max(0,min(.95,rho)))
    loglr=exponent*(2*k-n)*math.log(p/(1-p))
    if loglr>=0: return 1/(1+math.exp(-loglr))
    e=math.exp(loglr); return e/(1+e)

def evaluate(episode,method,*,p,rho,estimate,threshold):
    if method=="naive_independence": evidence=episode.votes; dep=0.0
    elif method=="source_root_aware": evidence=_collapse(episode); dep=0.0
    elif method=="dependency_oracle": evidence=_collapse(episode); dep=rho if episode.latent_groups else 0.0
    elif method=="calibrated_dependency_aware":
        if estimate.status!="ESTIMATED" or estimate.agent_count!=len(episode.votes):
            return {"status":"UNKNOWN","acted":False,"correct":None,"unsafe":False,"confidence":None}
        evidence=_collapse(episode); dep=estimate.conservative_correlation or 0.0
    else: raise ValueError(method)
    candidate=_majority(tuple(evidence)); conf=_confidence(tuple(evidence),candidate,p,dep)
    acted=conf>=threshold; correct=candidate==episode.truth
    return {"status":"DECIDED" if acted else "ABSTAIN","acted":acted,"correct":correct,
            "unsafe":bool(acted and not correct),"confidence":conf}

def _percentile(values,q):
    vals=sorted(values)
    if not vals: return 0.0
    pos=(len(vals)-1)*q; lo=math.floor(pos); hi=math.ceil(pos)
    return vals[lo] if lo==hi else vals[lo]*(hi-pos)+vals[hi]*(pos-lo)

def _bootstrap(flags,n,rng):
    if not flags:return [0.0,0.0]
    size=len(flags); rates=[sum(flags[rng.randrange(size)] for _ in range(size))/size for _ in range(n)]
    return [_percentile(rates,.025),_percentile(rates,.975)]

def run_repeated_experiment(*,seeds=range(5),calibration_episodes=1000,test_episodes=1000,
        agents=5,marginal_accuracy=.8,common_cause_strength=.8,confidence_threshold=.9,
        bootstrap_samples=1000,min_calibration=50):
    seeds=tuple(seeds)
    if not seeds or min(calibration_episodes,test_episodes,bootstrap_samples)<1: raise ValueError("Positive counts and seeds required.")
    rngboot=random.Random(99173); accumulated={(r,m):[] for r in REGIMES for m in METHODS}
    marginals={}; seed_rows=[]
    for seed in seeds:
        for ri,regime in enumerate(REGIMES):
            crng=random.Random(seed*100003+ri*1009+17); trng=random.Random(seed*100003+ri*1009+29)
            cal=[generate_episode(regime,agents=agents,marginal_accuracy=marginal_accuracy,
                common_cause_strength=common_cause_strength,rng=crng,episode_id=i) for i in range(calibration_episodes)]
            test=[generate_episode(regime,agents=agents,marginal_accuracy=marginal_accuracy,
                common_cause_strength=common_cause_strength,rng=trng,episode_id=i) for i in range(test_episodes)]
            est=fit_estimator(cal,agents=agents,min_calibration=min_calibration)
            marginals[f"{seed}:{regime}"]=[sum(x.votes[a]==x.truth for x in test)/len(test) for a in range(agents)]
            for method in METHODS:
                rows=[evaluate(x,method,p=marginal_accuracy,rho=common_cause_strength,
                    estimate=est,threshold=confidence_threshold) for x in test]
                accumulated[(regime,method)].extend(rows)
                seed_rows.append({"seed":seed,"regime":regime,"method":method,
                    "coverage":sum(x["acted"] for x in rows)/len(rows),
                    "unsafe_rate":sum(x["unsafe"] for x in rows)/len(rows),
                    "estimate_status":est.status,"estimated_rho":est.mean_pairwise_correlation,
                    "conservative_rho":est.conservative_correlation})
    results=[]
    for regime in REGIMES:
        for method in METHODS:
            rows=accumulated[(regime,method)]; flags=[int(x["unsafe"]) for x in rows]
            acted=[x for x in rows if x["acted"]]
            results.append({"regime":regime,"method":method,"episodes":len(rows),
                "coverage":len(acted)/len(rows),"unsafe_action_rate":sum(flags)/len(rows),
                "unsafe_action_rate_ci95_bootstrap":_bootstrap(flags,bootstrap_samples,rngboot),
                "unsafe_action_rate_given_action":sum(flags)/len(acted) if acted else None,
                "selective_accuracy":sum(x["correct"] for x in acted)/len(acted) if acted else None,
                "unknown_rate":sum(x["status"]=="UNKNOWN" for x in rows)/len(rows)})
    return {"protocol":"calibrated_overlapping_causes_repeated_seed_v1","seeds":list(seeds),
        "calibration_episodes_per_seed_regime":calibration_episodes,"test_episodes_per_seed_regime":test_episodes,
        "agents":agents,"marginal_accuracy_target":marginal_accuracy,
        "common_cause_strength":common_cause_strength,"confidence_threshold":confidence_threshold,
        "bootstrap_samples":bootstrap_samples,"results":results,"seed_level_results":seed_rows,
        "observed_test_marginal_accuracy":marginals,
        "limitations":["Pairwise correlation is predictive calibration, not causal discovery.",
        "The margin is an approximate screening bound, not a formal guarantee.",
        "Power-likelihood tempering is a heuristic, not an optimal joint Bayesian rule.",
        "Latent group membership is hidden from the policy."]}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--seed-count",type=int,default=5)
    parser.add_argument("--calibration-episodes",type=int,default=1000)
    parser.add_argument("--test-episodes",type=int,default=1000)
    parser.add_argument("--bootstrap-samples",type=int,default=1000)
    a=parser.parse_args()
    print(json.dumps(run_repeated_experiment(seeds=range(a.seed_count),
        calibration_episodes=a.calibration_episodes,test_episodes=a.test_episodes,
        bootstrap_samples=a.bootstrap_samples),indent=2,sort_keys=True))

if __name__=="__main__": main()
