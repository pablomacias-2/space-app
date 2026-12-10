"""Integration test: wuick add , the Today plan, complete and delete, checked in Firestore."""

from space.firebase import get_db
from tests.integration.helpers import sign_in, sign_up


def _stored(app, uid):
    db = get_db(app.config["FIREBASE_PROJECT_ID"])
    tasks = db.collection("users").document(uid).collection("tasks").stream()
    return {snap.id: snap.to_dict() for snap in tasks}


def test_tasks_flow(app, client):
    user = sign_up()
    sign_in(client, user)

    client.post("/tasks/quick", data={"text": "Long essay today 2h"})
    client.post("/tasks/quick", data={"text": "Short reading today 15m"})

    stored = _stored(app, user["uid"])
    assert sorted(t["title"] for t in stored.values()) == ["Long essay", "Short reading"]

    html = client.get("/").get_data(as_text=True)
    assert html.index("Short reading") < html.index("Long essay")

    essay_id = next(i for i, t in stored.items() if t["title"] == "Long essay")
    client.post(f"/tasks/{essay_id}/toggle")
    assert _stored(app, user["uid"])[essay_id]["done"] is True

    client.post(f"/tasks/{essay_id}/delete")
    assert essay_id not in _stored(app, user["uid"])
