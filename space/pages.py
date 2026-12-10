"""Placeholder pages for sections not built yet: Notes, Focus sessions, and Settings."""

from flask import Blueprint, render_template

from space.auth import login_required

pages_bp = Blueprint("pages", __name__)

# Page key -> (title, description of the planned feature)
PLACEHOLDERS = {
    "notes": ("Notes", "Write Cornell Style notes and organize them with folders and tags."),
    "focus": ("Focus sessions", "Run focus sessions with timed breaks."),
    "settings": ("Settings", "Choose your theme, text size, and font."),
}


def _placeholder(key: str):
    """Render the shared "Coming soon" page for one section."""
    title, description = PLACEHOLDERS[key]
    return render_template("placeholder.html", title=title, description=description)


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
