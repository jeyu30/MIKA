from pathlib import Path

import pytest

from mika.core.config import load_settings


def test_missing_config_uses_safe_defaults(tmp_path: Path) -> None:
    settings = load_settings(tmp_path / "missing.toml")
    assert settings.app.name == "MIKA"
    assert settings.llm.provider == "ollama"
    assert settings.security.require_confirmation_for_sensitive_actions is True


def test_valid_config_is_loaded(tmp_path: Path) -> None:
    config = tmp_path / "config.toml"
    config.write_text(
        '[app]\nname = "MIKA Dev"\nlog_level = "DEBUG"\n'
        '[llm]\nbase_url = "http://localhost:11434/"\nrequest_timeout_seconds = 30\n',
        encoding="utf-8",
    )
    settings = load_settings(config)
    assert settings.app.name == "MIKA Dev"
    assert settings.app.log_level == "DEBUG"
    assert settings.llm.base_url == "http://localhost:11434"
    assert settings.llm.request_timeout_seconds == 30


def test_invalid_log_level_is_rejected(tmp_path: Path) -> None:
    config = tmp_path / "config.toml"
    config.write_text('[app]\nlog_level = "LOUD"\n', encoding="utf-8")
    with pytest.raises(ValueError, match="log_level"):
        load_settings(config)


def test_invalid_timeout_is_rejected(tmp_path: Path) -> None:
    config = tmp_path / "config.toml"
    config.write_text('[llm]\nrequest_timeout_seconds = 0\n', encoding="utf-8")
    with pytest.raises(ValueError, match="greater than zero"):
        load_settings(config)
