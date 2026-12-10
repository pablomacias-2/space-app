"""Unit tests for the Today page routes (FR3-FR5)."""

from datetime import date
from unittest.mock import patch

import pytest

from space import tasks


@pytest.fixture
def signed_in(client):
    with client.session_transaction() as sess:
        sess["uid"] = "u1"
        sess["email"] = "a@b.com"
    with patch("space.clock.today", return_value=date(2026, 12, 9)):
        yield client


def test_quick_add_shows_task_in_its_group(signed_in, fake_db):
    signed_in.post("/tasks/quick", data={"text": "Lab report today 45m"})

    html = signed_in.get("/").get_data(as_text=True)
    assert "Due today" in html and "Lab report" in html and "45 min" in html


def test_quick_add_without_title_shows_error(signed_in, fake_db):
    resp = signed_in.post("/tasks/quick", data={"text": "tomorrow"}, follow_redirects=True)
    assert "Give the task a title." in resp.get_data(as_text=True)
    assert tasks.list_tasks(fake_db, "u1") == []


def test_toggle_and_delete(signed_in, fake_db):
    task_id = tasks.create_task(fake_db, "u1", tasks.validate_task("Read"))

    signed_in.post(f"/tasks/{task_id}/delete")
    assert tasks.list_tasks(fake_db, "u1") == []


def test_other_users_task_returns_404(signed_in, fake_db):
    theirs = tasks.create_task(fake_db, "u2", tasks.validate_task("Secret"))

    assert "Secret" not in signed_in.get("/").get_data(as_text=True)
    assert signed_in.post(f"/tasks/{theirs}/toggle").status_code == 404
    assert signed_in.post(f"/tasks/{theirs}/delete").status_code == 404
