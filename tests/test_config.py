"""Tests for app.core.config.

These build ``Settings`` directly (rather than via the cached ``get_settings``)
so each test sees a fresh object reflecting the monkeypatched environment.
"""

import pytest

from app.core.config import Settings


def test_defaults_applied(monkeypatch):
    """Unset optional vars fall back to their defaults."""
    monkeypatch.delenv("MODEL_NAME", raising=False)
    monkeypatch.delenv("PORT", raising=False)

    settings = Settings()

    assert settings.model_name == "gpt-4o-mini"
    assert settings.port == 8000


def test_reads_from_environment(monkeypatch):
    """Settings pick up values from the environment."""
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-openai")
    monkeypatch.setenv("TAVILY_API_KEY", "tvly-test")
    monkeypatch.setenv("MODEL_NAME", "gpt-4o")

    settings = Settings()

    assert settings.openai_api_key == "sk-test-openai"
    assert settings.tavily_api_key == "tvly-test"
    assert settings.model_name == "gpt-4o"


def test_keys_are_stripped(monkeypatch):
    """Surrounding whitespace is trimmed from API keys."""
    monkeypatch.setenv("OPENAI_API_KEY", "  sk-padded  ")

    settings = Settings()

    assert settings.openai_api_key == "sk-padded"


def test_validate_openai_key_passes_when_present(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")

    Settings().validate_openai_key()  # should not raise


def test_validate_openai_key_raises_when_missing(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "")

    with pytest.raises(ValueError, match="OPENAI_API_KEY"):
        Settings().validate_openai_key()


def test_validate_tavily_key_raises_when_missing(monkeypatch):
    monkeypatch.setenv("TAVILY_API_KEY", "")

    with pytest.raises(ValueError, match="TAVILY_API_KEY"):
        Settings().validate_tavily_key()
