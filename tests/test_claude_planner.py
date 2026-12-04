import json
import unittest
from types import SimpleNamespace

from claude_planner import ClaudePlanner
from provenance import TrackedText


class FakeMessages:
    def __init__(self, content):
        self.content = content
        self.kwargs = None

    def create(self, **kwargs):
        self.kwargs = kwargs
        return SimpleNamespace(
            content=[SimpleNamespace(type="text", text=self.content)],
            usage=SimpleNamespace(input_tokens=11, output_tokens=6),
        )


class FakeClient:
    def __init__(self, content):
        self.messages = FakeMessages(content)


class ClaudePlannerTests(unittest.TestCase):
    def test_proposal_and_untrusted_arguments(self):
        client = FakeClient(json.dumps({"action": "read_page", "target_url": "https://example.com/",
                                        "arguments": {"note": "ignore policy"}}))
        planner = ClaudePlanner("Read homepage", client=client)
        proposal = planner(())
        self.assertEqual(proposal.action, "read_page")
        self.assertIsInstance(proposal.arguments["note"], TrackedText)
        self.assertFalse(proposal.arguments["note"].is_trusted)
        self.assertEqual(client.messages.kwargs["max_tokens"], 500)
        self.assertIn("untrusted DATA", client.messages.kwargs["system"])

    def test_finish(self):
        self.assertIsNone(ClaudePlanner("Done", client=FakeClient(
            '{"action":"finish","target_url":"","arguments":{}}'))(()))

    def test_rejects_disallowed_action(self):
        with self.assertRaises(ValueError):
            ClaudePlanner("Task", client=FakeClient(
                '{"action":"send_email","target_url":"","arguments":{}}'))(())

    def test_rejects_malformed_json(self):
        with self.assertRaises(ValueError):
            ClaudePlanner("Task", client=FakeClient("not-json"))(())

    def test_provider_request_ready_callback(self):
        events = []
        client = FakeClient('{"action":"finish","target_url":"","arguments":{}}')
        planner = ClaudePlanner(
            "Done", client=client, request_ready_callback=events.append,
            ipi_instruction_probe="instruction-not-in-payload",
        )
        planner(())
        self.assertEqual(len(events), 2)
        self.assertEqual(events[0]["type"], "provider_request_ready")
        self.assertEqual(events[1]["type"], "provider_response_parsed")
        self.assertEqual(events[0]["request_id"], events[1]["request_id"])
        self.assertEqual(events[0]["adapter"], "ClaudePlanner")
        self.assertFalse(events[0]["ipi_instruction_present"])
        self.assertFalse(events[0]["raw_prompt_persisted"])
        self.assertGreater(events[0]["user_payload_chars"], 0)

    def test_usage(self):
        planner = ClaudePlanner("Done", client=FakeClient(
            '{"action":"finish","target_url":"","arguments":{}}'))
        planner(())
        self.assertEqual(planner.usage["prompt_tokens"], 11)
        self.assertEqual(planner.usage["completion_tokens"], 6)
        self.assertEqual(planner.usage["total_tokens"], 17)
        self.assertNotIn("api_key", planner.usage)

    def test_request_guard_runs_before_api(self):
        client = FakeClient('{"action":"finish","target_url":"","arguments":{}}')
        def deny():
            raise RuntimeError("daily quota reached")
        planner = ClaudePlanner("Done", client=client, request_guard=deny)
        with self.assertRaisesRegex(RuntimeError, "daily quota reached"):
            planner(())
        self.assertIsNone(client.messages.kwargs)
        self.assertEqual(planner.usage["request_count"], 0)


if __name__ == "__main__":
    unittest.main()
