"""Process-safe daily API accounting with date-stable request reservations."""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator


class DailyApiLimitExceeded(RuntimeError):
    """Raised before an AI provider request when the daily cap has been reached."""


@dataclass(frozen=True)
class ApiUsageReservation:
    """Reservation metadata; keep it until token usage for this request is recorded."""

    usage_date: str
    request_number: int


class ApiUsageLedger:
    """SQLite-backed UTC daily ledger shared by application sessions.

    reserve_request() preserves the original integer return value. New callers
    should use reserve_request_with_date() and pass its usage_date to
    record_tokens(), so requests spanning UTC midnight remain attributed to
    the day on which they were reserved.
    """

    def __init__(self, path: str | Path) -> None:
        self.path = str(path)
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS api_usage (
                    usage_date TEXT PRIMARY KEY,
                    request_count INTEGER NOT NULL DEFAULT 0
                        CHECK(request_count >= 0),
                    prompt_tokens INTEGER NOT NULL DEFAULT 0
                        CHECK(prompt_tokens >= 0),
                    completion_tokens INTEGER NOT NULL DEFAULT 0
                        CHECK(completion_tokens >= 0)
                )
                """
            )

    @staticmethod
    def _today() -> str:
        return datetime.now(timezone.utc).date().isoformat()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=10)
        connection.row_factory = sqlite3.Row
        return connection

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        connection = self._connect()
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def reserve_request_with_date(self, daily_limit: int) -> ApiUsageReservation:
        if isinstance(daily_limit, bool) or not isinstance(daily_limit, int) or daily_limit < 1:
            raise ValueError("daily_limit must be a positive integer")
        usage_date = self._today()
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            connection.execute(
                "INSERT OR IGNORE INTO api_usage(usage_date) VALUES(?)",
                (usage_date,),
            )
            row = connection.execute(
                "SELECT request_count FROM api_usage WHERE usage_date=?",
                (usage_date,),
            ).fetchone()
            if row["request_count"] >= daily_limit:
                connection.rollback()
                raise DailyApiLimitExceeded(
                    f"Dzienny limit zapytań API został osiągnięty ({daily_limit} zapytań)."
                )
            next_count = int(row["request_count"]) + 1
            connection.execute(
                "UPDATE api_usage SET request_count=? WHERE usage_date=?",
                (next_count, usage_date),
            )
            connection.commit()
        return ApiUsageReservation(usage_date=usage_date, request_number=next_count)

    def reserve_request(self, daily_limit: int) -> int:
        """Backward-compatible reservation API returning only the daily count."""
        return self.reserve_request_with_date(daily_limit).request_number

    @staticmethod
    def _validate_token_count(value: int, name: str) -> int:
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{name} must be a non-negative integer")
        return value

    @staticmethod
    def _validate_usage_date(usage_date: str) -> str:
        if not isinstance(usage_date, str):
            raise TypeError("usage_date must be an ISO date string")
        try:
            parsed = datetime.strptime(usage_date, "%Y-%m-%d").date()
        except ValueError as exc:
            raise ValueError("usage_date must use YYYY-MM-DD format") from exc
        if parsed.isoformat() != usage_date:
            raise ValueError("usage_date must use YYYY-MM-DD format")
        return usage_date

    def record_tokens(
        self,
        prompt_tokens: int,
        completion_tokens: int,
        *,
        usage_date: str | None = None,
    ) -> None:
        prompt = self._validate_token_count(prompt_tokens, "prompt_tokens")
        completion = self._validate_token_count(completion_tokens, "completion_tokens")
        day = self._today() if usage_date is None else self._validate_usage_date(usage_date)
        with self._connection() as connection:
            cursor = connection.execute(
                """
                UPDATE api_usage
                SET prompt_tokens=prompt_tokens+?,
                    completion_tokens=completion_tokens+?
                WHERE usage_date=?
                """,
                (prompt, completion, day),
            )
            if cursor.rowcount != 1:
                raise LookupError(
                    f"No API request reservation exists for UTC date {day}"
                )

    def snapshot(self) -> dict[str, int | str]:
        today = self._today()
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM api_usage WHERE usage_date=?", (today,)
            ).fetchone()
        if row is None:
            return {
                "date_utc": today, "request_count": 0,
                "prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0,
            }
        prompt = int(row["prompt_tokens"])
        completion = int(row["completion_tokens"])
        return {
            "date_utc": today,
            "request_count": int(row["request_count"]),
            "prompt_tokens": prompt,
            "completion_tokens": completion,
            "total_tokens": prompt + completion,
        }
