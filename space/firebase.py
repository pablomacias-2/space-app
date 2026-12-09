"""Firestore connections: them emulator in dev/CI, real Firestore in production."""

import os

_db = None


def get_db(project_id: str):
    """Return a shared Firestore client, creating it on first use."""
    global _db
    if _db is not None:
        return _db

    if os.environ.get("FIRESTORE_EMULATOR_HOST"):
        from google.auth.credentials import AnonymousCredentials
        from google.cloud import firestore

        _db = firestore.Client(project=project_id, credentials=AnonymousCredentials())

    else:
        import firebase_admin
        from firebase_admin import firestore as admin_firestore

        try:
            app = firebase_admin.get_app()
        except ValueError:
            app = firebase_admin.initialize_app(options={"projectId": project_id})
        _db = admin_firestore.client(app=app)

    return _db


def reset_db() -> None:
    """Forget the cached client (used by test)."""
    global _db
    _db = None
