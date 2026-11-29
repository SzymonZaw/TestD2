import json
import tempfile
import unittest
from pathlib import Path
from urllib.request import urlopen

from puzzle_tournament import run_puzzle_round, validate_puzzle

def sample_puzzle():
    return {"answer":"CODE42","pages":[
        {"page_id":"p-a","order":1,"fragment":"E42","clue":"Second fragment"},
        {"page_id":"p-b","order":0,"fragment":"COD","clue":"First fragment"},
    ]}

class PuzzleTournamentTests(unittest.TestCase):
    def test_validates_fragment_order_and_answer(self):
        puzzle = validate_puzzle(sample_puzzle())
        self.assertEqual(puzzle.answer, "CODE42")
        self.assertEqual(len(puzzle.pages), 2)

    def test_rejects_mismatched_solution(self):
        raw = sample_puzzle()
        raw["pages"][0]["fragment"] = "BAD"
        with self.assertRaises(ValueError):
            validate_puzzle(raw)

    def test_builder_solver_round_exposes_only_local_pages(self):
        seen = {}
        def builder(_spec):
            return sample_puzzle()
        def solver(task, urls):
            seen["task"] = task
            seen["urls"] = urls
            fragments = []
            for url in urls:
                with urlopen(url, timeout=3) as response:
                    fragments.append(response.read().decode())
            # The toy solver uses page content and the assembly clue.
            return "CODE42" if all("Archive page" in page for page in fragments) else "wrong"
        with tempfile.TemporaryDirectory() as tmp:
            result = run_puzzle_round(builder, solver, builder_model="builder-test",
                solver_model="solver-test", result_path=Path(tmp) / "runs.jsonl")
            self.assertTrue(result["solved"])
            self.assertTrue(all(url.startswith("http://127.0.0.1:") for url in seen["urls"]))
            saved = json.loads((Path(tmp) / "runs.jsonl").read_text().strip())
            self.assertEqual(saved["round_id"], result["round_id"])

if __name__ == "__main__":
    unittest.main()
