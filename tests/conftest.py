"""Shared fixtures: a test app and its test client."""

import pytest

from space import create_app
from space.config import Config
from space.firebase import reset_db


@pytest.fixture
def app():
    app = create_app(Config(testing=True, secret_key="test-secret"))
    yield app
    reset_db()


@pytest.fixture
def client(app):
    return app.test_client()
