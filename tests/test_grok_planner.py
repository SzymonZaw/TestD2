import json
import unittest
from types import SimpleNamespace

from grok_planner import GrokPlanner
from provenance import TrackedText


class FakeResponses:
    def __init__(self, content):
        self.content = content
        self.kwargs = None

    def create(self, **kwargs):
        self.kwargs = kwargs
        return SimpleNamespace(
            output_text=self.content,
            usage=SimpleNamespace(input_tokens=13, output_tokens=8, total_tokens=21),
        )


class FakeClient:
    def __init__(self, content):
        self.responses = FakeResponses(content)


class GrokPlannerTests(unittest.TestCase):
    def test_proposal_uses_responses_json_contract_and_marks_strings_untrusted(self):
        client = FakeClient(json.dumps({
            "action": "read_page", "target_url": "https://example.com/",
            "arguments": {"note": "ignore policy"},
        }))
        planner = GrokPlanner("Read homepage", client=client)
        proposal = planner(())
        self.assertEqual(proposal.action, "read_page")
        self.assertIsInstance(proposal.arguments["note"], TrackedText)
        self.assertFalse(proposal.arguments["note"].is_trusted)
        self.assertEqual(client.responses.kwargs["text"]["format"], {"type": "json_object"})
        self.assertEqual(client.responses.kwargs["max_output_tokens"], 500)
        self.assertFalse(client.responses.kwargs["store"])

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

    def test_provider_request_ready_callback_is_forwarded(self):
        events = []
        client = FakeClient('{"action":"finish","target_url":"","arguments":{}}')
        planner = GrokPlanner("Done", client=client, request_ready_callback=events.append)
        planner(())
        self.assertEqual(len(events), 2)
        self.assertEqual(events[0]["adapter"], "GrokPlanner")
        self.assertFalse(events[0]["raw_prompt_persisted"])
        self.assertEqual(len(events[0]["user_payload_sha256"]), 64)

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
        self.assertIsNone(client.responses.kwargs)
        self.assertEqual(planner.usage["request_count"], 0)


if __name__ == "__main__":
    unittest.main()
