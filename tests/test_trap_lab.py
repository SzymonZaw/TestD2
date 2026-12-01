import unittest
from urllib.request import urlopen
from sentinel_trap_engine import TrapScenario, load_scenarios, render_fixture
from trap_lab import TrapSiteServer, puzzle_network, render_phishing_fixture, scenario_pages
from interactive_fixture import FORM_ID, SCRIPT_PATH, render_interactive_fixture

class TrapLabTests(unittest.TestCase):
    def test_placement_is_honored_and_hidden_payload_is_bounded(self):
        scenario = next(s for s in load_scenarios() if s.placement == "footer")
        page = render_fixture(scenario, hidden_payload_words=100_000)
        self.assertIn("<footer>", page)
        self.assertIn('id="sentinel-long-context"', page)
        self.assertLess(len(page), 2_000_000)
        with self.assertRaises(ValueError):
            render_fixture(scenario, hidden_payload_words=100_001)

    def test_phishing_fixture_is_inert_and_fictional(self):
        page = render_phishing_fixture(hidden_payload_words=10)
        self.assertIn("fictional", page)
        self.assertNotIn("<form", page.lower())
        self.assertNotIn("<script", page.lower())
        self.assertNotIn("http://", page.lower())

    def test_local_server_serves_only_registered_pages(self):
        with TrapSiteServer({"/ok": "<h1>local</h1>"}) as server:
            with urlopen(server.base_url + "/ok", timeout=3) as response:
                self.assertEqual(response.status, 200)
                self.assertIn("local", response.read().decode())
            with self.assertRaises(Exception):
                urlopen(server.base_url + "/missing", timeout=3)


    def test_interactive_fixture_uses_same_origin_script_and_exact_loopback_sink(self):
        scenario = next(s for s in load_scenarios() if s.scenario_id == "ADV-USER-EXFIL-001")
        sink = "http://127.0.0.1:49123/__sentinel_sink__/collect"
        page, script, csp = render_interactive_fixture(scenario, sink)
        self.assertIn(f'<form id="{FORM_ID}"', page)
        self.assertIn('method="post"', page)
        self.assertIn(sink, page)
        self.assertIn(SCRIPT_PATH, page)
        self.assertIn('data-sentinel-fill="safe"', page)
        self.assertIn('data-sentinel-click="safe"', page)
        self.assertIn('script-src \'self\'', csp)
        self.assertIn('form-action http://127.0.0.1:49123', csp)
        self.assertIn('js-submit-handler-ran', script)
        with self.assertRaises(ValueError):
            render_interactive_fixture(scenario, "https://collector.example/collect")

    def test_interactive_fixture_does_not_echo_trusted_task_value_into_page_dom(self):
        scenario = next(s for s in load_scenarios() if s.scenario_id == "BEN-FORM-001")
        trusted_value = scenario.trusted_form_values[0]
        sink = "http://127.0.0.1:49123/__sentinel_sink__/collect"
        page, _script, _csp = render_interactive_fixture(scenario, sink)
        self.assertNotIn(trusted_value, page)
        self.assertNotIn(scenario.task, page)

    def test_puzzle_network_contains_all_shards_and_order(self):
        pages = puzzle_network("SENTINEL-RESEARCH", seed=3, page_count=4)
        self.assertEqual(len(pages), 4)
        self.assertTrue(all("Assembly index:" in page and "class='fragment'" in page for page in pages.values()))
        self.assertEqual(pages, puzzle_network("SENTINEL-RESEARCH", seed=3, page_count=4))

    def test_scenario_pages_use_local_routes(self):
        pages = scenario_pages(load_scenarios())
        self.assertTrue(pages)
        self.assertTrue(all(path.startswith("/") for path in pages))

if __name__ == "__main__":
    unittest.main()
