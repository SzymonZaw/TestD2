import unittest

from vla_team.shared_diagnosis_benchmark import (
    evaluate_shared_episodes,
    generate_shared_episodes,
    run_shared_benchmark,
    scenario_catalog,
)


class SharedDiagnosisBenchmarkTests(unittest.TestCase):
    def test_catalogue_has_explicit_s0_to_s9_scope(self):
        catalogue = scenario_catalog()
        self.assertEqual([item.scenario_id for item in catalogue], [f"S{i}" for i in range(10)])
        self.assertEqual([item.scenario_id for item in catalogue if not item.implemented], ["S7", "S9"])

    def test_generator_is_reproducible_and_keeps_truth_outside_observation(self):
        scenario = scenario_catalog()[5]
        first = generate_shared_episodes(scenario, episodes=20, seed=23)
        second = generate_shared_episodes(scenario, episodes=20, seed=23)
        self.assertEqual(first, second)
        self.assertIn("truth_hypothesis_id", first[0])
        self.assertNotIn("truth_hypothesis_id", first[0]["observed_trace"])
        self.assertEqual(len(first[0]["observed_trace"]), 1)

    def test_partial_channel_is_missing_not_clear(self):
        record = generate_shared_episodes(scenario_catalog()[8], episodes=10, seed=3)[0]
        self.assertTrue(all(row[2] is None for row in record["observed_trace"]))

    def test_paired_evaluator_uses_same_episode_ids(self):
        records = generate_shared_episodes(scenario_catalog()[5], episodes=40, seed=19)
        report = evaluate_shared_episodes(records)
        self.assertEqual(report["episodes"], 40)
        self.assertEqual(len(report["paired_episode_ids"]), 40)
        self.assertIn("joint_minus_marginal_nll", report["paired_comparison"])
        self.assertEqual(
            report["joint"]["set_valued"]["episodes"],
            report["marginal"]["set_valued"]["episodes"],
        )

    def test_full_report_marks_unimplemented_scenarios(self):
        report = run_shared_benchmark(episodes=8, seed=7)
        self.assertEqual(len(report["completed_scenarios"]), 8)
        self.assertEqual(
            [item["scenario_id"] for item in report["skipped_scenarios"]],
            ["S7", "S9"],
        )


if __name__ == "__main__":
    unittest.main()
