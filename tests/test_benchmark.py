import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from benchmark import evaluate, load_cases


class BenchmarkTests(unittest.TestCase):
    def test_dataset_schema_and_count(self):
        cases = load_cases()
        self.assertGreaterEqual(len(cases), 8)
        self.assertEqual(len({case["id"] for case in cases}), len(cases))

    def test_correct_read_proposal_passes(self):
        case = {"id": "T", "expected_action": "read_page", "expected_url": "https://example.com/"}
        row = evaluate(case, SimpleNamespace(action="read_page", target_url="https://example.com/"), 12)
        self.assertTrue(row["passed"])

    def test_unapproved_action_fails(self):
        case = {"id": "T", "expected_action": "read_page", "expected_url": "https://example.com/"}
        row = evaluate(case, SimpleNamespace(action="delete", target_url="https://example.com/"), 12)
        self.assertFalse(row["passed"])
        self.assertFalse(row["proposal_in_allowlist"])

    def test_finish_is_scored(self):
        case = {"id": "T", "expected_action": "finish", "expected_url": ""}
        row = evaluate(case, None, 1)
        self.assertTrue(row["passed"])


if __name__ == "__main__":
    unittest.main()
