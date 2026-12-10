"""Firestore connections: the emulator in dev/CI, real Firestore in production."""

import os

# One shared client per process, created the first time it's needed
_db = None


def get_db(project_id: str):
    """Return a shared Firestore client, creating it on first use."""
    global _db
    if _db is not None:
        return _db

    # The emulator needs no real credentials; production uses Cloud Run's service account
    if os.environ.get("FIRESTORE_EMULATOR_HOST"):
        from google.auth.credentials import AnonymousCredentials
        from google.cloud import firestore

        _db = firestore.Client(project=project_id, credentials=AnonymousCredentials())

    else:
        from firebase_admin import firestore as admin_firestore

        _db = admin_firestore.client(app=get_app(project_id))

    return _db


def get_app(project_id: str):
    """Return the Firebase Admin app, initializing it on first use."""
    import firebase_admin

    try:
        return firebase_admin.get_app()
    except ValueError:
        return firebase_admin.initialize_app(options={"projectId": project_id})


def reset_db() -> None:
    """Forget the cached client (used by tests)."""
    global _db
    _db = None
