import unittest

from multiagent_ai.m16_full_diagnosis import run_full_diagnosis


class M16FullDiagnosisTests(unittest.TestCase):
    def test_smoke_checks_every_unordered_pair(self):
        result = run_full_diagnosis(
            repeats=1, seeds=1, max_worlds=1000, smoke=True
        )
        self.assertEqual(result["completed_instances"], 2)
        self.assertEqual(result["skipped_instances"], 0)
        self.assertEqual(result["total_pairs"], 56)
        self.assertTrue(result["all_statuses_match"])
        self.assertTrue(result["all_csp_complete"])
        for case in result["cases"]:
            self.assertEqual(case["pair_count"], 28)
            self.assertEqual(case["status_match_rate"], 1.0)
            self.assertEqual(case["mismatch_count"], 0)
            self.assertEqual(case["csp_unknown_pairs"], 0)

    def test_world_limit_marks_instances_skipped(self):
        result = run_full_diagnosis(
            repeats=1, seeds=1, max_worlds=1, smoke=True
        )
        self.assertEqual(result["completed_instances"], 0)
        self.assertEqual(result["skipped_instances"], 2)
        self.assertEqual(result["total_pairs"], 0)


if __name__ == "__main__":
    unittest.main()
