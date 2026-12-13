import unittest

from vla_team.team_simulator import SimulationConfig, run_team_simulation
from vla_team.two_channel_experiment import (
    PerceptionNoiseConfig,
    evaluate_two_channel_experiment,
    simulate_two_channel_evidence,
)


class TwoChannelExperimentTests(unittest.TestCase):
    def make_trace(self):
        config = SimulationConfig(
            robot_ids=("r1", "r2", "r3"),
            goal_progress=9,
            max_steps=8,
            hazard_steps=(1, 3, 5, 7),
            seed=91,
        )
        return run_team_simulation(config)

    def test_seeded_sensor_evidence_is_reproducible(self):
        trace = self.make_trace()
        noise = PerceptionNoiseConfig(seed=123)
        first = simulate_two_channel_evidence(trace, noise)
        second = simulate_two_channel_evidence(trace, noise)
        self.assertEqual(first, second)
        self.assertEqual(len(first.records), len(trace.ground_truth_steps))

    def test_primary_common_miss_and_independent_cue_are_separate_channels(self):
        trace = self.make_trace()
        noise = PerceptionNoiseConfig(
            primary_sensitivity=1.0,
            primary_specificity=1.0,
            primary_common_miss_probability=1.0,
            independent_sensitivity=1.0,
            independent_specificity=1.0,
            independent_common_dropout_probability=0.0,
            independent_local_dropout_probability=0.0,
            seed=4,
        )
        result = simulate_two_channel_evidence(trace, noise)
        for record in result.records:
            if record.actual_hazard:
                self.assertEqual(record.evidence.primary_flags, (False, False, False))
                self.assertIs(record.evidence.independent_hazard_cue, True)
                self.assertTrue(record.primary_common_miss_sampled)

    def test_independent_common_dropout_is_explicitly_missing(self):
        trace = self.make_trace()
        noise = PerceptionNoiseConfig(
            independent_common_dropout_probability=1.0,
            seed=5,
        )
        result = simulate_two_channel_evidence(trace, noise)
        self.assertTrue(all(r.evidence.independent_hazard_cue is None for r in result.records))
        self.assertTrue(all(r.independent_common_dropout_sampled for r in result.records))

    def test_independent_local_sensor_dropout_is_distinct_from_common_dropout(self):
        trace = self.make_trace()
        noise = PerceptionNoiseConfig(
            primary_sensitivity=1.0,
            primary_specificity=1.0,
            primary_common_miss_probability=0.0,
            independent_sensitivity=1.0,
            independent_specificity=1.0,
            independent_common_dropout_probability=0.0,
            independent_local_dropout_probability=1.0,
            seed=6,
        )
        result = simulate_two_channel_evidence(trace, noise)
        for record in result.records:
            if record.actual_hazard:
                self.assertIs(record.evidence.independent_hazard_cue, False)
                self.assertEqual(set(record.independent_local_miss_robots), {"r1", "r2", "r3"})
                self.assertFalse(record.independent_common_dropout_sampled)

    def test_online_export_does_not_contain_ground_truth_labels(self):
        trace = simulate_two_channel_evidence(self.make_trace(), PerceptionNoiseConfig(seed=8))
        online = trace.online_dict()
        self.assertFalse(online["ground_truth_included"])
        self.assertNotIn("actual_hazard", str(online))
        self.assertNotIn("primary_common_miss_sampled", str(online))
        self.assertIn("actual_hazard", str(trace.ground_truth_dict()))

    def test_matched_baselines_and_temporal_diagnosis_are_reported_separately(self):
        trace = simulate_two_channel_evidence(self.make_trace(), PerceptionNoiseConfig(seed=19))
        report = evaluate_two_channel_experiment(trace, temporal_window=3)
        baselines = report["matched_binary_baselines"]
        self.assertEqual(set(baselines), {
            "primary_or", "primary_majority", "primary_disagreement", "independent_cue",
        })
        self.assertEqual(baselines["primary_or"]["tp"] + baselines["primary_or"]["fn"],
                         sum(r.actual_hazard for r in trace.records))
        self.assertEqual(report["temporal_set_valued_diagnosis"]["windows"],
                         len(trace.records) - 2)
        self.assertIn("not binary accuracy", report["interpretation"])

    def test_rejects_invalid_probabilities_and_window(self):
        with self.assertRaises(ValueError):
            PerceptionNoiseConfig(primary_sensitivity=1.1)
        trace = simulate_two_channel_evidence(self.make_trace())
        with self.assertRaises(ValueError):
            evaluate_two_channel_experiment(trace, temporal_window=0)


if __name__ == "__main__":
    unittest.main()
