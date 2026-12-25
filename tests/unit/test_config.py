import pytest

from pydantic import ValidationError

from backend_lambda.core.config import Settings, get_settings


def test_local_configuration():

    settings = Settings(
        _env_file=None,
        environment="local",
        auth_mode="demo",
    )

    assert settings.environment == "local"
    assert settings.auth_mode == "demo"


def test_production_demo_rejected():

    with pytest.raises(ValidationError):

        Settings(
            _env_file=None,
            environment="prod",
            auth_mode="demo",
        )


def test_environment_variable(monkeypatch):

    monkeypatch.setenv(
        "PSD_APP_NAME",
        "Test PSD API",
    )

    settings = Settings(_env_file=None)

    assert settings.app_name == "Test PSD API"


def test_settings_cache():

    get_settings.cache_clear()

    try:
        assert get_settings() is get_settings()
    finally:
        get_settings.cache_clear()