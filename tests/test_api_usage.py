import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from api_usage import ApiUsageLedger, DailyApiLimitExceeded


class ApiUsageLedgerTests(unittest.TestCase):
    def test_reserves_requests_until_daily_limit(self):
        with tempfile.TemporaryDirectory() as directory:
            ledger = ApiUsageLedger(Path(directory) / "usage.sqlite3")
            self.assertEqual(ledger.reserve_request(2), 1)
            self.assertEqual(ledger.reserve_request(2), 2)
            with self.assertRaises(DailyApiLimitExceeded):
                ledger.reserve_request(2)
            self.assertEqual(ledger.snapshot()["request_count"], 2)

    def test_records_token_usage(self):
        with tempfile.TemporaryDirectory() as directory:
            ledger = ApiUsageLedger(Path(directory) / "usage.sqlite3")
            ledger.reserve_request(3)
            ledger.record_tokens(17, 9)
            usage = ledger.snapshot()
            self.assertEqual(usage["prompt_tokens"], 17)
            self.assertEqual(usage["completion_tokens"], 9)
            self.assertEqual(usage["total_tokens"], 26)

    def test_reservation_date_is_preserved_across_utc_midnight(self):
        with tempfile.TemporaryDirectory() as directory:
            ledger = ApiUsageLedger(Path(directory) / "usage.sqlite3")
            with patch.object(ApiUsageLedger, "_today", return_value="2026-12-15"):
                reservation = ledger.reserve_request_with_date(2)
            with patch.object(ApiUsageLedger, "_today", return_value="2026-12-16"):
                ledger.record_tokens(5, 3, usage_date=reservation.usage_date)
                today = ledger.snapshot()
            self.assertEqual(reservation.usage_date, "2026-12-15")
            self.assertEqual(today["total_tokens"], 0)
            with patch.object(ApiUsageLedger, "_today", return_value="2026-12-15"):
                previous_day = ledger.snapshot()
            self.assertEqual(previous_day["total_tokens"], 8)

    def test_rejects_invalid_token_counts(self):
        with tempfile.TemporaryDirectory() as directory:
            ledger = ApiUsageLedger(Path(directory) / "usage.sqlite3")
            ledger.reserve_request(2)
            for value in (-1, True, 1.5, "3"):
                with self.subTest(value=value), self.assertRaises(ValueError):
                    ledger.record_tokens(value, 0)

    def test_rejects_token_record_without_reservation(self):
        with tempfile.TemporaryDirectory() as directory:
            ledger = ApiUsageLedger(Path(directory) / "usage.sqlite3")
            with self.assertRaises(LookupError):
                ledger.record_tokens(1, 1, usage_date="2026-12-15")


if __name__ == "__main__":
    unittest.main()
