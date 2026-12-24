"""Desktop GUI application factory."""
from __future__ import annotations
import tkinter as tk
from mika.brain.agent import AssistantAgent
from mika.brain.provider import OllamaClient
from mika.core.config import Settings
from mika.gui.window import MikaWindow

def create_window(settings: Settings) -> tuple[tk.Tk, MikaWindow]:
    """Create the Tk root and wire the configured language-model client."""
    root = tk.Tk()
    agent = AssistantAgent(OllamaClient(settings.llm))
    window = MikaWindow(root, agent, title=settings.app.name)
    return root, window

def run(settings: Settings) -> None:
    root, _window = create_window(settings)
    root.mainloop()
