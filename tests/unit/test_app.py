"""Unit tests for app factory and health endpoint."""

from unittest.mock import patch

from space import create_app


def test_healthz_returns_ok(client):
    resp = client.get("/healthz")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_healthz_reports_version_from_env(client, monkeypatch):
    monkeypatch.setenv("APP_VERSION", "abc123")
    assert client.get("/healthz").get_json()["version"] == "abc123"


# Todo: fails unitl space/template/index.html has content (home page must contain "SPACE")
def test_index_renders(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"SPACE" in resp.data


def test_create_app_loads_config_from_env_when_none_given():
    with patch.dict("os.environ", {"APP_ENV": "development"}, clear=True):
        app = create_app()
    assert app.config["APP_ENV"] == "development"
    assert app.config["SECRET_KEY"]
