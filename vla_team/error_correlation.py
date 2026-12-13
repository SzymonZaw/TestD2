"""Pairwise empirical binary-error association with episode-cluster bootstrap."""
from __future__ import annotations

from collections import defaultdict
import math
import random
from typing import Iterable, Sequence

from .empirical_episode import EmpiricalTeamEpisode, ERROR_TYPES


def _metrics(rows: Sequence[tuple[bool, bool]]) -> dict:
    n = len(rows)
    aa = sum(a for a, _ in rows)
    bb = sum(b for _, b in rows)
    both = sum(a and b for a, b in rows)
    a_only = sum(a and not b for a, b in rows)
    b_only = sum(not a and b for a, b in rows)
    neither = sum(not a and not b for a, b in rows)
    pa, pb = aa / n, bb / n
    phi_den = math.sqrt(pa * (1 - pa) * pb * (1 - pb))
    phi = ((both / n) - pa * pb) / phi_den if phi_den > 0 else None
    raw_num, raw_den = both * neither, a_only * b_only
    raw_or = (raw_num / raw_den if raw_den else
              (math.inf if raw_num > 0 else None))
    corrected_or = ((both + 0.5) * (neither + 0.5) /
                    ((a_only + 0.5) * (b_only + 0.5)))
    return {
        "n_episodes": n, "both_error": both, "a_only_error": a_only,
        "b_only_error": b_only, "neither_error": neither,
        "robot_a_marginal_error_rate": pa, "robot_b_marginal_error_rate": pb,
        "joint_error_rate": both / n,
        "p_b_error_given_a_error": both / aa if aa else None,
        "p_a_error_given_b_error": both / bb if bb else None,
        "phi": phi, "phi_status": "defined" if phi is not None else "undefined_one_class",
        "odds_ratio_raw": raw_or if raw_or is not None and math.isfinite(raw_or) else None,
        "odds_ratio_raw_status": ("finite" if raw_or is not None and math.isfinite(raw_or) else
                                  "infinite" if raw_or == math.inf else "undefined"),
        "odds_ratio_haldane_anscombe_0_5": corrected_or,
        "contingency": {"both": both, "a_only": a_only, "b_only": b_only, "neither": neither},
    }


def _percentile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    if not ordered:
        raise ValueError("percentile requires values")
    position = (len(ordered) - 1) * q
    low = int(math.floor(position))
    high = int(math.ceil(position))
    if low == high:
        return ordered[low]
    return ordered[low] + (ordered[high] - ordered[low]) * (position - low)


def _cluster_bootstrap(rows: Sequence[tuple[str, bool, bool]], samples: int,
                       seed: int) -> dict:
    clusters: dict[str, list[tuple[bool, bool]]] = defaultdict(list)
    for cluster, a, b in rows:
        clusters[cluster].append((a, b))
    ids = sorted(clusters)
    if samples <= 0:
        return {"method": "cluster_percentile_bootstrap", "samples_requested": samples,
                "status": "disabled"}
    if len(ids) < 2:
        return {"method": "cluster_percentile_bootstrap", "samples_requested": samples,
                "clusters": len(ids), "status": "insufficient_clusters"}
    rng = random.Random(seed)
    phi_values: list[float] = []
    joint_values: list[float] = []
    or_values: list[float] = []
    valid_phi = 0
    for _ in range(samples):
        draw: list[tuple[bool, bool]] = []
        for index, cluster_id in enumerate(rng.choices(ids, k=len(ids))):
            # Repeated draws are repeated independent cluster copies.
            draw.extend(clusters[cluster_id])
        result = _metrics(draw)
        joint_values.append(result["joint_error_rate"])
        if result["phi"] is not None:
            phi_values.append(result["phi"])
            valid_phi += 1
        or_values.append(math.log(result["odds_ratio_haldane_anscombe_0_5"]))
    return {
        "method": "cluster_percentile_bootstrap", "samples_requested": samples,
        "clusters": len(ids), "valid_phi_replicates": valid_phi,
        "phi_95ci": [_percentile(phi_values, .025), _percentile(phi_values, .975)]
                   if phi_values else None,
        "joint_error_rate_95ci": [_percentile(joint_values, .025), _percentile(joint_values, .975)],
        "corrected_log_odds_ratio_95ci": [
            _percentile(or_values, .025), _percentile(or_values, .975)],
        "status": "ok" if valid_phi == samples else "some_phi_replicates_undefined",
    }


def analyze_pairwise(episodes: Iterable[EmpiricalTeamEpisode], *,
                     bootstrap_samples: int = 2000, seed: int = 7) -> dict:
    """Analyze verified paired labels; resample independent cluster IDs, not frames."""
    episode_rows = list(episodes)
    groups: dict[tuple, list[tuple[str, bool, bool]]] = defaultdict(list)
    excluded_unverified = 0
    excluded_missing = 0
    for episode in episode_rows:
        robot_ids = sorted(episode.robots)
        for i, robot_a in enumerate(robot_ids):
            for robot_b in robot_ids[i + 1:]:
                for error_type in ERROR_TYPES:
                    left = episode.robots[robot_a].errors[error_type]
                    right = episode.robots[robot_b].errors[error_type]
                    if left.value is None or right.value is None:
                        excluded_missing += 1
                        continue
                    if left.verification_status != "verified" or right.verification_status != "verified":
                        excluded_unverified += 1
                        continue
                    model_pair = (episode.robot_model_ids.get(robot_a, episode.model_id),
                                  episode.robot_model_ids.get(robot_b, episode.model_id))
                    checkpoint_pair = (episode.robot_checkpoints.get(robot_a, episode.checkpoint_revision or "unspecified"),
                                       episode.robot_checkpoints.get(robot_b, episode.checkpoint_revision or "unspecified"))
                    key = (episode.condition, episode.task_id, episode.execution_mode,
                           model_pair, checkpoint_pair, error_type, robot_a, robot_b)
                    groups[key].append((episode.cluster_id, left.value, right.value))
    reports = []
    for key, rows in sorted(groups.items()):
        condition, task, mode, model_pair, checkpoint_pair, error_type, robot_a, robot_b = key
        values = [(a, b) for _, a, b in rows]
        metrics = _metrics(values)
        clusters = {cluster for cluster, _, _ in rows}
        metrics.update({
            "condition": condition, "task_id": task, "execution_mode": mode,
            "model_id": "|".join(model_pair), "model_pair": list(model_pair),
            "checkpoint_pair": list(checkpoint_pair), "error_type": error_type,
            "robot_a": robot_a, "robot_b": robot_b,
            "independent_clusters": len(clusters),
            "bootstrap": _cluster_bootstrap(rows, bootstrap_samples, seed),
            "marginal_matching_performed": False,
            "interpretation_note": "Marginal rates are reported; this analysis does not match or equalize competence.",
        })
        if len(rows) < 2 or len(clusters) < 2:
            metrics["sample_status"] = "insufficient_sample"
        elif metrics["phi"] is None:
            metrics["sample_status"] = "one_class_phi_undefined"
        else:
            metrics["sample_status"] = "descriptive_estimate"
        reports.append(metrics)
    return {
        "schema_version": "vla-team-error-correlation-report-0.1",
        "analysis": "verified_episode_level_pairwise_binary_error_association",
        "n_input_episodes": len(episode_rows),
        "excluded_unverified_pair_labels": excluded_unverified,
        "excluded_missing_pair_labels": excluded_missing,
        "results": reports,
        "scientific_caveats": [
            "Association is not proof of a shared causal mechanism.",
            "A shared perturbation condition does not itself establish a common-cause failure.",
            "Only verified ground-truth annotations are analyzed; missing labels are excluded pairwise.",
            "Bootstrap resamples cluster_id units, assuming clusters are independent and correctly specified.",
            "Marginal competence is reported, not equalized; use matched/stratified experimental design for causal comparisons.",
            "offline paired observations do not establish closed-loop team dependence.",
        ],
    }
