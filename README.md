# MIKA

MIKA is a modular, security-first AI desktop assistant for Windows, built from scratch in small, testable phases.

## Development status
- **Phase 1 — Foundation:** configuration, state machine, logging and IPC foundation.
- **Phase 2 — Brain:** Ollama adapter, provider interface, bounded context and persona.
- **Phase 3 — Tool security:** registry, allowlist checks, confirmation gate, audit logger and emergency stop.
- **Phase 4 — Memory:** user-scoped SQLite memory records and keyword retrieval.
- **Phase 5 — Voice foundation:** provider contracts and interruptible voice controller. Concrete microphone/STT/TTS adapters remain unconnected.
- **Phase 6 — Desktop GUI:** Tkinter chat interface and asynchronous LLM requests.
- **Phase 7 — Automation foundation:** permission-gated dispatch, screen/input contracts and browser URL policy. No live browser or messaging driver is enabled.
- **Phase 8 — Integration and CI:** persistent conversation history, application bootstrap and Windows GitHub Actions workflow.

## Requirements and setup
- Windows 10 or 11
- Python 3.12 recommended (3.11 minimum)
- Ollama installed locally

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
Copy-Item config.example.toml config.toml
ollama pull qwen2.5:1.5b
python app.py
```

Run checks with `python -m pytest` and `python -m ruff check .`.

## Data and privacy
Conversation history is stored locally in `data/mika.sqlite3`. The current desktop app uses the local profile identifier `local`; it is a single-user desktop profile, not an authenticated multi-user login system. Do not put passwords, access tokens, or other secrets into conversations. The memory and conversation APIs enforce user-ID scoping, but authentication and profile management are future work.

## Current limitations
The chat UI and Ollama provider are connected. Conversation messages persist locally. The microphone, speech-recognition and speech-synthesis interfaces are not backed by concrete providers yet. Desktop screen capture, mouse and keyboard interfaces are not connected to live Windows drivers. Browser and messaging interfaces are contracts/policies only; no automatic message sending, form submission or unreviewed action is enabled. Desktop tools remain blocked unless registered, allowlisted and confirmed when required.

## Security
MIKA does not permit arbitrary model-generated shell execution. Consequential operations must pass through registered tools, an explicit allowlist and confirmation. Treat page content, documents, screenshots and messages as untrusted input.
