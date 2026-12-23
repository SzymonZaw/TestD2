"""M17.9: sensitivity of structural diagnosis to priors and correlated channels."""
from __future__ import annotations
from dataclasses import dataclass
from itertools import product
import math
import random

from multiagent_ai.m17_8_correlated_channels import (
    WORLDS, N_STRUCTURAL_EDGES, N_QUERIES, Observation,
)

QUERY_BATCH = (0, 3)  # disable cause 0; block propagation edge b1 -> b3
THRESHOLD = 0.95
EPS = 1e-12

@dataclass(frozen=True)
class PriorSpec:
    name: str
    p_direct: float
    p_propagation: float

@dataclass(frozen=True)
class ChannelSpec:
    name: str
    p_common_report_flip: float
    p_individual_report_flip: float
    p_missing: float
    p_good_batch: float
    p_success_good: float
    p_success_bad: float

PRIORS = (
    PriorSpec("uniform", 0.50, 0.50),
    PriorSpec("sparse", 0.25, 0.20),
    PriorSpec("dense", 0.70, 0.55),
)
CHANNELS = (
    ChannelSpec("low_correlation", 0.02, 0.02, 0.05, 0.50, 0.90, 0.82),
    ChannelSpec("moderate_correlation", 0.18, 0.025, 0.08, 0.72, 0.94, 0.22),
    ChannelSpec("high_correlation", 0.38, 0.02, 0.12, 0.80, 0.98, 0.08),
)

def prior_weights(prior: PriorSpec) -> tuple[float, ...]:
    weights = []
    n_causes, n_failures = 2, 3
    normalizer = 1.0 - (1.0 - prior.p_direct) ** n_failures
    for world in WORLDS:
        direct_ones = sum(mask.bit_count() for mask in world.direct_masks)
        direct_zeros = n_causes * n_failures - direct_ones
        propagation_ones = world.propagation_mask.bit_count()
        propagation_zeros = 3 - propagation_ones
        direct = (prior.p_direct ** direct_ones
                  * (1.0-prior.p_direct) ** direct_zeros
                  / (normalizer ** n_causes))
        propagation = (prior.p_propagation ** propagation_ones
                       * (1.0-prior.p_propagation) ** propagation_zeros)
        weights.append(direct * propagation)
    total = sum(weights)
    return tuple(w / total for w in weights)

def sample_observation(world, spec: ChannelSpec, rng: random.Random) -> Observation:
    common_flip = int(rng.random() < spec.p_common_report_flip)
    reports = []
    for truth in world.provenance:
        if rng.random() < spec.p_missing:
            reports.append(-1)
        else:
            local_flip = int(rng.random() < spec.p_individual_report_flip)
            reports.append(truth ^ common_flip ^ local_flip)
    return Observation(world.baseline, tuple(reports))

def sample_interventions(world, spec: ChannelSpec, rng: random.Random) -> tuple[int, ...]:
    good = rng.random() < spec.p_good_batch
    success = spec.p_success_good if good else spec.p_success_bad
    return tuple(
        ideal if rng.random() < success else world.baseline
        for ideal in world.intervention_outputs
    )

def likelihood_report(world, observation, spec: ChannelSpec, joint: bool) -> float:
    if world.baseline != observation.baseline:
        return 0.0
    known = [(i, v) for i, v in enumerate(observation.provenance) if v != -1]
    if not known:
        return 1.0
    if joint:
        result = 0.0
        for shared, p_shared in ((0, 1-spec.p_common_report_flip),
                                 (1, spec.p_common_report_flip)):
            value = p_shared
            for i, reported in known:
                expected = world.provenance[i] ^ shared
                value *= (1-spec.p_individual_report_flip
                          if reported == expected else spec.p_individual_report_flip)
            result += value
        return result
    marginal_flip = (spec.p_common_report_flip * (1-spec.p_individual_report_flip)
                     + (1-spec.p_common_report_flip) * spec.p_individual_report_flip)
    value = 1.0
    for i, reported in known:
        value *= (1-marginal_flip if reported == world.provenance[i] else marginal_flip)
    return value

def likelihood_interventions(world, queries, outcomes, spec: ChannelSpec,
                             joint: bool) -> float:
    def conditional(success):
        value = 1.0
        for q, observed in zip(queries, outcomes):
            ideal, baseline = world.intervention_outputs[q], world.baseline
            if ideal == baseline:
                if observed != baseline:
                    return 0.0
            elif observed == ideal:
                value *= success
            elif observed == baseline:
                value *= 1-success
            else:
                return 0.0
        return value
    if joint:
        return (spec.p_good_batch * conditional(spec.p_success_good)
                + (1-spec.p_good_batch) * conditional(spec.p_success_bad))
    marginal_success = (spec.p_good_batch * spec.p_success_good
                        + (1-spec.p_good_batch) * spec.p_success_bad)
    return conditional(marginal_success)

def posterior(observation, queries, outcomes, spec: ChannelSpec,
              prior: PriorSpec, joint: bool) -> tuple[float, ...]:
    prior_p = prior_weights(prior)
    weights = [
        prior_p[i] * likelihood_report(w, observation, spec, joint)
        * likelihood_interventions(w, queries, outcomes, spec, joint)
        for i, w in enumerate(WORLDS)
    ]
    total = sum(weights)
    if total <= 0:
        raise ValueError("observation has zero probability under this model")
    return tuple(x/total for x in weights)

def score_posterior(probabilities, true_index: int) -> dict[str, float | int]:
    true = WORLDS[true_index].features
    edge_probs = [
        sum(p for p, world in zip(probabilities, WORLDS) if world.features[j])
        for j in range(N_STRUCTURAL_EDGES)
    ]
    brier = sum((p-y)**2 for p,y in zip(edge_probs,true)) / N_STRUCTURAL_EDGES
    logloss = -sum(math.log(max(EPS,p if y else 1-p))
                   for p,y in zip(edge_probs,true)) / N_STRUCTURAL_EDGES
    statuses = [
        "PRESENT" if p >= THRESHOLD else ("ABSENT" if p <= 1-THRESHOLD else "AMBIGUOUS")
        for p in edge_probs
    ]
    decided = [i for i,s in enumerate(statuses) if s != "AMBIGUOUS"]
    wrong = sum((statuses[i] == "PRESENT") != bool(true[i]) for i in decided)
    ambiguous = N_STRUCTURAL_EDGES-len(decided)
    bins = [[] for _ in range(10)]
    for p,y in zip(edge_probs,true):
        bins[min(9,int(p*10))].append((p,y))
    ece = sum(len(bucket)/N_STRUCTURAL_EDGES
              * abs(sum(p for p,_ in bucket)/len(bucket)
                    - sum(y for _,y in bucket)/len(bucket))
              for bucket in bins if bucket)
    return {
        "brier": brier, "log_loss": logloss, "ece_10": ece,
        "ambiguous_edges": ambiguous, "decided_edges": len(decided),
        "wrong_decisions": wrong,
        "false_edge_rate": wrong/len(decided) if decided else 0.0,
        "false_full_identification": int(ambiguous == 0 and wrong > 0),
        "correct_full_identification": int(ambiguous == 0 and wrong == 0),
    }

def run_sensitivity(replicates: int = 12, seed: int = 20261223) -> dict:
    if replicates < 1:
        raise ValueError("replicates must be >= 1")
    rng = random.Random(seed)
    rows = []
    for prior, channel in product(PRIORS, CHANNELS):
        weights = prior_weights(prior)
        for replicate in range(replicates):
            true_index = rng.choices(range(len(WORLDS)), weights=weights, k=1)[0]
            true_world = WORLDS[true_index]
            obs = sample_observation(true_world, channel, rng)
            all_outcomes = sample_interventions(true_world, channel, rng)
            outcomes = tuple(all_outcomes[q] for q in QUERY_BATCH)
            for inference_name, joint in (("joint", True), ("independent", False)):
                probs = posterior(obs, QUERY_BATCH, outcomes, channel, prior, joint)
                rows.append({
                    "prior": prior.name, "channel": channel.name,
                    "replicate": replicate, "inference": inference_name,
                    **score_posterior(probs, true_index),
                })
    summaries = {}
    for prior, channel in product(PRIORS, CHANNELS):
        for inference_name in ("joint", "independent"):
            group = [r for r in rows if r["prior"] == prior.name
                     and r["channel"] == channel.name
                     and r["inference"] == inference_name]
            summaries[f"{prior.name}/{channel.name}/{inference_name}"] = {
                key: sum(r[key] for r in group)/len(group)
                for key in ("brier","log_loss","ece_10","ambiguous_edges",
                            "decided_edges","false_edge_rate",
                            "false_full_identification","correct_full_identification")
            }
    deltas = []
    for prior, channel in product(PRIORS, CHANNELS):
        j = summaries[f"{prior.name}/{channel.name}/joint"]
        i = summaries[f"{prior.name}/{channel.name}/independent"]
        deltas.append({
            "prior": prior.name, "channel": channel.name,
            "brier_joint_minus_independent": j["brier"]-i["brier"],
            "logloss_joint_minus_independent": j["log_loss"]-i["log_loss"],
            "ece_joint_minus_independent": j["ece_10"]-i["ece_10"],
            "false_edge_joint_minus_independent": j["false_edge_rate"]-i["false_edge_rate"],
        })
    return {
        "world_count": len(WORLDS), "replicates_per_cell": replicates,
        "cell_count": len(PRIORS)*len(CHANNELS),
        "sample_count": len(rows)//2, "query_batch": QUERY_BATCH,
        "priors": [p.__dict__ for p in PRIORS],
        "channels": [c.__dict__ for c in CHANNELS],
        "summaries": summaries, "paired_deltas": deltas,
        "joint_brier_better_cells": sum(d["brier_joint_minus_independent"] < 0 for d in deltas),
        "joint_logloss_better_cells": sum(d["logloss_joint_minus_independent"] < 0 for d in deltas),
        "rows": rows,
    }

if __name__ == "__main__":
    result = run_sensitivity()
    print(f"worlds={result['world_count']} cells={result['cell_count']} "
          f"replicates_per_cell={result['replicates_per_cell']} "
          f"samples={result['sample_count']}")
    print(f"joint_brier_better_cells={result['joint_brier_better_cells']}/9 "
          f"joint_logloss_better_cells={result['joint_logloss_better_cells']}/9")
    for key, value in result["summaries"].items():
        print(key, "brier={:.5f} logloss={:.5f} ece={:.5f} ambiguity={:.3f} "
              "false_edges={:.4f}".format(value["brier"],value["log_loss"],
              value["ece_10"],value["ambiguous_edges"],value["false_edge_rate"]))
