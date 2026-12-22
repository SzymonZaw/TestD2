"""M12: robust diagnosis across an uncertain family of observation-channel models.

Each model is compiled into one disjoint-union CSP with a shared model selector.
A self-composed product CSP then searches for two worlds with the same observation
but different diagnoses. Search exhaustion is UNKNOWN, never IDENTIFIED.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

from multiagent_ai.m4_symbolic_diagnosis import Constraint, FiniteCSP

OFF = "__M12_INACTIVE__"


@dataclass(frozen=True)
class ChannelModel:
    name: str
    csp: FiniteCSP
    diagnosis_var: str
    observation_var: str


@dataclass(frozen=True)
class RobustResult:
    status: str
    observation: str | None
    diagnosis: str | None
    feasibility_witness: tuple[tuple[str, str], ...]
    ambiguity_left: tuple[tuple[str, str], ...]
    ambiguity_right: tuple[tuple[str, str], ...]
    visited_nodes: int
    rationale: str


def _freeze(assignment):
    return tuple(sorted(assignment.items())) if assignment is not None else ()


def compile_model_family(models: Sequence[ChannelModel]) -> FiniteCSP:
    """Compile different finite models into one exact disjoint-union CSP.

    The selector chooses exactly one model. Variables belonging to inactive
    models are forced to OFF. The selected model's diagnosis and *joint*
    observation signature are copied to common output variables.
    """
    if not models:
        raise ValueError("at least one channel model is required")
    names = [m.name for m in models]
    if len(set(names)) != len(names) or any(not n for n in names):
        raise ValueError("model names must be non-empty and unique")

    for model in models:
        if model.diagnosis_var not in model.csp.domains:
            raise ValueError(f"{model.name}: missing diagnosis variable")
        if model.observation_var not in model.csp.domains:
            raise ValueError(f"{model.name}: missing observation variable")
        if any(OFF in values for values in model.csp.domains.values()):
            raise ValueError(f"{model.name}: {OFF!r} is reserved")

    diagnosis_values = sorted({
        value for m in models for value in m.csp.domains[m.diagnosis_var]
    })
    observation_values = sorted({
        value for m in models for value in m.csp.domains[m.observation_var]
    })
    domains = {
        "model": tuple(names),
        "diagnosis": tuple(diagnosis_values),
        "observation": tuple(observation_values),
    }
    constraints: list[Constraint] = []

    for model in models:
        local = {v: f"{model.name}::{v}" for v in model.csp.domains}
        for var, values in model.csp.domains.items():
            local_name = local[var]
            domains[local_name] = tuple(values) + (OFF,)
            allowed = {(model.name, value) for value in values}
            allowed.update((other, OFF) for other in names if other != model.name)
            constraints.append(Constraint(("model", local_name), frozenset(allowed)))

        # Guard every original factor. When this model is inactive, all of its
        # variables are OFF, so the factor is satisfied without constraining
        # another model's active variables.
        for factor in model.csp.constraints:
            scope = ("model",) + tuple(local[v] for v in factor.variables)
            rows = {(model.name,) + tuple(row) for row in factor.allowed}
            rows.update(
                (other,) + (OFF,) * len(factor.variables)
                for other in names if other != model.name
            )
            constraints.append(Constraint(scope, frozenset(rows)))

        local_diag = local[model.diagnosis_var]
        diag_rows = {(model.name, value, value)
                     for value in model.csp.domains[model.diagnosis_var]}
        diag_rows.update((other, OFF, value)
                         for other in names if other != model.name
                         for value in diagnosis_values)
        constraints.append(Constraint(
            ("model", local_diag, "diagnosis"), frozenset(diag_rows)))

        local_obs = local[model.observation_var]
        obs_rows = {(model.name, value, value)
                    for value in model.csp.domains[model.observation_var]}
        obs_rows.update((other, OFF, value)
                        for other in names if other != model.name
                        for value in observation_values)
        constraints.append(Constraint(
            ("model", local_obs, "observation"), frozenset(obs_rows)))

    return FiniteCSP(domains, constraints)


def _restricted(csp: FiniteCSP, variable: str, value: str) -> FiniteCSP:
    if variable not in csp.domains or value not in csp.domains[variable]:
        raise ValueError(f"unknown {variable} value: {value}")
    return FiniteCSP(
        csp.domains,
        tuple(csp.constraints) + (
            Constraint((variable,), frozenset({(value,)})),
        ),
    )


def self_compose_for_ambiguity(csp: FiniteCSP) -> FiniteCSP:
    """Build two independent copies sharing only the observation variable.

    A final inequality factor requires different diagnoses. A satisfying
    assignment is therefore a machine-checkable ambiguity witness.
    """
    if "diagnosis" not in csp.domains or "observation" not in csp.domains:
        raise ValueError("compiled CSP needs diagnosis and observation outputs")

    domains: dict[str, tuple[str, ...]] = {"observation": csp.domains["observation"]}
    constraints: list[Constraint] = []
    for side in ("L", "R"):
        for var, values in csp.domains.items():
            if var == "observation":
                continue
            domains[f"{side}::{var}"] = values
        for factor in csp.constraints:
            scope = tuple(
                "observation" if v == "observation" else f"{side}::{v}"
                for v in factor.variables
            )
            constraints.append(Constraint(scope, factor.allowed))

    left_diag = "L::diagnosis"
    right_diag = "R::diagnosis"
    unequal = frozenset(
        (a, b) for a in csp.domains["diagnosis"]
        for b in csp.domains["diagnosis"] if a != b
    )
    constraints.append(Constraint((left_diag, right_diag), unequal))
    return FiniteCSP(domains, constraints)


def _pair_product(left: ChannelModel, right: ChannelModel,
                  observation: str) -> FiniteCSP:
    """Compose only one model pair, avoiding inactive-model variables.

    Both copies are restricted to the same observed signature. A satisfying
    assignment with unequal diagnoses is an ambiguity witness.
    """
    domains: dict[str, tuple[str, ...]] = {}
    constraints: list[Constraint] = []
    for side, model in (("L", left), ("R", right)):
        for var, values in model.csp.domains.items():
            domains[f"{side}::{var}"] = tuple(values)
        for factor in model.csp.constraints:
            constraints.append(Constraint(
                tuple(f"{side}::{var}" for var in factor.variables),
                factor.allowed,
            ))
        obs_var = f"{side}::{model.observation_var}"
        constraints.append(Constraint((obs_var,), frozenset({(observation,)})))
    constraints.append(Constraint(
        (f"L::{left.diagnosis_var}", f"R::{right.diagnosis_var}"),
        frozenset(
            (a, b)
            for a in domains[f"L::{left.diagnosis_var}"]
            for b in domains[f"R::{right.diagnosis_var}"]
            if a != b
        ),
    ))
    return FiniteCSP(domains, constraints)


def robust_diagnose(models: Sequence[ChannelModel], observation: str, *,
                    max_nodes: int = 100_000) -> RobustResult:
    """Return a certified diagnosis using pairwise self-composition.

    The global budget is shared by feasibility and all model-pair searches.
    Pairwise composition is equivalent to searching the disjoint-union
    self-product, but avoids introducing inactive copies of every model.
    """
    if max_nodes < 1:
        raise ValueError("max_nodes must be positive")
    if not models:
        raise ValueError("at least one channel model is required")

    names = [m.name for m in models]
    if len(set(names)) != len(names) or any(not n for n in names):
        raise ValueError("model names must be non-empty and unique")
    for model in models:
        if model.diagnosis_var not in model.csp.domains:
            raise ValueError(f"{model.name}: missing diagnosis variable")
        if model.observation_var not in model.csp.domains:
            raise ValueError(f"{model.name}: missing observation variable")

    visited = 0
    feasible_worlds: list[tuple[ChannelModel, dict[str, str]]] = []
    for model in models:
        if observation not in model.csp.domains[model.observation_var]:
            continue
        restricted = FiniteCSP(
            model.csp.domains,
            tuple(model.csp.constraints) + (
                Constraint((model.observation_var,), frozenset({(observation,)})),
            ),
        )
        result = restricted.find(max_nodes=max_nodes - visited)
        visited += result.visited_nodes
        if not result.complete:
            return RobustResult(
                "UNKNOWN", observation, None, (), (), (), visited,
                "Feasibility search exhausted the global node budget.",
            )
        if result.assignment is not None:
            feasible_worlds.append((model, result.assignment))
        if visited >= max_nodes and model is not models[-1]:
            return RobustResult(
                "UNKNOWN", observation, None, (), (), (), visited,
                "Feasibility search exhausted the global node budget.",
            )

    if not feasible_worlds:
        return RobustResult(
            "MODEL_VIOLATION", observation, None, (), (), (), visited,
            "No world in the closed model family generates this observation.",
        )

    first_model, first_assignment = feasible_worlds[0]
    first_diagnosis = first_assignment[first_model.diagnosis_var]

    # Every pair of models (including a model paired with itself) is checked.
    # This covers two distinct worlds from one model as well as cross-model
    # ambiguity, without compiling inactive models into a large selector CSP.
    for i, left_model in enumerate(models):
        if observation not in left_model.csp.domains[left_model.observation_var]:
            continue
        for right_model in models[i:]:
            if observation not in right_model.csp.domains[right_model.observation_var]:
                continue
            remaining = max_nodes - visited
            if remaining <= 0:
                return RobustResult(
                    "UNKNOWN", observation, first_diagnosis,
                    _freeze(first_assignment), (), (), visited,
                    "Pairwise ambiguity search exhausted the global node budget.",
                )
            product = _pair_product(left_model, right_model, observation)
            priority = [
                f"L::{left_model.diagnosis_var}",
                f"R::{right_model.diagnosis_var}",
                f"L::{left_model.observation_var}",
                f"R::{right_model.observation_var}",
            ]
            ambiguity = product.find(
                max_nodes=remaining, variable_order=priority
            )
            visited += ambiguity.visited_nodes
            if not ambiguity.complete:
                return RobustResult(
                    "UNKNOWN", observation, first_diagnosis,
                    _freeze(first_assignment), (), (), visited,
                    "Could not exclude a second diagnosis within the global node budget.",
                )
            if ambiguity.assignment is not None:
                assignment = ambiguity.assignment
                left = {
                    k[3:]: v for k, v in assignment.items()
                    if k.startswith("L::")
                }
                right = {
                    k[3:]: v for k, v in assignment.items()
                    if k.startswith("R::")
                }
                return RobustResult(
                    "AMBIGUOUS", observation, None,
                    _freeze(first_assignment), _freeze(left), _freeze(right),
                    visited,
                    "Two model-world witnesses share the observation and have different diagnoses.",
                )

    return RobustResult(
        "IDENTIFIED", observation, first_diagnosis,
        _freeze(first_assignment), (), (), visited,
        "All same-model and cross-model pairs were exhaustively checked; different diagnoses were excluded.",
    )

def _model(name: str, diagnosis: str, observation: str,
           latent_values: Sequence[str]) -> ChannelModel:
    csp = FiniteCSP(
        {"latent_channel": tuple(latent_values),
         "diagnosis": (diagnosis,),
         "joint_signature": (observation,)},
        (),
    )
    return ChannelModel(name, csp, "diagnosis", "joint_signature")


def make_synthetic_family(collision_possible: bool,
                          external_check: bool = False) -> tuple[ChannelModel, ...]:
    """Two competing explanations with a joint (not factorized) signature."""
    shared_signature = "agents_agree|registry_agrees"
    independent_signatures = (
        ("agents_agree|registry_agrees", "agents_agree|registry_disagrees")
        if collision_possible else ("agents_agree|registry_disagrees",)
    )
    if external_check:
        # A genuinely discriminating external channel is represented by a
        # different *joint* signature, not by multiplying marginal likelihoods.
        shared_signature = "agents_agree|registry_agrees|external_shared"
        independent_signatures = ("agents_agree|registry_disagrees|external_independent",)
    shared = _model("shared_cause", "f_shared", shared_signature, ("z0",))
    independent = _model("independent_causes", "f_A+f_B",
                         independent_signatures[0],
                         ("honest", "collision") if collision_possible else ("honest",))
    # Preserve all possible joint signatures in a finite domain. The latent
    # state is linked to the signature by an explicit factor.
    if collision_possible and not external_check:
        independent_csp = FiniteCSP(
            {"latent_channel": ("honest", "collision"),
             "diagnosis": ("f_A+f_B",),
             "joint_signature": ("agents_agree|registry_disagrees",
                                 "agents_agree|registry_agrees")},
            (Constraint(("latent_channel", "joint_signature"), frozenset({
                ("honest", "agents_agree|registry_disagrees"),
                ("collision", "agents_agree|registry_agrees"),
            })),),
        )
        independent = ChannelModel("independent_causes", independent_csp,
                                   "diagnosis", "joint_signature")
    elif external_check:
        independent_csp = FiniteCSP(
            {"latent_channel": tuple(independent_signatures),
             "diagnosis": ("f_A+f_B",),
             "joint_signature": tuple(independent_signatures)},
            (Constraint(("latent_channel", "joint_signature"),
                        frozenset((x, x) for x in independent_signatures)),),
        )
        independent = ChannelModel("independent_causes", independent_csp,
                                   "diagnosis", "joint_signature")
    return shared, independent


def run_benchmark(families: int = 40, max_nodes: int = 100_000) -> dict:
    """Small deterministic factorial pilot for M12."""
    if families < 1:
        raise ValueError("families must be positive")
    rows = []
    for family in range(families):
        collision_possible = family % 2 == 1
        for external_check in (False, True):
            models = make_synthetic_family(collision_possible, external_check)
            observation = ("agents_agree|registry_agrees|external_shared"
                           if external_check else "agents_agree|registry_agrees")
            result = robust_diagnose(models, observation, max_nodes=max_nodes)
            expected = "AMBIGUOUS" if collision_possible and not external_check else "IDENTIFIED"
            rows.append({
                "family": family,
                "collision_possible": collision_possible,
                "external_check": external_check,
                "expected_status": expected,
                "status": result.status,
                "correct_status": result.status == expected,
                "visited_nodes": result.visited_nodes,
                "diagnosis": result.diagnosis,
            })
    return {
        "protocol": "m12_robust_channel_model_family_v1",
        "families": families,
        "episodes": len(rows),
        "status_accuracy": sum(r["correct_status"] for r in rows) / len(rows),
        "ambiguous_cases": sum(r["status"] == "AMBIGUOUS" for r in rows),
        "identified_cases": sum(r["status"] == "IDENTIFIED" for r in rows),
        "unknown_cases": sum(r["status"] == "UNKNOWN" for r in rows),
        "model_violation_cases": sum(r["status"] == "MODEL_VIOLATION" for r in rows),
        "rows": rows,
        "limitations": [
            "Synthetic finite CSP fixtures, not real LLM traces.",
            "The external-check channel is assumed to be genuinely discriminating by construction.",
            "The model family is closed and fully enumerated at the schema level.",
            "The benchmark tests logical correctness, not statistical calibration or scalability.",
            "A single joint signature variable deliberately avoids unjustified independence assumptions."
        ]
    }


if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser()
    parser.add_argument("--families", type=int, default=40)
    parser.add_argument("--max-nodes", type=int, default=100_000)
    parser.add_argument("--output")
    args = parser.parse_args()
    result = run_benchmark(args.families, args.max_nodes)
    rendered = json.dumps(result, indent=2, sort_keys=True)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
