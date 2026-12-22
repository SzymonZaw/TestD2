"""M10: degree-sequence and solution-space matched topology benchmark.

Pairs retain the same degree sequence, planted assignment, fault variables,
factor count, valid-world count and diagnosis count. Rewired candidates are
accepted only when exact enumeration matches the bandwidth-2 reference.
This is a conditional matched-sample experiment; acceptance rates are reported.
"""
from __future__ import annotations
import argparse, hashlib, itertools, json, random, statistics, time, tracemalloc
from pathlib import Path
from multiagent_ai import m8_paired_topology_ordering as m8
from multiagent_ai import m9_degree_sequence_matched_topology as m9
from multiagent_ai.m4_symbolic_diagnosis import Constraint, FiniteCSP

STRATEGIES = m8.STRATEGIES

def _edge_allowed(seed, a, b, planted, tightness):
    pair=(planted[a],planted[b])
    comp=("1" if pair[0]=="0" else "0","1" if pair[1]=="0" else "0")
    allowed={pair,comp}
    if tightness==.75:
        candidates=[p for p in itertools.product(("0","1"),repeat=2) if p not in allowed]
        digest=hashlib.sha256(f"{seed}:{a}:{b}".encode()).digest()
        choice=int.from_bytes(digest[:4],"big") % len(candidates)
        allowed.add(candidates[choice])
    return frozenset(allowed)

def _make_csp(n, edges, seed, tightness, domains, planted_assignment):
    planted=tuple(planted_assignment)
    constraints=[Constraint((f"x{a}",f"x{b}"),
        _edge_allowed(seed,a,b,planted,tightness)) for a,b in edges]
    domains={f"x{i}":tuple(domains[f"x{i}"]) for i in range(n)}
    return FiniteCSP(domains,constraints)

def _measure(fn):
    tracemalloc.start(); t=time.perf_counter()
    try:
        value=fn(); sec=time.perf_counter()-t
        _,peak=tracemalloc.get_traced_memory()
    finally: tracemalloc.stop()
    return value,sec,peak

def build_matched_pair(n, seed, tightness, fault_fraction, regime,
                       max_rewire_candidates=200):
    base_csp, faults, base_meta=m8.build_paired_model(
        n,"bandwidth2",seed,tightness=tightness,
        fault_fraction=fault_fraction,regime=regime)
    base_edges=tuple(tuple(e) for e in base_meta["factor_graph_edges"])
    # Rebuild both conditions with endpoint-stable factor randomness.
    left=_make_csp(n,base_edges,seed+130363,tightness,base_csp.domains,base_meta["planted_assignment"])
    reference=m8.enumerate_diagnoses(left,faults)
    accepted=None; accepted_meta=None; attempts=0
    for attempt in range(max_rewire_candidates):
        attempts+=1
        edges,swaps,tries=m9.rewire_degree_preserving(
            n,base_edges,seed+attempt*104729+7919)
        if swaps==0 or set(edges)==set(base_edges):
            continue
        right=_make_csp(n,edges,seed+130363,tightness,base_csp.domains,base_meta["planted_assignment"])
        outcome=m8.enumerate_diagnoses(right,faults)
        if (outcome["valid_worlds"]==reference["valid_worlds"] and
            outcome["diagnosis_count"]==reference["diagnosis_count"]):
            accepted=(right,edges,outcome)
            accepted_meta={"accepted_edge_swaps":swaps,"rewire_attempts":tries,
                "candidate_index":attempt,"edge_overlap":len(set(edges)&set(base_edges))}
            break
    if accepted is None:
        return None, {"matched":False,"candidate_attempts":attempts,
          "reference_valid_worlds":reference["valid_worlds"],
          "reference_diagnosis_count":reference["diagnosis_count"]}
    right,edges,right_outcome=accepted
    return (left,right,faults,base_meta,base_edges,edges,reference,right_outcome,
            accepted_meta), {"matched":True,"candidate_attempts":attempts,**accepted_meta}

def run_benchmark(sizes=(8,12),families=10,seed=20261222,max_nodes=200000,
                  bootstrap_samples=1000,max_rewire_candidates=200):
    rows=[]; pair_attempts=[]
    for n in sizes:
      for tight in (.5,.75):
       for frac in (.25,.5):
        for family in range(families):
         regime="identified" if family%2==0 else "ambiguous"
         s=seed+n*100003+family*1009+int(tight*100)*17+int(frac*100)*31
         built,attempt=build_matched_pair(n,s,tight,frac,regime,max_rewire_candidates)
         pair_attempts.append({"n":n,"family":family,**attempt})
         if built is None: continue
         left,right,faults,meta,base_edges,rewired_edges,ref_enum,rew_enum,rewmeta=built
         order,width=m8.min_fill_order(n,rewired_edges)
         for topo,csp,edges,enum in (
           ("bandwidth2",left,base_edges,ref_enum),
           ("degree_preserving_rewire",right,rewired_edges,rew_enum)):
          strategies={}
          for st in STRATEGIES:
           result,sec,peak=_measure(lambda st=st:
             m8.symbolic_diagnosis(csp,faults,st,s,max_nodes))
           strategies[st]={**result,"seconds":round(sec,6),"peak_traced_bytes":peak}
          rows.append({"pair_id":f"n{n}_t{tight}_f{frac}_r{family}",
            "n_variables":n,"family":family,"seed":s,"topology":topo,
            "tightness":tight,"fault_fraction":frac,"regime":regime,
            "fault_variables":list(faults),"planted_assignment":meta["planted_assignment"],
            "degree_sequence":list(m9.degree_sequence(n,edges)),
            "factor_graph_edges":[list(e) for e in edges],
            "min_fill_width":width if topo!="bandwidth2" else meta["min_fill_width"],
            "valid_worlds":enum["valid_worlds"],"diagnosis_count":enum["diagnosis_count"],
            "enumeration_status":enum["status"],"strategies":strategies,
            "all_statuses_match":all(x["status"]==enum["status"] for x in strategies.values()),
            "all_complete":all(x["status"]!="UNKNOWN" for x in strategies.values()),
            "rewire":rewmeta if topo!="bandwidth2" else None})
    paired={}
    for n in sizes:
     for st in STRATEGIES:
      groups={}
      for r in rows:
       if r["n_variables"]==n: groups.setdefault(r["pair_id"],{})[r["topology"]]=r
      dt=[]; dn=[]
      for p in groups.values():
       if len(p)==2:
        a,b=p["bandwidth2"],p["degree_preserving_rewire"]
        dt.append(b["strategies"][st]["seconds"]-a["strategies"][st]["seconds"])
        dn.append(b["strategies"][st]["visited_nodes"]-a["strategies"][st]["visited_nodes"])
      paired[f"n{n}_{st}"]={"complete_pairs":len(dt),
        "median_rewired_minus_band_seconds":round(statistics.median(dt),6) if dt else None,
        "median_rewired_minus_band_nodes":statistics.median(dn) if dn else None,
        "rewired_faster_pair_fraction":sum(x<0 for x in dt)/len(dt) if dt else None,
        "seconds_median_95pct_bootstrap_ci":_median_ci(dt,seed+n+len(st),bootstrap_samples),
        "nodes_median_95pct_bootstrap_ci":_median_ci(dn,seed+n+99,bootstrap_samples)}
    summaries={}
    for n in sizes:
     for topo in ("bandwidth2","degree_preserving_rewire"):
      sub=[r for r in rows if r["n_variables"]==n and r["topology"]==topo]
      if not sub: continue
      summaries[f"{topo}_n{n}"]={"cases":len(sub),
       "median_valid_worlds":statistics.median(r["valid_worlds"] for r in sub),
       "median_diagnosis_count":statistics.median(r["diagnosis_count"] for r in sub),
       "median_min_fill_width":statistics.median(r["min_fill_width"] for r in sub),
       "strategy_medians_seconds":{st:statistics.median(r["strategies"][st]["seconds"] for r in sub) for st in STRATEGIES}}
    matched=sum(x["matched"] for x in pair_attempts)
    return {"protocol":"m10_degree_and_solution_space_matched_v1","seed":seed,
      "design":{"sizes":list(sizes),"families_per_cell":families,
       "tightnesses":[.5,.75],"fault_fractions":[.25,.5],
       "regimes":["identified","ambiguous"],"strategies":list(STRATEGIES),
       "matching":"exact valid-world count and diagnosis count; exact degree sequence",
       "max_rewire_candidates_per_pair":max_rewire_candidates,
       "candidate_pairs":len(pair_attempts),"matched_pairs":matched,
       "unmatched_pairs":len(pair_attempts)-matched,"graph_instances":len(rows)},
      "match_rate":matched/len(pair_attempts) if pair_attempts else 0,
      "all_statuses_match":all(r["all_statuses_match"] for r in rows),
      "all_strategies_complete":all(r["all_complete"] for r in rows),
      "paired_differences":paired,"group_summaries":summaries,
      "pair_attempts":pair_attempts,"rows":rows,
      "limitations":[
       "Conditional matched sample: rewired pairs that fail solution-space matching are excluded; report match rate and do not generalize to all rewirings.",
       "Matching valid-world and diagnosis counts does not match the identity or distribution of diagnoses.",
       "Degree sequence is exact, but clustering, separators, assortativity and other graph properties still change.",
       "Synthetic binary CSPs; not extracted provenance graphs or live LLM workflows.",
       "Min-fill width is an ordering heuristic, not exact treewidth.",
       "Wall-clock timings are environment-sensitive; bootstrap intervals quantify generated-family variation only."]}

def _median_ci(values,seed,samples):
    if not values:return [None,None]
    rng=random.Random(seed)
    xs=sorted(statistics.median(rng.choices(values,k=len(values))) for _ in range(samples))
    return [xs[int(.025*samples)],xs[min(samples-1,int(.975*samples))]]

if __name__=="__main__":
 p=argparse.ArgumentParser()
 p.add_argument("--sizes",nargs="+",type=int,default=[8,12])
 p.add_argument("--families",type=int,default=10)
 p.add_argument("--seed",type=int,default=20261222)
 p.add_argument("--max-nodes",type=int,default=200000)
 p.add_argument("--bootstrap-samples",type=int,default=1000)
 p.add_argument("--max-rewire-candidates",type=int,default=200)
 p.add_argument("--output")
 a=p.parse_args()
 d=run_benchmark(tuple(a.sizes),a.families,a.seed,a.max_nodes,a.bootstrap_samples,a.max_rewire_candidates)
 out=json.dumps(d,indent=2,sort_keys=True)
 if a.output: Path(a.output).parent.mkdir(parents=True,exist_ok=True);Path(a.output).write_text(out+"\n",encoding="utf-8")
 print(out)
