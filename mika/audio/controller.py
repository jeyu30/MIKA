"""Safe orchestration for voice capture, transcription, and speech output."""
from __future__ import annotations
from threading import Event, RLock
from mika.audio.interfaces import AudioCapture, SpeechRecognizer, SpeechSynthesizer
from mika.audio.models import Transcript, VoiceConfig
from mika.core.state import AssistantState, StateMachine

class VoiceController:
    """Coordinates injected voice providers; it never runs desktop actions."""
    def __init__(self, config: VoiceConfig, capture: AudioCapture,
                 recognizer: SpeechRecognizer, synthesizer: SpeechSynthesizer,
                 state_machine: StateMachine | None = None) -> None:
        self.config = config
        self._capture = capture
        self._recognizer = recognizer
        self._synthesizer = synthesizer
        self._state = state_machine or StateMachine()
        self._lock = RLock()
        self._interrupted = Event()

    @property
    def state(self) -> AssistantState:
        return self._state.state

    def listen_once(self) -> Transcript:
        """Record one bounded utterance and transcribe it."""
        if not self.config.enabled:
            raise RuntimeError("Voice input is disabled in configuration.")
        with self._lock:
            if self._state.state is AssistantState.STOPPED:
                raise RuntimeError("MIKA is stopped; voice input is unavailable.")
            if self._state.state is not AssistantState.IDLE:
                raise RuntimeError("MIKA is busy and cannot start a new recording.")
            self._state.transition(AssistantState.LISTENING)
        try:
            audio = self._capture.record(max_seconds=self.config.max_recording_seconds)
            if not audio:
                raise ValueError("No audio was captured.")
            self._state.transition(AssistantState.THINKING)
            result = self._recognizer.transcribe(audio, language=self.config.language)
            if not result.text.strip():
                raise ValueError("No speech was recognized.")
            return result
        finally:
            if self._state.state is not AssistantState.STOPPED:
                self._state.transition(AssistantState.IDLE)

    def speak(self, text: str) -> None:
        """Speak a response; stop() can interrupt the active synthesizer."""
        if not self.config.enabled:
            raise RuntimeError("Voice output is disabled in configuration.")
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Speech text must not be empty.")
        with self._lock:
            if self._state.state is AssistantState.STOPPED:
                raise RuntimeError("MIKA is stopped; speech is unavailable.")
            if self._state.state is not AssistantState.IDLE:
                raise RuntimeError("MIKA is busy.")
            self._interrupted.clear()
            self._state.transition(AssistantState.THINKING)
            self._state.transition(AssistantState.SPEAKING)
        try:
            self._synthesizer.speak(text)
        finally:
            if self._state.state is not AssistantState.STOPPED:
                self._state.transition(AssistantState.IDLE)

    def interrupt(self) -> bool:
        """Stop current speech when barge-in is enabled."""
        if not self.config.barge_in_enabled or self._state.state is not AssistantState.SPEAKING:
            return False
        self._interrupted.set()
        self._synthesizer.stop()
        return True

    def emergency_stop(self) -> None:
        """Stop capture and speech, then latch the assistant in STOPPED state."""
        self._capture.stop()
        self._synthesizer.stop()
        self._state.emergency_stop()
