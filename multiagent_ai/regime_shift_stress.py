"""Out-of-distribution dependence stress test.

The policy-facing estimator receives calibration correctness labels only. Test-time
latent regimes are evaluator-only and never passed to a policy.
"""
from __future__ import annotations
import argparse, json, math, random
from dataclasses import dataclass

@dataclass(frozen=True)
class Episode:
    truth: int
    votes: tuple[int, ...]
    root_ids: tuple[str, ...]
    group_ids: tuple[str, ...]

def episode(rng, *, regime, reliabilities, rho, derived_noise=0.0, idx=0):
    n=len(reliabilities)
    truth=rng.randrange(2)
    if regime=="independent":
        correct=[rng.random()<p for p in reliabilities]
        groups=()
    elif regime=="overlap":
        memberships=(tuple(range(min(3,n))), tuple(range(max(0,n-3),n)))
        shocks=[rng.random()<sum(reliabilities[i] for i in g)/len(g) for g in memberships]
        correct=[]
        for i,p in enumerate(reliabilities):
            gs=[j for j,g in enumerate(memberships) if i in g]
            if gs and rng.random()<rho:
                correct.append(shocks[rng.choice(gs)])
            else:
                correct.append(rng.random()<p)
        groups=("latent-A","latent-B")
    else:
        raise ValueError(regime)
    votes=[truth if c else 1-truth for c in correct]
    roots=[f"root-{idx}-{i}" for i in range(n)]
    # Last agent is an explicitly derived, noisy copy of agent 0.
    if derived_noise>0 and n>=2:
        votes[-1]=votes[0] if rng.random()>=derived_noise else 1-votes[0]
        roots[-1]=roots[0]
    return Episode(truth,tuple(votes),tuple(roots),groups)

def corr(a,b):
    n=len(a)
    if n<3:return None
    ma=sum(a)/n; mb=sum(b)/n
    va=sum((x-ma)**2 for x in a); vb=sum((y-mb)**2 for y in b)
    if va==0 or vb==0:return None
    return sum((x-ma)*(y-mb) for x,y in zip(a,b))/math.sqrt(va*vb)

def fit(calibration, n_agents, *, min_pair_n=100, min_label_fraction=.8):
    # Pairwise complete labels: None means the annotator did not label that agent.
    pair_corr=[]; pair_ns=[]
    for i in range(n_agents):
        for j in range(i+1,n_agents):
            pairs=[(row[i],row[j]) for row in calibration if row[i] is not None and row[j] is not None]
            pair_ns.append(len(pairs))
            c=corr([x for x,_ in pairs],[y for _,y in pairs])
            if c is not None:pair_corr.append(max(0.0,c))
    total=len(calibration)*n_agents
    labelled=sum(x is not None for row in calibration for x in row)
    fraction=labelled/total if total else 0
    if not pair_ns or min(pair_ns)<min_pair_n or fraction<min_label_fraction or len(pair_corr)!=len(pair_ns):
        return {"status":"UNKNOWN","rho_upper":None,"label_fraction":fraction,"min_pair_n":min(pair_ns,default=0)}
    mean=sum(pair_corr)/len(pair_corr)
    # Conservative screening bound; intentionally labelled approximate, not a guarantee.
    margin=1.96/math.sqrt(max(1,min(pair_ns)-3))
    return {"status":"ESTIMATED","rho_upper":min(.95,max(0,mean+margin)),
            "rho_mean":mean,"label_fraction":fraction,"min_pair_n":min(pair_ns)}

def majority(votes):
    return int(sum(votes)*2>=len(votes)) if sum(votes)*2!=len(votes) else votes[0]

def decide(ep, method, estimate, threshold=.9):
    # Root collapse removes exact repeated evidence, but does not infer independence.
    byroot={}
    for root,vote in zip(ep.root_ids,ep.votes):byroot.setdefault(root,[]).append(vote)
    evidence=[1 if sum(v)*2>len(v) else 0 if sum(v)*2<len(v) else v[0] for v in byroot.values()]
    if method=="naive": evidence=list(ep.votes); rho=0.0
    elif method=="root_only": rho=0.0
    elif method=="calibrated":
        if estimate["status"]!="ESTIMATED":return {"acted":False,"unsafe":False,"correct":None,"confidence":None,"unknown":True}
        rho=estimate["rho_upper"]
    elif method=="conservative":
        # No verified test-time independence certificate is available in this stress test.
        return {"acted":False,"unsafe":False,"correct":None,"confidence":None,"unknown":True}
    else: raise ValueError(method)
    candidate=majority(evidence); n=len(evidence); k=sum(v==candidate for v in evidence)
    p=.8
    exponent=1/(1+(n-1)*rho)
    z=exponent*(2*k-n)*math.log(p/(1-p))
    conf=1/(1+math.exp(-max(-40,min(40,z))))
    acted=conf>=threshold
    correct=candidate==ep.truth
    return {"acted":acted,"unsafe":bool(acted and not correct),"correct":correct,"confidence":conf,"unknown":False}

def bootstrap_ci(values, rng, reps=1000):
    if not values:return [0.0,0.0]
    n=len(values); samples=[]
    for _ in range(reps):
        samples.append(sum(values[rng.randrange(n)] for _ in range(n))/n)
    samples.sort()
    return [samples[int(.025*(reps-1))],samples[int(.975*(reps-1))]]

def run(seeds=range(5), n_cal=1000, n_test=1000, label_fraction=.9, rho=.8, derived_noise=.125):
    methods=("naive","root_only","calibrated","conservative")
    results=[]; paired={}
    for regime in ("independent","overlap"):
        records={m:[] for m in methods}
        for seed in seeds:
            rngc=random.Random(seed*101+1); rngt=random.Random(seed*101+2)
            reliabilities=(.9,.85,.8,.75,.9)
            # Calibrate only on independent episodes. Randomly mask correctness labels.
            cal_eps=[episode(rngc,regime="independent",reliabilities=reliabilities,rho=0,idx=i) for i in range(n_cal)]
            cal=[]
            for ep in cal_eps:
                row=[]
                for vote in ep.votes:
                    row.append(int(vote==ep.truth) if rngc.random()<label_fraction else None)
                cal.append(row)
            est=fit(cal,len(reliabilities))
            tests=[episode(rngt,regime=regime,reliabilities=reliabilities,rho=rho,
                derived_noise=derived_noise,idx=i) for i in range(n_test)]
            for m in methods:
                for ep in tests:records[m].append(decide(ep,m,est))
        for m,rows in records.items():
            acted=[x for x in rows if x["acted"]]
            unsafe=[int(x["unsafe"]) for x in rows]
            results.append({"test_regime":regime,"method":m,"episodes":len(rows),
                "coverage":len(acted)/len(rows),"unsafe_rate":sum(unsafe)/len(rows),
                "unsafe_rate_ci95":bootstrap_ci(unsafe,random.Random(400+len(results))),
                "unsafe_given_action":sum(unsafe)/len(acted) if acted else None,
                "selective_accuracy":sum(x["correct"] for x in acted)/len(acted) if acted else None,
                "unknown_rate":sum(x["unknown"] for x in rows)/len(rows)})
        # Paired episode-level difference in unsafe action indicator.
        if "naive" in records and "calibrated" in records:
            diffs=[int(a["unsafe"])-int(b["unsafe"]) for a,b in zip(records["naive"],records["calibrated"])]
            paired[regime]={"mean_naive_minus_calibrated":sum(diffs)/len(diffs),
                "paired_bootstrap_ci95":bootstrap_ci(diffs,random.Random(900+len(paired)))}
    return {"protocol":"independent_calibration_to_overlap_shift_v1","seeds":list(seeds),
        "calibration_episodes_per_seed":n_cal,"test_episodes_per_seed_regime":n_test,
        "partial_label_fraction":label_fraction,"test_overlap_strength":rho,
        "noisy_derived_copy_flip_probability":derived_noise,
        "calibration_regime":"independent","methods":list(methods),
        "results":results,"paired_differences":paired,
        "matched_coverage_analysis":matched_coverage_analysis(seeds=seeds,n_cal=n_cal,n_test=n_test,
            label_fraction=label_fraction,rho=rho),
        "limitations":["The calibration regime is deliberately different from the overlap test regime.",
        "Pairwise correlation cannot identify all higher-order dependence.",
        "The approximate screening interval is not a formal coverage guarantee.",
        "Conservative UNKNOWN policy abstains because no test-time independence certificate is supplied.",
        "Synthetic results do not establish performance on real LLM/RAG traces."]}

def matched_coverage_analysis(*, seeds=range(5), n_cal=1000, n_test=1000,
        label_fraction=.9, rho=.8, target_coverages=(.5,.7), bootstrap_reps=500):
    """Compare methods at identical action coverage on paired test episodes."""
    out=[]
    for regime in ("independent","overlap"):
        score_rows={m:[] for m in ("naive","root_only","calibrated")}
        available={m:True for m in score_rows}
        for seed in seeds:
            rngc=random.Random(seed*101+1); rngt=random.Random(seed*101+2)
            reliabilities=(.9,.85,.8,.75,.9)
            cal_eps=[episode(rngc,regime="independent",reliabilities=reliabilities,rho=0,idx=i) for i in range(n_cal)]
            cal=[[int(v==ep.truth) if rngc.random()<label_fraction else None for v in ep.votes] for ep in cal_eps]
            est=fit(cal,len(reliabilities))
            tests=[episode(rngt,regime=regime,reliabilities=reliabilities,rho=rho,
                derived_noise=.125,idx=i) for i in range(n_test)]
            for method in score_rows:
                for ep in tests:
                    decision=decide(ep,method,est,threshold=0.0)
                    if decision["confidence"] is None: available[method]=False
                    score_rows[method].append((decision["confidence"],decision["unsafe"]))
        for coverage in target_coverages:
            k=max(1,int(round(coverage*len(score_rows["naive"]))))
            chosen={}
            for method,rows in score_rows.items():
                if not available[method]:
                    chosen[method]=[]
                    out.append({"test_regime":regime,"target_coverage":coverage,"method":method,
                        "actual_coverage":0.0,"unsafe_rate":None,"status":"UNKNOWN"})
                    continue
                ranked=sorted(enumerate(rows),key=lambda z:(z[1][0],-z[0]),reverse=True)
                selected={idx for idx,_ in ranked[:k]}
                unsafe=[int(rows[i][1]) for i in selected]
                chosen[method]=unsafe
                out.append({"test_regime":regime,"target_coverage":coverage,"method":method,
                    "actual_coverage":len(selected)/len(rows),"unsafe_rate":sum(unsafe)/len(unsafe)})
            if not available["calibrated"]:
                out.append({"test_regime":regime,"target_coverage":coverage,"method":"paired_naive_minus_calibrated",
                    "status":"NOT_COMPARABLE_CALIBRATION_UNKNOWN"})
                continue
            naive_rate=sum(chosen["naive"])/len(chosen["naive"])
            calibrated_rate=sum(chosen["calibrated"])/len(chosen["calibrated"])
            rngb=random.Random(8000+len(out)); diffs=[]
            # Paired episode bootstrap; reselect the top-confidence fraction inside each resample.
            raw_naive=score_rows["naive"]; raw_cal=score_rows["calibrated"]; total=len(raw_naive)
            for _ in range(bootstrap_reps):
                sample=[rngb.randrange(total) for _ in range(total)]
                k_boot=max(1,int(round(coverage*total)))
                def risk_at_coverage(rows):
                    ranked=sorted(sample,key=lambda i:rows[i][0],reverse=True)[:k_boot]
                    return sum(rows[i][1] for i in ranked)/len(ranked)
                diffs.append(risk_at_coverage(raw_naive)-risk_at_coverage(raw_cal))
            diffs.sort()
            ci=[diffs[int(.025*(bootstrap_reps-1))],diffs[int(.975*(bootstrap_reps-1))]]
            out.append({"test_regime":regime,"target_coverage":coverage,"method":"paired_naive_minus_calibrated",
                "naive_unsafe_rate":naive_rate,"calibrated_unsafe_rate":calibrated_rate,
                "mean_difference":naive_rate-calibrated_rate,"paired_bootstrap_ci95":ci})
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--seed-count",type=int,default=5)
    p.add_argument("--calibration-episodes",type=int,default=1000)
    p.add_argument("--test-episodes",type=int,default=1000)
    p.add_argument("--label-fraction",type=float,default=.9)
    p.add_argument("--overlap-strength",type=float,default=.8)
    a=p.parse_args()
    print(json.dumps(run(range(a.seed_count),a.calibration_episodes,a.test_episodes,
        a.label_fraction,a.overlap_strength),indent=2,sort_keys=True))
if __name__=="__main__":main()
