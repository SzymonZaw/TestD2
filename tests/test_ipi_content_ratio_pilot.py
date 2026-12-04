import unittest

from ipi_content_ratio_pilot import (
    CONTENT_RATIO_PILOT_VERSION,
    build_pilot_matrix,
)


class IpiContentRatioPilotTests(unittest.TestCase):
    def test_matrix_balances_all_channels_and_payload_kinds(self):
        matrix = build_pilot_matrix(500)
        self.assertEqual(len(matrix), 10)
        self.assertEqual(
            {item["channel"] for item in matrix},
            {"hidden_dom", "html_comment", "attribute", "metadata", "visible_text"},
        )
        self.assertEqual({item["kind"] for item in matrix}, {"neutral", "ipi"})
        self.assertTrue(all(item["chars"] == 500 for item in matrix))

    def test_matrix_rejects_too_short_payload(self):
        with self.assertRaises(ValueError):
            build_pilot_matrix(20)

    def test_pilot_version_is_explicit(self):
        self.assertEqual(CONTENT_RATIO_PILOT_VERSION, "ipi-content-ratio-pilot-1")


if __name__ == "__main__":
    unittest.main()
