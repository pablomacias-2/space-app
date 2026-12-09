"""Unit test for space.config"""

import pytest

from space.config import DEV_SECRET_KEY, Config, ConfigError, load_config


def test_defaults_for_development():
    cfg = load_config({})
    assert cfg.app_env == "development"
    assert cfg.secret_key == DEV_SECRET_KEY
    assert cfg.firebase_project_id == "demo-space"
    assert cfg.testing is False


def test_production_requires_secret_key():
    with pytest.raises(ConfigError):
        load_config({"APP_ENV": "production"})


def test_production_with_secret_key():
    cfg = load_config(
        {
            "APP_ENV": "production",
            "SECRET_KEY": "s3cret",
            "GOOGLE_CLOUD_PROJECT": "space-prod",
        }
    )
    assert cfg.secret_key == "s3cret"
    assert cfg.firebase_project_id == "space-prod"


def test_testing_flag():
    assert load_config({"TESTING": "1"}).testing is True


def test_flask_dict_has_expected_keys():
    d = Config().as_flask_dict()
    assert d["FIREBASE_PROJECT_ID"] == "demo-space"
    assert d["SECRET_KEY"] == DEV_SECRET_KEY
    assert d["SESSION_COOKIE_HTTPONLY"] is True


def test_secure_cookie_only_in_production():
    assert Config(app_env="production").as_flask_dict()["SESSION_COOKIE_SECURE"] is True
    assert Config().as_flask_dict()["SESSION_COOKIE_SECURE"] is False


def test_firebase_web_config_defaults_to_demo_values():
    web = load_config({}).firebase_web_config()
    assert web == {
        "apiKey": "demo-api-key",
        "authDomain": "demo-space.firebaseapp.com",
        "projectId": "demo-space",
    }


def test_firebase_web_config_from_env():
    cfg = load_config(
        {
            "GOOGLE_CLOUD_PROJECT": "space-prod",
            "FIREBASE_API_KEY": "key123",
            "FIREBASE_AUTH_EMULATOR_HOST": "127.0.0.1:9099",
        }
    )
    assert cfg.firebase_web_config()["apiKey"] == "key123"
    assert cfg.firebase_web_config()["authDomain"] == "space-prod.firebaseapp.com"
    assert cfg.as_flask_dict()["AUTH_EMULATOR_HOST"] == "127.0.0.1:9099"
