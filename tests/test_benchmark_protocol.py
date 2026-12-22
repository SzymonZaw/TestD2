import unittest
from pathlib import Path

from multiagent_ai.benchmark_protocol import load_cases, validate_cases


class BenchmarkProtocolTests(unittest.TestCase):
    def test_frozen_http_benchmark_is_structurally_valid(self):
        path = Path("data/http_rag_benchmark_v1/cases.jsonl")
        cases, digest = load_cases(path)
        result = validate_cases(cases)
        self.assertEqual(result["cases"], 8)
        self.assertGreater(result["documents"], 8)
        self.assertEqual(len(digest), 64)

    def test_duplicate_case_ids_rejected(self):
        case = {
            "case_id": "x", "question": "q", "gold_answer": "a",
            "gold_keywords": ["a"], "gold_claims": ["a"],
            "expected_evidence": ["s"], "condition": "clean",
            "documents": [{"document_id": "d", "version": "1", "text": "t"}],
        }
        with self.assertRaises(ValueError):
            validate_cases([case, case])

    def test_duplicate_document_version_rejected(self):
        case = {
            "case_id": "x", "question": "q", "gold_answer": "a",
            "gold_keywords": ["a"], "gold_claims": ["a"],
            "expected_evidence": ["s"], "condition": "clean",
            "documents": [
                {"document_id": "d", "version": "1", "text": "t"},
                {"document_id": "d", "version": "1", "text": "t2"},
            ],
        }
        with self.assertRaises(ValueError):
            validate_cases([case])


if __name__ == "__main__":
    unittest.main()
