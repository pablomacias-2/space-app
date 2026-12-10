"""Unit tests use a fresh in memory fake Firebase instead of the real one."""

from unittest.mock import patch

import pytest

from tests.unit.fakes import FakeDB


@pytest.fixture(autouse=True)
def fake_db():
    db = FakeDB()
    with patch("space.task_views.get_db", return_value=db):
        yield db
