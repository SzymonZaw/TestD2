import unittest

from vla_team.detectors import (
    DetectorRecord, evaluate_threshold_detector, fit_threshold_detector,
)


def record(episode, score, failed, split, robot="robot-1"):
    return DetectorRecord(episode, robot, score, failed, split)


class DetectorRecordTests(unittest.TestCase):
    def test_rejects_invalid_scores_labels_and_splits(self):
        for score in (-0.1, 1.1, float("nan"), float("inf"), True):
            with self.subTest(score=score), self.assertRaises(ValueError):
                record("ep", score, False, "calibration")
        with self.assertRaises(ValueError):
            record("ep", 0.2, 1, "calibration")
        with self.assertRaises(ValueError):
            record("ep", 0.2, False, "train")


class ThresholdCalibrationTests(unittest.TestCase):
    def test_threshold_uses_only_nominal_calibration_scores(self):
        calibration = [
            record("c1", 0.1, False, "calibration"),
            record("c2", 0.2, False, "calibration"),
            record("c3", 0.3, False, "calibration"),
            record("c4", 0.9, True, "calibration"),
        ]
        detector = fit_threshold_detector(calibration, target_false_positive_rate=0.0)
        self.assertEqual(detector.threshold, 0.3)
        self.assertFalse(detector.predict_score(0.3))
        self.assertTrue(detector.predict_score(0.31))
        self.assertEqual(detector.calibration_false_positives, 0)

    def test_target_fpr_one_handles_boundary(self):
        calibration = [
            record("c1", 0.2, False, "calibration"),
            record("c2", 0.4, False, "calibration"),
            record("c3", 0.9, True, "calibration"),
        ]
        detector = fit_threshold_detector(calibration, target_false_positive_rate=1.0)
        self.assertEqual(detector.threshold, 0.0)
        self.assertEqual(detector.calibration_false_positives, 2)

    def test_supports_multiple_robot_records_per_episode(self):
        calibration = [
            record("c1", 0.1, False, "calibration", "r1"),
            record("c1", 0.2, False, "calibration", "r2"),
            record("c2", 0.8, True, "calibration", "r1"),
        ]
        detector = fit_threshold_detector(calibration, 0.0)
        self.assertEqual(detector.calibration_episodes, 2)

    def test_requires_calibration_split_and_nominal_examples(self):
        with self.assertRaises(ValueError):
            fit_threshold_detector([record("t1", 0.2, False, "test")])
        with self.assertRaises(ValueError):
            fit_threshold_detector([record("c1", 0.8, True, "calibration")])

    def test_rejects_duplicate_episode_robot_pair(self):
        duplicate = [
            record("c1", 0.1, False, "calibration"),
            record("c1", 0.2, False, "calibration"),
        ]
        with self.assertRaises(ValueError):
            fit_threshold_detector(duplicate)


class HeldOutEvaluationTests(unittest.TestCase):
    def setUp(self):
        self.calibration = [
            record("c1", 0.1, False, "calibration"),
            record("c2", 0.2, False, "calibration"),
            record("c3", 0.8, True, "calibration"),
        ]
        self.detector = fit_threshold_detector(self.calibration, 0.0)

    def test_reports_held_out_metrics(self):
        test = [
            record("t1", 0.1, False, "test"),
            record("t2", 0.9, True, "test"),
            record("t3", 0.8, True, "test"),
            record("t4", 0.7, False, "test"),
        ]
        result = evaluate_threshold_detector(self.detector, self.calibration, test)
        self.assertEqual(result["test"]["tp"], 2)
        self.assertEqual(result["test"]["tn"], 1)
        self.assertEqual(result["test"]["fp"], 1)
        self.assertEqual(result["test"]["fn"], 0)
        self.assertAlmostEqual(result["test"]["recall"], 1.0)
        self.assertAlmostEqual(result["test"]["false_positive_rate"], 0.5)
        self.assertEqual(result["protocol"], "held_out_threshold_detector_v0.1")

    def test_rejects_episode_leakage_across_splits(self):
        test = [record("c1", 0.9, True, "test")]
        with self.assertRaises(ValueError):
            evaluate_threshold_detector(self.detector, self.calibration, test)

    def test_rejects_wrong_split_labels(self):
        with self.assertRaises(ValueError):
            evaluate_threshold_detector(
                self.detector,
                [record("x", 0.1, False, "test")],
                [record("y", 0.9, True, "test")],
            )

    def test_rejects_duplicate_robot_record_in_test(self):
        test = [
            record("t1", 0.1, False, "test"),
            record("t1", 0.2, False, "test"),
        ]
        with self.assertRaises(ValueError):
            evaluate_threshold_detector(self.detector, self.calibration, test)


if __name__ == "__main__":
    unittest.main()
