"""M14 paired graph-topology and diagnosis-proof benchmark."""
from __future__ import annotations
import argparse, json, math, random, statistics, time, tracemalloc
from pathlib import Path
from typing import Any
from multiagent_ai.m4_symbolic_diagnosis import Constraint, FiniteCSP
from multiagent_ai.m12_robust_channel_diagnosis import ChannelModel, robust_diagnose
from multiagent_ai.m13_robust_diagnosis_scaling import explicit_pair_enumeration


def graph_edges(topology: str, n: int, seed: int = 0):
    if n < 4: raise ValueError("n_nodes must be >= 4")
    e = set()
    def add(a,b):
        if a != b: e.add((min(a,b), max(a,b)))
    if topology == "path":
        for i in range(n-1): add(i,i+1)
    elif topology == "cycle":
        for i in range(n): add(i,(i+1)%n)
    elif topology == "ladder":
        if n%2: raise ValueError("ladder requires even n_nodes")
        w=n//2
        for i in range(w-1): add(i,i+1); add(w+i,w+i+1)
        for i in range(w): add(i,w+i)
    elif topology == "grid":
        c=math.ceil(math.sqrt(n))
        for i in range(n):
            if i%c: add(i,i-1)
            if i-c>=0: add(i,i-c)
    elif topology == "random_connected":
        rng=random.Random(seed)
        for i in range(n-1): add(i,i+1)
        candidates=[(i,j) for i in range(n) for j in range(i+2,n) if (i,j) not in e]
        rng.shuffle(candidates)
        for edge in candidates[:min(n,len(candidates))]: add(*edge)
    else: raise ValueError(f"unknown topology: {topology}")
    return tuple(sorted(e))


def min_fill_width(n: int, edges) -> int:
    g={i:set() for i in range(n)}
    for a,b in edges: g[a].add(b); g[b].add(a)
    width=0
    while g:
        def score(v):
            ns=list(g[v]); fill=sum(1 for i,a in enumerate(ns) for b in ns[i+1:] if b not in g[a])
            return fill,len(ns),v
        v=min(g,key=score); ns=list(g[v]); width=max(width,len(ns))
        for i,a in enumerate(ns):
            for b in ns[i+1:]: g[a].add(b); g[b].add(a)
        for a in ns: g[a].discard(v)
        del g[v]
    return width


def make_graph_model(name: str, n: int, topology: str, offset: int, seed: int=0):
    edges=graph_edges(topology,n,seed); domains={}; factors=[]
    for layer in ("a","b"):
        for i in range(n): domains[f"{layer}{i}"]=("0","1")
        for u,v in edges:
            factors.append(Constraint((f"{layer}{u}",f"{layer}{v}"),
                frozenset({("0","0"),("1","1")})))
    domains["joint_signature"]=tuple(f"{a}{b}" for a in "01" for b in "01")
    domains["diagnosis"]=tuple(f"fault_{i}" for i in range(4))
    factors.append(Constraint(("a0","b0","joint_signature"),
        frozenset((a,b,a+b) for a in "01" for b in "01")))
    diag=set()
    for a in "01":
        for b in "01":
            code=2*int(a)+int(b)
            diag.add((a,b,f"fault_{(code+offset)%4}"))
    factors.append(Constraint((f"a{n-1}",f"b{n-1}","diagnosis"),frozenset(diag)))
    return ChannelModel(name,FiniteCSP(domains,factors),"diagnosis","joint_signature")


def make_family(count: int,n: int,topology: str,regime: str,family: int):
    if count<1: raise ValueError("model_count must be >= 1")
    if regime not in ("identified","ambiguous"): raise ValueError("invalid regime")
    base=family%4
    return tuple(make_graph_model(f"m{i:03d}",n,topology,
        base if regime=="identified" else (base+i)%4,family*1009+i)
        for i in range(count))


def measure(fn):
    tracemalloc.start(); start=time.perf_counter()
    result=fn(); elapsed=time.perf_counter()-start
    _,peak=tracemalloc.get_traced_memory(); tracemalloc.stop()
    return result,elapsed,peak


def run_benchmark(model_counts=(2,4,8),node_counts=(6,8,12),
    topologies=("path","cycle","ladder","grid","random_connected"),
    families=20,max_nodes=100000,enumeration_max_nodes=500000):
    if families<1: raise ValueError("families must be >= 1")
    rows=[]
    for n in node_counts:
      for topology in topologies:
        if topology=="ladder" and n%2: continue
        edges=graph_edges(topology,n,0); width=min_fill_width(n,edges)
        for count in model_counts:
          for family in range(families):
            for regime in ("identified","ambiguous"):
              models=make_family(count,n,topology,regime,family)
              symbolic,ss,sm=measure(lambda:robust_diagnose(models,"00",max_nodes=max_nodes))
              explicit,es,em=measure(lambda:explicit_pair_enumeration(
                  models,"00",max_nodes=enumeration_max_nodes))
              expected="IDENTIFIED" if regime=="identified" or count==1 else "AMBIGUOUS"
              rows.append({"n_nodes_per_layer":n,"latent_variables_per_model":2*n,
                "edge_count_per_layer":len(edges),"topology":topology,"min_fill_width":width,
                "model_count":count,"family":family,"regime":regime,
                "expected_status":expected,"symbolic_status":symbolic.status,
                "enumeration_status":explicit["status"],
                "status_match":symbolic.status==explicit["status"],
                "expected_match":symbolic.status==expected and explicit["status"]==expected,
                "symbolic_nodes":symbolic.visited_nodes,"enumeration_nodes":explicit["visited_nodes"],
                "world_count":explicit["world_count"],"pair_checks":explicit["pair_checks"],
                "symbolic_seconds":ss,"enumeration_seconds":es,
                "symbolic_peak_bytes":sm,"enumeration_peak_bytes":em,
                "enumeration_complete":explicit["complete"]})
    groups=[]
    keys=sorted({(r["topology"],r["n_nodes_per_layer"],r["model_count"],r["regime"]) for r in rows})
    for topology,n,count,regime in keys:
        g=[r for r in rows if (r["topology"],r["n_nodes_per_layer"],r["model_count"],r["regime"])==(topology,n,count,regime)]
        med=lambda k:statistics.median(r[k] for r in g)
        groups.append({"topology":topology,"n_nodes_per_layer":n,"model_count":count,
          "regime":regime,"families":len(g),"min_fill_width":g[0]["min_fill_width"],
          "status_match_rate":sum(r["status_match"] for r in g)/len(g),
          "expected_match_rate":sum(r["expected_match"] for r in g)/len(g),
          "symbolic_unknown":sum(r["symbolic_status"]=="UNKNOWN" for r in g),
          "enumeration_unknown":sum(r["enumeration_status"]=="UNKNOWN" for r in g),
          "median_symbolic_nodes":med("symbolic_nodes"),"median_enumeration_nodes":med("enumeration_nodes"),
          "median_symbolic_seconds":med("symbolic_seconds"),"median_enumeration_seconds":med("enumeration_seconds"),
          "median_symbolic_peak_bytes":med("symbolic_peak_bytes"),"median_enumeration_peak_bytes":med("enumeration_peak_bytes")})
    return {"protocol":"m14_paired_graph_topology_and_diagnosis_proof_v1",
      "families_per_cell":families,"model_counts":list(model_counts),"node_counts":list(node_counts),
      "topologies":list(topologies),"cases":len(rows),
      "status_match_rate":sum(r["status_match"] for r in rows)/len(rows) if rows else 1.0,
      "expected_match_rate":sum(r["expected_match"] for r in rows)/len(rows) if rows else 1.0,
      "symbolic_unknown_cases":sum(r["symbolic_status"]=="UNKNOWN" for r in rows),
      "enumeration_unknown_cases":sum(r["enumeration_status"]=="UNKNOWN" for r in rows),
      "groups":groups,"rows":rows,
      "limitations":["Synthetic equality-factor graphs, not empirical agent traces.",
        "Topology varies, but all edge factors impose equality.",
        "Diagnosis offsets are controlled to isolate proof cost, not realistic fault generation.",
        "Min-fill width is descriptive, not a proven runtime predictor for this DFS.",
        "No SAT/SMT, BDD, tree-decomposition or probabilistic solver baseline.",
        "IDENTIFIED is relative to the supplied closed model family.",
        "Rows sharing a family are not independent; report family-level uncertainty."]}


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--model-counts",nargs="+",type=int,default=[2,4,8])
    p.add_argument("--node-counts",nargs="+",type=int,default=[6,8,12])
    p.add_argument("--topologies",nargs="+",default=["path","cycle","ladder","grid","random_connected"])
    p.add_argument("--families",type=int,default=20)
    p.add_argument("--max-nodes",type=int,default=100000)
    p.add_argument("--enumeration-max-nodes",type=int,default=500000)
    p.add_argument("--output")
    a=p.parse_args()
    d=run_benchmark(a.model_counts,a.node_counts,a.topologies,a.families,a.max_nodes,a.enumeration_max_nodes)
    s=json.dumps(d,indent=2,sort_keys=True)
    if a.output: Path(a.output).parent.mkdir(parents=True,exist_ok=True); Path(a.output).write_text(s+"\n",encoding="utf-8")
    print(s)
if __name__=="__main__": main()
