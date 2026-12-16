"""In-memory approval history for the local demo; no action executor exists."""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

_approvals: list[dict] = []


def list_approvals(incident_id: str) -> list[dict]:
    return [entry.copy() for entry in _approvals if entry["incident_id"] == incident_id]


def record_approval(incident_id: str, decision: str, rationale: str) -> dict:
    record = {
        "approval_id": f"approval-{uuid4().hex[:12]}",
        "incident_id": incident_id,
        "proposal": "Retry settlement validation job (simulation only)",
        "decision": decision,
        "actor": "Local demo operator",
        "rationale": rationale.strip(),
        "recorded_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "execution_enabled": False,
    }
    _approvals.append(record)
    return record.copy()
