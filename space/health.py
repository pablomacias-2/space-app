"""Health check endpoint used by CI and the deploy workflow."""

import os

from flask import Blueprint, jsonify

health_bp = Blueprint("health", __name__)


@health_bp.get("/health")
def health():
    """Report that the app is running and which version is deployed."""
    return jsonify(status="ok", version=os.environ.get("APP_VERSION", "dev"))
