"""SPACE: Study, Planning, Assessment, Comprehension, and Execution."""

from flask import Flask, render_template

from space import clock
from space.auth import auth_bp, login_required
from space.config import Config, load_config
from space.health import health_bp
from space.pages import pages_bp


def create_app(config: Config | None = None) -> Flask:
    """Build the Flask app. Tests pass their own Config and productions loads from env."""
    app = Flask(__name__)
    cfg = config or load_config()
    app.config.update(cfg.as_flask_dict())

    app.register_blueprint(health_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(pages_bp)

    @app.context_processor
    def shell_context():
        day = clock.today()
        return {"today_label": f"{day:%A, %B} {day.day}"}

    @app.get("/")
    @login_required
    def index():
        return render_template("index.html")

    return app
