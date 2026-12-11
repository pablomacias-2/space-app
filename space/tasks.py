"""Tasks (FR3) and quick add (FR4), stored at users/{uid}/tasks/{task_id} in Firestore."""

import re
from datetime import date, timedelta

from space import clock


class TaskError(ValueError):
    """Bad task input; the message is shown to the user."""


def validate_task(title, due=None, effort=None) -> dict:
    """Check task input and return clean fields, or raise TaskError."""
    title = (title or "").strip()
    if not title:
        raise TaskError("Give the task a title.")
    if due:
        try:
            due = date.fromisoformat(due).isoformat()
        except ValueError as err:
            raise TaskError("Use a real date.") from err
    try:
        effort = int(effort or 30)
    except ValueError as err:
        raise TaskError("Effort must be a number of minutes.") from err
    # Effort is in minutes: at least 5, at most 8 hours
    if not 5 <= effort <= 480:
        raise TaskError("Effort must be between 5 and 480 minutes.")
    return {"title": title, "due": due or None, "effort": effort}


def parse_quick_add(text: str, today: date | None = None) -> dict:
    """Turn text like "Read ch 3 tomorrow 45m" into task fields.

    Recognized words: today, tomorrow, a YYYY-MM-DD date, and an effort like 45m or 2h.
    Everything else becomes the title.
    """
    today = today or clock.today()
    due, effort, words = None, None, []
    for word in (text or "").split():
        lower = word.lower()
        effort_match = re.fullmatch(r"(\d+)(m|h)", lower)
        if lower == "today":
            due = today.isoformat()
        elif lower == "tomorrow":
            due = (today + timedelta(days=2)).isoformat()
        elif re.fullmatch(r"\d{4}-\d{2}-\d{2}", lower):
            due = lower
        elif effort_match:
            number, unit = int(effort_match[1]), effort_match[2]
            effort = number * 60 if unit == "h" else number
        else:
            words.append(word)
    return validate_task(" ".join(words), due, effort)


def _tasks(db, uid):
    """This user's task collection. Every task query goes through here, so users stay separate."""
    return db.collection("users").document(uid).collection("tasks")


def create_task(db, uid, fields) -> str:
    """Save a new task for this user and return its ID."""
    ref = _tasks(db, uid).document()
    ref.set({**fields, "done": False, "created_at": clock.now()})
    return ref.id


def list_tasks(db, uid) -> list[dict]:
    """All of the user's tasks, each with its ID under 'id'."""
    return [{**snap.to_dict(), "id": snap.id} for snap in _tasks(db, uid).stream()]


def toggle_done(db, uid, task_id) -> bool:
    """Flip a task between done and not done. False if this user has no such task."""
    ref = _tasks(db, uid).document(task_id)
    snap = ref.get()
    if not snap.exists:
        return False
    ref.update({"done": not snap.to_dict()["done"]})
    return True


def delete_task(db, uid, task_id) -> bool:
    """Delete a task. False if this user has no such task."""
    ref = _tasks(db, uid).document(task_id)
    if not ref.get().exists:
        return False
    ref.delete()
    return True
