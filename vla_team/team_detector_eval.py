"""Matched-marginal team comparison for independently calibrated detectors."""
from __future__ import annotations

from collections.abc import Mapping, Sequence

from .baselines import compare_team_aggregators
from .detectors import DetectorRecord, ThresholdDetector, evaluate_threshold_detector
from .statistics import estimate_error_dependence


def compare_matched_team_detectors(
    conditions: Mapping[
        str,
        tuple[ThresholdDetector, Sequence[DetectorRecord], Sequence[DetectorRecord]],
    ],
) -> dict:
    """Compare detectors on identical held-out episode/robot labels.

    Each condition supplies (fitted threshold, calibration records, test
    records). All thresholds must target the same calibration FPR. The exact
    test episode/robot keys and ground-truth labels must match across methods.
    Failure marginals are therefore identical by construction; achieved
    detector TPR/FPR and alarm dependence are reported, not assumed equal.
    """
    if not isinstance(conditions, Mapping) or len(conditions) < 2:
        raise ValueError("at least two named detector conditions are required")
    if any(not isinstance(name, str) or not name.strip() for name in conditions):
        raise ValueError("condition names must be non-empty strings")

    target_fprs = set()
    reference_keys = None
    reference_labels = None
    reports = {}
    for name, bundle in conditions.items():
        if not isinstance(bundle, tuple) or len(bundle) != 3:
            raise ValueError("each condition must be (detector, calibration, test)")
        detector, calibration, test = bundle
        if not isinstance(detector, ThresholdDetector):
            raise TypeError("each condition requires a ThresholdDetector")
        target_fprs.add(detector.target_false_positive_rate)
        # Reuse the split/leakage checks and single-detector metric calculation.
        single = evaluate_threshold_detector(detector, calibration, test)
        keys = [(record.episode_id, record.robot_id) for record in test]
        labels = [record.failed for record in test]
        if len(set(keys)) != len(keys):
            raise ValueError("test episode/robot pairs must be unique")
        if reference_keys is None:
            reference_keys, reference_labels = keys, labels
        elif set(keys) != set(reference_keys):
            raise ValueError("all conditions must use identical test episode/robot pairs")
        else:
            label_by_key = {
                (record.episode_id, record.robot_id): record.failed for record in test
            }
            reference_by_key = dict(zip(reference_keys, reference_labels))
            if any(label_by_key[key] != reference_by_key[key] for key in reference_keys):
                raise ValueError("ground-truth labels must match across detector conditions")

        robot_ids = sorted({record.robot_id for record in test})
        episode_ids = sorted({record.episode_id for record in test})
        if len(robot_ids) < 2:
            raise ValueError("team comparison requires at least two robots")
        if len(episode_ids) < 2:
            raise ValueError("team comparison requires at least two test episodes")
        by_key = {(record.episode_id, record.robot_id): record for record in test}
        predictions = {
            key: detector.predict_score(record.score) for key, record in by_key.items()
        }
        per_robot = {}
        for robot_id in robot_ids:
            pairs = [
                (by_key[(episode_id, robot_id)].failed,
                 predictions[(episode_id, robot_id)])
                for episode_id in episode_ids
                if (episode_id, robot_id) in by_key
            ]
            if len(pairs) != len(episode_ids):
                raise ValueError("every episode must contain every robot")
            tp = sum(actual and predicted for actual, predicted in pairs)
            tn = sum(not actual and not predicted for actual, predicted in pairs)
            fp = sum(not actual and predicted for actual, predicted in pairs)
            fn = sum(actual and not predicted for actual, predicted in pairs)
            per_robot[robot_id] = {
                "episodes": len(pairs),
                "failure_rate": sum(actual for actual, _ in pairs) / len(pairs),
                "alarm_rate": sum(predicted for _, predicted in pairs) / len(pairs),
                "tp": tp, "tn": tn, "fp": fp, "fn": fn,
                "tpr": tp / (tp + fn) if tp + fn else None,
                "fpr": fp / (fp + tn) if fp + tn else None,
            }
        truth_patterns = [
            tuple(by_key[(episode_id, robot_id)].failed for robot_id in robot_ids)
            for episode_id in episode_ids
        ]
        alarm_patterns = [
            tuple(predictions[(episode_id, robot_id)] for robot_id in robot_ids)
            for episode_id in episode_ids
        ]
        reports[name] = {
            "single_detector_metrics": single,
            "per_robot": per_robot,
            "empirical_failure_dependence": estimate_error_dependence(truth_patterns),
            "empirical_alarm_dependence": estimate_error_dependence(alarm_patterns),
            "team_aggregators": compare_team_aggregators(truth_patterns, alarm_patterns),
        }

    if len(target_fprs) != 1:
        raise ValueError("all detector conditions must use the same target calibration FPR")
    return {
        "protocol": "matched_test_marginals_team_detector_comparison_v0.1",
        "conditions": list(conditions),
        "target_calibration_false_positive_rate": next(iter(target_fprs)),
        "test_episodes": len({episode for episode, _ in reference_keys}),
        "robots": sorted({robot for _, robot in reference_keys}),
        "ground_truth": {
            "identical_test_episode_robot_pairs": True,
            "identical_failure_labels_across_conditions": True,
            "failure_marginals": {
                robot_id: reports[next(iter(reports))]["per_robot"][robot_id]["failure_rate"]
                for robot_id in sorted({robot for _, robot in reference_keys})
            },
        },
        "interpretation": [
            "Failure marginals are matched by evaluating every method on identical labelled test episodes.",
            "A common calibration FPR does not imply equal TPR; achieved per-robot TPR/FPR are reported.",
            "Alarm correlation is descriptive and does not establish a common causal failure.",
        ],
        "results": reports,
    }
