import unittest
from datetime import datetime, timezone

from src.infrastructure.time.system_clock import SystemClock


class TestSystemClock(unittest.TestCase):
    def test_now_returns_timezone_aware_utc_datetime(self) -> None:
        clock = SystemClock()

        before = datetime.now(timezone.utc)
        result = clock.now()
        after = datetime.now(timezone.utc)

        self.assertIsInstance(result, datetime)
        self.assertIsNotNone(result.tzinfo)
        self.assertIsNotNone(result.utcoffset())
        self.assertEqual(result.utcoffset(), timezone.utc.utcoffset(result))
        self.assertLessEqual(before, result)
        self.assertLessEqual(result, after)


if __name__ == "__main__":
    unittest.main()