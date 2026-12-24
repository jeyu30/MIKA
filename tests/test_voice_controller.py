"""Voice orchestration tests using deterministic fake providers."""
import pytest
from mika.audio.controller import VoiceController
from mika.audio.models import Transcript, VoiceConfig
from mika.core.state import AssistantState

class FakeCapture:
    def __init__(self, audio=b"audio"):
        self.audio = audio
        self.stopped = False
    def record(self, *, max_seconds):
        assert max_seconds == 12
        return self.audio
    def stop(self):
        self.stopped = True

class FakeRecognizer:
    def transcribe(self, audio, *, language):
        assert language == "en"
        return Transcript("Hello MIKA")

class FakeSynthesizer:
    def __init__(self):
        self.spoken = []
        self.stopped = False
    def speak(self, text, *, on_started=None):
        self.spoken.append(text)
        if on_started:
            on_started()
    def stop(self):
        self.stopped = True

def make_controller(enabled=True):
    capture, synth = FakeCapture(), FakeSynthesizer()
    controller = VoiceController(
        VoiceConfig(enabled=enabled, max_recording_seconds=12),
        capture, FakeRecognizer(), synth)
    return controller, capture, synth

def test_listen_transcribes_and_returns_to_idle():
    controller, _, _ = make_controller()
    assert controller.listen_once().text == "Hello MIKA"
    assert controller.state is AssistantState.IDLE

def test_disabled_voice_rejects_input_and_output():
    controller, _, _ = make_controller(False)
    with pytest.raises(RuntimeError):
        controller.listen_once()
    with pytest.raises(RuntimeError):
        controller.speak("Hello")

def test_speak_uses_synthesizer_and_returns_to_idle():
    controller, _, synth = make_controller()
    controller.speak("Hello there")
    assert synth.spoken == ["Hello there"]
    assert controller.state is AssistantState.IDLE

def test_emergency_stop_stops_capture_and_speech():
    controller, capture, synth = make_controller()
    controller.emergency_stop()
    assert capture.stopped and synth.stopped
    assert controller.state is AssistantState.STOPPED
    with pytest.raises(RuntimeError):
        controller.speak("Cannot speak")

def test_voice_config_bounds_recording():
    with pytest.raises(ValueError):
        VoiceConfig(max_recording_seconds=0)
