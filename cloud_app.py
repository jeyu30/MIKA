"""Public MIKA web chat for Hugging Face Spaces.

This is separate from the Windows desktop entry point and exposes no desktop tools.
"""
from __future__ import annotations

import os
from typing import Any

import gradio as gr
from huggingface_hub import InferenceClient

SYSTEM_PROMPT = """You are MIKA, a helpful AI assistant.
Communicate warmly, clearly, naturally, and respectfully. Prefer concise,
easy-to-understand answers. Match the user's language when practical.
Do not invent facts or claim actions you have not performed. This public web
chat cannot access the visitor's device, files, screen, microphone, or apps.
Never ask for passwords, API keys, or other secrets."""

MODEL_ID = os.getenv("MIKA_MODEL", "Qwen/Qwen2.5-7B-Instruct")
MAX_MESSAGE_CHARS = 6000
MAX_HISTORY_MESSAGES = 12


def respond(message: str, history: list[dict[str, Any]]) -> str:
    text = (message or "").strip()
    if not text:
        return "Please enter a message so I can help."
    if len(text) > MAX_MESSAGE_CHARS:
        return f"Please shorten your message to {MAX_MESSAGE_CHARS} characters or fewer."
    token = os.getenv("HF_TOKEN")
    if not token:
        return "MIKA's cloud AI connection has not been configured by the Space owner yet."
    messages: list[dict[str, str]] = [{"role": "system", "content": SYSTEM_PROMPT}]
    for item in (history or [])[-MAX_HISTORY_MESSAGES:]:
        if isinstance(item, dict):
            role, content = item.get("role"), item.get("content")
            if role in {"user", "assistant"} and isinstance(content, str) and content.strip():
                messages.append({"role": role, "content": content[:MAX_MESSAGE_CHARS]})
    messages.append({"role": "user", "content": text})
    try:
        client = InferenceClient(model=MODEL_ID, token=token, timeout=60)
        result = client.chat_completion(
            messages=messages, max_tokens=512, temperature=0.7
        )
        answer = result.choices[0].message.content
        return answer.strip() if isinstance(answer, str) and answer.strip() else (
            "I couldn't produce a response just now. Please try again."
        )
    except Exception:
        return "I'm temporarily unable to reach my AI service. Please try again shortly."


demo = gr.ChatInterface(
    fn=respond,
    type="messages",
    title="MIKA",
    description=(
        "Your friendly AI assistant. This public demo cannot control your "
        "computer or access local files."
    ),
    chatbot=gr.Chatbot(type="messages", height=520, show_copy_button=True),
    textbox=gr.Textbox(placeholder="Message MIKA...", container=False, max_lines=5),
    examples=[
        "Explain artificial intelligence in simple words.",
        "Help me prepare a study timetable.",
        "Write a Python program to check whether a number is prime.",
    ],
    submit_btn="Send",
    stop_btn="Stop",
    flagging_mode="never",
)

if __name__ == "__main__":
    demo.queue(default_concurrency_limit=2).launch()
