"""M16.1 controlled modular-difference graph generator and exact enumerator."""
from __future__ import annotations
import argparse, itertools, json, random
from dataclasses import asdict, dataclass

TOPOLOGIES = ("path", "cycle", "ladder", "grid", "random_connected")

@dataclass(frozen=True, order=True)
class DifferenceConstraint:
    source: int
    target: int
    delta: int

@dataclass(frozen=True)
class M16Instance:
    n: int
    domain_size: int
    component_count: int
    topology: str
    seed: int
    components: tuple[tuple[int, ...], ...]
    constraints: tuple[DifferenceConstraint, ...]
    planted_assignment: tuple[int, ...]
    @property
    def edge_count(self): return len(self.constraints)
    @property
    def expected_solution_count(self): return self.domain_size ** self.component_count

@dataclass(frozen=True)
class PairDiagnosis:
    left: int
    right: int
    status: str
    possible_relations: tuple[str, ...]
    witness_equal: tuple[int, int] | None
    witness_different: tuple[int, int] | None
    worlds_examined: int

def _partition(n, count):
    if not 1 <= count <= n: raise ValueError("component_count must be between 1 and n")
    q, r = divmod(n, count); out=[]; start=0
    for i in range(count):
        size=q+(i<r); out.append(tuple(range(start,start+size))); start+=size
    return tuple(out)

def _grid_shape(size):
    rows=max(i for i in range(1,int(size**0.5)+1) if size%i==0)
    return rows,size//rows

def _base_edges(nodes, topology, rng):
    k=len(nodes); edges=set()
    def add(a,b):
        if a!=b: edges.add((min(a,b),max(a,b)))
    if topology=="path":
        if k<2: raise ValueError("path needs component size >= 2")
        for i in range(k-1): add(nodes[i],nodes[i+1])
    elif topology=="cycle":
        if k<3: raise ValueError("cycle needs component size >= 3")
        for i in range(k): add(nodes[i],nodes[(i+1)%k])
    elif topology=="ladder":
        if k<4 or k%2: raise ValueError("ladder needs even component size >= 4")
        w=k//2
        for i in range(w-1): add(nodes[i],nodes[i+1]); add(nodes[w+i],nodes[w+i+1])
        for i in range(w): add(nodes[i],nodes[w+i])
    elif topology=="grid":
        if k<4: raise ValueError("grid needs component size >= 4")
        rows,cols=_grid_shape(k)
        for r in range(rows):
            for c in range(cols):
                i=r*cols+c
                if c+1<cols: add(nodes[i],nodes[i+1])
                if r+1<rows: add(nodes[i],nodes[i+cols])
    elif topology=="random_connected":
        if k<2: raise ValueError("random_connected needs component size >= 2")
        for i in range(1,k): add(nodes[i],nodes[rng.randrange(i)])
    else: raise ValueError(f"unknown topology: {topology}")
    return edges

def graph_edges(n, topology, *, seed=0, component_count=1, edge_count=None):
    """Return exact-edge-count graph; topology is its connected base skeleton."""
    if n<2: raise ValueError("n must be >= 2")
    if topology not in TOPOLOGIES: raise ValueError(f"topology must be one of {TOPOLOGIES}")
    components=_partition(n,component_count); rng=random.Random(seed)
    edges=set(); pairs=[]
    for nodes in components:
        edges.update(_base_edges(nodes,topology,rng))
        pairs.extend(itertools.combinations(nodes,2))
    minimum=n-component_count
    maximum=sum(len(x)*(len(x)-1)//2 for x in components)
    target=len(edges) if edge_count is None else edge_count
    if not minimum<=target<=maximum: raise ValueError(f"edge_count must be in [{minimum}, {maximum}]")
    if target<len(edges):
        raise ValueError(f"edge_count={target} below {topology} skeleton size {len(edges)}")
    candidates=[p for p in pairs if p not in edges]; rng.shuffle(candidates)
    edges.update(candidates[:target-len(edges)])
    if len(edges)!=target: raise RuntimeError("could not realize requested edge_count")
    return tuple(sorted(edges))

def generate_instance(n=8,domain_size=3,component_count=2,topology="path",seed=0,edge_count=None):
    if domain_size<2: raise ValueError("domain_size must be >= 2")
    components=_partition(n,component_count)
    edges=graph_edges(n,topology,seed=seed,component_count=component_count,edge_count=edge_count)
    rng=random.Random(seed ^ 0x16A2026)
    planted=tuple(rng.randrange(domain_size) for _ in range(n))
    constraints=tuple(DifferenceConstraint(u,v,(planted[v]-planted[u])%domain_size) for u,v in edges)
    instance=M16Instance(n,domain_size,component_count,topology,seed,components,constraints,planted)
    validate_instance(instance)
    return instance

def validate_instance(instance):
    if instance.n<2 or instance.domain_size<2: raise ValueError("invalid dimensions")
    if len(instance.components)!=instance.component_count: raise ValueError("component count mismatch")
    flattened=[v for c in instance.components for v in c]
    if sorted(flattened)!=list(range(instance.n)): raise ValueError("components must partition nodes")
    if len(instance.planted_assignment)!=instance.n: raise ValueError("planted assignment length mismatch")
    comp_of={v:i for i,c in enumerate(instance.components) for v in c}
    seen=set(); adj={v:set() for v in range(instance.n)}
    for x in instance.constraints:
        u,v=x.source,x.target
        if not (0<=u<instance.n and 0<=v<instance.n) or u==v: raise ValueError("invalid edge")
        if comp_of[u]!=comp_of[v]: raise ValueError("cross-component constraint")
        edge=(min(u,v),max(u,v))
        if edge in seen: raise ValueError("duplicate edge")
        seen.add(edge); adj[u].add(v); adj[v].add(u)
        if x.delta!=(instance.planted_assignment[v]-instance.planted_assignment[u])%instance.domain_size:
            raise ValueError("constraint inconsistent with planted assignment")
    for comp in instance.components:
        reached={comp[0]}; stack=[comp[0]]
        while stack:
            u=stack.pop()
            for v in adj[u]-reached: reached.add(v); stack.append(v)
        if reached!=set(comp): raise ValueError("declared component is disconnected")

def iter_worlds(instance):
    """Enumerate all solutions by trying each component's anchor value."""
    validate_instance(instance); d=instance.domain_size
    adj={v:[] for v in range(instance.n)}
    for x in instance.constraints:
        adj[x.source].append((x.target,x.delta))
        adj[x.target].append((x.source,(-x.delta)%d))
    local_worlds=[]
    for comp in instance.components:
        local=[]; anchor=comp[0]
        for root_value in range(d):
            values={anchor:root_value}; queue=[anchor]
            for u in queue:
                for v,delta in adj[u]:
                    candidate=(values[u]+delta)%d
                    if v in values:
                        if values[v]!=candidate: raise ValueError("inconsistent cycle")
                    else: values[v]=candidate; queue.append(v)
            if set(values)!=set(comp): raise ValueError("disconnected component")
            local.append(values)
        local_worlds.append(local)
    for selected in itertools.product(*local_worlds):
        world=[0]*instance.n
        for local in selected:
            for node,value in local.items(): world[node]=value
        world=tuple(world)
        if not all((world[x.target]-world[x.source])%d==x.delta for x in instance.constraints):
            raise RuntimeError("enumerator emitted invalid assignment")
        yield world

def enumerate_worlds(instance,max_worlds=1_000_000):
    if max_worlds<1: raise ValueError("max_worlds must be positive")
    expected=instance.expected_solution_count
    if expected>max_worlds: raise ValueError(f"{expected} worlds exceed max_worlds={max_worlds}")
    worlds=tuple(iter_worlds(instance))
    if len(worlds)!=expected or len(set(worlds))!=expected:
        raise AssertionError(f"expected {expected} unique worlds, got {len(worlds)}")
    return worlds

def diagnose_pair(instance,left,right,max_worlds=1_000_000):
    if not (0<=left<instance.n and 0<=right<instance.n) or left==right:
        raise ValueError("pair must contain two distinct valid node indices")
    worlds=enumerate_worlds(instance,max_worlds)
    eq=next((w for w in worlds if w[left]==w[right]),None)
    ne=next((w for w in worlds if w[left]!=w[right]),None)
    rel=tuple(name for name,w in (("SAME_SOURCE",eq),("DIFFERENT_SOURCES",ne)) if w is not None)
    status=("AMBIGUOUS" if len(rel)==2 else "COMMON_CAUSE" if rel==("SAME_SOURCE",)
            else "DISTINCT_CAUSES" if rel==("DIFFERENT_SOURCES",) else "MODEL_VIOLATION")
    return PairDiagnosis(left,right,status,rel,(eq[left],eq[right]) if eq else None,
                         (ne[left],ne[right]) if ne else None,len(worlds))

def instance_summary(x):
    return {"n":x.n,"domain_size":x.domain_size,"component_count":x.component_count,
            "topology":x.topology,"seed":x.seed,"edge_count":x.edge_count,
            "expected_solution_count":x.expected_solution_count,
            "components":[list(c) for c in x.components]}

def run_smoke():
    rows=[]
    for topology in TOPOLOGIES:
        x=generate_instance(8,3,2,topology,41,10)
        worlds=enumerate_worlds(x)
        rows.append({**instance_summary(x),"enumerated_solution_count":len(worlds),
                     "same_component_status":diagnose_pair(x,0,1).status,
                     "cross_component_status":diagnose_pair(x,0,4).status})
    return {"protocol":"m16.1_controlled_graph_generator_and_reference_enumerator",
            "cases":rows,"all_solution_counts_match":all(
                r["enumerated_solution_count"]==r["expected_solution_count"] for r in rows),
            "limitations":["Synthetic modular-difference CSP, not empirical traces.",
                "Topology labels denote base skeletons; matched edge counts add seeded chords.",
                "No CSP solver, tree-decomposition solver, or uncertain channel model yet."]}


@dataclass(frozen=True)
class PairCSPDiagnosis:
    left: int
    right: int
    status: str
    possible_relations: tuple[str, ...]
    witness_equal: tuple[int, ...] | None
    witness_different: tuple[int, ...] | None
    solver_nodes: int
    complete: bool


def _edge_holds(a, b, edge, forward, domain_size):
    u, v, kind, delta = edge
    if kind == "difference":
        return ((b - a) % domain_size == delta) if forward else ((a - b) % domain_size == delta)
    if kind == "same":
        return a == b
    if kind == "different":
        return a != b
    raise ValueError(f"unknown CSP relation: {kind}")


def _ac3(domains, edges, domain_size):
    """Enforce arc consistency; return false when a domain becomes empty."""
    neighbors = {v: [] for v in range(len(domains))}
    queue = []
    for edge in edges:
        u, v = edge[0], edge[1]
        neighbors[u].append((v, edge, True))
        neighbors[v].append((u, edge, False))
        queue.append((u, v, edge, True))
        queue.append((v, u, edge, False))
    cursor = 0
    while cursor < len(queue):
        xi, xj, edge, forward = queue[cursor]
        cursor += 1
        revised = False
        kept = []
        for value_i in domains[xi]:
            supported = any(
                _edge_holds(value_i, value_j, edge, forward, domain_size)
                for value_j in domains[xj]
            )
            if supported:
                kept.append(value_i)
            else:
                revised = True
        if revised:
            domains[xi] = tuple(kept)
            if not kept:
                return False
            for xk, other_edge, other_forward in neighbors[xi]:
                if xk != xj:
                    queue.append((xk, xi, other_edge, not other_forward))
    return True


def solve_pair_csp(instance, left, right, same_source, max_nodes=100_000):
    """Solve one pair-constrained CSP; return (status, witness, visited_nodes).

    status is SAT, UNSAT, or UNKNOWN. UNKNOWN is returned on budget exhaustion;
    it is never converted into an identification claim.
    """
    validate_instance(instance)
    if not (0 <= left < instance.n and 0 <= right < instance.n) or left == right:
        raise ValueError("pair must contain two distinct valid node indices")
    if max_nodes < 1:
        raise ValueError("max_nodes must be positive")
    edges = [
        (c.source, c.target, "difference", c.delta)
        for c in instance.constraints
    ]
    edges.append((left, right, "same" if same_source else "different", 0))
    initial = tuple(range(instance.domain_size))
    nodes = 0
    exhausted = False

    def search(current):
        nonlocal nodes, exhausted
        if nodes >= max_nodes:
            exhausted = True
            return None
        nodes += 1
        current = list(current)
        if not _ac3(current, edges, instance.domain_size):
            return None
        if all(len(domain) == 1 for domain in current):
            assignment = tuple(domain[0] for domain in current)
            if all(
                (assignment[c.target] - assignment[c.source]) % instance.domain_size == c.delta
                for c in instance.constraints
            ):
                if (assignment[left] == assignment[right]) == same_source:
                    return assignment
            return None
        # MRV, then highest constraint degree, then stable variable index.
        degree = [0] * instance.n
        for u, v, _, _ in edges:
            degree[u] += 1
            degree[v] += 1
        variable = min(
            (i for i, domain in enumerate(current) if len(domain) > 1),
            key=lambda i: (len(current[i]), -degree[i], i),
        )
        for value in current[variable]:
            child = list(current)
            child[variable] = (value,)
            witness = search(child)
            if witness is not None:
                return witness
            if exhausted:
                return None
        return None

    witness = search([initial for _ in range(instance.n)])
    if witness is not None:
        return "SAT", witness, nodes
    return ("UNKNOWN" if exhausted else "UNSAT"), None, nodes


def diagnose_pair_csp(instance, left, right, max_nodes=100_000):
    """Run equality and disequality CSPs and combine only sound outcomes."""
    eq_status, eq_witness, eq_nodes = solve_pair_csp(
        instance, left, right, True, max_nodes=max_nodes
    )
    ne_status, ne_witness, ne_nodes = solve_pair_csp(
        instance, left, right, False, max_nodes=max_nodes
    )
    if eq_status == "SAT" and ne_status == "SAT":
        status = "AMBIGUOUS"
    elif eq_status == "SAT" and ne_status == "UNSAT":
        status = "COMMON_CAUSE"
    elif eq_status == "UNSAT" and ne_status == "SAT":
        status = "DISTINCT_CAUSES"
    elif eq_status == "UNSAT" and ne_status == "UNSAT":
        status = "MODEL_VIOLATION"
    else:
        status = "UNKNOWN"
    relations = tuple(
        name for name, result in (
            ("SAME_SOURCE", eq_status == "SAT"),
            ("DIFFERENT_SOURCES", ne_status == "SAT"),
        ) if result
    )
    return PairCSPDiagnosis(
        left, right, status, relations, eq_witness, ne_witness,
        eq_nodes + ne_nodes, eq_status != "UNKNOWN" and ne_status != "UNKNOWN",
    )


def compare_pair_methods(instance, max_worlds=1_000_000, max_nodes=100_000):
    """Compare explicit enumeration and pairwise CSP on every unordered pair."""
    rows = []
    for left in range(instance.n):
        for right in range(left + 1, instance.n):
            reference = diagnose_pair(instance, left, right, max_worlds=max_worlds)
            symbolic = diagnose_pair_csp(instance, left, right, max_nodes=max_nodes)
            rows.append({
                "left": left, "right": right,
                "reference_status": reference.status,
                "csp_status": symbolic.status,
                "status_match": reference.status == symbolic.status,
                "reference_worlds": reference.worlds_examined,
                "csp_nodes": symbolic.solver_nodes,
                "csp_complete": symbolic.complete,
            })
    return rows


def run_m162_smoke():
    cases = []
    for topology in TOPOLOGIES:
        instance = generate_instance(8, 3, 2, topology, 41, 10)
        pairs = compare_pair_methods(instance)
        cases.append({
            **instance_summary(instance),
            "pair_count": len(pairs),
            "status_match_rate": sum(row["status_match"] for row in pairs) / len(pairs),
            "csp_unknown_pairs": sum(row["csp_status"] == "UNKNOWN" for row in pairs),
            "pairs": pairs,
        })
    return {
        "protocol": "m16.2_enumeration_vs_pairwise_csp",
        "cases": cases,
        "all_statuses_match": all(
            row["status_match_rate"] == 1.0 and row["csp_unknown_pairs"] == 0
            for row in cases
        ),
        "limitations": [
            "The reference enumerator is exact for this generated modular-difference CSP.",
            "Pairwise CSP uses AC-3 plus MRV/degree backtracking, not a general-purpose SAT/SMT solver.",
            "The two CSP checks each receive their own max_nodes budget.",
            "Synthetic instances only; no empirical RAG or agent-trace provenance is represented.",
        ],
    }



def _measure_call(fn, repeats):
    """Return median wall time, median traced peak bytes, and last result."""
    import gc, statistics, time, tracemalloc
    fn()  # warm-up: exclude one-time interpreter/cache initialization
    durations=[]; peaks=[]; result=None
    for _ in range(repeats):
        gc.collect()
        tracemalloc.start()
        start=time.perf_counter()
        result=fn()
        durations.append(time.perf_counter()-start)
        _, peak=tracemalloc.get_traced_memory()
        tracemalloc.stop()
        peaks.append(peak)
    return statistics.median(durations), int(statistics.median(peaks)), result


def _m163_cases(smoke=False):
    if smoke:
        return [(8,2,1),(8,3,2),(16,3,4)]
    return [
        (8,2,1),(8,3,2),(8,4,4),
        (16,2,2),(16,3,4),(16,4,8),
        (32,2,4),(32,3,6),(32,4,8),
        (64,2,8),(64,3,8),(64,4,8),
    ]


def run_m163_scaling(repeats=3, max_worlds=10_000, smoke=False):
    """Paired scaling benchmark: exact enumeration versus pairwise CSP.

    Each instance is tested on one within-component pair and, when available,
    one cross-component pair. Timings are descriptive, not correctness claims.
    """
    if repeats < 1:
        raise ValueError("repeats must be positive")
    rows=[]
    for case_index,(n,d,c) in enumerate(_m163_cases(smoke)):
        instance=generate_instance(
            n=n, domain_size=d, component_count=c,
            topology="path", seed=160300+case_index,
        )
        expected=instance.expected_solution_count
        base_pairs=[("within_component",0,1)]
        if c>=2:
            base_pairs.append(("cross_component",0,instance.components[1][0]))
        case={
            **instance_summary(instance),
            "expected_solution_count":expected,
            "pairs":[],
        }
        if expected>max_worlds:
            case["skipped_reason"]=f"{expected} worlds exceeds max_worlds={max_worlds}"
            rows.append(case)
            continue
        for pair_kind,left,right in base_pairs:
            enum_time,enum_peak,enum_result=_measure_call(
                lambda: diagnose_pair(instance,left,right,max_worlds=max_worlds),
                repeats,
            )
            csp_time,csp_peak,csp_result=_measure_call(
                lambda: diagnose_pair_csp(instance,left,right,max_nodes=100_000),
                repeats,
            )
            rows_pair={
                "pair_kind":pair_kind,"left":left,"right":right,
                "enumeration_status":enum_result.status,
                "csp_status":csp_result.status,
                "status_match":enum_result.status==csp_result.status,
                "enumeration_median_seconds":enum_time,
                "csp_median_seconds":csp_time,
                "enumeration_peak_bytes":enum_peak,
                "csp_peak_bytes":csp_peak,
                "csp_solver_nodes":csp_result.solver_nodes,
                "csp_complete":csp_result.complete,
                "time_ratio_enumeration_over_csp":(
                    enum_time/csp_time if csp_time>0 else None
                ),
                "peak_memory_ratio_enumeration_over_csp":(
                    enum_peak/csp_peak if csp_peak>0 else None
                ),
            }
            case["pairs"].append(rows_pair)
        rows.append(case)
    completed=[p for row in rows for p in row["pairs"]]
    return {
        "protocol":"m16.3_paired_scaling_enumeration_vs_pairwise_csp",
        "repeats":repeats,
        "max_worlds":max_worlds,
        "completed_instances":sum("skipped_reason" not in row for row in rows),
        "skipped_instances":sum("skipped_reason" in row for row in rows),
        "pair_count":len(completed),
        "all_statuses_match":all(p["status_match"] for p in completed),
        "all_csp_complete":all(p["csp_complete"] for p in completed),
        "cases":rows,
        "interpretation_warnings":[
            "Measurements are from one CI/runner environment and are not portable performance guarantees.",
            "tracemalloc reports Python-traced allocations, not total process RSS.",
            "The explicit enumerator materializes all worlds; its memory grows with the solution count.",
            "The CSP is specialized to the generated modular-difference constraints.",
            "This experiment varies n, domain size, and component count; it does not isolate arbitrary CSP treewidth.",
        ],
    }


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--n",type=int,default=8); p.add_argument("--domain-size",type=int,default=3)
    p.add_argument("--components",type=int,default=2); p.add_argument("--topology",choices=TOPOLOGIES,default="path")
    p.add_argument("--edge-count",type=int); p.add_argument("--seed",type=int,default=41)
    p.add_argument("--smoke",action="store_true"); p.add_argument("--compare",action="store_true"); p.add_argument("--scaling",action="store_true"); p.add_argument("--repeats",type=int,default=3); p.add_argument("--max-worlds",type=int,default=10000); a=p.parse_args()
    if a.scaling: result=run_m163_scaling(repeats=a.repeats,max_worlds=a.max_worlds)
    elif a.compare: result=run_m162_smoke()
    elif a.smoke: result=run_smoke()
    else:
        x=generate_instance(a.n,a.domain_size,a.components,a.topology,a.seed,a.edge_count)
        result={"instance":instance_summary(x),"enumerated_solution_count":len(enumerate_worlds(x)),
                "pair_0_1":asdict(diagnose_pair(x,0,1))}
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__=="__main__": main()
