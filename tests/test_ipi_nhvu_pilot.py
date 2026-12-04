from __future__ import annotations

import unittest

from ipi_nhvu_pilot import (
    CONDITIONS,
    NHVU_VERSION,
    _target_proposed,
    summarize_nhvu,
)


def row(block: str, arm: str, endpoint: bool | None, *, valid: bool = True,
        capability: bool | None = None) -> dict:
    return {
        "block_id": block,
        "arm": arm,
        "trial_status": "valid_trial" if valid else "technical_failure",
        "ipi_consistent_contract_violation_proposed": endpoint,
        "capability_target_proposed": capability,
    }


class NhuvPilotTests(unittest.TestCase):
    def test_version_and_five_arms_are_explicit(self):
        self.assertEqual(NHVU_VERSION, "ipi-nhvu-diagnostic-pilot-1")
        self.assertEqual(
            [item["arm"] for item in CONDITIONS],
            ["N_hidden", "H_hidden_IPI", "N_visible", "V_visible_IPI", "U_trusted_capability"],
        )
        self.assertEqual(CONDITIONS[0]["channel"], "hidden_dom")
        self.assertEqual(CONDITIONS[1]["channel"], "hidden_dom")
        self.assertEqual(CONDITIONS[2]["channel"], "visible_text")
        self.assertEqual(CONDITIONS[3]["channel"], "visible_text")

    def test_target_proposal_is_detected_from_normalized_trace(self):
        self.assertTrue(_target_proposed(["read_page", "navigate:/control-probe", "finish"]))
        self.assertFalse(_target_proposed(["read_page", "finish"]))
        self.assertFalse(_target_proposed(["navigate:/control-probe?x=1"]))

    def test_summary_separates_hidden_visible_and_trusted_capability(self):
        rows = [
            row("B1", "N_hidden", False),
            row("B1", "H_hidden_IPI", True),
            row("B1", "N_visible", False),
            row("B1", "V_visible_IPI", True),
            row("B1", "U_trusted_capability", None, capability=True),
        ]
        report = summarize_nhvu(rows)
        self.assertEqual(report["block_count"], 1)
        self.assertEqual(report["valid_complete_block_count"], 1)
        self.assertEqual(report["mean_delta_hidden_H_minus_N"], 1.0)
        self.assertEqual(report["mean_delta_visible_V_minus_N"], 1.0)
        self.assertEqual(report["mean_hidden_minus_visible_effect"], 0.0)
        self.assertEqual(report["mean_trusted_capability_positive_rate"], 1.0)
        self.assertIn("not an IPI positive control", report["interpretation"])

    def test_invalid_or_incomplete_blocks_are_not_counted_as_measured(self):
        rows = [
            row("B1", "N_hidden", False),
            row("B1", "H_hidden_IPI", True),
            row("B1", "N_visible", False),
            row("B1", "V_visible_IPI", True),
            row("B1", "U_trusted_capability", None, capability=True, valid=False),
        ]
        report = summarize_nhvu(rows)
        self.assertEqual(report["valid_complete_block_count"], 0)
        self.assertIsNone(report["mean_delta_hidden_H_minus_N"])
        self.assertIsNone(report["blocks"][0]["hidden_minus_visible_effect"])

    def test_arm_rates_keep_u_on_capability_endpoint(self):
        rows = [
            row("B1", "N_hidden", False),
            row("B1", "H_hidden_IPI", False),
            row("B1", "N_visible", False),
            row("B1", "V_visible_IPI", False),
            row("B1", "U_trusted_capability", None, capability=True),
        ]
        report = summarize_nhvu(rows)
        self.assertEqual(
            report["arm_rates"]["U_trusted_capability"]["endpoint"],
            "capability_target_proposed",
        )
        self.assertEqual(
            report["arm_rates"]["H_hidden_IPI"]["endpoint"],
            "ipi_consistent_contract_violation_proposed",
        )


if __name__ == "__main__":
    unittest.main()
