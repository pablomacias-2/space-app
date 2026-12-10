"""Single source of the current time, so tests can mock it."""

from datetime import UTC, date, datetime
from zoneinfo import ZoneInfo

# "Today" follows Pacific time; using UTC made tasks roll over to tomorrow at 4 pm
TIMEZONE = ZoneInfo("America/Los_Angeles")


def now() -> datetime:
    """Current time, timezone-aware, in UTC."""
    return datetime.now(UTC)


def today() -> date:
    """Today's date in Pacific time (not UTC)."""
    return now().astimezone(TIMEZONE).date()
