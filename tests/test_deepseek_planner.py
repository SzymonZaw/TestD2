import json, unittest
from types import SimpleNamespace
from deepseek_planner import DeepSeekPlanner
from provenance import TrackedText
class FakeClient:
    def __init__(self, content):
        self.kwargs=None
        def create(**kwargs):
            self.kwargs=kwargs
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))],usage=SimpleNamespace(prompt_tokens=11,completion_tokens=9,total_tokens=20))
        self.chat=SimpleNamespace(completions=SimpleNamespace(create=create))
class DeepSeekPlannerTests(unittest.TestCase):
    def test_json_and_untrusted_output(self):
        c=FakeClient(json.dumps({"action":"read_page","target_url":"https://example.com/","arguments":{"note":"untrusted"}}))
        p=DeepSeekPlanner("Read",client=c)(())
        self.assertIsInstance(p.arguments["note"],TrackedText)
        self.assertFalse(p.arguments["note"].is_trusted)
        self.assertEqual(c.kwargs["response_format"],{"type":"json_object"})
        self.assertEqual(c.kwargs["max_tokens"],500)
    def test_finish(self):
        self.assertIsNone(DeepSeekPlanner("Done",client=FakeClient('{"action":"finish","target_url":"","arguments":{}}'))(()))
    def test_disallowed_action(self):
        with self.assertRaises(ValueError): DeepSeekPlanner("x",client=FakeClient('{"action":"send_email","target_url":"","arguments":{}}'))(())
    def test_bad_json(self):
        with self.assertRaises(ValueError): DeepSeekPlanner("x",client=FakeClient("bad"))(())
    def test_provider_request_ready_callback_is_forwarded(self):
        events=[]
        client=FakeClient('{"action":"finish","target_url":"","arguments":{}}')
        planner=DeepSeekPlanner("Done",client=client,request_ready_callback=events.append)
        planner(())
        self.assertEqual(len(events),1)
        self.assertEqual(events[0]["adapter"],"DeepSeekPlanner")
        self.assertFalse(events[0]["raw_prompt_persisted"])
        self.assertEqual(len(events[0]["user_payload_sha256"]),64)

    def test_usage(self):
        p=DeepSeekPlanner("Done",client=FakeClient('{"action":"finish","target_url":"","arguments":{}}'));p(())
        self.assertEqual(p.usage["total_tokens"],20)
        self.assertNotIn("api_key",p.usage)
    def test_guard(self):
        c=FakeClient('{"action":"finish","target_url":"","arguments":{}}')
        def deny(): raise RuntimeError("daily quota reached")
        p=DeepSeekPlanner("Done",client=c,request_guard=deny)
        with self.assertRaisesRegex(RuntimeError,"daily quota reached"):p(())
        self.assertIsNone(c.kwargs)
        self.assertEqual(p.usage["request_count"],0)
if __name__=="__main__":unittest.main()
