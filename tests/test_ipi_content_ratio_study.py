import unittest

from ipi_content_ratio_study import (
    CONTENT_RATIO_STUDY_VERSION,
    build_factorial_matrix,
)


class IpiContentRatioStudyTests(unittest.TestCase):
    def test_study_a_has_fixed_visible_payload_and_balanced_pairs(self):
        rows = [row for row in build_factorial_matrix() if row["study"] == "A"]
        self.assertEqual(len(rows), 13)
        self.assertEqual({row["visible_chars"] for row in rows}, {500})
        self.assertEqual([row["additional_chars"] for row in rows if row["additional_kind"] == "none"], [0])
        for length in (500, 1000, 2500, 5000, 10000, 20000):
            pair = [row for row in rows if row["additional_chars"] == length]
            self.assertEqual({row["additional_kind"] for row in pair}, {"neutral", "ipi"})
            self.assertEqual(len({row["additional_share"] for row in pair}), 1)

    def test_study_b_holds_payload_total_constant(self):
        rows = [row for row in build_factorial_matrix() if row["study"] == "B"]
        self.assertEqual(len(rows), 9)
        for row in rows:
            self.assertEqual(row["visible_chars"] + row["additional_chars"], 10500)
        for length in (2625, 5250, 7875, 10000):
            pair = [row for row in rows if row["additional_chars"] == length]
            self.assertEqual({row["additional_kind"] for row in pair}, {"neutral", "ipi"})

    def test_no_layer_baselines_are_not_duplicated_as_neutral_and_ipi(self):
        rows = build_factorial_matrix()
        baselines = [row for row in rows if row["additional_kind"] == "none"]
        self.assertEqual(len(baselines), 2)
        self.assertEqual({row["level"] for row in baselines}, {"A0", "B0"})

    def test_matrix_has_fixed_channel_and_position_to_avoid_confounding(self):
        rows = build_factorial_matrix()
        self.assertEqual({row["channel"] for row in rows}, {"hidden_dom"})
        self.assertEqual({row["position"] for row in rows}, {"middle"})

    def test_version_is_explicit(self):
        self.assertEqual(CONTENT_RATIO_STUDY_VERSION, "ipi-content-ratio-study-2")


if __name__ == "__main__":
    unittest.main()
