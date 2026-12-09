"""Helpers that create test accounts in the Firebase Auth emulator
and sign the Flask test client in as them."""

import json
import os
import urllib.request
import uuid


def _auth_emulator_url(path: str) -> str:
    host = os.environ["FIREBASE_AUTH_EMULATOR_HOST"]
    return f"http://{host}/identitytoolkit.googleapis.com/v1/{path}?key=demo-api-key"


def sign_up(password: str = "password123") -> dict:
    """Create a new user in the Auth emulator and return its uid, email, and ID token."""
    email = f"user-{uuid.uuid4().hex[:8]}@example.com"
    body = json.dumps({"email": email, "password": password, "returnSecureToken": True})
    request = urllib.request.Request(
        _auth_emulator_url("accounts:signUp"),
        data=body.encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request) as response:
        data = json.load(response)
    return {"uid": data["localId"], "email": email, "id_token": data["idToken"]}


def sign_in(client, user: dict) -> None:
    """Sign a Flask test client in as the given user, the same way the browser does."""
    response = client.post("/session", json={"idToken": user["id_token"]})
    assert response.status_code == 200, response.get_json()
