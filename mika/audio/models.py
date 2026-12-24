"""Typed data models for voice interactions."""
from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class Transcript:
    text: str
    is_final: bool = True
    language: str | None = None

@dataclass(frozen=True, slots=True)
class VoiceConfig:
    enabled: bool = False
    wake_word_enabled: bool = False
    barge_in_enabled: bool = True
    max_recording_seconds: int = 30
    language: str = "en"

    def __post_init__(self) -> None:
        if not 1 <= self.max_recording_seconds <= 300:
            raise ValueError("max_recording_seconds must be between 1 and 300.")
        if not self.language.strip():
            raise ValueError("language must not be empty.")
