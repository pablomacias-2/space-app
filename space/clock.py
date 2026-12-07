"""Single source of the current time, so tests can mock it."""

from datetime import UTC, date, datetime


def now() -> datetime:
    """Current time, timezone-aware, in UTC"""
    return datetime.now(UTC)


# Current UTC date
def today() -> date:
    """Current UTC date"""
    return now().date()
