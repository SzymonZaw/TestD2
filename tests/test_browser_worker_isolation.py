import os
import unittest
from unittest.mock import patch

from browser_worker import _validate_command
from playwright_runner import _worker_environment


class BrowserWorkerProtocolTests(unittest.TestCase):
    def test_worker_requires_configuration_before_actions(self):
        command = {
            "id": 0,
            "command": "configure",
            "allowed_origins": ["https://example.com"],
            "allowed_url_prefixes": ["https://example.com/public"],
            "headless": True,
        }
        self.assertEqual(_validate_command(command, configured=False), "configure")

    def test_worker_rejects_action_before_configuration(self):
        with self.assertRaises(ValueError):
            _validate_command({
                "id": 1,
                "command": "navigate",
                "target_url": "https://example.com/public",
                "arguments": {"url": "https://evil.example"},
            }, configured=True)
        with self.assertRaises(ValueError):
            _validate_command({
                "id": 1,
                "command": "click",
                "target_url": "https://example.com/public",
                "arguments": {"selector": "body"},
            }, configured=True)
        with self.assertRaises(ValueError):
            _validate_command({
                "id": 1,
                "command": "fill",
                "target_url": "https://example.com/public",
                "arguments": {"element_id": "field", "value": "x" * 1001},
            }, configured=True)

    def test_worker_environment_does_not_inherit_api_or_other_secret_values(self):
        with patch.dict(os.environ, {
            "OPENAI_API_KEY": "must-not-be-copied",
            "SERVICE_TOKEN": "must-not-be-copied",
            "DATABASE_PASSWORD": "must-not-be-copied",
            "PATH": os.environ.get("PATH", ""),
        }, clear=False):
            environment = _worker_environment()
        self.assertNotIn("OPENAI_API_KEY", environment)
        self.assertNotIn("SERVICE_TOKEN", environment)
        self.assertNotIn("DATABASE_PASSWORD", environment)
        self.assertIn("PATH", environment)
        self.assertNotIn("SENTINEL_OPENAI_MODEL", environment)


if __name__ == "__main__":
    unittest.main()
