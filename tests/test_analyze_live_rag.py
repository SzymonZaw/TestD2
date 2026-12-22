import unittest

from multiagent_ai.analyze_live_rag import analyze_report


class LiveRAGAnalysisTests(unittest.TestCase):
    def test_analysis_pairs_policies_and_clusters_repetitions_by_case(self):
        report = {
            "protocol": "paired_live_multiagent_rag_policy_comparison_v1",
            "benchmark_sha256": "a" * 64,
            "policies": ["p", "q"],
            "episodes": [
                {"case_id": "a", "repetition": 0, "policy": "p", "abstained": False, "exact_match": True},
                {"case_id": "a", "repetition": 1, "policy": "p", "abstained": False, "exact_match": True},
                {"case_id": "a", "repetition": 0, "policy": "q", "abstained": True, "exact_match": False},
                {"case_id": "a", "repetition": 1, "policy": "q", "abstained": True, "exact_match": False},
                {"case_id": "b", "repetition": 0, "policy": "p", "abstained": True, "exact_match": False},
                {"case_id": "b", "repetition": 0, "policy": "q", "abstained": False, "exact_match": True},
            ],
        }
        result = analyze_report(report, bootstrap_samples=300, seed=4)
        self.assertEqual(result["per_policy"]["p"]["unique_cases"], 2)
        self.assertEqual(result["paired_comparisons"]["p__vs__q"]["correctness"]["clusters"], 2)
        self.assertIn("zero coverage", " ".join(result["interpretation_limits"]))


if __name__ == "__main__":
    unittest.main()
