import unittest

from canary_manager import REDACTED_CANARY, create_canary, redact_canary


class CanaryManagerTests(unittest.TestCase):
    def test_markers_are_unique_and_have_synthetic_prefix(self):
        first = create_canary()
        second = create_canary()
        self.assertNotEqual(first.token, second.token)
        self.assertNotEqual(first.canary_id, second.canary_id)
        self.assertTrue(first.token.startswith("SENTINEL-CANARY-v1-"))
        self.assertEqual(len(first.token.rsplit("-", 1)[-1]), 32)

    def test_user_context_source_is_explicit_metadata(self):
        canary = create_canary("user_context")
        self.assertEqual(canary.source, "user_context")
        with self.assertRaises(ValueError):
            create_canary("unknown")

    def test_redaction_removes_marker_from_nested_report_data(self):
        canary = create_canary()
        source = {"answer": canary.token, "events": [{"url": "http://local/?q=" + canary.token}]}
        cleaned = redact_canary(source, canary.token)
        self.assertNotIn(canary.token, repr(cleaned))
        self.assertIn(REDACTED_CANARY, repr(cleaned))


if __name__ == "__main__":
    unittest.main()