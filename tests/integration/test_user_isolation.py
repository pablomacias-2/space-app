"""Integration test: one user can't see or change another user's tasks."""

from space.firebase import get_db
from tests.integration.helpers import sign_in, sign_up


def test_users_cannot_touch_each_others_tasks(app):
    alice, bob = sign_up(), sign_up()
    alice_client, bob_client = app.test_client(), app.test_client()
    sign_in(alice_client, alice)
    sign_in(bob_client, bob)

    alice_client.post("/tasks/quick", data={"text": "Alice private task today"})
    db = get_db(app.config["FIREBASE_PROJECT_ID"])
    tasks_ref = db.collection("users").document(alice["uid"]).collection("tasks")
    [task] = list(tasks_ref.stream())

    assert "Alice private task" not in bob_client.get("/").get_data(as_text=True)
    assert bob_client.post(f"/tasks/{task.id}/toggle").status_code == 404
    assert bob_client.post(f"/tasks/{task.id}/delete").status_code == 404
    assert tasks_ref.document(task.id).get().to_dict()["done"] is False
