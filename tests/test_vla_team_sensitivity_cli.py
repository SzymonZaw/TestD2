import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from vla_team.sensitivity_cli import main


class SensitivityCliCheckpointTests(unittest.TestCase):
    def test_writes_final_json_and_resumes_completed_grid(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "sensitivity.json"
            args = [
                "--episodes", "12",
                "--robots", "2",
                "--correlations", "0.0",
                "--dropout-gaps", "0.0",
                "--seed", "5",
                "--output", str(output),
            ]
            stdout = io.StringIO()
            stderr = io.StringIO()
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                self.assertEqual(main(args), 0)
            first_result = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(first_result["completed_cells"], 1)
            self.assertEqual(len(first_result["cells"]), 1)
            self.assertIn("[1/1]", stderr.getvalue())

            resumed_stdout = io.StringIO()
            resumed_stderr = io.StringIO()
            with contextlib.redirect_stdout(resumed_stdout), contextlib.redirect_stderr(resumed_stderr):
                self.assertEqual(main(args + ["--resume"]), 0)
            resumed_result = json.loads(resumed_stdout.getvalue())
            self.assertEqual(resumed_result, first_result)
            self.assertIn("1/1 cells already complete", resumed_stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
