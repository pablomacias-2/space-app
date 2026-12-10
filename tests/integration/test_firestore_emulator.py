"""Integration smoke test: write, read, and delete a document in the Firestore emulator."""

import uuid

from space.firebase import get_db


def test_firestore_round_trip(app):
    db = get_db(app.config["FIREBASE_PROJECT_ID"])
    doc_id = f"smoke-{uuid.uuid4().hex}"
    ref = db.collection("smoke").document(doc_id)

    ref.set({"hello": "space"})
    assert ref.get().to_dict() == {"hello": "space"}

    ref.delete()
    assert not ref.get().exists
