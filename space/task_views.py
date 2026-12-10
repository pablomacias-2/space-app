"""Today page (FR5) with quick add (FR4) and task complete/delete (FR3)."""

from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, session

from space import clock, tasks
from space.auth import login_required
from space.firebase import get_db
from space.today import build_today_plan

tasks_bp = Blueprint("tasks", __name__)


def _db():
    """Firestore client for this app's project."""
    return get_db(current_app.config["FIREBASE_PROJECT_ID"])


@tasks_bp.get("/")
@login_required
def today():
    """Show the signed-in user's tasks grouped into the Today plan."""
    plan = build_today_plan(tasks.list_tasks(_db(), session["uid"]), clock.today())
    return render_template("today.html", plan=plan)


@tasks_bp.post("/tasks/quick")
@login_required
def quick_add():
    """Create a task from the quick add box; bad input is shown as a message."""
    try:
        fields = tasks.parse_quick_add(request.form.get("text", ""))
    except tasks.TaskError as err:
        flash(str(err))
    else:
        tasks.create_task(_db(), session["uid"], fields)
    return redirect("/")


@tasks_bp.post("/tasks/<task_id>/toggle")
@login_required
def toggle(task_id):
    """Mark a task done or not done. 404 if it isn't this user's task."""
    if not tasks.toggle_done(_db(), session["uid"], task_id):
        abort(404)
    return redirect("/")


@tasks_bp.post("/tasks/<task_id>/delete")
@login_required
def delete(task_id):
    """Delete a task. 404 if it isn't this user's task."""
    if not tasks.delete_task(_db(), session["uid"], task_id):
        abort(404)
    return redirect("/")
