"""Append-only JSON Lines audit events without recording tool arguments."""
from __future__ import annotations
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

AuditOutcome = Literal["allowed", "denied", "completed", "failed"]

class AuditLogger:
    """Write minimal action metadata; never include arguments or secret values."""
    def __init__(self, path: str | Path) -> None:
        self._path = Path(path)

    def record(self, tool_name: str, outcome: AuditOutcome, *,
               detail: str = "") -> None:
        """Append one UTC event, limiting detail to avoid accidental data leakage."""
        if not tool_name or not isinstance(tool_name, str):
            raise ValueError("tool_name must be a non-empty string.")
        if outcome not in {"allowed", "denied", "completed", "failed"}:
            raise ValueError("Unsupported audit outcome.")
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "tool": tool_name,
            "outcome": outcome,
            "detail": detail[:200],
        }
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with self._path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(event, ensure_ascii=False) + "\n")
