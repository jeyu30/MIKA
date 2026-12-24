"""Tkinter chat window for MIKA with persistent local conversation history."""
from __future__ import annotations
import threading
import tkinter as tk
from tkinter import messagebox, ttk
from collections.abc import Callable
from mika.brain.agent import AssistantAgent
from mika.brain.provider import LLMError
from mika.brain.models import ChatMessage
from mika.core.state import AssistantState, StateMachine
from mika.memory.conversations import ConversationStore

class MikaWindow:
    """Desktop chat UI; model work runs away from the Tk event loop."""
    def __init__(self, root: tk.Tk, agent: AssistantAgent, *,
                 title: str = "MIKA", on_close: Callable[[], None] | None = None,
                 conversation_store: ConversationStore | None = None,
                 user_id: str = "local") -> None:
        self.root, self.agent, self.on_close = root, agent, on_close
        self.store, self.user_id = conversation_store, user_id
        self.conversation_id: int | None = None
        self.state = StateMachine()
        self.history: list[ChatMessage] = []
        self._busy = False
        self._build(title)
        if self.store:
            conversation = self.store.create(self.user_id)
            self.conversation_id = conversation.id
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def _build(self, title: str) -> None:
        self.root.title(title)
        self.root.geometry("820x640")
        self.root.minsize(560, 420)
        self.root.configure(bg="#f4f6fa")
        shell = ttk.Frame(self.root, padding=16)
        shell.pack(fill=tk.BOTH, expand=True)
        header = ttk.Frame(shell)
        header.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(header, text="MIKA", font=("Segoe UI", 20, "bold")).pack(side=tk.LEFT)
        self.status = tk.StringVar(value="Ready")
        ttk.Label(header, textvariable=self.status).pack(side=tk.RIGHT)
        self.chat = tk.Text(shell, wrap=tk.WORD, state=tk.DISABLED, font=("Segoe UI", 11),
                            padx=14, pady=12, bg="#ffffff", fg="#202536", relief=tk.FLAT)
        self.chat.pack(fill=tk.BOTH, expand=True)
        for tag, color in (("user", "#244b8f"), ("assistant", "#263238"), ("system", "#687386")):
            self.chat.tag_configure(tag, foreground=color, spacing1=8, spacing3=5)
        composer = ttk.Frame(shell)
        composer.pack(fill=tk.X, pady=(12, 0))
        self.entry = ttk.Entry(composer, font=("Segoe UI", 11))
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8)
        self.entry.bind("<Return>", self._submit_event)
        self.send_button = ttk.Button(composer, text="Send", command=self.send)
        self.send_button.pack(side=tk.LEFT, padx=(8, 0), ipadx=12, ipady=5)
        controls = ttk.Frame(shell)
        controls.pack(fill=tk.X, pady=(8, 0))
        ttk.Button(controls, text="New chat", command=self.new_chat).pack(side=tk.LEFT)
        ttk.Button(controls, text="Clear chat", command=self.clear_chat).pack(side=tk.LEFT, padx=8)
        ttk.Button(controls, text="Settings", command=self.show_settings).pack(side=tk.LEFT)
        ttk.Button(controls, text="Voice (not connected)", state=tk.DISABLED).pack(side=tk.RIGHT)
        self._append("system", "MIKA is ready. Your local conversation history is saved on this device.")

    def _append(self, speaker: str, text: str) -> None:
        self.chat.configure(state=tk.NORMAL)
        label = {"user": "You", "assistant": "MIKA", "system": "MIKA status"}.get(speaker, speaker)
        self.chat.insert(tk.END, f"{label}\n{text}\n\n", speaker)
        self.chat.see(tk.END)
        self.chat.configure(state=tk.DISABLED)

    def _submit_event(self, _event: tk.Event) -> str:
        self.send()
        return "break"

    def send(self) -> None:
        if self._busy:
            return
        prompt = self.entry.get().strip()
        if not prompt:
            return
        self.entry.delete(0, tk.END)
        message = ChatMessage("user", prompt)
        self._append("user", prompt)
        self.history.append(message)
        if self.store and self.conversation_id is not None:
            self.store.add_message(self.user_id, self.conversation_id, message)
        self._busy = True
        self.send_button.configure(state=tk.DISABLED)
        self.entry.configure(state=tk.DISABLED)
        self.status.set("Thinking…")
        self.state.transition(AssistantState.THINKING)
        history_snapshot = tuple(self.history[:-1])

        def work() -> None:
            try:
                answer = self.agent.respond(prompt, history_snapshot)
            except LLMError as exc:
                answer = ("I couldn't complete that request. Check that the local AI service is running. "
                          f"Details: {exc}")
                failed = True
            else:
                failed = False
            self.root.after(0, lambda: self._finish_response(answer, failed))
        threading.Thread(target=work, daemon=True, name="mika-llm-request").start()

    def _finish_response(self, answer: str, failed: bool) -> None:
        self._append("assistant", answer)
        if not failed:
            message = ChatMessage("assistant", answer)
            self.history.append(message)
            if self.store and self.conversation_id is not None:
                self.store.add_message(self.user_id, self.conversation_id, message)
        if self.state.state is not AssistantState.STOPPED:
            self.state.transition(AssistantState.IDLE)
        self._busy = False
        self.status.set("Ready" if not failed else "Connection issue")
        self.send_button.configure(state=tk.NORMAL)
        self.entry.configure(state=tk.NORMAL)
        self.entry.focus_set()

    def new_chat(self) -> None:
        if self._busy:
            messagebox.showinfo("MIKA", "Wait for the current response before starting a new chat.")
            return
        self.history.clear()
        if self.store:
            conversation = self.store.create(self.user_id)
            self.conversation_id = conversation.id
        self.chat.configure(state=tk.NORMAL)
        self.chat.delete("1.0", tk.END)
        self.chat.configure(state=tk.DISABLED)
        self._append("system", "New conversation started.")

    def clear_chat(self) -> None:
        if self._busy:
            messagebox.showinfo("MIKA", "Wait for the current response before clearing the chat.")
            return
        self.history.clear()
        if self.store and self.conversation_id is not None:
            self.store.delete(self.user_id, self.conversation_id)
            conversation = self.store.create(self.user_id)
            self.conversation_id = conversation.id
        self.chat.configure(state=tk.NORMAL)
        self.chat.delete("1.0", tk.END)
        self.chat.configure(state=tk.DISABLED)
        self._append("system", "Chat cleared.")

    def show_settings(self) -> None:
        dialog = tk.Toplevel(self.root)
        dialog.title("MIKA Settings")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        body = ttk.Frame(dialog, padding=18)
        body.pack(fill=tk.BOTH, expand=True)
        ttk.Label(body, text="MIKA Settings", font=("Segoe UI", 14, "bold")).pack(anchor=tk.W)
        ttk.Label(body, text="Model and local data settings are managed in config.toml.\n"
                             "Voice and desktop automation adapters are not connected yet.",
                  justify=tk.LEFT).pack(anchor=tk.W, pady=(12, 16))
        ttk.Button(body, text="Close", command=dialog.destroy).pack(anchor=tk.E)

    def close(self) -> None:
        if self.on_close:
            self.on_close()
        self.root.destroy()
