"""Unit test for tasks (FR3), quick add (FR4), and the Today plan (FR5)."""

from datetime import date
from unittest.mock import patch

import pytest

from space import tasks
from space.tasks import TaskError, parse_quick_add, validate_task
from space.today import build_today_plan
from tests.unit.fakes import FakeDB

TODAY = date(2026, 12, 9)


def test_validate_task_cleans_input_and_defaults_effort():
    assert validate_task("  Read  ", "2026-12-10") == {
        "title": "Read",
        "due": "2026-12-10",
        "effort": 30,
    }


@pytest.mark.parametrize(
    ("title", "due", "effort"),
    [("", None, None), ("Read", "2026-13-40", None), ("Read", None, "lots"), ("Read", None, 2)],
)
def test_validate_task_rejects_bad_input(title, due, effort):
    with pytest.raises(TaskError):
        validate_task(title, due, effort)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Read ch 3", {"title": "Read ch 3", "due": None, "effort": 30}),
        ("Read ch 3 today 45m", {"title": "Read ch 3", "due": "2026-12-09", "effort": 45}),
        ("Lab tomorrow 2h", {"title": "Lab", "due": "2026-12-10", "effort": 120}),
        ("Essay 2026-12-12", {"title": "Essay", "due": "2026-12-12", "effort": 30}),
    ],
)
def test_parse_quickadd(text, expected):
    assert parse_quick_add(text, today=TODAY) == expected


def test_parse_quick_add_uses_todays_date_by_default():
    with patch("space.tasks.clock.today", return_value=TODAY):
        assert parse_quick_add("Lab today")["due"] == "2026-12-09"


def test_save_list_toggle_and_delete():
    db = FakeDB()
    task_id = tasks.create_task(db, "u1", validate_task("Read"))

    [task] = tasks.list_tasks(db, "u1")
    assert task["id"] == task_id and task["title"] == "Read" and task["done"] is False

    assert tasks.toggle_done(db, "u1", task_id)
    assert tasks.list_tasks(db, "u1")[0]["done"] is True

    assert tasks.delete_task(db, "u1", task_id)
    assert tasks.list_tasks(db, "u1") == []


def test_users_only_see_and_change_thier_own_tasks():
    db = FakeDB()
    task_id = tasks.create_task(db, "alice", validate_task("Alice's task"))

    assert tasks.list_tasks(db, "bob") == []
    assert not tasks.toggle_done(db, "bob", task_id)
    assert not tasks.delete_task(db, "bob", task_id)
    assert tasks.list_tasks(db, "alice")[0]["done"] is False


def test_today_plan_groups_and_orders_tasks():
    def task(title, due, effort=30, done=False):
        return {"title": title, "due": due, "effort": effort, "done": done}

    plan = build_today_plan(
        [
            task("Big today", "2026-12-09", 90),
            task("Late", "2026-12-08"),
            task("Small today", "2026-12-09", 15),
            task("Friday", "2026-12-11"),
            task("Someday", None),
            task("Finished", "2026-12-09", done=True),
        ],
        TODAY,
    )

    def titles(group):
        return [t["title"] for t in plan[group]]

    assert titles("overdue") == ["Late"]
    assert titles("today") == ["Small today", "Big today"]
    assert titles("upcoming") == ["Friday"]
    assert titles("no_date") == ["Someday"]
    assert titles("done") == ["Finished"]
