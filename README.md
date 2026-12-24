# MIKA

MIKA is a modular, security-first AI desktop assistant for Windows, built from scratch in small, testable phases.

## Project principles
- Local-first model support behind provider interfaces.
- Approved programmatic Windows operations and visual desktop interaction.
- Explicit permission checks and user confirmation for consequential actions.
- No arbitrary model-generated shell execution.
- Audit records, least privilege, and an emergency stop.
- Small, independently testable modules.

## Development status
- **Phase 1 — Foundation:** committed.
- **Phase 2 — Brain:** Ollama adapter, provider interface, bounded context, and MIKA persona committed.
- **Phase 3 — Tool security:** registry, allowlist checks, confirmation gate, audit logger, and emergency stop committed.
- **Phase 4 — Memory:** user-scoped SQLite storage, memory categories, keyword retrieval, and deletion committed.
- **Phase 5 — Voice foundation:** provider interfaces and interruptible voice controller committed; concrete audio adapters remain.
- **Phase 6 — Desktop GUI:** Tkinter chat window, asynchronous model requests, status display, clear-chat control, and settings information committed.
- **Phase 7 — Automation foundation:** desktop interaction contracts, bounded pointer validation, permission-gated dispatch, and conservative browser URL policy committed.
- **Remaining:** real Windows accessibility/screen/input adapters, browser adapter, confirmed messaging integration, voice providers, conversation persistence, CI, and end-to-end testing.

## Requirements
- Windows 10 or 11
- Python 3.11 or newer (Python 3.12 recommended)
- Ollama installed locally for live model responses

## Setup
1. Create and activate a virtual environment.
2. Install development dependencies: `python -m pip install -e ".[dev]"`
3. Copy `config.example.toml` to `config.toml` and adjust local settings.
4. Pull the configured Ollama model (default: `qwen2.5:1.5b`).
5. Start MIKA: `python app.py`
6. Run tests: `python -m pytest`

Do not commit `config.toml`, credentials, personal data, or local databases.

## Automation safety
Desktop actions are represented by registered tools and dispatched through the central permission manager. The allowlist starts empty. Actions requiring confirmation remain blocked until the user explicitly confirms them. Pointer coordinates are checked against screen bounds. Browser policy permits only explicitly allowlisted HTTP(S) hosts and rejects embedded credentials and local destinations. Browser and messaging interfaces are contracts only; no live WhatsApp sending or autonomous web submission is implemented.
