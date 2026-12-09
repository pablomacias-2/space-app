"""Unit test for space.auth. Firebase is replaced with mocks."""

import sys
from unittest.mock import MagicMock, patch

from space.auth import login_required, verify_token

CLAIMS = {"uid": "u1", "email": "a@b.com"}


def test_session_requires_token(client):
    resp = client.post("/session", json={})
    assert resp.status_code == 400


def test_session_rejects_invalid_token(client):
    with patch("space.auth.verify_token", side_effect=ValueError("bad token")):
        resp = client.post("/session", json={"idToken": "bad"})
    assert resp.status_code == 401
    with client.session_transaction() as sess:
        assert "uid" not in sess


def test_session_signs_in_and_creates_profile(client):
    with (
        patch("space.auth.verify_token", return_value=CLAIMS) as verify,
        patch("space.auth.get_db") as get_db,
        patch("space.auth.get_or_create_profile") as get_profile,
    ):
        resp = client.post("/session", json={"idToken": "good"})

    assert resp.status_code == 200
    assert resp.get_json()["redirect"] == "/"
    verify.assert_called_once_with("good", "demo-space")
    get_profile.assert_called_once_with(get_db.return_value, "u1", "a@b.com")
    with client.session_transaction() as sess:
        assert sess["uid"] == "u1"
        assert sess["email"] == "a@b.com"


def test_signout_clears_session(client):
    with client.session_transaction() as sess:
        sess["uid"] = "u1"

    resp = client.post("/signout")

    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/signin")
    with client.session_transaction() as sess:
        assert "uid" not in sess


def test_login_required_redirects_when_signed_out(app):
    app.add_url_rule("/private", "private", login_required(lambda: "secret"))
    resp = app.test_client().get("/private")
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/signin")


def test_login_required_allows_signed_in_user(app):
    app.add_url_rule("/private", "private", login_required(lambda: "secret"))
    client = app.test_client()
    with client.session_transaction() as sess:
        sess["uid"] = "u1"
    resp = client.get("/private")
    assert resp.status_code == 200
    assert resp.data == b"secret"


def test_verify_token_uses_firebase_admin():
    admin = MagicMock()
    modules = {"firebase_admin": admin, "firebase_admin.auth": admin.auth}
    with patch.dict(sys.modules, modules), patch("space.firebase.get_app") as get_app:
        claims = verify_token("tok", "demo-space")

    get_app.assert_called_once_with("demo-space")
    admin.auth.verify_id_token.assert_called_once_with("tok", app=get_app.return_value)
    assert claims is admin.auth.verify_id_token.return_value


def test_signin_page_renders(client):
    resp = client.get("/signin")
    assert resp.status_code == 200
    assert b"Welcome back." in resp.data
    assert b'id="signin-form"' in resp.data


def test_signin_page_includes_firebase_config(client):
    resp = client.get("/signin")
    assert b'id="firebase-config"' in resp.data
    assert b'"projectId": "demo-space"' in resp.data
    assert b"js/signin.js" in resp.data


def test_signin_redirects_when_already_signed_in(client):
    with client.session_transaction() as sess:
        sess["uid"] = "u1"
    resp = client.get("/signin")
    assert resp.status_code == 302
    assert resp.headers["Location"] == "/"


def test_keep_me_signed_in_makes_session_permanent(client):
    with (
        patch("space.auth.verify_token", return_value=CLAIMS),
        patch("space.auth.get_db"),
        patch("space.auth.get_or_create_profile"),
    ):
        client.post("/session", json={"idToken": "good", "remember": True})
    with client.session_transaction() as sess:
        assert sess.permanent is True
