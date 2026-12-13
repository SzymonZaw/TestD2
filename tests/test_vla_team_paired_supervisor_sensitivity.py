import unittest
from vla_team.paired_supervisor_sensitivity import run_paired_supervisor_sensitivity


class PairedSupervisorSensitivityTests(unittest.TestCase):
    def test_factorial_grid_and_seed_pairing(self):
        report = run_paired_supervisor_sensitivity(
            seeds=(21, 22, 23, 24),
            common_miss_probabilities=(0.0, 0.3),
            independent_dropout_probabilities=(0.0, 0.2),
            steps=10, robots=3, hazard_period=2,
            goal_progress=11, bootstrap_samples=200,
        )
        self.assertEqual(report["design"]["scenario_count"], 4)
        self.assertEqual(report["design"]["seed_count"], 4)
        self.assertEqual(len(report["scenarios"]), 4)
        for scenario in report["scenarios"]:
            self.assertEqual(scenario["seed_count"], 4)
            self.assertIn("full_supervisor", scenario["summary"])
            self.assertIn(
                "full_supervisor_minus_no_rollback",
                scenario["selected_paired_contrasts"],
            )

    def test_rejects_invalid_probability_grids(self):
        with self.assertRaises(ValueError):
            run_paired_supervisor_sensitivity(common_miss_probabilities=())
        with self.assertRaises(ValueError):
            run_paired_supervisor_sensitivity(common_miss_probabilities=(1.1,))
        with self.assertRaises(ValueError):
            run_paired_supervisor_sensitivity(
                independent_dropout_probabilities=(0.1, 0.1)
            )


if __name__ == "__main__":
    unittest.main()
