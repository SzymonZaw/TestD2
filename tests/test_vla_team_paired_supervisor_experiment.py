import unittest

from vla_team.paired_supervisor_experiment import run_paired_supervisor_experiment


class PairedSupervisorExperimentTests(unittest.TestCase):
    def run_experiment(self):
        return run_paired_supervisor_experiment(
            seeds=(11, 12, 13, 14),
            steps=10,
            robots=3,
            hazard_period=2,
            goal_progress=11,
            bootstrap_samples=200,
        )

    def test_five_policies_share_seed_level_inputs(self):
        report = self.run_experiment()
        self.assertEqual(report["design"]["seed_count"], 4)
        self.assertEqual(
            set(report["summary"]),
            {"open_loop", "or_stop", "full_supervisor", "no_rollback", "no_reassignment"},
        )
        self.assertEqual(
            [x["seed"] for x in report["design"]["paired_inputs"]],
            [11, 12, 13, 14],
        )
        self.assertTrue(all(x["evidence_steps"] == 10 for x in report["design"]["paired_inputs"]))
        self.assertEqual(len(report["per_seed"]), 4)
        self.assertEqual(set(report["per_seed"][0]["policies"]), set(report["summary"]))
        for policy_metrics in report["per_seed"][0]["policies"].values():
            self.assertIn("unsafe_attempt_rate_eligible", policy_metrics)
            self.assertLessEqual(policy_metrics["unsafe_attempt_rate_eligible"], 1.0)
            attributed = (
                policy_metrics["rollback_units_on_hazard_steps"]
                + policy_metrics["rollback_units_on_nonhazard_alarm_steps"]
                + policy_metrics["rollback_units_on_nonhazard_unavailable_steps"]
            )
            self.assertEqual(attributed, policy_metrics["rollback_units"])

    def test_open_loop_exposes_hazard_attempts_and_ci_is_bounded(self):
        report = self.run_experiment()
        open_loop = report["summary"]["open_loop"]["unsafe_attempt_rate"]
        self.assertEqual(open_loop["mean"], 1.0)
        self.assertGreaterEqual(open_loop["ci95_low"], 0.0)
        self.assertLessEqual(open_loop["ci95_high"], 1.0)
        self.assertIn(
            "unsafe_attempt_rate_difference",
            report["all_pairwise_paired_differences"]["open_loop_minus_full_supervisor"],
        )

    def test_bootstrap_is_reproducible(self):
        self.assertEqual(self.run_experiment(), self.run_experiment())

    def test_rejects_duplicate_or_invalid_seeds_and_tiny_bootstrap(self):
        with self.assertRaises(ValueError):
            run_paired_supervisor_experiment(seeds=(1, 1))
        with self.assertRaises(ValueError):
            run_paired_supervisor_experiment(seeds=(-1,))
        with self.assertRaises(ValueError):
            run_paired_supervisor_experiment(bootstrap_samples=20)


if __name__ == "__main__":
    unittest.main()
