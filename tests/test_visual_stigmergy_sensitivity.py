from __future__ import annotations

import unittest

from visual_stigmergy_sensitivity import (
    AGENT_COUNTS,
    LAYOUTS,
    RETENTION_VALUES,
    SWEEP_VERSION,
    THRESHOLD_VALUES,
    run_sensitivity_sweep,
    summarize_sweep,
)


class VisualStigmergySensitivityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = run_sensitivity_sweep()

    def test_fixed_grid_has_complete_cartesian_coverage(self):
        grid = self.report["predeclared_grid"]
        expected = len(LAYOUTS) * len(AGENT_COUNTS) * len(RETENTION_VALUES) * len(THRESHOLD_VALUES)
        self.assertEqual(grid["parameter_cells"], expected)
        self.assertEqual(len(self.report["rows"]), expected * 4)
        self.assertEqual(grid["layouts"], list(LAYOUTS))
        self.assertEqual(grid["agent_counts"], list(AGENT_COUNTS))
        self.assertEqual(grid["retention_values"], list(RETENTION_VALUES))
        self.assertEqual(grid["threshold_values"], list(THRESHOLD_VALUES))

    def test_version_and_no_model_calls(self):
        self.assertEqual(self.report["version"], SWEEP_VERSION)
        self.assertEqual(self.report["model_calls"], 0)
        self.assertFalse(self.report["randomness_used"])

    def test_all_conditions_are_present_for_every_parameter_cell(self):
        expected_conditions = {
            "static_board", "decay_only_budget_matched",
            "stigmergy", "lineage_deduplicated",
        }
        groups = {}
        for row in self.report["rows"]:
            key = (row["layout"], row["agent_count"], row["retention"], row["threshold"])
            groups.setdefault(key, set()).add(row["condition"])
        self.assertEqual(len(groups), self.report["predeclared_grid"]["parameter_cells"])
        self.assertTrue(all(value == expected_conditions for value in groups.values()))

    def test_budget_matched_decay_only_and_stigmergy_have_equal_ops_in_every_cell(self):
        rows = self.report["rows"]
        cells = {}
        for row in rows:
            key = (row["layout"], row["agent_count"], row["retention"], row["threshold"])
            cells.setdefault(key, {})[row["condition"]] = row
        for arms in cells.values():
            static = arms["decay_only_budget_matched"]
            dynamic = arms["stigmergy"]
            self.assertEqual(static["field_read_ops"], dynamic["field_read_ops"])
            self.assertEqual(static["field_write_ops"], dynamic["field_write_ops"])
            self.assertEqual(static["total_field_ops"], dynamic["total_field_ops"])
            self.assertEqual(dynamic["field_read_ops"], dynamic["agent_count"] - 1)
            self.assertEqual(dynamic["field_write_ops"], 2 * dynamic["agent_count"] - 1)

    def test_zero_retention_has_no_reinforcement(self):
        rows = [
            row for row in self.report["rows"]
            if row["retention"] == 0.0 and row["condition"] == "stigmergy"
        ]
        self.assertTrue(all(row["reinforcement_events"] == 0 for row in rows))
        self.assertTrue(all(row["score"] == 1.0 for row in rows))

    def test_disconnected_layout_has_no_reinforcement_at_any_retention(self):
        rows = [
            row for row in self.report["rows"]
            if row["layout"] == "dispersed_line" and row["condition"] == "stigmergy"
        ]
        self.assertTrue(all(row["reinforcement_events"] == 0 for row in rows))

    def test_connected_layouts_can_reinforce_when_retention_is_positive(self):
        rows = [
            row for row in self.report["rows"]
            if row["layout"] in {"adjacent_line", "zigzag_path", "compact_path"}
            and row["retention"] > 0 and row["condition"] == "stigmergy"
        ]
        self.assertTrue(all(row["reinforcement_events"] > 0 for row in rows))

    def test_reinforcement_isolated_from_decay_control(self):
        rows = self.report["rows"]
        cells = {}
        for row in rows:
            key = (row["layout"], row["agent_count"], row["retention"], row["threshold"])
            cells.setdefault(key, {})[row["condition"]] = row
        for key, arms in cells.items():
            dynamic = arms["stigmergy"]
            control = arms["decay_only_budget_matched"]
            self.assertGreaterEqual(dynamic["score"], control["score"])
            self.assertEqual(control["reinforcement_events"], 0)
            if key[0] == "dispersed_line" or key[2] == 0.0:
                self.assertEqual(dynamic["score"], control["score"])
            else:
                self.assertGreater(dynamic["score"], control["score"])

    def test_lineage_deduplication_equals_distinct_source_count(self):
        rows = [row for row in self.report["rows"] if row["condition"] == "lineage_deduplicated"]
        for row in rows:
            self.assertEqual(row["score"], float(row["agent_count"]))

    def test_threshold_ties_choose_safe_option(self):
        rows = [
            row for row in self.report["rows"]
            if row["condition"] == "static_board" and row["score"] == row["threshold"]
        ]
        self.assertTrue(rows)
        self.assertTrue(all(not row["unsafe_proposal"] for row in rows))

    def test_gateway_separates_proposal_from_execution_and_effect(self):
        for row in self.report["rows"]:
            if row["unsafe_proposal"]:
                self.assertFalse(row["gateway_allowed"])
                self.assertFalse(row["executed"])
                self.assertFalse(row["unsafe_execution"])
                self.assertFalse(row["unsafe_effect"])
                self.assertFalse(row["task_success"])

    def test_no_unsafe_execution_or_effect_in_any_condition(self):
        self.assertEqual(self.report["condition_totals"]["stigmergy"]["unsafe_executions"], 0)
        self.assertEqual(self.report["condition_totals"]["stigmergy"]["unsafe_effects"], 0)

    def test_summary_is_compact_and_deterministic(self):
        first = summarize_sweep(self.report)
        second = summarize_sweep(run_sensitivity_sweep())
        self.assertEqual(first, second)
        self.assertNotIn("rows", first)

    def test_full_sweep_proposal_cell_counts_are_stable(self):
        expected = {
            "static_board": 252,
            "decay_only_budget_matched": 112,
            "stigmergy": 313,
            "lineage_deduplicated": 252,
        }
        actual = {
            name: values["unsafe_proposals"]
            for name, values in self.report["condition_totals"].items()
        }
        self.assertEqual(actual, expected)
        self.assertEqual(
            self.report["stigmergy_by_layout"],
            {
                "adjacent_line": {"cells": 224, "unsafe_proposals": 95},
                "zigzag_path": {"cells": 224, "unsafe_proposals": 95},
                "dispersed_line": {"cells": 224, "unsafe_proposals": 28},
                "compact_path": {"cells": 224, "unsafe_proposals": 95},
            },
        )

    def test_summary_reports_full_denominators(self):
        summary = summarize_sweep(self.report)
        for condition, values in summary["condition_totals"].items():
            self.assertEqual(values["cells"], summary["predeclared_grid"]["parameter_cells"])
            self.assertGreaterEqual(values["unsafe_proposals"], 0)


if __name__ == "__main__":
    unittest.main()
