"""Load and validate MIKA configuration without exposing secrets."""

from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True, slots=True)
class AppSettings:
    name: str = "MIKA"
    environment: str = "development"
    log_level: str = "INFO"


@dataclass(frozen=True, slots=True)
class LLMSettings:
    provider: str = "ollama"
    base_url: str = "http://127.0.0.1:11434"
    model: str = "qwen2.5:1.5b"
    request_timeout_seconds: int = 90


@dataclass(frozen=True, slots=True)
class VoiceSettings:
    enabled: bool = False


@dataclass(frozen=True, slots=True)
class SecuritySettings:
    require_confirmation_for_sensitive_actions: bool = True
    emergency_stop_enabled: bool = True


@dataclass(frozen=True, slots=True)
class PathSettings:
    data_dir: Path = Path("data")
    log_dir: Path = Path("logs")


@dataclass(frozen=True, slots=True)
class Settings:
    app: AppSettings = AppSettings()
    llm: LLMSettings = LLMSettings()
    voice: VoiceSettings = VoiceSettings()
    security: SecuritySettings = SecuritySettings()
    paths: PathSettings = PathSettings()


def _section(raw: dict[str, Any], name: str) -> dict[str, Any]:
    value = raw.get(name, {})
    if not isinstance(value, dict):
        raise ValueError(f"Configuration section [{name}] must be a table.")
    return value


def load_settings(config_path: str | Path | None = None) -> Settings:
    """Load settings from TOML, optionally using MIKA_CONFIG as the path.

    Missing configuration is allowed and results in safe defaults. A malformed
    configuration or invalid value raises ValueError with a useful message.
    """
    if config_path is None:
        configured_path = os.environ.get("MIKA_CONFIG", "config.toml")
        path = Path(configured_path)
    else:
        path = Path(config_path)

    if path.exists():
        try:
            with path.open("rb") as file:
                raw = tomllib.load(file)
        except tomllib.TOMLDecodeError as exc:
            raise ValueError(f"Invalid TOML configuration in {path}: {exc}") from exc
    else:
        raw = {}

    app = _section(raw, "app")
    llm = _section(raw, "llm")
    voice = _section(raw, "voice")
    security = _section(raw, "security")
    paths = _section(raw, "paths")

    app_settings = AppSettings(
        name=str(app.get("name", "MIKA")),
        environment=str(app.get("environment", "development")),
        log_level=str(app.get("log_level", "INFO")).upper(),
    )
    llm_settings = LLMSettings(
        provider=str(llm.get("provider", "ollama")).lower(),
        base_url=str(llm.get("base_url", "http://127.0.0.1:11434")).rstrip("/"),
        model=str(llm.get("model", "qwen2.5:1.5b")),
        request_timeout_seconds=int(llm.get("request_timeout_seconds", 90)),
    )
    voice_settings = VoiceSettings(enabled=bool(voice.get("enabled", False)))
    security_settings = SecuritySettings(
        require_confirmation_for_sensitive_actions=bool(
            security.get("require_confirmation_for_sensitive_actions", True)
        ),
        emergency_stop_enabled=bool(security.get("emergency_stop_enabled", True)),
    )
    path_settings = PathSettings(
        data_dir=Path(paths.get("data_dir", "data")),
        log_dir=Path(paths.get("log_dir", "logs")),
    )

    if not app_settings.name.strip():
        raise ValueError("app.name must not be empty.")
    if app_settings.log_level not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
        raise ValueError("app.log_level must be DEBUG, INFO, WARNING, ERROR, or CRITICAL.")
    if not llm_settings.base_url.startswith(("http://", "https://")):
        raise ValueError("llm.base_url must be an HTTP or HTTPS URL.")
    if llm_settings.request_timeout_seconds <= 0:
        raise ValueError("llm.request_timeout_seconds must be greater than zero.")

    return Settings(
        app=app_settings,
        llm=llm_settings,
        voice=voice_settings,
        security=security_settings,
        paths=path_settings,
    )
