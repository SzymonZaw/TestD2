"""Episode-disjoint utilities for the RGB temporal-perception dataset pilot."""
from __future__ import annotations

import math
import random
from collections import defaultdict
from typing import Iterable, Mapping, Sequence


def split_episode_ids(
    episode_ids: Iterable[str], *, seed: int,
    train_fraction: float = 0.6, calibration_fraction: float = 0.2,
) -> dict[str, str]:
    """Assign whole episodes to train/calibration/test deterministically."""
    ids = list(episode_ids)
    if any(not isinstance(x, str) or not x.strip() for x in ids):
        raise ValueError("episode IDs must be non-empty strings")
    if len(set(ids)) != len(ids):
        raise ValueError("episode IDs must be unique")
    if len(ids) < 4:
        raise ValueError("at least four episodes are required (2 train, 1 calibration, 1 test)")
    if (not math.isfinite(train_fraction) or not math.isfinite(calibration_fraction)
            or train_fraction <= 0 or calibration_fraction <= 0
            or train_fraction + calibration_fraction >= 1):
        raise ValueError("split fractions must be positive and sum to less than one")
    shuffled = sorted(ids)
    random.Random(seed).shuffle(shuffled)
    n = len(shuffled)
    n_train = max(2, int(math.floor(n * train_fraction)))
    n_cal = max(1, int(math.floor(n * calibration_fraction)))
    if n_train + n_cal >= n:
        n_train = n - 2
        n_cal = 1
    if n_train < 2 or n_cal < 1 or n - n_train - n_cal < 1:
        raise ValueError("not enough episodes for disjoint train/calibration/test splits")
    result = {}
    for episode_id in shuffled[:n_train]:
        result[episode_id] = "training_nominal"
    for episode_id in shuffled[n_train:n_train + n_cal]:
        result[episode_id] = "calibration"
    for episode_id in shuffled[n_train + n_cal:]:
        result[episode_id] = "test"
    return result


def conservative_alarm_threshold(scores: Sequence[float], target_fpr: float) -> float:
    """Choose a >= threshold allowing at most floor(target_fpr*n) calibration alarms.

    The strict nextafter boundary handles ties conservatively and avoids
    optimistic calibration claims on small samples.
    """
    if not scores:
        raise ValueError("at least one calibration score is required")
    if (isinstance(target_fpr, bool) or not isinstance(target_fpr, (int, float))
            or not math.isfinite(float(target_fpr)) or not 0 < target_fpr < 1):
        raise ValueError("target_fpr must be finite and in (0, 1)")
    values = [float(x) for x in scores]
    if any(not math.isfinite(x) or x < 0 or x > 1 for x in values):
        raise ValueError("scores must be finite and in [0, 1]")
    ordered = sorted(values)
    allowed = int(math.floor(float(target_fpr) * len(ordered)))
    boundary_index = len(ordered) - allowed - 1
    return math.nextafter(ordered[boundary_index], math.inf)


def binary_metrics(labels: Sequence[bool], alarms: Sequence[bool]) -> dict[str, float | int]:
    if len(labels) != len(alarms) or not labels:
        raise ValueError("labels and alarms must have equal non-zero length")
    tp = sum(y and a for y, a in zip(labels, alarms))
    tn = sum((not y) and (not a) for y, a in zip(labels, alarms))
    fp = sum((not y) and a for y, a in zip(labels, alarms))
    fn = sum(y and (not a) for y, a in zip(labels, alarms))
    positives, negatives = tp + fn, tn + fp
    return {
        "n": len(labels), "tp": tp, "tn": tn, "fp": fp, "fn": fn,
        "tpr": tp / positives if positives else 0.0,
        "fpr": fp / negatives if negatives else 0.0,
        "precision": tp / (tp + fp) if tp + fp else 0.0,
    }


def grouped_metrics(rows: Sequence[Mapping[str, object]], threshold: float) -> dict[str, dict[str, float | int]]:
    """Summarize test rows by condition; nominal is negative, corruption positive."""
    groups: dict[str, list[Mapping[str, object]]] = defaultdict(list)
    for row in rows:
        groups[str(row["condition"])].append(row)
    result = {}
    for condition, group in sorted(groups.items()):
        labels = [condition != "nominal"] * len(group)
        alarms = [float(row["score"]) >= threshold for row in group]
        result[condition] = binary_metrics(labels, alarms)
    return result
