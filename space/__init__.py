"""SPACE: Study, Planning, Assessment, Comprehension, and Execution."""

from flask import Flask, render_template, session

from space.auth import auth_bp, login_required
from space.config import Config, load_config
from space.health import health_bp


def create_app(config: Config | None = None) -> Flask:
    """Build the Flask app. Tests pass their own Config and productions loads from env."""
    app = Flask(__name__)
    cfg = config or load_config()
    app.config.update(cfg.as_flask_dict())

    app.register_blueprint(health_bp)
    app.register_blueprint(auth_bp)

    @app.get("/")
    @login_required
    def index():
        return render_template("index.html", email=session.get("email", ""))

    return app
