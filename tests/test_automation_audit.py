"""Tests for minimal audit event logging."""
import json
from mika.automation.audit import AuditLogger

def test_audit_records_metadata_but_not_arguments(tmp_path):
    path = tmp_path / "logs" / "audit.jsonl"
    audit = AuditLogger(path)
    audit.record("send_message", "completed", detail="User approved.")
    event = json.loads(path.read_text(encoding="utf-8").strip())
    assert event["tool"] == "send_message"
    assert event["outcome"] == "completed"
    assert "password" not in event
