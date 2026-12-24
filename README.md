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
- **Phase 5 — Voice foundation:** capture/recognition/synthesis interfaces and interruptible session controller committed.
- **Remaining:** concrete microphone/STT/TTS adapters, GUI, desktop/browser integrations, CI, and expanded documentation.

## Requirements
- Windows 10 or 11
- Python 3.11 or newer (Python 3.12 recommended)
- Ollama installed locally for live model responses

## Initial setup
1. Create and activate a virtual environment.
2. Install development dependencies with: python -m pip install -e ".[dev]"
3. Copy config.example.toml to config.toml and adjust local settings.
4. Pull the configured Ollama model (default: qwen2.5:1.5b).
5. Run tests with: python -m pytest

Do not commit config.toml, credentials, personal data, or local databases.

## Voice foundation
Voice providers are injected through small interfaces so microphone, speech-recognition, and speech-synthesis engines can be selected independently. The controller supports bounded recordings, language selection, speech interruption, and emergency stop. Concrete hardware/provider adapters are intentionally separate and are not bundled in this phase.
