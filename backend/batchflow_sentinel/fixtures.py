"""Fictional, stable demonstration scenario."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from .domain import EvidenceEvent, FileExpectation, as_jsonable, evaluate_file_rules

UTC = timezone.utc
SCENARIO_ID = "northstar-settlement-missing-2026-12-16"
INCIDENT_ID = "inc-20261216-001"
EVALUATED_AT = datetime(2026, 12, 16, 3, 15, tzinfo=UTC)

EXPECTATION = FileExpectation(
    expectation_id="expect-settlement-2026-12-16",
    workflow_id="wf-daily-settlement",
    file_key="settlement_20261216.csv",
    display_name="Inbound settlement file",
    source_label="Synthetic clearing partner",
    due_at=datetime(2026, 12, 16, 3, 0, tzinfo=UTC),
    expected_evidence_id="ev-expectation-001",
)

EVENTS = [
    EvidenceEvent(
        evidence_id="ev-expectation-001",
        source="synthetic-scheduler-config",
        event_type="file.expected",
        occurred_at=datetime(2026, 12, 15, 18, 0, tzinfo=UTC),
        received_at=datetime(2026, 12, 15, 18, 0, tzinfo=UTC),
        attributes={
            "file_key": EXPECTATION.file_key,
            "workflow_id": EXPECTATION.workflow_id,
            "due_at": EXPECTATION.due_at,
        },
    ),
    EvidenceEvent(
        evidence_id="ev-job-waiting-001",
        source="synthetic-batch-scheduler",
        event_type="job.waiting_for_file",
        occurred_at=datetime(2026, 12, 16, 3, 5, tzinfo=UTC),
        received_at=datetime(2026, 12, 16, 3, 5, 2, tzinfo=UTC),
        attributes={
            "job_id": "job-validate-settlement-001",
            "workflow_id": EXPECTATION.workflow_id,
            "state": "waiting",
            "waiting_for": EXPECTATION.file_key,
        },
    ),
]

DEPENDENCIES = [
    {"node_id": "step-receive", "label": "Receive settlement file", "state": "waiting"},
    {"node_id": "step-validate", "label": "Validate settlement records", "state": "blocked"},
    {"node_id": "step-post", "label": "Post settlement batch", "state": "blocked"},
]


def get_incident_detail() -> dict[str, Any]:
    rules = evaluate_file_rules(EXPECTATION, EVENTS, EVALUATED_AT)
    evidence = [as_jsonable(event) for event in EVENTS]
    expected_rule = rules[0]
    facts = [
        {
            "claim_type": "fact",
            "text": f"The configured expectation is {EXPECTATION.display_name.lower()} due at 03:00 UTC.",
            "evidence_ids": [EXPECTATION.expected_evidence_id],
        },
        {
            "claim_type": "fact",
            "text": "A synthetic scheduler event reports the validation job waiting for this file.",
            "evidence_ids": ["ev-job-waiting-001"],
        },
    ]
    unknowns = [
        "No matching file-arrival event is present in the supplied evidence.",
        "The reason the file has not arrived is not established.",
    ]
    return {
        "incident_id": INCIDENT_ID,
        "scenario_id": SCENARIO_ID,
        "organization": "Northstar Harbor Financial (fictional)",
        "title": "Expected settlement file is overdue",
        "status": "open" if any(rule.status == "fail" for rule in rules) else "monitoring",
        "priority": "high",
        "workflow": {
            "workflow_id": EXPECTATION.workflow_id,
            "name": "Daily settlement intake",
            "business_context": "Synthetic inbound settlement processing",
        },
        "expectation": as_jsonable(EXPECTATION),
        "evaluated_at": as_jsonable(EVALUATED_AT),
        "summary": expected_rule.message,
        "rules": [as_jsonable(rule) for rule in rules],
        "evidence": evidence,
        "dependencies": DEPENDENCIES,
        "investigation": {
            "mode": "deterministic-demo",
            "provider": None,
            "facts": facts,
            "hypotheses": [],
            "unknowns": unknowns,
        },
        "guidance": [
            {
                "kind": "read-only-check",
                "text": "Check the partner delivery acknowledgement and the transfer-system event history for this file key.",
            },
            {
                "kind": "safety-note",
                "text": "Do not retry downstream processing until receipt and uniqueness are confirmed.",
            },
        ],
        "recovery": {"execution_enabled": False, "approval_required": True},
    }


def get_incident_summaries() -> list[dict[str, Any]]:
    detail = get_incident_detail()
    return [
        {
            "incident_id": detail["incident_id"],
            "title": detail["title"],
            "status": detail["status"],
            "priority": detail["priority"],
            "workflow_name": detail["workflow"]["name"],
            "evaluated_at": detail["evaluated_at"],
            "summary": detail["summary"],
        }
    ]
