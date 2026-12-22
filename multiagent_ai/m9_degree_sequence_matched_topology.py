"""M9: degree-sequence-matched paired topology diagnosis benchmark."""
from __future__ import annotations
import argparse, itertools, json, random, statistics, time, tracemalloc
from pathlib import Path
from multiagent_ai import m8_paired_topology_ordering as m8
from multiagent_ai.m4_symbolic_diagnosis import Constraint, FiniteCSP

TOPOLOGIES = ("bandwidth2", "degree_preserving_rewire")

def degree_sequence(n, edges):
    d = [0] * n
    for a, b in edges:
        d[a] += 1
        d[b] += 1
    return tuple(d)

def connected(n, edges):
    adj = {i: set() for i in range(n)}
    for a, b in edges:
        adj[a].add(b); adj[b].add(a)
    seen, stack = set(), [0]
    while stack:
        v = stack.pop()
        if v not in seen:
            seen.add(v); stack.extend(adj[v] - seen)
    return len(seen) == n

def rewire_degree_preserving(n, base_edges, seed):
    edges = set(tuple(sorted(e)) for e in base_edges)
    original = degree_sequence(n, edges)
    rng = random.Random(seed ^ 0x5EED5EED)
    target, accepted, attempts = max(20, 12 * len(edges)), 0, 0
    while accepted < target and attempts < target * 100:
        attempts += 1
        (a, b), (c, d) = rng.sample(sorted(edges), 2)
        candidates = [
            (tuple(sorted((a, c))), tuple(sorted((b, d)))),
            (tuple(sorted((a, d))), tuple(sorted((b, c)))),
        ]
        rng.shuffle(candidates)
        for x, y in candidates:
            rest = edges - {(a, b), (c, d)}
            if x[0] == x[1] or y[0] == y[1] or x == y or x in rest or y in rest:
                continue
            proposal = rest | {x, y}
            if connected(n, proposal):
                edges = proposal
                accepted += 1
                break
    if degree_sequence(n, edges) != original or not connected(n, edges):
        raise AssertionError("rewiring invariant failed")
    return tuple(sorted(edges)), accepted, attempts

def build_model(n, topology, seed, *, tightness, fault_fraction, regime):
    base, faults, meta0 = m8.build_paired_model(
        n, "bandwidth2", seed, tightness=tightness,
        fault_fraction=fault_fraction, regime=regime)
    base_edges = tuple(tuple(e) for e in meta0["factor_graph_edges"])
    if topology == "bandwidth2":
        edges, swaps, attempts = base_edges, 0, 0
    elif topology == "degree_preserving_rewire":
        edges, swaps, attempts = rewire_degree_preserving(n, base_edges, seed)
    else:
        raise ValueError(topology)
    planted = tuple(meta0["planted_assignment"])
    rng = random.Random(seed + 130363)
    constraints = []
    for a, b in edges:
        pair = (planted[a], planted[b])
        comp = ("1" if pair[0] == "0" else "0",
                "1" if pair[1] == "0" else "0")
        allowed = {pair, comp}
        if tightness == .75:
            remaining = [p for p in itertools.product(("0", "1"), repeat=2)
                         if p not in allowed]
            allowed.add(rng.choice(remaining))
        constraints.append(Constraint((f"x{a}", f"x{b}"), frozenset(allowed)))
    csp = FiniteCSP(base.domains, constraints)
    order, width = m8.min_fill_order(n, edges)
    meta = {**meta0, "topology": topology, "factor_graph_edges": [list(e) for e in edges],
            "degree_sequence": list(degree_sequence(n, edges)),
            "min_fill_order": list(order), "min_fill_width": width,
            "accepted_edge_swaps": swaps, "rewire_attempts": attempts,
            "edge_overlap_with_bandwidth2": len(set(edges) & set(base_edges))}
    return csp, faults, meta

def measure(fn):
    tracemalloc.start(); start = time.perf_counter()
    try:
        value = fn(); elapsed = time.perf_counter() - start
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return value, elapsed, peak

def median_ci(values, seed, samples):
    if not values: return [None, None]
    rng = random.Random(seed)
    xs = sorted(statistics.median(rng.choices(values, k=len(values))) for _ in range(samples))
    return [round(xs[int(.025*samples)], 6), round(xs[min(samples-1, int(.975*samples))], 6)]

def run_benchmark(sizes=(8,12,16), families=30, seed=20261222,
                  max_nodes=200000, bootstrap_samples=2000):
    if families < 1: raise ValueError("families must be positive")
    rows = []
    for n in sizes:
      for tight in (.5,.75):
       for frac in (.25,.5):
        for family in range(families):
         regime = "identified" if family % 2 == 0 else "ambiguous"
         s = seed+n*100003+family*1009+int(tight*100)*17+int(frac*100)*31
         models = {t: build_model(n,t,s,tightness=tight,fault_fraction=frac,regime=regime)
                   for t in TOPOLOGIES}
         ma, mb = models["bandwidth2"][2], models["degree_preserving_rewire"][2]
         assert ma["planted_assignment"] == mb["planted_assignment"]
         assert ma["fault_variables"] == mb["fault_variables"]
         assert ma["degree_sequence"] == mb["degree_sequence"]
         pair_id = f"n{n}_t{tight}_f{frac}_r{family}"
         for topo,(csp,faults,meta) in models.items():
          enum, es, em = measure(lambda: m8.enumerate_diagnoses(csp,faults))
          strategies = {}
          for strategy in m8.STRATEGIES:
           result, sec, mem = measure(lambda st=strategy:
               m8.symbolic_diagnosis(csp,faults,st,s,max_nodes))
           strategies[strategy] = {**result,"seconds":round(sec,6),"peak_traced_bytes":mem}
          rows.append({"pair_id":pair_id,"family":family,"case_seed":s,**meta,
            "enumeration":{**enum,"seconds":round(es,6),"peak_traced_bytes":em},
            "strategies":strategies,
            "all_strategy_statuses_match":all(x["status"]==enum["status"] for x in strategies.values()),
            "all_strategies_complete":all(x["status"]!="UNKNOWN" for x in strategies.values())})
    paired = {}
    for n in sizes:
     for strategy in m8.STRATEGIES:
      groups = {}
      for row in rows:
       if row["n_variables"] == n: groups.setdefault(row["pair_id"],{})[row["topology"]] = row
      dt,dn,dw,overlap = [],[],[],[]
      for pair in groups.values():
       if len(pair)!=2: continue
       a,b=pair["bandwidth2"],pair["degree_preserving_rewire"]
       dt.append(b["strategies"][strategy]["seconds"]-a["strategies"][strategy]["seconds"])
       dn.append(b["strategies"][strategy]["visited_nodes"]-a["strategies"][strategy]["visited_nodes"])
       dw.append(b["min_fill_width"]-a["min_fill_width"])
       overlap.append(b["edge_overlap_with_bandwidth2"])
      paired[f"n{n}_{strategy}"]={
       "complete_pairs":len(dt),"median_rewired_minus_band_seconds":round(statistics.median(dt),6),
       "median_seconds_difference_95pct_bootstrap_ci":median_ci(dt,seed+n+len(strategy),bootstrap_samples),
       "median_rewired_minus_band_nodes":statistics.median(dn),
       "median_node_difference_95pct_bootstrap_ci":median_ci(dn,seed+n+71,bootstrap_samples),
       "median_min_fill_width_difference":statistics.median(dw),
       "median_edge_overlap":statistics.median(overlap),
       "rewired_faster_pair_fraction":sum(x<0 for x in dt)/len(dt)}
    summaries={}
    for n in sizes:
     for topo in TOPOLOGIES:
      sub=[r for r in rows if r["n_variables"]==n and r["topology"]==topo]
      summaries[f"{topo}_n{n}"]={
       "cases":len(sub),"median_min_fill_width":statistics.median(r["min_fill_width"] for r in sub),
       "median_valid_worlds":statistics.median(r["enumeration"]["valid_worlds"] for r in sub),
       "median_enumeration_seconds":round(statistics.median(r["enumeration"]["seconds"] for r in sub),6),
       "strategy_medians_seconds":{st:round(statistics.median(r["strategies"][st]["seconds"] for r in sub),6) for st in m8.STRATEGIES},
       "median_accepted_edge_swaps":statistics.median(r["accepted_edge_swaps"] for r in sub),
       "status_agreement_rate":sum(r["all_strategy_statuses_match"] for r in sub)/len(sub),
       "completion_rate":sum(r["all_strategies_complete"] for r in sub)/len(sub)}
    return {"protocol":"m9_degree_sequence_matched_topology_v1","seed":seed,
      "families_per_cell":families,"max_nodes_per_symbolic_query":max_nodes,
      "design":{"sizes":list(sizes),"topologies":list(TOPOLOGIES),"pairs":len(rows)//2,"cases":len(rows),
       "factors_per_graph":"2*n-3","degree_sequence":"exactly matched within every pair",
       "tightnesses":[.5,.75],"fault_fractions":[.25,.5],"regimes":["identified","ambiguous"],
       "strategies":list(m8.STRATEGIES),"rewiring":"connected simple-graph double-edge swaps"},
      "group_summaries":summaries,"paired_topology_differences":paired,
      "all_statuses_match":all(r["all_strategy_statuses_match"] for r in rows),
      "all_strategies_complete":all(r["all_strategies_complete"] for r in rows),
      "rows":rows,"limitations":[
       "Synthetic binary CSPs, not extracted provenance graphs or live LLM workflows.",
       "Degree sequence is controlled, but clustering, separators and assortativity still differ.",
       "Min-fill width is an ordering-dependent heuristic, not exact treewidth.",
       "DFS orderings are not SAT/SMT or tree-decomposition solvers.",
       "The planted generator is not empirically calibrated; accepted swap counts may vary.",
       "Bootstrap intervals describe generated paired-family variation, not production uncertainty."]}

if __name__ == "__main__":
 p=argparse.ArgumentParser()
 p.add_argument("--sizes",nargs="+",type=int,default=[8,12,16])
 p.add_argument("--families",type=int,default=30)
 p.add_argument("--seed",type=int,default=20261222)
 p.add_argument("--max-nodes",type=int,default=200000)
 p.add_argument("--bootstrap-samples",type=int,default=2000)
 p.add_argument("--output")
 a=p.parse_args()
 result=run_benchmark(tuple(a.sizes),a.families,a.seed,a.max_nodes,a.bootstrap_samples)
 rendered=json.dumps(result,indent=2,sort_keys=True)
 if a.output:
  Path(a.output).parent.mkdir(parents=True,exist_ok=True)
  Path(a.output).write_text(rendered+"\n",encoding="utf-8")
 print(rendered)
