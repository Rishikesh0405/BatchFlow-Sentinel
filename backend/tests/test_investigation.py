import sys
from types import SimpleNamespace

import pytest

from batchflow_sentinel.investigation import (
    InvestigationOutput,
    run_investigation,
    validate_evidence_references,
)


def test_fact_claim_requires_a_supplied_evidence_reference():
    output = InvestigationOutput(
        summary="A job is waiting.",
        claims=[{"claim_type": "fact", "text": "The job is waiting.", "evidence_ids": []}],
        missing_information=[],
    )

    with pytest.raises(RuntimeError, match="without evidence references"):
        validate_evidence_references(output, {"ev-job-waiting-001"})


def test_unknown_evidence_id_is_rejected():
    output = InvestigationOutput(
        summary="The source failed.",
        claims=[
            {
                "claim_type": "fact",
                "text": "The source failed.",
                "evidence_ids": ["ev-invented-999"],
            }
        ],
        missing_information=[],
    )

    with pytest.raises(RuntimeError, match="unknown evidence reference"):
        validate_evidence_references(output, {"ev-job-waiting-001"})


def test_hypothesis_can_be_cited_without_being_promoted_to_fact():
    output = InvestigationOutput(
        summary="A delay is possible, but unconfirmed.",
        claims=[
            {
                "claim_type": "hypothesis",
                "text": "A partner-side delay is possible.",
                "evidence_ids": [],
            }
        ],
        missing_information=["Transfer event history"],
    )

    validate_evidence_references(output, {"ev-job-waiting-001"})


def test_provider_receives_only_the_curated_synthetic_incident(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key-never-sent-to-network")
    monkeypatch.setenv("OPENAI_MODEL", "synthetic-test-model")
    captured = {}

    def parse(*, model, input, text_format):
        captured["model"] = model
        captured["input"] = input
        captured["text_format"] = text_format
        return SimpleNamespace(
            output_parsed=InvestigationOutput(
                summary="The configured file deadline passed; cause unknown.",
                claims=[
                    {
                        "claim_type": "fact",
                        "text": "The validation job is waiting for the file.",
                        "evidence_ids": ["ev-job-waiting-001"],
                    },
                    {
                        "claim_type": "unknown",
                        "text": "The source-side cause is unknown.",
                        "evidence_ids": [],
                    },
                ],
                missing_information=["Transfer-system history"],
            )
        )

    class FakeClient:
        def __init__(self, *, api_key, timeout, max_retries):
            captured["client_options"] = (api_key, timeout, max_retries)
            self.responses = SimpleNamespace(parse=parse)

    monkeypatch.setitem(sys.modules, "openai", SimpleNamespace(OpenAI=FakeClient))

    result = run_investigation()

    assert captured["model"] == "synthetic-test-model"
    assert captured["text_format"] is InvestigationOutput
    assert captured["client_options"] == ("test-key-never-sent-to-network", 20.0, 0)
    assert "settlement_20261216.csv" in captured["input"][1]["content"]
    assert "ev-job-waiting-001" in captured["input"][1]["content"]
    assert result["provider"] == "openai"
    assert result["claims"][0]["evidence_ids"] == ["ev-job-waiting-001"]


def test_run_investigation_does_not_import_or_call_provider_without_configuration(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_MODEL", raising=False)

    with pytest.raises(RuntimeError, match="not configured"):
        run_investigation()
