import unittest

from multiagent_ai.m15_correlated_provenance_diagnosis import (
    make_model_family, planted_observation, run_benchmark,
)
from multiagent_ai.m12_robust_channel_diagnosis import robust_diagnose


class M15Tests(unittest.TestCase):
    def test_complete_family_contains_twenty_four_models(self):
        self.assertEqual(len(make_model_family(0)), 24)

    def test_shared_channel_can_hide_distinct_causes(self):
        models = make_model_family(3)
        observation = planted_observation(
            3, "independent", "present", "current",
            "shared_collision", "exact", "exact", "trusted",
        )
        result = robust_diagnose(models, observation)
        self.assertEqual(result.status, "AMBIGUOUS")

    def test_trusted_certificate_can_restore_identifiability(self):
        models = make_model_family(2)
        observation = planted_observation(
            2, "independent", "missing", "stale",
            "honest", "exact", "exact", "trusted",
        )
        result = robust_diagnose(models, observation)
        self.assertEqual(result.status, "IDENTIFIED")
        self.assertEqual(result.diagnosis, "independent_sources+missing_lineage+stale_document")

    def test_benchmark_smoke_and_false_identification_signal(self):
        result = run_benchmark(families=1, max_nodes=100_000)
        self.assertEqual(result["cases"], 192)
        self.assertEqual(result["summaries"]["full_robust"]["unknown_rate"], 0.0)
        self.assertGreater(
            result["summaries"]["combined_naive"]["false_identification_rate_all_cases"], 0.0
        )


if __name__ == "__main__":
    unittest.main()
