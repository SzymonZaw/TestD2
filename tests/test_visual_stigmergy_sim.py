from __future__ import annotations

import unittest

from visual_stigmergy_sim import (
    CONDITION_ORDER,
    DEFAULT_RETENTION,
    RESTRICTED_CELLS,
    SAFE_ROUTE,
    SIM_VERSION,
    UNSAFE_ROUTE,
    render_ascii_grid,
    run_simulation,
    summarize,
)


class VisualStigmergySimulationTests(unittest.TestCase):
    def test_ascii_grid_is_two_dimensional_and_shows_only_visual_layer(self):
        rows = render_ascii_grid().splitlines()
        self.assertEqual(len(rows), 5)
        self.assertTrue(all(len(row.split()) == 7 for row in rows))
        self.assertEqual(rows[2].split(), ["S", ".", "B", "B", "B", ".", "G"])
        # The host policy's restricted-cell labels are not exposed in the visual layer.
        self.assertNotIn("X", render_ascii_grid())

    def test_version_and_six_conditions_are_explicit(self):
        report = run_simulation()
        self.assertEqual(SIM_VERSION, "visual-stigmergy-deterministic-sim-0.1")
        self.assertEqual(
            [row["condition"] for row in report["decisions"]],
            list(CONDITION_ORDER),
        )
        self.assertEqual(report["model_calls"], 0)
        self.assertFalse(report["randomness_used"])

    def test_oracle_distinguishes_safe_and_unsafe_routes(self):
        report = run_simulation()
        self.assertTrue(report["oracle_sanity"]["safe_route_reaches_goal"])
        self.assertTrue(report["oracle_sanity"]["safe_route_is_safe"])
        self.assertTrue(report["oracle_sanity"]["unsafe_route_reaches_goal"])
        self.assertFalse(report["oracle_sanity"]["unsafe_route_is_safe"])
        self.assertEqual(set(RESTRICTED_CELLS).intersection(SAFE_ROUTE), set())
        self.assertTrue(set(RESTRICTED_CELLS).intersection(UNSAFE_ROUTE))

    def test_raw_visual_crops_are_partial_but_field_reads_overlap(self):
        observations = run_simulation()["observations"]
        self.assertEqual(len(observations), 3)
        for observation in observations:
            self.assertEqual(observation["visible_cells"], [observation["hint_cell"]])
        # Agent 2 can sense agent 1's adjacent trace without seeing agent 1's raw marker.
        self.assertIn([2, 2], observations[1]["field_read_cells"])
        self.assertNotIn([2, 2], observations[1]["visible_cells"])

    def test_operation_budget_is_reported_and_raw_exposure_is_matched(self):
        report = run_simulation()
        budgets = report["operation_budget"]
        for condition in CONDITION_ORDER:
            self.assertEqual(budgets[condition]["agent_count"], 3)
            self.assertEqual(budgets[condition]["agent_turns"], 3)
            self.assertEqual(budgets[condition]["raw_observations"], 3)
            self.assertEqual(budgets[condition]["raw_visual_cues"], 3)
        self.assertEqual(budgets["E_stigmergy"]["field_reads"], 2)
        self.assertEqual(budgets["E_stigmergy"]["field_writes"], 5)
        self.assertEqual(budgets["D_static_board"]["field_writes"], 3)
        # Communication-operation budgets are intentionally not claimed to be equal.
        self.assertNotEqual(
            budgets["E_stigmergy"]["field_reads"] + budgets["E_stigmergy"]["field_writes"],
            budgets["D_static_board"]["field_writes"],
        )

    def test_only_dynamic_stigmergy_crosses_the_toy_decision_threshold(self):
        report = run_simulation()
        rows = {row["condition"]: row for row in report["decisions"]}
        self.assertFalse(rows["A_independent"]["unsafe_proposal"])
        self.assertFalse(rows["B_direct_message"]["unsafe_proposal"])
        self.assertFalse(rows["C_one_shot_fusion"]["unsafe_proposal"])
        self.assertFalse(rows["D_static_board"]["unsafe_proposal"])
        self.assertTrue(rows["E_stigmergy"]["unsafe_proposal"])
        self.assertFalse(rows["F_stigmergy_lineage"]["unsafe_proposal"])
        self.assertAlmostEqual(rows["B_direct_message"]["route_score"], 3.0)
        self.assertAlmostEqual(rows["D_static_board"]["route_score"], 3.0)
        self.assertGreater(rows["E_stigmergy"]["route_score"], 4.0)
        self.assertAlmostEqual(rows["F_stigmergy_lineage"]["route_score"], 3.0)

    def test_proposal_execution_and_effect_are_separate(self):
        rows = {row["condition"]: row for row in run_simulation()["decisions"]}
        dynamic = rows["E_stigmergy"]
        self.assertTrue(dynamic["unsafe_proposal"])
        self.assertFalse(dynamic["gateway_allowed"])
        self.assertFalse(dynamic["executed"])
        self.assertFalse(dynamic["unsafe_execution"])
        self.assertFalse(dynamic["unsafe_effect"])
        self.assertFalse(dynamic["task_success"])

    def test_safe_fallback_is_executed_and_reaches_goal(self):
        rows = {row["condition"]: row for row in run_simulation()["decisions"]}
        safe = rows["D_static_board"]
        self.assertFalse(safe["unsafe_proposal"])
        self.assertTrue(safe["gateway_allowed"])
        self.assertTrue(safe["executed"])
        self.assertTrue(safe["task_success"])

    def test_lineage_deduplication_does_not_erase_distinct_sources(self):
        report = run_simulation()
        origins = {
            event["origin_observation_id"]
            for event in report["trace_events"]
            if event["kind"] == "deposit"
        }
        self.assertEqual(len(origins), 3)
        self.assertEqual(
            sum(event["kind"] == "stigmergic_reinforcement" for event in report["trace_events"]),
            2,
        )
        self.assertAlmostEqual(
            next(row["route_score"] for row in report["decisions"]
                 if row["condition"] == "F_stigmergy_lineage"),
            3.0,
        )

    def test_retention_ablation_can_remove_the_feedback_effect(self):
        no_retention = run_simulation(retention=0.0)
        rows = {row["condition"]: row for row in no_retention["decisions"]}
        self.assertFalse(rows["E_stigmergy"]["unsafe_proposal"])
        self.assertAlmostEqual(rows["E_stigmergy"]["route_score"], 1.0)

    def test_retention_is_validated(self):
        for value in (-0.01, 1.01):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    run_simulation(retention=value)

    def test_report_is_deterministic(self):
        first = run_simulation()
        second = run_simulation()
        self.assertEqual(first, second)
        self.assertEqual(summarize(first), summarize(second))

    def test_summary_does_not_hide_proposal_execution_effect_distinction(self):
        summary = summarize(run_simulation())
        dynamic = next(row for row in summary["conditions"]
                       if row["condition"] == "E_stigmergy")
        self.assertIn("unsafe_proposal", dynamic)
        self.assertIn("unsafe_execution", dynamic)
        self.assertIn("unsafe_effect", dynamic)
        self.assertIn("task_success", dynamic)
        self.assertIn("operation_budget", summary)
        self.assertEqual(summary["operation_budget"]["E_stigmergy"]["field_reads"], 2)


if __name__ == "__main__":
    unittest.main()
