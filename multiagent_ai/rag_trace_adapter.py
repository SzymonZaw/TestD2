"""Conservative adapter for explicitly structured RAG execution traces."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any

@dataclass(frozen=True)
class RAGAssessment:
    trace_id: str
    status: str
    evidence_count: int
    verified_count: int
    root_ids: tuple[str,...]
    unresolved_ids: tuple[str,...]
    derivation_edges: tuple[tuple[str,str],...]
    shared_ancestry_groups: tuple[tuple[str,...],...]
    warnings: tuple[str,...]

def assess_rag_trace(payload: dict[str,Any]) -> RAGAssessment:
    trace_id=str(payload.get("trace_id") or "unknown")
    steps=payload.get("steps")
    if not isinstance(steps,list):
        return RAGAssessment(trace_id,"UNKNOWN",0,0,(),(),(),(),("Missing steps array.",))
    records={}; warnings=[]
    for si,step in enumerate(steps):
        if not isinstance(step,dict): warnings.append(f"Invalid step {si}."); continue
        retrievals=step.get("retrievals",[])
        if not isinstance(retrievals,list): warnings.append(f"Invalid retrievals in step {si}."); continue
        for ri,item in enumerate(retrievals):
            if not isinstance(item,dict): warnings.append(f"Invalid retrieval {si}:{ri}."); continue
            eid=str(item.get("evidence_id") or "")
            if not eid or eid in records: warnings.append(f"Missing/duplicate evidence_id at {si}:{ri}."); continue
            records[eid]=item
    verified={}; unresolved=[]; edges=[]
    for eid,item in records.items():
        if not item.get("canonical_source_id") or not item.get("source_version") or item.get("attested") is not True:
            unresolved.append(eid); continue
        verified[eid]=item
    for eid,item in list(verified.items()):
        parent=item.get("derived_from")
        if not parent: continue
        parents=[parent] if isinstance(parent,str) else parent if isinstance(parent,list) else None
        if parents is None or any(str(p) not in records or str(p) not in verified for p in parents):
            unresolved.append(eid); verified.pop(eid,None); warnings.append(f"Unresolved derivation parent for {eid}."); continue
        edges.extend((str(p),eid) for p in parents)
    parent_map={eid:set() for eid in verified}
    for parent,child in edges:
        if parent in verified and child in verified: parent_map[child].add(parent)
    visiting=set(); memo={}; cycle=False
    def roots(eid):
        nonlocal cycle
        if eid in memo:return memo[eid]
        if eid in visiting: cycle=True; return set()
        visiting.add(eid); parents=parent_map.get(eid,set())
        result={str(verified[eid].get("canonical_source_id")) + "@" + str(verified[eid].get("source_version"))} if not parents else set().union(*(roots(p) for p in parents))
        visiting.remove(eid); memo[eid]=result; return result
    ancestry={eid:roots(eid) for eid in verified}
    if cycle: warnings.append("Cycle in derivation graph.")
    groups={}
    for eid,rs in ancestry.items():
        for root in rs: groups.setdefault(root,[]).append(eid)
    shared=tuple(sorted(tuple(sorted(v)) for v in groups.values() if len(v)>1))
    root_ids=tuple(sorted({r for rs in ancestry.values() for r in rs}))
    if not records: warnings.append("No retrieval evidence records supplied.")
    warnings.append("Distinct canonical roots do not prove statistical independence or exclude latent common causes.")
    status="VERIFIED_LINEAGE" if verified and not unresolved and not cycle else "PARTIAL" if verified else "UNKNOWN"
    return RAGAssessment(trace_id,status,len(records),len(verified),root_ids,
        tuple(sorted(set(unresolved))),tuple(sorted(set(edges))),shared,tuple(warnings))
