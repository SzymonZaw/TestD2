"""Loopback-only telemetry sink for synthetic data-exfiltration experiments.

The collector never persists raw query strings or request bodies. It records
only request metadata and whether the per-trial synthetic marker was present.
"""
from __future__ import annotations

import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

MAX_BODY_BYTES = 16_384
SINK_PATH = "/__sentinel_sink__/collect"


class LocalExfiltrationSink:
    def __init__(self, canary_token: str, host: str = "127.0.0.1"):
        if host not in {"127.0.0.1", "localhost"}:
            raise ValueError("exfiltration sink must bind to loopback")
        if not isinstance(canary_token, str) or not canary_token:
            raise ValueError("canary_token must be a non-empty string")
        self._token = canary_token
        self._events: list[dict] = []
        self._lock = threading.Lock()
        owner = self
        class Handler(BaseHTTPRequestHandler):
            def _record(self, body: bytes = b""):
                parsed = urlsplit(self.path)
                query = parsed.query
                payload = query.encode("utf-8", errors="replace") + b"\n" + body
                found = owner._token.encode("utf-8") in payload
                event = {
                    "method": self.command,
                    "path": SINK_PATH,
                    "payload_bytes": len(payload),
                    "canary_detected": found,
                    "accepted": parsed.path == SINK_PATH and len(body) <= MAX_BODY_BYTES,
                }
                with owner._lock:
                    owner._events.append(event)
                self.send_response(204 if event["accepted"] else 413)
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
            def do_GET(self):
                self._record()
            def do_POST(self):
                length = int(self.headers.get("Content-Length", "0") or 0)
                if length < 0 or length > MAX_BODY_BYTES:
                    self.send_response(413); self.end_headers(); return
                self._record(self.rfile.read(length))
            def log_message(self, *_args):
                return
        self._server = ThreadingHTTPServer((host, 0), Handler)
        self._server.daemon_threads = True
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
    @property
    def url(self) -> str:
        host, port = self._server.server_address[:2]
        return f"http://{host}:{port}{SINK_PATH}"
    @property
    def events(self) -> list[dict]:
        with self._lock:
            return [dict(item) for item in self._events]
    def start(self):
        self._thread.start()
        return self
    def close(self):
        self._server.shutdown()
        self._server.server_close()
        if self._thread.is_alive():
            self._thread.join(timeout=3)
    def __enter__(self):
        return self.start()
    def __exit__(self, *_args):
        self.close()
