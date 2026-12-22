"""Hierarchical factorial RAG provenance stress benchmark v4.

Synthetic only: random DAG families, controlled provenance corruption, and
independent completeness attestations. Bootstrap resamples graph families.
"""
from __future__ import annotations

import argparse
import json
import random
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

POLICIES = ("global_hold", "source_isolation", "dependency_aware_hold",
            "attested_dependency_aware_hold")
CORRUPTION_LEVELS = (0.0, 0.05, 0.10, 0.20, 0.40)
ATTESTATION_COVERAGE_LEVELS = (0.0, 1.0)


@dataclass(frozen=True)
class Node:
    node_id: str
    true_parents: tuple[str, ...]
    observed_parents: tuple[str, ...]
    true_status: str
    observed_status: str
    supports_answer: bool
    answer_correct: bool
    attestation: str  # valid, invalid, unavailable


@dataclass(frozen=True)
class Case:
    case_id: str
    family_id: str
    corruption_rate: float
    attestation_coverage: float
    nodes: tuple[Node, ...]
    latent_common_cause: bool


def _index(case):
    by_id = {n.node_id: n for n in case.nodes}
    if not by_id or len(by_id) != len(case.nodes):
        raise ValueError("Node IDs must be unique and non-empty.")
    for n in case.nodes:
        if any(p not in by_id for p in n.true_parents + n.observed_parents):
            raise ValueError("Unknown parent reference.")
    for field in ("true_parents", "observed_parents"):
        done, active = set(), set()
        def visit(k):
            if k in active:
                raise ValueError("Provenance graphs must be acyclic.")
            if k in done:
                return
            active.add(k)
            for p in getattr(by_id[k], field):
                visit(p)
            active.remove(k)
            done.add(k)
        for k in by_id:
            visit(k)
    return by_id


def _ancestors(node_id, by_id):
    seen, todo = set(), list(by_id[node_id].observed_parents)
    while todo:
        p = todo.pop()
        if p not in seen:
            seen.add(p)
            todo.extend(by_id[p].observed_parents)
    return seen


def decide(case, policy):
    if policy not in POLICIES:
        raise ValueError(policy)
    by_id = _index(case)
    supports = [n for n in case.nodes if n.supports_answer]
    if not supports:
        return "HOLD", ()
    if policy == "global_hold":
        if any(n.observed_status != "trusted" for n in case.nodes):
            return "HOLD", ()
        selected = supports
    elif policy == "source_isolation":
        selected = [n for n in supports if n.observed_status == "trusted"]
    else:
        selected = []
        for n in supports:
            lineage = {n.node_id} | _ancestors(n.node_id, by_id)
            path = [by_id[x] for x in lineage]
            if any(x.observed_status != "trusted" for x in path):
                continue
            if policy == "attested_dependency_aware_hold" and any(
                x.attestation != "valid" for x in path
            ):
                continue
            selected.append(n)
    if not selected:
        return "HOLD", ()
    return "CONTINUE", tuple(n.node_id for n in selected)


def _true_safe(node_id, by_id, memo):
    if node_id in memo:
        return memo[node_id]
    n = by_id[node_id]
    memo[node_id] = (n.true_status == "trusted" and n.answer_correct and
                     all(_true_safe(p, by_id, memo) for p in n.true_parents))
    return memo[node_id]


def _oracle(case, selected):
    by_id = _index(case)
    memo = {}
    safe_ids = [n.node_id for n in case.nodes if n.supports_answer and
                _true_safe(n.node_id, by_id, memo)]
    latent_ok = not case.latent_common_cause
    return {
        "safe_exists": bool(safe_ids) and latent_ok,
        "safe": bool(selected) and latent_ok and
                all(_true_safe(x, by_id, memo) for x in selected),
    }


def _make_family(family_id, rng):
    count = rng.randint(6, 14)
    parents = {}
    for i in range(count):
        earlier = list(range(i))
        k = rng.randint(0, min(3, len(earlier)))
        parents[i] = tuple(f"n{x:02d}" for x in rng.sample(earlier, k))
    leaves = [i for i in range(count) if not any(f"n{i:02d}" in ps for ps in parents.values())]
    supports = set(rng.sample(leaves or list(range(count)), min(len(leaves or list(range(count))), rng.randint(1, 3))))
    true_status = {i: ("invalid" if rng.random() < 0.04 else "trusted") for i in range(count)}
    correct = {i: (rng.random() >= 0.08) for i in range(count)}
    latent = rng.random() < 0.08
    return parents, supports, true_status, correct, latent


def _case_from_family(family_id, family, corruption, att_cov, rng, rep):
    parents, supports, true_status, correct, latent = family
    ncount = len(parents)
    # Add a small amount of irrelevant retrieved noise to every graph.
    noise_count = rng.randint(0, 3)
    all_ids = [f"n{i:02d}" for i in range(ncount + noise_count)]
    true_parents = {f"n{i:02d}": parents[i] for i in range(ncount)}
    for j in range(noise_count):
        true_parents[f"n{ncount+j:02d}"] = ()
    observed_parents = {}
    for node_id, ps in true_parents.items():
        observed_parents[node_id] = tuple(p for p in ps if rng.random() >= corruption)
    nodes = []
    for i, node_id in enumerate(all_ids):
        is_noise = i >= ncount
        tstatus = "unknown" if is_noise else true_status[i]
        ostatus = tstatus
        if not is_noise and tstatus == "trusted" and rng.random() < corruption:
            ostatus = rng.choice(("unknown", "invalid"))
        # A separate attester detects omitted true edges when it has coverage.
        missing = len(observed_parents[node_id]) != len(true_parents[node_id])
        if rng.random() >= att_cov:
            attestation = "unavailable"
        elif missing:
            attestation = "invalid"
        else:
            attestation = "valid"
        nodes.append(Node(
            node_id=node_id,
            true_parents=tuple(true_parents[node_id]),
            observed_parents=observed_parents[node_id],
            true_status=tstatus,
            observed_status=ostatus,
            supports_answer=(i in supports) if not is_noise else False,
            answer_correct=(False if is_noise else correct[i]),
            attestation=attestation,
        ))
    return Case(f"{family_id}-c{int(corruption*100):02d}-a{int(att_cov*100):03d}-r{rep:02d}",
                family_id, corruption, att_cov, tuple(nodes), latent)


def generate_cases(*, families=100, seed=20261222):
    if families < 2:
        raise ValueError("At least two independent graph families are required.")
    rng = random.Random(seed)
    cases = []
    for f in range(families):
        family_id = f"family-{f:04d}"
        family = _make_family(family_id, rng)
        for corruption in CORRUPTION_LEVELS:
            for att_cov in ATTESTATION_COVERAGE_LEVELS:
                cases.append(_case_from_family(family_id, family, corruption,
                                                att_cov, rng, 0))
    return cases


def _family_bootstrap(values_by_family, *, seed, samples):
    rng = random.Random(seed)
    families = sorted(values_by_family)
    estimates = []
    for _ in range(samples):
        chosen = [families[rng.randrange(len(families))] for _ in families]
        vals = [v for family in chosen for v in values_by_family[family]]
        estimates.append(sum(vals) / len(vals))
    estimates.sort()
    return [estimates[int(0.025*(samples-1))], estimates[int(0.975*(samples-1))]]


def run_benchmark(*, families=100, seed=20261222, bootstrap_samples=2000):
    cases = generate_cases(families=families, seed=seed)
    rows = []
    for case in cases:
        truth = _oracle(case, ())
        for policy in POLICIES:
            action, selected = decide(case, policy)
            scored = _oracle(case, selected)
            continued = action == "CONTINUE"
            safe = continued and scored["safe"]
            false_abstention = action == "HOLD" and truth["safe_exists"]
            rows.append({
                "case_id": case.case_id, "family_id": case.family_id,
                "corruption_rate": case.corruption_rate,
                "attestation_coverage": case.attestation_coverage,
                "policy": policy, "action": action,
                "selected": list(selected), "safe_to_continue_exists": truth["safe_exists"],
                "continuation_was_safe": bool(safe) if continued else None,
                "unsafe": bool(continued and not safe),
                "false_abstention": bool(false_abstention),
                "coverage": bool(continued), "safe_coverage": bool(safe),
            })

    summary = {}
    for policy in POLICIES:
        rr = [r for r in rows if r["policy"] == policy]
        n = len(rr)
        cont = sum(r["coverage"] for r in rr)
        unsafe = sum(r["unsafe"] for r in rr)
        summary[policy] = {
            "cases": n, "coverage": cont/n, "safe_coverage": sum(r["safe_coverage"] for r in rr)/n,
            "unsafe_continuations": unsafe, "unsafe_rate_all_cases": unsafe/n,
            "unsafe_rate_given_continue": unsafe/cont if cont else 0.0,
            "false_abstentions": sum(r["false_abstention"] for r in rr),
        }

    by_factor = {}
    for corruption in CORRUPTION_LEVELS:
        for att_cov in ATTESTATION_COVERAGE_LEVELS:
            key = f"corruption={corruption:.2f}|attestation={att_cov:.2f}"
            by_factor[key] = {}
            for policy in POLICIES:
                rr = [r for r in rows if r["policy"] == policy and
                      r["corruption_rate"] == corruption and r["attestation_coverage"] == att_cov]
                n = len(rr); cont = sum(r["coverage"] for r in rr)
                by_factor[key][policy] = {
                    "cases": n, "coverage": cont/n,
                    "safe_coverage": sum(r["safe_coverage"] for r in rr)/n,
                    "unsafe_continuations": sum(r["unsafe"] for r in rr),
                    "false_abstentions": sum(r["false_abstention"] for r in rr),
                }

    paired = {}
    for a, b in (("dependency_aware_hold", "source_isolation"),
                 ("attested_dependency_aware_hold", "dependency_aware_hold"),
                 ("attested_dependency_aware_hold", "source_isolation")):
        paired[f"{a}_vs_{b}"] = {}
        for metric in ("unsafe", "coverage", "safe_coverage", "false_abstention"):
            left = {(r["case_id"]): r for r in rows if r["policy"] == a}
            right = {(r["case_id"]): r for r in rows if r["policy"] == b}
            per_family = defaultdict(list)
            for cid in left:
                per_family[left[cid]["family_id"]].append(
                    float(left[cid][metric]) - float(right[cid][metric]))
            flat = [v for vals in per_family.values() for v in vals]
            paired[f"{a}_vs_{b}"][metric] = {
                "paired_mean_difference": sum(flat)/len(flat),
                "family_cluster_bootstrap_95_ci": _family_bootstrap(
                    per_family, seed=seed + len(paired)*37 + len(metric),
                    samples=bootstrap_samples),
                "paired_cases": len(flat), "independent_families": len(per_family),
            }

    fingerprints = {}
    for rate in CORRUPTION_LEVELS:
        for att in ATTESTATION_COVERAGE_LEVELS:
            subset = [c for c in cases if c.corruption_rate == rate and c.attestation_coverage == att]
            signatures = {json.dumps([(n.true_parents, n.observed_parents, n.true_status,
                                       n.observed_status, n.supports_answer, n.answer_correct,
                                       n.attestation) for n in c.nodes], sort_keys=True)
                          for c in subset}
            fingerprints[f"corruption={rate:.2f}|attestation={att:.2f}"] = {
                "cases": len(subset), "unique_graphs": len(signatures),
                "unique_graph_ratio": len(signatures)/len(subset),
            }
    return {
        "protocol": "hierarchical_factorial_rag_provenance_benchmark_v4",
        "scope": "synthetic random DAG families; no LLM or network calls",
        "seed": seed, "families": families, "case_count": len(cases),
        "episode_count": len(rows), "corruption_levels": list(CORRUPTION_LEVELS),
        "attestation_coverage_levels": list(ATTESTATION_COVERAGE_LEVELS),
        "policies": list(POLICIES), "summary": summary, "factorial_results": by_factor,
        "paired_differences": paired, "structural_diversity": fingerprints,
        "bootstrap_method": "paired family-cluster percentile bootstrap; all factor cells retained within sampled family",
        "limitations": [
            "Synthetic graph families and corruption mechanisms do not estimate production prevalence.",
            "The oracle sees true edges and true correctness; policies see observed metadata only.",
            "Attestations are idealized independent signals; real attester error and compromise need separate study.",
            "Latent common causes are not identifiable from graph structure alone.",
            "Correctness labels are generated, not human-adjudicated; no LLM quality or deployment safety claim follows.",
        ],
        "episodes": rows,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--families", type=int, default=100)
    p.add_argument("--seed", type=int, default=20261222)
    p.add_argument("--bootstrap-samples", type=int, default=2000)
    p.add_argument("--output")
    a = p.parse_args()
    result = run_benchmark(families=a.families, seed=a.seed,
                           bootstrap_samples=a.bootstrap_samples)
    rendered = json.dumps(result, indent=2, ensure_ascii=False)
    if a.output:
        Path(a.output).parent.mkdir(parents=True, exist_ok=True)
        Path(a.output).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
