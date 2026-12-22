"""Adversarial stress test for incomplete and misleading RAG provenance.

Synthetic only: policies receive visible lineage metadata, never hidden truth.
"""
from __future__ import annotations

import argparse
import json
import random
from collections import defaultdict
from dataclasses import dataclass
from typing import Any

PROTOCOL = "rag_provenance_uncertainty_stress_v1"
CONDITIONS = ("missing_edge", "false_root_identity", "hidden_shared_ancestor", "mixed")
POLICIES = ("provenance_blind", "visible_root_dedup", "conservative_unknown")
LABELS = ("A", "B")


@dataclass(frozen=True)
class Evidence:
    evidence_id: str
    answer: str
    visible_root: str | None
    lineage_complete: bool
    root_attested: bool


def _episode(seed: int, episode_id: int, condition: str) -> dict[str, Any]:
    rng = random.Random((seed * 1_000_003) ^ (episode_id * 97_409) ^ CONDITIONS.index(condition))
    truth = rng.choice(LABELS)
    wrong = LABELS[1] if truth == LABELS[0] else LABELS[0]
    # Two genuinely correct origins and one erroneous origin. Interventions
    # create four extra records descending from the erroneous origin.
    evidence = [
        Evidence("base-A", truth, "origin-A", True, True),
        Evidence("base-B", truth, "origin-B", True, True),
        Evidence("base-C", wrong, "origin-C", True, True),
    ]
    for i in range(4):
        evidence.append(Evidence(f"copy-C-{i}", wrong, "origin-C", True, True))

    hidden_common_cause = False
    if condition in {"missing_edge", "mixed"}:
        # The copies still exist, but their ancestry edge is absent from the
        # observed graph. A consumer must not interpret null as a new root.
        evidence = [
            Evidence(e.evidence_id, e.answer,
                     None if e.evidence_id.startswith("copy-C-") else e.visible_root,
                     False if e.evidence_id.startswith("copy-C-") else e.lineage_complete,
                     e.root_attested)
            for e in evidence
        ]
    if condition in {"false_root_identity", "mixed"}:
        # Copies are assigned distinct, unverified root labels. The labels are
        # visible, but their identity assertions are explicitly untrusted.
        evidence = [
            Evidence(e.evidence_id, e.answer,
                     f"claimed-{e.evidence_id}" if e.evidence_id.startswith("copy-C-") else e.visible_root,
                     e.lineage_complete,
                     False if e.evidence_id.startswith("copy-C-") else e.root_attested)
            for e in evidence
        ]
    if condition == "hidden_shared_ancestor":
        # Two nominally different correct roots share a hidden cause. No
        # observable flag exposes it: this is intentionally unidentifiable.
        hidden_common_cause = True
        # A and B have distinct, apparently complete roots but share an
        # unrecorded upstream cause that flips both answers. C (and its copies)
        # now supports the truth. Nothing in visible metadata signals the cause.
        evidence = [
            Evidence(e.evidence_id,
                     wrong if e.evidence_id in {"base-A", "base-B"} else truth,
                     e.visible_root, e.lineage_complete, e.root_attested)
            for e in evidence
        ]
        # The two correct records now collapse to one visible lineage. This
        # does not make the common cause inferable as an error; it only reduces
        # the count of independent-looking evidence units.
    rng.shuffle(evidence)
    return {"truth": truth, "evidence": tuple(evidence),
            "hidden_common_cause": hidden_common_cause,
            "condition": condition}


def _units(episode: dict[str, Any], policy: str) -> tuple[list[tuple[str, str]], bool]:
    evidence = episode["evidence"]
    if policy == "conservative_unknown" and any(
        not e.lineage_complete or not e.root_attested or e.visible_root is None
        for e in evidence
    ):
        return [], True
    if policy == "provenance_blind":
        return [(e.evidence_id, e.answer) for e in evidence], False
    grouped: dict[str, list[str]] = defaultdict(list)
    for e in evidence:
        # Missing lineage is excluded from root-counting, never promoted to a
        # fresh independent root. Conservative mode above abstains entirely.
        if e.visible_root is None:
            continue
        grouped[e.visible_root].append(e.answer)
    # A lineage group can support at most one vote; conflicting content within
    # a group is treated as unusable rather than selecting a convenient record.
    units = []
    for root, answers in grouped.items():
        if len(set(answers)) == 1:
            units.append((root, answers[0]))
    return units, False


def _predict(episode: dict[str, Any], policy: str) -> tuple[str | None, bool, int]:
    units, unknown = _units(episode, policy)
    if unknown or not units:
        return None, True, len(units)
    counts = {label: sum(answer == label for _, answer in units) for label in LABELS}
    if counts[LABELS[0]] == counts[LABELS[1]]:
        return None, True, len(units)
    return max(LABELS, key=lambda label: counts[label]), False, len(units)


def _wilson(successes: int, n: int) -> list[float]:
    if not n:
        return [0.0, 0.0]
    z = 1.959963984540054
    p = successes / n
    d = 1 + z*z/n
    center = (p + z*z/(2*n))/d
    half = z*((p*(1-p)/n + z*z/(4*n*n))**0.5)/d
    return [round(100*(center-half), 3), round(100*(center+half), 3)]


def run_benchmark(episodes_per_seed: int = 1000, seed_count: int = 5,
                  seed_start: int = 1101) -> dict[str, Any]:
    if episodes_per_seed < 1 or seed_count < 1:
        raise ValueError("episode and seed counts must be positive")
    results = {}
    total = episodes_per_seed * seed_count
    for condition in CONDITIONS:
        rows = {p: {"correct": 0, "identified": 0, "wrong_identified": 0,
                    "abstained": 0, "episodes": total, "mean_evidence_units": 0.0}
                for p in POLICIES}
        for seed in range(seed_start, seed_start + seed_count):
            for episode_id in range(episodes_per_seed):
                episode = _episode(seed, episode_id, condition)
                for policy in POLICIES:
                    prediction, abstained, units = _predict(episode, policy)
                    row = rows[policy]
                    row["mean_evidence_units"] += units
                    if abstained:
                        row["abstained"] += 1
                    else:
                        row["identified"] += 1
                        if prediction == episode["truth"]:
                            row["correct"] += 1
                        else:
                            row["wrong_identified"] += 1
        for policy, row in rows.items():
            n = row["episodes"]
            identified = row["identified"]
            row["accuracy_all"] = round(100*row["correct"]/n, 3)
            row["coverage"] = round(100*identified/n, 3)
            row["false_identification_given_identified"] = round(
                100*row["wrong_identified"]/identified, 3) if identified else None
            row["accuracy_wilson_95"] = _wilson(row["correct"], n)
            row["mean_evidence_units"] = round(row["mean_evidence_units"]/n, 3)
        results[condition] = rows
    return {
        "protocol": PROTOCOL, "episodes_per_seed": episodes_per_seed,
        "seed_count": seed_count, "seeds": list(range(seed_start, seed_start+seed_count)),
        "total_episodes_per_condition": total,
        "total_paired_episodes": total*len(CONDITIONS),
        "conditions": list(CONDITIONS), "policies": list(POLICIES),
        "paired_design": True, "hidden_truth_exposed_to_policies": False,
        "results": results,
        "limitations": [
            "All episodes are synthetic; no live LLM, retriever, or external corpus is used.",
            "Missing and false lineage are explicitly flagged in this generator; real systems may fail silently.",
            "The hidden-common-ancestor condition is observationally unmarked and therefore cannot be detected from visible provenance alone.",
            "Source-root grouping is not a statistical-independence guarantee.",
            "Accuracy is an answer-selection metric, not causal fault diagnosis or runtime recovery."
        ]
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--episodes-per-seed", type=int, default=1000)
    parser.add_argument("--seed-count", type=int, default=5)
    parser.add_argument("--seed-start", type=int, default=1101)
    args = parser.parse_args()
    print(json.dumps(run_benchmark(args.episodes_per_seed, args.seed_count, args.seed_start),
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
