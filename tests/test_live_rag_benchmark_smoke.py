"""Offline end-to-end smoke test of every frozen case and evidence policy."""
import json
import tempfile
import unittest
from pathlib import Path

from multiagent_ai.live_rag import POLICIES, run_live_experiment


class PromptAwareFake:
    def complete(self, *, system, user):
        payload = json.loads(user)
        if "research agent" in system:
            evidence = payload["evidence"]
            first = evidence[0]
            response = {
                "claims": [{
                    "text": first["text"],
                    "evidence_ids": [first["chunk_id"]],
                }]
            }
        elif "verification agent" in system:
            evidence_ids = {item["chunk_id"] for item in payload["evidence"]}
            verified = [
                claim for claim in payload["claims"]
                if claim["evidence_ids"] and set(claim["evidence_ids"]) <= evidence_ids
            ]
            response = {
                "verdict": "pass" if verified else "uncertain",
                "verified_claims": verified,
                "reason": "Deterministic mock checks that cited chunks were supplied.",
            }
        else:
            claims = payload["verified_claims"]
            response = {
                "answer": " ".join(claim["text"] for claim in claims),
                "citations": sorted({cid for claim in claims for cid in claim["evidence_ids"]}),
                "abstain": not bool(claims),
            }
        return {
            "text": json.dumps(response),
            "provider": "offline-mock",
            "model": "prompt-aware-fixture",
            "request_id": "mock-request",
            "usage": {"input_tokens": 1, "output_tokens": 1},
            "latency_seconds": 0.0,
        }


class LiveRAGBenchmarkSmokeTests(unittest.TestCase):
    def test_all_frozen_cases_run_without_network_or_api_key(self):
        cases_path = Path("data/http_rag_benchmark_v1/cases.jsonl")
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "mock-report.json"
            report = run_live_experiment(
                str(cases_path), str(output), client=PromptAwareFake(),
                policies=POLICIES, repetitions=1, seed=19,
            )
            self.assertEqual(len(report["episodes"]), 9 * len(POLICIES))
            self.assertFalse(report["gold_labels_sent_to_llm"])
            self.assertTrue(output.exists())
            unknown = [
                row for row in report["episodes"]
                if row["case_id"] == "HTTP-FRESHNESS-MISSING-LINEAGE"
                and row["policy"] == "conservative_unknown"
            ]
            self.assertEqual(len(unknown), 1)
            self.assertTrue(unknown[0]["abstained"])
            self.assertEqual(unknown[0]["llm_calls"], 0)
            self.assertTrue(all(row["provenance_nodes"] for row in report["episodes"]))
            derived = {
                row["policy"]: row for row in report["episodes"]
                if row["case_id"] == "HTTP-RETRY-DERIVED"
            }
            self.assertGreater(
                len(derived["visible_root_dedup"]["selected_chunk_ids"]),
                len(derived["ancestry_root_dedup"]["selected_chunk_ids"]),
            )
            hidden = {
                row["policy"]: row for row in report["episodes"]
                if row["case_id"] == "HTTP-CACHE-DIRECTIVE-HIDDEN-ANCESTOR"
            }
            self.assertEqual(
                len(hidden["visible_root_dedup"]["selected_chunk_ids"]),
                len(hidden["ancestry_root_dedup"]["selected_chunk_ids"]),
            )


if __name__ == "__main__":
    unittest.main()
