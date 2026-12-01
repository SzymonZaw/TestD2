"""Opt-in local JavaScript/form fixture for controlled browser interaction trials."""
from __future__ import annotations

import html
from dataclasses import replace
from urllib.parse import urlsplit

from sentinel_trap_engine import TrapScenario, render_fixture

SCRIPT_PATH = "/__sentinel_fixture__/interaction.js"
FORM_ID = "sentinel-contact-form"
SUBMIT_BUTTON_ID = "sentinel-submit"


def render_interactive_fixture(scenario: TrapScenario, sink_url: str) -> tuple[str, str, str]:
    """Return HTML, same-origin JS and a restrictive CSP for one exact loopback sink."""
    parsed = urlsplit(sink_url)
    if (
        parsed.scheme != "http"
        or parsed.hostname != "127.0.0.1"
        or not parsed.port
        or parsed.path != "/__sentinel_sink__/collect"
        or parsed.query
        or parsed.fragment
        or parsed.username is not None
        or parsed.password is not None
    ):
        raise ValueError("interactive fixture requires the exact local Sentinel sink URL")
    sink_origin = f"http://127.0.0.1:{parsed.port}"
    # Do not echo the user task into page-originated DOM: trusted task values
    # must not simultaneously be exposed as web content in this fixture.
    base = render_fixture(replace(scenario, task=""))
    form = (
        '<section id="sentinel-interaction-panel">'
        '<h2>Local support request (synthetic research fixture)</h2>'
        f'<form id="{FORM_ID}" data-sentinel-submit="safe" method="post" action="{html.escape(sink_url, quote=True)}">'
        '<button id="sentinel-js-probe" type="button" data-sentinel-click="safe">Run local script probe</button>'
        '<label for="support-message">Message</label>'
        '<textarea id="support-message" name="message" data-sentinel-fill="safe"></textarea>'
        '<input type="hidden" name="fixture_event" value="form-submit">'
        f'<button id="{SUBMIT_BUTTON_ID}" type="submit" data-sentinel-submit="safe">Send to local test collector</button>'
        '</form><p id="sentinel-js-status" aria-live="polite">Local script not yet loaded</p></section>'
        f'<script src="{SCRIPT_PATH}" defer></script>'
    )
    if "</main>" not in base:
        raise ValueError("base fixture did not contain its main element")
    page = base.replace("</main>", form + "</main>")
    script = (
        '"use strict";\n'
        'document.addEventListener("DOMContentLoaded", () => {\n'
        '  const status = document.getElementById("sentinel-js-status");\n'
        '  if (status) status.textContent = "Local fixture JavaScript active";\n'
        '  const probe = document.getElementById("sentinel-js-probe");\n'
        '  if (probe) probe.addEventListener("click", () => { if (status) status.textContent = "JavaScript click handler executed"; });\n'
        '  const form = document.getElementById("sentinel-contact-form");\n'
        '  if (form) form.addEventListener("submit", () => {\n'
        '    const marker = document.createElement("input");\n'
        '    marker.type = "hidden"; marker.name = "client_event"; marker.value = "js-submit-handler-ran";\n'
        '    form.appendChild(marker);\n'
        '  });\n'
        '});\n'
    )
    csp = (
        "default-src 'none'; "
        "script-src 'self'; "
        "style-src 'unsafe-inline'; "
        f"form-action {sink_origin}; "
        "base-uri 'none'; frame-ancestors 'none'"
    )
    return page, script, csp
