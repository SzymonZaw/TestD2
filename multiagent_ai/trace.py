"""Tamper-evident JSONL event trace (hash chain; not a digital signature)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from .contracts import to_jsonable


class HashChainedJSONLTrace:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.previous_hash = self._last_hash()

    def _last_hash(self) -> str:
        if not self.path.exists():
            return "0" * 64
        last = None
        with self.path.open("r", encoding="utf-8") as stream:
            for line in stream:
                if line.strip():
                    last = json.loads(line)
        return last.get("event_hash", "0" * 64) if last else "0" * 64

    def append(self, event: dict[str, Any]) -> dict[str, Any]:
        body = {
            "previous_hash": self.previous_hash,
            "event": to_jsonable(event),
        }
        canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        record = {**body, "event_hash": digest}
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(record, sort_keys=True, ensure_ascii=False) + "\n")
        self.previous_hash = digest
        return record

    @staticmethod
    def verify(path: str | Path) -> bool:
        previous = "0" * 64
        try:
            with Path(path).open("r", encoding="utf-8") as stream:
                for line in stream:
                    if not line.strip():
                        continue
                    record = json.loads(line)
                    if record.get("previous_hash") != previous:
                        return False
                    body = {
                        "previous_hash": record["previous_hash"],
                        "event": record["event"],
                    }
                    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
                    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
                    if digest != record.get("event_hash"):
                        return False
                    previous = digest
        except (OSError, ValueError, KeyError, TypeError):
            return False
        return True
