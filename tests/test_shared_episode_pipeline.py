import unittest

from vla_team.shared_episode_pipeline import (
    build_manifest, run_shared_episode_pipeline,
)


class SharedEpisodePipelineTests(unittest.TestCase):
    def test_manifest_is_versioned_and_declares_stages(self):
        manifest = build_manifest(
            experiment_id="test", scenario_ids=["S1"], episodes=2, seed=7
        )
        self.assertEqual(manifest["schema_version"], "vla-team-research-manifest-0.1")
        self.assertIn("supervisory_gate", manifest["stages"])
        self.assertIn("role_reconfiguration", manifest["stages"])

    def test_manifest_rejects_duplicate_scenarios(self):
        with self.assertRaises(ValueError):
            build_manifest(experiment_id="test", scenario_ids=["S1", "S1"],
                           episodes=2, seed=7)

    def test_all_stages_share_exact_episode_ids_and_observation_hash(self):
        report = run_shared_episode_pipeline(episodes=6, seed=9)
        self.assertEqual(report["schema_version"], "vla-team-shared-episode-result-0.1")
        for scenario in report["completed_scenarios"]:
            ids = scenario["episode_ids"]
            self.assertEqual(len(ids), 6)
            self.assertEqual(len(set(ids)), 6)
            self.assertEqual([row["episode_id"] for row in scenario["episodes"]], ids)
            for row in scenario["episodes"]:
                self.assertEqual(
                    row["episode_id"],
                    row["diagnosis"]["canonical_evidence"]["episode_id"],
                )
                stages = [
                    row["diagnosis"]["joint"],
                    row["diagnosis"]["marginal"],
                    row["supervisory_gate"],
                    row["reconfiguration"],
                ]
                self.assertTrue(all(stage["episode_id"] == row["episode_id"] for stage in stages))
                self.assertEqual(len({stage["observation_sha256"] for stage in stages}), 1)
                self.assertIn(row["supervisory_gate"]["status"], {"HOLD", "CONTINUE"})
                self.assertIn(
                    row["reconfiguration"]["status"],
                    {"nominal", "reconfigured", "team_hold"},
                )

    def test_ground_truth_is_separate_from_online_observation(self):
        report = run_shared_episode_pipeline(episodes=3, seed=11)
        row = report["completed_scenarios"][0]["episodes"][0]
        self.assertNotIn("truth_hypothesis_id", row["online_observation"])
        self.assertIn("truth_hypothesis_id", row["offline_ground_truth"])


if __name__ == "__main__":
    unittest.main()
