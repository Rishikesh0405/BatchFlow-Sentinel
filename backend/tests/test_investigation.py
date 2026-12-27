import sys
from types import ModuleType, SimpleNamespace

import pytest

from batchflow_sentinel.investigation import (
    InvestigationOutput,
    ai_configuration,
    ai_is_configured,
    gemini_max_retries,
    gemini_timeout_seconds,
    run_investigation,
    validate_evidence_references,
)


def _register_fake_genai(monkeypatch, fake_client):
    google_module = ModuleType("google")
    google_module.__path__ = []
    genai_module = ModuleType("google.genai")
    genai_module.__path__ = []
    genai_module.Client = fake_client
    types_module = ModuleType("google.genai.types")
    types_module.HttpOptions = lambda **kwargs: kwargs
    types_module.HttpRetryOptions = lambda **kwargs: kwargs
    google_module.genai = genai_module
    monkeypatch.setitem(sys.modules, "google", google_module)
    monkeypatch.setitem(sys.modules, "google.genai", genai_module)
    monkeypatch.setitem(sys.modules, "google.genai.types", types_module)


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


def test_hypothesis_can_be_uncited_without_being_promoted_to_fact():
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


def test_gemini_is_the_default_and_requires_its_own_credentials(monkeypatch):
    monkeypatch.delenv("AI_PROVIDER", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_MODEL", raising=False)

    assert ai_configuration() == ("gemini", None, None)
    assert not ai_is_configured()


def test_unknown_provider_is_not_automatically_fallback_routed(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "other-provider")

    assert ai_configuration() == ("other-provider", None, None)
    assert not ai_is_configured()
    with pytest.raises(RuntimeError, match="AI_PROVIDER must be set to gemini"):
        run_investigation()


def test_gemini_timeout_defaults_and_is_bounded(monkeypatch):
    monkeypatch.delenv("GEMINI_TIMEOUT_SECONDS", raising=False)
    assert gemini_timeout_seconds() == 60

    for value in ("10", "120"):
        monkeypatch.setenv("GEMINI_TIMEOUT_SECONDS", value)
        assert gemini_timeout_seconds() == int(value)


@pytest.mark.parametrize("value", ["abc", "9", "121", "60.5", "nan"])
def test_gemini_timeout_rejects_invalid_or_unbounded_values(monkeypatch, value):
    monkeypatch.setenv("GEMINI_TIMEOUT_SECONDS", value)

    with pytest.raises(ValueError, match="whole number between 10 and 120"):
        gemini_timeout_seconds()


def test_gemini_max_retries_defaults_and_is_bounded(monkeypatch):
    monkeypatch.delenv("GEMINI_MAX_RETRIES", raising=False)
    assert gemini_max_retries() == 2
    for value in ("0", "1", "2"):
        monkeypatch.setenv("GEMINI_MAX_RETRIES", value)
        assert gemini_max_retries() == int(value)


@pytest.mark.parametrize("value", ["-1", "3", "many", "1.5"])
def test_gemini_max_retries_rejects_invalid_values(monkeypatch, value):
    monkeypatch.setenv("GEMINI_MAX_RETRIES", value)
    with pytest.raises(ValueError, match="between 0 and 2"):
        gemini_max_retries()


def test_gemini_receives_curated_evidence_and_returns_validated_structured_output(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "AIza-test-key-never-sent-to-network")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-test-model")
    monkeypatch.setenv("GEMINI_TIMEOUT_SECONDS", "42")
    monkeypatch.setenv("GEMINI_MAX_RETRIES", "0")
    captured = {}
    parsed = InvestigationOutput(
        summary="The configured deadline passed; source-side cause remains unknown.",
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

    class FakeClient:
        def __init__(self, *, api_key, http_options):
            captured["api_key"] = api_key
            captured["http_options"] = http_options
            self.interactions = SimpleNamespace(create=self.create)

        def create(self, **kwargs):
            captured["request"] = kwargs
            return SimpleNamespace(output_text=parsed.model_dump_json())

        def close(self):
            captured["closed"] = True

    _register_fake_genai(monkeypatch, FakeClient)

    result = run_investigation()

    request = captured["request"]
    assert request["model"] == "gemini-test-model"
    assert request["response_format"]["mime_type"] == "application/json"
    assert request["store"] is False
    assert request["timeout"] == 42.0
    assert captured["http_options"]["timeout"] == 42_000
    assert captured["http_options"]["retry_options"] == {"attempts": 1}
    assert "Do not invent causes" in request["system_instruction"]
    assert "settlement_20261216.csv" in request["input"]
    assert "ev-job-waiting-001" in request["input"]
    assert captured["closed"] is True
    assert result["provider"] == "gemini"
    assert result["mode"] == "gemini-structured-output"
    assert result["claims"][0]["evidence_ids"] == ["ev-job-waiting-001"]


def _configure_retry_test(monkeypatch, error, failure_count, *, retries="2"):
    monkeypatch.setenv("AI_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-test-model")
    monkeypatch.setenv("GEMINI_TIMEOUT_SECONDS", "42")
    monkeypatch.setenv("GEMINI_MAX_RETRIES", retries)
    parsed = InvestigationOutput(summary="Evidence summary", claims=[], missing_information=[])
    state = {"calls": 0}

    class FakeClient:
        def __init__(self, **kwargs):
            self.interactions = SimpleNamespace(create=self.create)

        def create(self, **kwargs):
            state["calls"] += 1
            if state["calls"] <= failure_count:
                raise error
            return SimpleNamespace(output_text=parsed.model_dump_json())

        def close(self):
            pass

    _register_fake_genai(monkeypatch, FakeClient)
    return state


def test_transient_gemini_error_retries_with_exponential_backoff(monkeypatch):
    from batchflow_sentinel import investigation

    class APITimeoutError(Exception):
        pass

    state = _configure_retry_test(monkeypatch, APITimeoutError("slow"), 1)
    delays = []
    monkeypatch.setattr(investigation.time, "sleep", delays.append)

    result = run_investigation()

    assert result["provider"] == "gemini"
    assert state["calls"] == 2
    assert delays == [1.0]


@pytest.mark.parametrize(
    "status,message",
    [(429, "quota exhausted"), (400, "invalid model")],
)
def test_quota_and_invalid_model_errors_are_not_retried(monkeypatch, status, message):
    from batchflow_sentinel import investigation

    class ProviderError(Exception):
        pass

    error = ProviderError(message)
    error.code = status
    error.message = message
    state = _configure_retry_test(monkeypatch, error, 10)
    delays = []
    monkeypatch.setattr(investigation.time, "sleep", delays.append)

    with pytest.raises(ProviderError):
        run_investigation()

    assert state["calls"] == 1
    assert delays == []


def test_server_error_stops_after_two_retries(monkeypatch):
    from batchflow_sentinel import investigation

    class ServerError(Exception):
        code = 503

    state = _configure_retry_test(monkeypatch, ServerError("unavailable"), 10)
    delays = []
    monkeypatch.setattr(investigation.time, "sleep", delays.append)

    with pytest.raises(ServerError):
        run_investigation()

    assert state["calls"] == 3
    assert delays == [1.0, 2.0]


def test_gemini_invalid_json_is_rejected(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-test-model")
    fake_client = lambda **kwargs: SimpleNamespace(
            interactions=SimpleNamespace(
                create=lambda **request: SimpleNamespace(output_text="not-json")
            ),
            close=lambda: None,
    )
    _register_fake_genai(monkeypatch, fake_client)

    with pytest.raises(ValueError):
        run_investigation()


def test_run_investigation_rejects_missing_or_invalid_provider_configuration(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "gemini")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_MODEL", raising=False)

    with pytest.raises(RuntimeError, match="not configured"):
        run_investigation()
