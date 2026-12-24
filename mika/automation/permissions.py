"""Central permission gate for all future tool execution."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from mika.automation.registry import ToolRegistry, ToolSpec
from mika.core.state import AssistantState

class PermissionDenied(PermissionError):
    """Raised when an operation is not permitted."""

class PermissionManager:
    """Require registration, allowlisting, safe state, and confirmation as applicable."""
    def __init__(self, registry: ToolRegistry, allowlist_path: str | Path) -> None:
        self._registry = registry
        self._allowlist_path = Path(allowlist_path)
        self._emergency_stopped = False

    @property
    def emergency_stopped(self) -> bool:
        return self._emergency_stopped

    def emergency_stop(self) -> None:
        """Block all future tool operations for this manager instance."""
        self._emergency_stopped = True

    def reset_emergency_stop(self) -> None:
        """Explicitly reset the in-process stop latch (caller must control access)."""
        self._emergency_stopped = False

    def _allowed_names(self) -> set[str]:
        try:
            with self._allowlist_path.open("r", encoding="utf-8") as stream:
                data: Any = json.load(stream)
        except FileNotFoundError as exc:
            raise PermissionDenied("Tool allowlist is missing; all tools are blocked.") from exc
        except (OSError, json.JSONDecodeError) as exc:
            raise PermissionDenied("Tool allowlist cannot be read; all tools are blocked.") from exc
        if not isinstance(data, dict) or not isinstance(data.get("allowed_tools"), list):
            raise PermissionDenied("Tool allowlist format is invalid; all tools are blocked.")
        names = data["allowed_tools"]
        if any(not isinstance(name, str) for name in names):
            raise PermissionDenied("Tool allowlist contains an invalid entry.")
        return set(names)

    def check(self, name: str, *, confirmed: bool = False,
              assistant_state: AssistantState = AssistantState.IDLE) -> ToolSpec:
        """Validate permission without executing the tool."""
        if self._emergency_stopped or assistant_state is AssistantState.STOPPED:
            raise PermissionDenied("Emergency stop is active; tool execution is blocked.")
        try:
            spec = self._registry.get(name)
        except KeyError as exc:
            raise PermissionDenied(str(exc)) from exc
        if name not in self._allowed_names():
            raise PermissionDenied(f"Tool '{name}' is not allowlisted.")
        if spec.requires_confirmation and not confirmed:
            raise PermissionDenied(f"Tool '{name}' requires explicit user confirmation.")
        return spec

    def execute(self, name: str, arguments: dict[str, Any], *, confirmed: bool = False,
                assistant_state: AssistantState = AssistantState.IDLE) -> Any:
        """Check permission immediately before dispatching the registered handler."""
        spec = self.check(name, confirmed=confirmed, assistant_state=assistant_state)
        if not isinstance(arguments, dict):
            raise TypeError("Tool arguments must be a dictionary.")
        return spec.handler(arguments)
