import unittest

from vla_team.shared_episode_pipeline import run_shared_multistep_pipeline


class SharedMultistepPipelineTests(unittest.TestCase):
    def test_policies_and_allocator_share_same_episode_stream(self):
        report = run_shared_multistep_pipeline(
            seeds=(3, 5), steps=10, robots=3, hazard_period=3,
            goal_progress=4, temporal_window=3, bootstrap_samples=100,
        )
        self.assertEqual(report["schema_version"], "vla-team-shared-multistep-result-0.2")
        self.assertEqual(len(report["episodes"]), 2)
        for episode in report["episodes"]:
            self.assertEqual(len(episode["online_observations"]), 10)
            self.assertEqual(len(episode["diagnosis_and_reconfiguration"]), 10)
            self.assertEqual(
                len(episode["supervisor_policies"]),
                len(report["manifest"]["policies"]),
            )
            for index, row in enumerate(episode["diagnosis_and_reconfiguration"]):
                self.assertEqual(row["episode_id"], episode["episode_id"])
                self.assertEqual(row["step_index"], index)
                self.assertEqual(
                    row["observation_sha256"],
                    __import__("hashlib").sha256(
                        __import__("json").dumps(
                            episode["online_observations"][index],
                            sort_keys=True, separators=(",", ":"),
                        ).encode("utf-8")
                    ).hexdigest(),
                )
            self.assertTrue(all(
                result["supervisor_steps"] == 10
                for result in episode["supervisor_policies"].values()
            ))
            self.assertEqual(len(episode["offline_ground_truth"]["actual_hazards_by_step"]), 10)
            self.assertNotIn("actual_hazard", episode["online_observations"][0])
            paired = report["summary"]["role_execution_paired_delta_dynamic_minus_static"]
            self.assertIn("final_progress", paired)
            expected_delta = (
                episode["role_execution_comparison"]["dynamic"]["metrics"]["final_progress"]
                - episode["role_execution_comparison"]["static_baseline"]["metrics"]["final_progress"]
            )
            self.assertEqual(paired["final_progress"]["mean"], expected_delta / len(report["episodes"]))

    def test_role_allocator_and_static_baseline_are_reported_separately(self):
        report = run_shared_multistep_pipeline(
            seeds=(7,), steps=8, robots=2, hazard_period=2,
            goal_progress=3, bootstrap_samples=100,
        )
        role_summary = report["summary"]["role_reconfiguration"]
        self.assertIn("owner_changes", role_summary)
        self.assertEqual(
            report["summary"]["static_role_baseline"]["owner_changes"], 0
        )
        self.assertIn(
            "independent_bernoulli_dropout_per_directed_link_per_step",
            report["manifest"]["communication_assumption"],
        )


    def test_controlled_local_faults_and_operational_vetoes_are_recorded(self):
        report = run_shared_multistep_pipeline(
            seeds=(2,), steps=6, robots=3, hazard_period=2,
            goal_progress=2, bootstrap_samples=100,
            local_primary_miss_probability=1.0,
            communication_dropout_probability=1.0,
            safety_veto_probability=1.0,
        )
        episode = report["episodes"][0]
        offline = episode["offline_ground_truth"]
        self.assertEqual(offline["injected_local_primary_fault_steps"], [1, 3, 5])
        self.assertEqual(len(episode["operational_conditions"]["communication_availability_by_step"]), 6)
        self.assertEqual(len(episode["operational_conditions"]["safety_approved_by_step"]), 6)
        self.assertTrue(all(
            not available
            for step in episode["operational_conditions"]["communication_availability_by_step"]
            for available in step.values()
        ))
        self.assertTrue(all(
            not approved
            for step in episode["operational_conditions"]["safety_approved_by_step"]
            for approved in step.values()
        ))
        self.assertEqual(episode["role_execution_comparison"]["dynamic"]["metrics"]["advance_steps"], 0)
        self.assertEqual(episode["role_execution_comparison"]["static_baseline"]["metrics"]["advance_steps"], 0)

    def test_cross_channel_common_cause_is_separate_from_local_fault(self):
        report = run_shared_multistep_pipeline(
            seeds=(4,), steps=4, robots=2, hazard_period=2,
            goal_progress=1, bootstrap_samples=100,
            cross_channel_common_miss_probability=1.0,
        )
        offline = report["episodes"][0]["offline_ground_truth"]
        self.assertEqual(offline["cross_channel_common_miss_steps"], [1, 3])
        self.assertEqual(offline["injected_local_primary_fault_steps"], [])
        self.assertIn("cross_channel_common_cause", report["manifest"]["scenario_factors"])


    def test_common_primary_channel_miss_is_configurable_and_offline_labelled(self):
        report = run_shared_multistep_pipeline(
            seeds=(9,), steps=4, robots=2, hazard_period=2,
            goal_progress=1, bootstrap_samples=100,
            noise_parameters={"primary_common_miss_probability": 1.0},
        )
        offline = report["episodes"][0]["offline_ground_truth"]
        self.assertEqual(offline["primary_common_miss_steps"], [1, 3])
        self.assertIn("common_primary_channel_miss", report["manifest"]["scenario_factors"])

    def test_invalid_operational_probabilities_are_rejected(self):
        with self.assertRaises(ValueError):
            run_shared_multistep_pipeline(
                seeds=(1,), steps=4, communication_dropout_probability=1.1
            )
        with self.assertRaises(ValueError):
            run_shared_multistep_pipeline(
                seeds=(1,), steps=4, safety_veto_probability=-0.1
            )

    def test_invalid_episode_parameters_are_rejected(self):
        with self.assertRaises(ValueError):
            run_shared_multistep_pipeline(seeds=(), steps=10)
        with self.assertRaises(ValueError):
            run_shared_multistep_pipeline(seeds=(1,), steps=5, hazard_period=6)


if __name__ == "__main__":
    unittest.main()
