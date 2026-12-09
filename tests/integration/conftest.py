"""Integration test must run against the emulators, never real Firebase."""

import os

import pytest


def pytest_configure(config):
    if not os.environ.get("FIRESTORE_EMULATOR_HOST"):
        raise pytest.UsageError(
            "FIRESTORE_EMULATOR_HOST IS NOT SET RUN INTEGRATION TEST THROUGH "
            '`firebase emulators: exec --project demo-space "pytest tests/integration"`.'
        )
