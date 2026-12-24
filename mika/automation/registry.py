"""Explicit registry for tools that MIKA may request."""
from __future__ import annotations
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

ToolHandler = Callable[[Mapping[str, Any]], Any]

@dataclass(frozen=True, slots=True)
class ToolSpec:
    """Metadata and handler for one registered operation."""
    name: str
    description: str
    handler: ToolHandler
    requires_confirmation: bool = True
    input_schema: Mapping[str, Any] | None = None

    def __post_init__(self) -> None:
        if not self.name or not self.name.replace("_", "").isalnum():
            raise ValueError("Tool name must contain only letters, digits, and underscores.")
        if not self.description.strip():
            raise ValueError("Tool description must not be empty.")

class ToolRegistry:
    """In-memory registry; registration never makes a tool automatically permitted."""
    def __init__(self) -> None:
        self._tools: dict[str, ToolSpec] = {}

    def register(self, spec: ToolSpec) -> None:
        """Register a unique tool specification."""
        if spec.name in self._tools:
            raise ValueError(f"Tool '{spec.name}' is already registered.")
        self._tools[spec.name] = spec

    def get(self, name: str) -> ToolSpec:
        """Return a registered tool or raise a clear lookup error."""
        try:
            return self._tools[name]
        except KeyError as exc:
            raise KeyError(f"Tool '{name}' is not registered.") from exc

    def names(self) -> tuple[str, ...]:
        """Return registered tool names in insertion order."""
        return tuple(self._tools)
