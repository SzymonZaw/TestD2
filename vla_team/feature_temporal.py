"""Temporal feature-space anomaly baseline for VLA perception pipelines.

The module consumes feature vectors produced by an explicitly versioned
external image/perception encoder. It does not extract image features itself
and is not evidence of semantic perception failure.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from statistics import median
from typing import Sequence


def _vector(values: tuple[float, ...], name: str) -> tuple[float, ...]:
    if not isinstance(values, tuple) or not values:
        raise ValueError(f"{name} must be a non-empty tuple")
    if any(isinstance(v, bool) or not isinstance(v, (int, float))
           or not math.isfinite(float(v)) for v in values):
        raise ValueError(f"{name} must contain finite numeric values")
    return tuple(float(v) for v in values)


@dataclass(frozen=True)
class TemporalPerceptionSample:
    episode_id: str
    robot_id: str
    step_index: int
    features: tuple[float, ...]
    previous_features: tuple[float, ...] | None
    split: str = "training_nominal"

    def __post_init__(self) -> None:
        for name in ("episode_id", "robot_id"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
        if isinstance(self.step_index, bool) or not isinstance(self.step_index, int) or self.step_index < 0:
            raise ValueError("step_index must be a non-negative integer")
        if self.split != "training_nominal":
            raise ValueError("profile fitting accepts training_nominal samples only")
        features = _vector(self.features, "features")
        if self.previous_features is None:
            raise ValueError("previous_features is required to fit temporal transitions")
        previous = _vector(self.previous_features, "previous_features")
        if len(features) != len(previous):
            raise ValueError("current and previous feature dimensions must match")


@dataclass(frozen=True)
class TemporalPerceptionScore:
    episode_id: str
    robot_id: str
    step_index: int
    feature_deviation: float
    temporal_innovation: float
    score: float
    score_definition: str = "max_robust_feature_and_delta_z_v0.1"


@dataclass(frozen=True)
class TemporalPerceptionProfile:
    feature_medians: tuple[float, ...]
    feature_scales: tuple[float, ...]
    delta_medians: tuple[float, ...]
    delta_scales: tuple[float, ...]
    saturation_z: float
    minimum_scale: float
    training_episodes: int
    training_transitions: int
    feature_extractor_id: str
    score_definition: str = "max_robust_feature_and_delta_z_v0.1"

    def __post_init__(self) -> None:
        dimensions = len(self.feature_medians)
        if dimensions < 1 or any(len(x) != dimensions for x in
                                 (self.feature_scales, self.delta_medians, self.delta_scales)):
            raise ValueError("profile coordinate dimensions must be equal and non-zero")
        if any(not math.isfinite(v) for seq in
               (self.feature_medians, self.feature_scales, self.delta_medians, self.delta_scales)
               for v in seq):
            raise ValueError("profile values must be finite")
        if any(v <= 0 for v in (*self.feature_scales, *self.delta_scales)):
            raise ValueError("profile scales must be positive")
        if not math.isfinite(self.saturation_z) or self.saturation_z <= 0:
            raise ValueError("saturation_z must be finite and positive")
        if not math.isfinite(self.minimum_scale) or self.minimum_scale <= 0:
            raise ValueError("minimum_scale must be finite and positive")
        if self.training_episodes < 2 or self.training_transitions < 2:
            raise ValueError("at least two episodes and two transitions are required")
        if not isinstance(self.feature_extractor_id, str) or not self.feature_extractor_id.strip():
            raise ValueError("feature_extractor_id must identify the frozen feature extractor")

    def score(
        self, *, episode_id: str, robot_id: str, step_index: int,
        features: tuple[float, ...], previous_features: tuple[float, ...],
        feature_extractor_id: str,
    ) -> TemporalPerceptionScore:
        for name, value in (("episode_id", episode_id), ("robot_id", robot_id)):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
        if isinstance(step_index, bool) or not isinstance(step_index, int) or step_index < 0:
            raise ValueError("step_index must be a non-negative integer")
        if feature_extractor_id != self.feature_extractor_id:
            raise ValueError("feature extractor ID does not match the fitted profile")
        current = _vector(features, "features")
        previous = _vector(previous_features, "previous_features")
        if len(current) != len(self.feature_medians) or len(previous) != len(current):
            raise ValueError("feature dimensions do not match fitted profile")
        feature_z = max(abs(x - m) / s for x, m, s in
                        zip(current, self.feature_medians, self.feature_scales))
        deltas = tuple(x - p for x, p in zip(current, previous))
        delta_z = max(abs(x - m) / s for x, m, s in
                      zip(deltas, self.delta_medians, self.delta_scales))
        score = min(1.0, max(feature_z, delta_z) / self.saturation_z)
        return TemporalPerceptionScore(
            episode_id, robot_id, step_index,
            min(1.0, feature_z / self.saturation_z),
            min(1.0, delta_z / self.saturation_z),
            score,
        )


def _robust_location_scale(columns: list[list[float]], minimum_scale: float) -> tuple[tuple[float, ...], tuple[float, ...]]:
    centers, scales = [], []
    for values in columns:
        center = median(values)
        deviations = [abs(value - center) for value in values]
        scale = 1.4826 * median(deviations)
        if scale <= 0:
            ordered = sorted(values)
            q1 = _quantile(ordered, 0.25)
            q3 = _quantile(ordered, 0.75)
            scale = (q3 - q1) / 1.349
        centers.append(center)
        scales.append(max(scale, minimum_scale))
    return tuple(centers), tuple(scales)


def _quantile(values: list[float], probability: float) -> float:
    if len(values) == 1:
        return values[0]
    position = (len(values) - 1) * probability
    low, high = math.floor(position), math.ceil(position)
    if low == high:
        return values[low]
    weight = position - low
    return values[low] * (1.0 - weight) + values[high] * weight


def fit_temporal_perception_profile(
    training_nominal: Sequence[TemporalPerceptionSample], *,
    feature_extractor_id: str, saturation_z: float = 8.0,
    minimum_scale: float = 1e-6,
) -> TemporalPerceptionProfile:
    """Fit robust feature and first-difference distributions on nominal train data."""
    if not isinstance(training_nominal, (tuple, list)) or len(training_nominal) < 2:
        raise ValueError("at least two nominal transitions are required")
    if not isinstance(feature_extractor_id, str) or not feature_extractor_id.strip():
        raise ValueError("feature_extractor_id must be non-empty and versioned")
    for name, value in (("saturation_z", saturation_z), ("minimum_scale", minimum_scale)):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)) or value <= 0:
            raise ValueError(f"{name} must be finite and positive")
    if any(not isinstance(item, TemporalPerceptionSample) for item in training_nominal):
        raise ValueError("training_nominal must contain TemporalPerceptionSample values")
    identities = [(x.episode_id, x.robot_id, x.step_index) for x in training_nominal]
    if len(set(identities)) != len(identities):
        raise ValueError("training episode/robot/step identities must be unique")
    dimension = len(training_nominal[0].features)
    if any(len(x.features) != dimension or len(x.previous_features or ()) != dimension
           for x in training_nominal):
        raise ValueError("all feature vectors must have identical dimensions")
    features = [[float(x.features[i]) for x in training_nominal] for i in range(dimension)]
    deltas = [[float(x.features[i]) - float(x.previous_features[i])
               for x in training_nominal] for i in range(dimension)]
    f_median, f_scale = _robust_location_scale(features, float(minimum_scale))
    d_median, d_scale = _robust_location_scale(deltas, float(minimum_scale))
    return TemporalPerceptionProfile(
        f_median, f_scale, d_median, d_scale, float(saturation_z),
        float(minimum_scale), len({x.episode_id for x in training_nominal}),
        len(training_nominal), feature_extractor_id,
    )
