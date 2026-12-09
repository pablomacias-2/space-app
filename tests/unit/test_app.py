"""Unit tests for app factory and health endpoint."""

from unittest.mock import patch

from space import create_app


def test_health_returns_ok(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_health_reports_version_from_env(client, monkeypatch):
    monkeypatch.setenv("APP_VERSION", "abc123")
    assert client.get("/health").get_json()["version"] == "abc123"


def test_create_app_loads_config_from_env_when_none_given():
    with patch.dict("os.environ", {"APP_ENV": "development"}, clear=True):
        app = create_app()
    assert app.config["APP_ENV"] == "development"
    assert app.config["SECRET_KEY"]


def test_idnex_redirects_when_signedout(client):
    response = client.get("/")
    assert response.status_code == 302
    assert "/signin" in response.headers["Location"]


def test_index_renders_for_signed_in_user(client):
    with client.session_transaction() as sess:
        sess["uid"] = "user-1"
        sess["email"] = "test@example.com"
    response = client.get("/")
    assert response.status_code == 200
    assert b"test@example.com" in response.data
