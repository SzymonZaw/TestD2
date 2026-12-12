"""Leakage-aware score-threshold detector baselines and evaluation.

Scores are produced by a detector; labels are used only to calibrate thresholds
or evaluate predictions. Calibration and test episodes must be disjoint.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Sequence


@dataclass(frozen=True)
class DetectorRecord:
    episode_id: str
    robot_id: str
    score: float
    failed: bool
    split: str

    def __post_init__(self) -> None:
        for name in ("episode_id", "robot_id"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
        if isinstance(self.score, bool) or not isinstance(self.score, (int, float)):
            raise ValueError("score must be numeric")
        if not math.isfinite(float(self.score)) or not 0.0 <= self.score <= 1.0:
            raise ValueError("score must be finite and in [0, 1]")
        if type(self.failed) is not bool:
            raise ValueError("failed must be bool")
        if self.split not in ("calibration", "test"):
            raise ValueError("split must be 'calibration' or 'test'")


@dataclass(frozen=True)
class ThresholdDetector:
    """Fixed threshold alarm for anomaly scores in [0, 1]."""

    threshold: float
    target_false_positive_rate: float
    calibration_episodes: int
    calibration_negatives: int
    calibration_false_positives: int
    comparator: str = "strict_greater_than"

    def __post_init__(self) -> None:
        if not math.isfinite(self.threshold) or not 0.0 <= self.threshold <= 1.0:
            raise ValueError("threshold must be finite and in [0, 1]")
        if not 0.0 <= self.target_false_positive_rate <= 1.0:
            raise ValueError("target_false_positive_rate must be in [0, 1]")
        if self.calibration_episodes < 1 or self.calibration_negatives < 1:
            raise ValueError("calibration counts must be positive")
        if not 0 <= self.calibration_false_positives <= self.calibration_negatives:
            raise ValueError("invalid calibration false-positive count")
        if self.comparator != "strict_greater_than":
            raise ValueError("unsupported comparator")

    def predict_score(self, score: float) -> bool:
        if isinstance(score, bool) or not isinstance(score, (int, float)):
            raise ValueError("score must be numeric")
        if not math.isfinite(float(score)) or not 0.0 <= score <= 1.0:
            raise ValueError("score must be finite and in [0, 1]")
        return float(score) > self.threshold

    def predict(self, records: Sequence[DetectorRecord]) -> list[bool]:
        return [self.predict_score(record.score) for record in records]


def fit_threshold_detector(
    calibration: Sequence[DetectorRecord],
    target_false_positive_rate: float = 0.05,
) -> ThresholdDetector:
    """Choose a conservative empirical threshold using calibration negatives only.

    The strict '>' comparator handles tied scores conservatively. With n
    calibration negatives, at most floor(target_fpr*n) observations are
    permitted above the selected order statistic (ties may reduce that count).
    This is an empirical calibration rule, not a population FPR guarantee.
    """
    if not calibration:
        raise ValueError("calibration data must not be empty")
    if isinstance(target_false_positive_rate, bool) or not isinstance(target_false_positive_rate, (int, float)):
        raise ValueError("target_false_positive_rate must be numeric")
    if not math.isfinite(float(target_false_positive_rate)) or not 0.0 <= target_false_positive_rate <= 1.0:
        raise ValueError("target_false_positive_rate must be finite and in [0, 1]")
    if any(not isinstance(record, DetectorRecord) for record in calibration):
        raise ValueError("calibration must contain DetectorRecord values")
    if any(record.split != "calibration" for record in calibration):
        raise ValueError("fit requires calibration split records")
    record_ids = [(record.episode_id, record.robot_id) for record in calibration]
    if len(set(record_ids)) != len(record_ids):
        raise ValueError("calibration episode/robot pairs must be unique")
    negatives = sorted((float(r.score) for r in calibration if not r.failed))
    if not negatives:
        raise ValueError("calibration requires at least one nominal example")
    allowed = math.floor(float(target_false_positive_rate) * len(negatives))
    threshold = 0.0 if allowed == len(negatives) else negatives[len(negatives) - allowed - 1]
    false_positives = sum(score > threshold for score in negatives)
    return ThresholdDetector(
        threshold=threshold,
        target_false_positive_rate=float(target_false_positive_rate),
        calibration_episodes=len({r.episode_id for r in calibration}),
        calibration_negatives=len(negatives),
        calibration_false_positives=false_positives,
    )


def evaluate_threshold_detector(
    detector: ThresholdDetector,
    calibration: Sequence[DetectorRecord],
    test: Sequence[DetectorRecord],
) -> dict:
    """Evaluate once on held-out test episodes; reject calibration/test leakage."""
    if not isinstance(detector, ThresholdDetector):
        raise TypeError("detector must be a ThresholdDetector")
    if not calibration or not test:
        raise ValueError("calibration and test data must both be non-empty")
    if any(not isinstance(r, DetectorRecord) for r in (*calibration, *test)):
        raise ValueError("all records must be DetectorRecord values")
    if any(r.split != "calibration" for r in calibration):
        raise ValueError("calibration input contains a non-calibration record")
    if any(r.split != "test" for r in test):
        raise ValueError("test input contains a non-test record")
    calibration_ids = {r.episode_id for r in calibration}
    test_ids = {r.episode_id for r in test}
    test_record_ids = [(r.episode_id, r.robot_id) for r in test]
    if len(set(test_record_ids)) != len(test_record_ids):
        raise ValueError("test episode/robot pairs must be unique")
    overlap = calibration_ids.intersection(test_ids)
    if overlap:
        raise ValueError("calibration and test episode IDs must be disjoint")
    if len({(r.episode_id, r.robot_id) for r in calibration}) != len(calibration):
        raise ValueError("calibration episode/robot pairs must be unique")

    predictions = detector.predict(test)
    truth = [r.failed for r in test]
    tp = sum(y and p for y, p in zip(truth, predictions))
    tn = sum(not y and not p for y, p in zip(truth, predictions))
    fp = sum(not y and p for y, p in zip(truth, predictions))
    fn = sum(y and not p for y, p in zip(truth, predictions))
    positives = [r.score for r in test if r.failed]
    negatives = [r.score for r in test if not r.failed]
    recall = tp / (tp + fn) if tp + fn else None
    specificity = tn / (tn + fp) if tn + fp else None
    precision = tp / (tp + fp) if tp + fp else None
    return {
        "protocol": "held_out_threshold_detector_v0.1",
        "threshold": detector.threshold,
        "comparator": detector.comparator,
        "target_calibration_false_positive_rate": detector.target_false_positive_rate,
        "calibration": {
            "episodes": detector.calibration_episodes,
            "nominal_examples": detector.calibration_negatives,
            "empirical_false_positive_rate": (
                detector.calibration_false_positives / detector.calibration_negatives
            ),
        },
        "test": {
            "episodes": len(test),
            "positive_examples": len(positives),
            "negative_examples": len(negatives),
            "tp": tp, "tn": tn, "fp": fp, "fn": fn,
            "recall": recall,
            "specificity": specificity,
            "false_positive_rate": fp / (fp + tn) if fp + tn else None,
            "precision": precision,
            "balanced_accuracy": (
                (recall + specificity) / 2
                if recall is not None and specificity is not None else None
            ),
            "mean_score_positive": sum(positives) / len(positives) if positives else None,
            "mean_score_negative": sum(negatives) / len(negatives) if negatives else None,
        },
        "limitations": [
            "Empirical calibration FPR is not a population-level guarantee.",
            "Scores must be generated without access to failure labels.",
            "This threshold baseline is not a learned or calibrated VLA detector.",
            "No causal fault identification or safety certification is implied.",
        ],
    }
