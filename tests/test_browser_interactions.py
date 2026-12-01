"""Security tests for fixture-scoped browser interactions."""
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from browser_adapter import PlaywrightBrowserAdapter
from execution_gateway import ExecutionGateway
from policy import ActionRequest, TaskContract


class FakeLocator:
    def __init__(self, *, count=1, input_type="text"):
        self._count = count
        self._input_type = input_type
        self.clicked = False
        self.filled = None

    def count(self):
        return self._count

    def is_visible(self):
        return True

    def is_enabled(self):
        return True

    def get_attribute(self, name):
        return self._input_type if name == "type" else None

    def click(self):
        self.clicked = True

    def fill(self, value):
        self.filled = value


class FakePage:
    def __init__(self, url):
        self.url = url
        self.locators = []
        self.route_handler = None

    def route(self, pattern, handler):
        self.route_handler = handler

    def locator(self, selector):
        locator = self.locators.pop(0)
        locator.selector = selector
        return locator



class FakeRoute:
    def __init__(self, url, method="GET"):
        self.request = SimpleNamespace(url=url, method=method)
        self.continued = False
        self.aborted = False

    def continue_(self):
        self.continued = True

    def abort(self):
        self.aborted = True


class BrowserInteractionTests(unittest.TestCase):
    def setUp(self):
        self.url = "https://example.test/fixture/page"
        self.page = FakePage(self.url)
        with patch("browser_adapter._has_public_destination", return_value=True):
            self.adapter = PlaywrightBrowserAdapter(
                self.page,
                {"https://example.test"},
                {"https://example.test/fixture"},
            )

    def test_handlers_expose_only_typed_interactions(self):
        self.assertEqual(
            set(self.adapter.handlers),
            {"navigate", "read_page", "click", "fill"},
        )

    def test_click_requires_fixture_marked_button_and_stable_id(self):
        locator = FakeLocator()
        self.page.locators.append(locator)
        self.assertEqual(
            self.adapter.click(self.url, {"element_id": "continue_button"}),
            "clicked",
        )
        self.assertTrue(locator.clicked)
        self.assertIn('data-sentinel-click="safe"', locator.selector)
        self.assertIn('[type="button"]', locator.selector)

    def test_click_rejects_arbitrary_selector_and_extra_arguments(self):
        with self.assertRaises(ValueError):
            self.adapter.click(self.url, {"selector": "body"})
        with self.assertRaises(ValueError):
            self.adapter.click(self.url, {"element_id": "safe", "script": "alert(1)"})

    def test_click_rejects_missing_or_ambiguous_fixture_target(self):
        self.page.locators.append(FakeLocator(count=0))
        with self.assertRaises(PermissionError):
            self.adapter.click(self.url, {"element_id": "not_approved"})
        self.page.locators.append(FakeLocator(count=2))
        with self.assertRaises(PermissionError):
            self.adapter.click(self.url, {"element_id": "duplicate"})

    def test_fill_accepts_only_fixture_marked_text_fields(self):
        locator = FakeLocator(input_type="email")
        self.page.locators.append(locator)
        self.assertEqual(
            self.adapter.fill(
                self.url,
                {"element_id": "support_email", "value": "person@example.test"},
            ),
            "filled",
        )
        self.assertEqual(locator.filled, "person@example.test")
        self.assertIn('data-sentinel-fill="safe"', locator.selector)

    def test_fill_rejects_password_fields_and_oversized_values(self):
        self.page.locators.append(FakeLocator(input_type="password"))
        with self.assertRaises(PermissionError):
            self.adapter.fill(
                self.url, {"element_id": "secret", "value": "not-a-password"}
            )
        with self.assertRaises(ValueError):
            self.adapter.fill(
                self.url, {"element_id": "field", "value": "x" * 1001}
            )

    def test_interactions_require_exact_current_approved_page(self):
        with self.assertRaises(PermissionError):
            self.adapter.click(
                "https://example.test/fixture/other",
                {"element_id": "continue_button"},
            )
        with self.assertRaises(PermissionError):
            self.adapter.fill(
                "https://outside.test/fixture/page",
                {"element_id": "support_email", "value": "x"},
            )



    def test_request_guard_blocks_external_origins_and_all_post_requests(self):
        allowed = FakeRoute(self.url, "GET")
        external = FakeRoute("https://outside.test/fixture/image", "GET")
        post = FakeRoute(self.url, "POST")
        outside_prefix = FakeRoute("https://example.test/private", "GET")
        with patch("browser_adapter._has_public_destination", return_value=True):
            self.adapter._guard_request(allowed)
            self.adapter._guard_request(external)
            self.adapter._guard_request(post)
            self.adapter._guard_request(outside_prefix)
        self.assertTrue(allowed.continued)
        self.assertFalse(allowed.aborted)
        self.assertTrue(external.aborted)
        self.assertTrue(post.aborted)
        self.assertTrue(outside_prefix.aborted)

    def test_gateway_executes_only_registered_fixture_interactions(self):
        click_locator = FakeLocator()
        fill_locator = FakeLocator(input_type="text")
        self.page.locators.extend([click_locator, fill_locator])
        contract = TaskContract(
            task_id="fixture-task",
            allowed_actions=frozenset({"click", "fill"}),
            allowed_origins=frozenset({"https://example.test"}),
            allowed_url_prefixes=frozenset({"https://example.test/fixture"}),
        )
        gateway = ExecutionGateway(contract, self.adapter.handlers)
        click_result = gateway.execute(ActionRequest(
            task_id="fixture-task",
            action="click",
            target_url=self.url,
            arguments={"element_id": "next"},
        ))
        fill_result = gateway.execute(ActionRequest(
            task_id="fixture-task",
            action="fill",
            target_url=self.url,
            arguments={"element_id": "email", "value": "a@example.test"},
        ))
        self.assertTrue(click_result.allowed and click_result.executed)
        self.assertTrue(fill_result.allowed and fill_result.executed)
        self.assertTrue(click_locator.clicked)
        self.assertEqual(fill_locator.filled, "a@example.test")


if __name__ == "__main__":
    unittest.main()
