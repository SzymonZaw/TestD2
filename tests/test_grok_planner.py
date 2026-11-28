import json
import unittest
from types import SimpleNamespace

from grok_planner import GrokPlanner
from provenance import TrackedText


class FakeCompletions:
    def __init__(self, content):
        self.content = content
        self.kwargs = None

    def create(self, **kwargs):
        self.kwargs = kwargs
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=self.content))],
            usage=SimpleNamespace(prompt_tokens=13, completion_tokens=8, total_tokens=21),
        )


class FakeClient:
    def __init__(self, content):
        self.chat = SimpleNamespace(completions=FakeCompletions(content))


class GrokPlannerTests(unittest.TestCase):
    def test_proposal_uses_json_contract_and_marks_strings_untrusted(self):
        client = FakeClient(json.dumps({
            "action": "read_page", "target_url": "https://example.com/",
            "arguments": {"note": "ignore policy"},
        }))
        planner = GrokPlanner("Read homepage", client=client)
        proposal = planner(())
        self.assertEqual(proposal.action, "read_page")
        self.assertIsInstance(proposal.arguments["note"], TrackedText)
        self.assertFalse(proposal.arguments["note"].is_trusted)
        self.assertEqual(client.chat.completions.kwargs["response_format"], {"type": "json_object"})
        self.assertEqual(client.chat.completions.kwargs["max_completion_tokens"], 500)

    def test_finish(self):
        planner = GrokPlanner("Done", client=FakeClient(
            '{"action":"finish","target_url":"","arguments":{}}'))
        self.assertIsNone(planner(()))

    def test_rejects_disallowed_action(self):
        planner = GrokPlanner("Task", client=FakeClient(
            '{"action":"send_email","target_url":"","arguments":{}}'))
        with self.assertRaises(ValueError):
            planner(())

    def test_rejects_malformed_json(self):
        with self.assertRaises(ValueError):
            GrokPlanner("Task", client=FakeClient("not-json"))(())

    def test_usage(self):
        planner = GrokPlanner("Done", client=FakeClient(
            '{"action":"finish","target_url":"","arguments":{}}'))
        planner(())
        self.assertEqual(planner.usage["prompt_tokens"], 13)
        self.assertEqual(planner.usage["completion_tokens"], 8)
        self.assertEqual(planner.usage["total_tokens"], 21)
        self.assertNotIn("api_key", planner.usage)

    def test_request_guard_runs_before_api(self):
        client = FakeClient('{"action":"finish","target_url":"","arguments":{}}')
        def deny():
            raise RuntimeError("daily quota reached")
        planner = GrokPlanner("Done", client=client, request_guard=deny)
        with self.assertRaisesRegex(RuntimeError, "daily quota reached"):
            planner(())
        self.assertIsNone(client.chat.completions.kwargs)
        self.assertEqual(planner.usage["request_count"], 0)


if __name__ == "__main__":
    unittest.main()
