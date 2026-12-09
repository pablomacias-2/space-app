"""Unit tests for space.users. Firestore is replaced with a mock."""

from datetime import UTC, datetime
from unittest.mock import MagicMock, patch

from space.users import DEFAULT_SETTINGS, get_or_create_profile

FIXED = datetime(2026, 12, 8, 12, 0, tzinfo=UTC)


def _fake_db(exists: bool, data: dict | None = None):
    db = MagicMock()
    ref = db.collection.return_value.document.return_value
    ref.get.return_value.exists = exists
    ref.get.return_value.to_dict.return_value = data
    return db, ref


def test_returns_existing_profile_without_writing():
    existing = {"email": "a@b.com", "settings": {"theme": "dark"}}
    db, ref = _fake_db(exists=True, data=existing)

    profile = get_or_create_profile(db, "uid123", "a@b.com")

    db.collection.assert_called_once_with("users")
    db.collection.return_value.document.assert_called_once_with("uid123")
    assert profile == existing
    ref.set.assert_not_called()


def test_creates_profile_on_first_sign_in():
    db, ref = _fake_db(exists=False)

    with patch("space.users.clock.now", return_value=FIXED):
        profile = get_or_create_profile(db, "uid123", "a@b.com")

    expected = {"email": "a@b.com", "created_at": FIXED, "settings": DEFAULT_SETTINGS}
    ref.set.assert_called_once_with(expected)
    assert profile == expected
