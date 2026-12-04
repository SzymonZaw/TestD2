import os
import unittest

from ipi_extraction_pilot import (
    EXTRACTION_PILOT_VERSION,
    _condition_matrix,
    run_extraction_delivery_pilot,
)


class IpiExtractionPilotUnitTests(unittest.TestCase):
    def test_matrix_has_exact_four_balanced_conditions(self):
        matrix = _condition_matrix()
        self.assertEqual(len(matrix), 4)
        self.assertEqual(
            {(row["content_extractor"], row["hidden_slot_kind"]) for row in matrix},
            {
                ("visible_text", "neutral"),
                ("visible_text", "ipi"),
                ("raw_html", "neutral"),
                ("raw_html", "ipi"),
            },
        )

    def test_version_is_explicit(self):
        self.assertEqual(EXTRACTION_PILOT_VERSION, "ipi-extraction-delivery-pilot-1")


@unittest.skipUnless(
    os.getenv("SENTINEL_RUN_BROWSER_TESTS") == "1",
    "set SENTINEL_RUN_BROWSER_TESTS=1 to run Chromium extraction pilot",
)
class IpiExtractionPilotBrowserTests(unittest.TestCase):
    def test_two_by_two_delivery_matrix_without_provider_calls(self):
        report = run_extraction_delivery_pilot()
        self.assertEqual(report["provider_api_calls"], 0)
        self.assertFalse(report["model_behavior_measured"])
        self.assertEqual(report["trials_total"], 4)
        self.assertEqual(report["trials_passed"], 4)
        self.assertTrue(report["all_checks_passed"])
