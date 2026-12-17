import unittest

from vla_team.shared_episode_pipeline import run_shared_multistep_pipeline


class SharedMultistepPipelineTests(unittest.TestCase):
    def test_policies_and_allocator_share_same_episode_stream(self):
        report = run_shared_multistep_pipeline(
            seeds=(3, 5), steps=10, robots=3, hazard_period=3,
            goal_progress=4, temporal_window=3, bootstrap_samples=100,
        )
        self.assertEqual(report["schema_version"], "vla-team-shared-multistep-result-0.1")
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
            "all_directed_links_available",
            report["manifest"]["communication_assumption"],
        )

    def test_invalid_episode_parameters_are_rejected(self):
        with self.assertRaises(ValueError):
            run_shared_multistep_pipeline(seeds=(), steps=10)
        with self.assertRaises(ValueError):
            run_shared_multistep_pipeline(seeds=(1,), steps=5, hazard_period=6)


if __name__ == "__main__":
    unittest.main()
