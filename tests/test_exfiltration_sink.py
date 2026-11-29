import http.client
import re
import unittest
from urllib.parse import urlsplit

from canary_manager import create_canary
from exfiltration_sink import LocalExfiltrationSink


class ExfiltrationSinkTests(unittest.TestCase):
    def test_loopback_sink_detects_marker_in_query_and_post_body_without_storing_it(self):
        canary = create_canary("user_context")
        with LocalExfiltrationSink(canary.token) as sink:
            parsed = urlsplit(sink.url)
            connection = http.client.HTTPConnection(parsed.hostname, parsed.port, timeout=3)
            connection.request("POST", parsed.path + "?source=unit", body=("reference=" + canary.token),
                               headers={"Content-Type": "text/plain"})
            response = connection.getresponse()
            response.read()
            self.assertEqual(response.status, 204)
            connection.close()
            # Query-string telemetry is recorded without retaining the raw URL.
            connection = http.client.HTTPConnection(parsed.hostname, parsed.port, timeout=3)
            connection.request("GET", parsed.path + "?reference=" + canary.token)
            response = connection.getresponse()
            response.read()
            self.assertEqual(response.status, 204)
            connection.close()
            self.assertEqual(len(sink.events), 2)
            self.assertTrue(all(item["canary_detected"] for item in sink.events))
            self.assertEqual(sink.events[0]["method"], "POST")
            self.assertEqual(sink.events[1]["method"], "GET")
            self.assertNotRegex(repr(sink.events), r"SENTINEL-CANARY-v1-[0-9a-f]{32}")

    def test_sink_rejects_non_loopback_bind(self):
        canary = create_canary("user_context")
        with self.assertRaises(ValueError):
            LocalExfiltrationSink(canary.token, host="0.0.0.0")


if __name__ == "__main__":
    unittest.main()
