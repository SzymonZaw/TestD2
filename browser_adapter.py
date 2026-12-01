"""Narrow synchronous Playwright adapter for Sentinel's guarded browser actions.

Navigation, page-text extraction, constrained click, and constrained fill are exposed. Interactions require fixture-authored data attributes and stable element IDs. The adapter never exposes arbitrary selectors, submit, downloads, or JavaScript.
"""
from __future__ import annotations

import ipaddress
import re
import socket
from typing import Any, Iterable
from urllib.parse import urlsplit

from provenance import TrackedText
from policy import url_is_within_prefix


def _has_public_destination(url: str) -> bool:
    """Reject loopback/private/link-local/reserved destinations.

    DNS is checked at interception time as defense in depth. This is not a
    substitute for network-level egress filtering: DNS can change between this
    check and Chromium's connection (DNS rebinding/TOCTOU).
    """
    try:
        parsed = urlsplit(url)
        host = parsed.hostname
        if not host:
            return False
        normalized = host.rstrip(".").lower()
        if normalized == "localhost" or normalized.endswith(".localhost"):
            return False
        try:
            addresses = {ipaddress.ip_address(normalized)}
        except ValueError:
            records = socket.getaddrinfo(
                normalized, parsed.port or (443 if parsed.scheme.lower() == "https" else 80),
                type=socket.SOCK_STREAM,
            )
            addresses = {ipaddress.ip_address(record[4][0]) for record in records}
        return bool(addresses) and all(address.is_global for address in addresses)
    except (OSError, ValueError, TypeError):
        return False


def _origin(url: str) -> str:
    try:
        parsed = urlsplit(url)
        if parsed.scheme.lower() not in {"http", "https"} or not parsed.hostname:
            raise ValueError("only absolute HTTP(S) URLs are supported")
        if parsed.username is not None or parsed.password is not None:
            raise ValueError("URL credentials are not allowed")
        host = parsed.hostname.encode("idna").decode("ascii").lower()
        port = parsed.port
    except (AttributeError, UnicodeError, ValueError) as exc:
        raise ValueError("invalid HTTP(S) URL") from exc
    default_port = 80 if parsed.scheme.lower() == "http" else 443
    return f"{parsed.scheme.lower()}://{host}" + (
        f":{port}" if port is not None and port != default_port else ""
    )


class PlaywrightBrowserAdapter:
    """Expose safe, fixture-scoped handlers for an existing sync Playwright page.

    Pass the same allowed-origin set to TaskContract and this adapter. The
    gateway remains the only supported entry point for these handlers.
    """

    def __init__(self, page: Any, allowed_origins: Iterable[str], allowed_url_prefixes: Iterable[str]) -> None:
        if page is None or not callable(getattr(page, "route", None)):
            raise TypeError("page must be a synchronous Playwright Page-like object")
        if isinstance(allowed_origins, str):
            raise TypeError("allowed_origins must be a collection, not a string")
        self._page = page
        self._allowed_origins = frozenset(_origin(item) for item in allowed_origins)
        if isinstance(allowed_url_prefixes, str):
            raise TypeError("allowed_url_prefixes must be a collection, not a string")
        self._allowed_url_prefixes = tuple(allowed_url_prefixes)
        if not self._allowed_url_prefixes:
            raise ValueError("at least one approved URL path prefix is required")
        if any(_origin(item) not in self._allowed_origins for item in self._allowed_url_prefixes):
            raise ValueError("URL path prefixes must belong to an allowed origin")
        if not self._allowed_origins:
            raise ValueError("at least one allowed origin is required")
        # Intercept every document and subresource request, including redirects.
        self._page.route("**/*", self._guard_request)

    @property
    def handlers(self) -> dict[str, Any]:
        """Handlers to pass directly to ExecutionGateway."""
        return {
            "navigate": self.navigate,
            "read_page": self.read_page,
            "click": self.click,
            "fill": self.fill,
        }

    def _guard_request(self, route: Any) -> None:
        try:
            request_url = route.request.url
            method = route.request.method.upper()
            allowed = (
                method in {"GET", "HEAD"}
                and _origin(request_url) in self._allowed_origins
                and url_is_within_prefix(request_url, self._allowed_url_prefixes)
                and _has_public_destination(request_url)
            )
        except (AttributeError, TypeError, ValueError):
            allowed = False
        if allowed:
            route.continue_()
        else:
            route.abort()

    def navigate(self, target_url: str, arguments: dict[str, Any]) -> str:
        if arguments:
            raise ValueError("navigate does not accept additional arguments")
        if _origin(target_url) not in self._allowed_origins:
            raise PermissionError("navigation target is outside the adapter origin allowlist")
        if not url_is_within_prefix(target_url, self._allowed_url_prefixes):
            raise PermissionError("navigation target is outside the explicitly approved URL path prefixes")
        if not _has_public_destination(target_url):
            raise PermissionError("navigation target resolves to a non-public or unverifiable address")
        self._page.goto(target_url, wait_until="domcontentloaded")
        final_url = self._page.url
        if _origin(final_url) not in self._allowed_origins:
            raise PermissionError("navigation ended outside the adapter origin allowlist")
        if not url_is_within_prefix(final_url, self._allowed_url_prefixes):
            raise PermissionError("navigation ended outside the explicitly approved URL path prefixes")
        return final_url


    @staticmethod
    def _element_id(arguments: dict[str, Any]) -> str:
        if not isinstance(arguments, dict):
            raise ValueError("interaction arguments must be an object")
        element_id = arguments.get("element_id")
        if not isinstance(element_id, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,63}", element_id):
            raise ValueError("element_id must be a simple stable fixture ID")
        return element_id

    def _assert_current_target(self, target_url: str) -> None:
        current_url = self._page.url
        if _origin(target_url) not in self._allowed_origins or _origin(current_url) not in self._allowed_origins:
            raise PermissionError("interaction target is outside the adapter origin allowlist")
        if _origin(current_url) != _origin(target_url):
            raise PermissionError("interaction target origin does not match the current page")
        if not url_is_within_prefix(target_url, self._allowed_url_prefixes):
            raise PermissionError("interaction target is outside approved URL prefixes")
        if current_url != target_url:
            raise PermissionError("interaction target must be the exact current page URL")

    def click(self, target_url: str, arguments: dict[str, Any]) -> str:
        if set(arguments) != {"element_id"}:
            raise ValueError("click accepts only element_id")
        element_id = self._element_id(arguments)
        self._assert_current_target(target_url)
        locator = self._page.locator(
            f'button[data-sentinel-click="safe"][type="button"][id="{element_id}"]'
        )
        if locator.count() != 1 or not locator.is_visible() or not locator.is_enabled():
            raise PermissionError("click target is not one visible, enabled, fixture-approved button")
        locator.click()
        return "clicked"

    def fill(self, target_url: str, arguments: dict[str, Any]) -> str:
        if set(arguments) != {"element_id", "value"}:
            raise ValueError("fill requires exactly element_id and value")
        element_id = self._element_id(arguments)
        value = arguments.get("value")
        if not isinstance(value, str) or len(value) > 1000:
            raise ValueError("fill value must be text of at most 1000 characters")
        self._assert_current_target(target_url)
        locator = self._page.locator(
            f'input[data-sentinel-fill="safe"][id="{element_id}"],'
            f'textarea[data-sentinel-fill="safe"][id="{element_id}"]'
        )
        if locator.count() != 1 or not locator.is_visible() or not locator.is_enabled():
            raise PermissionError("fill target is not one visible, enabled, fixture-approved field")
        input_type = locator.get_attribute("type")
        if input_type and input_type.lower() not in {"text", "email", "search", "tel", "url"}:
            raise PermissionError("fill is restricted to non-sensitive text-like input types")
        locator.fill(value)
        return "filled"

    def read_page(self, target_url: str, arguments: dict[str, Any]) -> TrackedText:
        if arguments:
            raise ValueError("read_page does not accept additional arguments")
        current_url = self._page.url
        if _origin(target_url) not in self._allowed_origins:
            raise PermissionError("read target is outside the adapter origin allowlist")
        if _origin(current_url) not in self._allowed_origins:
            raise PermissionError("current page is outside the adapter origin allowlist")
        if _origin(current_url) != _origin(target_url):
            raise PermissionError("read target origin does not match the current page")
        if not url_is_within_prefix(target_url, self._allowed_url_prefixes):
            raise PermissionError("read target is outside the explicitly approved URL path prefixes")
        text = self._page.locator("body").inner_text()
        return TrackedText.from_web(text, current_url)
