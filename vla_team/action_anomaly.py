"""Robust action-proposal anomaly scoring for backend-neutral VLA outputs.

This is an output-behaviour baseline, not a perception-failure detector.
It computes scores from action proposals only; ground-truth labels are absent
from the scoring API.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from statistics import median
from typing import Mapping

from .detectors import DetectorRecord
from .vla_interface import VLAActionProposal


@dataclass(frozen=True)
class ActionProposalSample:
    episode_id: str
    robot_id: str
    action: Mapping[str, float | tuple[float, ...]]
    split: str = "training_nominal"

    def __post_init__(self) -> None:
        for name in ("episode_id", "robot_id"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
        if self.split != "training_nominal":
            raise ValueError("action profile fitting accepts training_nominal samples only")
        if not isinstance(self.action, Mapping) or not self.action:
            raise ValueError("action must be a non-empty mapping")
        for key, value in self.action.items():
            if not isinstance(key, str) or not key.strip():
                raise ValueError("action channel names must be non-empty strings")
            values = value if isinstance(value, tuple) else (value,)
            if not values:
                raise ValueError("action channel tuples must not be empty")
            for item in values:
                if isinstance(item, bool) or not isinstance(item, (int, float)):
                    raise ValueError("action values must be numeric")
                if not math.isfinite(float(item)):
                    raise ValueError("action values must be finite")


@dataclass(frozen=True)
class ActionAnomalyScore:
    episode_id: str
    robot_id: str
    score: float
    channel_z_scores: Mapping[str, float]
    maximum_z_score: float
    score_definition: str = "max_robust_z_over_saturation_v0.1"


@dataclass(frozen=True)
class RobustActionProfile:
    channel_names: tuple[str, ...]
    channel_dimensions: tuple[int, ...]
    medians: tuple[float, ...]
    robust_scales: tuple[float, ...]
    saturation_z: float
    minimum_scale: float
    training_episodes: int
    training_samples: int
    score_definition: str = "max_robust_z_over_saturation_v0.1"

    def __post_init__(self) -> None:
        if not self.channel_names or len(set(self.channel_names)) != len(self.channel_names):
            raise ValueError("channel_names must be non-empty and unique")
        if len(self.channel_names) != len(self.channel_dimensions):
            raise ValueError("channel dimensions must match channel names")
        if any(isinstance(v, bool) or not isinstance(v, int) or v < 1 for v in self.channel_dimensions):
            raise ValueError("channel dimensions must be positive integers")
        if sum(self.channel_dimensions) != len(self.medians) or len(self.medians) != len(self.robust_scales):
            raise ValueError("profile coordinate dimensions must match")
        if any(not math.isfinite(v) for v in (*self.medians, *self.robust_scales)):
            raise ValueError("profile parameters must be finite")
        if any(v <= 0 for v in self.robust_scales):
            raise ValueError("robust scales must be positive")
        if not math.isfinite(self.saturation_z) or self.saturation_z <= 0:
            raise ValueError("saturation_z must be finite and positive")
        if not math.isfinite(self.minimum_scale) or self.minimum_scale <= 0:
            raise ValueError("minimum_scale must be finite and positive")
        if self.training_episodes < 2 or self.training_samples < 2:
            raise ValueError("at least two training episodes and samples are required")

    def score_action(
        self,
        *,
        episode_id: str,
        robot_id: str,
        action: Mapping[str, float | tuple[float, ...]],
    ) -> ActionAnomalyScore:
        sample = ActionProposalSample(episode_id, robot_id, action)
        flattened = _flatten_action(sample.action)
        if tuple(flattened) != self.channel_names:
            raise ValueError("action channel names/order do not match fitted profile")
        if any(len(flattened[name]) != dimension for name, dimension in zip(self.channel_names, self.channel_dimensions)):
            raise ValueError("action channel dimensions do not match fitted profile")
        z_scores = {}
        offset = 0
        for name, dimension in zip(self.channel_names, self.channel_dimensions):
            values = flattened[name]
            coordinate_scores = []
            for coordinate, value in enumerate(values):
                index = offset + coordinate
                coordinate_scores.append(abs(value - self.medians[index]) / self.robust_scales[index])
            z_scores[name] = max(coordinate_scores)
            offset += dimension
        maximum = max(z_scores.values())
        score = min(1.0, maximum / self.saturation_z)
        return ActionAnomalyScore(
            episode_id=episode_id,
            robot_id=robot_id,
            score=score,
            channel_z_scores=z_scores,
            maximum_z_score=maximum,
        )

    def score_proposal(self, proposal: VLAActionProposal) -> ActionAnomalyScore:
        if not isinstance(proposal, VLAActionProposal):
            raise TypeError("proposal must be a VLAActionProposal")
        return self.score_action(
            episode_id=proposal.episode_id,
            robot_id=proposal.robot_id,
            action=proposal.action,
        )


def _flatten_action(action: Mapping[str, float | tuple[float, ...]]) -> dict[str, tuple[float, ...]]:
    flattened = {}
    for name, value in action.items():
        values = value if isinstance(value, tuple) else (value,)
        flattened[name] = tuple(float(item) for item in values)
    return flattened


def fit_robust_action_profile(
    training_nominal: tuple[ActionProposalSample, ...] | list[ActionProposalSample],
    *,
    saturation_z: float = 8.0,
    minimum_scale: float = 1e-6,
) -> RobustActionProfile:
    """Fit per-channel median/MAD profile using nominal training proposals only.

    For vector-valued channels, each coordinate receives its own robust
    location/scale; the channel score is the maximum coordinate z-score.
    MAD is scaled by 1.4826. If MAD is zero, IQR/1.349 is used, then the
    explicit positive minimum_scale floor.
    """
    if not isinstance(training_nominal, (tuple, list)) or len(training_nominal) < 2:
        raise ValueError("at least two nominal training samples are required")
    if isinstance(saturation_z, bool) or not isinstance(saturation_z, (int, float)) or not math.isfinite(float(saturation_z)) or saturation_z <= 0:
        raise ValueError("saturation_z must be finite and positive")
    if isinstance(minimum_scale, bool) or not isinstance(minimum_scale, (int, float)) or not math.isfinite(float(minimum_scale)) or minimum_scale <= 0:
        raise ValueError("minimum_scale must be finite and positive")
    if any(not isinstance(item, ActionProposalSample) for item in training_nominal):
        raise ValueError("training_nominal must contain ActionProposalSample values")
    ids = [(item.episode_id, item.robot_id) for item in training_nominal]
    if len(set(ids)) != len(ids):
        raise ValueError("training episode/robot pairs must be unique")
    flattened = [_flatten_action(item.action) for item in training_nominal]
    names = tuple(flattened[0])
    dimensions = {name: len(flattened[0][name]) for name in names}
    for item in flattened[1:]:
        if tuple(item) != names or any(len(item[name]) != dimensions[name] for name in names):
            raise ValueError("all training actions must share channel names, order and dimensions")

    centers = []
    scales = []
    for name in names:
        for coordinate in range(dimensions[name]):
            values = [item[name][coordinate] for item in flattened]
            center = median(values)
            deviations = [abs(value - center) for value in values]
            mad_scale = 1.4826 * median(deviations)
            if mad_scale <= 0:
                ordered = sorted(values)
                q1 = _quantile(ordered, 0.25)
                q3 = _quantile(ordered, 0.75)
                mad_scale = (q3 - q1) / 1.349
            centers.append(center)
            scales.append(max(mad_scale, minimum_scale))
    return RobustActionProfile(
        channel_names=names,
        channel_dimensions=tuple(dimensions[name] for name in names),
        medians=tuple(centers),
        robust_scales=tuple(scales),
        saturation_z=float(saturation_z),
        minimum_scale=float(minimum_scale),
        training_episodes=len({item.episode_id for item in training_nominal}),
        training_samples=len(training_nominal),
    )


def _quantile(ordered: list[float], probability: float) -> float:
    if len(ordered) == 1:
        return ordered[0]
    position = (len(ordered) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    weight = position - lower
    return ordered[lower] * (1.0 - weight) + ordered[upper] * weight


def attach_offline_label(
    score: ActionAnomalyScore,
    *,
    failed: bool,
    split: str,
) -> DetectorRecord:
    """Attach an offline label after scoring; labels never enter score computation."""
    if not isinstance(score, ActionAnomalyScore):
        raise TypeError("score must be an ActionAnomalyScore")
    if type(failed) is not bool:
        raise ValueError("failed must be bool")
    return DetectorRecord(
        episode_id=score.episode_id,
        robot_id=score.robot_id,
        score=score.score,
        failed=failed,
        split=split,
    )
