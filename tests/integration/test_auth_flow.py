"""Integration test for sign in, profile creation, invalid tokens,
and sign-out, run against the Firebase emulators."""

from space.firebase import get_db
from tests.integration.helpers import sign_in, sign_up


def _profile(app, uid):
    db = get_db(app.config["FIREBASE_PROJECT_ID"])
    return db.collection("users").document(uid).get()


def test_sign_in_creates_profile_and_opens_home_page(app, client):
    user = sign_up()

    sign_in(client, user)

    profile = _profile(app, user["uid"])
    assert profile.exists
    assert profile.to_dict()["email"] == user["email"]
    assert profile.to_dict()["settings"]["theme"] == "light"


def test_signing_in_again_keeps_the_existing_profile(app, client):
    user = sign_up()
    sign_in(client, user)
    db = get_db(app.config["FIREBASE_PROJECT_ID"])
    db.collection("users").document(user["uid"]).update({"settings.theme": "dark"})

    client.post("/signout")
    sign_in(client, user)

    assert _profile(app, user["uid"]).to_dict()["settings"]["theme"] == "dark"


def test_fake_token_is_rejected(client):
    response = client.post("/session", json={"idToken": "not-a-real-token"})

    assert response.status_code == 401
    assert client.get("/").status_code == 302


def test_sign_out_ends_the_session(client):
    sign_in(client, sign_up())
    assert client.get("/").status_code == 200

    client.post("/signout")

    assert client.get("/").status_code == 302
