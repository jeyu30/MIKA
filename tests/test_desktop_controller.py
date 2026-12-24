"""Tests for permission-gated desktop dispatch."""
import json
import pytest
from mika.automation.audit import AuditLogger
from mika.automation.permissions import PermissionManager
from mika.automation.registry import ToolRegistry, ToolSpec
from mika.desktop.controller import DesktopController
from mika.desktop.models import ScreenPoint

def test_desktop_dispatch_requires_allowlist_and_confirmation(tmp_path):
    called = []
    registry = ToolRegistry()
    registry.register(ToolSpec("click", "Click target", lambda args: called.append(args), True))
    allowlist = tmp_path / "allowlist.json"
    allowlist.write_text(json.dumps({"allowed_tools": ["click"]}), encoding="utf-8")
    controller = DesktopController(
        PermissionManager(registry, allowlist), AuditLogger(tmp_path / "audit.jsonl"),
        screen_width=800, screen_height=600)
    with pytest.raises(PermissionError):
        controller.click("click", ScreenPoint(10, 10))
    assert called == []
    controller.click("click", ScreenPoint(10, 10), confirmed=True)
    assert called == [{"x": 10, "y": 10}]

def test_desktop_dispatch_rejects_out_of_bounds_before_call(tmp_path):
    registry = ToolRegistry()
    registry.register(ToolSpec("click", "Click target", lambda args: None, True))
    allowlist = tmp_path / "allowlist.json"
    allowlist.write_text(json.dumps({"allowed_tools": ["click"]}), encoding="utf-8")
    controller = DesktopController(
        PermissionManager(registry, allowlist), AuditLogger(tmp_path / "audit.jsonl"),
        screen_width=800, screen_height=600)
    with pytest.raises(ValueError):
        controller.click("click", ScreenPoint(-1, 5), confirmed=True)
