import unittest

from vla_team.local_fault_diagnosis import diagnose_local_camera_fault


class LocalFaultDiagnosisTests(unittest.TestCase):
    def _step(self, index, camera, ranges):
        return {
            "step_index": index,
            "camera_flags": camera,
            "independent_range_cues": ranges,
        }

    def test_persistent_single_camera_miss_is_localized(self):
        robots = ("robot-1", "robot-2")
        steps = [
            self._step(i, {"robot-1": False, "robot-2": True},
                       {"robot-1": True, "robot-2": True})
            for i in (4, 5)
        ]
        result = diagnose_local_camera_fault(steps, robots)
        self.assertEqual(result.diagnosis_status, "identified")
        self.assertEqual(result.candidate_faulty_robots, ("robot-1",))

    def test_shared_camera_miss_remains_ambiguous(self):
        robots = ("robot-1", "robot-2")
        steps = [
            self._step(i, {"robot-1": False, "robot-2": False},
                       {"robot-1": True, "robot-2": True})
            for i in (4, 5)
        ]
        result = diagnose_local_camera_fault(steps, robots)
        self.assertEqual(result.diagnosis_status, "ambiguous")
        self.assertEqual(result.candidate_faulty_robots, robots)

    def test_inadequate_independent_cue_coverage_is_unknown(self):
        robots = ("robot-1", "robot-2")
        steps = [
            self._step(i, {"robot-1": False, "robot-2": True},
                       {"robot-1": True, "robot-2": False})
            for i in (4, 5)
        ]
        result = diagnose_local_camera_fault(steps, robots)
        self.assertEqual(result.diagnosis_status, "unknown")
        self.assertEqual(result.candidate_faulty_robots, ())

    def test_transient_or_inconsistent_miss_is_not_identified(self):
        robots = ("robot-1", "robot-2")
        steps = [
            self._step(4, {"robot-1": False, "robot-2": True},
                       {"robot-1": True, "robot-2": True}),
            self._step(5, {"robot-1": True, "robot-2": False},
                       {"robot-1": True, "robot-2": True}),
        ]
        result = diagnose_local_camera_fault(steps, robots)
        self.assertEqual(result.diagnosis_status, "ambiguous")

    def test_clear_corroborated_channels_return_empty_identified_set(self):
        robots = ("robot-1", "robot-2")
        steps = [
            self._step(i, {"robot-1": True, "robot-2": True},
                       {"robot-1": True, "robot-2": True})
            for i in (4, 5)
        ]
        result = diagnose_local_camera_fault(steps, robots)
        self.assertEqual(result.diagnosis_status, "identified")
        self.assertEqual(result.candidate_faulty_robots, ())

    def test_missing_independent_range_observation_returns_unknown(self):
        robots = ("robot-1", "robot-2")
        steps = [
            self._step(i, {"robot-1": False, "robot-2": True},
                       {"robot-1": None, "robot-2": True})
            for i in (4, 5)
        ]
        result = diagnose_local_camera_fault(steps, robots)
        self.assertEqual(result.diagnosis_status, "unknown")
        self.assertEqual(result.candidate_faulty_robots, ())
        self.assertIn("unavailable", result.explanation)

    def test_nonconsecutive_window_is_rejected(self):
        robots = ("robot-1", "robot-2")
        steps = [
            self._step(4, {"robot-1": True, "robot-2": True},
                       {"robot-1": True, "robot-2": True}),
            self._step(6, {"robot-1": True, "robot-2": True},
                       {"robot-1": True, "robot-2": True}),
        ]
        with self.assertRaisesRegex(ValueError, "consecutive"):
            diagnose_local_camera_fault(steps, robots)


if __name__ == "__main__":
    unittest.main()
