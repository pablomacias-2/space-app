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
