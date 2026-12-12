import unittest

from vla_team.detectors import DetectorRecord, fit_threshold_detector
from vla_team.team_detector_eval import compare_matched_team_detectors


def rec(episode, robot, score, failed, split):
    return DetectorRecord(episode, robot, score, failed, split)


class MatchedTeamDetectorTests(unittest.TestCase):
    def setUp(self):
        self.calibration = [
            rec("c1", "r1", 0.10, False, "calibration"),
            rec("c1", "r2", 0.12, False, "calibration"),
            rec("c2", "r1", 0.80, True, "calibration"),
            rec("c2", "r2", 0.85, True, "calibration"),
        ]
        self.test_a = [
            rec("t1", "r1", 0.90, True, "test"),
            rec("t1", "r2", 0.10, False, "test"),
            rec("t2", "r1", 0.10, False, "test"),
            rec("t2", "r2", 0.90, True, "test"),
            rec("t3", "r1", 0.95, True, "test"),
            rec("t3", "r2", 0.92, True, "test"),
            rec("t4", "r1", 0.05, False, "test"),
            rec("t4", "r2", 0.08, False, "test"),
        ]
        self.test_b = [
            rec("t1", "r1", 0.05, True, "test"),
            rec("t1", "r2", 0.95, False, "test"),
            rec("t2", "r1", 0.95, False, "test"),
            rec("t2", "r2", 0.05, True, "test"),
            rec("t3", "r1", 0.90, True, "test"),
            rec("t3", "r2", 0.10, True, "test"),
            rec("t4", "r1", 0.10, False, "test"),
            rec("t4", "r2", 0.05, False, "test"),
        ]
        self.detector_a = fit_threshold_detector(self.calibration, 0.0)
        self.detector_b = fit_threshold_detector(self.calibration, 0.0)

    def test_compares_methods_on_identical_failure_marginals(self):
        result = compare_matched_team_detectors({
            "action-profile-a": (self.detector_a, self.calibration, self.test_a),
            "action-profile-b": (self.detector_b, self.calibration, self.test_b),
        })
        self.assertTrue(result["ground_truth"]["identical_failure_labels_across_conditions"])
        self.assertEqual(result["ground_truth"]["failure_marginals"], {"r1": 0.5, "r2": 0.5})
        self.assertEqual(result["test_episodes"], 4)
        self.assertEqual(result["robots"], ["r1", "r2"])
        self.assertIn("team_aggregators", result["results"]["action-profile-a"])
        self.assertNotEqual(
            result["results"]["action-profile-a"]["per_robot"]["r1"]["tpr"],
            result["results"]["action-profile-b"]["per_robot"]["r1"]["tpr"],
        )

    def test_rejects_different_test_labels(self):
        changed = list(self.test_b)
        changed[0] = rec("t1", "r1", 0.05, False, "test")
        with self.assertRaises(ValueError):
            compare_matched_team_detectors({
                "a": (self.detector_a, self.calibration, self.test_a),
                "b": (self.detector_b, self.calibration, changed),
            })

    def test_rejects_different_test_episode_robot_sets(self):
        with self.assertRaises(ValueError):
            compare_matched_team_detectors({
                "a": (self.detector_a, self.calibration, self.test_a),
                "b": (self.detector_b, self.calibration, self.test_b[:-1]),
            })

    def test_requires_common_calibration_fpr(self):
        other = fit_threshold_detector(self.calibration, 0.5)
        with self.assertRaises(ValueError):
            compare_matched_team_detectors({
                "a": (self.detector_a, self.calibration, self.test_a),
                "b": (other, self.calibration, self.test_b),
            })

    def test_requires_at_least_two_conditions(self):
        with self.assertRaises(ValueError):
            compare_matched_team_detectors({
                "only": (self.detector_a, self.calibration, self.test_a),
            })

    def test_requires_at_least_two_robots(self):
        single_robot = [record for record in self.test_a if record.robot_id == "r1"]
        with self.assertRaisesRegex(ValueError, "at least two robots"):
            compare_matched_team_detectors({
                "a": (self.detector_a, self.calibration, single_robot),
                "b": (self.detector_b, self.calibration, single_robot),
            })

    def test_requires_at_least_two_test_episodes(self):
        single_episode = [record for record in self.test_a if record.episode_id == "t1"]
        with self.assertRaisesRegex(ValueError, "at least two test episodes"):
            compare_matched_team_detectors({
                "a": (self.detector_a, self.calibration, single_episode),
                "b": (self.detector_b, self.calibration, single_episode),
            })


if __name__ == "__main__":
    unittest.main()
