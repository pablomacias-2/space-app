"""Integration tests must run against the emulators, never real Firebase."""

import os

import pytest


def pytest_configure(config):
    missing = [
        name
        for name in ("FIRESTORE_EMULATOR_HOST", "FIREBASE_AUTH_EMULATOR_HOST")
        if not os.environ.get(name)
    ]
    if missing:
        raise pytest.UsageError(
            f"{', '.join(missing)} not set. Run integration tests through "
            '`firebase emulators: exec --project demo-space "pytest tests/integration"`.'
        )
