import unittest

from vla_team.perception_dataset import (
    binary_metrics,
    conservative_alarm_threshold,
    grouped_metrics,
    split_episode_ids,
)


class PerceptionDatasetProtocolTests(unittest.TestCase):
    def test_episode_split_is_deterministic_and_disjoint(self):
        ids = [f"ep-{index}" for index in range(10)]
        first = split_episode_ids(ids, seed=17)
        second = split_episode_ids(reversed(ids), seed=17)
        self.assertEqual(first, second)
        groups = {
            split: {episode for episode, value in first.items() if value == split}
            for split in ("training_nominal", "calibration", "test")
        }
        self.assertGreaterEqual(len(groups["training_nominal"]), 2)
        self.assertGreaterEqual(len(groups["calibration"]), 1)
        self.assertGreaterEqual(len(groups["test"]), 1)
        self.assertFalse(groups["training_nominal"] & groups["calibration"])
        self.assertFalse(groups["training_nominal"] & groups["test"])
        self.assertFalse(groups["calibration"] & groups["test"])

    def test_split_rejects_too_few_or_duplicate_episodes(self):
        with self.assertRaises(ValueError):
            split_episode_ids(["a", "b", "c"], seed=1)
        with self.assertRaises(ValueError):
            split_episode_ids(["a", "b", "c", "a"], seed=1)

    def test_conservative_threshold_respects_allowed_calibration_false_alarms(self):
        scores = [0.1, 0.2, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
        threshold = conservative_alarm_threshold(scores, 0.1)
        self.assertLessEqual(sum(score >= threshold for score in scores), 1)
        self.assertGreater(threshold, 0.8)

    def test_threshold_rejects_invalid_scores(self):
        for scores, fpr in (([], 0.05), ([float("nan")], 0.05), ([0.2], 1.0)):
            with self.assertRaises(ValueError):
                conservative_alarm_threshold(scores, fpr)

    def test_binary_metrics_and_grouped_corruption_metrics(self):
        metrics = binary_metrics([False, False, True, True], [False, True, True, False])
        self.assertEqual((metrics["tp"], metrics["tn"], metrics["fp"], metrics["fn"]),
                         (1, 1, 1, 1))
        rows = [
            {"condition": "nominal", "score": 0.1},
            {"condition": "nominal", "score": 0.3},
            {"condition": "blur", "score": 0.8},
            {"condition": "blur", "score": 0.9},
        ]
        grouped = grouped_metrics(rows, 0.5)
        self.assertEqual(grouped["nominal"]["fpr"], 0.0)
        self.assertEqual(grouped["blur"]["tpr"], 1.0)


if __/name__ == "__main__":
    unittest.main()
