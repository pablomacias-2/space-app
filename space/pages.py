from flask import Blueprint, render_template

from space.auth import login_required

pages_bp = Blueprint("pages", __name__)

PLACEHOLDERS = {
    "tasks": ("Tasks", "Add, edit, and complete tasks with due dates and effort."),
    "notes": ("Notes", "Write Cornell Style notes and organize them with folders and tags."),
    "focus": ("Focus sessions", "Run focus sessions with timed breaks."),
    "settings": ("Settings", "Choose your theme, text size, and font."),
}


def _placeholder(key: str):
    title, description = PLACEHOLDERS[key]
    return render_template("placeholder.html", title=title, description=description)


@pages_bp.get("/tasks")
@login_required
def tasks():
    return _placeholder("tasks")


@pages_bp.get("/notes")
@login_required
def notes():
    return _placeholder("notes")


@pages_bp.get("/focus")
@login_required
def focus():
    return _placeholder("focus")


@pages_bp.get("/settings")
@login_required
def settings():
    return _placeholder("settings")
