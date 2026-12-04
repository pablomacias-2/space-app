"""Single source of the current time, so tests can mock it."""

from datetime import UTC, date, datetime


# Current time, timezone-aware, in UTC
def now() -> datetime:
    return datetime.now(UTC)


# Current UTC date
def today() -> date:
    return now().date()
