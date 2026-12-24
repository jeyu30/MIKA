# MIKA

MIKA is a modular, security-first AI desktop assistant for Windows. The project is being built from scratch in small, testable phases.

## Project principles

- Local-first model support, with provider choices isolated behind interfaces.
- Both approved programmatic Windows operations and visual desktop interaction.
- Explicit permission checks and user confirmation for consequential actions.
- No arbitrary model-generated shell execution.
- Clear audit records, least privilege, and an emergency stop.
- Small, independently testable modules.

## Development status

**Phase 1 — Foundation:** in progress  
**Later phases:** brain and model adapters, tool permissions and audit, memory, voice, GUI, desktop/browser integrations, tests and documentation.

## Requirements

- Windows 10 or 11
- Python 3.11 or newer (Python 3.12 recommended)

## Initial setup

1. Create and activate a virtual environment.
2. Install the development dependencies with `python -m pip install -e ".[dev]"`.
3. Copy `config.example.toml` to `config.toml` and adjust local settings.
4. Run tests with `python -m pytest`.

Do not commit `config.toml`, credentials, personal data, or local databases.

## Run status

The application entry point and user interface will be added in later phases. This foundation commit does not yet provide a runnable assistant.
