"""App settings read from environment variables."""

import os
from collections.abc import Mapping
from dataclasses import dataclass

DEV_SECRET_KEY = "dev-only-change-me"


class ConfigError(RuntimeError):
    """Raised when a required setting is missing in production."""


@dataclass(frozen=True)
class Config:
    """All app settings in one place. Defaults are safe for local development."""

    app_env: str = "development"
    secret_key: str = DEV_SECRET_KEY
    firebase_project_id: str = "demo-space"
    firebase_api_key: str = "demo-api-key"
    firebase_auth_domain: str = ""
    auth_emulator_host: str = ""
    testing: bool = False

    def firebase_web_config(self) -> dict:
        """Settings the browser needs to talk to Firebase Auth (not secret)."""
        auth_domain = self.firebase_auth_domain or f"{self.firebase_project_id}.firebaseapp.com"
        return {
            "apiKey": self.firebase_api_key,
            "authDomain": auth_domain,
            "projectId": self.firebase_project_id,
        }

    def as_flask_dict(self) -> dict:
        """Convert to Flask config keys, including secure session cookie settings."""
        return {
            "APP_ENV": self.app_env,
            "SECRET_KEY": self.secret_key,
            "FIREBASE_PROJECT_ID": self.firebase_project_id,
            "FIREBASE_WEB_CONFIG": self.firebase_web_config(),
            "AUTH_EMULATOR_HOST": self.auth_emulator_host,
            "TESTING": self.testing,
            "SESSION_COOKIE_HTTPONLY": True,
            "SESSION_COOKIE_SAMESITE": "Lax",
            # Cookies only sent over HTTPS in production (local dev runs on plain HTTP)
            "SESSION_COOKIE_SECURE": self.app_env == "production",
        }


def load_config(env: Mapping[str, str] | None = None) -> Config:
    """Build a Config from environment variables (or a given mapping, for tests)."""
    env = os.environ if env is None else env
    app_env = env.get("APP_ENV", "development")
    secret_key = env.get("SECRET_KEY", "")

    # Fail fast: never run production with the shared development secret key
    if app_env == "production" and not secret_key:
        raise ConfigError("SECRET_KEY must be set in production")

    return Config(
        app_env=app_env,
        secret_key=secret_key or DEV_SECRET_KEY,
        firebase_project_id=env.get("GOOGLE_CLOUD_PROJECT", "demo-space"),
        firebase_api_key=env.get("FIREBASE_API_KEY", "demo-api-key"),
        firebase_auth_domain=env.get("FIREBASE_AUTH_DOMAIN", ""),
        auth_emulator_host=env.get("FIREBASE_AUTH_EMULATOR_HOST", ""),
        testing=env.get("TESTING", "") == "1",
    )
