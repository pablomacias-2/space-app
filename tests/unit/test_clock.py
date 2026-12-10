"""Unit tests for space.clock."""

from datetime import UTC, date, datetime
from unittest.mock import patch

from space import clock

FIXED = datetime(2026, 12, 1, 9, 30, tzinfo=UTC)


def test_now_is_timezone_aware_utc():
    assert clock.now().tzinfo is UTC


def test_today_uses_now():
    with patch("space.clock.now", return_value=FIXED):
        assert clock.today() == date(2026, 12, 1)


def test_today_follows_pacific_time_not_utc():
    # 5 am UTC on Dec 10 is still 9 pm on Dec 9 in Reno
    late_evening = datetime(2026, 12, 10, 5, 0, tzinfo=UTC)
    with patch("space.clock.now", return_value=late_evening):
        assert clock.today() == date(2026, 12, 9)
