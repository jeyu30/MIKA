"""Security tests for registry and permission enforcement."""
import json
import pytest
from mika.automation.registry import ToolRegistry, ToolSpec
from mika.automation.permissions import PermissionDenied, PermissionManager
from mika.core.state import AssistantState

def make_registry():
    registry = ToolRegistry()
    registry.register(ToolSpec("read_status", "Read harmless status.", lambda args: "ok",
                               requires_confirmation=False))
    registry.register(ToolSpec("delete_file", "Delete a file.", lambda args: "deleted",
                               requires_confirmation=True))
    return registry

def test_unlisted_tool_is_denied(tmp_path):
    allow = tmp_path / "allowlist.json"
    allow.write_text(json.dumps({"allowed_tools": []}), encoding="utf-8")
    gate = PermissionManager(make_registry(), allow)
    with pytest.raises(PermissionDenied):
        gate.execute("read_status", {})

def test_safe_allowlisted_tool_can_run(tmp_path):
    allow = tmp_path / "allowlist.json"
    allow.write_text(json.dumps({"allowed_tools": ["read_status"]}), encoding="utf-8")
    gate = PermissionManager(make_registry(), allow)
    assert gate.execute("read_status", {}) == "ok"

def test_sensitive_tool_requires_confirmation(tmp_path):
    allow = tmp_path / "allowlist.json"
    allow.write_text(json.dumps({"allowed_tools": ["delete_file"]}), encoding="utf-8")
    gate = PermissionManager(make_registry(), allow)
    with pytest.raises(PermissionDenied):
        gate.execute("delete_file", {})
    assert gate.execute("delete_file", {}, confirmed=True) == "deleted"

def test_emergency_stop_blocks_even_allowlisted_tool(tmp_path):
    allow = tmp_path / "allowlist.json"
    allow.write_text(json.dumps({"allowed_tools": ["read_status"]}), encoding="utf-8")
    gate = PermissionManager(make_registry(), allow)
    gate.emergency_stop()
    with pytest.raises(PermissionDenied):
        gate.execute("read_status", {})

def test_stopped_assistant_state_blocks_tool(tmp_path):
    allow = tmp_path / "allowlist.json"
    allow.write_text(json.dumps({"allowed_tools": ["read_status"]}), encoding="utf-8")
    gate = PermissionManager(make_registry(), allow)
    with pytest.raises(PermissionDenied):
        gate.execute("read_status", {}, assistant_state=AssistantState.STOPPED)

def test_duplicate_registration_is_rejected():
    registry = make_registry()
    with pytest.raises(ValueError):
        registry.register(ToolSpec("read_status", "duplicate", lambda args: None))
