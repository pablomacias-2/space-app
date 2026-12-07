"""Health check endpoint used by CI and the deploy workflow."""

import os

from flask import Blueprint, jsonify

health_bp = Blueprint("health", __name__)


@health_bp.get("/healthz")
def healthz():
    return jsonify(status="ok", version=os.environ.get("APP_VERSION", "dev"))
