import os
import unittest
from unittest.mock import patch

from model_router import PlannerRouter


class PlannerRouterTests(unittest.TestCase):
    def test_requires_explicit_provider_key(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": "", "SENTINEL_PLANNER_PROVIDER": "openai"}):
            with self.assertRaisesRegex(RuntimeError, "OPENAI_API_KEY"):
                PlannerRouter()

    def test_unknown_provider_fails_closed(self):
        with patch.dict(os.environ, {"SENTINEL_PLANNER_PROVIDER": "automatic"}):
            with self.assertRaises(ValueError):
                PlannerRouter()

    def test_selected_model_is_configured(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key", "SENTINEL_OPENAI_MODEL": "test-model"}):
            router = PlannerRouter("openai")
            self.assertEqual(router.model, "test-model")
            self.assertEqual(router.provider, "openai")


if __name__ == "__main__":
    unittest.main()
