"""Deterministic, evidence-linked rules for the synthetic BatchFlow demo."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any, Literal

RuleStatus = Literal["pass", "fail", "unknown"]


def _require_aware(value: datetime, field_name: str) -> None:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field_name} must include a timezone")


@dataclass(frozen=True)
class EvidenceEvent:
    evidence_id: str
    source: str
    event_type: str
    occurred_at: datetime
    received_at: datetime
    attributes: dict[str, Any]

    def __post_init__(self) -> None:
        _require_aware(self.occurred_at, "occurred_at")
        _require_aware(self.received_at, "received_at")


@dataclass(frozen=True)
class FileExpectation:
    expectation_id: str
    workflow_id: str
    file_key: str
    display_name: str
    source_label: str
    due_at: datetime
    expected_evidence_id: str

    def __post_init__(self) -> None:
        _require_aware(self.due_at, "due_at")


@dataclass(frozen=True)
class RuleResult:
    rule_id: str
    label: str
    status: RuleStatus
    message: str
    evidence_ids: list[str]
    evaluated_at: datetime


def evaluate_file_rules(
    expectation: FileExpectation,
    events: list[EvidenceEvent],
    evaluated_at: datetime,
) -> list[RuleResult]:
    """Evaluate file arrival, duplicate, and empty checks without AI inference."""
    _require_aware(evaluated_at, "evaluated_at")
    now_utc = evaluated_at.astimezone(timezone.utc)
    due_utc = expectation.due_at.astimezone(timezone.utc)
    matching = [
        event
        for event in events
        if event.event_type == "file.arrived"
        and event.attributes.get("file_key") == expectation.file_key
    ]
    matching.sort(key=lambda event: event.occurred_at.astimezone(timezone.utc))
    expectation_evidence = [expectation.expected_evidence_id]

    if not matching:
        if now_utc > due_utc:
            arrival_status: RuleStatus = "fail"
            arrival_message = (
                "The expected arrival deadline passed, and no matching arrival "
                "event is present in the supplied evidence. The source-side cause is unknown."
            )
        else:
            arrival_status = "unknown"
            arrival_message = "The arrival deadline has not passed; there is no matching arrival event yet."
        arrival_evidence = expectation_evidence
    else:
        first_arrival = matching[0]
        arrival_evidence = [expectation.expected_evidence_id, first_arrival.evidence_id]
        if first_arrival.occurred_at.astimezone(timezone.utc) > due_utc:
            arrival_status = "fail"
            arrival_message = (
                "A matching arrival event is recorded after the expected deadline."
            )
        else:
            arrival_status = "pass"
            arrival_message = "A matching arrival event is recorded by the expected deadline."

    if len(matching) > 1:
        duplicate_status: RuleStatus = "fail"
        duplicate_message = f"{len(matching)} matching arrival events are present in the evidence set."
        duplicate_evidence = [event.evidence_id for event in matching]
    elif len(matching) == 1:
        duplicate_status = "pass"
        duplicate_message = "Exactly one matching arrival event is present in the evidence set."
        duplicate_evidence = [matching[0].evidence_id]
    else:
        duplicate_status = "unknown"
        duplicate_message = "No arrival event is available to assess duplicate delivery."
        duplicate_evidence = expectation_evidence

    if not matching:
        empty_status: RuleStatus = "unknown"
        empty_message = "No arrival event is available to assess file size."
        empty_evidence = expectation_evidence
    else:
        first_arrival = matching[0]
        size_bytes = first_arrival.attributes.get("size_bytes")
        if not isinstance(size_bytes, int) or isinstance(size_bytes, bool) or size_bytes < 0:
            empty_status = "unknown"
            empty_message = "The arrival event does not include a valid file size."
        elif size_bytes == 0:
            empty_status = "fail"
            empty_message = "The supplied arrival event reports a zero-byte file."
        else:
            empty_status = "pass"
            empty_message = "The supplied arrival event reports a non-empty file."
        empty_evidence = [first_arrival.evidence_id]

    return [
        RuleResult(
            rule_id="file-arrival-deadline-v1",
            label="Arrival deadline",
            status=arrival_status,
            message=arrival_message,
            evidence_ids=arrival_evidence,
            evaluated_at=evaluated_at,
        ),
        RuleResult(
            rule_id="file-duplicate-v1",
            label="Duplicate arrival",
            status=duplicate_status,
            message=duplicate_message,
            evidence_ids=duplicate_evidence,
            evaluated_at=evaluated_at,
        ),
        RuleResult(
            rule_id="file-non-empty-v1",
            label="File is non-empty",
            status=empty_status,
            message=empty_message,
            evidence_ids=empty_evidence,
            evaluated_at=evaluated_at,
        ),
    ]


def as_jsonable(value: Any) -> Any:
    """Convert domain dataclasses and timestamps into JSON-friendly values."""
    if isinstance(value, datetime):
        return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    if hasattr(value, "__dataclass_fields__"):
        return {key: as_jsonable(item) for key, item in asdict(value).items()}
    if isinstance(value, dict):
        return {key: as_jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [as_jsonable(item) for item in value]
    return value
