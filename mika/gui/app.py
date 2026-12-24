"""Desktop GUI application factory."""
from __future__ import annotations
import tkinter as tk
from mika.brain.agent import AssistantAgent
from mika.brain.provider import OllamaClient
from mika.core.config import Settings
from mika.gui.window import MikaWindow
from mika.memory.conversations import ConversationStore

def create_window(settings: Settings) -> tuple[tk.Tk, MikaWindow]:
    """Create the Tk root and wire Ollama plus persistent local conversations."""
    root = tk.Tk()
    agent = AssistantAgent(OllamaClient(settings.llm))
    database = settings.paths.data_dir / "mika.sqlite3"
    conversations = ConversationStore(database)
    window = MikaWindow(root, agent, title=settings.app.name,
                        conversation_store=conversations, user_id="local")
    return root, window

def run(settings: Settings) -> None:
    root, _window = create_window(settings)
    root.mainloop()
