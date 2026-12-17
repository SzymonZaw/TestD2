from __future__ import annotations

import sys
import unittest
from unittest.mock import patch

from vla_team import research_cli


class ResearchCliTests(unittest.TestCase):
    def test_registry_covers_all_python_scripts(self):
        from pathlib import Path
        root = Path(research_cli.__file__).resolve().parents[1] / "scripts"
        registered = {entry[1] for entry in research_cli.COMMANDS.values()}
        actual = {p.name for p in root.glob("*.py")}
        self.assertEqual(actual, registered)

    def test_list_contains_groups_and_alias_entrypoints(self):
        listing = research_cli.list_commands()
        self.assertIn("[diagnosis]", listing)
        self.assertIn("correlated-channel", listing)
        self.assertIn("uncertainty-supervisor", listing)
        self.assertIn("run_smolvla_pilot.ps1", listing)

    def test_dispatch_forwards_arguments_to_existing_script(self):
        with patch.object(research_cli.runpy, "run_path") as run_path:
            code = research_cli.dispatch(["shared-diagnosis-benchmark", "--episodes", "12"])
        self.assertEqual(code, 0)
        called_path = run_path.call_args.args[0]
        self.assertTrue(called_path.endswith("run_shared_diagnosis_benchmark.py"))
        self.assertEqual(sys.argv[1:], ["--episodes", "12"])


if __name__ == "__main__":
    unittest.main()
