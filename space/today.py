"""Today plan (FR5): groups tasks and orders them by deadline, then effort."""

from datetime import date


def build_today_plan(tasks: list[dict], today: date) -> dict:
    """Split tasks into overdue, today, upcoming, no date, and done; each group stays sorted."""
    plan = {"overdue": [], "today": [], "upcoming": [], "no_date": [], "done": []}
    day = today.isoformat()

    # Sort once: dated tasks first (earliest deadline), then shortest effort first
    ordered = sorted(tasks, key=lambda t: (t["due"] is None, t["due"] or "", t["effort"]))
    for task in ordered:
        if task["done"]:
            plan["done"].append(task)
        elif task["due"] is None:
            plan["no_date"].append(task)
        elif task["due"] < day:  # ISO dates (YYYY-MM-DD) compare correctly as strings
            plan["overdue"].append(task)
        elif task["due"] == day:
            plan["today"].append(task)
        else:
            plan["upcoming"].append(task)
    return plan
