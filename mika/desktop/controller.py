"""Thin desktop adapter facade; all concrete actions require permission dispatch."""
from __future__ import annotations
from collections.abc import Mapping
from typing import Any
from mika.automation.audit import AuditLogger
from mika.automation.permissions import PermissionManager
from mika.core.state import AssistantState
from mika.desktop.models import ScreenPoint

class DesktopController:
    """Dispatch registered desktop tools through the central permission gate."""
    def __init__(self, permissions: PermissionManager, audit: AuditLogger,
                 *, screen_width: int, screen_height: int) -> None:
        if screen_width <= 0 or screen_height <= 0:
            raise ValueError("Screen dimensions must be positive.")
        self._permissions = permissions
        self._audit = audit
        self._width = screen_width
        self._height = screen_height

    def click(self, tool_name: str, point: ScreenPoint, *, confirmed: bool = False,
              assistant_state: AssistantState = AssistantState.IDLE) -> Any:
        """Request a click via an allowlisted registered handler."""
        point.validate(self._width, self._height)
        return self._dispatch(tool_name, {"x": point.x, "y": point.y},
                              confirmed=confirmed, assistant_state=assistant_state)

    def type_text(self, tool_name: str, text: str, *, confirmed: bool = False,
                  assistant_state: AssistantState = AssistantState.IDLE) -> Any:
        """Request text entry; empty or oversized payloads are rejected."""
        if not isinstance(text, str) or not text or len(text) > 2000:
            raise ValueError("Text must contain 1 to 2000 characters.")
        return self._dispatch(tool_name, {"text": text},
                              confirmed=confirmed, assistant_state=assistant_state)

    def _dispatch(self, tool_name: str, arguments: Mapping[str, Any], *,
                  confirmed: bool, assistant_state: AssistantState) -> Any:
        try:
            result = self._permissions.execute(
                tool_name, dict(arguments), confirmed=confirmed,
                assistant_state=assistant_state)
        except Exception:
            self._audit.record(tool_name, "denied", detail="Permission or dispatch failure")
            raise
        self._audit.record(tool_name, "completed", detail="Desktop tool dispatched")
        return result
