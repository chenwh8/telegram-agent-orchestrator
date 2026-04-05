"""Tests for configuration management."""
import os

import pytest

from src.config import Config, load_config


def test_config_defaults(monkeypatch):
    monkeypatch.setenv("TELEGRAM_TOKEN", "test-token")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("DEFAULT_AGENT", raising=False)
    monkeypatch.delenv("LOG_LEVEL", raising=False)
    monkeypatch.delenv("ALLOWED_USER_IDS", raising=False)

    cfg = Config()
    cfg.telegram_token = "test-token"
    assert cfg.openai_api_key is None
    assert cfg.default_agent == "openai"
    assert cfg.log_level == "INFO"
    assert cfg.allowed_user_ids == []
    assert cfg.max_message_length == 4096


def test_config_allowed_user_ids(monkeypatch):
    monkeypatch.setenv("ALLOWED_USER_IDS", "123,456,789")
    cfg = Config()
    assert cfg.allowed_user_ids == [123, 456, 789]


def test_config_allowed_user_ids_ignores_non_digits(monkeypatch):
    monkeypatch.setenv("ALLOWED_USER_IDS", "123,abc,456")
    cfg = Config()
    assert cfg.allowed_user_ids == [123, 456]


def test_load_config_raises_without_token(monkeypatch):
    monkeypatch.delenv("TELEGRAM_TOKEN", raising=False)
    with pytest.raises(ValueError, match="TELEGRAM_TOKEN"):
        load_config()


def test_load_config_succeeds_with_token(monkeypatch):
    monkeypatch.setenv("TELEGRAM_TOKEN", "abc123")
    cfg = load_config()
    assert cfg.telegram_token == "abc123"
