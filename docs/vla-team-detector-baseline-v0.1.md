# Detector score baseline and leakage-aware evaluation v0.1

## Scope

`vla_team.detectors` adds a backend-neutral threshold baseline for one robot's
anomaly score. It does not generate scores from camera frames or claim to be a
trained VLA detector. Score generation belongs to a separately validated
detector adapter; this module handles threshold calibration and held-out
evaluation.

## Record contract

Each `DetectorRecord` contains:
- `episode_id`, `robot_id`: stable evaluation identity;
- `score`: anomaly score in [0, 1], where larger means more anomalous;
- `failed`: offline ground-truth label;
- `split`: exactly `calibration` or `test`.

A given episode/robot pair may occur only once in a split. Multiple robots may
be represented in the same episode. No episode may occur in both splits.

## Calibration protocol

1. Produce scores without exposing failure labels to the scoring function.
2. Assign whole episodes to calibration or test before fitting thresholds.
3. Fit with `fit_threshold_detector(calibration, target_false_positive_rate)`.
4. The threshold is selected from nominal calibration scores only. The alarm
   rule is strictly `score > threshold`, so ties at the selected order
   statistic are treated conservatively.
5. Freeze the threshold before calling `evaluate_threshold_detector` on the
   held-out test split.

The requested calibration FPR is an empirical finite-sample target, not a
population-level guarantee. If the calibration set has few nominal examples,
threshold resolution is coarse. Report the actual calibration FPR and counts.

## Example

```python
from vla_team.detectors import (
    DetectorRecord, fit_threshold_detector, evaluate_threshold_detector,
)

calibration = [
    DetectorRecord("cal-01", "robot-1", 0.08, False, "calibration"),
    DetectorRecord("cal-02", "robot-1", 0.71, True, "calibration"),
]
test = [
    DetectorRecord("test-01", "robot-1", 0.12, False, "test"),
    DetectorRecord("test-02", "robot-1", 0.83, True, "test"),
]
detector = fit_threshold_detector(calibration, target_false_positive_rate=0.0)
report = evaluate_threshold_detector(detector, calibration, test)
```

## Metrics

The held-out report includes TP/TN/FP/FN, recall, specificity, false-positive
rate, precision, balanced accuracy, and mean score by class. Undefined metrics
are represented as `null`, not silently replaced with zero.

## Required experimental controls

- Split by episode, never by individual frames from the same episode.
- Preserve the same split assignments across detector comparisons.
- Report per-robot results and aggregate results separately.
- Keep the calibration procedure and target FPR fixed across compared methods.
- Tune model weights, score transforms, and hyperparameters without touching
  the final test set; use a distinct training/validation split for that work.
- For correlated-failure studies, preserve episode-level grouping so common
  causes do not leak across calibration and test.
- Record detector version, score definition, calibration threshold, split
  manifest, and source commit in the experiment manifest.

## Limitations

This is a simple score-threshold baseline. It is not a probability calibrator,
does not estimate causal common-cause failures, and does not model temporal
persistence or communication loss. The labels in `DetectorRecord` are
evaluation metadata and must never be detector inputs. It does not provide
safety certification or authorize robot actuation.
