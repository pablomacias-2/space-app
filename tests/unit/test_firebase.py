"""Unit tests for space.firebase. Firebase libraries are replaced with mocks."""

import sys
from unittest.mock import MagicMock, patch

import pytest

from space import firebase


@pytest.fixture(autouse=True)
def fresh_db():
    firebase.reset_db()
    yield
    firebase.reset_db()


def _fake_google_modules():
    google = MagicMock()
    fs = MagicMock()
    google.cloud.firestore = fs
    modules = {
        "google": google,
        "google.auth": google.auth,
        "google.auth.credentials": google.auth.credentials,
        "google.cloud": google.cloud,
        "google.cloud.firestore": fs,
    }
    return modules, fs, google.auth.credentials.AnonymousCredentials


def _fake_admin_modules():
    admin = MagicMock()
    return {"firebase_admin": admin, "firebase_admin.firestore": admin.firestore}, admin


def test_emulator_uses_anonymous_credentials(monkeypatch):
    monkeypatch.setenv("FIRESTORE_EMULATOR_HOST", "localhost:8080")
    modules, fs, anon = _fake_google_modules()
    with patch.dict(sys.modules, modules):
        db = firebase.get_db("demo-space")
    fs.Client.assert_called_once_with(
        project="demo-space", credentials=anon.return_value
    )
    assert db is fs.Client.return_value


def test_production_initializes_firebase_admin(monkeypatch):
    monkeypatch.delenv("FIRESTORE_EMULATOR_HOST", raising=False)
    modules, admin = _fake_admin_modules()
    admin.get_app.side_effect = ValueError("no app")
    with patch.dict(sys.modules, modules):
        db = firebase.get_db("space-prod")
    admin.initialize_app.assert_called_once_with(options={"projectId": "space-prod"})
    admin.firestore.client.assert_called_once_with(
        app=admin.initialize_app.return_value
    )
    assert db is admin.firestore.client.return_value


def test_production_reuses_existing_firebase_app(monkeypatch):
    monkeypatch.delenv("FIRESTORE_EMULATOR_HOST", raising=False)
    modules, admin = _fake_admin_modules()
    with patch.dict(sys.modules, modules):
        firebase.get_db("space-prod")
        admin.intializes_app.assert_not_called()
        admin.firestore.client.assert_called_once_with(app=admin.get_app.return_value)


def test_client_is_cached(monkeypatch):
    monkeypatch.setenv("FIRESTORE_EMULATOR_HOST", "localhost:8080")
    modules, fs, _ = _fake_google_modules()
    with patch.dict(sys.modules, modules):
        first = firebase.get_db("demo-space")
        second = firebase.get_db("demo-space")
    assert first is second
    fs.Client.assert_called_once()
