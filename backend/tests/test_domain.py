from datetime import datetime, timedelta, timezone

import pytest

from batchflow_sentinel.domain import EvidenceEvent, FileExpectation, evaluate_file_rules
from batchflow_sentinel.fixtures import EVALUATED_AT, EVENTS, EXPECTATION


def arrival_event(
    *,
    evidence_id: str = "ev-arrival-001",
    at: datetime = datetime(2026, 12, 16, 2, 55, tzinfo=timezone.utc),
    file_key: str = EXPECTATION.file_key,
    size_bytes: int = 128,
) -> EvidenceEvent:
    return EvidenceEvent(
        evidence_id=evidence_id,
        source="synthetic-transfer-monitor",
        event_type="file.arrived",
        occurred_at=at,
        received_at=at + timedelta(seconds=1),
        attributes={"file_key": file_key, "size_bytes": size_bytes},
    )


def result_by_id(results):
    return {result.rule_id: result for result in results}


def test_seeded_incident_detects_overdue_expectation_without_inventing_cause():
    results = result_by_id(evaluate_file_rules(EXPECTATION, EVENTS, EVALUATED_AT))

    arrival = results["file-arrival-deadline-v1"]
    assert arrival.status == "fail"
    assert "no matching arrival event" in arrival.message
    assert "cause is unknown" in arrival.message
    assert arrival.evidence_ids == [EXPECTATION.expected_evidence_id]
    assert results["file-duplicate-v1"].status == "unknown"
    assert results["file-non-empty-v1"].status == "unknown"


def test_no_arrival_before_deadline_is_unknown_not_failed():
    before_deadline = EXPECTATION.due_at - timedelta(seconds=1)

    results = result_by_id(evaluate_file_rules(EXPECTATION, EVENTS, before_deadline))

    assert results["file-arrival-deadline-v1"].status == "unknown"


def test_arrival_exactly_at_deadline_passes():
    event = arrival_event(at=EXPECTATION.due_at)

    results = result_by_id(evaluate_file_rules(EXPECTATION, [event], EVALUATED_AT))

    assert results["file-arrival-deadline-v1"].status == "pass"
    assert results["file-duplicate-v1"].status == "pass"
    assert results["file-non-empty-v1"].status == "pass"


def test_late_arrival_fails_even_when_file_is_present():
    event = arrival_event(at=EXPECTATION.due_at + timedelta(seconds=1))

    results = result_by_id(evaluate_file_rules(EXPECTATION, [event], EVALUATED_AT))

    assert results["file-arrival-deadline-v1"].status == "fail"
    assert "after the expected deadline" in results["file-arrival-deadline-v1"].message


def test_two_matching_arrivals_fail_duplicate_check():
    events = [arrival_event(), arrival_event(evidence_id="ev-arrival-002")]

    results = result_by_id(evaluate_file_rules(EXPECTATION, events, EVALUATED_AT))

    assert results["file-duplicate-v1"].status == "fail"
    assert results["file-duplicate-v1"].evidence_ids == ["ev-arrival-001", "ev-arrival-002"]


def test_zero_byte_file_fails_non_empty_check():
    results = result_by_id(
        evaluate_file_rules(EXPECTATION, [arrival_event(size_bytes=0)], EVALUATED_AT)
    )

    assert results["file-non-empty-v1"].status == "fail"


def test_missing_or_invalid_size_is_unknown():
    missing_size = arrival_event()
    missing_size = EvidenceEvent(
        **{**missing_size.__dict__, "attributes": {"file_key": EXPECTATION.file_key}}
    )

    results = result_by_id(evaluate_file_rules(EXPECTATION, [missing_size], EVALUATED_AT))

    assert results["file-non-empty-v1"].status == "unknown"


def test_unrelated_file_does_not_satisfy_expectation():
    results = result_by_id(
        evaluate_file_rules(
            EXPECTATION,
            [arrival_event(file_key="different_batch.csv")],
            EVALUATED_AT,
        )
    )

    assert results["file-arrival-deadline-v1"].status == "fail"
    assert results["file-arrival-deadline-v1"].evidence_ids == [EXPECTATION.expected_evidence_id]


def test_naive_timestamps_are_rejected():
    with pytest.raises(ValueError, match="must include a timezone"):
        EvidenceEvent(
            evidence_id="ev-naive",
            source="synthetic",
            event_type="file.arrived",
            occurred_at=datetime(2026, 12, 16, 2, 55),
            received_at=datetime(2026, 12, 16, 2, 56),
            attributes={},
        )


def test_timezone_equivalent_arrival_passes_deadline():
    local_offset = timezone(timedelta(hours=5, minutes=30))
    event = arrival_event(at=datetime(2026, 12, 16, 8, 30, tzinfo=local_offset))

    results = result_by_id(evaluate_file_rules(EXPECTATION, [event], EVALUATED_AT))

    assert results["file-arrival-deadline-v1"].status == "pass"
